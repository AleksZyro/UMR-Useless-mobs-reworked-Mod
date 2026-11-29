"""Rooted Husk: a desert nomad swallowed by an old tree spirit - half dead wanderer, half living tree.

Hitbox 1.10 x 2.15. Build (faces -Z, model left = +X): the exact vanilla husk/zombie cuboids, sizes
and pivots - 8x8x8 head, 8x12x4 body, 4x12x4 arms and legs in one piece each - textured by sampling
the vanilla 1.20.1 husk texture texel for texel (Modelle/References/vanilla_1.20.1/husk.png).

Character (vanilla-plus, a few chunky additions):
- the nomad: a faded indigo head wrap (turban band over the brow, a veil over mouth and chin, so
  only a one pixel slit with the glowing green eyes is left, frowning under the cloth), a wrap tail
  hanging down the back with a bone bead, a sash round the waist and a sun-bleached robe hanging
  front and back below it,
- the tree: root antlers as a crown out of the turban, a small oak sapling sprouting between them,
  bark creeping up the left arm (a gnarled bark fist), the left leg rooted (two root bands, a root
  foot, a root dragging behind the heel), a root strand painted up the back to the left shoulder,
  moss on the turban and shoulder,
- posture: root-bound and stiff, leaning onto the rooted left side, head cocked.
Weapon: his old stone axe in the right fist (the wood-cutter's axe - the haft is now bound with
roots). At rest it hangs beside the leg; the attack is a two-handed overhead chop.

Texture: vanilla texel density (1 texel per model pixel), vanilla palette and shading.
"""
from __future__ import annotations

import math
from types import SimpleNamespace

from surface import VanillaModel, VanillaPart, hexc
from umr_mob import Bone, box, clip, kf, to_geo_hd


# ------------------------------------------------------------------------------------- rest pose
LEAN = 5.0                    # body rolls onto the rooted left side
REST_ROT = {
    "body": (4, 0, LEAN),     # hunched a little, leaning left
    "head": (3, 8, -7),       # cocked against the lean, looking a bit to its right
    "arm_left": (-64, 0, 0),  # the bark arm held out stiff (vanilla zombie arm)
    "arm_right": (-4, 0, 0),  # the axe arm hangs
    "leg_left": (0, 0, -4),   # the rooted leg planted a little outwards
    "leg_right": (0, 0, 2),
    "wrap_tail": (-12, 0, 0),
    "sapling": (-6, 0, 7),
    "robe_front": (-2, 0, 0),
    "robe_back": (3, 0, 0),
}
AXE_REST = (0, 0, 0)          # haft straight down from the fist, head beside the shin, bit forward

TAGS: dict = {}


def _bone(name, parent, pivot, rotation=None, cubes=()):
    out = []
    for tag, cube in cubes:
        TAGS[(name, tuple(round(v, 3) for v in cube[0]), tuple(cube[1]))] = tag
        out.append(cube)
    return Bone(name, parent, pivot, rotation if rotation is not None else REST_ROT.get(name, (0, 0, 0)), out)


def _antlers():
    """Root antlers: per side a 2 px beam out of the turban leaning out and back, an outward tine
    and a tip bending outwards - a crown of roots."""
    out = []
    for side, s in (("left", 1), ("right", -1)):
        def X(x0, w):                      # mirror a box x range to the right side
            return x0 if s > 0 else -(x0 + w)
        out += [
            _bone(f"antler_{side}", "head", (3 * s, 32, 0), (-8, 0, 16 * s), [
                ("antler", box(X(2, 2), 32, -1, 2, 6, 2))]),
            _bone(f"antler_{side}_tine", f"antler_{side}", (4 * s, 35.5, 0), (0, 0, -40 * s), [
                ("antler", box(X(4, 3), 35, -1, 3, 2, 2))]),
            _bone(f"antler_{side}_tip", f"antler_{side}", (3 * s, 38, 0), (-12, 0, 26 * s), [
                ("antler", box(X(2, 2), 38, -1, 2, 4, 2))]),
        ]
    return out


def bones() -> list[Bone]:
    TAGS.clear()
    b = [
        _bone("root", None, (0, 0, 0)),
        _bone("body", "root", (0, 12, 0), cubes=[("body", box(-4, 12, -2, 8, 12, 4))]),
        _bone("head", "body", (0, 24, 0), cubes=[
            ("head", box(-4, 24, -4, 8, 8, 8)),
            # the head wrap: a turban band over the brow and the crown, a veil over mouth and chin;
            # between them only the eye row of the vanilla face stays open
            ("turban", box(-4.5, 28, -4.5, 9, 5, 9)),
            ("veil", box(-4.5, 23, -4.5, 9, 4, 9))]),
        _bone("wrap_tail", "head", (2.5, 30, 4.5), cubes=[("tail", box(1, 21, 4.5, 3, 9, 1))]),
        # an oak sapling sprouting from the crown between the antlers
        _bone("sapling", "head", (0, 33, 2), cubes=[("stem", box(-1, 33, 1, 2, 3, 2))]),
        _bone("sapling_leaves", "sapling", (0, 36, 2), cubes=[("leaves", box(-2.5, 35, -0.5, 5, 4, 5))]),
        # the robe hangs below the sash, front and back
        _bone("robe_front", "body", (0, 13, -2.5), cubes=[("robe", box(-3, 6, -3, 6, 7, 1))]),
        _bone("robe_back", "body", (0, 13, 2.5), cubes=[("robe", box(-3.5, 6, 2, 7, 7, 1))]),
        _bone("arm_left", "body", (5, 22, 0), cubes=[
            ("left_arm", box(4, 12, -2, 4, 12, 4)),
            # bark has grown over the left fist: a gnarled knot of bark
            ("bark_fist", box(3.5, 11.5, -2.5, 5, 4, 5))]),
        _bone("arm_right", "body", (-5, 22, 0), cubes=[("right_arm", box(-8, 12, -2, 4, 12, 4))]),
        # stone axe, the haft through the right fist (grip near the butt), head down beside the shin
        _bone("axe", "arm_right", (-6, 13, 0), AXE_REST, [
            ("haft", box(-6.5, 1, -0.5, 1, 16, 1)),
            ("lashing", box(-7, 3, -1, 2, 3, 2)),
            ("cheek", box(-7, 2, -4, 2, 5, 3)),
            ("bit", box(-6.5, 1, -6, 1, 7, 2))]),
        _bone("leg_left", "root", (1.9, 12, 0), cubes=[
            ("left_leg", box(-0.1, 0, -2, 4, 12, 4)),
            ("root_foot", box(3.9, 0, -1, 2, 2, 3))]),
        # a root dragging behind the heel (kept flat on the ground by the clips)
        _bone("heel_root", "leg_left", (1.9, 1, 2), cubes=[("root_drag", box(0.9, 0, 2, 2, 2, 4))]),
        # the thick root winds round the left leg: two bands, tilted against each other like a spiral
        _bone("shin_wrap_low", "leg_left", (1.9, 2.5, 0), (0, 0, 6), [
            ("wrap", box(-1.1, 1.5, -3, 6, 2, 6))]),
        _bone("shin_wrap_high", "leg_left", (1.9, 6, 0), (0, 0, -7), [
            ("wrap", box(-1.1, 5, -3, 6, 2, 6))]),
        _bone("leg_right", "root", (-1.9, 12, 0), cubes=[("right_leg", box(-3.9, 0, -2, 4, 12, 4))]),
    ]
    return b + _antlers()


