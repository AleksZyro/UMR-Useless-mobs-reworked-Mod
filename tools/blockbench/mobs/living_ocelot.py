"""Living Ocelot (personality pass on the vanilla-plus rebuild, 29.11.2026).

Character: a shy, agile, curious jungle cat - a stealthy hunter that turns loyal once trusted.
The owner found the earlier busy rework tiring to look at, so this stays CALM and clean: the exact
vanilla 1.20.1 OcelotModel and ocelot.png (Modelle/References/vanilla_1.20.1) with only a few
readable character touches.

Model (faces -Z, model left = +X): the exact vanilla cuboids, sizes and pivots, converted to geo
(y_geo = 24 - y_vanilla; vanilla rotations map 1:1 onto geo degrees):
* body 4 x 6 x 16 lying (vanilla box rotated by 90 degrees, stored pre-rotated),
* head 5 x 4 x 5 with the 3 x 2 nose,
* front legs 2 x 10 x 2, hind legs 2 x 6 x 2 at the vanilla pivots,
* tail: the vanilla 1 x 1 x 8 base piece plus the vanilla end piece split into two 4 px links
  (tail_2, tail_3), so the tail can curl, flick and make an S-shape (same 16 px length, same rest
  line as vanilla, the last link hooks up a little like a relaxed cat tail).
Signature change: cat ears that point STRAIGHT UP (owner feedback): a 2 x 1 x 1 base with a 1 px
tip above the outer side, at the vanilla ear spot on the back of the skull. They are their own
bones, so they perk forward, twitch, and flatten back when sneaking, hunting or hurt.

Texture: vanilla texel density everywhere (1 texel per model pixel). Every coat pixel is sampled
1:1 from vanilla ocelot.png (yellow-tan coat, simple brown spots, cream belly stripe). Calm touches:
taller green eyes (2 px, alert), a dark cheek stripe from the outer eye corner and a cream chin as
a subtle face mask, the cream belly kept light (other undersides one tone darker), ear backs dark
with the ocelot's pale ear spot and a cream inner ear, two dark tail rings and a dark tail tip,
dark paw pads.

Clips: idle (stands, sits down like the vanilla cat, looks round with a curious head tilt, licks
a fore paw, tail curled around the feet with a tip flick, ear twitches, stands up again), walk
(vanilla trot, tail raised with a hooked tip and a travelling sway), sneak (low stalk: body and
head down, legs splayed so the paws stay on the ground, ears flat, low tail with a twitching tip),
run (bounding half-bound sprint, ears back, tail streaming), attack (quick left-right paw swat),
pounce (crouch with butt-wiggle and tail-tip lashing, big leap with the fore paws reaching, land
and absorb), hurt (ears flatten, flinch), death.
"""
from __future__ import annotations

import math

from surface import VanillaModel, VanillaPart, hexc, surface_material
from umr_mob import Bone, box, clip, death_topple, kf, to_geo_hd

TAIL_REST = 51.57                     # vanilla tail1.xRot = 0.9 rad
TAIL2_REST = 99.0 - TAIL_REST         # vanilla tail2.xRot = 1.7279 rad (absolute), chained to tail
TAIL3_REST = 20.0                     # relaxed hook of the last link
REST = {"tail": [TAIL_REST, 0, 0], "tail_2": [TAIL2_REST, 0, 0], "tail_3": [TAIL3_REST, 0, 0]}
# clips state full poses (clips_absolute): the build subtracts the rest rotations


