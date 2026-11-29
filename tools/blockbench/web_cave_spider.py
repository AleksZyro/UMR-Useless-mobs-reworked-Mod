"""Webbed Cave Spider geometry (UMR Blockbench rebuild; VANILLA-PLUS 29.11.2026).

The owner wants every mob to look like Minecraft, so this is the exact vanilla SpiderModel 1.20.1
(the cave spider renders the same model, scaled 0.7 - WebCaveSpiderRenderer.MODEL_SCALE):
* head 8 x 8 x 8 at (0, 15, -3), neck (body0) 6 x 6 x 6 at (0, 15, 0), abdomen (body1)
  10 x 8 x 12 at (0, 15, 9) - Minecraft coordinates, y down; here in geo space (y up, ground 0);
* eight straight 16 x 2 x 2 legs at the vanilla pivots and angles (yRot pi/4 or pi/8, zRot pi/4
  or 0.5812 rad); the geo rotations below equal the vanilla angles in degrees (checked with the
  forward kinematics in ``world_point``: every leg end lies on the vanilla leg direction).
Only two web additions tell the variant's story:
* ``web_wrap``: the abdomen again, inflated by 0.5 px, carrying painted silk strands (the rest of
  the overlay is transparent) - the spider is wrapped in its own web;
* ``web_strand_left`` / ``web_strand_right``: two flat silk draglines hanging from the abdomen
  tip down to the ground (zero-thickness planes, deliberate).

Conventions (measured in Blockbench 5.2.2): the model faces -Z, the model's left side is +X in
geo.json. For a +X (left) leg a negative geo Z rotation lifts it, a positive one drops it;
positive geo Y swings it forward; positive geo X raises the abdomen's rear.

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
    cubes: list[tuple] = field(default_factory=list)  # (origin, size) or (origin, size, inflate)


@dataclass
class Variant:
    key: str
    label: str
    abdomen_tilt: float = 0.0                    # degrees, positive raises the rear


# vanilla leg poses (SpiderModel.createSpiderBodyLayer): pivot z and (yRot, zRot) in degrees for
# the left legs; the right legs mirror them
VANILLA_LEGS = {
    "front": (-1, 45.0, 45.0),
    "mid_front": (0, 22.5, math.degrees(0.58119464)),
    "mid_back": (1, -22.5, math.degrees(0.58119464)),
    "back": (2, -45.0, 45.0),
}
PAIRS = tuple(VANILLA_LEGS)
VARIANTS = {"F": Variant("F", "Vanilla-plus")}
LEG_Y = 9.0  # vanilla leg pivot height (y 15 in Minecraft model space)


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
        # neck (vanilla body0) carries the head, the abdomen and the legs
        Bone("body", "root", (0, 9, 0), cubes=[((-3, 6, -3), (6, 6, 6))]),
        Bone("head", "body", (0, 9, -3), cubes=[((-4, 5, -11), (8, 8, 8))]),
        Bone("abdomen", "body", (0, 9, 3), rotation=(v.abdomen_tilt, 0, 0), cubes=[((-5, 5, 3), (10, 8, 12))]),
        Bone("web_wrap", "abdomen", (0, 9, 3), cubes=[((-5, 5, 3), (10, 8, 12), 0.5)]),
    ]
    left = [
        # silk dragline from the abdomen tip down to the ground (a flat plane, deliberate)
        Bone("web_strand_left", "abdomen", (1.5, 6, 15), rotation=(28, 0, 14), cubes=[((1, 0, 15), (1, 6, 0))]),
    ]
    for pair, (pz, yaw, roll) in VANILLA_LEGS.items():
        left.append(Bone(f"leg_{pair}_left", "body", (4, LEG_Y, pz), rotation=(0, yaw, roll),
                         cubes=[((3, LEG_Y - 1, pz - 1), (16, 2, 2))]))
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
            [((-(c[0][0] + c[1][0]), c[0][1], c[0][2]),) + tuple(c[1:]) for c in b.cubes],
        ))
    return out


def to_geo(bones: list[Bone], identifier: str) -> dict:
    tuples = [(b.name, b.parent, b.pivot, [(c[0], c[1]) for c in b.cubes]) for b in bones]
    tex, uvs = pack_uvs(tuples)
    out = []
    for b, bone_uvs in zip(bones, uvs):
        d: dict = {"name": b.name, "pivot": [round(v, 3) for v in b.pivot]}
        if b.parent:
            d["parent"] = b.parent
        if any(b.rotation):
            d["rotation"] = [round(v, 3) for v in b.rotation]
        if b.cubes:
            cubes = []
            for (o, s, *rest), uv in zip(b.cubes, bone_uvs):
                cube = {"origin": [round(v, 3) for v in o], "size": list(s), "uv": list(uv)}
                if rest and rest[0]:
                    cube["inflate"] = rest[0]
                cubes.append(cube)
            d["cubes"] = cubes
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
        if b.name.startswith("leg_"):
            (o, s), = b.cubes
            end = o[0] + s[0] if o[0] >= 0 else o[0]
            foot = world_point(by_name, b.name, (end, o[1], o[2] + 1))
            print(f"{b.name:24} foot at x={foot[0]:6.2f} y={foot[1]:5.2f} z={foot[2]:6.2f}")
    g = geo["minecraft:geometry"][0]
    print(f"{v.label} bones={len(g['bones'])} cubes={sum(len(b.get('cubes', [])) for b in g['bones'])} -> {path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
