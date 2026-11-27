"""Build the reviewed Minecraft-native UMR ocelot cuboid source and runtime rig.

The model intentionally uses rigid, separated components. No vertex belongs to
two bones, so locomotion, pouncing, scratching, jaw motion, ear flicks and tail
motion cannot stretch the surface. Its authored forward direction is -Z.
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
    build_grouped_bbmodel,
    embedded_texture,
    load_rigid_cuboid_bbmodel,
)
from tools.mob_tripo.weighted_runtime import encode_umskin1


# Authored alongside the source cubes in Blockbench's Y-up frame.
OCELOT_SOURCE_BONES: tuple[tuple[str, str | None, tuple[float, float, float]], ...] = (
    ("root", None, (0.0, 0.0, 0.0)),
    ("pelvis", "root", (0.0, 14.4, 5.7)),
    ("spine_mid", "pelvis", (0.0, 14.8, 0.8)),
    ("chest", "spine_mid", (0.0, 14.5, -4.7)),
    ("neck", "chest", (0.0, 13.7, -8.4)),
    ("head", "neck", (0.0, 13.0, -11.0)),
    ("jaw", "head", (0.0, 11.0, -14.4)),
    ("ear_left", "head", (-1.8, 16.0, -11.6)),
    ("ear_right", "head", (1.8, 16.0, -11.6)),
    ("front_upper_left", "chest", (-2.9, 10.0, -5.5)),
    ("front_lower_left", "front_upper_left", (-2.9, 5.8, -5.7)),
    ("front_paw_left", "front_lower_left", (-2.9, 2.65, -6.25)),
    ("front_upper_right", "chest", (2.9, 10.0, -5.5)),
    ("front_lower_right", "front_upper_right", (2.9, 5.8, -5.7)),
    ("front_paw_right", "front_lower_right", (2.9, 2.65, -6.25)),
    ("hind_thigh_left", "pelvis", (-2.9, 10.0, 5.6)),
    ("hind_shin_left", "hind_thigh_left", (-2.9, 5.7, 5.0)),
    ("hind_paw_left", "hind_shin_left", (-2.9, 2.65, 4.2)),
    ("hind_thigh_right", "pelvis", (2.9, 10.0, 5.6)),
    ("hind_shin_right", "hind_thigh_right", (2.9, 5.7, 5.0)),
    ("hind_paw_right", "hind_shin_right", (2.9, 2.65, 4.2)),
    ("tail_base", "pelvis", (0.0, 13.8, 8.0)),
    ("tail_mid", "tail_base", (0.0, 13.2, 10.6)),
    ("tail_curve", "tail_mid", (0.0, 12.4, 13.1)),
    ("tail_tip", "tail_curve", (0.0, 12.7, 15.7)),
    ("tail_tip_end", "tail_tip", (0.0, 13.2, 18.1)),
)

# The shared exporter and grouped review writer accept runtime Y-down pivots.
# Reflect exactly once, just as cube positions are reflected during export.
OCELOT_BONES = tuple(
    (name, parent, (x, 24.0 - y, z))
    for name, parent, (x, y, z) in OCELOT_SOURCE_BONES
)

PALETTE = (
    (205, 116, 23, 255),   # 0 amber
    (245, 168, 45, 255),   # 1 sunlit amber
    (151, 73, 15, 255),    # 2 warm shadow
    (52, 30, 17, 255),     # 3 rosette outline
    (229, 201, 143, 255),  # 4 cream
    (116, 174, 58, 255),   # 5 green eye
    (197, 92, 80, 255),    # 6 nose
    (24, 20, 17, 255),     # 7 pupil / tail tip
    (255, 239, 196, 255),  # 8 whisker
    (250, 224, 164, 255),  # 9 cream light
    (224, 137, 31, 255),   # 10 amber midtone
    (105, 49, 15, 255),    # 11 deep amber
    (176, 89, 78, 255),    # 12 inner ear
    (211, 244, 154, 255),  # 13 eye glint
    (92, 52, 25, 255),     # 14 rosette centre
    (184, 151, 99, 255),   # 15 cream shadow
    (73, 39, 20, 255),     # 16 facial stripe
    (232, 155, 54, 255),   # 17 golden fur highlight
    (190, 101, 25, 255),   # 18 muted ochre
    (136, 72, 29, 255),    # 19 soft rosette brown
    (239, 190, 91, 255),   # 20 warm fur light
    (82, 45, 28, 255),     # 21 deep fur edge
    (214, 183, 125, 255),  # 22 belly midtone
    (37, 25, 19, 255),     # 23 near-black marking
)


def _png_palette() -> bytes:
    width = height = 64
    rows = bytearray()
    for y in range(height):
        rows.append(0)
        for x in range(width):
            tile_x, tile_y = x // 8, y // 8
            index = tile_y * 8 + tile_x
            rows.extend(PALETTE[index] if index < len(PALETTE) else (0, 0, 0, 0))

    def chunk(kind: bytes, data: bytes) -> bytes:
        return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data))

    return (b"\x89PNG\r\n\x1a\n"
            + chunk(b"IHDR", struct.pack(">IIBBBBB", width, height, 8, 6, 0, 0, 0))
            + chunk(b"IDAT", zlib.compress(bytes(rows), 9))
            + chunk(b"IEND", b""))


def _uv(color: int) -> list[int]:
    x, y = (color % 8) * 8, (color // 8) * 8
    return [x + 2, y + 2, x + 6, y + 6]


FACE_SHADING = {
    0: {"north": 1, "south": 0, "east": 10, "west": 2, "up": 17, "down": 11},
    1: {"north": 17, "south": 10, "east": 1, "west": 0, "up": 9, "down": 2},
    2: {"north": 10, "south": 2, "east": 0, "west": 11, "up": 1, "down": 3},
    4: {"north": 9, "south": 4, "east": 4, "west": 15, "up": 8, "down": 15},
}


def build_source(path: Path) -> None:
    elements: list[dict] = []
    namespace = uuid.UUID("4d0a45d6-5f87-48e0-9c88-0c2b94032df2")

    def cube(name: str, bone: str, lower, upper, color: int, *, inflate: float = 0.0,
             face_colors: dict[str, int] | None = None) -> None:
        element_uuid = str(uuid.uuid5(namespace, name))
        shades = FACE_SHADING.get(color, {}) | (face_colors or {})
        elements.append({
            "name": name, "type": "cube", "uuid": element_uuid,
            "from": list(lower), "to": list(upper), "inflate": inflate,
            "autouv": 0, "color": color % 8, "rig_bone": bone,
            "faces": {face: {"uv": _uv(shades.get(face, color)), "texture": 0} for face in
                      ("north", "east", "south", "west", "up", "down")},
        })

    # Core silhouette. Front is unambiguously the negative-Z head end.
    # Four overlapping-but-independently-owned torso masses create a feline
    # chest -> waist -> haunch rhythm instead of one straight rectangular box.
    cube("body", "spine_mid", (-2.75, 10.0, -2.9), (2.75, 14.65, 3.2), 0)
    cube("chest_mass", "chest", (-3.9, 9.1, -7.6), (3.9, 15.35, -2.65), 10)
    cube("ribcage_mass", "spine_mid", (-3.35, 9.65, -3.0), (3.35, 15.05, 2.8), 0)
    cube("waist_mass", "spine_mid", (-2.75, 10.15, 2.6), (2.75, 14.55, 4.75), 18)
    cube("pelvis_mass", "pelvis", (-3.55, 9.25, 4.5), (3.55, 15.15, 8.25), 10)
    cube("back_chest", "chest", (-3.15, 15.3, -7.0), (3.15, 16.05, -2.65), 20)
    cube("back_ribcage", "spine_mid", (-2.9, 15.0, -2.8), (2.9, 15.7, 2.7), 17)
    cube("back_waist", "spine_mid", (-2.35, 14.5, 2.7), (2.35, 15.2, 4.8), 1)
    cube("back_pelvis", "pelvis", (-3.0, 15.1, 4.6), (3.0, 15.75, 7.9), 20)
    cube("shoulder_left", "chest", (-4.25, 9.0, -7.2), (-3.35, 14.9, -3.25), 2)
    cube("shoulder_right", "chest", (3.35, 9.0, -7.2), (4.25, 14.9, -3.25), 2)
    cube("shoulder_blade_left", "chest", (-3.7, 13.65, -6.8), (-2.55, 15.75, -3.4), 18)
    cube("shoulder_blade_right", "chest", (2.55, 13.65, -6.8), (3.7, 15.75, -3.4), 18)
    cube("haunch_left", "pelvis", (-4.15, 8.85, 4.65), (-3.25, 14.95, 7.9), 2)
    cube("haunch_right", "pelvis", (3.25, 8.85, 4.65), (4.15, 14.95, 7.9), 2)
    cube("hip_cap_left", "pelvis", (-3.8, 13.6, 5.0), (-2.65, 15.65, 8.0), 18)
    cube("hip_cap_right", "pelvis", (2.65, 13.6, 5.0), (3.8, 15.65, 8.0), 18)
    cube("belly_front", "chest", (-2.75, 8.55, -6.8), (2.75, 9.55, -2.65), 9)
    cube("belly_mid", "spine_mid", (-2.65, 8.9, -2.7), (2.65, 9.85, 3.0), 4)
    cube("belly_rear", "pelvis", (-2.85, 8.45, 3.0), (2.85, 9.5, 7.55), 22)
    cube("chest_ruff_centre", "chest", (-1.25, 8.0, -7.92), (1.25, 11.45, -7.52), 9)
    cube("chest_ruff_left", "chest", (-3.25, 8.45, -7.88), (-1.15, 10.85, -7.5), 4)
    cube("chest_ruff_right", "chest", (1.15, 8.45, -7.88), (3.25, 10.85, -7.5), 4)
    cube("neck", "neck", (-2.15, 10.2, -11.15), (2.15, 15.8, -7.35), 18)
    cube("neck_top", "neck", (-1.85, 15.65, -10.7), (1.85, 16.3, -7.65), 20)
    cube("neck_ruff_left", "neck", (-2.6, 9.9, -10.65), (-2.1, 13.4, -7.8), 4)
    cube("neck_ruff_right", "neck", (2.1, 9.9, -10.65), (2.6, 13.4, -7.8), 4)
    cube("head", "head", (-2.4, 11.15, -15.25), (2.4, 15.65, -10.5), 0)
    cube("brow_mass", "head", (-2.3, 14.0, -15.55), (2.3, 15.75, -11.0), 20)
    cube("cheek_left", "head", (-2.65, 11.0, -14.7), (-1.05, 13.35, -11.0), 10)
    cube("cheek_right", "head", (1.05, 11.0, -14.7), (2.65, 13.35, -11.0), 10)
    cube("muzzle_left", "head", (-1.95, 10.25, -16.7), (-0.1, 12.25, -14.6), 4)
    cube("muzzle_right", "head", (0.1, 10.25, -16.7), (1.95, 12.25, -14.6), 4)
    cube("nose_bridge", "head", (-0.55, 11.8, -16.1), (0.55, 13.8, -15.15), 17)
    cube("nose", "head", (-0.72, 11.05, -17.0), (0.72, 12.15, -16.58), 6)
    cube("jaw", "jaw", (-1.65, 9.35, -16.45), (1.65, 10.2, -14.55), 15)
    cube("chin", "jaw", (-1.18, 8.95, -16.25), (1.18, 9.4, -14.7), 9)

    # Eyes and face markings sit on the actual front face.
    for side, x0, x1 in (("left", -1.88, -0.72), ("right", 0.72, 1.88)):
        cube(f"eye_{side}", "head", (x0, 12.82, -15.63), (x1, 13.68, -15.48), 5)
        pupil_x0 = x0 + (x1 - x0) * 0.45
        cube(f"pupil_{side}", "head", (pupil_x0, 12.88, -15.72),
             (pupil_x0 + 0.24, 13.62, -15.61), 7)
        cube(f"eye_glint_{side}", "head", (pupil_x0 + 0.03, 13.36, -15.76),
             (pupil_x0 + 0.14, 13.54, -15.68), 13)
    cube("brow_left", "head", (-2.15, 13.98, -15.65), (-0.55, 14.38, -15.46), 16)
    cube("brow_right", "head", (0.55, 13.98, -15.65), (2.15, 14.38, -15.46), 16)
    cube("forehead_stripe", "head", (-0.3, 13.85, -15.69), (0.3, 15.62, -15.5), 23)
    cube("forehead_stripe_left", "head", (-1.18, 14.55, -15.67), (-0.68, 15.5, -15.48), 19)
    cube("forehead_stripe_right", "head", (0.68, 14.55, -15.67), (1.18, 15.5, -15.48), 19)
    cube("cheek_mark_left", "head", (-2.7, 11.25, -14.65), (-2.56, 12.55, -11.4), 3)
    cube("cheek_mark_right", "head", (2.56, 11.25, -14.65), (2.7, 12.55, -11.4), 3)
    for side, sign in (("left", -1), ("right", 1)):
        for index, y in enumerate((9.2, 10.0, 10.8)):
            inner = sign * 1.75
            outer = sign * (4.15 + index * 0.22)
            cube(f"whisker_{side}_{index}", "head",
                 (min(inner, outer), y + 0.45, -17.02),
                 (max(inner, outer), y + 0.58, -16.82), 8)

    # Ears are independent complete rigid parts, including their inner colour.
    for side, sign in (("left", -1), ("right", 1)):
        x0, x1 = (sign * 2.55, sign * 1.0) if sign < 0 else (sign * 1.0, sign * 2.55)
        lo, hi = min(x0, x1), max(x0, x1)
        inward = 0.25 if sign < 0 else -0.25
        cube(f"ear_{side}_base", f"ear_{side}", (lo, 15.45, -12.95), (hi, 16.35, -10.65), 3)
        cube(f"ear_{side}_middle", f"ear_{side}",
             (lo + 0.26, 16.35, -12.75), (hi - 0.26, 17.3, -10.82), 16)
        centre = (lo + hi) * 0.5 + inward
        cube(f"ear_{side}_tip", f"ear_{side}",
             (centre - 0.34, 17.3, -12.35), (centre + 0.34, 18.05, -10.98), 7)
        cube(f"ear_{side}_inner", f"ear_{side}", (lo + 0.36, 15.7, -13.04),
             (hi - 0.36, 17.0, -12.88), 12)
        cube(f"ear_{side}_rim", f"ear_{side}", (lo + 0.14, 15.62, -13.1),
             (lo + 0.34, 16.9, -12.93), 9)

    # Four rigid three-link legs. Neighbouring links overlap around their pivots:
    # they remain independently animatable without opening visible air gaps when
    # a knee, ankle or shoulder rotates.
    legs = (
        ("front", "left", -2.65, -6.0), ("front", "right", 2.65, -6.0),
        ("hind", "left", -2.75, 5.5), ("hind", "right", 2.75, 5.5),
    )
    for region, side, x, z in legs:
        upper = f"front_upper_{side}" if region == "front" else f"hind_thigh_{side}"
        lower = f"front_lower_{side}" if region == "front" else f"hind_shin_{side}"
        paw = f"front_paw_{side}" if region == "front" else f"hind_paw_{side}"
        upper_width = 1.42 if region == "hind" else 1.18
        upper_depth = 2.85 if region == "hind" else 2.55
        cube(f"{region}_{side}_upper", upper,
             (x - upper_width, 5.35, z - upper_depth / 2),
             (x + upper_width, 9.85, z + upper_depth / 2), 0)
        lower_z = z - (0.3 if region == "front" else 1.25)
        paw_z = z - (0.75 if region == "front" else 1.8)
        cube(f"{region}_{side}_lower", lower,
             (x - 0.76, 2.2, lower_z - 0.78), (x + 0.76, 6.15, lower_z + 0.78), 10)
        paw_width = 1.18 if region == "hind" else 1.28
        cube(f"{region}_{side}_paw", paw,
             (x - paw_width, 0.2, paw_z - 1.72), (x + paw_width, 3.0, paw_z + 1.05), 4)
        for toe_index, (toe_x0, toe_x1) in enumerate(((-1.08, -0.38), (-0.32, 0.32), (0.38, 1.08))):
            cube(f"{region}_{side}_toe_{toe_index}", paw,
                 (x + toe_x0, 0.25, paw_z - 2.02), (x + toe_x1, 1.25, paw_z - 1.78), 8)
            cube(f"{region}_{side}_claw_{toe_index}", paw,
                 (x + toe_x0 + 0.18, 0.28, paw_z - 2.18),
                 (x + toe_x1 - 0.18, 0.72, paw_z - 2.0), 15)
        cube(f"{region}_{side}_ankle_spot", lower, (x - 0.9, 3.35, z - 0.96),
             (x + 0.9, 4.05, z + 0.96), 3)
        cube(f"{region}_{side}_knee_cap", upper, (x - 0.82, 5.72, z - 1.5),
             (x + 0.82, 6.3, z - 0.95), 17)
        for mark_index, y in enumerate((6.55, 8.05)):
            outside = x - upper_width - 0.06 if side == "left" else x + upper_width - 0.04
            cube(f"{region}_{side}_leg_mark_{mark_index}", upper,
                 (outside, y, z - 0.65), (outside + 0.1, y + 0.72, z + 0.15), 19)

    # Five complete rigid links form a readable S-curve without bending cubes.
    tail_links = (
        ("tail_base", "tail_base", (-1.18, 10.7, 7.85), (1.18, 13.0, 10.45), 0),
        ("tail_mid", "tail_mid", (-1.08, 11.45, 10.35), (1.08, 13.55, 13.0), 10),
        ("tail_curve", "tail_curve", (-0.98, 12.05, 12.9), (0.98, 14.0, 15.55), 1),
        ("tail_tip", "tail_tip", (-0.88, 12.45, 15.45), (0.88, 14.2, 18.0), 18),
        ("tail_tip_end", "tail_tip_end", (-0.76, 12.55, 17.9), (0.76, 14.1, 20.35), 7),
    )
    for name, bone, lower, upper, color in tail_links:
        cube(name, bone, lower, upper, color)
    for index, (bone, z, y) in enumerate((
        ("tail_base", 9.45, 11.0), ("tail_mid", 11.95, 11.75),
        ("tail_curve", 14.5, 12.35), ("tail_tip", 17.0, 12.7),
        ("tail_tip_end", 19.15, 12.75),
    )):
        radius = 1.2 - index * 0.1
        cube(f"tail_ring_{index}", bone, (-radius, y, z), (radius, y + 1.75, z + 0.42), 3)

    # Rosette tiles are attached to their anatomical parent, never floating bones.
    spots: list[tuple[float, float, float, str]] = []
    for side_x in (-1.0, 1.0):
        for row, y in enumerate((10.35, 12.1, 13.85)):
            for column, z in enumerate((-6.3, -4.25, -2.15, 0.0, 2.15, 4.45, 6.45)):
                bone = "chest" if z < -2.7 else ("pelvis" if z > 4.25 else "spine_mid")
                surface = (3.94 if z < -2.7 else (3.59 if z > 4.25 else
                           (2.79 if z > 2.4 else 3.39))) * side_x
                spots.append((surface, y + ((column + row) % 2) * 0.28, z, bone))
    for i, (x, y, z, bone) in enumerate(spots):
        thickness = 0.12
        inner_x = x - thickness if x > 0 else x
        outer_x = x if x > 0 else x + thickness
        cube(f"rosette_{i}_upper", bone,
             (inner_x, y + 0.72, z + 0.08), (outer_x, y + 1.22, z + 1.18), 3)
        cube(f"rosette_{i}_lower", bone,
             (inner_x, y, z + 0.18), (outer_x, y + 0.48, z + 1.08), 3)
        cube(f"rosette_{i}_centre", bone,
             (inner_x - 0.015, y + 0.42, z + 0.36),
             (outer_x + 0.015, y + 0.82, z + 0.9), 19)

    # Broken dorsal stripes make the long feline silhouette readable from above.
    for index, z in enumerate((-6.2, -4.45, -2.4, -0.25, 1.9, 4.3, 6.25)):
        bone = "chest" if z < -2.7 else ("pelvis" if z > 4.2 else "spine_mid")
        y = 15.72 if bone == "chest" else (15.42 if bone == "pelvis" else 15.37)
        width = 2.5 if bone != "spine_mid" else 2.15
        cube(f"dorsal_stripe_{index}", bone, (-width, y, z), (width, y + 0.18, z + 0.42), 16)

    texture = base64.b64encode(_png_palette()).decode("ascii")
    document = {
        "meta": {"format_version": "4.10", "model_format": "free", "box_uv": False},
        "name": "ocelot Minecraft Native Cuboid Source", "model_identifier": "geometry.umr_ocelot",
        # The tail is a visual appendage, not the centre of body collision.
        "umr_center_bones": [name for name, _, _ in OCELOT_BONES
                             if name != "root" and not name.startswith("tail_")],
        "resolution": {"width": 64, "height": 64}, "elements": elements,
        "outliner": [element["uuid"] for element in elements],
        "textures": [{"path": "ocelot.png", "name": "ocelot.png", "folder": "",
                      "namespace": "", "id": "0", "particle": False,
                      "render_mode": "default", "visible": True, "mode": "bitmap",
                      "saved": True, "uuid": str(uuid.uuid5(namespace, "texture")),
                      "source": "data:image/png;base64," + texture}],
    }
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(document, separators=(",", ":")), encoding="utf-8")


def classify_from_metadata(_center) -> str:
    raise ValueError("Every Minecraft-native ocelot cube must declare rig_bone")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output_dir", type=Path)
    args = parser.parse_args()
    source = args.output_dir / "ocelot Minecraft Native Cuboid Source.bbmodel"
    qa = args.output_dir / "ocelot Minecraft Native Rigid Rig QA Refined.bbmodel"
    mesh = args.output_dir / "ocelot.skinmesh"
    texture = args.output_dir / "ocelot.png"
    build_source(source)
    rig = load_rigid_cuboid_bbmodel(source, "ocelot", OCELOT_BONES, classify_from_metadata)
    mesh.write_bytes(encode_umskin1(rig))
    texture.write_bytes(embedded_texture(source))
    build_grouped_bbmodel(source, qa, OCELOT_BONES, classify_from_metadata,
                          project_name="ocelot Minecraft Native Rigid Rig QA Refined")
    print(f"WROTE {mesh} bones={len(rig.bone_names)} vertices={len(rig.positions)} triangles={len(rig.triangles)}")


if __name__ == "__main__":
    main()
