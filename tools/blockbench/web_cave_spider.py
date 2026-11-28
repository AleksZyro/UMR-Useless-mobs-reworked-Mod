"""Webbed Cave Spider geometry (UMR Blockbench rebuild; anatomical rework 28.11.2026).

A real cave-dwelling spider after the vanilla cave spider (dark teal-blue): a low cephalothorax
with the raised cephalic region in front (eye plate with eight eyes in two rows), the clypeus
and two chelicerae with fangs below it, a pedipalp on each side, a narrow pedicel and a bulbous
abdomen (core, wider flanks, a dome on top, a tapered rear) carrying the spinnerets with a silk
dragline. Eight legs of three bones each: coxa + femur (up to the high knee), patella + tibia
(steeply down) and metatarsus + tarsus (flared out to the ground). Front pair longest and reaching
forward, back pair long and reaching back, the middle pairs shorter.

Conventions (measured in Blockbench 5.2.2): the model faces -Z, the model's left side is +X in
geo.json, whole-pixel cube sizes. For a +X (left) leg a negative geo Z rotation lifts it, a
positive one drops it; positive geo Y swings it forward; positive geo X raises the abdomen rear.
The leg lengths are solved with forward kinematics (same maths as GeckoLib / the bestiary
viewer) so every foot stands on the ground at y ~ 0.

The runtime build is tools/blockbench/build_mob.py web_cave_spider (mobs/web_cave_spider.py takes
the bones from here, the texture from web_cave_spider_texture.py and the clips from
web_cave_spider_anim.py). This script alone writes the plain box-UV geo for Blockbench review.

Usage: python tools/blockbench/web_cave_spider.py [--out DIR]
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
    abdomen_tilt: float                          # degrees, positive raises the rear
    femur: tuple[int, int, int, int]             # femur length per pair (front..back), coxa extra
    tibia: tuple[int, int, int, int]             # patella + tibia length per pair
    lift: tuple[float, float, float, float]      # femur elevation per pair (degrees)
    yaw: tuple[float, float, float, float]       # negative = reaching forward
    drop: tuple[float, float, float, float] = (100, 100, 100, 100)  # knee angle per pair
    flare: float = 32.0                          # tarsus lifted back towards horizontal


VARIANTS = {
    # Legs I and IV longest (I reaching forward, IV back), II and III shorter and more sideways;
    # high knees above the carapace, open knees on the long pairs so they reach further.
    "F": Variant("F", "Final", abdomen_tilt=8,
                 femur=(8, 6, 5, 7), tibia=(8, 7, 7, 8),
                 lift=(40, 36, 36, 38), yaw=(-58, -22, 18, 52), drop=(84, 100, 100, 88)),
}

LEG_Y = 6.5                      # leg sockets: middle of the cephalothorax side
LEG_Z = (-3.0, -1.0, 1.0, 3.0)   # coxae along the side, front..back
PAIRS = ("front", "mid_front", "mid_back", "back")


# ------------------------------------------------------------------ forward kinematics (viewer maths)
def _rot(v: V3, r: V3) -> V3:
    """GeckoLib / bestiary viewer: Euler(-rx, -ry, rz) in ZYX order, applied in mirrored-X space."""
    ax, ay, az = (-math.radians(r[0]), -math.radians(r[1]), math.radians(r[2]))
    x, y, z = v
    y, z = y * math.cos(ax) - z * math.sin(ax), y * math.sin(ax) + z * math.cos(ax)
    x, z = x * math.cos(ay) + z * math.sin(ay), -x * math.sin(ay) + z * math.cos(ay)
    x, y = x * math.cos(az) - y * math.sin(az), x * math.sin(az) + y * math.cos(az)
    return x, y, z


def world_point(bones: dict[str, Bone], name: str, p: V3) -> V3:
    """Rest-pose model-space position of geo point ``p`` given in bone ``name``'s frame."""
    q = (-p[0], p[1], p[2])
    b = bones[name]
    while b is not None:
        pv = (-b.pivot[0], b.pivot[1], b.pivot[2])
        q = _rot(tuple(a - c for a, c in zip(q, pv)), b.rotation)
        q = tuple(a + c for a, c in zip(q, pv))
        b = bones.get(b.parent) if b.parent else None
    return -q[0], q[1], q[2]


