"""UMR swords, 32x32 texels (legendary weapons, 2x vanilla density), vanilla diagonal layout.

Owner feedback 30.11.2026: the seven swords shared one template (straight blade + cross guard + round pommel) and
read as recoloured clones. Every set now has its OWN silhouette (chosen from three thumbnail variants each, see
the docstrings):

  balance_slime_core_sword    symmetrical gold longsword, blade split ivory / onyx, yin-yang DISC guard
  celestial_slime_core_sword  slender crystal rapier, four-point star guard with wing quillons, knuckle bow
  void_slime_core_sword       jagged obsidian blade (saw teeth on the edge), hooked beak tip, magenta edge
  netherite_slime_core_sword  heavy broad netherite cleaver with a slanted chisel end and a green slime-core fuller
  schleimkern_schwert         leaf-shaped translucent slime blade with an inner core and bubbles, gold guard
  true_void_sword             big curved void greatsword (falchion curve, burning magenta edge), horned guard
  true_celestial_sword        ornate winged holy sword: broad crystal blade, gold edges, swept feather wings, star

Shared conventions (so the tiers still read side by side and the vanilla handheld grip fits):
* Diagonal lattice: a = x - y runs along the sword (pommel bottom-left -> tip top-right), k = x + y - 31 across
  it (k < 0 = upper-left = lit side). Bands of constant k are clean 1:1 diagonals.
* The grip always sits on the vanilla grip line (a ~ -25 .. -14) so build_swords.py can keep the vanilla
  item/handheld transforms.
* Silhouette outline in the darkest tone, rim light on the upper-left, shadow on the lower-right, one specular
  streak along the lit edge of every blade. Hue-shifted ramps, <= 16 colours per sword.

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
VOID_GUARD = ramp("#07040c", "#22143a", "#382458", "#5a3e88", "#f05ce4")
WING = ramp("#8a5a06", "#c4c0b0", "#e6e3d6", "#fbfaf3", "#ffffff")
WHITE = (255, 255, 255)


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


NB4 = ((1, 0), (-1, 0), (0, 1), (0, -1))


def border(reg):
    return {p for p in reg if any((p[0] + dx, p[1] + dy) not in reg for dx, dy in NB4)}


def shade_region(sp, reg, mat, d, outline=True):
    """Silhouette outline (darkest), rim light upper-left, shadow lower-right, mid inside."""
    edge = border(reg)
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


def clean(reg, keep=None):
    """Drop spur pixels (fewer than 2 orthogonal neighbours) so outlines stay smooth."""
    reg = set(reg)
    for _ in range(3):
        drop = {p for p in reg if sum((p[0] + dx, p[1] + dy) in reg for dx, dy in NB4) < 2
                and not (keep and p in keep)}
        if not drop:
            break
        reg -= drop
    return reg


# ------------------------------------------------------------------ blades
def blade_region(a0, tip, wl, wr, centre=lambda a: 0.0):
    """Pixels of a blade along the lattice: from a0 to tip, k (relative to centre(a)) between -wl(a) and wr(a)."""
    return {(x, y) for (x, y) in region(lambda a, k: a0 <= a <= tip)
            if -wl(ak(x, y)[0]) <= ak(x, y)[1] - centre(ak(x, y)[0]) <= wr(ak(x, y)[0])}


def paint_blade(sp, reg, tones, d=2, centre=lambda a: 0.0, core_to=None, rim_lit=None):
    """Shade a blade region. tones: outline, edge (specular streak inside the lit edge), light, core (fuller line
    on the axis), mid, shadow (inside the lower-right edge), rim (lower-right outline, default outline).
    rim_lit: lighter outline colour for the lit (upper-left) silhouette edge."""
    edge = border(reg)
    inner = reg - edge
    inner_edge = border(inner)
    for (x, y) in edge:
        a, k = ak(x, y)
        lit_side = k - centre(a) < 0
        c = (rim_lit or tones["outline"]) if lit_side else tones.get("rim", tones["outline"])
        sp.set(x, y, c, d)
    for (x, y) in inner:
        a, k = ak(x, y)
        kr = k - centre(a)
        if (x, y) in inner_edge and kr < 0:
            c = tones["edge"]
        elif abs(kr) < 0.75 and (core_to is None or a <= core_to):
            c = tones["core"]
        elif (x, y) in inner_edge and kr > 0:
            c = tones["shadow"]
        elif kr < 0:
            c = tones["light"]
        else:
            c = tones["mid"]
        sp.set(x, y, c, d)


def taper(w, tip, length):
    """Constant half width w that narrows 1:1 over the last `length` lattice steps to the tip."""
    return lambda a: min(w, (tip - a) * w / length)


# ------------------------------------------------------------------ hilt parts
def grip(sp, wrap, a_lo=-25, a_hi=-12, d=2, seam=None):
    """5-px-wide shaft (|k| <= 2) with outline and 2-tone wrap bands across it."""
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
    """Bar across the blade centred on a = ga; sweep bends the ends towards the tip (+) or the grip (-)."""
    def centre(k):
        return ga + round(sweep * (k / span) ** 2) * 2

    def inside(a, k):
        if abs(k) > span:
            return False
        h = half + (finial if abs(k) >= span - 1 else 0)
        if abs(k) == span:
            h -= 1
        return abs(a - centre(k)) <= h
    shade_region(sp, region(inside), mat, d)


def disc(cx, cy, r):
    return {(x, y) for y in range(N) for x in range(N) if math.hypot(x + 0.5 - cx, y + 0.5 - cy) <= r}


def star_shape(cx, cy, long_c, long_s, thin=1.7, core=2.2):
    """Four-point star around (cx, cy): two long points across the blade (long_c), two along it (long_s)."""
    out = set()
    for y in range(N):
        for x in range(N):
            dx, dy = x + 0.5 - cx, y + 0.5 - cy
            s_, c_ = (dx - dy) / math.sqrt(2), (dx + dy) / math.sqrt(2)
            if (abs(c_) / long_c + abs(s_) / thin <= 1 or abs(s_) / long_s + abs(c_) / thin <= 1
                    or math.hypot(dx, dy) <= core):
                out.add((x, y))
    return out


def pommel(sp, mat, pa=-27, r=2.6, d=4):
    cx, cy = xy(pa, 0)
    reg = {(x, y) for y in range(N) for x in range(N) if math.hypot(x - cx, y - cy) <= r}
    shade_region(sp, reg, mat, d)
    return cx, cy


def stroke(p0, p1, p2, w0, w1, steps=48):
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


def fan(sp, strokes, mat, d, seam, both=True):
    """Several strokes shaded as one silhouette, with seam lines where one stroke lies on the next (feathers);
    drawn on the upper-left side and (both=True) mirrored to the lower-right side."""
    regs = [clean(stroke(*st)) for st in strokes]
    for side in ((0, 1) if both else (0,)):
        rs = regs if side == 0 else [mirror(r) for r in regs]
        body = set().union(*rs)
        shade_region(sp, body, mat, d)
        for i in range(1, len(rs)):
            for (x, y) in rs[i] - rs[i - 1]:
                if any((x + dx, y + dy) in rs[i - 1] for dx, dy in NB4) and sp.px[(x, y)][0] != mat[0]:
                    sp.set(x, y, seam, d)


# ------------------------------------------------------------------ motif grids (hand drawn)
YINYANG9 = [   # 9x9 yin-yang disc for the balance guard (gold rim)
    "...ooo...",
    ".oowwwoo.",
    ".owwwwkwo",
    "owwkwwkko",
    "owwwwkkko",
    "owwwkkkko",
    ".owkkwkko",
    ".ookkkko.",
    "...ooo...",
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
BUBBLE = [   # 3x3 slime bubble: light ring, white glint
    ".l.",
    "lhl",
    ".l.",
]


def put_motif(sp, rows, pal, a, d=5, k=0):
    """Centre a motif grid on the lattice position (a, k)."""
    cx, cy = xy(a, k)
    h, w = len(rows), len(rows[0])
    sp.grid(cx - w // 2, cy - h // 2, rows, pal, d)


def orb_pal(m):
    return {"o": m[0], "d": m[1], "m": m[2], "l": m[3], "h": m[4]}


STAR_PAL = {"o": GOLD[0], "h": GOLD[4], "l": GOLD[3], "s": GOLD[2], "w": WHITE}


# ------------------------------------------------------------------ the swords
def balance_slime_core_sword():
    """Symmetrical gold longsword. Variants tried: (a) cross guard + disc, (b) pure disc guard, (c) disc with short
    quillons -> (c): the disc alone reads as a shield boss, the short quillons keep it a sword. Long slim blade split
    down the gold fuller: ivory on the lit half, onyx on the shadow half; long two-hand grip, gold pommel."""
    sp = Sprite()
    tip = 30
    w = taper(4, tip, 6)
    paint_blade(sp, blade_region(-12, tip, w, w),
                dict(outline=GOLD[0], edge=GOLD[4], light=IVORY[3], core=GOLD[2], mid=ONYX[3], shadow=ONYX[2],
                     rim=GOLD[1]), rim_lit=GOLD_DEEP[1], core_to=tip - 3)
    crossguard(sp, GOLD, ga=-11, half=2, span=11, finial=1)
    cx, cy = xy(-11, 0)
    shade_region(sp, disc(cx + 0.5, cy + 0.5, 5.0), GOLD, 4)
    put_motif(sp, YINYANG9, {"o": GOLD[0], "w": IVORY[3], "k": ONYX[1]}, -11)
    grip(sp, ONYX, a_lo=-25, a_hi=-16, seam=GOLD[2])
    pommel(sp, GOLD, pa=-27, r=2.4)
    return sp


def celestial_slime_core_sword():
    """Slender crystal rapier. Variants: (a) needle + cup hilt, (b) needle + star guard, (c) needle + star guard +
    knuckle bow -> (c): the bow and the long star points give the rapier silhouette at 1x. Thin sky-crystal blade
    with a white-gold spine line, gold four-point star guard whose side points flare like wings, ivory grip."""
    sp = Sprite()
    tip = 31
    w = taper(2.5, tip, 4)
    paint_blade(sp, blade_region(-10, tip, w, w),
                dict(outline=SKY[0], edge=SKY[4], light=SKY[3], core=GOLD[3], mid=SKY[2], shadow=SKY[1]),
                core_to=tip - 3)
    # knuckle bow: from the lower-right star point down around the grip to the pommel
    bow = clean(stroke(xy(-12, 8), xy(-22, 9), xy(-27, 3), 1.0, 0.9))
    shade_region(sp, bow, GOLD, 3)
    # star guard: long side points (wings) across the blade, short points along it
    ga = -11
    gx, gy = xy(ga, 0)
    shade_region(sp, clean(star_shape(gx + 0.5, gy + 0.5, 10.5, 4.6, thin=2.9, core=1.9)), GOLD, 4)
    put_motif(sp, [".l.", "lwl", ".l."], {"l": SKY[3], "w": WHITE}, ga, d=5)
    grip(sp, IVORY, a_lo=-24, a_hi=-14, seam=GOLD[2])
    pommel(sp, GOLD, pa=-26, r=2.3)
    put_motif(sp, [".s.", "shs", ".s."], {"s": GOLD[3], "h": WHITE}, -26, d=5)
    return sp


def void_slime_core_sword():
    """Jagged obsidian blade. Variants: (a) serrated both edges, (b) saw teeth on the edge + hooked beak tip,
    (c) flame-wave blade -> (b): one clean spine and one toothed edge read as 'jagged' without noise, the beak tip
    makes the silhouette unique. Magenta void edge along the teeth, obsidian face, swept-up spiked guard, void eye."""
    sp = Sprite()
    tip = 29

    def wl(a):
        return 4.0

    def wr(a):
        if a < 17:
            return 4.0 + ((a + 12) % 6) * 0.6   # saw teeth leaning towards the tip
        return 4.0 - (a - 17) * 0.85            # edge rises into the beak

    reg = blade_region(-12, 27, wl, wr)
    # hooked beak: the spine runs on and curls down over the edge side at the very tip
    reg |= region(lambda a, k: 24 <= a <= 30 and -4 + (a - 25) * 1.3 <= k <= -1 + (a - 25) * 1.3)
    reg = clean(reg)
    paint_blade(sp, reg, dict(outline=VOID[1], rim=VOID[3], edge=OBSID[4], light=OBSID[3], core=VOID[2],
                              mid=OBSID[2], shadow=VOID[2]), core_to=18, rim_lit=OBSID[0])
    crossguard(sp, VOID_GUARD, ga=-11, half=2, span=11, sweep=3, finial=1)
    grip(sp, OBSID, a_lo=-24, a_hi=-14, seam=VOID[2])
    # spiked pommel: a small diamond instead of a ball
    reg = region(lambda a, k: abs(a + 26) * 0.7 + abs(k) * 0.6 <= 2.6)
    shade_region(sp, reg, VOID_GUARD, 4)
    put_motif(sp, EYE, {"o": OBSID[0], "g": VOID[1], "G": VOID[3], "w": VOID[4]}, -11)
    return sp


def netherite_slime_core_sword():
    """Heavy netherite cleaver. Variants: (a) broad straight blade, (b) cleaver with a slanted chisel end,
    (c) machete with a curved belly -> (b): unmistakable silhouette, very broad, short. A glowing slime-core fuller
    runs up the middle and ends in the core gem at the guard; short blocky guard, heavy square pommel."""
    sp = Sprite()

    def end(k):   # chisel end: the spine corner (k < 0) reaches further than the edge corner
        return 22 - (k + 8) * 0.45

    reg = region(lambda a, k: -12 <= a and -8 <= k <= 8 and a <= end(k))
    paint_blade(sp, reg, dict(outline=NETH[0], edge=NETH[4], light=NETH[3], core=SLIME_CORE[3], mid=NETH[2],
                              shadow=NETH[1]), core_to=17)
    # fuller glow: a second, darker green line next to the core so the slime core reads as a channel
    for (x, y) in region(lambda a, k: -8 <= a <= 16 and k == 1):
        sp.set(x, y, SLIME_CORE[1], 2)
    crossguard(sp, NETH, ga=-12, half=2, span=11)
    grip(sp, NETH, a_lo=-24, a_hi=-15, seam=SLIME_CORE[1])
    reg = region(lambda a, k: -29 <= a <= -25 and abs(k) <= 4)
    shade_region(sp, reg, NETH, 4)
    put_motif(sp, ORB, orb_pal(SLIME_CORE), -12)
    return sp


def schleimkern_schwert():
    """Translucent slime blade. Variants: (a) straight slime blade, (b) leaf blade, (c) drip blade with drops ->
    (b): the leaf belly reads soft / gelatinous, (c) was noisy at 1x. Light translucent rim, darker inner core like
    the slime's inner cube, bubbles; simple gold cross guard with round finials, leather grip, gold pommel."""
    sp = Sprite()
    tip = 30

    def w(a):   # leaf: narrow at the guard, widest at a ~ 6, long taper
        if a < 6:
            return 4.0 + (a + 11) * 3.5 / 17
        return 7.5 * ((tip - a) / (tip - 6)) ** 0.85
    reg = clean(blade_region(-11, tip, w, w))
    paint_blade(sp, reg, dict(outline=SLIME[0], edge=SLIME[4], light=SLIME[3], core=SLIME[1], mid=SLIME[3],
                              shadow=SLIME[2]), core_to=tip - 4)
    # inner core: a darker leaf inset (the slime's core seen through the gel)
    core = blade_region(-6, tip - 7, lambda a: w(a) - 3.4, lambda a: w(a) - 3.4)
    for (x, y) in core:
        a, k = ak(x, y)
        sp.set(x, y, SLIME[1] if k >= 1 else SLIME[2], 2)
    for (ba, bk) in ((0, -3), (8, 2), (15, -2)):   # bubbles rising through the gel
        put_motif(sp, BUBBLE, {"l": SLIME[3], "h": SLIME[4]}, ba, d=2, k=bk)
    crossguard(sp, GOLD, ga=-11, half=2, span=11, sweep=1, finial=1)
    grip(sp, LEATHER, a_lo=-24, a_hi=-13)
    pommel(sp, GOLD, pa=-26, r=2.3)
    put_motif(sp, ORB, orb_pal(SLIME), -11)
    return sp


