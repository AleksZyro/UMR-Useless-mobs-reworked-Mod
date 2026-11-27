"""Build a native, reference-fitted ocelot mesh candidate.

This converter deliberately does not import a GLB, Tripo, or any generated
mesh.  It consumes the reviewed local ``after-parts.json`` construction from
the anatomical rebuild and changes only its authored coordinate frame so that
the form can be inspected by the existing native UMSKIN1 exporter.

The important distinction from ``minecraft_native_ocelot.py`` is the
representation: each measured/faceted anatomical part is kept as a triangle
mesh instead of being replaced by a stack of decorative cuboids.  Every part
has one rigid owner, so the candidate remains compatible with the current
hard-ownership runtime contract while its silhouette is driven by the local
reference construction.
"""

from __future__ import annotations

import argparse
import base64
import json
from pathlib import Path
import struct
import uuid
from typing import Iterable, Mapping
import zlib

from PIL import Image

if __package__ in (None, ""):
    import sys

    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from tools.mob_tripo.minecraft_native_ocelot import OCELOT_BONES, PALETTE
from tools.mob_tripo.rigid_cuboid_runtime import (
    build_grouped_bbmodel,
    embedded_texture,
    load_rigid_cuboid_bbmodel,
)
from tools.mob_tripo.weighted_runtime import encode_umskin1


# The old local construction uses (forward, side, up), while Blockbench uses
# (side, up, depth) with the ocelot's head toward -Z.  The anisotropic fit is
# measured from the construction's body: approximately 8 px wide, 18 px tall,
# and 35 px from nose through tail in the native review frame.
LATERAL_SCALE = 8.0
VERTICAL_SCALE = 8.0
LONGITUDINAL_SCALE = 5.5


PART_TO_BONE: Mapping[str, str] = {
    "neck": "neck",
    "tail_0": "tail_base",
    "tail_1": "tail_mid",
    "tail_2": "tail_curve",
    "tail_3": "tail_tip",
    "tail_4": "tail_tip_end",
    "tail_5": "tail_tip_end",
    "tail_6": "tail_tip_end",
    "tail_7": "tail_tip_end",
    "tail_8": "tail_tip_end",
    "tail_9": "tail_tip_end",
    "tail_10": "tail_tip_end",
    "body": "spine_mid",
    "front_near_upper": "front_upper_left",
    "front_near_lower": "front_lower_left",
    "front_near_paw": "front_paw_left",
    "front_far_upper": "front_upper_right",
    "front_far_lower": "front_lower_right",
    "front_far_paw": "front_paw_right",
    "hind_near_upper": "hind_thigh_left",
    "hind_near_lower": "hind_shin_left",
    "hind_near_paw": "hind_paw_left",
    "hind_far_upper": "hind_thigh_right",
    "hind_far_lower": "hind_shin_right",
    "hind_far_paw": "hind_paw_right",
    "head": "head",
    "jaw": "jaw",
    "nose": "head",
    "eye_near": "head",
    "sclera_near": "head",
    "iris_near": "head",
    "pupil_near": "head",
    "eye_glint_near": "head",
    "ear_near": "ear_left",
    "ear_inner_near": "ear_left",
    "eye_far": "head",
    "sclera_far": "head",
    "iris_far": "head",
    "pupil_far": "head",
    "eye_glint_far": "head",
    "ear_far": "ear_right",
    "ear_inner_far": "ear_right",
    "cheek_near": "head",
    "cheek_far": "head",
    "philtrum": "jaw",
    "mouth_line": "jaw",
}


# The 27 anatomical parts are the minimum construction contract.  Later local
# studies may add explicit facial/ear surfaces; those are optional and are
# accepted only when their names are mapped above.
BASE_REQUIRED_PARTS = {
    "neck", "tail_0", "tail_1", "tail_2", "tail_3", "tail_4", "tail_5",
    "body", "front_near_upper", "front_near_lower", "front_near_paw",
    "front_far_upper", "front_far_lower", "front_far_paw",
    "hind_near_upper", "hind_near_lower", "hind_near_paw",
    "hind_far_upper", "hind_far_lower", "hind_far_paw", "head", "jaw",
    "nose", "eye_near", "ear_near", "eye_far", "ear_far",
}


