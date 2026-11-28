"""Coral Drowned: a waterlogged corpse taken over by a living reef.

Hitbox 1.40 x 1.95. Melee (trident or fist), a forward coral surge wave and a water-bending bend.
Build (faces -Z, model left = +X), an articulated humanoid (humanoid upgrade, Nov 2026):
* torso: narrow sunken chest under a torn shirt shell, a bloated grey-green belly sagging forward
  out of the torn hem, a hip block (trouser seat) with a knotted rope belt and a dangling rope end;
* head: skull with an overhanging brow ridge, a rotted nose and stepped cheekbones in front of the
  sunken eye sockets (glowing cyan eyes deep in them), small ears, a hinged slack lower jaw with
  broken teeth, seaweed hair as a cap plus hanging two-segment strands that drift;
* arms: upper arm + forearm (elbow) + hand; the left hand has curled claw fingers, the right is a
  fist around the trident (held item at ``hand_right``); torn sleeves as open tubes with a hanging rag;
* legs: thigh + shin (knee) + bare foot with toes; torn trouser legs with a hanging rag each;
* reef: pink staghorn out of the left temple and a purple one on the right, orange sun-coral tubes
  on the left shoulder, a purple sea fan and a pink staghorn growing out of the back, a brain-coral
  boulder between the shoulder blades, a pink stub on the right thigh, barnacle crusts as small cubes
  (shoulder, cheek, forearm, shin) and kelp hanging from the head and both forearms.
Texture: vanilla texel density (1 texel per model pixel), the head and jaw at 2; painted by hand
(no per-texel noise): light from above, AO where parts meet, veins and wet patches as deliberate
clusters, torn cloth with frayed stepped hems, coral polyps, barnacle crowns with dark openings.
The trident grip: ``hand_right`` keeps its pivot relative to the forearm and the arm chain keeps its
rest angles (body 5, upper arm -28, forearm -67, hand 0), so the in-hand trident stands upright at
rest and lies level in the attack thrust (GeckoLib applies the hand bone rotation twice to items).
"""
from __future__ import annotations

import math as _m
from types import SimpleNamespace

from surface import hash01 as _h, hexc as _c, texels as _texels
from umr_mob import Bone, box, clip, cycle, kf, mirror, strike, to_geo_hd, wave

BODY_LEAN = 5                   # torso rest lean (part of the trident grip chain)
ARM_REST_LEFT = (-55, 0, -4)    # zombie reach, elbow slightly bent
FOREARM_REST_LEFT = -18
FINGER_CURL = 32                # claw fingers curl toward the palm (+Z side faces down when reaching)
# Trident arm: the upper arm hangs slightly forward, the elbow is bent so the forearm points
# straight forward and the fist closes around the trident, which then stands upright.
ARM_REST_RIGHT = (-28, 0, 5)
FOREARM_REST_RIGHT = -67
JAW_REST = 14                   # slack, hanging open
# hanging parts on the arms counter-rotate the arm chain so they hang straight down at rest
KELP_REST_LEFT = -(BODY_LEAN + ARM_REST_LEFT[0] + FOREARM_REST_LEFT)
KELP_REST_RIGHT = -(BODY_LEAN + ARM_REST_RIGHT[0] + FOREARM_REST_RIGHT)
RAG_REST_LEFT = -(BODY_LEAN + ARM_REST_LEFT[0])
RAG_REST_RIGHT = -(BODY_LEAN + ARM_REST_RIGHT[0])


def bones() -> list[Bone]:
    core = [
        Bone("root", None, (0, 0, 0)),
        # hips: trouser seat with a knotted rope belt
        Bone("waist", "root", (0, 12, 0), cubes=[
            box(-4.5, 9.5, -2.5, 9, 3, 5),           # seat
            box(-5, 12, -3, 10, 1, 6),               # rope belt
            box(1, 10.5, -3.5, 2, 2, 1)]),           # knot
        Bone("belt_rope", "waist", (2.5, 10.5, -3), rotation=(-6, 0, 0), cubes=[box(2, 7.5, -3.5, 1, 3, 1)]),
        Bone("body", "waist", (0, 12, 0), rotation=(BODY_LEAN, 0, 0), cubes=[
            box(-3.5, 12, -2, 7, 5, 4),              # abdomen
            box(-3, 12.5, -3, 6, 4, 1),              # bloated belly sagging forward
            box(-4.5, 17, -2.5, 9, 7, 5),            # chest, shoulders wider than the waist
            box(-1.5, 23.5, -1, 3, 3, 3)]),          # neck
        # torn shirt: a shell round the chest (holes and a stepped hem cut into it)
        Bone("body_layer", "body", (0, 12, 0), cubes=[box(-4.5, 17, -2.5, 9, 7, 5, inflate=0.4)]),
        Bone("shirt_back", "body", (0, 17, 3.2), rotation=(4, 0, 0), cubes=[box(-3, 11, 3.2, 6, 6, 0)]),
        # pink brain coral boulder grown onto the upper back (rounded: core, cap, foot, bulge)
        Bone("brain_coral", "body", (0, 19, 3), cubes=[
            box(-3, 17.5, 2.5, 6, 4, 2), box(-2, 21.5, 2.5, 4, 1, 2), box(-2, 16.5, 2.5, 3, 1, 1),
            box(-2, 18.5, 4.5, 4, 2, 1)]),
        # pink staghorn growing out of the back, leaning back and out, forking twice
        Bone("coral_back", "body", (2.5, 21, 3), rotation=(-28, 0, -12), cubes=[
            box(2, 21, 2.5, 1, 4, 1), box(3, 23, 2.5, 2, 1, 1), box(4, 24, 2.5, 1, 2, 1)]),
        Bone("coral_back_tip", "coral_back", (2.5, 25, 3), rotation=(-12, 0, 18), cubes=[
            box(2, 25, 2.5, 1, 3, 1), box(1, 27, 2.5, 1, 1, 1), box(0, 27, 2.5, 1, 2, 1)]),
        # orange sun-coral tubes on the left shoulder, leaning outwards
        Bone("coral_tube", "body", (5, 24, 0), rotation=(0, 0, -12), cubes=[
            box(4, 24, -1, 2, 4, 2), box(6, 24, 0, 2, 3, 2), box(4, 24, 1, 1, 2, 1), box(6, 24, -2, 1, 2, 1),
            box(3.5, 23.6, -1.5, 5, 1, 4)]),
        # purple sea fan behind the right shoulder: one flat lattice plane on a short stem
        Bone("coral_fan", "body", (-6.5, 24, 1.5), rotation=(-8, 0, -22), cubes=[
            box(-10, 24, 1.5, 7, 7, 0), box(-7, 22.5, 1, 1, 2, 1)]),
        # barnacle crust on the right shoulder
        Bone("barnacle_shoulder", "body", (-3, 24.4, 0), cubes=[
            box(-4.5, 24.4, -1.5, 2, 1, 2), box(-2.5, 24.4, 0.5, 1, 1, 1), box(-4, 24.4, 0.5, 1, 1, 1)]),
        # head: skull, brow ridge, cheekbones and nose in front of sunken sockets, ears
        Bone("head", "body", (0, 24, 0), cubes=[
            box(-4, 26, -3, 8, 6, 7),                # skull
            box(-4, 29, -4, 8, 1, 1),                # brow ridge
            box(2, 27, -4, 2, 1, 1), box(-4, 27, -4, 2, 1, 1),   # cheekbones
            box(-1, 27, -4, 2, 2, 1),                # rotted nose
            box(4, 28, -0.5, 1, 2, 1), box(-5, 28, -0.5, 1, 2, 1),  # ears
            box(-2.5, 25, -2.8, 5, 1, 0)]),          # broken upper teeth
        Bone("jaw", "head", (0, 26, 2), rotation=(JAW_REST, 0, 0), cubes=[
            box(-3.5, 24, -3.5, 7, 2, 6),
            box(-2.5, 26, -3.2, 5, 1, 0)]),          # lower teeth
        Bone("hair", "head", (0, 31, 0), cubes=[box(-4.5, 30.5, -3.5, 9, 2, 8),
                                             box(4, 28, -3, 1, 3, 1), box(-5, 28.5, -3, 1, 3, 1)]),  # temple locks
        Bone("kelp_head", "hair", (0, 30, 4.5), rotation=(10, 0, 0), cubes=[box(-0.5, 22, 4.5, 1, 8, 1)]),
        Bone("kelp_head_tip", "kelp_head", (0, 22, 5), cubes=[box(-0.5, 16, 4.5, 1, 6, 1)]),
        Bone("barnacle_cheek", "head", (-4, 27, -1), cubes=[box(-5, 26.5, -2.5, 1, 2, 2), box(-5, 28.5, -1.5, 1, 1, 1)]),
        # pink staghorn coral out of the left temple (two segments, branches up)
        Bone("antler_left", "head", (4.5, 29.5, 0), rotation=(0, 0, -15), cubes=[
            box(4, 29, -0.5, 3, 1, 1), box(5, 30, -0.5, 1, 2, 1), box(6, 28, -0.5, 1, 1, 1)]),
        Bone("antler_left_tip", "antler_left", (7, 29.5, 0), rotation=(0, 0, -30), cubes=[
            box(7, 29, -0.5, 3, 1, 1), box(8, 30, -0.5, 1, 2, 1), box(10, 29, -0.5, 1, 2, 1)]),
        # smaller purple staghorn on the right, higher up
        Bone("antler_right", "head", (-4.5, 30.5, 0.5), rotation=(0, 0, 20), cubes=[
            box(-7, 30, 0, 3, 1, 1), box(-6, 31, 0, 1, 2, 1)]),
        Bone("antler_right_tip", "antler_right", (-7, 30.5, 0.5), rotation=(0, 0, 25), cubes=[
            box(-9, 30, 0, 2, 1, 1), box(-9, 31, 0, 1, 1, 1)]),
    ]
    left = [
        # seaweed hair strands: side (behind the temple coral) and back, two segments each
        Bone("hair_side_left", "hair", (5, 31, 2), cubes=[box(4.5, 25, 1, 1, 6, 2)]),
        Bone("hair_side_left_tip", "hair_side_left", (5, 25, 2), cubes=[box(4.5, 22, 1.5, 1, 3, 1)]),
        Bone("hair_back_left", "hair", (2.5, 31, 5), cubes=[box(1.5, 24, 4.5, 2, 7, 1)]),
        Bone("hair_back_left_tip", "hair_back_left", (2.5, 24, 5), cubes=[box(2, 19, 4.5, 1, 5, 1)]),
        # arm: upper arm, torn sleeve tube, hanging sleeve rag, forearm, hand with claw fingers
        Bone("arm_left", "body", (6, 22, 0), rotation=ARM_REST_LEFT, cubes=[box(4.5, 16, -1.5, 3, 7, 3)]),
        Bone("arm_left_layer", "arm_left", (6, 22, 0), cubes=[box(4, 18.5, -2, 4, 5, 4)]),
        Bone("sleeve_rag_left", "arm_left", (6, 18.5, 2), rotation=(RAG_REST_LEFT, 0, 0),
             cubes=[box(4.5, 15.5, 2, 3, 3, 0)]),
        Bone("arm_left_lower", "arm_left", (6, 16, 0), rotation=(FOREARM_REST_LEFT, 0, 0),
             cubes=[box(4.5, 12, -1.5, 3, 4, 3)]),
        Bone("barnacle_left", "arm_left_lower", (7.5, 14, 0), cubes=[
            box(7.5, 12.5, -1, 1, 2, 2), box(7.5, 14.5, 0, 1, 1, 1)]),
        Bone("kelp_arm_left", "arm_left_lower", (7, 13, 1.5), rotation=(KELP_REST_LEFT, 0, 0),
             cubes=[box(6.5, 7, 1.5, 1, 6, 1)]),
        Bone("hand_left", "arm_left_lower", (6, 11, -1), cubes=[
            box(4.5, 9, -1, 3, 3, 2),                # palm (faces +Z = down while reaching)
            box(4, 9, 0, 1, 2, 1)]),                 # thumb
        Bone("fingers_left", "hand_left", (6, 9, 0), rotation=(FINGER_CURL, 0, 0), cubes=[
            box(4.5, 7, -0.5, 3, 2, 1), box(5.5, 6, -0.5, 1, 1, 1)]),
        # leg: thigh, torn trouser leg, hanging rag, shin with knee cap, bare foot with toes
        Bone("leg_left", "waist", (2, 12, 0), cubes=[box(0, 6, -2, 4, 6, 4)]),
        Bone("leg_left_layer", "leg_left", (2, 12, 0), cubes=[box(0, 6, -2, 4, 6, 4, inflate=0.3)]),
        Bone("trouser_rag_left", "leg_left", (4.35, 7, 0), cubes=[box(4.35, 3, -1.5, 0, 4, 3)]),
        Bone("leg_left_lower", "leg_left", (2, 6, 0), cubes=[
            box(0.5, 2, -1.5, 3, 4, 3), box(1, 4.5, -2, 2, 2, 1)]),
        Bone("barnacle_shin_left", "leg_left_lower", (3.5, 3.5, 0), cubes=[
            box(3.5, 2.5, -0.5, 1, 2, 2), box(3.5, 4.5, 0.5, 1, 1, 1)]),
        Bone("foot_left", "leg_left_lower", (2, 2, 0), cubes=[
            box(0.5, 0, -3, 3, 2, 4), box(0.5, 0, -4, 3, 1, 1)]),
    ]
    out = core + left + mirror(left)
    rest = {"arm_left": ARM_REST_LEFT, "arm_right": ARM_REST_RIGHT,
            "arm_left_lower": (FOREARM_REST_LEFT, 0, 0), "arm_right_lower": (FOREARM_REST_RIGHT, 0, 0),
            "kelp_arm_left": (KELP_REST_LEFT, 0, 0), "kelp_arm_right": (KELP_REST_RIGHT, 0, 0),
            "sleeve_rag_left": (RAG_REST_LEFT, 0, 0), "sleeve_rag_right": (RAG_REST_RIGHT, 0, 0),
            "fingers_left": (FINGER_CURL, 0, 0), "fingers_right": (0, 0, 0)}
    for b in out:
        if b.name in rest:
            b.rotation = rest[b.name]
        if b.name == "hand_right":       # fist closed round the trident shaft
            b.cubes = [box(-7.5, 10, -1.5, 3, 2, 3), box(-5, 10, -2.5, 1, 2, 1)]
        elif b.name == "fingers_right":  # curled finger row of the fist
            b.cubes = [box(-7.5, 10, -2.5, 3, 2, 1)]
        elif b.name == "hair_side_right":   # asymmetric: shorter on the right
            b.cubes = [box(-5.5, 26, 1, 1, 5, 2)]
        elif b.name == "hair_side_right_tip":
            b.pivot = (-5, 26, 2)
            b.cubes = [box(-5.5, 24, 1.5, 1, 2, 1)]
        elif b.name == "barnacle_right":    # right forearm crust sits higher, on the outer side
            b.cubes = [box(-8.5, 13.5, -0.5, 1, 2, 2)]
    # small pink coral stub out of the outer right thigh (asymmetric, so no _left/_right)
    out.append(Bone("coral_thigh", "leg_right", (-4, 9, 0), cubes=[
        box(-6, 9, -0.5, 2, 1, 1), box(-6, 10, -0.5, 1, 2, 1)]))
    return out


