"""Pixel-art sprites for the Living / Voidbound / Sith / slime-core items (16 texels per block).

Used by tools/item_art/build_set_items.py. A sprite is a list of equal-length strings, '.' is
transparent; letters resolve through a set palette (letter -> (rgb, extrusion depth in px)).
The 16x16 tools and weapons are hand-finished grids (HAND); shields, scythes and talismans are drawn
with the small Grid helper. Every set keeps vanilla proportions and grip but its own silhouette.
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

SITH_POLE = {"k": (14, 8, 10), "w": (34, 20, 24), "W": (56, 32, 36), "h": (86, 52, 54)}
SITH_BLADE = {"o": (40, 4, 10), "c": (104, 12, 22), "C": (160, 24, 34), "s": (214, 60, 56),
              "S": (255, 150, 130)}
SITH_METAL = {"g": (66, 62, 72), "G": (150, 144, 158)}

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
LIVING = pal(BARK, MOSS, LEAF, GREEN_CRYSTAL, depth={**HEAD2, "S": 3, "C": 3, "c": 3, "o": 2})
VOIDB = pal(OBSIDIAN, VOID_SHARD, VOID_GLOW, depth={**HEAD2, "G": 3, "S": 3})
SITH = pal(SITH_POLE, SITH_BLADE, SITH_METAL, depth=HEAD2)
SWORD_VOID = pal(OBSIDIAN, VOID_SHARD, VOID_GLOW)
SWORD_NETHERITE = pal(NETHERITE, STICK, SLIME_CORE)
SWORD_SLIME = pal(SLIME, GOLD, STICK, SLIME_CORE)


# ------------------------------------------------------------------ drawing helpers
class Grid:
    def __init__(self, n=16):
        self.n = n
        self.g = [["."] * n for _ in range(n)]

    def set(self, x, y, ch):
        if 0 <= x < self.n and 0 <= y < self.n:
            self.g[y][x] = ch

    def get(self, x, y):
        return self.g[y][x] if 0 <= x < self.n and 0 <= y < self.n else "."

    def put(self, pts, ch):
        for x, y in pts:
            self.set(x, y, ch)

    def rows(self):
        return ["".join(r) for r in self.g]

    def fill(self, inside, shade):
        """inside(x+0.5, y+0.5) -> bool, shade(x, y, edge) -> letter."""
        mask = {(x, y) for y in range(self.n) for x in range(self.n) if inside(x + 0.5, y + 0.5)}
        for (x, y) in mask:
            edge = any((x + dx, y + dy) not in mask for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)))
            ch = shade(x, y, edge)
            if ch:
                self.set(x, y, ch)
        return mask


def touch(gr, edits):
    for x, y, ch in edits:
        gr.set(x, y, ch)
    return gr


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


# ------------------------------------------------------------------ shields (front 12x22, back 12x22)
def living_shield_front():
    gr = Grid(22)
    rows = []
    for y in range(22):
        r = []
        for x in range(12):
            border = x in (0, 11) or y in (0, 21)
            inner = x in (1, 10) or y in (1, 20)
            if border:
                ch = "k"
            elif inner:  # twisted root rim
                ch = "h" if (x + y) % 3 == 0 else ("W" if (x + y) % 3 == 1 else "w")
            else:  # dark bark field with a leaf-vein fan from the crystal
                ch = "w" if (x + 2 * y) % 7 else "W"
            r.append(ch)
        rows.append(r)
    gr = Grid(22)
    for y in range(22):
        for x in range(12):
            gr.g[y][x] = rows[y][x]
    # leaf veins radiating from the crystal
    for (x0, y0) in ((2, 3), (9, 3), (2, 18), (9, 18), (5, 2), (6, 19)):
        steps = 6
        for i in range(steps):
            t = i / steps
            gr.set(round(x0 + (5.5 - x0) * t), round(y0 + (10.5 - y0) * t), "l")
    # crystal diamond
    for y in range(7, 15):
        for x in range(2, 10):
            d = abs(x - 5.5) + abs(y - 10.5)
            if d <= 3.0:
                gr.set(x, y, "o")
            if d <= 2.0:
                gr.set(x, y, "S" if (x - 5.5) + (y - 10.5) < -1 else ("C" if (x - 5.5) + (y - 10.5) < 1 else "c"))
    # moss tufts and leaves on the root rim
    touch(gr, [(1, 1, "L"), (2, 1, "f"), (1, 2, "l"), (10, 1, "L"), (9, 1, "f"), (10, 2, "l"),
               (1, 20, "M"), (2, 20, "M"), (1, 19, "m"), (3, 20, "m"), (10, 20, "M"), (9, 20, "m"), (10, 19, "M"),
               (0, 7, "M"), (11, 13, "M"), (0, 14, "m"), (11, 6, "m")])
    return [r[:12] for r in gr.rows()]


def voidbound_shield_front():
    gr = Grid(22)
    for y in range(22):
        for x in range(12):
            if x in (0, 11) or y in (0, 21):
                ch = "k"
            elif x in (1, 10) or y in (1, 20):  # obsidian shard rim: angular light/dark facets
                ch = "s" if (x + y) % 4 == 0 else ("C" if (x + y) % 4 in (1, 3) else "c")
            else:
                ch = "W" if (x + y) % 6 == 0 and 3 < y < 18 else "w"
            gr.g[y][x] = ch
    # magenta cracks radiating from the eye
    for pts in (((5, 3), (5, 4), (6, 5), (5, 6)), ((6, 18), (6, 17), (5, 16), (6, 15))):
        for x, y in pts:
            gr.set(x, y, "g")
    # the void eye
    for y in range(7, 15):
        for x in range(1, 11):
            dx, dy = (x - 5.5) / 3.6, (y - 10.5) / 2.6
            if dx * dx + dy * dy <= 1.0:
                gr.set(x, y, "o")
            if dx * dx + dy * dy <= 0.55:
                gr.set(x, y, "C")
    touch(gr, [(5, 10, "G"), (6, 10, "G"), (5, 11, "G"), (6, 11, "g"), (5, 9, "S")])
    # shard teeth on the corners of the rim
    touch(gr, [(1, 1, "S"), (10, 1, "S"), (1, 20, "g"), (10, 20, "g")])
    return [r[:12] for r in gr.rows()]


def shield_back(rim="k", a="w", b="W"):
    rows = []
    for y in range(22):
        if y in (0, 21):
            rows.append(rim * 12)
        else:
            rows.append(rim + "".join(a if x % 4 == 0 else b for x in range(1, 11)) + rim)
    return rows


SHIELD_RAISED = {"living": set("oCcSkLlfMm"), "void": set("ocCsSgGk")}


# ------------------------------------------------------------------ 24x24 scythes (GeckoLib)
def scythe_base(notched=True):
    n = 24
    gr = Grid(n)
    for y in range(4, 22):
        m = 23 - y
        for x, ch in ((m - 1, "w"), (m, "h" if y % 2 else "W"), (m + 1, "k")):
            gr.set(x, y, ch)
    gr.set(19, 3, "k")
    gr.set(20, 3, "k")
    spans = {1: (7, 10), 2: (5, 9), 3: (4, 7), 4: (3, 6), 5: (3, 6), 6: (2, 6), 7: (2, 5), 8: (2, 5),
             9: (1, 5), 10: (1, 5), 11: (1, 5), 12: (1, 5), 13: (1, 5), 14: (1, 5), 15: (1, 6), 16: (2, 6)}
    for x, (t, b) in spans.items():
        for y in range(t, b + 1):
            ch = "o" if y == t else ("S" if y == b else ("s" if y == b - 1 else ("c" if y == t + 1 else "C")))
            gr.set(x, y, ch)
    gr.set(0, 10, "S")
    gr.set(0, 9, "o")
    if notched:  # notched spine: three bites out of the top edge
        for x in (6, 10, 13):
            t = spans[x][0]
            gr.set(x, t, ".")
            gr.set(x, t + 1, "o")
    # socket ring + pommel
    touch(gr, [(17, 3, "g"), (17, 4, "G"), (17, 5, "g"), (17, 6, "g"), (18, 4, "g"), (18, 5, "G"), (18, 3, "g"),
               (16, 6, "g"), (16, 7, "o")])
    touch(gr, [(1, 22, "g"), (2, 22, "G"), (0, 22, "g"), (1, 23, "g"), (0, 23, "k"), (2, 21, "g"), (1, 21, "k")])
    return gr


def sith_scythe():
    gr = scythe_base(notched=True)
    # crimson ring on the pole + barb on the blade root
    touch(gr, [(13, 9, "C"), (14, 9, "c"), (12, 10, "C"), (19, 2, "o"), (20, 2, "C"), (21, 1, "s"), (21, 2, "o")])
    return gr.rows()


def living_scythe():
    gr = scythe_base(notched=False)
    gr.g = [[{"g": "m", "G": "M"}.get(ch, ch) for ch in row] for row in gr.g]
    touch(gr, [(11, 12, "M"), (10, 12, "m"), (6, 17, "M"), (5, 17, "m"), (17, 8, "l"), (18, 8, "L"), (18, 9, "l"),
               (17, 3, "M"), (17, 4, "M"), (17, 5, "m"), (17, 6, "m"), (18, 4, "m"), (18, 5, "M"), (18, 3, "m"),
               (16, 6, "m"), (2, 22, "C"), (1, 22, "c"), (0, 22, "c"), (1, 23, "o"), (10, 3, "S")])
    return gr.rows()


def voidbound_scythe():
    gr = scythe_base(notched=True)
    touch(gr, [(11, 12, "g"), (6, 17, "g"), (2, 22, "G"), (9, 4, "G"), (12, 4, "G"), (15, 5, "G")])
    return gr.rows()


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
