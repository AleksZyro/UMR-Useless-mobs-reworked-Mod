"""Talisman art (gear quality pass, 30.11.2026): 16x16 relief grids for the three path talismans.

Each talisman hangs from a cord loop and has one strong silhouette per set:
  Living     round bark medallion inside a wreath of two living leaves, emerald heart
  Void       a pointed obsidian frame with a vertical magenta void eye (slit pupil), two diagonal shard spikes
  Celestial  an eight-pointed white-gold star with a sky crystal and a small halo bead

Letters (depth in px of relief, front face = texture at 2x):
  k outline   w frame shadow   W frame mid   h frame light   p inner plate   P inner plate light
  o gem outline   c gem dark   C gem mid   s gem light   S gem highlight   (gem letters glow)
  e leaf dark   f leaf mid   F leaf light   L l cord / halo bead
"""
from __future__ import annotations

import math

N = 16
CX, CY = 7.5, 9.5

DEPTH = {"k": 2, "w": 2, "W": 2, "h": 2, "p": 1, "P": 1, "o": 2, "c": 3, "C": 3, "s": 3, "S": 3,
         "e": 2, "f": 2, "F": 2, "L": 1, "l": 1, "x": 3}
GLOW = set("cCsSx")


def _grid():
    return [["."] * N for _ in range(N)]


def _lit(dx, dy):
    """+ = faces the top-left light."""
    return -(dx + dy)


def _shape(kind, x, y):
    """(inside the medallion, inside the recessed inner plate) for pixel (x, y)."""
    dx, dy = x + 0.5 - (CX + 0.5), y + 0.5 - (CY + 0.5)
    r = math.hypot(dx, dy)
    if kind == "living":
        return r <= 5.9, r <= 3.7
    raise ValueError(kind)


# hand-drawn silhouettes (outline k, light h, mid W, shadow w); living is drawn from the circle above
BASES = {
    "void": [
        "................",
        "................",
        "................",
        "................",
        ".......kk.......",
        "......khWk......",
        ".k...khhWWk...k.",
        ".kh.khhWWWwk.wk.",
        "..khkhWWWWWkwk..",
        "...khWWWWWWwk...",
        "...khWWWWWWwk...",
        "...kWWWWWwwwk...",
        "....kWWWwwwk....",
        ".....kWWwwk.....",
        "......kWwk......",
        ".......kk.......",
    ],
    "celestial": [
        "................",
        "................",
        "................",
        "................",
        ".......kk.......",
        "......khWk......",
        "..k...khWk...k..",
        "..khk.khWk.kwk..",
        "...khkhhWWkwk...",
        "kkhhhhWWWWWWwwkk",
        "kkhWWWWWWWwwwwkk",
        "...khkWWwwkwk...",
        "..khk.kWwk.kwk..",
        "..k...kWwk...k..",
        "......kWwk......",
        ".......kk.......",
    ],
}


