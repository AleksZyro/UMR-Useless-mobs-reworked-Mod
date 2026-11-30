"""Reaper scythes for all five sets (Living, Voidbound, Sith, Balance, Celestial), 32x32 texels.

Layout (same as the in-game verified Balance/Celestial scythes): snath as a vanilla 3-px staircase from the
pommel at the bottom left (grip around texel (3, 28)) up to the collar at the top right; the blade is a big
crescent hanging from the collar to the left, spine (back) on the outer arc, cutting edge on the inner arc.

Every pixel gets a role letter and a depth (px of extrusion, centred on the item plane):
  blade:  O outline/spine top, P spine, Q spine light, b face shadow, m face mid, B face light,
          v motif dark, V motif light, e edge, E edge tip/sparkle, h heel/tang
  collar: c dark, C light, x rim, g gem dark, G gem light, X gem core
  snath:  k dark, w mid, W light, r wrap dark, R wrap light, n nib dark, N nib light
  pommel: p dark, q light, y cap gem
Palettes map role letters to RGB per set; the glowing letters per set go into the glowmask.
"""
from __future__ import annotations

import math

N = 32
DEPTH = {
    "O": 3, "P": 3, "Q": 3, "h": 3,
    "b": 2, "m": 2, "B": 2, "v": 2, "V": 2,
    "e": 1, "E": 1,
    "c": 3, "C": 3, "x": 3, "g": 4, "G": 4, "X": 4,
    "k": 2, "w": 2, "W": 2, "r": 3, "R": 3, "n": 2, "N": 2,
    "p": 3, "q": 3, "y": 4,
}

# arc geometry: spine circle centre / radius, blade from the root angle to the tip angle (deg, y up)
CX, CY, R = 16.6, 20.0, 16.4
A_ROOT, A_TIP = 52.0, 168.0


def _polar(x, y):
    dx, dy = x + 0.5 - CX, CY - (y + 0.5)
    return math.hypot(dx, dy), math.degrees(math.atan2(dy, dx))


def blade_width(t):
    """Blade depth (spine to edge) along the blade: broad at the heel, long taper to a needle tip."""
    if t < 0.08:
        return 6.5 + 2.0 * (t / 0.08)
    return 1.0 + 7.5 * (1 - ((t - 0.08) / 0.92) ** 2.2)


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


def blade(cv, notched=False, spikes=False):
    """Paint the crescent. Returns {(x, y): (t, f, d, w)}: t along the blade (0 heel .. 1 tip), f across it
    (0 spine .. 1 edge), d distance from the spine in px, w local blade width."""
    info = {}
    for y in range(N):
        for x in range(N):
            r, a = _polar(x, y)
            t = (a - A_ROOT) / (A_TIP - A_ROOT)
            if not -0.06 <= t <= 1.0:
                continue
            w = blade_width(max(t, 0.0))
            d = R - r
            if 0 <= d <= w:
                info[(x, y)] = (t, d / w, d, w)
    for (x, y), (t, f, d, w) in info.items():
        # neighbours towards the arc centre missing -> this pixel is on the cutting edge
        sx = 1 if CX > x + 0.5 else -1
        sy = 1 if CY > y + 0.5 else -1
        inner = (x + sx, y) not in info or (x, y + sy) not in info
        if d < 1.0:
            ch = "O"
        elif d < 2.0 and t < 0.9:
            ch = "Q"
        elif d < 3.0 and t < 0.8 and f < 0.6:
            ch = "P"
        elif inner:
            ch = "e"
        elif f > 0.72:
            ch = "b"
        elif f > 0.45:
            ch = "m"
        else:
            ch = "B"
        if t > 0.9 and d >= 1.0:
            ch = "e"
        if t < 0.0:
            ch = "h"  # heel behind the collar
        cv.set(x, y, ch)
    tip = min(info, key=lambda p: (p[0], -p[1]))
    cv.set(*tip, "E")
    if notched:  # Sith: three bites out of the spine
        for tn in (0.28, 0.44, 0.60):
            a = math.radians(A_ROOT + tn * (A_TIP - A_ROOT))
            ux, uy = math.cos(a), -math.sin(a)
            for i in (0, 1):
                px, py = CX + (R - 0.5 - i) * ux, CY + (R - 0.5 - i) * uy
                cv.set(int(px), int(py), ".")
            bx, by = int(CX + (R - 1.5) * ux), int(CY + (R - 1.5) * uy)
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (1, 1), (-1, 1)):
                if cv.get(bx + dx, by + dy) in "QP":
                    cv.set(bx + dx, by + dy, "O")
    if spikes:  # Voidbound: obsidian shards standing out of the spine
        for tn, ln in ((0.18, 2), (0.34, 3), (0.50, 2), (0.66, 2)):
            a = math.radians(A_ROOT + tn * (A_TIP - A_ROOT))
            ux, uy = math.cos(a), -math.sin(a)
            for i in range(1, ln + 1):
                px, py = CX + (R + i - 0.5) * ux, CY + (R + i - 0.5) * uy
                cv.set(int(px), int(py), "Q" if i == ln else "O")
    return info


