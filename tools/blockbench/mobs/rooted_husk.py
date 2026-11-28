"""Rooted Husk: a vanilla husk whose body living roots have grown through.

Hitbox 1.10 x 2.15. Build (faces -Z, model left = +X): the vanilla husk's head, robe, arms and
legs in their exact vanilla sizes and positions, plus inflated outer layers (head, robe, sleeves,
trousers) that carry the roots: they climb from the ground up the legs, across the robe to the
shoulders, wrap the head cloth and break out as branched root antlers (brow tine, back tine, forked
tip). A root mass bursts from the upper back with three tendrils, rootlets spread at the feet, a torn
tail of the head cloth hangs from its knot at the back of the head.
Weapon: a stone axe held the way vanilla holds a tool (haft through the fist, root lashing, stone
cheek, knapped bit). The chop is a two-handed overhead swing like chopping wood.
Motion: a heavy, root-bound shamble: short steps, the body rolls over each foot.

Texture: vanilla texel density (1 texel per model pixel), painted deliberately, no per-texel noise.
Husk palette: sand-tan head cloth wrapped in stepped diagonal bands with a frayed hem, a robe with
an overlapping wrap seam, hanging folds and a rope sash, sleeves torn to ragged edges, dark trousers
with a worn knee and a ragged hem over bare feet, grey-brown dried skin with short cracks (dark
split + lit flake edge), a sunken face with glowing green eye slits. Roots: a lit ridge in the middle,
a lit upper and dark lower flank, bark furrows every 3 px, knots with a pale rim, a cast shadow on
the cloth under each strand. Moss tufts with tiny leaves sit where roots cross the shoulders, the head
and the antler bases.
"""
from __future__ import annotations

import math
from types import SimpleNamespace

from surface import hash01, hexc, texels
from umr_mob import Bone, box, clip, cycle, death_topple, hurt_flinch, kf, strike, to_geo_hd, wave


