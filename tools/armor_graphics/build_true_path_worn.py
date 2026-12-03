"""Build the worn True Path armour, the Armor of Balance and the worn balanced crown from one spec.

One table of cuboids drives both outputs, so a cube can never point at an unpainted atlas area again:

* ``src/main/java/com/Momik/usless_mobs/client/WornTruePathArmorModel.java`` (generated, do not hand edit)
* ``textures/models/armor/true_{balance,celestial,living,void}_layer_{1,2}.png`` and
  ``true_void_chestplate_layer_1.png`` (128 x 64, vanilla texel density: 1 texel per model unit).

Rules baked in here:

* The vanilla ``HumanoidModel.createMesh`` cubes (head, hat, body, arms, legs) stay in the model because
  ``HumanoidModel`` needs those parts, but they are built with no inflation and their atlas area
  (0..64 x 0..32) stays fully transparent. Every visible surface is one of the named cuboids below.
* Every cuboid has integer sizes, so each face maps to whole texels, and gets its own atlas rectangle
  (mirrored left/right pairs share one rectangle via ``mirror()``).
* Each cuboid is a child of the bone it must follow (head, body, right/left arm, right/left leg).
* Limited palette per set (<= 24 colours), opaque or fully transparent pixels only, light from the top left.

Usage: ``python tools/armor_graphics/build_true_path_worn.py`` (``--check`` only verifies the committed files).
"""
from __future__ import annotations

import argparse
import io
import math
import sys
from dataclasses import dataclass, field, replace
from pathlib import Path
from typing import Callable

import numpy as np
from PIL import Image

REPO_ROOT = Path(__file__).resolve().parents[2]
JAVA_PATH = REPO_ROOT / "src/main/java/com/Momik/usless_mobs/client/WornTruePathArmorModel.java"
ARMOR_DIR = REPO_ROOT / "src/main/resources/assets/usless_mobs/textures/models/armor"
TEX_W, TEX_H = 256, 128
# HumanoidModel.createMesh samples head (0,0), hat (32,0), body (16,16), arms (40,16), legs (0,16).
RESERVED = (0, 0, 64, 32)

FACES = ("up", "down", "west", "north", "east", "south")


# ----------------------------------------------------------------------------------------- palette
def _rgb(h: str) -> tuple[int, int, int, int]:
    h = h.lstrip("#")
    return int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255


# ramps: outline/deep, shadow, base, light, highlight. Shadows drift cooler and more saturated, highlights warmer.
# GOLD / WHITE / ONYX / GOLD_SPARK are frozen: the worn balanced crown (true_crown, royal_balance_crown) uses them
# and its look is approved; never retune them for the armour.
GOLD = ("#b26411", "#d39632", "#e0b230", "#ffd83d", "#fff05a")  # vanilla golden armour / ingot colours
GOLD_SPARK = "#feffbd"
WHITE = ("#948b7e", "#c4bcae", "#e4dfd5", "#f5f2ec", "#ffffff")
ONYX = ("#0d0a11", "#1a1520", "#28212f", "#3a3044", "#544766")
GOLD_DEEP = "#7a3f0c"  # engraved lines and contact shadow inside gold trims

# Void: obsidian plate (blue-black shadows, violet chips), amethyst trim, magenta void glow
OBSIDIAN = ("#040309", "#0e0a1c", "#1a1230", "#2c1f4a", "#4a3878")
AMETHYST = ("#2e1656", "#53309a", "#8456cc", "#b58cf0", "#ead8ff")


# ----------------------------------------------------------------------------------------- painting
class Face:
    """Pixel grid of one cube face, (0, 0) = top left as seen from outside the cube."""

    def __init__(self, name: str, w: int, h: int):
        self.name, self.w, self.h = name, w, h
        self.px: list[list[str | None]] = [[None] * w for _ in range(h)]

    def set(self, x: int, y: int, c: str | None) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[y][x] = c

    def rect(self, x0: int, y0: int, x1: int, y1: int, c: str | None) -> None:
        for y in range(max(0, y0), min(self.h - 1, y1) + 1):
            for x in range(max(0, x0), min(self.w - 1, x1) + 1):
                self.px[y][x] = c

    def fill(self, c: str | None) -> None:
        self.rect(0, 0, self.w - 1, self.h - 1, c)

    def row(self, y: int, c: str | None) -> None:
        self.rect(0, y if y >= 0 else self.h + y, self.w - 1, y if y >= 0 else self.h + y, c)

    def col(self, x: int, c: str | None) -> None:
        x = x if x >= 0 else self.w + x
        self.rect(x, 0, x, self.h - 1, c)

    def ring(self, c: str | None) -> None:
        self.row(0, c)
        self.row(-1, c)
        self.col(0, c)
        self.col(-1, c)

    def art(self, rows: list[str], legend: dict[str, str | None], x: int = 0, y: int = 0) -> None:
        for dy, line in enumerate(rows):
            for dx, ch in enumerate(line):
                if ch == ".":
                    continue
                self.set(x + dx, y + dy, legend[ch] if ch != "_" else None)


def bevel(f: Face, r: tuple) -> None:
    """Vanilla-like chunky plate: light top/left edge, dark bottom/right edge (used by the crown)."""
    o, s, b, l, h = r
    if f.name == "up":
        f.fill(l)
        if f.w >= 3 and f.h >= 3:
            f.ring(b)
            f.set(0, 0, h)
        return
    if f.name == "down":
        f.fill(s)
        if f.w >= 3 and f.h >= 3:
            f.ring(o)
        return
    f.fill(b)
    if f.h >= 2:
        f.row(0, l)
    if f.h >= 3:
        f.row(-1, s)
    if f.w >= 3 and f.h >= 3:
        f.rect(0, 1, 0, f.h - 2, l)
        f.rect(f.w - 1, 1, f.w - 1, f.h - 2, s)
        f.set(f.w - 1, f.h - 1, o)
    if f.w >= 2 and f.h >= 2:
        f.set(0, 0, h)


Painter = Callable[[Face], None]


def mat(r: tuple) -> Painter:
    return lambda f: bevel(f, r)


def faces(default: Painter, **over: Painter) -> Painter:
    """Per-face painter: ``default`` everywhere, then the override for that face (after default)."""

    def paint(f: Face) -> None:
        default(f)
        if f.name in over and over[f.name] is not None:
            over[f.name](f)

    return paint


def clear(f: Face) -> None:
    f.fill(None)


def ring_only(r: tuple) -> Painter:
    """Top/bottom of a band that encircles a bone: only the rim is solid."""

    def paint(f: Face) -> None:
        f.fill(None)
        f.ring(r[2] if f.name == "up" else r[1])
        if f.name == "up":
            f.set(0, 0, r[4])

    return paint


# ------------------------------------------------------------------------- semantic pixel art (armour)
# Every armour set paints with the same letters, so one authored grid (plate seams, bands, rivets, AO) serves
# every set and each set only swaps the ramps and adds its own material pass and centrepieces:
#   0 1 2 3 4   plate: deep, shadow, base, light, specular       a b c d e   trim: deep .. highlight
#   z           engraved line / contact shadow inside a trim     k m n p q   gem or glow: dark .. brightest
#   r s t       straps, cloth or roots under the plates          u v w x y   set extra (onyx, antler, ...)
#   _ clear     . keep what is below
Tex = Callable[[Face, int, int, str], "str | None"]


def legend(plate: tuple, trim: tuple, gem: tuple = (), strap: tuple = (), extra: tuple = (),
           z: str | None = None, **more: str) -> dict[str, str]:
    lg = {str(i): c for i, c in enumerate(plate)}
    lg.update(zip("abcde", trim))
    lg.update(zip("kmnpq", gem))
    lg.update(zip("rst", strap))
    lg.update(zip("uvwxy", extra))
    lg["z"] = z or trim[0]
    lg.update(more)
    # every letter resolves in every set, so one authored grid works with any palette
    for k, v in zip("rst", plate[:3]):
        lg.setdefault(k, v)
    for k, v in zip("kmnpq", trim):
        lg.setdefault(k, v)
    for k, v in zip("uvwxy", plate):
        lg.setdefault(k, v)
    lg.setdefault("S", trim[-1])
    return lg


def grid(rows: list[str], lg: dict[str, str], tex: Tex | None = None) -> Painter:
    """Hand-authored face. ``tex`` may re-colour plate pixels (0-3) for a material read (bark grain ...)."""

    def paint(f: Face) -> None:
        assert len(rows) == f.h and all(len(r) == f.w for r in rows), (f.name, f.w, f.h, rows)
        for y, line in enumerate(rows):
            for x, ch in enumerate(line):
                if ch == ".":
                    continue
                c = None if ch == "_" else lg[ch]
                if tex is not None and ch in "0123":
                    c = tex(f, x, y, ch) or c
                f.set(x, y, c)

    return paint


