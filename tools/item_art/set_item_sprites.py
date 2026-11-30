"""Pixel-art sprites for the Living / Voidbound / Sith / slime-core items (16 texels per block).

Used by tools/item_art/build_set_items.py. A sprite is a list of equal-length strings, '.' is
transparent; letters resolve through a set palette (letter -> (rgb, extrusion depth in px)).
The 16x16 tools and weapons are hand-finished grids (HAND); talismans are drawn procedurally. Every set keeps vanilla proportions and grip but its own silhouette.
"""
from __future__ import annotations

import math

# ------------------------------------------------------------------ palettes (2-4 tones per material)
BARK = {"k": (38, 27, 17), "w": (72, 50, 28), "W": (104, 73, 40), "h": (140, 102, 58)}
MOSS = {"m": (54, 92, 28), "M": (104, 150, 44)}
LEAF = {"e": (18, 58, 24), "l": (38, 106, 36), "L": (74, 156, 50), "f": (142, 206, 84)}
GREEN_CRYSTAL = {"o": (10, 52, 32), "c": (24, 110, 62), "C": (52, 178, 96), "s": (120, 230, 150),
                 "S": (204, 255, 216)}

OBSIDIAN = {"k": (11, 6, 18), "w": (29, 18, 44), "W": (50, 32, 76), "h": (82, 56, 116)}
VOID_SHARD = {"o": (15, 6, 26), "c": (46, 20, 78), "C": (86, 40, 138), "s": (140, 84, 204)}
VOID_GLOW = {"g": (196, 44, 184), "G": (255, 124, 238), "S": (255, 220, 252)}


GOLD = {"D": (142, 84, 10), "d": (218, 160, 36), "Y": (250, 222, 72), "y": (255, 255, 181)}
SLIME = {"o": (16, 64, 20), "c": (46, 128, 40), "C": (92, 192, 70), "s": (150, 232, 112), "S": (220, 255, 196)}
SLIME_CORE = {"v": (96, 204, 58), "V": (186, 255, 124)}
NETHERITE = {"o": (35, 16, 18), "c": (50, 39, 39), "C": (81, 68, 78), "s": (112, 103, 112), "S": (134, 123, 134),
             "n": (66, 44, 52)}
STICK = {"k": (40, 30, 11), "w": (73, 54, 21), "W": (104, 78, 30), "h": (137, 103, 39)}
TALISMAN_CORD = {"L": (80, 160, 52), "l": (36, 100, 34)}


def pal(*parts, depth=None, default=1):
    out = {}
    for p in parts:
        out.update(p)
    depth = depth or {}
    return {k: (v, depth.get(k, default)) for k, v in out.items()}


HEAD2 = {k: 2 for k in "eflLocCsSgGDdYyvVn"}
LIVING = pal(BARK, MOSS, LEAF, GREEN_CRYSTAL, depth={**HEAD2, "S": 3, "C": 3, "c": 3, "o": 2, "f": 3, "M": 2})
VOIDB = pal(OBSIDIAN, VOID_SHARD, VOID_GLOW, depth={**HEAD2, "G": 3, "S": 3, "s": 3})
SWORD_VOID = pal(OBSIDIAN, VOID_SHARD, VOID_GLOW)
SWORD_NETHERITE = pal(NETHERITE, STICK, SLIME_CORE)
SWORD_SLIME = pal(SLIME, GOLD, STICK, SLIME_CORE)


