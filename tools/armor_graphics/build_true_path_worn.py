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
import sys
from dataclasses import dataclass, field, replace
from pathlib import Path
from typing import Callable

from PIL import Image

REPO_ROOT = Path(__file__).resolve().parents[2]
JAVA_PATH = REPO_ROOT / "src/main/java/com/Momik/usless_mobs/client/WornTruePathArmorModel.java"
ARMOR_DIR = REPO_ROOT / "src/main/resources/assets/usless_mobs/textures/models/armor"
TEX_W, TEX_H = 128, 64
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

# Armor of Balance: warm ivory plate (cool lavender shadows), gold trim, onyx inlay, brown leather straps
IVORY = ("#5d5468", "#a59ca4", "#d8cebb", "#eee6d2", "#fffaee")
LEATHER = ("#3a2116", "#5f3a22", "#8a5a34")
# Celestial: pearl plate (blue-violet shadows), gold trim, sky crystal, deep-blue cloth
PEARL = ("#585e8c", "#9aa3c6", "#d8deec", "#f0f3fa", "#ffffff")
SKY = ("#1d4f8f", "#2f86c8", "#5cc4ef", "#a8ecff", "#effdff")
CLOTH = ("#1c2a66", "#2e4796", "#4466c0")
# Living: bark plate (plum-brown shadows), moss trim, living crystal, antler bone, leaves
BARK = ("#24151a", "#432a22", "#664429", "#8a6636", "#ad8a4c")
MOSS = ("#1a3416", "#2c5a1c", "#46852a", "#6eb03a", "#a6d85a")
LIFE = ("#0c4f3c", "#169a63", "#4fdc95", "#c8ffe6")
ANTLER = ("#6e5a4a", "#b9a585", "#ece0c2")
LEAF = ("#164a26", "#24733a", "#3c9e46", "#66c654")
# Void: obsidian plate (blue-black shadows, violet chips), amethyst trim, magenta void glow
OBSIDIAN = ("#040309", "#0e0a1c", "#1a1230", "#2c1f4a", "#4a3878")
AMETHYST = ("#2e1656", "#53309a", "#8456cc", "#b58cf0", "#ead8ff")
VOIDGLOW = ("#5c0b63", "#a51fb2", "#ee52ee", "#ffd2ff")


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


