"""Rooted Husk: a vanilla Minecraft husk that living roots have overgrown.

Hitbox 1.10 x 2.15. Build (faces -Z, model left = +X): the vanilla husk in its exact vanilla sizes
and places - 8x8x8 head, 8x12x4 robe, 4x12x4 arms and legs - with the limbs split at elbow and knee
(two 4x6x4 halves each, so they still read as normal 4-wide Minecraft limbs). The roots are a few
strong 3D shapes: branched root antlers growing out of the head cloth (beam, brow tine, back tine,
forked tip, a leaf on each), a thick root strand wrapped round the left forearm (fed by a strand
down the outer upper arm from the shoulder) and one wrapped round the right leg (climbing out of the
ground), a root mass on the back with three curling tendrils, rootlets spreading at both feet, a moss
pad with a crossed-plane sprout on the left shoulder. The torn tail of the head cloth hangs from its
knot at the back of the head.
Weapon: the stone axe of the approved design (haft, butt knob, root lashing, stone cheek, knapped
bit, blunt poll) runs through the right fist. At rest it hangs from the hand beside the leg; the
attack is a two-handed overhead chop with both fists on the haft (poses solved with forward
kinematics, CHOP).

Texture: vanilla texel density (1 texel per model pixel), density 2 only on the face. Vanilla husk
palette, painted deliberately without noise: sand head cloth in stepped wrap bands with a frayed hem,
a robe with a V collar, a wrap seam and a rope sash over dark trousers, sleeves torn to a ragged edge,
grey-brown dried skin, bare shins and toes below the ragged trouser hem; the vanilla husk face with
the eyes as glowing green slits (glowmask), a nose and a small mouth line. Roots: lit top flank,
dark lower flank, bark furrows every 3 px.
"""
from __future__ import annotations

import math
from types import SimpleNamespace

from surface import hexc
from umr_mob import Bone, box, clip, kf, to_geo_hd


# ------------------------------------------------------------------------------------- rest pose
REST_ROT = {
    "body": (3, 0, 0), "head": (-3, 0, 0),
    "arm_left": (-16, 0, -4), "arm_left_lower": (-18, 0, 0),
    "arm_right": (-4, 0, 3), "arm_right_lower": (-8, 0, 0),
}
AXE_REST = (-58, -4, 182)   # hanging carry: head low in front of the shin, bit forward

# Cube tags: (bone, origin, size) -> painter tag
TAGS: dict = {}


def _bone(name, parent, pivot, rotation=None, cubes=()):
    out = []
    for tag, cube in cubes:
        TAGS[(name, tuple(round(v, 3) for v in cube[0]), tuple(cube[1]))] = tag
        out.append(cube)
    return Bone(name, parent, pivot, rotation if rotation is not None else REST_ROT.get(name, (0, 0, 0)), out)


def _antlers():
    """Root antlers out of the head cloth (the approved shape): a gnarled beam leaning outwards
    with a forward brow tine, a back tine and a forked tip, a moss-capped root knob at the base."""
    return [
        _bone("antler_left", "head", (2.5, 32, -1), (-10, 0, 20), [
            ("antler_knob", box(1.5, 31.5, -2, 2, 1, 2)), ("antler", box(2, 32.5, -1.5, 1, 4, 1))]),
        _bone("antler_left_brow", "antler_left", (2.5, 33.5, -1.5), (-35, 0, 0), [
            ("antler", box(2, 33, -4.5, 1, 1, 3))]),
        _bone("antler_left_back", "antler_left", (2.5, 35.5, -0.5), (30, 0, 0), [
            ("antler", box(2, 35, -0.5, 1, 1, 2))]),
        _bone("antler_left_tip", "antler_left", (2.5, 36.5, -1), (0, 0, 25), [
            ("antler", box(2, 36.5, -1.5, 1, 2, 1)), ("antler", box(2, 38.5, -2.5, 1, 1, 1)),
            ("antler", box(2, 38.5, -0.5, 1, 1, 1))]),
        _bone("leaf_left", "antler_left", (3, 35, -1), (0, -25, -15), [
            ("leaf", box(3, 34, -1, 3, 2, 0))]),
        _bone("antler_right", "head", (-2.5, 32, -1), (-10, 0, -25), [
            ("antler_knob", box(-3.5, 31.5, -2, 2, 1, 2)), ("antler", box(-3, 32.5, -1.5, 1, 5, 1))]),
        _bone("antler_right_brow", "antler_right", (-2.5, 34.5, -1.5), (-40, 0, 0), [
            ("antler", box(-3, 34, -4.5, 1, 1, 3))]),
        _bone("antler_right_back", "antler_right", (-2.5, 36.5, -0.5), (25, 0, 0), [
            ("antler", box(-3, 36, -0.5, 1, 1, 2))]),
        _bone("antler_right_tip", "antler_right", (-2.5, 37.5, -1), (0, 0, -30), [
            ("antler", box(-3, 37.5, -1.5, 1, 2, 1)), ("antler", box(-3, 39.5, -2.5, 1, 1, 1))]),
        _bone("leaf_right", "antler_right", (-3, 36, -1), (0, 25, 15), [
            ("leaf", box(-6, 35, -1, 3, 2, 0))]),
    ]


def _back_roots():
    """Root mass bursting from the upper back: a gnarled core, a knotted burl and three tendrils.
    Each tendril is a chain of three segments; every joint bends a little further, so it curls like
    a growing root (on the model-right half, the cloth tail hangs on the left)."""
    return [
        _bone("back_roots", "body", (0, 18, 2), cubes=[
            ("root_mass", box(-2.5, 15, 1.5, 5, 6, 2)), ("root_boss", box(-1.5, 16.5, 3.5, 3, 3, 1))]),
        _bone("back_tendril_up", "back_roots", (-1.5, 20.5, 2.5), (-38, 0, -30), [
            ("root", box(-2, 20.5, 2, 1, 3, 1))]),
        _bone("back_tendril_up_mid", "back_tendril_up", (-1.5, 23.5, 2.5), (-8, 0, 16), [
            ("root", box(-2, 23.5, 2, 1, 2, 1))]),
        _bone("back_tendril_up_tip", "back_tendril_up_mid", (-1.5, 25.5, 2.5), (14, 0, 20), [
            ("root", box(-2, 25.5, 2, 1, 2, 1))]),
        _bone("back_tendril_side", "back_roots", (-2.5, 19.5, 2.5), (-20, 0, -20), [
            ("root", box(-4.5, 19, 2, 2, 1, 1))]),
        _bone("back_tendril_side_mid", "back_tendril_side", (-4.5, 19.5, 2.5), (0, -14, 20), [
            ("root", box(-6.5, 19, 2, 2, 1, 1))]),
        _bone("back_tendril_side_tip", "back_tendril_side_mid", (-6.5, 19.5, 2.5), (0, -16, 34), [
            ("root", box(-8.5, 19, 2, 2, 1, 1))]),
        _bone("back_tendril_down", "back_roots", (0.5, 15.5, 2.5), (14, 0, 10), [
            ("root", box(0, 12.5, 2, 1, 3, 1))]),
        _bone("back_tendril_down_mid", "back_tendril_down", (0.5, 12.5, 2.5), (8, 0, -12), [
            ("root", box(0, 10.5, 2, 1, 2, 1))]),
        _bone("back_tendril_down_tip", "back_tendril_down_mid", (0.5, 10.5, 2.5), (10, 0, -14), [
            ("root", box(0, 8.5, 2, 1, 2, 1))]),
    ]


