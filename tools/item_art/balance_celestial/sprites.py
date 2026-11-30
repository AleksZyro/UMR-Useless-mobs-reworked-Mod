"""Balance / Celestial sprite definitions (16x16 pixel art, vanilla tool layout)."""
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

# Legend: o/O/h/l/m/s head; a b c e lower handle (mid-dark, mid, light, darkest); A B C E upper handle;
# G H L S T U gold; Y Z gem; . empty
TOOLS = {}
TOOLS['axe'] = grid("""
 0|................
 1|.........oo.....
 2|........ohho....
 3|.......ohmlo....
 4|......ohmmmAB...
 5|.....OhlmsYZUO..
 6|.....ohmssZYsmO.
 7|......OOsGmTsmO.
 8|.......OGHTmsO..
 9|......ABETOO....
10|.....ABE........
11|....TGS.........
12|...abe..........
13|..ace...........
14|..ee............
15|................
""")
TOOLS['pickaxe'] = grid("""
 0|................
 1|....ooooo.......
 2|...ohmllmoAB....
 3|..o.OsssYZmoO...
 4|.........ZYlmO..
 5|.........ABslmO.
 6|........ABE.smO.
 7|.......ABE..smO.
 8|......TGS...smO.
 9|.....abe....smO.
10|....abe......sO.
11|...ace.......O..
12|..abe...........
13|..ace...........
14|..ee............
15|................
""")
TOOLS['shovel'] = grid("""
 0|................
 1|............o...
 2|...........ohO..
 3|..........ohmlO.
 4|.........ohmlmO.
 5|........ohmlmsO.
 6|.........YZmsO..
 7|........ABZYO...
 8|.......ABE.O....
 9|......TGS.......
10|.....abe........
11|....ace.........
12|..aabe..........
13|..abe...........
14|...ee...........
15|................
""")
TOOLS['hoe'] = grid("""
 0|................
 1|.......ooo......
 2|......ohmmo.....
 3|......Osslmo.ABO
 4|.........OsYZEO.
 5|..........AZYO..
 6|.........ABEO...
 7|........ABE.....
 8|.......TGS......
 9|......abe.......
10|.....ace........
11|....abe.........
12|...ace..........
13|..abe...........
14|..ee............
15|................
""")

def render(rows, pal):
    im = Image.new('RGBA', (len(rows[0]), len(rows)), (0, 0, 0, 0))
    for y, r in enumerate(rows):
        for x, ch in enumerate(r):
            if ch != '.':
                im.putpixel((x, y), hexc(pal[ch]))
    return im

# ---------------------------------------------------------------- tool palette fix (pickaxe tip)
TOOLS['pickaxe'][3] = "..oOsssYZmoO...."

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

