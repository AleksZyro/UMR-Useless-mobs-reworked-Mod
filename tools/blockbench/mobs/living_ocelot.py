"""Living Ocelot (middle-way rework on top of the personality pass, 29.11.2026).

Character: a shy, agile, curious jungle cat - a stealthy hunter that turns loyal once trusted.
Middle way (owner): the vanilla ocelot stays clearly recognisable (vanilla proportions: 4 px wide
body of 16 px, 5 x 4 head, 10 px fore legs, long thin tail), but the mob is visibly REWORKED and
stays calm to look at.

Model (faces -Z, model left = +X):
* body in three cuboids: a deep chest (4 x 6 x 7) with a 1 px brisket below it, a slimmer waist
  (3 x 5 x 4, belly tucked up) and the hips (4 x 5 x 5) - a defined chest and hips, same length,
  same back line as vanilla;
* shaped cat head: 5 x 4 x 4 skull, a short 3 x 2 x 1 muzzle step in front, rounded cheeks (a
  6 px wide 2 px band under the eyes) and a small chin;
* upright cat ears (owner: ears point straight UP): a 2 x 1 base with a 1 px tip above the outer
  side, inner ear and fur painted on the front; own bones (perk, twitch, flatten);
* legs split at the elbow / knee (vanilla 2 px thickness, vanilla lengths 10 and 7) with small
  paws that reach 1 px forward;
* tail in 3 links (8 + 4 + 4 px, the vanilla length).
Texture: density 2 (2 texels per model pixel), painted deliberately (no noise): a clean tawny
coat in four tones with light from above, a calm spot pattern placed by hand (simple dark spots
and a few open rosettes, a pair of dashes along the spine, short stripes on forehead and nape),
white belly, throat and chin, dark cheek stripes, green eyes with a slit pupil and a highlight,
pink-brown nose, pink inner ears with cream fur, dark ear backs with the ocelot's white spot,
a ringed tail with a dark tip, dark paw pads.

Clips: idle (stands, sits down like the vanilla cat, looks round with a curious head tilt, licks
a fore paw, tail curled around the feet with a tip flick, ear twitches, stands up again), walk
(trot, tail raised with a hooked tip and a travelling sway, wrists and hocks fold in the swing),
sneak (low stalk: body and head down, ears flat, low tail with a twitching tip), run (bounding
half-bound sprint, ears back, tail streaming), attack (quick left-right paw swat), pounce (crouch
with butt-wiggle and tail-tip lashing, big leap with the fore paws reaching, land and absorb),
hurt (ears flatten, flinch), death.
"""
from __future__ import annotations

import math

from surface import hexc, surface_material
from umr_mob import Bone, box, clip, death_topple, kf

TAIL_REST = 51.57                     # vanilla tail1.xRot = 0.9 rad
TAIL2_REST = 99.0 - TAIL_REST         # vanilla tail2.xRot = 1.7279 rad (absolute), chained to tail
TAIL3_REST = 20.0                     # relaxed hook of the last link
REST = {"tail": [TAIL_REST, 0, 0], "tail_2": [TAIL2_REST, 0, 0], "tail_3": [TAIL3_REST, 0, 0]}
# clips state full poses (clips_absolute): the build subtracts the rest rotations


# ---------------------------------------------------------------- model
def _leg_pair(side: str, s: int) -> list[Bone]:
    """Fore leg (upper arm + forearm with paw) and hind leg (haunch + shank with paw); s = +1 left."""
    fx, hx = 0.2, 0.1                    # vanilla leg offsets from the centre line
    fl = (lambda a, w: a if s > 0 else -(a + w))
    return [
        Bone(f"leg_front_{side}", "root", (s * 1.2, 9.9, -4), cubes=[box(fl(fx, 2), 4.9, -5, 2, 5, 2)]),
        Bone(f"leg_front_{side}_lower", f"leg_front_{side}", (s * 1.2, 4.9, -4),
             cubes=[box(fl(fx, 2), 0.9, -5, 2, 4, 2),            # forearm
                    box(fl(fx, 2), -0.1, -6, 2, 1, 3)]),         # paw, 1 px toe in front
        Bone(f"leg_back_{side}", "root", (s * 1.1, 7, 7), cubes=[box(fl(hx, 2), 3, 5.5, 2, 4, 3)]),   # haunch
        Bone(f"leg_back_{side}_lower", f"leg_back_{side}", (s * 1.1, 3, 7.5),
             cubes=[box(fl(hx, 2), 1, 6.5, 2, 2, 2),             # shank
                    box(fl(hx, 2), 0, 5.5, 2, 1, 3)]),           # paw
    ]