# Antlers lean outwards: in GeckoLib a positive Z tips a +X (left) upright part outwards.
def bones() -> list[Bone]:
    return [
        Bone("root", None, (0, 0, 0)),
        Bone("body", "root", (0, 12, 0), rotation=(5, 0, 0), cubes=[box(-4, 12, -2, 8, 12, 4)]),
        Bone("body_layer", "body", (0, 12, 0), cubes=[box(-4, 12, -2, 8, 12, 4, inflate=0.3)]),
        # root mass bursting from the upper back: a gnarled core, a knotted boss and three tendrils
        Bone("back_roots", "body", (0, 18, 2), cubes=[box(-2.5, 16, 2.25, 5, 5, 2), box(-1.5, 17, 4.25, 3, 3, 1)]),
        # each tendril is a chain of three segments, every joint bends a little further, so it
        # curls like a growing root instead of standing out as a straight stick
        # (on the model-right half, so the cloth tail on the left does not hide it from behind)
        Bone("back_tendril_up", "back_roots", (-1.5, 20.5, 3.25), rotation=(-38, 0, -30), cubes=[
            box(-2, 20.5, 2.75, 1, 3, 1)]),
        Bone("back_tendril_up_mid", "back_tendril_up", (-1.5, 23.5, 3.25), rotation=(-8, 0, 16), cubes=[
            box(-2, 23.5, 2.75, 1, 2, 1)]),
        Bone("back_tendril_up_tip", "back_tendril_up_mid", (-1.5, 25.5, 3.25), rotation=(14, 0, 20), cubes=[
            box(-2, 25.5, 2.75, 1, 2, 1)]),
        Bone("back_tendril_side", "back_roots", (-2.5, 18.5, 3.25), rotation=(0, 0, -30), cubes=[
            box(-4.5, 18, 2.75, 2, 1, 1)]),
        Bone("back_tendril_side_mid", "back_tendril_side", (-4.5, 18.5, 3.25), rotation=(0, -14, 14), cubes=[
            box(-6.5, 18, 2.75, 2, 1, 1)]),
        Bone("back_tendril_side_tip", "back_tendril_side_mid", (-6.5, 18.5, 3.25), rotation=(0, -16, 20), cubes=[
            box(-8.5, 18, 2.75, 2, 1, 1)]),
        Bone("back_tendril_down", "back_roots", (0.5, 16, 3.25), rotation=(12, 0, 10), cubes=[
            box(0, 13, 2.75, 1, 3, 1)]),
        Bone("back_tendril_down_mid", "back_tendril_down", (0.5, 13, 3.25), rotation=(8, 0, -10), cubes=[
            box(0, 11, 2.75, 1, 2, 1)]),
        Bone("back_tendril_down_tip", "back_tendril_down_mid", (0.5, 11, 3.25), rotation=(10, 0, -10), cubes=[
            box(0, 9, 2.75, 1, 2, 1)]),
        Bone("head", "body", (0, 24, 0), rotation=(-6, 0, 0), cubes=[box(-4, 24, -4, 8, 8, 8)]),
        Bone("head_layer", "head", (0, 24, 0), cubes=[box(-4, 24, -4, 8, 8, 8, inflate=0.5)]),
        # torn tail of the head cloth, hanging from the knot at the back of the head
        # two segments: the lower half swings back under the upper one, so the strip hangs in a curve
        Bone("cloth_tail", "head", (1.5, 28.5, 4.5), rotation=(16, 0, 4), cubes=[
            box(0.5, 27.5, 4.25, 2, 2, 1), box(0.5, 25, 4.75, 3, 3, 0)]),
        Bone("cloth_tail_lower", "cloth_tail", (2, 25, 4.75), rotation=(-14, 0, -3), cubes=[
            box(0.5, 22, 4.75, 3, 3, 0)]),
        # root antlers: a gnarled beam with a forward brow tine, a back tine and a forked tip
        Bone("antler_left", "head", (2.5, 32.5, -1), rotation=(-10, 0, 20), cubes=[
            box(2, 32.5, -1.5, 1, 4, 1), box(2, 32.5, -1.5, 2, 1, 1)]),
        Bone("antler_left_brow", "antler_left", (2.5, 33.5, -1.5), rotation=(-35, 0, 0), cubes=[box(2, 33, -4.5, 1, 1, 3)]),
        Bone("antler_left_back", "antler_left", (2.5, 35.5, -0.5), rotation=(30, 0, 0), cubes=[box(2, 35, -0.5, 1, 1, 2)]),
        Bone("antler_left_tip", "antler_left", (2.5, 36.5, -1), rotation=(0, 0, 25), cubes=[
            box(2, 36.5, -1.5, 1, 2, 1), box(2, 38.5, -2.5, 1, 1, 1), box(2, 38.5, -0.5, 1, 1, 1)]),
        Bone("antler_right", "head", (-2.5, 32.5, -1), rotation=(-10, 0, -25), cubes=[
            box(-3, 32.5, -1.5, 1, 5, 1), box(-4, 32.5, -1.5, 2, 1, 1)]),
        Bone("antler_right_brow", "antler_right", (-2.5, 34.5, -1.5), rotation=(-40, 0, 0), cubes=[box(-3, 34, -4.5, 1, 1, 3)]),
        Bone("antler_right_back", "antler_right", (-2.5, 36.5, -0.5), rotation=(25, 0, 0), cubes=[box(-3, 36, -0.5, 1, 1, 2)]),
        Bone("antler_right_tip", "antler_right", (-2.5, 37.5, -1), rotation=(0, 0, -30), cubes=[
            box(-3, 37.5, -1.5, 1, 2, 1), box(-3, 39.5, -2.5, 1, 1, 1)]),
        Bone("arm_right", "body", (-5, 22, 0), cubes=[box(-8, 12, -2, 4, 12, 4)]),
        Bone("arm_right_layer", "arm_right", (-5, 22, 0), cubes=[box(-8, 12, -2, 4, 12, 4, inflate=0.3)]),
        # the haft runs through the fist across the palm; at rest the axe hangs from the relaxed
        # hand beside the leg, head low in front of the shin, the bit facing forward (AXE_REST)
        Bone("axe", "arm_right", (-6, 13, 0), rotation=AXE_REST, cubes=[
            box(-6.5, 12.5, -14, 1, 1, 18),          # haft: through the fist, butt knob behind
            box(-7, 12, 3.5, 2, 2, 1),               # butt knob
            box(-7, 11.5, -13, 2, 3, 4),             # root lashing round the head
            box(-7, 9, -12.5, 2, 3, 3),              # stone cheek, thick at the haft
            box(-6.5, 6.5, -13.5, 1, 3, 5),          # flared bit, knapped thin
            box(-6.5, 14.5, -12.5, 1, 2, 2)]),       # blunt poll on the back of the head
        Bone("arm_left", "body", (5, 22, 0), cubes=[box(4, 12, -2, 4, 12, 4)]),
        Bone("arm_left_layer", "arm_left", (5, 22, 0), cubes=[box(4, 12, -2, 4, 12, 4, inflate=0.3)]),
        Bone("leg_right", "root", (-1.9, 12, 0), cubes=[box(-3.9, 0, -2, 4, 12, 4)]),
        Bone("leg_right_layer", "leg_right", (-1.9, 12, 0), cubes=[box(-3.9, 0, -2, 4, 12, 4, inflate=0.3)]),
        Bone("rootlets_right", "leg_right", (-1.9, 0, 0), cubes=[box(-5, 0, -2.5, 2, 1, 1), box(-2.5, 0, -4, 1, 1, 2),
                                                                  box(-4, 0, 2, 1, 1, 2)]),
        Bone("leg_left", "root", (1.9, 12, 0), cubes=[box(-0.1, 0, -2, 4, 12, 4)]),
        Bone("leg_left_layer", "leg_left", (1.9, 12, 0), cubes=[box(-0.1, 0, -2, 4, 12, 4, inflate=0.3)]),
        Bone("rootlets_left", "leg_left", (1.9, 0, 0), cubes=[box(3, 0, -1.5, 2, 1, 1), box(1.5, 0, -4, 1, 1, 2),
                                                              box(3, 0, 2, 1, 1, 2)]),
    ]


def post_geo(geo: dict) -> None:
    """Vanilla texel density: per-face UVs at 1 texel per model pixel (the build only switches to
    per-face UVs for density > 1, the surface painter needs them)."""
    hd = to_geo_hd(bones(), "geometry.rooted_husk", 1, bounds=(2, 3), sizes=(64, 128, 256))
    geo.clear()
    geo.update(hd)


# ------------------------------------------------------------------------------------- palette
CLOTH = ["#6e5e3e", "#8c7a52", "#a8935f", "#c2a76c", "#d6bb80", "#ead09a"]   # husk sand cloth
SKIN = ["#2e271c", "#3f3627", "#4f4534", "#5e5442", "#6c6150", "#7e7361", "#938873"]  # dried husk skin
PANTS = ["#1f190f", "#2b2315", "#382d1b", "#463822", "#58482d"]
SASH = ["#2a2114", "#3c301d", "#56462a"]
MOUTH = "#17120b"
TOOTH = "#a99d7c"
BARK = ["#1a0f08", "#2e1b0f", "#462a17", "#5e3a20", "#7c4f2c", "#9c6a3e"]
MOSS = ["#2f4a16", "#4a6e22", "#6b952e", "#94bd40"]
LEAF = ["#5f8f2a", "#a8d257"]
WOOD = ["#4a311d", "#6a4a2b", "#8a6538", "#a67e4a"]
STONE = ["#3c3c40", "#56565a", "#727275", "#929292", "#b8b7b2", "#d9d8d2"]
EYE = {"dim": "#5ea824", "mid": "#a6e443", "hot": "#e6ffa0"}

