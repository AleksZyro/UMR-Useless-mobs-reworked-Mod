"""Living Bat (V3, reworked 28.11.2026): a real microbat (common pipistrelle / brown long-eared
look) in the vanilla bat's browns, painted as clean pixel art at 1 texel per model pixel (2 for
the face and the inner ears only).

Build (faces -Z, left = +X): a compact furred body that tapers into a narrower rump, a thick
neck ruff the head sinks into, a short-snouted head (nose pad, jaw that opens), tall ears that
splay outwards in a V (owner-approved rest rotation (0, 0, 18)) with a pale pink-brown inner
side, folds and a tragus. The wing has the real skeleton: upper arm stepping into the forearm at
the elbow, the thumb claw at the wrist, the third finger along the leading edge and the fourth and
fifth finger painted radiating from the wrist across the membrane; the membrane is thin and dark,
paler near the body and underneath, and its trailing edge is scalloped between the finger tips and
runs back to the ankle. A tail membrane with the tail vertebrae spans the legs; the feet carry
pale claws.
Motion after real bats: the downstroke sweeps the fully spread wing down and forward; on the
upstroke the hand wing flexes at the wrist and trails, so the wing rises half folded. The head is
kept steady (echolocation). Hover: body tilted up, stroke flatter. Roost: hanging head down by the
feet with both wings wrapped round the body, head raised to look out. Bite: brake with the wings,
lunge, jaw snaps.
Hitbox 0.90 x 0.65.
"""
from __future__ import annotations

import copy
import math

from surface import hexc, surface_material
from umr_mob import Bone, box, clip, cycle, kf, mirror, to_geo_hd
from mobs._slime import track as _track

# ---------------------------------------------------------------- palette
# fur ramp dark -> light, the vanilla bat.png browns, warmed a little (pipistrelle), paler grey-tan belly
FUR = ["#201808", "#2e2010", "#3a2a16", "#47331d", "#544028", "#614f36", "#6e5e44", "#807052"]
# membrane: thin dark skin, paler near the body and underneath; the rim is darkest
MEM_TOP = ["#3e2e22", "#31241a", "#271c13", "#1a120b"]      # near body, middle, outer, trailing rim
MEM_UNDER = ["#54402e", "#463526", "#3a2b1f", "#261a10"]
BONE_TOP, BONE_UNDER, BONE_SIDE, KNUCKLE = "#4a3828", "#5c4834", "#3a2a1e", "#523f2d"
SKIN, SKIN_DARK = "#33241a", "#24180f"                       # bare muzzle, ear backs, shins
EAR_IN, EAR_IN_LIT, EAR_FOLD, TRAGUS, EAR_HOLE = "#946456", "#a8786a", "#6c463c", "#bc9282", "#3a201a"
EYE, GLINT, NOSE, LIP, MOUTH, TOOTH = "#0d0806", "#f6f2e8", "#0e0805", "#1c110b", "#5e2826", "#efe8dc"
CLAW, CLAW_TIP = "#1a110a", "#66563f"
FANG = "#d6ccb9"  # the tiny front fangs, a shade below the eye glint so the eyes stay the brightest point

MEMBRANE_Y = 10.25  # the wing plane runs through the arm bones, just above the legs (no z-fight)


def bones() -> list[Bone]:
    b = [Bone("root", None, (0, 9, 0)),
         Bone("body", "root", (0, 9, 0), cubes=[box(-2, 7, -3, 4, 4, 4),          # chest and belly
                                                box(-1.5, 7.5, 1, 3, 3, 2),       # narrower rump
                                                box(-2.5, 6.5, -3.5, 5, 5, 2)]),  # thick neck ruff
         Bone("head", "body", (0, 10, -3), cubes=[box(-2, 8, -7, 4, 4, 4),
                                                 box(-1.5, 12, -6, 3, 1, 3)]),  # narrower crown: rounds the skull
         Bone("snout", "head", (0, 9.5, -7), cubes=[box(-1, 9, -9, 2, 1, 2)]),
         Bone("jaw", "head", (0, 9, -7), cubes=[box(-1, 8, -9, 2, 1, 2)]),
         Bone("tail", "body", (0, 9.5, 3), cubes=[box(-2.5, 9.5, 3, 5, 0, 4)])]
    left = [Bone("ear_left", "head", (1.5, 12, -4.5), rotation=(0, 0, 18),       # ears splay outwards in a V
                 cubes=[box(0.5, 11.5, -5, 2, 4, 1)]),
            Bone("wing_left", "body", (2, 10.5, -2),
                 cubes=[box(2, 10, -2, 2, 1, 1),                       # upper arm, set back from ...
                        box(4, 10, -2.5, 4, 1, 1),                     # ... the forearm (elbow step)
                        box(7, 10, -3.5, 1, 1, 1),                     # thumb claw at the wrist
                        box(2, MEMBRANE_Y, -1.5, 6, 0, 8)]),           # arm membrane, body side to ankle
            Bone("wing_left_outer", "wing_left", (8, 10.5, -2),
                 cubes=[box(8, 10, -2.5, 8, 1, 1),                     # third finger (leading edge)
                        box(8, MEMBRANE_Y, -1.5, 8, 0, 7)]),           # hand membrane between the fingers
            Bone("leg_left", "body", (2, 9.5, 2),
                 cubes=[box(1.5, 9, 2, 1, 1, 4), box(1.5, 8.5, 6, 1, 1, 1)])]  # leg trailing back, clawed foot
    return b + left + mirror(left)