MATERIAL_TILE: Mapping[str, int] = {
    "fur": 0,
    "clay": 0,
    "cream": 4,
    "dark": 3,
    "nose": 6,
    "green": 5,
    "green_light": 13,
    "pupil": 7,
    "sclera": 9,
    "ear_pink": 12,
}


def _source_point(point: Iterable[float]) -> list[float]:
    """Map the local anatomical (forward, side, up) frame to Blockbench."""

    forward, side, up = (float(value) for value in point)
    return [
        side * LATERAL_SCALE,
        up * VERTICAL_SCALE,
        -forward * LONGITUDINAL_SCALE,
    ]


def _source_pivot(point: Iterable[float]) -> tuple[float, float, float]:
    return tuple(_source_point(point))


def _triangle_fan(face: list[int]) -> Iterable[tuple[int, int, int]]:
    """Triangulate a polygon while dropping repeated consecutive indices."""

    cleaned: list[int] = []
    for index in face:
        if not cleaned or index != cleaned[-1]:
            cleaned.append(int(index))
    if len(cleaned) > 1 and cleaned[0] == cleaned[-1]:
        cleaned.pop()
    for index in range(1, len(cleaned) - 1):
        yield cleaned[0], cleaned[index], cleaned[index + 1]


def _uv_tile(tile: int, corner: int) -> list[float]:
    """Use a solid palette tile in the reserved right-hand texture strip."""

    x, y = 96 + (tile % 4) * 8, (tile // 4) * 8
    corners = ((1, 1), (6, 1), (6, 6), (1, 6))
    dx, dy = corners[corner % len(corners)]
    return [float(x + dx), float(y + dy)]


def _uv_surface(point: list[float], normal: tuple[float, float, float]) -> list[float]:
    """Project a point onto its dominant face plane in the 96px fur atlas."""

    x, y, z = point
    nx, ny, nz = (abs(float(value)) for value in normal)
    if nx >= ny and nx >= nz:
        u, v = (z + 24.0) / 48.0 * 94.0 + 1.0, (24.0 - y) / 24.0 * 94.0 + 1.0
    elif nz >= nx and nz >= ny:
        u, v = (x + 8.0) / 16.0 * 94.0 + 1.0, (24.0 - y) / 24.0 * 94.0 + 1.0
    else:
        u, v = (z + 24.0) / 48.0 * 94.0 + 1.0, (x + 8.0) / 16.0 * 94.0 + 1.0
    return [max(1.0, min(95.0, float(u))), max(1.0, min(95.0, float(v)))]


def _part_faces(part: Mapping, transformed: list[list[float]]) -> tuple[dict[str, dict], dict[str, list[float]]]:
    faces: dict[str, dict] = {}
    vertices: dict[str, list[float]] = {}
    colours = part.get("face_colours") or []
    part_name = str(part.get("name", ""))
    default_material = str(part.get("material") or "fur")
    tile_for = lambda value: MATERIAL_TILE.get(str(value), MATERIAL_TILE["fur"])

    def authored_surface_material(polygon_number: int, polygon: list[int]) -> str:
        """Add sparse authored markings without turning geometry into a texture grid."""

        material = str(colours[polygon_number]) if polygon_number < len(colours) else default_material
        if material != "fur" and material != "clay":
            return material
        centroid_y = sum(transformed[index][1] for index in polygon) / max(len(polygon), 1)
        lower_body = {"body", "neck"}
        paws = {"front_near_paw", "front_far_paw", "hind_near_paw", "hind_far_paw"}
        if part_name in paws:
            return "cream"
        if part_name in lower_body and centroid_y < 9.2:
            return "cream"
        if part_name.startswith("tail_"):
            try:
                tail_index = int(part_name.split("_")[1])
            except (IndexError, ValueError):
                tail_index = 0
            return "dark" if tail_index in (1, 3, 5) else "fur"
        # Fur spots are painted into the small authored atlas below instead of
        # assigning an entire large triangle a dark material.  That avoids the
        # oversized triangular marks seen in the first mesh pass.
        return "fur"

    face_number = 0
    for polygon_number, polygon in enumerate(part.get("faces", [])):
        for tri_number, triangle in enumerate(_triangle_fan(list(polygon))):
            points = [transformed[index] for index in triangle]
            # The native loader rejects zero-area triangles.  The source
            # construction is closed, but a defensive filter keeps this
            # converter explicit about that contract.
            ax = points[1][0] - points[0][0]
            ay = points[1][1] - points[0][1]
            az = points[1][2] - points[0][2]
            bx = points[2][0] - points[0][0]
            by = points[2][1] - points[0][1]
            bz = points[2][2] - points[0][2]
            cross = (
                ay * bz - az * by,
                az * bx - ax * bz,
                ax * by - ay * bx,
            )
            if sum(value * value for value in cross) <= 1e-12:
                continue
            material = authored_surface_material(polygon_number, list(polygon))
            tile = tile_for(material)
            vertex_ids = [f"v{face_number}_{index}" for index in range(3)]
            for vertex_id, point in zip(vertex_ids, points):
                vertices[vertex_id] = list(point)
            # Each face gets its own vertices.  This is intentional: it keeps
            # the old hard-owner contract and lets flat Minecraft facets retain
            # their authored normals without hidden welding decisions.
            if material in {"fur", "clay"}:
                uv_pairs = {
                    vertex_ids[index]: _uv_surface(points[index], cross)
                    for index in range(3)
                }
            else:
                uv_pairs = {
                    vertex_ids[index]: _uv_tile(tile, index)
                    for index in range(3)
                }
            faces[f"f{face_number}"] = {
                "vertices": vertex_ids,
                "uv": uv_pairs,
                "texture": 0,
            }
            face_number += 1
    return faces, vertices


def _png_rgba(width: int, height: int, pixels: list[tuple[int, int, int, int]]) -> bytes:
    rows = bytearray()
    for y in range(height):
        rows.append(0)
        for x in range(width):
            rows.extend(pixels[y * width + x])

    def chunk(kind: bytes, data: bytes) -> bytes:
        return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data))

    return (b"\x89PNG\r\n\x1a\n"
            + chunk(b"IHDR", struct.pack(">IIBBBBB", width, height, 8, 6, 0, 0, 0))
            + chunk(b"IDAT", zlib.compress(bytes(rows), 9))
            + chunk(b"IEND", b""))