def post_geo(geo: dict) -> None:
    """Per-face UVs at vanilla density (1 texel per model pixel)."""
    hd = to_geo_hd(bones(), "geometry.rooted_husk", 1, bounds=(2, 3), sizes=(64, 128, 256))
    geo.clear()
    geo.update(hd)


# ------------------------------------------------------------------------------------- palette
BARK = ["#2b1c0f", "#3d2815", "#55381d", "#6b4826", "#86603a"]
MOSS = ["#3d5a1b", "#557a24", "#6e9a2e", "#8db63c"]
STONE = ["#4a4a4e", "#626266", "#7b7b7e", "#979797", "#b4b3ae"]
WOOD = ["#4e3520", "#6a4a2b", "#86613a", "#9f7a4a"]
CLOTH = ["#22273a", "#2f3650", "#3f4968", "#535f82", "#6d7a9c"]      # faded indigo
SAND = ["#443720", "#827455", "#9e8b60", "#bfa56e", "#d3b87d"]       # the husk's robe tones
LEAF = ["#264a14", "#346419", "#467f22", "#5b9a2c", "#77b43c"]
BRASS, BONE = "#c49a42", "#e2dbc0"
SKIN = "#6a5d4a"
EYE = {"mid": "#5fc22c", "hot": "#c4ff74"}

# vanilla husk (HumanoidModel.createMesh, texture 64x64): uv, addBox, pivot, mirror
HUSK = VanillaModel("husk.png", [
    VanillaPart("head", (0, 0), (-4, -8, -4, 8, 8, 8)),
    VanillaPart("body", (16, 16), (-4, 0, -2, 8, 12, 4)),
    VanillaPart("right_arm", (40, 16), (-3, -2, -2, 4, 12, 4), (-5, 2, 0)),
    VanillaPart("left_arm", (40, 16), (-1, -2, -2, 4, 12, 4), (5, 2, 0), mirror=True),
    VanillaPart("right_leg", (0, 16), (-2, 0, -2, 4, 12, 4), (-1.9, 12, 0)),
    VanillaPart("left_leg", (0, 16), (-2, 0, -2, 4, 12, 4), (1.9, 12, 0), mirror=True),
])


def _c(h):
    return hexc(h)


_N = {"north": (0, 0, -1), "south": (0, 0, 1), "west": (1, 0, 0), "east": (-1, 0, 0), "up": (0, 1, 0), "down": (0, -1, 0)}
_AXES = {"north": (0, 1), "south": (0, 1), "west": (2, 1), "east": (2, 1), "up": (0, 2), "down": (0, 2)}
SIDES = ("north", "east", "south", "west")


def _texels(cube):
    """(tx, ty, ctx) for every texel: face, column i / row j in the face rect (row 0 = top), the
    surface point p in rest geo coordinates and cube-local pixel indices cx/cy/cz."""
    (x0, y0, z0), (sx, sy, sz) = cube["origin"], cube["size"]
    for face, uv in cube["uv"].items():
        (u0, v0), (w, h) = uv["uv"], uv["uv_size"]
        w, h = int(abs(w)), int(abs(h))
        for j in range(h):
            v = (j + 0.5) / h
            for i in range(w):
                u = (i + 0.5) / w
                p = {"north": (x0 + u * sx, y0 + sy - v * sy, z0), "south": (x0 + sx - u * sx, y0 + sy - v * sy, z0 + sz),
                     "west": (x0 + sx, y0 + sy - v * sy, z0 + u * sz), "east": (x0, y0 + sy - v * sy, z0 + sz - u * sz),
                     "up": (x0 + sx - u * sx, y0 + sy, z0 + v * sz), "down": (x0 + sx - u * sx, y0, z0 + v * sz)}[face]
                cx = min(max(math.floor(p[0] - x0), 0), max(sx - 1, 0))
                cy = min(max(math.floor(p[1] - y0), 0), max(sy - 1, 0))
                cz = min(max(math.floor(p[2] - z0), 0), max(sz - 1, 0))
                yield int(u0) + i, int(v0) + j, SimpleNamespace(
                    face=face, i=i, j=j, w=w, h=h, p=p, n=_N[face], s=(sx, sy, sz), cx=cx, cy=cy, cz=cz)


def _ring(c):
    """Column index running once round the four side faces (north, east, south, west), so a
    pattern can wrap continuously round a cuboid."""
    sx, _, sz = c.s
    # north runs -X -> +X, then west (+X side) -Z -> +Z, south +X -> -X, east (-X side) +Z -> -Z
    off = {"north": 0, "west": sx, "south": sx + sz, "east": 2 * sx + sz}[c.face]
    return off + c.i


# ------------------------------------------------------------------------------------- overlays
SHOULDER_MOSS_UP = {(0, 0): 2, (1, 0): 1, (0, 1): 1, (1, 1): 3, (2, 1): 2, (0, 2): 1}
SHOULDER_MOSS_SIDE = {("north", 1, 0): 2, ("north", 2, 0): 1, ("north", 3, 0): 2, ("north", 2, 1): 1,
                      ("west", 0, 0): 1, ("west", 1, 0): 2, ("west", 2, 0): 1, ("west", 3, 0): 2,
                      ("west", 1, 1): 1, ("west", 3, 1): 0, ("south", 0, 0): 2, ("south", 1, 0): 1,
                      ("east", 3, 0): 1}