def bones() -> list[Bone]:
    return [
        Bone("root", None, (0, 0, 0)),
        Bone("body", "root", (0, 12, -10), cubes=[
            box(-2, 4, -7, 4, 6, 7),            # chest
            box(-1.5, 3, -6.5, 3, 1, 4),        # brisket under the chest
            box(-1.5, 5, 0, 3, 5, 4),           # waist (belly tucked up)
            box(-2, 5, 4, 4, 5, 5),             # hips
        ]),
        Bone("head", "root", (0, 9, -9), cubes=[
            box(-2.5, 7, -11, 5, 4, 4),         # skull
            box(-1.5, 7, -12, 3, 2, 1),         # muzzle step
            box(-3, 7.5, -10.5, 6, 2, 2),       # rounded cheeks
            box(-1, 6, -11.5, 2, 1, 2),         # chin
        ]),
        # upright cat ears on the back half of the skull: 2 px base, 1 px tip over the outer side
        Bone("ear_left", "head", (1.5, 11, -8.5), cubes=[box(0.5, 11, -9, 2, 1, 1), box(1.5, 12, -9, 1, 1, 1)]),
        Bone("ear_right", "head", (-1.5, 11, -8.5), cubes=[box(-2.5, 11, -9, 2, 1, 1), box(-2.5, 12, -9, 1, 1, 1)]),
        *_leg_pair("left", 1),
        *_leg_pair("right", -1),
        Bone("tail", "root", (0, 9, 8), rotation=tuple(REST["tail"]), cubes=[box(-0.5, 1, 8, 1, 8, 1)]),
        Bone("tail_2", "tail", (0, 1, 8), rotation=tuple(REST["tail_2"]), cubes=[box(-0.5, -3, 8, 1, 4, 1)]),
        Bone("tail_3", "tail_2", (0, -3, 8), rotation=tuple(REST["tail_3"]), cubes=[box(-0.5, -7, 8, 1, 4, 1)]),
    ]


# ---------------------------------------------------------------- texture (density 2, hand placed)
COAT_HI, COAT, COAT_LO, COAT_SH = "#f2cb79", "#e0a95a", "#c78d47", "#a46d36"
SPOT, ROSETTE = "#4a2b17", "#b97b39"            # dark brown spot / darker tan rosette centre
CREAM, WHITE, CREAM_SH = "#f1ddb0", "#faf1dc", "#d9c08f"
NOSE, NOSE_DK, MOUTH = "#c77d68", "#8d4c40", "#5b3a2c"
EAR_IN, EAR_DK = "#dfab92", "#3e2516"
IRIS, IRIS_LT, PUPIL, GLINT = "#4d8c34", "#7db446", "#15100b", "#fbf8ea"
PAD = "#4a3028"

# spot stamps, rows from the top: X dark, c rosette centre, . nothing
DOT = ("XX", "XX")
DOT_S = ("XX",)
DASH = ("XXX", ".XX")
ROS = (".XX.", "Xcc.", "XccX", ".XX.")          # open rosette (gap on the right)
ROS_L = (".XX.", ".ccX", "XccX", ".XX.")        # open on the left
# flanks, (tz, ty, stamp) with tz = floor(z * 2), ty = floor(y * 2) of the lowest-left texel
FLANK_L = [(-13, 16, DOT), (-9, 12, ROS), (-4, 17, DASH), (-3, 11, DOT_S), (1, 15, DOT), (4, 11, DOT_S),
           (7, 17, DOT_S), (10, 12, ROS_L), (15, 16, DOT)]
FLANK_R = [(-13, 12, DOT_S), (-11, 16, DOT), (-6, 12, ROS_L), (-1, 16, DASH), (3, 12, DOT), (6, 16, DOT_S),
           (9, 11, DOT_S), (11, 14, ROS), (16, 12, DOT_S)]
SPINE = (-12, -7, -2, 3, 8, 13)                 # pairs of dashes along the back (tz)
# legs: outer face only (tz, ty, stamp)
LEG_SPOTS = {
    "leg_front": [(-9, 14, DOT_S), (-10, 6, DOT_S)],
    "leg_back": [(13, 10, DOT), (12, 7, DOT_S)],
}

# face (skull front, 10 x 8 texels, row 0 at the top, column 0 at x = -2.5)
FACE = (
    "cccdccdccc",
    "cccccccccc",
    "cspGccspGc",
    "dGpgccGpgd",
    "dw......wd",
    "cw......wc",
    "ww......ww",
    "ww......ww",
)
MUZZLE = (                                       # muzzle front, 6 x 4
    "ccnncc",
    "wmNNmw",
    "wwwwww",
    "wwwwww",
)
CODES = {"c": COAT, "h": COAT_HI, "d": SPOT, "w": CREAM, "W": WHITE, "s": GLINT, "p": PUPIL, "g": IRIS,
         "G": IRIS_LT, "n": NOSE, "N": NOSE_DK, "m": MOUTH}


def _t(v: float) -> int:
    return math.floor(v * 2 + 1e-6)


def _stamp(spots, tz: int, ty: int):
    for z0, y0, rows in spots:
        r = y0 + len(rows) - 1 - ty                # row 0 is the top row
        cidx = tz - z0
        if 0 <= r < len(rows) and 0 <= cidx < len(rows[r]):
            ch = rows[r][cidx]
            if ch == "X":
                return hexc(SPOT)
            if ch == "c":
                return hexc(ROSETTE)
    return None