_FACE = {(0, 0, -1): "north", (0, 0, 1): "south", (1, 0, 0): "west", (-1, 0, 0): "east",
         (0, 1, 0): "up", (0, -1, 0): "down"}


def _c(h):
    return hexc(h)


def _ctx(bone, cube, p, n):
    """Where a texel sits: face, cube-local column/row indices, ring coordinate around the sides."""
    face = _FACE[tuple(n)]
    (ox, oy, oz), (sx, sy, sz) = cube["origin"], cube["size"]
    cx = min(max(math.floor(p[0] - ox), 0), max(sx - 1, 0))
    cy = min(max(math.floor(p[1] - oy), 0), max(sy - 1, 0))
    cz = min(max(math.floor(p[2] - oz), 0), max(sz - 1, 0))
    # ring around the sides, continuous: north (x min->max), west (z min->max), south, east
    a = {"north": cx, "west": sx + cz, "south": sx + sz + (sx - 1 - cx), "east": 2 * sx + sz + (sz - 1 - cz)}.get(face, 0)
    return SimpleNamespace(bone=bone, face=face, cx=cx, cy=cy, cz=cz, sx=sx, sy=sy, sz=sz, a=a, ring=2 * (sx + sz),
                           side=face not in ("up", "down"), p=p, n=n, top=cy == sy - 1, bottom=cy == 0, cube=cube)


# ------------------------------------------------------------------------------------- roots
# Strands on the base surfaces (geo coordinates). Each: (points, half width, knot vertex indices).
ROOTS = [
    # from the ground up the left leg front, across the robe to the right shoulder, down the right sleeve
    ([(2.6, 0, -2), (1.6, 3, -2), (2.6, 6.5, -2), (1.4, 9.5, -2), (0.5, 12, -2), (-0.8, 14.5, -2), (-2, 17.5, -2),
      (-3, 20.5, -2), (-3.6, 23.6, -2), (-4.6, 24, -1.2), (-6.4, 24, 0.2), (-8, 22.6, 0.8), (-8, 19.5, 0),
      (-8, 16.5, -0.8), (-7.2, 14, -2)], 0.8, (2, 5, 8, 12)),
    # up the right leg back into the root mass
    ([(-2.4, 0, 2), (-2.0, 3, 2), (-2.9, 6, 2), (-1.6, 9, 2), (-0.6, 12, 2), (-0.2, 14.5, 2), (0, 16.5, 2)], 0.8, (2, 4)),
    # up the left leg back, over the hip and into the root mass from the other side
    ([(2.2, 0, 2), (2.9, 3.4, 2), (1.8, 6.6, 2), (2.6, 9.6, 2), (2.0, 12, 2), (1.6, 14.4, 2), (1.2, 16.4, 2)], 0.5, (4,)),
    # from the root mass over the left shoulder and down the outer left sleeve
    ([(1.5, 20.5, 2), (3.0, 22.5, 2), (3.8, 23.7, 2), (5.0, 24, 1.2), (6.8, 24, 0), (8, 22.4, -0.4), (8, 19.2, 0.4),
      (8, 16.2, -0.4), (8, 14.4, 0.8)], 0.75, (4, 6)),
    # around the right leg's outer side and up the left leg's outer side
    ([(-3.9, 0, 0.4), (-3.9, 2.6, -0.6), (-3.9, 5.4, 0.6), (-3.9, 8.2, -0.4), (-3.9, 10, 0.4)], 0.65, (2,)),
    ([(3.9, 0, 1.2), (3.9, 2.4, 0.2), (3.9, 4.6, 0.8)], 0.6, ()),
    # head: up the back of the cloth, over the crown to both antler roots
    ([(-1.5, 24, 4), (-2.0, 26.5, 4), (-1.0, 29, 4), (-1.2, 31.4, 4), (-1.5, 32, 2.5), (-2.4, 32, 0.4),
      (-2.5, 32, -1)], 0.75, (2, 5)),
    ([(-1.2, 31.4, 4), (0.8, 32, 2.4), (2.0, 32, 0.6), (2.5, 32, -1)], 0.65, ()),
    # a root band wrapped round the head cloth, slanting from the right temple to the left
    ([(-4, 31.4, -3.6), (-4, 30.6, -1.0), (-4, 29.6, 1.6), (-3.2, 29.2, 4), (-1.0, 28.6, 4)], 0.65, (2,)),
    ([(4, 29.0, -2.6), (4, 29.8, 0.4), (4, 30.6, 3.0), (3.0, 31.0, 4), (1.4, 30.6, 4)], 0.65, (1,)),
    # from the right antler root down over the forehead cloth to the temple
    ([(-2.5, 32, -1), (-3.0, 32, -3.4), (-3.4, 31.2, -4), (-3.6, 30.2, -4)], 0.6, ()),
]


def _closest(p, a, b):
    ab = [b[i] - a[i] for i in range(3)]
    ap = [p[i] - a[i] for i in range(3)]
    t = max(0.0, min(1.0, sum(ab[i] * ap[i] for i in range(3)) / max(1e-9, sum(v * v for v in ab))))
    q = [a[i] + t * ab[i] for i in range(3)]
    return math.dist(p, q), t, q