def _strand_path():
    """The root strand on the back of the robe (south face, cx counted from model -X, cy from the
    bottom): from the left hip winding up to the left shoulder, 2 px wide."""
    path = [(6, 0), (6, 1), (6, 2), (5, 3), (5, 4), (4, 5), (4, 6), (5, 7), (5, 8), (6, 9), (6, 10), (7, 11)]
    out = {}
    for x, y in path:
        out[(x, y)] = 4                                     # lit crest
        if x + 1 < 8:
            out.setdefault((x + 1, y), 2)                   # shaded flank
    out[(3, 5)] = 3                                         # a side rootlet
    out[(2, 5)] = 2
    return out


BACK_STRAND = _strand_path()
# the strand on the left trouser leg, between and above the bands: (face, column, row from bottom)
LEG_STRAND = {("north", 3, 8): 3, ("north", 2, 8): 2, ("north", 2, 9): 4, ("north", 3, 9): 2,
              ("north", 3, 10): 4, ("north", 3, 11): 3, ("west", 0, 8): 3, ("west", 1, 9): 3,
              ("west", 1, 10): 4, ("west", 2, 11): 3, ("south", 0, 8): 3, ("south", 0, 9): 4,
              ("south", 1, 10): 3, ("south", 1, 11): 4, ("south", 2, 11): 2,
              ("north", 1, 4): 3, ("north", 2, 4): 2}
# bark height (rows from the fist up) per column on the side faces of the left arm
BARK_H = {"north": [7, 5, 8, 6], "west": [6, 8, 5, 7], "south": [7, 6, 5, 6], "east": [5, 4, 6, 7]}


def _left_arm_bark(c):
    """Bark creeping up the left arm from the fist; returns None above the bark line."""
    if c.face == "down":
        return _c(BARK[1])
    if c.face == "up":
        return None
    hgt = BARK_H[c.face][c.i]
    if c.cy >= hgt:
        if c.cy == hgt and (c.i + hgt) % 2 == 0:
            return _c(BARK[2])                               # a crumb of bark above the line
        return None
    if c.cy == hgt - 1:
        return _c(BARK[4])                                   # the ragged, lit edge of the bark
    if (c.cy + 2 * c.i) % 5 == 0:
        return _c(BARK[1])                                   # deep furrow
    lit = c.face in ("north", "west")
    return _c(BARK[(3 if c.i % 2 == 0 else 2) + (0 if lit else -1)])


def _vanilla(tag, c):
    col = HUSK.sample(c.p, c.n, only=(tag,))
    if col is None:
        return None
    rowtop = c.j
    if tag == "head":
        if c.face == "north" and c.cy == 3:                  # the eye slit between turban and veil
            if c.cx in (1, 2, 5, 6):
                hot = c.cx in (2, 5)                         # glowing inner corners: a hard stare
                return _c(EYE["hot"] if hot else EYE["mid"]), True
            return _c("#3a3226") if c.cx in (0, 7) else _c("#4b4231")
    if tag == "left_arm":
        bark = _left_arm_bark(c)
        if bark is not None:
            return bark
        if c.face == "up" and (c.cx, c.cz) in SHOULDER_MOSS_UP:
            return _c(MOSS[SHOULDER_MOSS_UP[(c.cx, c.cz)]])
        if (c.face, c.i, rowtop) in SHOULDER_MOSS_SIDE:
            return _c(MOSS[SHOULDER_MOSS_SIDE[(c.face, c.i, rowtop)]])
    if tag == "body":
        if c.face == "south" and (c.cx, c.cy) in BACK_STRAND:
            return _c(BARK[BACK_STRAND[(c.cx, c.cy)]])
        if c.face in SIDES and c.cy <= 1:                    # the indigo sash round the waist
            if c.face == "north" and c.cx in (5, 6):
                return _c(BRASS if c.cy == 1 and c.cx == 5 else CLOTH[1])       # brass clasp, knot
            k = _ring(c)
            if k % 4 == 1:
                return _c(CLOTH[1])                          # fold
            return _c(CLOTH[3] if c.cy == 1 else CLOTH[2])
    if tag == "left_leg" and (c.face, c.i, c.cy) in LEG_STRAND:
        return _c(BARK[LEG_STRAND[(c.face, c.i, c.cy)]])
    return col


# ------------------------------------------------------------------------------------- cloth
def _turban(c):
    """Wound indigo cloth: diagonal wraps, lit top row, a heavy frowning brow over the eye slit,
    moss and a brass pin; the crown (up face) wound in a spiral round the roots."""
    if c.face == "up":
        d = max(abs(c.cx - 4), abs(c.cz - 4))
        moss = {(2, 3): 2, (3, 4): 1, (2, 4): 3, (6, 4): 2, (6, 5): 1, (5, 3): 1, (1, 5): 2, (4, 6): 1}
        if (c.cx, c.cz) in moss:
            return _c(MOSS[moss[(c.cx, c.cz)]])
        return _c(CLOTH[4] if d in (1, 3) else CLOTH[3])
    if c.face == "down":
        return _c(CLOTH[0])
    if c.face == "north":
        if c.j == 4:                                         # brow: the shadowed lower edge
            return _c(CLOTH[0])
        if c.j == 3 and c.i in (3, 4, 5):                    # the frown: the brow dips in the middle
            return _c(CLOTH[0])
        if c.j == 2 and c.i == 4:
            return _c(BRASS)                                 # a brass pin holding the wrap
        if c.j == 1 and c.i == 4:
            return _c("#8a6a2a")
    tone = [4, 3, 3, 2, 1][c.j]
    k = _ring(c)
    if (k - 2 * c.j) % 6 == 0:
        tone -= 1                                            # the edge of a wrap
    elif (k - 2 * c.j) % 6 == 1 and c.j < 3:
        tone = min(tone + 1, 4)
    return _c(CLOTH[max(tone, 0)])


