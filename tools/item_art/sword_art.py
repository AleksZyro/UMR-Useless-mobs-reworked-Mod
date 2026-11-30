"""UMR swords, 32x32 texels (legendary weapons, 2x vanilla density), vanilla diagonal layout.

All seven swords (schleimkern_schwert, netherite / void / balance / celestial slime-core swords,
true_void_sword, true_celestial_sword) are built from the same clean parts so the tiers read side by side:

* Diagonal lattice: a = x - y runs along the sword (pommel bottom-left -> tip top-right), k = x + y - 31 runs
  across it (k < 0 = upper-left = lit side). Bands of constant k are perfect 1:1 diagonals, so blade edges,
  fuller and specular streak never jag.
* Blade: outline / specular streak / light face / fuller core line / mid face / shadow / outline, in hue-shifted
  ramps; tip tapers 1:1 to a 1-px point.
* Guard, grip, pommel: silhouette outline in the darkest tone, rim light on the upper-left, shadow on the
  lower-right (light from the top-left). Grips get 2-tone leather wrap bands across the shaft.
* One motif per set, hand-drawn as a small pixel grid on the guard (yin-yang, star, void eye, slime core).

Every pixel carries a depth (px of extrusion at 32 px density): blade 2, grip 2, guard / pommel 4, gems 5.
"""
from __future__ import annotations

import math

N = 32


def hx(s):
    s = s.lstrip("#")
    return tuple(int(s[i:i + 2], 16) for i in (0, 2, 4))


def ramp(*cols):
    """outline, dark, mid, light, highlight"""
    return [hx(c) for c in cols]


# ------------------------------------------------------------------ materials (hue-shifted ramps)
GOLD = ramp("#5a3a04", "#c2810e", "#e9b115", "#fdf55f", "#fff7a8")
GOLD_DEEP = ramp("#3f2a04", "#8a5a06", "#c2810e", "#e9b115", "#fdf55f")
ONYX = ramp("#0c0a10", "#1c1a22", "#2a2732", "#423e4c", "#5f5a6b")
IVORY = ramp("#6e6a5c", "#b9b5a4", "#dedbcd", "#f6f4ea", "#ffffff")
NETH = ramp("#1d1719", "#31292a", "#443a3b", "#5a575a", "#7d787d")
OBSID = ramp("#07040c", "#140b22", "#22143a", "#382458", "#5a3e88")
VOID = ramp("#3a0a46", "#8a1e96", "#c42cc8", "#f05ce4", "#ffc4f8")
SLIME = ramp("#123a18", "#2e7a2c", "#4fae3e", "#86d860", "#d0ffb4")
SLIME_CORE = ramp("#123a18", "#46b832", "#7ee052", "#b8ff8c", "#f0ffe0")
SKY = ramp("#173f78", "#2f78c0", "#4ea4e6", "#8fd6ff", "#e8fbff")
LEATHER = ramp("#1e1208", "#3a2412", "#5a3a1e", "#7a5430", "#9a7044")
WOOD = ramp("#281e0b", "#4a3814", "#6e5420", "#896727", "#a88a48")
VOID_GUARD = ramp("#07040c", "#22143a", "#382458", "#5a3e88", "#f05ce4")
WING = ramp("#8a5a06", "#c4c0b0", "#e6e3d6", "#fbfaf3", "#ffffff")
CRIMSON = ramp("#2a0410", "#6a0a1e", "#a8182a", "#d8403a", "#ff8a70")


# ------------------------------------------------------------------ sprite
class Sprite:
    def __init__(self):
        self.px = {}  # (x, y) -> (rgb, depth)

    def set(self, x, y, rgb, d):
        if 0 <= x < N and 0 <= y < N:
            self.px[(x, y)] = (rgb, d)

    def grid(self, ox, oy, rows, pal, d):
        for j, row in enumerate(rows):
            for i, ch in enumerate(row):
                if ch != ".":
                    self.set(ox + i, oy + j, pal[ch], d)


def ak(x, y):
    return x - y, x + y - 31


def xy(a, k):
    return (a + k + 31) // 2, (k - a + 31) // 2


def region(pred):
    return {(x, y) for y in range(N) for x in range(N) if pred(*ak(x, y))}