# ------------------------------------------------------------------ hand-finished 16x16 sprites
# Living: leaf blades with a vein, root-wrapped handles with moss tufts, living crystal sockets.
# Voidbound: angular obsidian shards, jagged magenta edge, a void eye, one rune + shard pommel.
HAND = {
    "living_axe": [
        "................",
        "..eee...........",
        ".effLee.........",
        ".efffLLe........",
        ".eflfLLLe..lL...",
        "..eflLLLLe.Lll..",
        "..eLflLLLLewWk..",
        "...eLlllooSCk...",
        "....eeLLowhk....",
        ".....eeewWk.....",
        ".......khk......",
        ".....MwWk.......",
        ".....wWk........",
        "....khkM........",
        "...whk..........",
        "...kk...........",
    ],
    "living_pickaxe": [
        "................",
        ".oS.............",
        ".oCCkwwwk.......",
        "..ockWWhWWk.....",
        "....k...kwWoSk..",
        "...........oCWk.",
        "..........wWkhWk",
        ".........whk.kWk",
        "........wWk...Wk",
        "......Mkhk....hk",
        "......wWk.....Wk",
        ".....wWk......wk",
        "....khkM.....oCo",
        "...whk.......oSo",
        "...kk.........o.",
        "................",
    ],
    "living_shovel": [
        "............eee.",
        "...........eflLe",
        "..........efflLe",
        ".........efflLLe",
        ".........eflLLe.",
        "........efLlLe..",
        "........eoSCe...",
        ".........oCc....",
        "........wWk.....",
        ".......khk......",
        ".....MwWk.......",
        ".....wWk........",
        "....khkM........",
        "...whk..........",
        "...kk...........",
        "................",
    ],
    "living_hoe": [
        "................",
        "......eeeee.lL..",
        "....eefffLLe.l..",
        "...efLLeeeoSCk..",
        "..efLe....oCWk..",
        "..eLe....whk....",
        ".efe....wWk.....",
        ".ee....khk......",
        ".e....wWk.......",
        ".....wWk........",
        "....khk.........",
        "...MwWk.........",
        "...wWk..........",
        "..khkM..........",
        "..whk...........",
        "..kk............",
    ],
    "true_living_axe": [
        "...........lf...",
        "..eee.......L...",
        ".efffe....oSCo..",
        "effffLe...oCco..",
        "efflfLLe.eewWkee",
        "eLfflLLLeLwhkLLe",
        "eLLflLLLLwWkLlLe",
        ".eLLllLLwhkLLlLe",
        "..eeLLlwWkeeLLe.",
        "....eeekhkM.ee..",
        ".......wWk......",
        "......khk.......",
        ".....wWk........",
        "....whkM........",
        "...whk..........",
        "...kk...........",
    ],
    "voidbound_axe": [
        "......oo........",
        "....oosCo.......",
        "..GosssCco......",
        "...gsCoGoCo.....",
        "..GosCCCCcco.wk.",
        "...gsCCCCcccwWk.",
        "..GoscCCcccwWk..",
        "...goocccowWk...",
        "......ooowhk....",
        "........wgk.....",
        ".......wWk......",
        "......whk.......",
        ".....wWk........",
        "....wWk.........",
        "...whk..........",
        "..ogk...........",
    ],
    "voidbound_pickaxe": [
        "................",
        ".Go.............",
        "..ossssCCooo....",
        "..gocccCCCoGGo..",
        "...oooooooooGso.",
        "...........ooCso",
        "..........wWkCso",
        ".........whk.cCo",
        "........wgk..cCo",
        ".......wWk...cCo",
        "......whk....oCo",
        ".....wWk.....gCo",
        "....wWk.......G.",
        "...whk..........",
        "..ogk...........",
        "................",
    ],
    "voidbound_shovel": [
        "............Go..",
        "..........oosCo.",
        ".........GssCCco",
        "..........sCoGoo",
        ".........gsCCCco",
        "........GosCCcco",
        ".........goccco.",
        "........wWoooo..",
        ".......whk......",
        "......wgk.......",
        ".....wWk........",
        "....whk.........",
        "...wWk..........",
        "..whk...........",
        "..ogk...........",
        "................",
    ],
    "voidbound_hoe": [
        "................",
        "...ooooooooo....",
        "..GssssCCoGoo...",
        "..gocccccooCwk..",
        "..Goo......whk..",
        "..go......wWk...",
        "..G......wgk....",
        ".........whk....",
        "........wWk.....",
        ".......whk......",
        "......wWk.......",
        ".....wWk........",
        "....whk.........",
        "...wWk..........",
        "..whk...........",
        "..ogk...........",
    ],
    "void_slime_core_sword": [
        ".............kkk",
        "............khhk",
        "...........khGWk",
        "..........khgWk.",
        ".........khgWk..",
        "........khgWk...",
        "..kk...khgWk....",
        "..kWk.khgWk.....",
        "...kWkSGWk......",
        "...kWGGgk.......",
        "....kgkk........",
        "...wWkWWk.......",
        "..whk.kWWk......",
        "kkWk....kk......",
        "kGk.............",
        "kkk.............",
    ],
    "true_void_sword": [
        "...........oooSo",
        ".........ossGCco",
        ".........osGCco.",
        ".......ossGCco..",
        ".......osGCco...",
        "go...ossGCco....",
        "oso..osGCco.....",
        ".osCosGCco......",
        "..osCGCco.......",
        "..oooGco........",
        "...oSGo.........",
        "...WkoCo........",
        "..hk...cC.......",
        "oWk....oco......",
        "oGo.....oco.....",
        "ogo......og.....",
    ],
    "netherite_slime_core_sword": [
        ".............ooo",
        "............oSSo",
        "...........oSvCo",
        "..........oSvCo.",
        ".........oSvCo..",
        "........oSvCo...",
        "..nn...oSvCo....",
        "..nsn.oSvCo.....",
        "...nsnSVCo......",
        "...nsVVvo.......",
        "....nvnn........",
        "...wWnsso.......",
        "..whk.nssn......",
        "nnWk....nn......",
        "nVo.............",
        "ooo.............",
    ],
    "schleimkern_schwert": [
        ".............ooo",
        "............osSo",
        "...........osCSo",
        "..........osSco.",
        ".........osCco..",
        "........oSCco...",
        "..DD...osCco....",
        "..DYD.osSco.....",
        "...DYDsCco......",
        "...DYVvDo.......",
        "....DdDD........",
        "...wWDYdD.......",
        "..whk.DYdD......",
        "ooWk....DD......",
        "oVo.............",
        "ooo.............",
    ],
}