def _coat_side(y: float, low: float) -> tuple:
    """Flank tones: light from above, darker towards the belly line ``low``."""
    if y > 9.5:
        return hexc(COAT_HI)
    if y < low + 0.5:
        return hexc(COAT_LO)
    return hexc(COAT)


def _body(x, y, z, n):
    tz, ty = _t(z), _t(y)
    if n[1] > 0.5:                                  # back: light, paired dashes along the spine
        tx = _t(x)
        if tx in (-2, 1) and any(0 <= tz - s < 2 for s in SPINE):
            return hexc(SPOT)
        return hexc(COAT_HI)
    if n[1] < -0.5:                                 # white belly, a shade darker under the hips
        return hexc(CREAM) if z < 4 else hexc(CREAM_SH)
    if n[2] < -0.5:                                 # chest front: white throat / bib
        return hexc(CREAM) if abs(x) < 1.5 and y < 8.5 else _coat_side(y, 4)
    if n[2] > 0.5:                                  # rump
        return hexc(COAT_LO) if y < 6 else hexc(COAT)
    if y < 5:                                       # chest flank below the belly line / brisket
        return hexc(CREAM)
    spot = _stamp(FLANK_L if x > 0 else FLANK_R, tz, ty)
    if spot:
        return spot
    return _coat_side(y, 5)


def _head(x, y, z, n):
    ax = abs(x)
    if n[1] < -0.5:
        return hexc(CREAM)                          # chin / underside
    # chin box (z -11.5 .. -9.5, y 6 .. 7)
    if y < 7 and ax < 1.01 and z > -11.6:
        return hexc(WHITE) if n[2] < -0.5 else hexc(CREAM)
    # muzzle (z -12 .. -11)
    if z < -11 + 1e-3 and ax < 1.51 and y < 9.01:
        if n[2] < -0.5:
            row, col = 3 - (_t(y) - 14), _t(x + 1.5)
            return hexc(CODES[MUZZLE[row][col]])
        if n[1] > 0.5:
            return hexc(NOSE) if ax < 0.5 and z < -11.5 else hexc(COAT)
        return hexc(COAT) if y > 8.5 else hexc(CREAM)       # muzzle sides: whisker pads
    # cheeks (x +-3 band, y 7.5 .. 9.5, z -10.5 .. -8.5)
    if ax > 2.51:
        if n[1] > 0.5:
            return hexc(COAT)
        ty = _t(y)
        if ty == 18:
            return hexc(COAT)
        if ty == 17:
            return hexc(SPOT)                       # lower cheek stripe
        return hexc(CREAM)
    if n[2] < -0.5 and z < -10.9:                   # skull front: the face
        row, col = 7 - (_t(y) - 14), min(9, _t(x + 2.5))
        ch = FACE[row][col]
        return hexc(CODES[ch]) if ch != "." else hexc(CREAM)
    if n[1] > 0.5:                                  # top: forehead stripes running back to the nape
        if _t(x) in (-2, 1) and z < -7.6:
            return hexc(SPOT)
        return hexc(COAT_HI)
    if n[2] > 0.5:                                  # back of the head
        return hexc(SPOT) if _t(x) in (-2, 1) and y > 8.5 else hexc(COAT)
    # skull sides
    ty, tz = _t(y), _t(z)
    if ty == 19 and tz <= -19:
        return hexc(SPOT)                           # upper cheek stripe from the outer eye corner
    if ty == 20 and tz == -16:
        return hexc(SPOT)
    if y < 7.5:
        return hexc(CREAM)
    return hexc(COAT_HI) if y > 10.5 else hexc(COAT)


def _ear(x, y, z, n):
    ax = abs(x)
    tx = _t(ax)                                     # 1 .. 4 from the skull centre outwards
    tip = y > 12
    if n[2] < -0.5:                                 # front: pink inner ear with cream fur
        if tip:
            return hexc(EAR_DK) if y > 12.5 and tx == 4 else (hexc(EAR_IN) if tx == 3 and y < 12.5 else hexc(COAT_LO))
        if tx in (2, 3):
            return hexc(EAR_IN) if y > 11.5 else hexc(CREAM)
        return hexc(COAT) if tx == 1 else hexc(COAT_LO)
    if n[2] > 0.5:                                  # back: dark with the white ocelot ear spot
        return hexc(WHITE) if (not tip and tx in (2, 3)) else hexc(EAR_DK)
    if n[1] > 0.5:
        return hexc(EAR_DK) if tip else hexc(COAT_LO)
    return hexc(EAR_DK) if tip else hexc(COAT_LO)