FACE_DENSITY = {"head:north": 2, "snout:north": 4, "snout:up": 4, "snout:down": 2, "jaw:north": 4, "jaw:up": 2, "ear_left:north": 2, "ear_right:north": 2}


def _post_geo(geo: dict) -> None:
    """Per-face UVs at 1 texel per model pixel (build_mob only builds per-face UVs above density 1)."""
    desc = geo["minecraft:geometry"][0]["description"]
    hd = to_geo_hd(bones(), desc["identifier"], density=1,
                   bounds=(desc["visible_bounds_width"], desc["visible_bounds_height"]),
                   sizes=(64, 128, 256), face_density=FACE_DENSITY)
    geo.clear()
    geo.update(hd)


# ---------------------------------------------------------------- texture
def _i(v: float) -> int:
    return math.floor(v + 1e-4)


def _fur(t: int) -> tuple:
    return hexc(FUR[max(0, min(len(FUR) - 1, t))])


def _tuft(across: int, along: int) -> int:
    """Fur locks lying towards the tail: in every texel column a lit tip, two body texels and the
    shadow gap behind the lock, staggered between neighbouring columns (a deliberate rhythm)."""
    t = (along - (across * 3) % 4) % 4
    return 1 if t == 0 else -1 if t == 3 else 0


def _body(p, n) -> tuple:
    x, y, z = p
    X, Y, Z = _i(x), _i(y), _i(z)
    ruff = x < -2.0 - 1e-3 or x > 2.0 + 1e-3 or y < 7 - 1e-3 or y > 11 + 1e-3 or z < -3 - 1e-3
    if ruff:  # neck ruff: denser, frosted fur locks around the head
        if n[1] > 0:
            return _fur(3 + max(0, _tuft(X, Z)) * 2 - (1 if Z == -2 else 0))
        if n[1] < 0:
            return _fur(7 if (X + Z) % 2 else 6)  # pale chest under the chin
        if n[2] < 0:  # the front ring round the head: downward pointing locks
            row = _i(11.5 - y)
            t = [3, 4, 4, 5, 6][min(4, row)]
            return _fur(t + (1 if (X + row) % 3 == 0 else -1 if (X + row) % 3 == 2 and row < 3 else 0))
        row = _i(11.5 - y)  # sides of the ruff, lighter towards the chest
        return _fur([2, 3, 3, 4, 5][min(4, row)] + (1 if (Z + row * 2) % 3 == 0 and row < 3 else 0))
    top = 10.5 if z > 1 + 1e-3 else 11.0
    if n[1] > 0:
        if z < -0.5:
            return _fur(1)  # shadow behind the ruff
        return _fur(2 + _tuft(X, Z))
    if n[1] < 0:  # belly: grey-tan, lighter towards the chest
        return _fur((7 if abs(x) < 1 and z < 0 else 6) if z < 1 else 5)  # pale chest midline, darker towards the rump
    row = _i(top - y)
    if n[2] > 0:  # rump end
        return _fur([2, 3, 4, 5][min(3, row)] + (1 if row == 0 and X % 2 == 0 else 0))
    tone = [2, 3, 4, 5][min(3, row)]  # flanks: dark back blending into the paler belly
    if row <= 1:
        tone += _tuft(row, Z)
    return _fur(tone)