def _arms():
    return [
        # left arm: upper arm with the torn sleeve, a moss pad and a sprout on the shoulder and a root
        # coming over the shoulder and down the outer side to the elbow
        _bone("arm_left", "body", (5, 22, 0), cubes=[
            ("upper_arm", box(4, 18, -2, 4, 6, 4)),
            ("moss", box(3.5, 24, -2, 3, 1, 3)),
            ("sprout", box(4, 25, -0.5, 2, 2, 0)),
            ("sprout", box(5, 25, -1.5, 0, 2, 2)),
            ("wrap", box(6.5, 24, 0, 1, 1, 3)),
            ("wrap", box(7, 24, -1, 2, 1, 1)),
            ("wrap", box(8, 18, -1, 1, 6, 1))]),
        # left forearm: the root winds round it once (outer, front, back, outer), sunk half into the skin
        _bone("arm_left_lower", "arm_left", (6, 18, 0), cubes=[
            ("forearm", box(4, 12, -2, 4, 6, 4)),
            ("wrap", box(8, 17, -3, 1, 1, 4)),
            ("wrap", box(4, 16, -3, 4, 1, 1)),
            ("wrap", box(4, 14, 2, 4, 1, 1)),
            ("wrap", box(8, 13, -1, 1, 1, 4))]),
        _bone("arm_right", "body", (-5, 22, 0), cubes=[("upper_arm", box(-8, 18, -2, 4, 6, 4))]),
        _bone("arm_right_lower", "arm_right", (-6, 18, 0), cubes=[("forearm", box(-8, 12, -2, 4, 6, 4))]),
        # the stone axe, the haft through the right fist
        _bone("axe", "arm_right_lower", (-6, 13, 0), AXE_REST, [
            ("haft", box(-6.5, 12.5, -14, 1, 1, 18)),
            ("butt", box(-7, 12, 3.5, 2, 2, 1)),
            ("lashing", box(-7, 11.5, -13, 2, 3, 4)),
            ("cheek", box(-7, 9, -12.5, 2, 3, 3)),
            ("bit", box(-6.5, 6.5, -13.5, 1, 3, 5)),
            ("poll", box(-6.5, 14.5, -12.5, 1, 2, 2))]),
    ]


def _legs():
    return [
        _bone("leg_left", "root", (1.9, 12, 0), cubes=[("thigh", box(-0.1, 6, -2, 4, 6, 4))]),
        _bone("leg_left_lower", "leg_left", (1.9, 6, 0), cubes=[
            ("shin", box(-0.1, 0, -2, 4, 6, 4)),
            ("rootlet", box(3.9, 0, -1.5, 2, 1, 1)), ("rootlet", box(1.5, 0, -4, 1, 1, 2)),
            ("rootlet", box(2.9, 0, 2, 1, 1, 2))]),
        # right leg: a root climbs out of the ground and winds up round the shin and the thigh
        _bone("leg_right", "root", (-1.9, 12, 0), cubes=[
            ("thigh", box(-3.9, 6, -2, 4, 6, 4)),
            ("wrap", box(-3.9, 6.5, -3, 4, 1, 1)),
            ("wrap", box(-3.9, 8, 2, 4, 1, 1)),
            ("wrap", box(-4.9, 9, -1, 1, 1, 4)),
            ("wrap", box(-4.9, 10, -1, 1, 2, 1))]),
        _bone("leg_right_lower", "leg_right", (-1.9, 6, 0), cubes=[
            ("shin", box(-3.9, 0, -2, 4, 6, 4)),
            ("wrap", box(-4.9, 1, -3, 1, 1, 4)),
            ("wrap", box(-3.9, 2, -3, 4, 1, 1)),
            ("wrap", box(-3.9, 3.5, 2, 4, 1, 1)),
            ("wrap", box(-4.9, 4.5, -1, 1, 1, 4)),
            ("rootlet", box(-6.9, 0, -1.5, 2, 1, 1)), ("rootlet", box(-2.5, 0, -4, 1, 1, 2)),
            ("rootlet", box(-3.9, 0, 3, 1, 1, 2))]),
    ]


def bones() -> list[Bone]:
    TAGS.clear()
    b = [
        _bone("root", None, (0, 0, 0)),
        _bone("body", "root", (0, 12, 0), cubes=[("robe", box(-4, 12, -2, 8, 12, 4))]),
        _bone("head", "body", (0, 24, 0), cubes=[("head", box(-4, 24, -4, 8, 8, 8))]),
        # torn tail of the head cloth, hanging from the knot at the back of the head: two segments,
        # the lower half swings back under the upper one, so the strip hangs in a curve
        _bone("cloth_tail", "head", (1.5, 28.5, 4.5), (16, 0, 4), [
            ("tail_knot", box(0.5, 27.5, 4, 2, 2, 1)), ("tail", box(0.5, 25, 4.75, 3, 3, 0))]),
        _bone("cloth_tail_lower", "cloth_tail", (2, 25, 4.75), (-14, 0, -3), [
            ("tail", box(0.5, 22, 4.75, 3, 3, 0))]),
    ]
    return b + _antlers() + _back_roots() + _arms() + _legs()


def post_geo(geo: dict) -> None:
    """Per-face UVs: 1 texel per model pixel, 2 on the face."""
    hd = to_geo_hd(bones(), "geometry.rooted_husk", 1, bounds=(2, 3), sizes=(64, 128, 256),
                   face_density={"head:north": 2})
    geo.clear()
    geo.update(hd)


# ------------------------------------------------------------------------------------- palette
# taken from the vanilla husk texture, ordered dark -> light
CLOTH = ["#827455", "#9e8b60", "#b09864", "#c9ad70", "#d3b87d", "#e6cc94"]
SKIN = ["#3a3226", "#463d2c", "#524835", "#5d5543", "#6a5d4a", "#797061", "#8a8170"]
PANTS = ["#2a2214", "#332a19", "#3b2f1b", "#443720", "#54452a"]
SASH = ["#3c301d", "#56462a", "#6e5a38"]
LID = "#191919"
MOUTH = "#2c251b"
BARK = ["#1c120a", "#2e1d10", "#462c18", "#5e3c20", "#7a522e", "#9a6c3e"]
MOSS = ["#2f4a16", "#4a6e22", "#6b952e", "#94bd40"]
LEAF = ["#4f8a24", "#7cb83a", "#a8d257"]
WOOD = ["#4a311d", "#6a4a2b", "#8a6538", "#a67e4a"]
STONE = ["#3c3c40", "#56565a", "#727275", "#929292", "#b8b7b2", "#d9d8d2"]
EYE = {"mid": "#7fd636", "hot": "#d8ff8a"}
CLEAR = None


def _c(h):
    return hexc(h)


