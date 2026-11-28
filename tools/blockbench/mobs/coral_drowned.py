"""Coral Drowned: a vanilla drowned taken over by a living reef.

Hitbox 1.40 x 1.95. Melee (trident or fist), a forward coral surge wave and a water-bending bend.
Build (faces -Z, model left = +X): the vanilla drowned/zombie body in its exact proportions
(8x8x8 head, 8x12x4 torso, 4x12x4 limbs, arms held forward like every zombie), with a slack jaw
split from the head, the torn brown shirt, sleeves and trousers as inflated outer layers and the
seaweed hair as the inflated head layer. The reef: a pink staghorn coral branching out of the left
temple and a smaller purple one on the right, orange sun-coral tubes with yellow polyps on the left
shoulder, a purple sea fan rising behind the right shoulder, a pink brain-coral boulder on the back,
a pink stub on the right thigh, barnacle clusters (shoulders, cheek, painted on arm and shin) and
kelp strands hanging from the head and both forearms. Glowing cyan eyes.
Texture: vanilla texel density (1 texel per model pixel), painted deliberately (no per-texel
noise): light from above, AO rows where parts meet, wandering darker veins and 2-4 px wet patches
on the teal skin, torn cloth with frayed hems, fold lines and holes, coral polyp dot grids with pale
tips, barnacle crowns with a dark opening. The right hand stays ``hand_right`` (held-item anchor
for the trident, CoralDrownedEntity.umrHeldItemAnchor).
"""
from __future__ import annotations

import math as _m
from types import SimpleNamespace

from surface import hash01 as _h, hexc as _c, texels as _texels
from umr_mob import Bone, box, clip, cycle, death_topple, hurt_flinch, kf, mirror, natural_biped, strike, to_geo_hd, wave

ARM_REST_LEFT = (-68, 0, -4)    # zombie arms held forward, slightly apart and uneven
# Trident arm: a real spear carrier, not a zombie reach. The upper arm hangs slightly forward, the
# elbow is bent so the forearm points straight forward and the fist closes around the trident, which
# then stands upright (the held item lies along the forearm's -Z, so forearm + body X = -90 means a
# vertical shaft, butt toward the ground, prongs above the head).
ARM_REST_RIGHT = (-28, 0, 5)
FOREARM_REST_RIGHT = -67
KELP_ARM_REST = 66              # forearm kelp hangs down although the arm points forward


