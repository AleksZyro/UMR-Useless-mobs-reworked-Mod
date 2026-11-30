"""Balance and Celestial tools (axe, pickaxe, shovel, hoe), 16x16 texels, vanilla handheld layout.

Heads are drawn as masks in a frame rotated along the handle (a = along the handle towards the head, b = across
it, positive to the upper left) and shaded like Mojang items (lit top-left rim, dark bottom-right outline),
then finished by hand. Every pixel has a relief depth: handle 1, head 2, hub / socket / gems 3.

Handle: vanilla staircase, row y covers x = 15-y (mid), 16-y (light), 17-y (dark); hub at the handle top.
"""
from __future__ import annotations

import math

N = 16
R2 = math.sqrt(2)


class Sprite:
    def __init__(self):
        self.ch = {}
        self.d = {}

    def set(self, x, y, ch, d):
        if 0 <= x < N and 0 <= y < N:
            self.ch[(x, y)] = ch
            self.d[(x, y)] = d

    def rows(self):
        return ["".join(self.ch.get((x, y), ".") for x in range(N)) for y in range(N)]

    def depth(self):
        return [[self.d.get((x, y), 0) for x in range(N)] for y in range(N)]


def frame(hub):
    hx, hy = hub

    def f(x, y):
        dx, dy = x + 0.5 - hx, y + 0.5 - hy
        return (dx - dy) / R2, (-dx - dy) / R2
    return f


def mask(pred):
    return {(x, y) for y in range(N) for x in range(N) if pred(x, y)}


def shade(sp, m, ramp, depth):
    """ramp = (outline, highlight, light, mid, shadow): lit rim top-left, dark outline bottom-right."""
    out, hi, li, mid, sh = ramp
    for (x, y) in m:
        up, lf = (x, y - 1) not in m, (x - 1, y) not in m
        dn, rt = (x, y + 1) not in m, (x + 1, y) not in m
        if dn or rt:
            c = out if (dn and rt) or not (up or lf) else sh
        elif up and lf:
            c = hi
        elif up or lf:
            c = li
        elif (x + 1, y + 1) not in m:
            c = sh
        else:
            c = mid
        sp.set(x, y, c, depth)


def handle(sp, top, body, bottom=14, wraps=(), wrap=None, split=None, body2=None):
    """Staircase handle from row `top` to `bottom`; rows in `wraps` use the wrap ramp; rows >= split use body2."""
    for y in range(top, bottom + 1):
        cols = body
        if split is not None and y >= split:
            cols = body2
        if y in wraps:
            cols = wrap
        for i, ch in enumerate(cols):
            sp.set(15 - y + i, y, ch, 1)


def put(sp, pts, ch, d):
    for (x, y) in pts:
        sp.set(x, y, ch, d)


# ----------------------------------------------------------------------------- palettes
def _h(s):
    s = s.lstrip("#")
    return tuple(int(s[i:i + 2], 16) for i in (0, 2, 4))


GOLD = ("T", "H", "L", "G", "S")         # outline, highlight, light, mid, shadow
IVORY = ("E", "C", "C", "B", "A")
ONYX = ("e", "c", "b", "a", "e")
CRYSTAL = ("O", "h", "l", "m", "s")

PAL = {
    "balance": {"T": "#7a520e", "H": "#fdff76", "L": "#f6d23c", "G": "#e9b115", "S": "#c0860e", "U": "#3f2e0e",
                "E": "#8d8a7d", "C": "#fbfaf3", "B": "#e2e0d6", "A": "#c4c1b4",
                "e": "#141219", "c": "#6a6578", "b": "#423e4c", "a": "#2b2833",
                "Y": "#fbfaf3", "Z": "#141219", "Q": "#fdff76", "R": "#e9b115", "r": "#c0860e"},
    "celestial": {"T": "#7a520e", "H": "#fdff76", "L": "#f6d23c", "G": "#e9b115", "S": "#c0860e", "U": "#3f2e0e",
                  "E": "#9a937a", "C": "#ffffff", "B": "#f0ede2", "A": "#d6d0b8",
                  "O": "#173f78", "h": "#effcff", "l": "#a6e4ff", "m": "#62c0f4", "s": "#3d93dc",
                  "Y": "#ffffff", "Z": "#fdff76", "Q": "#fdff76", "R": "#e9b115", "r": "#c0860e"},
}
PAL = {k: {c: _h(v) for c, v in p.items()} for k, p in PAL.items()}

BAL_UPPER = ("B", "C", "E")   # ivory haft above the collar
BAL_LOWER = ("b", "c", "e")   # onyx haft below
BAL_WRAP = ("G", "H", "T")
CEL_BODY = ("B", "C", "E")
CEL_WRAP = ("G", "H", "T")