def snath(cv, top=8, wraps=()):
    """3-px staircase: row y covers x = 31-y .. 33-y; light on the upper left like vanilla sticks."""
    for y in range(top, 30):
        x0 = 31 - y
        pat = ("R", "r", "k") if y in wraps else ("W", "w", "k")
        for i, ch in enumerate(pat):
            cv.set(x0 + i, y, ch)


def nib(cv, y=19, length=3):
    """Second handle (nib): peg standing up-left, perpendicular to the snath, with a knob."""
    x0 = 31 - y
    for i in range(1, length + 1):
        cv.set(x0 - i, y - i, "N")
        cv.set(x0 - i + 1, y - i, "n")
    kx, ky = x0 - length, y - length
    cv.put([(kx - 1, ky), (kx, ky - 1), (kx - 1, ky - 1)], "N")
    cv.put([(kx - 2, ky - 1), (kx - 1, ky - 2)], "n")
    cv.set(kx - 2, ky - 2, "n")


def pommel(cv):
    cv.put([(1, 29), (1, 30), (2, 30), (2, 31), (1, 31), (0, 30)], "p")
    cv.put([(2, 29), (1, 28), (3, 29)], "q")
    cv.set(0, 31, "y")


def collar(cv, gem=True):
    """Ferrule across the top of the snath (x-y = 12..14, x+y = 29..35: 2 px wider than the snath on each
    side), 3 px deep, set gem in the middle (4 px)."""
    for x in range(N):
        for y in range(N):
            if 12 <= x - y <= 14 and 29 <= x + y <= 35:
                s = x + y
                ch = "C" if s <= 30 or (x - y == 12 and s < 33) else ("x" if s >= 34 or x - y == 14 else "c")
                cv.set(x, y, ch)
    if gem:
        cv.put([(22, 9), (22, 10)], "G")
        cv.put([(23, 9), (23, 10)], "g")
        cv.set(22, 9, "X")


# ------------------------------------------------------------------ set motifs
def motif_living(cv, info):
    # leaf: light midrib along the blade, side veins running to the edge
    for (x, y), (t, f, d, w) in info.items():
        if cv.get(x, y) in "bmB" and 0.0 < t < 0.86 and abs(d - 0.55 * w) < 0.55:
            cv.set(x, y, "V")
    for (x, y), (t, f, d, w) in info.items():
        if cv.get(x, y) in "bm" and f > 0.6 and round(t * 40 - f * 4) % 6 == 0:
            cv.set(x, y, "v")


def motif_void(cv, info):
    # obsidian facets: light shard lines across the face
    for (x, y), (t, f, d, w) in info.items():
        if cv.get(x, y) in "bmB" and round(t * 26 - f * 3) % 6 == 0:
            cv.set(x, y, "V" if f > 0.6 else "B")
        elif cv.get(x, y) == "B":
            cv.set(x, y, "m")


def motif_sith(cv, info):
    # blood groove: dark fuller along the blade
    for (x, y), (t, f, d, w) in info.items():
        if cv.get(x, y) in "bmB" and 0.05 < t < 0.82 and abs(d - 0.5 * w) < 0.5:
            cv.set(x, y, "v")


def motif_balance(cv, info):
    # face split: ivory half at the heel, onyx half towards the tip, gold seam between them
    for (x, y), (t, f, d, w) in info.items():
        ch = cv.get(x, y)
        if ch in "bmB":
            if abs(t - 0.47) < 0.03:
                cv.set(x, y, "P")
            elif t < 0.47:
                cv.set(x, y, "V" if ch != "b" else "B")
            else:
                cv.set(x, y, "v" if ch != "B" else "b")