_N = {"north": (0, 0, -1), "south": (0, 0, 1), "west": (1, 0, 0), "east": (-1, 0, 0), "up": (0, 1, 0), "down": (0, -1, 0)}
_AXES = {"north": (0, 1), "south": (0, 1), "west": (2, 1), "east": (2, 1), "up": (0, 2), "down": (0, 2)}


def _texels(cube):
    """(tx, ty, ctx) for every texel: face, column i / row j in the face rect (row 0 = top), face
    size w x h, density, the surface point p in rest geo coordinates, cube-local pixel indices
    cx/cy/cz and a ring coordinate a that runs continuously round the four sides."""
    (x0, y0, z0), (sx, sy, sz) = cube["origin"], cube["size"]
    x1, y1, z1 = x0 + sx, y0 + sy, z0 + sz
    for face, uv in cube["uv"].items():
        (u0, v0), (w, h) = uv["uv"], uv["uv_size"]
        w, h = int(abs(w)), int(abs(h))
        den = w / max(1e-9, (sx, sy, sz)[_AXES[face][0]])
        for j in range(h):
            v = (j + 0.5) / h
            for i in range(w):
                u = (i + 0.5) / w
                p = {"north": (x0 + u * sx, y1 - v * sy, z0), "south": (x1 - u * sx, y1 - v * sy, z1),
                     "west": (x1, y1 - v * sy, z0 + u * sz), "east": (x0, y1 - v * sy, z1 - u * sz),
                     "up": (x1 - u * sx, y1, z0 + v * sz), "down": (x1 - u * sx, y0, z0 + v * sz)}[face]
                cx = min(max(math.floor(p[0] - x0), 0), max(sx - 1, 0))
                cy = min(max(math.floor(p[1] - y0), 0), max(sy - 1, 0))
                cz = min(max(math.floor(p[2] - z0), 0), max(sz - 1, 0))
                a = {"north": cx, "west": sx + cz, "south": sx + sz + (sx - 1 - cx),
                     "east": 2 * sx + sz + (sz - 1 - cz)}.get(face, 0)
                yield int(u0) + i, int(v0) + j, SimpleNamespace(
                    face=face, i=i, j=j, w=w, h=h, den=den, p=p, n=_N[face], o=(x0, y0, z0), s=(sx, sy, sz),
                    cx=cx, cy=cy, cz=cz, a=a, side=face not in ("up", "down"))


# ------------------------------------------------------------------------------------- painted roots
# A few strands painted on the robe that tie the 3D roots together (points on the cube faces):
# from the back root mass up to the left shoulder, and down to the right hip towards the leg root.
ROOTS = [
    ([(1.5, 19.5, 2), (2.6, 21.0, 2), (3.4, 22.6, 2), (3.9, 23.9, 2)], (1,)),
    ([(3.6, 24, 1.8), (3.6, 24, 0.4)], ()),
    ([(-1.5, 15.4, 2), (-2.4, 14.2, 2), (-3.0, 13.0, 2), (-3.6, 12.1, 2)], (1,)),
    ([(-4, 13.6, 1.6), (-4, 12.6, 0.2), (-4, 12.1, -1.2)], ()),
]


def _rasterise():
    cells: dict = {}
    for pts, knots in ROOTS:
        s = 0.0
        for a, b in zip(pts, pts[1:]):
            seg = math.dist(a, b)
            steps = max(2, int(seg * 12))
            for k in range(steps + 1):
                t = k / steps
                q = [a[i] + t * (b[i] - a[i]) for i in range(3)]
                cells.setdefault(tuple(math.floor(v) for v in q), ("ridge", s + t * seg))
            s += seg
        for v in knots:
            cells[tuple(math.floor(c) for c in pts[v])] = ("knot", 0)
    return cells


ROOT_CELLS = _rasterise()


def _strand(c):
    hit = ROOT_CELLS.get(tuple(math.floor(v) for v in c.p))
    if hit is None:
        return None
    tone, s = hit
    if tone == "knot":
        return _c(BARK[1])
    return _c(BARK[2] if math.floor(s) % 3 == 2 else BARK[4])


# ------------------------------------------------------------------------------------- head
SIDE_CLOTH = [3, 3, 3, 4, 5, 6, 8, 8]       # rows of cloth on the head sides, from the face to the back


def _wrap_tone(k):
    """Stepped wrap bands of the head cloth: light crest, body, dark fold line."""
    return _c([CLOTH[4], CLOTH[3], CLOTH[1], CLOTH[3]][k % 4])


def _face(c):
    """Front of the head at density 2: 16 x 16 texels, designed on the 8 x 8 vanilla grid."""
    i, j = c.i, c.j
    px, py = i // 2, j // 2
    # head cloth: two rows across the brow, wrapped down the temples
    if py == 0:
        return _c(CLOTH[5] if j == 0 and px % 3 != 2 else [CLOTH[4], CLOTH[3], CLOTH[4], CLOTH[5],
                                                            CLOTH[4], CLOTH[3], CLOTH[4], CLOTH[3]][px])
    if py == 1:
        if j == 3:                                   # frayed hem: darker edge with two loose threads
            return _c(CLOTH[1] if px not in (0, 7) else CLOTH[2])
        return _c([CLOTH[2], CLOTH[3], CLOTH[2], CLOTH[1], CLOTH[2], CLOTH[3], CLOTH[2], CLOTH[1]][px])
    if px in (0, 7) and py == 2:                     # the cloth wraps down the temples
        return _c(CLOTH[1] if j == 5 else CLOTH[2])
    if j == 4 and i in (6, 11):
        return _c(CLOTH[1])                          # loose threads over the brow
    if j == 4 or (j == 5 and px in (1, 6)):
        return _c(SKIN[1])                           # shadow under the cloth
    # eyes: dark lid row over a glowing slit, hottest towards the nose
    eye_l, eye_r = 2 <= i <= 5, 10 <= i <= 13
    if eye_l or eye_r:
        if j == 7:
            return _c(SKIN[4])                       # lit brow ridge over the eye
        if j == 8:
            return _c(LID)
        if j == 9:
            inner = i in (4, 5) if eye_l else i in (10, 11)
            return (_c(EYE["hot"] if inner else EYE["mid"]), True)
        if j == 10:
            return _c(SKIN[2])                       # shadow under the eye
    if i in (7, 8):                                  # nose: lit bridge and tip, shadow under it
        if j in (8, 9):
            return _c(SKIN[4])
        if j == 10:
            return _c(SKIN[5])
        if j == 11:
            return _c(SKIN[1])
    if j == 11 and i in (6, 9):
        return _c(SKIN[2])                           # nostril wings
    if j == 13 and 5 <= i <= 10:
        return _c(MOUTH)                             # mouth line
    if j == 14 and i in (5, 10):
        return _c(SKIN[1])                           # tired, downturned corners
    if j == 12 and 6 <= i <= 9:
        return _c(SKIN[4])                           # lit upper lip
    if j == 15:
        return _c(SKIN[1])                           # under the chin
    if j == 14:
        return _c(SKIN[2])
    if i in (0, 15):
        return _c(SKIN[2])                           # the face turns away at the edges
    return _c(SKIN[3])