def bones() -> list[Bone]:
    core = [
        Bone("root", None, (0, 0, 0)),
        Bone("waist", "root", (0, 12, 0)),
        Bone("body", "waist", (0, 12, 0), rotation=(5, 0, 0), cubes=[box(-4, 12, -2, 8, 12, 4)]),
        Bone("body_layer", "body", (0, 12, 0), cubes=[box(-4, 12, -2, 8, 12, 4, inflate=0.25)]),
        # torn shirt tail hanging over the belly (a plane just in front of the shirt layer)
        Bone("shirt_flap", "body", (1, 12.5, -2.4), cubes=[box(-1, 9, -2.4, 3, 4, 0)]),
        # pink brain coral boulder grown onto the upper back (rounded: core, cap and foot)
        Bone("brain_coral", "body", (0, 19, 2), cubes=[
            box(-3, 17, 2, 6, 4, 2), box(-2, 21, 2, 4, 1, 2), box(-2, 16, 2, 3, 1, 1)]),
        # orange sun-coral tubes on the left shoulder, leaning outwards
        Bone("coral_tube", "body", (5, 24, 0), rotation=(0, 0, 12), cubes=[
            box(4, 24, -1, 2, 4, 2), box(6, 24, 0, 2, 3, 2), box(4, 24, 1, 1, 2, 1), box(6, 24, -2, 1, 2, 1)]),
        # purple sea fan behind the right shoulder: one flat lattice plane on a short stem
        Bone("coral_fan", "body", (-6.5, 24, 1.5), rotation=(-8, 0, -22), cubes=[box(-10, 24, 1.5, 7, 7, 0)]),
        Bone("head", "body", (0, 24, 0), cubes=[box(-4, 26, -4, 8, 6, 8)]),
        Bone("head_layer", "head", (0, 24, 0), cubes=[box(-4, 26, -4, 8, 6, 8, inflate=0.5)]),
        # slack lower jaw, hinged at the back so the mouth falls open
        Bone("jaw", "head", (0, 26, 3), rotation=(8, 0, 0), cubes=[box(-3.5, 24, -4, 7, 2, 7)]),
        Bone("barnacle_cheek", "head", (-4, 27, -1), cubes=[box(-5, 27, -2, 1, 2, 2), box(-5, 29, -1, 1, 1, 1)]),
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
        Bone("kelp_head", "head", (1.5, 27, 4.5), rotation=(12, 0, 0), cubes=[box(1, 20, 4.5, 1, 7, 1)]),
        Bone("kelp_head_tip", "kelp_head", (1.5, 20, 5), cubes=[box(1, 15, 4.5, 1, 5, 1)]),
    ]
    left = [
        Bone("arm_left", "body", (6, 22, 0), rotation=ARM_REST_LEFT, cubes=[box(4, 16, -2, 4, 8, 4)]),
        Bone("arm_left_layer", "arm_left", (6, 22, 0), cubes=[box(4, 16, -2, 4, 8, 4, inflate=0.25)]),
        Bone("barnacle_left", "arm_left", (8, 21, 0), cubes=[box(8.25, 20, -1, 1, 2, 2), box(8.25, 22, 0, 1, 1, 1)]),
        Bone("arm_left_lower", "arm_left", (6, 16, 0), cubes=[box(4, 13, -2, 4, 3, 4)]),
        Bone("kelp_arm_left", "arm_left_lower", (7, 14, 2), rotation=(KELP_ARM_REST, 0, 0),
             cubes=[box(6.5, 8, 2, 1, 6, 1)]),
        Bone("hand_left", "arm_left_lower", (6, 11, -1), cubes=[box(4, 11, -2, 4, 2, 4), box(4, 10, -2, 4, 1, 2)]),
        Bone("leg_left", "waist", (2, 12, 0), cubes=[box(0, 6, -2, 4, 6, 4)]),
        Bone("leg_left_layer", "leg_left", (2, 12, 0), cubes=[box(0, 6, -2, 4, 6, 4, inflate=0.25)]),
        Bone("leg_left_lower", "leg_left", (2, 6, 0), cubes=[box(0, 0, -2, 4, 6, 4)]),
    ]
    out = core + left + mirror(left)
    for b in out:
        if b.name == "arm_left":
            b.rotation = ARM_REST_LEFT
        elif b.name == "arm_right":
            b.rotation = ARM_REST_RIGHT
        elif b.name == "arm_right_lower":
            b.rotation = (FOREARM_REST_RIGHT, 0, 0)
        elif b.name == "kelp_arm_right":
            b.rotation = (KELP_ARM_REST - (ARM_REST_RIGHT[0] + FOREARM_REST_RIGHT - ARM_REST_LEFT[0]), 0, 0)
    # small pink coral stub out of the outer right thigh (asymmetric, so no _left/_right)
    out.append(Bone("coral_thigh", "leg_right", (-4, 9, 0), cubes=[
        box(-6, 9, -0.5, 2, 1, 1), box(-6, 10, -0.5, 1, 2, 1)]))
    return out


def post_geo(geo: dict) -> None:
    """Vanilla texel density: per-face UVs at 1 texel per model pixel (the build only switches to
    per-face UVs for density > 1, the surface painter needs them)."""
    hd = to_geo_hd(bones(), "geometry.coral_drowned", 1, bounds=(2, 3), sizes=(64, 128, 256))
    geo.clear()
    geo.update(hd)


# ---------------------------------------------------------------------------------------- clips
def _straighten_right(bones_: dict) -> None:
    """Surge / bend were authored for a straight zombie arm at the old rest (-74). The trident arm now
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


def _hang_kelp(bones_: dict) -> None:
    """Forearm kelp keeps hanging while the arm swings: counter-rotate it by the arm's (and
    forearm's) X offset and let it trail a little behind the motion."""
    for side in ("left", "right"):
        arm = bones_.get(f"arm_{side}", {}).get("rotation")
        if not arm:
            continue
        lower = bones_.get(f"arm_{side}_lower", {}).get("rotation", {})
        keys = {}
        for t, v in arm.items():
            lo = lower.get(t, [0, 0, 0])
            keys[float(t)] = [-(v[0] + lo[0]) * 0.9 + (8 if float(t) not in (0.0,) and v[0] < -20 else 0), 0, 0]
        last = max(keys)
        keys[last] = [0, 0, 0]
        own = bones_.get(f"kelp_arm_{side}", {}).get("rotation", {})
        for t, v in own.items():   # authored flair on top
            k = min(keys, key=lambda x: abs(x - float(t)))
            if abs(k - float(t)) < 1e-6:
                keys[k] = [keys[k][0] + v[0], v[1], v[2]]
        bones_[f"kelp_arm_{side}"] = {"rotation": kf(keys)}