def shade_region(sp, reg, mat, d, outline=True):
    """Silhouette outline (darkest), rim light upper-left, shadow lower-right, mid inside."""
    edge = {p for p in reg if any((p[0] + dx, p[1] + dy) not in reg for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)))}
    inner = reg - edge if outline else reg
    for p in edge if outline else ():
        sp.set(*p, mat[0], d)
    for (x, y) in inner:
        lit = (x - 1, y) not in inner or (x, y - 1) not in inner
        dark = (x + 1, y) not in inner or (x, y + 1) not in inner
        if lit and not dark:
            c = mat[4] if ((x - 1, y) not in inner and (x, y - 1) not in inner) else mat[3]
        elif dark and not lit:
            c = mat[1]
        else:
            c = mat[2]
        sp.set(x, y, c, d)


# ------------------------------------------------------------------ parts
def blade(sp, tones, W=4, a0=-10, tip=30, d=2, width=None):
    """tones: dict outline, edge (lit specular streak), light, core (fuller line), mid, shadow, rim (lower edge,
    defaults to outline). width(a) may override the half width W along the blade."""
    for (x, y) in region(lambda a, k: a0 <= a <= tip and abs(k) <= min((width or (lambda _a: W))(a), tip - a)):
        a, k = ak(x, y)
        w = min((width or (lambda _a: W))(a), tip - a)
        if k <= -w:
            c = tones["outline"]
        elif k >= w:
            c = tones.get("rim", tones["outline"])
        elif k == -w + 1:
            c = tones["edge"]
        elif k == 0 and a < tip - 3:
            c = tones["core"]
        elif k < 0:
            c = tones["light"]
        elif k >= w - 1:
            c = tones["shadow"]
        else:
            c = tones["mid"]
        sp.set(x, y, c, d)
    # tip: 1-px point in the specular colour, outlined
    tx, ty = xy(tip, 1)
    sp.set(tx, ty, tones["outline"], d)


def grip(sp, wrap, a_lo=-25, a_hi=-12, d=2, seam=None):
    """5-px-wide shaft (|k| <= 2) with outline and leather / wire wrap bands across it."""
    reg = region(lambda a, k: a_lo <= a <= a_hi and abs(k) <= 2)
    for (x, y) in reg:
        a, k = ak(x, y)
        if abs(k) == 2:
            c = wrap[0]
        else:
            ph = (a - a_lo) % 4
            if ph == 3:
                c = seam or wrap[1]
            elif k < 0 or (k == 0 and ph == 0):
                c = wrap[3]
            else:
                c = wrap[2]
        sp.set(x, y, c, d)


def crossguard(sp, mat, ga=-11, half=2, span=13, sweep=0.0, d=4, finial=0):
    """Bar across the blade centred on a = ga: 2*half+1 diagonals thick (>= 5 so it keeps a lit / mid / shadow
    interior), half span across. sweep bends the ends towards the tip (+) or the grip (-) in whole diagonal steps
    (sweep px at the very end, quadratic), finial widens the last px into a knob."""
    def centre(k):
        return ga + round(sweep * (k / span) ** 2) * 2  # even steps keep the lattice parity

    def inside(a, k):
        if abs(k) > span:
            return False
        h = half + (finial if abs(k) >= span - 1 else 0)
        if abs(k) == span:
            h -= 1
        return abs(a - centre(k)) <= h
    shade_region(sp, region(inside), mat, d)


def pommel(sp, mat, pa=-27, r=2.6, d=4):
    cx, cy = xy(pa, 0)
    reg = {(x, y) for y in range(N) for x in range(N) if math.hypot(x - cx, y - cy) <= r}
    shade_region(sp, reg, mat, d)
    return cx, cy


def stroke(p0, p1, p2, w0, w1, steps=40):
    """Pixels of a tapering quadratic Bezier stroke (half width w0 at p0 -> w1 at p2)."""
    pts = []
    for i in range(steps + 1):
        t = i / steps
        bx = (1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t * t * p2[0]
        by = (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t * t * p2[1]
        pts.append((bx, by, w0 + (w1 - w0) * t))
    return {(x, y) for y in range(N) for x in range(N)
            if any(math.hypot(x + 0.5 - bx, y + 0.5 - by) <= w for bx, by, w in pts)}


def mirror(reg):
    """Mirror across the sword axis (x + y = 31): upper-left side -> lower-right side."""
    return {(31 - y, 31 - x) for x, y in reg}


def fan(sp, strokes, mat, d, seam):
    """Several strokes shaded as one silhouette, with seam lines where one stroke lies on the next (feathers);
    drawn on the upper-left side and mirrored to the lower-right."""
    regs = [stroke(*st) for st in strokes]
    for side in (0, 1):
        rs = regs if side == 0 else [mirror(r) for r in regs]
        body = set().union(*rs)
        shade_region(sp, body, mat, d)
        for i in range(1, len(rs)):  # seam where a later (outer) feather borders the previous one
            for (x, y) in rs[i] - rs[i - 1]:
                if any((x + dx, y + dy) in rs[i - 1] for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)))                         and sp.px[(x, y)][0] != mat[0]:
                    sp.set(x, y, seam, d)