def _veil(c):
    """The veil over mouth and chin: shadow under the eyes, folds running down, a frayed hem and
    a tear on the right cheek through which the dry husk skin shows."""
    if c.face == "up":
        return _c(CLOTH[1])
    if c.face == "down":
        return _c(CLOTH[0])
    if c.face == "north" and (c.i, c.j) in ((1, 1), (2, 1), (1, 2)):
        return _c(SKIN if (c.i, c.j) != (2, 1) else "#524835")   # the tear
    if c.j == 0:
        return _c(CLOTH[1])                                  # shadow under the eye slit
    k = _ring(c)
    if c.j == 3:
        return _c(CLOTH[1] if k % 2 else CLOTH[2])           # frayed hem
    tone = 3 if c.j == 1 else 2
    if k % 3 == 0:
        tone -= 1                                            # fold
    if c.face in ("south", "east"):
        tone -= 0 if c.face == "south" else 1
    return _c(CLOTH[max(tone, 0)])


def _tail(c):
    """The wrap tail down the back: a fold down the middle, a bone bead, a fringed end."""
    if c.face in ("up", "down"):
        return _c(CLOTH[1])
    if c.face in ("south", "north") and c.j == 6 and c.i == 1:
        return _c(BONE)
    if c.j == 8:
        return _c(CLOTH[1] if c.i % 2 else CLOTH[3])         # fringe
    if c.face in ("south", "north"):
        return _c(CLOTH[2] if c.i == 1 else CLOTH[3] if c.i == 0 else CLOTH[2] if c.j % 3 else CLOTH[1])
    return _c(CLOTH[2])


def _robe(c, tag):
    """Sun-bleached robe below the sash: vertical folds, an indigo woven stripe, a sandy dusty hem."""
    if c.face in ("up", "down"):
        return _c(SAND[1])
    if c.j == c.h - 1:
        return _c(SAND[0] if c.i % 2 else SAND[1])           # ragged hem
    if c.j == c.h - 3:
        return _c(CLOTH[2] if c.i % 3 else CLOTH[1])         # woven indigo stripe
    if c.face in ("west", "east"):
        return _c(SAND[2])
    fold = [3, 2, 3, 4, 3, 2, 3][c.i % 7]
    if c.j == 0:
        fold = min(fold, 2)                                  # shadow under the sash
    if c.j >= c.h - 2:
        fold = min(fold + 1, 4)                              # sand dust on the hem
    return _c(SAND[fold])


# ------------------------------------------------------------------------------------- roots
def _bark(c, mossy_rows=0):
    """Chunky root: lit top, a lit left column and a darker right column on the sides, a furrow
    every 3 px along the strand, end grain on the cut ends. ``mossy_rows``: moss on the lowest rows."""
    s = c.s
    long_axis = max(range(3), key=lambda k: s[k])
    if c.face == "up":
        return _c(BARK[4] if long_axis == 1 else BARK[3])
    if c.face == "down":
        return _c(BARK[0])
    if mossy_rows and c.cy < mossy_rows and (c.i + c.cy) % 3 != 2:
        return _c(MOSS[1] if c.cy == 0 else MOSS[2])
    ax = _AXES[c.face]
    if long_axis not in ax:
        return _c(BARK[2] if (c.i, c.j) in ((0, 0), (1, 1)) else BARK[3])           # end grain
    if long_axis == ax[0]:                                   # strand runs across the face
        along, across = c.i, c.j
    else:                                                    # strand runs up the face
        along, across = c.j, c.i
    lit = across == 0
    shade = 0 if c.face in ("north", "west") else 1
    if along % 3 == 2:
        return _c(BARK[1 if lit else 0] if shade else BARK[2 if lit else 1])
    return _c(BARK[(4 if lit else 3) - shade])


def _wrap(c):
    """The leg bands: twisted root, diagonal grooves running round the band."""
    if c.face == "up":
        return _c(BARK[4] if (c.cx + c.cz) % 3 else BARK[3])
    if c.face == "down":
        return _c(BARK[0])
    shade = 0 if c.face in ("north", "west") else 1
    if (c.i + c.j) % 3 == 0:
        return _c(BARK[1])                                   # groove of the twist
    return _c(BARK[(4 if c.j == 0 else 3) - shade])


def _bark_fist(c):
    """The bark knot over the left fist: knuckle-like burls, end grain rings on the fist end."""
    if c.face == "down":                                     # fist end: growth rings
        d = max(abs(c.cx - 2), abs(c.cz - 2))
        return _c([BARK[3], BARK[2], BARK[1]][min(d, 2)] if (c.cx, c.cz) != (2, 2) else BARK[4])
    if c.face == "up":
        return _c(MOSS[1] if (c.cx + c.cz) % 3 == 0 else BARK[3])
    if c.j == 0 and c.i % 2 == 0:
        return _c(MOSS[2])                                   # moss on the upper rim
    burls = {(1, 2), (3, 1), (2, 3)}
    if (c.i, c.j) in burls:
        return _c(BARK[4])
    if (c.i + 2 * c.j) % 4 == 3:
        return _c(BARK[1])
    shade = 0 if c.face in ("north", "west") else 1
    return _c(BARK[3 - shade])


def _stem(c):
    if c.face in ("up", "down"):
        return _c(WOOD[0])
    return _c(WOOD[2] if c.i == 0 else WOOD[1] if c.j != 1 else BARK[2])


# hand-placed leaf pattern (Mojang leaves: clusters of light and dark texels, a few deep gaps)
LEAF_TILE = ["32142", "21302", "43120", "12432", "30213"]


def _leaves(c):
    t = int(LEAF_TILE[(c.j + (c.cz if c.face in ("up", "down") else 0)) % 5][(c.i + 2 * SIDES.index(c.face) if c.face in SIDES else c.i) % 5])
    if c.face == "up":
        t = min(t + 1, 4)
    elif c.face == "down":
        t = max(t - 2, 0)
    elif c.j == c.h - 1:
        t = max(t - 1, 0)                                    # underside shadow on the lowest row
    if c.face in ("east", "south") and t > 1:
        t -= 1
    return _c(LEAF[t])