def talisman(kind: str) -> list[str]:
    if kind in BASES:
        g = [list(r) for r in BASES[kind]]
        _gem(kind, g)
        _ornament(kind, g)
        _cord(kind, g)
        return ["".join(r) for r in g]
    g = _grid()
    for y in range(3, N):
        for x in range(N):
            inside, inner = _shape(kind, x, y)
            if not inside:
                continue
            dx, dy = x - CX, y - CY
            lit = _lit(dx, dy)
            if inner:
                g[y][x] = "P" if lit > 1.0 else "p"
            else:
                g[y][x] = "h" if lit > 2.0 else ("W" if lit > -2.0 else "w")
    # outline: darkest tone of the frame material on every exposed edge
    for y in range(N):
        for x in range(N):
            if g[y][x] != "." and any(not (0 <= y + j < N and 0 <= x + i < N) or g[y + j][x + i] == "."
                                      for i, j in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                g[y][x] = "k"
    _gem(kind, g)
    _ornament(kind, g)
    _cord(kind, g)
    return ["".join(r) for r in g]


def _gem(kind, g):
    if kind == "void":
        # vertical almond void eye with a slit pupil
        eye = [
            ".......oo.......",
            "......oSso......",
            ".....oSsxCo.....",
            ".....oCsxco.....",
            ".....oCCxco.....",
            "......oCco......",
            ".......oo.......",
        ]
        for j, row in enumerate(eye):
            for x, ch in enumerate(row):
                if ch != ".":
                    g[7 + j][x] = ch
        return
    # faceted gem: 4x4 diamond with an outline, highlight facet top-left
    gem = {
        (7, 7): "o", (8, 7): "o",
        (6, 8): "o", (7, 8): "S", (8, 8): "s", (9, 8): "o",
        (5, 9): "o", (6, 9): "S", (7, 9): "s", (8, 9): "C", (9, 9): "c", (10, 9): "o",
        (5, 10): "o", (6, 10): "s", (7, 10): "C", (8, 10): "c", (9, 10): "c", (10, 10): "o",
        (6, 11): "o", (7, 11): "C", (8, 11): "c", (9, 11): "o",
        (7, 12): "o", (8, 12): "o",
    }
    for (x, y), ch in gem.items():
        g[y][x] = ch


# a living leaf growing out of the upper-left of the frame (tip up-left, vein along the diagonal)
LEAF_L = {(0, 5): "e", (1, 4): "e", (2, 4): "e", (3, 4): "e", (0, 6): "e", (1, 5): "F", (2, 5): "F", (3, 5): "f",
          (4, 5): "e", (0, 7): "e", (1, 6): "F", (2, 6): "f", (3, 6): "e", (1, 7): "f", (2, 7): "e", (1, 8): "e"}


def _ornament(kind, g):
    if kind == "living":
        for (x, y), ch in LEAF_L.items():
            g[y][x] = ch
            # mirrored leaf on the lower right, darker (away from the light)
            mx, my = 15 - x, 19 - y
            if 0 <= my < N and g[my][mx] in ".k":
                g[my][mx] = {"F": "f", "f": "e", "e": "e"}[ch]
        # bark grain on the frame
        for (x, y) in ((6, 4), (10, 5), (12, 9), (4, 12), (9, 14)):
            if g[y][x] in "WhW":
                g[y][x] = "w"
    elif kind == "void":
        # glowing tips on the two diagonal shard spikes, a vein down to the point
        for (x, y) in ((1, 6), (14, 6), (7, 14)):
            g[y][x] = "C"


def _cord(kind, g):
    for (x, y) in ((6, 0), (7, 0), (8, 0), (9, 0), (5, 1), (10, 1), (5, 2), (10, 2), (6, 3), (9, 3)):
        g[y][x] = "L"
    for (x, y) in ((6, 1), (9, 1)):
        g[y][x] = "l"
    # bail: a small frame-coloured ring where the cord meets the medallion
    for (x, y) in ((7, 3), (8, 3)):
        g[y][x] = "h"
    for (x, y) in ((7, 4), (8, 4)):
        if g[y][x] == ".":
            g[y][x] = "k"


def _c(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def _pal(colours):
    return {k: (_c(v), DEPTH[k]) for k, v in colours.items()}


PALETTES = {
    "living": _pal({"k": "2a1a0c", "w": "4a3016", "W": "6b4824", "h": "94683a", "p": "3a2414", "P": "4a3016",
                    "o": "0a3420", "c": "186e3e", "C": "34b260", "s": "78e696", "S": "ccffd8", "x": "34b260",
                    "e": "1f4a14", "f": "3e8a28", "F": "7cc843", "L": "4b8a28", "l": "2e5e1a"}),
    "void": _pal({"k": "07040c", "w": "1d1230", "W": "2c1c46", "h": "4a3270", "p": "120a1e", "P": "1d1230",
                  "o": "0f061a", "c": "a8209c", "C": "e040d0", "s": "ff9cf2", "S": "ffe8fc", "x": "0f061a",
                  "e": "1d1230", "f": "2c1c46", "F": "4a3270", "L": "4a3270", "l": "2c1c46"}),
    "celestial": _pal({"k": "8a5a06", "w": "c2810e", "W": "e9b115", "h": "fff7a8", "p": "f4f0e2", "P": "ffffff",
                       "o": "163a78", "c": "2e8cdc", "C": "78d8ff", "s": "beeeff", "S": "f0ffff", "x": "78d8ff",
                       "e": "c2810e", "f": "e9b115", "F": "fdf55f", "L": "fdf55f", "l": "c2810e"}),
}