def _leg(bone, x, y, z, n):
    left = x > 0
    outer = (n[0] > 0.5) if left else (n[0] < -0.5)
    inner = (n[0] < -0.5) if left else (n[0] > 0.5)
    paw = y < 0.9 + 1e-3 if bone.startswith("leg_front") else y < 1.0 + 1e-3
    if n[1] < -0.5:
        return hexc(PAD)                            # paw pads
    if paw:
        if n[1] > 0.5:
            return hexc(COAT_HI)
        if y > 0.4:
            return hexc(COAT)
        if n[2] < -0.5 and _t(abs(x)) == 2:         # toe gap on the front of the paw
            return hexc(COAT_SH)
        return hexc(CREAM)
    if outer:
        key = "leg_front" if bone.startswith("leg_front") else "leg_back"
        spot = _stamp(LEG_SPOTS[key], _t(z), _t(y))
        if spot:
            return spot
    if inner:
        if bone.startswith("leg_front") and 5.5 < y < 6.5:
            return hexc(SPOT)                       # the dark bar inside the fore leg
        return hexc(CREAM)
    if n[2] > 0.5:
        return hexc(COAT_LO)                        # back of the leg in shadow
    if n[1] > 0.5:
        return hexc(COAT_HI)
    return hexc(COAT)


def _tail(bone, x, y, z, n):
    k = 9 - y if bone == "tail" else 8 + (1 - y)    # length from the tail root: 0 .. 16
    under = n[2] < -0.5                             # the local -Z face is the underside at rest
    if k > 15.0:
        return hexc(SPOT)                           # dark tip
    if any(a <= k < a + 0.5 for a in (6.0, 9.0, 11.5, 13.5)):
        return hexc(SPOT) if not under else hexc(COAT_SH)   # rings, open below
    if bone == "tail" and n[2] > 0.5 and any(a <= k < a + 0.5 for a in (2.0, 4.0)):
        return hexc(SPOT)                           # two small dots on top of the base
    if under:
        return hexc(CREAM_SH)
    return hexc(COAT_HI) if n[2] > 0.5 else hexc(COAT)


def _paint(bone: str, p, n):
    x, y, z = p
    if bone == "body":
        return _body(x, y, z, n)
    if bone == "head":
        return _head(x, y, z, n)
    if bone.startswith("ear_"):
        return _ear(x, y, z, n)
    if bone.startswith("leg_"):
        return _leg(bone, x, y, z, n)
    if bone.startswith("tail"):
        return _tail(bone, x, y, z, n)
    return None


# ---------------------------------------------------------------- animation helpers
ANIM_BONES = ("root", "body", "head", "ear_left", "ear_right", "leg_front_left", "leg_front_right",
              "leg_back_left", "leg_back_right", "leg_front_left_lower", "leg_front_right_lower",
              "leg_back_left_lower", "leg_back_right_lower", "tail", "tail_2", "tail_3")
LEGS = ("leg_front_left", "leg_front_right", "leg_back_left", "leg_back_right")
LOWER = {f"{b}_lower": b for b in LEGS}       # forearm / shank -> its upper leg
ZERO = [0.0, 0.0, 0.0]


def _ease(a: float) -> float:
    return 0.5 - 0.5 * math.cos(math.pi * min(max(a, 0.0), 1.0))


def _add(*vs):
    return [sum(v[i] for v in vs) for i in range(3)]


def _default(bone: str, ch: str):
    return list(REST.get(bone, ZERO)) if ch == "rot" else list(ZERO)


def pose(**bones_):
    """Pose = {bone: {"rot": [...], "pos": [...]}}; keyword values are (rot,) or (rot, pos)."""
    out = {}
    for b, v in bones_.items():
        out[b] = {"rot": list(v[0])}
        if len(v) > 1:
            out[b]["pos"] = list(v[1])
    return out


def _merge(*poses):
    out: dict = {}
    for p in poses:
        for b, chans in p.items():
            out.setdefault(b, {}).update(chans)
    return out


def _timeline(keys):
    """keys = [(t, pose)], sorted: eased (ease-in-out) interpolation per bone and channel."""
    def f(bone, ch, t):
        def val(p):
            return p.get(bone, {}).get(ch, _default(bone, ch))
        if t <= keys[0][0]:
            return val(keys[0][1])
        for (t0, p0), (t1, p1) in zip(keys, keys[1:]):
            if t <= t1:
                a = _ease((t - t0) / (t1 - t0)) if t1 > t0 else 1.0
                v0, v1 = val(p0), val(p1)
                return [v0[i] + (v1[i] - v0[i]) * a for i in range(3)]
        return val(keys[-1][1])
    return f


def _bake(length: float, fn, fps: int = 20, bones_=ANIM_BONES) -> dict:
    """Sample fn(bone, ch, t) -> vec into rotation/position keyframes for every bone and channel."""
    steps = max(2, round(length * fps))
    out: dict = {}
    for b in bones_:
        for ch, key in (("rot", "rotation"), ("pos", "position")):
            pts = {round(length * i / steps, 4): fn(b, ch, length * i / steps) for i in range(steps + 1)}
            # every channel is keyed, even at rest: an action clip then fully replaces the
            # locomotion pose underneath (no sitting body left under a paw swat)
            out.setdefault(b, {})[key] = kf(pts)
    return out


