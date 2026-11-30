"""Heraldic shields for Living, Voidbound, Balance and Celestial (front 14x22 texels, back 14x22).

Heater shape (flat top with bevelled corners, straight sides, curved to a point), raised rim with rivets,
a boss in the centre and the set emblem in relief. Every front letter carries a relief level:
0 = plate surface, 1 = rim / emblem (+1 px), 2 = boss / rivets / gem (+2 px).
"""
from __future__ import annotations

import math

W, H = 14, 22
CX, CY = 7.0, 9.5  # boss centre (texel units, pixel centres at +0.5)


def half_width(y):
    if y <= 10:
        return 7.0
    return 7.0 * (1 - ((y + 0.5 - 10.5) / 11.6) ** 1.9)


def in_shape(x, y):
    if not (0 <= x < W and 0 <= y < H):
        return False
    if y == 0 and x in (0, W - 1):
        return False
    return abs(x + 0.5 - W / 2) < half_width(y)


SHAPE = {(x, y) for y in range(H) for x in range(W) if in_shape(x, y)}


def is_rim(x, y):
    return any((x + dx, y + dy) not in SHAPE for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)))


RIM = {p for p in SHAPE if is_rim(*p)}
INNER = {p for p in SHAPE - RIM if any((p[0] + dx, p[1] + dy) in RIM for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)))}


def rim_light(x, y):
    """Top/left rim pixels catch the light (top-left light like vanilla items)."""
    return (x, y - 1) not in SHAPE or ((x - 1, y) not in SHAPE and y < 16) or x + 0.5 < W / 2 and y > 10


class Face:
    def __init__(self):
        self.ch = {}
        self.lv = {}

    def set(self, x, y, ch, lv=None):
        if (x, y) in SHAPE:
            self.ch[(x, y)] = ch
            if lv is not None:
                self.lv[(x, y)] = lv

    def rows(self):
        return ["".join(self.ch.get((x, y), ".") for x in range(W)) for y in range(H)]

    def levels(self):
        return [[self.lv.get((x, y), 0) if (x, y) in SHAPE else -1 for x in range(W)] for y in range(H)]


def base(face, field):
    for (x, y) in SHAPE:
        face.set(x, y, field(x, y), 0)
    for (x, y) in INNER:
        face.set(x, y, "u", 0)
    for (x, y) in RIM:
        face.set(x, y, "A" if rim_light(x, y) else "a", 1)


RIVETS = [(2, 0), (W - 3, 0), (0, 5), (W - 1, 5), (0, 11), (W - 1, 11), (2, 17), (W - 3, 17)]


def rivets(face, ch="i", pts=None):
    for (x, y) in pts or RIVETS:
        if (x, y) in RIM:
            face.set(x, y, ch, 2)


def disc(cx, cy, r):
    return {(x, y) for y in range(H) for x in range(W) if (x + 0.5 - cx) ** 2 + (y + 0.5 - cy) ** 2 <= r * r}


def shade_disc(face, pts, cx, cy, dark, mid, light, hi, lv):
    for (x, y) in pts:
        s = (x + 0.5 - cx) + (y + 0.5 - cy)  # negative = upper left (lit)
        ch = hi if s < -2.2 else (light if s < -0.6 else (mid if s < 1.2 else dark))
        face.set(x, y, ch, lv)


def overlay(face, art, legend):
    """Hand-drawn overlay: rows of W chars ('.' = keep), legend letter -> (palette letter, relief level)."""
    for y, row in enumerate(art):
        for x, ch in enumerate(row):
            if ch != ".":
                pch, lv = legend[ch]
                face.set(x, y, pch, lv)


FIELD_ONLY = lambda: SHAPE - RIM - INNER  # noqa: E731


# ------------------------------------------------------------------ Living: root border, tree crest, crystal boss
LIVING_TREE = [
    "..............",
    "..............",
    "..............",
    ".....oLLo.....",
    "....oLHHLlo...",
    "...oLHLLLllo..",
    "..oLHLLlLllo..",
    "..oLLLlllllo..",
    "..olLlloolllo.",
    "...ollo..oloo.",
    "....oo.tT.oo..",
    "......tTTt....",
    "......tTTt....",
    "......tTTt....",
    "......tTTt....",
    "......tTTt....",
    ".....tTTTTt...",
    "....tT.tt.Tt..",
    "...tT..tt..Tt.",
    "..............",
    "..............",
    "..............",
]