def _rasterise():
    """Pixel cells of every strand: the strand is sampled densely and every model-pixel cell it
    passes through becomes a ridge pixel (a clean 1 px line). Strands wider than 0.55 get a darker
    flank beside the ridge: under it where the strand runs flat, beside it where it climbs. Knot
    vertices are a dark pixel with a pale rim above. Returns {cell: (tone, arc length)}."""
    cells: dict = {}

    def put(cell, tone, s):
        rank = {"knot": 3, "rim": 2, "ridge": 1, "flank": 0}
        old = cells.get(cell)
        if old is None or rank[tone] > rank[old[0]]:
            cells[cell] = (tone, s)

    for pts, hw, knots in ROOTS:
        s = 0.0
        for a, b in zip(pts, pts[1:]):
            seg = math.dist(a, b)
            steps = max(2, int(seg * 12))
            steep = abs(b[1] - a[1]) > math.hypot(b[0] - a[0], b[2] - a[2])
            for k in range(steps + 1):
                t = k / steps
                q = [a[i] + t * (b[i] - a[i]) for i in range(3)]
                cell = tuple(math.floor(v) for v in q)
                put(cell, "ridge", s + t * seg)
                # on the robe front the strand stays a clean 1 px line, so the wrap seam and folds read
                robe_front = cell[2] == -2 and 12 <= cell[1] < 24 and -4 <= cell[0] < 4
                if hw > 0.55 and not robe_front:
                    if steep:
                        put((cell[0] + 1, cell[1], cell[2]), "flank", s + t * seg)
                        put((cell[0], cell[1], cell[2] + 1), "flank", s + t * seg)
                    else:
                        put((cell[0], cell[1] - 1, cell[2]), "flank", s + t * seg)
            s += seg
        for v in knots:
            cell = tuple(math.floor(c) for c in pts[v])
            put(cell, "knot", 0)
            put((cell[0], cell[1] + 1, cell[2]), "rim", 0)
    return cells


ROOT_CELLS = _rasterise()


def _bark_strand(p):
    """Strand bark at a surface point: lit ridge with a furrow every 3 px, darker flank, knots."""
    hit = ROOT_CELLS.get(tuple(math.floor(v) for v in p))
    if hit is None:
        return None
    tone, s = hit
    if tone == "knot":
        return _c(BARK[0])
    if tone == "rim":
        return _c(BARK[5])
    if tone == "flank":
        return _c(BARK[2])
    return _c(BARK[3] if math.floor(s) % 3 == 2 else BARK[4])


# moss tufts (centre, radius) where roots cross shoulders, head and antler roots; leaves (2 px)
MOSS_TUFTS = [((-5.4, 24, -0.6), 1.5), ((6.2, 24, 0.2), 1.4), ((-2.3, 32, 0.6), 1.4), ((1.6, 32, 1.6), 1.2),
              ((-4, 31.6, -2.6), 1.1), ((4, 30.4, 1.6), 1.0), ((0.4, 21, 4.25), 1.2), ((2.4, 0.6, -2), 0.9)]
LEAVES = [((-6.5, 24, -1.5), (-6.5, 23.5, -2)), ((5.5, 24, 1.5), (4.5, 24, 1.5)), ((-3.5, 32, 1.5), (-3.5, 31.5, 2)),
          ((2.5, 32, 2.5), (3.5, 31.5, 2.5)), ((-0.5, 21, 4.25), (-1.5, 21, 4.25))]


def _moss(p, n):
    for a, b in LEAVES:
        if math.dist(p, a) < 0.6:
            return _c(LEAF[1])
        if math.dist(p, b) < 0.6:
            return _c(LEAF[0])
    if n[1] < 0:
        return None
    for c, r in MOSS_TUFTS:
        d = math.dist(p, c)
        if d < r:
            if d < 0.6:
                return _c(MOSS[3])
            if n[1] > 0:
                return _c(MOSS[2])
            return _c(MOSS[1] if p[1] > c[1] - 0.9 else MOSS[0])
    return None


# ------------------------------------------------------------------------------------- skin
def _crack(c):
    """Dried skin: one short crack per 4x4 cell of the ring (dark split + lit flake edge) or None."""
    seed = sum(map(ord, c.bone.split("_")[0]))
    ca, cy = c.a // 4, c.cy // 4
    k = hash01(ca, cy, seed, 7)
    if k < 0.35:
        return None
    oa, oy = 1 + int(hash01(ca, cy, seed, 8) * 2), 1 + int(hash01(ca, cy, seed, 9) * 2)
    da, dy = c.a - (ca * 4 + oa), c.cy - (cy * 4 + oy)
    shape = ((0, 1), (0, 0), (1, -1)) if k < 0.7 else ((0, 1), (1, 0), (1, -1))
    if (da, dy) in shape:
        return _c(SKIN[1])
    if (da, dy) == (shape[0][0] - 1, shape[0][1]):
        return _c(SKIN[5])  # raised flake edge, lit from above-left
    return None


def _skin(c, base=3):
    if c.face == "up":
        return _c(SKIN[base + 1])
    if c.face == "down":
        return _c(SKIN[1])
    k = _crack(c)
    if k:
        return k
    return _c(SKIN[base])


