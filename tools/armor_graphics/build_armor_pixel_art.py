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

sys.path.insert(0, str(Path(__file__).resolve().parent))
import armor_icon_art  # noqa: E402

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
# 16x16 inventory icons: hand-authored grids in armor_icon_art.py (gear quality pass)
# ---------------------------------------------------------------------------------------------
ICON_PATHS = {
    "living_crystal_helmet": f"{MAIN}/item/living/living_crystal_helmet.png",
    "living_root_boots": f"{MAIN}/item/living/living_root_boots.png",
    "corrupted_crystal_leggings": f"{ENDERMITE}/item/corrupted_crystal_leggings.png",
}


def build_icons() -> dict[str, Image.Image]:
    return {ICON_PATHS.get(name, f"{MAIN}/item/{name}.png"): image
            for name, image in armor_icon_art.icons().items()}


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


# Semantic letters, same as the custom worn sets (build_true_path_worn.py):
#   0-4 plate deep..specular, a-e trim deep..highlight, k m n p q gem/glow dark..bright, r s t straps/roots/pipes.
def ramp5(*tones: str) -> tuple[Colour, ...]:
    return tuple(hexc(t) for t in tones)


def sem(plate, trim, gem=(), strap=()) -> dict[str, Colour]:
    lg = {str(i): c for i, c in enumerate(plate)}
    lg.update(zip("abcde", trim))
    lg.update(zip("kmnpq", gem))
    lg.update(zip("rst", strap))
    return lg


BARK5 = ramp5("24151a", "432a22", "664429", "8a6636", "ad8a4c")
MOSS5 = ramp5("1a3416", "2c5a1c", "46852a", "6eb03a", "a6d85a")
LIFE5 = ramp5("0c4f3c", "169a63", "4fdc95", "c8ffe6", "c8ffe6")
OBSIDIAN5 = ramp5("040309", "0e0a1c", "1a1230", "2c1f4a", "4a3878")
AMETHYST5 = ramp5("2e1656", "53309a", "8456cc", "b58cf0", "ead8ff")
IRON5 = ramp5("141a1e", "34404a", "56646c", "7c8a8e", "a8b4b4")
BRASS5 = ramp5("4a2c0a", "80521a", "b07e2c", "d8a84a", "f4d88a")
SLIME5 = ramp5("1e5a22", "3c9a34", "6cd24a", "a8f070", "e4ffb4")
CHITIN5 = ramp5("120c18", "2a2234", "40384c", "5a5066", "7c7088")
CORRUPT5 = ramp5("4a0c40", "8a1468", "d4269e", "ff7ad8", "ffd0f2")


