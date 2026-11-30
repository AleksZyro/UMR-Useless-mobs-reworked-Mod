"""Reaper scythes for all five sets (Living, Voidbound, Sith, Balance, Celestial), 32x32 texels.

Design (gear quality pass): ONE big clean crescent that reads as a reaper scythe at a glance, a plain snath
and ONE set motif in a medallion where blade and snath meet. No second handle, no spikes, no stripes across the
blade: the face is shaded in bands that follow the arc (spine highlight, light / mid / shadow face, honed edge).

Layout (kept from the in-game verified scythes so the tuned hand transforms still fit): snath as a 3-px
staircase from the pommel at the bottom left (grip around texel (3, 28)) up to the collar at the top right; the
blade sweeps from a short heel right of the collar over the top to a hooked needle tip on the left.

Every pixel gets a role letter and a depth (px of extrusion, centred on the item plane):
  blade:  O outline, Q spine highlight streak, P spine core, B face light, m face mid, b face shadow,
          e honed edge, E tip sparkle, h heel
  collar: c dark, C light, x rim; medallion g dark, G light, X core / eye
  snath:  k dark, w mid, W light, r wrap dark, R wrap light
  pommel: p dark, q light, y cap gem
Palettes map role letters to RGB per set; the glowing letters per set go into the glowmask.
"""
from __future__ import annotations

import math

N = 32
DEPTH = {
    "O": 2, "P": 3, "Q": 3, "h": 3,
    "b": 2, "m": 2, "B": 2,
    "e": 1, "E": 1,
    "c": 3, "C": 3, "x": 3, "g": 4, "G": 4, "X": 4,
    "k": 2, "w": 2, "W": 2, "r": 3, "R": 3,
    "p": 3, "q": 3, "y": 4,
}

# Spine arc: circle centre / radius; the blade runs from the root angle (heel, right of the collar) over the top
# to the tip angle (left, hooking down). Angles in degrees, y up. Silhouette variant "B" of the three tested
# (thin-long / broad-classic / heavy): broad heel, long taper, tip hooking down like the reaper icon.
CX, CY, R = 16.0, 21.0, 17.5
A_ROOT, A_TIP = 46.0, 196.0
W_MAX = 10.0


def blade_width(t):
    """Spine-to-edge depth along the blade (t 0 heel .. 1 tip): broad heel, long smooth taper to a needle."""
    if t < 0.06:
        return W_MAX * (0.75 + 0.25 * t / 0.06)
    return W_MAX * (1 - t ** 1.15) ** 0.9


class Canvas:
    def __init__(self):
        self.g = [["."] * N for _ in range(N)]

    def set(self, x, y, ch):
        if 0 <= x < N and 0 <= y < N:
            self.g[y][x] = ch

    def get(self, x, y):
        return self.g[y][x] if 0 <= x < N and 0 <= y < N else "."

    def put(self, pts, ch):
        for x, y in pts:
            self.set(x, y, ch)

    def rows(self):
        return ["".join(r) for r in self.g]


def blade_shape():
    """{(x, y): (t, d, w)} of the crescent: t along the blade, d distance below the spine, w local width."""
    info = {}
    for y in range(N):
        for x in range(N):
            dx, dy = x + 0.5 - CX, CY - (y + 0.5)
            r = math.hypot(dx, dy)
            a = math.degrees(math.atan2(dy, dx))
            if a < -90:
                a += 360
            t = (a - A_ROOT) / (A_TIP - A_ROOT)
            if not 0.0 <= t <= 1.0:
                continue
            w = blade_width(t)
            d = R - r
            if 0 <= d <= w:
                info[(x, y)] = (t, d, w)
    # clean-up: drop orphan / spur pixels (fewer than 2 orthogonal neighbours) so the arcs stay smooth
    for _ in range(2):
        drop = [p for p in info
                if sum((p[0] + dx, p[1] + dy) in info for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))) < 2
                and info[p][0] < 0.97]
        for p in drop:
            del info[p]
    return info


