"""Build the high-detail rigid Minecraft-native UMR axolotl V2.

The source follows the approved V5 multiview: broad but deep head on +Z,
six external gills, a shaped torso, four three-link legs and a tapered tail.
Every cuboid belongs to exactly one bone, so animation cannot stretch it.
"""

from __future__ import annotations

import argparse
import base64
import json
from pathlib import Path
import struct
import uuid
import zlib

if __package__ in (None, ""):
    import sys
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from tools.mob_tripo.rigid_cuboid_runtime import (
    build_grouped_bbmodel, embedded_texture, load_rigid_cuboid_bbmodel,
)
from tools.mob_tripo.weighted_runtime import encode_umskin1


AXOLOTL_BONES: tuple[tuple[str, str | None, tuple[float, float, float]], ...] = (
    ("root", None, (0.0, 24.0, 0.0)),
    ("body", "root", (0.0, 18.0, 0.0)),
    ("head", "body", (0.0, 18.0, 4.8)),
    ("gill_upper_left", "head", (-4.0, 17.0, 5.6)),
    ("gill_middle_left", "head", (-4.0, 18.0, 5.7)),
    ("gill_lower_left", "head", (-4.0, 19.0, 5.6)),
    ("gill_upper_right", "head", (4.0, 17.0, 5.6)),
    ("gill_middle_right", "head", (4.0, 18.0, 5.7)),
    ("gill_lower_right", "head", (4.0, 19.0, 5.6)),
    ("tail_base", "body", (0.0, 18.0, -4.2)),
    ("tail_mid", "tail_base", (0.0, 18.2, -8.0)),
    ("tail_tip", "tail_mid", (0.0, 18.5, -11.5)),
    ("front_upper_left", "body", (-3.0, 19.0, 2.5)),
    ("front_lower_left", "front_upper_left", (-4.0, 21.0, 2.8)),
    ("front_paw_left", "front_lower_left", (-4.25, 22.8, 3.2)),
    ("front_upper_right", "body", (3.0, 19.0, 2.5)),
    ("front_lower_right", "front_upper_right", (4.0, 21.0, 2.8)),
    ("front_paw_right", "front_lower_right", (4.25, 22.8, 3.2)),
    ("rear_upper_left", "body", (-2.8, 19.0, -2.8)),
    ("rear_lower_left", "rear_upper_left", (-3.8, 21.0, -2.5)),
    ("rear_paw_left", "rear_lower_left", (-4.0, 22.8, -2.0)),
    ("rear_upper_right", "body", (2.8, 19.0, -2.8)),
    ("rear_lower_right", "rear_upper_right", (3.8, 21.0, -2.5)),
    ("rear_paw_right", "rear_lower_right", (4.0, 22.8, -2.0)),
)

PALETTE = (
    (12, 67, 79, 255), (17, 94, 108, 255), (8, 43, 59, 255),
    (27, 128, 139, 255), (41, 183, 190, 255), (84, 236, 235, 255),
    (53, 34, 102, 255), (84, 53, 150, 255), (119, 78, 186, 255),
    (163, 115, 220, 255), (10, 21, 32, 255), (3, 13, 19, 255),
    (211, 255, 248, 255), (24, 109, 119, 255), (22, 76, 105, 255),
    (35, 145, 159, 255), (66, 205, 209, 255), (104, 63, 167, 255),
    (45, 27, 82, 255), (138, 93, 201, 255), (18, 84, 93, 255),
    (25, 118, 132, 255), (75, 221, 222, 255), (177, 129, 226, 255),
)


def _png_palette() -> bytes:
    rows = bytearray()
    for y in range(64):
        rows.append(0)
        for x in range(64):
            index = (y // 8) * 8 + x // 8
            rows.extend(PALETTE[index] if index < len(PALETTE) else (0, 0, 0, 0))

    def chunk(kind: bytes, data: bytes) -> bytes:
        return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data))

    return (b"\x89PNG\r\n\x1a\n"
            + chunk(b"IHDR", struct.pack(">IIBBBBB", 64, 64, 8, 6, 0, 0, 0))
            + chunk(b"IDAT", zlib.compress(bytes(rows), 9)) + chunk(b"IEND", b""))


