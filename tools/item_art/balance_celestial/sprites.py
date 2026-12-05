"""Balance / Celestial sword sprites and the balance catalyst icon (16x16 pixel art, vanilla layout)."""
import math

from PIL import Image

def hexc(h):
    h = h.lstrip('#'); return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)

GOLD = {'G': '#e9b115', 'H': '#fdff76', 'L': '#eaee57', 'S': '#dc9613', 'T': '#825d16', 'U': '#3f2e0e'}
PAL = {
    'balance': dict(GOLD, **{
        # head = vanilla gold
        'o': '#825d16', 'O': '#3f2e0e', 'h': '#fdff76', 'l': '#eaee57', 'm': '#e9b115', 's': '#dc9613',
        # lower handle = yin (black)
        'a': '#2b2833', 'b': '#423e4c', 'c': '#5f5a6b', 'e': '#141219',
        # upper handle = yang (white)
        'A': '#c4c1b4', 'B': '#e2e0d6', 'C': '#fbfaf3', 'E': '#8d8a7d',
        # gem halves
        'Y': '#fbfaf3', 'Z': '#141219', 'y': '#c4c1b4', 'z': '#423e4c',
        'k': '#141219', 'K': '#2b2833', 'M': '#4a4656', 'w': '#fbfaf3', 'W': '#c4c1b4', 'V': '#8d8a7d',
    }),
    'celestial': dict(GOLD, **{
        # head = sky-blue crystal
        'o': '#2f78c0', 'O': '#173f78', 'h': '#effcff', 'l': '#a6e4ff', 'm': '#62c0f4', 's': '#3d93dc',
        # handle = ivory / white
        'a': '#c9c2a8', 'b': '#e3dfcc', 'c': '#f8f6ee', 'e': '#8e8872',
        'A': '#c9c2a8', 'B': '#e3dfcc', 'C': '#f8f6ee', 'E': '#8e8872',
        # gem = gold star with white core
        'Y': '#ffffff', 'Z': '#fdff76', 'y': '#e9b115', 'z': '#dc9613',
        'i': '#f8f6ee', 'I': '#e3dfcc', 'j': '#c9c2a8',
        'k': '#173f78', 'K': '#2f78c0', 'M': '#62c0f4', 'w': '#f8f6ee', 'W': '#d6d0b8', 'V': '#9a937a',
    }),
}

def grid(rows):
    rows = [r for r in rows.strip('\n').split('\n')]
    rows = [r.split('|')[1] if '|' in r else r for r in rows]
    return [r.ljust(16, '.') for r in rows]

def render(rows, pal):
    im = Image.new('RGBA', (len(rows[0]), len(rows)), (0, 0, 0, 0))
    for y, r in enumerate(rows):
        for x, ch in enumerate(r):
            if ch != '.':
                im.putpixel((x, y), hexc(pal[ch]))
    return im

# ---------------------------------------------------------------- swords
# blade symbols: p outline (upper-left edge), q highlight, r core line, t light, u dark edge
SWORD_BASE = grid("""
 0|.............ppp
 1|............pqqu
 2|...........pqrqu
 3|..........pqrqu.
 4|.........pqrtu..
 5|........pqrtu...
 6|..TT...pqrtu....
 7|..THT.pqrtu.....
 8|...THGYZtu......
 9|...TSGZYu.......
10|....TSGGT.......
11|...abTSGT.......
12|..ace.TSST......
13|TTbe...TT.......
14|THT.............
15|TST.............
""")
SWORD_WINGED = grid("""
 0|.............ppp
 1|............pqqu
 2|...........pqrqu
 3|..........pqrqu.
 4|.........pqrtu..
 5|.BC.....pqrtu...
 6|.ACB...pqrtu....
 7|..ABCHpqrtu.....
 8|..EABGYZtu......
 9|...EAHZYu.......
10|....TSGGCB......
11|...abTSHACB.....
12|..ace..EABC.....
13|TTbe....EAB.....
14|THT.............
15|TST.............
""")
SWORD_PAL = {
    'balance_slime_core_sword': dict(PAL['balance'], **{
        'p': '#825d16', 'q': '#fbfaf3', 'r': '#b5dc72', 't': '#423e4c', 'u': '#141219',
        'Y': '#9be37a', 'Z': '#3f8f3a'}),
    'celestial_slime_core_sword': dict(PAL['celestial'], **{
        'p': '#2f78c0', 'q': '#ffffff', 'r': '#7fd6f0', 't': '#dff3ff', 'u': '#8e8872',
        'a': '#c9c2a8', 'b': '#e3dfcc', 'c': '#f8f6ee', 'e': '#8e8872', 'Y': '#a6e4ff', 'Z': '#2f78c0'}),
    'true_celestial_sword': dict(PAL['celestial'], **{
        'p': '#e9b115', 'q': '#ffffff', 'r': '#a6e4ff', 't': '#e3ecf4', 'u': '#825d16',
        'a': '#2f78c0', 'b': '#62c0f4', 'c': '#a6e4ff', 'e': '#173f78', 'Y': '#effcff', 'Z': '#3d93dc',
        'A': '#cfd9e6', 'B': '#eef4fa', 'C': '#ffffff', 'E': '#8fa3bd'}),
}
SWORDS = {'balance_slime_core_sword': SWORD_BASE, 'celestial_slime_core_sword': SWORD_BASE,
          'true_celestial_sword': SWORD_WINGED}