# upper-left wing of the true celestial sword: three feathers fanning from the guard end (root ~ (6, 17))
WING_FEATHERS = (
    ((7, 17), (8, 10), (11, 4), 3.0, 1.6),
    ((6, 17), (4, 11), (3.5, 4.5), 3.0, 1.6),
    ((6, 18), (1.5, 15), (1, 9.5), 2.8, 1.5),
)
# upper-left horn of the true void guard, curling up towards the blade
HORN = (((6, 17), (0.5, 12), (5, 3.5), 3.0, 1.3),)


# ------------------------------------------------------------------ motif grids (hand drawn)
YINYANG = [   # 7x7 reads better on the guard
    "..ooo..",
    ".owwwo.",
    "owwkwko",
    "owwwkko",
    "owkkkko",
    ".owkko.",
    "..ooo..",
]
STAR = [   # 7x7 four-point star
    "...o...",
    "...h...",
    "..ohl..",
    "ohhwhlo",
    "..lhs..",
    "...s...",
    "...o...",
]
EYE = [   # 6x5 void eye
    ".oooo.",
    "ogGGgo",
    "oGwwGo",
    "ogGGgo",
    ".oooo.",
]
ORB = [   # 5x5 slime-core orb
    ".ooo.",
    "ohlmo",
    "olmmo",
    "ommdo",
    ".ooo.",
]


