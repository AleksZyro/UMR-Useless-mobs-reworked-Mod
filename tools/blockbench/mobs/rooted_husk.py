"""Rooted Husk: a desert nomad swallowed by an old tree spirit - half dead wanderer, half living tree.

Hitbox 1.10 x 2.15. Build (faces -Z, model left = +X): the vanilla husk/zombie proportions (8x8x8
head, 8x12x4 body, 4-wide limbs, shoulders at 24, hips at 12) reworked in the "middle way":
the limbs are split at elbow/wrist and knee, the head is shaped under the cloth, the clothes hang
as real panels, and the roots are 3D strands. Texture at density 2 (2 texels per model pixel),
painted in calm, deliberate pixel art (light from above, a few tones per material, no noise).

Character:
- the nomad: a faded indigo turban with a rolled brow band (a heavy frown over the eyes), a veil over
  nose, mouth and chin (the nose and the jaw show as shapes under the cloth) with a pointed end
  hanging on the chest, so only a slit with the glowing green eyes is left; a wrap tail hanging down
  the back with a bone bead; a long sun-bleached robe (tunic, sleeves to the elbow) with front, back
  and side panels hanging below an indigo sash with a knot and two hanging ends; a leather strap
  across the chest; linen leg wraps, a sandal; dry, cracked husk skin,
- the tree: root antlers as a crown out of the turban, a small oak sapling sprouting between them,
  bark creeping up the left arm (forearm and hand bark-covered, root strands winding round the
  forearm and up the sleeve, moss on the shoulder), the left leg rooted (the shin overgrown with
  bark, three root strands winding round it, root toes and a root dragging behind the heel), a root
  strand painted up the back to the left shoulder,
- posture: root-bound and stiff, leaning onto the rooted left side, head cocked.
Weapon: his old stone axe in the right fist (the wood-cutter's axe - the haft is now bound with
roots). At rest it hangs beside the leg; the attack is a two-handed overhead chop.
"""
from __future__ import annotations

import math
import zlib
from types import SimpleNamespace

from surface import hexc
from umr_mob import Bone, box, clip, kf, to_geo_hd


# ------------------------------------------------------------------------------------- rest pose
D = 2                         # texels per model pixel
LEAN = 5.0                    # body rolls onto the rooted left side
REST_ROT = {
    "body": (4, 0, LEAN),     # hunched a little, leaning left
    "head": (3, 8, -7),       # cocked against the lean, looking a bit to its right
    "arm_left": (-50, 0, 0),  # the bark arm held out stiff (vanilla zombie arm), a little bent
    "forearm_left": (-14, 0, 0),
    "hand_left": (10, 0, 0),  # the heavy bark hand droops
    "arm_right": (-4, 0, 0),  # the axe arm hangs
    "forearm_right": (-8, 0, 0),
    "leg_left": (0, 0, -4),   # the rooted leg planted a little outwards
    "leg_right": (-2, 0, 2),
    "shin_right": (4, 0, 0),
    "wrap_tail": (-12, 0, 0),
    "wrap_tail_end": (6, 0, 0),
    "veil_drape": (-6, 0, 0),
    "sapling": (-6, 0, 7),
    "robe_front": (-2, 0, 0),
    "robe_back": (3, 0, 0),
    "robe_side_left": (0, 0, -7),
    "robe_side_right": (0, 0, 7),
    "sash_tail": (-6, 0, 0),
}
AXE_REST = (14, 0, 0)         # haft hanging down from the fist, head beside the shin, bit forward

TAGS: dict = {}


def _bone(name, parent, pivot, rotation=None, cubes=()):
    out = []
    for tag, cube in cubes:
        TAGS[(name, tuple(round(v, 3) for v in cube[0]), tuple(cube[1]))] = tag
        out.append(cube)
    return Bone(name, parent, pivot, rotation if rotation is not None else REST_ROT.get(name, (0, 0, 0)), out)


def _strand(name, parent, pivot, axis, length, rot, t=1.0):
    """A root strand: a 1 px thick bar of ``length`` centred on ``pivot`` along ``axis`` (0 x, 1 y,
    2 z), turned by ``rot`` round the pivot so it winds diagonally round a limb."""
    o = [pivot[k] - t / 2 for k in range(3)]
    s = [t, t, t]
    o[axis] = pivot[axis] - length / 2
    s[axis] = length
    return _bone(name, parent, pivot, rot, [("strand", (tuple(o), tuple(s)))])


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
                ("antler_tip", box(X(2, 1.5), 38, -0.75, 1.5, 4, 1.5))]),
        ]
    return out


def _arm(side):
    """Upper arm in its robe sleeve, forearm, fist (a palm block, a knuckle row and a thumb)."""
    s = 1 if side == "left" else -1
    tag = "bark" if side == "left" else "skin"

    def X(x0, w):
        return x0 if s > 0 else -(x0 + w)
    out = [
        _bone(f"arm_{side}", "body", (5 * s, 22, 0), cubes=[(f"sleeve", box(X(3.75, 4.5), 17, -2.25, 4.5, 7, 4.5))]),
        _bone(f"forearm_{side}", f"arm_{side}", (6 * s, 17.5, 0), cubes=[(f"forearm_{tag}", box(X(4, 4), 13.5, -2, 4, 4.5, 4))]),
        _bone(f"hand_{side}", f"forearm_{side}", (6 * s, 13.5, 0), cubes=[
            (f"hand_{tag}", box(X(4.25, 3.5), 11, -1.75, 3.5, 3, 3.5)),
            (f"knuckles_{tag}", box(X(4.25, 3.5), 11, -2.5, 3.5, 1, 1)),
            (f"thumb_{tag}", box(X(3.5, 1), 11.5, -2, 1, 1.5, 1.5))]),
    ]
    if side == "right":
        out[1].cubes.append(box(X(3.75, 4.5), 13.5, -2.25, 4.5, 1.5, 4.5))       # linen wrist wrap
        TAGS[(out[1].name, tuple(round(v, 3) for v in out[1].cubes[-1][0]), tuple(out[1].cubes[-1][1]))] = "wrist_wrap"
    return out