def _bump(t: float, t0: float, dur: float) -> float:
    """0 -> 1 -> 0 over [t0, t0 + dur] (a twitch / flick)."""
    if t < t0 or t > t0 + dur:
        return 0.0
    return math.sin(math.pi * (t - t0) / dur)


def _sin(t: float, period: float, phase: float = 0.0) -> float:
    return math.sin(2 * math.pi * (t / period + phase))


# ---------------------------------------------------------------- key poses
STAND = pose(ear_left=([6, 0, 0],), ear_right=([6, 0, 0],),
             tail=([58, 0, 0],), tail_2=([52, 0, 0],), tail_3=([38, 0, 0],))   # tail curves up into a J
# vanilla CatModel sitting pose (body PI/4 and offsets), legs kept on the ground, tail curled round
SIT = pose(
    body=([-45, 0, 0], [0, 4, 5]),
    head=([0, 0, 0], [0, 3.3, 1]),
    leg_front_left=([-8, 0, 0], [0, 0, -2]), leg_front_right=([-8, 0, 0], [0, 0, -2]),
    leg_front_left_lower=([8, 0, 0],), leg_front_right_lower=([8, 0, 0],),
    # haunches angled forward beside the rump, shank upright, hind paws flat under the knees
    leg_back_left=([-60, 0, 0], [0, -2, -3]), leg_back_right=([-60, 0, 0], [0, -2, -3]),
    leg_back_left_lower=([60, 0, 0],), leg_back_right_lower=([60, 0, 0],),
    tail=([92, 25, 0], [0, -8, -2]), tail_2=([0, 45, 0],), tail_3=([0, 45, 0],),
    ear_left=([6, 0, 0],), ear_right=([6, 0, 0],),
)
LOOK_L = pose(head=([-4, 32, 0], [0, 3.3, 1]))
LOOK_R = pose(head=([-2, -30, -10], [0, 3.3, 1]))                       # curious head tilt
GROOM = pose(leg_front_left=([-20, 0, -8], [0, 0, -2]), leg_front_left_lower=([-115, 0, 0],),
             head=([44, 10, 8], [0, 3.3, 1]),
             ear_left=([-8, 0, 0],), ear_right=([-8, 0, 0],))


def _idle():
    L = 12.0
    sit_look_l, sit_look_r, sit_groom = _merge(SIT, LOOK_L), _merge(SIT, LOOK_R), _merge(SIT, GROOM)
    base = _timeline([(0.0, STAND), (0.9, STAND), (1.7, SIT), (2.3, SIT), (2.8, sit_look_l), (3.6, sit_look_l),
                      (4.1, SIT), (4.6, sit_groom), (6.2, sit_groom), (6.7, SIT), (7.1, sit_look_r),
                      (8.0, sit_look_r), (8.5, SIT), (9.4, STAND), (L, STAND)])
    sitting = _timeline([(0.0, {"w": {"rot": ZERO}}), (0.9, {"w": {"rot": ZERO}}), (1.7, {"w": {"rot": [1, 0, 0]}}),
                         (8.5, {"w": {"rot": [1, 0, 0]}}), (9.4, {"w": {"rot": ZERO}}), (L, {"w": {"rot": ZERO}})])

    def fn(b, ch, t):
        v = base(b, ch, t)
        if ch != "rot":
            return v
        s = sitting("w", "rot", t)[0]          # 0 standing .. 1 sitting
        stand = 1.0 - s
        if b == "head":
            # licking: small quick nods while the paw is up; standing: a slow look round
            lick = 5 * _sin(t, 0.4) * _ease((t - 4.6) / 0.3) * _ease((6.2 - t) / 0.3)
            v = _add(v, [lick + 2 * stand * _sin(t, 6), 14 * stand * _bump(t, 9.6, 2.4), 0])
        elif b == "ear_left":
            v = _add(v, [-30 * _bump(t, 3.2, 0.22) - 30 * _bump(t, 10.6, 0.22), 0, 12 * _bump(t, 3.2, 0.22)])
        elif b == "ear_right":
            v = _add(v, [-30 * _bump(t, 7.6, 0.22) - 30 * _bump(t, 11.2, 0.22), 0, -12 * _bump(t, 7.6, 0.22)])
        elif b == "tail":
            v = _add(v, [0, 6 * stand * _sin(t, 4.0), 0])
        elif b == "tail_2":
            v = _add(v, [0, -12 * stand * _sin(t, 4.0, 0.15), 0])        # slow S-curve while standing
        elif b == "tail_3":
            flick = _bump(t, 3.0, 0.5) + _bump(t, 5.4, 0.5) + _bump(t, 7.4, 0.5)
            v = _add(v, [-25 * s * flick, 16 * stand * _sin(t, 4.0, 0.3), 0])
        elif b == "leg_front_left":
            v = _add(v, [-4 * _sin(t, 0.4) * _ease((t - 4.6) / 0.3) * _ease((6.2 - t) / 0.3), 0, 0])
        elif b == "body":
            v = _add(v, [0.6 * _sin(t, 3.0), 0, 0])                       # breathing
        return v
    return clip(L, _bake(L, fn, fps=15), loop=True)