def _head(p, n) -> tuple:
    x, y, z = p
    X, Z = _i(x), _i(z)
    if y > 12 + 1e-3 or (n[1] < 0 and abs(y - 12) < 1e-3):  # crown
        if n[1] > 0:
            return _fur(2 + max(0, _tuft(X, Z)))
        if n[2] < 0:
            return _fur(5 if abs(x) < 0.6 else 4)  # forehead: light fur, no dark brow band
        return _fur(2)
    if n[2] < 0:  # the face, 2 texels per pixel: 8 x 8 (rows 4-7 of the centre hide behind snout and jaw)
        r, c = _i((12 - y) * 2), _i((x + 2) * 2)
        a = min(c, 7 - c)  # 0 = outer edge, 3 = centre
        if r in (1, 2) and a in (1, 2):  # round bead, bright glint in the upper corner facing inwards
            return hexc(GLINT) if r == 1 and a == 2 else hexc(EYE)
        if r == 0:
            return _fur(5 if a == 3 else 4)  # pale forehead straight above the eyes
        if r in (1, 2, 3):
            return _fur(4 if a == 0 else 5)  # cheek beside the eye / pale nose bridge between the eyes
        return _fur([5, 5, 6, 6][r - 4] if a < 2 else 4)  # pale cheek puffs round the muzzle
    if n[1] > 0:
        return _fur(2 + _tuft(X, Z) if z < -4 else 1 + max(0, _tuft(X, Z)))  # darker behind the ears
    if n[1] < 0:
        return _fur(5)  # throat
    if n[2] > 0:
        return _fur(2)
    row = _i(12 - y)
    front = z < -6  # the cheek column next to the face is shaded, the head reads rounder
    return _fur([2, 2, 3, 4][min(3, row)] - (1 if front and row < 3 else 0))


def _snout(p, n) -> tuple:
    x, y, z = p
    if n[2] < 0:  # muzzle front, 4 texels per pixel: 8 x 4; the pug nose sits on the top-front edge
        c, r = _i((x + 1) * 4), _i((10 - y) * 4)
        if (r == 0 and 2 <= c <= 5) or (r == 1 and c in (3, 4)):
            return hexc(NOSE)  # one small dark pug nose, wider on top
        return _fur(6 if c in (0, 7) else 5)  # light muzzle fur / upper lip
    if n[1] < 0:
        return hexc(TOOTH) if z < -8.5 and abs(x) > 0.5 else hexc(MOUTH)  # small upper fangs, palate
    if n[1] > 0:  # muzzle top, 8 x 8: light fur between the eyes, the nose tip at the front edge
        c, r = _i((x + 1) * 4), _i((z + 9) * 4)
        if r == 0 and c in (3, 4):
            return hexc(NOSE)
        return _fur(5 if z < -8 else 4)
    return _fur(4) if z < -8 else _fur(3)


def _jaw(p, n) -> tuple:
    x, y, z = p
    if n[2] < 0:  # 4 texels per pixel: 8 x 4; a thin curved smile, one-texel fang tucked at each corner
        r, c = _i((9 - y) * 4), _i((x + 1) * 4)
        e = min(c, 7 - c)  # 0 = mouth corner, 3 = centre
        if (r == 0 and e == 0) or (r == 1 and e == 1) or (r == 2 and e >= 2):
            return hexc(LIP)
        if r == 1 and e == 0:
            return hexc(FANG)
        return _fur(5)
    if n[1] > 0:
        return hexc(TOOTH) if z < -8.5 and abs(x) > 0.5 else hexc(MOUTH)  # small lower fangs, tongue bed
    if n[1] < 0:
        return _fur(5)
    return _fur(3)


def _ear(p, n) -> tuple:
    x, y, z = p
    ax = abs(x)
    if n[2] < 0:  # inner side, 2 texels per pixel: 4 x 8, a = 0 next to the head
        a, r = _i((ax - 0.5) * 2), _i((15.5 - y) * 2)
        if r == 0 or a == 3:
            return hexc(SKIN)  # thin dark rim
        if a == 0:
            return _fur(2) if r >= 6 else hexc(SKIN)
        if r == 7 and a == 2:
            return hexc(EAR_HOLE)  # ear opening behind the tragus
        if a == 1 and r >= 5:
            return hexc(TRAGUS)  # pale tragus in front of the opening
        if r in (3, 5) and a == 2 or r == 3:
            return hexc(EAR_FOLD)  # cross folds
        return hexc(EAR_IN_LIT if r <= 2 else EAR_IN)
    if n[1] > 0:
        return hexc(BONE_SIDE)
    if n[2] > 0:
        return _fur(2) if y < 12.5 else hexc(SKIN_DARK)  # furred base, bare back
    return hexc(SKIN) if y > 12.5 else _fur(2)


