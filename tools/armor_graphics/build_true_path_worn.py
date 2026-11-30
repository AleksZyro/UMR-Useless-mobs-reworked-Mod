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


# ramps: outline, shadow, base, light, highlight
GOLD = ("#b26411", "#d39632", "#e0b230", "#ffd83d", "#fff05a")  # vanilla golden armour / ingot colours
GOLD_SPARK = "#feffbd"
WHITE = ("#948b7e", "#c4bcae", "#e4dfd5", "#f5f2ec", "#ffffff")
ONYX = ("#0d0a11", "#1a1520", "#28212f", "#3a3044", "#544766")
SKY = ("#1f5f8b", "#3c95c9", "#69c2ec", "#a6e4fb", "#e6fbff")
MOSS = ("#243b0d", "#385716", "#4c7620", "#66952b", "#88b83c")
BARK = ("#281a0e", "#3d2a18", "#563e24", "#6d5232", "#8a6c45")
LEAF = ("#1c470c", "#2a6413", "#3b851c", "#56a82a", "#78ca42")
RED = ("#7c120c", "#a81d15", "#cf3226", "#e85a48", "#ece6dc")  # last = mushroom spot white
SEED = ("#1f6b2c", "#36a04a", "#5ad46e", "#9cf5ad", "#e4ffe9")
OBSIDIAN = ("#06030b", "#110b1c", "#1c132c", "#2b1e42", "#3d2c5c")
AMETHYST = ("#3b1d63", "#5d32a0", "#8957cf", "#b78cf0", "#e7d3ff")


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
    """Vanilla-like chunky plate: light top/left edge, dark bottom/right edge."""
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


# ----------------------------------------------------------------------------------------- geometry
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


# Shared shells (vanilla proportions, pushed one texel out like vanilla armour).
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