def _trot(t: float, period: float, amp: float, offset: float) -> float:
    """Vanilla leg swing cos(limbSwing * 0.6662 + offset) * amount; offset as phase 0..1."""
    return amp * math.cos(2 * math.pi * (t / period + offset))


TROT = {"leg_back_left": 0.0, "leg_front_right": 0.0, "leg_back_right": 0.5, "leg_front_left": 0.5}


def _walk():
    W, step = 1.6, 0.8                      # two strides per loop

    def fn(b, ch, t):
        ph = t / step
        if ch == "pos":
            if b == "body":
                return [0, 0.25 * abs(math.sin(2 * math.pi * ph)), 0]
            return list(ZERO)
        if b in TROT:
            return [_trot(t, step, 30, TROT[b]), 0, 0]
        if b in LOWER:                      # paw stays flat in the stance, wrist / hock fold in the swing
            th = 2 * math.pi * (t / step + TROT[LOWER[b]])
            flex = 45 if "front" in b else 35
            return [-0.5 * 30 * math.cos(th) + flex * max(0.0, math.sin(th)), 0, 0]
        if b == "head":
            return [-3 + 1.5 * math.sin(4 * math.pi * ph), 4 * _sin(t, W), 0]
        if b in ("ear_left", "ear_right"):
            return [8, 0, 0]
        # tail raised with a hooked tip; a sway travels down the tail
        if b == "tail":
            return [102 + 3 * math.sin(4 * math.pi * ph), 6 * _sin(t, W), 0]
        if b == "tail_2":
            return [28, 10 * _sin(t, W, -0.12), 0]
        if b == "tail_3":
            return [-38 + 6 * math.sin(4 * math.pi * ph + 1.0), 14 * _sin(t, W, -0.25), 0]
        return _default(b, ch)
    return clip(W, _bake(W, fn), loop=True)


# low stalk: body 1 px and head 2.5 px down (vanilla crouch is 1 / 2); legs splayed so paws stay down
# 5 cos(a) + 5 cos(a + b) = 9 (fore) and 4 cos(a) + 3 cos(a + b) = 6 (hind): the paws stay down
SNEAK_FRONT, SNEAK_FRONT_LO = 30.0, -50.0   # shoulders high, elbows back, forearms forward
SNEAK_BACK, SNEAK_BACK_LO = -35.0, 60.0     # knees forward, hocks back


def _sneak():
    S, step = 2.0, 1.0

    def fn(b, ch, t):
        ph = t / step
        if ch == "pos":
            if b == "body":
                return [0, -1, 0]
            if b == "head":
                return [0, -2.5, -0.5]
            if b in LEGS:
                return [0, -1, 0]
            if b == "tail":
                return [0, -1, 0]
            return list(ZERO)
        if b in TROT:
            base = SNEAK_FRONT if "front" in b else SNEAK_BACK
            return [base + _trot(t, step, 12, TROT[b]), 0, 0]
        if b in LOWER:
            base = SNEAK_FRONT_LO if "front" in b else SNEAK_BACK_LO
            th = 2 * math.pi * (t / step + TROT[LOWER[b]])
            return [base + 20 * max(0.0, math.sin(th)), 0, 0]
        if b == "body":
            return [0, 0, 1.5 * math.sin(2 * math.pi * ph)]
        if b == "head":
            return [-8, 3 * _sin(t, S), 0]           # chin level, eyes locked forward
        if b in ("ear_left", "ear_right"):
            return [-50, 0, 0]                        # flattened
        if b == "tail":
            return [72, 3 * _sin(t, S), 0]
        if b == "tail_2":
            return [14, 0, 0]
        if b == "tail_3":
            flick = _bump(t, 0.5, 0.25) - _bump(t, 0.75, 0.25) + _bump(t, 1.5, 0.25) - _bump(t, 1.75, 0.25)
            return [8, 28 * flick, 0]                 # the hunter's twitching tail tip
        return _default(b, ch)
    return clip(S, _bake(S, fn), loop=True)


# half-bound: the fore pair and the hind pair land almost together
BOUND = {"leg_front_left": 0.0, "leg_front_right": 0.07, "leg_back_left": 0.5, "leg_back_right": 0.57}


