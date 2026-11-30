import math
from PIL import Image
from px import render, MATS, hx
from icons_slime import blank, to_grid, disc, ring, put, stroke, curve

ICONS = {}
EMPTY = ["................"] * 16


def icon(name, grid, mats, pal=None):
    if isinstance(grid[0], list):
        grid = to_grid(grid)
    ICONS[name] = render(grid, mats, pal or {})
    return ICONS[name]


def crystal(img, cx, top, bottom, w, mat, shear=0.0, tip=2):
    """Faceted crystal column. cx: centre x (float), w: width incl. outline."""
    m = MATS[mat]
    O, D, M, L, H = m.t
    rows = {}
    for y in range(top, bottom + 1):
        k = y - top
        hw = w / 2.0
        if k < tip:
            hw = max(0.75, hw * (k + 1) / (tip + 1))
        c = cx + shear * (bottom - y)
        x0, x1 = int(math.floor(c - hw + 0.5)), int(math.floor(c + hw - 0.5))
        rows[y] = (x0, x1)
    for y, (x0, x1) in rows.items():
        for x in range(x0, x1 + 1):
            if not (0 <= x < 16 and 0 <= y < 16):
                continue
            edge = x in (x0, x1) or y == top or y == bottom
            if not edge and y - 1 in rows:
                a, b = rows[y - 1]
                if x < a or x > b:
                    edge = True
            if edge:
                col = O
            else:
                rel = (x - x0) / max(1, (x1 - x0))
                if rel <= 0.34:
                    col = L
                elif rel >= 0.67:
                    col = D
                else:
                    col = M
                if y <= top + tip + 1 and rel <= 0.5:
                    col = H
            img.putpixel((x, y), col)
    return img


def base(grid, mats, pal=None):
    return render(grid, mats, pal or {})


def dots(img, pts, colour):
    for p in pts:
        img.putpixel(p, hx(colour))
    return img


ROOTS = [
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
    "................",
    "....rrrrrrrr....",
    "...rrrrrrrrrr...",
    "..rr.rrrrrr.rr..",
    ".r...r....r...r.",
    "................",
]

# ------------------------------------------------------------------ living / nature crystals
img = base(ROOTS, {"r": "bark"})
crystal(img, 7.5, 1, 12, 5, "leaf")
crystal(img, 4.0, 6, 12, 4, "leaf", shear=-0.3)
crystal(img, 11.5, 7, 12, 4, "leaf", shear=0.3)
ICONS["living_crystal"] = img

img = base([
    "................",
    "................",
    "................",
    "................",
    "................",
    "................",
    "................",
    "................",
    "................",
    "..ll........ll..",
    ".llll......llll.",
    "..llll....llll..",
    "...llllllllll...",
    "....rrrrrrrr....",
    ".....rrrrrr.....",
    "................",
], {"r": "bark", "l": "leaf"})
crystal(img, 9.0, 1, 12, 5, "emerald")
crystal(img, 5.5, 5, 12, 4, "emerald", shear=-0.3)
ICONS["nature_crystal"] = img

img = base([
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
    "................",
    "...gggggggggg...",
    "..gggRgggRgggg..",
    "..gggggggggggg..",
    "...rr.rrrr.rr...",
    "..r...r..r...r..",
], {"r": "bark", "g": "gold"}, {"R": "e8283c"})
crystal(img, 8.0, 0, 11, 6, "emerald")
crystal(img, 4.0, 5, 11, 4, "emerald", shear=-0.35)
crystal(img, 12.0, 5, 11, 4, "emerald", shear=0.35)
dots(img, [(1, 2), (14, 1), (13, 3)], "c4f08a")
ICONS["awakened_living_crystal"] = img

# ------------------------------------------------------------------ celestial crystals (star burst)
img = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
crystal(img, 8.0, 0, 14, 6, "cel", tip=3)
crystal(img, 4.0, 5, 14, 4, "cel", shear=-0.45)
crystal(img, 12.0, 4, 14, 4, "cel", shear=0.45)
ICONS["celestial_crystal"] = img

img = base([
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
    "...g........g...",
    "...gg......gg...",
    "....gggggggg....",
    ".....gggggg.....",
    "......gYYg......",
    ".......gg.......",
], {"g": "gold"}, {"Y": "fff7a8"})
crystal(img, 8.0, 0, 13, 6, "cel_white", tip=5)
dots(img, [(8, 5), (8, 6), (9, 5)], "58a8e6")
dots(img, [(2, 3), (13, 2), (14, 6)], "9adcff")
ICONS["awakened_celestial_crystal"] = img

# ------------------------------------------------------------------ void crystals
img = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
crystal(img, 8.0, 1, 14, 6, "void", tip=3)
crystal(img, 4.0, 6, 14, 4, "void", shear=-0.4)
crystal(img, 12.0, 5, 14, 4, "void", shear=0.4)
ICONS["void_crystal"] = img

img = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
crystal(img, 8.0, 0, 15, 7, "void", shear=-0.25)
for p in [(9, 3), (8, 4), (8, 5), (9, 6), (9, 7), (8, 8), (8, 9), (9, 10)]:
    img.putpixel(p, hx("ff9cf0"))
