"""Balance / Celestial tool heads, hand-specified per diagonal layer.

Vanilla 16x16 tool layout (pommel bottom-left, head top-right, same grip as vanilla handheld tools), but own
silhouettes per set. A head is painted as diagonal layers: s = x + y (constant along a line parallel to the
handle, small = up-left); each layer gives the start t = x - y and a colour string read along increasing t.
"""


def blank():
    return [['.'] * 16 for _ in range(16)]


def rows(g):
    return [''.join(r) for r in g]


def layer(g, s, t0, colours):
    """Paint pixels of diagonal s from t0 upward (t increases by 2 per pixel)."""
    for i, ch in enumerate(colours):
        t = t0 + 2 * i
        if ch == '.':
            continue
        if (s + t) % 2:
            raise ValueError(f"parity s={s} t={t}")
        x, y = (s + t) // 2, (s - t) // 2
        if 0 <= x < 16 and 0 <= y < 16:
            g[y][x] = ch


def pixels(g, mapping):
    for (x, y), ch in mapping.items():
        g[y][x] = ch


def handle(g, top, body=('M', 'K', 'k'), wrap=('H', 'G', 'S'), wraps=(), pommel=None):
    """Vanilla 3-px staircase handle (row y covers x = 15-y .. 17-y) from row 13 up to `top`."""
    for y in range(top, 14):
        cols = wrap if y in wraps else body
        for i, ch in enumerate(cols):
            x = 15 - y + i
            if 0 <= x < 16:
                g[y][x] = ch
    pixels(g, pommel or {})


BAL_BODY = ('M', 'K', 'k')
BAL_POMMEL = {(1, 14): 'T', (2, 14): 'w', (3, 14): 'k', (2, 15): 'T', (1, 13): 'T'}
CEL_BODY = ('w', 'W', 'V')
CEL_POMMEL = {(1, 14): 'o', (2, 14): 'l', (3, 14): 's', (2, 15): 'O', (1, 13): 'o'}


def mirror(g, centre, mapping):
    """Copy every painted pixel through the point centre (cx, cy), recoloured by mapping."""
    cx, cy = centre
    pts = [(x, y, g[y][x]) for y in range(16) for x in range(16) if g[y][x] != '.']
    for x, y, ch in pts:
        mx, my = 2 * cx - x, 2 * cy - y
        if ch in mapping and 0 <= mx < 16 and 0 <= my < 16:
            g[my][mx] = mapping[ch]


# =================================================================== BALANCE
def head_grid(g, text):
    """Overlay a hand-drawn head (rows of 16 chars, '.' = keep)."""
    for y, row in enumerate(text.strip().splitlines()):
        row = row.split('|', 1)[1]
        for x, ch in enumerate(row):
            if ch != '.':
                g[y][x] = ch


def balance_axe():
    """Labrys: two equal bits around a yin-yang hub; upper bit white edge, lower bit black edge."""
    g = blank()
    handle(g, 6, body=BAL_BODY, wraps=(7, 9, 11), pommel=BAL_POMMEL)
    head_grid(g, """
 0|.......wwT......
 1|......wHLGT.....
 2|.....wHLGST.....
 3|.....wLGST......
 4|......WSTGHL....
 5|.........TwkS...
 6|...........SUTK.
 7|...........UTSGk
 8|..........UTSGLk
 9|..........USGLk.
10|...........Ukk..
""")
    return rows(g)


def balance_pickaxe():
    """Symmetric pick: two equal arms (mirror image across the handle), sun hub; white tip / black tip."""
    g = blank()
    handle(g, 6, body=BAL_BODY, wraps=(7, 9, 11), pommel=BAL_POMMEL)
    head_grid(g, """
 0|................
 1|................
 2|.....LHHHLL.....
 3|....wGGGSSGH....
 4|...wW.....LwkT..
 5|...........SGT..
 6|............LS..
 7|............LS..
 8|............GS..
 9|............GT..
10|............GT..
11|...........Kk...
12|...........k....
""")
    return rows(g)


def balance_shovel():
    """Round sun-disc spade, rim split white (upper-left) / black (lower-right), crescent mark."""
    g = blank()
    pixels(g, {
        (11, 1): 'w', (12, 1): 'w', (13, 1): 'W',
        (10, 2): 'w', (11, 2): 'H', (12, 2): 'H', (13, 2): 'L', (14, 2): 'G',
        (10, 3): 'w', (11, 3): 'H', (12, 3): 'L', (13, 3): 'G', (14, 3): 'k',
        (10, 4): 'W', (11, 4): 'L', (12, 4): 'G', (13, 4): 'U', (14, 4): 'k',
        (10, 5): 'G', (11, 5): 'S', (12, 5): 'K', (13, 5): 'k',
        (9, 6): 'T', (10, 6): 'S', (11, 6): 'T',
    })
    handle(g, 7, body=BAL_BODY, wraps=(8, 10, 12), pommel=BAL_POMMEL)
    return rows(g)