def clips() -> dict:
    period = 1.15
    idle = {"body": {"rotation": cycle(3.0, 6, lambda ph: [2 * wave(ph), 0, 1.5 * wave(ph, 0.4)])},
            "head": {"rotation": cycle(4.0, 8, lambda ph: [3 * wave(ph, 0.3), 12 * wave(ph), 5 * wave(ph, 0.6)])},
            "jaw": {"rotation": cycle(2.5, 6, lambda ph: [6 * max(0, wave(ph)), 0, 0])},
            "arm_left": {"rotation": cycle(3.0, 6, lambda ph: [4 * wave(ph), 0, -3 * wave(ph, 0.2)])},
            "arm_right": {"rotation": cycle(3.0, 6, lambda ph: [4 * wave(ph, 0.5), 0, 3 * wave(ph, 0.7)])},
            "kelp_head": {"rotation": cycle(2.6, 8, lambda ph: [8 * wave(ph), 0, 6 * wave(ph, 0.25)])},
            "kelp_head_tip": {"rotation": cycle(2.6, 8, lambda ph: [10 * wave(ph, 0.2), 0, 8 * wave(ph, 0.45)])},
            "kelp_arm_left": {"rotation": cycle(2.2, 6, lambda ph: [8 * wave(ph), 0, 6 * wave(ph, 0.3)])},
            "kelp_arm_right": {"rotation": cycle(2.2, 6, lambda ph: [8 * wave(ph, 0.5), 0, 6 * wave(ph, 0.8)])},
            "coral_fan": {"rotation": cycle(3.0, 6, lambda ph: [3 * wave(ph, 0.2), 0, 2 * wave(ph, 0.5)])},
            "shirt_flap": {"rotation": cycle(3.0, 6, lambda ph: [-4 * wave(ph, 0.3), 0, 3 * wave(ph)])}}
    walk = natural_biped(period, swing=24, knee=28, arm_swing=0, lower_arm=0)
    del walk["arm_left_lower"], walk["arm_right_lower"]
    walk["arm_left"] = {"rotation": cycle(period, 8, lambda ph: [6 * wave(ph), 0, -2 * wave(ph, 0.25)])}
    walk["arm_right"] = {"rotation": cycle(period, 8, lambda ph: [-6 * wave(ph), 0, 2 * wave(ph, 0.25)])}
    walk["kelp_head"] = {"rotation": cycle(period, 8, lambda ph: [6 + 8 * wave(ph), 0, 6 * wave(ph, 0.25)])}
    walk["kelp_head_tip"] = {"rotation": cycle(period, 8, lambda ph: [8 + 10 * wave(ph, 0.2), 0, 0])}
    walk["kelp_arm_left"] = {"rotation": cycle(period / 2, 6, lambda ph: [14 + 10 * wave(ph), 0, 0])}
    walk["kelp_arm_right"] = {"rotation": cycle(period / 2, 6, lambda ph: [14 + 10 * wave(ph, 0.5), 0, 0])}
    walk["jaw"] = {"rotation": cycle(period / 2, 4, lambda ph: [4 * max(0, wave(ph)), 0, 0])}
    walk["shirt_flap"] = {"rotation": cycle(period / 2, 4, lambda ph: [-10 - 6 * wave(ph), 0, 0])}

    # Trident jab, the way a spearman thrusts: the fist drops to the hip and draws back with the
    # shaft level and the prongs forward (wrist keeps the shaft horizontal: hand X = -(arm chain +
    # body X)), the right shoulder winds back, then arm and body drive forward ALONG the shaft
    # (arm extends, the shaft stays level) and the weight follows into a lunge.
    ur, lr = ARM_REST_RIGHT[0], FOREARM_REST_RIGHT
    body_x = 5  # body rest lean
    jab = {  # absolute upper arm, forearm, body offset X  -> hand keeps the shaft level
        "wind": (28, -38, -6), "hit": (-62, -8, 10), "over": (-58, -10, 7)}
    # -22: the trident's in-hand display leans its shaft ~22 deg off the hand's -Z (measured in game)
    hand = {k: -(u + l + body_x + b) - 22 for k, (u, l, b) in jab.items()}
    swipe = strike((0.18, 0.3, 0.4, 0.6), {
        "arm_right": ([jab["wind"][0] - ur, 0, 6], [jab["hit"][0] - ur, 0, -4], [jab["over"][0] - ur, 0, -2]),
        "arm_right_lower": ([jab["wind"][1] - lr, 0, 0], [jab["hit"][1] - lr, 0, 0], [jab["over"][1] - lr, 0, 0]),
        "hand_right": ([hand["wind"], 0, 0], [hand["hit"], 0, 0], [hand["over"], 0, 0]),
        "arm_left": ([14, 0, -6], [-6, 0, 0], [-2, 0, 0]),
        "body": ([jab["wind"][2], 12, 0], [jab["hit"][2], -8, 0], [jab["over"][2], -4, 0]),
        "jaw": ([20, 0, 0], [2, 0, 0], [0, 0, 0]),
        "head": ([-10, 8, 0], [4, -6, 0], [0, 0, 0])})
    swipe["root"] = {"position": kf({0: [0, 0, 0], 0.18: [0, 0, 1], 0.3: [0, 0, -2], 0.4: [0, 0, -2], 0.6: [0, 0, 0]})}
    surge = {"arm_left": {"rotation": kf({0: [0, 0, 0], 0.5: [-60, 0, -15], 0.75: [55, 0, 0], 0.85: [60, 0, 0], 1.1: [0, 0, 0]})},
             "arm_right": {"rotation": kf({0: [0, 0, 0], 0.5: [-60, 0, 15], 0.75: [55, 0, 0], 0.85: [60, 0, 0], 1.1: [0, 0, 0]})},
             "body": {"rotation": kf({0: [0, 0, 0], 0.5: [-20, 0, 0], 0.75: [23, 0, 0], 0.85: [19, 0, 0], 1.1: [0, 0, 0]})},
             "head": {"rotation": kf({0: [0, 0, 0], 0.5: [-25, 0, 0], 0.75: [-5, 0, 0], 1.1: [0, 0, 0]})},
             "jaw": {"rotation": kf({0: [0, 0, 0], 0.5: [25, 0, 0], 0.8: [20, 0, 0], 1.1: [0, 0, 0]})},
             "antler_left": {"rotation": kf({0: [0, 0, 0], 0.5: [0, 0, -15], 0.75: [0, 0, 15], 1.1: [0, 0, 0]})},
             "antler_right": {"rotation": kf({0: [0, 0, 0], 0.5: [0, 0, 15], 0.75: [0, 0, -15], 1.1: [0, 0, 0]})},
             "coral_fan": {"rotation": kf({0: [0, 0, 0], 0.5: [12, 0, 6], 0.75: [-14, 0, -6], 1.1: [0, 0, 0]})},
             "kelp_head": {"rotation": kf({0: [0, 0, 0], 0.5: [-10, 0, 0], 0.75: [35, 0, 0], 1.1: [0, 0, 0]})},
             "root": {"position": kf({0: [0, 0, 0], 0.5: [0, 1, 1], 0.75: [0, 0, -3], 1.1: [0, 0, 0]})}}
    bend = {"arm_left": {"rotation": kf({0: [0, 0, 0], 0.25: [60, 0, -40], 0.42: [-35, 0, -8], 0.55: [-30, 0, -4], 0.8: [0, 0, 0]})},
            "arm_right": {"rotation": kf({0: [0, 0, 0], 0.25: [60, 0, 40], 0.42: [-35, 0, 8], 0.55: [-30, 0, 4], 0.8: [0, 0, 0]})},
            "body": {"rotation": kf({0: [0, 0, 0], 0.25: [-10, 0, 0], 0.42: [12, 0, 0], 0.8: [0, 0, 0]})},
            "jaw": {"rotation": kf({0: [0, 0, 0], 0.25: [18, 0, 0], 0.42: [28, 0, 0], 0.8: [0, 0, 0]})},
            "kelp_arm_left": {"rotation": kf({0: [0, 0, 0], 0.25: [-15, 0, 0], 0.42: [20, 0, 0], 0.8: [0, 0, 0]})},
            "kelp_arm_right": {"rotation": kf({0: [0, 0, 0], 0.25: [-15, 0, 0], 0.42: [20, 0, 0], 0.8: [0, 0, 0]})}}
    hurt = hurt_flinch("body", 10)
    hurt["bones"]["jaw"] = {"rotation": kf({0: [0, 0, 0], 0.1: [20, 0, 0], 0.3: [0, 0, 0]})}
    hurt["bones"]["head"] = {"rotation": kf({0: [0, 0, 0], 0.08: [-12, 6, 0], 0.3: [0, 0, 0]})}
    death = death_topple("root", lift=4, roll=90, length=1.0)
    # the arms give up: they drop from the zombie reach, the upper one flops over the chest
    death["bones"]["arm_left"] = {"rotation": kf({0: [0, 0, 0], 0.4: [30, 0, -10], 0.65: [64, 0, 18], 1.0: [62, 0, 24]})}
    death["bones"]["arm_right"] = {"rotation": kf({0: [0, 0, 0], 0.4: [10, 0, 10], 0.65: [24, 0, 12], 1.0: [22, 0, 10]})}
    # the trident elbow gives way: the forearm sags, the fist stays shut on the shaft
    death["bones"]["arm_right_lower"] = {"rotation": kf({0: [0, 0, 0], 0.4: [20, 0, 0], 0.65: [40, 0, 0], 1.0: [38, 0, 0]})}
    death["bones"]["jaw"] = {"rotation": kf({0: [0, 0, 0], 0.4: [24, 0, 0], 1.0: [18, 0, 0]})}
    for bones_ in (surge, bend):
        _straighten_right(bones_)
    for bones_ in (swipe, surge, bend):
        _hang_kelp(bones_)
    return {"idle": clip(3.0, idle, loop=True), "walk": clip(period, walk, loop=True), "attack": clip(0.6, swipe),
            "surge": clip(1.1, surge), "bend": clip(0.8, bend), "hurt": hurt, "death": death}


