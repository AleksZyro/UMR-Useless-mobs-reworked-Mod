"""Heraldic shields as painted pieces (Living, Voidbound, Balance, Celestial): 64x64 atlas, 25-45 elements.

Run from the repo root: python tools/item_art/build_shields.py [--out ASSETS_DIR]  (default: the mod assets)

Construction (item px, front = +z / south, plate centred like the in-game tuned shields; display transforms
SHIELD_DISPLAY / SHIELD_BLOCKING_DISPLAY from build_set_items.py are unchanged):
- plate: one 14x22x1 card (x 1..15, y -3..19, z 8..9); the heater outline is an alpha cut-out painted at 2 texels
  per px on front and back, so the plate itself has no stair steps;
- rim: 7 strips (top, two sides, two 22.5 deg and two 45 deg strips for the point), 1 px wide, z 7.75..9.5
  (+0.5 px proud of the face, like the flat relief the owner approved 2026-11-30), lit / shaded strip textures;
- 45 deg rivet studs on the rim joints and the tip hide the strip joints;
- emblem painted onto the plate (leaf, void eye, taiji, star); only the boss is built: an axis collet, a 45 deg
  cube and a small top gem (Balance: an octagonal gold ring of 8 strips around the painted taiji instead);
- back: painted planks / slabs and backing plate, two strap strips and a bracket handle (2 posts + grip) in the
  old handle volume (x 7..9, y 5..11, z 2..8).
Art (palettes, rivet colours) comes from tools/item_art/shield_art.py.
"""
from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import shield_art as A_  # noqa: E402
import material_kit as MK  # noqa: E402
from build_set_items import SHIELD_BLOCKING_DISPLAY, SHIELD_DISPLAY  # noqa: E402

ASSETS = HERE.parents[1] / "src/main/resources/assets/usless_mobs"

NS = "usless_mobs"
T = 64              # atlas size
UVK = 16 / T        # texel -> uv units
PW, PH = 14.0, 22.0  # plate size in px (u right, v down; model x = 1 + u, y = 19 - v)
X0, YTOP = 1.0, 19.0
Z_BACK, Z_FRONT = 8.0, 9.0
RIM_W, RIM_Z0, RIM_Z1 = 1.0, 7.75, 9.5
CUT_INSET = 0.4  # alpha cut-out stays inside the rim strips, so no texel steps show past the rim

# heater outline (u, v), clockwise from the top left
S22, C22 = math.sin(math.radians(22.5)), math.cos(math.radians(22.5))
V_SIDE = 11.0
L22 = 7.2
P22 = (L22 * S22, V_SIDE + L22 * C22)          # (2.755, 17.652)
V_TIP = P22[1] + (7.0 - P22[0])                # 21.897
OUTLINE = [(0, 0), (PW, 0), (PW, V_SIDE), (PW - P22[0], P22[1]), (7.0, V_TIP), (P22[0], P22[1]), (0, V_SIDE)]

# atlas regions (texels)
FRONT = (0, 0)
BACK = (28, 0)
RIM_LIT, RIM_SHADE, RIM_SIDE = (56, 0), (58, 0), (60, 0)   # 2, 2 and 3 texels wide, 44 long
STUD_F, STUD_S = (0, 44), (3, 44)                         # 3x3 front, 3x2 sides
STRAP_F, STRAP_S = (0, 48), (0, 50)                       # 28x2, 28x1
GRIP, POST = (0, 52), (6, 52)                             # 6x12 wrap, 6x9 post
GEM_A, GEM_B, GEM_C = (12, 52), (20, 52), (28, 52)        # boss collet 6x6+sides, 45 deg cube 6x6, top gem 4x4
RING = (36, 52)                                           # balance ring strip 2x9 lit / 2x9 shade / 3x9 side


def r4(v):
    return round(v, 4)


def mix(a, b, t):
    return tuple(int(round(a[i] + (b[i] - a[i]) * t)) for i in range(3))


# ------------------------------------------------------------------------------------------------ geometry helpers
def seg_dist(p, a, b):
    ax, ay = a
    bx, by = b
    dx, dy = bx - ax, by - ay
    t = max(0.0, min(1.0, ((p[0] - ax) * dx + (p[1] - ay) * dy) / (dx * dx + dy * dy)))
    return math.hypot(p[0] - ax - t * dx, p[1] - ay - t * dy)


def inside(p, poly=OUTLINE):
    x, y = p
    c = False
    for i in range(len(poly)):
        (x1, y1), (x2, y2) = poly[i], poly[(i + 1) % len(poly)]
        if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1) + x1:
            c = not c
    return c


def edge_dist(p):
    return min(seg_dist(p, OUTLINE[i], OUTLINE[(i + 1) % len(OUTLINE)]) for i in range(len(OUTLINE)))