dots(img, [(2, 2), (3, 12), (13, 13)], "a35ad6")
ICONS["awakened_void_crystal"] = img

img = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
crystal(img, 9.0, 0, 15, 6, "darkcr", shear=-0.45, tip=3)
ICONS["dark_crystal"] = img

# ------------------------------------------------------------------ red soul crystals
img = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
crystal(img, 8.0, 0, 14, 6, "red", tip=3)
crystal(img, 4.0, 5, 14, 4, "red", shear=-0.4)
crystal(img, 12.0, 6, 14, 4, "red", shear=0.4)
ICONS["soul_crystal"] = img

img = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
crystal(img, 8.5, 0, 15, 5, "red", shear=-0.4, tip=3)
ICONS["soul_fragment"] = img

# ------------------------------------------------------------------ amethyst (helping)
img = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
crystal(img, 8.0, 1, 14, 6, "amethyst", tip=3)
crystal(img, 4.0, 6, 14, 4, "amethyst", shear=-0.35)
crystal(img, 12.0, 5, 14, 4, "amethyst", shear=0.35)
dots(img, [(7, 7), (8, 7), (6, 8), (7, 8), (8, 8), (9, 8), (7, 9), (8, 9), (7, 10)], "6adce0") if False else None
dots(img, [(7, 6), (7, 7), (6, 7), (8, 7), (7, 8)], "6adce0")
ICONS["helping_amethyst"] = img

# ------------------------------------------------------------------ corrupted
img = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
crystal(img, 8.5, 0, 15, 5, "magenta", shear=-0.45, tip=3)
for p in [(7, 6), (8, 7), (6, 9), (7, 10), (5, 12)]:
    img.putpixel(p, hx("120a18"))
ICONS["corrupted_shard"] = img

img = base([
    "................",
    "................",
    "................",
    "................",
    "................",
    "................",
    "................",
    "...cccc...cccc..",
    "..cccccccccccc..",
    ".cccccccccccccc.",
    ".cccccccccccccc.",
    ".ccccccccccccc..",
    "..cccccccccccc..",
    "...cccccccccc...",
    "................",
    "................",
], {"c": "chitin"})
crystal(img, 9.5, 0, 10, 5, "magenta", tip=3)
crystal(img, 5.0, 3, 10, 4, "magenta", shear=-0.3)
ICONS["corrupted_crystal"] = img

icon("corrupted_chitin", [
    "................",
    "................",
    "..........ccc...",
    ".......cccccccc.",
    ".....ccccchcccc.",
    "....cccchccccc..",
    "...cccchcccMcc..",
    "..ccMchccccccc..",
    "..ccchcccchccc..",
    ".cccchcccchccc..",
    ".ccchccchcccc...",
    ".ccchcchcccc....",
    ".cchcchccc......",
    ".cccccc.........",
    "..ccc...........",
    "................",
], {"c": "chitin"}, {"h": "120a18", "M": "e46cf0"})

# ------------------------------------------------------------------ dark crystal-ish eye items
g = blank()
for y in range(16):
    for x in range(16):
        dx, dy = abs(x + 0.5 - 8), abs(y + 0.5 - 8)
        if max(dx, dy) <= 7 and dx + dy <= 10.5:
            g[y][x] = "f"
ring(g, 8, 8, 4.0, 5.1, "k")
disc(g, 8, 8, 4.0, "c")
put(g, [(7, 5), (8, 5), (6, 6), (9, 6), (6, 7), (9, 7), (6, 8), (9, 8), (6, 9), (9, 9), (7, 10), (8, 10)], "e")
put(g, [(7, 6), (8, 6), (7, 7), (8, 7), (7, 8), (8, 8), (7, 9), (8, 9)], "p")
put(g, [(7, 7)], "w")
put(g, [(7, 1), (8, 1), (7, 14), (8, 14), (1, 7), (1, 8), (14, 7), (14, 8)], "r")
icon("void_core", g, {"f": "dark", "c": ("void", "sphere")},
     {"k": "0c0a12", "e": "e6b8ff", "p": "1c0a2c", "w": "ffffff", "r": "a35ad6"})

icon("void_summoner", [
    "................",
    ".......ss.......",
    "......ssss......",
    "....s.ssss.s....",
    "....ssooooss....",
    "...soooooooos...",
    "..sooEEEEEEoos..",
    "..soEEpppEEEos..",
    "..soEEpWpEEEos..",
    "..soEEpppEEEos..",
    "..sooEEEEEEoos..",
    "...soooooooos...",
    "....ssooooss....",
    "....s.ssss.s....",
    "......ssss......",
    ".......ss.......",
], {"s": "dark", "o": ("void", "sphere")}, {"E": "e6b8ff", "p": "1c0a2c", "W": "ffffff"})

# ------------------------------------------------------------------ corruption resonator (silver ring, magenta core)
g = blank()
for y in range(16):
    for x in range(16):
        dx, dy = abs(x + 0.5 - 8), abs(y + 0.5 - 8)
        if max(dx, dy) <= 6.5 and dx + dy <= 9.5:
            g[y][x] = "f"