def _axe(c, tag):
    f = c.face
    if tag == "haft":                                        # worn wood, a grain line every 4 px
        if f in ("up", "down"):
            return _c(WOOD[0])
        if c.cy % 4 == 3:
            return _c(WOOD[0])
        return _c(WOOD[2] if f in ("north", "west") else WOOD[1])
    if tag == "lashing":                                     # wound root bands
        if f in ("up", "down"):
            return _c(BARK[1])
        return _c(BARK[3] if c.cy % 2 == 0 else BARK[1])
    if tag == "cheek":                                       # knapped stone: lit top-left facets
        if f == "up":
            return _c(STONE[3])
        if f == "down":
            return _c(STONE[0])
        if f in ("west", "east"):
            k = c.i + (4 - c.cy)
            tone = 4 if k <= 1 else 3 if k <= 3 else 2 if k <= 5 else 1
            return _c(STONE[tone - (1 if f == "east" else 0)])
        return _c(STONE[2] if c.j == 0 else STONE[1])
    # bit: the thin edge, pale where it is sharpened
    if f == "up":
        return _c(STONE[2])
    if f == "down":
        return _c(STONE[1])
    if f == "north":
        return _c(STONE[4])
    if f in ("west", "east"):
        if c.i == 0 if f == "west" else c.i == 1:
            return _c(STONE[4])                              # sharpened edge
        return _c(STONE[2] if c.j in (0, 6) else STONE[3])
    return _c(STONE[1])


# ------------------------------------------------------------------------------------- dispatch
def _paint(bone, tag, c):
    if bone == "axe":
        return _axe(c, tag)
    if tag in ("head", "body", "left_arm", "right_arm", "left_leg", "right_leg"):
        return _vanilla(tag, c)
    painters = {"turban": _turban, "veil": _veil, "tail": _tail, "wrap": _wrap, "bark_fist": _bark_fist,
                "stem": _stem, "leaves": _leaves}
    if tag in painters:
        return painters[tag](c)
    if tag == "robe":
        return _robe(c, tag)
    if bone.startswith("antler_") and bone.count("_") == 1:
        return _bark(c, mossy_rows=2)
    return _bark(c)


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
FEET = ("leg_left", "leg_right", "heel_root")


def _r(name, d=(0, 0, 0)):
    r = REST.get(name, [0, 0, 0])
    return [r[0] + d[0], r[1] + d[1], r[2] + d[2]]


def clips() -> dict:
    return {"idle": _idle(), "walk": _walk(), "attack": _attack(), "hurt": _hurt(), "death": _death()}


# ---- forward kinematics (GeckoLib convention): feet on the ground, fists on the haft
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


def point(name, local, pose, pos=None):
    """World position of a rest-space point carried by bone ``name`` in a posed model."""
    r, t = _world(name, pose, pos or {}, {})
    v = _mv(r, local)
    return tuple(v[i] + t[i] for i in range(3))


def _lowest(pose, pos=None, prefixes=FEET):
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
    return kf({t: [0, round(-_lowest(pose), 3), 0] for t, pose in frames.items()})


def _sample(length, steps, fn):
    return {i * length / steps: fn((i % steps) / steps) for i in range(steps + 1)}


def _tracks(frames):
    names = sorted({n for p in frames.values() for n in p if n != "root"})
    return {n: {"rotation": kf({t: [round(v, 2) for v in p.get(n, REST[n])] for t, p in frames.items()})} for n in names}


def _full(p):
    return {**{n: REST[n] for n in _BONES}, **p}


def _w(ph, off=0.0):
    return math.sin(2 * math.pi * (ph + off))


def _hump(ph, a, b):
    """0 outside [a, b], a smooth sin^2 bump inside (peak 1 in the middle)."""
    if not a < ph < b:
        return 0.0
    return math.sin(math.pi * (ph - a) / (b - a)) ** 2


def _antler_sway(p, ph, amp, reps=1):
    """The antler tips and tines give a little to every move (secondary motion)."""
    for side, s in (("left", 1), ("right", -1)):
        p[f"antler_{side}_tip"] = _r(f"antler_{side}_tip", (2 * amp * _w(ph * reps, 0.2), 0, s * 2.5 * amp * _w(ph * reps)))
        p[f"antler_{side}_tine"] = _r(f"antler_{side}_tine", (0, 0, s * 2 * amp * _w(ph * reps, 0.35)))


def _robe_follow(p):
    """Robe flaps swing clear of the legs: the front flap goes with the leg that is forward, the back
    flap with the leg that is back (both given in world pitch, the body pitch subtracted)."""
    body_x = p.get("body", REST["body"])[0]
    legs = [p.get("leg_left", REST["leg_left"])[0], p.get("leg_right", REST["leg_right"])[0]]
    p["robe_front"] = [min(0.0, *legs) * 0.95 - 2 - body_x, 0, 0]
    p["robe_back"] = [max(0.0, *legs) * 0.95 + 3 - body_x, 0, 0]


def _drag_root(p):
    """The dragging root behind the heel stays flat on the ground whatever the leg does."""
    leg = p.get("leg_left", REST["leg_left"])
    p["heel_root"] = [-leg[0], 0, 0]


# ---- idle: root-bound and stiff, leaning on the rooted leg. Slow breaths; once per loop a creaking
# stretch (he arches back, the bark arm lifts, the neck rolls), later a sudden head twitch; the
# sapling's leaves rustle all the time and shiver after the twitch.
IDLE = 5.0


def _idle():
    def pose(ph):
        br = _w(ph * 3)
        st = _hump(ph, 0.12, 0.46)                           # creaking stretch
        tw = 0.0                                             # head twitch: snaps in, holds, eases back
        if 0.62 <= ph < 0.635:
            tw = (ph - 0.62) / 0.015
        elif 0.635 <= ph < 0.70:
            tw = 1.0
        elif 0.70 <= ph < 0.78:
            tw = 0.5 + 0.5 * math.cos(math.pi * (ph - 0.70) / 0.08)
        shiver = math.exp(-(ph - 0.62) * 30) * math.sin((ph - 0.62) * 2 * math.pi * 14) if ph >= 0.62 else 0.0
        look = 7 * _w(ph, 0.1)
        p = {
            "body": _r("body", (0.8 * br - 7 * st, 4 * st * _w(ph, 0.3) * 0, -3 * st)),
            "head": _r("head", (-0.8 * br - 9 * st, look - 4 * st + 16 * tw, 9 * st * _w(ph * 2, 0.05) - 9 * tw)),
            "arm_left": _r("arm_left", (-2 * _w(ph * 3, 0.1) - 16 * st, 0, 1.5 + 1.5 * _w(ph * 3, 0.3) - 6 * st)),
            "arm_right": _r("arm_right", (-1.2 * br, 0, -1.5 - 1.5 * _w(ph * 3, 0.3) - 7 * st)),
            "axe": _r("axe", (2.5 * _w(ph * 3, 0.35) + 5 * st, 0, 0)),
            "wrap_tail": _r("wrap_tail", (2 * _w(ph * 2, 0.2) + 6 * st, 0, 3 * _w(ph * 2) - 6 * tw)),
            "sapling": _r("sapling", (1.5 * _w(ph * 4), 0, 2 * _w(ph * 3, 0.2) + 10 * shiver)),
            "sapling_leaves": _r("sapling_leaves", (2.5 * _w(ph * 7, 0.1), 3 * _w(ph * 5), 2.5 * _w(ph * 6, 0.3) + 8 * shiver)),
        }
        _antler_sway(p, ph, 0.8 + 2.5 * abs(shiver), 3)
        _robe_follow(p)
        _drag_root(p)
        return p

    frames = _sample(IDLE, 100, pose)
    bones_ = _tracks(frames)
    bones_["root"] = {"position": _grounded({t: _full(p) for t, p in frames.items()})}
    return clip(IDLE, bones_, loop=True)