def living():
    f = Face()
    base(f, lambda x, y: "F" if (x * 3 + (y // 3)) % 5 == 0 else ("d" if (x * 3 + (y // 4)) % 7 == 3 else "f"))
    # twisted root rim: light/dark twist instead of a straight band
    for (x, y) in RIM:
        tw = (x + y) % 3
        f.set(x, y, "A" if tw == 0 or (tw == 2 and rim_light(x, y)) else "a", 1)
    overlay(f, LIVING_TREE, {"o": ("e", 1), "L": ("L", 1), "l": ("l", 1), "H": ("H", 1), "T": ("T", 1), "t": ("t", 1)})
    # living crystal boss where crown and trunk meet
    overlay(f, [""] * 8 + ["......SS......", ".....sSCc.....", ".....CCcc.....", "......cc......"],
            {"S": ("S", 2), "s": ("s", 2), "C": ("C", 2), "c": ("c", 2)})
    rivets(f, "g")
    for (x, y) in ((1, 1), (W - 2, 1), (0, 14), (W - 1, 8)):
        f.set(x, y, "M", 1)
    return f


# ------------------------------------------------------------------ Voidbound: shard border, void eye boss
VOID_EYE = [
    "..............", "..............", "..............", "..............", "..............",
    "..............", "..............",
    "....eeeeee....",
    "..eeEEEEEEee..",
    ".eeEELLHLEEee.",
    ".eeELLHhLLEee.",
    "..eeEEhhEEee..",
    "....eeeeee....",
]


def voidbound():
    f = Face()
    # large obsidian facets: lighter upper-left planes split by diagonal seams
    base(f, lambda x, y: "F" if (x - y) % 9 in (1, 2) and x + y < 16 else ("d" if (x + y) % 9 == 0 else "f"))
    # obsidian shard teeth pointing inward from the rim
    for (x, y, ch) in ((1, 3, "A"), (2, 4, "A"), (1, 4, "a"), (12, 3, "A"), (11, 4, "a"), (12, 4, "a"),
                       (1, 15, "A"), (2, 15, "a"), (12, 15, "a"), (11, 15, "a"), (6, 19, "A"), (7, 19, "a"),
                       (6, 18, "a"), (7, 2, "A"), (6, 2, "A"), (6, 1, "A"), (7, 1, "a")):
        f.set(x, y, ch, 1)
    # magenta cracks radiating from the eye (glowing veins in the plate)
    for pts in (((7, 2), (7, 3), (6, 3), (6, 4), (6, 5), (7, 5), (7, 6)),
                ((3, 5), (3, 6), (4, 6), (4, 7)), ((10, 5), (10, 6), (9, 6), (9, 7)),
                ((6, 13), (6, 14), (7, 14), (7, 15), (7, 16), (6, 16), (6, 17))):
        for (x, y) in pts:
            f.set(x, y, "E", 0)
    overlay(f, VOID_EYE, {"e": ("e", 1), "E": ("E", 2), "L": ("L", 2), "H": ("H", 2), "h": ("h", 2)})
    rivets(f, "i", [(0, 5), (W - 1, 5), (0, 11), (W - 1, 11), (6, 21), (7, 21)])
    return f


# ------------------------------------------------------------------ Balance: slate field, sun rays, yin-yang boss
BAL_YY = [
    "..............", "..............", "..............", "..............", "..............", "..............",
    ".....rRRRr....",
    "....rYYYZZr...",
    "...rYYYZZZZr..",
    "...RYYZYZZZr..",
    "...RYYYYZZZr..",
    "...rYYYYZZZr..",
    "...rYYYZYZZr..",
    "....rYYZZZr...",
    ".....rrrrr....",
]


def balance():
    f = Face()
    base(f, lambda x, y: "D" if (x + 2 * y) % 7 == 0 else "d")
    # gold sun rays around the boss: long on the axes and diagonals, short in between
    cx, cy = 7.0, 10.5
    for k in range(16):
        a = k * math.pi / 8
        ln = 7.0 if k % 2 == 0 else 5.4
        rr = 4.4
        while rr <= ln:
            x, y = int(cx + rr * math.cos(a)), int(cy + rr * math.sin(a))
            if (x, y) in FIELD_ONLY():
                f.set(x, y, "L" if k % 2 == 0 else "l", 1)
            rr += 0.5
    overlay(f, BAL_YY, {"r": ("l", 1), "R": ("L", 1), "Y": ("Y", 2), "Z": ("Z", 2)})
    # the yin-yang S-curve eyes
    f.set(5, 12, "Z", 2)
    f.set(9, 9, "Y", 2)
    rivets(f, "i")
    return f


# ------------------------------------------------------------------ Celestial: sky field, winged star boss
CEL_STAR = [
    "..............", "..............", "..............",
    "......HL......",
    "......HL......",
    "..V...HL...V..",
    "..wV..HL..VW..",
    "..wwV.HL.VWW..",
    "...wwwHLWWW...",
    "..HLLLHXLLll..",
    "...llLCXllll..",
    "...WW.lL.WW...",
    "....W.lL.W....",
    "......ll......",
    "......l.......",
]


def celestial():
    f = Face()
    base(f, lambda x, y: "F" if y < 7 else ("f" if y < 15 else "d"))
    for (x, y) in ((3, 3), (10, 3), (2, 16), (11, 16), (4, 18), (9, 18)):
        f.set(x, y, "S", 0)
    overlay(f, CEL_STAR, {"H": ("H", 1), "L": ("L", 1), "l": ("l", 1), "w": ("w", 1), "W": ("W", 1), "V": ("V", 1),
                          "X": ("C", 2), "C": ("c", 2)})
    for (x, y) in ((6, 8), (7, 8), (5, 9), (8, 9), (5, 10), (8, 10), (6, 11), (7, 11)):
        f.lv[(x, y)] = 2  # star centre stands out as the boss
    rivets(f, "i")
    return f


def back(kind):
    """Back of the plate as seen from behind (first-person idle view): planks or slabs, two straps across, a
    riveted backing plate behind the boss and a rim."""
    rows = []
    for y in range(H):
        r = []
        for x in range(W):
            if (x, y) not in SHAPE:
                r.append(".")
            elif (x, y) in RIM:
                r.append("a")
            elif y in (5, 15) or (4 <= x <= 9 and 8 <= y <= 12):
                plate_edge = y not in (5, 15) and (x in (4, 9) or y in (8, 12))
                r.append("i" if (x, y) in ((4, 8), (9, 8), (4, 12), (9, 12), (2, 5), (11, 5), (3, 15), (10, 15))
                         else ("a" if plate_edge else "A"))
            elif kind == "living":
                r.append("d" if x % 4 == 1 else ("F" if x % 4 == 3 else "f"))
            elif kind == "voidbound":
                r.append("F" if (x // 4 + y // 6) % 2 else "f")
            elif kind == "balance":
                r.append("D" if x % 4 == 1 else "d")
            else:
                r.append("W" if x % 4 == 1 else "w")
        rows.append("".join(r))
    return rows


def _h(s):
    s = s.lstrip("#")
    return tuple(int(s[i:i + 2], 16) for i in (0, 2, 4))


PALETTES = {
    "living": {"f": "#3a2716", "F": "#4a321c", "d": "#2e1f12", "u": "#22170c", "A": "#8a6236", "a": "#4a321c",
               "e": "#1c4a1e", "l": "#2e7a2c", "L": "#4ea83c", "H": "#94d860", "T": "#9a7040", "t": "#6a4a28",
               "c": "#0e5a32", "C": "#1e9a56", "s": "#5ed890", "S": "#d2ffe2", "g": "#4ed68a", "M": "#6ea436",
               "h": "#2a1c10", "w": "#68482a", "i": "#6ea436"},
    "voidbound": {"f": "#1d1230", "F": "#2c1c46", "d": "#140b22", "u": "#0b0612", "A": "#5a3a8a", "a": "#2c1a48",
                  "e": "#0b0612", "E": "#c42cb8", "L": "#ff7cee", "H": "#fff0fe", "h": "#ffc4f6", "i": "#ff7cee",
                  "w": "#2c1c46"},
    "balance": {"F": "#f6f4ea", "f": "#dcd8ca", "d": "#24212c", "D": "#363240", "u": "#8a6210", "A": "#fde45a",
                "a": "#c0860e", "L": "#f6d23c", "l": "#d49a14", "H": "#fffbb0", "Y": "#fbfaf3", "Z": "#18161d",
                "i": "#fffbb0", "w": "#dcd8ca"},
    "celestial": {"F": "#62c0f4", "f": "#3d93dc", "d": "#2f78c0", "u": "#b07a10", "A": "#fde45a", "a": "#c0860e",
                  "S": "#effcff", "w": "#ffffff", "W": "#e3dfcc", "V": "#a6b8cc", "L": "#f6d23c", "l": "#d49a14",
                  "H": "#fffbb0", "c": "#62c0f4", "C": "#effcff", "i": "#fffbb0"},
}
PALETTES = {k: {c: _h(v) for c, v in p.items()} for k, p in PALETTES.items()}
HANDLE = {"living": ("#68482a", "#4a321c"), "voidbound": ("#2c1c46", "#1d1230"),
          "balance": ("#f6d23c", "#c0860e"), "celestial": ("#f8f6ee", "#c9c2a8")}
HANDLE = {k: (_h(a), _h(b)) for k, (a, b) in HANDLE.items()}

FRONTS = {"living": living, "voidbound": voidbound, "balance": balance, "celestial": celestial}
