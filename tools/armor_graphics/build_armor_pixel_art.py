"""Authored vanilla-style armor pixel art (items pass, 30.11.2026).

Writes
  * flat 16x16 inventory icons (vanilla ``item/generated`` look) for every UMR armor piece:
    true_void / true_celestial / true_living / armor_of_balance (helmet, chestplate, leggings,
    boots), living_crystal_helmet, void_crystal_helmet, living_root_boots,
    corrupted_crystal_leggings and schleimreaktor_brustpanzer;
  * vanilla-layout 64x32 worn layers for the pieces that use the vanilla humanoid armor model:
    living_crystal_layer_1 (helmet), void_crystal_layer_1 (helmet), living_root_layer_1 (boots),
    schleimreaktor_layer_1 (chestplate) and corrupted_crystal_layer_2 (leggings).

The true_* worn layers (custom WornTruePathArmorModel cubes) are NOT written here.

Every pixel is authored from small character grids and per-set palettes: opaque or fully
transparent pixels only, 2-5 tones per material, light from the top left.

Usage:  python tools/armor_graphics/build_armor_pixel_art.py [--write] [--preview PNG]
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
MAIN = "src/main/resources/assets/usless_mobs/textures"
ENDERMITE = "src/main/mobs/endermite/resources/assets/usless_mobs/textures"

Colour = tuple[int, int, int]


def hexc(value: str) -> Colour:
    value = value.lstrip("#")
    return tuple(int(value[i:i + 2], 16) for i in (0, 2, 4))  # type: ignore[return-value]


def ramp(o: str, t1: str, t2: str, t3: str, t4: str, t5: str, inner: str) -> dict[str, Colour]:
    """Material ramp: outline, five fill tones (1 dark .. 5 highlight) and the helmet interior."""
    return {"O": hexc(o), "1": hexc(t1), "2": hexc(t2), "3": hexc(t3), "4": hexc(t4),
            "5": hexc(t5), "I": hexc(inner)}


# ---------------------------------------------------------------------------------------------
# Palettes (one per set, matching the worn look)
# ---------------------------------------------------------------------------------------------
IVORY = ramp("3e3530", "8a7f6e", "b4a991", "d6cdb4", "ece6d4", "fffcf0", "2a2420")
GOLD = {"T": hexc("fcdc5a"), "t": hexc("e0a428"), "u": hexc("9a6418")}
CYAN = {"G": hexc("8af4f4"), "g": hexc("2aaabe")}
MOSS = ramp("1e2a12", "2e4a1c", "426824", "5c8c2c", "80b03c", "aad25a", "161c0e")
BARK = ramp("2a1a10", "42291a", "5a3c22", "76502e", "92663c", "b08050", "1c120c")
BARK_ACC = {"B": hexc("8a5e36"), "b": hexc("5a3c22"), "Y": hexc("d8f07a"), "L": hexc("80b03c"),
            "M": hexc("aad25a"), "m": hexc("5c8c2c")}
VOID = ramp("0c0814", "181224", "221a32", "302444", "44345c", "5c4878", "08060e")
VOID_ACC = {"V": hexc("e0a0ff"), "v": hexc("a85ae6"), "w": hexc("6a30a8")}
BLACK = ramp("0e0a12", "1a1620", "26202e", "342e3c", "484050", "605868", "0a080c")
CHITIN = ramp("16101c", "2c2436", "40384c", "585064", "766c82", "968ca0", "0e0a12")
MAGENTA = {"M": hexc("ff8ae0"), "m": hexc("e02ca8"), "n": hexc("8a1468")}
IRON = ramp("101616", "263030", "3a4646", "52605c", "70807a", "92a29a", "0a0e0e")
SLIME = {"S": hexc("9ee86a"), "s": hexc("5cb444"), "z": hexc("2e7a30"), "R": hexc("e4ffb4"),
         "r": hexc("7af08c")}
EMERALD = {"C": hexc("c8ffd8"), "c": hexc("5ade8c"), "k": hexc("22a060"), "K": hexc("12603c")}
AMETHYST = {"C": hexc("f4d0ff"), "c": hexc("c07cf8"), "k": hexc("8a44d0"), "K": hexc("4e2286")}


# ---------------------------------------------------------------------------------------------
# 16x16 icon shapes ('.' transparent, O outline, 1..5 fill tones, I helmet interior)
# ---------------------------------------------------------------------------------------------
HELMET = [
    "................",
    "................",
    "................",
    "................",
    ".....OOOOOO.....",
    "....O554443O....",
    "...O55444332O...",
    "...O54433322O...",
    "...O44333221O...",
    "...O43OOOO21O...",
    "...O42IIII21O...",
    "...O32IIII11O...",
    "...O21IIII11O...",
    "....OO....OO....",
    "................",
    "................",
]
CHESTPLATE = [
    "................",
    "................",
    ".OOOO......OOOO.",
    ".O544O....O432O.",
    ".O5443OOOO4332O.",
    ".O544334433332O.",
    ".O443343333221O.",
    ".OO4333433322OO.",
    "...O43343322O...",
    "...O43333322O...",
    "...O43333221O...",
    "...O33333221O...",
    "...O32222211O...",
    "....O221111O....",
    ".....OOOOOO.....",
    "................",
]
LEGGINGS = [
    "................",
    "................",
    "..OOOOOOOOOOOO..",
    "..O5444444332O..",
    "..O4333333221O..",
    "..O4332OO3221O..",
    "..O432O..O321O..",
    "..O432O..O321O..",
    "..O432O..O321O..",
    "..O332O..O221O..",
    "..O322O..O211O..",
    "..O322O..O211O..",
    "..O222O..O111O..",
    "..OOOOO..OOOOO..",
    "................",
    "................",
]
BOOTS = [
    "................",
    "................",
    "................",
    "................",
    "...OOOO..OOOO...",
    "...O54O..O43O...",
    "...O43O..O32O...",
    "...O43O..O32O...",
    "..OO43O..O32OO..",
    ".O4433O..O3322O.",
    ".O4332O..O3221O.",
    ".O1111O..O1111O.",
    ".OOOOOO..OOOOOO.",
    "................",
    "................",
    "................",
]
SHAPES = {"helmet": HELMET, "chestplate": CHESTPLATE, "leggings": LEGGINGS, "boots": BOOTS}

# Overlays: '.' keeps the base pixel, '_' clears it, any other letter paints that palette key.
CELESTIAL_OVERLAYS = {
    "helmet": [
        "................",
        "................",
        "..T..........T..",
        "..tT........Tt..",
        "...t........t...",
        ".......Tt.......",
        ".......Tt.......",
        ".......Tt.......",
        "....TTtGgtuu....",
        "................",
        "................",
        "................",
        "................",
        "................",
        "................",
        "................",
    ],
    "chestplate": [
        "................",
        "................",
        "................",
        "..TTt......ttu..",
        "................",
        "......Tttu......",
        ".......Tt.......",
        ".......Gg.......",
        ".......gg.......",
        ".......Tt.......",
        ".......Tu.......",
        "................",
        "....TTtttuuu....",
        "................",
        "................",
        "................",
    ],
    "leggings": [
        "................",
        "................",
        "................",
        "...TTTtGgtuu....",
        "................",
        "................",
        "................",
        "................",
        "...Tt.....tu....",
        "................",
        "................",
        "................",
        "................",
        "................",
        "................",
        "................",
    ],
    "boots": [
        "................",
        "................",
        "................",
        "................",
        "................",
        "....Tt....tu....",
        "................",
        "....G......g....",
        "................",
        "................",
        "..Tt.......tu...",
        "................",
        "................",
        "................",
        "................",
        "................",
    ],
}
LIVING_OVERLAYS = {
    "helmet": [
        "................",
        ".........YL.....",
        "........LMb.....",
        ".........b......",
        "................",
        "................",
        "......B..b......",
        "......B..b......",
        "....BBbbBbbb....",
        "................",
        "................",
        "................",
        "................",
        "................",
        "................",
        "................",
    ],
    "chestplate": [
        "................",
        "................",
        "................",
        "................",
        "................",
        ".....B....b.....",
        ".....B....b.....",
        ".....B.YL.b.....",
        ".....B.Lm.b.....",
        ".....B....b.....",
        ".....B....b.....",
        ".....B....b.....",
        "....BBbbbbbb....",
        "................",
        "................",
        "................",
    ],
    "leggings": [
        "................",
        "................",
        "................",
        "...BBBBYbbbb....",
        "................",
        "................",
        "....B.....b.....",
        "....B.....b.....",
        "....B.....b.....",
        "....B.....b.....",
        "....B.....b.....",
        "................",
        "................",
        "................",
        "................",
        "................",
    ],
    "boots": [
        "................",
        "................",
        "................",
        "................",
        "................",
        "................",
        "................",
        "................",
        "....B......b....",
        "..BBBB....bbbb..",
        "..BBbb....bbbb..",
        "................",
        "................",
        "................",
        "................",
        "................",
    ],
}
VOID_OVERLAYS = {
    "helmet": [
        "................",
        "...v........v...",
        "...wv......vw...",
        "....w......w....",
        "................",
        "................",
        ".......Vv.......",
        ".......vw.......",
        "....w......w....",
        "................",
        "................",
        "................",
        "................",
        "................",
        "................",
        "................",
    ],
    "chestplate": [
        "................",
        "................",
        "................",
        "...v........w...",
        "................",
        "................",
        ".......Vv.......",
        "......VVvw......",
        "......Vvvw......",
        ".......vw.......",
        "................",
        "................",
        "....w......w....",
        "................",
        "................",
        "................",
    ],
    "leggings": [
        "................",
        "................",
        "................",
        "...wwwwVvwww....",
        "................",
        "................",
        "................",
        "....v.....w.....",
        "....w.....w.....",
        "................",
        "................",
        "................",
        "................",
        "................",
        "................",
        "................",
    ],
    "boots": [
        "................",
        "................",
        "................",
        "................",
        "................",
        "....V......w....",
        "................",
        "................",
        "................",
        "................",
        "..v.........w...",
        "................",
        "................",
        "................",
        "................",
        "................",
    ],
}
# Balance: white (left) and black (right) halves joined by a gold seam, a cyan core.
BALANCE_OVERLAYS = {
    "helmet": [
        "................",
        "................",
        "................",
        "................",
        "................",
        ".......Tu.......",
        ".......Tu.......",
        ".......Gg.......",
        "....TTtTuuuu....",
        "................",
        "................",
        "................",
        "................",
        "................",
        "................",
        "................",
    ],
    "chestplate": [
        "................",
        "................",
        "................",
        "................",
        "................",
        ".......Tu.......",
        ".......Tu.......",
        "......TGgu......",
        ".......Tu.......",
        ".......Tu.......",
        ".......Tu.......",
        ".......Tu.......",
        "....TTtTuuuu....",
        "................",
        "................",
        "................",
    ],
    "leggings": [
        "................",
        "................",
        "................",
        "...TTTtGguuu....",
        "................",
        "................",
        "................",
        "................",
        "....T......u....",
        "................",
        "................",
        "................",
        "................",
        "................",
        "................",
        "................",
    ],
    "boots": [
        "................",
        "................",
        "................",
        "................",
        "................",
        "....Tt....tu....",
        "................",
        "................",
        "................",
        "................",
        "................",
        "................",
        "................",
        "................",
        "................",
        "................",
    ],
}

CRYSTAL_HELMET_OVERLAY = [
    "................",
    ".......C........",
    ".....C.Cc..C....",
    ".....ckCck.ck...",
    "....KkkCckKkK...",
    "................",
    "................",
    "................",
    "....mm.....m....",
    "................",
    "................",
    "................",
    "................",
    "................",
    "................",
    "................",
]
ROOT_BOOTS_OVERLAY = [
    "................",
    "................",
    "................",
    "...M.M....M.....",
    "...MMMm..mMmm...",
    "...mML_..mm_m...",
    "................",
    "....b......b....",
    "................",
    "................",
    "................",
    ".b..........b...",
    "b..............b",
    "................",
    "................",
    "................",
]
CORRUPTED_LEGGINGS_OVERLAY = [
    "................",
    "................",
    "................",
    "...nnnnMmnnn....",
    "................",
    ".M..............",
    ".mM.......m.....",
    "..m.m.....mm.M..",
    "....n.....n.Mm..",
    "................",
    "...........m....",
    "....M...........",
    "................",
    "................",
    "................",
    "................",
]
REACTOR_OVERLAY = [
    "................",
    "................",
    "................",
    "..SSs......ssz..",
    "..Ss........sz..",
    "................",
    "......zssz......",
    ".....zsRrsz.....",
    ".....zrRRrz.....",
    ".....zsrrsz.....",
    "......zssz......",
    "................",
    "....z......z....",
    "................",
    "................",
    "................",
]


def paint(shape: list[str], palette: dict[str, Colour], overlay: list[str] | None = None,
          palette_for_x=None) -> Image.Image:
    img = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    for y in range(16):
        for x in range(16):
            key = shape[y][x]
            if overlay is not None and overlay[y][x] != ".":
                key = overlay[y][x]
            if key in (".", "_"):
                continue
            pal = palette_for_x(x) if palette_for_x and key in "O12345I" else palette
            img.putpixel((x, y), pal[key] + (255,))
    return img


def build_icons() -> dict[str, Image.Image]:
    icons: dict[str, Image.Image] = {}
    sets = {
        "true_celestial": ({**IVORY, **GOLD, **CYAN}, CELESTIAL_OVERLAYS, None),
        "true_living": ({**MOSS, **BARK_ACC}, LIVING_OVERLAYS, None),
        "true_void": ({**VOID, **VOID_ACC}, VOID_OVERLAYS, None),
        "armor_of_balance": ({**IVORY, **GOLD, **CYAN}, BALANCE_OVERLAYS,
                             lambda x: IVORY if x < 8 else BLACK),
    }
    for name, (pal, overlays, split) in sets.items():
        for piece, shape in SHAPES.items():
            icons[f"{MAIN}/item/{name}_{piece}.png"] = paint(shape, pal, overlays[piece], split)
    icons[f"{MAIN}/item/living/living_crystal_helmet.png"] = paint(
        HELMET, {**BARK, **EMERALD, **BARK_ACC}, CRYSTAL_HELMET_OVERLAY)
    icons[f"{MAIN}/item/void_crystal_helmet.png"] = paint(
        HELMET, {**VOID, **AMETHYST, "m": VOID_ACC["w"]}, CRYSTAL_HELMET_OVERLAY)
    icons[f"{MAIN}/item/living/living_root_boots.png"] = paint(
        BOOTS, {**BARK, **BARK_ACC}, ROOT_BOOTS_OVERLAY)
    icons[f"{ENDERMITE}/item/corrupted_crystal_leggings.png"] = paint(
        LEGGINGS, {**CHITIN, **MAGENTA}, CORRUPTED_LEGGINGS_OVERLAY)
    icons[f"{MAIN}/item/schleimreaktor_brustpanzer.png"] = paint(
        CHESTPLATE, {**IRON, **SLIME}, REACTOR_OVERLAY)
    return icons


# ---------------------------------------------------------------------------------------------
# 64x32 worn layers (vanilla HumanoidArmorModel UVs)
# ---------------------------------------------------------------------------------------------
class Atlas:
    def __init__(self) -> None:
        self.img = Image.new("RGBA", (64, 32), (0, 0, 0, 0))

    def put(self, x: int, y: int, colour: Colour) -> None:
        self.img.putpixel((x, y), colour + (255,))

    def plate(self, x0: int, y0: int, w: int, h: int, pal: dict[str, Colour], rows=None,
              light_left: bool = True) -> None:
        """Vanilla-like plate: mid fill, light top/left edge, dark bottom/right edge.
        rows: optional range of local rows to paint (coverage mask)."""
        for v in range(h):
            if rows is not None and v not in rows:
                continue
            for u in range(w):
                key = "3"
                top = v == (min(rows) if rows is not None else 0)
                bottom = v == (max(rows) if rows is not None else h - 1)
                left = u == 0 if light_left else u == w - 1
                right = u == w - 1 if light_left else u == 0
                if top or left:
                    key = "4"
                if bottom or right:
                    key = "2"
                if top and left:
                    key = "5"
                self.put(x0 + u, y0 + v, pal[key])

    def dots(self, x0: int, y0: int, points: str, pal: dict[str, Colour]) -> None:
        """Paint a small grid (list-joined by '/') at (x0, y0); '.' skips, '_' clears."""
        for v, row in enumerate(points.split("/")):
            for u, key in enumerate(row):
                if key == ".":
                    continue
                if key == "_":
                    self.img.putpixel((x0 + u, y0 + v), (0, 0, 0, 0))
                else:
                    self.put(x0 + u, y0 + v, pal[key])


def box_faces(u: int, v: int, w: int, h: int, d: int) -> dict[str, tuple[int, int, int, int]]:
    """ModelPart.Cube UV islands: name -> (x, y, width, height)."""
    return {
        "top": (u + d, v, w, d),
        "bottom": (u + d + w, v, w, d),
        "right": (u, v + d, d, h),
        "front": (u + d, v + d, w, h),
        "left": (u + d + w, v + d, d, h),
        "back": (u + d + w + d, v + d, w, h),
    }


HEAD = box_faces(0, 0, 8, 8, 8)
BODY = box_faces(16, 16, 8, 12, 4)
ARM = box_faces(40, 16, 4, 12, 4)
LEG = box_faces(0, 16, 4, 12, 4)


def helmet_layer(base: dict[str, Colour], crystal: dict[str, Colour], trim: Colour) -> Image.Image:
    """Vanilla helmet coverage with a crystal cluster on the brow and crystal spurs on top."""
    a = Atlas()
    pal = {**base, **crystal, "m": trim}
    x, y, w, h = HEAD["top"]
    a.plate(x, y, w, h, pal)
    a.dots(x, y, "......../...C..../..CckK../...kK.c./.C....kK/.ck...../..K..C../........", pal)
    x, y, w, h = HEAD["front"]
    a.plate(x, y, w, h, pal, rows=range(0, 3))
    a.dots(x, y, "...CC.../mm.ck.mm/...kK...", pal)
    for v in range(3, 6):  # cheek guards
        a.put(x, y + v, pal["4" if v < 5 else "2"])
        a.put(x + 7, y + v, pal["2"])
    for side in ("right", "left"):
        x, y, w, h = HEAD[side]
        a.plate(x, y, w, h, pal, rows=range(0, 6), light_left=side == "right")
        a.dots(x, y, "......../m.mm..m.", pal)
        a.dots(x, y, "......../......../.....c../.....kK.", pal) if side == "right" else \
            a.dots(x, y, "......../......../..c...../.Kk.....", pal)
    x, y, w, h = HEAD["back"]
    a.plate(x, y, w, h, pal, rows=range(0, 7))
    a.dots(x, y, "......../m.mm.m.m/......../...c..../..kK..../........", pal)
    return a.img


def build_layers() -> dict[str, Image.Image]:
    layers: dict[str, Image.Image] = {}
    moss = BARK_ACC["m"]
    layers[f"{MAIN}/models/armor/living_crystal_layer_1.png"] = helmet_layer(BARK, EMERALD, moss)
    layers[f"{MAIN}/models/armor/void_crystal_layer_1.png"] = helmet_layer(VOID, AMETHYST, VOID_ACC["w"])

    # Living root boots: bark boots, mossy cuff, root strands down the shin.
    a = Atlas()
    pal = {**BARK, **BARK_ACC}
    for side in ("right", "front", "left", "back"):
        x, y, w, h = LEG[side]
        a.plate(x, y, w, h, pal, rows=range(6, 12))
        a.dots(x, y + 6, "MmMm/" if side in ("front", "right") else "mMmM/", pal)
    x, y, w, h = LEG["bottom"]
    for v in range(h):
        for u in range(w):
            a.put(x + u, y + v, pal["1" if (u + v) % 3 else "2"])
    fx, fy, _, _ = LEG["front"]
    a.dots(fx, fy + 7, "b..b/.b.b/.bb./..b.", pal)
    rx, ry, _, _ = LEG["right"]
    a.dots(rx, ry + 7, ".b../.b.b/b..b/b...", pal)
    lx, ly, _, _ = LEG["left"]
    a.dots(lx, ly + 7, "..b./b.b./b..b/...b", pal)
    bx, by, _, _ = LEG["back"]
    a.dots(bx, by + 7, ".b../..b./.b.b/b...", pal)
    layers[f"{MAIN}/models/armor/living_root_layer_1.png"] = a.img

    # Schleimreaktor: dark iron frame, slime-green plates, glowing reactor core on the chest.
    a = Atlas()
    pal = {**IRON, **SLIME}
    for side in ("front", "back", "right", "left"):
        x, y, w, h = BODY[side]
        a.plate(x, y, w, h, pal, rows=range(0, 11))
    x, y, _, _ = BODY["front"]
    a.dots(x, y, ("........" "/.ssssss." "/.sS..zs." "/..zssz.." "/.zsRrsz." "/.zrRRrz."
                  "/.zsrrsz." "/..zssz.." "/.sS..zs." "/.ssssss." "/........"), pal)
    x, y, _, _ = BODY["back"]
    a.dots(x, y, ("......../.zssssz./.sSSsss./.sSsssz./.ssssz./..zzzz../.zssssz./.sSsssz."
                  "/.ssssz./.zzzzzz./........"), pal)
    for side in ("right", "left"):
        x, y, _, _ = BODY[side]
        a.dots(x, y, "..../.ss./.Ss./.sz./..../.ss./.sz./..../.ss./.sz./....", pal)
    for side in ("top", "right", "front", "left", "back"):
        x, y, w, h = ARM[side]
        if side == "top":
            a.plate(x, y, w, h, pal)
            a.dots(x, y, "..../.Ss./.sz./....", pal)
        else:
            a.plate(x, y, w, h, pal, rows=range(0, 5))
            a.dots(x, y, "..../SSss/sssz", pal)
    layers[f"{MAIN}/models/armor/schleimreaktor_layer_1.png"] = a.img

    # Corrupted crystal leggings: segmented chitin (silverfish bands), magenta crystal shards.
    a = Atlas()
    pal = {**CHITIN, **MAGENTA}
    for side in ("front", "back", "right", "left"):
        x, y, w, h = BODY[side]
        a.plate(x, y, w, h, pal, rows=range(7, 12))
    x, y, _, _ = BODY["front"]
    a.dots(x, y + 7, "nnnmMnnn/......../...Mm.../...nn...", pal)
    x, y, _, _ = BODY["back"]
    a.dots(x, y + 7, "nnnnnnnn/......../........", pal)
    x, y, w, h = LEG["top"]
    a.plate(x, y, w, h, pal)
    for side in ("right", "front", "left", "back"):
        x, y, w, h = LEG[side]
        a.plate(x, y, w, h, pal, rows=range(0, 9))
        for v in (2, 5, 8):  # chitin segment seams
            for u in range(w):
                a.put(x + u, y + v, pal["1"])
    x, y, _, _ = LEG["front"]
    a.dots(x, y, "..../.M../.m../..../..Mm/..n./..../.M../.n..", pal)
    x, y, _, _ = LEG["right"]
    a.dots(x, y, "..../..../..../.M../Mm../n.../..../..../....", pal)
    x, y, _, _ = LEG["left"]
    a.dots(x, y, "..../..../..../..M./..mM/...n/..../..../....", pal)
    x, y, _, _ = LEG["back"]
    a.dots(x, y, "..../..../..../..../.m../..../..../..m./....", pal)
    layers[f"{ENDERMITE}/models/armor/corrupted_crystal_layer_2.png"] = a.img
    return layers


def build_all() -> dict[str, Image.Image]:
    return {**build_icons(), **build_layers()}


def preview(images: dict[str, Image.Image], scale: int = 8) -> Image.Image:
    icons = [p for p in images if "/item/" in p]
    layers = [p for p in images if "/models/armor/" in p]
    cols = 4
    cell = 16 * scale + 8
    rows = (len(icons) + cols - 1) // cols
    sheet_w = max(cols * cell, 64 * scale // 2 * 2 + 8)
    out = Image.new("RGBA", (sheet_w, rows * cell + len(layers) * (32 * scale // 2 + 8)),
                    (139, 139, 139, 255))
    for i, path in enumerate(icons):
        im = images[path].resize((16 * scale, 16 * scale), Image.Resampling.NEAREST)
        out.alpha_composite(im, ((i % cols) * cell + 4, (i // cols) * cell + 4))
    y = rows * cell
    for path in layers:
        im = images[path].resize((64 * scale // 2, 32 * scale // 2), Image.Resampling.NEAREST)
        out.alpha_composite(im, (4, y + 4))
        y += 32 * scale // 2 + 8
    return out


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--write", action="store_true", help="write the textures into the repo")
    parser.add_argument("--preview", type=Path, help="write a nearest-neighbour preview sheet")
    args = parser.parse_args(argv)
    images = build_all()
    if args.preview:
        preview(images).save(args.preview)
    if args.write:
        for rel, im in images.items():
            target = ROOT / rel
            target.parent.mkdir(parents=True, exist_ok=True)
            im.save(target)
            print("wrote", rel)
    return 0


if __name__ == "__main__":
    sys.exit(main())