class Atlas:
    def __init__(self):
        self.im = Image.new("RGBA", (T, T), (0, 0, 0, 0))

    def put(self, x, y, c):
        if c is not None:
            self.im.putpixel((x, y), tuple(c[:3]) + (255,))

    def fill(self, x0, y0, w, h, fn):
        for j in range(h):
            for i in range(w):
                self.put(x0 + i, y0 + j, fn(i, j))


def uvr(x0, y0, w, h):
    return [r4(x0 * UVK), r4(y0 * UVK), r4((x0 + w) * UVK), r4((y0 + h) * UVK)]


def face(uv, rot=0):
    d = {"uv": uv, "texture": "#0"}
    if rot:
        d["rotation"] = rot
    return d


# ------------------------------------------------------------------------------------------------ painting
class Kind:
    """Per-set painter. pal: shield_art palette (letter -> rgb)."""

    def __init__(self, name, pal):
        self.name, self.pal = name, pal

    def p(self, ch):
        return self.pal[ch]

    # rim strip textures (2 wide, 44 long); col 0 = outer edge
    def rim(self, lit, i, j):
        A, a = self.p("A"), self.p("a")
        mid = mix(A, a, 0.5)
        if lit:
            return A if i == 0 else mid
        return mix(a, (0, 0, 0), 0.25) if i == 0 else a

    def rim_side(self, i, j):
        return mix(self.p("A"), self.p("a"), 0.65) if i < 2 else self.p("a")

    def stud(self):
        return self.p("i")

    def field(self, u, v, i, j):
        raise NotImplementedError

    def emblem(self, u, v, i, j):
        return None

    def back_field(self, ub, v, i, j):
        raise NotImplementedError

    def front(self, u, v, i, j):
        d = edge_dist((u, v))
        if d < RIM_W:
            return self.p("a")
        if d < RIM_W + 0.5:
            return self.p("u")
        e = self.emblem(u, v, i, j)
        return e if e is not None else self.field(u, v, i, j)