# membrane mask, columns c = x - 2 (0..13 from the body out), rows r = z + 1.5 (0..7 front to back)
_FILL = {0: range(0, 13), 1: range(0, 13), 2: range(0, 12), 3: range(0, 11), 4: range(0, 11),
         5: range(0, 11), 6: (0, 1, 2, 7, 10, 11), 7: (0, 1)}
_FINGERS = {(6, 0), (7, 1), (8, 2), (8, 3), (9, 4), (10, 5), (11, 6),   # fourth finger
            (6, 1), (6, 2), (7, 3), (7, 4), (7, 5), (7, 6)}             # fifth finger


def _filled(c: int, r: int) -> bool:
    return r in _FILL and c in _FILL[r]


def _membrane(p, n):
    x, y, z = p
    c, r = _i(abs(x) - 2), _i(z + 1.5)
    if not _filled(c, r):
        return None
    under = n[1] < 0
    if (c, r) in _FINGERS:
        return hexc(BONE_UNDER if under else BONE_TOP)
    ramp = MEM_UNDER if under else MEM_TOP
    rim = not _filled(c, r + 1) or (c >= 6 and not _filled(c + 1, r))
    if rim:
        return hexc(ramp[3])
    return hexc(ramp[0] if c <= 1 else ramp[1] if c <= 4 else ramp[2])


def _arm(bone, p, n) -> tuple:
    x, y, z = p
    ax = abs(x)
    if bone.endswith("_outer"):  # third finger: a knuckle at the phalanx joint, dark tip
        if ax > 15:
            return hexc(SKIN_DARK)
        if 11 < ax < 12 and n[1] > 0:
            return hexc(KNUCKLE)  # one phalanx joint, lit from above only
    elif z < -2.5:  # thumb claw at the wrist, pale tip pointing forwards
        return hexc(CLAW_TIP) if n[2] < 0 else hexc(CLAW)
    elif ax < 3:
        return _fur(3 if n[1] >= 0 else 5)  # furred shoulder
    elif (4 < ax < 5 or ax > 7) and n[1] > 0:
        return hexc(KNUCKLE)  # elbow, wrist
    if n[1] > 0:
        return hexc(BONE_TOP)
    if n[1] < 0:
        return hexc(BONE_UNDER)
    return hexc(BONE_SIDE)


def _tail(p, n):
    x, y, z = p
    c, r = _i(x + 2.5), _i(z - 3)
    if r >= 2 and abs(c - 2) > 3 - r:
        return None  # V-shaped trailing edge to the tail tip
    if c == 2:
        return hexc(BONE_UNDER if n[1] < 0 else BONE_TOP)  # tail vertebrae
    ramp = MEM_UNDER if n[1] < 0 else MEM_TOP
    edge = (r == 1 and c in (0, 4)) or (r == 2 and c in (1, 3))
    return hexc(ramp[3] if edge else ramp[0])


def _leg(p, n) -> tuple:
    x, y, z = p
    if z > 6:  # foot: pale claw tips on the toes
        return hexc(CLAW_TIP) if n[2] > 0 or (n[1] < 0 and z > 6.5) else hexc(CLAW)
    if z < 3:
        return _fur(3 if n[1] >= 0 else 5)  # furred thigh
    return hexc(SKIN if n[1] >= 0 else BONE_SIDE)


def _paint(bone, p, n):
    if bone == "body":
        return _body(p, n)
    if bone == "head":
        return _head(p, n)
    if bone == "snout":
        return _snout(p, n)
    if bone == "jaw":
        return _jaw(p, n)
    if bone.startswith("ear_"):
        return _ear(p, n)
    if bone.startswith("wing_"):
        if abs(p[1] - MEMBRANE_Y) < 1e-3 and n[1] != 0:
            return _membrane(p, n)
        return _arm(bone, p, n)
    if bone == "tail":
        return _tail(p, n)
    if bone.startswith("leg_"):
        return _leg(p, n)
    return _fur(2)