FACE_DENSITY = {f"{b}:{f}": 2 for b in ("head", "jaw") for f in ("north", "south", "east", "west", "up", "down")}


def post_geo(geo: dict) -> None:
    """Vanilla texel density (1 texel per model pixel), the face (head and jaw) at 2."""
    hd = to_geo_hd(bones(), "geometry.coral_drowned", 1, bounds=(2, 3), sizes=(64, 128, 256),
                   face_density=FACE_DENSITY)
    geo.clear()
    geo.update(hd)


# ---------------------------------------------------------------------------------------- clips
def _straighten_right(bones_: dict) -> None:
    """Surge / bend were authored for a straight zombie arm at the old rest (-74). The trident arm
    rests with a bent elbow, so between the first and last key re-express the motion: the same upper
    arm angle and a straightened forearm."""
    arm = bones_.get("arm_right", {}).get("rotation")
    if not arm:
        return
    shift = -74 - ARM_REST_RIGHT[0]
    ts = sorted(float(t) for t in arm)
    first, last = ts[0], ts[-1]
    up, low = {}, {}
    for t, v in arm.items():
        mid = first < float(t) < last
        up[float(t)] = [v[0] + (shift if mid else 0), v[1], v[2]]
        low[float(t)] = [-FOREARM_REST_RIGHT if mid else 0, 0, 0]
    bones_["arm_right"] = {"rotation": kf(up)}
    bones_["arm_right_lower"] = {"rotation": kf(low)}


def _x_at(keys: dict, t: float) -> float:
    """X rotation of a keyframe track at time t (linear interpolation)."""
    pts = sorted((float(k), v[0]) for k, v in keys.items())
    if t <= pts[0][0]:
        return pts[0][1]
    for (t0, a), (t1, b) in zip(pts, pts[1:]):
        if t0 <= t <= t1:
            return a + (b - a) * (t - t0) / (t1 - t0 or 1)
    return pts[-1][1]


def _hang(bones_: dict, child: str, chain: tuple[str, ...], factor: float = 0.9, drag: float = 8.0) -> None:
    """A part hanging from the arm (kelp, sleeve rag) keeps hanging while the arm moves: counter-
    rotate it by the chain's X offset, trail a little behind fast motion, keep authored flair."""
    tracks = [bones_[b]["rotation"] for b in chain if "rotation" in bones_.get(b, {})]
    if not tracks:
        return
    times = sorted({float(t) for tr in tracks for t in tr} | {float(t) for t in bones_.get(child, {}).get("rotation", {})})
    own = bones_.get(child, {}).get("rotation", {})
    keys = {}
    for i, t in enumerate(times):
        total = sum(_x_at(tr, t) for tr in tracks)
        prev = sum(_x_at(tr, times[i - 1]) for tr in tracks) if i else total
        trail = max(-drag, min(drag, (total - prev) * 0.25)) if i < len(times) - 1 else 0.0
        flair = _x_at(own, t) if own else 0.0
        keys[t] = [round(-total * factor + trail + flair, 2), 0, 0]
    bones_[child] = {"rotation": kf(keys)}


def _hang_all(bones_: dict) -> None:
    for side in ("left", "right"):
        _hang(bones_, f"kelp_arm_{side}", ("body", f"arm_{side}", f"arm_{side}_lower"))
        _hang(bones_, f"sleeve_rag_{side}", ("body", f"arm_{side}"), factor=0.8)


def _drift(period: float, ax: float, az: float, lag: float, base: tuple[float, float] = (0, 0), steps: int = 8):
    """Underwater drift of a hanging part: slow X/Z sway, ``lag`` delays it along a chain."""
    return {"rotation": cycle(period, steps, lambda ph: [base[0] + ax * wave(ph, lag), 0, base[1] + az * wave(ph, lag + 0.27)])}


def _follow(times: tuple[float, ...], values: tuple[float, ...], axis: int = 0) -> dict:
    """One-axis keyframe track from parallel (time, value) tuples."""
    out = {}
    for t, v in zip(times, values):
        vec = [0.0, 0.0, 0.0]
        vec[axis] = v
        out[t] = vec
    return {"rotation": kf(out)}