def bal_handle(sp, top):
    handle(sp, top, BAL_UPPER, split=10, body2=BAL_LOWER, wraps=(9,), wrap=BAL_WRAP)
    put(sp, [(1, 15), (0, 14)], "T", 2)
    put(sp, [(2, 15)], "G", 2)
    put(sp, [(0, 15)], "U", 2)


def cel_handle(sp, top):
    handle(sp, top, CEL_BODY, wraps=(top + 2, 11), wrap=CEL_WRAP)
    put(sp, [(1, 15), (0, 14)], "s", 2)
    put(sp, [(0, 15)], "O", 2)
    put(sp, [(2, 15)], "l", 2)


def yinyang_gem(sp, x, y):
    """2x2 yin-yang stud (white upper-left, black lower-right), 3 px proud."""
    put(sp, [(x, y)], "Y", 3)
    put(sp, [(x + 1, y + 1)], "Z", 3)
    put(sp, [(x + 1, y)], "Z", 3)
    put(sp, [(x, y + 1)], "Y", 3)


def star_gem(sp, x, y):
    put(sp, [(x, y - 1), (x - 1, y), (x + 1, y), (x, y + 1)], "L", 3)
    put(sp, [(x, y)], "Y", 3)


# ----------------------------------------------------------------------------- hand-drawn heads
# Grid letters are palette letters; depth: handle 1, head 2, letters in RAISED 3. '.' keeps what is below.
RAISED = set("QRrYZX")
MIRROR_BAL = {"E": "e", "C": "c", "B": "b", "A": "a", "H": "G", "L": "G", "G": "S", "S": "S", "T": "T",
              "Q": "R", "R": "r", "r": "r", "Y": "Z", "Z": "Y", "U": "U"}
MIRROR_CEL = {"h": "l", "l": "m", "m": "s", "s": "s", "O": "O", "H": "G", "L": "G", "G": "S", "S": "S",
              "T": "T", "Q": "R", "R": "r", "r": "r", "Y": "Y", "U": "U"}


def draw(sp, grid):
    for y, row in enumerate(grid):
        assert len(row) == N, (row, len(row))
        for x, ch in enumerate(row):
            if ch != ".":
                sp.set(x, y, ch, 3 if ch in RAISED else 2)


def mirror_head(sp, mapping, rows):
    """Copy head pixels of `rows` through the handle axis x + y = 15 (pixel (x, y) -> (15 - y, 15 - x))."""
    for (x, y), ch in list(sp.ch.items()):
        if y in rows and sp.d[(x, y)] >= 2:
            mx, my = 15 - y, 15 - x
            if (mx, my) not in sp.ch or sp.d[(mx, my)] < 2:
                sp.set(mx, my, mapping.get(ch, ch), sp.d[(x, y)])


# ----------------------------------------------------------------------------- Balance
def balance_axe():
    """Gold axe with an ivory cutting edge, onyx back spike and a yin-yang stud in the hub."""
    sp = Sprite()
    bal_handle(sp, 7)
    draw(sp, [
        "................",
        "...TTTT.........",
        "..TCCHLT........",
        ".TCCHLLGT.......",
        ".TCCHLGGGTQRr.e.",
        ".TCCLGGGSRYZbcbe",
        "..TCCGGSSrYZcbe.",
        "...TSSSST..re...",
        "....TTTT........",
    ])
    return sp


def balance_pickaxe():
    """Arched gold pick, ivory point up-left, onyx point down-right (mirrored), yin-yang hub."""
    sp = Sprite()
    bal_handle(sp, 6)
    draw(sp, [
        "................",
        "....TTTTTTT.....",
        "..ECCHHLLLLGT...",
        ".EBASSSSSSQRT...",
        ".EA.TTTTTTRYZ...",
        "..E.......rZY...",
    ])
    mirror_head(sp, MIRROR_BAL, range(0, 4))
    return sp