# ---- walk: a heavy, dragging zombie walk. The right leg steps, the rooted left leg stays stiff
# and is hauled after it (short, late swing, the heel root dragging along the ground); the body
# hitches over to the right to haul it and drops back onto the left. The bark arm is held out
# stiff, the axe arm hangs lower and swings the axe.
WALK = 1.4


def _walk():
    def pose(ph):
        sw = _w(ph)                                          # +: right leg forward, left leg back
        # the rooted leg drags: it stays back long and is hauled forward late and fast
        lw = _w(ph + 0.06 * _w(ph, 0.25))
        haul = _hump(ph, 0.5, 1.0)                           # the left leg comes forward in this half
        p = {
            "body": _r("body", (2 + 2 * _w(ph * 2, 0.1), -4 * sw, 5 * sw - 3 * haul)),
            "head": _r("head", (-1 * _w(ph * 2, 0.1), 5 * sw, -3 * sw + 2 * haul)),
            "arm_left": [-66 - 2 * _w(ph * 2, 0.15) - 2 * sw, 0, 2 + 2 * sw],
            "arm_right": [-34 + 8 * sw, 0, -3 - 2 * _w(ph * 2, 0.3)],
            "axe": [16 + 9 * _w(ph, 0.2), 0, 0],             # the axe head lags behind the arm swing
            "leg_right": [-26 * sw, 0, 2],
            "leg_left": [8 + 16 * lw, 0, -4 - 2 * haul],
            "wrap_tail": _r("wrap_tail", (5 + 4 * _w(ph * 2, 0.3), 0, 6 * _w(ph, 0.2))),
            "sapling": _r("sapling", (3 * _w(ph * 2, 0.25), 0, -4 * sw)),
            "sapling_leaves": _r("sapling_leaves", (4 * _w(ph * 2, 0.4), 0, -5 * _w(ph, 0.15))),
        }
        _antler_sway(p, ph, 1.4, 2)
        _robe_follow(p)
        _drag_root(p)
        return p

    frames = _sample(WALK, 28, pose)
    bones_ = _tracks(frames)
    bones_["root"] = {"position": _grounded({t: _full(p) for t, p in frames.items()})}
    return clip(WALK, bones_, loop=True)


# ---- attack: the two-handed overhead chop of a wood-cutter. Both arms go up, the fists meet on the
# haft (keys solved with forward kinematics in ``_chop_keys``: the left fist sits on the haft right
# below the right one), he rears back and holds the axe high behind the head for a beat, then
# brings it down in front with his whole weight.
#   0.00 carry - 0.22 wind-up - 0.30 hold, straining - 0.40 hit (the entity's contact tick) -
#   0.50 follow-through - 0.90 back to the carry
#: time: (body pitch, right fist target, haft direction fist -> axe head, bit direction), in rest
#: model space (geo units, -Z forward). The left fist closes on the haft GRIP px towards the butt.
CHOP_TARGETS = {
    0.10: (-4, (-1.5, 19.0, -7.5), (0.0, 0.55, -0.84), (0.0, -0.84, -0.55)),   # axe lifted in front, turned in the grip
    0.22: (-10, (-1.5, 25.0, -6.5), (0.0, 0.97, 0.25), (0.0, 0.25, -0.97)),    # wind-up: axe high over the head
    0.40: (18, (-2.0, 16.5, -7.0), (0.0, -0.62, -0.78), (0.0, -0.78, 0.62)),   # hit: head down in front, bit leading
    0.50: (22, (-2.0, 15.5, -6.0), (0.0, -0.9, -0.44), (0.0, -0.44, 0.9)),     # follow-through
    0.70: (10, (-3.0, 14.0, -4.5), (0.0, -0.97, -0.25), (0.0, -0.25, 0.97)),   # lowering
}

CHOP_LENGTH = 0.9
GRIP = 3.5
FIST = 13.0           # fist centre height in rest space (the haft axis runs through it)


def _fist(side):
    return (6.0 * (1 if side == "left" else -1), FIST, 0.0)


def _solve_arm(side, pose, target, prev):
    """Arm rotation (pitch, yaw, roll) that puts its fist nearest ``target``: a coarse grid, then
    a fine one round the best; ties go to the solution nearest the previous key."""
    def err(rot):
        p = dict(pose)
        p[f"arm_{side}"] = list(rot)
        return math.dist(point(f"arm_{side}", _fist(side), p), target) + 0.008 * (abs(rot[1]) + abs(rot[2])) + 0.002 * math.dist(rot, prev)
    best = min(((x, y, z) for x in range(-180, 31, 6) for y in range(-60, 61, 6) for z in range(-84, 85, 6)), key=err)
    best = min(((best[0] + dx, best[1] + dy, best[2] + dz) for dx in range(-5, 6) for dy in range(-5, 6)
                for dz in range(-5, 6)), key=err)
    return list(best), err(best)


def _euler(m):
    """GeckoLib rotation (x, y, z degrees) of a rotation matrix (inverse of ``_rot``)."""
    b = math.asin(max(-1.0, min(1.0, -m[2][0])))
    a = math.atan2(m[1][0], m[0][0])
    c = math.atan2(m[2][1], m[2][2])
    return [-math.degrees(c), math.degrees(b), -math.degrees(a)]


def _nearest_euler(e, prev):
    """The equivalent Euler triple (x+180, 180-y, z+180 and 360 wraps) nearest the previous key,
    so the interpolation between keys takes the short way round."""
    x, y, z = e
    best = None
    for cand in ((x, y, z), (x + 180, 180 - y, z + 180)):
        for kx in (-360, 0, 360):
            for ky in (-360, 0, 360):
                for kz in (-360, 0, 360):
                    c = [cand[0] + kx, cand[1] + ky, cand[2] + kz]
                    d = math.dist(c, prev)
                    if best is None or d < best[0]:
                        best = (d, c)
    return best[1]