def bones() -> list[Bone]:
    TAGS.clear()
    b = [
        _bone("root", None, (0, 0, 0)),
        _bone("body", "root", (0, 12, 0), cubes=[
            ("tunic", box(-4, 12, -2, 8, 12, 4)),
            # the indigo sash round the waist with a knot on the left front
            ("sash", box(-4.5, 12.5, -2.5, 9, 2, 5)),
            ("sash_knot", box(1.5, 12, -3.5, 2.5, 2.5, 1))]),
        _bone("sash_tail", "body", (2.75, 12, -3.75), cubes=[
            ("sash_tail", box(1.75, 7.5, -4.25, 1, 4.5, 1)),
            ("sash_tail", box(3, 8.5, -4.25, 1, 3.5, 1))]),
        # the robe hangs below the sash as panels: front and back in two parts (they bend at the
        # knee line), one at each hip flaring out
        _bone("robe_front", "body", (0, 12.5, -2.75), cubes=[("robe", box(-3.5, 9, -3.25, 7, 3.5, 1))]),
        _bone("robe_front_hem", "robe_front", (0, 9, -2.75), cubes=[("robe_hem", box(-3.5, 6, -3.25, 7, 3, 1))]),
        _bone("robe_back", "body", (0, 12.5, 2.75), cubes=[("robe", box(-3.5, 9, 2.25, 7, 3.5, 1))]),
        _bone("robe_back_hem", "robe_back", (0, 9, 2.75), cubes=[("robe_hem", box(-3.5, 5.5, 2.25, 7, 3.5, 1))]),
        _bone("robe_side_left", "body", (4.75, 12.5, 0), cubes=[("robe_side", box(4.25, 7, -2, 1, 5.5, 4))]),
        _bone("robe_side_right", "body", (-4.75, 12.5, 0), cubes=[("robe_side", box(-5.25, 7, -2, 1, 5.5, 4))]),
        _bone("head", "body", (0, 24, 0), cubes=[
            ("skull", box(-4, 24, -4, 8, 8, 8)),
            # the head wrap: a turban with a rolled brow band over the eyes, a veil over nose, mouth
            # and chin; between them only the eye row stays open
            ("turban", box(-4.5, 28, -4.5, 9, 4.5, 9)),
            ("turban_top", box(-4, 32.5, -4, 8, 1, 8)),
            ("brow", box(-4.5, 28, -5.5, 9, 1.5, 1)),
            ("veil", box(-4.5, 24, -4.5, 9, 2.5, 9)),
            ("chin", box(-4, 22.5, -4.25, 8, 2, 8.5)),
            ("nose", box(-1, 24, -5.5, 2, 2.5, 1)),
            ("turban_knot", box(0.5, 29, 4.5, 4, 2, 1))]),
        _bone("veil_drape", "head", (0, 23, -5), cubes=[
            ("drape", box(-3, 21, -5.5, 6, 2.5, 1)),
            ("drape", box(-1.5, 20, -5.5, 3, 1, 1))]),
        _bone("wrap_tail", "head", (2.5, 30, 5), cubes=[("tail", box(1, 23, 5, 3, 7, 1))]),
        _bone("wrap_tail_end", "wrap_tail", (2.5, 23, 5.5), cubes=[("tail_end", box(1, 19, 5, 3, 4, 1))]),
        # an oak sapling sprouting from the crown between the antlers
        _bone("sapling", "head", (0, 33.5, 2), cubes=[("stem", box(-1, 33.5, 1, 2, 3, 2))]),
        _bone("sapling_leaves", "sapling", (0, 36.5, 2), cubes=[("leaves", box(-2.5, 35.5, -0.5, 5, 4, 5))]),
    ]
    b += _arm("left") + _arm("right")
    b += [
        # moss on the left shoulder where the bark arm meets the robe
        _bone("shoulder_moss", "arm_left", (6, 24, 0), cubes=[("moss", box(4.5, 24, -1.5, 3, 1, 3))]),
        # root strands winding round the bark forearm and up the sleeve
        _strand("arm_root_a", "forearm_left", (6, 14.5, -2.1), 0, 4.25, (0, 0, -15)),
        _strand("arm_root_b", "forearm_left", (8.1, 15.6, 0), 2, 4.25, (15, 0, 0)),
        _strand("arm_root_c", "forearm_left", (6, 16.7, 2.1), 0, 4.25, (0, 0, 15)),
        _strand("arm_root_d", "arm_left", (8.5, 20, 0.5), 1, 5.5, (14, 0, 6)),
        # stone axe, the haft through the right fist (grip near the butt), head down beside the shin
        _bone("axe", "hand_right", (-6, 12.5, 0), AXE_REST, [
            ("haft", box(-6.5, 0.5, -0.5, 1, 16, 1)),
            ("lashing", box(-7, 2.5, -1, 2, 3, 2)),
            ("cheek", box(-7, 1.5, -4, 2, 5, 3)),
            ("bit", box(-6.5, 0.5, -6, 1, 7, 2))]),
        _bone("leg_left", "root", (1.9, 12, 0), cubes=[("trousers", box(-0.1, 6, -2, 4, 6, 4))]),
        _bone("shin_left", "leg_left", (1.9, 6.5, 0), cubes=[
            ("shin_rooted", box(0.15, 1.5, -1.75, 3.5, 5.5, 3.5)),
            ("root_foot", box(-0.1, 0, -2.75, 4, 1.5, 4.75)),
            ("prong", box(0.4, 0, -4.25, 1, 1, 1.5)),
            ("prong", box(2.4, 0, -4.75, 1, 1, 2)),
            ("prong", box(3.9, 0, -1.5, 1.5, 1, 1))]),
        # a root dragging behind the heel (kept flat on the ground by the clips)
        _bone("heel_root", "shin_left", (1.9, 0.75, 2), cubes=[
            ("prong", box(1.15, 0, 2, 1.5, 1.5, 3.5)),
            ("prong", box(1.4, 0, 5.5, 1, 1, 1.5))]),
        # three root strands winding up round the rooted shin: front, outside, back
        _strand("leg_root_a", "shin_left", (1.9, 2.5, -1.85), 0, 3.75, (0, 0, -15)),
        _strand("leg_root_b", "shin_left", (3.75, 3.6, 0), 2, 3.75, (15, 0, 0)),
        _strand("leg_root_c", "shin_left", (1.9, 4.7, 1.85), 0, 3.75, (0, 0, 15)),
        _bone("leg_right", "root", (-1.9, 12, 0), cubes=[("trousers", box(-3.9, 6, -2, 4, 6, 4))]),
        _bone("shin_right", "leg_right", (-1.9, 6.5, 0), cubes=[
            ("shin_wrapped", box(-3.65, 1.5, -1.75, 3.5, 5.5, 3.5)),
            ("sandal", box(-3.9, 0, -2.75, 4, 1.5, 4.75))]),
    ]
    return b + _antlers()


def post_geo(geo: dict) -> None:
    """Per-face UVs at density 2 (2 texels per model pixel)."""
    hd = to_geo_hd(bones(), "geometry.rooted_husk", D, bounds=(2, 3), sizes=(128, 256, 512))
    geo.clear()
    geo.update(hd)


# ------------------------------------------------------------------------------------- palette
BARK = ["#24170c", "#36230f", "#4c3119", "#634123", "#7d5631", "#9a7042"]
MOSS = ["#34501a", "#4a6d21", "#5f8a2a", "#79a735", "#97c247"]
STONE = ["#47474b", "#5e5e63", "#77777b", "#929293", "#b0afaa", "#cbc9c0"]
WOOD = ["#4e3520", "#6a4a2b", "#86613a", "#9f7a4a"]
CLOTH = ["#1d2134", "#283049", "#36405f", "#475378", "#5c6990", "#7482a6"]      # faded indigo
SAND = ["#5f4d2e", "#7f6b45", "#9c875a", "#b6a06c", "#cab47e", "#ddc995"]       # sun-bleached robe
TROUSER = ["#33291b", "#463925", "#5b4b30", "#71603e", "#87744d"]
LINEN = ["#6b604b", "#8b7f63", "#a89b7a", "#c0b38f", "#d6caa4"]
LEATHER = ["#2b1d12", "#3f2b1a", "#573c23", "#6f4e2d", "#8a6439"]
SKIN = ["#3f3627", "#524835", "#665a44", "#7b6d53", "#918163", "#a69574"]       # dry husk skin
LEAF = ["#264a14", "#346419", "#467f22", "#5b9a2c", "#77b43c"]
BRASS = ["#7a5a22", "#a8812f", "#cfa549", "#ead07a"]
BONE = ["#a99f84", "#cfc6a8", "#ebe4cc"]
EYE = {"dim": "#2f7a1a", "mid": "#5fc22c", "hot": "#c4ff74"}


def _c(h):
    return hexc(h)


def _mix(a, b, t):
    a, b = hexc(a), hexc(b)
    return tuple(round(a[k] + (b[k] - a[k]) * t) for k in range(3)) + (255,)


def _tone(ramp, x):
    """Ramp colour at index ``x`` (clamped); a fractional index blends the two neighbours."""
    x = min(max(x, 0.0), len(ramp) - 1.0)
    lo = int(math.floor(x))
    f = x - lo
    if f < 0.05 or lo + 1 >= len(ramp):
        return _c(ramp[lo])
    return _mix(ramp[lo], ramp[lo + 1], f)


# light from above and a little from the front-left (+X is the model's left = the "west" face)
LIGHT = {"up": 1.0, "north": 0.0, "west": 0.0, "east": -0.5, "south": -0.5, "down": -2.0}
_N = {"north": (0, 0, -1), "south": (0, 0, 1), "west": (1, 0, 0), "east": (-1, 0, 0), "up": (0, 1, 0), "down": (0, -1, 0)}
_DIMS = {"north": (0, 1), "south": (0, 1), "east": (2, 1), "west": (2, 1), "up": (0, 2), "down": (0, 2)}
SIDES = ("north", "east", "south", "west")