# ---------------------------------------------------------------- shields (12 x 22 front, back)
def shield(kind):
    W, H = 12, 22
    f = blank(W, H); b = blank(W, H)
    for y in range(H):
        for x in range(W):
            edge = x in (0, W - 1) or y in (0, H - 1)
            inner = x in (1, W - 2) or y in (1, H - 2)
            if edge:
                c = 'H' if (y == 0 or x == 0) else 'S'
                if (x, y) in ((0, 0),): c = 'L'
                if (x, y) in ((W - 1, 0), (0, H - 1)): c = 'G'
                if (x, y) == (W - 1, H - 1): c = 'T'
            elif inner:
                c = 'T'
            else:
                if kind == 'balance':
                    c = 'G'
                    if x == 2 or y == 2: c = 'L'
                    if x == W - 3 or y == H - 3: c = 'S'
                else:
                    c = 'i'
                    if x == 2 or y == 2: c = 'c'
                    if x == W - 3 or y == H - 3: c = 'I'
            f[y][x] = c
            # back: rim gold, inside vertical planks
            if edge or inner:
                b[y][x] = 'S' if edge else 'T'
            else:
                if kind == 'balance':
                    b[y][x] = 'a' if x % 3 == 2 else 'b'
                else:
                    b[y][x] = 'I' if x % 3 == 2 else 'i'
    depth = [[1] * W for _ in range(H)]
    if kind == 'balance':
        # yin-yang emblem, 8x8 at x2..9, y7..14, outlined in dark gold, raised 1 px
        for yy, row in enumerate(YY8):
            for xx, ch in enumerate(row):
                x, y = 2 + xx, 7 + yy
                if ch == 'w': f[y][x] = 'Y'; depth[y][x] = 2
                elif ch == 'k': f[y][x] = 'Z'; depth[y][x] = 2
                else: f[y][x] = 'T'
        # shade the emblem: lower-right rim of the white half, upper-left of the black half
        for (x, y) in ((2, 10), (2, 11), (3, 13), (4, 14)): f[y][x] = 'y'
        for (x, y) in ((5, 7), (4, 8)): f[y][x] = 'z'
        # top white stud, bottom black stud (balance pair)
        for (x, y, c) in ((5, 3, 'Y'), (6, 3, 'Y'), (5, 4, 'y'), (6, 4, 'Y'), (4, 4, 'T'), (7, 4, 'T'), (5, 2, 'T'), (6, 2, 'T'), (5, 5, 'T'), (6, 5, 'T')):
            f[y][x] = c
        for (x, y, c) in ((5, 17, 'Z'), (6, 17, 'z'), (5, 18, 'Z'), (6, 18, 'Z'), (4, 17, 'T'), (7, 17, 'T'), (5, 16, 'T'), (6, 16, 'T'), (5, 19, 'T'), (6, 19, 'T')):
            f[y][x] = c
        for (x, y) in ((5, 3), (6, 3), (5, 4), (6, 4), (5, 17), (6, 17), (5, 18), (6, 18)): depth[y][x] = 2
    else:
        # sky-blue crystal star, raised 1 px
        cx = 6
        for k in range(14):
            y = 4 + k
            w = min(k + 1, 14 - k)
            w = min((w + 1) // 2, 3)
            for x in range(cx - w, cx + w):
                left = x < cx
                c = 'l' if left else 's'
                if x == cx - w: c = 'o' if k < 7 else 'O'
                if x == cx + w - 1: c = 'O'
                if left and x == cx - 1: c = 'h' if k < 8 else 'l'
                if not left and x == cx: c = 'm'
                if k == 0: c = 'o'
                if k == 13: c = 'O'
                f[y][x] = c; depth[y][x] = 2
        # horizontal arms of the star
        for (x, y, c) in ((2, 10, 'o'), (3, 10, 'l'), (8, 10, 'm'), (9, 10, 'O'), (2, 11, 'O'), (3, 11, 's'), (8, 11, 's'), (9, 11, 'O')):
            f[y][x] = c; depth[y][x] = 2
        # gold sparkles in the corners
        for (x, y) in ((3, 3), (8, 3), (3, 18), (8, 18)):
            f[y][x] = 'H'
        for (x, y) in ((2, 3), (4, 3), (3, 2), (3, 4), (7, 3), (9, 3), (8, 2), (8, 4), (2, 18), (4, 18), (3, 17), (3, 19), (7, 18), (9, 18), (8, 17), (8, 19)):
            if f[y][x] not in 'TSHLG': f[y][x] = 'S'
    return to_rows(f), to_rows(b), depth

SHIELD_PAL = {'balance': PAL['balance'], 'celestial': PAL['celestial']}

# ---------------------------------------------------------------- scythes (32 x 32 canvas, vanilla tool layout)
import math

def scythe(kind, oc=(16.0, 17.0), R=14.0, ic=(18.0, 19.5), r=13.2, ylim=14):
    S = 32
    g = blank(S, S)
    depth = [[1] * S for _ in range(S)]
    # blade: crescent between two circles, only the upper-left part, root at the shaft top
    blade = set()
    for y in range(S):
        for x in range(S):
            px, py = x + 0.5, y + 0.5
            if (px - oc[0]) ** 2 + (py - oc[1]) ** 2 <= R * R and (px - ic[0]) ** 2 + (py - ic[1]) ** 2 > r * r:
                if py < ylim and px < 24.5:
                    blade.add((x, y))
    for (x, y) in blade:
        up = (x, y - 1) not in blade
        dn = (x, y + 1) not in blade
        lf = (x - 1, y) not in blade
        rt = (x + 1, y) not in blade
        di = math.hypot(x + 0.5 - ic[0], y + 0.5 - ic[1]) - r  # distance from the cutting edge
        if up: c = 'o'                    # back of the blade (outline)
        elif dn: c = 'h'                  # cutting edge (inner, lower side) bright
        elif di < 1.7: c = 'l'
        elif lf: c = 'o'
        else: c = 'm'
        if not up and not dn and di > 2.6: c = 's'
        g[y][x] = c
    # shaft: 3 px staircase from the pommel (2,29) up to the collar (22,9)
    top = 9
    for yy in range(top, 30):
        x0 = 31 - yy
        lower = yy >= 20
        pat = ('abe' if yy % 2 else 'ace') if lower else ('ABE' if yy % 2 else 'ACE')
        for i, ch in enumerate(pat):
            g[yy][x0 + i] = ch
    for yy, x0 in ((19, 12), (24, 7)):
        for i, ch in enumerate('TGS'):
            g[yy][x0 + i] = ch
    # pommel
    for (x, y, c) in ((2, 30, 'T'), (3, 30, 'S'), (1, 29, 'T'), (1, 30, 'U'), (2, 29, 'H'), (3, 29, 'G')):
        g[y][x] = c
    # collar where the blade meets the shaft (gold) with the gem, raised
    collar = {(21, 9): 'T', (22, 9): 'H', (23, 9): 'G', (24, 9): 'S', (21, 10): 'T', (22, 10): 'G', (23, 10): 'S',
              (22, 8): 'Y', (23, 8): 'Z', (22, 7): 'Y', (23, 7): 'Z', (21, 8): 'T', (24, 8): 'T', (21, 7): 'T', (24, 7): 'T',
              (22, 6): 'T', (23, 6): 'T', (25, 9): 'U'}
    for (x, y), c in collar.items():
        g[y][x] = c; depth[y][x] = 2
    return to_rows(g), depth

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