# ---------------------------------------------------------------- model (exact vanilla cuboids)
def bones() -> list[Bone]:
    return [
        Bone("root", None, (0, 0, 0)),
        Bone("body", "root", (0, 12, -10), cubes=[box(-2, 4, -7, 4, 6, 16)]),
        Bone("head", "root", (0, 9, -9), cubes=[box(-2.5, 7, -12, 5, 4, 5),      # skull
                                                 box(-1.5, 7, -13, 3, 2, 1)]),   # nose (front of vanilla's 3x2x2)
        # upright cat ears on the back half of the skull: 2 px base, 1 px tip over the outer side
        Bone("ear_left", "head", (1.5, 11, -8.5), cubes=[box(0.5, 11, -9, 2, 1, 1), box(1.5, 12, -9, 1, 1, 1)]),
        Bone("ear_right", "head", (-1.5, 11, -8.5), cubes=[box(-2.5, 11, -9, 2, 1, 1), box(-2.5, 12, -9, 1, 1, 1)]),
        Bone("leg_front_left", "root", (1.2, 9.9, -5), cubes=[box(0.2, -0.1, -5, 2, 10, 2)]),
        Bone("leg_front_right", "root", (-1.2, 9.9, -5), cubes=[box(-2.2, -0.1, -5, 2, 10, 2)]),
        Bone("leg_back_left", "root", (1.1, 6, 5), cubes=[box(0.1, 0, 6, 2, 6, 2)]),
        Bone("leg_back_right", "root", (-1.1, 6, 5), cubes=[box(-2.1, 0, 6, 2, 6, 2)]),
        Bone("tail", "root", (0, 9, 8), rotation=tuple(REST["tail"]), cubes=[box(-0.5, 1, 8, 1, 8, 1)]),
        Bone("tail_2", "tail", (0, 1, 8), rotation=tuple(REST["tail_2"]), cubes=[box(-0.5, -3, 8, 1, 4, 1)]),
        Bone("tail_3", "tail_2", (0, -3, 8), rotation=tuple(REST["tail_3"]), cubes=[box(-0.5, -7, 8, 1, 4, 1)]),
    ]


def _post_geo(geo: dict) -> None:
    """Per-face UVs at vanilla texel density (1 texel per model pixel) everywhere."""
    desc = geo["minecraft:geometry"][0]["description"]
    hd = to_geo_hd(bones(), desc["identifier"], density=1,
                   bounds=(desc["visible_bounds_width"], desc["visible_bounds_height"]), sizes=(64, 128, 256))
    geo.clear()
    geo.update(hd)


# ---------------------------------------------------------------- texture: vanilla ocelot.png 1:1
# OcelotModel.createBodyMesh (texOffs, addBox, pivot, rotation); pivots of the cubes that are stored
# unrotated in geo (tail pieces) are given where the geo cube sits (y_vanilla = 24 - y_geo).
_HALF_PI = math.pi / 2
_TAIL_END = VanillaPart("tail_2", (4, 15), (-0.5, 0, 0, 1, 8, 1), (0, 23, 8))
_PARTS = {
    "head": [VanillaPart("head", (0, 0), (-2.5, -2, -3, 5, 4, 5), (0, 15, -9)),
             VanillaPart("nose", (0, 24), (-1.5, 0, -4, 3, 2, 2), (0, 15, -9))],
    "body": [VanillaPart("body", (20, 0), (-2, 3, -8, 4, 16, 6), (0, 12, -10), (_HALF_PI, 0, 0))],
    "tail": [VanillaPart("tail", (0, 15), (-0.5, 0, 0, 1, 8, 1), (0, 15, 8))],
    "tail_2": [_TAIL_END],
    "tail_3": [_TAIL_END],
    "leg_front_left": [VanillaPart("leg_front_left", (40, 0), (-1, 0, 0, 2, 10, 2), (1.2, 14.1, -5))],
    "leg_front_right": [VanillaPart("leg_front_right", (40, 0), (-1, 0, 0, 2, 10, 2), (-1.2, 14.1, -5))],
    "leg_back_left": [VanillaPart("leg_back_left", (8, 13), (-1, 0, 1, 2, 6, 2), (1.1, 18, 5))],
    "leg_back_right": [VanillaPart("leg_back_right", (8, 13), (-1, 0, 1, 2, 6, 2), (-1.1, 18, 5))],
}
_MODELS = {bone: VanillaModel("ocelot.png", parts, tolerance=0.7) for bone, parts in _PARTS.items()}