def _axe_rotation(pose, u, b):
    """Axe rotation in the right fist that points the haft along ``u`` and the bit along ``b``."""
    n = lambda v: tuple(c / math.sqrt(sum(k * k for k in v)) for c in v)
    u, b = n(u), n(b)
    ycol = tuple(-c for c in u)                     # local +Y = towards the butt
    zcol = tuple(-c for c in b)                     # local -Z = the bit
    xcol = (ycol[1] * zcol[2] - ycol[2] * zcol[1], ycol[2] * zcol[0] - ycol[0] * zcol[2],
            ycol[0] * zcol[1] - ycol[1] * zcol[0])
    world = tuple(tuple((xcol, ycol, zcol)[j][i] for j in range(3)) for i in range(3))
    arm, _ = _world("arm_right", pose, {}, {})
    arm_t = tuple(tuple(arm[j][i] for j in range(3)) for i in range(3))
    return _euler(_mm(arm_t, world))


def solve_chop():
    """Solve the chop keys (run by hand after changing CHOP_TARGETS; prints CHOP_KEYS)."""
    keys, prev_r, prev_l, prev_axe = {}, REST["arm_right"], REST["arm_left"], REST["axe"]
    for t, (body, target_r, u, b) in CHOP_TARGETS.items():
        pose = _full({"body": [body, 0, 0], "head": [-body * 0.7, 0, 0]})
        rest_body = _full({"body": [body, 0, 0]})
        r_body, t_body = _world("body", rest_body, {}, {})
        # targets ride with the body pitch (they are given for the upright body)
        world = lambda v: tuple(_mv(r_body, v)[i] + t_body[i] for i in range(3))
        target_r = world(target_r)
        u, b = _mv(r_body, u), _mv(r_body, b)
        pose["arm_right"], er = _solve_arm("right", pose, target_r, prev_r)
        pose["axe"] = _nearest_euler(_axe_rotation(pose, u, b), prev_axe)
        prev_axe = pose["axe"]
        grip = point("axe", (-6, FIST + GRIP, 0), pose)
        pose["arm_left"], el = _solve_arm("left", pose, grip, prev_l)
        prev_r, prev_l = pose["arm_right"], pose["arm_left"]
        keys[t] = {n: [round(v, 1) for v in pose[n]] for n in ("body", "head", "arm_right", "arm_left", "axe")}
        print(f"{t}: {keys[t]},  # err right {er:.2f} left {el:.2f}")
    return keys


CHOP_KEYS: dict = {   # solved by solve_chop() from CHOP_TARGETS
    0.1: {'body': [-4, 0, 0], 'head': [2.8, 0, 0], 'arm_right': [-69, -31, -2], 'arm_left': [-31, 0, 59], 'axe': [51.3, -171.3, 29.9]},
    0.22: {'body': [-10, 0, 0], 'head': [7.0, 0, 0], 'arm_right': [-112, -35, 0], 'arm_left': [-90, 42, 0], 'axe': [86.1, -192.4, 33.0]},
    0.4: {'body': [18, 0, 0], 'head': [-12.6, 0, 0], 'arm_right': [-54, -31, 0], 'arm_left': [-53, 63, 19], 'axe': [-6.6, -162.4, 25.9]},
    0.5: {'body': [22, 0, 0], 'head': [-15.4, 0, 0], 'arm_right': [-43, -29, -7], 'arm_left': [-58, 63, 13], 'axe': [-22.3, -164.4, 25.7]},
    0.7: {'body': [10, 0, 0], 'head': [-7.0, 0, 0], 'arm_right': [-29, 1, -22], 'arm_left': [-21, 1, 68], 'axe': [-12.5, -191.3, 19.0]},
}


def _chop_keys():
    keys = {t: {n: list(v) for n, v in k.items()} for t, k in (CHOP_KEYS or solve_chop()).items()}
    # hold the wind-up for a beat, rearing back a little further (the arms ride on the body, so the
    # fists stay on the haft); the head looks up at the target over the axe
    hold = {n: list(v) for n, v in keys[0.22].items()}
    hold["body"] = [-14, 0, 0]
    hold["head"] = [3.0, 0, 0]
    keys[0.30] = hold
    return dict(sorted(keys.items()))


CHOP_LEGS = {   # braced stance: left foot forward, right foot back
    0.0: (0, 0), 0.22: (-12, 10), 0.30: (-13, 12), 0.40: (-18, 14), 0.50: (-18, 14), 0.70: (-8, 6), CHOP_LENGTH: (0, 0),
}


def _attack():
    keys = {0.0: {}}
    keys.update(_chop_keys())
    keys[CHOP_LENGTH] = {}
    for t in keys:
        ts = sorted(CHOP_LEGS)
        for t0, t1 in zip(ts, ts[1:]):
            if t0 <= t <= t1:
                f = (t - t0) / (t1 - t0)
                l = CHOP_LEGS[t0][0] + (CHOP_LEGS[t1][0] - CHOP_LEGS[t0][0]) * f
                r = CHOP_LEGS[t0][1] + (CHOP_LEGS[t1][1] - CHOP_LEGS[t0][1]) * f
                keys[t]["leg_left"], keys[t]["leg_right"] = [l, 0, -4], [r, 0, 2]
                break
    # secondary motion: everything loose trails the swing and snaps on the impact
    trail = {0: 0, 0.10: -4, 0.22: -10, 0.30: -12, 0.40: 16, 0.50: 8, 0.70: -3, CHOP_LENGTH: 0}
    for t, p in keys.items():
        v = trail[min(trail, key=lambda k: abs(k - t))]
        full = {**{n: REST[n] for n in ("body", "leg_left", "leg_right")}, **p}
        p["wrap_tail"] = _r("wrap_tail", (-v * 1.2, 0, 0))
        p["sapling"] = _r("sapling", (v * 0.5, 0, 0))
        p["sapling_leaves"] = _r("sapling_leaves", (v * 0.6, 0, v * 0.3))
        for side in ("left", "right"):
            p[f"antler_{side}_tip"] = _r(f"antler_{side}_tip", (v, 0, 0))
        _robe_follow(full)
        p["robe_front"], p["robe_back"] = full["robe_front"], full["robe_back"]
        _drag_root(full)
        p["heel_root"] = full["heel_root"]
    names = sorted({n for p in keys.values() for n in p})
    frames = {t: {n: p.get(n, REST[n]) for n in names} for t, p in keys.items()}
    bones_ = _tracks(frames)
    bones_["root"] = {"position": _grounded({t: _full(p) for t, p in frames.items()})}
    return clip(CHOP_LENGTH, bones_)