def balance_shovel():
    """Round sun-disc spade: gold rim, the disc itself a yin-yang (ivory / onyx halves with opposite eyes)."""
    sp = Sprite()
    bal_handle(sp, 7)
    cx, cy, r = 12.2, 3.8, 3.3
    disc = mask(lambda x, y: (x + 0.5 - cx) ** 2 + (y + 0.5 - cy) ** 2 <= r * r)
    shade(sp, disc, GOLD, 2)
    inner = mask(lambda x, y: (x + 0.5 - cx) ** 2 + (y + 0.5 - cy) ** 2 <= (r - 1.05) ** 2)
    f = frame((cx, cy))
    for (x, y) in inner:
        a, b = f(x, y)
        white = b > 0.25 * math.sin(a * 1.4)
        sp.set(x, y, ("C" if a > 0 else "B") if white else ("b" if a > 0 else "a"), 2)
    # opposite eyes
    for (x, y) in inner:
        a, b = f(x, y)
        if abs(a - 0.9) < 0.6 and abs(b - 0.9) < 0.6:
            sp.set(x, y, "e", 3)
        if abs(a + 0.9) < 0.6 and abs(b + 0.9) < 0.6:
            sp.set(x, y, "C", 3)
    # neck / socket
    put(sp, [(9, 6), (10, 7)], "G", 3)
    put(sp, [(8, 6), (9, 5)], "H", 3)
    put(sp, [(10, 6), (11, 7)], "S", 3)
    put(sp, [(9, 7)], "T", 3)
    return sp


def balance_hoe():
    """Gold beam: hooked ivory blade on the up-left end, onyx crescent counterweight on the other end."""
    sp = Sprite()
    bal_handle(sp, 4)
    draw(sp, [
        "................",
        "...TTTTTTTT..ee.",
        "..TCHHLLLGQRecbe",
        "..TBTTTSSSRYZbe.",
        "..TBT.....rZY.e.",
        "..TAT...........",
        "...E............",
    ])
    return sp


# ----------------------------------------------------------------------------- Celestial
def celestial_axe():
    """Crescent crystal bit on the up-left, gold socket with a star, white feather wing behind the haft."""
    sp = Sprite()
    cel_handle(sp, 7)
    draw(sp, [
        "....OOOO........",
        "...OhhhlO.......",
        "..Ohhllmms......",
        ".Ohlllmmss.TT...",
        ".OhlmmmssSTQLT..",
        ".OlmmsssSTLYRTCC",
        "..OmssssTRRrTCBA",
        "..Os......TTCBA.",
        "...O.......BA...",
    ])
    return sp


def celestial_pickaxe():
    """Slim gold arch tipped with long crystal shards (mirrored), star hub."""
    sp = Sprite()
    cel_handle(sp, 6)
    draw(sp, [
        ".O..............",
        "Ohl..TTTTTT.....",
        ".hlmTHLLLLGTT...",
        "..msSSSSSSQRT...",
        "...O.TTTTTRYR...",
        "..........rRr...",
    ])
    mirror_head(sp, MIRROR_CEL, range(0, 4))
    return sp


def celestial_shovel():
    """Long kite-shaped crystal spade with a winged gold collar."""
    sp = Sprite()
    cel_handle(sp, 8)
    hub = (8.5, 7.5)
    f = frame(hub)
    spade = mask(lambda x, y: 1.2 <= f(x, y)[0] <= 8.6 and abs(f(x, y)[1]) <= min(2.6, 0.9 + 0.9 * (f(x, y)[0] - 1.2),
                                                                                 0.55 * (8.6 - f(x, y)[0]) + 0.3))
    shade(sp, spade, CRYSTAL, 2)
    for (x, y) in spade:  # facet line down the middle
        a, b = f(x, y)
        if abs(b) < 0.5 and 2.0 < a < 7.5:
            sp.set(x, y, "l", 3)
    collar = mask(lambda x, y: -0.4 <= f(x, y)[0] <= 1.3 and abs(f(x, y)[1]) <= 3.3)
    shade(sp, collar, GOLD, 3)
    for (x, y) in collar:  # little wings: white tips of the collar
        if abs(f(x, y)[1]) > 2.2:
            sp.set(x, y, "C" if f(x, y)[1] > 0 else "A", 3)
    return sp


def celestial_hoe():
    """Gold beam with a hooked crystal blade on the up-left end and a four-point star on the other end."""
    sp = Sprite()
    cel_handle(sp, 4)
    draw(sp, [
        "..............L.",
        "...TTTTTTTT..LHL",
        "..OhHLLLLGQRT.Y.",
        "..OhTTTSSSRYR.L.",
        "..OlO.....rRr...",
        "..OmO...........",
        "...s............",
    ])
    put(sp, [(14, 2)], "Y", 3)
    put(sp, [(13, 2), (15, 2)], "L", 3)
    put(sp, [(14, 0), (14, 4)], "L", 3)
    return sp


TOOLS = {
    "balance": {"axe": balance_axe, "pickaxe": balance_pickaxe, "shovel": balance_shovel, "hoe": balance_hoe},
    "celestial": {"axe": celestial_axe, "pickaxe": celestial_pickaxe, "shovel": celestial_shovel, "hoe": celestial_hoe},
}