def _uv(color: int) -> list[int]:
    return [(color % 8) * 8 + 2, (color // 8) * 8 + 2,
            (color % 8) * 8 + 6, (color // 8) * 8 + 6]


def build_source(path: Path) -> None:
    elements: list[dict] = []
    namespace = uuid.UUID("8de7866d-5744-4d2c-af1b-6b3b8044c8de")

    def cube(name: str, bone: str, lower, upper, color: int) -> None:
        elements.append({
            "name": name, "type": "cube", "uuid": str(uuid.uuid5(namespace, name)),
            "from": list(lower), "to": list(upper), "inflate": 0.0,
            "autouv": 0, "color": color % 8, "rig_bone": bone,
            "faces": {face: {"uv": _uv(color), "texture": 0} for face in
                      ("north", "east", "south", "west", "up", "down")},
        })

    # Layered body and rounded, non-flattened head; authored front is +Z.
    cube("body_core", "body", (-3.35, 3.6, -4.5), (3.35, 9.0, 4.6), 0)
    cube("body_back", "body", (-2.85, 8.8, -4.1), (2.85, 9.65, 4.2), 3)
    cube("body_belly", "body", (-2.8, 2.95, -3.8), (2.8, 4.0, 3.9), 14)
    cube("shoulder_left", "body", (-3.85, 3.45, 1.2), (-2.8, 8.65, 4.25), 13)
    cube("shoulder_right", "body", (2.8, 3.45, 1.2), (3.85, 8.65, 4.25), 13)
    cube("haunch_left", "body", (-3.7, 3.3, -4.2), (-2.7, 8.7, -1.4), 2)
    cube("haunch_right", "body", (2.7, 3.3, -4.2), (3.7, 8.7, -1.4), 2)
    cube("head_core", "head", (-4.4, 3.25, 4.15), (4.4, 9.15, 8.95), 1)
    cube("head_crown", "head", (-3.9, 8.9, 4.45), (3.9, 9.85, 8.55), 3)
    cube("head_cheek_left", "head", (-4.75, 3.6, 5.0), (-3.65, 7.4, 8.8), 0)
    cube("head_cheek_right", "head", (3.65, 3.6, 5.0), (4.75, 7.4, 8.8), 0)
    cube("muzzle", "head", (-2.65, 3.15, 8.75), (2.65, 6.15, 10.05), 14)
    cube("chin", "head", (-2.1, 2.75, 8.35), (2.1, 3.55, 9.9), 2)
    cube("mouth", "head", (-1.65, 4.05, 10.0), (1.65, 4.42, 10.18), 11)
    cube("nostril_left", "head", (-1.45, 5.0, 10.03), (-0.9, 5.45, 10.22), 10)
    cube("nostril_right", "head", (0.9, 5.0, 10.03), (1.45, 5.45, 10.22), 10)
    for side, x0, x1 in (("left", -3.25, -1.95), ("right", 1.95, 3.25)):
        cube(f"eye_{side}", "head", (x0, 6.25, 8.91), (x1, 7.55, 9.13), 5)
        cube(f"pupil_{side}", "head", (x0 + 0.47, 6.37, 9.08), (x0 + 0.78, 7.42, 9.25), 10)
        cube(f"eye_glint_{side}", "head", (x0 + 0.5, 7.12, 9.22), (x0 + 0.67, 7.34, 9.31), 12)
        cube(f"brow_{side}", "head", (x0 - 0.18, 7.7, 8.92), (x1 + 0.18, 8.18, 9.14), 2)
    cube("forehead_ridge", "head", (-0.42, 7.65, 8.88), (0.42, 9.65, 9.1), 4)

    # Six complete external gill branches, each with a dark stem and cyan fronds.
    gills = (("upper", 8.1, 5.7, 1.55), ("middle", 6.35, 6.0, 0.0), ("lower", 4.55, 5.7, -1.45))
    for side, sign in (("left", -1), ("right", 1)):
        for tier, y, z, slope in gills:
            bone = f"gill_{tier}_{side}"
            inner, outer = sign * 4.05, sign * 7.6
            lo, hi = min(inner, outer), max(inner, outer)
            cube(f"gill_{tier}_{side}_stem", bone, (lo, y - 0.38, z - 0.48), (hi, y + 0.38, z + 0.48), 7)
            for index in range(4):
                x = inner + sign * (0.65 + index * 0.82)
                cube(f"gill_{tier}_{side}_frond_{index}", bone,
                     (min(x, x + sign * 0.5), y + index * slope * 0.22, z - 0.35),
                     (max(x, x + sign * 0.5), y + 0.72 + index * slope * 0.22, z + 0.45),
                     9 if index < 2 else 5)
            cube(f"gill_{tier}_{side}_tip", bone,
                 (min(outer, outer + sign * 0.55), y + slope * 0.72 - 0.15, z - 0.28),
                 (max(outer, outer + sign * 0.55), y + slope * 0.72 + 0.65, z + 0.35), 22)

    # Four complete overlapping three-link legs, with broad webbed paws and toes.
    for region, z in (("front", 2.7), ("rear", -2.7)):
        for side, sign in (("left", -1), ("right", 1)):
            upper, lower, paw = (f"{region}_upper_{side}", f"{region}_lower_{side}", f"{region}_paw_{side}")
            x = sign * (3.15 if region == "front" else 3.0)
            cube(f"{region}_{side}_upper", upper, (x - 0.95, 2.65, z - 1.05), (x + 0.95, 5.55, z + 1.05), 0)
            lower_x = x + sign * 0.72
            cube(f"{region}_{side}_lower", lower, (lower_x - 0.78, 0.95, z - 0.82), (lower_x + 0.78, 3.15, z + 0.82), 13)
            paw_x = x + sign * 1.0
            cube(f"{region}_{side}_paw", paw, (paw_x - 1.18, 0.18, z - 0.95), (paw_x + 1.18, 1.35, z + 1.45), 1)
            for toe in range(3):
                tx = paw_x + (toe - 1) * 0.72
                cube(f"{region}_{side}_toe_{toe}", paw, (tx - 0.27, 0.2, z + 1.3), (tx + 0.27, 0.72, z + 1.92), 9)

    # Three overlapping tail bones create a thick-to-thin swimming silhouette.
    cube("tail_base", "tail_base", (-3.05, 3.35, -8.1), (3.05, 8.75, -3.8), 0)
    cube("tail_mid", "tail_mid", (-2.35, 3.55, -11.7), (2.35, 8.35, -7.65), 14)
    cube("tail_tip", "tail_tip", (-1.55, 4.05, -15.05), (1.55, 7.75, -11.25), 2)
    for index, (bone, z, width, y) in enumerate((("tail_base", -5.2, 2.75, 8.75), ("tail_base", -7.0, 2.55, 8.7),
                                                 ("tail_mid", -8.7, 2.15, 8.3), ("tail_mid", -10.4, 1.85, 8.15),
                                                 ("tail_tip", -12.1, 1.4, 7.7), ("tail_tip", -13.7, 0.95, 7.35))):
        cube(f"tail_fin_{index}", bone, (-width, y, z - 0.35), (width, y + 0.62, z + 0.65), 4 if index % 2 == 0 else 8)

    # Broken bioluminescent markings add detail without creating floating bones.
    for row, y in enumerate((5.0, 6.65, 8.15)):
        for column, z in enumerate((-3.7, -1.7, 0.3, 2.25, 4.0)):
            x = -3.43 if (row + column) % 2 == 0 else 3.43
            cube(f"body_mark_{row}_{column}", "body", (x - 0.08, y, z), (x + 0.08, y + 0.52, z + 0.82), 4 if column % 2 else 16)
    for index, z in enumerate((-3.4, -1.7, 0.0, 1.7, 3.35)):
        cube(f"dorsal_mark_{index}", "body", (-0.38, 9.58, z), (0.38, 9.82, z + 0.72), 5 if index == 2 else 4)
    for index, z in enumerate((-6.2, -8.5, -10.5, -12.4, -13.8)):
        bone = "tail_base" if z > -7.7 else ("tail_mid" if z > -11.4 else "tail_tip")
        width = max(0.55, 2.7 - index * 0.47)
        cube(f"tail_band_{index}", bone, (-width, 5.0, z), (width, 7.4, z + 0.38), 8 if index % 2 else 4)

    # Small attached plates break up large flat colour fields on the crown and
    # flanks. They are shallow enough to read as pixel-art scales, not spikes.
    for row, x in enumerate((-3.1, -1.55, 0.0, 1.55, 3.1)):
        for column, z in enumerate((5.0, 6.35, 7.7, 8.35)):
            color = (3, 4, 15, 5)[(row + column) % 4]
            cube(f"crown_scale_{row}_{column}", "head",
                 (x - 0.42, 9.78, z - 0.38), (x + 0.42, 9.94, z + 0.38), color)
    for side, sign in (("left", -1), ("right", 1)):
        surface = sign * 3.36
        for index, (y, z) in enumerate(((4.25, -2.8), (5.45, -1.8), (6.7, -0.8),
                                        (7.75, 0.25), (5.0, 1.4), (6.2, 2.45),
                                        (7.35, 3.35), (4.2, 3.8))):
            cube(f"flank_scale_{side}_{index}", "body",
                 (min(surface, surface + sign * 0.13), y, z),
                 (max(surface, surface + sign * 0.13), y + 0.48, z + 0.7),
                 16 if index % 3 == 0 else (4 if index % 2 else 7))

    texture = base64.b64encode(_png_palette()).decode("ascii")
    document = {
        "meta": {"format_version": "4.10", "model_format": "free", "box_uv": False},
        "name": "axolotl Minecraft Native V2", "model_identifier": "geometry.umr_axolotl_v2",
        "resolution": {"width": 64, "height": 64}, "elements": elements,
        "outliner": [element["uuid"] for element in elements],
        "textures": [{"path": "axolotl.png", "name": "axolotl.png", "folder": "",
                      "namespace": "", "id": "0", "particle": False, "render_mode": "default",
                      "visible": True, "mode": "bitmap", "saved": True,
                      "uuid": str(uuid.uuid5(namespace, "texture")),
                      "source": "data:image/png;base64," + texture}],
    }
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(document, separators=(",", ":")), encoding="utf-8")


def classify_from_metadata(_center) -> str:
    raise ValueError("Every Minecraft-native axolotl cube must declare rig_bone")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output_dir", type=Path)
    args = parser.parse_args()
    source = args.output_dir / "axolotl Minecraft Native V2 Source.bbmodel"
    qa = args.output_dir / "axolotl Minecraft Native V2 Rigid Rig QA.bbmodel"
    mesh = args.output_dir / "axolotl.skinmesh"
    texture = args.output_dir / "axolotl.png"
    build_source(source)
    rig = load_rigid_cuboid_bbmodel(source, "axolotl", AXOLOTL_BONES, classify_from_metadata)
    mesh.write_bytes(encode_umskin1(rig))
    texture.write_bytes(embedded_texture(source))
    build_grouped_bbmodel(source, qa, AXOLOTL_BONES, classify_from_metadata,
                          project_name="axolotl Minecraft Native V2 Rigid Rig QA")
    print(f"WROTE {mesh} bones={len(rig.bone_names)} vertices={len(rig.positions)} triangles={len(rig.triangles)}")


if __name__ == "__main__":
    main()