def _run():
    R, stride = 0.9, 0.45                   # two bounds per loop

    def fn(b, ch, t):
        ph = t / stride
        ext = -math.cos(2 * math.pi * ph)   # +1 stretched (flight), -1 gathered
        if ch == "pos":
            if b == "root":
                return [0, 0.5 + 0.7 * ext, 0]
            return list(ZERO)
        if b in BOUND:
            return [_trot(t, stride, 52, BOUND[b]), 0, 0]      # fore paws reach when the body is highest
        if b in LOWER:
            th = 2 * math.pi * (t / stride + BOUND[LOWER[b]])
            flex = 60 if "front" in b else 50
            return [-0.3 * 52 * math.cos(th) + flex * max(0.0, math.sin(th)), 0, 0]
        if b == "root":
            return [4 * math.sin(2 * math.pi * ph), 0, 0]
        if b == "head":
            return [-4 - 4 * math.sin(2 * math.pi * ph), 0, 0]
        if b in ("ear_left", "ear_right"):
            return [-40, 0, 0]
        if b == "tail":
            return [92 + 5 * ext, 0, 0]
        if b == "tail_2":
            return [-4 + 10 * math.sin(2 * math.pi * ph - 1.0), 0, 0]
        if b == "tail_3":
            return [-6 + 14 * math.sin(2 * math.pi * ph - 2.0), 0, 0]
        return _default(b, ch)
    return clip(R, _bake(R, fn), loop=True)


def _attack():
    A = 0.55
    keys = [
        (0.0, STAND),
        (0.08, pose(root=([0, 0, 0], [0, 0, 0.8]), head=([-10, 0, 0],), ear_left=([-50, 0, 0],),
                    ear_right=([-50, 0, 0],), leg_front_left=([-100, 0, -8],), leg_front_left_lower=([30, 0, 0],),
                    body=([-4, 0, 0],))),
        (0.16, pose(root=([0, 0, 0], [0, 0, -1.2]), head=([10, 8, 0],), ear_left=([-50, 0, 0],),
                    ear_right=([-50, 0, 0],), leg_front_left=([-18, 0, 14],), leg_front_right=([-60, 0, 6],),
                    body=([2, 0, 0],))),
        (0.26, pose(root=([0, 0, 0], [0, 0, -1.0]), head=([-6, 0, 0],), ear_left=([-50, 0, 0],),
                    ear_right=([-50, 0, 0],), leg_front_left=([-30, 0, 0],), leg_front_right=([-100, 0, 8],),
                    leg_front_right_lower=([30, 0, 0],),
                    body=([-3, 0, 0],))),
        (0.36, pose(root=([0, 0, 0], [0, 0, -1.6]), head=([10, -8, 0],), ear_left=([-50, 0, 0],),
                    ear_right=([-50, 0, 0],), leg_front_left=([-6, 0, 0],), leg_front_right=([-18, 0, -14],),
                    body=([2, 0, 0],))),
        (0.44, pose(root=([0, 0, 0], [0, 0, -0.8]), head=([4, 0, 0],), ear_left=([-20, 0, 0],),
                    ear_right=([-20, 0, 0],), leg_front_right=([6, 0, 0],))),
        (A, STAND),
    ]
    base = _timeline(keys)

    def fn(b, ch, t):
        v = base(b, ch, t)
        if b == "tail_3" and ch == "rot":
            v = _add(v, [0, 20 * _bump(t, 0.05, 0.45), 0])
        return v
    return clip(A, _bake(A, fn, fps=40))


