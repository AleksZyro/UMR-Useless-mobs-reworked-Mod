"""Rooted Husk: a desert husk, dried to skin and bone, that living roots have grown through.

Hitbox 1.10 x 2.15. Build (faces -Z, model left = +X): an articulated, gaunt humanoid in a hunched
stance. waist (pelvis, rope sash with a hanging knot, torn robe panels front left/right and back that
swing with the legs) > body (narrow sunken belly, a ribcage with two rib arches and a sunken sternum
groove, a wider shoulder girdle, protruding collarbones, robe lapels and a back cloth, the root mass
bursting from the upper back with three curling tendrils, a root running diagonally across the chest)
> head (cranium with a brow ridge over sunken eye sockets, cheekbones, a shrunken nose, an upper jaw
with a row of teeth and a lower jaw bone that hangs open; the head cloth is real overhanging geometry:
a wrap that juts over the brow, a rounded crown, side flaps and a knot with a torn trailing tail; root
antlers grow through the cloth). Arms: torn sleeve over a thin upper arm, a knobby elbow with a bony
point, a long thin forearm, a bony hand (palm, thumb, three long fingers on their own bone so they can
curl; the right hand is a closed fist round the axe haft). Legs: wrapped thigh, a knobby bare knee, a
thin bare shin wrapped by root strands (inflated layer) with a root ring at the ankle, a bony foot with
three toes and rootlets that spread over the ground.
Weapon: the stone axe of the approved design (haft, butt knob, root lashing, stone cheek, knapped bit,
blunt poll) runs through the right fist. At rest it hangs beside the leg, head low in front of the
shin, bit forward. The chop is two-handed: the left hand closes on the haft behind the right fist,
both lift it over the head (elbows bent, the axe head drops behind the back), then swing it down in
front with the weight, the bit leading. The grip poses are solved with forward kinematics (CHOP).

Texture: vanilla texel density (1 texel per model pixel) on body, robe and legs; density 2 on the head
(face, jaw, cloth) and the hands. Painted deliberately, light from above, no per-texel noise: dried
grey-brown skin over bone (lit bony ridges, dark hollows), sand-tan cloth in stepped wrap bands with
frayed and torn edges (binary alpha), roots with a lit ridge and bark furrows, moss tufts with leaves,
glowing green eye slits deep in the sockets (glowmask).
"""
from __future__ import annotations

import math
from types import SimpleNamespace

from surface import hexc
from umr_mob import Bone, box, clip, cycle, kf, to_geo_hd, wave


# ------------------------------------------------------------------------------------- rest pose
HUNCH = 24                      # the body leans forward over the hips
HEAD_REST = (-22, 0, 0)         # the head is lifted again to look ahead from the hunch
JAW_REST = (14, 0, 0)           # the dry mouth hangs open
ARM_REST = {"arm_left": (-12, 0, -6), "arm_left_lower": (-34, 0, 0), "hand_left": (14, 0, 6),
            "arm_right": (-6, 0, 6), "arm_right_lower": (-50, 0, 0), "hand_right": (60, 0, 0)}
FINGERS_REST = (0, 0, 10)       # the free hand's fingers hang half curled
LEG_REST = {"leg_left": (-12, 0, -2), "leg_left_lower": (22, 0, 0), "foot_left": (-10, 0, 2),
            "leg_right": (-8, 0, 2), "leg_right_lower": (18, 0, 0), "foot_right": (-10, 0, -2)}
AXE_GRIP = (-20, 0, 180)       # the haft lies slanted in the fist, turned so the bit faces forward

# Cube tags: (bone, origin, size) -> painter tag
TAGS: dict = {}


def _bone(name, parent, pivot, rotation=(0, 0, 0), cubes=()):
    out = []
    for tag, cube in cubes:
        TAGS[(name, tuple(round(v, 3) for v in cube[0]), tuple(cube[1]))] = tag
        out.append(cube)
    return Bone(name, parent, pivot, rotation, out)


def _mx(cube, s):
    """Mirror a cube for the side s (+1 left, -1 right)."""
    if s > 0:
        return cube
    (x, y, z), size, *rest = cube
    return ((-(x + size[0]), y, z), size, *rest)


def _limbs(s):
    side = "left" if s > 0 else "right"
    m = lambda c: _mx(c, s)
    rest = lambda n: ARM_REST.get(n, LEG_REST.get(n, (0, 0, 0)))
    bones = [
        _bone(f"arm_{side}", "body", (5 * s, 21.5, 0), rest(f"arm_{side}"), [
            ("upper_arm", m(box(4, 15, -1, 2, 7, 2))),
            ("sleeve", m(box(3.5, 17.5, -1.5, 3, 5, 3)))]),
        _bone(f"arm_{side}_lower", f"arm_{side}", (5 * s, 15.5, 0), rest(f"arm_{side}_lower"), [
            ("elbow", m(box(3.5, 14, -0.5, 3, 2, 2))),
            ("elbow_point", m(box(4.5, 14.5, 1.5, 1, 1, 1))),
            ("forearm", m(box(4, 8, -1, 2, 6, 2)))]),
        _bone(f"leg_{side}", "waist", (2 * s, 11.5, 0), rest(f"leg_{side}"), [
            ("thigh", m(box(0.5, 7, -1.5, 3, 5, 3)))]),
        _bone(f"leg_{side}_lower", f"leg_{side}", (2 * s, 6.5, 0), rest(f"leg_{side}_lower"), [
            ("knee", m(box(0.5, 5, -2, 3, 2, 3))),
            ("shin", m(box(1, 1, -1, 2, 4, 2))),
            ("shin_roots", m(box(1, 1, -1, 2, 4, 2, inflate=0.3)))]),
        _bone(f"foot_{side}", f"leg_{side}_lower", (2 * s, 1, 0), rest(f"foot_{side}"), [
            ("foot", m(box(0.5, 0, -2.5, 3, 1, 4))),
            ("ankle_root", m(box(0.5, 1, -1.5, 3, 1, 3))),
            ("toe", m(box(0.5, 0, -3.5, 1, 1, 1))),
            ("toe_mid", m(box(1.5, 0, -4.5, 1, 1, 2))),
            ("toe", m(box(2.5, 0, -3.5, 1, 1, 1)))]),
        _bone(f"rootlets_{side}", f"foot_{side}", (2 * s, 0.5, 0), cubes=[
            ("rootlet", m(box(3.5, 0, -0.5, 2, 1, 1))),
            ("rootlet", m(box(1.5, 0, 1.5, 1, 1, 2))),
            ("rootlet", m(box(3.5, 0, -2.5, 1, 1, 1)))]),
        _bone(f"cloth_flap_{side}", "head", (4 * s, 29.5, 0.5), cubes=[
            ("flap", m(box(3.5, 24.5, -2, 1, 5, 5)))]),
    ]
    if s > 0:   # the free hand: palm, thumb and three long fingers that can curl round the haft
        bones += [
            _bone("hand_left", "arm_left_lower", (5, 8, 0), rest("hand_left"), [
                ("palm", box(4, 6, -1.5, 2, 2, 3)),
                ("thumb", box(3.5, 5, -2, 1, 2, 1))]),
            _bone("fingers_left", "hand_left", (5, 6, 0), FINGERS_REST, [
                ("finger", box(4.5, 3, -1.75, 1, 3, 1)),
                ("finger_long", box(4.5, 2, -0.5, 1, 4, 1)),
                ("finger", box(4.5, 3, 0.75, 1, 3, 1))])]
    else:       # the axe hand: a closed fist, the haft runs through it front to back
        bones += [
            _bone("hand_right", "arm_right_lower", (-5, 8, 0), rest("hand_right"), [
                ("fist", box(-6, 6, -1.5, 2, 2, 3)),
                ("fist_fingers", box(-6, 5, -1.5, 2, 1, 3)),
                ("thumb", box(-5, 7, -2.5, 1, 1, 1))]),
            # fingers_right: the curled fingers of the fist as their own (static) bone, so the
            # left/right bone pairs stay complete; it carries the knuckle row
            _bone("fingers_right", "hand_right", (-5, 6, 0), cubes=[
                ("knuckles", box(-6.5, 4.5, -2, 3, 1, 1))]),
            # the axe of the approved design, the haft through the fist (grip 10 px from the butt, near the head)
            _bone("axe", "hand_right", (-5, 6.5, 0), AXE_GRIP, [
                ("haft", box(-5.5, 6, -8, 1, 1, 18)),
                ("butt", box(-6, 5.5, 9.5, 2, 2, 1)),
                ("lashing", box(-6, 5, -7, 2, 3, 4)),
                ("cheek", box(-6, 2.5, -6.5, 2, 3, 3)),
                ("bit", box(-5.5, 0, -7.5, 1, 3, 5)),
                ("poll", box(-5.5, 8, -6.5, 1, 2, 2))])]
    return bones


