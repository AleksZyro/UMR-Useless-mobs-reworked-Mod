"""Hand-authored 16x16 armor inventory icons (gear quality pass 30.11.2026; True Path / Balance redesign 01.12.2026).

Every icon = a hand-drawn base piece (vanilla proportions so it reads as armor at a glance, own plate layout:
helmet with nose guard and crest ridge, chestplate with centre ridge and belt seam, leggings with belt and knee
plates, boots with turned cuffs) carrying a 7-step tone map + a per-set palette + a hand-drawn motif overlay.

Tone digits in the base grids: 0 = deep outline (bottom/right), 1 = lit outline (top/left), 2 = shadow,
3 = mid-dark, 4 = base, 5 = light, 6 = specular. Light from the top left like every vanilla item.

Overlay letters ('.' keeps the base pixel, '_' clears it, digits paint a body tone):
  a b c d   trim metal, dark -> highlight        k m n p   gem / glow, dark -> highlight
  W w       ivory / ivory shade (yin)             X x       onyx / onyx light (yang)
  e l L     leaf / moss dark, mid, light          r R       secondary material (roots, slime pipe ...)

Set motifs (one per set, same on all four pieces):
  Celestial  ivory plate, white-gold trim, sky crystal, small wings / star
  Living     bark plate, living moss and leaves, emerald crystal
  Voidbound  obsidian plate, magenta void seams, void eye, horns
  Balance    gold plate, onyx/ivory split trim, yin-yang inlay
"""
from __future__ import annotations

from PIL import Image

Colour = tuple[int, int, int]


def hexc(value: str) -> Colour:
    value = value.lstrip("#")
    return tuple(int(value[i:i + 2], 16) for i in (0, 2, 4))  # type: ignore[return-value]


def body(*tones: str) -> dict[str, Colour]:
    assert len(tones) == 7
    return {str(i): hexc(t) for i, t in enumerate(tones)}


def keys(letters: str, *tones: str) -> dict[str, Colour]:
    assert len(letters) == len(tones)
    return {k: hexc(t) for k, t in zip(letters, tones)}


# ---------------------------------------------------------------------------------------------- base pieces
HELMET = [
    "................",
    "................",
    "................",
    ".....111111.....",
    "....14566540....",
    "...1455654430...",
    "...1544654330...",
    "...1433443320...",
    "...1400430030...",
    "...1400320020...",
    "...1300000020...",
    "....10....00....",
    "................",
    "................",
    "................",
    "................",
]
CHESTPLATE = [
    "................",
    "................",
    ".11111....11111.",
    ".15541....14431.",
    ".154431..134431.",
    ".14443311344321.",
    ".13445565544321.",
    ".00345565544200.",
    "...0455654430...",
    "...0445654330...",
    "...0445543330...",
    "...0333333320...",
    "...0244443320...",
    "....02333220....",
    ".....000000.....",
    "................",
]
LEGGINGS = [
    "................",
    "................",
    "....11111110....",
    "...1455555430...",
    "...1333333320...",
    "...1564455430...",
    "...1553003430...",
    "...1540..1430...",
    "...1650..1540...",
    "...1440..1430...",
    "...1430..1330...",
    "...1430..1320...",
    "...0220..0220...",
    "...0000..0000...",
    "................",
    "................",
]
BOOTS = [
    "................",
    "................",
    "................",
    "....111..111....",
    "...1560..1550...",
    "...1330..1320...",
    "...1540..1440...",
    "...1440..1430...",
    "...1440..1430...",
    "..14430..14430..",
    ".155430..134320.",
    ".133220..022210.",
    ".1000......0000.",
    "................",
    "................",
    "................",
]
BASE = {"helmet": HELMET, "chestplate": CHESTPLATE, "leggings": LEGGINGS, "boots": BOOTS}

