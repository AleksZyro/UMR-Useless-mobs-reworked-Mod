import math
from PIL import Image
from px import render, MATS, hx
from icons_slime import blank, to_grid, disc, ring, put, stroke, curve

ICONS = {}


def icon(name, grid, mats, pal=None):
    if isinstance(grid[0], list):
        grid = to_grid(grid)
    ICONS[name] = render(grid, mats, pal or {})
    return ICONS[name]


icon("helping_soul", [
    "................",
    "......gggg......",
    "....gggggggg....",
    "...gggddddggg...",
    "...ggddSdddgg...",
    "..ggdddSSdddgg..",
    "..ggddSSWSddgg..",
    "..ggddSWWSddgg..",
    "..ggddSSSSddgg..",
    "..ggdddSSdddgg..",
    "...ggddddddgg...",
    "...gggddddggg...",
    "....gggggggg....",
    "......gggg......",
    ".......gg.......",
    "......gYYg......",
], {"g": "gold"}, {"d": "0e1a2c", "S": "2ea6b0", "W": "d0ffff", "Y": "fdf55f"})


def book(name, cover, corner, corner_hi, emblem):
    rows = [
        "................",
        "..GgbbbbbbbbG...",
        "..gbbbbbbbbbgp..",
        "..sbbbbbbbbbbp..",
        "..sbbbbbbbbbbp..",
        "..sbbbb12bbbbp..",
        "..sbbb1223bbbp..",
        "..sbb124423bbp..",
        "..sbbb1223bbbp..",
        "..sbbbb12bbbbp..",
        "..sbbbbbbbbbbp..",
        "..sbbbbbbbbbbp..",
        "..gbbbbbbbbbgp..",
        "..GgbbbbbbbbGP..",
        "...PPPPPPPPPPP..",
        "................",
    ]
    pal = {"G": corner_hi, "g": corner, "s": "%02x%02x%02x" % MATS[cover].t[0][:3], "p": "e0e0e0", "P": "999999"}
    pal.update(emblem)
    return icon(name, rows, {"b": cover}, pal)


book("lore_tome", "leather", "c2810e", "fdf55f", {"1": "45206a", "2": "7034a0", "3": "45206a", "4": "e6b8ff"})
book("soul_codex", "crimson", "4d494d", "737173", {"1": "fdf55f", "2": "e44646", "3": "b41e2c", "4": "1a0208"})

icon("soul_container", [
    "................",
    "......gggg......",
    "......GGGG......",
    ".......cc.......",
    ".......cc.......",
    "......crrc......",
    ".....crrrrc.....",
    "....crrWrrrc....",
    "...crrWrrrrrc...",
    "...crrrrrrrrc...",
    "...crrrrrrrrc...",
    "...crrrrrrrrc...",
    "....crrrrrrc....",
    ".....cccccc.....",
    "................",
    "................",
], {"r": ("red", "sphere")}, {"g": "e9b115", "G": "8a5a06", "c": "3a3448", "W": "ff9c8c"})

TEMPLATE = [
    "................",
    "...pppppppppp...",
    "..pppppppppppp..",
    "..pppppppppppp..",
    "..pppppppppppp..",
    "..pppppppppppp..",
    "..pppppppppppp..",
    "..pppppppppppp..",
    "..pppppppppppp..",
    "..pppppppppppp..",
    "..pppppppppppp..",
    "..pppppppppppp..",
    "..pppppppppppp..",
    "...pppppppppppp.",
    "....pppppppppp..",
    "................",
]
HEART = [
    ".HH.HH.",
    "HhHHHHH",
    "HhHHHHH",
    "HHHHHHH",
    ".HHHHH.",
    "..HHH..",
    "...H...",
]
DIAMOND = [
    "...g...",
    "..gGg..",
    ".gGPgg.",
    "gGPPPgg",
    ".ggPgg.",
    "..ggg..",
    "...g...",
]


def template(name, plate, motif, pal):
    g = [list(r) for r in TEMPLATE]
    for dy, r in enumerate(motif):
        for dx, ch in enumerate(r):
            if ch != ".":
                g[4 + dy][4 + dx + 1] = ch
    return icon(name, g, {"p": plate}, pal)


template("celestial_vitality_template", "cel_white", HEART, {"H": "2f6fae", "h": "9adcff"})
template("void_vitality_template", "darkcr", HEART, {"H": "b62cc4", "h": "ffd0ff"})
template("balance_upgrade_template", "dark", DIAMOND, {"g": "c2810e", "G": "fdf55f", "P": "a35ad6"})

icon("living_tissue", [
    "................",
    "................",
    ".......ll.......",
    "....llllll.ll...",
    "...lllllllllll..",
    "..llllvlllllll..",
    "..lllllvvlllll..",
    ".llllllllvllAl..",
    ".lllvllllllAal..",
    ".llllvvllllllll.",
    "..lllllvllllll..",
    "..llllllllllll..",
    "...llll.lllll...",
    "....ll....ll....",
    "................",
    "................",
], {"l": "leaf"}, {"v": "2f5e1a", "A": "fca83a", "a": "b8300c"})

icon("living_core", [
    "................",
    "...rr......rr...",
    "..r.rr....rr.r..",
    "...rrrr..rrrr...",
    "..rrrkkkkkkrrr..",
    ".rrrkEEEEEEkrrr.",
    "..rkEeHEEEEEkr..",
    "..rkEHEEEEEEkr..",
    "..rkEEEEEEEdkr..",
    "...rkEEEEEdkr...",
    "....rkEEEdkr....",
    ".....rkEdkr.....",
    "......rkkr......",
    ".......rr.......",
    "................",
    "................",
], {"r": "bark"}, {"k": "17320e", "E": "4b8a28", "e": "b8ec7a", "H": "dbffeb", "d": "2f5e1a"})