class Living(Kind):
    def rim(self, lit, i, j):
        A, a = self.p("A"), self.p("a")
        tw = (j + (1 - i) * 2) % 6  # twisted root: diagonal light/dark bands along the strip
        c = A if tw < 2 else (mix(A, a, 0.5) if tw < 4 else a)
        return c if lit else mix(c, a, 0.45)

    def field(self, u, v, i, j):
        # personality: the forest takes the shield back. Moss creeps up from the foot, vines climb both flanks.
        moss_line = 15.2 + 1.6 * math.sin(u * 1.3) + 0.8 * math.sin(u * 3.1 + 1.0)
        if v > moss_line:
            hh = (i * 73856093 ^ j * 19349663) % 100
            return self.p("H") if hh < 6 else (self.p("L") if hh < 40 else (self.p("l") if hh < 80 else self.p("o")))
        if moss_line - 0.6 < v <= moss_line:
            return self.p("o")
        for side in (-1, 1):
            cx = 7.0 + side * (4.6 + 0.7 * math.sin(v * 0.95))
            if 2.5 < v < moss_line and abs(u - cx) < 0.45:
                return self.p("w") if u < cx else self.p("l")
            if 3 < v < moss_line - 1 and int(v) % 3 == 0:
                lx = cx + side * 0.9
                if abs(u - lx) < 0.55 and (v % 1.0) < 0.7:
                    return self.p("L") if v % 1.0 < 0.35 else self.p("l")
        col = i % 8
        if col == 7:
            return self.p("d")
        if col == 6:
            return mix(self.p("f"), self.p("d"), 0.5)
        if ((j // 3) * 2 + (i // 2) * 5) % 7 == 0:
            return self.p("F")
        return self.p("f")

    def emblem(self, u, v, i, j):
        # living leaf: pointed blade from v 1.6 to 16.6, widest 3.7 px, midrib, veins; light from the upper left
        t = (v - 1.6) / 15.0
        if not 0 <= t <= 1:
            if 6.4 <= u <= 7.6 and 16.6 < v < 18.5:
                return self.p("q") if u > 7 else self.p("r")  # stem down into the boss
            return None
        hw = 3.7 * math.sin(math.pi * t) ** 0.75
        dx = u - 7.0
        if abs(dx) > hw + 0.5:
            return None
        if abs(dx) > hw:
            return self.p("o")
        if abs(dx) < 0.5:
            return self.p("r") if dx < 0 else self.p("q")
        # veins: from the midrib up and out every 2.6 px
        vein = (v + abs(dx) * 0.9) % 2.6
        left = dx < 0
        if vein < 0.5 and abs(dx) < hw - 0.5:
            return self.p("v") if left else self.p("w")
        if left:
            return self.p("H") if (abs(dx) < hw * 0.55 and v < 9.5) else self.p("L")
        return self.p("l") if abs(dx) < hw * 0.6 else self.p("d") if abs(dx) > hw - 0.5 else self.p("l")

    def back_field(self, ub, v, i, j):
        col = i % 8
        return self.p("d") if col == 2 else (self.p("F") if col == 6 else self.p("f"))


class Void(Kind):
    CRACKS = (((7, 2), (7, 3), (6, 3), (6, 4), (6, 5), (7, 5), (7, 6)),
              ((3, 5), (3, 6), (4, 6), (4, 7)), ((10, 5), (10, 6), (9, 6), (9, 7)),
              ((6, 13), (6, 14), (7, 14), (7, 15), (7, 16), (6, 16), (6, 17)))
    TEETH = (((1.0, 2.8), (3.2, 4.4), (1.0, 5.4)), ((13.0, 2.8), (10.8, 4.4), (13.0, 5.4)),
             ((1.6, 14.0), (3.6, 15.4), (2.2, 16.4)), ((12.4, 14.0), (10.4, 15.4), (11.8, 16.4)),
             ((5.8, 1.0), (7.0, 3.0), (8.2, 1.0)), ((6.0, 20.0), (7.0, 17.6), (8.0, 20.0)))

    def field(self, u, v, i, j):
        for tri in self.TEETH:
            if inside((u, v), tri):
                return self.p("A") if (u < 7) else self.p("a")
        for pts in self.CRACKS:
            for a, b in zip(pts, pts[1:]):
                if seg_dist((u, v), (a[0] + 0.5, a[1] + 0.5), (b[0] + 0.5, b[1] + 0.5)) < 0.36:
                    return self.p("E")
        # personality: the eye is watching. Glowing veins run from it to the rim, star dust drifts in the dark.
        dx, dy = u - 7.0, v - 10.0
        r = math.hypot(dx, dy)
        for ang in (200, 245, 295, 340, 25, 70, 110, 155):
            a = math.radians(ang + 6 * math.sin(r * 0.9))
            if 6.2 < r < 12 and abs(-dx * math.sin(a) + dy * math.cos(a)) < 0.3 and dx * math.cos(a) + dy * math.sin(a) > 0:
                return self.p("L") if r < 8 else self.p("E")
        if (i * 2654435761 ^ j * 40503) % 1000 < 22:
            return self.p("h")
        if (u - v) % 9 >= 1 and (u - v) % 9 < 3 and u + v < 16:
            return self.p("F")
        if (u + v) % 9 < 0.5:
            return self.p("d")
        return self.p("f")

    def emblem(self, u, v, i, j):
        # void eye: almond lens centred (7, 10), magenta iris, white-hot pupil
        dx, dy = u - 7.0, v - 10.0
        half_h = 2.9 * (1 - (dx / 6.4) ** 2) if abs(dx) < 6.4 else -1
        if half_h <= 0 or abs(dy) > half_h:
            return None
        if abs(dy) > half_h - 0.55:
            return self.p("e")
        r = math.hypot(dx, dy * 1.15)
        if r < 1.1:
            return self.p("H")
        if r < 1.9:
            return self.p("h") if dx + dy < 0 else self.p("L")
        if r < 2.7:
            return self.p("L") if dx + dy < -0.5 else self.p("E")
        return self.p("E") if abs(dy) < half_h - 1.1 else mix(self.p("E"), self.p("e"), 0.5)

    def back_field(self, ub, v, i, j):
        return self.p("F") if (int(ub) // 4 + int(v) // 6) % 2 else self.p("f")


class Balance(Kind):
    def field(self, u, v, i, j):
        # personality: harmony. Eight gold rays (a compass of the balance) and an inlaid gold border line.
        dx, dy = u - 7.0, v - 10.0
        r = math.hypot(dx, dy)
        for k in range(8):
            a = math.radians(k * 45 + 22.5)
            if 6.3 < r < 9.6 and abs(-dx * math.sin(a) + dy * math.cos(a)) < 0.28 and dx * math.cos(a) + dy * math.sin(a) > 0:
                return self.p("L") if r < 8 else self.p("l")
        if RIM_W + 0.9 < edge_dist((u, v)) < RIM_W + 1.4:
            return self.p("L") if u < 7 else self.p("l")
        return self._field(u, v, i, j)

    def _field(self, u, v, i, j):
        if u < 7:
            return self.p("f") if (i + 2 * j) % 14 == 0 else self.p("F")
        return self.p("D") if (i + 2 * j) % 14 == 0 else self.p("d")

    def emblem(self, u, v, i, j):
        dx, dy = u - 7.0, v - 10.0
        d = math.hypot(dx, dy)
        if d < 3.9:
            # taiji: ivory left / onyx right, S-curve from two half circles, opposite dots
            top, bot = math.hypot(dx, dy + 1.95), math.hypot(dx, dy - 1.95)
            if top < 0.65:
                return self.p("Y")
            if bot < 0.65:
                return self.p("Z")
            if top < 1.95:
                return self.p("Z")
            if bot < 1.95:
                return self.p("Y")
            return self.p("Y") if dx < 0 else self.p("Z")
        if d < 4.4:
            return mix(self.p("Z"), self.p("u"), 0.5)
        if d < 5.4:
            lit = -(dx + dy) / d
            return self.p("H") if lit > 0.6 else (self.p("L") if lit > -0.2 else self.p("l"))
        if d < 5.9:
            return self.p("u")
        if 6.5 <= u <= 7.5 and (v < 4.2 or v > 15.8):
            return self.p("L") if u < 7 else self.p("l")
        return None

    def back_field(self, ub, v, i, j):
        return self.p("D") if i % 8 == 2 else self.p("d")


class Celestial(Kind):
    STARS = ((3, 3), (10, 4), (2, 12), (11, 13), (4, 17), (9, 16), (1, 7), (12, 8), (6, 1))
    CLOUDS = ((1.5, 19.0, 2.0), (4.6, 18.2, 2.2), (8.4, 18.5, 2.3), (12.0, 19.2, 2.0), (6.5, 20.4, 2.0))

    def field(self, u, v, i, j):
        # personality: heaven itself. A cloud bank at the foot, sun rays streaming out behind the star.
        for cx, cy, rr in self.CLOUDS:
            d = math.hypot(u - cx, (v - cy) * 1.2)
            if d < rr:
                if d > rr - 0.5 and v > cy:
                    return self.p("W")
                return self.p("S") if (u - cx) + (v - cy) < -rr * 0.5 else self.p("w")
        dx, dy = u - 7.0, v - 9.0
        r = math.hypot(dx, dy)
        for k in range(16):
            a = math.radians(k * 22.5 + 11.25)
            if 6.0 < r < (11.5 if k % 2 else 8.5) and abs(-dx * math.sin(a) + dy * math.cos(a)) < 0.26 \
                    and dx * math.cos(a) + dy * math.sin(a) > 0:
                return self.p("A") if r < 7.5 else self.p("L")
        return self._field(u, v, i, j)

    def _field(self, u, v, i, j):
        for sx, sy in self.STARS:
            cx, cy = sx + 0.5, sy + 0.5
            if abs(u - cx) < 0.3 and abs(v - cy) < 0.3:
                return self.p("S")
            if (abs(u - cx) < 0.3 and abs(v - cy) < 0.8) or (abs(v - cy) < 0.3 and abs(u - cx) < 0.8):
                return mix(self.p("S"), self.p("F"), 0.55)
        dith = (i + j) % 2
        if v < 6 or (v < 8 and dith):
            return self.p("F")
        if v < 13 or (v < 15 and dith):
            return self.p("f")
        return self.p("d")

    def emblem(self, u, v, i, j):
        # four-point gold star / cross: concave flanks plus a 2 px wide cross bar (rays to v 1 and v 18.4); centre (7, 9)
        dx, dy = u - 7.0, v - 9.0
        A = 5.6
        B = 8.0 if dy < 0 else 9.4
        q = (abs(dx) / A) ** 0.55 + (abs(dy) / B) ** 0.55
        bar = (abs(dx) < 1.0 and abs(dy) < B) or (abs(dy) < 0.95 and abs(dx) < A)
        if q > 1.0 and not bar:
            return None
        edge = q > 0.84 and not (abs(dx) < 0.55 or abs(dy) < 0.5)
        if edge:
            return self.p("a")
        if abs(dx) < 1.0 and abs(dy) < 1.0:
            return self.p("C") if dx + dy < 0 else self.p("c")
        if dx < 0:
            return self.p("H") if dy < 0 else self.p("L")
        return self.p("l") if dy < 0 else self.p("D")

    def back_field(self, ub, v, i, j):
        return self.p("W") if i % 8 == 2 else self.p("w")


def back_paint(k: Kind, ub, v, i, j):
    """Back of the plate as seen from behind (ub = 14 - u)."""
    u = PW - ub
    d = edge_dist((u, v))
    if d < RIM_W:
        return k.p("a")
    # backing plate behind the boss / handle (u 4..10, v 8..13) with four rivets
    if 4.0 <= ub < 10.0 and 7.5 <= v < 13.5:
        for rx, ry in ((4.75, 8.25), (9.25, 8.25), (4.75, 12.75), (9.25, 12.75)):
            if abs(ub - rx) < 0.5 and abs(v - ry) < 0.5:
                return k.p("i")
        if ub < 4.5 or ub >= 9.5 or v < 8.0 or v >= 13.0:
            return k.p("a")
        return k.p("A")
    return k.back_field(ub, v, i, j)


KINDS = {"living": Living, "voidbound": Void, "balance": Balance, "celestial": Celestial}


# ------------------------------------------------------------------------------------------------ elements
def strip(cu, cv, length, angle, z0, z1, lit, extra=0.0):
    """Rim strip: vertical box of RIM_W x length centred at plate (cu, cv), rotated about z by angle (deg, CCW seen
    from the front). Texture: lit/shade strip on front, side strip on the long sides, ends from the side strip."""
    x, y = X0 + cu, YTOP - cv
    h = length / 2 + extra
    reg = RIM_LIT if lit else RIM_SHADE
    n = max(1, min(44, round(length * 2)))
    f = uvr(reg[0], reg[1], 2, n)
    s = uvr(RIM_SIDE[0], RIM_SIDE[1], 3, n)
    end = uvr(RIM_SIDE[0], RIM_SIDE[1], 2, 3)
    el = {"from": [r4(x - RIM_W / 2), r4(y - h), z0], "to": [r4(x + RIM_W / 2), r4(y + h), z1],
          "faces": {"south": face(f), "north": face(f), "west": face(s), "east": face(s),
                    "up": face(end), "down": face(end)}}
    if angle:
        el["rotation"] = {"angle": angle, "axis": "z", "origin": [r4(x), r4(y), r4((z0 + z1) / 2)]}
    return el


def rim_elements():
    els = []
    hw = RIM_W / 2
    # top strip (horizontal: rotated uv) - full width
    reg = uvr(RIM_LIT[0], RIM_LIT[1], 2, 28)
    side = uvr(RIM_SIDE[0], RIM_SIDE[1], 3, 28)
    end = uvr(RIM_SIDE[0], RIM_SIDE[1], 3, 2)
    els.append({"from": [X0, YTOP - RIM_W, RIM_Z0], "to": [X0 + PW, YTOP, RIM_Z1],
                "faces": {"south": face(reg, 270), "north": face(reg, 90), "up": face(side, 90),
                          "down": face(side, 90), "west": face(end), "east": face(end)}})
    # sides: v from RIM_W to V_SIDE (+ a little into the 22.5 strip)
    ln = V_SIDE - RIM_W + 0.3
    els.append(strip(hw, RIM_W + ln / 2, ln, 0, RIM_Z0, RIM_Z1, True))
    els.append(strip(PW - hw, RIM_W + ln / 2, ln, 0, RIM_Z0, RIM_Z1 - 0.04, False))
    # 22.5 deg strips (left: down-right; rotation +22.5 CCW turns the box's -y towards +x)
    n22 = (C22, -S22)  # inward normal of the left 22.5 edge in (u, v) - right and up
    m = ((0 + P22[0]) / 2, (V_SIDE + P22[1]) / 2)
    els.append(strip(m[0] + n22[0] * hw, m[1] + n22[1] * hw, L22 + 0.5, 22.5, RIM_Z0, RIM_Z1 - 0.04, True))
    els.append(strip(PW - m[0] - n22[0] * hw, m[1] + n22[1] * hw, L22 + 0.5, -22.5, RIM_Z0, RIM_Z1, False))
    # 45 deg strips to the tip
    s2 = math.sqrt(0.5)
    m = ((P22[0] + 7.0) / 2, (P22[1] + V_TIP) / 2)
    l45 = math.hypot(7.0 - P22[0], V_TIP - P22[1])
    els.append(strip(m[0] + s2 * hw, m[1] - s2 * hw, l45 + 0.3, 45, RIM_Z0, RIM_Z1, True))
    els.append(strip(PW - m[0] - s2 * hw, m[1] - s2 * hw, l45 + 0.3, -45, RIM_Z0, RIM_Z1 - 0.06, False))
    return els


def stud(cu, cv, size=1.25, z0=9.0, z1=9.8):
    x, y = X0 + cu, YTOP - cv
    h = size / 2
    f = uvr(STUD_F[0], STUD_F[1], 3, 3)
    s = uvr(STUD_S[0], STUD_S[1], 3, 2)
    sr = uvr(STUD_S[0], STUD_S[1], 3, 2)
    return {"from": [r4(x - h), r4(y - h), z0], "to": [r4(x + h), r4(y + h), z1],
            "rotation": {"angle": 45, "axis": "z", "origin": [r4(x), r4(y), r4((z0 + z1) / 2)]},
            "faces": {"south": face(f), "west": face(s, 90), "east": face(s, 90), "up": face(sr), "down": face(sr)}}


STUDS = [(2.5, 0.5), (11.5, 0.5), (0.5, 5.5), (13.5, 5.5), (0.6, 11.1), (13.4, 11.1),
         (P22[0] + 0.45, P22[1] - 0.1), (PW - P22[0] - 0.45, P22[1] - 0.1), (7.0, V_TIP - 0.95)]


def boss(cu, cv, a=3.0, b=2.4, g=1.2, z=(9.0, 9.45, 9.85, 10.1)):
    """Stacked boss: axis collet a x a, 45 deg cube b, small axis top gem g."""
    x, y = X0 + cu, YTOP - cv
    out = []
    h = a / 2
    out.append({"from": [r4(x - h), r4(y - h), z[0]], "to": [r4(x + h), r4(y + h), z[1]],
                "faces": {"south": face(uvr(GEM_A[0], GEM_A[1], 6, 6)),
                          **{k: face(uvr(GEM_A[0] + 6, GEM_A[1], 2, 6), 90 if k in ("west", "east") else 0)
                             for k in ("west", "east", "up", "down")}}})
    h = b / 2
    out.append({"from": [r4(x - h), r4(y - h), z[1]], "to": [r4(x + h), r4(y + h), z[2]],
                "rotation": {"angle": 45, "axis": "z", "origin": [r4(x), r4(y), r4((z[1] + z[2]) / 2)]},
                "faces": {"south": face(uvr(GEM_B[0], GEM_B[1], 6, 6)),
                          **{k: face(uvr(GEM_B[0] + 6, GEM_B[1], 2, 6), 90 if k in ("west", "east") else 0)
                             for k in ("west", "east", "up", "down")}}})
    h = g / 2
    out.append({"from": [r4(x - h), r4(y - h), z[2]], "to": [r4(x + h), r4(y + h), z[3]],
                "faces": {"south": face(uvr(GEM_C[0], GEM_C[1], 4, 4)),
                          **{k: face(uvr(GEM_C[0] + 4, GEM_C[1], 1, 4), 90 if k in ("west", "east") else 0)
                             for k in ("west", "east", "up", "down")}}})
    return out


def balance_ring(cu=7.0, cv=10.0, apothem=4.9):
    """Octagonal gold ring: 4 axis strips and 4 diagonal strips around the painted taiji."""
    side = 2 * apothem * math.tan(math.radians(22.5))
    out = []
    for k in range(8):
        ang = k * 45.0
        nx, ny = math.sin(math.radians(ang)), -math.cos(math.radians(ang))  # outward normal in (u, v); k=0 -> up
        cx, cy = cu + nx * apothem, cv + ny * apothem
        x, y = X0 + cx, YTOP - cy
        lit = (nx + ny) < 0.1  # upper-left half lit
        reg = (RING[0] if lit else RING[0] + 2, RING[1])
        z1 = 9.5 if k % 2 == 0 else 9.46
        h = side / 2 + 0.25
        # box with its long axis horizontal (outward normal up), then rotated about z
        el = {"from": [r4(x - h), r4(y - RIM_W / 2), 9.0], "to": [r4(x + h), r4(y + RIM_W / 2), z1],
              "faces": {"south": face(uvr(reg[0], reg[1], 2, 9), 270),
                        "up": face(uvr(RING[0] + 4, RING[1], 3, 9), 90),
                        "down": face(uvr(RING[0] + 4, RING[1], 3, 9), 90),
                        "west": face(uvr(RING[0] + 4, RING[1], 2, 2)), "east": face(uvr(RING[0] + 4, RING[1], 2, 2))}}
        rot = -ang if ang <= 180 else 360 - ang
        rot = ((rot + 180) % 360) - 180
        # a horizontal strip is symmetric under 180 deg, so fold into -45..45 / 90
        if rot in (90.0, -90.0):
            el["from"] = [r4(x - RIM_W / 2), r4(y - h), 9.0]
            el["to"] = [r4(x + RIM_W / 2), r4(y + h), z1]
            el["faces"]["south"] = face(uvr(reg[0], reg[1], 2, 9))
            el["faces"]["west"] = face(uvr(RING[0] + 4, RING[1], 3, 9))
            el["faces"]["east"] = face(uvr(RING[0] + 4, RING[1], 3, 9))
            el["faces"]["up"] = face(uvr(RING[0] + 4, RING[1], 2, 2))
            el["faces"]["down"] = face(uvr(RING[0] + 4, RING[1], 2, 2))
        else:
            if rot > 90:
                rot -= 180
            if rot < -90:
                rot += 180
            if rot:
                el["rotation"] = {"angle": rot, "axis": "z", "origin": [r4(x), r4(y), 9.25]}
        out.append(el)
    return out


def back_elements():
    els = []
    for v0, u0, u1 in ((5.0, 0.6, 13.4), (15.0, 2.6, 11.4)):
        y1 = YTOP - v0
        n = round((u1 - u0) * 2)
        els.append({"from": [r4(X0 + u0), r4(y1 - 1), 7.6], "to": [r4(X0 + u1), r4(y1), Z_BACK],
                    "faces": {"north": face(uvr(STRAP_F[0], STRAP_F[1], n, 2)),
                              "up": face(uvr(STRAP_S[0], STRAP_S[1], n, 1)),
                              "down": face(uvr(STRAP_S[0], STRAP_S[1], n, 1)),
                              "west": face(uvr(STRAP_S[0], STRAP_S[1], 1, 2)),
                              "east": face(uvr(STRAP_S[0], STRAP_S[1], 1, 2))}})
    # bracket handle: grip bar and two posts in the old handle volume (x 7..9, y 5..11, z 2..8)
    g = uvr(GRIP[0], GRIP[1], 4, 12)
    els.append({"from": [7, 5, 2], "to": [9, 11, 3.5],
                "faces": {k: face(g) for k in ("north", "south", "west", "east")} |
                {"up": face(uvr(GRIP[0], GRIP[1], 4, 3)), "down": face(uvr(GRIP[0], GRIP[1], 4, 3))}})
    for y0 in (5.0, 9.5):
        p = uvr(POST[0], POST[1], 3, 8)
        els.append({"from": [7.25, y0, 3.5], "to": [8.75, y0 + 1.5, Z_BACK],
                    "faces": {"west": face(p, 90), "east": face(p, 90), "up": face(p, 90), "down": face(p, 90)}})
    return els


def kind_extras(kind):
    if kind == "living":
        return boss(7.0, 17.3, a=2.6, b=2.4, g=1.2)
    if kind == "voidbound":
        return boss(7.0, 10.0, a=2.0, b=1.9, g=1.0, z=(9.0, 9.3, 9.7, 9.95))
    if kind == "balance":
        return balance_ring()
    return boss(7.0, 9.0, a=2.6, b=2.6, g=1.2)


# ------------------------------------------------------------------------------------------------ atlas
def paint_atlas(kind, k: Kind, A_):
    at = Atlas()
    pal = k.pal
    for j in range(44):
        for i in range(28):
            u, v = (i + 0.5) / 2, (j + 0.5) / 2
            if inside((u, v)) and edge_dist((u, v)) >= CUT_INSET:
                at.put(FRONT[0] + i, FRONT[1] + j, k.front(u, v, i, j))
            ub = (i + 0.5) / 2
            if inside((PW - ub, v)) and edge_dist((PW - ub, v)) >= CUT_INSET:
                at.put(BACK[0] + i, BACK[1] + j, back_paint(k, ub, v, i, j))
    for j in range(44):
        for i in range(2):
            at.put(RIM_LIT[0] + i, j, k.rim(True, i, j))
            at.put(RIM_SHADE[0] + i, j, k.rim(False, 1 - i, j))
        for i in range(3):
            at.put(RIM_SIDE[0] + i, j, k.rim_side(i, j))
    s = k.stud()
    at.fill(*STUD_F, 3, 3, lambda i, j: mix(s, (255, 255, 255), 0.45) if i + j == 0 else
            (s if i + j < 3 else mix(s, (0, 0, 0), 0.35)))
    at.fill(*STUD_S, 3, 2, lambda i, j: mix(s, (0, 0, 0), 0.25))
    # straps: leather or metal band in the darker rim tone with stitch dots, sides darker
    a = pal["a"]
    at.fill(*STRAP_F, 28, 2, lambda i, j: mix(a, pal["A"], 0.35) if j == 0 else a)
    at.fill(*STRAP_S, 28, 1, lambda i, j: mix(a, (0, 0, 0), 0.3))
    h1, h2 = A_.HANDLE[kind]
    at.fill(*GRIP, 4, 12, lambda i, j: h1 if (i + j) % 3 else h2)   # diagonal wrap
    at.fill(*POST, 3, 8, lambda i, j: h2 if i == 2 else mix(h1, h2, 0.4))
    # boss textures per kind
    gem = {"living": ("c", "C", "s", "S"), "voidbound": ("E", "L", "h", "H"),
           "balance": ("l", "L", "H", "H"), "celestial": ("a", "L", "c", "C")}[kind]
    dk, md, lt, hi = (pal[c] for c in gem)
    collet = (pal["a"], pal["L"] if "L" in pal else pal["A"]) if kind != "living" else (pal["c"], pal["C"])
    if kind == "voidbound":
        collet = (pal["E"], pal["L"])
    at.fill(*GEM_A, 6, 6, lambda i, j: collet[1] if (i == 0 or j == 0) else
            (mix(collet[0], (0, 0, 0), 0.2) if (i == 5 or j == 5) else collet[0]))
    at.fill(GEM_A[0] + 6, GEM_A[1], 2, 6, lambda i, j: mix(collet[0], (0, 0, 0), 0.25))
    if kind == "celestial":
        dk, md, lt, hi = pal["a"], pal["L"], pal["H"], pal["H"]
    at.fill(*GEM_B, 6, 6, lambda i, j: hi if i + j <= 1 else (lt if i + j <= 4 else (md if i + j <= 7 else dk)))
    at.fill(GEM_B[0] + 6, GEM_B[1], 2, 6, lambda i, j: md if kind == "voidbound" else dk)
    top = {"living": ("S", "s"), "voidbound": ("H", "h"), "balance": ("H", "L"), "celestial": ("C", "c")}[kind]
    at.fill(*GEM_C, 4, 4, lambda i, j: pal[top[0]] if i + j <= 2 else pal[top[1]])
    at.fill(GEM_C[0] + 4, GEM_C[1], 1, 4, lambda i, j: pal[top[1]])
    if kind == "balance":
        at.fill(*RING, 2, 9, lambda i, j: pal["H"] if i == 0 else pal["L"])
        at.fill(RING[0] + 2, RING[1], 2, 9, lambda i, j: pal["L"] if i == 0 else pal["l"])
        at.fill(RING[0] + 4, RING[1], 3, 9, lambda i, j: pal["l"] if i < 2 else pal["u"])
    return at.im


# palette letters -> material ramps (dark .. light) for tools/item_art/material_kit.py; glowing colours stay painted
MATERIAL_RAMPS = {
    "living": [("udfFA", "bark")],   # the leaf emblem stays crisp (no moss pattern on it)
    "voidbound": [("udfFA", "obsidian")],
    "balance": [("ZdD", "stone"), ("fFY", "ivory"), ("ulLAH", "gold")],
    "celestial": [("DaLAH", "gold"), ("Ww", "ivory")],
}
RIM_MATERIAL = {"living": "bark", "voidbound": "obsidian", "balance": "gold", "celestial": "gold"}


def material_ramps(kind, pal):
    out = [([pal[c] for c in letters], mat) for letters, mat in MATERIAL_RAMPS[kind]]
    A, a = pal["A"], pal["a"]
    out.append(([mix(a, (0, 0, 0), 0.25), a, mix(A, a, 0.65), mix(A, a, 0.5), A], RIM_MATERIAL[kind]))
    return out


def build(kind, out_assets: Path, A_, display, blocking):
    item = f"{kind}_shield"
    k = KINDS[kind](kind, A_.PALETTES[kind])
    tex = paint_atlas(kind, k, A_)
    tex, _ = MK.apply(tex, material_ramps(kind, k.pal), seed=len(kind), skip_outline=False, micro=0.0)
    (out_assets / "textures/item").mkdir(parents=True, exist_ok=True)
    (out_assets / "models/item").mkdir(parents=True, exist_ok=True)
    tex.save(out_assets / f"textures/item/{item}.png")
    plate = {"from": [X0, YTOP - PH, Z_BACK], "to": [X0 + PW, YTOP, Z_FRONT],
             "faces": {"south": face(uvr(FRONT[0], FRONT[1], 28, 44)), "north": face(uvr(BACK[0], BACK[1], 28, 44))}}
    els = [plate] + rim_elements() + [stud(u, v) for (u, v) in STUDS] + kind_extras(kind) + back_elements()
    model = {
        "credit": "UMR heraldic shields: generated by tools/item_art/build_shields.py",
        "texture_size": [T, T],
        "gui_light": "front",
        "textures": {"0": f"{NS}:item/{item}", "particle": f"{NS}:item/{item}"},
        "elements": els,
        "display": display,
        "overrides": [{"predicate": {"blocking": 1}, "model": f"{NS}:item/{item}_blocking"}],
    }
    (out_assets / f"models/item/{item}.json").write_text(json.dumps(model, indent=1) + "\n", encoding="utf-8")
    (out_assets / f"models/item/{item}_blocking.json").write_text(
        json.dumps({"parent": f"{NS}:item/{item}", "display": blocking}, indent=1) + "\n", encoding="utf-8")
    return len(els)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=str(ASSETS), help="assets root to write (textures/item, models/item)")
    out = Path(ap.parse_args().out)
    for kind in ("living", "voidbound", "balance", "celestial"):
        print(f"{kind}_shield: {build(kind, out, A_, SHIELD_DISPLAY, SHIELD_BLOCKING_DISPLAY)} elements")


if __name__ == "__main__":
    main()