# ---------------------------------------------------------------------------------------- texture
# vanilla drowned palette (drowned.png / drowned_outer_layer.png), extended into ramps
SKIN = ["#183631", "#27514b", "#3b5e5d", "#4b736d", "#56847e", "#6aa596"]
VEIN = "#203f3b"
TOOTH, TOOTH_DARK = "#c9c3a1", "#8c8668"
MOUTH = "#0e1d1a"
EYE_RIM, EYE_GLOW, EYE_HI = "#317088", "#31d0d0", "#a8fbe8"
SHIRT = ["#2e1d12", "#4b3324", "#583d2b", "#644631", "#78593c"]
WEED = ["#1a5200", "#227000", "#298200", "#329400", "#54b972"]
PINK = ["#5c1230", "#a8285a", "#e0558a", "#ff8db4", "#ffd2e2"]      # staghorn / thigh stub
PURPLE = ["#2c1048", "#5c2a8c", "#8a4cc4", "#b884ec", "#ecd2ff"]    # right staghorn, sea fan
ORANGE = ["#6a2208", "#b8471a", "#ea7a2a", "#ffa850", "#ffe27a"]    # sun coral (yellow polyps)
BRAIN = ["#5e1c2c", "#9c3a4c", "#d46a78", "#f4a0a4", "#ffd6cc"]     # rosy brain coral
BARN = ["#3e3a30", "#7d786b", "#a8a294", "#d9d4c7", "#f2efe6"]

