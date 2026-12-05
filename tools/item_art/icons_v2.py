"""Second pass: icons that keep the identity of the earlier HD art (review 30.11.2026)."""
import math
from PIL import Image
from px import render, MATS, hx, line_px
from icons_slime import blank, to_grid, disc, ring, put
from icons_crystals import crystal

ICONS = {}


def icon(name, grid, mats, pal=None):
    if isinstance(grid[0], list):
        grid = to_grid(grid)
    ICONS[name] = render(grid, mats, pal or {})
    return ICONS[name]


def dots(img, pts, colour):
    for p in pts:
        img.putpixel(p, hx(colour))


# bear claw: ivory claw curving down-left out of a dark fur/flesh root
icon("bear_claw", [
    "................",
    "..........DdD...",
    ".........DdffD..",
    "........DdfffdD.",
    ".......oWWdffdD.",
    "......oWwwoDdD..",
    ".....oWwwwo.D...",
    "....oWwwwo......",
    "...oWwwwo.......",
    "...oWwwo........",
    "..oWwwo.........",
    "..oWwxo.........",
    "..oWwxo.........",
    "...oWxo.........",
    "....oo..........",
    "................",
], {}, {"o": "5a563f", "W": "fcfbed", "w": "e0dcc4", "x": "b8b292",
        "D": "2a1a0c", "d": "4a3016", "f": "6b4824"})

# tentacle: thick coil with lilac sucker dots on the inner side
icon("tentacle", [
    "................",
    "......oooo......",
    "....ooTTTToo....",
    "...oTTTTTTTTo...",
    "..oTTsoooosTTo..",
    "..oTso....osTo..",
    ".oTTo..oo..oTTo.",
    ".oTso.oTso.oTTo.",
    ".oTTo.oTTooTTko.",
    ".oTso..okTTTko..",
    ".oTTo...ookkoo..",
    "otTso.....oo....",
    "otTTo...........",
    "otTso...........",
    "otTTTo..........",
    ".ooooo..........",
], {}, {"o": "0f2634", "T": "2e6c7e", "t": "4a92a2", "k": "1e4a5c", "s": "d8b8e8"})

# frost core: faceted ice cluster around a glowing core
img = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
crystal(img, 8.0, 0, 13, 6, "ice", tip=3)
crystal(img, 3.8, 4, 13, 4, "ice", shear=-0.4)
crystal(img, 12.2, 5, 13, 4, "ice", shear=0.4)
for y in range(16):
    for x in range(16):
        d = math.hypot(x + 0.5 - 8, y + 0.5 - 10)
        if d <= 1.2:
            img.putpixel((x, y), hx("ffffff"))
        elif d <= 2.2:
            img.putpixel((x, y), hx("6ae0ff"))
        elif d <= 2.9 and img.getpixel((x, y))[3]:
            img.putpixel((x, y), hx("2a7ac8"))
for x in range(2, 14):
    img.putpixel((x, 14), hx("2f5f8f"))
for x in range(3, 13):
    img.putpixel((x, 13), hx("93c4ee") if x % 3 else hx("c6e8ff"))
ICONS["frost_core"] = img

# giant ink heart: anatomical heart (two vessels) with glowing blue veins
icon("giant_ink_heart", [
    ".....oo..oo.....",
    ".....oAo.oAo....",
    "...hhhAhhhAhh...",
    "..hhhhhhhhhhhh..",
    ".hhVhhhhhhhhhhh.",
    ".hVhhhhVhhhhhhh.",
    ".hhhhhhhVhhVhhh.",
    ".hhhhVhhhVVhhhh.",
    "..hhhhVhhVhhhh..",
    "...hhhhVVhhhh...",
    "....hhhhVhhh....",
    ".....hhhhhh.....",
    "......hhhh......",
    ".......hh.......",
    "................",
    "................",
], {"h": ("ink", "sphere")}, {"V": "4ad8ff", "A": "3c3c5c", "o": "15172b"})

# lore tome: leather book, gold corners, eye emblem, gold clasp
icon("lore_tome", [
    "................",
    "..GgbbbbbbbbG...",
    "..gbbbbbbbbbgp..",
    "..sbbbbbbbbbbp..",
    "..sbbbbbbbbbbp..",
    "..sbbbbbbbbbbp..",
    "..sbb2WWWWW2CCC.",
    "..sbb2WIKIW2CYC.",
    "..sbb2WWWWW2CCC.",
    "..sbbbbbbbbbbp..",
    "..sbbbbbbbbbbp..",
    "..sbbbbbbbbbbp..",
    "..gbbbbbbbbbgp..",
    "..GgbbbbbbbbGq..",
    "...qqqqqqqqqqq..",
    "................",
], {"b": "leather"}, {"G": "fdf55f", "g": "c2810e", "s": "2e1a08", "p": "e0e0e0", "q": "999999",
                       "2": "45206a", "W": "f0ecf8", "I": "7034a0", "K": "1c0a2c", "C": "c2810e", "Y": "fdf55f"})