def living_axe():
    return list(HAND["living_axe"])


def living_pickaxe():
    return list(HAND["living_pickaxe"])


def living_shovel():
    return list(HAND["living_shovel"])


def living_hoe():
    return list(HAND["living_hoe"])


def true_living_axe():
    return list(HAND["true_living_axe"])


def voidbound_axe():
    return list(HAND["voidbound_axe"])


def voidbound_pickaxe():
    return list(HAND["voidbound_pickaxe"])


def voidbound_shovel():
    return list(HAND["voidbound_shovel"])


def voidbound_hoe():
    return list(HAND["voidbound_hoe"])


def void_slime_core_sword():
    return list(HAND["void_slime_core_sword"])


def true_void_sword():
    return list(HAND["true_void_sword"])


def netherite_slime_core_sword():
    return list(HAND["netherite_slime_core_sword"])


def schleimkern_schwert():
    return list(HAND["schleimkern_schwert"])


# ------------------------------------------------------------------ 16x16 talismans (GeckoLib)
def talisman(kind):
    n = 16
    g = [["."] * n for _ in range(n)]
    cx, cy = 7.5, 9.5
    for y in range(n):
        for x in range(n):
            dx, dy = x - cx, y - cy
            if kind == "void":
                inside = abs(dx) / 5.6 + abs(dy) / 6.2 <= 1.0
                inner = abs(dx) / 3.9 + abs(dy) / 4.5 <= 1.0
            elif kind == "celestial":
                r = math.hypot(dx, dy)
                ang = math.atan2(dy, dx)
                inside = r <= 4.3 + 1.6 * max(0.0, math.cos(4 * ang)) ** 6
                inner = r <= 3.3
            else:
                r = math.hypot(dx, dy)
                inside = r <= 5.6
                inner = r <= 4.1
            gem = abs(dx) + abs(dy) <= 2.0
            if y < 3 or not inside:
                continue
            light = -(dx + dy)
            if gem:
                ch = "S" if (dx + dy) <= -1.5 else ("s" if dx + dy < 0 else ("C" if dx + dy < 1.5 else "c"))
            elif not inner:
                ch = "h" if light > 2.5 else ("W" if light > -2.5 else "w")
            else:
                ch = "W" if light > 0 else "w"
            g[y][x] = ch
    for y in range(n):
        for x in range(n):
            if g[y][x] != "." and any(not (0 <= y + dy < n and 0 <= x + dx < n) or g[y + dy][x + dx] == "."
                                      for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                g[y][x] = "k"
    for y in range(n):
        for x in range(n):
            if abs(x - cx) + abs(y - cy) == 3.0 and g[y][x] not in ".k":
                g[y][x] = "o"
    for y, x in ((0, 6), (0, 7), (0, 8), (0, 9), (1, 5), (1, 10), (2, 5), (2, 10), (3, 6), (3, 9), (3, 7), (3, 8)):
        g[y][x] = "L"
    for y, x in ((1, 6), (1, 9)):
        g[y][x] = "l"
    if kind == "living":
        for y, x, ch in ((5, 3, "M"), (6, 3, "m"), (5, 4, "m"), (13, 11, "M"), (13, 10, "m"), (12, 12, "m"),
                         (6, 11, "l"), (5, 12, "L"), (5, 11, "L")):
            g[y][x] = ch
    return ["".join(r) for r in g]


_TAL_DEPTH = {"S": 3, "s": 3, "C": 3, "c": 3, "o": 2, "w": 2, "W": 2, "h": 2, "k": 2, "m": 2, "M": 2}
LIVING_TALISMAN_PAL = pal(BARK, MOSS, {"o": (10, 52, 32), "c": (24, 110, 62), "C": (52, 178, 96),
                                       "s": (120, 230, 150), "S": (204, 255, 216)}, TALISMAN_CORD, depth=_TAL_DEPTH)
VOID_TALISMAN_PAL = pal(OBSIDIAN, {"o": (15, 6, 26), "c": (188, 40, 178), "C": (255, 116, 236),
                                   "s": (255, 170, 246), "S": (255, 232, 252)},
                        {"L": (50, 32, 76), "l": (29, 18, 44)}, depth=_TAL_DEPTH)
CELESTIAL_TALISMAN_PAL = pal({"k": (120, 70, 6), "w": (218, 160, 36), "W": (250, 222, 72), "h": (255, 255, 181)},
                             {"o": (22, 62, 130), "c": (46, 140, 220), "C": (120, 216, 255), "s": (190, 240, 255),
                              "S": (240, 255, 255)},
                             {"L": (250, 222, 72), "l": (218, 160, 36)}, depth=_TAL_DEPTH)
GLOW_LETTERS_TALISMAN = set("cCsS")