# ---------------------------------------------------------------------------------------------- palettes
GOLD_TRIM = keys("abcd", "8a5a06", "c2810e", "e9b115", "fdf55f")
SKY = keys("kmnp", "1f5fa8", "3fa8e8", "8ae4ff", "e8fcff")
IVORY_BODY = body("3a3448", "6e6880", "a8a4b4", "c8c4cc", "e2ddd2", "f4f0e2", "ffffff")
WINGS = keys("Ww", "ffffff", "b4d4f0")

BARK_BODY = body("1c1008", "3a2414", "4c3019", "623e20", "7a522c", "94683a", "b08650")
MOSS = keys("elL", "24461a", "4b8a28", "8cc84a")
EMERALD = keys("kmnp", "0e5a32", "1e9a56", "5ed890", "d2ffe2")

OBSIDIAN_BODY = body("06040a", "1a1226", "201830", "2a2040", "362a52", "4a3a70", "6c58a0")
VOID_GLOW = keys("kmnp", "6a1478", "b62cc4", "f070f0", "ffd6ff")
VOID_HORN = keys("abcd", "2a1a40", "4a3270", "7a5aa8", "b49ad8")

IVORY_PLATE = body("4a4058", "8a7f8c", "a59ca4", "c4bab0", "d8cebb", "eee6d2", "fffaee")  # worn balance ivory
GOLD_BODY = body("3f2a06", "7a5208", "b07a0c", "d29a12", "e9b115", "fde45a", "fff7a8")
YINYANG = keys("WwXx", "fbfaf3", "cfcbbd", "18161d", "3a3644")
ONYX_TRIM = keys("abcd", "18161d", "2c2834", "e2ddd2", "fbfaf3")

CHITIN_BODY = body("0c0810", "221a2c", "2c2438", "3a3048", "4a3e5a", "605270", "7c6e8c")
CORRUPT = keys("kmnp", "6a1060", "c0288e", "ff5ac4", "ffc8ec")

IRON_BODY = body("0e1414", "2a3434", "3c4848", "50605c", "667870", "84968c", "a8b8ac")
SLIME = keys("kmnp", "2a6a24", "52b03e", "8ee86a", "e4ffb4")
PIPE = keys("rR", "8a5a12", "dcb050")

ROOT_BARK = keys("rR", "3a2414", "7a522c")

# ---------------------------------------------------------------------------------------------- overlays
# The four True Path / Balance sets mirror their worn designs (owner-approved concepts, 30.11.2026):
#   Celestial  "Seraph der sechs Flügel": white plate, gold halo and trims, burning feather tips, fire coal
#   Living     "Uralter Baumgeist": old-wood bark, leaf canopy and branches, glowing heart and eyes, fly agarics
#   Void       "Gehörnter Abgrundfürst": obsidian, curled horns, bat-wing fingers, magenta eyes / core / claws
#   Balance    "Richter der Waage": ivory | onyx split on a gold seam, scales above the helm, blindfold, taijitu
# Rows not listed are '.', so every overlay is a dict {row: line}.
HOLY_BODY = body("4e4866", "8d88a6", "b4b2cc", "c6c4da", "e9e8f4", "fafaff", "ffffff")
SERAPH_FIRE = keys("kmnpq", "8a1e08", "d4480e", "ff8f20", "ffd25e", "fff6c8")
FEATHER = keys("Ww", "ffffff", "c6c4da")
OLDWOOD_BODY = body("17110f", "2c221b", "3a2d22", "46382a", "5a4733", "66523b", "8a7353")
CANOPY = keys("elLG", "2c5a1c", "3f8a2c", "62b03a", "a6d85a")
HEART = keys("kmnp", "0c4f3c", "169a63", "4fdc95", "c8ffe6")
AGARIC_ICON = keys("rRs", "b8241c", "e8503a", "f4efe2")
TEETH_ICON = keys("t", "cfc8dc")
ONYX_BODY = body("050407", "0d0a11", "1a1520", "28212f", "3a3044", "544766", "6e6080")
JUDGE = keys("WwXx", "f5f2ec", "c4bcae", "28212f", "544766")

