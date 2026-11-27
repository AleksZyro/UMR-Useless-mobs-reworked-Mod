"""Build an isolated native form candidate from a textured GLB with real UVs.

Unlike the projection-based form experiment, this path keeps the source mesh's
authored UV coordinates and embedded texture.  It still remains a root-rigid
form candidate: animation, gameplay and runtime promotion are deliberately
blocked until the human form gate is passed.
"""

from __future__ import annotations

import argparse
import base64
from io import BytesIO
import hashlib
import json
from pathlib import Path
import sys

import numpy as np
from PIL import Image

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from tools.mob_tripo.glb_to_mesh_bbmodel import (  # noqa: E402
    UUID_NAMESPACE,
    _stable_uuid,
    transformed_positions,
)
from tools.mob_tripo.minecraft_native_ocelot import (  # noqa: E402
    OCELOT_BONES,
    classify_from_metadata,
)
from tools.mob_tripo.rigid_cuboid_runtime import (  # noqa: E402
    build_grouped_bbmodel,
    load_rigid_cuboid_bbmodel,
)
from tools.mob_tripo.weighted_runtime import encode_umskin1  # noqa: E402


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _image_source(image: Image.Image) -> str:
    buffer = BytesIO()
    image.save(buffer, format="PNG", optimize=False, compress_level=9)
    return "data:image/png;base64," + base64.b64encode(buffer.getvalue()).decode("ascii")


def _load_textured_geometry(glb: Path):
    try:
        import trimesh
    except ImportError as exc:  # pragma: no cover - environment-specific
        raise RuntimeError("trimesh is required in the selected local environment") from exc

    scene = trimesh.load(Path(glb), force="scene")
    if len(scene.geometry) != 1:
        raise ValueError(f"Expected one GLB geometry, got {len(scene.geometry)}")
    geometry = next(iter(scene.geometry.values()))
    uv = getattr(geometry.visual, "uv", None)
    material = getattr(geometry.visual, "material", None)
    source_image = getattr(material, "baseColorTexture", None) if material is not None else None
    if uv is None or source_image is None:
        raise ValueError("GLB must contain vertex UVs and an embedded base-color texture")
    if len(geometry.vertices) != len(uv):
        raise ValueError("GLB vertex/UV counts differ")
    return (
        np.asarray(geometry.vertices, dtype=np.float64),
        np.asarray(geometry.faces, dtype=np.int64),
        np.asarray(uv, dtype=np.float64),
        source_image.convert("RGBA"),
    )


def _build_document(
    name: str,
    positions: np.ndarray,
    triangles: np.ndarray,
    uv: np.ndarray,
    image: Image.Image,
    *,
    span: float,
    width_scale: float,
) -> dict:
    positions = transformed_positions(positions, span)
    # Trimesh has already applied the GLB node transform and exposes the same
    # width/up/depth frame as the verified loader's final UMSKIN1 positions.
    # Keep that frame; an additional axis swap would turn profile into front.
    # The source asset's head points toward +Z, while UMR's native ocelot
    # contract defines the front as -Z.  Mirror depth once so the named front
    # capture and the runtime-facing direction agree.
    positions[:, 2] *= -1.0
    positions[:, 0] *= float(width_scale)
    if not np.isfinite(uv).all() or uv.shape != (len(positions), 2):
        raise ValueError("GLB UV array is not finite or does not match vertices")
    uv = np.clip(uv, 0.0, 1.0)
    vertex_ids = [_stable_uuid("glb-uv-vertex", index) for index in range(len(positions))]
    vertices = {
        vertex_ids[index]: [round(float(value), 8) for value in point]
        for index, point in enumerate(positions)
    }
    faces = {}
    for face_index, triangle in enumerate(triangles):
        ids = [vertex_ids[int(index)] for index in triangle]
        # Blockbench uses a top-left image origin; the diagnostic Blender
        # importer inverts V back to the native GLB convention.
        face_uv = {
            vertex_id: [round(float(uv[int(index), 0] * 16.0), 6), round(float((1.0 - uv[int(index), 1]) * 16.0), 6)]
            for vertex_id, index in zip(ids, triangle)
        }
        faces[_stable_uuid("glb-uv-face", face_index)] = {
            "uv": face_uv,
            "texture": 0,
            "vertices": ids,
        }
    element_uuid = _stable_uuid("glb-uv-element", name)
    source = _image_source(image)
    return {
        "meta": {"format_version": "5.0", "model_format": "free", "box_uv": False},
        "name": name,
        "model_identifier": name.lower().replace(" ", "_"),
        "visible_box": [1, 1, 0],
        "variable_placeholders": "",
        "multi_file_ruleset": "",
        "variable_placeholder_buttons": [],
        "timeline_setups": [],
        "unhandled_root_fields": {},
        "resolution": {"width": 16, "height": 16},
        "elements": [{
            "name": name,
            "color": 0,
            "origin": [0, 0, 0],
            "rotation": [0, 0, 0],
            "shading": "flat",
            "export": True,
            "visibility": True,
            "locked": False,
            "render_order": "default",
            "scope": "",
            "allow_mirror_modeling": True,
            "vertices": vertices,
            "faces": faces,
            "type": "mesh",
            "rig_bone": "root",
            "uuid": element_uuid,
        }],
        "groups": [],
        "textures": [{
            "name": "ocelot_source_texture.png",
            "path": "",
            "folder": "",
            "namespace": "",
            "id": "0",
            "group": "",
            "scope": 0,
            "width": image.width,
            "height": image.height,
            "uv_width": 16,
            "uv_height": 16,
            "particle": False,
            "use_as_default": True,
            "layers_enabled": False,
            "sync_to_project": "",
            "file_format": "png",
            "render_mode": "default",
            "render_sides": "auto",
            "wrap_mode": "limited",
            "pbr_channel": "color",
            "fps": 7,
            "frame_time": 1,
            "frame_order_type": "loop",
            "frame_order": "",
            "frame_interpolate": False,
            "visible": True,
            "internal": True,
            "saved": False,
            "uuid": _stable_uuid("glb-uv-texture", name),
            "source": source,
        }],
        "animations": [],
        "outliner": [element_uuid],
    }


