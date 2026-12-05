"""Generate the UMR Blockbench rig templates (GeckoLib 4, Minecraft 1.20.1).

Each template is a placeholder rig: one bone per body part, pivots at the
joints, two-segment limbs, whole-pixel cubes and non-overlapping box UVs.
Conventions (see docs/UMR_BLOCKBENCH_NEUAUFBAU_PLAN.md, Styleguide):

* Units are model pixels, feet on y = 0.
* The model faces -Z (same as the approved silverfish_v07 runtime).
* Bedrock geometry mirrors X: the model's *left* side is +X, *right* is -X
  (vanilla Bedrock player: rightArm pivot x = -5).
* Bone names are English snake_case, side suffix ``_left``/``_right``.

Usage: python tools/blockbench/make_templates.py [--out DIR] [--check]
"""
from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DEFAULT_OUT = ROOT / "Modelle" / "Blockbench" / "vorlagen"

# bone: (name, parent, pivot, [cube(origin, size), ...])
Bone = tuple[str, str | None, tuple[float, float, float], list[tuple[tuple[float, float, float], tuple[int, int, int]]]]


def mirror(bones: list[Bone]) -> list[Bone]:
    """Return the right-side (-X) copies of ``_left`` bones."""
    out: list[Bone] = []
    for name, parent, pivot, cubes in bones:
        if "_left" not in name:
            continue
        rname = name.replace("_left", "_right")
        rparent = parent.replace("_left", "_right") if parent else parent
        rpivot = (-pivot[0], pivot[1], pivot[2])
        rcubes = [((-(o[0] + s[0]), o[1], o[2]), s) for o, s in cubes]
        out.append((rname, rparent, rpivot, rcubes))
    return out


def quadruped() -> list[Bone]:
    bones: list[Bone] = [
        ("root", None, (0, 0, 0), []),
        ("body", "root", (0, 11, 0), [((-4, 8, -8), (8, 7, 16))]),
        ("head", "body", (0, 13, -8), [((-3, 11, -14), (6, 6, 6))]),
        ("jaw", "head", (0, 12, -11), [((-2, 10, -15), (4, 1, 4))]),
        ("tail_1", "body", (0, 14, 8), [((-1, 13, 8), (2, 2, 5))]),
        ("tail_2", "tail_1", (0, 14, 13), [((-1, 13, 13), (2, 2, 5))]),
    ]
    legs: list[Bone] = []
    for side_z, label in ((-6, "front"), (6, "back")):
        upper = f"leg_{label}_left"
        legs.append((upper, "body", (3, 9, side_z), [((2, 4, side_z - 1), (2, 5, 2))]))
        legs.append((f"{upper}_lower", upper, (3, 4, side_z), [((2, 0, side_z - 1), (2, 4, 2))]))
    return bones + legs + mirror(legs)


def biped() -> list[Bone]:
    left: list[Bone] = [
        ("arm_left", "chest", (5, 22, 0), [((4, 16, -2), (4, 6, 4))]),
        ("arm_left_lower", "arm_left", (6, 16, 0), [((4, 10, -2), (4, 6, 4))]),
        ("item_left", "arm_left_lower", (6, 10, -1), []),
        ("leg_left", "waist", (2, 12, 0), [((0, 6, -2), (4, 6, 4))]),
        ("leg_left_lower", "leg_left", (2, 6, 0), [((0, 0, -2), (4, 6, 4))]),
    ]
    bones: list[Bone] = [
        ("root", None, (0, 0, 0), []),
        ("waist", "root", (0, 12, 0), []),
        ("chest", "waist", (0, 12, 0), [((-4, 12, -2), (8, 12, 4))]),
        ("head", "chest", (0, 24, 0), [((-4, 24, -4), (8, 8, 8))]),
    ]
    return bones + left + mirror(left)


def arthropod() -> list[Bone]:
    bones: list[Bone] = [
        ("root", None, (0, 0, 0), []),
        ("body", "root", (0, 6, 0), [((-3, 3, -3), (6, 5, 6))]),
        ("abdomen", "body", (0, 6, 3), [((-4, 2, 3), (8, 7, 10))]),
        ("head", "body", (0, 6, -3), [((-3, 3, -8), (6, 5, 5))]),
    ]
    left: list[Bone] = [("mandible_left", "head", (1.5, 4, -8), [((1, 3, -10), (1, 2, 2))])]
    for z, label in ((-3, "front"), (-1, "mid_front"), (1, "mid_back"), (3, "back")):
        upper = f"leg_{label}_left"
        left.append((upper, "body", (3, 5, z), [((3, 5, z), (6, 1, 1))]))
        left.append((f"{upper}_lower", upper, (9, 5, z), [((8, 0, z), (1, 6, 1))]))
    return bones + left + mirror(left)