# ---- hurt: the wood takes the blow - a hard creaking shake through the whole trunk (bark
# splinters), the head snaps aside, leaves and antlers shiver
def _hurt():
    def pose(ph):
        t = ph * 0.3
        hit = min(t / 0.04, 1.0) * math.exp(-max(t - 0.04, 0) * 12)
        shake = math.sin(t * 2 * math.pi * 11) * math.exp(-t * 9)
        p = {
            "body": _r("body", (-7 * hit, 3 * shake, 5 * shake)),
            "head": _r("head", (-9 * hit, -10 * hit + 4 * shake, 6 * hit - 4 * shake)),
            "arm_left": _r("arm_left", (-6 * hit, 0, 5 * hit + 3 * shake)),
            "arm_right": _r("arm_right", (-10 * hit, 0, -7 * hit - 3 * shake)),
            "axe": _r("axe", (12 * hit, 0, 0)),
            "wrap_tail": _r("wrap_tail", (10 * hit, 0, 8 * shake)),
            "sapling": _r("sapling", (6 * hit, 0, 10 * shake)),
            "sapling_leaves": _r("sapling_leaves", (8 * shake, 0, -10 * shake)),
        }
        for side, s in (("left", 1), ("right", -1)):
            p[f"antler_{side}_tip"] = _r(f"antler_{side}_tip", (-8 * hit, 0, s * 6 * shake))
            p[f"antler_{side}_tine"] = _r(f"antler_{side}_tine", (0, 0, -s * 5 * shake))
        _robe_follow(p)
        _drag_root(p)
        return p

    frames = {i * 0.3 / 15: pose(i / 15) for i in range(15)}
    frames[0.3] = {n: REST[n] for n in frames[0.0]}
    bones_ = _tracks(frames)
    bones_["root"] = {"position": _grounded({t: _full(p) for t, p in frames.items()})}
    return clip(0.3, bones_)


# ---- death: felled like a tree. A creak as he rocks back, the arms drop to his sides, then he goes
# over stiff as a trunk, forward on his face, slowly at first and then fast; he hits the ground,
# bounces once and lies still. The toes are the hinge (they stay where they stand).
DEATH = 1.4
FALL = {0.0: 0, 0.12: -3, 0.22: -4, 0.32: 4, 0.42: 15, 0.52: 33, 0.6: 55, 0.67: 78, 0.72: 92,
        0.78: 84, 0.86: 90, DEATH: 90}
HINGE = (0.0, 0.0, -2.0)


def _death():
    def pose(t):
        drop = min(max((t - 0.05) / 0.2, 0.0), 1.0)
        impact = math.exp(-max(t - 0.72, 0) * 10) * (t >= 0.72)
        return {
            "body": [REST["body"][0] * (1 - drop), 0, REST["body"][2] * (1 - drop)],
            "head": [REST["head"][0] - 6 * drop - 10 * impact, REST["head"][1] * (1 - drop), REST["head"][2] * (1 - drop)],
            "arm_left": [-64 + 60 * drop - 25 * impact, 0, 2 * drop],
            "arm_right": [-4 - 8 * impact, 0, -2 * drop],
            "axe": [30 * drop + 40 * impact, 0, 10 * drop],
            "leg_left": [0, 0, -4 * (1 - drop)],
            "leg_right": [0, 0, 2 * (1 - drop)],
            "sapling": _r("sapling", (-14 * impact, 0, 0)),
            "sapling_leaves": _r("sapling_leaves", (-10 * impact, 0, 6 * impact)),
            "wrap_tail": _r("wrap_tail", (-30 * min(max((t - 0.4) / 0.3, 0), 1) + 20 * impact, 0, 0)),
            **{f"antler_{s}_tip": _r(f"antler_{s}_tip", (-10 * impact, 0, 0)) for s in ("left", "right")},
        }

    frames = {}
    for t in FALL:
        p = pose(t)
        _robe_follow(p)
        p["robe_front"][0] += -10 * min(max((t - 0.4) / 0.3, 0), 1)
        _drag_root(p)
        frames[t] = p
    bones_ = _tracks(frames)
    solid = tuple(n for n in _BONES if _BONES[n].cubes)
    rot, pos = {}, {}
    for t, p in frames.items():
        roll = [FALL[t], 0, 0]
        full = {**_full(p), "root": roll}
        h = point("root", HINGE, full)
        dz = HINGE[2] - h[2]
        lift = -_lowest(full, {"root": (0, 0, dz)}, prefixes=solid)
        rot[t], pos[t] = roll, [0, round(lift, 2), round(dz, 2)]
    bones_["root"] = {"rotation": kf(rot), "position": kf(pos)}
    return clip(DEATH, bones_, loop="hold_on_last_frame")


SPEC = {
    "name": "Rooted Husk", "name_de": "Verwurzelter Wüstenzombie", "faction": "Living",
    "summary": "Ein Wüstenwanderer, den ein uralter Baumgeist verschluckt hat: halb toter Nomade, halb lebender Baum. Unter dem verblichenen Indigo-Turban glühen nur noch zwei grüne Augen, aus dem Kopf wachsen ein Wurzelgeweih und ein kleiner Eichensetzling, Rinde kriecht den linken Arm hinauf und das verwurzelte linke Bein schleift er hinter sich her. Mit seiner alten Holzfälleraxt holt er beidhändig über den Kopf aus – und fällt am Ende selbst wie ein gefällter Baum.",
    "abilities": ["Beidhändiger Holzfällerhieb über den Kopf", "Wurzelgeweih und Setzling", "Leuchtende grüne Augen"],
    "sounds": ["rooted_husk/ambient", "rooted_husk/hurt", "rooted_husk/death"],
    "density": 1, "post_geo": post_geo, "bones": bones, "clips": clips, "scale": 1.0, "bounds": (2, 3),
    "clips_absolute": True,
    "materials": [("*", _material)],
}