def _head(c):
    if c.face == "north":
        return _face(c)
    x, y = c.cx, c.cy
    if c.face in ("west", "east"):
        col = c.cz if c.face == "west" else c.cz     # 0 = face side, 7 = back (z grows to the back)
        rows = SIDE_CLOTH[col]
        r = 7 - y
        if r < rows:
            if r == rows - 1 and rows < 8:
                return _c(CLOTH[1])                  # hem
            if r == 0:
                return _c(CLOTH[5] if col % 3 != 1 else CLOTH[4])
            return _wrap_tone(r + col // 2)
        if r == rows:
            return _c(SKIN[1])                       # shadow under the hem
        if col == 0:
            return _c(SKIN[2])
        if col == 2 and r in (4, 5):
            return _c(SKIN[2])                       # a little hollow where an ear would be
        return _c(SKIN[3])
    if c.face == "south":
        i = 7 - x
        if y == 0:
            return _c(CLOTH[1])
        if (x, y) in ((1, 4), (2, 4), (1, 3)):
            return _c(CLOTH[1])                      # cloth gathered into the knot
        if x in (3, 4) and y == 5:
            return _c(CLOTH[1])
        return _wrap_tone(7 - y + i // 3)
    if c.face == "up":                               # crown: wraps spiral round a centre
        z = c.cz
        if (x, z) in ((3, 4), (4, 3)):
            return _c(CLOTH[1])
        band = (z + x // 2) % 4
        return _c(CLOTH[5] if band == 3 else CLOTH[2] if band == 0 else CLOTH[4])
    return _c(CLOTH[1] if c.cz >= 6 else SKIN[1])    # underside


def _tail(c, tag):
    if tag == "tail_knot":
        if c.face == "up":
            return _c(CLOTH[5])
        return _c(CLOTH[4] if c.cy == 1 else CLOTH[1])
    if c.face not in ("north", "south"):
        return None
    col = c.cx if c.face == "south" else 2 - c.cx
    length = [6, 5, 4][col]                          # torn, longest strip on the inside
    r = math.floor(28 - c.p[1])                      # rows from the top of the strip, over both segments
    if r >= length:
        return None
    if r == length - 1:
        return _c(CLOTH[1])
    if c.face == "north":
        return _c(CLOTH[2])                          # inner side in shadow
    return _c(CLOTH[4] if col == 1 and r < 2 else CLOTH[2] if col == 2 and r > 0 else CLOTH[3])


# ------------------------------------------------------------------------------------- robe
def _seam_x(y):
    """Wrap seam of the robe front: from the collar (column 5) down to the left hip (column 2)."""
    return round(5 - (8 - y) * 3 / 7)


def _robe(c):
    s = _strand(c)
    if s:
        return s
    f, x, y = c.face, c.cx, c.cy                     # x 0..7 from -X, y 0..11 from the bottom
    if f == "up":
        if 1 <= x <= 6 and 1 <= c.cz <= 2:
            return _c(SKIN[1]) if x in (3, 4) else _c(CLOTH[3])   # neck opening
        return _c(CLOTH[4])
    if f == "down":
        return _c(PANTS[0])
    if y == 2:                                       # rope sash: twisted strands
        if f == "north" and x in (5, 6):
            return _c(SASH[2] if x == 5 else SASH[1])  # knot
        return _c(SASH[2] if c.a % 2 == 0 else SASH[1])
    if y < 2:                                        # trousers under the robe
        if f == "north" and x in (5, 6):
            return _c(SASH[1] if x == 5 and y == 1 else CLOTH[2] if y == 1 else CLOTH[1])  # knot ends
        return _c(PANTS[2] if y == 1 else PANTS[1])
    if y == 3:
        return _c(CLOTH[2])                          # the robe blouses over the sash
    if f == "north":
        if y == 11:
            if 3 <= x <= 4:
                return _c(SKIN[1])                   # neck in the V collar
            return _c(CLOTH[5] if x in (2, 5) else CLOTH[3])
        if y == 10 and x in (3, 4):
            return _c(SKIN[2] if x == 4 else CLOTH[5])
        sx = _seam_x(y)
        if x == sx:
            return _c(CLOTH[1])                      # wrap seam
        if x == sx + 1:
            return _c(CLOTH[5])                      # lit edge of the overlapping panel
        if x in (0, 7):
            return _c(CLOTH[2])                      # the robe turns away at the flanks
        if x == 1 and 5 <= y <= 8:
            return _c(CLOTH[2])                      # a soft fold
        return _c(CLOTH[3] if y < 9 else CLOTH[4])
    if f == "south":
        i = 7 - x
        if y == 11:
            return _c(CLOTH[4])
        if i in (1, 6) and 4 <= y <= 9:
            return _c(CLOTH[2])                      # folds from the shoulder blades
        return _c(CLOTH[3])
    if y == 11:
        return _c(CLOTH[4])
    if c.cz == 2 and 4 <= y <= 9:
        return _c(CLOTH[1])                          # side seam
    return _c(CLOTH[2])                              # flanks sit in the shadow of the arms


# ------------------------------------------------------------------------------------- arms
SLEEVE = [4, 4, 5, 4, 3, 4, 4, 5, 4, 3, 4, 4, 5, 4, 4, 3]     # sleeve rows per ring column (torn)


def _upper_arm(c, right):
    f, y = c.face, c.cy
    inner = (f == "west") if right else (f == "east")
    if f == "up":
        return _c(CLOTH[4])
    if f == "down":
        return _c(SKIN[2])
    r = 5 - y                                        # rows from the shoulder
    rows = SLEEVE[c.a % 16]
    if r < rows:
        if r == rows - 1:
            return _c(CLOTH[1])                      # ragged hem
        if r == 0:
            return _c(CLOTH[3] if inner else CLOTH[5])
        if r == 2 and c.a % 4 == 1:
            return _c(CLOTH[2])                      # crease
        return _c(CLOTH[2] if inner else CLOTH[4] if r == 1 else CLOTH[3])
    if r == rows:
        return _c(SKIN[1])                           # shadow under the hem
    return _c(SKIN[2] if inner else SKIN[3])


def _forearm(c, right):
    f, y = c.face, c.cy                              # y 0..5 from the wrist
    inner = (f == "west") if right else (f == "east")
    if f == "up":
        return _c(SKIN[4])
    if f == "down":
        return _c(SKIN[2])
    if y <= 1:                                       # the fist
        if f == "north":
            if y == 1:
                return _c(SKIN[5] if c.cx % 2 == 0 else SKIN[4])  # knuckles
            return _c(SKIN[1] if c.cx in (1, 3) else SKIN[3])     # finger gaps
        return _c(SKIN[2] if y == 0 else SKIN[3])
    if inner or f == "south":
        return _c(SKIN[2])
    if f == "north" and c.cx == (2 if right else 1) and 3 <= y <= 4:
        return _c(SKIN[4])                           # a dry tendon catching the light
    return _c(SKIN[3])


# ------------------------------------------------------------------------------------- legs
HEM = [2, 2, 3, 2, 2, 3, 2, 2, 2, 3, 2, 2, 3, 2, 2, 2]       # torn trouser hem row per ring column


def _thigh(c, right):
    f, y = c.face, c.cy
    inner = (f == "west") if right else (f == "east")
    if f == "up":
        return _c(PANTS[2])
    if f == "down":
        return _c(PANTS[0])
    if y == 5:
        return _c(PANTS[1])                          # shadow under the sash
    if inner or f == "south":
        return _c(PANTS[1])
    if f == "north":
        if c.cx == (1 if right else 2) and y >= 2:
            return _c(PANTS[3])                      # crease
        if y <= 1 and c.cx in (1, 2):
            return _c(PANTS[4] if y == 1 else PANTS[3])   # worn knee
    return _c(PANTS[2])


def _shin(c, right):
    f, y = c.face, c.cy                              # y 0..5 from the sole
    inner = (f == "west") if right else (f == "east")
    if f == "up":
        return _c(PANTS[2])
    if f == "down":
        return _c(SKIN[1])
    top = 5 - y
    hem = HEM[c.a % 16]
    if top < hem:
        if top == hem - 1:
            return _c(PANTS[0])                      # ragged hem
        return _c(PANTS[1] if inner or f == "south" else PANTS[2])
    if top == hem:
        return _c(SKIN[1])                           # shadow under the hem
    if f == "north" and y == 0:
        return _c(SKIN[4] if c.cx % 2 == 0 else SKIN[1])   # toes
    return _c(SKIN[2] if inner or f == "south" else SKIN[3])


# ------------------------------------------------------------------------------------- roots
def _bark(c):
    """Root strands, antlers, tendrils, rootlets: lit top, lit upper flank, dark lower flank,
    a furrow every 3 px along the strand, end grain at the cut ends."""
    s = c.s
    long_axis = max(range(3), key=lambda k: s[k])
    if c.face == "up":
        return _c(BARK[5] if long_axis == 1 else BARK[4])
    if c.face == "down":
        return _c(BARK[1])
    ax = _AXES[c.face]
    if long_axis not in ax and max(s) > 1:
        return _c(BARK[3])                           # end grain
    if long_axis == ax[0] and max(s) > 1:            # a strand running across the face
        along, across, n = c.i, c.j, c.h
    else:                                            # a strand running up the face
        along, across, n = c.j, c.i, c.w
    furrow = along % 3 == 2
    if n >= 2 and long_axis == ax[0]:
        lit = across == 0                            # the upper flank catches the light
    else:
        lit = c.face in ("north", "west") and across == 0
    if furrow:
        return _c(BARK[2] if lit else BARK[1])
    return _c(BARK[4] if lit else BARK[3] if c.face in ("north", "west") else BARK[2])


def _root_mass(c, tag):
    """Back root mass: interwoven diagonal strands with dark gaps, lit tops, moss on the top."""
    if c.face == "up":
        return _c(MOSS[2] if 1 <= c.cx <= 3 else MOSS[1])
    if c.face == "down":
        return _c(BARK[0])
    if tag == "root_boss":                           # a burl: lit bulge, ring, dark corners
        if c.face == "south":
            if (c.cx, c.cy) == (1, 1):
                return _c(BARK[5])
            if c.cx == 1 or c.cy == 1:
                return _c(BARK[4] if c.cy >= 1 else BARK[3])
            return _c(BARK[2] if c.cy == 2 else BARK[1])
        return _c(BARK[3] if c.cy > 0 else BARK[1])
    if c.cy == c.s[1] - 1 and c.a % 3 != 1:
        return _c(MOSS[1])                           # moss creeping over the top edge
    i, j = c.a, c.cy
    k = (i + 2 * j) % 5 if (j // 2) % 2 == 0 else (i - 2 * j) % 5
    if k == 0:
        return _c(BARK[1])
    if k == 2:
        return _c(BARK[5] if j >= 3 else BARK[4])
    return _c(BARK[3] if k == 1 else BARK[2])


def _moss(c):
    if c.face == "up":
        if (c.cx, c.cz) in ((1, 1), (2, 1)):
            return _c(MOSS[3])
        return _c(MOSS[2])
    if c.face == "down":
        return _c(MOSS[0])
    return _c(MOSS[1] if c.a % 3 else MOSS[2])


def _leaf(c, bone):
    """Leaves (3 x 2, pointed, the stalk at the antler) and 2 x 2 sprout blades."""
    if c.face in ("up", "down"):
        return None
    i, j = c.i, c.j
    if c.w == 3:
        k = i if (c.face == "north") == bone.endswith("left") else 2 - i   # 0 = stalk end
        if (k, j) == (2, 0):
            return CLEAR
        return _c(LEAF[2] if (k, j) == (1, 0) else LEAF[1] if j == 0 or k == 2 else LEAF[0])
    if c.face in ("south", "east"):
        i = c.w - 1 - i
    if (i, j) == (1, 0):
        return CLEAR
    return _c(LEAF[2] if (i, j) == (0, 0) else LEAF[1] if j == 0 or i == 1 else LEAF[0])


# ------------------------------------------------------------------------------------- axe
def _axe(c, tag):
    f = c.face
    if tag == "haft":                                # worn wood, grain, a root wound round the grip
        z = c.cz
        if f in ("north", "south"):
            return _c(WOOD[0])
        if 10 <= z <= 14:
            return _c(BARK[3] if z % 2 else BARK[1])
        if f == "up":
            return _c(WOOD[3] if z % 4 else WOOD[2])
        if f == "down":
            return _c(WOOD[0])
        return _c(WOOD[0] if z % 4 == 3 else WOOD[2] if f == "west" else WOOD[1])
    if tag == "butt":                                # butt knob: a root knot
        return _c(BARK[4] if f == "up" else BARK[1] if (f == "south" and (c.cx, c.cy) == (1, 0)) else BARK[2])
    if tag == "lashing":                             # wound bands of root
        if f in ("west", "east", "up", "down"):
            return _c(BARK[4] if c.cz % 2 == 0 and f != "down" else BARK[1])
        return _c(BARK[3] if (c.cx + c.cy) % 2 == 0 else BARK[1])
    if tag == "cheek":                               # stone cheek: facets lit top-left, dark bottom-right
        if f == "up":
            return _c(STONE[3])
        if f == "down":
            return _c(STONE[0])
        if f in ("west", "east"):
            s = c.cz + (2 - c.cy)
            return _c(STONE[4] if s == 0 else STONE[3] if s == 1 else STONE[2] if s == 2 else STONE[1])
        return _c(STONE[2] if c.cy == 2 else STONE[1])
    if tag == "bit":                                 # knapped bit: scalloped flake scars, pale edge
        if f == "down":
            return _c(STONE[5])
        if f == "up":
            return _c(STONE[1])
        if f in ("west", "east"):
            if c.cy == 0:
                return _c(STONE[5] if c.cz % 2 == 0 else STONE[4])
            if c.cy == 1:
                return _c(STONE[3] if c.cz % 2 == 0 else STONE[2])
            return _c(STONE[1] if c.cz in (0, 4) else STONE[2])
        return _c(STONE[3] if c.cy == 0 else STONE[1])
    if f == "up":                                    # poll: blunt stone back
        return _c(STONE[4])
    if f == "down":
        return _c(STONE[0])
    return _c(STONE[2] if c.cy == 1 else STONE[1])


# ------------------------------------------------------------------------------------- dispatch
def _paint(bone, tag, c):
    right = bone.startswith(("arm_right", "leg_right"))
    if bone == "axe":
        return _axe(c, tag)
    if tag == "head":
        return _head(c)
    if tag in ("tail", "tail_knot"):
        return _tail(c, tag)
    if tag == "robe":
        return _robe(c)
    if tag == "upper_arm":
        return _upper_arm(c, right)
    if tag == "forearm":
        return _forearm(c, right)
    if tag == "thigh":
        return _thigh(c, right)
    if tag == "shin":
        return _shin(c, right)
    if tag in ("root_mass", "root_boss"):
        return _root_mass(c, tag)
    if tag == "moss":
        return _moss(c)
    if tag in ("leaf", "sprout"):
        return _leaf(c, bone)
    if tag == "antler_knob":
        return _c(MOSS[2] if c.cx else MOSS[3]) if c.face == "up" else _c(MOSS[1]) if c.cy == 0 and c.side else _bark(c)
    return _bark(c)                                  # root, antler, wrap, rootlet


def _material(p, cube, name):
    key = (name, tuple(round(v, 3) for v in cube["origin"]), tuple(cube["size"]))
    tag = TAGS.get(key)
    if tag is None:
        bones()
        tag = TAGS.get(key, "root")
    for tx, ty, c in _texels(cube):
        out = _paint(name, tag, c)
        colour, glow = out if isinstance(out, tuple) and len(out) == 2 and not isinstance(out[0], int) else (out, False)
        if colour is None:
            continue
        p.img.putpixel((tx, ty), colour)
        if glow:
            p.glow.putpixel((tx, ty), colour)


# ------------------------------------------------------------------------------------- animation
# All clips state full poses (clips_absolute): the build subtracts the rest rotations.
REST = {b.name: list(b.rotation) for b in bones()}
_BONES = {b.name: b for b in bones()}
FEET = ("leg_left_lower", "leg_right_lower")


def _r(name, d=(0, 0, 0)):
    """Rest rotation of a bone plus an offset."""
    r = REST.get(name, [0, 0, 0])
    return [r[0] + d[0], r[1] + d[1], r[2] + d[2]]


def clips() -> dict:
    return {"idle": _idle(), "walk": _walk(), "attack": _attack(), "hurt": _hurt(), "death": _death()}


# ---- forward kinematics (GeckoLib convention) to keep the feet on the ground in every frame
def _rot(rot):
    x, y, z = (math.radians(v) for v in rot)
    cx, sx, cy, sy, cz, sz = math.cos(-x), math.sin(-x), math.cos(y), math.sin(y), math.cos(-z), math.sin(-z)
    rxm = ((1, 0, 0), (0, cx, -sx), (0, sx, cx))
    rym = ((cy, 0, sy), (0, 1, 0), (-sy, 0, cy))
    rzm = ((cz, -sz, 0), (sz, cz, 0), (0, 0, 1))
    return _mm(rzm, _mm(rym, rxm))


def _mm(a, b):
    return tuple(tuple(sum(a[i][k] * b[k][j] for k in range(3)) for j in range(3)) for i in range(3))


def _mv(a, v):
    return tuple(sum(a[i][k] * v[k] for k in range(3)) for i in range(3))


def _world(name, pose, pos, cache):
    if name in cache:
        return cache[name]
    b = _BONES[name]
    rl = _rot(pose.get(name, b.rotation))
    off = pos.get(name, (0, 0, 0))
    rp = _mv(rl, b.pivot)
    local_t = tuple(b.pivot[i] + off[i] - rp[i] for i in range(3))
    if b.parent:
        pr, pt = _world(b.parent, pose, pos, cache)
        lt = _mv(pr, local_t)
        out = (_mm(pr, rl), tuple(lt[i] + pt[i] for i in range(3)))
    else:
        out = (rl, local_t)
    cache[name] = out
    return out


def _lowest(pose, pos=None, prefixes=FEET):
    """Lowest point of the feet (or of the given bones) in a posed model."""
    cache, low = {}, 99.0
    for name, b in _BONES.items():
        if not name.startswith(prefixes):
            continue
        r, t = _world(name, pose, pos or {}, cache)
        for (o, s, *_) in b.cubes:
            for cx in (o[0], o[0] + s[0]):
                for cy in (o[1], o[1] + s[1]):
                    for cz in (o[2], o[2] + s[2]):
                        low = min(low, _mv(r, (cx, cy, cz))[1] + t[1])
    return low


def _grounded(frames):
    """Root position keys that put the lowest foot point on the ground in every sampled pose."""
    return kf({t: [0, round(-_lowest(pose), 3), 0] for t, pose in frames.items()})


def _sample(length, steps, fn):
    """{t: pose} sampled over a loop; fn(phase) -> {bone: absolute rotation}."""
    return {i * length / steps: fn((i % steps) / steps) for i in range(steps + 1)}


def _tracks(frames):
    """Turn {t: {bone: rotation}} into clip bone tracks."""
    names = sorted({n for p in frames.values() for n in p if n != "root"})
    return {n: {"rotation": kf({t: [round(v, 2) for v in p.get(n, REST[n])] for t, p in frames.items()})} for n in names}


def _full(p):
    return {**{n: REST[n] for n in _BONES}, **p}


def _w(ph, off=0.0):
    return math.sin(2 * math.pi * (ph + off))


def _pos(ph, off=0.0):
    return max(0.0, _w(ph, off))


TENDRILS = {"back_tendril_up": (1, -1), "back_tendril_side": (0, -1), "back_tendril_down": (1, 1)}


def _roots_sway(p, ph, amp, reps=1):
    """Back tendrils: each segment lags behind the one it hangs on and swings a little further,
    so the bend travels out to the tip like a whip."""
    for base, (wx, wz) in TENDRILS.items():
        for k, seg in enumerate((base, base + "_mid", base + "_tip")):
            a, lag = amp * (2 + 1.5 * k), 0.12 * k + (0.3 if "side" in base else 0)
            p[seg] = _r(seg, (wx * a * _w(ph * reps, lag), 0, wz * 1.2 * a * _w(ph * reps, lag + 0.25)))


def _cloth(p, ph, amp, reps=1, lift=0.0):
    p["cloth_tail"] = _r("cloth_tail", (lift + 3 * amp * _w(ph * reps, 0.3), 0, 4 * amp * _w(ph, 0.1)))
    p["cloth_tail_lower"] = _r("cloth_tail_lower", (lift * 1.2 + 4 * amp * _w(ph * reps, 0.45), 0, 4 * amp * _w(ph, 0.25)))
    p["antler_left_tip"] = _r("antler_left_tip", (0, 0, 2.5 * amp * _w(ph * reps)))
    p["antler_right_tip"] = _r("antler_right_tip", (0, 0, -2.5 * amp * _w(ph * reps, 0.4)))
    p["leaf_left"] = _r("leaf_left", (6 * amp * _w(ph * reps, 0.2), 0, 0))
    p["leaf_right"] = _r("leaf_right", (6 * amp * _w(ph * reps, 0.6), 0, 0))


# ---- idle: slow breathing, the head looks round, the free arm hangs half raised, roots sway
IDLE = 4.0


def _idle():
    def pose(ph):
        br = _w(ph * 2)                              # two slow breaths per loop
        p = {
            "body": _r("body", (1.5 * br, 2 * _w(ph, 0.1), 0.8 * _w(ph, 0.3))),
            "head": _r("head", (-1.2 * br + 3 * _w(ph, 0.6), 18 * _w(ph, 0.05), 3 * _w(ph, 0.4))),
            "arm_left": _r("arm_left", (-3 * br, 0, 1.5 * br)),
            "arm_left_lower": _r("arm_left_lower", (-3 * _w(ph * 2, 0.15), 0, 0)),
            "arm_right": _r("arm_right", (-1.5 * br, 0, -0.8 * br)),
            "arm_right_lower": _r("arm_right_lower", (-2 * _w(ph * 2, 0.2), 0, 0)),
            "axe": _r("axe", (3 * _w(ph * 2, 0.4), 0, 0)),   # the axe sways in the slack grip
        }
        _cloth(p, ph, 1.0, 2)
        _roots_sway(p, ph, 1.0, 2)
        return p

    frames = _sample(IDLE, 32, pose)
    bones_ = _tracks(frames)
    bones_["root"] = {"position": _grounded({t: _full(p) for t, p in frames.items()})}
    return clip(IDLE, bones_, loop=True)


# ---- walk: a zombie shamble with Minecraft feel. Short heavy steps, the knee folds in the swing,
# the body bobs and rolls over the standing foot, the free left arm reaches forward like a zombie,
# the right arm carries the axe with a small swing, the axe lags like a pendulum.
WALK = 1.4


def _walk():
    def pose(ph):
        sw = _w(ph)                                  # +: left leg back, right leg forward
        p = {
            "body": _r("body", (2 + 1.5 * _w(ph * 2, 0.15), -6 * sw, 2.5 * _w(ph, 0.1))),
            "head": _r("head", (-2 - 1.5 * _w(ph * 2, 0.2), 4 * sw, -2 * _w(ph, 0.1))),
            "arm_left": _r("arm_left", (-58 + 5 * _w(ph * 2, 0.1) + 6 * sw, 0, -2)),
            "arm_left_lower": _r("arm_left_lower", (6 - 6 * _w(ph * 2, 0.25), 0, 0)),
            "arm_right": _r("arm_right", (14 * sw, 0, 1)),
            "arm_right_lower": _r("arm_right_lower", (-6 - 8 * max(0.0, -sw), 0, 0)),
            "axe": _r("axe", (10 * _w(ph, 0.12), 0, 0)),
        }
        for side, s in (("left", 1), ("right", -1)):
            a = 26 * s * sw                          # thigh: forward = negative
            swing = max(0.0, -math.cos(2 * math.pi * ph) * s)   # this leg travels forward
            p[f"leg_{side}"] = [a, 0, 0]
            p[f"leg_{side}_lower"] = [4 + 40 * swing ** 1.4, 0, 0]
        _cloth(p, ph, 1.6, 2, lift=4)
        _roots_sway(p, ph, 1.6, 2)                   # every step jolts the roots
        return p

    frames = _sample(WALK, 24, pose)
    bones_ = _tracks(frames)
    bones_["root"] = {"position": _grounded({t: _full(p) for t, p in frames.items()})}
    return clip(WALK, bones_, loop=True)


# ---- attack: the two-handed overhead chop. Every key is solved with forward kinematics on this rig
# (scratchpad solver seq2.py): the haft direction and the bit direction are prescribed, the arms put
# the right fist on its mark with the wrist in range, the left fist closes on the haft right behind
# it (towards the butt), and the axe rotation in the right fist follows exactly. In-between keys turn
# the bit the long way round (outwards), so the axe never spins through the body.
#   0.00 hanging carry - 0.14 grab: the axe comes up in front, the left hand takes the haft
#   0.34 wind-up: both fists over the right shoulder, the axe head up behind the head, bit up
#   0.46 hit: the swing comes down in front, bit leading - 0.56 follow-through - 0.80 back to the carry
CHOP_KEYS = {
    0.05: {"body": [5, -3, 0], "head": [-5, 3, 0], "arm_right": [12, -2, -11], "arm_right_lower": [-55, 0, 0], "axe": [-50, -42, 151], "arm_left": [25, -18, 55], "arm_left_lower": [-16, 0, 0]},
    0.1: {"body": [8, -6, 0], "head": [-8, 6, 0], "arm_right": [-30, -18, -33], "arm_right_lower": [-26, 0, 0], "axe": [-2, -54, 92], "arm_left": [-10, 6, 55], "arm_left_lower": [-11, 0, 0]},
    0.14: {"body": [10, -8, 0], "head": [-10, 8, 0], "arm_right": [-19, -37, -25], "arm_right_lower": [-60, 0, 0], "axe": [53, -19, 14], "arm_left": [-9, 19, 52], "arm_left_lower": [-12, 0, 0]},
    0.24: {"body": [1, -11, 0], "head": [-8, 9, 0], "arm_right": [-13, -45, -16], "arm_right_lower": [-115, 0, 0], "axe": [53, -38, 24], "arm_left": [-9, 50, 48], "arm_left_lower": [-27, 0, 0]},
    0.34: {"body": [-8, -14, 0], "head": [-6, 10, 0], "arm_right": [-133, -41, 4], "arm_right_lower": [-26, 0, 0], "axe": [28, -31, 45], "arm_left": [-133, 39, -32], "arm_left_lower": [-2, 0, 0]},
    0.46: {"body": [22, 4, 0], "head": [-20, 0, 0], "arm_right": [-39, -6, -39], "arm_right_lower": [-13, 0, 0], "axe": [43, -30, 28], "arm_left": [-10, 5, 56], "arm_left_lower": [-11, 0, 0]},
    0.56: {"body": [28, 4, 0], "head": [-22, 0, 0], "arm_right": [-41, 7, -46], "arm_right_lower": [-4, 0, 0], "axe": [44, -38, 32], "arm_left": [-3, 9, 55], "arm_left_lower": [-23, 0, 0]},
    0.67: {"body": [18, 2, 0], "head": [-14, 0, 0], "arm_right": [-41, 19, -44], "arm_right_lower": [-1, 0, 0], "axe": [-41, -48, 140], "arm_left": [-3, 10, 55], "arm_left_lower": [-23, 0, 0]},
    0.8: {"body": [9, 1, 0], "head": [-8, 0, 0], "arm_right": [-19, 12, -10], "arm_right_lower": [-1, 0, 0], "axe": [-52, -24, 162], "arm_left": [-3, 10, 55], "arm_left_lower": [-23, 0, 0]},
}
CHOP_LEGS = {   # braced stance: left foot forward, right back, the knees give into the blow
    0.0: {"leg_left": [0, 0, 0], "leg_left_lower": [0, 0, 0], "leg_right": [0, 0, 0], "leg_right_lower": [0, 0, 0]},
    0.14: {"leg_left": [-14, 0, -3], "leg_left_lower": [14, 0, 0], "leg_right": [10, 0, 3], "leg_right_lower": [8, 0, 0]},
    0.34: {"leg_left": [-18, 0, -4], "leg_left_lower": [10, 0, 0], "leg_right": [14, 0, 4], "leg_right_lower": [6, 0, 0]},
    0.46: {"leg_left": [-30, 0, -4], "leg_left_lower": [28, 0, 0], "leg_right": [6, 0, 4], "leg_right_lower": [20, 0, 0]},
    0.56: {"leg_left": [-32, 0, -4], "leg_left_lower": [32, 0, 0], "leg_right": [4, 0, 4], "leg_right_lower": [22, 0, 0]},
    0.8: {"leg_left": [-8, 0, 0], "leg_left_lower": [6, 0, 0], "leg_right": [0, 0, 0], "leg_right_lower": [2, 0, 0]},
    1.0: {"leg_left": [0, 0, 0], "leg_left_lower": [0, 0, 0], "leg_right": [0, 0, 0], "leg_right_lower": [0, 0, 0]},
}


def _legs_at(t):
    ts = sorted(CHOP_LEGS)
    for t0, t1 in zip(ts, ts[1:]):
        if t0 <= t <= t1:
            f = (t - t0) / (t1 - t0)
            return {n: [a + (b - a) * f for a, b in zip(CHOP_LEGS[t0][n], CHOP_LEGS[t1][n])] for n in CHOP_LEGS[t0]}
    return dict(CHOP_LEGS[ts[-1]])


def _attack():
    keys = {0.0: {}}
    for t, pose in CHOP_KEYS.items():
        keys[t] = {k: list(v) for k, v in pose.items()}
    keys[1.0] = {}
    for t, p in keys.items():
        p.update(_legs_at(t))
    names = sorted({n for p in keys.values() for n in p})
    frames = {t: {n: p.get(n, REST[n]) for n in names} for t, p in keys.items()}
    bones_ = _tracks(frames)
    # secondary motion: cloth, leaves and roots trail the swing
    trail = {0: 0, 0.14: -6, 0.34: -22, 0.46: 28, 0.56: 16, 0.8: -4, 1.0: 0}
    for n, f in (("cloth_tail", 1.0), ("cloth_tail_lower", 1.3), ("leaf_left", 0.6), ("leaf_right", 0.6)):
        bones_[n] = {"rotation": kf({t: _r(n, (v * f, 0, 0)) for t, v in trail.items()})}
    for base in TENDRILS:
        for k, seg in enumerate((base, base + "_mid", base + "_tip")):
            bones_[seg] = {"rotation": kf({t: _r(seg, (-v * 0.4 * (1 + 0.5 * k), 0, 0)) for t, v in trail.items()})}
    bones_["root"] = {"position": _grounded({t: _full(p) for t, p in frames.items()})}
    return clip(1.0, bones_)


# ---- hurt: the body jerks back, the head snaps aside, the arms fling
def _hurt():
    hit = {"body": (-12, 8, 0), "head": (-14, -10, 6), "arm_left": (-12, 0, -14), "arm_left_lower": (-16, 0, 0),
           "arm_right": (-10, 0, 10), "arm_right_lower": (-10, 0, 0), "cloth_tail": (-16, 0, 0),
           "leg_left": (6, 0, 0), "leg_left_lower": (6, 0, 0)}
    back = {"body": (4, -4, 0), "head": (5, 4, -2), "arm_left": (4, 0, 2), "arm_left_lower": (4, 0, 0),
            "arm_right": (3, 0, -3), "arm_right_lower": (2, 0, 0), "cloth_tail": (12, 0, 0),
            "leg_left": (-2, 0, 0), "leg_left_lower": (0, 0, 0)}
    keys = {0: {}, 0.07: {n: _r(n, d) for n, d in hit.items()}, 0.17: {n: _r(n, d) for n, d in back.items()}, 0.3: {}}
    names = sorted({n for p in keys.values() for n in p})
    frames = {t: {n: p.get(n, REST[n]) for n in names} for t, p in keys.items()}
    bones_ = _tracks(frames)
    bones_["root"] = {"position": _grounded({t: _full(p) for t, p in frames.items()})}
    return clip(0.3, bones_)


# ---- death: the knees buckle, the body folds, then it topples onto its side and lies still
def _death():
    buckle = {"leg_left": (-38, 0, -4), "leg_left_lower": (62, 0, 0), "leg_right": (-30, 0, 4),
              "leg_right_lower": (58, 0, 0), "body": (14, 0, -6), "head": (18, 0, -8), "arm_left": (14, 0, -8),
              "arm_left_lower": (20, 0, 0), "arm_right": (10, 0, 10), "arm_right_lower": (16, 0, 0),
              "axe": (-20, 0, 0)}
    lying = dict(buckle)
    lying.update({"leg_left": (-30, 0, 4), "leg_left_lower": (46, 0, 0), "leg_right": (-16, 0, -2),
                  "leg_right_lower": (30, 0, 0), "body": (-6, 0, 0), "head": (20, 0, 10), "arm_left": (-46, 0, 14),
                  "arm_left_lower": (16, 0, 0), "arm_right": (-70, 0, 0), "arm_right_lower": (8, 0, 0),
                  "axe": (0, 0, 0)})   # the axe arm lies forward on the ground, the antlers point up
    keys = {0: {}, 0.35: buckle, 0.8: lying, 0.95: lying, 1.4: lying}
    roll = {0: [0, 0, 0], 0.35: [0, 0, -6], 0.8: [0, 0, -94], 0.95: [0, 0, -88], 1.4: [0, 0, -90]}
    names = sorted({n for p in keys.values() for n in p})
    frames = {t: {n: _r(n, p[n]) if n in p else REST[n] for n in names} for t, p in keys.items()}
    bones_ = _tracks(frames)
    # the root rolls the body onto its side; its height keeps the lowest point on the ground
    solid = tuple(n for n in _BONES if _BONES[n].cubes)
    pos = {}
    for t, p in frames.items():
        full = {**_full(p), "root": roll[t]}
        pos[t] = [0, round(-_lowest(full, prefixes=solid), 2), 0]
    bones_["root"] = {"rotation": kf(roll), "position": kf(pos)}
    return clip(1.4, bones_, loop="hold_on_last_frame")


SPEC = {
    "name": "Rooted Husk", "name_de": "Verwurzelter Wüstenzombie", "faction": "Living",
    "summary": "Ein Vanilla-Husk, den lebende Wurzeln überwachsen haben: ein Wurzelgeweih wächst aus dem Kopftuch, dicke Wurzeln winden sich um den linken Unterarm und das rechte Bein, ein Wurzelballen mit drei Ranken sitzt auf dem Rücken, Moos und ein Spross auf der Schulter. Trägt die Steinaxt locker in der Hand und schlägt sie beidhändig über den Kopf nieder.",
    "abilities": ["Beidhändiger Axthieb über den Kopf", "Wurzelgeweih und Wurzelranken", "Leuchtende Augenschlitze"],
    "sounds": ["rooted_husk/ambient", "rooted_husk/hurt", "rooted_husk/death"],
    "density": 1, "post_geo": post_geo, "bones": bones, "clips": clips, "scale": 1.0, "bounds": (2, 3),
    "clips_absolute": True,
    "materials": [("*", _material)],
}