def cephalopod() -> list[Bone]:
    bones: list[Bone] = [
        ("root", None, (0, 0, 0), []),
        ("head", "root", (0, 8, 0), [((-3, 8, -3), (6, 4, 6))]),
        ("mantle", "head", (0, 12, 0), [((-4, 12, -4), (8, 10, 8))]),
    ]
    for i in range(8):
        angle = math.radians(i * 45)
        x = round(3 * math.sin(angle))
        z = -round(3 * math.cos(angle))  # tentacle_0 sits at the front (-Z)
        upper = f"tentacle_{i}"
        bones.append((upper, "head", (x, 8, z), [((x - 1, 4, z - 1), (2, 4, 2))]))
        bones.append((f"{upper}_lower", upper, (x, 4, z), [((x - 1, 0, z - 1), (2, 4, 2))]))
    return bones


def flyer() -> list[Bone]:
    bones: list[Bone] = [
        ("root", None, (0, 0, 0), []),
        ("body", "root", (0, 8, 0), [((-2, 5, -3), (4, 5, 6))]),
        ("head", "body", (0, 10, -3), [((-2, 8, -7), (4, 4, 4))]),
        ("tail", "body", (0, 8, 3), [((-1, 7, 3), (2, 1, 4))]),
    ]
    left: list[Bone] = [
        ("wing_left", "body", (2, 9, -1), [((2, 9, -2), (6, 1, 4))]),
        ("wing_left_outer", "wing_left", (8, 9, -1), [((8, 9, -2), (6, 1, 4))]),
        ("leg_left", "body", (1, 5, 0), [((0, 2, 0), (1, 3, 1))]),
    ]
    return bones + left + mirror(left)


TEMPLATES = {
    "quadruped": quadruped,
    "biped": biped,
    "arthropod": arthropod,
    "cephalopod": cephalopod,
    "flyer": flyer,
}


def pack_uvs(bones: list[Bone]) -> tuple[int, list[list[tuple[int, int]]]]:
    """Shelf-pack box-UV footprints; returns texture size and per-bone UVs."""
    footprints = [(2 * (s[0] + s[2]), s[1] + s[2]) for _, _, _, cubes in bones for _, s in cubes]
    for size in (64, 128, 256):
        x = y = row = 0
        placed: list[tuple[int, int]] = []
        ok = True
        for w, h in footprints:
            if x + w > size:
                x, y, row = 0, y + row, 0
            if y + h > size or w > size:
                ok = False
                break
            placed.append((x, y))
            x, row = x + w, max(row, h)
        if ok:
            it = iter(placed)
            return size, [[next(it) for _ in cubes] for _, _, _, cubes in bones]
    raise ValueError("template does not fit a 256 px texture")


def build(name: str) -> tuple[dict, dict]:
    bones = TEMPLATES[name]()
    names = [b[0] for b in bones]
    assert len(names) == len(set(names)), f"{name}: duplicate bone names"
    for bname, parent, _, cubes in bones:
        assert parent is None or parent in names, f"{name}: {bname} has unknown parent {parent}"
        for _, size in cubes:
            assert all(isinstance(v, int) and v >= 1 for v in size), f"{name}: {bname} cube under 1 px"
    tex, uvs = pack_uvs(bones)
    geo_bones = []
    for (bname, parent, pivot, cubes), bone_uvs in zip(bones, uvs):
        bone: dict = {"name": bname, "pivot": list(pivot)}
        if parent:
            bone["parent"] = parent
        if cubes:
            bone["cubes"] = [
                {"origin": list(o), "size": list(s), "uv": list(uv)} for (o, s), uv in zip(cubes, bone_uvs)
            ]
        geo_bones.append(bone)
    geo = {
        "format_version": "1.12.0",
        "minecraft:geometry": [{
            "description": {
                "identifier": f"geometry.umr_template_{name}",
                "texture_width": tex,
                "texture_height": tex,
                "visible_bounds_width": 4,
                "visible_bounds_height": 3,
                "visible_bounds_offset": [0, 1, 0],
            },
            "bones": geo_bones,
        }],
    }
    # Minimal looping idle so the GeckoLib pipeline probe has a valid clip.
    anim = {
        "format_version": "1.8.0",
        "animations": {
            f"animation.umr_template_{name}.idle": {
                "loop": True,
                "animation_length": 2.0,
                "bones": {
                    names[1]: {"position": {"0.0": [0, 0, 0], "1.0": [0, 0.25, 0], "2.0": [0, 0, 0]}},
                },
            }
        },
        "geckolib_format_version": 2,
    }
    return geo, anim


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--out", type=Path, default=DEFAULT_OUT)
    parser.add_argument("--check", action="store_true", help="only validate, write nothing")
    args = parser.parse_args(argv)
    for name in TEMPLATES:
        geo, anim = build(name)
        desc = geo["minecraft:geometry"][0]
        bones = desc["bones"]
        cubes = sum(len(b.get("cubes", [])) for b in bones)
        print(f"{name:11} bones={len(bones):2} cubes={cubes:2} texture={desc['description']['texture_width']}")
        if args.check:
            continue
        target = args.out / name
        target.mkdir(parents=True, exist_ok=True)
        (target / f"umr_template_{name}.geo.json").write_text(json.dumps(geo, indent=2) + "\n", encoding="utf-8")
        (target / f"umr_template_{name}.animation.json").write_text(json.dumps(anim, indent=2) + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