def _pounce():
    P = 1.0
    crouch = pose(body=([0, 0, 0], [0, -1, 0]), head=([-8, 0, 0], [0, -2.5, -0.5]),
                  ear_left=([-45, 0, 0],), ear_right=([-45, 0, 0],),
                  leg_front_left=([SNEAK_FRONT, 0, 0], [0, -1, 0]), leg_front_right=([SNEAK_FRONT, 0, 0], [0, -1, 0]),
                  leg_back_left=([SNEAK_BACK, 0, 0], [0, -1, 0]), leg_back_right=([SNEAK_BACK, 0, 0], [0, -1, 0]),
                  leg_front_left_lower=([SNEAK_FRONT_LO, 0, 0],), leg_front_right_lower=([SNEAK_FRONT_LO, 0, 0],),
                  leg_back_left_lower=([SNEAK_BACK_LO, 0, 0],), leg_back_right_lower=([SNEAK_BACK_LO, 0, 0],),
                  tail=([84, 0, 0], [0, -1, 0]), tail_2=([4, 0, 0],), tail_3=([6, 0, 0],))
    leap = pose(root=([-16, 0, 0], [0, 6, -5]), body=([0, 0, 0],), head=([-8, 0, 0],),
                ear_left=([-55, 0, 0],), ear_right=([-55, 0, 0],),
                leg_front_left=([-80, 0, 0],), leg_front_right=([-74, 0, 0],),
                leg_back_left=([62, 0, 0],), leg_back_right=([56, 0, 0],),
                leg_front_left_lower=([-6, 0, 0],), leg_front_right_lower=([-4, 0, 0],),
                leg_back_left_lower=([18, 0, 0],), leg_back_right_lower=([18, 0, 0],),
                tail=([96, 0, 0],), tail_2=([-6, 0, 0],), tail_3=([-6, 0, 0],))
    fall = pose(root=([12, 0, 0], [0, 3, -8]), head=([6, 0, 0],),
                ear_left=([-45, 0, 0],), ear_right=([-45, 0, 0],),
                leg_front_left=([-30, 0, 0],), leg_front_right=([-26, 0, 0],),
                leg_back_left=([30, 0, 0],), leg_back_right=([26, 0, 0],),
                leg_front_left_lower=([10, 0, 0],), leg_front_right_lower=([10, 0, 0],),
                leg_back_left_lower=([-20, 0, 0],), leg_back_right_lower=([-20, 0, 0],),
                tail=([110, 0, 0],), tail_2=([10, 0, 0],), tail_3=([10, 0, 0],))
    land = pose(root=([2, 0, 0], [0, 0, -8]), body=([0, 0, 0], [0, -1, 0]), head=([10, 0, 0], [0, -1.5, 0]),
                ear_left=([-25, 0, 0],), ear_right=([-25, 0, 0],),
                leg_front_left=([-12, 0, 0],), leg_front_right=([-12, 0, 0],),
                leg_back_left=([-10, 0, 0],), leg_back_right=([-10, 0, 0],),
                leg_front_left_lower=([24, 0, 0],), leg_front_right_lower=([24, 0, 0],),
                leg_back_left_lower=([30, 0, 0],), leg_back_right_lower=([30, 0, 0],),
                tail=([88, 0, 0],), tail_2=([10, 0, 0],), tail_3=([10, 0, 0],))
    base = _timeline([(0.0, STAND), (0.12, crouch), (0.38, crouch), (0.42, _merge(crouch, pose(
        leg_back_left=([0, 0, 0], [0, -1, 0]), leg_back_right=([0, 0, 0], [0, -1, 0]),
        leg_back_left_lower=([20, 0, 0],), leg_back_right_lower=([20, 0, 0],)))),
        (0.54, leap), (0.68, fall), (0.78, land), (0.88, _merge(land, pose(root=([0, 0, 0], [0, 0, -6])))), (P, STAND)])

    def fn(b, ch, t):
        v = base(b, ch, t)
        wig = math.sin(2 * math.pi * (t - 0.14) / 0.12) * _ease((t - 0.14) / 0.04) * _ease((0.38 - t) / 0.04) \
            if 0.14 <= t <= 0.38 else 0.0
        if ch == "rot":
            if b == "body":
                v = _add(v, [0, 3 * wig, 0])                      # the butt-wiggle
            elif b in ("leg_back_left", "leg_back_right"):
                v = _add(v, [0, 0, 6 * wig])                      # hind paws tread with it
            elif b == "tail_3":
                v = _add(v, [0, 30 * wig, 0])                     # tail tip lashes
        return v
    return clip(P, _bake(P, fn, fps=40))


def _hurt():
    H = 0.3
    hit = pose(root=([-5, 8, 0],), ear_left=([-70, 0, 0],), ear_right=([-70, 0, 0],), head=([-8, 0, 0],),
               tail_2=([72, 0, 0],), tail_3=([50, 0, 0],))
    back = pose(root=([2, -4, 0],), ear_left=([-50, 0, 0],), ear_right=([-50, 0, 0],))
    return clip(H, _bake(H, _timeline([(0.0, STAND), (0.07, hit), (0.17, back), (H, STAND)]), fps=40))


def _death():
    d = death_topple("root", lift=2.2, roll=90, length=1.0)
    for bone in ANIM_BONES[1:]:          # key the standing pose so no sitting idle shows through
        rot = STAND.get(bone, {}).get("rot", _default(bone, "rot"))
        d["bones"][bone] = {"rotation": kf({0: rot, 1.0: rot}), "position": kf({0: ZERO, 1.0: ZERO})}
    d["bones"]["ear_left"] = {"rotation": kf({0: [0, 0, 0], 0.3: [-70, 0, 0], 1.0: [-70, 0, 0]})}
    d["bones"]["ear_right"] = {"rotation": kf({0: [0, 0, 0], 0.3: [-70, 0, 0], 1.0: [-70, 0, 0]})}
    return d


def clips() -> dict:
    return {"idle": _idle(), "walk": _walk(), "sneak": _sneak(), "run": _run(),
            "attack": _attack(), "pounce": _pounce(), "hurt": _hurt(), "death": _death()}


SPEC = {
    "name": "Living Ocelot", "name_de": "Lebendiger Ozelot", "faction": "Living",
    "summary": "Ein scheuer, neugieriger Dschungel-Ozelot im Vanilla-Stil: gelbbraunes Fell mit einfachen dunklen Flecken, wache grüne Augen, aufgestellte Katzenohren und ein langer Schwanz. Setzt sich hin und putzt sich, schleicht geduckt mit angelegten Ohren an, springt mit einem grossen Satz an und teilt schnelle Prankenhiebe aus.",
    "abilities": ["Anschleichen (geduckt)", "Sprint", "Sprungangriff (Pounce)", "Prankenhieb"],
    "sounds": [], "triggers": ["pounce"],
    "bones": bones, "clips": clips, "scale": 0.8, "bounds": (3, 2), "density": 2, "clips_absolute": True,
    "materials": [("*", surface_material(_paint))],
}