def clips() -> dict:
    # ---- idle: slow underwater sway, head looks around, hair and kelp drift with a growing lag
    P = 3.0
    idle = {
        "body": {"rotation": cycle(P, 8, lambda ph: [2 * wave(ph), 2 * wave(ph, 0.15), 1.8 * wave(ph, 0.4)])},
        "waist": {"rotation": cycle(P, 8, lambda ph: [0, -1.5 * wave(ph, 0.15), -1 * wave(ph, 0.4)]),
                  "position": cycle(P, 8, lambda ph: [0.25 * wave(ph, 0.4), -0.2 + 0.2 * wave(2 * ph), 0])},
        "head": {"rotation": cycle(P, 12, lambda ph: [3 * wave(ph, 0.3) + 2 * wave(2 * ph, 0.1), 16 * wave(ph, 0.05), -4 * wave(ph, 0.55)])},
        "jaw": {"rotation": cycle(P, 8, lambda ph: [5 * max(0.0, wave(ph, 0.2)), 0, 1.5 * wave(ph, 0.6)])},
        "arm_left": {"rotation": cycle(P, 8, lambda ph: [5 * wave(ph, 0.1), 0, -3 * wave(ph, 0.3)])},
        "arm_left_lower": {"rotation": cycle(P, 8, lambda ph: [-6 * wave(ph, 0.25), 0, 0])},
        "fingers_left": {"rotation": cycle(P, 8, lambda ph: [10 * wave(ph, 0.4), 0, 0])},
        "arm_right": {"rotation": cycle(P, 8, lambda ph: [3 * wave(ph, 0.5), 0, 2 * wave(ph, 0.7)])},
        "leg_left": {"rotation": cycle(P, 8, lambda ph: [-2 - 1.5 * wave(ph, 0.4), 0, -1 * wave(ph, 0.4)])},
        "leg_left_lower": {"rotation": cycle(P, 8, lambda ph: [4 + 3 * wave(ph, 0.4), 0, 0])},
        "foot_left": {"rotation": cycle(P, 8, lambda ph: [-2 - 1.5 * wave(ph, 0.4), 0, 0])},
        "leg_right": {"rotation": cycle(P, 8, lambda ph: [1, 0, -1 * wave(ph, 0.4)])},
        "hair": {"rotation": cycle(P, 8, lambda ph: [1.5 * wave(ph, 0.2), 0, 0])},
        "hair_side_left": _drift(P, 7, 6, 0.1),
        "hair_side_left_tip": _drift(P, 9, 8, 0.25),
        "hair_side_right": _drift(P, 7, 6, 0.3),
        "hair_side_right_tip": _drift(P, 9, 8, 0.45),
        "hair_back_left": _drift(P, 8, 5, 0.05),
        "hair_back_left_tip": _drift(P, 11, 7, 0.2),
        "hair_back_right": _drift(P, 8, 5, 0.35),
        "hair_back_right_tip": _drift(P, 11, 7, 0.5),
        "kelp_head": _drift(P, 8, 6, 0.15),
        "kelp_head_tip": _drift(P, 12, 9, 0.32),
        "kelp_arm_left": _drift(P, 9, 7, 0.2),
        "kelp_arm_right": _drift(P, 9, 7, 0.55),
        "sleeve_rag_left": _drift(P, 8, 5, 0.3),
        "sleeve_rag_right": _drift(P, 8, 5, 0.6),
        "shirt_back": _drift(P, 6, 3, 0.4),
        "belt_rope": _drift(P, 8, 6, 0.3),
        "trouser_rag_left": _drift(P, 4, 7, 0.2),
        "trouser_rag_right": _drift(P, 4, 7, 0.5),
        "coral_fan": _drift(P, 3, 2, 0.2),
        "coral_back_tip": _drift(P, 2, 3, 0.35),
    }

    # ---- walk: a shambling, dragging gait. The left leg steps, the right leg drags on its toes;
    # the trunk lurches over the stepping leg, the head lolls behind, hair and rags trail.
    T = 1.15
    walk = {
        "leg_left": {"rotation": cycle(T, 12, lambda ph: [26 * wave(ph), 0, 0])},
        "leg_left_lower": {"rotation": cycle(T, 12, lambda ph: [36 * max(0.0, wave(ph, -0.15)), 0, 0])},
        "foot_left": {"rotation": cycle(T, 12, lambda ph: [-14 * max(0.0, wave(ph, -0.1)) + 8 * max(0.0, -wave(ph, 0.1)), 0, 0])},
        "leg_right": {"rotation": cycle(T, 12, lambda ph: [6 + 14 * wave(ph, 0.5), 0, 3]),},
        "leg_right_lower": {"rotation": cycle(T, 12, lambda ph: [8 + 10 * max(0.0, wave(ph, 0.35)), 0, 0])},
        "foot_right": {"rotation": cycle(T, 12, lambda ph: [24 + 6 * wave(ph, 0.5), 0, 0])},
        "waist": {"rotation": cycle(T, 12, lambda ph: [0, -6 * wave(ph), -3 * wave(ph, 0.25)]),
                  "position": cycle(T, 12, lambda ph: [0.3 * wave(ph, 0.25), -0.7 * max(0.0, wave(ph, 0.5)), 0])},
        "body": {"rotation": cycle(T, 12, lambda ph: [1.5 + 2 * wave(2 * ph, 0.1), 7 * wave(ph), 5 * wave(ph, 0.25)])},
        "head": {"rotation": cycle(T, 12, lambda ph: [3 * wave(2 * ph, 0.3), -5 * wave(ph), -6 * wave(ph, 0.4)])},
        "jaw": {"rotation": cycle(T, 12, lambda ph: [5 * max(0.0, wave(2 * ph, 0.2)), 0, 0])},
        "arm_left": {"rotation": cycle(T, 12, lambda ph: [7 * wave(ph, 0.5), 0, -2 * wave(ph, 0.25)])},
        "arm_left_lower": {"rotation": cycle(T, 12, lambda ph: [-7 * wave(ph, 0.65), 0, 0])},
        "fingers_left": {"rotation": cycle(T, 12, lambda ph: [6 * wave(ph, 0.7), 0, 0])},
        "arm_right": {"rotation": cycle(T, 12, lambda ph: [-4 * wave(ph), 0, 1.5 * wave(ph, 0.25)])},
        "arm_right_lower": {"rotation": cycle(T, 12, lambda ph: [2 * wave(ph, 0.15), 0, 0])},
        "hair": {"rotation": cycle(T, 12, lambda ph: [2 * wave(2 * ph, 0.2), 0, 0])},
        "hair_side_left": _drift(T, 6, 6, 0.15, (8, 0)),
        "hair_side_left_tip": _drift(T, 8, 8, 0.3, (6, 0)),
        "hair_side_right": _drift(T, 6, 6, 0.65, (8, 0)),
        "hair_side_right_tip": _drift(T, 8, 8, 0.8, (6, 0)),
        "hair_back_left": _drift(T, 6, 4, 0.1, (10, 0)),
        "hair_back_left_tip": _drift(T, 9, 6, 0.25, (8, 0)),
        "hair_back_right": _drift(T, 6, 4, 0.6, (10, 0)),
        "hair_back_right_tip": _drift(T, 9, 6, 0.75, (8, 0)),
        "kelp_head": _drift(T, 8, 6, 0.2, (10, 0)),
        "kelp_head_tip": _drift(T, 10, 8, 0.35, (10, 0)),
        "kelp_arm_left": {"rotation": cycle(T, 12, lambda ph: [14 + 10 * wave(2 * ph), 0, 4 * wave(ph, 0.3)])},
        "kelp_arm_right": {"rotation": cycle(T, 12, lambda ph: [14 + 10 * wave(2 * ph, 0.5), 0, 4 * wave(ph, 0.8)])},
        "sleeve_rag_left": {"rotation": cycle(T, 12, lambda ph: [10 + 8 * wave(2 * ph, 0.2), 0, 0])},
        "sleeve_rag_right": {"rotation": cycle(T, 12, lambda ph: [10 + 8 * wave(2 * ph, 0.7), 0, 0])},
        "shirt_back": {"rotation": cycle(T, 12, lambda ph: [10 + 6 * wave(2 * ph, 0.3), 0, 3 * wave(ph, 0.4)])},
        "belt_rope": {"rotation": cycle(T, 12, lambda ph: [-6 + 10 * wave(2 * ph, 0.3), 0, 6 * wave(ph, 0.3)])},
        "trouser_rag_left": {"rotation": cycle(T, 12, lambda ph: [6 * wave(ph, 0.2), 0, 8 + 6 * wave(2 * ph, 0.25)])},
        "trouser_rag_right": {"rotation": cycle(T, 12, lambda ph: [6 * wave(ph, 0.7), 0, -8 - 6 * wave(2 * ph, 0.75)])},
        "coral_fan": {"rotation": cycle(T, 12, lambda ph: [3 * wave(2 * ph, 0.3), 0, 3 * wave(ph, 0.4)])},
        "coral_back_tip": {"rotation": cycle(T, 12, lambda ph: [2 * wave(2 * ph, 0.35), 0, 3 * wave(ph, 0.45)])},
    }

    # ---- attack: trident jab with a body lunge. The fist drops to the hip and draws back with the
    # shaft level and the prongs forward (wrist keeps the shaft horizontal: hand X = -(arm chain +
    # body X)), the right shoulder winds back, then arm and body drive forward ALONG the shaft and
    # the weight follows into a lunge onto the left foot; hair and rags follow through late.
    ur, lr = ARM_REST_RIGHT[0], FOREARM_REST_RIGHT
    jab = {"wind": (28, -38, -6), "hit": (-62, -8, 10), "over": (-58, -10, 7)}  # upper arm, forearm (absolute), body X
    # -22: the trident's in-hand display leans its shaft ~22 deg off the hand's -Z (measured in game)
    hand = {k: -(u + l + BODY_LEAN + b) - 22 for k, (u, l, b) in jab.items()}
    tm = (0.18, 0.3, 0.4, 0.6)
    swipe = strike(tm, {
        "arm_right": ([jab["wind"][0] - ur, 0, 6], [jab["hit"][0] - ur, 0, -4], [jab["over"][0] - ur, 0, -2]),
        "arm_right_lower": ([jab["wind"][1] - lr, 0, 0], [jab["hit"][1] - lr, 0, 0], [jab["over"][1] - lr, 0, 0]),
        "hand_right": ([hand["wind"], 0, 0], [hand["hit"], 0, 0], [hand["over"], 0, 0]),
        "arm_left": ([14, 0, -6], [-6, 0, 0], [-2, 0, 0]),
        "arm_left_lower": ([10, 0, 0], [-14, 0, 0], [-8, 0, 0]),
        "fingers_left": ([-14, 0, 0], [16, 0, 0], [10, 0, 0]),
        "body": ([jab["wind"][2], 12, 0], [jab["hit"][2], -8, 0], [jab["over"][2], -4, 0]),
        "waist": ([0, 8, 0], [0, -6, 0], [0, -3, 0]),
        "jaw": ([20, 0, 0], [2, 0, 0], [0, 0, 0]),
        "head": ([-10, 8, 0], [4, -6, 0], [0, 0, 0]),
        # lunge: the left foot steps forward and takes the weight, the right leg pushes off
        "leg_left": ([6, 0, 0], [-30, 0, 0], [-26, 0, 0]),
        "leg_left_lower": ([6, 0, 0], [28, 0, 0], [24, 0, 0]),
        "foot_left": ([-4, 0, 0], [2, 0, 0], [2, 0, 0]),
        "leg_right": ([-6, 0, 0], [16, 0, 0], [13, 0, 0]),
        "leg_right_lower": ([12, 0, 0], [6, 0, 0], [8, 0, 0]),
        "foot_right": ([-4, 0, 0], [-16, 0, 0], [-12, 0, 0]),
    })
    swipe["root"] = {"position": kf({0: [0, 0, 0], 0.18: [0, 0, 1], 0.3: [0, -1.2, -2.5], 0.4: [0, -1, -2.2], 0.6: [0, 0, 0]})}
    late = (0, 0.22, 0.36, 0.48, 0.6)                  # secondary motion trails the strike
    for name, amp in (("hair_back_left", 1.0), ("hair_back_right", 0.9), ("kelp_head", 1.1),
                      ("hair_side_left", 0.8), ("hair_side_right", 0.8)):
        swipe[name] = _follow(late, (0, -12 * amp, 22 * amp, 10 * amp, 0))
    for name in ("hair_back_left_tip", "hair_back_right_tip", "kelp_head_tip", "hair_side_left_tip", "hair_side_right_tip"):
        swipe[name] = _follow((0, 0.26, 0.4, 0.52, 0.6), (0, -14, 26, 12, 0))
    swipe["shirt_back"] = _follow(late, (0, -6, 18, 8, 0))
    swipe["belt_rope"] = _follow(late, (0, -10, 24, 8, 0))
    swipe["trouser_rag_left"] = _follow(late, (0, 4, -10, -4, 0))
    swipe["trouser_rag_right"] = _follow(late, (0, -4, 12, 6, 0))
    swipe["coral_fan"] = _follow(late, (0, -6, 10, 4, 0))
    _hang_all(swipe)

    # ---- surge: crouch and rear back with both arms overhead, then hurl the wave forward
    surge = {
        "arm_left": {"rotation": kf({0: [0, 0, 0], 0.5: [-72, 0, -15], 0.75: [45, 0, 0], 0.85: [50, 0, 0], 1.1: [0, 0, 0]})},
        "arm_left_lower": {"rotation": kf({0: [0, 0, 0], 0.5: [12, 0, 0], 0.75: [16, 0, 0], 0.85: [14, 0, 0], 1.1: [0, 0, 0]})},
        "fingers_left": {"rotation": kf({0: [0, 0, 0], 0.5: [-30, 0, 0], 0.75: [-24, 0, 0], 1.1: [0, 0, 0]})},
        "arm_right": {"rotation": kf({0: [0, 0, 0], 0.5: [-60, 0, 15], 0.75: [55, 0, 0], 0.85: [60, 0, 0], 1.1: [0, 0, 0]})},
        "body": {"rotation": kf({0: [0, 0, 0], 0.5: [-20, 0, 0], 0.75: [23, 0, 0], 0.85: [19, 0, 0], 1.1: [0, 0, 0]})},
        "head": {"rotation": kf({0: [0, 0, 0], 0.5: [-25, 0, 0], 0.75: [-5, 0, 0], 1.1: [0, 0, 0]})},
        "jaw": {"rotation": kf({0: [0, 0, 0], 0.5: [22, 0, 0], 0.8: [20, 0, 0], 1.1: [0, 0, 0]})},
        "leg_left": {"rotation": kf({0: [0, 0, 0], 0.5: [-16, 0, 0], 0.75: [-32, 0, 0], 0.85: [-30, 0, 0], 1.1: [0, 0, 0]})},
        "leg_left_lower": {"rotation": kf({0: [0, 0, 0], 0.5: [30, 0, 0], 0.75: [24, 0, 0], 0.85: [22, 0, 0], 1.1: [0, 0, 0]})},
        "foot_left": {"rotation": kf({0: [0, 0, 0], 0.5: [-14, 0, 0], 0.75: [8, 0, 0], 1.1: [0, 0, 0]})},
        "leg_right": {"rotation": kf({0: [0, 0, 0], 0.5: [-12, 0, 0], 0.75: [18, 0, 0], 0.85: [16, 0, 0], 1.1: [0, 0, 0]})},
        "leg_right_lower": {"rotation": kf({0: [0, 0, 0], 0.5: [28, 0, 0], 0.75: [8, 0, 0], 1.1: [0, 0, 0]})},
        "foot_right": {"rotation": kf({0: [0, 0, 0], 0.5: [-16, 0, 0], 0.75: [-20, 0, 0], 1.1: [0, 0, 0]})},
        "antler_left": {"rotation": kf({0: [0, 0, 0], 0.5: [0, 0, -12], 0.75: [0, 0, 12], 1.1: [0, 0, 0]})},
        "antler_right": {"rotation": kf({0: [0, 0, 0], 0.5: [0, 0, 12], 0.75: [0, 0, -12], 1.1: [0, 0, 0]})},
        "coral_fan": {"rotation": kf({0: [0, 0, 0], 0.5: [12, 0, 6], 0.75: [-14, 0, -6], 1.1: [0, 0, 0]})},
        "kelp_head": {"rotation": kf({0: [0, 0, 0], 0.5: [-10, 0, 0], 0.8: [35, 0, 0], 1.1: [0, 0, 0]})},
        "kelp_head_tip": {"rotation": kf({0: [0, 0, 0], 0.55: [-14, 0, 0], 0.85: [30, 0, 0], 1.1: [0, 0, 0]})},
        "root": {"position": kf({0: [0, 0, 0], 0.5: [0, -1.5, 1], 0.75: [0, 0, -3], 1.1: [0, 0, 0]})},
    }
    for name in ("hair_back_left", "hair_back_right", "hair_side_left", "hair_side_right"):
        surge[name] = {"rotation": kf({0: [0, 0, 0], 0.5: [-8, 0, 0], 0.8: [30, 0, 0], 0.95: [14, 0, 0], 1.1: [0, 0, 0]})}
    for name in ("hair_back_left_tip", "hair_back_right_tip", "hair_side_left_tip", "hair_side_right_tip"):
        surge[name] = {"rotation": kf({0: [0, 0, 0], 0.55: [-10, 0, 0], 0.85: [28, 0, 0], 1.0: [10, 0, 0], 1.1: [0, 0, 0]})}
    surge["shirt_back"] = {"rotation": kf({0: [0, 0, 0], 0.5: [-10, 0, 0], 0.8: [24, 0, 0], 1.1: [0, 0, 0]})}

    # ---- bend: wide stance, arms sweep down and back, then push the water forward
    bend = {
        "arm_left": {"rotation": kf({0: [0, 0, 0], 0.25: [55, 0, -40], 0.42: [-38, 0, -8], 0.55: [-33, 0, -4], 0.8: [0, 0, 0]})},
        "arm_left_lower": {"rotation": kf({0: [0, 0, 0], 0.25: [14, 0, 0], 0.42: [12, 0, 0], 0.55: [10, 0, 0], 0.8: [0, 0, 0]})},
        "fingers_left": {"rotation": kf({0: [0, 0, 0], 0.25: [10, 0, 0], 0.42: [-32, 0, 0], 0.8: [0, 0, 0]})},
        "arm_right": {"rotation": kf({0: [0, 0, 0], 0.25: [60, 0, 40], 0.42: [-35, 0, 8], 0.55: [-30, 0, 4], 0.8: [0, 0, 0]})},
        "body": {"rotation": kf({0: [0, 0, 0], 0.25: [-10, 0, 0], 0.42: [12, 0, 0], 0.8: [0, 0, 0]})},
        "head": {"rotation": kf({0: [0, 0, 0], 0.25: [-8, 0, 0], 0.42: [6, 0, 0], 0.8: [0, 0, 0]})},
        "jaw": {"rotation": kf({0: [0, 0, 0], 0.25: [16, 0, 0], 0.42: [24, 0, 0], 0.8: [0, 0, 0]})},
        "leg_left": {"rotation": kf({0: [0, 0, 0], 0.25: [-10, 0, -9], 0.42: [-12, 0, -9], 0.8: [0, 0, 0]})},
        "leg_left_lower": {"rotation": kf({0: [0, 0, 0], 0.25: [18, 0, 0], 0.42: [20, 0, 0], 0.8: [0, 0, 0]})},
        "foot_left": {"rotation": kf({0: [0, 0, 0], 0.25: [-8, 0, 9], 0.42: [-8, 0, 9], 0.8: [0, 0, 0]})},
        "leg_right": {"rotation": kf({0: [0, 0, 0], 0.25: [-10, 0, 9], 0.42: [-12, 0, 9], 0.8: [0, 0, 0]})},
        "leg_right_lower": {"rotation": kf({0: [0, 0, 0], 0.25: [18, 0, 0], 0.42: [20, 0, 0], 0.8: [0, 0, 0]})},
        "foot_right": {"rotation": kf({0: [0, 0, 0], 0.25: [-8, 0, -9], 0.42: [-8, 0, -9], 0.8: [0, 0, 0]})},
        "root": {"position": kf({0: [0, 0, 0], 0.25: [0, -1.2, 0], 0.42: [0, -1.4, -0.5], 0.8: [0, 0, 0]})},
        "kelp_head": {"rotation": kf({0: [0, 0, 0], 0.3: [-8, 0, 0], 0.5: [20, 0, 0], 0.8: [0, 0, 0]})},
    }
    for name in ("hair_back_left", "hair_back_right", "hair_side_left", "hair_side_right"):
        bend[name] = {"rotation": kf({0: [0, 0, 0], 0.3: [-6, 0, 0], 0.5: [16, 0, 0], 0.8: [0, 0, 0]})}
    for bones_ in (surge, bend):
        _straighten_right(bones_)
        _hang_all(bones_)

    # ---- hurt: the corpse jolts back, knees buckle, jaw drops, hair whips
    hurt = {
        "body": {"rotation": kf({0: [0, 0, 0], 0.08: [-8, 10, 0], 0.18: [4, -6, 0], 0.3: [0, 0, 0]})},
        "head": {"rotation": kf({0: [0, 0, 0], 0.08: [-12, 6, 0], 0.3: [0, 0, 0]})},
        "jaw": {"rotation": kf({0: [0, 0, 0], 0.1: [20, 0, 0], 0.3: [0, 0, 0]})},
        "arm_left": {"rotation": kf({0: [0, 0, 0], 0.08: [14, 0, -8], 0.3: [0, 0, 0]})},
        "arm_left_lower": {"rotation": kf({0: [0, 0, 0], 0.1: [12, 0, 0], 0.3: [0, 0, 0]})},
        "arm_right": {"rotation": kf({0: [0, 0, 0], 0.08: [8, 0, 6], 0.3: [0, 0, 0]})},
        "leg_left": {"rotation": kf({0: [0, 0, 0], 0.1: [-8, 0, 0], 0.3: [0, 0, 0]})},
        "leg_left_lower": {"rotation": kf({0: [0, 0, 0], 0.1: [14, 0, 0], 0.3: [0, 0, 0]})},
        "leg_right": {"rotation": kf({0: [0, 0, 0], 0.1: [-6, 0, 0], 0.3: [0, 0, 0]})},
        "leg_right_lower": {"rotation": kf({0: [0, 0, 0], 0.1: [12, 0, 0], 0.3: [0, 0, 0]})},
        "root": {"position": kf({0: [0, 0, 0], 0.1: [0, -0.8, 0.6], 0.3: [0, 0, 0]})},
    }
    for name in ("hair_back_left", "hair_back_right", "kelp_head", "hair_side_left", "hair_side_right"):
        hurt[name] = {"rotation": kf({0: [0, 0, 0], 0.1: [-14, 0, 0], 0.2: [8, 0, 0], 0.3: [0, 0, 0]})}
    _hang_all(hurt)

    # ---- death: the knees give way, the corpse slumps forward and topples onto its side; the arms
    # flop, the jaw falls open, hair and kelp settle toward the ground
    D = 1.0
    death = {
        "root": {"rotation": kf({0: [0, 0, 0], 0.3: [0, 0, 4], 0.55: [0, 0, 94], 0.68: [0, 0, 88], 0.8: [0, 0, 90], D: [0, 0, 90]}),
                 "position": kf({0: [0, 0, 0], 0.3: [0, -2.5, 0], 0.55: [0, 3, 0], D: [0, 3, 0]})},
        "body": {"rotation": kf({0: [0, 0, 0], 0.3: [18, 0, 0], 0.55: [12, 0, 0], D: [8, 0, 0]})},
        "head": {"rotation": kf({0: [0, 0, 0], 0.3: [14, 0, 0], 0.6: [6, 0, -10], 0.75: [4, 0, -22], D: [4, 0, -20]})},
        "jaw": {"rotation": kf({0: [0, 0, 0], 0.4: [24, 0, 0], D: [20, 0, 0]})},
        "leg_left": {"rotation": kf({0: [0, 0, 0], 0.3: [-30, 0, 0], 0.55: [-20, 0, 0], D: [-14, 0, 0]})},
        "leg_left_lower": {"rotation": kf({0: [0, 0, 0], 0.3: [55, 0, 0], 0.55: [40, 0, 0], D: [30, 0, 0]})},
        "foot_left": {"rotation": kf({0: [0, 0, 0], 0.3: [-20, 0, 0], D: [10, 0, 0]})},
        "leg_right": {"rotation": kf({0: [0, 0, 0], 0.3: [-24, 0, 0], 0.55: [-8, 0, 0], D: [-4, 0, 0]})},
        "leg_right_lower": {"rotation": kf({0: [0, 0, 0], 0.3: [48, 0, 0], 0.55: [22, 0, 0], D: [16, 0, 0]})},
        "foot_right": {"rotation": kf({0: [0, 0, 0], 0.3: [-18, 0, 0], D: [12, 0, 0]})},
        "arm_left": {"rotation": kf({0: [0, 0, 0], 0.4: [30, 0, -10], 0.65: [62, 0, 18], D: [60, 0, 24]})},
        "arm_left_lower": {"rotation": kf({0: [0, 0, 0], 0.4: [10, 0, 0], 0.65: [18, 0, 0], D: [16, 0, 0]})},
        "fingers_left": {"rotation": kf({0: [0, 0, 0], 0.5: [-20, 0, 0], D: [-24, 0, 0]})},
        "arm_right": {"rotation": kf({0: [0, 0, 0], 0.4: [10, 0, 10], 0.65: [24, 0, 12], D: [22, 0, 10]})},
        # the trident elbow gives way: the forearm sags, the fist stays shut on the shaft
        "arm_right_lower": {"rotation": kf({0: [0, 0, 0], 0.4: [20, 0, 0], 0.65: [40, 0, 0], D: [38, 0, 0]})},
    }
    for name, z in (("hair_side_left", -40), ("hair_side_right", -40), ("hair_back_left", -35),
                    ("hair_back_right", -35), ("kelp_head", -45)):
        death[name] = {"rotation": kf({0: [0, 0, 0], 0.3: [-10, 0, 0], 0.6: [10, 0, z * 1.15], 0.75: [6, 0, z], D: [6, 0, z]})}
    for name in ("kelp_head_tip", "hair_back_left_tip", "hair_back_right_tip"):
        death[name] = {"rotation": kf({0: [0, 0, 0], 0.65: [0, 0, -30], 0.8: [0, 0, -20], D: [0, 0, -22]})}
    _hang_all(death)

    return {"idle": clip(P, idle, loop=True), "walk": clip(T, walk, loop=True), "attack": clip(0.6, swipe),
            "surge": clip(1.1, surge), "bend": clip(0.8, bend), "hurt": clip(0.3, hurt),
            "death": clip(D, death, loop="hold_on_last_frame")}