def _texels(cube, name):
    """(tx, ty, ctx) for every texel: face, column i / row j in the face rect (row 0 = top), the
    surface point p in rest geo coordinates, ``k`` a column index running once round the four side
    faces (so patterns wrap round a cuboid) and the density ``den``."""
    (x0, y0, z0), (sx, sy, sz) = cube["origin"], cube["size"]
    size = (sx, sy, sz)
    for face, uv in cube["uv"].items():
        (u0, v0), (w, h) = uv["uv"], uv["uv_size"]
        w, h = int(abs(w)), int(abs(h))
        den = w / size[_DIMS[face][0]] if size[_DIMS[face][0]] else D
        off = {"north": 0, "west": sx, "south": sx + sz, "east": 2 * sx + sz}.get(face, 0) * den
        for j in range(h):
            v = (j + 0.5) / h
            for i in range(w):
                u = (i + 0.5) / w
                p = {"north": (x0 + u * sx, y0 + sy - v * sy, z0), "south": (x0 + sx - u * sx, y0 + sy - v * sy, z0 + sz),
                     "west": (x0 + sx, y0 + sy - v * sy, z0 + u * sz), "east": (x0, y0 + sy - v * sy, z0 + sz - u * sz),
                     "up": (x0 + sx - u * sx, y0 + sy, z0 + v * sz), "down": (x0 + sx - u * sx, y0, z0 + v * sz)}[face]
                yield int(u0) + i, int(v0) + j, SimpleNamespace(
                    face=face, i=i, j=j, w=w, h=h, p=p, n=_N[face], s=size, o=(x0, y0, z0), den=den,
                    k=int(off) + i, bone=name, key=(name, tuple(cube["origin"]), face))


def _seed(*key):
    return zlib.crc32(repr(key).encode())


class _Rng:
    """Tiny deterministic generator for *placing* a few hand-drawn features (cracks, burls, moss
    patches) - never for per-texel colour noise."""

    def __init__(self, *key):
        self.s = _seed(*key) or 1

    def __call__(self, n):
        self.s = (self.s * 1103515245 + 12345) & 0x7FFFFFFF
        return (self.s >> 8) % max(n, 1)


_FEATURES: dict = {}