def blade(cv, info):
    def inside(x, y):
        return (x, y) in info

    for (x, y), (t, d, w) in info.items():
        outer = not inside(x, y - 1) and y + 0.5 < CY or d < 0.9
        # cutting edge: pixel whose neighbour towards the arc centre is outside the blade
        sx = 1 if CX > x + 0.5 else -1
        sy = 1 if CY > y + 0.5 else -1
        inner = not inside(x + sx, y) or not inside(x, y + sy)
        f = d / max(w, 0.01)
        if t > 0.9:
            ch = "O" if d < 0.9 else "e"
        elif d < 1.0 or (outer and not inner):
            ch = "O"
        elif inner:
            ch = "e"
        elif d < 2.0:
            ch = "Q"
        elif d < 3.0 and w > 5.5:
            ch = "P"
        elif f < 0.5:
            ch = "B"
        elif f < 0.75:
            ch = "m"
        else:
            ch = "b"
        if t < 0.04 and ch not in "Oe":
            ch = "h"
        cv.set(x, y, ch)
    tip = min(info, key=lambda p: (info[p][0] < 0.95, -p[1], p[0]))
    cv.set(*tip, "E")
    return info


def snath(cv, top=8, wrap=range(-24, -15)):
    """3-px staircase: row y covers x = 31-y .. 33-y (light upper-left like vanilla sticks). Grip wrap: light
    bands across the shaft (constant x - y), 2 px wide, split by 1-px dark seams."""
    for y in range(top, 30):
        x0 = 31 - y
        for i, ch in enumerate(("W", "w", "k")):
            x = x0 + i
            u = x - y
            if u in wrap:  # leather wrap: 2 light rows, 1 dark seam, light on the upper-left
                seam = (u - wrap.start) % 3 == 2
                ch = "r" if seam or i == 2 else "R"
            cv.set(x, y, ch)


def pommel(cv):
    cv.put([(0, 30), (1, 31), (0, 31), (2, 31)], "p")
    cv.put([(1, 29), (0, 29), (1, 28)], "q")
    cv.put([(1, 30), (2, 30)], "y")


def collar(cv):
    """Ferrule across the top of the snath (x-y = 12..14, x+y = 29..35)."""
    for x in range(N):
        for y in range(N):
            if 12 <= x - y <= 14 and 29 <= x + y <= 35:
                s = x + y
                ch = "C" if s <= 30 else ("x" if s >= 34 else "c")
                cv.set(x, y, ch)


MEDALLION = {   # 8x8 hand-drawn medallions centred on the collar (origin = top-left texel)
    "balance": ((19, 6), [   # yin-yang: gold rim, white lobe on top-left with an onyx eye and vice versa
        "..xxxx..",
        ".xGGGGx.",
        "xGGgGGgx",
        "xGGGGggx",
        "xGGggggx",
        "xGggGggx",
        ".xggggx.",
        "..xxxx..",
    ]),
    "celestial": ((18, 5), [   # four-point gold star, white-hot core
        "....g....",
        "....G....",
        "...gGg...",
        "..gGXGg..",
        "gGGXXXGGg",
        "..gGXGg..",
        "...gGg...",
        "....G....",
        "....g....",
    ]),
    "voidbound": ((19, 6), [   # almond void eye
        "........",
        "..xxxx..",
        ".xgGGgx.",
        "xgGXXGgx",
        "xgGXXGgx",
        ".xgGGgx.",
        "..xxxx..",
        "........",
    ]),
    "sith": ((19, 6), [   # blood rhombus in black steel
        "...xx...",
        "..xGgx..",
        ".xGXGgx.",
        "xGGGgggx",
        "xGGggggx",
        ".xGgggx.",
        "..xggx..",
        "...xx...",
    ]),
    "living": ((19, 6), [   # living crystal with two leaves
        "...xx.Cc",
        "..xGgxCc",
        ".xGXGgx.",
        "xGGGgggx",
        "xGGggggx",
        "CxGgggx.",
        "Ccxggx..",
        ".c.xx...",
    ]),
}


def medallion(cv, kind):
    (ox, oy), grid = MEDALLION[kind]
    for j, row in enumerate(grid):
        for i, ch in enumerate(row):
            if ch != ".":
                cv.set(ox + i, oy + j, ch)


def build(kind):
    cv = Canvas()
    blade(cv, blade_shape())
    snath(cv)
    pommel(cv)
    collar(cv)
    medallion(cv, kind)
    rows = cv.rows()
    depth = [[0 if ch == "." else DEPTH.get(ch, 2) for ch in r] for r in rows]
    return rows, depth