# ---------------------------------------------------------------------------------------- texture
# vanilla drowned palette (drowned.png / drowned_outer_layer.png), extended into ramps
SKIN = ["#183631", "#27514b", "#3b5e5d", "#4b736d", "#56847e", "#6aa596"]
BLOAT = ["#304a44", "#4f6d63", "#68877a", "#7f9d8d", "#9bb7a4", "#bcd1bd"]   # waterlogged belly
VEIN = "#203f3b"
BRUISE = "#3e3c55"                                                         # marbling on the belly
NAIL = "#a9b59c"
TOOTH, TOOTH_DARK = "#d6cfa8", "#8c8668"
MOUTH, MOUTH_ROOF = "#0c1a17", "#3a2226"
SOCKET = "#0d1f1b"
EYE_GLOW, EYE_HI, EYE_RIM = "#31d0d0", "#c4fff0", "#1f8a92"
SHIRT = ["#2a1a10", "#46301f", "#583d2b", "#6a4a33", "#7f5e40"]
TROUSER = ["#1a222c", "#28333f", "#364554", "#465868", "#5b6f80"]
ROPE = ["#2e261b", "#4a3f2c", "#62553c", "#7a6b4c", "#958463"]
WEED = ["#173f0c", "#226000", "#2c7a06", "#3a9412", "#5fb85a"]
HAIR = ["#0c2412", "#14381a", "#1d4c22", "#286230", "#3f8444"]   # dark wet seaweed hair
PINK = ["#5c1230", "#a8285a", "#e0558a", "#ff8db4", "#ffd2e2"]      # staghorn / thigh stub / back coral
PURPLE = ["#2c1048", "#5c2a8c", "#8a4cc4", "#b884ec", "#ecd2ff"]    # right staghorn, sea fan
ORANGE = ["#6a2208", "#b8471a", "#ea7a2a", "#ffa850", "#ffe27a"]    # sun coral (yellow polyps)
BRAIN = ["#5e1c2c", "#9c3a4c", "#d46a78", "#f4a0a4", "#ffd6cc"]     # rosy brain coral
BARN = ["#33302a", "#625e54", "#837d70", "#a6a091", "#c4beae"]