# ---------------------------------------------------------------- yin-yang helper
def yin_yang(cx, cy, R, white, black):
    """Return {(x,y): colour} for pixel centres inside radius R (pixel art yin-yang)."""
    out = {}
    for y in range(int(cy - R) - 1, int(cy + R) + 2):
        for x in range(int(cx - R) - 1, int(cx + R) + 2):
            px, py = x + 0.5 - cx, y + 0.5 - cy
            if px * px + py * py > R * R:
                continue
            top = (px * px + (py + R / 2) ** 2) <= (R / 2) ** 2
            bot = (px * px + (py - R / 2) ** 2) <= (R / 2) ** 2
            c = white if px < 0 else black
            if top: c = black
            if bot: c = white
            if px * px + (py + R / 2) ** 2 <= (R / 6 + 0.35) ** 2: c = white
            if px * px + (py - R / 2) ** 2 <= (R / 6 + 0.35) ** 2: c = black
            out[(x, y)] = c
    return out

# ---------------------------------------------------------------- small hand-drawn yin-yang (8x8)
YY8 = [
    "..wwkk..",
    ".wkkkkk.",
    "wwkwkkkk",
    "wwwkkkkk",
    "wwwwwkkk",
    "wwwwkwkk",
    ".wwwwwk.",
    "..wwkk..",
]

def blank(w, h):
    return [['.'] * w for _ in range(h)]

def to_rows(g):
    return [''.join(r) for r in g]

# ---------------------------------------------------------------- balance catalyst (16x16 icon)
def catalyst():
    g = blank(16, 16)
    cx, cy = 8.0, 7.0
    for y in range(16):
        for x in range(16):
            d = math.hypot(x + 0.5 - cx, y + 0.5 - cy)
            if 4.0 <= d < 6.0:
                ang = math.atan2(y + 0.5 - cy, x + 0.5 - cx)  # light from top-left
                lit = -math.cos(ang + math.pi / 4)
                if d >= 5.2: c = 'T' if lit < 0.2 else 'S'
                else: c = 'H' if lit > 0.5 else ('G' if lit > -0.4 else 'S')
                g[y][x] = c
    for yy, row in enumerate(YY8):
        for xx, ch in enumerate(row):
            if ch != '.': g[3 + yy][4 + xx] = 'Y' if ch == 'w' else 'Z'
    # knobs (white top, black sides alternate)
    for (x, y, c) in ((7, 0, 'T'), (8, 0, 'T'), (1, 6, 'T'), (1, 7, 'T'), (14, 6, 'T'), (14, 7, 'T')):
        g[y][x] = c
    for (x, y, c) in ((7, 1, 'Y'), (8, 1, 'y'), (2, 6, 'Y'), (2, 7, 'y'), (13, 6, 'z'), (13, 7, 'Z')):
        g[y][x] = c
    # stand
    for x in range(6, 10): g[13][x] = 'G' if x < 8 else 'S'
    g[13][6] = 'H'
    for x in range(4, 12): g[14][x] = 'H' if x < 6 else ('G' if x < 9 else 'S')
    for x in range(3, 13): g[15][x] = 'T'
    g[14][4] = 'L'; g[14][11] = 'T'; g[13][9] = 'T'
    return to_rows(g)
