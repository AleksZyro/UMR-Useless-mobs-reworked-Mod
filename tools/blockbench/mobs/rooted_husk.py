"""Rooted Husk: a vanilla Minecraft husk that living roots have overgrown (vanilla-plus).

Hitbox 1.10 x 2.15. Build (faces -Z, model left = +X): the exact vanilla husk/zombie cuboids, sizes
and pivots - 8x8x8 head, 8x12x4 body, 4x12x4 arms and legs in one piece each - textured by sampling
the vanilla 1.20.1 husk texture texel for texel (Modelle/References/vanilla_1.20.1/husk.png).
The roots are a few chunky additions only:
- root antlers out of the head: per side a 2 px beam, one outward tine and a tip bending outwards,
- one thick root wrapped round the left leg (two 6x2x6 bands, a root foot going into the ground,
  the strand between the bands painted on the trousers),
- a small root clump on the upper back with a strand painted up to the left shoulder,
- moss painted on the crown round the antler bases, on the left shoulder and on the clump,
- the vanilla eyes glow green (glowmask).
Weapon: the stone axe in the right fist. At rest it hangs from the hand beside the leg, the
attack is a two-handed overhead chop with both fists on the haft (vanilla zombie arms raised).

Texture: vanilla texel density (1 texel per model pixel), vanilla palette and shading.
"""
from __future__ import annotations

import math
from types import SimpleNamespace

from surface import VanillaModel, VanillaPart, hexc
from umr_mob import Bone, box, clip, kf, to_geo_hd


# ------------------------------------------------------------------------------------- rest pose
REST_ROT = {"arm_left": (-62, 0, 0), "arm_right": (-4, 0, 0)}
AXE_REST = (0, 0, 0)          # haft straight down from the fist, head beside the shin, bit forward

TAGS: dict = {}


def _bone(name, parent, pivot, rotation=None, cubes=()):
    out = []
    for tag, cube in cubes:
        TAGS[(name, tuple(round(v, 3) for v in cube[0]), tuple(cube[1]))] = tag
        out.append(cube)
    return Bone(name, parent, pivot, rotation if rotation is not None else REST_ROT.get(name, (0, 0, 0)), out)


def _antlers():
    """Root antlers: per side a 2 px beam leaning out and back, an outward tine and a tip."""
    out = []
    for side, s in (("left", 1), ("right", -1)):
        def X(x0, w):                      # mirror a box x range to the right side
            return x0 if s > 0 else -(x0 + w)
        out += [
            _bone(f"antler_{side}", "head", (3 * s, 32, 0), (-8, 0, 14 * s), [
                ("antler", box(X(2, 2), 32, -1, 2, 5, 2))]),
            _bone(f"antler_{side}_tine", f"antler_{side}", (4 * s, 34.5, 0), (0, 0, -38 * s), [
                ("antler", box(X(4, 3), 34, -1, 3, 2, 2))]),
            _bone(f"antler_{side}_tip", f"antler_{side}", (3 * s, 37, 0), (-12, 0, 26 * s), [
                ("antler", box(X(2, 2), 37, -1, 2, 4, 2))]),
        ]
    return out