_FACE = {(0, 0, -1): "north", (0, 0, 1): "south", (1, 0, 0): "west", (-1, 0, 0): "east",
         (0, 1, 0): "up", (0, -1, 0): "down"}


def _ctx(bone: str, cube: dict, tx: int, ty: int, p, n) -> SimpleNamespace:
    face = _FACE[tuple(n)]
    uv = cube["uv"][face]
    i, j = tx - int(uv["uv"][0]), ty - int(uv["uv"][1])
    w, h = int(uv["uv_size"][0]), int(uv["uv_size"][1])
    (x0, y0, z0), (sx, sy, sz) = cube["origin"], cube["size"]
    d = w / (sx if face in ("north", "south", "up", "down") else sz) if w else 1
    off = {"north": 0, "west": sx, "south": sx + sz, "east": 2 * sx + sz}.get(face, 0)
    return SimpleNamespace(bone=bone, face=face, i=i, j=j, w=w, h=h, d=d, side=face not in ("up", "down"),
                           a=int(off + i / d), ring=2 * (sx + sz), x=_m.floor(p[0]), y=_m.floor(p[1]), z=_m.floor(p[2]),
                           px=p[0], py=p[1], pz=p[2], hx=_m.floor(p[0] * 2), hy=_m.floor(p[1] * 2), hz=_m.floor(p[2] * 2),
                           left=p[0] > 0, cube=cube, x0=x0, y0=y0, z0=z0, x1=x0 + sx, y1=y0 + sy, z1=z0 + sz,
                           top=p[1] > y0 + sy - 1 / d, bottom=p[1] < y0 + 1 / d)