def build_candidate(
    output_dir: Path,
    *,
    glb: Path,
    span: float = 24.0,
    width_scale: float = 2.0,
) -> dict[str, int | float | str]:
    output_dir = Path(output_dir)
    if output_dir.exists():
        existing = {path.name for path in output_dir.iterdir()}
        if existing != {"manifest.json"}:
            raise FileExistsError(f"Refusing to overwrite candidate: {output_dir}")
    if not Path(glb).is_file():
        raise FileNotFoundError(glb)
    positions, triangles, uv, image = _load_textured_geometry(Path(glb))
    document = _build_document(
        "Ocelot Native GLB UV Form Candidate",
        positions,
        triangles,
        uv,
        image,
        span=span,
        width_scale=width_scale,
    )

    model_dir = output_dir / "model"
    rig_dir = output_dir / "rig"
    surface_dir = output_dir / "surface"
    model_dir.mkdir(parents=True, exist_ok=True)
    rig_dir.mkdir(parents=True, exist_ok=True)
    surface_dir.mkdir(parents=True, exist_ok=True)
    source_path = model_dir / "ocelot-native-glb-uv-form.bbmodel"
    source_path.write_text(json.dumps(document, separators=(",", ":")), encoding="utf-8")
    image.save(surface_dir / "ocelot.png", format="PNG", optimize=False, compress_level=9)
    image.save(surface_dir / "ocelot-native-glb-uv-form.png", format="PNG", optimize=False, compress_level=9)

    rig = load_rigid_cuboid_bbmodel(source_path, "ocelot", OCELOT_BONES, classify_from_metadata)
    mesh_path = rig_dir / "ocelot.skinmesh"
    descriptive_mesh = rig_dir / "ocelot-native-glb-uv-form.skinmesh"
    encoded = encode_umskin1(rig)
    mesh_path.write_bytes(encoded)
    descriptive_mesh.write_bytes(encoded)
    qa_path = rig_dir / "ocelot-native-glb-uv-form-rig-review.bbmodel"
    build_grouped_bbmodel(
        source_path,
        qa_path,
        OCELOT_BONES,
        classify_from_metadata,
        project_name="Ocelot Native GLB UV Form Candidate – Rig Review",
    )
    stats = {
        "bones": len(rig.bone_names),
        "vertices": len(rig.positions),
        "triangles": len(rig.triangles),
        "mesh_bytes": len(encoded),
        "source_vertices": len(positions),
        "source_triangles": len(triangles),
        "texture_width": image.width,
        "texture_height": image.height,
    }
    (output_dir / "glb-uv-provenance.json").write_text(
        json.dumps({
            "schema": 1,
            "candidate_kind": "native_umskin1_glb_uv_reference_mesh_form",
            "source_glb": Path(glb).as_posix(),
            "source_glb_sha256": _sha256(Path(glb)),
            "span": span,
            "width_scale": width_scale,
            "uv_source": "embedded_glb_vertex_uv",
            "texture_source": "embedded_glb_baseColorTexture",
            "native_mesh_rig_bone": "root",
            "animation_status": "blocked_pending_form_approval_and_part_rig",
            "runtime_promotion": "blocked",
            "stats": stats,
        }, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    print(
        "NATIVE_GLB_UV_FORM_PASS "
        f"vertices={stats['vertices']} triangles={stats['triangles']} "
        f"texture={image.width}x{image.height} mesh_bytes={stats['mesh_bytes']} "
        f"output={output_dir}"
    )
    return {**stats, "candidate": output_dir.as_posix()}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output_dir", type=Path)
    parser.add_argument("--glb", type=Path, required=True)
    parser.add_argument("--span", type=float, default=24.0)
    parser.add_argument("--width-scale", type=float, default=2.0)
    args = parser.parse_args()
    build_candidate(
        args.output_dir,
        glb=args.glb,
        span=args.span,
        width_scale=args.width_scale,
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