def _letters(f: Face, letters: str, *, streak: bool = True, bottom: str | None = None) -> list[str]:
    """Procedural bevel in semantic letters: lit top/left rim, specular streak one texel in from the lit edge,
    shadowed right column, dark bottom row (or a ``bottom`` trim row) and a deep bottom-right corner."""
    deep, sh, base, light, high = letters
    w, h = f.w, f.h
    g = [[base] * w for _ in range(h)]
    if f.name == "up":
        for y in range(h):
            for x in range(w):
                g[y][x] = light if 0 < x < w - 1 and 0 < y < h - 1 else base
        g[0][0] = high
        if w >= 4 and h >= 4:
            g[1][1] = high
        return ["".join(r) for r in g]
    if f.name == "down":
        for y in range(h):
            for x in range(w):
                g[y][x] = sh if 0 < x < w - 1 and 0 < y < h - 1 else deep
        return ["".join(r) for r in g]
    for y in range(h):
        for x in range(w):
            if y == 0 and h >= 2:
                g[y][x] = light
            elif y == h - 1 and h >= 3:
                g[y][x] = sh
            elif x == 0 and w >= 3:
                g[y][x] = light
            elif x == w - 1 and w >= 3:
                g[y][x] = sh
    if streak and w >= 4 and h >= 4:
        g[1][1] = high
        for y in range(2, max(2, (h * 2) // 3)):
            g[y][1] = light
        if w >= 6:
            for y in range(2, h - 1):
                g[y][w - 2] = sh
    if bottom is not None and h >= 3:
        g[h - 1] = list(bottom * w)
    if w >= 2 and h >= 2:
        g[0][0] = high
        g[h - 1][w - 1] = deep
    return ["".join(r) for r in g]


def plate(lg: dict[str, str], tex: Tex | None = None, *, trim_bottom: bool = False, streak: bool = True) -> Painter:
    """Any plate cube in the set's plate ramp (optionally with a trim seam along the lower edge)."""

    def paint(f: Face) -> None:
        rows = _letters(f, "01234", streak=streak)
        if trim_bottom and f.name not in ("up", "down") and f.h >= 3:
            rows[-1] = "b" * (f.w - 1) + "a"
            rows[-2] = "d" * f.w if f.h >= 4 else rows[-2]
        grid(rows, lg, tex)(f)

    return paint


def trim(lg: dict[str, str], rivets: bool = False) -> Painter:
    """Trim metal (gold, amethyst, moss ...) with a specular streak; optional rivet dots on long faces."""

    def paint(f: Face) -> None:
        rows = _letters(f, "abcde")
        if rivets and f.name not in ("up", "down") and f.h >= 3 and f.w >= 5:
            mid = f.h // 2
            line = list(rows[mid])
            for x in range(1, f.w - 1, 3):
                line[x] = "e"
            rows[mid] = "".join(line)
        grid(rows, lg)(f)

    return paint


def gem(lg: dict[str, str]) -> Painter:
    """Faceted crystal: lit upper-left facet, bright facet edge on the diagonal, darker lower-right facet."""

    def paint(f: Face) -> None:
        w, h = f.w, f.h
        rows = []
        for y in range(h):
            line = ""
            for x in range(w):
                if f.name == "down":
                    line += "k"
                    continue
                d = x + y - (w + h) / 2 + 1
                if w == 1 or h == 1:
                    ch = "q" if (x + y) == 0 else ("p" if y < h / 2 else "n")
                elif d < -0.5:
                    ch = "p"
                elif d < 0.5:
                    ch = "q"
                elif x == w - 1 or y == h - 1:
                    ch = "m" if not (x == w - 1 and y == h - 1) else "k"
                else:
                    ch = "n"
                line += ch
            rows.append(line)
        if f.name not in ("down",) and w >= 2 and h >= 2:
            rows[0] = "q" + rows[0][1:]
        grid(rows, lg)(f)

    return paint


def strap(lg: dict[str, str], vertical: bool = False) -> Painter:
    """Leather / cloth wrap: two-tone diagonal bands, darker edges (never dotted)."""

    def paint(f: Face) -> None:
        rows = []
        for y in range(f.h):
            line = ""
            for x in range(f.w):
                k = (y if vertical else x) + (x if vertical else y)
                ch = "t" if k % 3 == 0 else "s"
                if y == f.h - 1 and f.h >= 3:
                    ch = "r"
                line += ch
            rows.append(line)
        grid(rows, lg)(f)

    return paint


# ------------------------------------------------------------------------- shared authored grids
# Helmet shell side (8 x 8): lit crown rim, band at visor height with contact shadow, rivets, lower trim.
HELM_SIDE = ["cddddddb",
             "34333321",
             "33222221",
             "bcccccca",
             "21111110",
             "32222221",
             "32e22e21",
             "abbbbbba"]
HELM_BACK = ["cdddeddb",
             "343dc321",
             "332dc221",
             "332dc211",
             "222dc211",
             "111za110",
             "ddddddcb",
             "abbbbbba"]
CHEST_BACK = ["cdddeddb",
              "343dc321",
              "332dc221",
              "332dc221",
              "111za110",
              "332dc221",
              "221ba110",
              "dddedddc",
              "abbccbba",
              "33333221",
              "11111110",
              "32222221"]
CHEST_SIDE = ["eddc",
              "3321",
              "3st1",
              "3rs1",
              "3ec1",
              "3st1",
              "2110",
              "dddc",
              "abba",
              "3321",
              "1110",
              "3221"]
SLEEVE = ["1110",
          "2210",
          "3421",
          "3321",
          "dedc",
          "abba",
          "1110",
          "3431",
          "3321",
          "3321",
          "ddec",
          "abba"]
GREAVE = ["2210",
          "3431",
          "3421",
          "3321",
          "1110",
          "dedc",
          "abba",
          "3431",
          "3421",
          "3321",
          "2211",
          "1110"]
GREAVE_OUTER = ["2210",
                "3431",
                "3ts1",
                "3sr1",
                "1110",
                "dedc",
                "abba",
                "3431",
                "3ts1",
                "3sr1",
                "2211",
                "1110"]
SABATON = ["dedc",
           "abba",
           "3431",
           "3321",
           "2211",
           "zaaz"]


def helm_up(lg: dict[str, str], ridge: bool = True, tex: Tex | None = None) -> Painter:
    rows = ["23333332",
            "34433332",
            "34333332",
            "33333332",
            "33333332",
            "33333322",
            "33333322",
            "22222221"]
    if ridge:
        rows = [r[:3] + "dc" + r[5:] for r in rows]
    return grid(rows, lg, tex)


def shell(lg: dict[str, str], tex: Tex | None, *, north: list[str], south: list[str], side: list[str],
          up: Painter | None = None, side_outer: list[str] | None = None, clear_up: bool = False,
          clear_down: bool = True) -> Painter:
    """Main shell painter (helm, breastplate, sleeve, greave, sabaton): one grid per face."""

    def paint(f: Face) -> None:
        if f.name == "north":
            grid(north, lg, tex)(f)
        elif f.name == "south":
            grid(south, lg, tex)(f)
        elif f.name == "west":
            grid(side_outer or side, lg, tex)(f)
        elif f.name == "east":
            grid(side, lg, tex)(f)
        elif f.name == "up":
            clear(f) if clear_up else (up or plate(lg, tex))(f)
        else:
            clear(f) if clear_down else plate(lg, tex)(f)

    return paint


# Shared shells (vanilla proportions, pushed one texel out like vanilla armour).
@dataclass
class Cube:
    bone: str
    name: str
    box: tuple[float, float, float, int, int, int]
    paint: Painter
    grow: float = 0.0
    uv: str | None = None  # optional shared atlas key
    mirror: bool = False  # paint as the horizontal mirror image of the painter (left twin of a pair)
    offset: tuple[float, float, float] | None = None
    rot: tuple[float, float, float] | None = None
    tex: tuple[int, int] | None = field(default=None, compare=False)
    glow: bool = True  # False: emissive-coloured texels of this cube stay unlit

    @property
    def key(self) -> str:
        return self.uv or self.name

    @property
    def dims(self) -> tuple[int, int, int]:
        return self.box[3], self.box[4], self.box[5]


MIRROR_BONE = {"right_arm": "left_arm", "right_leg": "left_leg", "head": "head", "body": "body"}


def pair(bone: str, name: str, box, paint: Painter, grow: float = 0.0, offset=None, rot=None) -> list[Cube]:
    """Right-side cube plus its left twin. The twin gets its own atlas rectangle holding the mirrored
    paint (west/east swapped, every face flipped), which is what ``mirror()`` would show, but keeps the Java
    a plain texOffs/addBox pair."""
    x, y, z, w, h, d = box
    right = Cube(bone, f"{name}_right", box, paint, grow, offset=offset, rot=rot)
    lbox = (-x - w, y, z, w, h, d)
    loff = None if offset is None else (-offset[0], offset[1], offset[2])
    lrot = None if rot is None else (rot[0], -rot[1], -rot[2])
    left = Cube(MIRROR_BONE[bone], f"{name}_left", lbox, paint, grow, mirror=True, offset=loff, rot=lrot)
    return [right, left]


# Shell inflations. Helm and sleeves sit a hair proud of the breastplate where they overlap (neck sides, shoulder
# tops); the left leg's greave / sabaton a hair proud of the right one in the crotch overlap. Equal inflations put
# two faces in one plane there and they flickered (Balance: light and dark greaves; Celestial: chest vs sleeves).
HELM_GROW = 1.06
SLEEVE_GROW = 1.12
GREAVE_LIFT = 0.3   # also clears the belt (0.6) and the knee plates
BOOT_LIFT = 0.1


def helm(name: str, paint: Painter) -> Cube:
    return Cube("head", name, (-4, -8, -4, 8, 8, 8), paint, HELM_GROW)


def breastplate(name: str, paint: Painter) -> Cube:
    return Cube("body", name, (-4, 0, -2, 8, 12, 4), paint, 1.0)


def sleeves(name: str, paint: Painter) -> list[Cube]:
    return pair("right_arm", name, (-3, -2, -2, 4, 12, 4), paint, SLEEVE_GROW)


# Pauldrons slope down and out from the shoulder (a layered, angled plate reads as armour, a flat box as a block).
PAULDRON_TILT = (0.0, 0.0, -0.22)
PAULDRON_TILT_LEFT = (0.0, 0.0, 0.22)


def pauldron_box() -> tuple:
    # outer edge 2.7 texels past the sleeve, inner edge stops at x = -5.3 (outside the helmet side)
    return (-6.5, -3.5, -3.5, 6, 3, 7)


def belt(name: str, paint: Painter) -> Cube:
    return Cube("body", name, (-4, 8, -2, 8, 4, 4), paint, 0.6)


def _lift_left(cubes: list[Cube], lift: float) -> list[Cube]:
    right, left = cubes
    return [right, replace(left, grow=left.grow + lift)]


def greaves(name: str, paint: Painter) -> list[Cube]:
    return _lift_left(pair("right_leg", name, (-2, 0, -2, 4, 12, 4), paint, 0.5), GREAVE_LIFT)


def sabatons(name: str, paint: Painter) -> list[Cube]:
    return _lift_left(pair("right_leg", name, (-2, 6, -2, 4, 6, 4), paint, 1.0), BOOT_LIFT)


def rays(name: str, pivot: tuple[float, float, float], lengths_angles, paint: Painter) -> list[Cube]:
    """Fan of 1 x L x 1 rays rotated around z about one pivot (sun rays, spikes). Angles in degrees."""
    out = []
    for i, (length, angle) in enumerate(lengths_angles):
        rot = (0.0, 0.0, round(angle * 3.141592653589793 / 180.0, 7))
        if angle == 0:
            out.append(Cube("head", f"{name}_{i}", (-0.5, -length, 0, 1, length, 1), paint, offset=pivot, rot=rot))
        else:
            out += pair("head", f"{name}_{i}", (-0.5, -length, 0, 1, length, 1), paint, offset=pivot, rot=rot)
    return out


# ============================================================================== CROWN (frozen)
def _crown() -> list[Cube]:
    """The balanced crown worn without a helmet (true_crown / royal_balance_crown). Approved look: frozen."""
    G, W, K = GOLD, WHITE, ONYX
    lg = {"O": G[0], "g": G[1], "G": G[2], "L": G[3], "H": G[4], "S": GOLD_SPARK,
          "o": W[0], "w": W[1], "W": W[2], "l": W[3], "h": W[4],
          "K": K[2], "k": K[3], "x": K[0], "y": K[1]}

    def spike(r_tip: tuple, r_body: tuple) -> Painter:
        def paint(f: Face) -> None:
            bevel(f, r_body)
            if f.name not in ("up", "down"):
                f.row(0, r_tip[3])
                f.set(0, 0, r_tip[4])
        return paint

    def crown_band(f: Face) -> None:  # 8 x 3 sides, ring top/bottom
        if f.name in ("up", "down"):
            ring_only(G)(f)
            return
        f.row(0, G[3]); f.row(1, G[2]); f.row(2, G[1]); f.set(0, 0, G[4]); f.set(f.w - 1, 2, G[0])
        if f.name == "north":  # the balance gem: white (order) | onyx (chaos) in a gold setting
            f.set(3, 1, W[4]); f.set(4, 1, K[4]); f.set(3, 2, W[2]); f.set(4, 2, K[3])
        elif f.name == "south":
            f.set(3, 1, G[4]); f.set(4, 1, G[4])
        else:
            gem_ = W if f.name == "east" else K
            f.set(3, 1, gem_[4]); f.set(4, 1, gem_[3])
        f.set(1, 1, G[4]); f.set(f.w - 2, 1, G[4])

    return [
        Cube("head", "crown_band", (-4, -10, -4, 8, 3, 8), crown_band, 0.3),
        Cube("head", "crown_point_front", (-1, -13.2, -4.3, 2, 3, 1), faces(spike(G, G), north=lambda f: (
            f.art(["HL", "LG", "gO"], lg)))),
        Cube("head", "crown_point_front_tip", (-0.5, -14.2, -4.3, 1, 1, 1), faces(mat(G), north=lambda f: f.set(0, 0, GOLD_SPARK))),
        *pair("head", "crown_point_corner", (-4.3, -12.2, -4.3, 1, 2, 1), spike(G, G)),
        *pair("head", "crown_point_side", (-4.3, -12.7, -0.5, 1, 3, 1), spike(G, G)),
        Cube("head", "crown_point_back", (-1, -12.2, 3.3, 2, 2, 1), spike(G, G)),
        *pair("head", "crown_point_back_corner", (-4.3, -11.2, 3.3, 1, 1, 1), mat(G)),
    ]


# ------------------------------------------------------------------------- set geometry helpers
def pix(fn: Callable[[str, int, int, int, int], "str | None"]) -> Painter:
    """Painter from a function (face, x, y, w, h) -> colour | None."""

    def paint(f: Face) -> None:
        for y in range(f.h):
            for x in range(f.w):
                f.set(x, y, fn(f.name, x, y, f.w, f.h))

    return paint


def bar(r: tuple) -> Painter:
    """Clean bar / bone / ray: bright lit edge, mid body, dark far edge; lit top, dark underside."""

    def fn(n, x, y, w, h):
        if n == "up":
            return r[4]
        if n == "down":
            return r[1]
        if w == 1:
            return r[3] if y < h // 3 else (r[2] if y < 2 * h // 3 else r[1])
        return r[3] if x == 0 else (r[1] if x == w - 1 else r[2])

    return pix(fn)


def tipped(r: tuple, tip: tuple, rows: int = 1, at_top: bool = True) -> Painter:
    """Bar with a glowing tip (spikes, horns, claws): brightest texel at the very end."""
    base = bar(r)

    def paint(f: Face) -> None:
        base(f)
        if f.name in ("up", "down"):
            if (f.name == "up") == at_top:
                f.fill(tip[3])
            return
        for k in range(rows):
            y = k if at_top else f.h - 1 - k
            for x in range(f.w):
                f.set(x, y, tip[3] if k == 0 else tip[2])

    return paint


def feather(base: tuple, tip: tuple, quill: tuple, tip_rows: int = 2, tip_at_bottom: bool = True) -> Painter:
    """Long feather: lit leading edge, white shaft (rachis), vane with diagonal barb bands, a notch every fourth
    texel on the trailing edge, glowing tip, gold quill at the root."""

    def fn(n, x, y, w, h):
        if n in ("up", "down"):
            return base[3] if n == "up" else base[1]
        tip_y = (h - 1 - y) if tip_at_bottom else y
        root_y = y if tip_at_bottom else (h - 1 - y)
        if tip_y < tip_rows:
            if tip_y == 0:
                return tip[3] if x == 0 else tip[2]
            return tip[2] if x == 0 else tip[1]
        if root_y == 0:
            return quill[3] if x == 0 else quill[2]
        if w == 1:
            return base[2]
        shaft = 1 if w >= 3 else -1
        if x == 0:
            return base[3]
        if x == shaft:
            return base[4]
        if x == w - 1:
            return base[0] if root_y % 4 == 3 else base[1]
        # barbs: one lighter diagonal band every third texel, slanting back from the shaft (no noise)
        return base[3] if (root_y - x) % 3 == 0 else base[2]

    return pix(fn)


def leaf_clump(lg: dict[str, str]) -> Painter:
    """Vanilla-leaves canopy: 2x2 clumps lit top-left, dark gaps on a fixed rhythm, darker underside."""

    def paint(f: Face) -> None:
        for y in range(f.h):
            for x in range(f.w):
                cx, cy = x % 2, y % 2
                clump = ((x // 2) * 3 + (y // 2) * 5 + (1 if f.name in ("east", "south") else 0)) % 5
                if f.name == "down":
                    c = lg["v"] if (x + y) % 3 else lg["u"]
                elif cx == 0 and cy == 0:
                    c = lg["y"] if clump == 0 and f.name == "up" else lg["x"]
                elif cx == 1 and cy == 1:
                    c = lg["u"] if clump == 2 else lg["v"]
                else:
                    c = lg["w"]
                if f.name not in ("up", "down") and y == f.h - 1 and cx == 1:
                    c = lg["u"]
                f.set(x, y, c)

    return paint


def branch(bone: str, name: str, pivot, length: int, angle_deg: float, paint: Painter, w: int = 1, d: int = 1,
           mirror: bool = True, z0: float = 0.0):
    """Cube growing from ``pivot`` along the up-vector rotated by ``angle_deg`` about z. Returns (cubes, end)."""
    a = math.radians(angle_deg)
    box = (-w / 2, -length, z0, w, length, d)
    rot = (0.0, 0.0, round(a, 6))
    cubes = pair(bone, name, box, paint, offset=pivot, rot=rot) if mirror else [
        Cube(bone, name, box, paint, offset=pivot, rot=rot)]
    end = (pivot[0] + math.sin(a) * length, pivot[1] - math.cos(a) * length, pivot[2])
    return cubes, end


def hang(bone: str, name: str, pivot, length: int, angle_deg: float, paint: Painter, w: int = 1, d: int = 1,
         z0: float = 0.0) -> list[Cube]:
    """Mirrored pair hanging down from ``pivot``; positive angles swing the tip outwards (away from x = 0)."""
    a = math.radians(angle_deg)
    return pair(bone, name, (-w / 2, 0, z0, w, length, d), paint, offset=pivot, rot=(0.0, 0.0, round(a, 6)))


def wing(bone: str, name: str, pivot, edge_len: int, edge_deg: float, feathers, edge_paint: Painter,
         feather_paint: Painter, fw: int = 3, z_step: float = 0.25) -> list[Cube]:
    """Leading-edge bone plus feathers hanging from points along it: (t along the edge, length, angle)."""
    cubes, _ = branch(bone, f"{name}_edge", pivot, edge_len, edge_deg, edge_paint, w=2)
    a = math.radians(edge_deg)
    for i, (t, length, ang) in enumerate(feathers):
        p = (pivot[0] + math.sin(a) * t, pivot[1] - math.cos(a) * t, pivot[2] + z_step * (i + 1))
        cubes += hang(bone, f"{name}_f{i}", p, length, ang, feather_paint, w=fw)
    return cubes


def split(light: Painter, dark: Painter, seam: tuple | None = None) -> Painter:
    """One shell, two materials: the wearer's right half (-x) painted by ``light``, the left half by ``dark`` and
    an optional two-texel seam (ramp ``seam``) down the centre line. Splitting the texture instead of the cube
    keeps a single grown shell, so no half can z-fight with the other."""

    def paint(f: Face) -> None:
        a, b = Face(f.name, f.w, f.h), Face(f.name, f.w, f.h)
        light(a)
        dark(b)
        mid = f.w // 2
        for y in range(f.h):
            for x in range(f.w):
                if f.name == "west":
                    on_light = True
                elif f.name == "east":
                    on_light = False
                elif f.name == "south":  # seen from behind, the wearer's right is on the right
                    on_light = x >= mid
                else:
                    on_light = x < mid
                c = (a if on_light else b).px[y][x]
                if c is not None and seam is not None and f.name not in ("west", "east") and x in (mid - 1, mid):
                    first = x == mid - 1
                    if f.name == "up":
                        c = seam[3] if first else seam[2]
                    elif f.name == "down":
                        c = seam[1]
                    else:
                        c = seam[4] if y == 0 and first else seam[3] if first else seam[1]
                f.set(x, y, c)

    return paint


def mushroom_cap(red: tuple, spot: str, under: str) -> Painter:
    """Fly agaric cap: white spots on top and rim, darker red lower rim, pale gills underneath."""

    def fn(n, x, y, w, h):
        if n == "down":
            return under
        if n == "up":
            return spot if (x, y) in ((0, 1), (2, 0), (1, 2)) else (red[2] if x + y < 2 else red[1])
        if y == h - 1:
            return red[0]
        return spot if (x + (1 if n in ("east", "west") else 0)) % 2 == 0 else red[2]

    return pix(fn)


# ============================================================================== BALANCE: Richter der Waage
# Ivory (order) against onyx (chaos), split exactly on the centre line by a gold seam. The judge's scales ride
# on the helmet (they follow the head, so they never cut the helmet when sneaking or looking down).
# The palette is the crown's frozen gold / white / onyx, so the shared atlas stays far below 24 colours.
BAL_IVORY = WHITE
BAL_ONYX = ONYX


def _bal() -> dict[str, list[Cube]]:
    lg_l = legend(BAL_IVORY, GOLD, z=GOLD_DEEP, S=GOLD_SPARK)
    lg_d = legend(BAL_ONYX, GOLD, z=GOLD_DEEP, S=GOLD_SPARK)
    lg_g = legend(GOLD, GOLD, z=GOLD_DEEP, S=GOLD_SPARK)
    gold = trim(lg_g)
    # Ivory half: matt warm plate with a soft rim light. Onyx half: deep and cool with one crisp highlight only.
    helm_front = ["cdddddcb", "34433221", "34333221", "33322211", "33222211", "32222110", "22111110", "abbbbbba"]
    helm_back = ["".join(reversed(r)) for r in helm_front]

    def half(lg: dict[str, str], *, open_top: bool, front: list[str], back: list[str], side: list[str]) -> Painter:
        return shell(lg, None, north=front, south=back, side=side, up=helm_up(lg, ridge=False), clear_up=open_top)

    pan = ["dccb", "c43b", "c32b", "bbba"]
    chain = pix(lambda n, x, y, w, h: GOLD[3] if y % 2 == 0 else GOLD[1])
    helmet = [
        Cube("head", "balance_helm", (-4, -8, -4, 8, 8, 8),
             split(half(lg_l, open_top=False, front=helm_front, back=helm_back, side=HELM_SIDE),
                   half(lg_d, open_top=False, front=helm_front, back=helm_back, side=HELM_SIDE), GOLD), HELM_GROW),
        # Justitia's blindfold: one gold band round the head at eye height (open top and bottom)
        Cube("head", "balance_blindfold", (-5, -5.6, -5, 10, 1, 10),
             faces(gold, up=ring_only(GOLD), down=ring_only(GOLD)), HELM_GROW - 0.85),  # stands proud of the helm (no z-fight)
        *pair("head", "balance_blindfold_tail", (-0.5, 0, 0, 1, 3, 1), bar(GOLD), offset=(-1, -5, 5.2),
              rot=(0.3, 0.0, 0.3)),
        # the scales of judgement: post on the crown, beam, chains and two level pans (light | dark)
        Cube("head", "balance_scale_post", (-0.5, -15, -0.5, 1, 6, 1), bar(GOLD)),
        Cube("head", "balance_scale_beam", (-11, -15.5, -0.5, 22, 1, 1), bar(GOLD), 0.05),
        Cube("head", "balance_scale_finial", (-1, -18, -1, 2, 2, 2),
             faces(gold, north=grid(["4u", "3v"], {**lg_g, "4": BAL_IVORY[4], "3": BAL_IVORY[2],
                                                   "u": BAL_ONYX[1], "v": BAL_ONYX[3]}),
                   south=grid(["u4", "v3"], {**lg_g, "4": BAL_IVORY[4], "3": BAL_IVORY[2],
                                             "u": BAL_ONYX[1], "v": BAL_ONYX[3]}))),
        *pair("head", "balance_scale_chain", (-10.5, -14.5, -0.5, 1, 5, 1), chain),
        Cube("head", "balance_scale_pan_light", (-12, -9.5, -2, 4, 1, 4), faces(plate(lg_l), up=grid(pan, lg_l))),
        Cube("head", "balance_scale_pan_dark", (8, -9.5, -2, 4, 1, 4), faces(plate(lg_d), up=grid(pan, lg_d))),
    ]
    chest_front = ["cdddddcb", "34433221", "34333221", "33322221", "33322211", "33222211", "22111110", "ddddddcc",
                   "abbbbbba", "33332221", "11111110", "32222211"]
    chest_back = ["".join(reversed(r)) for r in chest_front]

    # emblem: the taijitu with seed dots in a gold frame (L light, D dark, g gold, G gold shadow)
    emblem = grid(["GLLLDG",
                   "LLDLDD",
                   "LLLLDD",
                   "LLDDDD",
                   "LLDLDD",
                   "gLDDDG"], {"L": BAL_IVORY[3], "D": BAL_ONYX[2], "g": GOLD[3], "G": GOLD[1]})
    pauldron_l = faces(plate(lg_l, trim_bottom=True), up=grid(["233332", "344333", "333332", "333332",
                                                                "333322", "333322", "222221"], lg_l))
    pauldron_d = faces(plate(lg_d, trim_bottom=True), up=grid(["233332", "333332", "333322", "333322",
                                                                "332222", "322221", "222211"], lg_d))
    chest = [
        Cube("body", "balance_breastplate", (-4, 0, -2, 8, 12, 4),
             split(half(lg_l, open_top=True, front=chest_front, back=chest_back, side=CHEST_SIDE),
                   half(lg_d, open_top=True, front=chest_front, back=chest_back, side=CHEST_SIDE), GOLD), 1.0),
        Cube("body", "balance_emblem", (-3, 1.5, -4.1, 6, 6, 1), faces(gold, north=emblem)),
        Cube("body", "balance_gorget", (-3, -1.5, -3.5, 6, 2, 7),
             faces(trim(lg_g, rivets=True), up=ring_only(GOLD), down=clear)),
        Cube("right_arm", "balance_sleeve_light", (-3, -2, -2, 4, 12, 4),
             shell(lg_l, None, north=SLEEVE, south=SLEEVE, side=SLEEVE), SLEEVE_GROW),
        Cube("left_arm", "balance_sleeve_dark", (-1, -2, -2, 4, 12, 4),
             shell(lg_d, None, north=SLEEVE, south=SLEEVE, side=SLEEVE), SLEEVE_GROW, mirror=True),
        Cube("right_arm", "balance_pauldron_light", pauldron_box(), pauldron_l, offset=(0, 0, 0), rot=PAULDRON_TILT),
        Cube("left_arm", "balance_pauldron_dark", (0.5, -3.5, -3.5, 6, 3, 7), pauldron_d, mirror=True, offset=(0, 0, 0),
             rot=PAULDRON_TILT_LEFT),
        Cube("right_arm", "balance_pauldron_light_rim", (-6.6, -4.5, -3, 5, 1, 6), faces(gold, down=clear),
             0.25, offset=(0, 0, 0), rot=PAULDRON_TILT),
        Cube("left_arm", "balance_pauldron_dark_rim", (1.6, -4.5, -3, 5, 1, 6), faces(gold, down=clear), 0.25,
             mirror=True, offset=(0, 0, 0), rot=PAULDRON_TILT_LEFT),
    ]
    legs = [
        Cube("body", "balance_belt", (-4, 8, -2, 8, 4, 4),
             split(faces(plate(lg_l, trim_bottom=True), up=clear, down=clear),
                   faces(plate(lg_d, trim_bottom=True), up=clear, down=clear), GOLD), 0.6),
        Cube("body", "balance_buckle", (-1.5, 8.8, -3.3, 3, 3, 1),
             faces(gold, north=grid(["dec", "4ce", "cba"], {**lg_g, "4": BAL_IVORY[4], "e": BAL_ONYX[2]}))),
        Cube("right_leg", "balance_greave_light", (-2, 0, -2, 4, 12, 4),
             shell(lg_l, None, north=GREAVE, south=GREAVE, side=GREAVE, side_outer=GREAVE_OUTER, clear_up=True), 0.5),
        Cube("left_leg", "balance_greave_dark", (-2, 0, -2, 4, 12, 4),
             shell(lg_d, None, north=GREAVE, south=GREAVE, side=GREAVE, side_outer=GREAVE_OUTER, clear_up=True), 0.5 + GREAVE_LIFT,
             mirror=True),
        *pair("right_leg", "balance_knee", (-2.5, 4.6, -3.3, 3, 3, 1),
              faces(gold, north=grid(["dec", "e4a", "aba"], {**lg_g, "4": BAL_IVORY[4]})), 0.1),
    ]
    boots = [
        Cube("right_leg", "balance_sabaton_light", (-2, 6, -2, 4, 6, 4),
             shell(lg_l, None, north=SABATON, south=SABATON, side=SABATON, clear_up=True, clear_down=False), 1.0),
        Cube("left_leg", "balance_sabaton_dark", (-2, 6, -2, 4, 6, 4),
             shell(lg_d, None, north=SABATON, south=SABATON, side=SABATON, clear_up=True, clear_down=False),
             1.0 + BOOT_LIFT, mirror=True),
        *pair("right_leg", "balance_toe", (-1.8, 10, -4.3, 3, 2, 1),
              faces(gold, north=grid(["dSc", "aba"], lg_g)), 0.2),
    ]
    return {"HELMET": helmet, "CHESTPLATE": chest, "LEGGINGS": legs, "BOOTS": boots, "CROWN": _crown()}


# ============================================================================ CELESTIAL: Seraph der sechs Flügel
# Isaiah 6:2: two wings veil the face, two cover the feet, two fly; seraphim are "the burning ones", so every
# feather ends in fire and the coal burns on the chest. Fire tips, flame crest, coal and halo glow.
HOLY = ("#8d88a6", "#c6c4da", "#e9e8f4", "#fafaff", "#ffffff")  # radiant white, cool lavender shadow
FIRE = ("#8a1e08", "#d4480e", "#ff8f20", "#ffd25e", "#fff6c8")  # glowing seraph fire


def _cel() -> dict[str, list[Cube]]:
    lg = legend(HOLY, GOLD, gem=FIRE, strap=(GOLD[0], GOLD[1], GOLD[2]), z=GOLD_DEEP, S=GOLD_SPARK)
    fire = legend(FIRE, GOLD, gem=FIRE, z=GOLD_DEEP)
    gold = trim(lg)
    helm_front = ["cddeeddb",
                  "34433321",
                  "3kqpnqk1",
                  "32233221",
                  "3d2332c1",
                  "32d33c21",
                  "322dc221",
                  "abccccba"]
    chest_front = ["cddeeddb",
                   "34d33d21",
                   "343dc321",
                   "3d3333c1",
                   "33322221",
                   "3d2222c1",
                   "22d11c10",
                   "dddedddc",
                   "aztsstza",
                   "333dc321",
                   "111ba110",
                   "322dc221"]
    fea = feather(HOLY, FIRE, GOLD)
    fea_up = feather(HOLY, FIRE, GOLD, tip_at_bottom=False)

    def halo_fn(n, x, y, w, h):
        rim = x in (0, w - 1) or y in (0, h - 1)
        if n == "up":
            return (FIRE[4] if (x, y) == (0, 0) else FIRE[3]) if rim else None
        if n == "down":
            return GOLD[1] if rim else None
        return FIRE[3] if x % 3 == 1 else GOLD[3]

    halo_ring = pix(halo_fn)
    helmet = [
        helm("celestial_helm", shell(lg, None, north=helm_front, south=HELM_BACK, side=HELM_SIDE, up=helm_up(lg))),
        # the halo: a burning circlet round the crown of the helm
        Cube("head", "celestial_halo", (-4, -9.6, -4, 8, 1, 8), halo_ring, 0.6),
        Cube("head", "celestial_flame", (-1, -14, -1, 2, 4, 2),
             faces(gem(fire), north=grid(["qp", "pn", "nm", "mk"], fire), south=grid(["pn", "nm", "nm", "mk"], fire),
                   up=grid(["qq", "qp"], fire))),
        # the two wings that veil the face, folded against the cheeks
        *pair("head", "celestial_veil_wing", (-1, 0, -0.5, 2, 6, 1), feather(HOLY, FIRE, GOLD),
              offset=(-4.6, -9.5, -5.3), rot=(0.0, 0.0, -0.18)),
        *pair("head", "celestial_temple_feather", (-0.5, -6, 0, 1, 6, 2), fea_up, offset=(-5.2, -4, 0),
              rot=(0.0, 0.0, -0.35)),
    ]
    edge = bar(GOLD)
    wings: list[Cube] = []
    # upper pair: rises beside and over the head (kept outside the helmet's sweep when looking up)
    wings += wing("body", "celestial_wing_upper", (-2.5, 3.5, 7.0), 7, -52,
                  [(3.5, 11, 162), (7, 12, 150)], edge, fea_up, fw=3)
    # great pair: spread wide at shoulder height; the feathers hang only outside the arms' swing
    wings += wing("body", "celestial_wing_great", (-2.5, 4, 7.2), 17, -76,
                  [(7.5, 8, 6), (10.5, 11, 12), (13.5, 12, 18), (16.5, 10, 26)], edge, fea, fw=4)
    # lower pair: sweeps down along the spine like a tail, between the arms and above the legs
    wings += wing("body", "celestial_wing_lower", (-1, 5.5, 6.8), 2, -168,
                  [(1, 3, 6), (2, 3, 18)], edge, fea, fw=2)
    pauldron = faces(plate(lg, trim_bottom=True), up=grid(["233332", "344333", "333332", "ddedcb",
                                                           "333332", "333322", "222221"], lg))
    chest = [
        breastplate("celestial_breastplate", shell(lg, None, north=chest_front, south=CHEST_BACK, side=CHEST_SIDE,
                                                   clear_up=True)),
        Cube("body", "celestial_coal", (-2, 2, -4, 4, 4, 1),
             faces(gold, north=grid(["dedc", "eqpb", "dpnb", "cbba"], fire))),
        Cube("body", "celestial_gorget", (-3, -1.5, -3.5, 6, 2, 7),
             faces(trim(lg, rivets=True), up=ring_only(GOLD), down=clear)),
        # wing mount: carries all six wings clear of the arms' swing
        Cube("body", "celestial_wing_mount", (-3, 3, 3, 6, 6, 4),
             faces(gold, south=grid(["bcdecb", "cdqpcb", "eqpnmb", "dpnmkb", "cbmkba", "abbaaa"], fire))),
        *wings,
        *sleeves("celestial_sleeve", shell(lg, None, north=SLEEVE, south=SLEEVE, side=SLEEVE)),
        *pair("right_arm", "celestial_pauldron", pauldron_box(), pauldron, offset=(0, 0, 0), rot=PAULDRON_TILT),
        *pair("right_arm", "celestial_pauldron_feather", (-7.4, -1, -3, 2, 5, 6), fea, offset=(0, 0, 0), rot=PAULDRON_TILT),
    ]
    legs = [
        belt("celestial_belt", shell(lg, None, north=["ddddeddc", "tssttsst", "rsrrsrrr", "abbbbbba"],
                                     south=["ddddeddc", "tssttsst", "rsrrsrrr", "abbbbbba"],
                                     side=["eddc", "tsst", "rsrr", "abba"], clear_up=True)),
        Cube("body", "celestial_buckle", (-1.5, 8.8, -3.3, 3, 3, 1),
             faces(gold, north=grid(["dec", "cqb", "cba"], fire))),
        *greaves("celestial_greave", shell(lg, None, north=GREAVE, south=GREAVE, side=GREAVE,
                                           side_outer=GREAVE_OUTER, clear_up=True)),
        # calf feathers on the outer shins, pointing down like the seraph's foot wings
        *pair("right_leg", "celestial_calf_feather", (-0.5, 0, -1.5, 1, 5, 3), feather(HOLY, FIRE, GOLD, tip_rows=1),
              offset=(-3.1, 2.2, 0.2), rot=(0.0, 0.0, 0.18)),
        *pair("right_leg", "celestial_knee", (-2.5, 4.6, -3.3, 3, 3, 1),
              faces(gold, north=grid(["dec", "qpb", "aba"], fire)), 0.1),
    ]
    boots = [
        *sabatons("celestial_sabaton", shell(lg, None, north=SABATON, south=SABATON, side=SABATON, clear_up=True,
                                             clear_down=False)),
        # the two wings that cover the feet
        *pair("right_leg", "celestial_foot_wing", (-2, 0, -0.5, 4, 4, 1), feather(HOLY, FIRE, GOLD, tip_rows=1),
              offset=(-0.3, 7.6, -3.8), rot=(0.25, 0.0, 0.0)),
        *pair("right_leg", "celestial_ankle_wing", (-0.5, -5, 0, 1, 5, 4), fea_up, offset=(-3.6, 8, -0.5),
              rot=(0.0, 0.0, -0.45)),
    ]
    return {"HELMET": helmet, "CHESTPLATE": chest, "LEGGINGS": legs, "BOOTS": boots}


# ============================================================================== LIVING: Uralter Baumgeist
# An ancient tree spirit: grey old-wood bark with deep grooves and moss, a leaf canopy on the head, branches
# with leaf clumps growing out of the shoulders, fly agarics, bracket fungi and roots gripping the ground.
# The living crystal heart and the eyes in the bark mask glow.
OLDBARK = ("#17110f", "#2c221b", "#46382a", "#66523b", "#8a7353")
GREEN = ("#1a3416", "#2c5a1c", "#3f8a2c", "#62b03a", "#a6d85a")  # moss trim and canopy leaves share one ramp
LIFE = ("#0c4f3c", "#169a63", "#4fdc95", "#c8ffe6")
AGARIC = ("#6a1210", "#b8241c", "#e8503a")
SPOT = "#f4efe2"
FUNGUS = ("#6a4426", "#9a6c3c", "#c89a5c")


def _old_bark(f: Face, x: int, y: int, ch: str) -> str | None:
    """Old-wood grain: vertical grooves stepping every four rows, a moss fleck now and then, never noise."""
    groove = (x + (y // 4) + (1 if f.name in ("west", "south") else 0)) % 3 == 0
    if ch == "2" and groove:
        return OLDBARK[1] if (x * 5 + y) % 9 else OLDBARK[0]
    if ch == "2" and (x * 7 + y * 3) % 23 == 0:
        return GREEN[2]
    if ch == "3" and groove:
        return OLDBARK[2]
    return None


def _living() -> dict[str, list[Cube]]:
    lg = legend(OLDBARK, GREEN, gem=LIFE + (LIFE[3],), strap=(OLDBARK[1], GREEN[1], GREEN[2]),
                extra=(GREEN[1], GREEN[2], GREEN[3], GREEN[4], "#d2f7a0"))
    leaf_lg = {**lg, "u": GREEN[0], "v": GREEN[1], "w": GREEN[2], "x": GREEN[3], "y": GREEN[4]}
    leaves = leaf_clump(leaf_lg)
    wood = plate(lg, _old_bark)
    stick = bar(OLDBARK)
    cap = mushroom_cap(AGARIC, SPOT, FUNGUS[2])
    fungus = pix(lambda n, x, y, w, h: FUNGUS[2] if n == "up" else FUNGUS[0] if n == "down" else
                 (SPOT if y == 0 and x % 3 == 0 else FUNGUS[1] if y == 0 else FUNGUS[0]))
    helm_front = ["edcdddcb",
                  "3b2cb221",
                  "3200m021",
                  "30qk0q01",
                  "3200m021",
                  "322c2221",
                  "3c2b2c21",
                  "abcbcbba"]
    helmet = [
        helm("living_helm", shell(lg, _old_bark, north=helm_front, south=HELM_BACK, side=HELM_SIDE,
                                  up=helm_up(lg, tex=_old_bark))),
        Cube("head", "living_trunk", (-1.5, -11, -1.5, 3, 3, 3), wood),
        Cube("head", "living_canopy", (-5, -15, -4.5, 10, 4, 9), leaves),
        Cube("head", "living_canopy_top", (-3, -17, -2.5, 6, 2, 6), leaves),
        *pair("head", "living_twig", (-0.5, -3, -0.5, 1, 3, 1), stick, offset=(-4, -9, 0), rot=(0.0, 0.0, -0.7)),
    ]
    stump = faces(wood, up=grid(["eddddc", "dedcdb", "ddcdcb", "dcddcb", "ddcdcb", "dcdcbb", "cccbba"], lg))
    chest = [
        breastplate("living_breastplate", shell(lg, _old_bark, north=["eddcddcb", "cbc3bcba", "32222221", "322nn221",
                                                                      "32nqqn21", "322nm221", "22111110", "tststtsr",
                                                                      "rsrrsrrr", "32222221", "11111110", "32222211"],
                                                south=CHEST_BACK, side=CHEST_SIDE, clear_up=True)),
        Cube("body", "living_moss_collar", (-3.5, -1.5, -3.5, 7, 2, 7), faces(trim(lg), up=ring_only(GREEN), down=clear)),
        Cube("body", "living_back_trunk", (-2.5, 2, 3, 5, 8, 2), wood),
        *[Cube("body", f"living_bracket{i}", (x, y, 4.8, w, 1, 3), fungus)
          for i, (x, y, w) in enumerate(((-2.8, 3.5, 3), (0, 6, 3), (-2.5, 9, 2)))],
        *sleeves("living_sleeve", shell(lg, _old_bark, north=SLEEVE, south=SLEEVE, side=SLEEVE)),
        *pair("right_arm", "living_stump", pauldron_box(), stump),
        # branches growing out of the shoulders, leaf clumps at their ends
        *branch("right_arm", "living_branch", (-4.5, -3.5, 0), 8, -26, stick, w=2)[0],
        *pair("right_arm", "living_branch_leaves", (-11, -14.5, -2.5, 6, 4, 5), leaves),
        *pair("right_arm", "living_branch_leaves_low", (-14, -10, -1.5, 4, 3, 4), leaves),
        *pair("right_arm", "living_mushroom", (-6, -5.5, -0.2, 3, 2, 3), cap),
    ]
    legs = [
        belt("living_belt", shell(lg, None, north=["eddcdddc", "tststtsr", "rsrrsrrr", "abbabbba"],
                                  south=["eddcdddc", "tststtsr", "rsrrsrrr", "abbabbba"],
                                  side=["eddc", "tstr", "rsrr", "abba"], clear_up=True)),
        *greaves("living_greave", shell(lg, _old_bark, north=GREAVE, south=GREAVE, side=GREAVE,
                                        side_outer=GREAVE_OUTER, clear_up=True)),
        *pair("right_leg", "living_calf_root", (-0.5, 0, -0.5, 1, 6, 1), bar(OLDBARK), offset=(-3, 3, 0.8),
              rot=(0.0, 0.0, 0.12)),
        *pair("right_leg", "living_knee_mushroom", (-2.4, 3.6, -4.6, 3, 2, 3), cap),
    ]
    root = bar(OLDBARK)
    boots = [
        *sabatons("living_sabaton", shell(lg, _old_bark, north=SABATON, south=SABATON, side=SABATON, clear_up=True,
                                          clear_down=False)),
        *pair("right_leg", "living_root_front", (-0.5, 0, -6, 1, 1, 6), root, offset=(-1, 11, -1), rot=(0.0, 0.5, 0.0)),
        *pair("right_leg", "living_root_side", (-6, 0, -0.5, 6, 1, 1), root, offset=(-1.5, 11, 1), rot=(0.0, -0.4, 0.0)),
        *pair("right_leg", "living_root_back", (-0.5, 0, 0, 1, 1, 5), root, offset=(-0.5, 11, 1.5), rot=(0.0, 0.3, 0.0)),
    ]
    return {"HELMET": helmet, "CHESTPLATE": chest, "LEGGINGS": legs, "BOOTS": boots}


# ================================================================================ VOID: Gehörnter Abgrundfürst
# The horned prince of the abyss: obsidian that swallows light, curled horns, bat wings with three finger bones,
# a maw on the belt and claws on the feet. Only the void itself shines: eyes, cracks, horn and spike tips glow.
MAGENTA = ("#4a0850", "#9a1aa8", "#e040e6", "#ff9cf6", "#fff0ff")
HORN = ("#0e0a1c", "#241a36", "#3a2c52", "#5a4678", "#7e68a0")
TEETH = ("#7c7290", "#cfc8dc", "#f4f0fa")


def _void_chips(f: Face, x: int, y: int, ch: str) -> str | None:
    """Obsidian: a few sharp violet chips on a fixed rhythm (bright texel only), never salt noise."""
    seed = {"north": 0, "south": 5, "west": 9, "east": 3, "up": 7, "down": 2}[f.name]
    if ch == "2" and (x * 7 + y * 5 + seed) % 19 == 0:
        return OBSIDIAN[4]
    return None


def _void() -> dict[str, list[Cube]]:
    lg = legend(OBSIDIAN, AMETHYST, gem=MAGENTA, extra=(TEETH[0], TEETH[1], TEETH[2], MAGENTA[1], MAGENTA[2]))
    obs = _void_chips
    helm_front = ["34333321",
                  "32222221",
                  "1qn00nq1",
                  "21pnnp12",
                  "21100112",
                  "3n2112n1",
                  "2w1w1w10",
                  "1m1111m0"]
    chest_front = ["cddeeddb",
                   "3m2222m1",
                   "32m22m21",
                   "322nn221",
                   "32nqqn21",
                   "322mm221",
                   "1m1111m0",
                   "dddedddc",
                   "abbccbba",
                   "322m2221",
                   "111m1110",
                   "322n2211"]
    horn = tipped(HORN, MAGENTA, 2)
    hornb = bar(HORN)
    spike = tipped(OBSIDIAN, MAGENTA, 1)
    membrane = pix(lambda n, x, y, w, h: (MAGENTA[1] if (x == w // 2 and y % 3 == 1) or (y == h - 1 and x % 2 == 0)
                                          else HORN[2] if x == 0 else HORN[1]) if n in ("north", "south") else HORN[0])
    helmet = [helm("void_helm", shell(lg, obs, north=helm_front, south=HELM_BACK, side=HELM_SIDE,
                                      up=helm_up(lg, tex=obs)))]
    c, e1 = branch("head", "void_horn_root", (-4, -5.5, -0.5), 6, -70, hornb, w=2, d=2)
    helmet += c
    c, e2 = branch("head", "void_horn_curve", e1, 5, -8, hornb, w=2, d=2)
    helmet += c
    c, _ = branch("head", "void_horn_tip", e2, 4, 32, horn, w=1, d=1, z0=0.5)
    helmet += c
    helmet += [Cube("head", "void_brow_spike", (-0.5, -3, -0.5, 1, 3, 1), spike, offset=(0, -8, -4))]
    pauldron = faces(plate(lg, obs, trim_bottom=True), up=grid(["233332", "344333", "33m332", "3m2m32",
                                                                 "333m32", "333322", "222221"], lg, obs))
    chest = [
        breastplate("void_breastplate", shell(lg, obs, north=chest_front, south=CHEST_BACK, side=CHEST_SIDE,
                                              clear_up=True)),
        Cube("body", "void_gorget", (-3, -1.5, -3.5, 6, 2, 7),
             faces(trim(lg, rivets=True), up=ring_only(AMETHYST), down=clear)),
        # spine ridge that also carries the wings clear of the arms
        Cube("body", "void_wing_mount", (-2, 3, 3, 4, 6, 5), faces(plate(lg, obs),
                                                                   south=grid(["2mm2", "1nn1", "2mm2", "1kk1", "2mm2", "1kk1"], lg))),
        *[Cube("body", f"void_spine{i}", (-0.5, -3, 0, 1, 3, 1), spike, offset=(0, y, 7.6), rot=(-0.5, 0.0, 0.0))
          for i, y in enumerate((5.5, 8.5))],
        *sleeves("void_sleeve", shell(lg, obs, north=SLEEVE, south=SLEEVE, side=SLEEVE)),
        *pair("right_arm", "void_pauldron", pauldron_box(), pauldron, offset=(0, 0, 0), rot=PAULDRON_TILT),
        *[c for i, (ln, ang, x) in enumerate(((4, -22, -3.5), (3, -60, -5.5))) for c in
          branch("right_arm", f"void_pauldron_spike{i}", (x, -3.4 - 0.22 * x, 0), ln, ang, spike)[0]],
    ]
    # bat wing: three finger bones and two membranes, rooted on the mount behind the shoulder blades
    root = (-1.5, 3.5, 8.0)
    for i, (ln, ang) in enumerate(((15, -28), (17, -52), (14, -72))):
        chest += branch("body", f"void_wing_finger{i}", root, ln, ang, horn, w=1, z0=0.12 * i)[0]
    for i, (ln, ang, w) in enumerate(((14, -40, 6), (13, -62, 6))):
        chest += branch("body", f"void_wing_membrane{i}", root, ln, ang, membrane, w=w, z0=-0.2 - 0.12 * i)[0]
    legs = [
        belt("void_belt", shell(lg, obs, north=["dddedddc", "32m22221", "22222m11", "abbbbbba"],
                                south=["dddedddc", "3222m221", "22222211", "abbbbbba"],
                                side=["eddc", "3221", "2211", "abba"], clear_up=True)),
        Cube("body", "void_belt_maw", (-2, 8.6, -3.4, 4, 3, 1), faces(trim(lg), north=grid(["wvwv", "mqqm", "vwvw"], lg))),
        *greaves("void_greave", shell(lg, obs, north=GREAVE, south=GREAVE, side=GREAVE, clear_up=True)),
        *pair("right_leg", "void_knee_spike", (-0.5, -2, -0.5, 1, 2, 1), spike, offset=(-0.6, 4.6, -3.4),
              rot=(-0.6, 0.0, 0.0)),
    ]
    claw = tipped(HORN, MAGENTA, 1, at_top=False)
    boots = [
        *sabatons("void_sabaton", shell(lg, obs, north=SABATON, south=SABATON, side=SABATON, clear_up=True,
                                        clear_down=False)),
        *[c for i, x in enumerate((-1.5, 0, 1.5)) for c in
          pair("right_leg", f"void_claw{i}", (-0.5, 0, -3, 1, 1, 3), claw, offset=(x - 0.1, 11, -3),
               rot=(-0.35, 0.0, 0.0))],
        *pair("right_leg", "void_heel_spike", (-0.5, -3, 0, 1, 3, 1), spike, offset=(-0.1, 10, 3), rot=(-1.0, 0.0, 0.0)),
    ]
    return {"HELMET": helmet, "CHESTPLATE": chest, "LEGGINGS": legs, "BOOTS": boots}


# Glowing colours per set: a texel in one of these colours is copied to ``true_<set>_layer_<n>_glow.png`` and
# rendered full bright by WornArmorGlowLayer (RenderType.eyes). The Armor of Balance stays unlit: the neutral
# does not shine.
EMISSIVE = {
    "celestial": {FIRE[2], FIRE[3], FIRE[4]},
    "living": {LIFE[2], LIFE[3]},
    "void": {MAGENTA[2], MAGENTA[3], MAGENTA[4]},
    "balance": set(),
}


SETS = {"balance": _bal, "celestial": _cel, "living": _living, "void": _void}
SLOT_METHOD = {  # method names kept stable for the Java callers and contracts
    ("void", "HELMET"): "addVoidHelmetDetails", ("void", "CHESTPLATE"): "addVoidCrystalKnightDetails",
    ("void", "LEGGINGS"): "addVoidLegDetails", ("void", "BOOTS"): "addVoidBootDetails",
    ("celestial", "HELMET"): "addCelestialHelmetDetails", ("celestial", "CHESTPLATE"): "addCelestialChestDetails",
    ("celestial", "LEGGINGS"): "addCelestialLegDetails", ("celestial", "BOOTS"): "addCelestialBootDetails",
    ("living", "HELMET"): "addLivingHelmetDetails", ("living", "CHESTPLATE"): "addLivingChestDetails",
    ("living", "LEGGINGS"): "addLivingLegDetails", ("living", "BOOTS"): "addLivingBootDetails",
    ("balance", "HELMET"): "addBalanceHelmetDetails", ("balance", "CHESTPLATE"): "addBalanceChestDetails",
    ("balance", "LEGGINGS"): "addBalanceLegDetails", ("balance", "BOOTS"): "addBalanceBootDetails",
    ("balance", "CROWN"): "addBalancedCrown",
}
LAYER_OF_SLOT = {"HELMET": 1, "CHESTPLATE": 1, "BOOTS": 1, "CROWN": 1, "LEGGINGS": 2}


# ----------------------------------------------------------------------------------------- atlas
def region_size(w: int, h: int, d: int) -> tuple[int, int]:
    return 2 * (w + d), d + h


def face_rects(u: int, v: int, w: int, h: int, d: int) -> dict[str, tuple[int, int, int, int]]:
    """Vanilla ModelPart.Cube UV rectangles (x, y, width, height)."""
    return {
        "up": (u + d, v, w, d),
        "down": (u + d + w, v, w, d),
        "west": (u, v + d, d, h),
        "north": (u + d, v + d, w, h),
        "east": (u + d + w, v + d, d, h),
        "south": (u + 2 * d + w, v + d, w, h),
    }


def pack(cubes: list[Cube]) -> dict[str, tuple[int, int]]:
    """Deterministic first-fit packing of every distinct atlas key outside the reserved vanilla area."""
    sizes: dict[str, tuple[int, int]] = {}
    for c in cubes:
        size = region_size(*c.dims)
        if c.key in sizes and sizes[c.key] != size:
            raise ValueError(f"atlas key {c.key} reused with different sizes")
        sizes[c.key] = size
    used = [[False] * TEX_W for _ in range(TEX_H)]
    rx, ry, rw, rh = RESERVED
    for y in range(ry, ry + rh):
        for x in range(rx, rx + rw):
            used[y][x] = True
    out: dict[str, tuple[int, int]] = {}
    for key in sorted(sizes, key=lambda k: (-sizes[k][1], -sizes[k][0], k)):
        w, h = sizes[key]
        placed = False
        for y in range(0, TEX_H - h + 1):
            for x in range(0, TEX_W - w + 1):
                if all(not used[yy][xx] for yy in range(y, y + h) for xx in range(x, x + w)):
                    for yy in range(y, y + h):
                        for xx in range(x, x + w):
                            used[yy][xx] = True
                    out[key] = (x, y)
                    placed = True
                    break
            if placed:
                break
        if not placed:
            raise ValueError(f"atlas full: cannot place {key} ({w}x{h})")
    return out


def paint_atlas(cubes: list[Cube], emissive: set[str] = frozenset()) -> tuple[Image.Image, Image.Image]:
    """Paint the atlas and its glow mask (texels in an emissive colour of a glowing cube, same UVs)."""
    img = Image.new("RGBA", (TEX_W, TEX_H), (0, 0, 0, 0))
    glow = Image.new("RGBA", (TEX_W, TEX_H), (0, 0, 0, 0))
    lit = {_rgb(c) for c in emissive}
    done: set[str] = set()
    for c in cubes:
        if c.key in done:
            continue
        done.add(c.key)
        u, v = c.tex
        w, h, d = c.dims
        swap = {"west": "east", "east": "west"}
        for name, (x, y, fw, fh) in face_rects(u, v, w, h, d).items():
            f = Face(swap.get(name, name) if c.mirror else name, fw, fh)
            c.paint(f)
            for yy in range(fh):
                for xx in range(fw):
                    col = f.px[yy][fw - 1 - xx] if c.mirror else f.px[yy][xx]
                    if col is not None:
                        rgba = _rgb(col)
                        img.putpixel((x + xx, y + yy), rgba)
                        if c.glow and rgba in lit:
                            glow.putpixel((x + xx, y + yy), rgba)
    return img, glow


def palette_size(img: Image.Image) -> int:
    return sum(1 for _, c in img.getcolors(img.width * img.height) if c[3])


MAX_COLOURS = 200  # material surfaces (boss level, 67-97 colours) add in-between tones of every ramp


def material_grain(img: Image.Image, keep: set) -> Image.Image:
    """Vanilla-style material grain like the bosses' textures: sparse one-step darker and lighter texels on every
    opaque texel, except the emissive colours (the glow layer must keep matching them)."""
    keep_rgb = {tuple(int(h[i:i + 2], 16) for i in (1, 3, 5)) for h in keep}
    out = img.copy()
    px = out.load()
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = px[x, y]
            if not a or (r, g, b) in keep_rgb:
                continue
            h = ((x * 73856093) ^ (y * 19349663)) % 100
            if h < 16:
                px[x, y] = (int(r * 0.86), int(g * 0.86), int(b * 0.86), a)
            elif h > 89:
                px[x, y] = (min(255, int(r * 1.1) + 6), min(255, int(g * 1.1) + 6), min(255, int(b * 1.1) + 6), a)
    return out


def material_ramps() -> list:
    """Ramp -> surface pattern of tools/item_art/material_kit.py. Glowing ramps stay as painted."""
    return [(GOLD, "gold"), (WHITE, "ivory", 0.8), (ONYX, "stone"), (OBSIDIAN, "obsidian"), (AMETHYST, "crystal"),
            (HOLY, "silver", 0.8), (OLDBARK, "bark"), (GREEN, "moss"), (FUNGUS, "ivory"), (HORN, "netherite"),
            (TEETH, "ivory"), (FIRE, None), (LIFE, None), (MAGENTA, None), (AGARIC, None)]


DENSITY = 2   # texels per model pixel, like the boss textures; the Java model keeps its 256 x 128 UV size


def material_surface(img: Image.Image, keep: set) -> Image.Image:
    """Per-material surface patterns (hammered gold, ivory pores, onyx veins, obsidian shards, crystal facets,
    polished silver, bark with moss, leaves) on every ramp texel except the emissive colours, which the glow layer
    must keep matching. Replaces the earlier uniform random grain."""
    sys.path.insert(0, str(REPO_ROOT / "tools/item_art"))
    import material_kit as MK
    # glowing ramps map to no material, so emissive texels are only enlarged and the glow layer keeps matching
    return MK.hd(img, material_ramps(), factor=DENSITY)


# ----------------------------------------------------------------------------------------- HD motifs
# Drawn on the density-2 atlas (coordinates in HD texels of the cube's front face; mirrored on left twins):
# engraved and inlaid motifs like the bosses' painted details. Only ramp texels are touched, never glow colours.
def _rays(E, cx, cy, r0, r1, n, inlay, ramp, skip=()):
    for i in range(n):
        if i in skip:
            continue
        a = 2 * math.pi * i / n - math.pi / 2
        pts = E.line(cx + r0 * math.cos(a), cy + r0 * math.sin(a), cx + r1 * math.cos(a), cy + r1 * math.sin(a))
        E.inlay(pts, ramp, 3.2) if (i % 2 == 0) == inlay else E.engrave(pts, 0.8)


def _chevron(E, x0, x1, y, depth=2, inlay=None, depth_cut=0.9):
    mid = (x0 + x1) // 2
    pts = E.line(x0, y, mid, y + depth) + E.line(mid + (1 if (x1 - x0) % 2 else 0), y + depth, x1, y)
    E.inlay(pts, inlay, 3.0) if inlay else E.engrave(pts, depth_cut)


def _crack(E, x, y, steps, seed, w, h, glow_ramp=None):
    pts = []
    for i in range(steps):
        pts.append((x, y))
        k = ((x * 73856093) ^ (y * 19349663) ^ (seed * 83492791) ^ (i * 2654435761)) & 0xFFFF
        y += 1
        x += (-1, 0, 1, 1, -1, 0)[k % 6]
        if not (0 <= x < w and 0 <= y < h):
            break
    E.engrave(pts, 1.2)
    if glow_ramp is not None:
        for j, p in enumerate(pts):
            if j % 3 != 2:
                E.paint(p[0], p[1], glow_ramp, 2.6)


def _cel_motif(kind, E, w, h):
    if kind == "breastplate":   # radiant sun behind the coal: long gold rays, short engraved rays between
        for i in range(8):
            ang = 2 * math.pi * i / 8 - math.pi / 2
            if i in (3, 4, 5):
                continue
            r1 = 8 if i % 2 == 0 else 6
            pts = E.line(w // 2 + 3 * math.cos(ang), 8 + 3 * math.sin(ang), w // 2 + r1 * math.cos(ang),
                         8 + r1 * math.sin(ang))
            E.inlay(pts, GOLD, 3.3) if i % 2 == 0 else E.engrave(pts, 1.8)
        for y in (16, 20):
            _chevron(E, 2, w - 3, y, 2, depth_cut=1.8)
    elif kind == "helm":
        E.inlay(E.line(3, 2, 12, 2) + [(2, 3), (13, 3)], GOLD, 3.4)
        _rays(E, w // 2, 1, 2, 4, 8, False, GOLD, skip=(0, 1, 2, 3, 7))
    elif kind in ("sleeve", "greave"):   # feather chevrons
        for y in range(2, h - 3, 5):
            _chevron(E, 1, w - 2, y, 2, depth_cut=1.8)
    elif kind == "sabaton":
        _chevron(E, 1, w - 2, 5, 2, GOLD)


def _bal_motif(kind, E, w, h):
    if kind == "breastplate":
        E.inlay(E.line(7, 15, 7, 21) + E.line(8, 15, 8, 21), GOLD, 3.0)
        E.inlay(E.line(2, 17, 13, 17), GOLD, 3.4)
        for cx in (3, 12):
            E.inlay(E.line(cx - 2, 21, cx + 2, 21) + [(cx - 2, 20), (cx + 2, 20)], GOLD, 2.8)
            E.engrave(E.line(cx, 18, cx, 19), 0.7)
        E.inlay(E.line(5, 22, 10, 22), GOLD, 2.6)
    elif kind in ("sleeve", "greave"):
        E.engrave(E.line(w // 2 - 1, 2, w // 2 - 1, h - 3), 0.8)
        for y in (5, h // 2 + 3):
            E.stud(w // 2 - 1, y, GOLD, 3.0)
    elif kind == "helm":
        E.engrave(E.line(2, 3, 13, 3), 0.8)
        E.stud(7, 0, GOLD, 3.0)
    elif kind == "sabaton":
        E.stud(w // 2 - 1, 5, GOLD, 3.0)


def _void_motif(kind, E, w, h):
    seeds = {"breastplate": ((3, 1, 14), (11, 2, 20), (7, 12, 11)), "helm": ((4, 0, 6), (12, 1, 7)),
             "sleeve": ((2, 1, 10), (5, 13, 9)), "greave": ((5, 0, 11), (2, 12, 10)), "sabaton": ((3, 0, 6),),
             "belt": ((4, 0, 7), (12, 0, 7))}.get(kind, ())
    for i, (x, y, n) in enumerate(seeds):
        _crack(E, x, y, n, i + len(kind), w, h, AMETHYST)


def _living_motif(kind, E, w, h):
    if kind == "breastplate":
        cx, cy = w // 2, 11
        ring = [(cx + round(4 * math.cos(a / 10)), cy + round(4 * math.sin(a / 10))) for a in range(0, 50)]
        E.engrave(dict.fromkeys(ring), 1.0)
        E.engrave(E.line(cx, cy - 2, cx, cy + 6), 0.9)
        for x in (2, w - 3):
            E.engrave([(x + (y // 3) % 2, y) for y in range(1, h - 1)], 0.8)
        for x, y in ((3, 20), (12, 21), (6, 22)):
            E.inlay([(x, y), (x + 1, y)], GREEN, 3.0, shadow=False)
    elif kind in ("sleeve", "greave", "sabaton", "helm"):
        for x in range(1, w - 1, 3):
            E.engrave([(x + (y // 4) % 2, y) for y in range(1, h - 1) if (x * 7 + y) % 9 != 0], 0.7)
        E.inlay([(1, h - 2), (2, h - 2), (w - 3, h - 3)], GREEN, 3.0, shadow=False)


MOTIFS = {"celestial": _cel_motif, "balance": _bal_motif, "void": _void_motif, "living": _living_motif}


def _motif_kind(name: str) -> str | None:
    for k in ("breastplate", "helm", "sleeve", "greave", "sabaton", "belt"):
        if name.split("_", 1)[1].startswith(k) or f"_{k}" in name and not name.endswith(("_rim", "_tail")):
            return k
    return None


def paint_motifs(img: Image.Image, cubes: list, set_name: str) -> Image.Image:
    sys.path.insert(0, str(REPO_ROOT / "tools/item_art"))
    import material_kit as MK
    arr = np.array(img)
    E = MK.Engraver(arr, material_ramps())
    done = set()
    for c in cubes:
        kind = _motif_kind(c.name)
        if kind is None or c.key in done or "blindfold" in c.name or c.name.endswith("_maw"):
            continue
        done.add(c.key)
        x, y, fw, fh = face_rects(*c.tex, *c.dims)["north"]
        E.face((x * DENSITY, y * DENSITY, fw * DENSITY, fh * DENSITY), mirror=c.mirror)
        MOTIFS[set_name](kind, E, fw * DENSITY, fh * DENSITY)
    return Image.fromarray(arr, "RGBA")


# ----------------------------------------------------------------------------------------- build
@dataclass
class Build:
    slots: dict[str, dict[str, list[Cube]]]  # set -> slot -> cubes (with tex assigned)
    textures: dict[str, Image.Image]  # file name -> image


def build() -> Build:
    slots: dict[str, dict[str, list[Cube]]] = {}
    textures: dict[str, Image.Image] = {}
    for set_name, factory in SETS.items():
        per_slot = factory()
        for layer in (1, 2):
            cubes = [c for slot, cs in per_slot.items() if LAYER_OF_SLOT[slot] == layer for c in cs]
            origin = pack(cubes)
            for c in cubes:
                c.tex = origin[c.key]
            img, glow = paint_atlas(cubes, EMISSIVE[set_name])
            raw = img
            img = material_surface(img, EMISSIVE[set_name])
            img = paint_motifs(img, cubes, set_name)
            # the approved balanced crown is frozen: its atlas regions are only enlarged, never repainted
            big = raw.resize((TEX_W * DENSITY, TEX_H * DENSITY), Image.NEAREST)
            for c in per_slot.get("CROWN", []) if layer == 1 else []:
                u, v = c.tex
                rw, rh = region_size(*c.dims)
                box = (u * DENSITY, v * DENSITY, (u + rw) * DENSITY, (v + rh) * DENSITY)
                img.paste(big.crop(box), box[:2])
            glow = glow.resize((TEX_W * DENSITY, TEX_H * DENSITY), Image.NEAREST)
            if palette_size(img) > MAX_COLOURS:
                raise ValueError(f"true_{set_name}_layer_{layer}: {palette_size(img)} colours > {MAX_COLOURS}")
            textures[f"true_{set_name}_layer_{layer}.png"] = img
            if glow.getbbox() is not None:
                textures[f"true_{set_name}_layer_{layer}_glow.png"] = glow
        names: dict[tuple[str, str], str] = {}
        for slot, cs in per_slot.items():
            for c in cs:
                if (c.bone, c.name) in names:
                    raise ValueError(f"duplicate part {c.bone}/{c.name} in {set_name}")
                names[(c.bone, c.name)] = slot
        slots[set_name] = per_slot
    # The True Void chestplate keeps its own file name in TruePathArmorItem; it is the same atlas.
    textures["true_void_chestplate_layer_1.png"] = textures["true_void_layer_1.png"].copy()
    textures["true_void_chestplate_layer_1_glow.png"] = textures["true_void_layer_1_glow.png"].copy()
    return Build(slots, textures)


# ----------------------------------------------------------------------------------------- java
def jf(v: float) -> str:
    s = f"{v:.7f}".rstrip("0").rstrip(".")
    if s in ("-0", ""):
        s = "0"
    return s + "F"


def java_cube(c: Cube) -> str:
    x, y, z, w, h, d = c.box
    args = ", ".join(jf(a) for a in (x, y, z, w, h, d))
    grow = f", new CubeDeformation({jf(c.grow)})"
    if c.rot is not None:
        ox, oy, oz = c.offset or (0.0, 0.0, 0.0)
        pose = "PartPose.offsetAndRotation(" + ", ".join(jf(a) for a in (ox, oy, oz, *c.rot)) + ")"
    elif c.offset is not None:
        pose = "PartPose.offset(" + ", ".join(jf(a) for a in c.offset) + ")"
    else:
        pose = "PartPose.ZERO"
    return (f'        root.getChild("{c.bone}").addOrReplaceChild("{c.name}",\n'
            f"                CubeListBuilder.create().texOffs({c.tex[0]}, {c.tex[1]})"
            f".addBox({args}{grow}),\n"
            f"                {pose});\n")


def java_source(b: Build) -> str:
    out = [JAVA_HEAD]
    for (set_name, slot), method in SLOT_METHOD.items():
        out.append(f"    private static void {method}(PartDefinition root) {{\n")
        for c in b.slots[set_name][slot]:
            out.append(java_cube(c))
        out.append("    }\n\n")
    out[-1] = "    }\n"
    out.append("}\n")
    return "".join(out)


JAVA_HEAD = '''package com.Momik.usless_mobs.client;

import com.Momik.usless_mobs.item.TruePathArmorItem;
import net.minecraft.client.model.HumanoidModel;
import net.minecraft.client.model.geom.ModelPart;
import net.minecraft.client.model.geom.PartPose;
import net.minecraft.client.model.geom.builders.CubeDeformation;
import net.minecraft.client.model.geom.builders.CubeListBuilder;
import net.minecraft.client.model.geom.builders.LayerDefinition;
import net.minecraft.client.model.geom.builders.MeshDefinition;
import net.minecraft.client.model.geom.builders.PartDefinition;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.item.ArmorItem;

/**
 * Worn model of the True Path armour, the Armor of Balance and the worn balanced crown.
 *
 * <p>GENERATED by {@code tools/armor_graphics/build_true_path_worn.py} together with the matching
 * {@code textures/models/armor/true_*_layer_*.png} atlases. Do not edit by hand: change the spec there and
 * rerun the script, otherwise cubes and painted atlas areas drift apart.
 *
 * <p>The vanilla humanoid cubes stay (HumanoidModel needs the parts) but are not inflated and sample the
 * transparent 64 x 32 corner of each atlas, so only the named cuboids below are visible. Every cuboid is a
 * child of the bone it follows, so arm and leg pieces swing with the limbs.
 */
public class WornTruePathArmorModel extends HumanoidModel<LivingEntity> {
    private WornTruePathArmorModel(ModelPart root) {
        super(root);
    }

    public static WornTruePathArmorModel create(TruePathArmorItem.Path path, ArmorItem.Type type) {
        MeshDefinition mesh = HumanoidModel.createMesh(new CubeDeformation(0.0F), 0.0F);
        PartDefinition root = mesh.getRoot();
        if (path == TruePathArmorItem.Path.VOID) {
            if (type == ArmorItem.Type.HELMET) {
                addVoidHelmetDetails(root);
            } else if (type == ArmorItem.Type.CHESTPLATE) {
                addVoidCrystalKnightDetails(root);
            } else if (type == ArmorItem.Type.LEGGINGS) {
                addVoidLegDetails(root);
            } else {
                addVoidBootDetails(root);
            }
        } else if (path == TruePathArmorItem.Path.CELESTIAL) {
            if (type == ArmorItem.Type.HELMET) {
                addCelestialHelmetDetails(root);
            } else if (type == ArmorItem.Type.CHESTPLATE) {
                addCelestialChestDetails(root);
            } else if (type == ArmorItem.Type.LEGGINGS) {
                addCelestialLegDetails(root);
            } else {
                addCelestialBootDetails(root);
            }
        } else {
            if (type == ArmorItem.Type.HELMET) {
                addLivingHelmetDetails(root);
            } else if (type == ArmorItem.Type.CHESTPLATE) {
                addLivingChestDetails(root);
            } else if (type == ArmorItem.Type.LEGGINGS) {
                addLivingLegDetails(root);
            } else {
                addLivingBootDetails(root);
            }
        }
        return new WornTruePathArmorModel(LayerDefinition.create(mesh, 256, 128).bakeRoot());
    }

    public static WornTruePathArmorModel createBalancedCrown() {
        MeshDefinition mesh = HumanoidModel.createMesh(new CubeDeformation(0.0F), 0.0F);
        PartDefinition root = mesh.getRoot();
        addBalancedCrown(root);
        return new WornTruePathArmorModel(LayerDefinition.create(mesh, 256, 128).bakeRoot());
    }

    public static WornTruePathArmorModel createBalanced(ArmorItem.Type type) {
        MeshDefinition mesh = HumanoidModel.createMesh(new CubeDeformation(0.0F), 0.0F);
        PartDefinition root = mesh.getRoot();
        if (type == ArmorItem.Type.HELMET) {
            addBalanceHelmetDetails(root);
        } else if (type == ArmorItem.Type.CHESTPLATE) {
            addBalanceChestDetails(root);
        } else if (type == ArmorItem.Type.LEGGINGS) {
            addBalanceLegDetails(root);
        } else {
            addBalanceBootDetails(root);
        }
        return new WornTruePathArmorModel(LayerDefinition.create(mesh, 256, 128).bakeRoot());
    }

    public static void showForType(HumanoidModel<?> model, ArmorItem.Type type) {
        model.setAllVisible(false);
        switch (type) {
            case HELMET -> {
                model.head.visible = true;
                model.hat.visible = true;
            }
            case CHESTPLATE -> {
                model.body.visible = true;
                model.rightArm.visible = true;
                model.leftArm.visible = true;
            }
            case LEGGINGS -> {
                model.body.visible = true;
                model.rightLeg.visible = true;
                model.leftLeg.visible = true;
            }
            case BOOTS -> {
                model.rightLeg.visible = true;
                model.leftLeg.visible = true;
            }
        }
    }

    public static void showCrown(HumanoidModel<?> model) {
        model.setAllVisible(false);
        model.head.visible = true;
        model.hat.visible = true;
    }

'''


def png_bytes(img: Image.Image) -> bytes:
    buf = io.BytesIO()
    img.save(buf, format="PNG", optimize=True)
    return buf.getvalue()


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--check", action="store_true", help="only verify that the committed outputs are current")
    ap.add_argument("--uv-debug", type=Path, help="also write an enlarged atlas sheet with part outlines here")
    ap.add_argument("--out-dir", type=Path, help="write a proposal here (textures/models/armor/*, Java alongside) "
                                                 "instead of into the mod")
    args = ap.parse_args(argv)
    if args.out_dir:
        b = build()
        tex_dir = args.out_dir / "textures/models/armor"
        tex_dir.mkdir(parents=True, exist_ok=True)
        for name, img in b.textures.items():
            (tex_dir / name).write_bytes(png_bytes(img))
        (args.out_dir / "WornTruePathArmorModel.java").write_text(java_source(b), encoding="utf-8", newline="\n")
        print(f"proposal: {len(b.textures)} atlases -> {args.out_dir}")
        return 0
    b = build()
    java = java_source(b)
    stale = []
    if JAVA_PATH.read_text(encoding="utf-8") != java:
        stale.append(JAVA_PATH)
    for name, img in b.textures.items():
        path = ARMOR_DIR / name
        if not path.exists():
            stale.append(path)
            continue
        with Image.open(path) as cur:
            if cur.convert("RGBA").tobytes() != img.tobytes() or cur.size != img.size:
                stale.append(path)
    if args.check:
        for p in stale:
            print(f"stale: {p.relative_to(REPO_ROOT)}")
        return 1 if stale else 0
    JAVA_PATH.write_text(java, encoding="utf-8", newline="\n")
    for name, img in b.textures.items():
        (ARMOR_DIR / name).write_bytes(png_bytes(img))
    if args.uv_debug:
        args.uv_debug.mkdir(parents=True, exist_ok=True)
        for name, img in b.textures.items():
            big = Image.new("RGBA", img.size, (40, 40, 48, 255))
            big.alpha_composite(img)
            big.resize((img.width * 6, img.height * 6), Image.NEAREST).save(args.uv_debug / name)
    parts = sum(len(cs) for s in b.slots.values() for cs in s.values())
    print(f"true path worn armour: {parts} cuboids, {len(b.textures)} atlases -> {JAVA_PATH.relative_to(REPO_ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