def motif_celestial(cv, info):
    # crystal facets: alternating light/dark bands and a bright core line
    for (x, y), (t, f, d, w) in info.items():
        if cv.get(x, y) in "bmB":
            band = round(t * 14 + f * 2.5) % 3
            cv.set(x, y, "B" if band == 0 else ("m" if band == 1 else "b"))
            if t < 0.86 and abs(d - 0.6 * w) < 0.5:
                cv.set(x, y, "V")


def collar_yinyang(cv):
    # 4x4 yin-yang gem on the ferrule: white half (G) with a black eye, black half (g) with a white eye
    cv.put([(22, 7), (21, 8), (21, 9), (22, 9), (22, 10)], "G")
    cv.put([(23, 7), (23, 8), (24, 8), (24, 9), (23, 10)], "g")
    cv.set(22, 8, "X")
    cv.set(23, 9, "G")


def collar_star(cv):
    # gold four-point star gem, white feather wings sweeping out of both sides of the ferrule
    cv.put([(22, 7), (21, 9), (24, 9), (22, 11), (23, 8), (22, 10)], "G")
    cv.put([(22, 9), (23, 9), (22, 8), (23, 10)], "G")
    cv.set(22, 9, "X")
    # swept feather wing out of the lower-right side of the ferrule: three feathers, light edge on top
    cv.put([(25, 10), (26, 10), (27, 10), (28, 10), (29, 9), (30, 8)], "R")
    cv.put([(26, 11), (27, 11), (28, 11), (29, 11), (30, 10), (31, 9)], "R")
    cv.put([(26, 12), (27, 12), (28, 12), (29, 12), (30, 12)], "R")
    cv.put([(29, 10), (30, 9), (31, 10), (30, 11), (31, 12), (27, 13), (28, 13), (29, 13), (26, 13)], "r")


def collar_eye(cv):
    # void eye on the ferrule: dark almond with a magenta iris and a white-hot pupil
    cv.put([(20, 9), (21, 8), (24, 11), (25, 10)], "x")
    cv.put([(21, 9), (22, 8), (23, 11), (24, 10)], "g")
    cv.put([(22, 9), (23, 10), (22, 10), (23, 9)], "G")
    cv.set(22, 9, "X")


def collar_crystal(cv):
    # living crystal cluster growing out of the ferrule and heel
    cv.put([(24, 6), (25, 5), (25, 4), (26, 3)], "G")
    cv.put([(25, 6), (26, 5), (26, 4), (24, 7), (27, 4)], "g")
    cv.set(26, 3, "X")
    cv.put([(23, 6)], "G")
    cv.put([(22, 9), (21, 9)], "G")
    cv.set(22, 10, "g")


def root_wraps(cv):
    # roots spiralling around the snath with moss tufts
    for y in (13, 17, 21, 25):
        x0 = 31 - y
        cv.set(x0 - 1, y, "r")
        cv.set(x0, y, "R")
        cv.set(x0 + 1, y, "r")
        cv.set(x0 + 3, y - 1, "r")
    cv.put([(17, 14), (10, 21), (16, 16)], "V")


def build(kind):
    cv = Canvas()
    info = blade(cv, notched=kind == "sith", spikes=kind == "voidbound")
    {"living": motif_living, "voidbound": motif_void, "sith": motif_sith, "balance": motif_balance,
     "celestial": motif_celestial}[kind](cv, info)
    wraps = {"living": (), "voidbound": (14, 15, 22, 23, 26), "sith": (21, 22, 24, 25, 27),
             "balance": (14, 15, 24, 25), "celestial": (14, 18, 22, 26)}[kind]
    snath(cv, wraps=wraps)
    nib(cv, y=19)
    pommel(cv)
    collar(cv, gem=kind == "sith")
    if kind == "living":
        root_wraps(cv)
        collar_crystal(cv)
    elif kind == "voidbound":
        collar_eye(cv)
    elif kind == "balance":
        collar_yinyang(cv)
    elif kind == "celestial":
        collar_star(cv)
    rows = cv.rows()
    if kind == "balance":  # yin below the nib: lower snath black, upper white
        rows = [r if y < 20 else r.replace("W", "1").replace("w", "2").replace("k", "3") for y, r in enumerate(rows)]
    depth = [[0 if ch == "." else DEPTH.get(ch, 2) for ch in r] for r in rows]
    return rows, depth