CELESTIAL = {
    "helmet": {1: ".......qp.......", 2: ".......nm.......", 3: ".....dccccb.....", 4: "....d......b....",
               6: "..W..........w..", 7: "..W.kmnqqnmk.w..", 8: ".Ww...d..c...ww.", 9: ".Ww....dc....ww.",
               10: ".pn..........np."},
    "chestplate": {0: "q.q..........q.q", 1: "W.W..........W.W", 2: "W..............W", 3: "W..............w",
                   4: "w..............w", 5: "w....dccccb....w", 6: "p..............p", 7: "q.....dnnb.....q",
                   8: "......mqpk......", 9: "......dmkb......", 12: "....dccccccb...."},
    "leggings": {2: "....dccccccb....", 3: ".......mp.......", 7: "....cb....cb....", 8: "....pk....pk....",
                 9: "..W..........W..", 10: "..w..........w..", 11: "..p..........p.."},
    "boots": {2: "..q..........q..", 3: "..W..........W..", 4: "..wdccb..dccbw..", 10: ".WWwwp...pwwWW..",
              12: ".dccb......dccb."},
}
LIVING = {
    "helmet": {0: "....eLLGLLe.....", 1: "..eLLlLLGLlLe...", 2: "..elLleLlLlle...", 3: "....eele5lee....",
               4: "..5..........5..", 7: ".....pn..np.....", 9: ".....e....e....."},
    "chestplate": {0: "LGL..........LGL", 1: "eLe..........eLe", 2: ".5............5.", 3: "...Rs......sR...",
                   4: "...rr......rr...", 5: ".....eLLLLe.....", 7: ".......nm.......", 8: "......nppm......",
                   9: ".......mk.......", 12: "....eLleLLe....."},
    "leggings": {2: "....eLLlLLLe....", 6: "....Rs....sR....", 7: "....rr....rr....", 11: "..5..........5..",
                 12: "..5..........5.."},
    "boots": {4: "...eLLe..eLLe...", 11: "5..............5", 12: "5..............5", 13: ".5.5.5....5.5.5."},
}
VOID = {
    "helmet": {0: "..d..........d..", 1: "..c..........c..", 2: "..cb...pm...bc..", 3: "...cb......bc...",
               6: "....kn....nk....", 7: "....mpk..kpm....", 9: "....t.t..t.t...."},
    "chestplate": {0: "p..............p", 1: "c..............c", 2: "cb............bc", 3: "b..............b",
                   4: "k..............k", 5: "m..............m", 6: ".......kk.......", 7: "......kmnk......",
                   8: "......mpnm......", 9: ".......kk.......", 11: ".....k....k.....",
                   12: "....bccddccb...."},
    "leggings": {2: "....bccccccb....", 3: ".....tmppmt.....", 6: "....n.....n.....", 7: "....k.....k....."},
    "boots": {4: "...bccb..bccb...", 8: "....k......k....", 10: "p..............p", 11: "m..............m"},
}
BALANCE = {
    "helmet": {0: "..dccccddccccb..", 1: "..c....dc....b..", 2: ".WWw...dc...xXX.",
               6: "...dccccccccb..."},
    "chestplate": {2: ".dcccb....dcccb.", 6: ".....bWWWXb.....", 7: ".....WWXWXX.....", 8: ".....WWWWXX.....",
                   9: ".....WWXXXX.....", 10: ".....WWXWXX.....", 11: ".....dWXXXb.....",
                   12: "....dccccccb...."},
    "leggings": {2: "....dccccccb....", 7: "....dc....db...."},
    "boots": {4: "...dccb..dccb...", 11: ".dcb........dcb."},
}


def overlay_rows(rows: dict[int, str]) -> list[str]:
    out = []
    for y in range(16):
        line = rows.get(y, "." * 16)
        assert len(line) == 16, (y, line)
        out.append(line)
    return out