def _native_texture(fur_tiles: int = 1) -> bytes:
    """Create a tiny authored fur atlas plus palette tiles for face accents."""

    width = height = 128
    swatch_path = Path(__file__).resolve().parents[2] / "Modelle" / "References" / "ocelot-native-v3" / "ocelot-fur-swatches-v2.png"
    if not swatch_path.is_file():
        raise FileNotFoundError(swatch_path)
    # The approved local swatch is a 3x2 material sheet.  Use only its
    # top-left flank cell as a source for the projected fur region; accents
    # remain explicit native palette tiles below.  This is texture authoring,
    # not reference-image projection and not a generated mesh input.
    fur_tiles = max(1, int(fur_tiles))
    with Image.open(swatch_path) as source:
        cell = source.convert("RGBA").crop((0, 0, source.width // 3, source.height // 2))
        tile_size = max(1, 96 // fur_tiles)
        fur = cell.resize((tile_size, tile_size), Image.Resampling.NEAREST)
    pixels = [(0, 0, 0, 0) for _ in range(width * height)]
    for y in range(96):
        for x in range(96):
            pixels[y * width + x] = fur.getpixel((x % tile_size, y % tile_size))
    dark = PALETTE[3]
    mid = (142, 73, 18, 255)
    # Keep a few small colour corrections deterministic when a swatch cell is
    # slightly softer than the native atlas target.
    for x, y in ((14, 17), (47, 31), (72, 58), (83, 78)):
        pixels[y * width + x] = mid
    # Keep the palette strip separate from projected fur coordinates.
    for tile, colour in enumerate(PALETTE):
        x0, y0 = 96 + (tile % 4) * 8, (tile // 4) * 8
        for y in range(y0, min(height, y0 + 8)):
            for x in range(x0, min(width, x0 + 8)):
                pixels[y * width + x] = colour
    return _png_rgba(width, height, pixels)


def _mesh_element(part: Mapping, namespace: uuid.UUID) -> dict:
    name = str(part["name"])
    transformed = [_source_point(vertex) for vertex in part.get("vertices", [])]
    faces, vertices = _part_faces(part, transformed)
    if not faces:
        raise ValueError(f"Part {name!r} has no non-degenerate triangles")
    return {
        "name": f"reference_{name}",
        "type": "mesh",
        "uuid": str(uuid.uuid5(namespace, f"mesh:{name}")),
        "origin": [0.0, 0.0, 0.0],
        "rotation": [0.0, 0.0, 0.0],
        "inflate": 0.0,
        "rescale": False,
        "stretch": [1.0, 1.0, 1.0],
        "shading": "flat",
        "rig_bone": PART_TO_BONE[name],
        "vertices": vertices,
        "faces": faces,
    }


def _pivots_from_parts(parts: list[Mapping]) -> dict[str, tuple[float, float, float]]:
    by_name = {str(part["name"]): part for part in parts}

    def pivot(name: str) -> tuple[float, float, float]:
        return _source_pivot(by_name[name]["pivot"])

    # A centreline pivot for the root/spine is preferable to copying the near
    # side leg pivot.  Child joints remain the measured pivots from the source.
    body = pivot("body")
    front_near = pivot("front_near_upper")
    hind_near = pivot("hind_near_upper")
    return {
        "root": (0.0, 0.0, 0.0),
        "pelvis": body,
        "spine_mid": body,
        "chest": (0.0, front_near[1], front_near[2]),
        "neck": pivot("neck"),
        "head": pivot("head"),
        "jaw": pivot("jaw"),
        "ear_left": pivot("ear_near"),
        "ear_right": pivot("ear_far"),
        "front_upper_left": pivot("front_near_upper"),
        "front_lower_left": pivot("front_near_lower"),
        "front_paw_left": pivot("front_near_paw"),
        "front_upper_right": pivot("front_far_upper"),
        "front_lower_right": pivot("front_far_lower"),
        "front_paw_right": pivot("front_far_paw"),
        "hind_thigh_left": pivot("hind_near_upper"),
        "hind_shin_left": pivot("hind_near_lower"),
        "hind_paw_left": pivot("hind_near_paw"),
        "hind_thigh_right": pivot("hind_far_upper"),
        "hind_shin_right": pivot("hind_far_lower"),
        "hind_paw_right": pivot("hind_far_paw"),
        "tail_base": pivot("tail_0"),
        "tail_mid": pivot("tail_1"),
        "tail_curve": pivot("tail_2"),
        "tail_tip": pivot("tail_3"),
        "tail_tip_end": pivot("tail_4"),
    }


def _bones(parts: list[Mapping]) -> tuple[tuple[str, str | None, tuple[float, float, float]], ...]:
    pivots = _pivots_from_parts(parts)
    return tuple((name, parent, (pivots[name][0], 24.0 - pivots[name][1], pivots[name][2]))
                 for name, parent, _ in OCELOT_BONES)


def build_source(parts_path: Path, output: Path, fur_tiles: int = 1) -> dict[str, int]:
    parts = json.loads(parts_path.read_text(encoding="utf-8"))
    if not isinstance(parts, list) or len(parts) < 27:
        raise ValueError("reference parts must contain at least the reviewed 27-part construction")
    names = {str(part.get("name")) for part in parts}
    required = BASE_REQUIRED_PARTS
    missing = sorted(required - names)
    if missing:
        raise ValueError(f"reference parts are missing: {missing}")
    unexpected = sorted(name for name in names - set(PART_TO_BONE)
                        if not (name.startswith("tail_") and name[5:].isdigit()))
    if unexpected:
        raise ValueError(f"reference parts are not in the native mapping: {unexpected}")

    namespace = uuid.UUID("45c9a1ee-0cc6-4a3c-a81c-4d5c9f3dd1b9")
    elements = [_mesh_element(part, namespace) for part in parts]
    texture = base64.b64encode(_native_texture(fur_tiles)).decode("ascii")
    document = {
        "meta": {
            "format_version": "4.10",
            "model_format": "free",
            "box_uv": False,
            "native_reference_fitted": True,
            "forbidden_inputs": ["Tripo", "TripoSR", "GLB", "cloud generator"],
            "surface_source": "Modelle/References/ocelot-native-v3/ocelot-fur-swatches-v2.png (top-left local material cell; authored tile count %d)" % fur_tiles,
        },
        "name": "ocelot Minecraft Native Reference-Fitted Mesh Source",
        "model_identifier": "geometry.umr_ocelot_reference_fitted",
        "umr_center_bones": [name for name, _, _ in OCELOT_BONES
                              if name != "root" and not name.startswith("tail_")],
        "resolution": {"width": 128, "height": 128},
        "elements": elements,
        "outliner": [element["uuid"] for element in elements],
        "textures": [{
            "path": "ocelot.png",
            "name": "ocelot.png",
            "folder": "",
            "namespace": "",
            "id": "0",
            "particle": False,
            "render_mode": "default",
            "visible": True,
            "mode": "bitmap",
            "saved": True,
            "uuid": str(uuid.uuid5(namespace, "texture")),
            "source": "data:image/png;base64," + texture,
        }],
    }
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(document, separators=(",", ":")), encoding="utf-8")
    return {
        "parts": len(parts),
        "elements": len(elements),
        "vertices": sum(len(element["vertices"]) for element in elements),
        "triangles": sum(len(element["faces"]) for element in elements),
    }


def convert(parts_path: Path, output_dir: Path, fur_tiles: int = 1) -> dict[str, int]:
    output_dir.mkdir(parents=True, exist_ok=True)
    source = output_dir / "ocelot Minecraft Native Reference-Fitted Mesh Source.bbmodel"
    qa = output_dir / "ocelot Minecraft Native Reference-Fitted Mesh Rig QA.bbmodel"
    mesh = output_dir / "ocelot.skinmesh"
    texture = output_dir / "ocelot.png"
    counts = build_source(parts_path, source, fur_tiles)
    bones_source = json.loads(source.read_text(encoding="utf-8"))
    bones = _bones(json.loads(parts_path.read_text(encoding="utf-8")))
    rig = load_rigid_cuboid_bbmodel(
        source,
        "ocelot_reference_fitted",
        bones,
        lambda _center: (_ for _ in ()).throw(ValueError("all reference mesh parts require rig_bone")),
    )
    mesh.write_bytes(encode_umskin1(rig))
    texture.write_bytes(embedded_texture(source))
    build_grouped_bbmodel(
        source,
        qa,
        bones,
        lambda _center: (_ for _ in ()).throw(ValueError("all reference mesh parts require rig_bone")),
        project_name="ocelot Minecraft Native Reference-Fitted Mesh Rig QA",
    )
    counts.update({"bones": len(rig.bone_names), "runtime_vertices": len(rig.positions),
                   "runtime_triangles": len(rig.triangles)})
    # Keep the canonical paths explicit; no runtime tree is touched by this
    # isolated candidate.
    (output_dir / "model").mkdir(exist_ok=True)
    (output_dir / "rig").mkdir(exist_ok=True)
    (output_dir / "surface").mkdir(exist_ok=True)
    (output_dir / "model" / "ocelot-native-reference-fitted-source.bbmodel").write_text(
        source.read_text(encoding="utf-8"), encoding="utf-8")
    (output_dir / "rig" / "ocelot-native-reference-fitted-rig-qa.bbmodel").write_text(
        qa.read_text(encoding="utf-8"), encoding="utf-8")
    (output_dir / "rig" / "ocelot.skinmesh").write_bytes(mesh.read_bytes())
    (output_dir / "surface" / "ocelot.png").write_bytes(texture.read_bytes())
    return counts


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--parts", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--fur-tiles", type=int, default=1,
                        help="repeat the local fur swatch within the 96px fur atlas region")
    args = parser.parse_args()
    counts = convert(args.parts, args.output_dir, args.fur_tiles)
    print("NATIVE_REFERENCE_MESH_WRITTEN", json.dumps(counts, sort_keys=True))


if __name__ == "__main__":
    main()