def put_motif(sp, rows, pal, a, d=5):
    """Centre a motif grid on the sword axis at position a."""
    cx, cy = xy(a, 0)
    h, w = len(rows), len(rows[0])
    sp.grid(cx - w // 2, cy - h // 2, rows, pal, d)


def orb_pal(m):
    return {"o": m[0], "d": m[1], "m": m[2], "l": m[3], "h": m[4]}


# ------------------------------------------------------------------ the swords
def schleimkern_schwert():
    """Base slime-core sword: slime-crystal blade, plain gold crossguard, leather grip, green core orb."""
    sp = Sprite()
    blade(sp, dict(outline=SLIME[0], edge=SLIME[4], light=SLIME[3], core=SLIME[1], mid=SLIME[2], shadow=SLIME[1]),
          W=5, a0=-11, tip=30)
    crossguard(sp, GOLD, ga=-11, span=12, finial=1)
    grip(sp, LEATHER, a_lo=-24, a_hi=-13)
    pommel(sp, GOLD, pa=-26, r=2.3)
    put_motif(sp, ORB, orb_pal(SLIME), -11)
    return sp


def netherite_slime_core_sword():
    """Netherite blade with a glowing slime-core fuller, guard swept down towards the hand."""
    sp = Sprite()
    blade(sp, dict(outline=NETH[0], edge=NETH[4], light=NETH[3], core=SLIME_CORE[3], mid=NETH[2],
                   shadow=NETH[1]), W=5, a0=-11, tip=30)
    crossguard(sp, NETH, ga=-11, span=12, finial=1)
    grip(sp, NETH, a_lo=-24, a_hi=-14, seam=SLIME_CORE[1])
    pommel(sp, NETH, pa=-26, r=2.6)
    put_motif(sp, ORB, orb_pal(SLIME_CORE), -11)
    return sp


def void_slime_core_sword():
    """Obsidian blade with magenta void edges, guard swept up like horns, void eye."""
    sp = Sprite()
    blade(sp, dict(outline=VOID[1], rim=VOID[2], edge=VOID[3], light=OBSID[3], core=VOID[2], mid=OBSID[2],
                   shadow=OBSID[1]), W=5, a0=-11, tip=30)
    crossguard(sp, VOID_GUARD, ga=-11, span=13, sweep=2, finial=1)
    grip(sp, OBSID, a_lo=-24, a_hi=-14, seam=VOID[2])
    pommel(sp, OBSID, pa=-26, r=2.6)
    put_motif(sp, EYE, {"o": OBSID[0], "g": VOID[1], "G": VOID[3], "w": VOID[4]}, -11)
    return sp


def balance_slime_core_sword():
    """Gold-edged blade split down the fuller: ivory on the lit half, onyx on the shadow half (yin / yang);
    gold guard with a yin-yang medallion."""
    sp = Sprite()
    blade(sp, dict(outline=GOLD[0], edge=GOLD[4], light=IVORY[3], core=GOLD[2], mid=ONYX[3], shadow=ONYX[2],
                   rim=GOLD[1]), W=5, a0=-11, tip=30)
    crossguard(sp, GOLD, ga=-11, span=13, finial=1)
    grip(sp, ONYX, a_lo=-24, a_hi=-14, seam=GOLD[2])
    pommel(sp, GOLD, pa=-26, r=2.6)
    put_motif(sp, YINYANG, {"o": GOLD[0], "w": IVORY[3], "k": ONYX[1]}, -11)
    return sp


def celestial_slime_core_sword():
    """Sky-crystal blade on white-gold edges, white-gold guard with a gold star, ivory grip."""
    sp = Sprite()
    blade(sp, dict(outline=SKY[0], edge=SKY[4], light=SKY[3], core=GOLD[3], mid=SKY[2], shadow=SKY[1]),
          W=5, a0=-11, tip=30)
    crossguard(sp, GOLD, ga=-11, span=13, sweep=1)
    grip(sp, IVORY, a_lo=-24, a_hi=-14, seam=GOLD[2])
    pommel(sp, GOLD, pa=-26, r=2.6)
    put_motif(sp, STAR, {"o": GOLD[0], "h": GOLD[4], "l": GOLD[3], "s": GOLD[2], "w": (255, 255, 255)}, -11)
    return sp


def true_void_sword():
    """True path: broad obsidian blade with a burning magenta core and edges, wide horned guard, big eye."""
    sp = Sprite()
    fan(sp, HORN, VOID_GUARD, 4, VOID_GUARD[1])
    blade(sp, dict(outline=VOID[1], rim=VOID[2], edge=VOID[4], light=OBSID[4], core=VOID[3], mid=OBSID[3],
                   shadow=OBSID[2]), W=6, a0=-11, tip=30)
    crossguard(sp, VOID_GUARD, ga=-11, half=2, span=10)
    grip(sp, OBSID, a_lo=-24, a_hi=-15, seam=VOID[3])
    pommel(sp, OBSID, pa=-26, r=2.8)
    put_motif(sp, [".oooooo.", "oggGGggo", "ogGwwGgo", "oggGGggo", ".oooooo."],
              {"o": OBSID[0], "g": VOID[1], "G": VOID[3], "w": VOID[4]}, -11)
    return sp


def true_celestial_sword():
    """True path: broad sky-crystal blade with a gold fuller, white feathered wings as guard, star."""
    sp = Sprite()
    fan(sp, WING_FEATHERS, WING, 4, WING[1])
    blade(sp, dict(outline=GOLD_DEEP[1], edge=(255, 255, 255), light=SKY[4], core=GOLD[3], mid=SKY[3],
                   shadow=SKY[2], rim=GOLD_DEEP[0]), W=6, a0=-11, tip=30)
    crossguard(sp, GOLD, ga=-11, span=9)
    grip(sp, WING, a_lo=-24, a_hi=-14, seam=GOLD[2])
    pommel(sp, GOLD, pa=-26, r=2.8)
    put_motif(sp, STAR, {"o": GOLD[0], "h": GOLD[4], "l": GOLD[3], "s": GOLD[2], "w": (255, 255, 255)}, -11)
    return sp


SWORDS = {
    "schleimkern_schwert": schleimkern_schwert,
    "netherite_slime_core_sword": netherite_slime_core_sword,
    "void_slime_core_sword": void_slime_core_sword,
    "balance_slime_core_sword": balance_slime_core_sword,
    "celestial_slime_core_sword": celestial_slime_core_sword,
    "true_void_sword": true_void_sword,
    "true_celestial_sword": true_celestial_sword,
}