# ------------------------------------------------------------------ palettes
def _h(s):
    s = s.lstrip("#")
    return tuple(int(s[i:i + 2], 16) for i in (0, 2, 4))


# Ramps are hue-shifted: shadows cooler / more saturated, highlights warmer / lighter.
PALETTES = {
    "living": {   # living green crystal blade, bark snath, leaf motif (15 colours)
        "O": "#0f3418", "Q": "#b6ee7c", "P": "#2f7a2e", "h": "#2f7a2e",
        "B": "#6cc24c", "m": "#3f9a3a", "b": "#246a34",
        "e": "#d4ffa4", "E": "#ffffff",
        "c": "#2f7a2e", "C": "#b6ee7c", "x": "#2a1a0c", "g": "#178a52", "G": "#54e08e", "X": "#e0ffe8",
        "k": "#2a1a0c", "w": "#5a3e20", "W": "#8a6434", "r": "#2a1a0c", "R": "#a88450",
        "p": "#2a1a0c", "q": "#5a3e20", "y": "#54e08e",
    },
    "voidbound": {   # obsidian blade with a magenta void edge, void eye
        "O": "#07040c", "Q": "#6a4a94", "P": "#1a0e2a", "h": "#1a0e2a",
        "B": "#3a2458", "m": "#28183e", "b": "#1a0f2c",
        "e": "#f05ce4", "E": "#ffe0fc",
        "c": "#1d1030", "C": "#4a2e70", "x": "#07040c", "g": "#b62cc4", "G": "#ff7cee", "X": "#ffffff",
        "k": "#07040c", "w": "#1d1230", "W": "#3a2656", "r": "#5c1466", "R": "#c42cb8",
        "p": "#07040c", "q": "#4a2e70", "y": "#ff7cee",
    },
    "sith": {   # crimson blade on a black spine, black snath, blood gem
        "O": "#140608", "Q": "#5a4a52", "P": "#24161a", "h": "#24161a",
        "B": "#d8403a", "m": "#a8182a", "b": "#6c0a1e",
        "e": "#ffa08a", "E": "#fff0e8",
        "c": "#24161a", "C": "#5a4a52", "x": "#0a0406", "g": "#8a0a1a", "G": "#f0483a", "X": "#ffc0a8",
        "k": "#0a0406", "w": "#1e1216", "W": "#3a262c", "r": "#4a0812", "R": "#b41e2c",
        "p": "#0a0406", "q": "#5a4a52", "y": "#f0483a",
    },
    "balance": {   # gold blade, onyx snath with gold bands, yin-yang medallion
        "O": "#5a3a04", "Q": "#fff7a8", "P": "#c2810e", "h": "#c2810e",
        "B": "#fdf55f", "m": "#e9b115", "b": "#c2810e",
        "e": "#fffbd8", "E": "#ffffff",
        "c": "#8a5a06", "C": "#fdf55f", "x": "#8a5a06", "g": "#1c1a22", "G": "#f6f4ea", "X": "#1c1a22",
        "k": "#121016", "w": "#2a2732", "W": "#4a4656", "r": "#8a5a06", "R": "#fdf55f",
        "p": "#5a3a04", "q": "#e9b115", "y": "#fff7a8",
    },
    "celestial": {   # sky-crystal blade on a white-gold spine, ivory snath, gold star
        "O": "#173f78", "Q": "#fff7a8", "P": "#e9b115", "h": "#c2810e",
        "B": "#a6e4ff", "m": "#62c0f4", "b": "#3d8ad8",
        "e": "#f2feff", "E": "#ffffff",
        "c": "#c2810e", "C": "#fdf55f", "x": "#8a5a06", "g": "#e9b115", "G": "#fdf55f", "X": "#ffffff",
        "k": "#8e8872", "w": "#d6d0b8", "W": "#f8f6ee", "r": "#c2810e", "R": "#fdf55f",
        "p": "#8a5a06", "q": "#e9b115", "y": "#a6e4ff",
    },
}
PALETTES = {k: {c: _h(v) for c, v in p.items()} for k, p in PALETTES.items()}

GLOW = {
    "living": "eEX",
    "voidbound": "eEGX",
    "sith": "",
    "balance": "eE",
    "celestial": "eEX",
}