HORN = (((6.5, 16.5), (1.5, 12), (8, 7.5), 2.4, 0.9),)


def true_void_sword():
    """True path: big curved void greatsword. Variants: (a) straight broad, (b) falchion curve towards the spine,
    (c) S-curve -> (b): one clear curve reads at 1x and is unlike every other blade. Broad obsidian blade whose belly
    bulges to the lower right with a burning magenta edge; horned guard, big void eye."""
    sp = Sprite()
    tip = 30

    def centre(a):   # blade axis bows towards the lower right (k > 0) and comes back at the tip
        t = (a + 11) / (tip + 11)
        return 4.2 * math.sin(math.pi * t) - 1.2 * t

    def wl(a):
        return min(4.0, (tip - a) * 0.6)

    def wr(a):
        return min(5.5 + 1.5 * math.sin(math.pi * (a + 11) / (tip + 11)), (tip - a) * 0.9)
    reg = clean(blade_region(-11, tip, wl, wr, centre))
    fan(sp, HORN, VOID_GUARD, 4, VOID_GUARD[1])
    paint_blade(sp, reg, dict(outline=OBSID[0], rim=VOID[3], edge=OBSID[4], light=OBSID[3], core=VOID[2],
                              mid=OBSID[2], shadow=VOID[2]), centre=centre, core_to=tip - 4)
    # second glow line inside the magenta edge
    edge = border(reg)
    for (x, y) in reg - edge:
        a, k = ak(x, y)
        if any((x + dx, y + dy) in edge for dx, dy in ((1, 0), (0, 1))) and k - centre(a) > 0:
            sp.set(x, y, VOID[4] if a % 4 == 0 else VOID[2], 2)
    crossguard(sp, VOID_GUARD, ga=-11, half=2, span=9)
    grip(sp, OBSID, a_lo=-24, a_hi=-15, seam=VOID[3])
    pommel(sp, OBSID, pa=-26, r=2.7)
    put_motif(sp, [".oooooo.", "oggGGggo", "ogGwwGgo", "oggGGggo", ".oooooo."],
              {"o": OBSID[0], "g": VOID[1], "G": VOID[3], "w": VOID[4]}, -11)
    return sp