def _shade(c, ramp, base=3, top_lit=True, bottom_ao=True):
    if c.face == "up":
        return _c(ramp[min(base + 1, len(ramp) - 1)])
    if c.face == "down":
        return _c(ramp[max(base - 2, 0)])
    if top_lit and c.top:
        return _c(ramp[min(base + 1, len(ramp) - 1)])
    if bottom_ao and c.bottom:
        return _c(ramp[base - 1])
    return _c(ramp[base])


# ---- skin
# hand-placed veins per bone: (start column on the ring, top row, bottom row); they wander by
# one pixel every couple of rows and fork once
VEINS = {
    "arm_left": [(1, 16, 18), (7, 16, 18)],
    "arm_right": [(2, 16, 18), (9, 16, 18)],
    "arm_left_lower": [(1, 12, 15), (8, 12, 15)],
    "arm_right_lower": [(2, 12, 15), (10, 12, 15)],
    "leg_left_lower": [(1, 2, 5), (7, 2, 5)],
    "leg_right_lower": [(2, 2, 5), (9, 2, 5)],
    "body": [(3, 18, 23), (15, 18, 23), (21, 19, 23)],
}
# deliberate barnacle crowns painted onto skin: bone -> [(face, col, row)] centre of a plus shape
BARNACLES = {
    "leg_left_lower": [("north", 1, 1)],
    "arm_right_lower": [("east", 1, 2)],
}


def _vein(c) -> bool:
    for a0, top, bottom in VEINS.get(c.bone, ()):
        if not (bottom >= c.y >= top):
            continue
        drift = (0, 0, 1, 1, 1, 0, 0, -1, -1)[(bottom - c.y) % 9]
        if (c.a - a0 - drift) % c.ring == 0:
            return True
        if c.y == top + 1 and (c.a - a0 - drift - 1) % c.ring == 0:  # short fork at the upper end
            return True
    return False


def _barnacle(c):
    for face, ci, cj in BARNACLES.get(c.bone, ()):
        if c.face != face:
            continue
        di, dj = c.i - ci, c.j - cj
        if di == 0 and dj == 0:
            return _c(BARN[0])
        if abs(di) + abs(dj) == 1:
            return _c(BARN[3] if dj < 0 or di < 0 else BARN[2])
    return None


def _patch(c, ramp, seed_extra=0):
    """Wet sheen / rot: one 2-3 px patch per 4x4 cell of the ring (coarse cells, no per-texel noise)."""
    seed = sum(map(ord, c.bone)) + seed_extra
    ca, cy = c.a // 4, c.y // 4
    kind = _h(ca, cy, seed, 1)
    if kind > 0.55:
        oa, oy = int(_h(ca, cy, seed, 2) * 3), int(_h(ca, cy, seed, 3) * 3)
        da, dy = c.a - (ca * 4 + oa), (cy * 4 + 3 - oy) - c.y
        shape = ((0, 0), (1, 0), (0, 1)) if kind < 0.72 else ((0, 0), (1, 0))
        if (da, dy) in shape:
            return _c(ramp[4] if kind > 0.72 else ramp[2])
    return None


def _skin(c, top_lit=True, bottom_ao=True):
    b = _barnacle(c)
    if b:
        return b
    if not c.side:
        return _shade(c, SKIN)
    if top_lit and c.top:
        return _c(SKIN[4])
    if bottom_ao and c.bottom:
        return _c(SKIN[2])
    if _vein(c):
        return _c(VEIN)
    return _patch(c, SKIN) or _c(SKIN[3])


def _torso(c):
    """Abdomen, bloated belly, sunken chest (seen through the shirt holes) and neck."""
    (sx, sy, sz) = c.cube["size"]
    if (sx, sy, sz) == (6, 4, 1):                              # bloated belly
        if c.face == "north":
            if (c.x, c.y) == (0, 14):
                return _c(BLOAT[0])                            # navel
            if (c.x, c.y) in ((-2, 15), (-2, 14), (-3, 13), (1, 13)):
                return _c(BRUISE)                              # one forked vein
            if c.y == 16:
                return _c(BLOAT[4])                            # lit upper curve
            if c.y == 12:
                return _c(BLOAT[1])                            # underside fold
            if (c.x, c.y) == (1, 15):
                return _c(BLOAT[5])                            # wet shine
            return _c(BLOAT[3] if -2 <= c.x <= 1 else BLOAT[2])
        if c.face == "down":
            return _c(BLOAT[0])
        return _shade(c, BLOAT, 2)
    if (sx, sy, sz) == (7, 5, 4):                              # abdomen
        if c.face == "down":
            return _c(SKIN[0])
        if c.face == "south":
            return _skin(c, top_lit=False)
        return _c(BLOAT[2] if c.y >= 15 else BLOAT[1])
    if (sx, sy, sz) == (9, 7, 5):                              # sunken chest with ribs
        if c.face in ("north", "south") and c.y in (18, 20, 22) and abs(c.px) > 0.8:
            return _c(SKIN[2])
        if c.face in ("north", "south") and c.y in (19, 21) and abs(c.px) > 0.8:
            return _c(SKIN[4])
        return _skin(c, bottom_ao=False)
    return _skin(c, top_lit=False)                             # neck


# ---- head (density 2: hx/hy are half-pixel coordinates)
def _skull(c):
    hx, hy = c.hx, c.hy
    if c.face == "north":
        ax = hx if hx >= 0 else -hx - 1                       # mirrored half-pixel column 0..7
        if 56 <= hy <= 57 and ax <= 7:                        # eye sockets (y 28..29)
            if ax in (3, 4) and hy == 57 or ax in (2, 3, 4, 5) and hy == 56:
                eye = EYE_HI if (ax, hy) == (3, 57) else EYE_GLOW if ax in (3, 4) else EYE_RIM
                return (_c(eye), True)
            return _c(SOCKET)
        if 54 <= hy <= 55:                                    # under the sockets, beside the nose
            return _c(SKIN[1] if ax in (2, 3) else SKIN[2])
        if hy == 53:
            return _c(SKIN[2])                                # upper lip
        if hy == 52:
            return _c(MOUTH if ax <= 4 else SKIN[1])          # mouth corner shadow
        if hy >= 62:
            return _c(SKIN[4])
        if hy == 60 and ax in (1, 6):
            return _c(SKIN[2])                                # forehead creases
        return _c(SKIN[3])
    if c.face == "down":
        return _c(MOUTH_ROOF if abs(c.px) < 3 and c.pz < 1.5 else SKIN[1])
    if c.face == "up":
        return _c(SKIN[3])
    if c.face in ("east", "west"):
        if c.face == "west" and abs(c.py - 29.5) + abs(c.pz) < 2.2:
            return _c(PINK[3] if (c.hy + c.hz) % 2 else PINK[1])   # coral crust round the staghorn root
        if c.face == "east" and abs(c.py - 30.5) + abs(c.pz - 0.5) < 1.8:
            return _c(PURPLE[3] if (c.hy + c.hz) % 2 else PURPLE[1])
        if c.py > 30.5:
            return _c(HAIR[1] if (c.hz % 3) else HAIR[0])     # hair roots under the cap
        if c.pz < -2 and c.py < 28:
            return _c(SKIN[2])                                # hollow cheek
        if (c.hz, c.hy) in ((2, 55), (3, 55), (2, 54)):
            return _c(SKIN[0])                                # rot hole behind the jaw hinge
        if c.hy == 52:
            return _c(SKIN[2])
        if (c.hz + c.hy) % 7 == 0 and c.py < 30:
            return _c(SKIN[4])                                # wet glints
        return _c(SKIN[3])
    # back of the skull: hair roots and strands painted down from the cap
    if c.py > 29 or (c.hx % 3 == 0 and c.py > 27):
        return _c(HAIR[1] if c.hx % 2 else HAIR[2])
    return _c(SKIN[2])


def _brow(c):
    if c.face == "down":
        return _c(SKIN[0])
    if c.face == "up":
        return _c(SKIN[4])
    if c.face == "north":
        ax = c.hx if c.hx >= 0 else -c.hx - 1
        if c.hy == 59:
            return _c(SKIN[5] if ax in (2, 5) else SKIN[4])
        return _c(SKIN[2] if ax in (0, 7) else SKIN[3])
    return _c(SKIN[3])


def _cheek(c):
    if c.face == "up":
        return _c(SKIN[4])
    if c.face == "down":
        return _c(SKIN[1])
    if c.face == "north":
        return _c(SKIN[4] if c.hy == 55 else SKIN[3])
    return _c(SKIN[2])


def _nose(c):
    if c.face == "north":
        if c.hy == 54 and c.hx in (-2, 1):
            return _c(MOUTH)                                  # rotted nostrils
        if c.hy == 54:
            return _c(SKIN[2])
        if c.hx in (-1, 0) and c.hy >= 56:
            return _c(SKIN[5] if c.hy == 57 else SKIN[4])     # wet bridge
        return _c(SKIN[3])
    if c.face == "down":
        return _c(SKIN[0])
    if c.face == "up":
        return _c(SKIN[4])
    return _c(SKIN[2])