# all from the vanilla ocelot palette (or one tone off it)
VANILLA_SPOT = (0x8E, 0x55, 0x2A)
SPOT = "#784622"       # the vanilla spot brown, one tone deeper so the spots read crisply (and the gate passes)
SPOT_DK = "#6b4220"    # tail rings / tip, ear backs
PAD = "#5a3a22"        # paw pads
COAT = "#f0cb74"       # vanilla coat tones
COAT_DK = "#db9e55"
CREAM = "#f6e3aa"      # vanilla cream (belly, inner ear, chin)
EYE = "#1f6f32"        # vanilla eye green
EYE_HI = "#2f8a44"     # upper eye pixel, one tone lighter
CHEEK = "#b5874b"      # vanilla brow brown, used for the cheek stripe
SHADE = 0.86           # undersides one tone darker (light from above)


def _darker(c, k=SHADE):
    return (int(c[0] * k), int(c[1] * k), int(c[2] * k), c[3])


def _ear(x: float, y: float, n) -> tuple:
    inner = abs(x) < 1.5           # the half of the base next to the skull centre
    tip = y > 12
    if n[2] > 0.5:                 # back: dark, with the ocelot's pale ear spot on the base
        return hexc(CREAM) if (inner and not tip) else hexc(SPOT_DK)
    if n[2] < -0.5:                # front: cream inner ear, coat rim
        return hexc(COAT_DK) if tip else (hexc(CREAM) if inner else hexc(COAT))
    if n[1] > 0.5:
        return hexc(SPOT_DK) if tip else hexc(COAT)
    return hexc(COAT_DK)


def _face(x: float, y: float, z: float, n, col):
    """Head front: taller eyes, cheek stripe and cream chin (a subtle mask)."""
    if n[2] > -0.5:
        return col
    ax = abs(x)
    if z < -12.5:                                    # nose front: cream chin under the nose pixel
        return hexc(CREAM) if y < 8 else col
    if 10 < y and 0.5 < ax < 1.5:
        return hexc(EYE_HI)                          # upper eye pixel (vanilla eye sits below)
    if 8 < y < 9 and ax > 1.5:
        return hexc(CHEEK)                           # dark stripe from the outer eye corner
    if y < 8 and ax > 1.5:
        return hexc(CREAM)
    return col


def _paint(bone: str, p, n):
    x, y, z = p
    if bone.startswith("ear_"):
        return _ear(x, y, n)
    col = _MODELS[bone].sample(p, n) if bone in _MODELS else None
    if col is None:
        return None
    if col[:3] == VANILLA_SPOT:
        col = hexc(SPOT)
    if bone in ("tail", "tail_2", "tail_3"):
        # length from the tail root: tail y 9 -> 1 (0..8), tail_2 y 1 -> -3 (8..12), tail_3 y -3 -> -7 (12..16)
        k = 9 - y if bone == "tail" else 8 + (1 - y)
        if k > 14.0 or 9.0 < k < 10.0 or 12.0 < k < 13.0:
            return hexc(SPOT_DK)        # two rings and the dark tip
        return _darker(col) if n[1] < 0 else col
    if bone == "head":
        col = _face(x, y, z, n, col)
    if bone.startswith("leg_") and n[1] < 0:
        return hexc(PAD)                # paw pads
    if bone == "body" and n[1] < 0:
        return col                      # the light vanilla belly stays light
    if n[1] < 0:
        return _darker(col)
    return col


# ---------------------------------------------------------------- animation helpers
ANIM_BONES = ("root", "body", "head", "ear_left", "ear_right", "leg_front_left", "leg_front_right",
              "leg_back_left", "leg_back_right", "tail", "tail_2", "tail_3")