# ---------------------------------------------------------------- animation
def _eased(points: list) -> dict:
    """Eased key poses (t, value, ease) -> dense linear keys (see mobs/_slime.track)."""
    return kf(_track(points, 0.02))


def _stroke(ph: float, down: float) -> tuple[float, float]:
    """Wingbeat phase -> (c, v). c: +1 top of the stroke .. -1 bottom, eased at both turns (the wing
    decelerates into each reversal); the downstroke takes ``down`` of the beat (power stroke faster).
    v: signed speed-like term, + on the downstroke, - on the upstroke (0 at the turns)."""
    ph %= 1.0
    if ph < down:
        a = ph / down
        return math.cos(math.pi * a), math.sin(math.pi * a)
    a = (ph - down) / (1 - down)
    return -math.cos(math.pi * a), -math.sin(math.pi * a)


def _flap(period: float, amp: float, sweep: float, steps: int = 16, down: float = 0.45, lag: float = 0.07) -> dict:
    """Real wingbeat. ph 0 = top of the stroke. Downstroke (``down`` of the beat): the spread wing sweeps
    down and forward, the hand wing trails up a little; upstroke: the hand wing flexes down and back at
    the wrist and trails behind the arm (overlap ``lag`` of a beat), so the wing rises half folded and
    every wingtip traces an arc instead of a straight line."""
    out: dict = {}
    for side, s in (("left", 1), ("right", -1)):
        # GeckoLib (X mirrored at bake): a positive Z lowers a +X (left) wing, a positive Y swings it forward
        out[f"wing_{side}"] = {"rotation": cycle(period, steps, lambda ph, s=s: [
            0, s * sweep * _stroke(ph, down)[1], s * (5 - amp * _stroke(ph, down)[0])])}
        out[f"wing_{side}_outer"] = {"rotation": cycle(period, steps, lambda ph, s=s: [
            0, -s * 28 * max(0.0, -_stroke(ph - lag, down)[1]),
            s * (34 * max(0.0, -_stroke(ph - lag, down)[1]) - 16 * max(0.0, _stroke(ph - lag, down)[1]))])}
    # the downstroke lifts the body (peak just after it), it sinks on the upstroke; legs and tail drag
    # behind the body motion; the head counters the bob so it stays steady (echolocation)
    out["body"] = {"position": cycle(period, steps, lambda ph: [0, 0.7 * _stroke(ph - 0.12, down)[1], 0])}
    for side in ("left", "right"):
        out[f"leg_{side}"] = {"rotation": cycle(period, steps, lambda ph: [-5 * _stroke(ph - 0.3, down)[1], 0, 0])}
    out["tail"] = {"rotation": cycle(period, steps, lambda ph: [-7 * _stroke(ph - 0.35, down)[1], 0, 0])}
    return out


def _repeat(keys: dict, period: float, n: int) -> dict:
    """Repeat a one-period keyframe loop n times back to back."""
    out: dict = {}
    for i in range(n):
        for t, v in keys.items():
            out[round(float(t) + i * period, 4)] = v
    return kf(out)


