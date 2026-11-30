"""Shape painting helpers: masks in a rotated tool frame + Mojang-style edge shading."""
import math

# material ramps: outline top-left, highlight, light, mid, shadow, outline bottom-right
RAMPS = {
    'gold': ('T', 'H', 'L', 'G', 'S', 'U'),
    'crystal': ('o', 'h', 'l', 'm', 's', 'O'),
    'white': ('W', 'w', 'w', 'w', 'W', 'V'),
    'black': ('M', 'K', 'K', 'k', 'k', 'k'),
}


def frame(c):
    """Return f(x, y) -> (a, b): a along the handle (up-right), b across it (up-left)."""
    cx, cy = c
    r2 = math.sqrt(2)

    def f(x, y):
        dx, dy = x + 0.5 - cx, y + 0.5 - cy
        return (dx - dy) / r2, (-dx - dy) / r2
    return f


def mask(pred, size=16):
    return {(x, y) for y in range(size) for x in range(size) if pred(x, y)}


def shade(g, m, ramp):
    """Light from the top-left: lit rim on the upper-left, dark rim on the lower-right (Mojang item style)."""
    tl_o, hi, li, mid, sh, br_o = RAMPS[ramp]
    for (x, y) in m:
        up, lf = (x, y - 1) not in m, (x - 1, y) not in m
        dn, rt = (x, y + 1) not in m, (x + 1, y) not in m
        if (dn and rt) or (dn and not (up or lf)) or (rt and not (up or lf)):
            c = br_o if (dn and rt) else tl_o
        elif up and lf:
            c = hi
        elif up or lf:
            c = li
        elif (x + 1, y + 1) not in m or (x, y + 2) not in m or (x + 2, y) not in m:
            c = sh
        else:
            c = mid
        g[y][x] = c


def put(g, pts, ch):
    for (x, y) in pts:
        if 0 <= x < len(g[0]) and 0 <= y < len(g):
            g[y][x] = ch


def handle(g, top_row, bottom_row=14, upper_ramp=('K', 'M', 'k'), wrap=('G', 'T'), wrap_every=2, wrap_from=None,
           pommel=('T', 'G', 'U')):
    """3-px vanilla staircase handle from (2,bottom_row) up to top_row; gold wraps every n rows."""
    for y in range(top_row, bottom_row):
        x0 = 15 - y
        a, b, c = upper_ramp
        cols = (a, b, c)
        if wrap_from is not None and y >= wrap_from and (y - wrap_from) % wrap_every == 0:
            cols = (wrap[1], wrap[0], wrap[1])
        for i, ch in enumerate(cols):
            if 0 <= x0 + i < 16:
                g[y][x0 + i] = ch
    # pommel
    p0, p1, p2 = pommel
    g[bottom_row][2] = p1; g[bottom_row][3] = p2; g[bottom_row - 1][2] = p0 if g[bottom_row - 1][2] == '.' else g[bottom_row - 1][2]
    g[bottom_row][1] = p0