# soul codex: dark book with a red eye
icon("soul_codex", [
    "................",
    "..GgbbbbbbbbG...",
    "..gbbbbbbbbbgp..",
    "..sbbbbbbbbbbp..",
    "..sbbbbbbbbbbp..",
    "..sbbbbbbbbbbp..",
    "..sbb2RRRRR2bp..",
    "..sbb2RYKYR2bp..",
    "..sbb2RRRRR2bp..",
    "..sbbbbbbbbbbp..",
    "..sbbbbbbbbbbp..",
    "..sbbbbbbbbbbp..",
    "..gbbbbbbbbbgp..",
    "..GgbbbbbbbbGq..",
    "...qqqqqqqqqqq..",
    "................",
], {"b": "dark"}, {"G": "737173", "g": "4d494d", "s": "0c0a12", "p": "e0e0e0", "q": "999999",
                    "2": "3a0610", "R": "b41e2c", "Y": "ff9c8c", "K": "1a0208"})

# living core: green heart wrapped in roots
g = [list(r) for r in [
    "................",
    "................",
    "...hhh....hhh...",
    "..hhhhh..hhhhh..",
    ".hhhhhhhhhhhhhh.",
    ".hhhhhhhhhhhhhh.",
    ".hhhhhhhhhhhhhh.",
    ".hhhhhhhhhhhhhh.",
    "..hhhhhhhhhhhh..",
    "...hhhhhhhhhh...",
    "....hhhhhhhh....",
    ".....hhhhhh.....",
    "......hhhh......",
    ".......hh.......",
    "................",
    "................",
]]
for (x0, y0, x1, y1) in ((0.5, 0.5, 11.5, 12.5), (15.5, 0.5, 4.5, 11.5), (7.5, 12.5, 6.5, 15.5)):
    for k, (x, y) in enumerate(line_px(x0, y0, x1, y1)):
        if 0 <= x < 16 and 0 <= y < 16:
            g[y][x] = "R"
put(g, [(5, 5), (6, 5), (5, 6)], "H")
icon("living_core", g, {"h": ("leaf", "sphere")}, {"R": "6b4824", "H": "dbffeb"})
_lc = ICONS["living_core"]
for (x, y) in line_px(0.5, 0.5, 11.5, 12.5)[1::2] + line_px(15.5, 0.5, 4.5, 11.5)[1::2]:
    if 0 <= x < 16 and 0 <= y < 16 and _lc.getpixel((x, y))[3]:
        _lc.putpixel((x, y), hx("3a2410"))

# potion of life: round flask, cork, leaf emblem
icon("potion_of_life", [
    "................",
    "......cccc......",
    "......CCCC......",
    ".......gg.......",
    ".......gg.......",
    "......gllg......",
    ".....gllllg.....",
    "....glllllLg....",
    "...gllllLLllg...",
    "...glllLLvllg...",
    "...gllLLvLllg...",
    "...gllLvLlllg...",
    "....gllllllg....",
    ".....gggggg.....",
    "................",
    "................",
], {"l": ("leaf", "sphere")}, {"c": "8c6638", "C": "4a3016", "g": "4a5a6e", "L": "dbffeb", "v": "2f5e1a"})

# web gland: green gland in white web, strands anchored outward
icon("web_gland", [
    "w..............w",
    ".w.....w......w.",
    "..w...gggg...w..",
    "...wgggwgggg.w..",
    "...gggwgggwgg...",
    "..gggggwggwggg..",
    "..ggLggwwwwggg..",
    "wwwwwwwwggwgggww",
    "..gggwgggggwwg..",
    "..gggwgggLgggg..",
    "..gggwwwwwgggg..",
    "...gwggggwwgg...",
    "...wggggggwgw...",
    "..w...gggg...w..",
    ".w......w.....w.",
    "w..............w",
], {"g": ("web", "sphere")}, {"w": "e6ead8", "L": "a6f04a"})