ring(g, 8, 8, 3.0, 4.1, "k")
disc(g, 8, 8, 3.0, "c")
put(g, [(7, 0), (8, 0), (7, 15), (8, 15), (0, 7), (0, 8), (15, 7), (15, 8)], "t")
put(g, [(7, 1), (8, 1), (7, 14), (8, 14), (1, 7), (1, 8), (14, 7), (14, 8)], "t")
put(g, [(7, 6)], "w")
icon("corruption_resonator", g, {"f": "silver", "c": ("magenta", "sphere")},
     {"k": "3a3c48", "t": "e46cf0", "w": "ffd0ff"})

# ------------------------------------------------------------------ infested stone / bait
icon("infested_stone_fragment", [
    "................",
    "................",
    "......ssss......",
    "....sssssss.....",
    "...sssssssss....",
    "..sssssBssssss..",
    "..sssssbBsssss..",
    "..ssssssbsssss..",
    ".sssMsssbssssss.",
    ".ssssssssssBsss.",
    ".ssssssssssbBss.",
    "..sssssssssssss.",
    "..ssssssssssss..",
    "....ssssssss....",
    "................",
    "................",
], {"s": "stone"}, {"B": "7034a0", "b": "1c0a2c", "M": "a35ad6"})

icon("infested_bait", [
    "................",
    "................",
    "......bbbb......",
    "....bbbbbbbb....",
    "...bbbbbbbbbb...",
    "..bbbMbbbbbbbb..",
    "..bbbbbbbbMbbb..",
    "..bbbbbbbbbbbb..",
    ".bbbbbbMbbbbbbb.",
    ".bbMbbbbbbbbbbb.",
    "..bbbbbbbbbbMb..",
    "..bbbbbbMbbbbb..",
    "...bbbbbbbbbb...",
    ".....bbbbbb.....",
    "................",
    "................",
], {"b": ("chitin", "sphere")}, {"M": "a35ad6"})

# ------------------------------------------------------------------ silver dust (vanilla dust-pile silhouette)
icon("silver_dust", [
    "................",
    "................",
    "................",
    "................",
    "................",
    ".......ss.......",
    "......ssss......",
    ".....ssssss..s..",
    "....sssWssss....",
    "...sssssssssss..",
    "..ssssssssssss..",
    ".sssssssssssssss",
    ".ssssssssssssss.",
    "..ssssssssssss..",
    "................",
    "................",
], {"s": "silver"}, {"W": "ffffff"})

icon("silver_dust_bomb", [
    "..........f.....",
    ".........fY.....",
    "........f.......",
    ".......kk.......",
    "......kkkk......",
    "......SSSS......",
    ".....bbbbbb.....",
    "...bbbbbbbbbb...",
    "..bbbWbbbbbbbb..",
    "..bbbbbbbbbbbb..",
    ".bbbbbbbbbbbbbb.",
    ".bbbbbbbbbbbbbb.",
    "..bbbbbbbbbbbb..",
    "..bbbbbbbbbbbb..",
    "...bbbbbbbbbb...",
    ".....bbbbbb.....",
], {"b": ("dark", "sphere")}, {"f": "896727", "Y": "fdf55f", "k": "3a3448", "S": "cfd4e0", "W": "cfd4e0"})

icon("silver_flare", [
    "................",
    "...........gg...",
    "..........gGGg..",
    ".........gGWGg..",
    ".........gGGGg..",
    "..........gGg...",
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
], {}, {"g": "6c7080", "G": "c8b4ff", "W": "ffffff", "s": "a0a6b6", "k": "3a3c48"})

# ------------------------------------------------------------------ balance catalyst (gold ornament + gems)
icon("balance_catalyst", [
    "................",
    ".......oo.......",
    "......oYyo......",
    "......oyOo......",
    ".......oo.......",
    "..oo..oYyo..oo..",
    ".oYyooyTTyooYyo.",
    ".oyOooyTtOooyOo.",
    "..oo..oyOo..oo..",
    ".......oo.......",
    "......oyyo......",
    "......oyOo......",
    ".......oo.......",
    "......oYyo......",
    ".....oyyyOo.....",
    "......oooo......",
], {}, {"o": "8a5a06", "O": "c2810e", "y": "e9b115", "Y": "fdf55f", "T": "6fd8c8", "t": "1b7478"})

icon("awakened_celestial_crystal", [
    "................",
    ".......OO.......",
    "......OWLO......",
    ".....OWLLMO.....",
    "....OWLLLMDO....",
    "...OLLLLMMDDO...",
    "...OLLLMMMDDO...",
    "....OLLMMDDO....",
    ".....OLMMDO.....",
    "..gg..OMDO..gg..",
    "..ggg..OO..ggg..",
    "...gggggggggg...",
    "....gggYYggg....",
    ".....gggggg.....",
    "................",
    "................",
], {"g": "gold"}, {"O": "163a64", "W": "ffffff", "L": "9adcff", "M": "58a8e6", "D": "2f6fae", "Y": "fff7a8"})
