"""Paint the Webbed Cave Spider texture and glowmask (VANILLA-PLUS 29.11.2026).

Vanilla texel density (1 texel per model pixel everywhere, per-face UVs). Head, neck, abdomen and
legs are sampled 1:1 from the vanilla cave_spider.png (Modelle/References/vanilla_1.20.1) through
the exact SpiderModel parts, so the spider reads as the vanilla cave spider at a glance. Changes:

* the vanilla red eyes keep their layout, but are recoloured blue shade for shade (bright red ->
  light cyan, mid red -> blue, dark red -> deep blue) and glow (glowmask);
* ``web_wrap`` (the abdomen inflated by 0.5 px): painted silk strands in two whites - a few
  threads running round the abdomen and crossing over the back, everything else transparent;
* the two draglines: a broken white thread hanging from the abdomen tip.

Usage: python tools/blockbench/web_cave_spider_texture.py   (= build_mob.py web_cave_spider)
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from surface import VanillaModel, VanillaPart, hexc, texels  # noqa: E402

_LEG = (-1, -1, -1, 16, 2, 2)
_LEG_RIGHT = (-15, -1, -1, 16, 2, 2)
# SpiderModel.createSpiderBodyLayer: texOffs, addBox, pivot. The legs are given unrotated (the
# painter sees the geo cubes in their bone's own frame, before the leg rotation).
BASE = VanillaModel("cave_spider.png", [
    VanillaPart("head", (32, 4), (-4, -4, -8, 8, 8, 8), (0, 15, -3)),
    VanillaPart("body", (0, 0), (-3, -3, -3, 6, 6, 6), (0, 15, 0)),
    VanillaPart("abdomen", (0, 12), (-5, -4, -6, 10, 8, 12), (0, 15, 9)),
    *[VanillaPart(f"leg_{pair}_left", (18, 0), _LEG, (4, 15, z), mirror=True)
      for pair, z in (("front", -1), ("mid_front", 0), ("mid_back", 1), ("back", 2))],
    *[VanillaPart(f"leg_{pair}_right", (18, 0), _LEG_RIGHT, (-4, 15, z))
      for pair, z in (("front", -1), ("mid_front", 0), ("mid_back", 1), ("back", 2))],
])

SILK = ("#f2f6f6", "#c3d0d2")       # strand, strand in shade
EYE_MAIN, EYE_MID, EYE_DEEP = "#7fe6ff", "#2b8fe6", "#1a4fb0"


def c(h: str):
    return hexc(h)


def _eye(col):
    """Vanilla cave spider eye pixels are red in three shades (168/60/34, 0, 0); return the blue
    replacement of the same brightness step, or None."""
    r, g, b = col[:3]
    if r > g + 25 and r > b + 25:
        return EYE_MAIN if r > 120 else EYE_MID if r > 45 else EYE_DEEP
    return None


def vanilla(name: str, p, n, cube):
    col = BASE.sample(p, n, only=[name])
    if col is None:
        return None
    if name == "head":
        blue = _eye(col)
        if blue:
            return c(blue), True
    return col


def _local(cube, p, n):
    """Face-local (i, j, w, h) in pixels: i left->right seen from outside, j top->bottom."""
    (x0, y0, z0), (sx, sy, sz) = cube["origin"], cube["size"]
    if n[2] == -1:
        return int(p[0] - x0), int(y0 + sy - p[1]), sx, sy
    if n[2] == 1:
        return int(x0 + sx - p[0]), int(y0 + sy - p[1]), sx, sy
    if n[0] == 1:
        return int(p[2] - z0), int(y0 + sy - p[1]), sz, sy
    if n[0] == -1:
        return int(z0 + sz - p[2]), int(y0 + sy - p[1]), sz, sy
    return int(p[0] - x0), int(p[2] - z0), sx, sz


def web_wrap(name: str, p, n, cube):
    """Silk over the abdomen: two threads round it (with a sag on the flanks) and two threads
    crossing diagonally over the back; transparent elsewhere."""
    x, y, z = p
    if n[1] == -1:
        return None
    if n[1] == 1:  # back: a diagonal cross plus the two hoops
        u, v = math.floor(x + 5), math.floor(z - 3)          # 0..9, 0..11
        if v in (3, 8):
            return c(SILK[0])
        if u == round(v * 9 / 11) or u == 9 - round(v * 9 / 11):
            return c(SILK[0])
        return None
    i, j, w, h = _local(cube, p, n)
    if n[0] != 0:  # flanks: the hoops come down, sagging one texel towards the middle
        sag = 1 if 2 <= i <= w - 3 else 0
        if i in (3, 8) and j <= h - 2:
            return c(SILK[1] if j >= 4 else SILK[0])
        if j == 1 + sag and 1 <= i <= w - 2 and i % 3 != 0:
            return c(SILK[0])                                # a loose thread along the side
        return None
    if n[2] == 1:  # rear: a web patch with a centre knot round the spinnerets
        if (i, j) in ((4, 5), (5, 5), (5, 6), (4, 4)):
            return c(SILK[0])
        if i == j - 1 or i == w - j:
            return c(SILK[1]) if 2 <= j <= h - 2 else None
        return None
    if n[2] == -1:  # front: the cross threads end at the waist
        if j == 0 and i in (0, w - 1):
            return c(SILK[0])
        return None
    return None


def web_strand(name: str, p, n, cube):
    """A single silk thread, broken once, a little greyer at the bottom."""
    if n[2] == 0:
        return None
    i, j, w, h = _local(cube, p, n)
    if j == 3:
        return None
    return c(SILK[0] if j < 3 else SILK[1])


# ------------------------------------------------------------------ material list
def surface(fn):
    """Toolkit material that calls ``fn(bone, point, normal, cube)`` per texel."""
    def material(p, cube, name):
        for tx, ty, point, normal in texels(cube):
            out = fn(name, point, normal, cube)
            if out is None:
                continue
            colour, glow = out if isinstance(out[0], tuple) else (out, False)
            p.img.putpixel((tx, ty), colour)
            if glow:
                p.glow.putpixel((tx, ty), colour)
    return material


MATERIALS = [
    ("web_wrap", surface(web_wrap)),
    ("web_strand", surface(web_strand)),
    ("body", surface(vanilla)),
    ("head", surface(vanilla)),
    ("abdomen", surface(vanilla)),
    ("leg_", surface(vanilla)),
]


def main() -> int:
    import build_mob
    return 0 if build_mob.build("web_cave_spider", install=False) else 1


if __name__ == "__main__":
    sys.exit(main())