def _ear(c):
    if c.face in ("west", "east"):
        return _c(SKIN[1] if c.j in (1, 2) and c.i in (1, 2) else SKIN[3])
    return _shade(c, SKIN, 3)


def _teeth(c):
    if c.face not in ("north", "south"):
        return None
    col = c.i if c.face == "north" else c.w - 1 - c.i
    upper = c.bone == "head"
    # broken row: tooth widths and gaps in half pixels across 5 px
    pattern = "TT.T.TT..TT" if upper else "T.TT.T..TTT"
    if col >= len(pattern) or pattern[col] != "T":
        return None
    if upper:
        return _c(TOOTH if c.j == 0 or col % 4 else TOOTH_DARK)
    return _c(TOOTH if c.j == 1 else TOOTH_DARK)


def _jaw(c):
    if c.cube["size"][2] == 0:
        return _teeth(c)
    if c.face == "up":
        if abs(c.px) < 1.5 and c.pz > -2 and c.pz < 1.5:
            return _c("#4a2a2c")                              # swollen tongue
        return _c(MOUTH)
    if c.face == "north":
        if c.hy == 51:
            return _c(SKIN[2])                                # lower lip
        if c.hy == 48:
            return _c(SKIN[1])
        ax = c.hx if c.hx >= 0 else -c.hx - 1
        return _c(SKIN[3] if ax <= 2 else SKIN[2])
    if c.face == "down":
        return _c(SKIN[1])
    if c.face in ("east", "west"):
        return _c(SKIN[3] if c.hy == 51 else SKIN[2])
    return _c(SKIN[1])


def _head(c):
    size = tuple(c.cube["size"])
    if size == (8, 6, 7):
        return _skull(c)
    if size == (8, 1, 1):
        return _brow(c)
    if size == (2, 1, 1):
        return _cheek(c)
    if size == (2, 2, 1):
        return _nose(c)
    if size == (1, 2, 1):
        return _ear(c)
    return _teeth(c)


def _hair(c):
    """Seaweed hair cap: strand crests on top, ragged fringe edge; temple locks hang over the ears."""
    if tuple(c.cube["size"]) == (1, 3, 1):                    # temple lock
        if c.face in ("up", "down"):
            return _c(HAIR[1])
        if c.bottom:
            return _c(HAIR[0])
        return _c(HAIR[3] if c.top else HAIR[2] if c.face in ("north", "west", "east") else HAIR[1])
    if c.face == "down":
        return _c(HAIR[0])
    if c.face == "up":
        if c.x == -1 or (c.x, c.z) in ((-3, -2), (-3, -1), (2, 1), (2, 2), (1, 3)):
            return _c(HAIR[0])                                # parting and gaps between strands
        if (c.x, c.z) in ((1, -3), (-3, 1), (3, -1)):
            return _c(HAIR[4])                                # wet shine
        if (c.x, c.z) in ((0, -4), (0, -3), (2, -4), (-4, 0), (-4, 1), (-2, -3), (3, 2), (0, 1), (0, 2)):
            return _c(HAIR[3])
        return _c(HAIR[2] if c.x in (-4, -2, 0, 2) else HAIR[1])
    if c.j == 0:
        return _c(HAIR[3] if c.a % 3 == 0 else HAIR[2])
    if c.a % 4 == 2:
        return None                                           # ragged lower edge between strands
    return _c(HAIR[1] if c.a % 3 else HAIR[0])


def _strand(c):
    """Hanging seaweed strand: lighter crest on the outer faces, darker toward the tip."""
    if c.face == "up":
        return _c(HAIR[3])
    if c.face == "down":
        return _c(HAIR[0])
    tip = c.bone.endswith("_tip")
    if tip and c.bottom:
        return _c(HAIR[0])
    if c.y % 3 == 0:
        return _c(HAIR[4] if c.face in ("north", "west", "east") and not tip else HAIR[3])
    return _c(HAIR[2] if c.face in ("north", "west", "south") else HAIR[1])


# ---- cloth
FRONT_HEM = {-5: 17, -4: 18, -3: 17, -2: 19, -1: 18, 0: 18, 1: 20, 2: 19, 3: 17, 4: 18}
BACK_HEM = {-5: 18, -4: 17, -3: 18, -2: 17, -1: 18, 0: 19, 1: 17, 2: 18, 3: 17, 4: 17}
SIDE_HEM = [18, 17, 18, 19, 17, 18]
SHIRT_HOLES = {("north", -3, 21), ("north", -3, 22), ("north", 2, 21), ("south", -1, 21), ("south", 0, 21),
               ("south", 0, 22), ("south", 2, 20), ("west", 0, 21)}
# kelp strand caught diagonally across the chest (x, y) and its light nodes
CHEST_KELP = [(4, 24), (3, 23), (3, 22), (2, 21), (2, 20)]


def _shirt(c):
    if c.face == "down":
        return None
    if c.face == "up":
        if -2 <= c.px <= 2 and -1.5 <= c.pz <= 2:
            return None                                       # open neck
        return _c(SHIRT[4] if abs(c.px) > 3.5 else SHIRT[3])
    col = c.x if c.face in ("north", "south") else c.z
    if (c.face, col, c.y) in SHIRT_HOLES:
        return None
    if c.face == "north":
        hem = FRONT_HEM.get(c.x, 18)
        if c.y >= 22 and -1 <= c.x <= 0 or c.y == 23 and c.x in (-2, 1):
            return None                                       # torn neckline shows the throat
        if (c.x, c.y) in CHEST_KELP:
            return _c(WEED[4] if c.y in (23, 20) else WEED[2])
    elif c.face == "south":
        hem = BACK_HEM.get(c.x, 18)
    else:
        hem = SIDE_HEM[min(c.i, 5)]
    if c.y < hem:
        return None
    if c.y == hem:
        return _c(SHIRT[0])                                   # frayed torn edge
    if c.y >= 23:
        return _c(SHIRT[4])                                   # lit shoulders
    if c.face in ("north", "south") and c.x in (-3, 2) and c.y <= 22:
        return _c(SHIRT[1])                                   # folds hanging from the shoulders
    if c.face in ("north", "south") and c.x in (-2, 3) and c.y <= 21:
        return _c(SHIRT[3])                                   # lit side of the folds
    if c.y == hem + 1:
        return _c(SHIRT[1])
    return _c(SHIRT[2] if c.y < 21 else SHIRT[3])


def _rag(c, ramp):
    """Hanging torn panel: AO under the hem it hangs from, fold line, stepped torn bottom edge."""
    if c.face not in ("north", "south"):
        return None
    cut = (0, 1, 0, 2, 1, 0, 1)[(c.i + (2 if c.left else 0)) % 7]
    if c.j >= c.h - cut:
        return None
    if c.j == c.h - cut - 1:
        return _c(ramp[0])
    if c.j == 0:
        return _c(ramp[1])
    if c.i % 3 == 1:
        return _c(ramp[1] if c.face == "north" else ramp[2])
    return _c(ramp[3] if c.face == "north" and c.j == 1 else ramp[2])


def _sleeve(c):
    if c.face == "down":
        return None
    if c.face == "up":
        return _c(SHIRT[4])
    hem = (20, 19, 21, 20, 19, 21, 20, 19, 21, 20, 19, 20, 21, 19, 20, 19)[(c.a + (5 if c.left else 0)) % 16]
    if c.y < hem:
        return None
    if c.y == hem:
        return _c(SHIRT[0])
    if c.top:
        return _c(SHIRT[4])
    return _c(SHIRT[1] if c.a % 4 == 1 else SHIRT[3] if c.y >= 22 else SHIRT[2])