def bones() -> list[Bone]:
    TAGS.clear()
    b = [
        _bone("root", None, (0, 0, 0)),
        _bone("waist", "root", (0, 12, 0), cubes=[
            ("pelvis", box(-3.5, 10, -2, 7, 3, 4)),
            ("sash", box(-4, 13, -2.5, 8, 2, 5))]),
        _bone("sash_knot", "waist", (-2, 13, -2.5), cubes=[
            ("knot", box(-3, 12, -3.5, 2, 2, 1)),
            ("sash_end", box(-3, 9, -3.5, 1, 3, 1)),
            ("sash_end", box(-2, 10, -3.5, 1, 2, 1))]),
        # torn robe panels: two front halves of different length and one back panel
        _bone("robe_front_left", "waist", (2, 13, -2.5), cubes=[("robe_front", box(0, 8, -3, 4, 5, 1))]),
        _bone("robe_front_right", "waist", (-2, 13, -2.5), cubes=[("robe_front", box(-4, 7, -3, 4, 6, 1))]),
        _bone("robe_back", "waist", (0, 13, 2.5), cubes=[("robe_back", box(-4, 6, 2, 8, 7, 1))]),
        _bone("body", "waist", (0, 13, 0), (HUNCH, 0, 0), [
            ("belly", box(-3, 13, -1.5, 6, 4, 3)),
            ("ribcage", box(-3, 17, -2, 6, 4, 4)),
            ("ribs", box(-3.5, 18, -2.5, 3, 3, 1)),
            ("ribs", box(0.5, 18, -2.5, 3, 3, 1)),
            ("chest", box(-4, 21, -2, 8, 2, 4)),
            ("collarbone", box(-3.5, 21.5, -2.5, 3, 1, 1)),
            ("collarbone", box(0.5, 21.5, -2.5, 3, 1, 1)),
            ("lapel", box(3.5, 14, -2.5, 1, 7, 1)),
            ("lapel", box(-4.5, 14, -2.5, 1, 7, 1)),
            ("back_cloth", box(-4.5, 14, 1.5, 9, 8, 1))]),
        # a living root that has grown diagonally across the chest, from the right collarbone
        # down to the left hip; a second strand forks off over the belly
        _bone("chest_root", "body", (-2.5, 21.5, -2.75), (0, 0, -32), cubes=[
            ("root", box(-3, 15, -3.25, 1, 7, 1))]),
        _bone("chest_root_fork", "chest_root", (-2.5, 15.5, -2.75), (0, 0, 24), cubes=[
            ("root", box(-3, 12, -3.5, 1, 4, 1))]),
        # root mass bursting from the upper back: a gnarled core, a knotted boss and three tendrils
        _bone("back_roots", "body", (0, 18, 2.75), cubes=[
            ("root_mass", box(-2.5, 16, 2.5, 5, 5, 2)),
            ("root_boss", box(-1.5, 17, 4.5, 3, 3, 1))]),
        # each tendril is a chain of three segments, every joint bends a little further, so it
        # curls like a growing root instead of standing out as a straight stick
        _bone("back_tendril_up", "back_roots", (-1.5, 20.5, 3.5), (-72, 0, -44), [
            ("root", box(-2, 20.5, 3, 1, 3, 1))]),
        _bone("back_tendril_up_mid", "back_tendril_up", (-1.5, 23.5, 3.5), (-8, 0, 16), [
            ("root", box(-2, 23.5, 3, 1, 2, 1))]),
        _bone("back_tendril_up_tip", "back_tendril_up_mid", (-1.5, 25.5, 3.5), (14, 0, 20), [
            ("root", box(-2, 25.5, 3, 1, 2, 1))]),
        _bone("back_tendril_side", "back_roots", (-2.5, 18.5, 3.5), (0, 0, -30), [
            ("root", box(-4.5, 18, 3, 2, 1, 1))]),
        _bone("back_tendril_side_mid", "back_tendril_side", (-4.5, 18.5, 3.5), (0, -14, 14), [
            ("root", box(-6.5, 18, 3, 2, 1, 1))]),
        _bone("back_tendril_side_tip", "back_tendril_side_mid", (-6.5, 18.5, 3.5), (0, -16, 20), [
            ("root", box(-8.5, 18, 3, 2, 1, 1))]),
        _bone("back_tendril_down", "back_roots", (0.5, 16, 3.5), (12, 0, 10), [
            ("root", box(0, 13, 3, 1, 3, 1))]),
        _bone("back_tendril_down_mid", "back_tendril_down", (0.5, 13, 3.5), (8, 0, -10), [
            ("root", box(0, 11, 3, 1, 2, 1))]),
        _bone("back_tendril_down_tip", "back_tendril_down_mid", (0.5, 11, 3.5), (10, 0, -10), [
            ("root", box(0, 9, 3, 1, 2, 1))]),
        _bone("head", "body", (0, 23, -1), HEAD_REST, [
            ("neck", box(-1, 22, -2.5, 2, 3, 2)),
            ("cranium", box(-3.5, 27, -4, 7, 5, 7)),
            ("maxilla", box(-3, 25, -3.5, 6, 2, 6)),
            ("cheek", box(-3.5, 26, -4.5, 2, 1, 2)),
            ("cheek", box(1.5, 26, -4.5, 2, 1, 2)),
            ("brow", box(-3, 28.5, -4.5, 6, 1, 1)),
            ("nose", box(-0.5, 26, -5, 1, 2, 1)),
            ("teeth", box(-2, 24, -3.25, 4, 1, 1)),
            ("wrap", box(-4, 29.5, -5, 8, 3, 9)),
            ("crown", box(-3.5, 32.5, -4.5, 7, 1, 8)),
            ("cloth_knot", box(1, 29, 4, 3, 2, 1)),
            ("nape", box(-3.5, 24.5, 3, 7, 5, 1))]),
        _bone("jaw", "head", (0, 25.5, 1), JAW_REST, [
            ("jaw", box(-2.5, 23, -3.5, 5, 2, 5))]),
        # torn tail of the head cloth, hanging from the knot: two segments, the lower half swings
        # back under the upper one, so the strip hangs in a curve and trails behind in motion
        _bone("cloth_tail", "head", (3, 29.5, 4.5), (20, 0, 4), [
            ("tail_knot", box(2, 27.5, 4.5, 2, 2, 1)),
            ("tail", box(1.5, 24.5, 5, 3, 3, 0))]),
        _bone("cloth_tail_lower", "cloth_tail", (3, 24.5, 5), (-16, 0, -3), [
            ("tail", box(1.5, 18.5, 5, 3, 6, 0))]),
        # root antlers: a gnarled beam with a forward brow tine, a back tine and a forked tip
        _bone("antler_left", "head", (2.5, 33.5, -1), (-10, 0, 20), [
            ("antler", box(2, 33.5, -1.5, 1, 4, 1)), ("antler_base", box(2, 33.5, -1.5, 2, 1, 1))]),
        _bone("antler_left_brow", "antler_left", (2.5, 34.5, -1.5), (-35, 0, 0), [("antler", box(2, 34, -4.5, 1, 1, 3))]),
        _bone("antler_left_back", "antler_left", (2.5, 36.5, -0.5), (30, 0, 0), [("antler", box(2, 36, -0.5, 1, 1, 2))]),
        _bone("antler_left_tip", "antler_left", (2.5, 37.5, -1), (0, 0, 25), [
            ("antler", box(2, 37.5, -1.5, 1, 2, 1)), ("antler", box(2, 39.5, -2.5, 1, 1, 1)),
            ("antler", box(2, 39.5, -0.5, 1, 1, 1))]),
        _bone("antler_right", "head", (-2.5, 33.5, -1), (-10, 0, -25), [
            ("antler", box(-3, 33.5, -1.5, 1, 5, 1)), ("antler_base", box(-4, 33.5, -1.5, 2, 1, 1))]),
        _bone("antler_right_brow", "antler_right", (-2.5, 35.5, -1.5), (-40, 0, 0), [("antler", box(-3, 35, -4.5, 1, 1, 3))]),
        _bone("antler_right_back", "antler_right", (-2.5, 37.5, -0.5), (25, 0, 0), [("antler", box(-3, 37, -0.5, 1, 1, 2))]),
        _bone("antler_right_tip", "antler_right", (-2.5, 38.5, -1), (0, 0, -30), [
            ("antler", box(-3, 38.5, -1.5, 1, 2, 1)), ("antler", box(-3, 40.5, -2.5, 1, 1, 1))]),
    ]
    return b + _limbs(1) + _limbs(-1)


DENSE_BONES = ("head", "jaw", "cloth_flap_left", "cloth_flap_right", "hand_left", "hand_right",
               "fingers_left", "fingers_right")


def post_geo(geo: dict) -> None:
    """Per-face UVs: 1 texel per model pixel, 2 on the head (face, jaw, cloth) and the hands."""
    bl = bones()
    dens = {f"{b.name}:{f}": 2 for b in bl if b.name in DENSE_BONES
            for f in ("north", "south", "east", "west", "up", "down")}
    hd = to_geo_hd(bl, "geometry.rooted_husk", 1, bounds=(2, 3), sizes=(128, 256), face_density=dens)
    geo.clear()
    geo.update(hd)


# ------------------------------------------------------------------------------------- palette
CLOTH = ["#5a4b30", "#7a6845", "#958055", "#b29a65", "#cdb27a", "#e6cc94"]   # husk sand cloth
CLOTH_DK = "#3e3220"
SKIN = ["#241e15", "#352d21", "#463d2e", "#584e3d", "#6a5f4c", "#7f735e", "#988c74"]  # dried husk skin
WRAP = ["#2a2216", "#3a2f1e", "#4d3f28", "#615036"]                                    # leg wraps
SASH = ["#2a2114", "#3c301d", "#56462a", "#6c5836"]
MOUTH = "#120d08"
GUM = "#3b2118"
TOOTH = ["#6f6448", "#a99d7c", "#cbbf98"]
NAIL = "#2b2318"
BARK = ["#170e08", "#2a1a10", "#3e2717", "#53361f", "#6b4a2c", "#8a6440"]
MOSS = ["#2f4a16", "#4a6e22", "#6b952e", "#94bd40"]
LEAF = ["#5f8f2a", "#a8d257"]
WOOD = ["#4a311d", "#6a4a2b", "#8a6538", "#a67e4a"]
STONE = ["#3c3c40", "#56565a", "#727275", "#929292", "#b8b7b2", "#d9d8d2"]
EYE = {"dim": "#3f7a18", "mid": "#86d23a", "hot": "#e6ffa0"}
CLEAR = (0, 0, 0, 0)