# ============================================================================== BALANCE (gold/white)
def _bal() -> dict[str, list[Cube]]:
    G, W, K = GOLD, WHITE, ONYX
    lg = {"O": G[0], "g": G[1], "G": G[2], "L": G[3], "H": G[4], "S": GOLD_SPARK,
          "o": W[0], "w": W[1], "W": W[2], "l": W[3], "h": W[4],
          "K": K[2], "k": K[3], "x": K[0], "y": K[1]}

    def helm_front(f: Face) -> None:
        f.art(["LLLHHLLL",
               "GWWLLWwg",
               "gWwGGwwg",
               "W__GG__w",
               "W__gg__w",
               "w______w",
               "L______g",
               "GL____gO"], lg)

    def helm_side(f: Face) -> None:
        bevel(f, W)
        f.row(0, G[3]); f.set(0, 0, G[4])
        f.row(-1, G[1]); f.set(f.w - 1, f.h - 1, G[0])
        f.rect(2, 3, 5, 4, G[2]); f.rect(2, 3, 5, 3, G[3])  # ear guard plate
        f.set(3, 4, G[1]); f.set(4, 4, G[1])

    def helm_back(f: Face) -> None:
        bevel(f, W)
        f.row(0, G[3]); f.row(-1, G[1])
        f.rect(3, 1, 4, 6, G[2]); f.col(3, None); f.rect(3, 0, 3, 7, G[3]); f.rect(4, 1, 4, 6, G[1])
        f.set(3, 7, G[1]); f.set(4, 7, G[0]); f.set(3, 0, G[4])

    def helm_top(f: Face) -> None:
        f.fill(W[3]); f.ring(W[2]); f.set(0, 0, W[4])
        f.rect(3, 0, 4, 7, G[3]); f.rect(4, 0, 4, 7, G[2])  # order ridge, back to front

    def chest_front(f: Face) -> None:  # 8 x 12
        f.art(["LLLHHLLL",
               "GWlWWlWg",
               "GWLLGGWg",
               "GLWWWWgg",
               "GLWWWWgg",
               "GWWWWWWg",
               "GWWWWWwg",
               "LLLHLLLg",
               "gGGGGGGO",
               "WlWLGWwo",
               "WWwLgWwo",
               "wwwggwoo"], lg)

    def chest_back(f: Face) -> None:
        bevel(f, W)
        f.row(0, G[3]); f.rect(0, 7, 7, 7, G[3]); f.rect(0, 8, 7, 8, G[1])
        f.rect(3, 1, 4, 6, G[2]); f.rect(3, 1, 3, 6, G[3]); f.set(3, 0, G[4])
        f.rect(1, 2, 2, 2, G[2]); f.rect(5, 2, 6, 2, G[2])

    def chest_side(f: Face) -> None:  # 4 x 12
        bevel(f, W)
        f.row(0, G[3]); f.rect(0, 7, 3, 7, G[3]); f.rect(0, 8, 3, 8, G[1])

    def emblem(f: Face) -> None:  # raised balance (yin-yang) disc 6 x 6 (+ sides 1 deep)
        if f.name == "north":  # gold ring; white and onyx halves curl into each other, one dot each
            # taijitu: white head top-left with an onyx dot, onyx head bottom-right with a white dot
            f.art(["LhhhKg",
                   "hhKhKK",
                   "hhhhKK",
                   "hhKKKK",
                   "hhKhKK",
                   "GhKKKO"], lg)
        else:
            bevel(f, G)

    def sleeve(f: Face) -> None:  # 4 x 12 (+ up/down)
        if f.name == "down":
            clear(f)
            return
        bevel(f, W)
        if f.name == "up":
            return
        f.row(0, G[3]); f.row(1, G[1])
        f.rect(0, 5, f.w - 1, 5, G[2]); f.rect(0, 5, 0, 5, G[3])
        f.rect(0, 8, f.w - 1, 11, G[2]); f.row(8, G[3]); f.row(11, G[1]); f.set(f.w - 1, 11, G[0])
        f.set(1, 9, G[4]) if f.w >= 4 else None

    def pauldron_order(f: Face) -> None:  # right shoulder: white with gold trim (order)
        bevel(f, W)
        if f.name in ("up", "down"):
            if f.name == "up":
                f.ring(G[2]); f.set(0, 0, G[4])
            return
        f.row(-1, G[1]); f.set(0, f.h - 1, G[2])
        if f.w >= 5:
            f.set(f.w // 2, 1, G[3])

    def pauldron_chaos(f: Face) -> None:  # left shoulder: gold with onyx studs (chaos)
        bevel(f, G)
        if f.name in ("up", "down"):
            if f.name == "up":
                m, n = f.w // 2, f.h // 2
                f.set(m - 1, n - 1, W[4]); f.set(m, n - 1, K[4]); f.set(m - 1, n, W[2]); f.set(m, n, K[3])
            return
        f.row(-1, G[1]); f.set(f.w - 1, f.h - 1, G[0])
        if f.w >= 4:
            m = f.w // 2
            f.set(m - 1, 1, G[4]); f.set(m, 1, K[3])  # one onyx stud, not a slit

    def spike(r_tip: tuple, r_body: tuple) -> Painter:
        def paint(f: Face) -> None:
            bevel(f, r_body)
            if f.name not in ("up", "down"):
                f.row(0, r_tip[3])
                f.set(0, 0, r_tip[4])
        return paint

    gold_band = faces(mat(G), up=ring_only(G), down=ring_only(G))

    def circlet(f: Face) -> None:  # band around the helmet (11 x 2 sides)
        if f.name in ("up", "down"):
            ring_only(G)(f)
            return
        f.row(0, G[3]); f.row(1, G[1]); f.set(0, 0, G[4])
        mid = f.w // 2
        f.set(mid, 0, W[4]); f.set(mid, 1, W[2])

    def belt_paint(f: Face) -> None:  # 8 x 4 front/back, 4 x 4 sides
        if f.name in ("up", "down"):
            clear(f)
            return
        f.fill(G[2]); f.row(0, G[3]); f.row(-1, G[1])
        f.set(0, 0, G[4])
        if f.name in ("north", "south"):
            f.rect(1, 1, f.w - 2, 2, W[2]); f.rect(1, 1, f.w - 2, 1, W[3])

    def buckle(f: Face) -> None:  # 2 x 2 x 1
        if f.name == "north":
            f.art(["HL", "LG"], lg)
        else:
            bevel(f, G)

    def leg(f: Face) -> None:  # 4 x 12
        if f.name in ("up", "down"):
            clear(f)
            return
        bevel(f, W)
        if f.name in ("west", "east"):
            f.rect(1, 0, 2, 11, G[2]); f.rect(1, 0, 1, 11, G[3])  # gold side stripe
        f.row(0, W[3])

    def knee(f: Face) -> None:  # 4 x 3 x 1
        bevel(f, G)
        if f.name == "north":  # one split gem: white over onyx
            f.set(1, 1, W[4]); f.set(2, 1, W[2])

    def tasset(f: Face) -> None:  # 1 x 4 x 5
        bevel(f, G)
        if f.name in ("west", "east"):
            f.rect(1, 1, f.w - 2, 2, W[2]); f.rect(1, 1, f.w - 2, 1, W[3])

    def boot(f: Face) -> None:  # 4 x 6 x 4
        if f.name == "up":
            clear(f)
            return
        if f.name == "down":
            f.fill(G[0])
            return
        bevel(f, G)
        f.rect(0, 1, f.w - 1, 2, W[2]); f.row(1, W[3])
        f.set(0, 1, W[4])
        f.row(3, G[3])
        f.row(-1, G[0])

    def toe(f: Face) -> None:  # 4 x 2 x 1
        bevel(f, G)
        if f.name == "north":
            f.set(1, 0, GOLD_SPARK)

    def cuff(f: Face) -> None:  # rim 7 x 1 x 7
        if f.name in ("up", "down"):
            ring_only(G)(f)
            return
        f.fill(G[3]); f.set(0, 0, G[4])
        if f.name in ("north", "south"):
            f.set(f.w // 2, 0, W[4])

    helmet = [
        helm("balance_helm", faces(mat(W), north=helm_front, west=helm_side, east=helm_side, south=helm_back,
                                    up=helm_top, down=clear)),
        Cube("head", "balance_circlet", (-5.5, -9.5, -5.5, 11, 2, 11), circlet),
        Cube("head", "balance_crest_front", (-1, -13.5, -5.5, 2, 4, 1), faces(spike(G, G), north=lambda f: (
            f.art(["HL", "LG", "Gg", "gO"], lg)))),
        *pair("head", "balance_crest_corner", (-4.5, -11.5, -5.5, 1, 2, 1), spike(G, G)),
        *pair("head", "balance_crest_side", (-5.5, -12.5, -1, 1, 3, 2), faces(spike(G, G), west=lambda f: (
            f.set(0, 1, W[4]), f.set(1, 1, K[2])))),
        Cube("head", "balance_crest_back", (-1, -12.5, 4.5, 2, 3, 1), spike(G, G)),
    ]
    chest = [
        breastplate("balance_breastplate", faces(mat(W), north=chest_front, south=chest_back, west=chest_side,
                                                 east=chest_side, up=clear, down=clear)),
        Cube("body", "balance_emblem", (-3, 1.5, -4, 6, 6, 1), emblem),
        Cube("body", "balance_gorget", (-3, -1.5, -3.5, 6, 2, 7), faces(mat(G), up=ring_only(G), down=clear)),
        *sleeves("balance_sleeve", sleeve),
        Cube("right_arm", "balance_pauldron_order", pauldron_box(), pauldron_order),
        Cube("right_arm", "balance_pauldron_order_cap", (-6, -4.5, -3, 5, 1, 6), faces(mat(G), down=clear)),
        Cube("right_arm", "balance_pauldron_order_lame", (-7, -0.5, -3.5, 2, 2, 7), pauldron_order),
        Cube("left_arm", "balance_pauldron_chaos", (0.5, -3.5, -3.5, 6, 3, 7), pauldron_chaos),
        Cube("left_arm", "balance_pauldron_chaos_spike", (3, -6.5, -1, 2, 3, 2), spike(W, G)),
        Cube("left_arm", "balance_pauldron_chaos_tip", (3.5, -8.5, -0.5, 1, 2, 1), spike(W, K)),
    ]
    legs = [
        belt("balance_belt", belt_paint),
        Cube("body", "balance_buckle", (-1, 9, -3.2, 2, 2, 1), buckle),
        *greaves("balance_greave", leg),
        *pair("right_leg", "balance_knee", (-2, 1.5, -3.3, 4, 3, 1), knee, 0.1),
        *pair("right_leg", "balance_tasset", (-3.6, -0.5, -2.5, 1, 4, 5), tasset),
    ]
    boots = [
        *sabatons("balance_sabaton", boot),
        *pair("right_leg", "balance_toe", (-2, 10, -4.3, 4, 2, 1), toe, 0.2),
        *pair("right_leg", "balance_boot_cuff", (-3.5, 4.5, -3.5, 7, 1, 7), cuff),
    ]

    # The balanced crown worn without a helmet (true_crown / royal_balance_crown): sits on the bare head.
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
            gem = W if f.name == "east" else K
            f.set(3, 1, gem[4]); f.set(4, 1, gem[3])
        f.set(1, 1, G[4]); f.set(f.w - 2, 1, G[4])

    crown = [
        Cube("head", "crown_band", (-4, -10, -4, 8, 3, 8), crown_band, 0.3),
        Cube("head", "crown_point_front", (-1, -13.2, -4.3, 2, 3, 1), faces(spike(G, G), north=lambda f: (
            f.art(["HL", "LG", "gO"], lg)))),
        Cube("head", "crown_point_front_tip", (-0.5, -14.2, -4.3, 1, 1, 1), faces(mat(G), north=lambda f: f.set(0, 0, GOLD_SPARK))),
        *pair("head", "crown_point_corner", (-4.3, -12.2, -4.3, 1, 2, 1), spike(G, G)),
        *pair("head", "crown_point_side", (-4.3, -12.7, -0.5, 1, 3, 1), spike(G, G)),
        Cube("head", "crown_point_back", (-1, -12.2, 3.3, 2, 2, 1), spike(G, G)),
        *pair("head", "crown_point_back_corner", (-4.3, -11.2, 3.3, 1, 1, 1), mat(G)),
    ]
    return {"HELMET": helmet, "CHESTPLATE": chest, "LEGGINGS": legs, "BOOTS": boots, "CROWN": crown}


# ============================================================================ CELESTIAL (white/gold/sky)
def _cel() -> dict[str, list[Cube]]:
    G, W, S = GOLD, WHITE, SKY
    lg = {"O": G[0], "g": G[1], "G": G[2], "L": G[3], "H": G[4],
          "o": W[0], "w": W[1], "W": W[2], "l": W[3], "h": W[4],
          "s": S[1], "S": S[2], "c": S[3], "C": S[4], "d": S[0]}

    def helm_front(f: Face) -> None:
        f.art(["lllhhlll",
               "WGLcCLGw",
               "WWGsSGWw",
               "W______w",
               "W______w",
               "W______w",
               "lW____wo",
               "wW____wo"], lg)

    def helm_side(f: Face) -> None:
        bevel(f, W)
        f.row(1, G[3]); f.row(2, G[1]); f.set(0, 1, G[4])

    def helm_back(f: Face) -> None:
        bevel(f, W)
        f.row(1, G[3]); f.row(2, G[1])
        f.rect(3, 4, 4, 5, S[2]); f.set(3, 4, S[4]); f.set(4, 5, S[1])

    def helm_top(f: Face) -> None:
        f.fill(W[3]); f.ring(W[2]); f.set(0, 0, W[4])
        f.rect(0, 6, 7, 6, G[3])

    def feather(f: Face) -> None:  # wing feathers: white with gold quill and sky tip
        bevel(f, W)
        if f.name in ("west", "east"):
            f.row(-1, G[2])
            back = 0 if f.name == "west" else f.w - 1
            f.col(back, S[2]); f.set(back, 0, S[4])
        elif f.name in ("north", "south"):
            f.row(-1, G[2])

    def wing_plate(f: Face) -> None:  # feather seen from the front: white, gold quill, sky tip outside
        bevel(f, W)
        if f.name in ("north", "south"):
            outer = 0 if f.name == "north" else f.w - 1
            f.row(-1, G[2])
            f.col(outer, S[2]); f.set(outer, 0, S[4]); f.set(outer, f.h - 1, S[1])
        elif f.name == "west":
            f.fill(S[2]); f.set(0, 0, S[4])

    def crystal(f: Face) -> None:
        bevel(f, S)
        if f.name not in ("up", "down"):
            f.set(0, 0, S[4])

    def chest_front(f: Face) -> None:  # 8 x 12
        f.art(["lhllllll",
               "lWGLLGWw",
               "lWWGGWWw",
               "lWWWWWww",
               "lWWWWWww",
               "lWwWWwWw",
               "lWWWWWww",
               "LLLHLLLg",
               "WWWGGWwo",
               "lWWLgWwo",
               "lWWLgWwo",
               "wwwggwoo"], lg)

    def chest_back(f: Face) -> None:
        bevel(f, W)
        f.rect(0, 7, 7, 7, G[3])

    def chest_side(f: Face) -> None:
        bevel(f, W)
        f.rect(0, 7, 3, 7, G[3])

    def sun_gem(f: Face) -> None:  # 4 x 4 x 1 raised gem in a gold setting
        if f.name == "north":
            f.art(["LHLg",
                   "HCcg",
                   "LcsO",
                   "ggOO"], lg)
        else:
            bevel(f, G)

    def sleeve(f: Face) -> None:
        if f.name == "down":
            clear(f)
            return
        bevel(f, W)
        if f.name == "up":
            return
        f.row(4, G[3]); f.rect(0, 8, f.w - 1, 11, W[1]); f.row(8, G[3]); f.row(9, W[2]); f.row(11, G[1])
        if f.w >= 4:
            f.set(1, 10, S[3]); f.set(2, 10, S[2])

    def pauldron(f: Face) -> None:
        bevel(f, W)
        if f.name in ("up", "down"):
            if f.name == "up":
                f.rect(1, f.h // 2, f.w - 2, f.h // 2, G[3])
            return
        f.row(-1, G[2]); f.set(f.w - 1, f.h - 1, G[0])

    def back_sun(f: Face) -> None:  # 6 x 6 x 1 behind the back plate
        if f.name == "south":
            f.art(["_LHHL_",
                   "LGccGg",
                   "HcCSsg",
                   "HcSssg",
                   "LgssgO",
                   "_gggO_"], lg)
        elif f.name == "north":
            f.fill(G[1])
        else:
            bevel(f, G)

    def belt_paint(f: Face) -> None:
        if f.name in ("up", "down"):
            clear(f)
            return
        bevel(f, W)
        f.row(0, G[3]); f.row(-1, G[1])

    def leg(f: Face) -> None:
        if f.name in ("up", "down"):
            clear(f)
            return
        bevel(f, W)
        f.row(0, G[3])
        if f.name in ("west", "east"):
            f.rect(0, 5, f.w - 1, 5, G[2])

    def knee(f: Face) -> None:  # 4 x 3 x 1: gold star with sky centre
        if f.name == "north":
            f.art(["LHLg", "HcSg", "LggO"], lg)
        else:
            bevel(f, G)

    def tasset(f: Face) -> None:
        bevel(f, W)
        if f.name in ("west", "east"):
            f.row(-1, G[2])

    def boot(f: Face) -> None:
        if f.name == "up":
            clear(f)
            return
        if f.name == "down":
            f.fill(W[0])
            return
        bevel(f, W)
        f.row(0, G[3]); f.row(1, G[1]); f.row(-1, G[1]); f.set(f.w - 1, f.h - 1, G[0])

    helmet = [
        helm("celestial_helm", faces(mat(W), north=helm_front, west=helm_side, east=helm_side, south=helm_back,
                                      up=helm_top, down=clear)),
        # stepped wings rising backwards from the temples
        *pair("head", "celestial_wing_low", (-6, -7, -1, 1, 2, 5), feather),
        *pair("head", "celestial_wing_mid", (-6.5, -9, 0, 1, 3, 5), feather),
        *pair("head", "celestial_wing_high", (-7, -11, 2, 1, 3, 4), feather),
        Cube("head", "celestial_crest_gem", (-1, -12, -3.5, 2, 3, 2), crystal),
        *pair("head", "celestial_crest_shard", (-3, -11, -3, 1, 2, 1), crystal),
        Cube("head", "celestial_crest_base", (-3.5, -9.5, -4, 7, 1, 2), faces(mat(G), down=clear)),
    ]
    chest = [
        breastplate("celestial_breastplate", faces(mat(W), north=chest_front, south=chest_back, west=chest_side,
                                                   east=chest_side, up=clear, down=clear)),
        Cube("body", "celestial_sun_gem", (-2, 2, -4, 4, 4, 1), sun_gem),
        Cube("body", "celestial_back_sun", (-3, 1, 3, 6, 6, 1), back_sun),
        *sleeves("celestial_sleeve", sleeve),
        *pair("right_arm", "celestial_pauldron", pauldron_box(), pauldron),
        *pair("right_arm", "celestial_pauldron_rim", (-7, -1.5, -3, 1, 2, 6), faces(mat(G))),
        # shoulder wing fins (follow the arm)
        *pair("right_arm", "celestial_wing_inner", (-8, -6.5, 1.5, 4, 3, 1), wing_plate),
        *pair("right_arm", "celestial_wing_middle", (-10, -9.5, 1.75, 4, 4, 1), wing_plate),
        *pair("right_arm", "celestial_wing_outer", (-11, -11.5, 2, 3, 3, 1), wing_plate),
    ]
    legs = [
        belt("celestial_belt", belt_paint),
        Cube("body", "celestial_buckle", (-1, 9, -3.2, 2, 2, 1), faces(mat(G), north=lambda f: f.art(["Cc", "sd"], lg))),
        *greaves("celestial_greave", leg),
        *pair("right_leg", "celestial_knee", (-2, 1.5, -3.3, 4, 3, 1), knee, 0.1),
        *pair("right_leg", "celestial_tasset", (-3.6, -0.5, -2.5, 1, 4, 5), tasset),
    ]
    boots = [
        *sabatons("celestial_sabaton", boot),
        *pair("right_leg", "celestial_toe", (-2, 10, -4.3, 4, 2, 1), faces(mat(G), north=lambda f: f.set(1, 0, S[3])), 0.2),
        *pair("right_leg", "celestial_ankle_wing", (-4, 6.5, -0.5, 1, 2, 4), feather),
        *pair("right_leg", "celestial_ankle_wing_tip", (-4.5, 5, 0.5, 1, 2, 4), feather),
    ]
    return {"HELMET": helmet, "CHESTPLATE": chest, "LEGGINGS": legs, "BOOTS": boots}


# ============================================================================== LIVING (moss/bark/leaf)
def _living() -> dict[str, list[Cube]]:
    M, B, L, R, E = MOSS, BARK, LEAF, RED, SEED
    lg = {"m": M[1], "M": M[2], "n": M[3], "N": M[4], "q": M[0],
          "b": B[1], "B": B[2], "c": B[3], "C": B[4], "x": B[0],
          "f": L[1], "F": L[2], "e": L[3], "E": L[4],
          "s": E[1], "S": E[2], "t": E[3], "T": E[4]}

    def bark(f: Face) -> None:
        """Vertical bark grain: 2-texel strips with dark cracks, like an oak log side."""
        f.fill(B[2])
        for x in range(f.w):
            for y in range(f.h):
                k = (x * 7 + (y // 3) * 3) % 5
                if x % 3 == 2:
                    f.set(x, y, B[1] if (y + x) % 4 else B[0])
                elif k == 0:
                    f.set(x, y, B[3])
        if f.h >= 2:
            f.row(0, B[3])

    def moss_top(f: Face, rows: int) -> None:
        """Moss draped over the top ``rows`` rows with an uneven lower edge."""
        for x in range(f.w):
            depth = rows - (1 if (x * 5 + 1) % 3 == 0 else 0) + (1 if (x * 3) % 4 == 1 else 0)
            for y in range(min(depth, f.h)):
                f.set(x, y, M[3] if y == 0 else (M[2] if (x + y) % 3 else M[1]))
        f.set(0, 0, M[4])

    def leafy(f: Face) -> None:
        """Vanilla-leaves look: solid leaf body with a few see-through holes on the outer faces."""
        f.fill(L[2])
        for y in range(f.h):
            for x in range(f.w):
                v = (x * 3 + y * 5) % 7
                if v == 0:
                    f.set(x, y, L[3])
                elif v == 3:
                    f.set(x, y, L[1])
                elif v == 5 and f.name not in ("up", "down"):
                    f.set(x, y, L[4] if y == 0 else L[0])
        if f.name == "up":
            f.set(0, 0, L[4])

    def helm_front(f: Face) -> None:
        bark(f)
        moss_top(f, 2)
        f.rect(1, 3, 6, 7, None)  # open face
        f.set(1, 2, B[3]); f.set(6, 2, B[1])
        f.set(3, 2, E[2]); f.set(4, 2, E[1])  # living seed on the brow
        f.set(0, 7, B[1]); f.set(7, 7, B[0])

    def helm_side(f: Face) -> None:
        bark(f)
        moss_top(f, 3)

    def helm_top(f: Face) -> None:
        f.fill(M[2])
        for x in range(f.w):
            for y in range(f.h):
                if (x * 5 + y * 3) % 7 == 0:
                    f.set(x, y, M[3])
                elif (x + y * 2) % 5 == 0:
                    f.set(x, y, M[1])
        f.set(0, 0, M[4])

    def chest_front(f: Face) -> None:  # 8 x 12: bark breastplate with moss collar and a root belt
        bark(f)
        moss_top(f, 2)
        f.rect(0, 8, 7, 8, B[4]); f.rect(0, 9, 7, 9, B[1])  # root band
        f.set(2, 8, B[3]); f.set(5, 9, B[0])

    def chest_side(f: Face) -> None:
        bark(f)
        moss_top(f, 2)

    def heartwood(f: Face) -> None:  # 2 x 2 x 1 glowing seed in a knot
        if f.name == "north":
            f.art(["TS", "Ss"], lg)
        else:
            bevel(f, B)

    def knot(f: Face) -> None:  # 4 x 4 x 1 bark knot ring around the seed
        if f.name == "north":
            f.art(["CcBb",
                   "c__b",
                   "B__x",
                   "bbxx"], lg)
        else:
            bevel(f, B)

    def sleeve(f: Face) -> None:
        if f.name == "down":
            clear(f)
            return
        if f.name == "up":
            f.fill(M[2]); f.set(0, 0, M[4])
            return
        bark(f)
        f.rect(0, 8, f.w - 1, 8, M[3]); f.rect(0, 9, f.w - 1, 9, M[1])  # moss wrist wrap

    def stump(f: Face) -> None:  # pauldron: mossy bark stump
        if f.name == "up":
            helm_top(f)
            return
        if f.name == "down":
            f.fill(B[1])
            return
        bark(f)
        moss_top(f, 1)

    def mushroom_cap(f: Face) -> None:  # vanilla red mushroom colours
        f.fill(R[2])
        if f.name == "up":
            f.set(0, 0, R[3]); f.set(1, 1, R[4]); f.set(f.w - 1, 0, R[4]); f.set(0, f.h - 1, R[4])
        elif f.name == "down":
            f.fill(R[1])
        else:
            f.set(1, 0, R[4]); f.row(-1, R[1]) if f.h >= 2 else None
            f.set(0, 0, R[3])

    def stem(f: Face) -> None:
        f.fill("#e2d6c4")
        f.set(0, 0, "#f4ecdf")

    def back_branch(f: Face) -> None:
        bark(f)

    def belt_paint(f: Face) -> None:  # root belt
        if f.name in ("up", "down"):
            clear(f)
            return
        f.fill(B[2]); f.row(0, B[4]); f.row(1, B[3]); f.row(-1, B[0])
        for x in range(0, f.w, 3):
            f.set(x, 2, B[1])
        f.set(0, 0, M[3])

    def leg(f: Face) -> None:
        if f.name in ("up", "down"):
            clear(f)
            return
        bark(f)
        f.row(0, M[3]); f.rect(0, 1, f.w - 1, 1, M[2])
        f.set(1, 2, M[1])

    def knee(f: Face) -> None:  # moss pad
        f.fill(M[2]); f.row(0, M[3]); f.set(0, 0, M[4])
        if f.name not in ("up", "down") and f.h >= 3:
            f.row(-1, M[1])
        if f.name == "north":
            f.set(1, 1, E[2])

    def bark_plate(f: Face) -> None:
        bark(f)
        if f.name in ("up", "down"):
            f.fill(B[1] if f.name == "down" else B[3])

    def boot(f: Face) -> None:
        if f.name == "up":
            clear(f)
            return
        if f.name == "down":
            f.fill(B[0])
            return
        bark(f)
        moss_top(f, 2)
        f.row(-1, B[0])

    def root_toe(f: Face) -> None:
        bevel(f, B)
        if f.name == "north":
            f.set(0, 1, B[0]); f.set(2, 0, B[4])

    helmet = [
        helm("living_helm", faces(mat(B), north=helm_front, west=helm_side, east=helm_side, south=helm_side,
                                   up=helm_top, down=clear)),
        Cube("head", "living_leaf_cap", (-4, -11, -3, 8, 2, 7), leafy),
        *pair("head", "living_leaf_tuft", (-5, -10.5, -5, 3, 2, 3), leafy),
        # branch antlers
        *pair("head", "living_antler_base", (-5.5, -11, 0, 1, 3, 1), back_branch),
        *pair("head", "living_antler_out", (-7.5, -12, 0, 3, 1, 1), back_branch),
        *pair("head", "living_antler_up", (-7.5, -15, 0, 1, 3, 1), back_branch),
        *pair("head", "living_antler_fork", (-5.5, -14, 0, 1, 2, 1), back_branch),
        *pair("head", "living_antler_leaf", (-8.5, -17, -0.5, 2, 2, 2), leafy),
    ]
    chest = [
        breastplate("living_breastplate", faces(mat(B), north=chest_front, south=chest_side, west=chest_side,
                                                east=chest_side, up=clear, down=clear)),
        Cube("body", "living_knot", (-2, 2, -4, 4, 4, 1), knot),
        Cube("body", "living_heartwood", (-1, 3, -4.5, 2, 2, 1), heartwood),
        Cube("body", "living_back_log", (-2, 0, 3, 4, 9, 1), bark_plate),
        Cube("body", "living_back_leaves", (-3, -1.5, 3, 6, 2, 2), leafy),
        *sleeves("living_sleeve", sleeve),
        *pair("right_arm", "living_stump", pauldron_box(), stump),
        *pair("right_arm", "living_shoulder_leaves", (-6.5, -5.5, -2.5, 4, 2, 5), leafy),
        Cube("left_arm", "living_mushroom_stem", (3, -6.5, 0, 1, 2, 1), stem),
        Cube("left_arm", "living_mushroom_cap", (2, -7.5, -1, 3, 1, 3), mushroom_cap),
    ]
    legs = [
        belt("living_belt", belt_paint),
        Cube("body", "living_belt_seed", (-1, 9, -3.2, 2, 2, 1), heartwood),
        *greaves("living_greave", leg),
        *pair("right_leg", "living_knee", (-2, 1.5, -3.3, 4, 3, 1), knee, 0.1),
        *pair("right_leg", "living_hip_bark", (-3.6, -0.5, -2.5, 1, 4, 5), bark_plate),
        *pair("right_leg", "living_hip_leaf", (-4.1, -1.5, -1.5, 1, 2, 3), leafy),
    ]
    boots = [
        *sabatons("living_sabaton", boot),
        *pair("right_leg", "living_root_toe", (-2, 10, -4.3, 4, 2, 1), root_toe, 0.2),
        *pair("right_leg", "living_root_heel", (-1.5, 11, 2.8, 3, 1, 1), mat(B), 0.2),
        *pair("right_leg", "living_ankle_leaf", (-4.5, 5.5, -1.5, 2, 2, 3), leafy),
    ]
    return {"HELMET": helmet, "CHESTPLATE": chest, "LEGGINGS": legs, "BOOTS": boots}


# ================================================================================ VOID (obsidian/purple)
def _void() -> dict[str, list[Cube]]:
    O, A = OBSIDIAN, AMETHYST
    lg = {"x": O[0], "o": O[1], "O": O[2], "p": O[3], "P": O[4],
          "a": A[1], "A": A[2], "b": A[3], "B": A[4], "d": A[0], "g": "#c86bff", "G": "#f2d0ff"}

    def obsidian(f: Face) -> None:
        """Obsidian plate: dark body, lighter top/left edge, a few purple flecks like crying obsidian."""
        bevel(f, O)
        if f.name in ("up", "down"):
            return
        for y in range(1, f.h - 1):
            for x in range(1, f.w - 1):
                v = (x * 5 + y * 7) % 11
                if v == 0:
                    f.set(x, y, O[3])
                elif v == 6 and f.w * f.h >= 16:
                    f.set(x, y, A[0])

    def crystal(f: Face) -> None:
        bevel(f, A)
        if f.name not in ("up", "down"):
            f.set(0, 0, A[4])
            if f.h >= 3 and f.w >= 2:
                f.set(1, 1, A[3])

    def helm_front(f: Face) -> None:  # closed great helm, glowing eye slit
        obsidian(f)
        f.art(["PpppppPp",
               "pOOAAOOo",
               "pOOaaOOo",
               "pOOOOOOo",
               "pggxxggo",
               "pOOxxOOo",
               "pOOxxOOo",
               "pOOOOOox"], lg)
        f.set(1, 4, "#f2d0ff"); f.set(6, 4, "#f2d0ff")

    def helm_side(f: Face) -> None:
        obsidian(f)
        f.rect(1, 4, 6, 4, A[0])

    def helm_back(f: Face) -> None:
        obsidian(f)
        f.rect(3, 1, 4, 6, O[3]); f.rect(3, 1, 3, 6, O[4])

    def chest_front(f: Face) -> None:  # 8 x 12: chevron plates with purple seams
        obsidian(f)
        f.art(["PPPppPPP",
               "pOaOOaOo",
               "ppaOOapo",
               "pOpa.pOo",
               "pOOp.OOo",
               "pOa..aOo",
               "pOpaapOo",
               "pOOppOOo",
               "aaaaaaaa",
               "pOOAAOOo",
               "pOOaaOOo",
               "pOOOOOOx"], {**lg, ".": None})
        # keep the core area (where the raised crystal sits) solid
        f.rect(3, 3, 4, 5, O[2])

    def chest_back(f: Face) -> None:
        obsidian(f)
        f.row(8, A[1])

    def chest_side(f: Face) -> None:
        obsidian(f)
        f.row(8, A[1])

    def sleeve(f: Face) -> None:
        if f.name == "down":
            clear(f)
            return
        obsidian(f)
        if f.name == "up":
            return
        f.row(6, A[1]); f.rect(0, 9, f.w - 1, 11, O[3]); f.row(9, O[4]); f.row(11, O[0])

    def pauldron(f: Face) -> None:
        obsidian(f)
        if f.name not in ("up", "down"):
            f.row(-1, A[1])

    def belt_paint(f: Face) -> None:
        if f.name in ("up", "down"):
            clear(f)
            return
        obsidian(f)
        f.row(1, A[1])

    def leg(f: Face) -> None:
        if f.name in ("up", "down"):
            clear(f)
            return
        obsidian(f)
        f.row(0, O[3])
        if f.name in ("west", "east"):
            f.rect(1, 2, 1, 8, A[1])

    def boot(f: Face) -> None:
        if f.name == "up":
            clear(f)
            return
        if f.name == "down":
            f.fill(O[0])
            return
        obsidian(f)
        f.row(1, A[1]); f.row(-1, O[0])

    gem = faces(crystal, north=lambda f: f.art(["Bb", "bA"] if f.w == 2 else ["BbA", "bAa", "Aad"][:f.h], lg))

    helmet = [
        helm("void_helm", faces(obsidian, north=helm_front, west=helm_side, east=helm_side, south=helm_back,
                                 down=clear)),
        *pair("head", "void_horn_base", (-7, -7.5, -1.5, 2, 2, 3), obsidian),
        *pair("head", "void_horn_mid", (-8, -10.5, -1, 2, 3, 2), obsidian),
        *pair("head", "void_horn_tip", (-8, -13.5, -0.5, 1, 3, 1), crystal),
        Cube("head", "void_crest", (-1, -12, -2, 2, 3, 2), crystal),
        Cube("head", "void_crest_ridge", (-1.5, -9.5, -5, 3, 1, 9), faces(obsidian, down=clear)),
    ]
    chest = [
        breastplate("void_breastplate", faces(obsidian, north=chest_front, south=chest_back, west=chest_side,
                                              east=chest_side, up=clear, down=clear)),
        Cube("body", "void_core_crystal", (-1, -1, -0.5, 2, 2, 1), gem, offset=(0, 4, -3.5), rot=(0, 0, 0.7853982)),
        Cube("body", "void_spine", (-1, 0, 3, 2, 9, 1), obsidian),
        *[Cube("body", f"void_spine_crystal_{i}", (-0.5, y, 4, 1, 2, 1), crystal) for i, y in enumerate((1, 4, 7))],
        *sleeves("void_sleeve", sleeve),
        *pair("right_arm", "void_pauldron", pauldron_box(), pauldron),
        *pair("right_arm", "void_pauldron_ridge", (-6, -4.5, -2.5, 4, 1, 5), faces(obsidian, down=clear)),
        *pair("right_arm", "void_shoulder_crystal", (-5.5, -7.2, -1, 2, 3, 2), crystal),
        *pair("right_arm", "void_shoulder_crystal_small", (-5.8, -6.2, 1.2, 1, 2, 1), crystal),
    ]
    legs = [
        belt("void_belt", belt_paint),
        Cube("body", "void_belt_gem", (-1, 9, -3.2, 2, 2, 1), gem),
        *greaves("void_greave", leg),
        *pair("right_leg", "void_knee", (-2, 1.5, -3.3, 4, 3, 1), faces(obsidian, north=lambda f: (f.set(1, 1, A[3]), f.set(2, 1, A[2]))), 0.1),
        *pair("right_leg", "void_knee_crystal", (-0.5, 0.5, -4.6, 1, 2, 1), crystal),
        *pair("right_leg", "void_tasset", (-3.6, -0.5, -2.5, 1, 4, 5), pauldron),
    ]
    boots = [
        *sabatons("void_sabaton", boot),
        *pair("right_leg", "void_toe", (-2, 10, -4.3, 4, 2, 1), obsidian, 0.2),
        *pair("right_leg", "void_toe_spike", (-1, 11, -5.5, 2, 1, 1), crystal, 0.1),
        *pair("right_leg", "void_ankle_crystal", (-4.5, 6, -0.5, 1, 2, 2), crystal),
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