# ------------------------------------------------------------------ model
def build_bones(v: Variant) -> list[Bone]:
    bones = [
        Bone("root", None, (0, 0, 0)),
        # Cephalothorax: low and wide; the pedicel (waist) leaves its rear.
        Bone("body", "root", (0, 6, 0), cubes=[
            ((-4, 4, -4), (8, 4, 8)),          # carapace / sternum block
            ((-1, 5, 4), (2, 2, 1)),           # pedicel
        ]),
        # Cephalic region: raised in front, carries the eye plate (eight eyes) and the clypeus.
        Bone("head", "body", (0, 7, -4), cubes=[
            ((-3, 8, -4), (6, 1, 4)),          # raised cephalic region (fovea behind it)
            ((-3, 5, -5), (6, 4, 1)),          # eye plate / clypeus, face density 2
        ]),
        # Bulbous abdomen: core, wider flanks, a dome on top and a tapered rear.
        Bone("abdomen", "body", (0, 6, 5), rotation=(v.abdomen_tilt, 0, 0), cubes=[
            ((-3, 5, 5), (6, 5, 1)),           # front taper towards the pedicel
            ((-4, 4, 6), (8, 7, 9)),           # core
            ((-5, 5, 7), (10, 5, 7)),          # flanks
            ((-3, 11, 7), (6, 1, 7)),          # dome
            ((-3, 5, 15), (6, 5, 1)),          # rear taper
        ]),
        Bone("spinnerets", "abdomen", (0, 6, 16), cubes=[((-1, 5, 16), (2, 2, 1))]),
    ]
    left = [
        # Chelicera (basal segment) with the fang folded under its tip.
        Bone("fang_left", "head", (1.5, 5, -4.5), rotation=(8, 0, 0), cubes=[
            ((0.5, 2, -6), (2, 3, 2)),
            ((0.5, 1, -6), (1, 1, 1)),
        ]),
        # Pedipalp: forward along the face, the tip bent down (L shape).
        Bone("palp_left", "body", (3.5, 4.5, -4), rotation=(0, -10, 0), cubes=[
            ((3, 4, -7), (1, 1, 3)),
            ((3, 2, -7), (1, 2, 1)),
        ]),
        # Silk dragline from the spinneret (zero-thickness plane is deliberate).
        Bone("web_strand_left", "spinnerets", (0.5, 5, 17), cubes=[((0, 2, 17), (1, 3, 0))]),
    ]
    by_name = {b.name: b for b in bones + left}
    for i, pair in enumerate(PAIRS):
        z0, femur, tibia = LEG_Z[i], v.femur[i], v.tibia[i]
        x0 = 3.5
        knee = x0 + 2 + femur
        upper = Bone(f"leg_{pair}_left", "body", (x0, LEG_Y, z0), rotation=(0, -v.yaw[i], -v.lift[i]), cubes=[
            ((x0, LEG_Y - 1, z0 - 1), (2, 2, 2)),               # coxa
            ((x0 + 2, LEG_Y - 1, z0 - 1), (femur, 2, 2)),       # femur up to the knee
        ])
        lower = Bone(f"leg_{pair}_left_lower", upper.name, (knee, LEG_Y, z0), rotation=(0, 0, v.drop[i]), cubes=[
            ((knee - 1, LEG_Y - 1, z0 - 1), (tibia + 1, 2, 2)),  # patella + tibia
        ])
        by_name[upper.name], by_name[lower.name] = upper, lower
        # Tarsus length: reach the ground (centre line at y ~ 0.5).
        ankle = knee + tibia
        tip = Bone(f"leg_{pair}_left_tip", lower.name, (ankle, LEG_Y, z0), rotation=(0, 0, -v.flare))
        by_name[tip.name] = tip
        length = 2
        while length < 16 and world_point(by_name, tip.name, (ankle + length, LEG_Y, z0))[1] > 0.5:
            length += 1
        tip.cubes = [((ankle - 0.5, LEG_Y - 0.5, z0 - 0.5), (length, 1, 1))]
        left += [upper, lower, tip]
    return bones + left + mirror(left)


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
    parser.add_argument("--variant", default="F")
    parser.add_argument("--out", type=Path, default=DEFAULT_OUT)
    args = parser.parse_args(argv)
    args.out.mkdir(parents=True, exist_ok=True)
    v = VARIANTS[args.variant]
    bones = build_bones(v)
    geo = to_geo(bones, "geometry.web_cave_spider")
    path = args.out / f"web_cave_spider_{v.key.lower()}_boxuv.geo.json"
    path.write_text(json.dumps(geo, indent=2) + "\n", encoding="utf-8")
    by_name = {b.name: b for b in bones}
    for b in bones:
        if b.name.endswith("_tip"):
            (o, s), = b.cubes
            foot = world_point(by_name, b.name, (o[0] + s[0] if o[0] >= 0 else o[0], o[1] + 0.5, o[2] + 0.5))
            print(f"{b.name:26} foot at x={foot[0]:6.2f} y={foot[1]:5.2f} z={foot[2]:6.2f}")
    g = geo["minecraft:geometry"][0]
    print(f"{v.label} bones={len(g['bones'])} cubes={sum(len(b.get('cubes', [])) for b in g['bones'])} -> {path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