def _trousers(c):
    if c.face in ("down", "up"):
        return None
    hem = (7, 7, 6, 6, 7, 8, 8, 7)[((c.a + (3 if c.left else 0)) // 2) % 8]   # torn in 2 px steps
    if c.face == "north" and c.y == 8 and c.x in ((1, 2) if c.left else (-3, -2)):
        return None                                           # hole over the knee
    if c.y < hem:
        return None
    if c.y == hem:
        return _c(TROUSER[1])                                 # frayed edge
    inner = (c.face == "east" and c.left) or (c.face == "west" and not c.left)
    if c.y == 11 or inner:
        return _c(TROUSER[1])                                 # AO under the seat / inner leg
    if c.face == "north" and c.a % 4 == 2 and c.y <= 9:
        return _c(TROUSER[1])                                 # knee crease
    return _c(TROUSER[3] if c.y == 10 else TROUSER[2])


def _waist(c):
    size = tuple(c.cube["size"])
    if size == (9, 3, 5):                                     # trouser seat
        if c.face == "up":
            return _c(TROUSER[1])
        if c.face == "down":
            return _c(TROUSER[0])
        if c.face in ("north", "south") and abs(c.px) < 0.6:
            return _c(TROUSER[0])                             # seam
        if c.top:
            return _c(TROUSER[1])                             # AO under the belt
        return _c(TROUSER[2] if c.y == 10 else TROUSER[3])
    if size == (10, 1, 6):                                    # rope belt, twisted
        if c.face == "up":
            return _c(ROPE[3])
        if c.face == "down":
            return _c(ROPE[0])
        return _c(ROPE[3] if c.a % 3 == 0 else ROPE[2] if c.a % 3 == 1 else ROPE[1])
    # knot
    if c.face == "up":
        return _c(ROPE[4])
    if c.face == "down":
        return _c(ROPE[0])
    return _c(ROPE[3] if (c.i + c.j) % 2 == 0 else ROPE[1])


def _rope_end(c):
    if c.face in ("up", "down"):
        return _c(ROPE[1])
    if c.bottom:
        return _c(ROPE[4])                                    # frayed pale end
    return _c(ROPE[2] if (c.y + c.a) % 2 else ROPE[1])


# ---- reef
def _branch(c, ramp, tip_cells=()):
    """Coral branch: lit tops, polyp dot grid on the sides, pale tips at branch ends."""
    if (c.x, c.y) in tip_cells or (c.x, c.y, c.face) in tip_cells:
        return _c(ramp[4])
    if c.face == "up":
        return _c(ramp[3])
    if c.face == "down":
        return _c(ramp[0])
    if (c.a + 2 * c.y) % 3 == 0:
        return _c(ramp[3])                                    # polyp
    return _c(ramp[2] if c.j == 0 else ramp[1])


def _antler(c):
    tips = {"antler_left": {(5, 31), (6, 28)}, "antler_left_tip": {(8, 31), (10, 30), (9, 29)},
            "antler_right": {(-6, 32)}, "antler_right_tip": {(-9, 31), (-9, 30)},
            "coral_back": {(4, 25)}, "coral_back_tip": {(2, 27), (0, 28), (1, 27)}}[c.bone]
    ramp = PURPLE if "right" in c.bone else PINK
    return _branch(c, ramp, tips)


def _tube(c):
    """Sun coral: orange tubes, dark mouths with a ring of yellow polyps on top; a crusted base."""
    (x0, y0, z0), (sx, sy, sz) = c.cube["origin"], c.cube["size"]
    if sy == 1:                                               # encrusted base on the shoulder
        if c.face == "up":
            return _c(ORANGE[1] if (c.x + c.z) % 2 else ORANGE[0])
        return _c(ORANGE[0])
    if c.face == "up":
        if sx >= 2 and sz >= 2 and (c.i, c.j) == (1, 1):
            return _c(ORANGE[0])
        return _c(ORANGE[4])
    if c.face == "down":
        return _c(ORANGE[0])
    if c.j == 0:
        return _c(ORANGE[4] if c.a % 2 == 0 else ORANGE[3])  # polyp rim
    if c.j == c.h - 1:
        return _c(ORANGE[0])                                   # AO at the shoulder
    return _c(ORANGE[2] if c.a % 2 else ORANGE[1])            # vertical ribs


FAN = [".XX.XX.",
       "XX.X.XX",
       "XXXXX.X",
       "X.XXXXX",
       ".XX.XX.",
       "..XXX..",
       "...X..."]
FAN_RIBS = {(3, 6), (3, 5), (3, 4), (3, 3), (2, 4), (1, 3), (0, 2), (4, 4), (5, 3), (6, 2), (3, 2), (3, 1)}


def _fan(c):
    if c.cube["size"][2] != 0:                                # stem
        return _shade(c, PURPLE, 1, bottom_ao=False)
    if c.face not in ("north", "south"):
        return None
    col = c.i if c.face == "north" else c.w - 1 - c.i
    if FAN[c.j][col] != "X":
        return None
    if (col, c.j) in FAN_RIBS:
        return _c(PURPLE[0] if c.j >= 5 else PURPLE[1])
    if c.j == 0 or col in (0, 6):
        return _c(PURPLE[4] if c.j <= 1 else PURPLE[3])     # pale growing rim
    return _c(PURPLE[3] if c.j <= 2 else PURPLE[2])


BRAIN_BACK = ["RRGRRG",
              "GRGRGR",
              "RGRRGR",
              "RRGGRR"]


def _brain(c):
    (sx, sy, sz) = c.cube["size"]
    if c.face == "south" and sx == 6:
        g = BRAIN_BACK[c.j][c.i] == "G"
        return _c(BRAIN[1] if g else BRAIN[3] if c.j == 0 else BRAIN[2])
    if c.face == "up":
        return _c(BRAIN[1] if (c.i + c.j) % 3 == 0 else BRAIN[4] if c.j == 0 else BRAIN[3])
    if c.face == "down":
        return _c(BRAIN[0])
    groove = (c.a + c.j) % 3 == 0
    return _c(BRAIN[1] if groove else BRAIN[3] if c.j == 0 else BRAIN[2])


def _barnacle_bone(c):
    """Barnacle cones: chalky crowns with a dark opening on the outward faces, greyer flanks."""
    if c.face == "down":
        return _c(BARN[1])
    if c.w >= 2 and c.h >= 2 and (c.i, c.j) == (c.w // 2, c.h // 2) and c.face in ("up", "west", "east"):
        return _c(BARN[0])                                    # opening
    if c.face == "up" or c.j == 0:
        return _c(BARN[4])
    if c.bottom and c.h > 1:
        return _c(BARN[1])
    return _c(BARN[3] if (c.i + c.j) % 2 else BARN[2])


def _kelp(c):
    """Kelp: dark stalk with lighter blades every third pixel, lighter towards the lit top."""
    if c.face in ("up", "down"):
        return _c(WEED[1])
    if c.y % 3 == 0:
        return _c(WEED[4] if c.face in ("north", "west") else WEED[3])
    return _c(WEED[2] if c.face in ("north", "west") else WEED[1])


def _hand(c):
    size = tuple(c.cube["size"])
    if c.bone.startswith("fingers"):
        if c.face == "down":
            return _c(NAIL if c.i % 2 == 0 else SKIN[1])      # pale dead nails at the tips
        if c.face in ("north", "south") and c.i % 2 == 1 and size[0] == 3:
            return _c(SKIN[1])                                # gaps between fingers
        if c.bottom and c.side:
            return _c(SKIN[2])
        return _c(SKIN[4] if c.face == "up" or c.top else SKIN[3])
    if size == (1, 2, 1):                                     # thumbs
        if c.face == "down":
            return _c(NAIL)
        return _shade(c, SKIN, 3, bottom_ao=False)
    if c.face == "up":
        return _c(SKIN[2])                                    # wrist, under the forearm
    if c.face == "down":
        return _c(SKIN[2])                                    # knuckle ends
    if c.face == "south":
        return _c(SKIN[2] if c.bottom else SKIN[3])
    return _c(SKIN[4] if c.top else SKIN[3])


def _foot(c):
    size = tuple(c.cube["size"])
    if size == (3, 1, 1):                                     # toes
        if c.face == "north":
            return _c(SKIN[1] if c.i == 1 else NAIL if c.i == 0 else SKIN[3])
        if c.face == "up":
            return _c(SKIN[1] if c.i == 1 else SKIN[4])
        return _shade(c, SKIN, 3)
    if c.face == "down":
        return _c(SKIN[0])
    if c.face == "up":
        return _c(SKIN[4] if c.pz < -1 else SKIN[2])
    if c.bottom:
        return _c(SKIN[1])                                    # sole edge
    return _c(SKIN[3])


def _leg(c):
    if c.bone.endswith("_lower") and tuple(c.cube["size"]) == (2, 2, 1):   # knee cap
        return _shade(c, SKIN, 4)
    if c.bone.endswith("_lower"):
        return _skin(c, top_lit=False, bottom_ao=True)
    return _skin(c, top_lit=False, bottom_ao=False)


def _paint(bone: str, c):
    if bone == "head":
        return _head(c)
    if bone == "jaw":
        return _jaw(c)
    if bone == "hair":
        return _hair(c)
    if bone.startswith("hair_"):
        return _strand(c)
    if bone == "body":
        return _torso(c)
    if bone == "body_layer":
        return _shirt(c)
    if bone.startswith("shirt_") or bone.startswith("sleeve_rag"):
        return _rag(c, SHIRT)
    if bone.startswith("trouser_rag"):
        return _rag(c, TROUSER)
    if bone == "waist":
        return _waist(c)
    if bone == "belt_rope":
        return _rope_end(c)
    if bone.startswith("arm_") and bone.endswith("_layer"):
        return _sleeve(c)
    if bone.startswith("leg_") and bone.endswith("_layer"):
        return _trousers(c)
    if bone.startswith("antler") or bone.startswith("coral_back"):
        return _antler(c)
    if bone == "coral_thigh":
        return _branch(c, PINK, {(-6, 11), (-6, 9, "east")})
    if bone == "coral_tube":
        return _tube(c)
    if bone == "coral_fan":
        return _fan(c)
    if bone == "brain_coral":
        return _brain(c)
    if bone.startswith("barnacle"):
        return _barnacle_bone(c)
    if bone.startswith("kelp"):
        return _kelp(c)
    if bone.startswith("hand_") or bone.startswith("fingers_"):
        return _hand(c)
    if bone.startswith("foot_"):
        return _foot(c)
    if bone.startswith("arm_"):
        return _skin(c, top_lit=not bone.endswith("_lower"), bottom_ao=False)
    if bone.startswith("leg_"):
        return _leg(c)
    return _skin(c)


def _material(p, cube, name):
    for tx, ty, point, normal in _texels(cube):
        out = _paint(name, _ctx(name, cube, tx, ty, point, normal))
        colour, glow = out if isinstance(out, tuple) and len(out) == 2 and not isinstance(out[0], int) else (out, False)
        if colour is None:
            continue
        p.img.putpixel((tx, ty), colour)
        if glow:
            p.glow.putpixel((tx, ty), colour)


SPEC = {
    "name": "Coral Drowned", "name_de": "Korallen-Ertrunkener", "faction": "Living",
    "summary": "Aufgedunsene Wasserleiche, von einem lebenden Riff überwuchert: Hirschhorn-Korallen an den Schläfen und am Rücken, Sonnenkorallen und ein Seefächer auf den Schultern, Hirnkoralle am Rücken, Seepocken, Tang im Haar und zerrissene Kleider. Stürmt nach vorne und schleudert eine Korallenwelle.",
    "abilities": ["Wasserbändigen: drei Wassergeschosse im Fächer", "Korallenwelle (Surge) nach vorne", "Dreizackstoss oder Prankenhieb mit Ausholbewegung", "Leuchtende Augen unter Wasser"],
    "sounds": ["coral_drowned/ambient", "coral_drowned/hurt", "coral_drowned/death", "coral_drowned/surge"],
    "triggers": ["surge", "bend"],
    "density": 1, "post_geo": post_geo, "bones": bones, "clips": clips, "scale": 1.0, "bounds": (2, 3),
    "materials": [("*", _material)],
}
