"""Webbed Cave Spider geometry (UMR Blockbench rebuild, phase 1 pilot).

Builds silhouette variants from the arthropod template conventions: model
faces -Z, the model's left side is +X in geo.json, whole-pixel cube sizes,
two-segment legs posed with bone rotations. Rotation signs were measured in\nBlockbench 5.2.2: for a +X (left) leg, a negative geo Z rotation lifts the femur,\na positive one drops the tibia; a positive geo X rotation raises the abdomen rear.

Usage: python tools/blockbench/web_cave_spider.py [--variant A|B|C|all] [--out DIR]
"""
from __future__ import annotations

import argparse
import json
import math
import sys
from dataclasses import dataclass, field
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from make_templates import pack_uvs  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
DEFAULT_OUT = ROOT / "Modelle" / "Blockbench" / "web_cave_spider" / "varianten"

V3 = tuple[float, float, float]


@dataclass
class Bone:
    name: str
    parent: str | None
    pivot: V3
    rotation: V3 = (0, 0, 0)
    cubes: list[tuple[V3, tuple[int, int, int]]] = field(default_factory=list)


@dataclass
class Variant:
    key: str
    label: str
    thorax: tuple[int, int, int]          # width, height, length
    thorax_y: float                        # underside height
    abdomen: tuple[int, int, int]
    abdomen_lift: float                    # extra underside height of the abdomen
    abdomen_tilt: float                    # degrees, positive raises the rear
    femur: tuple[int, int]                 # per pair lengths front..back are scaled
    tibia: int
    femur_lift: float                      # degrees upwards from horizontal
    tibia_drop: float                      # degrees downwards relative to the femur
    leg_yaw: tuple[float, float, float, float]
    raised_front: float = 0.0              # extra lift for the first pair
    spinnerets: bool = False
    web_strands: bool = False
    fangs: int = 2


VARIANTS = {
    "A": Variant("A", "Netzsack", thorax=(7, 5, 7), thorax_y=4, abdomen=(10, 8, 11), abdomen_lift=1,
                 abdomen_tilt=12, femur=(7, 6), tibia=8, femur_lift=38, tibia_drop=95,
                 leg_yaw=(-40, -14, 14, 40)),
    "B": Variant("B", "Lauerjäger", thorax=(8, 4, 7), thorax_y=3, abdomen=(7, 5, 8), abdomen_lift=0,
                 abdomen_tilt=4, femur=(9, 8), tibia=9, femur_lift=22, tibia_drop=80,
                 leg_yaw=(-48, -16, 16, 46), raised_front=30),
    "C": Variant("C", "Spinner", thorax=(7, 5, 7), thorax_y=4, abdomen=(9, 7, 10), abdomen_lift=0.5,
                 abdomen_tilt=20, femur=(8, 7), tibia=8, femur_lift=32, tibia_drop=90,
                 leg_yaw=(-42, -15, 15, 42), spinnerets=True, web_strands=True),
    # Chosen 27.11.2026: A's web sac silhouette + C's spinnerets and strands, lower knees.
    "F": Variant("F", "Final", thorax=(7, 5, 7), thorax_y=4, abdomen=(10, 8, 11), abdomen_lift=1,
                 abdomen_tilt=12, femur=(7, 6), tibia=8, femur_lift=32, tibia_drop=95,
                 leg_yaw=(-40, -14, 14, 40), spinnerets=True, web_strands=True),
}