# giant squid trophy: squid (mantle, eyes, arms) on a gold plinth
icon("giant_squid_trophy", [
    ".......oo.......",
    "......osSo......",
    ".....osSSSo.....",
    ".....osSSSo.....",
    "....osSSSSSo....",
    "....oWESSWEo....",
    "....oSSSSSSo....",
    "...oSoSoSoSo....",
    "...S.S.S.S.S....",
    "..S..S.S.S..S...",
    "..gggggggggggg..",
    "...gYyyyyyyyg...",
    "....gyyyyyyg....",
    "....gyyGGyyg....",
    "...gggggggggg...",
    "..gGGGGGGGGGGg..",
], {}, {"o": "0e3e44", "S": "2fa6a0", "s": "6fd8c8", "W": "ffffff", "E": "0e1e22",
        "g": "8a5a06", "Y": "fff7a8", "y": "e9b115", "G": "c2810e"})

# giant glow squid trophy: the same plinth, a dark teal squid with cyan photophores and glowing arm-tip lures
icon("giant_glow_squid_trophy", [
    ".......oo.......",
    "......osSo......",
    ".....osSpSo.....",
    ".....oSSSso.....",
    "....opSSSpSo....",
    "....oWESSWEo....",
    "....oSpSSpSo....",
    "...oSoSoSoSo....",
    "...S.S.S.S.S....",
    "..L..L.L.L..L...",
    "..gggggggggggg..",
    "...gYyyyyyyyg...",
    "....gyyyyyyg....",
    "....gyyGGyyg....",
    "...gggggggggg...",
    "..gGGGGGGGGGGg..",
], {}, {"o": "03121c", "S": "0f3a4c", "s": "1d5e6e", "p": "4ff5e6", "L": "c6fff7", "W": "dffffb", "E": "02080e",
        "g": "8a5a06", "Y": "fff7a8", "y": "e9b115", "G": "c2810e"})

# ice arrow: vanilla arrow layout, ice head, frosted fletching
g = blank()
for p in [(9, 5), (8, 6), (7, 7), (6, 8), (5, 9), (4, 10), (3, 11)]:
    g[p[1]][p[0]] = "s"
for p in [(10, 4), (11, 3), (12, 2), (13, 1)]:
    g[p[1]][p[0]] = "i"
for p in [(10, 3), (11, 2), (12, 1)]:
    g[p[1]][p[0]] = "W"
for p in [(11, 4), (12, 3), (13, 2)]:
    g[p[1]][p[0]] = "I"
g[1][14] = "I"
for p in [(4, 9), (3, 10), (2, 11), (3, 9)]:
    g[p[1]][p[0]] = "f"
for p in [(5, 10), (4, 11), (3, 12), (5, 11)]:
    g[p[1]][p[0]] = "F"
g[12][2] = "n"
icon("ice_arrow", g, {}, {"s": "896727", "i": "a8daf8", "W": "ffffff", "I": "3a76b4",
                          "f": "eaf6ff", "F": "8fbfe0", "n": "281e0b"})

# pressurized ink sac: ink sac with an iron valve on top
icon("pressurized_ink_sac", [
    "......kKKk......",
    ".......kk.......",
    "......kKKk......",
    ".....ssssss.....",
    "....ssssssss....",
    "...ssGssssssss..",
    "..ssGGsssssssss.",
    "..sssGsssssssss.",
    "..ssssssssssGss.",
    "..sssssssssGsss.",
    "...ssssssssssss.",
    "....sssssssss...",
    "...ss..ss..ss...",
    "..ss..ss....ss..",
    "................",
    "................",
], {"s": ("ink", "sphere")}, {"k": "3a3c48", "K": "a0a6b6", "G": "80ffc0"})

# living tissue: flesh chunk with a moss cap and a vein
icon("living_tissue", [
    "................",
    "................",
    "......mmm.......",
    "....mmmmmmm.....",
    "...mmmmmmmmmm...",
    "..mmmmffmmmmmm..",
    "..mmffffffmmfm..",
    ".mffffffffffffm.",
    ".fffvvffffffff..",
    ".ffffffvfffffff.",
    ".ffffffvvvfffff.",
    "..fffffffffvfff.",
    "...ffffffffff...",
    ".....ffffff.....",
    "................",
    "................",
], {"m": "leaf", "f": "flesh"}, {"v": "5a0c1e"})