def balance_hoe():
    """Balance beam: hoe blade on the left end, crescent moon counterweight on the right end."""
    g = blank()
    handle(g, 5, body=BAL_BODY, wraps=(6, 8, 10, 12), pommel=BAL_POMMEL)
    head_grid(g, """
 0|................
 1|.....wHHLLT.....
 2|....wwLGGGSTMK..
 3|....WS....HwkT.K
 4|.........TGS...k
 5|.............kk.
""")
    return rows(g)


# =================================================================== CELESTIAL
def celestial_axe():
    """Crystal shard bit (up-left) with a white feather wing on the back (down-right)."""
    g = blank()
    handle(g, 6, body=CEL_BODY, wraps=(8, 11), pommel=CEL_POMMEL)
    head_grid(g, """
 0|......hh........
 1|.....hlllm......
 2|....hllmmsT.....
 3|....olmmssGT....
 4|.....OOssTHGww..
 5|.........TGSWww.
 6|...........SWWww
 7|............VWW.
""")
    return rows(g)


def celestial_pickaxe():
    """Gold arms tipped with sky-blue crystal shards, star hub."""
    g = blank()
    layer(g, 8, 2, 'h')
    layer(g, 9, 3, 'hl')
    layer(g, 10, 4, 'lm')
    layer(g, 11, 5, 'ms')
    layer(g, 12, 4, 'HGS')
    layer(g, 13, 5, 'LGS')
    layer(g, 14, 4, 'HGS')
    layer(g, 15, 5, 'LGS')
    mirror(g, (11, 5), {'h': 'l', 'l': 'm', 'm': 's', 's': 'O', 'H': 'L', 'L': 'G', 'G': 'S', 'S': 'T'})
    handle(g, 6, body=CEL_BODY, wraps=(8, 11), pommel=CEL_POMMEL)
    pixels(g, {(11, 3): 'H', (10, 4): 'H', (11, 4): 'w', (12, 4): 'H', (11, 5): 'H', (12, 5): 'S', (10, 5): 'G'})
    return rows(g)


def celestial_shovel():
    """Long crystal shard spade, white-gold winged collar."""
    g = blank()
    pixels(g, {
        (14, 0): 'h', (15, 0): 'l',
        (12, 1): 'h', (13, 1): 'h', (14, 1): 'l', (15, 1): 'm',
        (11, 2): 'h', (12, 2): 'l', (13, 2): 'h', (14, 2): 'm', (15, 2): 's',
        (11, 3): 'l', (12, 3): 'm', (13, 3): 'l', (14, 3): 's', (15, 3): 'O',
        (11, 4): 'o', (12, 4): 'm', (13, 4): 's', (14, 4): 'O',
        (12, 5): 'o', (13, 5): 'O',
        (9, 4): 'w', (10, 4): 'H', (10, 5): 'G', (11, 5): 'G', (11, 6): 'S', (12, 6): 'w', (10, 6): 'T',
        (9, 5): 'W', (12, 7): 'W',
    })
    handle(g, 7, body=CEL_BODY, wraps=(9, 12), pommel=CEL_POMMEL)
    return rows(g)


def celestial_hoe():
    """Crystal blade, gold beam ending in a four-point star."""
    g = blank()
    for s in range(11, 19):
        layer(g, s, 6 if s % 2 == 0 else 5, 'HG' if s < 15 else 'GS')
    layer(g, 8, 0, 'hhl')
    layer(g, 9, -1, 'hllm')
    layer(g, 10, 0, 'olms')
    layer(g, 11, 1, 'Os')
    pixels(g, {(14, 3): 'H', (13, 4): 'H', (14, 4): 'w', (15, 4): 'H', (14, 5): 'H', (12, 5): 'G'})
    handle(g, 6, body=CEL_BODY, wraps=(8, 11), pommel=CEL_POMMEL)
    pixels(g, {(11, 4): 'H', (11, 5): 'G', (10, 5): 'T'})
    return rows(g)


TOOLS = {
    'balance': {'axe': balance_axe, 'pickaxe': balance_pickaxe, 'shovel': balance_shovel, 'hoe': balance_hoe},
    'celestial': {'axe': celestial_axe, 'pickaxe': celestial_pickaxe, 'shovel': celestial_shovel, 'hoe': celestial_hoe},
}