_FACE = {(0, 0, -1): "north", (0, 0, 1): "south", (1, 0, 0): "west", (-1, 0, 0): "east",
         (0, 1, 0): "up", (0, -1, 0): "down"}


def _ctx(bone: str, cube: dict, tx: int, ty: int, p, n) -> SimpleNamespace:
    face = _FACE[tuple(n)]
    uv = cube["uv"][face]
    i, j = tx - int(uv["uv"][0]), ty - int(uv["uv"][1])
    w, h = int(uv["uv_size"][0]), int(uv["uv_size"][1])
    sx, sy, sz = cube["size"]
    off = {"north": 0, "west": sx, "south": sx + sz, "east": 2 * sx + sz}.get(face, 0)
    return SimpleNamespace(bone=bone, face=face, i=i, j=j, w=w, h=h, side=face not in ("up", "down"),
                           a=off + i, ring=2 * (sx + sz), x=_m.floor(p[0]), y=_m.floor(p[1]), z=_m.floor(p[2]),
                           px=p[0], py=p[1], pz=p[2], left=p[0] > 0, cube=cube)


# ---- skin
# hand-placed veins per bone: (start column on the ring, top row, bottom row); they wander by
# one pixel every couple of rows and fork once
VEINS = {
    "body": [(1, 14, 22), (6, 13, 20), (13, 15, 23), (18, 14, 21)],
    "arm_left": [(1, 17, 23), (6, 16, 22), (11, 17, 21)],
    "arm_right": [(2, 16, 22), (9, 17, 23), (14, 16, 21)],
    "arm_left_lower": [(1, 13, 15), (10, 13, 15)],
    "arm_right_lower": [(2, 13, 15), (13, 13, 15)],
    "leg_left": [(1, 6, 11), (9, 6, 10)],
    "leg_right": [(2, 6, 11), (12, 7, 11)],
    "leg_left_lower": [(1, 0, 5), (6, 1, 5), (12, 0, 4)],
    "leg_right_lower": [(2, 0, 5), (9, 1, 5), (14, 0, 4)],
    "head": [(9, 27, 31), (21, 27, 30), (26, 28, 31)],
}
# deliberate barnacle crowns painted onto skin: bone -> [(face, col, row)] centre of a plus shape
BARNACLES = {
    "arm_left_lower": [("west", 1, 1)],
    "arm_right": [("east", 2, 5), ("east", 1, 2)],
    "leg_left_lower": [("north", 2, 2), ("west", 1, 4)],
    "leg_right": [("south", 1, 2)],
    "head": [("east", 6, 4)],
    "body": [("south", 6, 2), ("north", 6, 10)],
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
    """Plus-shaped barnacle crowns with a dark opening (or None)."""
    for face, ci, cj in BARNACLES.get(c.bone, ()):
        if c.face != face:
            continue
        di, dj = c.i - ci, c.j - cj
        if di == 0 and dj == 0:
            return _c(BARN[0])
        if abs(di) + abs(dj) == 1:
            return _c(BARN[3] if dj < 0 or di < 0 else BARN[2])
    return None


def _skin(c, top_lit: bool = True, bottom_ao: bool = True):
    b = _barnacle(c)
    if b:
        return b
    if c.face == "up":
        return _c(SKIN[4])
    if c.face == "down":
        return _c(SKIN[1])
    if c.j == 0 and top_lit:
        return _c(SKIN[4])
    if c.j == c.h - 1 and bottom_ao:
        return _c(SKIN[2])
    if _vein(c):
        return _c(VEIN)
    # wet sheen and rot: one 2-3 px patch per 4x4 cell of the ring (coarse cells, no per-texel noise)
    seed = sum(map(ord, c.bone))
    ca, cy = c.a // 4, c.y // 4
    kind = _h(ca, cy, seed, 1)
    if kind > 0.35:
        oa, oy = int(_h(ca, cy, seed, 2) * 3), int(_h(ca, cy, seed, 3) * 3)
        da, dy = c.a - (ca * 4 + oa), (cy * 4 + 3 - oy) - c.y
        shape = ((0, 0), (1, 0), (0, 1)) if kind < 0.7 else ((0, 0), (1, 0))
        if (da, dy) in shape:
            return _c(SKIN[5] if kind > 0.7 and c.j <= 3 else SKIN[4] if kind > 0.55 else SKIN[2])
    return _c(SKIN[3])


def _head(c):
    if c.face == "north":
        x, y = c.x, c.y
        ax = x if x >= 0 else -x - 1          # mirrored column index 0..3 from the centre
        if y == 28 and ax in (1, 2):          # eyes: glowing cyan, bright inner pixel
            return (_c(EYE_HI if ax == 1 else EYE_GLOW), True)
        if y == 29 and ax in (1, 2):
            return _c(SKIN[1])                # brow shadow over the sockets
        if y == 29 and ax == 3 or y == 27 and ax == 2:
            return _c(SKIN[2])                # sunken socket corners
        if y == 27 and ax == 0:
            return _c(SKIN[1])                # nose
        if y == 26:                           # gaping upper lip: dark mouth, two teeth left
            return _c({-2: TOOTH, 1: TOOTH_DARK}.get(x, MOUTH if -3 <= x <= 2 else SKIN[2]))
        if y == 31:
            return _c(SKIN[4])
        return _c(SKIN[3])
    if c.face == "down":
        return _c(MOUTH if c.pz < 3 else SKIN[1])
    if c.face == "west" and abs(c.py - 29.5) + abs(c.pz) < 2.2:
        return _c(PINK[3] if (c.y + c.z) % 2 else PINK[1])   # coral crust round the staghorn root
    if c.face == "east" and abs(c.py - 30.5) + abs(c.pz - 0.5) < 1.8:
        return _c(PURPLE[3] if (c.y + c.z) % 2 else PURPLE[1])
    return _skin(c)


def _jaw(c):
    if c.face == "up":
        return _c("#33201f" if abs(c.px) < 1.5 and c.pz < 1 else MOUTH)  # tongue
    if c.face == "north":
        if c.y == 25:
            return _c({-2: TOOTH, -1: TOOTH_DARK, 2: TOOTH}.get(c.x, MOUTH if -3 <= c.x <= 2 else SKIN[2]))
        return _c(SKIN[2] if c.x in (-1, 0) else SKIN[1])
    if c.face == "down":
        return _c(SKIN[1])
    return _c(SKIN[2] if c.j == 0 else SKIN[1])


def _hair(c):
    """Seaweed hair (head layer): full on top, strands of set lengths down the sides."""
    if c.face == "down":
        return None
    if c.face == "up":
        if c.x == -1 or (c.x, c.z) in ((-3, -2), (-3, -1), (2, 1), (2, 2), (1, 3)):
            return _c(WEED[0])                                # parting and gaps between strands
        if (c.x, c.z) in ((1, -3), (1, -2), (-3, 1), (-2, 2), (3, -1)):
            return _c(WEED[4])                                # wet shine
        if (c.x, c.z) in ((0, -4), (0, -3), (2, -4), (-4, 0), (-4, 1), (-2, -3), (3, 2), (0, 1), (0, 2)):
            return _c(WEED[3])                                # lit strand crests
        return _c(WEED[2] if c.x in (-4, -2, 0, 2) else WEED[1])
    lengths = {"north": [3, 2, 1, 0, 0, 1, 2, 3],
               "south": [5, 6, 6, 4, 6, 5, 6, 4],
               "west": [3, 4, 2, 2, 1, 4, 5, 6],        # +X side (front to back), short at the coral
               "east": [6, 5, 4, 3, 1, 4, 2, 3]}[c.face]  # -X side (back to front)
    n = lengths[min(c.i, 7)]
    if c.j >= n:
        return None
    if c.j == n - 1 and n > 1:
        return _c(WEED[1])                                # darker strand end
    if c.j == 0:
        return _c(WEED[3] if c.i % 3 == 0 else WEED[2])
    return _c(WEED[2] if c.i % 3 else WEED[1])


# ---- cloth
FRONT_HEM = {-4: 15, -3: 13, -2: 16, -1: 14, 0: 13, 1: 17, 2: 14, 3: 15}
BACK_HEM = {-4: 14, -3: 16, -2: 13, -1: 15, 0: 17, 1: 14, 2: 13, 3: 16}
SIDE_HEM = [14, 16, 13, 15]
SHIRT_HOLES = {("north", -3, 20), ("north", -3, 21), ("north", 2, 19), ("south", -1, 20), ("south", 0, 20),
               ("south", 0, 21), ("south", 2, 18), ("west", 0, 21)}
# kelp strand caught diagonally across the chest (x, y) and its light nodes
CHEST_KELP = [(3, 23), (2, 22), (2, 21), (1, 20), (0, 19), (0, 18), (-1, 17), (-2, 16), (-2, 15), (-3, 14)]


def _shirt(c):
    if c.face == "down":
        return None
    if c.face == "up":
        return _c(SHIRT[4] if c.x in (-4, 3) else SHIRT[3])
    if (c.face, c.x if c.face in ("north", "south") else c.z, c.y) in SHIRT_HOLES:
        return None
    if c.face == "north":
        hem = FRONT_HEM[c.x]
        if c.y == 23 and -2 <= c.x <= 1 or c.y == 22 and c.x in (-1, 0):
            return None                                       # neckline shows the throat
        if (c.x, c.y) in CHEST_KELP:
            return _c(WEED[4] if c.y in (21, 17) else WEED[2])
    elif c.face == "south":
        hem = BACK_HEM[c.x]
    else:
        hem = SIDE_HEM[c.i % 4]
    if c.y < hem:
        return None
    if c.y == hem:
        return _c(SHIRT[0])                                   # frayed torn edge
    if c.y == 23 or c.face == "north" and c.y == 22 and c.x in (-2, 1):
        return _c(SHIRT[4] if c.face != "north" else SHIRT[1])
    if c.face in ("north", "south") and c.x in (-2, 1) and c.y <= 21:
        return _c(SHIRT[1])                                   # folds hanging from the shoulders
    if c.face in ("north", "south") and c.x in (-1, 2) and c.y <= 20:
        return _c(SHIRT[3])                                   # lit side of the folds
    return _c(SHIRT[2] if c.y < 19 else SHIRT[3])


def _flap(c):
    if c.face not in ("north", "south"):
        return None
    if c.j == c.h - 1 and c.i == 1:
        return None                                           # torn notch
    return _c(SHIRT[0] if c.j == c.h - 1 else SHIRT[2] if c.j else SHIRT[1])


def _sleeve(c):
    if c.face == "down":
        return None
    if c.face == "up":
        return _c(SHIRT[4])
    hem = (20, 19, 21, 20, 19, 18, 20, 21, 19, 20, 21, 19, 20, 18, 19, 21)[(c.a + (5 if c.left else 0)) % 16]
    if c.y < hem:
        return None
    if c.y == hem:
        return _c(SHIRT[0])
    return _c(SHIRT[4] if c.j == 0 else SHIRT[2] if c.a % 4 == 1 else SHIRT[3])


def _trousers(c):
    if c.face in ("down", "up"):
        return None
    hem = (8, 7, 9, 8, 7, 8, 9, 7, 8, 9, 7, 8, 9, 8, 7, 9)[(c.a + (3 if c.left else 0)) % 16]
    if c.y < hem:
        return None
    if c.y == hem:
        return _c(SHIRT[0])
    if c.y == 11:
        return _c(SHIRT[1])                                   # waistband
    inner = (c.face == "east" and c.left) or (c.face == "west" and not c.left)
    return _c(SHIRT[1] if inner else SHIRT[2] if c.y == 10 else SHIRT[3])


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
    if c.bone.endswith("left") or c.bone == "antler_left_tip":
        ramp = PINK
        tips = {(5, 31), (9, 30), (9, 31), (10, 30), (6, 28)} if c.bone == "antler_left" else {(8, 31), (9, 29), (10, 30)}
    else:
        ramp = PURPLE
        tips = {(-6, 32), (-6, 31)} if c.bone == "antler_right" else {(-9, 31), (-10, 30)}
    if c.bone == "antler_left_tip":
        tips = {(8, 31), (10, 30), (9, 29)}
    if c.bone == "antler_right_tip":
        tips = {(-9, 31), (-9, 30)}
    if c.bone == "antler_left":
        tips = {(5, 31), (6, 28)}
    if c.bone == "antler_right":
        tips = {(-6, 32)}
    return _branch(c, ramp, tips)


def _tube(c):
    """Sun coral: orange tubes, dark mouths with a ring of yellow polyps on top."""
    (x0, y0, z0), (sx, sy, sz) = c.cube["origin"], c.cube["size"]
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
# radiating main branches of the fan (darker), everything else is the fine net
FAN_RIBS = {(3, 6), (3, 5), (3, 4), (3, 3), (2, 4), (1, 3), (0, 2), (4, 4), (5, 3), (6, 2), (3, 2), (3, 1)}


def _fan(c):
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
    (x0, y0, z0), (sx, sy, sz) = c.cube["origin"], c.cube["size"]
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
    """Barnacle cones: pale chalky rim on top with a dark opening, greyer flanks, dark foot."""
    w = c.w
    if c.face == "up":
        return _c(BARN[0] if w >= 2 and c.h >= 2 and (c.i, c.j) == (1, 1) else BARN[4] if c.j == 0 else BARN[3])
    if c.face == "down" or c.j == c.h - 1 and c.h > 1:
        return _c(BARN[1])
    return _c(BARN[3] if c.j == 0 else BARN[2])


def _kelp(c):
    """Kelp: dark stalk with lighter blades every third pixel, lighter towards the lit top."""
    if c.face in ("up", "down"):
        return _c(WEED[1])
    if c.y % 3 == 0:
        return _c(WEED[4] if c.face in ("north", "west") else WEED[3])
    return _c(WEED[2] if c.face in ("north", "west") else WEED[1])


def _hand(c):
    if c.cube["size"][1] == 1:                                # curled fingers
        if c.face == "down":
            return _c(SKIN[1])
        if c.face == "north" and c.i % 2 == 1:
            return _c(SKIN[2])                                # finger gaps
        return _c(SKIN[4] if c.face == "up" else SKIN[3])
    return _skin(c, top_lit=False, bottom_ao=True)


def _paint(bone: str, c):
    if bone == "head":
        return _head(c)
    if bone == "head_layer":
        return _hair(c)
    if bone == "jaw":
        return _jaw(c)
    if bone == "body_layer":
        return _shirt(c)
    if bone == "shirt_flap":
        return _flap(c)
    if bone.startswith("arm_") and bone.endswith("_layer"):
        return _sleeve(c)
    if bone.startswith("leg_") and bone.endswith("_layer"):
        return _trousers(c)
    if bone.startswith("antler"):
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
    if bone.startswith("hand_"):
        return _hand(c)
    # limbs read as one piece like vanilla: lit shoulder, dark sole/fingertips, no seams between
    if bone.startswith("arm_"):
        return _skin(c, top_lit=not bone.endswith("_lower"), bottom_ao=False)
    if bone.startswith("leg_"):
        return _skin(c, top_lit=False, bottom_ao=bone.endswith("_lower"))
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
    "summary": "Ertrunkener, von einem lebenden Riff überwuchert: Hirschhorn-Korallen an den Schläfen, Sonnenkorallen und ein Seefächer auf den Schultern, Hirnkoralle am Rücken, Seepocken und Tangsträhnen. Stürmt nach vorne und schleudert eine Korallenwelle.",
    "abilities": ["Wasserbändigen: drei Wassergeschosse im Fächer", "Korallenwelle (Surge) nach vorne", "Dreizackstoss oder Prankenhieb mit Ausholbewegung", "Leuchtende Augen unter Wasser"],
    "sounds": ["coral_drowned/ambient", "coral_drowned/hurt", "coral_drowned/death", "coral_drowned/surge"],
    "triggers": ["surge", "bend"],
    "density": 1, "post_geo": post_geo, "bones": bones, "clips": clips, "scale": 1.0, "bounds": (2, 3),
    "materials": [("*", _material)],
}