# silver flare: dark wand with a blue-violet flame
icon("silver_flare", [
    "...........gg...",
    "..........gGGg..",
    ".........gGWGg..",
    ".........gGBGg..",
    "..........gBg...",
    ".........sk.....",
    "........sk......",
    ".......sk.......",
    "......sk........",
    ".....sk.........",
    "....sk..........",
    "...sk...........",
    "..sk............",
    "................",
    "................",
    "................",
], {}, {"g": "3c2a8c", "G": "6a8cff", "W": "e8f0ff", "B": "b06cf0", "s": "a0a6b6", "k": "3a3c48"})

# ---- revisions
from icons_slime import stroke, curve
g = blank()
pts = curve((11.0, 3.5), (3.0, 3.5), (3.5, 14.5), 40)
rad = [2.7 - 2.3 * i / 40 for i in range(41)]
stroke(g, pts, rad, "b")
disc(g, 11.8, 3.2, 2.4, "f")
img = render(to_grid(g), {"b": "bone", "f": "leather"}, {})
# keep a bright ridge on the outer (upper-left) curve
for i in range(4, 36, 3):
    x, y = pts[i]
    nx, ny = int(x - rad[i] * 0.55), int(y - rad[i] * 0.2)
    if img.getpixel((nx, ny))[3] and img.getpixel((nx, ny))[:3] != (107, 109, 90):
        img.putpixel((nx, ny), hx("fcfbed"))
ICONS["bear_claw"] = img

g = [list(r) for r in ICONS_LC_GRID] if False else None
lc = [list(r) for r in [
    "................",
    "................",
    "...hhh....hhh...",
    "..hhhhh..hhhhh..",
    ".hhhhhhhhhhhhhh.",
    ".hhhhhhhhhhhhhh.",
    ".hhhhhhhhhhhhhh.",
    ".hhhhhhhhhhhhhh.",
    "..hhhhhhhhhhhh..",
    "...hhhhhhhhhh...",
    "....hhhhhhhh....",
    ".....hhhhhh.....",
    "......hhhh......",
    ".......hh.......",
    "................",
    "................",
]]
for seg in ((0.5, 1.5, 12.5, 11.5), (15.5, 1.5, 3.5, 10.5), (1.5, 7.5, 14.5, 6.5)):
    for (x, y) in line_px(*seg):
        if 0 <= x < 16 and 0 <= y < 16:
            lc[y][x] = "R"
for (x, y) in line_px(7.5, 12.5, 8.5, 15.5):
    lc[y][x] = "R"
put(lc, [(4, 4), (5, 4), (4, 5)], "H")
icon("living_core", lc, {"h": ("leafroot", "sphere")}, {"R": "6b4824", "H": "dbffeb"})

icon("living_tissue", [
    "................",
    "................",
    "......mmmm......",
    "....mmmmmmmm....",
    "...mmmmmmmmmmm..",
    "..mmmmmmffmmmm..",
    "..mfffmffffmmf..",
    ".mffffffffffffm.",
    ".fffffffffffffff",
    ".fvvvffffffffff.",
    ".fffvvvffffvvff.",
    ".ffffffvvvvffvf.",
    "..ffffffffffff..",
    "....ffffffff....",
    "................",
    "................",
], {"m": "leaf", "f": "flesh"}, {"v": "7a1426"})

icon("web_gland", [
    "w..............w",
    ".w............w.",
    "..w...gggg...w..",
    "...wgggwgggg.w..",
    "...gggwgggwgg...",
    "..gggggwggwggg..",
    "..ggLggwwwwggg..",
    "..gwwwwwggwggg..",
    "..gggwgggggwwg..",
    "..gggwgggLgggg..",
    "..gggwwwwwgggg..",
    "...gwggggwwgg...",
    "...wggggggwgw...",
    "..w...gggg...w..",
    ".w............w.",
    "w..............w",
], {"g": ("web", "sphere")}, {"w": "e6ead8", "L": "a6f04a"})

icon("bear_claw", [
    "................",
    ".........DDdd...",
    "........DdffddD.",
    ".......DdffffdD.",
    "......oWWdffddD.",
    ".....oWWwwoDdD..",
    "....oWwwwwxoD...",
    "...oWwwwwxo.....",
    "...oWwwwxo......",
    "..oWwwwxo.......",
    "..oWwwxo........",
    "..oWwwxo........",
    "..oWwxo.........",
    "...oWxo.........",
    "....oxo.........",
    ".....o..........",
], {}, {"o": "5a563f", "W": "fcfbed", "w": "e0dcc4", "x": "b8b292",
        "D": "2a1a0c", "d": "4a3016", "f": "6b4824"})