# ------------------------------------------------------------------ palettes
def _h(s):
    s = s.lstrip("#")
    return tuple(int(s[i:i + 2], 16) for i in (0, 2, 4))


PALETTES = {
    "living": {
        "O": "#123a18", "P": "#2c6a26", "Q": "#4a9a36", "h": "#2c6a26",
        "b": "#2e7a2c", "m": "#3f9a38", "B": "#64bc48", "v": "#235e22", "V": "#a6dc6c",
        "e": "#c8f59a", "E": "#f0ffe0",
        "c": "#48321c", "C": "#8c663a", "x": "#26190f", "g": "#18884c", "G": "#4ed68a", "X": "#d6ffe4",
        "k": "#2c1f12", "w": "#5a3e22", "W": "#86602f", "r": "#3a5c1c", "R": "#6ea436",
        "n": "#48321c", "N": "#86602f", "p": "#2c1f12", "q": "#6a4a28", "y": "#4ed68a",
    },
    "voidbound": {
        "O": "#0b0612", "P": "#24143a", "Q": "#4a2e70", "h": "#24143a",
        "b": "#1d1030", "m": "#2c1a48", "B": "#43286a", "v": "#c42cb8", "V": "#ff7cee",
        "e": "#e04cd6", "E": "#ffdcfc",
        "c": "#1d1030", "C": "#4a2e70", "x": "#0b0612", "g": "#c42cb8", "G": "#ff7cee", "X": "#ffe8fc",
        "k": "#0b0612", "w": "#1d1230", "W": "#32204c", "r": "#8a1e82", "R": "#e04cd6",
        "n": "#1d1230", "N": "#4a2e70", "p": "#0b0612", "q": "#4a2e70", "y": "#ff7cee",
    },
    "sith": {
        "O": "#2a0408", "P": "#5c0a14", "Q": "#86141e", "h": "#5c0a14",
        "b": "#7a0e18", "m": "#a01822", "B": "#c83430", "v": "#50060e", "V": "#e86050",
        "e": "#ff9a84", "E": "#ffe0d6",
        "c": "#3a3a44", "C": "#8e8a98", "x": "#18141a", "g": "#86141e", "G": "#e03a36", "X": "#ffb4a0",
        "k": "#0e080a", "w": "#22141a", "W": "#3a242a", "r": "#5c0a14", "R": "#a01822",
        "n": "#22141a", "N": "#3a242a", "p": "#18141a", "q": "#6a6670", "y": "#e03a36",
    },
    "balance": {
        "O": "#5e400e", "P": "#d49a14", "Q": "#f6d23c", "h": "#d49a14",
        "b": "#2a2732", "m": "#2a2732", "B": "#c8c4b6", "v": "#18161d", "V": "#f6f4ea",
        "e": "#fff07a", "E": "#ffffd8",
        "c": "#9a6a10", "C": "#e9b115", "x": "#5e400e", "g": "#18161d", "G": "#f6f4ea", "X": "#18161d",
        "k": "#8d8a7d", "w": "#d6d3c6", "W": "#f6f4ea", "r": "#b07a10", "R": "#f6d23c",
        "1": "#423e4c", "2": "#2a2732", "3": "#121016",
        "n": "#5e400e", "N": "#e9b115", "p": "#5e400e", "q": "#e9b115", "y": "#fff07a",
    },
    "celestial": {
        "O": "#6a4a0c", "P": "#d49a14", "Q": "#f6d23c", "h": "#d49a14",
        "b": "#3d93dc", "m": "#62c0f4", "B": "#a6e4ff", "v": "#2f78c0", "V": "#e6faff",
        "e": "#f2feff", "E": "#ffffff",
        "c": "#b07a10", "C": "#fde45a", "x": "#6a4a0c", "g": "#e9b115", "G": "#fdff76", "X": "#ffffff",
        "k": "#9a937a", "w": "#e3dfcc", "W": "#f8f6ee", "r": "#d6d0b8", "R": "#ffffff",
        "n": "#9a937a", "N": "#f8f6ee", "p": "#173f78", "q": "#62c0f4", "y": "#a6e4ff",
    },
}
PALETTES = {k: {c: _h(v) for c, v in p.items()} for k, p in PALETTES.items()}

GLOW = {
    "living": "eEX",
    "voidbound": "eEvVGX",
    "sith": "",
    "balance": "eE",
    "celestial": "eEVX",
}