def bark_tex(f: Face, x: int, y: int, ch: str) -> str | None:
    """Oak-log grain: wavy vertical grooves (shadow) with a lit ridge on their left, dark knots now and then."""
    letters = {"0": "0", "1": "1", "2": "2", "3": "3"}
    groove = (x + (y // 3) + (1 if f.name in ("west", "south") else 0)) % 3 == 0
    if ch == "2":
        if groove:
            return LIVING_LG["1"] if (x * 3 + y) % 7 else LIVING_LG["0"]
        if (x + (y // 3)) % 3 == 1 and y % 4 == 1:
            return LIVING_LG["3"]
        return None
    if ch == "3" and groove:
        return LIVING_LG["2"]
    del letters
    return None


def obsidian_tex(f: Face, x: int, y: int, ch: str) -> str | None:
    """Obsidian: deep body with a few sharp violet chips (bright pixel + lit neighbour), never noise."""
    seed = {"north": 0, "south": 5, "west": 9, "east": 3, "up": 7, "down": 2}[f.name]
    if ch == "2":
        v = (x * 7 + y * 5 + seed) % 19
        if v == 0:
            return VOID_LG["4"]
        if v == 1:
            return VOID_LG["3"]
    return None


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


def leafy(lg: dict[str, str]) -> Painter:
    """Clustered leaves (vanilla leaves feel): 2x2 leaf clumps lit top-left, a few dark gaps, no salt noise."""

    def paint(f: Face) -> None:
        for y in range(f.h):
            for x in range(f.w):
                cx, cy = x % 2, y % 2
                clump = ((x // 2) * 3 + (y // 2) * 5) % 4
                if f.name == "down":
                    c = lg["u"]
                elif cx == 0 and cy == 0:
                    c = lg["x"] if clump != 3 else lg["w"]
                elif cx == 1 and cy == 1:
                    c = lg["v"] if clump != 0 else lg["u"]
                else:
                    c = lg["w"]
                f.set(x, y, c)
        if f.name == "up":
            f.set(0, 0, lg["x"])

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


def helm(name: str, paint: Painter) -> Cube:
    return Cube("head", name, (-4, -8, -4, 8, 8, 8), paint, 1.0)


def breastplate(name: str, paint: Painter) -> Cube:
    return Cube("body", name, (-4, 0, -2, 8, 12, 4), paint, 1.0)


def sleeves(name: str, paint: Painter) -> list[Cube]:
    return pair("right_arm", name, (-3, -2, -2, 4, 12, 4), paint, 1.0)


def pauldron_box() -> tuple:
    # outer edge 2.7 texels past the sleeve, inner edge stops at x = -5.3 (outside the helmet side)
    return (-6.5, -3.5, -3.5, 6, 3, 7)


def belt(name: str, paint: Painter) -> Cube:
    return Cube("body", name, (-4, 8, -2, 8, 4, 4), paint, 0.6)


def greaves(name: str, paint: Painter) -> list[Cube]:
    return pair("right_leg", name, (-2, 0, -2, 4, 12, 4), paint, 0.5)


def sabatons(name: str, paint: Painter) -> list[Cube]:
    return pair("right_leg", name, (-2, 6, -2, 4, 6, 4), paint, 1.0)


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


# ============================================================================== BALANCE (ivory/gold/onyx)
BALANCE_LG = legend(IVORY, GOLD, strap=LEATHER, extra=ONYX, z=GOLD_DEEP, S=GOLD_SPARK)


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


def _bal() -> dict[str, list[Cube]]:
    lg = BALANCE_LG
    onyx = legend(ONYX, GOLD, z=GOLD_DEEP)  # onyx plates with gold trim (chaos pauldron inlay)
    gold_plate = legend(("#8a4a0e",) + GOLD[1:], GOLD, z=GOLD_DEEP)  # gold as plate material

    # Paladin great helm: gold crown rim, gold ridge, onyx T-visor, rivets, gold chin band.
    helm_front = ["cddeeddb",
                  "343dc321",
                  "332dc221",
                  "buuuuuua",
                  "312vu211",
                  "3e2vu2b1",
                  "222vu210",
                  "abccccba"]
    chest_front = ["cddeeddb",
                   "34433321",
                   "34333221",
                   "33322221",
                   "33222221",
                   "32222221",
                   "11111110",
                   "dddedddc",
                   "azbccbza",
                   "333dc321",
                   "111ba110",
                   "322dc221"]
    taijitu = ["d444wc",
               "44v4xw",
               "4444xw",
               "34wwwv",
               "33w4wv",
               "b3wwva"]
    temple = ["_ec_",
              "e4wa",
              "d3va",
              "_ba_"]
    belt_front = ["ddddeddc",
                  "tsstsstr",
                  "rsrrsrrr",
                  "abbbbbba"]
    belt_side = ["eddc", "tsst", "rsrr", "abba"]
    buckle = ["dec", "4cv", "cba"]

    helmet = [
        helm("balance_helm", shell(lg, None, north=helm_front, south=HELM_BACK, side=HELM_SIDE, up=helm_up(lg))),
        Cube("head", "balance_crest_ridge", (-1, -10.5, -4.6, 2, 2, 9), trim(lg)),
        Cube("head", "balance_crest_fin", (-0.5, -12.5, -3.5, 1, 2, 6), faces(trim(lg), up=grid(["e"] * 6, lg))),
        Cube("head", "balance_crest_jewel", (-1, -9.6, -5.8, 2, 2, 1), faces(trim(lg), north=grid(["4w", "3v"], lg))),
        Cube("head", "balance_brow", (-4, -6.4, -5.6, 8, 1, 1), trim(lg)),
        *pair("head", "balance_temple", (-5.8, -6.5, -2, 1, 4, 4), faces(trim(lg), west=grid(temple, lg),
                                                                           east=grid(temple, lg))),
    ]
    order = faces(plate(lg, trim_bottom=True), up=grid(["233332",
                                                          "344333",
                                                          "3dddc2",
                                                          "3dSdc2",
                                                          "3dccb2",
                                                          "333322",
                                                          "222221"], lg))
    chaos = faces(plate(gold_plate, trim_bottom=True), up=grid(["233332",
                                                                  "344333",
                                                                  "3yxwv2",
                                                                  "3xwvu2",
                                                                  "3wvuu2",
                                                                  "333322",
                                                                  "222221"], {**gold_plate, **{k: lg[k] for k in "uvwxy"}}))
    chest = [
        breastplate("balance_breastplate", shell(lg, None, north=chest_front, south=CHEST_BACK, side=CHEST_SIDE,
                                                 clear_up=True)),
        Cube("body", "balance_emblem", (-3, 1.5, -4, 6, 6, 1), faces(trim(lg), north=grid(taijitu, lg))),
        Cube("body", "balance_gorget", (-3, -1.5, -3.5, 6, 2, 7), faces(trim(lg, rivets=True), up=ring_only(GOLD),
                                                                        down=clear)),
        *sleeves("balance_sleeve", shell(lg, None, north=SLEEVE, south=SLEEVE, side=SLEEVE, clear_up=False)),
        Cube("right_arm", "balance_pauldron_order", pauldron_box(), order),
        Cube("right_arm", "balance_pauldron_order_cap", (-6, -4.5, -3, 5, 1, 6), faces(trim(lg), down=clear)),
        Cube("right_arm", "balance_pauldron_order_lame", (-7, -0.6, -3.4, 3, 1, 7), trim(lg, rivets=True)),
        Cube("right_arm", "balance_pauldron_order_lame_low", (-6.6, 0.4, -3.1, 3, 1, 6), plate(lg)),
        Cube("left_arm", "balance_pauldron_chaos", (0.5, -3.5, -3.5, 6, 3, 7), chaos),
        Cube("left_arm", "balance_pauldron_chaos_lame", (4, -0.6, -3.4, 3, 1, 7), plate(onyx)),
        Cube("left_arm", "balance_pauldron_chaos_lame_low", (3.6, 0.4, -3.1, 3, 1, 6), trim(lg, rivets=True)),
        Cube("left_arm", "balance_pauldron_chaos_spike", (3, -6.5, -1, 2, 3, 2), trim(lg)),
        Cube("left_arm", "balance_pauldron_chaos_tip", (3.5, -8.5, -0.5, 1, 2, 1), plate(onyx)),
    ]
    legs = [
        belt("balance_belt", shell(lg, None, north=belt_front, south=belt_front, side=belt_side, clear_up=True)),
        Cube("body", "balance_buckle", (-1.5, 8.8, -3.3, 3, 3, 1), faces(trim(lg), north=grid(buckle, lg))),
        *greaves("balance_greave", shell(lg, None, north=GREAVE, south=GREAVE, side=GREAVE, side_outer=GREAVE_OUTER,
                                         clear_up=True)),
        *pair("right_leg", "balance_fauld", (-2.2, -0.8, -3.1, 4, 3, 1), plate(lg, trim_bottom=True), 0.1),
        *pair("right_leg", "balance_knee", (-2, 4.6, -3.3, 4, 3, 1), faces(trim(lg), north=grid(["dedc", "e4wa", "abba"], lg)), 0.1),
        *pair("right_leg", "balance_tasset", (-3.6, -0.5, -2.5, 1, 4, 5), plate(lg, trim_bottom=True)),
    ]
    boots = [
        *sabatons("balance_sabaton", shell(lg, None, north=SABATON, south=SABATON, side=SABATON, clear_up=True,
                                           clear_down=False)),
        *pair("right_leg", "balance_toe", (-2, 10, -4.3, 4, 2, 1), faces(trim(lg), north=grid(["dSdc", "abba"], lg)), 0.2),
        *pair("right_leg", "balance_boot_cuff", (-3, 5.6, -3, 6, 1, 6), faces(trim(lg, rivets=True), up=ring_only(GOLD),
                                                                               down=ring_only(GOLD)), 0.5),
        *pair("right_leg", "balance_spur", (-0.5, 10.4, 3.1, 1, 1, 2), trim(lg)),
    ]
    return {"HELMET": helmet, "CHESTPLATE": chest, "LEGGINGS": legs, "BOOTS": boots, "CROWN": _crown()}


# ============================================================================ CELESTIAL (pearl/gold/sky)
CELESTIAL_LG = legend(PEARL, GOLD, gem=SKY, strap=CLOTH, z=GOLD_DEEP)


def _cel() -> dict[str, list[Cube]]:
    lg = CELESTIAL_LG
    # Open angelic helm: gold circlet, sky gem on the brow, gold nasal guard, cheek plates.
    helm_front = ["cddeeddb",
                  "34dqpd21",
                  "33bnmb21",
                  "3__dc__1",
                  "3__cb__1",
                  "2__ba__1",
                  "3______1",
                  "bc____ba"]
    chest_front = ["cddeeddb",
                   "3d4334d1",
                   "34d33d21",
                   "dc3223cb",
                   "cb2222ba",
                   "33d22d21",
                   "2d1111d0",
                   "dddedddc",
                   "azsttsza",
                   "333dc321",
                   "111ba110",
                   "322dc221"]
    sun_gem = ["dqpc", "qpnb", "pnmb", "cbba"]

    def feather(f: Face) -> None:  # pearl feather, gold quill along the bottom, sky tip at the back
        rows = _letters(f, "01234")
        if f.name in ("west", "east", "north", "south") and f.h >= 2:
            rows[-1] = "c" * f.w
            back = 0 if f.name == "west" else f.w - 1
            if f.name in ("west", "east"):
                rows = [r[:back] + ("p" if i == 0 else "n") + r[back + 1:] for i, r in enumerate(rows)]
        grid(rows, lg)(f)

    def wing_plate(f: Face) -> None:  # shoulder wing feather seen from the front: sky edge outside
        rows = _letters(f, "01234")
        if f.name in ("north", "south"):
            outer = 0 if f.name == "north" else f.w - 1
            rows[-1] = "c" * f.w
            rows = [r[:outer] + ("q" if i == 0 else "n") + r[outer + 1:] for i, r in enumerate(rows)]
        elif f.name == "west":
            rows = ["n" * f.w for _ in rows]
            rows[0] = "q" + rows[0][1:]
        grid(rows, lg)(f)

    gold = trim(lg)
    helmet = [
        helm("celestial_helm", shell(lg, None, north=helm_front, south=HELM_BACK, side=HELM_SIDE, up=helm_up(lg))),
        *pair("head", "celestial_wing_low", (-6, -7, -1, 1, 2, 5), feather),
        *pair("head", "celestial_wing_mid", (-6.5, -9, 0, 1, 3, 5), feather),
        *pair("head", "celestial_wing_high", (-7, -11.5, 1.5, 1, 3, 4), feather),
        Cube("head", "celestial_crest_gem", (-1, -12, -3.5, 2, 3, 2), gem(lg)),
        *pair("head", "celestial_crest_shard", (-3, -11, -3, 1, 2, 1), gem(lg)),
        Cube("head", "celestial_crest_base", (-3.5, -9.5, -4, 7, 1, 2), faces(gold, down=clear)),
        # sun-ray fan behind the head (follows the head bone)
        *rays("celestial_halo_ray", (0.0, -7.0, 4.4), ((6, 0), (5, 32), (4, 62)), gold),
    ]
    pauldron = faces(plate(lg, trim_bottom=True), up=grid(["233332",
                                                           "344333",
                                                           "333332",
                                                           "ddedcb",
                                                           "333332",
                                                           "333322",
                                                           "222221"], lg))
    chest = [
        breastplate("celestial_breastplate", shell(lg, None, north=chest_front, south=CHEST_BACK, side=CHEST_SIDE,
                                                   clear_up=True)),
        Cube("body", "celestial_sun_gem", (-2, 2, -4, 4, 4, 1), faces(gold, north=grid(sun_gem, lg))),
        Cube("body", "celestial_gorget", (-3, -1.5, -3.5, 6, 2, 7), faces(trim(lg, rivets=True), up=ring_only(GOLD),
                                                                          down=clear)),
        Cube("body", "celestial_back_sun", (-3, 1, 3, 6, 6, 1), faces(gold, south=grid(["_cdec_",
                                                                                         "cdqpcb",
                                                                                         "eqpnmb",
                                                                                         "dpnmkb",
                                                                                         "cbmkba",
                                                                                         "_bbaa_"], lg))),
        *sleeves("celestial_sleeve", shell(lg, None, north=SLEEVE, south=SLEEVE, side=SLEEVE)),
        *pair("right_arm", "celestial_pauldron", pauldron_box(), pauldron),
        *pair("right_arm", "celestial_pauldron_rim", (-7, -1.5, -3, 1, 2, 6), gold),
        *pair("right_arm", "celestial_pauldron_gem", (-7.4, -2.6, -1, 1, 2, 2), gem(lg)),
        *pair("right_arm", "celestial_wing_inner", (-8, -6.5, 1.5, 4, 3, 1), wing_plate),
        *pair("right_arm", "celestial_wing_middle", (-10, -9.5, 1.75, 4, 4, 1), wing_plate),
        *pair("right_arm", "celestial_wing_outer", (-11, -11.5, 2, 3, 3, 1), wing_plate),
    ]
    belt_front = ["ddddeddc", "tssttsst", "rsrrsrrr", "abbbbbba"]
    legs = [
        belt("celestial_belt", shell(lg, None, north=belt_front, south=belt_front, side=["eddc", "tsst", "rsrr", "abba"],
                                     clear_up=True)),
        Cube("body", "celestial_buckle", (-1.5, 8.8, -3.3, 3, 3, 1), faces(gold, north=grid(["dec", "cqb", "cba"], lg))),
        *greaves("celestial_greave", shell(lg, None, north=GREAVE, south=GREAVE, side=GREAVE, side_outer=GREAVE_OUTER,
                                           clear_up=True)),
        *pair("right_leg", "celestial_fauld", (-2.2, -0.8, -3.1, 4, 3, 1), plate(lg, trim_bottom=True), 0.1),
        *pair("right_leg", "celestial_knee", (-2, 4.6, -3.3, 4, 3, 1), faces(gold, north=grid(["deec", "dqpb", "abba"], lg)), 0.1),
        *pair("right_leg", "celestial_tasset", (-3.6, -0.5, -2.5, 1, 4, 5), feather),
    ]
    boots = [
        *sabatons("celestial_sabaton", shell(lg, None, north=SABATON, south=SABATON, side=SABATON, clear_up=True,
                                             clear_down=False)),
        *pair("right_leg", "celestial_toe", (-2, 10, -4.3, 4, 2, 1), faces(gold, north=grid(["dqdc", "abba"], lg)), 0.2),
        *pair("right_leg", "celestial_ankle_wing", (-4, 6.5, -0.5, 1, 2, 4), feather),
        *pair("right_leg", "celestial_ankle_wing_tip", (-4.5, 5, 0.5, 1, 2, 4), feather),
    ]
    return {"HELMET": helmet, "CHESTPLATE": chest, "LEGGINGS": legs, "BOOTS": boots}


# ============================================================================== LIVING (bark/moss/crystal)
LIVING_LG = legend(BARK, MOSS, gem=LIFE + (LIFE[3],), strap=(BARK[1], BARK[3], BARK[4]), extra=LEAF)


def _living() -> dict[str, list[Cube]]:
    lg = LIVING_LG
    leaf_lg = legend(LEAF + (LEAF[3],), MOSS, extra=LEAF)
    antler = legend((ANTLER[0], ANTLER[0], ANTLER[1], ANTLER[2], ANTLER[2]), MOSS)
    # Druid hood: moss rim, living-crystal seed on the brow, open face, moss beard at the jaw.
    helm_front = ["eddcddcb",
                  "c3bppb2a",
                  "3221n211",
                  "3______1",
                  "2______1",
                  "3______0",
                  "2______1",
                  "cb____ba"]
    hood_side = ["eddcdddb",
                 "cbc3bcba",
                 "3b222221",
                 "32222221",
                 "32222221",
                 "32222211",
                 "22222211",
                 "cbbccbba"]
    hood_back = ["edddcddb",
                 "cbcbccba",
                 "32b22221",
                 "32222221",
                 "32222221",
                 "22222211",
                 "cbcbccba",
                 "abbabbba"]
    chest_front = ["eddcddcb",
                   "cbc3bcba",
                   "3b22b221",
                   "32222221",
                   "32222221",
                   "32222211",
                   "22111110",
                   "tststtsr",
                   "rsrrsrrr",
                   "32222221",
                   "11111110",
                   "32222211"]
    chest_back = ["eddcddcb",
                  "cbc3bcba",
                  "32222221",
                  "32222221",
                  "32222221",
                  "32222221",
                  "22111110",
                  "tststtsr",
                  "rsrrsrrr",
                  "32222221",
                  "11111110",
                  "32222211"]
    chest_side = ["eddc", "cbca", "3221", "3221", "3221", "3221", "2110", "tstr", "rsrr", "3221", "1110", "3221"]
    sleeve = ["1110", "2210", "3221", "3221", "ecdc", "bbca", "1110", "3221", "3221", "3221", "tstr", "rsrr"]
    greave = ["2210", "3221", "3221", "3221", "1110", "eccb", "bbca", "3221", "3221", "3221", "2211", "1110"]
    greave_outer = ["2210", "3221", "3ts1", "3sr1", "1110", "eccb", "bbca", "3221", "3ts1", "3sr1", "2211", "1110"]
    sabaton = ["edcb", "cbba", "3221", "3221", "2211", "1001"]
    knot = ["2321", "3__1", "2__0", "1100"]

    bark = bark_tex
    moss = trim(lg)
    helmet = [
        helm("living_helm", shell(lg, bark, north=helm_front, south=hood_back, side=hood_side,
                                  up=grid(["eddddddc",
                                           "dedcddcb",
                                           "ddcdcdcb",
                                           "dcddcdcb",
                                           "ddcdddcb",
                                           "dcdcddbb",
                                           "cdddcdbb",
                                           "cccbbbba"], lg))),
        Cube("head", "living_leaf_cap", (-4, -11, -3, 8, 2, 7), leafy(leaf_lg)),
        *pair("head", "living_leaf_tuft", (-5, -10.5, -5, 3, 2, 3), leafy(leaf_lg)),
        Cube("head", "living_brow_crystal", (-1, -8.2, -5.8, 2, 3, 1), gem(lg)),
        # antlers: bone tines growing from the hood, a leaf at each crown
        *pair("head", "living_antler_base", (-5.5, -11, 0, 1, 3, 1), plate(antler, streak=False)),
        *pair("head", "living_antler_out", (-7.5, -12, 0, 3, 1, 1), plate(antler, streak=False)),
        *pair("head", "living_antler_up", (-7.5, -15, 0, 1, 3, 1), plate(antler, streak=False)),
        *pair("head", "living_antler_fork", (-5.5, -14, 0, 1, 2, 1), plate(antler, streak=False)),
        *pair("head", "living_antler_tine", (-9.5, -14, 0, 2, 1, 1), plate(antler, streak=False)),
        *pair("head", "living_antler_leaf", (-8.5, -17, -0.5, 2, 2, 2), leafy(leaf_lg)),
    ]
    stump = faces(plate(lg, bark, trim_bottom=False), up=grid(["eddddc",
                                                                "dedcdb",
                                                                "ddcdcb",
                                                                "dcddcb",
                                                                "ddcdcb",
                                                                "dcdcbb",
                                                                "cccbba"], lg))
    chest = [
        breastplate("living_breastplate", shell(lg, bark, north=chest_front, south=chest_back, side=chest_side,
                                                clear_up=True)),
        Cube("body", "living_knot", (-2, 2, -4, 4, 4, 1), faces(plate(lg, bark), north=grid(knot, lg, bark))),
        Cube("body", "living_heartwood", (-1, 3, -4.5, 2, 2, 1), gem(lg)),
        Cube("body", "living_moss_collar", (-3, -1.5, -3.5, 6, 2, 7), faces(moss, up=ring_only(MOSS), down=clear)),
        Cube("body", "living_back_log", (-2, 0, 3, 4, 9, 1), plate(lg, bark)),
        Cube("body", "living_back_leaves", (-3, -1.5, 3, 6, 2, 2), leafy(leaf_lg)),
        *sleeves("living_sleeve", shell(lg, bark, north=sleeve, south=sleeve, side=sleeve)),
        *pair("right_arm", "living_stump", pauldron_box(), stump),
        *pair("right_arm", "living_shoulder_moss", (-6.5, -4.5, -3, 5, 1, 6), faces(moss, down=clear)),
        *pair("right_arm", "living_shoulder_leaves", (-7, -5.5, -2.5, 3, 2, 4), leafy(leaf_lg)),
        *pair("right_arm", "living_shoulder_crystal", (-4.5, -6.5, -2, 1, 2, 1), gem(lg)),
        *pair("right_arm", "living_shoulder_sprout", (-6, -7.5, 1, 1, 3, 1), plate(antler, streak=False)),
    ]
    legs = [
        belt("living_belt", shell(lg, None, north=["eddcdddc", "tststtsr", "rsrrsrrr", "abbabbba"],
                                  south=["eddcdddc", "tststtsr", "rsrrsrrr", "abbabbba"],
                                  side=["eddc", "tstr", "rsrr", "abba"], clear_up=True)),
        Cube("body", "living_belt_seed", (-1, 9, -3.2, 2, 2, 1), gem(lg)),
        *greaves("living_greave", shell(lg, bark, north=greave, south=greave, side=greave, side_outer=greave_outer,
                                        clear_up=True)),
        *pair("right_leg", "living_knee", (-2, 4.6, -3.3, 4, 3, 1), faces(moss, north=grid(["edcb", "cnmb", "bbba"], lg)), 0.1),
        *pair("right_leg", "living_hip_bark", (-3.6, -0.5, -2.5, 1, 4, 5), plate(lg, bark)),
        *pair("right_leg", "living_hip_leaf", (-4.1, -1.5, -1.5, 1, 3, 3), leafy(leaf_lg)),
        *pair("right_leg", "living_fauld_leaf", (-2.2, -0.8, -3.1, 4, 3, 1), leafy(leaf_lg), 0.1),
    ]
    boots = [
        *sabatons("living_sabaton", shell(lg, bark, north=sabaton, south=sabaton, side=sabaton, clear_up=True,
                                          clear_down=False)),
        *pair("right_leg", "living_root_toe", (-2, 10, -4.3, 4, 2, 1), faces(plate(lg, bark), north=grid(["3221", "1010"], lg)), 0.2),
        *pair("right_leg", "living_root_heel", (-1.5, 11, 2.8, 3, 1, 1), plate(lg, bark), 0.2),
        *pair("right_leg", "living_root_tendril", (-3.4, 9.5, -2.5, 1, 2, 2), plate(antler, streak=False)),
        *pair("right_leg", "living_ankle_leaf", (-4.5, 5.5, -1.5, 2, 2, 3), leafy(leaf_lg)),
    ]
    return {"HELMET": helmet, "CHESTPLATE": chest, "LEGGINGS": legs, "BOOTS": boots}


# ================================================================================ VOID (obsidian/amethyst)
VOID_LG = legend(OBSIDIAN, AMETHYST, gem=VOIDGLOW + (VOIDGLOW[3],))


def _void() -> dict[str, list[Cube]]:
    lg = VOID_LG
    obs = obsidian_tex
    crystal = legend(OBSIDIAN, AMETHYST, gem=(AMETHYST[0], AMETHYST[1], AMETHYST[2], AMETHYST[3], AMETHYST[4]))
    # Closed great helm: one glowing void eye in a slit, cracks leaking magenta, amethyst brow.
    helm_front = ["34333m21",
                  "3222m221",
                  "322n2221",
                  "0kmqqmk0",
                  "211n1110",
                  "32m22221",
                  "3m222221",
                  "2m111100"]
    helm_side = ["cddddddb",
                 "34322221",
                 "32222221",
                 "0kmmmmk0",
                 "21111110",
                 "32222221",
                 "32222m21",
                 "abbbbbba"]
    helm_back = ["34333321",
                 "322dc221",
                 "322dc221",
                 "222dc211",
                 "222dc211",
                 "111za110",
                 "22m22211",
                 "abbbbbba"]
    chest_front = ["cddeeddb",
                   "3m2222m1",
                   "32m22m21",
                   "dc2222cb",
                   "32222221",
                   "32m22m21",
                   "1m1111m0",
                   "dddedddc",
                   "abbccbba",
                   "322m2221",
                   "111m1110",
                   "322n2211"]
    chest_back = ["cddeeddb",
                  "32222221",
                  "32m22221",
                  "322m2221",
                  "111m1110",
                  "3222m221",
                  "22111m10",
                  "dddedddc",
                  "abbccbba",
                  "32222221",
                  "11111110",
                  "32222221"]
    chest_side = ["eddc", "3421", "3221", "3221", "3221", "3221", "2110", "dddc", "abba", "3221", "1110", "3221"]
    sleeve = ["1110", "2210", "3421", "3221", "dedc", "abba", "1110", "3421", "3221", "3221", "ddec", "abba"]
    greave = ["2210", "3421", "3221", "3221", "1110", "dedc", "abba", "3421", "3221", "3221", "2211", "1110"]
    sabaton = ["dedc", "abba", "3421", "3221", "2211", "0000"]

    amethyst = gem(crystal)
    helmet = [
        helm("void_helm", shell(lg, obs, north=helm_front, south=helm_back, side=helm_side, up=helm_up(lg, tex=obs))),
        *pair("head", "void_horn_base", (-7, -7.5, -1.5, 2, 2, 3), plate(lg, obs)),
        *pair("head", "void_horn_mid", (-8, -10.5, -1, 2, 3, 2), plate(lg, obs)),
        *pair("head", "void_horn_tip", (-8, -13.5, -0.5, 1, 3, 1), amethyst),
        Cube("head", "void_crest", (-1, -12, -2, 2, 3, 2), amethyst),
        Cube("head", "void_crest_front", (-0.5, -11, -4.5, 1, 2, 1), amethyst),
        Cube("head", "void_crest_ridge", (-1.5, -9.5, -5, 3, 1, 9), faces(trim(lg), down=clear)),
    ]
    pauldron = faces(plate(lg, obs, trim_bottom=True), up=grid(["233332",
                                                                "344333",
                                                                "33m332",
                                                                "3m2m32",
                                                                "333m32",
                                                                "333322",
                                                                "222221"], lg, obs))
    chest = [
        breastplate("void_breastplate", shell(lg, obs, north=chest_front, south=chest_back, side=chest_side,
                                              clear_up=True)),
        Cube("body", "void_core_setting", (-2, 2, -4, 4, 4, 1), faces(trim(lg), north=grid(["dcdc", "c__b", "d__b", "cbba"], lg))),
        Cube("body", "void_core_crystal", (-1, -1, -0.5, 2, 2, 1), faces(gem(lg), north=grid(["qp", "pn"], lg)),
             offset=(0, 4, -4.2), rot=(0, 0, 0.7853982)),
        Cube("body", "void_spine", (-1, 0, 3, 2, 9, 1), plate(lg, obs)),
        *[Cube("body", f"void_spine_crystal_{i}", (-0.5, y, 4, 1, 2, 1), amethyst) for i, y in enumerate((1, 4, 7))],
        Cube("body", "void_gorget", (-3, -1.5, -3.5, 6, 2, 7), faces(trim(lg, rivets=True), up=ring_only(AMETHYST), down=clear)),
        *sleeves("void_sleeve", shell(lg, obs, north=sleeve, south=sleeve, side=sleeve)),
        *pair("right_arm", "void_pauldron", pauldron_box(), pauldron),
        *pair("right_arm", "void_pauldron_ridge", (-6, -4.5, -2.5, 4, 1, 5), faces(trim(lg), down=clear)),
        *pair("right_arm", "void_pauldron_lame", (-7, -0.6, -3.4, 3, 1, 7), plate(lg, obs)),
        *pair("right_arm", "void_shoulder_crystal", (-5.5, -7.2, -1, 2, 3, 2), amethyst),
        *pair("right_arm", "void_shoulder_crystal_small", (-5.8, -6.2, 1.2, 1, 2, 1), amethyst),
        *pair("right_arm", "void_shoulder_crystal_front", (-6.2, -5.6, -2.4, 1, 2, 1), amethyst),
    ]
    legs = [
        belt("void_belt", shell(lg, obs, north=["dddedddc", "32m22221", "22222m11", "abbbbbba"],
                                south=["dddedddc", "3222m221", "22222211", "abbbbbba"],
                                side=["eddc", "3221", "2211", "abba"], clear_up=True)),
        Cube("body", "void_belt_gem", (-1.5, 8.8, -3.3, 3, 3, 1), faces(trim(lg), north=grid(["dcb", "cqb", "bba"], lg))),
        *greaves("void_greave", shell(lg, obs, north=greave, south=greave, side=greave, clear_up=True)),
        *pair("right_leg", "void_fauld", (-2.2, -0.8, -3.1, 4, 3, 1), plate(lg, obs, trim_bottom=True), 0.1),
        *pair("right_leg", "void_knee", (-2, 4.6, -3.3, 4, 3, 1), faces(trim(lg), north=grid(["dedc", "dpnb", "abba"], lg)), 0.1),
        *pair("right_leg", "void_knee_crystal", (-0.5, 3.4, -4.6, 1, 2, 1), amethyst),
        *pair("right_leg", "void_tasset", (-3.6, -0.5, -2.5, 1, 4, 5), plate(lg, obs, trim_bottom=True)),
    ]
    boots = [
        *sabatons("void_sabaton", shell(lg, obs, north=sabaton, south=sabaton, side=sabaton, clear_up=True,
                                        clear_down=False)),
        *pair("right_leg", "void_toe", (-2, 10, -4.3, 4, 2, 1), faces(plate(lg, obs), north=grid(["3m21", "1000"], lg)), 0.2),
        *pair("right_leg", "void_toe_spike", (-1, 11, -5.5, 2, 1, 1), amethyst, 0.1),
        *pair("right_leg", "void_ankle_crystal", (-4.5, 6, -0.5, 1, 2, 2), amethyst),
        *pair("right_leg", "void_heel_spike", (-0.5, 9.6, 3.2, 1, 2, 1), amethyst),
    ]
    return {"HELMET": helmet, "CHESTPLATE": chest, "LEGGINGS": legs, "BOOTS": boots}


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


def paint_atlas(cubes: list[Cube]) -> Image.Image:
    img = Image.new("RGBA", (TEX_W, TEX_H), (0, 0, 0, 0))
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
                        img.putpixel((x + xx, y + yy), _rgb(col))
    return img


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
            textures[f"true_{set_name}_layer_{layer}.png"] = paint_atlas(cubes)
        names: dict[tuple[str, str], str] = {}
        for slot, cs in per_slot.items():
            for c in cs:
                if (c.bone, c.name) in names:
                    raise ValueError(f"duplicate part {c.bone}/{c.name} in {set_name}")
                names[(c.bone, c.name)] = slot
        slots[set_name] = per_slot
    # The True Void chestplate keeps its own file name in TruePathArmorItem; it is the same atlas.
    textures["true_void_chestplate_layer_1.png"] = textures["true_void_layer_1.png"].copy()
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
        return new WornTruePathArmorModel(LayerDefinition.create(mesh, 128, 64).bakeRoot());
    }

    public static WornTruePathArmorModel createBalancedCrown() {
        MeshDefinition mesh = HumanoidModel.createMesh(new CubeDeformation(0.0F), 0.0F);
        PartDefinition root = mesh.getRoot();
        addBalancedCrown(root);
        return new WornTruePathArmorModel(LayerDefinition.create(mesh, 128, 64).bakeRoot());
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
        return new WornTruePathArmorModel(LayerDefinition.create(mesh, 128, 64).bakeRoot());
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
    args = ap.parse_args(argv)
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