# ------------------------------------------------------------------------------------- head
def _cloth_band(c, k):
    """Stepped diagonal wrap bands of the head cloth: light crest, body, dark fold line."""
    band = (c.cy + k // 2) % 4
    return _c(CLOTH[4] if band == 3 else CLOTH[1] if band == 0 else CLOTH[3] if band == 2 else CLOTH[2])


# rows of cloth hanging below the top on the head sides, from the face (z min) to the back
SIDE_CLOTH = [3, 3, 4, 4, 5, 6, 8, 8]


def _head(c):
    f, x, y = c.face, c.cx, c.cy          # x 0..7 from model right (-X), y 0..7 from the chin
    if f == "north":
        r = 7 - y                          # row from the top of the face
        if r == 0:
            return _c(CLOTH[3] if x in (3, 4) else CLOTH[4])
        if r == 1:
            return _c(CLOTH[1] if x in (2, 5) else CLOTH[3] if x in (3, 4) else CLOTH[4] if x in (0, 7) else CLOTH[2])
        if r == 2:
            if x in (0, 7):
                return _c(CLOTH[2])
            if x in (1, 6):
                return _c(CLOTH[0])        # frayed hem at the temples
            return _c(SKIN[2] if x in (2, 5) else SKIN[1])  # shadow under the cloth
        if r == 3:
            if x in (0, 7):
                return _c(CLOTH[0] if x == 0 else CLOTH[1])  # loose fringe threads
            return _c(SKIN[4] if x in (3, 4) else SKIN[1])   # deep brows, lit brow ridge
        if r == 4:                          # glowing eye slits, hottest towards the nose
            if x in (2, 5):
                return (_c(EYE["hot"]), True)
            if x in (1, 6):
                return (_c(EYE["mid"]), True)
            return _c(SKIN[5] if x in (3, 4) else SKIN[2])
        if r == 5:
            if x == 3:
                return _c(SKIN[5])          # nose tip
            if x == 4:
                return _c(SKIN[3])
            if x in (1, 2, 5, 6):
                return _c(SKIN[2] if x in (1, 6) else SKIN[3])   # sunken cheeks below the eyes
            return _c(SKIN[3] if x == 7 else SKIN[1])          # crack down the right cheek
        if r == 6:
            if x == 3:
                return _c(TOOTH)
            if 2 <= x <= 5:
                return _c(MOUTH)            # dry gaping mouth
            return _c(SKIN[1] if x in (1, 6) else SKIN[3])
        return _c(SKIN[3] if x in (3, 4) else SKIN[2])          # chin, darker towards the jaw
    if f in ("west", "east"):
        col = c.cz                          # 0 = face side, 7 = back
        rows = SIDE_CLOTH[col]
        r = 7 - y
        if r < rows:
            if r == rows - 1 and rows < 8:
                return _c(CLOTH[0])         # frayed hem
            if r == 0:
                return _c(CLOTH[5] if col % 3 == 0 else CLOTH[4])
            return _cloth_band(c, col if f == "west" else 7 - col)
        if r == rows:
            return _c(SKIN[1])              # shadow under the hem
        if col == 0:
            return _c(SKIN[2])
        return _skin(c, 3)
    if f == "south":
        if y == 0:
            return _c(CLOTH[1])
        if (x, y) in ((4, 3), (4, 4)):
            return _c(CLOTH[5])             # the knot's lit wraps
        if (x, y) in ((3, 3), (3, 4), (4, 2), (5, 3)):
            return _c(CLOTH[1])
        return _cloth_band(c, 7 - x)
    if f == "up":                           # crown: wraps spiral round a centre
        z = c.cz
        if (x, z) in ((3, 4), (4, 3)):
            return _c(CLOTH[1])
        band = (z + x // 2) % 4
        return _c(CLOTH[5] if band == 3 else CLOTH[2] if band == 0 else CLOTH[4])
    return _c(CLOTH[1] if c.cz >= 6 else SKIN[1])   # underside: neck skin, cloth at the back


def _cloth_tail(c):
    if c.cube["size"][2] == 1:              # the knot
        if c.face == "up":
            return _c(CLOTH[5])
        return _c(CLOTH[4] if c.cy == 1 else CLOTH[1])
    if c.face not in ("north", "south"):
        return None
    col = c.cx if c.face == "south" else 2 - c.cx
    length = [6, 5, 4][col]                 # torn, longest strip on the inside
    r = math.floor(28 - c.p[1])             # rows from the top of the strip, over both segments
    if r >= length:
        return None
    if r == length - 1:
        return _c(CLOTH[0])
    if c.face == "north":
        return _c(CLOTH[1])                 # inner side in shadow
    return _c(CLOTH[4] if col == 1 and r < 2 else CLOTH[1] if col == 2 and r > 0 else CLOTH[3])


# ------------------------------------------------------------------------------------- robe
def _seam_x(y):
    """Wrap seam of the robe front: from the collar (x 5) down to the left hip (x 1)."""
    return round(5 - (10 - y) * 4 / 7)


def _robe(c):
    f, x, y = c.face, c.cx, c.cy           # x 0..7 from -X, y 0..11 from the sash
    if f == "up":
        return _c(CLOTH[4])
    if f == "down":
        return _c(SASH[0])
    if y == 1:                              # rope sash
        if f == "north" and x in (5, 6):
            return _c(CLOTH[2] if x == 5 else CLOTH[1])         # knot
        return _c(SASH[2] if c.a % 3 == 0 else SASH[1])
    if y == 0:
        if f == "north" and x == 5:
            return _c(CLOTH[1])                                 # knot end
        return _c(SASH[0])
    if y == 2:
        return _c(CLOTH[2])                 # robe blouses over the sash
    if f == "north":
        if y == 11:
            if x in (3, 4):
                return _c(SKIN[1])          # neck in the collar opening
            return _c(CLOTH[1] if x in (2, 5) else CLOTH[2])    # collar edge / shadow under the head
        if y == 10 and x == 4:
            return _c(SKIN[2])
        sx = _seam_x(y)
        if x == sx:
            return _c(CLOTH[1])             # wrap seam
        if x == sx + 1:
            return _c(CLOTH[4])             # lit edge of the overlapping panel
        if (x, y) == (6, 5):
            return _c(MOUTH)                # small tear
        if (x, y) == (6, 6):
            return _c(CLOTH[1])
        if x == 7 and 3 <= y <= 9:
            return _c(CLOTH[2])             # flank turning away
        if x == 0 and 3 <= y <= 9:
            return _c(CLOTH[2])
        return _c(CLOTH[3])
    if f == "south":
        i = 7 - x
        if y == 11:
            return _c(CLOTH[2])
        if i in (2, 5) and 3 <= y <= 9:
            return _c(CLOTH[1])             # folds from the shoulder blades
        if i in (3, 4) and 4 <= y <= 8:
            return _c(CLOTH[4])
        return _c(CLOTH[3] if y > 3 else CLOTH[2])
    if c.cz == 2 and 3 <= y <= 9:
        return _c(CLOTH[1])                 # side seam
    return _c(CLOTH[2])                     # flanks sit in the shadow of the arms


# ------------------------------------------------------------------------------------- arms
SLEEVE = [4, 5, 4, 3, 4, 4, 5, 6, 5, 4, 3, 4, 5, 4, 4, 3]   # rows of sleeve per ring column (torn)


def _arm(c, right):
    f, y = c.face, c.cy
    inner = (f == "west") if right else (f == "east")        # the side facing the body
    if f == "up":
        return _c(CLOTH[4])
    if f == "down":
        return _c(SKIN[1])
    r = 11 - y
    rows = SLEEVE[c.a % 16]
    if r < rows:
        if r == rows - 1:
            return _c(CLOTH[0])             # ragged hem
        if r == 0:
            return _c(CLOTH[3] if inner else CLOTH[5])
        if r == 2 and c.a % 4 == 1:
            return _c(CLOTH[1])             # crease
        return _c(CLOTH[1] if inner else CLOTH[3] if r < 3 else CLOTH[2])
    if r == rows:
        return _c(SKIN[1])                  # shadow under the hem
    if y <= 2:                              # fist
        if f == "north":
            if y == 2:
                return _c(SKIN[5] if c.cx % 2 == 0 else SKIN[3])   # knuckles
            if y == 1:
                return _c(SKIN[1] if c.cx in (1, 3) else SKIN[3])  # finger gaps
            return _c(SKIN[2])
        return _c(SKIN[2] if y == 0 else SKIN[3])
    if inner:
        return _c(SKIN[2])
    return _skin(c, 3)


# ------------------------------------------------------------------------------------- legs
FEET = [3, 4, 3, 3, 4, 3, 3, 4, 3, 3, 4, 3, 3, 3, 4, 3]     # bare skin rows above the sole (ragged hem)


def _leg(c, right):
    f, y = c.face, c.cy
    inner = (f == "west") if right else (f == "east")
    if f == "up":
        return _c(PANTS[2])
    if f == "down":
        return _c(SKIN[0])
    feet = FEET[c.a % 16]
    if y < feet:
        if f == "north" and y == 0:
            return _c(SKIN[4] if c.cx % 2 == 0 else SKIN[1])   # toes
        if f == "north" and y == 1:
            return _c(SKIN[4])
        if y == feet - 1:
            return _c(SKIN[1])              # shadow under the hem
        return _c(SKIN[2] if inner else SKIN[3])
    if y == feet:
        return _c(PANTS[0])                 # ragged hem
    if y == 11:
        return _c(PANTS[1])                 # under the sash
    if inner:
        return _c(PANTS[1])
    if f == "north":
        if c.cx in (1, 2) and y in (6, 7):
            return _c(PANTS[4] if y == 7 else PANTS[3])        # worn knee
        if c.cx == (1 if right else 2) and y > 7:
            return _c(PANTS[3])             # crease
    if f == "south" and y == 8 and c.cx in (1, 2):
        return _c(PANTS[1])                 # crease behind the knee
    return _c(PANTS[2])


# ------------------------------------------------------------------------------------- bark parts
def _bark_part(c):
    """1 px wide roots (antlers, tendrils, rootlets): lit top, lit +X flank, dark back, furrows
    every 3 px along the length, pale end grain at the tips."""
    size = c.cube["size"]
    long_axis = max(range(3), key=lambda i: size[i])
    along = (c.cx, c.cy, c.cz)[long_axis]
    if c.face == "up":
        return _c(BARK[5] if long_axis == 1 else BARK[4] if c.bone.startswith("antler") else BARK[3])
    if c.face == "down":
        return _c(BARK[1])
    end = {0: ("west", "east"), 1: (), 2: ("north", "south")}[long_axis]
    if c.face in end:
        return _c(BARK[3])
    furrow = along % 3 == 2
    if c.face in ("west", "north") and long_axis != 2 or c.face == "west":
        return _c(BARK[2] if furrow else BARK[4])
    return _c(BARK[1] if furrow else BARK[2])


def _root_mass(c):
    """Back root mass: interwoven diagonal strands with dark gaps, lit tops."""
    if c.face == "up":
        return _c(BARK[4] if (c.cx + c.cz) % 3 else BARK[2])
    if c.face == "down":
        return _c(BARK[0])
    i = c.a
    j = c.cy
    if c.cube["size"][2] == 1:              # the knotted boss
        if c.face == "south":                # a burl: lit bulge, ring, dark corners
            if (c.cx, c.cy) == (1, 1):
                return _c(BARK[5])
            if c.cx == 1 or c.cy == 1:
                return _c(BARK[4] if c.cy >= 1 else BARK[3])
            return _c(BARK[2] if c.cy == 2 else BARK[1])
        return _c(BARK[3] if c.cy > 0 else BARK[1])
    k = (i + 2 * j) % 5 if (j // 2) % 2 == 0 else (i - 2 * j) % 5
    if k == 0:
        return _c(BARK[1])
    if k == 2:
        return _c(BARK[5] if j >= 3 else BARK[4])
    return _c(BARK[3] if k == 1 else BARK[2])


# ------------------------------------------------------------------------------------- axe
def _axe(c):
    (ox, oy, oz), size = c.cube["origin"], tuple(c.cube["size"])
    f = c.face
    if size == (1, 1, 18):                  # haft: worn wood, grain, dark at the fist
        z = c.cz
        if f in ("north", "south"):
            return _c(WOOD[0])              # end grain
        if 10 <= z <= 14:
            return _c(BARK[3] if z % 2 else BARK[1])  # root wound round the grip
        if f == "up":
            return _c(WOOD[3] if z % 4 else WOOD[2])
        if f == "down":
            return _c(WOOD[0])
        return _c(WOOD[0] if z % 4 == 3 else WOOD[2] if f == "west" else WOOD[1])
    if size == (2, 2, 1):                   # butt knob: a root knot
        return _c(BARK[4] if f == "up" else BARK[0] if (f == "south" and (c.cx, c.cy) == (1, 0)) else BARK[2])
    if size == (2, 3, 4):                   # lashing: wound bands of root
        if f in ("west", "east", "up", "down"):
            return _c(BARK[4] if c.cz % 2 == 0 and f != "down" else BARK[1])
        return _c(BARK[3] if (c.cx + c.cy) % 2 == 0 else BARK[1])
    if size == (2, 3, 3):                   # stone cheek: facets lit top-left, dark bottom-right
        if f == "up":
            return _c(STONE[3])
        if f == "down":
            return _c(STONE[0])
        if f in ("west", "east"):
            s = c.cz + (2 - c.cy)
            return _c(STONE[4] if s == 0 else STONE[3] if s == 1 else STONE[2] if s == 2 else STONE[1])
        return _c(STONE[2] if c.cy == 2 else STONE[1])
    if size == (1, 3, 5):                   # knapped bit: scalloped flake scars, pale edge
        if f == "down":
            return _c(STONE[5])
        if f == "up":
            return _c(STONE[1])
        if f in ("west", "east"):
            if c.cy == 0:
                return _c(STONE[5] if c.cz % 2 == 0 else STONE[4])   # the sharp edge
            if c.cy == 1:
                return _c(STONE[3] if c.cz % 2 == 0 else STONE[2])   # flake scars
            return _c(STONE[1] if c.cz in (0, 4) else STONE[2])
        return _c(STONE[3] if c.cy == 0 else STONE[1])
    # poll: blunt stone back
    if f == "up":
        return _c(STONE[4])
    if f == "down":
        return _c(STONE[0])
    return _c(STONE[2] if c.cy == 1 else STONE[1])


# ------------------------------------------------------------------------------------- dispatch
def _base(c):
    b = c.bone
    if b == "head":
        return _head(c)
    if b == "body":
        return _robe(c)
    if b in ("arm_right", "arm_left"):
        return _arm(c, b == "arm_right")
    if b in ("leg_right", "leg_left"):
        return _leg(c, b == "leg_right")
    return None


def _layer(c):
    p = c.p
    m = _moss(p, c.n)
    if m:
        return m
    return _bark_strand(p)


def _paint(c):
    b = c.bone
    if b.endswith("_layer"):
        return _layer(c)
    if b == "axe":
        return _axe(c)
    if b in ("cloth_tail", "cloth_tail_lower"):
        return _cloth_tail(c)
    if b == "back_roots":
        return _moss(c.p, c.n) or _root_mass(c)
    if b.startswith(("antler", "back_tendril", "rootlets")):
        if b in ("antler_left", "antler_right") and c.face == "up" and c.cy == 0 and c.cube["size"][0] == 2:
            return _c(MOSS[2])              # moss on the antler roots
        return _bark_part(c)
    return _base(c)


def _material(p, cube, name):
    for tx, ty, point, normal in texels(cube):
        out = _paint(_ctx(name, cube, point, normal))
        colour, glow = out if isinstance(out, tuple) and len(out) == 2 and not isinstance(out[0], int) else (out, False)
        if colour is None:
            continue
        p.img.putpixel((tx, ty), colour)
        if glow:
            p.glow.putpixel((tx, ty), colour)


# ------------------------------------------------------------------------------------- animation
# tendril chains: (base bone, sway axis weights); the wave runs out along the chain with a lag
TENDRILS = {"back_tendril_up": (1, -1), "back_tendril_side": (0, -1), "back_tendril_down": (1, 1)}


def _tendril_sway(length: float, reps: int, amp: float) -> dict:
    """Sway of the three-segment back tendrils: each segment lags behind the one it hangs on and
    swings a little further, so the bend travels out to the tip like a whip."""
    out = {}
    for base, (wx, wz) in TENDRILS.items():
        for k, seg in enumerate((base, base + "_mid", base + "_tip")):
            a, lag = amp * (2 + 1.5 * k), 0.12 * k + (0.3 if "side" in base else 0)
            out[seg] = {"rotation": cycle(length, 8 * reps, lambda ph, a=a, lag=lag, wx=wx, wz=wz: [
                wx * a * wave((ph * reps) % 1.0, lag), 0, wz * 1.2 * a * wave((ph * reps) % 1.0, lag + 0.25)])}
    return out


AXE_REST = (-65, -4, 182)   # hanging carry (solved with FK): head down/forward, bit forward
CHOP = {
    # wind-up: arms up and back past the vertical, both fists behind the head (they cannot get over
    # it with 12 px arms), the axe hanging down the back, bit facing back/up
    "windup": {"arm_right": [-205, 18, 33], "axe": [-10, 0, 37], "arm_left": [-231, -29, -29]},
    # hit: both fists together in front of the belly, haft forward-down, bit leading
    "hit": {"arm_right": [-30, -45, -49], "axe": [65, 1, 62], "arm_left": [-59, 2, 40]},
    "over": {"arm_right": [-17, -27, -58], "axe": [65, -1, 62], "arm_left": [-41, 0, 30]},
}


def clips() -> dict:
    def axe_off(abs_rot):
        return [abs_rot[i] - AXE_REST[i] for i in range(3)]

    idle = {"body": {"rotation": cycle(3.2, 8, lambda ph: [1.5 * wave(ph), 0, 1.2 * wave(ph, 0.3)])},
            "head": {"rotation": cycle(4.8, 12, lambda ph: [3 * wave(ph, 0.3), 16 * wave(ph), 4 * wave(ph, 0.6)])},
            "arm_left": {"rotation": cycle(3.2, 8, lambda ph: [-8 + 3 * wave(ph), 0, 2])},
            "arm_right": {"rotation": cycle(3.2, 8, lambda ph: [-10 + 2 * wave(ph, 0.2), 0, 5])},
            "axe": {"rotation": cycle(3.2, 8, lambda ph: [3 * wave(ph, 0.45), 0, 0])},   # the axe sways in the slack grip
            "antler_left_tip": {"rotation": cycle(3.2, 6, lambda ph: [0, 0, 2 * wave(ph)])},
            "antler_right_tip": {"rotation": cycle(3.2, 6, lambda ph: [0, 0, -2 * wave(ph, 0.4)])},
            "cloth_tail": {"rotation": cycle(3.2, 8, lambda ph: [3 * wave(ph, 0.4), 0, 4 * wave(ph, 0.15)])},
            "cloth_tail_lower": {"rotation": cycle(3.2, 8, lambda ph: [4 * wave(ph, 0.55), 0, 3 * wave(ph, 0.3)])}}
    idle.update(_tendril_sway(3.2, 1, 1.0))

    # Root-bound shamble: short heavy steps, the body rolls over the standing foot, arms barely swing.
    period = 1.5
    walk = {"root": {"position": cycle(period, 16, lambda ph: [0, -0.35 * abs(wave(ph)), 0])},
            "body": {"rotation": cycle(period, 16, lambda ph: [3.5 + 1.5 * wave(2 * ph), 5 * wave(ph), 3.5 * wave(ph)])},
            "head": {"rotation": cycle(period, 16, lambda ph: [-2 + 2.5 * wave(2 * ph, 0.5), -4 * wave(ph), -2 * wave(ph)])},
            "leg_left": {"rotation": cycle(period, 16, lambda ph: [24 * wave(ph), 0, 0])},
            "leg_right": {"rotation": cycle(period, 16, lambda ph: [-24 * wave(ph), 0, 0])},
            "arm_left": {"rotation": cycle(period, 16, lambda ph: [-10 - 16 * wave(ph), 0, 3])},
            "arm_right": {"rotation": cycle(period, 16, lambda ph: [-12 + 10 * wave(ph), 0, 5])},
            # the hanging axe lags behind the arm swing like a pendulum
            "axe": {"rotation": cycle(period, 16, lambda ph: [-6 * wave(ph, 0.12), 0, 0])},
            "cloth_tail": {"rotation": cycle(period, 16, lambda ph: [2 + 5 * wave(2 * ph, 0.6), 0, 6 * wave(ph, 0.2)])},
            "cloth_tail_lower": {"rotation": cycle(period, 16, lambda ph: [4 + 6 * wave(2 * ph, 0.75), 0, 5 * wave(ph, 0.35)])}}
    walk.update(_tendril_sway(period, 2, 1.8))   # every step jolts the roots, twice per stride

    # Chopping wood, two-handed: the left hand closes on the haft right in front of the right fist,
    # both arms lift the axe over the head (head of the axe behind the back, the bit up), then
    # swing it down in front with the weight (bit leading, haft through both fists all the way).
    # Poses solved with forward kinematics on the built geo (CHOP: absolute arm and axe rotations).
    w, h, o = CHOP["windup"], CHOP["hit"], CHOP["over"]
    chop = strike((0.38, 0.52, 0.64, 1.0), {
        "arm_right": (w["arm_right"], h["arm_right"], o["arm_right"]),
        "arm_left": (w["arm_left"], h["arm_left"], o["arm_left"]),
        "axe": (axe_off(w["axe"]), axe_off(h["axe"]), axe_off(o["axe"])),
        "body": ([-13, 0, 0], [19, 0, 0], [11, 0, 0]),
        "head": ([-16, 0, 0], [6, 0, 0], [-4, 0, 0]),
        "leg_left": ([-14, 0, 0], [-26, 0, 0], [-16, 0, 0]),
        "leg_right": ([10, 0, 0], [18, 0, 0], [10, 0, 0]),
        "cloth_tail": ([-12, 0, 0], [30, 0, 0], [12, 0, 0])})
    hurt = hurt_flinch("body", 12)
    hurt["bones"]["head"] = {"rotation": kf({0: [0, 0, 0], 0.08: [-10, -8, 0], 0.3: [0, 0, 0]})}
    death = death_topple("root", lift=4, roll=90, length=1.2)
    death["bones"]["head"] = {"rotation": kf({0: [0, 0, 0], 0.5: [8, 0, -6], 0.8: [14, 0, -10], 1.2: [14, 0, -10]})}
    death["bones"]["arm_right"] = {"rotation": kf({0: [0, 0, 0], 0.5: [-30, 0, 10], 0.8: [-12, 0, 24], 1.2: [-12, 0, 24]})}
    return {"idle": clip(3.2, idle, loop=True), "walk": clip(period, walk, loop=True),
            "attack": clip(1.0, chop), "hurt": hurt, "death": death}


SPEC = {
    "name": "Rooted Husk", "name_de": "Verwurzelter Wüstenzombie", "faction": "Living",
    "summary": "Vanilla-Husk, von Wurzeln durchwachsen: Wurzeln klettern auf den Aussenschichten vom Boden über Beine, Robe und Kopftuch bis zu einem kleinen Wurzelgeweih. Hält die Steinaxt richtig in der Faust und schlägt sie beidhändig nieder wie beim Holzhacken.",
    "abilities": ["Beidhändiger Axthieb mit Ausholbewegung", "Wurzeln auf allen Aussenschichten", "Leuchtende Augenschlitze"],
    "sounds": ["rooted_husk/ambient", "rooted_husk/hurt", "rooted_husk/death"],
    "density": 1, "post_geo": post_geo, "bones": bones, "clips": clips, "scale": 1.0, "bounds": (2, 3),
    "materials": [("*", _material)],
}