def _c(h):
    return hexc(h)


_N = {"north": (0, 0, -1), "south": (0, 0, 1), "west": (1, 0, 0), "east": (-1, 0, 0), "up": (0, 1, 0), "down": (0, -1, 0)}
_AXES = {"north": (0, 1), "south": (0, 1), "west": (2, 1), "east": (2, 1), "up": (0, 2), "down": (0, 2)}


def _texels(cube):
    """(tx, ty, ctx) for every texel: face, column i / row j in the face rect (row 0 = top),
    texel size of the face, density and the surface point in rest geo coordinates."""
    (x0, y0, z0), (sx, sy, sz) = cube["origin"], cube["size"]
    x1, y1, z1 = x0 + sx, y0 + sy, z0 + sz
    for face, uv in cube["uv"].items():
        (u0, v0), (w, h) = uv["uv"], uv["uv_size"]
        w, h = int(abs(w)), int(abs(h))
        a = _AXES[face]
        den = w / max(1e-9, (sx, sy, sz)[a[0]])
        for j in range(h):
            v = (j + 0.5) / h
            for i in range(w):
                u = (i + 0.5) / w
                p = {"north": (x0 + u * sx, y1 - v * sy, z0), "south": (x1 - u * sx, y1 - v * sy, z1),
                     "west": (x1, y1 - v * sy, z0 + u * sz), "east": (x0, y1 - v * sy, z1 - u * sz),
                     "up": (x1 - u * sx, y1, z0 + v * sz), "down": (x1 - u * sx, y0, z0 + v * sz)}[face]
                yield int(u0) + i, int(v0) + j, SimpleNamespace(
                    face=face, i=i, j=j, w=w, h=h, den=den, p=p, n=_N[face], o=(x0, y0, z0), s=(sx, sy, sz),
                    side=face not in ("up", "down"), top=j == 0, bot=j == h - 1)


# ------------------------------------------------------------------------------------- roots
# Strands painted on the base surfaces (rest geo coordinates, points on the cube faces).
# Each: (points, wide, knot vertex indices).
ROOTS = [
    # from the back root mass over the left shoulder: across the back cloth to the sleeve
    ([(2.5, 19.5, 2.5), (3.5, 20.5, 2.5), (4.4, 21.6, 2.5)], True, (1,)),
    ([(-2.5, 17.5, 2.5), (-3.4, 16.2, 2.5), (-3.9, 14.6, 2.5), (-4.4, 14.1, 2.5)], True, (2,)),
    ([(0.6, 16.2, 2.5), (1.2, 15.0, 2.5), (2.6, 14.3, 2.5)], False, ()),
    # down the left sleeve front onto the upper arm
    ([(5.6, 22.4, -1.5), (5.0, 20.5, -1.5), (5.6, 18.6, -1.5), (5.1, 17.6, -1.5)], True, (2,)),
    ([(5.2, 17.4, -1), (4.6, 16.0, -1), (5.3, 15.1, -1)], False, ()),
    # wound round the left forearm and wrist
    ([(4.0, 13.6, -0.2), (4.0, 12.2, 0.8)], False, ()),
    ([(4.2, 13.8, -1), (5.4, 12.6, -1), (5.9, 11.4, -1)], False, ()),
    ([(6.0, 11.4, -0.9), (6.0, 10.2, 0.9)], False, ()),
    ([(4.1, 9.8, 1), (5.6, 8.6, 1)], False, ()),
    # roots climbing the outer thighs into the robe
    ([(3.5, 7.2, 0.8), (3.5, 8.8, -0.4), (3.5, 10.4, 0.6), (3.5, 11.8, -0.2)], True, (1,)),
    ([(-3.5, 7.2, -0.6), (-3.5, 9.0, 0.6), (-3.5, 10.6, -0.4)], True, (1,)),
    # on the head wrap: from the antler roots down over the cloth
    ([(-4, 31.8, -3.2), (-4, 30.8, -0.6), (-4, 30.0, 2.0), (-3.4, 29.6, 4)], True, (1,)),
    ([(4, 30.0, -3.4), (4, 30.9, -0.8), (4, 31.6, 2.0), (2.6, 31.9, 4)], True, (2,)),
    ([(-0.6, 32.4, 4), (0.4, 31.0, 4), (-0.4, 29.6, 4)], False, ()),
]


def _rasterise():
    cells: dict = {}
    rank = {"knot": 3, "rim": 2, "ridge": 1, "flank": 0}

    def put(cell, tone, s):
        old = cells.get(cell)
        if old is None or rank[tone] > rank[old[0]]:
            cells[cell] = (tone, s)

    for pts, wide, knots in ROOTS:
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
                if wide:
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


def _strand(c):
    hit = ROOT_CELLS.get(tuple(math.floor(v) for v in c.p))
    if hit is None:
        return None
    tone, s = hit
    if tone == "knot":
        return _c(BARK[0])
    if tone == "rim":
        return _c(BARK[5])
    if tone == "flank":
        return _c(BARK[1])
    return _c(BARK[3] if math.floor(s) % 3 == 2 else BARK[4])


MOSS_TUFTS = [((4.6, 22.5, 0.2), 1.2), ((-1.6, 33.5, 1.0), 1.4), ((1.8, 33.5, 1.8), 1.1), ((0.4, 21, 4.5), 1.2),
              ((-3.6, 32.5, -3.0), 0.9)]
LEAVES = [((5.5, 22.5, -1.0), (4.5, 22.5, -1.0)), ((-2.5, 33.5, 2.5), (-2.5, 33.5, 1.5)),
          ((2.5, 33.5, 2.5), (3.0, 33.5, 2.0)), ((-0.5, 21, 4.5), (-1.5, 21, 4.5))]


def _moss(c):
    p, n = c.p, c.n
    for a, b in LEAVES:
        if math.dist(p, a) < 0.5:
            return _c(LEAF[1])
        if math.dist(p, b) < 0.5:
            return _c(LEAF[0])
    if n[1] < 0:
        return None
    for ctr, r in MOSS_TUFTS:
        d = math.dist(p, ctr)
        if d < r:
            if d < 0.5:
                return _c(MOSS[3])
            if n[1] > 0:
                return _c(MOSS[2])
            return _c(MOSS[1] if p[1] > ctr[1] - 0.9 else MOSS[0])
    return None


# ------------------------------------------------------------------------------------- helpers
def _lit(c, ramp, base):
    """Light from above: up one step lighter, down two darker, the top row of a side lit, the
    bottom row in shadow."""
    if c.face == "up":
        return _c(ramp[min(base + 1, len(ramp) - 1)])
    if c.face == "down":
        return _c(ramp[max(base - 2, 0)])
    if c.top:
        return _c(ramp[min(base + 1, len(ramp) - 1)])
    if c.bot:
        return _c(ramp[max(base - 1, 0)])
    return _c(ramp[base])