def clips() -> dict:
    tau = 2 * math.pi
    fly_p = 0.32
    fly = _flap(fly_p, 48, 12)
    # nose slightly down in level flight; it pitches a touch with each stroke, the head counters it
    fly["root"] = {"rotation": cycle(fly_p, 16, lambda ph: [4 + 1.5 * _stroke(ph - 0.1, 0.45)[1], 0, 0])}
    fly["head"] = {"rotation": cycle(fly_p, 16, lambda ph: [-4 - 1.5 * _stroke(ph - 0.1, 0.45)[1], 0, 0])}

    # Idle = hover. The wingbeat loops 8 times per clip so the clip is long enough for the curious
    # head tilts and ear twitches laid over it. Hover strokes are flatter, slower and more symmetric.
    hover_p, beats = 0.38, 8
    idle_len = hover_p * beats
    hover = _flap(hover_p, 40, 22, down=0.5, lag=0.08)
    hover["root"] = {"rotation": cycle(hover_p, 16, lambda ph: [-28 + 2 * _stroke(ph - 0.1, 0.5)[1], 0, 0])}  # body tilted up
    for side in ("left", "right"):
        hover[f"leg_{side}"] = {"rotation": cycle(hover_p, 16, lambda ph: [16 - 5 * _stroke(ph - 0.3, 0.5)[1], 0, 0])}
    hover = {bone: {ch: _repeat(keys, hover_p, beats) for ch, keys in chans.items()} for bone, chans in hover.items()}
    # slow hover drift laid over the beat bob: the bat rises and sinks a little over the whole clip
    bob = hover["body"]["position"]
    hover["body"]["position"] = {t: [v[0], round(v[1] + 0.8 * math.sin(tau * float(t) / idle_len), 3), v[2]]
                                 for t, v in bob.items()}
    # head raised a little above level (alert), with quick curious tilts: look, cock the head, hold, back
    hover["head"] = {"rotation": _eased([(0, [20, 0, 0]), (0.45, [20, 0, 0]), (0.58, [16, 7, 12], "out"),
                                         (0.64, [17, 6, 11], "io"), (1.25, [17, 6, 11]), (1.4, [20, 0, 0]),
                                         (1.85, [20, 0, 0]), (1.98, [17, -9, -10], "out"), (2.04, [18, -8, -9]),
                                         (2.5, [18, -8, -9]), (2.65, [20, 0, 0]), (idle_len, [20, 0, 0])])}
    # ears perked upright (tips a little forward against the raised head; the 18 deg V stays from the
    # rest pose) with quick twitches: the ear flicks up and in, then back
    for side, s, t0 in (("left", 1, 0.95), ("right", -1, 2.25)):
        pts = {0: [8, 0, 0], t0: [8, 0, 0], t0 + 0.06: [14, 0, -s * 8], t0 + 0.12: [5, 0, s * 2],
               t0 + 0.2: [8, 0, 0], idle_len: [8, 0, 0]}
        if side == "left":  # small sympathetic flick while the other ear twitches
            pts.update({2.3: [8, 0, 0], 2.36: [12, 0, -5], 2.44: [8, 0, 0]})
        hover[f"ear_{side}"] = {"rotation": kf(pts)}

    # Roost: hanging head down from the feet, belly towards the front, wings folded along the
    # flanks like a cloak (membrane folded narrow), head bent up to look out.
    # GeckoLib applies X, then Y, then Z: X rolls the wing round its arm (membrane down the flank),
    # Y swings the arm back along the body, Z tips the fold slightly outwards over the fur.
    # A slow pendulum sway from the feet, breathing, one look round and an ear flick.
    roost_p = 4.0
    roost = {"root": {"rotation": cycle(roost_p, 16, lambda ph: [90, 180, 1.5 * math.sin(tau * ph)]),
                      "position": cycle(roost_p, 8, lambda ph: [0, -5.6, 0])},
             "body": {"scale": cycle(roost_p, 16, lambda ph: [1 + 0.025 * math.sin(2 * tau * ph), 1 + 0.025 * math.sin(2 * tau * ph), 1])},
             "head": {"rotation": _eased([(0, [75, 0, 0]), (1.2, [75, 0, 0]), (1.5, [72, 14, 0], "out"),
                                          (2.3, [72, 14, 0]), (2.6, [75, -6, 0], "io"), (3.2, [75, -6, 0]),
                                          (3.6, [75, 0, 0]), (roost_p, [75, 0, 0])])},
             "tail": {"rotation": cycle(roost_p, 8, lambda ph: [25, 0, 0])}}
    for side, s in (("left", 1), ("right", -1)):
        roost[f"wing_{side}"] = {"rotation": cycle(roost_p, 8, lambda ph, s=s: [-90, s * 90, s * 12]),
                                 "position": cycle(roost_p, 8, lambda ph, s=s: [s * 1.5, 0, 0]),
                                 "scale": cycle(roost_p, 8, lambda ph: [1, 1, 0.45])}
        roost[f"wing_{side}_outer"] = {"rotation": cycle(roost_p, 8, lambda ph, s=s: [0, 0, s * 172])}
        roost[f"leg_{side}"] = {"rotation": cycle(roost_p, 8, lambda ph: [-6, 0, 0])}
    roost["ear_left"] = {"rotation": kf({0: [0, 0, 0], 2.7: [0, 0, 0], 2.75: [6, 0, -8], 2.82: [-2, 0, 2],
                                         2.9: [0, 0, 0], roost_p: [0, 0, 0]})}
    roost["ear_right"] = {"rotation": kf({0: [0, 0, 0], roost_p: [0, 0, 0]})}

    # Bite (0.5 s; LivingBatEntity hurts the player and plays the bite at the trigger tick - its snap
    # transient sits at ~0.24-0.28 s at pitch 0.9): brake with the wings flared forward and the jaw
    # open (anticipation), lunge, the jaw snaps shut at 0.24 on the biggest reach (impact), the head
    # and wings follow through, then a strong stroke carries it back to the flight pose.
    bite = {"root": {"rotation": _eased([(0, [0, 0, 0]), (0.1, [-24, 0, 0], "out"), (0.2, [16, 0, 0], "in"),
                                         (0.24, [22, 0, 0], "out"), (0.32, [14, 0, 0]), (0.5, [0, 0, 0])]),
                     "position": _eased([(0, [0, 0, 0]), (0.1, [0, 0.5, 1], "out"), (0.2, [0, -0.8, -2.2], "in"),
                                         (0.24, [0, -1, -2.8], "out"), (0.32, [0, -0.6, -2], "io"), (0.5, [0, 0, 0])])},
            "head": {"rotation": _eased([(0, [0, 0, 0]), (0.1, [-18, 0, 0], "out"), (0.2, [6, 0, 0], "in"),
                                         (0.24, [14, 0, 0], "out"), (0.3, [8, 0, 0]), (0.5, [0, 0, 0])])},
            "jaw": {"rotation": _eased([(0, [0, 0, 0]), (0.1, [38, 0, 0], "out"), (0.19, [42, 0, 0]),
                                        (0.24, [0, 0, 0], "in"), (0.27, [3, 0, 0], "out"), (0.32, [0, 0, 0]),
                                        (0.5, [0, 0, 0])])}}
    for side, s in (("left", 1), ("right", -1)):
        bite[f"wing_{side}"] = {"rotation": _eased([(0, [0, 0, 0]), (0.1, [0, -s * 25, -s * 55], "out"),
                                                    (0.24, [0, s * 8, s * 32], "in"), (0.32, [0, s * 12, s * 42], "out"),
                                                    (0.5, [0, 0, 0])])}
        # the hand wing lags the arm by a frame or two at each turn
        bite[f"wing_{side}_outer"] = {"rotation": _eased([(0, [0, 0, 0]), (0.06, [0, 0, s * 12]),
                                                          (0.14, [0, 0, -s * 14], "out"), (0.26, [0, -s * 20, -s * 8]),
                                                          (0.34, [0, -s * 30, s * 28], "out"), (0.5, [0, 0, 0])])}
        bite[f"leg_{side}"] = {"rotation": _eased([(0, [0, 0, 0]), (0.1, [-12, 0, 0], "out"),
                                                   (0.28, [25, 0, 0], "io"), (0.5, [0, 0, 0])])}
        bite[f"ear_{side}"] = {"rotation": _eased([(0, [0, 0, 0]), (0.1, [-12, 0, 0], "out"),
                                                   (0.26, [16, 0, 0], "in"), (0.36, [4, 0, 0], "out"), (0.5, [0, 0, 0])])}

    # Hurt: a sharp jolt (body recoils, wings snap up, ears pin back), the hand wings flick a frame
    # later, then it eases back into flight.
    hurt = {"body": {"rotation": _eased([(0, [0, 0, 0]), (0.06, [-12, 10, 6], "out"), (0.15, [4, -6, -3]),
                                         (0.3, [0, 0, 0], "out")])},
            "head": {"rotation": _eased([(0, [0, 0, 0]), (0.07, [-14, 0, 0], "out"), (0.16, [5, 0, 0]),
                                         (0.3, [0, 0, 0], "out")])}}
    for side, s in (("left", 1), ("right", -1)):
        hurt[f"wing_{side}"] = {"rotation": _eased([(0, [0, 0, 0]), (0.07, [0, 0, -s * 42], "out"),
                                                    (0.17, [0, 0, s * 10]), (0.3, [0, 0, 0], "out")])}
        hurt[f"wing_{side}_outer"] = {"rotation": _eased([(0, [0, 0, 0]), (0.04, [0, 0, s * 20]),
                                                          (0.12, [0, 0, -s * 22], "out"), (0.22, [0, 0, s * 6]),
                                                          (0.3, [0, 0, 0], "out")])}
        hurt[f"ear_{side}"] = {"rotation": _eased([(0, [0, 0, 0]), (0.06, [-25, 0, 0], "out"), (0.3, [0, 0, 0], "io")])}
    hurt = clip(0.3, hurt)

    # Death (20 ticks): a jolt, then the wings go limp and are blown up by the fall while the bat rolls
    # over (gravity: ease in), it lands on its back with a small bounce and the wings flop open.
    death = {"root": {"rotation": _eased([(0, [0, 0, 0]), (0.08, [-14, 0, -6], "out"), (0.3, [6, 0, 40], "io"),
                                          (0.72, [10, 0, 180], "in"), (0.82, [4, 0, 172], "out"),
                                          (1.0, [6, 0, 178], "io")]),
                      "position": _eased([(0, [0, 0, 0]), (0.08, [0, 0.6, 0], "out"), (0.5, [0, 0.2, 0]), (0.72, [0, -3.6, 0], "in"),
                                          (0.8, [0, -2.8, 0], "out"), (0.88, [0, -3.4, 0], "in"), (1.0, [0, -4.0, 0])])},
             "head": {"rotation": _eased([(0, [0, 0, 0]), (0.08, [-20, 0, 0], "out"), (0.6, [0, 0, 0]),
                                          (0.82, [34, 0, 0], "in"), (0.9, [26, 0, 0], "out"), (1.0, [30, 0, 0])])},
             "jaw": {"rotation": _eased([(0, [0, 0, 0]), (0.08, [30, 0, 0], "out"), (0.4, [22, 0, 0])])}}
    for side, s in (("left", 1), ("right", -1)):
        death[f"wing_{side}"] = {"rotation": _eased([(0, [0, 0, 0]), (0.08, [0, 0, -s * 45], "out"),
                                                     (0.3, [0, -s * 25, s * 20], "io"), (0.6, [0, -s * 60, s * 5]),
                                                     (0.74, [0, -s * 20, s * 20], "in"), (0.84, [0, -s * 15, -s * 10], "out"),
                                                     (1.0, [0, -s * 15, -s * 6])])}  # on its back: open on the ground
        death[f"wing_{side}_outer"] = {"rotation": _eased([(0, [0, 0, 0]), (0.12, [0, 0, s * 20], "out"),
                                                           (0.4, [0, -s * 30, s * 10]), (0.66, [0, -s * 40, s * 22]),
                                                           (0.78, [0, -s * 35, s * 10], "in"), (0.88, [0, -s * 30, -s * 6], "out"),
                                                           (1.0, [0, -s * 30, -s * 4])])}
        death[f"leg_{side}"] = {"rotation": _eased([(0, [0, 0, 0]), (0.1, [20, 0, 0], "out"), (0.7, [-10, 0, 0]),
                                                    (1.0, [-20, 0, 0], "out")])}
    out = {"idle": clip(idle_len, hover, loop=True), "walk": clip(fly_p, fly, loop=True),
           "roost": clip(roost_p, roost, loop=True), "attack": clip(0.5, bite), "hurt": hurt,
           "death": clip(1.0, death, loop="hold_on_last_frame")}
    # LivingBatEntity plays bite and hurt on the wingbeat controller (umrActionsBlendIntoLoop): both
    # end on the flight loop's first frame, so the wings flow back into the beat without a pop
    from mobs._ease import settle_into_loop
    for name in ("attack", "hurt"):
        out[name] = copy.deepcopy(out[name])
        settle_into_loop(out[name], out["walk"])
    return out


SPEC = {
    "name": "Living Bat", "name_de": "Lebendige Fledermaus", "faction": "Living",
    "summary": "Neu aufgebaut nach einer echten Fledermaus in Vanilla-Brauntönen: Arm- und Fingerknochen spannen die Flughaut, Fellschicht, Ohren mit hellem Innenohr. Schlägt mit echtem Flügelschlag, schwebt, hängt kopfüber mit eingewickelten Flügeln und beisst mit Giftbiss.",
    "abilities": ["Echter Flügelschlag und Schwebeflug", "Hängt kopfüber an der Decke", "Giftbiss (nachts Blindheit)"],
    "sounds": ["living_bat/ambient", "living_bat/hurt", "living_bat/death"],
    "bones": bones, "clips": clips, "scale": 1.0, "bounds": (2, 1),
    "density": 1, "face_density": FACE_DENSITY, "post_geo": _post_geo,
    "materials": [("*", surface_material(_paint))],
    "min_contrast": (52.5, "dark cave bat: vanilla bat.png itself measures p5-p95 = 52.5; this one must not be flatter"),
}