CRYSTAL_HELMET = [
    "................",
    ".......k........",
    "......kpk.......",
    "..k...kpnk...k..",
    ".kpk..kpmk..kmk.",
    "..knk.lnml.kmk..",
    "...eLLlllllle...",
    "................",
    "................",
    "................",
    "................",
    "................",
    "................",
    "................",
    "................",
    "................",
]
ROOT_BOOTS = [
    "................",
    "................",
    "................",
    "....eLe..eLe....",
    "...lLLe..lLle...",
    "....l......e....",
    "................",
    "....r......r....",
    "................",
    "................",
    "................",
    "................",
    "................",
    ".rRr.......rRr..",
    "r...r.....r...r.",
    "................",
]
CORRUPTED_LEGGINGS = [
    "................",
    "................",
    "....kmmnmmmk....",
    "................",
    "..p.............",
    "..nm............",
    "...k............",
    "............m...",
    "...........kn...",
    "....m.......p...",
    "....k......m....",
    "................",
    "................",
    "................",
    "................",
    "................",
]
REACTOR = [
    "................",
    "................",
    "................",
    "..RRr......Rr...",
    "................",
    "......r..r......",
    "......kmmk......",
    ".....kmnpmk.....",
    ".....mnppnm.....",
    ".....kmnnmk.....",
    "......kmmk......",
    "................",
    "....rRRRRRRr....",
    "................",
    "................",
    "................",
]


def paint(base: list[str], palette: dict[str, Colour], overlay: list[str] | None = None,
          right: dict[str, Colour] | None = None, seam: bool = False) -> Image.Image:
    """Base tone map + palette + overlay. ``right``: palette for the tone digits of the right half (x >= 8) of
    the icon (Balance: ivory | onyx). ``seam``: the two centre columns of the base piece become a gold seam."""
    img = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    for y in range(16):
        assert len(base[y]) == 16, (y, base[y])
        if overlay is not None:
            assert len(overlay[y]) == 16, (y, overlay[y])
        for x in range(16):
            key = base[y][x]
            pal = right if right is not None and x >= 8 and key.isdigit() else palette
            if overlay is not None and overlay[y][x] != ".":
                key, pal = overlay[y][x], palette
            elif seam and key not in (".", "_") and x in (7, 8):
                key, pal = ("d" if x == 7 else "b"), palette
            if key in (".", "_"):
                continue
            img.putpixel((x, y), pal[key] + (255,))
    return img


SETS = {
    "true_celestial": ({**HOLY_BODY, **GOLD_TRIM, **SERAPH_FIRE, **FEATHER}, CELESTIAL, None),
    "true_living": ({**OLDWOOD_BODY, **CANOPY, **HEART, **AGARIC_ICON}, LIVING, None),
    "true_void": ({**OBSIDIAN_BODY, **VOID_GLOW, **VOID_HORN, **TEETH_ICON}, VOID, None),
    "armor_of_balance": ({**IVORY_PLATE, **GOLD_TRIM, **JUDGE}, BALANCE, ONYX_BODY),
}


def icons() -> dict[str, Image.Image]:
    """name -> 16x16 icon (names without directory, the caller maps them to resource paths)."""
    out: dict[str, Image.Image] = {}
    for name, (pal, overlays, right) in SETS.items():
        for piece, base in BASE.items():
            out[f"{name}_{piece}"] = paint(base, pal, overlay_rows(overlays[piece]), right=right,
                                           seam=right is not None)
    out["living_crystal_helmet"] = paint(HELMET, {**BARK_BODY, **MOSS, **EMERALD}, CRYSTAL_HELMET)
    out["void_crystal_helmet"] = paint(
        HELMET, {**OBSIDIAN_BODY, **keys("kmnp", "4e2286", "8a44d0", "c07cf8", "f4d0ff"),
                 **keys("elL", "1a1226", "4a3270", "6c58a0")}, CRYSTAL_HELMET)
    out["living_root_boots"] = paint(BOOTS, {**BARK_BODY, **MOSS, **ROOT_BARK}, ROOT_BOOTS)
    out["corrupted_crystal_leggings"] = paint(LEGGINGS, {**CHITIN_BODY, **CORRUPT}, CORRUPTED_LEGGINGS)
    out["schleimreaktor_brustpanzer"] = paint(CHESTPLATE, {**IRON_BODY, **SLIME, **PIPE}, REACTOR)
    return out