def build_bones(v: Variant) -> list[Bone]:
    tw, th, tl = v.thorax
    ty = v.thorax_y
    t_front, t_back = -tl / 2, tl / 2
    bones = [Bone("root", None, (0, 0, 0))]
    bones.append(Bone("body", "root", (0, ty + th / 2, 0),
                      cubes=[((-tw / 2, ty, t_front), (tw, th, tl))]))
    # Head: eye block and chelicerae in front of the thorax.
    hw, hh, hl = tw - 2, th - 1, 3
    bones.append(Bone("head", "body", (0, ty + th / 2, t_front),
                      cubes=[((-hw / 2, ty + 0.5, t_front - hl), (hw, hh, hl))]))
    if v.fangs:
        bones.append(Bone("fang_left", "head", (1.5, ty + 1, t_front - hl),
                          rotation=(20, 0, 0), cubes=[((1, ty - 2, t_front - hl - 1), (1, 3, 1))]))
    aw, ah, al = v.abdomen
    ay = ty + v.abdomen_lift - 1
    bones.append(Bone("abdomen", "body", (0, ay + ah / 2, t_back), rotation=(v.abdomen_tilt, 0, 0),
                      cubes=[((-aw / 2, ay, t_back - 1), (aw, ah, al))]))
    if v.spinnerets:
        bones.append(Bone("spinnerets", "abdomen", (0, ay + 2, t_back - 1 + al),
                          cubes=[((-1.5, ay + 1, t_back - 1 + al), (3, 2, 2))]))
    if v.web_strands:
        # Zero-thickness planes are deliberate (styleguide: Nullflächen nur gewollt).
        z = t_back - 1 + al + 1
        bones.append(Bone("web_strand_left", "spinnerets", (1, ay + 1, z),
                          cubes=[((0.5, ay - 4, z), (1, 5, 0))]))
    # Legs: attachment points spread along the thorax side.
    zs = [t_front + 1, t_front + 2.75, t_back - 2.75, t_back - 1]
    leg_y = ty + th - 1.5
    for i, (label, yaw) in enumerate(zip(("front", "mid_front", "mid_back", "back"), v.leg_yaw)):
        femur = v.femur[0] if i in (0, 3) else v.femur[1]
        lift = v.femur_lift + (v.raised_front if i == 0 else 0)
        x0, z0 = tw / 2 - 0.5, zs[i]
        upper = f"leg_{label}_left"
        # Ground the foot: tibia long enough to reach y ~ 0 from the knee height.
        knee_y = leg_y + femur * math.sin(math.radians(lift))
        down = math.radians(v.tibia_drop - lift)
        tibia = v.tibia
        if i != 0 or not v.raised_front:
            tibia = max(v.tibia, round(knee_y / math.sin(down)) - 1)
        bones.append(Bone(upper, "body", (x0, leg_y, z0), rotation=(0, -yaw, -lift),
                          cubes=[((x0, leg_y - 1, z0 - 1), (femur, 2, 2))]))
        bones.append(Bone(f"{upper}_lower", upper, (x0 + femur, leg_y, z0), rotation=(0, 0, v.tibia_drop),
                          cubes=[((x0 + femur - 0.5, leg_y - 0.5, z0 - 0.5), (tibia, 1, 1))]))
    return bones + mirror(bones)


def mirror(bones: list[Bone]) -> list[Bone]:
    out = []
    for b in bones:
        if "_left" not in b.name:
            continue
        out.append(Bone(
            b.name.replace("_left", "_right"),
            b.parent.replace("_left", "_right") if b.parent else None,
            (-b.pivot[0], b.pivot[1], b.pivot[2]),
            (b.rotation[0], -b.rotation[1], -b.rotation[2]),
            [((-(o[0] + s[0]), o[1], o[2]), s) for o, s in b.cubes],
        ))
    return out


def to_geo(bones: list[Bone], identifier: str) -> dict:
    tuples = [(b.name, b.parent, b.pivot, b.cubes) for b in bones]
    tex, uvs = pack_uvs(tuples)
    out = []
    for b, bone_uvs in zip(bones, uvs):
        d: dict = {"name": b.name, "pivot": [round(v, 3) for v in b.pivot]}
        if b.parent:
            d["parent"] = b.parent
        if any(b.rotation):
            d["rotation"] = [round(v, 3) for v in b.rotation]
        if b.cubes:
            d["cubes"] = [{"origin": [round(v, 3) for v in o], "size": list(s), "uv": list(uv)}
                          for (o, s), uv in zip(b.cubes, bone_uvs)]
        out.append(d)
    return {
        "format_version": "1.12.0",
        "minecraft:geometry": [{
            "description": {"identifier": identifier, "texture_width": tex, "texture_height": tex,
                            "visible_bounds_width": 3, "visible_bounds_height": 2,
                            "visible_bounds_offset": [0, 0.5, 0]},
            "bones": out,
        }],
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--variant", default="all")
    parser.add_argument("--out", type=Path, default=DEFAULT_OUT)
    args = parser.parse_args(argv)
    keys = [k for k in VARIANTS if k != "F"] if args.variant == "all" else [args.variant]
    args.out.mkdir(parents=True, exist_ok=True)
    for key in keys:
        v = VARIANTS[key]
        final = key == "F"
        geo = to_geo(build_bones(v), "geometry.web_cave_spider" if final else f"geometry.web_cave_spider_{key.lower()}")
        path = (args.out.parent if final else args.out) / ("web_cave_spider.geo.json" if final else f"web_cave_spider_{key.lower()}.geo.json")
        path.write_text(json.dumps(geo, indent=2) + "\n", encoding="utf-8")
        g = geo["minecraft:geometry"][0]
        print(f"{key} {v.label:11} bones={len(g['bones'])} cubes={sum(len(b.get('cubes', [])) for b in g['bones'])} "
              f"texture={g['description']['texture_width']} -> {path.name}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