def bones() -> list[Bone]:
    TAGS.clear()
    b = [
        _bone("root", None, (0, 0, 0)),
        _bone("body", "root", (0, 12, 0), cubes=[("body", box(-4, 12, -2, 8, 12, 4))]),
        _bone("head", "body", (0, 24, 0), cubes=[("head", box(-4, 24, -4, 8, 8, 8))]),
        # small root clump on the upper back, a knot growing out of its top
        _bone("back_roots", "body", (0, 18, 3), cubes=[
            ("clump", box(-3, 15, 2, 5, 5, 2)), ("clump_knot", box(-1, 20, 2, 3, 2, 1))]),
        _bone("arm_left", "body", (5, 22, 0), cubes=[("left_arm", box(4, 12, -2, 4, 12, 4))]),
        _bone("arm_right", "body", (-5, 22, 0), cubes=[("right_arm", box(-8, 12, -2, 4, 12, 4))]),
        # stone axe, the haft through the right fist (grip near the butt), head down beside the shin
        _bone("axe", "arm_right", (-6, 13, 0), AXE_REST, [
            ("haft", box(-6.5, 1, -0.5, 1, 16, 1)),
            ("lashing", box(-7, 3, -1, 2, 3, 2)),
            ("cheek", box(-7, 2, -4, 2, 5, 3)),
            ("bit", box(-6.5, 1, -6, 1, 7, 2))]),
        _bone("leg_left", "root", (1.9, 12, 0), cubes=[
            ("left_leg", box(-0.1, 0, -2, 4, 12, 4)),
            ("root_foot", box(3.9, 0, -1, 2, 2, 2))]),
        # the thick root winds round the left leg: two bands, tilted against each other like a spiral
        _bone("shin_wrap_low", "leg_left", (1.9, 3, 0), (0, 0, 6), [
            ("wrap", box(-1.1, 2, -3, 6, 2, 6))]),
        _bone("shin_wrap_high", "leg_left", (1.9, 8, 0), (0, 0, -7), [
            ("wrap", box(-1.1, 7, -3, 6, 2, 6))]),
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
EYE = {"mid": "#5fc22c", "hot": "#b8ff6a"}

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


def _texels(cube):
    """(tx, ty, ctx) for every texel: face, column i / row j in the face rect (row 0 = top), the
    surface point p in rest geo coordinates and cube-local pixel indices cx/cy/cz."""
    (x0, y0, z0), (sx, sy, sz) = cube["origin"], cube["size"]
    x1, y1, z1 = x0 + sx, y0 + sy, z0 + sz
    for face, uv in cube["uv"].items():
        (u0, v0), (w, h) = uv["uv"], uv["uv_size"]
        w, h = int(abs(w)), int(abs(h))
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
                yield int(u0) + i, int(v0) + j, SimpleNamespace(
                    face=face, i=i, j=j, w=w, h=h, p=p, n=_N[face], s=(sx, sy, sz), cx=cx, cy=cy, cz=cz)


# ------------------------------------------------------------------------------------- overlays
# Moss clusters (cube-local pixel coordinates), placed by hand like vanilla detail pixels.
HEAD_TOP_MOSS = {(5, 2): 2, (6, 2): 1, (5, 3): 1, (1, 2): 2, (2, 2): 1, (2, 3): 1, (6, 5): 3, (7, 5): 2,
                 (5, 5): 2, (6, 6): 1, (0, 5): 2, (1, 5): 1, (1, 6): 3, (3, 1): 2}
SHOULDER_MOSS_UP = {(0, 0): 2, (1, 0): 1, (0, 1): 1, (1, 1): 3, (2, 1): 2, (0, 2): 1}
# side faces of the left upper arm: (face, column along the face, row from the top) -> tone
SHOULDER_MOSS_SIDE = {("north", 1, 0): 2, ("north", 2, 0): 1, ("north", 3, 0): 2, ("north", 2, 1): 1,
                      ("west", 0, 0): 1, ("west", 1, 0): 2, ("west", 2, 0): 1, ("west", 3, 0): 2,
                      ("west", 1, 1): 1, ("west", 3, 1): 0, ("south", 0, 0): 2, ("south", 1, 0): 1,
                      ("east", 3, 0): 1}
HEAD_SIDE_MOSS = {("west", 4, 0): 1, ("west", 5, 0): 2, ("west", 5, 1): 0,
                  ("east", 3, 0): 1, ("east", 2, 0): 2, ("east", 6, 0): 1}
# the root strand on the back of the robe: from the clump up to the left shoulder (south face
# columns counted from model -X, rows from the bottom); 2 px wide, a dark lower flank
BACK_STRAND = {(5, 8): 4, (6, 8): 2, (6, 9): 4, (7, 9): 2, (6, 10): 4, (7, 10): 3, (7, 11): 4, (6, 11): 3,
               (1, 2): 4, (0, 2): 2, (0, 1): 3}
# the strand between the two leg bands, painted on the left trouser leg: (face, column, row from bottom)
LEG_STRAND = {("north", 3, 4): 3, ("north", 2, 4): 2, ("north", 2, 5): 4, ("north", 1, 5): 2,
              ("north", 1, 6): 4, ("north", 0, 6): 2, ("east", 3, 6): 3, ("east", 2, 6): 2,
              ("west", 0, 4): 3, ("west", 1, 4): 2, ("west", 1, 5): 3,
              ("south", 3, 5): 3, ("south", 2, 6): 3, ("south", 1, 6): 2}


def _col(c):
    """Column index along a side face as seen from outside, left to right."""
    return c.i


def _vanilla(tag, c):
    col = HUSK.sample(c.p, c.n, only=(tag,))
    if col is None:
        return None
    rowtop = c.j
    if tag == "head":
        if c.face == "north" and c.cy == 3 and c.cx in (1, 2, 5, 6):      # the vanilla eye pixels
            hot = c.cx in (2, 5)
            return _c(EYE["hot"] if hot else EYE["mid"]), True
        if c.face == "up" and (c.cx, c.cz) in HEAD_TOP_MOSS:
            return _c(MOSS[HEAD_TOP_MOSS[(c.cx, c.cz)]])
        if (c.face, c.i, rowtop) in HEAD_SIDE_MOSS:
            return _c(MOSS[HEAD_SIDE_MOSS[(c.face, c.i, rowtop)]])
    if tag == "left_arm":
        if c.face == "up" and (c.cx, c.cz) in SHOULDER_MOSS_UP:
            return _c(MOSS[SHOULDER_MOSS_UP[(c.cx, c.cz)]])
        if (c.face, c.i, rowtop) in SHOULDER_MOSS_SIDE:
            return _c(MOSS[SHOULDER_MOSS_SIDE[(c.face, c.i, rowtop)]])
    if tag == "body" and c.face == "south" and (c.cx, c.cy) in BACK_STRAND:
        return _c(BARK[BACK_STRAND[(c.cx, c.cy)]])
    if tag == "left_leg" and (c.face, c.i, c.cy) in LEG_STRAND:
        return _c(BARK[LEG_STRAND[(c.face, c.i, c.cy)]])
    return col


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
        lit = across == 0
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


def _clump(c, tag):
    """Back root clump: knotted bark, moss on top."""
    if c.face == "up":
        return _c(MOSS[3] if (c.cx + c.cz) % 2 == 0 else MOSS[2])
    if c.face == "down":
        return _c(BARK[0])
    top = c.j == 0
    if top and (c.i % 3) != 1:
        return _c(MOSS[1])                                   # moss creeping over the top edge
    if tag == "clump" and c.face == "south":
        knots = {(1, 2): 1, (3, 3): 1, (2, 4): 0, (0, 3): 2, (4, 1): 2}
        if (c.i, c.j) in knots:
            return _c(BARK[knots[(c.i, c.j)]])
        return _c(BARK[4] if (c.i + c.j) % 4 == 0 else BARK[3])
    shade = 0 if c.face in ("north", "west", "south") else 1
    return _c(BARK[(3 if (c.i + c.j) % 3 else 2) - shade])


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
    if tag == "wrap":
        return _wrap(c)
    if tag in ("clump", "clump_knot"):
        return _clump(c, tag)
    if tag == "root_foot":
        return _bark(c)
    if bone in ("antler_left", "antler_right"):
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
FEET = ("leg_left", "leg_right")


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


def point(name, local, pose):
    """World position of a rest-space point carried by bone ``name`` in a posed model."""
    r, t = _world(name, pose, {}, {})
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


def _antler_sway(p, ph, amp, reps=1):
    """The antler tips and tines give a little to every move (secondary motion)."""
    for side, s in (("left", 1), ("right", -1)):
        p[f"antler_{side}_tip"] = _r(f"antler_{side}_tip", (2 * amp * _w(ph * reps, 0.2), 0, s * 2.5 * amp * _w(ph * reps)))
        p[f"antler_{side}_tine"] = _r(f"antler_{side}_tine", (0, 0, s * 2 * amp * _w(ph * reps, 0.35)))


# ---- idle: vanilla zombie idle - the free left arm held forward and bobbing, the right arm hangs
# with the axe, slow breathing, the head looks round
IDLE = 4.0


def _idle():
    def pose(ph):
        br = _w(ph * 2)
        p = {
            "body": _r("body", (1.0 * br, 0, 0)),
            "head": _r("head", (-1.0 * br + 3 * _w(ph, 0.6), 16 * _w(ph, 0.05), 0)),
            "arm_left": _r("arm_left", (-3 * _w(ph * 2, 0.1), 0, 2 + 2 * _w(ph * 2, 0.3))),
            "arm_right": _r("arm_right", (-1.5 * br, 0, -1.5 - 1.5 * _w(ph * 2, 0.3))),
            "axe": _r("axe", (2.5 * _w(ph * 2, 0.35), 0, 0)),       # the axe swings in the slack grip
        }
        _antler_sway(p, ph, 0.8, 2)
        return p

    frames = _sample(IDLE, 32, pose)
    bones_ = _tracks(frames)
    bones_["root"] = {"position": _grounded({t: _full(p) for t, p in frames.items()})}
    return clip(IDLE, bones_, loop=True)


# ---- walk: the vanilla zombie walk - straight legs swinging from the hip, both arms held forward,
# a little lower than vanilla because of the axe; the axe head hangs below the right fist and swings
WALK = 1.4


def _walk():
    def pose(ph):
        sw = _w(ph)                                          # +: left leg back, right leg forward
        p = {
            "body": _r("body", (0, -3 * sw, 0)),
            "head": _r("head", (0, 3 * sw, 0)),
            "arm_left": [-62 - 4 * _w(ph * 2, 0.1) - 5 * sw, 0, 3 + 2 * _w(ph * 2, 0.3)],
            "arm_right": [-48 - 4 * _w(ph * 2, 0.1) + 5 * sw, 0, -3 - 2 * _w(ph * 2, 0.3)],
            "axe": [20 + 6 * _w(ph, 0.15), 0, 0],            # the wrist lets the axe head hang
            "leg_left": [30 * sw, 0, 0],
            "leg_right": [-30 * sw, 0, 0],
        }
        _antler_sway(p, ph, 1.4, 2)
        return p

    frames = _sample(WALK, 24, pose)
    bones_ = _tracks(frames)
    bones_["root"] = {"position": _grounded({t: _full(p) for t, p in frames.items()})}
    return clip(WALK, bones_, loop=True)


# ---- attack: the two-handed overhead chop. Both vanilla arms go up, the fists meet on the haft
# (keys solved with forward kinematics in ``_chop_keys``: the left fist sits on the haft right below
# the right one), the axe head comes up behind the head and swings down in front.
#   0.00 carry - 0.22 wind-up over the head - 0.40 hit (the entity's contact tick) - 0.50 follow
#   through - 0.90 back to the carry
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
    return CHOP_KEYS or solve_chop()


CHOP_LEGS = {   # braced stance: left foot forward, right foot back
    0.0: (0, 0), 0.22: (-12, 10), 0.40: (-18, 14), 0.50: (-18, 14), 0.70: (-8, 6), CHOP_LENGTH: (0, 0),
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
                keys[t]["leg_left"], keys[t]["leg_right"] = [l, 0, 0], [r, 0, 0]
                break
    names = sorted({n for p in keys.values() for n in p})
    frames = {t: {n: p.get(n, REST[n]) for n in names} for t, p in keys.items()}
    bones_ = _tracks(frames)
    trail = {0: 0, 0.22: -10, 0.40: 14, 0.50: 8, 0.70: -3, CHOP_LENGTH: 0}
    for side in ("left", "right"):
        n = f"antler_{side}_tip"
        bones_[n] = {"rotation": kf({t: _r(n, (v, 0, 0)) for t, v in trail.items()})}
    bones_["root"] = {"position": _grounded({t: _full(p) for t, p in frames.items()})}
    return clip(CHOP_LENGTH, bones_)


# ---- hurt: the body jerks back, the head snaps aside, the arms fling up a little
def _hurt():
    hit = {"body": (-8, 6, 0), "head": (-10, -8, 4), "arm_left": (-10, 0, 8), "arm_right": (-12, 0, -8),
           "antler_left_tip": (-8, 0, 0), "antler_right_tip": (-8, 0, 0)}
    back = {"body": (3, -2, 0), "head": (3, 3, -1), "arm_left": (3, 0, -2), "arm_right": (3, 0, 2),
            "antler_left_tip": (5, 0, 0), "antler_right_tip": (5, 0, 0)}
    keys = {0: {}, 0.07: {n: _r(n, d) for n, d in hit.items()}, 0.17: {n: _r(n, d) for n, d in back.items()}, 0.3: {}}
    names = sorted({n for p in keys.values() for n in p})
    frames = {t: {n: p.get(n, REST[n]) for n in names} for t, p in keys.items()}
    bones_ = _tracks(frames)
    bones_["root"] = {"position": _grounded({t: _full(p) for t, p in frames.items()})}
    return clip(0.3, bones_)


# ---- death: like a vanilla mob it tips over sideways and lies still; the arms go slack
def _death():
    slack = {"arm_left": [-30, 0, 6], "arm_right": [-10, 0, -6], "head": [8, 0, -6], "axe": [20, 0, 0]}
    lying = {"arm_left": [-12, 0, 2], "arm_right": [-4, 0, -2], "head": [4, 0, -10], "axe": [30, 0, 0]}
    keys = {0: {}, 0.3: slack, 0.8: lying, 1.4: lying}
    roll = {0: [0, 0, 0], 0.3: [0, 0, -14], 0.8: [0, 0, -92], 0.95: [0, 0, -88], 1.4: [0, 0, -90]}
    keys[0.95] = lying
    names = sorted({n for p in keys.values() for n in p})
    frames = {t: {n: p.get(n, REST[n]) for n in names} for t, p in sorted(keys.items())}
    bones_ = _tracks(frames)
    solid = tuple(n for n in _BONES if _BONES[n].cubes)
    pos = {}
    for t, p in frames.items():
        full = {**_full(p), "root": roll[t]}
        pos[t] = [0, round(-_lowest(full, prefixes=solid), 2), 0]
    bones_["root"] = {"rotation": kf(roll), "position": kf(pos)}
    return clip(1.4, bones_, loop="hold_on_last_frame")


SPEC = {
    "name": "Rooted Husk", "name_de": "Verwurzelter Wüstenzombie", "faction": "Living",
    "summary": "Ein Vanilla-Husk, den lebende Wurzeln überwachsen haben: ein Wurzelgeweih wächst aus dem Kopf, eine dicke Wurzel windet sich um das linke Bein, ein Wurzelballen sitzt auf dem Rücken, Moos auf Kopf und Schulter, die Augen leuchten grün. Trägt die Steinaxt locker in der Hand und schlägt sie beidhändig über den Kopf nieder.",
    "abilities": ["Beidhändiger Axthieb über den Kopf", "Wurzelgeweih", "Leuchtende grüne Augen"],
    "sounds": ["rooted_husk/ambient", "rooted_husk/hurt", "rooted_husk/death"],
    "density": 1, "post_geo": post_geo, "bones": bones, "clips": clips, "scale": 1.0, "bounds": (2, 3),
    "clips_absolute": True,
    "materials": [("*", _material)],
}