# swept wing of the true celestial sword: three feathers fanning from the guard end up along the blade
WING_FEATHERS = (
    ((8, 18), (8, 11), (12, 6), 2.6, 1.1),
    ((7, 18), (4.5, 12), (5.5, 6.5), 2.6, 1.1),
    ((6.5, 19), (2, 16), (1.5, 11), 2.4, 1.0),
)


def true_celestial_sword():
    """True path: ornate winged holy sword. Variants: (a) wings straight out, (b) wings swept up along the blade,
    (c) halo ring guard -> (b): swept wings frame the blade instead of reading as hands, (c) muddled at 1x. Broad
    sky-crystal blade with gold edges and a gold fuller, diamond ricasso plate, white feather wings, star."""
    sp = Sprite()
    tip = 30
    fan(sp, WING_FEATHERS, WING, 3, WING[1])
    w = taper(6, tip, 7)
    paint_blade(sp, blade_region(-12, tip, w, w),
                dict(outline=GOLD_DEEP[1], edge=WHITE, light=SKY[4], core=GOLD[3], mid=SKY[3], shadow=SKY[2],
                     rim=GOLD_DEEP[0]), core_to=tip - 4)
    # ricasso plate: gold diamond over the blade base
    shade_region(sp, region(lambda a, k: abs(a + 6) * 0.8 + abs(k) <= 3.3), GOLD, 3)
    crossguard(sp, GOLD, ga=-11, half=2, span=9, finial=1)
    grip(sp, WING, a_lo=-24, a_hi=-14, seam=GOLD[2])
    reg = region(lambda a, k: abs(a + 26) + abs(k) * 0.9 <= 3.0)   # diamond pommel
    shade_region(sp, reg, GOLD, 4)
    put_motif(sp, STAR, STAR_PAL, -11)
    put_motif(sp, ["s"], {"s": WHITE}, -6, d=4)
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