def _cracks(c, per=48, length=(3, 5)):
    """Crack lines in dry skin for one face: a few short zig-zag lines running down, each with a
    lit lip on its right. {(i, j): 'crack' | 'lip'}."""
    key = ("crack", c.key, per)
    if key not in _FEATURES:
        out, rnd = {}, _Rng(*key)
        if c.w * c.h >= 16:
            for _ in range(max(1, c.w * c.h // per)):
                u, v = 1 + rnd(max(c.w - 2, 1)), rnd(max(c.h - 2, 1))
                for _t in range(length[0] + rnd(length[1] - length[0] + 1)):
                    if v >= c.h:
                        break
                    out[(u, v)] = "crack"
                    if (u + 1, v) not in out and u + 1 < c.w:
                        out[(u + 1, v)] = "lip"
                    u = min(max(u + (0, 1, -1, 0)[rnd(4)], 0), c.w - 1)
                    v += 1
        _FEATURES[key] = out
    return _FEATURES[key].get((c.i, c.j))


def _fold(k, period=8, phase=0):
    """Vertical fold profile across a cloth: two lit texels, a flat stretch, a shadow and a crease."""
    m = (k + phase) % period
    if m in (0, 1):
        return 1.0 if m == 1 else 0.5
    if m == period - 2:
        return -0.75
    if m == period - 1:
        return -1.5
    return 0.0


def _weave(c, base):
    """A calm twill: every fourth texel on a diagonal a third of a tone darker."""
    return base - 0.25 if (c.k + c.j) % 4 == 0 else base


# ------------------------------------------------------------------------------------- materials
def _skin(c, base=3.0):
    """Dry, cracked husk skin."""
    t = base + LIGHT[c.face]
    cr = _cracks(c) if c.face in SIDES else None
    if cr == "crack":
        return _tone(SKIN, t - 2)
    if cr == "lip":
        return _tone(SKIN, t + 1)
    return _tone(SKIN, t)


def _bark(c, along="y", moss_top=0.0, base=3.0):
    """Ridged bark: ridges run along the limb/strand, a lit ridge, a flat, a furrow; plates broken
    by short cross-cracks; moss on top surfaces (``moss_top`` = depth in model px from the top)."""
    if c.face == "up":
        if moss_top:
            return _tone(MOSS, 3 if (c.i + c.j) % 3 else 2)
        return _tone(BARK, base + 1.5 if along == "y" and (c.i + c.j) % 3 == 0 else base + 1)
    if c.face == "down":
        return _tone(BARK, base - 2)
    t = base + LIGHT[c.face]
    top = c.o[1] + c.s[1]
    if moss_top and top - c.p[1] < moss_top:
        depth = (top - c.p[1]) * c.den
        if depth < 1 or (depth < 2 and (c.k % 3) != 1) or (depth < 3 and c.k % 5 == 0):
            return _tone(MOSS, 3 if depth < 1 else 2)
    if along == "y":                                         # ridges run up the face
        col, row = c.k, c.j
    else:                                                    # strand along the face: ridges across rows
        col, row = c.j, c.k
    m = col % 4
    plate = (row + 3 * (col // 4)) % 7 == 0
    if m == 3:
        return _tone(BARK, t - 2)                            # furrow
    if plate and m in (1, 2):
        return _tone(BARK, t - 1.5)                          # cross-crack between bark plates
    if m == 0:
        return _tone(BARK, t + 1)                            # lit ridge
    return _tone(BARK, t)


def _root_strand(c):
    """A root strand: lit upper edge, a shaded lower edge, a notch every few texels along it."""
    s = c.s
    long_axis = max(range(3), key=lambda k: s[k])
    if c.face in ("up", "down"):
        if long_axis == 1:
            return _tone(BARK, 3)                            # cut end
        return _tone(BARK, 4.5 if c.face == "up" else 1)
    a = _DIMS[c.face]
    if long_axis not in a:
        return _tone(BARK, 2.5 if (c.i + c.j) % 2 == 0 else 3)                        # end grain
    if long_axis == a[0]:                                    # strand runs across the face
        along, across, n = c.i, c.j, c.h
    else:
        along, across, n = c.j, c.i, c.w
    t = 3.5 + LIGHT[c.face] * 0.5
    if along % 5 == 4:
        return _tone(BARK, t - 1.5)                          # notch
    return _tone(BARK, t + 1 if across == 0 else t - 0.5 if across == n - 1 else t)


def _moss(c):
    if c.face == "up":
        return _tone(MOSS, 4 if (c.i * 2 + c.j) % 5 == 0 else 3)
    if c.face == "down":
        return _tone(MOSS, 0)
    return _tone(MOSS, 2 if c.j == 0 else 1)


def _cloth_folds(c, ramp, base, period=8, phase=0):
    if c.face == "up":
        return _tone(ramp, base + 1)
    if c.face == "down":
        return _tone(ramp, base - 2)
    t = base + LIGHT[c.face] + _fold(c.k, period, phase)
    return _tone(ramp, _weave(c, t) if _fold(c.k, period, phase) == 0 else t)


# ---- head
def _skull(c):
    """Mostly under the wrap; only the eye slit row and the neck show."""
    y = c.p[1]
    if c.face == "north" and 26.5 <= y < 28:
        x = c.p[0]
        row = c.j - int((32 - 28) * c.den)                   # 0 = upper row of the slit
        for cxe in (-2.0, 2.0):                              # eye centres
            d = x - cxe
            if abs(d) < 1.0:
                q = min(int((d + 1.0) * c.den), 3)          # 0..3 from -X to +X
                if cxe < 0:
                    q = 3 - q                                # 0 = the inner corner (towards the nose)
                if row == 0:
                    col = ("shadow", "mid", "hot", "mid")[q]   # the brow dips at the inner corner: a frown
                elif row == 1:
                    col = ("mid", "hot", "hot", "mid")[q]
                else:
                    col = ("dim", "mid", "mid", "dim")[q]
                if col == "shadow":
                    return _c("#2a241a")
                return _c(EYE[col]), True
        return _c("#2a241a") if abs(x) > 3.5 or row == 0 else _c("#3a3226")
    return _skin(c, 2.0)


def _turban(c):
    """Wound indigo cloth: broad wraps running round the head on a slight slant, each wrap lit on
    its upper edge with a crease under it; lighter towards the crown."""
    if c.face == "up":
        return _tone(CLOTH, 4 if max(abs(c.p[0]), abs(c.p[2])) > 4 else 3)
    if c.face == "down":
        return _tone(CLOTH, 0)
    y = c.p[1]
    t = 2.5 + (y - 28) / 4.5 * 1.25 + LIGHT[c.face]
    m = (c.j + c.k // 6) % 4                                 # wraps 2 px high, stepping round the head
    if m == 0:
        t += 0.75                                            # lit upper edge of a wrap
    elif m == 3:
        t -= 1.0                                             # crease under it
    if c.face == "north" and y > 32 and 1.0 < c.p[0] < 3.5 and (c.i % 3 != 0 or y > 32.25):
        return _tone(MOSS, 3 if y > 32.25 else 2)            # moss creeping over the top edge
    return _tone(CLOTH, t)


def _turban_top(c):
    if c.face == "up":
        moss = {(2, 3), (3, 4), (2, 4), (6, 4), (6, 5), (5, 3), (1, 5), (4, 6), (5, 2), (2, 5)}
        cell = (int(c.p[0] + 4), int(c.p[2] + 4))
        if cell in moss:
            return _tone(MOSS, 3 if (cell[0] + cell[1]) % 2 else 2)
        r = max(abs(c.p[0]), abs(c.p[2]))
        return _tone(CLOTH, 5 if r > 3.5 else 4 if int(r * 2) % 3 else 3.5)
    return _tone(CLOTH, 4 + LIGHT[c.face] - (1 if c.j == c.h - 1 else 0))


def _brow(c):
    """The rolled brow band: a twisted roll, lit on top, a deep shadow on its underside (over the
    eyes), a brass pin in the middle."""
    if c.face == "up":
        return _tone(CLOTH, 4)
    if c.face == "down":
        return _c("#141726")
    if c.face == "north" and abs(c.p[0]) < 0.5:
        return _tone(BRASS, 3 if c.j == 0 else 2 if c.j == 1 else 1)
    t = 3 + LIGHT[c.face] - (c.j / max(c.h - 1, 1)) * 1.5
    if (c.k + c.j) % 5 == 0:
        t -= 1.25                                            # twist of the roll
    return _tone(CLOTH, t)


def _veil(c):
    """The veil over mouth and chin: shadow under the eyes, folds running down, a tear on the right
    cheek through which the dry husk skin shows."""
    if c.face == "up":
        return _tone(CLOTH, 1)
    if c.face == "down":
        return _tone(CLOTH, 0)
    if c.face == "north" and -3.5 < c.p[0] < -2.0 and 24.5 < c.p[1] < 26.0 and False:
        return _tone(SKIN, 2 if c.p[0] > -2.5 or c.p[1] < 25 else 3)          # the tear
    if c.j == 0:
        return _tone(CLOTH, 1)                               # shadow under the eye slit
    t = 3 + LIGHT[c.face] + _fold(c.k, 6, 2) * 0.8
    return _tone(CLOTH, _weave(c, t) if _fold(c.k, 6, 2) == 0 else t)


def _chin(c):
    if c.face == "down":
        return _tone(CLOTH, 0)
    if c.face == "up":
        return _tone(CLOTH, 1)
    t = 2.25 + LIGHT[c.face] + _fold(c.k, 6, 2) * 0.8
    if c.j == c.h - 1:
        t -= 0.75
    return _tone(CLOTH, t)


def _nose(c):
    """The nose under the cloth: lit bridge, shaded underside."""
    if c.face == "up":
        return _tone(CLOTH, 4)
    if c.face == "down":
        return _tone(CLOTH, 0.5)
    if c.face == "north":
        return _tone(CLOTH, 4 if c.j == 0 else 3.5 if c.j < c.h - 1 else 2)
    return _tone(CLOTH, 2 + LIGHT[c.face])


def _drape(c):
    """The pointed veil end hanging on the chest: folds running down, a fringe."""
    if c.face in ("up", "down"):
        return _tone(CLOTH, 1)
    t = 2.75 + LIGHT[c.face] + _fold(c.k, 5, 1) * 0.8
    if c.p[1] < 21.5 and c.o[1] > 20.5 or c.p[1] < 20.5:
        t = 2 if c.i % 2 else 3                              # fringe
    return _tone(CLOTH, t)


def _knot(c):
    if c.face == "up":
        return _tone(CLOTH, 4)
    t = 3 + LIGHT[c.face] - (1.5 if c.k % 4 == 0 else 0)
    return _tone(CLOTH, t)


def _tail(c, end=False):
    """The wrap tail down the back: a fold down the middle, a bone bead, a fringed end."""
    if c.face in ("up", "down"):
        return _tone(CLOTH, 1)
    if end and c.face in ("south", "north") and c.j in (1, 2) and c.i in (2, 3):
        return _tone(BONE, 2 if (c.i, c.j) == (2, 1) else 1)      # bone bead
    if end and c.j >= c.h - 2:
        return _tone(CLOTH, 1 if c.i % 2 else 3)             # fringe
    t = 2.75 + LIGHT[c.face] + _fold(c.k, 6, 0) * 0.8
    return _tone(CLOTH, t)


# ---- body
STRAP_W = 2.2


def _strap_d(x, y, back=False):
    """Distance (px) from the leather strap running from the right shoulder to the left hip."""
    # front: from (-3.5, 24) to (4, 14); the back mirrors it
    xs = -x if back else x
    return abs((xs + 3.5) * 10 - (24 - y) * 7.5) / math.hypot(10, 7.5)


def _tunic(c):
    """The robe's torso: sun-bleached cloth with vertical folds, a leather strap across the chest,
    a root strand painted up the back to the left shoulder."""
    if c.face == "up":
        return _tone(SAND, 4.5 if abs(c.p[0]) > 2 else 4)
    if c.face == "down":
        return _tone(SAND, 1)
    x, y = c.p[0], c.p[1]
    if c.face == "north":
        d = _strap_d(x, y)
        if d < STRAP_W / 2:
            if c.face == "north" and 15.5 < y < 17 and 1.0 < x < 2.6:
                return _tone(BRASS, 2 if y > 16.25 else 1)   # buckle
            edge = d > STRAP_W / 2 - 0.5
            return _tone(LEATHER, 2 if edge else 3 if (c.i + c.j) % 4 else 2.5)
        if d < STRAP_W / 2 + 0.5:
            return _tone(SAND, 1.5)                          # the strap's shadow on the cloth
    if c.face == "south":
        sx = (x + 4) * c.den
        k = BACK_STRAND.get((int(sx), int((y - 12) * c.den)))
        if k is not None:
            return _tone(BARK, k)
    if c.face == "north" and -0.75 < x < -0.25:
        return _tone(SAND, 1.5)                              # the robe's overlap seam
    if c.face == "north" and -0.25 < x < 0.25:
        return _tone(SAND, 4)
    t = 3 + LIGHT[c.face] + _fold(c.k, 9, 3) * 0.9
    if y > 22.5:
        t += 0.4                                             # shoulders catch the light
    return _tone(SAND, _weave(c, t) if _fold(c.k, 9, 3) == 0 else t)


def _strand_path():
    """The root strand on the back (south face, texel x from model -X... seen from behind, texel y
    from the bottom of the body): from the left hip up to the left shoulder."""
    out = {}
    pts = [(13, 4), (12, 6), (12, 8), (11, 10), (10, 12), (10, 14), (11, 16), (12, 18), (13, 20), (14, 22)]
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        for t in range(y1 - y0):
            x = round(x0 + (x1 - x0) * t / (y1 - y0))
            y = y0 + t
            out[(x - 1, y)] = 2
            out[(x, y)] = 4
            out[(x + 1, y)] = 3
            out.setdefault((x + 2, y), 1)
    for k, (x, y) in enumerate([(9, 11), (8, 11), (7, 12)]):           # a side rootlet
        out[(x, y)] = 3 if k < 2 else 2
    return out


BACK_STRAND = _strand_path()


def _sash(c):
    """Indigo sash wound round the waist: diagonal twists, lit top edge, a shadowed lower edge."""
    if c.face == "up":
        return _tone(CLOTH, 3.5)
    if c.face == "down":
        return _tone(CLOTH, 0.5)
    t = 3 + LIGHT[c.face]
    m = (c.k + c.j) % 6
    if m == 0:
        t -= 1.25
    elif m == 1:
        t += 0.75
    if c.j == 0:
        t += 0.5
    elif c.j == c.h - 1:
        t -= 0.75
    return _tone(CLOTH, t)


def _sash_knot(c):
    if c.face == "up":
        return _tone(CLOTH, 4)
    if c.face == "north" and 2.5 < c.p[0] < 3.0 and 13 < c.p[1] < 13.5:
        return _tone(BRASS, 3)
    t = 3.25 + LIGHT[c.face]
    if (c.i + c.j) % 5 == 0 or (c.i - c.j) % 5 == 0:
        t -= 1.25                                            # the knot's crossing folds
    return _tone(CLOTH, t)


def _sash_tail(c):
    if c.face in ("up", "down"):
        return _tone(CLOTH, 1)
    if c.j >= c.h - 2:
        return _tone(CLOTH, 1 if c.i % 2 else 3.5)           # fringe
    return _tone(CLOTH, 3 + LIGHT[c.face] - (0.75 if c.i == c.w - 1 else 0))


def _robe(c, hem=False):
    """Hanging robe panel: vertical folds, an indigo woven stripe above a dusty, frayed hem."""
    if c.face == "up":
        return _tone(SAND, 3.5)
    if c.face == "down":
        return _tone(SAND, 1)
    t = 3.25 + LIGHT[c.face] + _fold(c.k, 7, 2)
    if not hem and c.j < 1:
        t -= 1                                               # shadow under the sash
    if hem:
        rows = c.h - 1 - c.j                                 # 0 = bottom row
        if rows == 0:
            return _tone(SAND, 1 if c.i % 2 else 2)          # frayed hem
        if rows in (3, 4):
            return _tone(CLOTH, 2.5 if rows == 4 else 1.75)  # woven indigo stripe
        if rows in (1, 2):
            t -= 0.5                                         # sand dust
    return _tone(SAND, _weave(c, t) if _fold(c.k, 7, 2) == 0 else t)


# ---- limbs
def _sleeve(c):
    """Robe sleeve: folds running down, bunched creases above the elbow, a frayed cuff. On the left
    arm moss sits on the shoulder and the bark has crept over the cuff."""
    left = c.bone == "arm_left"
    if c.face == "up":
        if left and c.p[0] > 6.5 and (int(c.p[2] * 2) % 3 != 0 or c.p[0] > 7.5):
            return _tone(MOSS, 2.5)
        return _tone(SAND, 4)
    if c.face == "down":
        if left:
            return _tone(BARK, 1)
        return _tone(SAND, 1)
    y = c.p[1]
    if left and y < 18.5:
        reach = 17.5 + (c.k % 7) * 0.25 + (0.5 if c.k % 3 == 0 else 0)
        if y < reach:
            return _bark(c, "y")                             # bark crawling over the cuff
    if left and y > 23 and c.face in ("west", "north", "south") and (c.k % 5) in (0, 1, 3):
        return _tone(MOSS, 2 if y > 23.5 else 1)
    t = 2.6 + LIGHT[c.face] + _fold(c.k, 9, 1) * 0.9
    if 18.5 < y < 20.5 and (c.j + c.k // 3) % 3 == 0:
        t -= 1                                               # bunched creases above the elbow
    if y < 17.5:
        t = 1.75 if (c.k // 2) % 2 else 2.75                 # frayed cuff
    return _tone(SAND, _weave(c, t) if _fold(c.k, 9, 1) == 0 else t)


def _forearm_skin(c):
    if c.face == "down":
        return _tone(SKIN, 1)
    t = 3.0
    if c.p[1] > 17:
        t -= 1.25                                            # shadow inside the sleeve
    return _skin(c, t)


def _wrist_wrap(c):
    """Linen bound round the wrist on a slant."""
    if c.face in ("up", "down"):
        return _tone(LINEN, 1)
    t = 3 + LIGHT[c.face]
    if (c.k + c.j * 2) % 5 == 0:
        t -= 1.5
    return _tone(LINEN, t)


def _hand(c, mat):
    """The fist: palm block, lit back of the hand; finger lines on the curled fingers (front)."""
    ramp = SKIN if mat == "skin" else BARK
    if c.face == "down":
        if (c.i % 2) == 1:
            return _tone(ramp, 1.5)                          # finger tips curled under
        return _tone(ramp, 2.5)
    if mat == "bark":
        if c.face == "west" and abs(c.p[1] - 12.75) < 0.75 and abs(c.p[2]) < 0.75:
            return _tone(BARK, 5)                            # a burl on the back of the hand
        if c.face == "up":
            return _tone(MOSS, 2 if (c.i + c.j) % 3 else 3)
        return _bark(c, "y", base=3.0)
    if c.face == "up":
        return _tone(SKIN, 4)
    if c.face == "north" and c.p[1] < 12.5 and c.i in (2, 4):
        return _tone(SKIN, 1.5)
    return _skin(c, 3.25)


def _knuckles(c, mat):
    """A row of four knuckles: lit bumps with dark gaps between the fingers."""
    ramp = SKIN if mat == "skin" else BARK
    if c.face == "up":
        return _tone(ramp, 4.5 if mat == "skin" else 4)
    if c.face == "down":
        return _tone(ramp, 1)
    if c.face == "north":
        gap = c.i in (1, 3, 5)
        if mat == "bark":
            return _tone(BARK, 1.5 if gap else 4.5 if c.j == 0 else 3.5)
        return _tone(SKIN, 1.75 if gap else 4.5 if c.j == 0 else 3.5)
    return _tone(ramp, 3 + LIGHT[c.face])


def _thumb(c, mat):
    ramp = SKIN if mat == "skin" else BARK
    if c.face == "up":
        return _tone(ramp, 4.5)
    if c.face == "down":
        return _tone(ramp, 1.5)
    return _tone(ramp, 3 + LIGHT[c.face] + (0.75 if c.j == 0 else 0))


def _trousers(c):
    if c.face == "up":
        return _tone(TROUSER, 2)
    if c.face == "down":
        return _tone(TROUSER, 0)
    t = 2.75 + LIGHT[c.face] + _fold(c.k, 8, 4) * 0.8
    if c.p[1] > 11:
        t -= 1                                               # under the robe
    if c.p[1] < 7:
        t -= 0.5 if c.k % 3 else 1                           # bunched over the leg wraps
    return _tone(TROUSER, _weave(c, t) if _fold(c.k, 8, 4) == 0 else t)


def _linen_wraps(c):
    """Linen leg wraps bound in a spiral round the shin: 3 texel bands, lit edge, crease."""
    if c.face == "up":
        return _tone(LINEN, 2)
    if c.face == "down":
        return _tone(LINEN, 0)
    t = 3 + LIGHT[c.face]
    m = (c.j + c.k // 4) % 4
    if m == 0:
        t += 0.6
    elif m == 3:
        t -= 1.5
    if c.p[1] > 6:
        t -= 1                                               # under the trousers
    return _tone(LINEN, t)


def _shin_rooted(c):
    """The rooted shin: the linen wraps overgrown with bark from the foot up."""
    if c.face in ("up", "down"):
        return _tone(BARK, 2)
    line = 4.5 + (1.0 if c.k % 5 in (0, 1) else 0) + (0.5 if c.k % 7 == 3 else 0)
    if c.p[1] < line:
        return _bark(c, "y")
    if c.p[1] < line + 0.5:
        return _tone(BARK, 4.5)                              # the bark's ragged, lit edge
    return _linen_wraps(c)


def _sandal(c):
    """A leather sandal; the toes show on top in front of the shin."""
    if c.face == "up":
        if c.p[2] < -1.75:
            x = c.p[0] + 3.9
            if c.p[2] < -2.25:
                return _tone(SKIN, 1.5 if int(x * 2) % 2 else 3.5)       # toes
            return _tone(LEATHER, 3)                         # strap over the toes
        return _tone(LEATHER, 2)
    if c.face == "down":
        return _tone(LEATHER, 0)
    t = 2.5 + LIGHT[c.face]
    if c.j == 0:
        t += 1
    if c.j == c.h - 1:
        t = 1                                                # sole
    return _tone(LEATHER, t)


def _root_foot(c):
    if c.face == "up":
        if (int(c.p[0] * 2) + int(c.p[2] * 2)) % 3 == 0:
            return _tone(MOSS, 2)
        return _tone(BARK, 4)
    if c.face == "down":
        return _tone(BARK, 0)
    if c.j == 0 and c.k % 3 != 2:
        return _tone(MOSS, 2)
    return _bark(c, "x", base=2.75)


# ---- props
def _stem(c):
    if c.face in ("up", "down"):
        return _tone(WOOD, 0)
    return _tone(WOOD, 2 if c.k % 4 == 0 else 1.25 if c.j % 3 else 0.5)


LEAF_TILE = ["32142", "21302", "43120", "12432", "30213"]


def _leaves(c):
    """Mojang-style leaves at 1 px clusters (2x2 texels): light and dark clusters, a few gaps."""
    i, j = c.i // 2, c.j // 2
    t = int(LEAF_TILE[(j + (int(c.p[2] + 3) if c.face in ("up", "down") else 0)) % 5][(i + 2 * SIDES.index(c.face) if c.face in SIDES else i) % 5])
    if c.face == "up":
        t = min(t + 1, 4)
    elif c.face == "down":
        t = max(t - 2, 0)
    elif j == 3:
        t = max(t - 1, 0)                                    # underside shadow on the lowest row
    if c.face in ("east", "south") and t > 1:
        t -= 1
    return _tone(LEAF, t)


def _axe(c, tag):
    f = c.face
    if tag == "haft":                                        # worn wood, a grain line every few px
        if f in ("up", "down"):
            return _tone(WOOD, 0)
        if c.j % 7 == 6:
            return _tone(WOOD, 0.5)
        return _tone(WOOD, 2.5 if f in ("north", "west") and c.i == 0 else 2 if f in ("north", "west") else 1.25)
    if tag == "lashing":                                     # wound root bands
        if f in ("up", "down"):
            return _tone(BARK, 1)
        m = (c.j + c.k) % 3
        return _tone(BARK, 4 if m == 0 else 3 if m == 1 else 1.5)
    if tag == "cheek":                                       # knapped stone: lit top-left facets
        if f == "up":
            return _tone(STONE, 4)
        if f == "down":
            return _tone(STONE, 0.5)
        if f in ("west", "east"):
            k = c.i + c.j
            tone = 5 if k <= 2 else 4 if k <= 5 else 3 if k <= 8 else 2
            if (c.i - c.j) % 5 == 0 and k > 3:
                tone -= 1                                    # a knapping scar
            return _tone(STONE, tone - (1 if f == "east" else 0))
        return _tone(STONE, 2.5 if c.j == 0 else 1.5)
    if f == "up":                                            # bit: pale where it is sharpened
        return _tone(STONE, 3)
    if f == "down":
        return _tone(STONE, 1.5)
    if f == "north":
        return _tone(STONE, 4)
    if f in ("west", "east"):
        if (c.i <= 1) if f == "west" else (c.i >= c.w - 2):
            return _tone(STONE, 5 if c.i in (0, c.w - 1) else 4.5)        # sharpened edge
        return _tone(STONE, 2.5 if c.j in (0, c.h - 1) else 3.5)
    return _tone(STONE, 1.5)


# ------------------------------------------------------------------------------------- dispatch
def _paint(bone, tag, c):
    if bone == "axe":
        return _axe(c, tag)
    simple = {
        "skull": _skull, "turban": _turban, "turban_top": _turban_top, "brow": _brow, "veil": _veil,
        "chin": _chin, "nose": _nose, "drape": _drape, "turban_knot": _knot, "tail": _tail,
        "tail_end": lambda c: _tail(c, True), "stem": _stem, "leaves": _leaves, "tunic": _tunic,
        "sash": _sash, "sash_knot": _sash_knot, "sash_tail": _sash_tail, "robe": _robe,
        "robe_hem": lambda c: _robe(c, True), "robe_side": lambda c: _robe(c, True), "sleeve": _sleeve,
        "forearm_skin": _forearm_skin, "forearm_bark": lambda c: _bark(c, "y"), "wrist_wrap": _wrist_wrap,
        "trousers": _trousers, "shin_wrapped": _linen_wraps, "shin_rooted": _shin_rooted, "sandal": _sandal,
        "root_foot": _root_foot, "prong": lambda c: _bark(c, "x", base=3.0), "strand": _root_strand,
        "moss": _moss, "antler": lambda c: _bark(c, "y", moss_top=0.0),
        "antler_tip": lambda c: _bark(c, "y", base=3.5),
    }
    if tag in simple:
        return simple[tag](c)
    for part, fn in (("hand_", _hand), ("knuckles_", _knuckles), ("thumb_", _thumb)):
        if tag.startswith(part):
            return fn(c, tag[len(part):])
    return _bark(c)


def _antler_moss(c, out):
    """Moss on the lowest px of the antler beams where they grow out of the turban."""
    if c.face in SIDES and c.p[1] < 33.75 and c.k % 3 != 2:
        return _tone(MOSS, 2 if c.p[1] > 33.25 else 1)
    return out


def _material(p, cube, name):
    key = (name, tuple(round(v, 3) for v in cube["origin"]), tuple(cube["size"]))
    tag = TAGS.get(key)
    if tag is None:
        bones()
        tag = TAGS.get(key, "root")
    for tx, ty, c in _texels(cube, name):
        out = _paint(name, tag, c)
        if tag == "antler" and name in ("antler_left", "antler_right"):
            out = _antler_moss(c, out)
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
FEET = ("leg_", "shin_", "heel_root")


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


def _robe_follow(p, flutter=0.0):
    """The robe panels swing clear of the legs: the front panel goes with the leg that is forward,
    the back panel with the leg that is back (given in world pitch, the body pitch subtracted); the
    hems bend a little further at the knee line and trail (``flutter``); the side panels half-follow
    their thigh."""
    body_x = p.get("body", REST["body"])[0]
    legs = [p.get("leg_left", REST["leg_left"])[0], p.get("leg_right", REST["leg_right"])[0]]
    knees = [legs[0] + p.get("shin_left", REST["shin_left"])[0], legs[1] + p.get("shin_right", REST["shin_right"])[0]]
    p["robe_front"] = [min(0.0, *legs) * 0.95 - 2 - body_x, 0, 0]
    p["robe_back"] = [max(0.0, *legs) * 0.95 + 3 - body_x, 0, 0]
    p["robe_front_hem"] = [min(0.0, *legs) * 0.3 + min(0.0, *[k - l for k, l in zip(knees, legs)]) * 0.2 + flutter, 0, 0]
    p["robe_back_hem"] = [max(0.0, *legs) * 0.3 + max(0.0, *knees) * 0.15 + flutter, 0, 0]
    p["robe_side_left"] = [legs[0] * 0.5 - body_x * 0.6, 0, -7]
    p["robe_side_right"] = [legs[1] * 0.5 - body_x * 0.6, 0, 7]
    p["sash_tail"] = [min(0.0, legs[0]) * 0.8 - 6 - body_x + flutter * 1.5, 0, 0]


def _drag_root(p):
    """The dragging root behind the heel stays flat on the ground whatever the leg does."""
    leg = p.get("leg_left", REST["leg_left"])
    shin = p.get("shin_left", REST["shin_left"])
    p["heel_root"] = [-(leg[0] + shin[0]), 0, 0]


# ---- idle: root-bound and stiff, leaning on the rooted leg. Slow breaths; once per loop a creaking
# stretch (he arches back, the bark arm lifts and the elbow straightens, the neck rolls), later a
# sudden head twitch; the sapling's leaves rustle all the time and shiver after the twitch.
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
            "body": _r("body", (0.8 * br - 7 * st, 0, -3 * st)),
            "head": _r("head", (-0.8 * br - 9 * st, look - 4 * st + 16 * tw, 9 * st * _w(ph * 2, 0.05) - 9 * tw)),
            "arm_left": _r("arm_left", (-2 * _w(ph * 3, 0.1) - 14 * st, 0, 1.5 + 1.5 * _w(ph * 3, 0.3) - 6 * st)),
            "forearm_left": _r("forearm_left", (8 * st, 0, 0)),
            "hand_left": _r("hand_left", (1.5 * _w(ph * 3, 0.4) - 8 * st, 0, 4 * st)),
            "arm_right": _r("arm_right", (-1.2 * br, 0, -1.5 - 1.5 * _w(ph * 3, 0.3) - 7 * st)),
            "forearm_right": _r("forearm_right", (-1.5 * _w(ph * 3, 0.2) - 4 * st, 0, 0)),
            "axe": _r("axe", (2.5 * _w(ph * 3, 0.35) + 5 * st, 0, 0)),
            "wrap_tail": _r("wrap_tail", (2 * _w(ph * 2, 0.2) + 6 * st, 0, 3 * _w(ph * 2) - 6 * tw)),
            "wrap_tail_end": _r("wrap_tail_end", (3 * _w(ph * 2, 0.05) + 4 * st, 0, 2 * _w(ph * 2, 0.8) - 4 * tw)),
            "veil_drape": _r("veil_drape", (1.5 * _w(ph * 3, 0.3) + 6 * st, 0, 3 * tw)),
            "sapling": _r("sapling", (1.5 * _w(ph * 4), 0, 2 * _w(ph * 3, 0.2) + 10 * shiver)),
            "sapling_leaves": _r("sapling_leaves", (2.5 * _w(ph * 7, 0.1), 3 * _w(ph * 5), 2.5 * _w(ph * 6, 0.3) + 8 * shiver)),
        }
        _antler_sway(p, ph, 0.8 + 2.5 * abs(shiver), 3)
        _robe_follow(p, 1.2 * _w(ph * 3, 0.15))
        _drag_root(p)
        return p

    frames = _sample(IDLE, 100, pose)
    bones_ = _tracks(frames)
    bones_["root"] = {"position": _grounded({t: _full(p) for t, p in frames.items()})}
    return clip(IDLE, bones_, loop=True)


# ---- walk: a heavy, dragging zombie walk. The right leg steps (the knee bends on the swing), the
# rooted left leg stays stiff and is hauled after it (short, late swing, the heel root dragging along
# the ground); the body hitches over to the right to haul it and drops back onto the left. The bark
# arm is held out stiff, the axe arm hangs lower and swings the axe.
WALK = 1.4


def _walk():
    def pose(ph):
        sw = _w(ph)                                          # +: right leg forward, left leg back
        lw = _w(ph + 0.06 * _w(ph, 0.25))                    # the rooted leg drags: late and fast
        haul = _hump(ph, 0.5, 1.0)                           # the left leg comes forward in this half
        swing_r = max(0.0, math.cos(2 * math.pi * ph))       # the right foot swings forward
        p = {
            "body": _r("body", (2 + 2 * _w(ph * 2, 0.1), -4 * sw, 5 * sw - 3 * haul)),
            "head": _r("head", (-1 * _w(ph * 2, 0.1), 5 * sw, -3 * sw + 2 * haul)),
            "arm_left": [-56 - 2 * _w(ph * 2, 0.15) - 2 * sw, 0, 2 + 2 * sw],
            "forearm_left": [-14 - 2 * _w(ph * 2, 0.4), 0, 0],
            "hand_left": [10 + 4 * _w(ph * 2, 0.55), 0, 0],
            "arm_right": [-28 + 8 * sw, 0, -3 - 2 * _w(ph * 2, 0.3)],
            "forearm_right": [-16 - 5 * _w(ph, 0.1), 0, 0],
            "axe": [26 + 9 * _w(ph, 0.2), 0, 0],             # the axe head lags behind the arm swing
            "leg_right": [-26 * sw, 0, 2],
            "shin_right": [4 + 34 * swing_r ** 1.5, 0, 0],
            "leg_left": [8 + 16 * lw, 0, -4 - 2 * haul],
            "shin_left": [10 * _hump(ph, 0.55, 0.95), 0, 0],
            "wrap_tail": _r("wrap_tail", (5 + 4 * _w(ph * 2, 0.3), 0, 6 * _w(ph, 0.2))),
            "wrap_tail_end": _r("wrap_tail_end", (4 + 5 * _w(ph * 2, 0.1), 0, 4 * _w(ph, 0.05))),
            "veil_drape": _r("veil_drape", (-3 + 3 * _w(ph * 2, 0.25), 0, -3 * sw)),
            "sapling": _r("sapling", (3 * _w(ph * 2, 0.25), 0, -4 * sw)),
            "sapling_leaves": _r("sapling_leaves", (4 * _w(ph * 2, 0.4), 0, -5 * _w(ph, 0.15))),
        }
        _antler_sway(p, ph, 1.4, 2)
        _robe_follow(p, 3 * _w(ph * 2, 0.2))
        _drag_root(p)
        return p

    frames = _sample(WALK, 28, pose)
    bones_ = _tracks(frames)
    bones_["root"] = {"position": _grounded({t: _full(p) for t, p in frames.items()})}
    return clip(WALK, bones_, loop=True)


# ---- attack: the two-handed overhead chop of a wood-cutter. Both arms go up, the fists meet on the
# haft (keys solved with forward kinematics in ``solve_chop``: the left fist sits on the haft right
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
#: elbow bend (forearm pitch) per chop key: the arms are bent on the lift and nearly straight on the hit
CHOP_ELBOW = {0.10: -30, 0.22: -24, 0.40: -8, 0.50: -6, 0.70: -18}

CHOP_LENGTH = 0.9
GRIP = 3.5
FIST = 12.5           # fist centre height in rest space (the haft axis runs through it)


def _fist(side):
    return (6.0 * (1 if side == "left" else -1), FIST, 0.0)


def _solve_arm(side, pose, target, prev):
    """Upper arm rotation (pitch, yaw, roll) that puts its fist nearest ``target`` (the elbow bend is
    given): a coarse grid, then a fine one round the best; ties go to the solution nearest the
    previous key."""
    def err(rot):
        p = dict(pose)
        p[f"arm_{side}"] = list(rot)
        return math.dist(point(f"hand_{side}", _fist(side), p), target) + 0.008 * (abs(rot[1]) + abs(rot[2])) + 0.002 * math.dist(rot, prev)
    # coarse pitch sweep (yaw/roll 0 and the previous key's), then a pattern search
    starts = [(x, 0, 0) for x in range(-180, 31, 10)] + [tuple(prev)]
    best = min(starts, key=err)
    for step in (12, 6, 3, 1):
        moved = True
        while moved:
            moved = False
            for k in range(3):
                for sgn in (-1, 1):
                    cand = list(best)
                    cand[k] += sgn * step
                    if err(cand) < err(best) - 1e-9:
                        best, moved = tuple(cand), True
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
    hand, _ = _world("hand_right", pose, {}, {})
    hand_t = tuple(tuple(hand[j][i] for j in range(3)) for i in range(3))
    return _euler(_mm(hand_t, world))


def solve_chop():
    """Solve the chop keys (run by hand after changing CHOP_TARGETS; prints CHOP_KEYS)."""
    keys, prev_r, prev_l, prev_axe = {}, REST["arm_right"], REST["arm_left"], REST["axe"]
    for t, (body, target_r, u, b) in CHOP_TARGETS.items():
        elbow = CHOP_ELBOW[t]
        bend = {"forearm_right": [elbow, 0, 0], "forearm_left": [elbow, 0, 0], "hand_left": [0, 0, 0], "hand_right": [0, 0, 0]}
        pose = _full({"body": [body, 0, 0], "head": [-body * 0.7, 0, 0], **bend})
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
        keys[t].update(bend)
        print(f"{t}: {keys[t]},  # err right {er:.2f} left {el:.2f}")
    return keys


CHOP_KEYS: dict = {   # solved by solve_chop() from CHOP_TARGETS and CHOP_ELBOW
    0.1: {'body': [-4, 0, 0], 'head': [2.8, 0, 0], 'arm_right': [-53, -30, -3], 'arm_left': [-29, 51, 18], 'axe': [39.3, -179.5, 30.1], 'forearm_right': [-30, 0, 0], 'forearm_left': [-30, 0, 0], 'hand_left': [0, 0, 0], 'hand_right': [0, 0, 0]},
    0.22: {'body': [-10, 0, 0], 'head': [7.0, 0, 0], 'arm_right': [-104, -30, 10], 'arm_left': [-78, 41, 0], 'axe': [71.7, -189.6, 30.1], 'forearm_right': [-24, 0, 0], 'forearm_left': [-24, 0, 0], 'hand_left': [0, 0, 0], 'hand_right': [0, 0, 0]},
    0.4: {'body': [18, 0, 0], 'head': [-12.6, 0, 0], 'arm_right': [-46, -22, -12], 'arm_left': [-63, 64, 0], 'axe': [-5.4, -177.3, 24.8], 'forearm_right': [-8, 0, 0], 'forearm_left': [-8, 0, 0], 'hand_left': [0, 0, 0], 'hand_right': [0, 0, 0]},
    0.5: {'body': [22, 0, 0], 'head': [-15.4, 0, 0], 'arm_right': [-38, -24, -12], 'arm_left': [-64, 63, 0], 'axe': [-22.4, -171.9, 25.5], 'forearm_right': [-6, 0, 0], 'forearm_left': [-6, 0, 0], 'hand_left': [0, 0, 0], 'hand_right': [0, 0, 0]},
    0.7: {'body': [10, 0, 0], 'head': [-7.0, 0, 0], 'arm_right': [-19, -16, -12], 'arm_left': [-53, 72, 0], 'axe': [-25.1, -174.8, 19.2], 'forearm_right': [-18, 0, 0], 'forearm_left': [-18, 0, 0], 'hand_left': [0, 0, 0], 'hand_right': [0, 0, 0]},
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


CHOP_LEGS = {   # braced stance: left foot forward (knee bent), right foot back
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
                keys[t]["leg_left"], keys[t]["leg_right"] = [l, 0, -4], [r - 2, 0, 2]
                keys[t]["shin_left"] = [-l * 0.9, 0, 0]             # the front knee bends, the foot stays planted
                keys[t]["shin_right"] = [4 + r * 0.3, 0, 0]
                break
    # secondary motion: everything loose trails the swing and snaps on the impact
    trail = {0: 0, 0.10: -4, 0.22: -10, 0.30: -12, 0.40: 16, 0.50: 8, 0.70: -3, CHOP_LENGTH: 0}
    for t, p in keys.items():
        v = trail[min(trail, key=lambda k: abs(k - t))]
        full = {**{n: REST[n] for n in ("body", "leg_left", "leg_right", "shin_left", "shin_right")}, **p}
        p["wrap_tail"] = _r("wrap_tail", (-v * 1.2, 0, 0))
        p["wrap_tail_end"] = _r("wrap_tail_end", (-v * 0.8, 0, 0))
        p["veil_drape"] = _r("veil_drape", (v * 0.8, 0, 0))
        p["sapling"] = _r("sapling", (v * 0.5, 0, 0))
        p["sapling_leaves"] = _r("sapling_leaves", (v * 0.6, 0, v * 0.3))
        for side in ("left", "right"):
            p[f"antler_{side}_tip"] = _r(f"antler_{side}_tip", (v, 0, 0))
        _robe_follow(full, v * 0.4)
        for n in ("robe_front", "robe_back", "robe_front_hem", "robe_back_hem", "robe_side_left", "robe_side_right", "sash_tail"):
            p[n] = full[n]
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
            "forearm_left": _r("forearm_left", (-6 * hit, 0, 0)),
            "arm_right": _r("arm_right", (-10 * hit, 0, -7 * hit - 3 * shake)),
            "forearm_right": _r("forearm_right", (-12 * hit, 0, 0)),
            "axe": _r("axe", (12 * hit, 0, 0)),
            "wrap_tail": _r("wrap_tail", (10 * hit, 0, 8 * shake)),
            "wrap_tail_end": _r("wrap_tail_end", (8 * hit, 0, 6 * shake)),
            "veil_drape": _r("veil_drape", (-8 * hit, 0, 5 * shake)),
            "sapling": _r("sapling", (6 * hit, 0, 10 * shake)),
            "sapling_leaves": _r("sapling_leaves", (8 * shake, 0, -10 * shake)),
        }
        for side, s in (("left", 1), ("right", -1)):
            p[f"antler_{side}_tip"] = _r(f"antler_{side}_tip", (-8 * hit, 0, s * 6 * shake))
            p[f"antler_{side}_tine"] = _r(f"antler_{side}_tine", (0, 0, -s * 5 * shake))
        _robe_follow(p, 6 * shake)
        _drag_root(p)
        return p

    frames = {i * 0.3 / 15: pose(i / 15) for i in range(15)}
    frames[0.3] = {n: REST[n] for n in frames[0.0]}
    _robe_follow(frames[0.3])
    _drag_root(frames[0.3])
    bones_ = _tracks(frames)
    bones_["root"] = {"position": _grounded({t: _full(p) for t, p in frames.items()})}
    return clip(0.3, bones_)


# ---- death: felled like a tree. A creak as he rocks back, the arms drop to his sides, then he goes
# over stiff as a trunk, forward on his face, slowly at first and then fast; he hits the ground,
# bounces once and lies still. The toes are the hinge (they stay where they stand).
DEATH = 1.4
FALL = {0.0: 0, 0.12: -3, 0.22: -4, 0.32: 4, 0.42: 15, 0.52: 33, 0.6: 55, 0.67: 78, 0.72: 92,
        0.78: 84, 0.86: 90, DEATH: 90}
HINGE = (0.0, 0.0, -2.75)


def _death():
    def pose(t):
        drop = min(max((t - 0.05) / 0.2, 0.0), 1.0)
        impact = math.exp(-max(t - 0.72, 0) * 10) * (t >= 0.72)
        fall = min(max((t - 0.4) / 0.3, 0), 1)
        return {
            "body": [REST["body"][0] * (1 - drop), 0, REST["body"][2] * (1 - drop)],
            "head": [REST["head"][0] - 6 * drop - 10 * impact, REST["head"][1] * (1 - drop), REST["head"][2] * (1 - drop)],
            "arm_left": [-50 + 46 * drop - 25 * impact, 0, 2 * drop],
            "forearm_left": [-14 * (1 - drop) - 10 * impact, 0, 0],
            "hand_left": [10 * (1 - drop), 0, 0],
            "arm_right": [-4 - 8 * impact, 0, -2 * drop],
            "forearm_right": [-8 * (1 - drop) - 6 * impact, 0, 0],
            "axe": [14 + 30 * drop + 40 * impact, 0, 10 * drop],
            "leg_left": [0, 0, -4 * (1 - drop)],
            "leg_right": [-2 * (1 - drop), 0, 2 * (1 - drop)],
            "shin_right": [4 * (1 - drop), 0, 0],
            "sapling": _r("sapling", (-14 * impact, 0, 0)),
            "sapling_leaves": _r("sapling_leaves", (-10 * impact, 0, 6 * impact)),
            "wrap_tail": _r("wrap_tail", (-30 * fall + 20 * impact, 0, 0)),
            "wrap_tail_end": _r("wrap_tail_end", (-20 * fall + 15 * impact, 0, 0)),
            "veil_drape": _r("veil_drape", (-50 * fall + 20 * impact, 0, 0)),
            **{f"antler_{s}_tip": _r(f"antler_{s}_tip", (-10 * impact, 0, 0)) for s in ("left", "right")},
        }

    frames = {}
    for t in FALL:
        p = pose(t)
        _robe_follow(p, -6 * min(max((t - 0.4) / 0.3, 0), 1))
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
    "density": D, "post_geo": post_geo, "bones": bones, "clips": clips, "scale": 1.0, "bounds": (2, 3),
    "clips_absolute": True,
    "materials": [("*", _material)],
}