LEGS = ("leg_front_left", "leg_front_right", "leg_back_left", "leg_back_right")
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
    leg_back_left=([-90, 0, 0], [0, -3, -4]), leg_back_right=([-90, 0, 0], [0, -3, -4]),
    tail=([92, 25, 0], [0, -8, -2]), tail_2=([0, 45, 0],), tail_3=([0, 45, 0],),
    ear_left=([6, 0, 0],), ear_right=([6, 0, 0],),
)
LOOK_L = pose(head=([-4, 32, 0], [0, 3.3, 1]))
LOOK_R = pose(head=([-2, -30, -10], [0, 3.3, 1]))                       # curious head tilt
GROOM = pose(leg_front_left=([-46, 0, -8], [0, 0, -2]), head=([44, 10, 8], [0, 3.3, 1]),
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
SNEAK_FRONT = 26.0                          # acos(9 / 10): paws under the chest, shoulders high
SNEAK_BACK = 34.0                           # acos(5 / 6): hind paws back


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
                    ear_right=([-50, 0, 0],), leg_front_left=([-100, 0, -8],), body=([-4, 0, 0],))),
        (0.16, pose(root=([0, 0, 0], [0, 0, -1.2]), head=([10, 8, 0],), ear_left=([-50, 0, 0],),
                    ear_right=([-50, 0, 0],), leg_front_left=([-18, 0, 14],), leg_front_right=([-60, 0, 6],),
                    body=([2, 0, 0],))),
        (0.26, pose(root=([0, 0, 0], [0, 0, -1.0]), head=([-6, 0, 0],), ear_left=([-50, 0, 0],),
                    ear_right=([-50, 0, 0],), leg_front_left=([-30, 0, 0],), leg_front_right=([-100, 0, 8],),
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
                  tail=([84, 0, 0], [0, -1, 0]), tail_2=([4, 0, 0],), tail_3=([6, 0, 0],))
    leap = pose(root=([-16, 0, 0], [0, 6, -5]), body=([0, 0, 0],), head=([-8, 0, 0],),
                ear_left=([-55, 0, 0],), ear_right=([-55, 0, 0],),
                leg_front_left=([-80, 0, 0],), leg_front_right=([-74, 0, 0],),
                leg_back_left=([62, 0, 0],), leg_back_right=([56, 0, 0],),
                tail=([96, 0, 0],), tail_2=([-6, 0, 0],), tail_3=([-6, 0, 0],))
    fall = pose(root=([12, 0, 0], [0, 3, -8]), head=([6, 0, 0],),
                ear_left=([-45, 0, 0],), ear_right=([-45, 0, 0],),
                leg_front_left=([-30, 0, 0],), leg_front_right=([-26, 0, 0],),
                leg_back_left=([30, 0, 0],), leg_back_right=([26, 0, 0],),
                tail=([110, 0, 0],), tail_2=([10, 0, 0],), tail_3=([10, 0, 0],))
    land = pose(root=([2, 0, 0], [0, 0, -8]), body=([0, 0, 0], [0, -1, 0]), head=([10, 0, 0], [0, -1.5, 0]),
                ear_left=([-25, 0, 0],), ear_right=([-25, 0, 0],),
                leg_front_left=([-12, 0, 0],), leg_front_right=([-12, 0, 0],),
                leg_back_left=([14, 0, 0],), leg_back_right=([14, 0, 0],),
                tail=([88, 0, 0],), tail_2=([10, 0, 0],), tail_3=([10, 0, 0],))
    base = _timeline([(0.0, STAND), (0.12, crouch), (0.38, crouch), (0.42, _merge(crouch, pose(
        leg_back_left=([20, 0, 0], [0, -1, 0]), leg_back_right=([20, 0, 0], [0, -1, 0])))),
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
    "bones": bones, "clips": clips, "scale": 0.8, "bounds": (3, 2), "density": 1, "clips_absolute": True,
    "post_geo": _post_geo,
    "materials": [("*", surface_material(_paint))],
}