def grain(x: int, y: int, ch: str, lg: dict[str, Colour]) -> Colour | None:
    """Bark grain on plate pixels: wavy vertical grooves with a lit ridge, like the worn living set."""
    groove = (x + y // 3) % 3 == 0
    if ch == "2":
        return lg["1"] if groove else (lg["3"] if (x + y // 3) % 3 == 1 and y % 4 == 1 else None)
    if ch == "3" and groove:
        return lg["2"]
    return None


def chips(x: int, y: int, ch: str, lg: dict[str, Colour]) -> Colour | None:
    if ch == "2":
        v = (x * 7 + y * 5) % 19
        return lg["4"] if v == 0 else (lg["3"] if v == 1 else None)
    return None


def face(a: "Atlas", rect, rows: list[str], lg: dict[str, Colour], tex=None, y0: int = 0) -> None:
    x, y, w, h = rect
    assert all(len(r) == w for r in rows) and y0 + len(rows) <= h, (rect, rows)
    for v, line in enumerate(rows):
        for u, ch in enumerate(line):
            if ch == ".":
                continue
            if ch == "_":
                a.img.putpixel((x + u, y + y0 + v), (0, 0, 0, 0))
                continue
            c = lg[ch]
            if tex is not None and ch in "0123":
                c = tex(x + u, y0 + v, ch, lg) or c
            a.put(x + u, y + y0 + v, c)


def crystal_helmet(lg: dict[str, Colour], tex) -> Image.Image:
    """Hood helmet: trim rim, crystal cluster growing from the crown and brow, open face, grain/chips."""
    a = Atlas()
    face(a, HEAD["top"], ["edddddcb",
                          "dcdqpdcb",
                          "ddqpnmcb",
                          "dcpnmkdb",
                          "ddnmkdcb",
                          "dcdkdcdb",
                          "cdcdcdbb",
                          "cbbbbbba"], lg, tex)
    face(a, HEAD["front"], ["edcqpddb",
                            "c3bnmbca",
                            "3221k221",
                            "3______1",
                            "3______1",
                            "2______1",
                            "3______0",
                            "c______a"], lg, tex)
    side = ["edddcddb",
            "cbcbccba",
            "32222221",
            "322pn221",
            "322nk221",
            "32222211",
            "22222211",
            "11111110"]
    face(a, HEAD["right"], side, lg, tex)
    face(a, HEAD["left"], [r[::-1] for r in side], lg, tex)
    face(a, HEAD["back"], ["edddcddb",
                           "cbcbccba",
                           "32222221",
                           "32222221",
                           "32222221",
                           "22222211",
                           "21111110",
                           "11111100"], lg, tex)
    return a.img


def build_layers() -> dict[str, Image.Image]:
    layers: dict[str, Image.Image] = {}
    living = sem(BARK5, MOSS5, LIFE5)
    void = sem(OBSIDIAN5, AMETHYST5, AMETHYST5)
    layers[f"{MAIN}/models/armor/living_crystal_layer_1.png"] = crystal_helmet(living, grain)
    layers[f"{MAIN}/models/armor/void_crystal_layer_1.png"] = crystal_helmet(void, chips)

    # Living root boots: bark boots, moss cuff, light roots winding down to splayed root toes.
    a = Atlas()
    roots = sem(BARK5, MOSS5, strap=(BARK5[1], BARK5[3], BARK5[4]))
    boot = {"front": ["edcb", "cbca", "3t21", "32t1", "3t21", "0ts0"],
            "right": ["edcb", "cbca", "32t1", "3t21", "t221", "s000"],
            "back": ["edcb", "cbca", "3221", "3t21", "32t1", "000s"]}
    boot["left"] = [r[::-1] for r in boot["right"]]
    for side, rows in boot.items():
        face(a, LEG[side], rows, roots, y0=6)
    face(a, LEG["bottom"], ["0100", "1010", "0101", "0010"], roots)
    layers[f"{MAIN}/models/armor/living_root_layer_1.png"] = a.img

    # Schleimreaktor: riveted iron cuirass, brass collar and pipes, glowing slime core behind glass.
    a = Atlas()
    reactor = sem(IRON5, BRASS5, SLIME5, strap=(BRASS5[1], BRASS5[2], BRASS5[3]))
    face(a, BODY["front"], ["cddeeddb",
                            "3e3333e1",
                            "32bccb21",
                            "3bkmnkb1",
                            "3cmpqmc1",
                            "3cmnpmc1",
                            "3bkmmkb1",
                            "32bccb21",
                            "1s1111s0",
                            "dddedddc",
                            "32s22s21",
                            "abbbbbba"], reactor)
    face(a, BODY["back"], ["cddeeddb",
                           "34333321",
                           "3bccccb1",
                           "3cmnnmc1",
                           "3cmppmc1",
                           "3cmnnmc1",
                           "3cmmmmc1",
                           "3bkkkkb1",
                           "32bccb21",
                           "11111110",
                           "dddedddc",
                           "abbbbbba"], reactor)
    for side in ("right", "left"):
        face(a, BODY[side], ["eddc", "3421", "3221", "3e21", "3221", "3221", "2110", "3s21", "3s21", "3221",
                             "dddc", "abba"], reactor)
    face(a, ARM["top"], ["3333", "3443", "3332", "2221"], reactor)
    for side in ("right", "front", "left", "back"):
        face(a, ARM[side], ["dedc", "3421", "3e21", "1110", "abba"], reactor)
    layers[f"{MAIN}/models/armor/schleimreaktor_layer_1.png"] = a.img

    # Corrupted crystal leggings: segmented silverfish chitin with glowing seams and magenta crystal shards.
    a = Atlas()
    chit = sem(CHITIN5, CORRUPT5, CORRUPT5)
    face(a, BODY["front"], ["34333321", "1kmpnmk0", "32222221", "3221k221", "11111110"], chit, y0=7)
    face(a, BODY["back"], ["34333321", "1kmmmmk0", "32222221", "32222221", "11111110"], chit, y0=7)
    for side in ("right", "left"):
        face(a, BODY[side], ["3421", "1mk0", "3221", "3221", "1110"], chit, y0=7)
    face(a, LEG["top"], ["3333", "3443", "3332", "2221"], chit)
    face(a, LEG["front"], ["3421", "3221", "1km0", "3qp1", "3pn1", "1110", "3421", "32m1", "1110"], chit)
    face(a, LEG["right"], ["3421", "3221", "1110", "3421", "3n21", "1k10", "3421", "3221", "1110"], chit)
    face(a, LEG["left"], ["1243", "1223", "0111", "1243", "12n3", "01k1", "1243", "1223", "0111"], chit)
    face(a, LEG["back"], ["3421", "3221", "1110", "3421", "3221", "1m10", "3421", "3221", "1110"], chit)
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