def _cols(c):
    """Model-pixel column and row on the face (integer cells, row 0 = top edge)."""
    return int(c.i // c.den), int(c.j // c.den)


def _crack(c, seed):
    """Dried skin: a short crack (dark split + lit flake edge) in some 4x4 cells of the face."""
    ci, cj = c.i // 4, c.j // 4
    k = ((ci * 7 + cj * 13 + seed * 5) % 11) / 11
    if k < 0.45:
        return None
    oi, oj = 1 + (ci + seed) % 2, 1 + (cj + seed) % 2
    di, dj = c.i - (ci * 4 + oi), c.j - (cj * 4 + oj)
    shape = ((0, -1), (0, 0), (1, 1)) if k < 0.75 else ((1, -1), (0, 0), (0, 1))
    if (di, dj) in shape:
        return _c(SKIN[1])
    if (di, dj) == (shape[0][0] - 1, shape[0][1]):
        return _c(SKIN[5])
    return None


# ------------------------------------------------------------------------------------- head
def _cranium(c):
    x, y, z = c.p
    if c.face == "north":
        ax = abs(x)
        if y > 28.5:                                # under the brow and the cloth
            return _c(SKIN[2] if ax > 3 else SKIN[1])
        if ax > 3:
            return _c(SKIN[2])                      # temple
        if ax < 0.75:                               # bony nose bridge between the sockets
            return _c(SKIN[4] if y > 27.5 else SKIN[3])
        if y > 28:                                  # socket roof: the deepest shadow
            return _c(SKIN[0])
        if y > 27.5:                                # the glowing slit
            if 1.25 < ax < 2.75:
                return (_c(EYE["hot"] if 1.5 < ax < 2.0 else EYE["mid"]), True)
            return (_c(EYE["dim"]), True) if 1.0 < ax < 3.0 else _c(SKIN[0])
        return _c(SKIN[1] if 1.0 < ax < 2.75 else SKIN[2])   # socket floor
    if c.face in ("west", "east"):
        if y > 29.5:
            return _c(SKIN[1])
        if z > -2:
            return _c(SKIN[1])                      # behind the cloth flap
        if y < 27.5:
            return _c(SKIN[2])
        return _c(SKIN[4] if y > 28.5 and z < -3.5 else SKIN[3])   # lit temple ridge
    return _c(SKIN[1])


def _maxilla(c):
    x, y, z = c.p
    if c.face == "north":
        if y > 26:
            return _c(SKIN[1] if abs(x) < 0.5 else SKIN[2])          # in the shadow of the nose
        if y > 25.5:
            return _c(SKIN[1] if abs(x) > 1.5 else SKIN[2])          # shrunken upper lip
        return _c(GUM)
    if c.face in ("west", "east"):
        if z < -2:
            return _c(SKIN[1] if y < 26 else SKIN[2])               # hollow cheek
        return _c(SKIN[1])
    if c.face == "down":
        return _c(MOUTH)
    return _c(SKIN[2])


def _cheek(c):
    if c.face == "north":
        return _c(SKIN[5] if c.j == 0 else SKIN[3])
    if c.face == "up":
        return _c(SKIN[5])
    if c.face == "down":
        return _c(SKIN[1])
    return _c(SKIN[4] if c.j == 0 else SKIN[2])


def _brow(c):
    if c.face == "north":
        return _c(SKIN[2] if c.j == 0 else SKIN[4])                  # cloth shadow, lit ridge
    if c.face == "down":
        return _c(SKIN[0])
    return _c(SKIN[3])


def _nose(c):
    if c.face == "north":
        if c.j == 3:
            return _c(MOUTH if c.i == 0 else SKIN[1])                # a collapsed nostril
        return _c(SKIN[5] if c.j in (1, 2) else SKIN[3])
    if c.face == "down":
        return _c(MOUTH)
    if c.face == "up":
        return _c(SKIN[4])
    return _c(SKIN[2] if c.j < 3 else SKIN[1])


def _teeth(c):
    if c.face == "north":
        if c.i in (2, 5):
            return _c(MOUTH)                        # missing teeth
        if c.i % 2 == 1 and c.j == 1:
            return _c(TOOTH[0])                     # gaps between the teeth
        return _c(TOOTH[2] if c.j == 0 else TOOTH[1])
    if c.face == "down":
        return _c(TOOTH[1])
    return _c(TOOTH[0])


def _jaw(c):
    x, y, z = c.p
    if c.face == "north":
        if c.j == 0:                                # lower teeth on the front edge
            return _c(TOOTH[2] if c.i % 2 == 0 and c.i not in (4,) else MOUTH)
        if c.j == 1:
            return _c(GUM)
        if c.j == 2:
            return _c(SKIN[4] if 3 <= c.i <= 6 else SKIN[3])         # chin, lit in the middle
        return _c(SKIN[2])
    if c.face == "up":
        if c.j == 0:
            return _c(TOOTH[1] if c.i % 2 == 0 else TOOTH[0])
        return _c(MOUTH if c.j > 2 else "#2b1a12")
    if c.face in ("west", "east"):
        if c.j == 0:
            return _c(SKIN[1])
        if c.bot:
            return _c(SKIN[1])
        return _c(SKIN[3] if z < -2 else SKIN[2])                    # jaw line
    return _c(SKIN[1])


def _neck(c):
    if c.side:
        if c.face == "north":
            return _c(SKIN[3] if c.i in (1,) else SKIN[2] if c.i == 2 else SKIN[1])   # tendons
        return _c(SKIN[2] if c.i % 2 else SKIN[1])
    return _c(SKIN[1])


def _band(c, k):
    """Wrap bands of the head cloth: each turn 3 texels tall (lit crest, body, dark fold line),
    stepping down one texel every 4 columns so the turns run diagonally round the head."""
    b = (c.j + k // 4) % 3
    return _c(CLOTH[4] if b == 0 else CLOTH[3] if b == 1 else CLOTH[1])


def _wrap(c):
    x, y, z = c.p
    r = _strand(c) if c.side or c.face == "up" else None
    m = _moss(c)
    if m:
        return m
    if r and not (c.face == "north" and c.bot):
        return r
    if c.face == "down":
        return _c(CLOTH[0])                         # underside of the overhang, in shadow
    if c.face == "north":
        if c.bot:                                   # frayed hem over the brow: loose threads
            return _c(CLOTH[1] if c.i % 3 else CLOTH[0]) if c.i % 5 != 2 else CLEAR
        return _band(c, c.i)
    if c.face in ("west", "east"):
        if c.bot:
            return _c(CLOTH[1])
        return _band(c, c.i if c.face == "west" else c.w - 1 - c.i)
    if c.face == "south":
        if c.bot:
            return _c(CLOTH[1])
        return _band(c, c.w - 1 - c.i)
    return _c(CLOTH[4])


def _crown(c):
    m = _moss(c)
    if m:
        return m
    r = _strand(c)
    if r:
        return r
    if c.face == "up":                              # wraps spiralling round the crown
        b = (c.j // 2 + c.i // 3) % 4
        if (c.i, c.j) in ((6, 8), (7, 7), (7, 8), (8, 7)):
            return _c(CLOTH[1])
        return _c(CLOTH[5] if b == 3 else CLOTH[3] if b == 0 else CLOTH[4])
    if c.face == "down":
        return _c(CLOTH[1])
    return _c(CLOTH[4] if c.top else CLOTH[3])


FLAP_CUT = [0, 1, 0, 2, 3, 1, 0, 2, 4, 1]           # torn rows at the bottom of each flap column


def _flap(c):
    x, y, z = c.p
    col = int((z + 2) * 2)                          # 0..9 from the face to the back
    cut = FLAP_CUT[min(max(col, 0), 9)]
    if y < 24.5 + cut / 2:
        return CLEAR
    outer = c.face == ("west" if x > 0 else "east")
    if c.face in ("west", "east"):
        if not outer:
            return _c(CLOTH[0])
        if y < 24.5 + cut / 2 + 0.6:
            return _c(CLOTH[1])                     # frayed edge
        if y > 29:
            return _c(CLOTH[1])                     # shadow under the wrap
        return _c(CLOTH[2] if col % 3 == 2 else CLOTH[4] if col % 3 == 0 else CLOTH[3])   # hanging folds
    if c.face == "down":
        return _c(CLOTH[0]) if cut == 0 else CLEAR
    if c.face == "up":
        return _c(CLOTH[2])
    return _c(CLOTH[2] if c.face == "north" else CLOTH[1])


NAPE_CUT = [1, 0, 2, 1, 3, 2, 0, 1, 2, 0, 1, 3, 1, 0]   # torn half-pixel rows per column (density 2)


def _nape(c):
    """Cloth hanging from the wrap over the nape: vertical folds, a torn hem."""
    x, y, z = c.p
    col = min(13, max(0, int((x + 3.5) * 2)))
    if y < 24.5 + NAPE_CUT[col] / 2:
        return CLEAR
    if c.face == "down":
        return _c(CLOTH[0]) if NAPE_CUT[col] == 0 else CLEAR
    if c.face == "up":
        return _c(CLOTH[1])
    if c.face == "north":
        return _c(CLOTH[0])
    if y < 24.5 + NAPE_CUT[col] / 2 + 0.6:
        return _c(CLOTH[1])
    if y > 29:
        return _c(CLOTH[1])                         # shadow under the wrap
    if c.face == "south":
        k = col % 4
        return _c(CLOTH[4] if k == 0 else CLOTH[3] if k == 1 else CLOTH[2] if k == 2 else CLOTH[1])
    return _c(CLOTH[2])


def _rootlet(c):
    if c.face == "up":
        return _c(BARK[3])
    if c.face == "down":
        return _c(BARK[0])
    along = math.floor(max(c.p[0] - c.o[0], c.p[2] - c.o[2]))
    return _c(BARK[2] if along % 2 else BARK[1])


def _cloth_knot(c):
    if c.face == "up":
        return _c(CLOTH[5])
    if c.face == "south":
        return _c(CLOTH[5] if (c.i, c.j) in ((2, 1), (3, 1), (3, 2)) else CLOTH[1] if c.i in (0, 5) else CLOTH[3])
    return _c(CLOTH[2])


def _tail(c, name):
    if name == "tail_knot":
        if c.face == "up":
            return _c(CLOTH[5])
        return _c(CLOTH[4] if c.j <= 2 else CLOTH[1])
    if c.face not in ("north", "south"):
        return None
    x, y, z = c.p
    col = min(2, max(0, math.floor(x - 1.5)))
    length = [8, 9, 7][col]                         # torn, longest strip in the middle
    r = math.floor(27.5 - y)                        # rows from the top of the strip, over both segments
    if r >= length:
        return CLEAR
    if r == length - 1:
        return _c(CLOTH[0])
    if c.face == "north":
        return _c(CLOTH[1])                         # inner side in shadow
    return _c(CLOTH[4] if col == 1 and r < 2 else CLOTH[2] if col == 2 and r > 0 else CLOTH[3])


# ------------------------------------------------------------------------------------- torso
def _belly(c):
    x, y, z = c.p
    if c.face == "north":
        if y > 16:                                  # lower rib margin
            return _c(SKIN[4] if abs(x) > 1 else SKIN[2])
        if abs(x) < 0.5:
            return _c(SKIN[1])                      # sunken middle line
        return _c(SKIN[2])
    if c.face in ("west", "east"):
        return _c(SKIN[3] if y > 16 else SKIN[1])
    return _c(SKIN[1])


def _ribcage(c):
    x, y, z = c.p
    if c.face == "north":
        if abs(x) < 1:                              # sunken sternum groove, a pale notch on top
            return _c(SKIN[3] if y > 20 else SKIN[0])
        return _c(SKIN[4] if abs(x) > 2 else SKIN[1])  # lower rib margin
    if c.face in ("west", "east"):                  # flanks under the arms: rib lines
        return _c(SKIN[4] if math.floor(21 - y) % 2 == 1 else SKIN[1])
    if c.face == "up":
        return _c(SKIN[3])
    return _c(SKIN[1])


def _ribs(c):
    """Rib arch: two rib bones as lit rows over dark gaps; the outer column turns away (darker)."""
    x, y, z = c.p
    if c.face == "north":
        col = min(2, math.floor(abs(x) - 0.5))     # 0 at the sternum, 2 at the flank
        rib = math.floor(21 - y) % 2 == 0
        if rib:
            return _c(SKIN[6] if col == 1 else SKIN[5] if col == 0 else SKIN[4])
        return _c(SKIN[0] if col < 2 else SKIN[1])
    if c.face in ("west", "east"):
        return _c(SKIN[3] if math.floor(21 - y) % 2 == 0 else SKIN[1])
    if c.face == "up":
        return _c(SKIN[5])
    return _c(SKIN[0])


def _chest(c):
    x, y, z = c.p
    if c.face == "north":
        if abs(x) < 1:
            return _c(SKIN[1])                      # hollow of the throat
        if y < 21.5:
            return _c(SKIN[1])                      # shadow under the collarbones
        return _c(SKIN[3] if abs(x) < 3 else SKIN[4])                # shoulder points
    if c.face == "up":
        return _c(SKIN[4] if z < 1 else CLOTH[3])
    if c.face == "south":
        return _c(CLOTH[3] if c.top else CLOTH[2])
    return _c(SKIN[3])


def _collarbone(c):
    if c.face == "north":
        x = abs(c.p[0])
        return _c(SKIN[6] if 1.5 < x < 3 else SKIN[5])
    if c.face == "up":
        return _c(SKIN[6])
    if c.face == "down":
        return _c(SKIN[0])
    return _c(SKIN[4])


def _lapel(c):
    x, y, z = c.p
    r = _strand(c)
    if r:
        return r
    inner = (c.face == "east") if x > 0 else (c.face == "west")
    if c.face == "north":
        if y > 20.5:
            return _c(CLOTH[4])
        return _c(CLOTH[1] if c.bot else CLOTH[3] if (21 - y) % 3 < 1 else CLOTH[2])
    if inner:
        return _c(CLOTH[0])
    return _lit(c, CLOTH, 2)


def _back_cloth(c):
    x, y, z = c.p
    m = _moss(c)
    if m:
        return m
    r = _strand(c)
    if r:
        return r
    if c.face == "south":
        if c.top:
            return _c(CLOTH[4])
        if abs(abs(x) - 2.5) < 0.5 and 15 < y < 21:
            return _c(CLOTH[1])                     # folds hanging from the shoulder blades
        if abs(abs(x) - 3.5) < 0.5 and 16 < y < 21:
            return _c(CLOTH[4])                     # lit fold crests
        if y < 15:
            return _c(CLOTH[1])                     # shadow over the sash
        return _c(CLOTH[3])
    if c.face == "up":
        return _c(CLOTH[4])
    if c.face == "down":
        return _c(CLOTH[0])
    if c.face == "north":
        return _c(CLOTH[0])
    return _c(CLOTH[2])


# ------------------------------------------------------------------------------------- waist and robe
def _pelvis(c):
    if c.face == "up":
        return _c(WRAP[2])
    if c.face == "down":
        return _c(WRAP[0])
    if c.top:
        return _c(WRAP[0])                          # under the sash
    return _c(WRAP[2] if (c.i + c.j) % 3 else WRAP[1])   # wound cloth, diagonal turns


def _sash(c):
    if c.face == "up":
        return _c(SASH[3])
    if c.face == "down":
        return _c(SASH[0])
    # two twisted turns of rope: diagonal strands, lit upper turn
    k = (c.i + (0 if c.j == 0 else 2)) % 3
    if c.j == 0:
        return _c(SASH[3] if k == 0 else SASH[2])
    return _c(SASH[2] if k == 0 else SASH[1])


def _knot(c, tag):
    if tag == "knot":
        if c.face == "north":
            return _c(SASH[3] if (c.i, c.j) in ((0, 0), (1, 1)) else SASH[2])
        return _c(SASH[1])
    if c.face == "north":
        return _c(SASH[0] if c.bot else SASH[2] if c.j % 2 == 0 else SASH[1])
    return _c(SASH[1])


# Torn hems: cut model rows per column (from -X to +X) at the bottom of each panel
HEM = {"robe_front_left": [1, 0, 2, 1], "robe_front_right": [0, 2, 1, 3],
       "robe_back": [2, 0, 1, 3, 1, 0, 2, 1]}


def _robe(c, bone):
    x, y, z = c.p
    (x0, y0, z0), (sx, sy, sz) = c.o, c.s
    col = min(sx - 1, max(0, math.floor(x - x0)))
    cut = HEM[bone][col]
    if y < y0 + cut:
        return CLEAR
    r = _strand(c)
    if r:
        return r
    front = c.face == ("north" if bone != "robe_back" else "south")
    row = math.floor(y0 + sy - y)                   # 0 at the sash
    if c.face == "down":
        return _c(CLOTH[0]) if cut == 0 else CLEAR
    if c.face == "up":
        return _c(CLOTH[2])
    if not front:
        if c.face in ("north", "south"):
            return _c(CLOTH[0])                     # inner side in shadow
        return _c(CLOTH[1] if row > 0 else CLOTH[0])
    if row == 0:
        return _c(CLOTH[1])                         # shadow under the sash
    if y < y0 + cut + 1:
        return _c(CLOTH[1] if (col + row) % 2 else CLOTH[0])   # frayed hem
    # vertical folds: a lit crest beside a dark crease every 2-3 px
    k = (col + (1 if bone == "robe_front_right" else 0)) % 3
    return _c(CLOTH[4] if k == 0 and row < 3 else CLOTH[3] if k == 0 else CLOTH[1] if k == 2 else CLOTH[2])


# ------------------------------------------------------------------------------------- limbs
def _skin_part(c, base=3, seed=1, crack=True):
    if c.face == "up":
        return _c(SKIN[base + 1])
    if c.face == "down":
        return _c(SKIN[1])
    if crack:
        k = _crack(c, seed)
        if k:
            return k
    if c.top:
        return _c(SKIN[base + 1])
    return _c(SKIN[base])


def _upper_arm(c):
    r = _strand(c)
    if r:
        return r
    inner = c.face == ("east" if c.p[0] > 0 else "west")
    if inner:
        return _c(SKIN[1])
    return _skin_part(c, 3, 3)


SLEEVE_CUT = [0, 1, 2, 0, 1, 3, 1, 0, 2, 1, 0, 2]   # torn rows per ring column


def _sleeve(c):
    x, y, z = c.p
    a = {"north": c.i, "west": 3 + c.i, "south": 6 + c.i, "east": 9 + c.i}.get(c.face, 0)
    cut = SLEEVE_CUT[a % 12]
    if c.side and y < 17.5 + cut:
        return CLEAR
    m = _moss(c)
    if m:
        return m
    r = _strand(c)
    if r:
        return r
    if c.face == "down":
        return CLEAR
    if c.face == "up":
        return _c(CLOTH[4])
    if y < 17.5 + cut + 1:
        return _c(CLOTH[0])                         # frayed hem
    inner = c.face == ("east" if x > 0 else "west")
    if c.top:
        return _c(CLOTH[3] if inner else CLOTH[5])
    if inner:
        return _c(CLOTH[1])
    return _c(CLOTH[2] if a % 3 == 1 else CLOTH[3])


def _elbow(c, tag):
    if c.face == "up":
        return _c(SKIN[5])
    if c.face == "down":
        return _c(SKIN[1])
    if tag == "elbow_point":
        return _c(SKIN[6] if c.face == "south" else SKIN[4])
    return _c(SKIN[5] if c.top else SKIN[3])


def _forearm(c):
    r = _strand(c)
    if r:
        return r
    x, y, z = c.p
    inner = c.face == ("east" if x > 0 else "west")
    if c.face == "north":                           # tendons down to the wrist
        col = math.floor(x - c.o[0])
        return _c(SKIN[4] if col == 0 and y < 12 else SKIN[3])
    if inner:
        return _c(SKIN[1] if y < 10 else SKIN[2])
    if c.face == "south":
        return _c(SKIN[4] if y > 13 else SKIN[2])     # ulna ridge
    return _skin_part(c, 3, 5)


def _hand(c, tag):
    if tag in ("finger", "finger_long"):
        if c.face == "down":
            return _c(NAIL)
        if c.side and c.j >= c.h - 1:
            return _c(NAIL)                         # dark claw tips
        if c.side and c.j % 2 == 1 and c.j < c.h - 2:
            return _c(SKIN[5])                      # knuckle joints
        return _c(SKIN[3] if c.side else SKIN[4])
    if tag == "thumb":
        if c.face == "down" or (c.side and c.bot):
            return _c(NAIL)
        return _c(SKIN[4] if c.top or c.face == "up" else SKIN[3])
    if tag == "knuckles":
        if c.face == "up":
            return _c(SKIN[5])
        return _c(SKIN[5] if c.j == 0 and c.i % 2 == 0 else SKIN[3] if c.j == 0 else SKIN[2])
    if tag == "fist_fingers":
        if c.side:
            return _c(SKIN[1] if c.i % 2 == 1 else SKIN[3])           # curled finger gaps
        return _c(SKIN[2])
    # palm / fist: tendons on the back of the hand, darker palm
    if c.face == "up":
        return _c(SKIN[4])
    if c.face == "down":
        return _c(SKIN[2])
    outer = c.face == ("west" if c.p[0] > 0 else "east")
    if outer:
        return _c(SKIN[5] if c.i % 2 == 0 and c.j < 2 else SKIN[3])
    return _c(SKIN[4] if c.top else SKIN[2])


def _thigh(c):
    r = _strand(c)
    if r:
        return r
    if c.face == "up":
        return _c(WRAP[2])
    if c.face == "down":
        return _c(WRAP[0])
    k = (c.i + 2 * c.j) % 4                         # wrapped strips, slanting turns
    return _c(WRAP[3] if k == 0 else WRAP[0] if k == 3 else WRAP[2])


def _knee(c):
    if c.face == "up":
        return _c(SKIN[4])
    if c.face == "down":
        return _c(SKIN[1])
    if c.face == "north":
        return _c(SKIN[6] if c.j == 0 and c.i == 1 else SKIN[5] if c.j == 0 else SKIN[3])  # kneecap
    return _c(SKIN[4] if c.top else SKIN[2])


def _shin(c):
    if c.face in ("up", "down"):
        return _c(SKIN[1])
    if c.face == "north":
        return _c(SKIN[4] if c.i == 0 else SKIN[3])   # lit shin bone
    return _c(SKIN[2])


def _shin_roots(c):
    """Root strands spiralling up round the bare shin (cut-out layer): one thick strand with a lit
    upper edge and a dark lower edge, and a thin one crossing it."""
    if c.face in ("up", "down"):
        return CLEAR
    a = {"north": c.i, "west": 2 + c.i, "south": 4 + c.i, "east": 6 + c.i}[c.face]
    if c.p[0] < 0:
        a = 7 - a                                   # mirrored spiral on the right leg
    k = (a - 2 * c.j) % 8
    if k == 0:
        return _c(BARK[5])
    if k == 1:
        return _c(BARK[3])
    if k == 2:
        return _c(BARK[1])
    if (a + c.j) % 8 == 5 and c.j >= 1:
        return _c(BARK[2])
    return CLEAR


def _foot(c, tag):
    if tag == "ankle_root":
        if c.face == "up":
            return _c(BARK[3])
        if c.face == "down":
            return _c(BARK[0])
        return _c(BARK[2] if c.i % 3 else BARK[0])
    if c.face == "up":
        return _c(SKIN[4])
    if c.face == "down":
        return _c(SKIN[0])
    if tag in ("toe", "toe_mid"):
        if c.face == "north":
            return _c(NAIL)
        return _c(SKIN[3])
    if c.face == "north":
        return _c(SKIN[2])
    return _c(SKIN[3] if c.i % 2 else SKIN[2])


# ------------------------------------------------------------------------------------- bark parts
def _bark_part(c):
    """1 px wide roots (antlers, tendrils, rootlets, chest root): lit top, lit flank, dark back,
    furrows every 3 px along the length, pale end grain at the tips."""
    size = c.s
    long_axis = max(range(3), key=lambda i: size[i])
    along = math.floor((c.p[long_axis] - c.o[long_axis]) + 1e-6)
    if c.face == "up":
        return _c(BARK[5] if long_axis == 1 else BARK[4])
    if c.face == "down":
        return _c(BARK[1])
    end = {0: ("west", "east"), 1: (), 2: ("north", "south")}[long_axis]
    if c.face in end:
        return _c(BARK[3])
    furrow = along % 3 == 2
    if c.face in ("west", "north") and long_axis != 2 or c.face == "west":
        return _c(BARK[2] if furrow else BARK[4])
    return _c(BARK[1] if furrow else BARK[2])


def _root_mass(c, tag):
    m = _moss(c)
    if m:
        return m
    if c.face == "up":
        return _c(BARK[4] if (c.i + c.j) % 3 else BARK[2])
    if c.face == "down":
        return _c(BARK[0])
    if tag == "root_boss":
        if c.face == "south":                       # a burl: lit bulge, ring, dark corners
            if (c.i, c.j) == (1, 1):
                return _c(BARK[5])
            if c.i == 1 or c.j == 1:
                return _c(BARK[4] if c.j >= 1 else BARK[3])
            return _c(BARK[2] if c.j == 2 else BARK[1])
        return _c(BARK[3] if c.j > 0 else BARK[1])
    i, j = c.i, c.j
    k = (i + 2 * j) % 5 if (j // 2) % 2 == 0 else (i - 2 * j) % 5
    if k == 0:
        return _c(BARK[1])
    if k == 2:
        return _c(BARK[5] if j <= 1 else BARK[4])
    return _c(BARK[3] if k == 1 else BARK[2])


# ------------------------------------------------------------------------------------- axe
def _axe(c, tag):
    f = c.face
    z = math.floor(c.p[2] - c.o[2])
    if tag == "haft":                               # worn wood, grain, a root wound round the grip
        if f in ("north", "south"):
            return _c(WOOD[0])
        if 10 <= z <= 12:
            return _c(BARK[3] if z % 2 else BARK[1])
        if f == "up":
            return _c(WOOD[3] if z % 4 else WOOD[2])
        if f == "down":
            return _c(WOOD[0])
        return _c(WOOD[0] if z % 4 == 3 else WOOD[2] if f == "west" else WOOD[1])
    if tag == "butt":
        return _c(BARK[4] if f == "up" else BARK[0] if (f == "south" and (c.i, c.j) == (1, 1)) else BARK[2])
    if tag == "lashing":
        if f in ("west", "east", "up", "down"):
            return _c(BARK[4] if z % 2 == 0 and f != "down" else BARK[1])
        return _c(BARK[3] if (c.i + c.j) % 2 == 0 else BARK[1])
    if tag == "cheek":
        if f == "up":
            return _c(STONE[3])
        if f == "down":
            return _c(STONE[0])
        if f in ("west", "east"):
            s = z + c.j
            return _c(STONE[4] if s == 0 else STONE[3] if s == 1 else STONE[2] if s == 2 else STONE[1])
        return _c(STONE[2] if c.j == 0 else STONE[1])
    if tag == "bit":
        if f == "down":
            return _c(STONE[5])
        if f == "up":
            return _c(STONE[1])
        if f in ("west", "east"):
            if c.j == 2:
                return _c(STONE[5] if z % 2 == 0 else STONE[4])        # the sharp edge
            if c.j == 1:
                return _c(STONE[3] if z % 2 == 0 else STONE[2])        # flake scars
            return _c(STONE[1] if z in (0, 4) else STONE[2])
        return _c(STONE[3] if c.j == 2 else STONE[1])
    if f == "up":                                   # poll: blunt stone back
        return _c(STONE[4])
    if f == "down":
        return _c(STONE[0])
    return _c(STONE[2] if c.j == 0 else STONE[1])


# ------------------------------------------------------------------------------------- dispatch
def _paint(bone, tag, c):
    if bone == "axe":
        return _axe(c, tag)
    simple = {"cranium": _cranium, "maxilla": _maxilla, "cheek": _cheek, "brow": _brow, "nose": _nose,
              "teeth": _teeth, "jaw": _jaw, "neck": _neck, "wrap": _wrap, "crown": _crown, "flap": _flap,
              "cloth_knot": _cloth_knot, "nape": _nape, "rootlet": _rootlet, "belly": _belly, "ribcage": _ribcage, "ribs": _ribs, "chest": _chest,
              "collarbone": _collarbone, "lapel": _lapel, "back_cloth": _back_cloth, "pelvis": _pelvis,
              "sash": _sash, "upper_arm": _upper_arm, "sleeve": _sleeve, "forearm": _forearm, "thigh": _thigh,
              "knee": _knee, "shin": _shin, "shin_roots": _shin_roots}
    if tag in simple:
        return simple[tag](c)
    if tag in ("tail", "tail_knot"):
        return _tail(c, tag)
    if tag in ("knot", "sash_end"):
        return _knot(c, tag)
    if tag in ("robe_front", "robe_back"):
        return _robe(c, bone)
    if tag in ("elbow", "elbow_point"):
        return _elbow(c, tag)
    if tag in ("palm", "thumb", "finger", "finger_long", "fist", "fist_fingers", "knuckles"):
        return _hand(c, tag)
    if tag in ("foot", "toe", "toe_mid", "ankle_root"):
        return _foot(c, tag)
    if tag in ("root_mass", "root_boss"):
        return _root_mass(c, tag)
    if tag == "antler_base":
        return _c(MOSS[2]) if c.face == "up" else _bark_part(c)
    return _bark_part(c)                             # root, antler, rootlet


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


def _r(name, d=(0, 0, 0)):
    """Rest rotation of a bone plus an offset."""
    r = REST.get(name, [0, 0, 0])
    return [r[0] + d[0], r[1] + d[1], r[2] + d[2]]


TENDRILS = {"back_tendril_up": (1, -1), "back_tendril_side": (0, -1), "back_tendril_down": (1, 1)}


def _tendril_sway(length: float, reps: int, amp: float) -> dict:
    out = {}
    for base, (wx, wz) in TENDRILS.items():
        for k, seg in enumerate((base, base + "_mid", base + "_tip")):
            a, lag = amp * (2 + 1.5 * k), 0.12 * k + (0.3 if "side" in base else 0)
            out[seg] = {"rotation": cycle(length, 8 * reps, lambda ph, a=a, lag=lag, wx=wx, wz=wz, seg=seg: _r(seg, (
                wx * a * wave((ph * reps) % 1.0, lag), 0, wz * 1.2 * a * wave((ph * reps) % 1.0, lag + 0.25))))}
    return out


def clips() -> dict:
    return {"idle": _idle(), "walk": _walk(), "attack": _attack(), "hurt": _hurt(), "death": _death()}


# ---- forward kinematics (GeckoLib convention) to keep the feet on the ground in every frame
_BONES = {b.name: b for b in bones()}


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


def _lowest(pose, pos=None, prefixes=("foot_", "rootlets_")):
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


def _roots_sway(p, ph, amp):
    for base, (wx, wz) in TENDRILS.items():
        for k, seg in enumerate((base, base + "_mid", base + "_tip")):
            a, lag = amp * (2 + 1.5 * k), 0.12 * k + (0.3 if "side" in base else 0)
            p[seg] = _r(seg, (wx * a * _w(ph * 2, lag), 0, wz * 1.2 * a * _w(ph * 2, lag + 0.25)))


# ---- idle: slow breathing, the head looks round and twitches, roots and cloth sway
IDLE = 4.0


def _idle():
    def twitch(ph, at, width=0.025):
        d = (ph - at) % 1.0
        return max(0.0, 1 - d / width) if d < width else 0.0

    def pose(ph):
        br = _w(ph * 2)                              # two slow breaths per loop
        tw = twitch(ph, 0.58)
        p = {
            "body": _r("body", (1.6 * br, 1.5 * _w(ph, 0.1), 0.8 * _w(ph, 0.3))),
            "head": _r("head", (-1.2 * br + 3 * _w(ph, 0.6) - 9 * tw, 14 * _w(ph, 0.05) + 16 * tw, 3 * _w(ph, 0.4) - 10 * tw)),
            "jaw": _r("jaw", (3 * _pos(ph * 2, 0.2) + 10 * twitch(ph, 0.58, 0.05), 0, 0)),
            "arm_left": _r("arm_left", (-1.5 * br, 0, 1.0 * br)),
            "arm_left_lower": _r("arm_left_lower", (-2 * _w(ph * 2, 0.15), 0, 0)),
            "hand_left": _r("hand_left", (3 * _w(ph * 2, 0.3), 0, 0)),
            "fingers_left": _r("fingers_left", (0, 0, 8 * _w(ph * 2, 0.4) + 30 * twitch(ph, 0.3, 0.04))),
            "arm_right": _r("arm_right", (-1.0 * br, 0, -0.8 * br)),
            "hand_right": _r("hand_right", (2 * _w(ph * 2, 0.35), 0, 0)),
            "cloth_tail": _r("cloth_tail", (3 * _w(ph * 2, 0.3), 0, 4 * _w(ph, 0.1))),
            "cloth_tail_lower": _r("cloth_tail_lower", (4 * _w(ph * 2, 0.45), 0, 4 * _w(ph, 0.25))),
            "cloth_flap_left": _r("cloth_flap_left", (2 * _w(ph * 2, 0.2), 0, -2 * _pos(ph, 0.1))),
            "cloth_flap_right": _r("cloth_flap_right", (2 * _w(ph * 2, 0.3), 0, 2 * _pos(ph, 0.6))),
            "robe_front_left": _r("robe_front_left", (1.5 * _w(ph * 2, 0.2), 0, 0)),
            "robe_front_right": _r("robe_front_right", (1.5 * _w(ph * 2, 0.35), 0, 0)),
            "robe_back": _r("robe_back", (-1.5 * _w(ph * 2, 0.3), 0, 0)),
            "sash_knot": _r("sash_knot", (2 * _w(ph * 2, 0.25), 0, 2 * _w(ph, 0.2))),
            "antler_left_tip": _r("antler_left_tip", (0, 0, 3 * _w(ph * 2))),
            "antler_right_tip": _r("antler_right_tip", (0, 0, -3 * _w(ph * 2, 0.4))),
        }
        _roots_sway(p, ph, 1.0)
        return p

    frames = _sample(IDLE, 48, pose)
    bones_ = _tracks(frames)
    bones_["root"] = {"position": _grounded({t: _full(p) for t, p in frames.items()})}
    return clip(IDLE, bones_, loop=True)


# ---- walk: a heavy, root-bound shamble. The left leg takes a real step (the knee folds in the
# swing, heel strike, the body rolls over it); the right leg is stiff with roots and is dragged:
# a short swing, little knee, the toes scrape over the ground. The torso lurches towards the
# dragging side, the shoulders counter-rotate the hips, the free arm swings loose, the axe lags.
WALK = 1.6


def _bump(ph, c, w=0.12):
    d = min(abs(ph - c), 1 - abs(ph - c))
    return max(0.0, 1 - d / w)


def _leg(p, side, a, k, ankle):
    """Thigh swing a, knee bend k, ankle; the foot stays parallel to the ground unless ankle tilts it."""
    p[f"leg_{side}"] = _r(f"leg_{side}", (a, 0, 0))
    p[f"leg_{side}_lower"] = _r(f"leg_{side}_lower", (k, 0, 0))
    p[f"foot_{side}"] = _r(f"foot_{side}", (-a - k + ankle, 0, 0))


def _walk():
    def pose(ph):
        sl = -26 * _w(ph)                          # left thigh: forward = negative
        sr = 18 * _w(ph)                           # right thigh: a shorter swing, the leg is dragged
        swing_l = _pos(ph, 0.25)                    # left foot in the air (moving forward)
        swing_r = _pos(ph, 0.75)
        lurch = _w(ph, 0.1)
        p = {
            "waist": _r("waist", (0, 7 * _w(ph), -4 * lurch)),
            "body": _r("body", (4 + 2.5 * _w(ph * 2, 0.15), -9 * _w(ph), 5 * lurch)),
            "head": _r("head", (-4 - 2.5 * _w(ph * 2, 0.2), 3 * _w(ph), -4 * lurch)),
            "jaw": _r("jaw", (4 * _pos(ph * 2, 0.1), 0, 0)),
            "arm_left": _r("arm_left", (14 * _w(ph, 0.05), 0, -3 * _pos(ph, 0.3))),
            "arm_left_lower": _r("arm_left_lower", (-6 - 8 * _w(ph, 0.15), 0, 0)),
            "hand_left": _r("hand_left", (10 * _w(ph, 0.25), 0, 0)),
            "fingers_left": _r("fingers_left", (0, 0, 10 * _w(ph, 0.3))),
            "arm_right": _r("arm_right", (-6 * _w(ph, 0.05), 0, 0)),
            "arm_right_lower": _r("arm_right_lower", (-4 * _w(ph, 0.15), 0, 0)),
            "hand_right": _r("hand_right", (-8 * _w(ph, 0.2), 0, 0)),     # the axe lags like a pendulum
            "robe_front_left": _r("robe_front_left", (min(0.0, sl) * 0.95 - 3 * swing_l, 0, 0)),
            "robe_front_right": _r("robe_front_right", (min(0.0, -sr) * 0.9 - 2 * _w(ph, 0.3), 0, 0)),
            "robe_back": _r("robe_back", (max(0.0, sl, -sr) * 0.8 + 3 * _w(ph * 2, 0.2), 0, 0)),
            "sash_knot": _r("sash_knot", (-6 * _w(ph, 0.2), 0, 5 * _w(ph, 0.15))),
            "cloth_tail": _r("cloth_tail", (6 + 5 * _w(ph * 2, 0.3), 0, 7 * _w(ph, 0.2))),
            "cloth_tail_lower": _r("cloth_tail_lower", (6 + 7 * _w(ph * 2, 0.45), 0, 6 * _w(ph, 0.35))),
            "cloth_flap_left": _r("cloth_flap_left", (4 * _w(ph * 2, 0.3), 0, -3 * _pos(ph, 0.2))),
            "cloth_flap_right": _r("cloth_flap_right", (4 * _w(ph * 2, 0.35), 0, 3 * _pos(ph, 0.7))),
            "antler_left_tip": _r("antler_left_tip", (0, 0, 4 * _w(ph * 2, 0.2))),
            "antler_right_tip": _r("antler_right_tip", (0, 0, -4 * _w(ph * 2, 0.3))),
        }
        _roots_sway(p, ph, 1.7)                     # every step jolts the roots
        # left: a real step - the knee folds in the swing, heel strike, toe-off
        _leg(p, "left", sl, 42 * swing_l ** 1.3 + 6 * _bump(ph, 0.35, 0.15),
             -14 * _bump(ph, 0.27, 0.1) + 16 * _bump(ph, 0.8, 0.12))
        # right: stiff with roots, dragged - the toes stay on the ground and scrape forward
        _leg(p, "right", sr, 4 * _bump(ph, 0.1, 0.15), 0)
        stance = "left" if 0.25 <= ph <= 0.75 else "right"
        ground = _lowest(_full(p), prefixes=(f"foot_{stance}", f"rootlets_{stance}"))
        if stance == "left" and swing_r > 0:          # bend the dragged knee just enough to keep the toes on the ground
            lo, hi = 0.0, 70.0
            for _ in range(14):
                k = (lo + hi) / 2
                _leg(p, "right", sr, k, 26 * swing_r)
                if _lowest(_full(p), prefixes=("foot_right", "rootlets_right")) < ground:
                    lo = k
                else:
                    hi = k
            _leg(p, "right", sr, hi, 26 * swing_r)
        return p

    frames = _sample(WALK, 24, pose)
    bones_ = _tracks(frames)
    bones_["root"] = {"position": _grounded({t: _full(p) for t, p in frames.items()})}
    return clip(WALK, bones_, loop=True)


# ---- attack: the two-handed overhead chop (poses solved with forward kinematics, see CHOP)
CHOP = {   # absolute poses solved with forward kinematics: the haft runs through both fists
    "grab": {"axe": [0, 0, 0], "fingers_left": [0, 0, 80], "body": [30, 0, 0], "head": [-24, 0, 0], "arm_right": [-69, -27, 36], "arm_right_lower": [-50, 0, 0], "hand_right": [52, 13, 34], "arm_left": [-17, 27, 10], "arm_left_lower": [-63, 0, 0], "hand_left": [18, -3, -29]},
    "windup": {"axe": [0, 0, 0], "fingers_left": [0, 0, 80], "body": [6, 0, 0], "head": [-34, 0, 0], "arm_right": [-204, -6, 31], "arm_right_lower": [-52, 0, 0], "hand_right": [32, -34, 1], "arm_left": [-197, -3, -36], "arm_left_lower": [-14, 0, 0], "hand_left": [-16, 13, -31]},
    "top": {"axe": [0, 0, 0], "fingers_left": [0, 0, 80], "body": [14, 0, 0], "head": [-28, 0, 0], "arm_right": [-121, -36, 8], "arm_right_lower": [-44, 0, 0], "hand_right": [71, -32, 19], "arm_left": [-67, 35, -10], "arm_left_lower": [-110, 0, 0], "hand_left": [75, 28, -17]},
    "hit": {"axe": [0, 0, 0], "fingers_left": [0, 0, 80], "body": [48, 0, 0], "head": [-28, 0, 0], "arm_right": [-81, -24, 27], "arm_right_lower": [-1, 0, 0], "hand_right": [67, 29, 20], "arm_left": [-13, 35, 10], "arm_left_lower": [-76, 0, 0], "hand_left": [73, 9, -34]},
    "over": {"axe": [0, 0, 0], "fingers_left": [0, 0, 80], "body": [52, 0, 0], "head": [-24, 0, 0], "arm_right": [-63, -18, 12], "arm_right_lower": [-4, 0, 0], "hand_right": [63, 17, 13], "arm_left": [-13, 38, 17], "arm_left_lower": [-59, 0, 0], "hand_left": [74, 4, -35]},
}
CHOP_TIMES = {"grab": 0.12, "windup": 0.28, "top": 0.35, "hit": 0.42, "over": 0.52}
CHOP_LEGS = {   # braced stance: left foot forward, right back, the knees bend into the blow
    "grab": {"leg_left": (-14, 0, -3), "leg_left_lower": (24, 0, 0), "foot_left": (-10, 0, 0),
             "leg_right": (8, 0, 3), "leg_right_lower": (18, 0, 0), "foot_right": (-26, 0, 0)},
    "windup": {"leg_left": (-20, 0, -4), "leg_left_lower": (16, 0, 0), "foot_left": (4, 0, 0),
               "leg_right": (12, 0, 4), "leg_right_lower": (14, 0, 0), "foot_right": (-26, 0, 0)},
    "top": {"leg_left": (-24, 0, -4), "leg_left_lower": (22, 0, 0), "foot_left": (2, 0, 0),
            "leg_right": (14, 0, 4), "leg_right_lower": (18, 0, 0), "foot_right": (-32, 0, 0)},
    "hit": {"leg_left": (-46, 0, -4), "leg_left_lower": (40, 0, 0), "foot_left": (6, 0, 0),
            "leg_right": (-4, 0, 4), "leg_right_lower": (34, 0, 0), "foot_right": (-30, 0, 0)},
    "over": {"leg_left": (-48, 0, -4), "leg_left_lower": (44, 0, 0), "foot_left": (4, 0, 0),
             "leg_right": (-6, 0, 4), "leg_right_lower": (36, 0, 0), "foot_right": (-30, 0, 0)},
}


def _attack():
    keys = {0.0: {}}
    for name, t in CHOP_TIMES.items():
        p = {k: list(v) for k, v in CHOP[name].items()}
        p.update({k: list(v) for k, v in CHOP_LEGS[name].items()})
        p["fingers_left"] = [0, 0, 80]             # the left hand closes round the haft
        keys[t] = p
    # recover: the left hand lets go, the axe sinks back into the hanging carry
    keys[0.75] = {"body": _r("body", (8, 0, 0)), "head": _r("head", (4, 0, 0)),
                  "arm_right": _r("arm_right", (-14, 0, 0)), "arm_right_lower": _r("arm_right_lower", (-10, 0, 0)),
                  "hand_right": _r("hand_right", (-20, 0, 0)), "axe": _r("axe", (0, 0, -60)),
                  "arm_left": _r("arm_left", (-12, 0, -4)), "fingers_left": _r("fingers_left", (0, 0, 20)),
                  "leg_left": _r("leg_left", (-10, 0, 0)), "leg_left_lower": _r("leg_left_lower", (8, 0, 0))}
    keys[1.0] = {}
    names = sorted({n for p in keys.values() for n in p})
    frames = {t: {n: p.get(n, REST[n]) for n in names} for t, p in keys.items()}
    bones_ = _tracks(frames)
    # secondary motion: cloth and roots trail the swing
    trail = {0: 0, 0.12: -6, 0.28: -24, 0.35: -10, 0.42: 30, 0.52: 18, 0.75: -4, 1.0: 0}
    for n, f in (("cloth_tail", 1.0), ("cloth_tail_lower", 1.3), ("robe_back", -0.4), ("robe_front_left", 0.4),
                 ("robe_front_right", 0.4), ("sash_knot", 0.6)):
        bones_[n] = {"rotation": kf({t: _r(n, (v * f, 0, 0)) for t, v in trail.items()})}
    for base in TENDRILS:
        for k, seg in enumerate((base, base + "_mid", base + "_tip")):
            bones_[seg] = {"rotation": kf({t: _r(seg, (-v * 0.4 * (1 + 0.5 * k), 0, 0)) for t, v in trail.items()})}
    bones_["jaw"] = {"rotation": kf({0: _r("jaw"), 0.28: _r("jaw", (12, 0, 0)), 0.42: _r("jaw", (-10, 0, 0)),
                                     0.52: _r("jaw", (4, 0, 0)), 1.0: _r("jaw")})}
    bones_["root"] = {"position": _grounded({t: _full(p) for t, p in frames.items()})}
    return clip(1.0, bones_)


# ---- hurt: the body jerks back, the head snaps, the jaw gapes, the arms fling
def _hurt():
    hit = {"body": (-14, 8, 0), "head": (-18, -10, 6), "jaw": (16, 0, 0), "arm_left": (-14, 0, -14),
           "arm_left_lower": (-20, 0, 0), "fingers_left": (0, 0, -20), "arm_right": (-10, 0, 10),
           "hand_right": (14, 0, 0), "cloth_tail": (-16, 0, 0), "leg_left": (6, 0, 0), "leg_left_lower": (6, 0, 0)}
    back = {"body": (5, -4, 0), "head": (6, 4, -2), "jaw": (6, 0, 0), "arm_left": (4, 0, 2), "arm_left_lower": (4, 0, 0),
            "fingers_left": (0, 0, 10), "arm_right": (3, 0, -3), "hand_right": (-6, 0, 0), "cloth_tail": (12, 0, 0),
            "leg_left": (-2, 0, 0), "leg_left_lower": (0, 0, 0)}
    keys = {0: {}, 0.07: {n: _r(n, d) for n, d in hit.items()}, 0.17: {n: _r(n, d) for n, d in back.items()}, 0.3: {}}
    names = sorted({n for p in keys.values() for n in p})
    frames = {t: {n: p.get(n, REST[n]) for n in names} for t, p in keys.items()}
    bones_ = _tracks(frames)
    bones_["root"] = {"position": _grounded({t: _full(p) for t, p in frames.items()})}
    return clip(0.3, bones_)


# ---- death: the knees buckle, the body folds, then it topples onto its side and lies still
def _death():
    buckle = {"leg_left": (-38, 0, -4), "leg_left_lower": (62, 0, 0), "foot_left": (-20, 0, 0),
              "leg_right": (-30, 0, 4), "leg_right_lower": (58, 0, 0), "foot_right": (-22, 0, 0),
              "body": (14, 0, -6), "head": (18, 0, -8), "jaw": (18, 0, 0), "arm_left": (14, 0, -8),
              "arm_left_lower": (24, 0, 0), "arm_right": (10, 0, 10), "arm_right_lower": (30, 0, 0),
              "hand_right": (-30, 0, 0), "fingers_left": (0, 0, -10)}
    lying = dict(buckle)
    lying.update({"leg_left": (-30, 0, 4), "leg_left_lower": (46, 0, 0), "leg_right": (-16, 0, -2),
                  "leg_right_lower": (30, 0, 0), "body": (-6, 0, 0), "head": (20, 0, -24), "jaw": (24, 0, 0),
                  "arm_left": (-46, 0, 14), "arm_left_lower": (30, 0, 0), "arm_right": (-36, 0, 56),
                  "arm_right_lower": (14, 0, 0), "hand_right": (-24, 0, 0), "fingers_left": (0, 0, 40)})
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
    "summary": "Ausgedörrter Wüstenzombie, von lebenden Wurzeln durchwachsen: eingefallene Brust, vorstehende Schlüsselbeine, lange dünne Unterarme mit knotigen Ellbogen, ein überhängendes Kopftuch mit Wurzelgeweih und ein Wurzelballen auf dem Rücken. Schleppt sich wurzelgebunden voran und schlägt die Steinaxt beidhändig über den Kopf nieder.",
    "abilities": ["Beidhändiger Axthieb über den Kopf", "Wurzeln durchziehen Körper, Schienbeine und Kopftuch", "Leuchtende Augenschlitze"],
    "sounds": ["rooted_husk/ambient", "rooted_husk/hurt", "rooted_husk/death"],
    "density": 1, "post_geo": post_geo, "bones": bones, "clips": clips, "scale": 1.0, "bounds": (2, 3),
    "clips_absolute": True,
    "materials": [("*", _material)],
}
