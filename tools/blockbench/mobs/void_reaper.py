"""Void Reaper: floating hooded reaper, tattered robe fading into void smoke, bone hands and a crystal scythe.

Hitbox 0.70 x 2.00. Keeps the entity's clip contract: idle, float_walk, cleave, rift_cast,
death_mark, snare, siphon, shadow_step, hurt, death (VoidReaperEntity, existing renderer).
Cloth pass: a deep hood (shell, cheek flaps, brim with a forward peak and a ridge) that frames a
dark opening with the eyes set back in it, a point falling down the back; a shoulder cape with a
torn back drape; a robe in three tiers that widens to the hem, with a torn hem and six ragged
tatters of different length that sway separately; wide monk sleeves whose cuffs flare and hang
lower at the back, bare bone forearms and fingers; scythe with shaft grip, void gem and a
three-part curved crystal blade.
Clips state full poses (``clips_absolute``); the build subtracts the rest rotation.
Faces -Z; model left = +X.
"""
from __future__ import annotations

from umr_mob import Bone, box, clip, cycle, kf, mirror, wave

HOVER = 3
ARM_REST = {"arm_left": (-10, 0, -5), "arm_right": (-5, 0, 8)}
# The right hand holds the scythe like a staff: elbow bent, forearm forward, the snath standing
# upright through the closed fist ACROSS the forearm (the fist's hole runs along the hand's Z, so
# with the forearm level the shaft is vertical). Rest = the idle hold.
FOREARM_REST = {"arm_right_lower": (-50, 0, 0), "hand_right": (-35, 0, -12)}
# Two-handed reaping sweep, absolute poses (solved with forward kinematics on the built geo: right
# fist on the lower grip, left fist on the upper grip, the fists' holes along the shaft).
CLEAVE = {
    "windup": {
        "body": [-4, -40, 0], "arm_right": [-71, -46, 40], "arm_right_lower": [-16, 0, 0],
        "hand_right": [24, -35, 2], "scythe": [90, 0, 35], "arm_left": [-39, -30, -2],
        "arm_left_lower": [-38, 0, 0], "hand_left": [16, -68, 5]},
    "hit": {
        "body": [4, 5, 0], "arm_right": [-46, -41, 37], "arm_right_lower": [-71, 0, 0],
        "hand_right": [70, 5, -21], "scythe": [90, 0, 69], "arm_left": [-67, -26, 40],
        "arm_left_lower": [-46, 0, 0], "hand_left": [50, -6, -12]},
    "follow": {
        "body": [8, 40, 0], "arm_right": [-55, -46, 57], "arm_right_lower": [-69, 0, 0],
        "hand_right": [66, -8, 2], "scythe": [90, 0, 46], "arm_left": [-61, -13, -1],
        "arm_left_lower": [-4, 0, 0], "hand_left": [7, -61, 11]},
}
SCYTHE_REST = (90, 0, 0)   # snath +Y along the fist's hole (hand -Z)
HOOD_TIP_REST = (0, 0, 0)  # the hood point lies flat on the sloping back of the hood and the cape
# Robe tatters: name -> (pivot, cube, rest rotation, sway phase, sway amount factor).
# Tops sit 0.5 inside the hem (no coplanar faces), bottoms at different heights.
TATTERS = {
    "tatter_mid": ((-1, 3, -3.9), box(-2.5, -0.5, -4.4, 3, 4, 2), (0, 0, 0), 0.35, 1.0),
    "tatter_front": ((3, 3, -3.9), box(1.5, 0.5, -4.4, 3, 3, 2), (0, 0, 0), 0.85, 0.8),
    "tatter_left": ((5.5, 3, 0.5), box(3.9, -1.5, -1.5, 2, 5, 4), (0, 0, -6), 0.1, 1.0),
    "tatter_right": ((-5.5, 3, 1.5), box(-5.9, 0, -0.5, 2, 4, 4), (0, 0, 6), 0.6, 0.9),
    "tatter_back": ((0.5, 3, 4.9), box(-1.5, -1.5, 3.4, 4, 5, 2), (0, 0, 0), 0.5, 1.2),
    "tatter_back_side": ((-3, 3, 4.9), box(-4.5, -0.5, 3.4, 3, 4, 2), (0, 0, 0), 0.15, 1.0),
}
# Cube sizes the painter recognises
HEM = [12, 3, 10]
CUFF, CUFF_LIP = [4, 4, 4], [4, 2, 2]
DRAPE = [9, 7, 1]


def bones() -> list[Bone]:
    y = HOVER
    core = [
        Bone("root", None, (0, 0, 0)),
        Bone("body", "root", (0, 14 + y, 0), cubes=[box(-4, 13 + y, -2.5, 8, 11, 5)]),
        # shoulder cape over the arm tops, with a torn drape falling down the back
        Bone("mantle", "body", (0, 23 + y, 0), cubes=[box(-5.5, 19 + y, -3.5, 11, 5, 7),
                                                       box(-4.5, 12 + y, 2.6, 9, 7, 1)]),
        # robe in three tiers, each wider and deeper: it flares from the waist to the hem
        Bone("robe", "body", (0, 14 + y, 0), cubes=[box(-4.5, 10 + y, -3, 9, 4, 6),
                                                     box(-5.5, 6 + y, -3.5, 11, 4, 8),
                                                     box(-6, 3 + y, -4.5, 12, 3, 10)]),  # hem trails further back
        Bone("void_wisp", "robe", (0, 2 + y, 0), cubes=[box(-2, -2 + y, -1.5, 4, 3, 3)]),
        # Deep hood: a shell behind the face, cheek flaps and a brim frame a dark opening two pixels
        # deep. Above it the hood narrows in two steps (upper band, crown with a small forward peak),
        # and behind it slopes down in two steps onto the shoulder cape, so it reads rounded from
        # behind and from the side instead of as a square column.
        Bone("head", "body", (0, 24 + y, 0), cubes=[
            box(-4.5, 24 + y, -3, 9, 7, 5),             # shell, the face plane sits at z = -3
            box(-4.5, 24 + y, -5, 1, 7, 2),             # cheek flap, model right
            box(3.5, 24 + y, -5, 1, 7, 2),              # cheek flap, model left
            box(-4.5, 31 + y, -5, 9, 1, 2),             # brim over the opening
            box(-4, 31 + y, -3, 8, 1, 5),               # upper band, narrower
            box(-3, 32 + y, -5, 6, 1, 6),               # crown, narrower again: rounds the top
            box(-1, 31 + y, -6, 2, 2, 1),               # peak at the front of the crown
            box(-4, 24 + y, 2, 8, 6, 2),                # back, sloping down ...
            box(-3, 24 + y, 4, 6, 4, 1)]),              # ... onto the cape
        # the hood point lies on the lowest back step and runs out onto the cape
        Bone("hood_tip", "head", (0, 28 + y, 5), rotation=HOOD_TIP_REST, cubes=[
            box(-1.5, 24 + y, 5, 3, 4, 1), box(-0.5, 21 + y, 3.6, 1, 3, 1)]),
        # The snath runs straight through the bone fist (grip centre = hand centre); its rest rotation
        # cancels the arm's forward swing so the scythe stands upright beside the reaper.
        Bone("scythe", "hand_right", (-5.5, 8 + y, 0), rotation=SCYTHE_REST, cubes=[
            box(-6, -6 + y, -0.5, 1, 36, 1),            # snath, its foot rests on the ground at idle
            box(-6.5, 26 + y, -1, 2, 3, 2),             # iron collar where the blade is fixed
            box(-6, 29 + y, -0.5, 1, 2, 1)]),           # finial above the collar
        Bone("scythe_gem", "scythe", (-7, 27.5 + y, 0), cubes=[box(-7.5, 27 + y, -0.5, 1, 1, 1)]),  # void gem set in the collar
        # Crescent blade in three segments, each tipped further down: thick at the heel, a thin
        # glowing edge along the inner (lower) curve, a hooked point.
        Bone("scythe_blade", "scythe", (-5.5, 28 + y, -1), rotation=(-6, 0, 0), cubes=[box(-6, 25.5 + y, -6, 1, 4, 5)]),
        Bone("scythe_blade_mid", "scythe_blade", (-5.5, 28 + y, -6), rotation=(14, 0, 0), cubes=[box(-6, 26 + y, -11, 1, 3, 5)]),
        Bone("scythe_blade_tip", "scythe_blade_mid", (-5.5, 28 + y, -11), rotation=(24, 0, 0), cubes=[
            box(-6, 27 + y, -15, 1, 2, 4), box(-6, 27.5 + y, -17, 1, 1, 2)]),
    ]
    for name, (pivot, (o, s), rest, _, _) in TATTERS.items():
        core.append(Bone(name, "robe", (pivot[0], pivot[1] + y, pivot[2]), rotation=rest,
                         cubes=[((o[0], o[1] + y, o[2]), s)]))
    left = [
        # wide monk sleeve: narrow at the shoulder, flaring cuff, the cuff's back hangs lower
        Bone("arm_left", "body", (5, 23 + y, 0), rotation=ARM_REST["arm_left"], cubes=[
            box(4, 18 + y, -1.5, 3, 5, 3), box(4, 14 + y, -2, 4, 4, 4), box(4, 12 + y, 0, 4, 2, 2)]),
        Bone("arm_left_lower", "arm_left", (5.5, 15 + y, 0), cubes=[box(5, 9 + y, -0.5, 1, 6, 1)]),
        # closed bone fist, the hole for the snath runs front-to-back through its middle (x 5.5, y 8)
        Bone("hand_left", "arm_left_lower", (5.5, 9 + y, 0), cubes=[box(4, 7 + y, -1, 3, 2, 2)]),
    ]
    # the right fist closes round the snath: the thumb wraps over it on the inner side
    thumb = [Bone("thumb_right", "hand_right", (-3.5, 8 + y, 0), cubes=[box(-4, 7.5 + y, -1, 1, 1, 1)])]
    out = core + left + mirror(left) + thumb
    for b in out:
        if b.name in ARM_REST:
            b.rotation = ARM_REST[b.name]
        elif b.name in FOREARM_REST:
            b.rotation = FOREARM_REST[b.name]
    return out


def clips() -> dict:
    al, ar = list(ARM_REST["arm_left"]), list(ARM_REST["arm_right"])

    def tatters(length: float, reps: int, amp: float, base: float = 0.0) -> dict:
        """Robe tatter sway over the whole clip (``reps`` swings), so every track ends at ``length``.
        Each strip swings with its own phase and amount; the side strips also flutter outwards."""
        def cyc(fn):
            return cycle(length, 8 * reps, lambda ph: fn((ph * reps) % 1.0))
        out = {}
        for name, (_, _, rest, phase, k) in TATTERS.items():
            side = 3 * (1 if rest[2] > 0 else -1 if rest[2] < 0 else 0)
            out[name] = {"rotation": cyc(lambda ph, r=rest, f=phase, k=k, s=side: [
                base + k * amp * wave(ph, f), 0, r[2] - s * wave(ph, f + 0.2)])}
        out["void_wisp"] = {"scale": cyc(lambda ph: [1 + 0.25 * wave(ph), 1 + 0.4 * wave(ph, 0.25), 1 + 0.25 * wave(ph)]),
                            "rotation": cycle(length, 8, lambda ph: [0, ph * 360, 0])}
        return out

    idle = {"root": {"position": cycle(3.0, 8, lambda ph: [0, 1.2 * wave(ph), 0])},
            "robe": {"rotation": cycle(3.0, 8, lambda ph: [4 * wave(ph, 0.2), 0, 2 * wave(ph, 0.4)])},
            "head": {"rotation": cycle(4.0, 8, lambda ph: [3 * wave(ph, 0.4), 15 * wave(ph), 0])},
            "hood_tip": {"rotation": cycle(4.0, 8, lambda ph: [HOOD_TIP_REST[0] + 2 * wave(ph, 0.2), 0, 2 * wave(ph, 0.5)])},
            "arm_left": {"rotation": cycle(3.0, 8, lambda ph: [al[0] + 4 * wave(ph, 0.1), 0, al[2]])},
            "arm_right": {"rotation": cycle(3.0, 8, lambda ph: [ar[0] + 3 * wave(ph, 0.6), 0, ar[2]])},
            "hand_left": {"rotation": cycle(3.0, 8, lambda ph: [6 * wave(ph, 0.3), 0, 0])},
            "scythe_gem": {"scale": cycle(1.5, 6, lambda ph: [1 + 0.12 * wave(ph)] * 3)}}
    idle.update(tatters(3.0, 2, 8))
    walk = {"root": {"position": cycle(1.2, 8, lambda ph: [0, 1.0 * wave(ph), 0])},
            "body": {"rotation": cycle(1.2, 8, lambda ph: [7, 0, 2 * wave(ph)])},
            "robe": {"rotation": cycle(1.2, 8, lambda ph: [6 + 2 * wave(ph, 0.3), 0, 4 * wave(ph)])},
            "head": {"rotation": cycle(1.2, 8, lambda ph: [-10, 0, 0])},
            "hood_tip": {"rotation": cycle(0.6, 6, lambda ph: [HOOD_TIP_REST[0] + 6 + 3 * wave(ph), 0, 0])},
            "arm_left": {"rotation": cycle(1.2, 8, lambda ph: [al[0] + 15, 0, al[2] - 5])},
            "arm_right": {"rotation": cycle(1.2, 8, lambda ph: [ar[0] + 10, 0, ar[2]])}}
    walk.update(tatters(1.2, 2, 10, base=18))  # tatters stream back

    # Cleave = reaping, not chopping: both hands on the snath (right fist on the lower grip, left
    # fist on the upper grip, the shaft running through both fists), the scythe held across the body
    # at chest height with the blade on the left end pointing forward and its edge facing back along
    # the snath. Wind-up turns the torso to the left and carries the blade out to the left side, the
    # torso then unwinds to the right and the blade sweeps a level arc across the front (edge
    # leading) and out to the front-right. The poses are solved with forward kinematics on the built
    # geo so the left fist sits on the upper grip and both fists line up with the shaft (CLEAVE).
    rest = {"arm_right": ar, "arm_right_lower": list(FOREARM_REST["arm_right_lower"]),
            "hand_right": list(FOREARM_REST["hand_right"]), "scythe": list(SCYTHE_REST),
            "arm_left": al, "arm_left_lower": [0, 0, 0], "hand_left": [0, 0, 0], "body": [0, 0, 0]}
    times = {"windup": 0.28, "windup_hold": 0.36, "hit": 0.48, "follow": 0.6}
    cleave = {}
    for bone_name in rest:
        keys = {0: rest[bone_name], 0.9: rest[bone_name]}
        for key, t in times.items():
            pose = CLEAVE["windup" if key == "windup_hold" else key][bone_name]
            if key == "windup_hold" and bone_name == "body":
                pose = [pose[0], pose[1] - 4, pose[2]]       # the wind-up keeps coiling a little
            keys[t] = list(pose)
        cleave[bone_name] = {"rotation": kf(keys)}
    # the head stays on the target while the torso turns under it
    cleave["head"] = {"rotation": kf({0: [0, 0, 0], 0.28: [-4, 22, 0], 0.48: [6, -4, 0], 0.6: [8, -16, 0], 0.9: [0, 0, 0]})}
    cleave.update(tatters(0.9, 2, 14))
    fr, hr = list(FOREARM_REST["arm_right_lower"]), list(FOREARM_REST["hand_right"])
    # rift: the left hand casts, the right presents the scythe upright in front (never over the hood)
    rift = {"arm_left": {"rotation": kf({0: al, 0.4: [-95, 0, -15], 1.0: [-100, 0, -20], 1.2: al})},
            "arm_right": {"rotation": kf({0: ar, 0.4: [-95, 0, -15], 1.0: [-100, 0, -18], 1.2: ar})},
            "arm_right_lower": {"rotation": kf({0: fr, 0.4: [-10, 0, 0], 1.0: [-8, 0, 0], 1.2: fr})},
            "hand_right": {"rotation": kf({0: hr, 0.4: [15, 0, 0], 1.0: [20, 0, 0], 1.2: hr})},
            "hand_left": {"rotation": kf({0: [0, 0, 0], 0.4: [-40, 0, 0], 1.0: [-45, 0, 0], 1.2: [0, 0, 0]})},
            "head": {"rotation": kf({0: [0, 0, 0], 0.4: [-15, 0, 0], 1.2: [0, 0, 0]})},
            "scythe_gem": {"scale": kf({0: [1, 1, 1], 0.4: [1.6, 1.6, 1.6], 1.0: [1.8, 1.8, 1.8], 1.2: [1, 1, 1]})}}
    mark = {"arm_left": {"rotation": kf({0: al, 0.3: [-90, -10, 0], 0.8: [-92, -10, 0], 1.0: al})},
            "hand_left": {"rotation": kf({0: [0, 0, 0], 0.3: [-20, 0, 0], 0.5: [-35, 0, 0], 1.0: [0, 0, 0]})},
            "head": {"rotation": kf({0: [0, 0, 0], 0.3: [0, 0, 15], 1.0: [0, 0, 0]})}}
    # snare: both arms fling out; the scythe hand keeps the snath upright beside the reaper
    snare = {"arm_left": {"rotation": kf({0: al, 0.3: [-60, 0, -70], 0.6: [-30, 0, 0], 0.9: al})},
             "arm_right": {"rotation": kf({0: ar, 0.3: [-40, 0, 45], 0.6: [-15, 0, 10], 0.9: ar})},
             "hand_right": {"rotation": kf({0: hr, 0.3: [0, 59, 0], 0.6: hr, 0.9: hr})},
             "body": {"rotation": kf({0: [0, 0, 0], 0.3: [-8, 0, 0], 0.6: [12, 0, 0], 0.9: [0, 0, 0]})},
             "mantle": {"rotation": kf({0: [0, 0, 0], 0.3: [-6, 0, 0], 0.6: [8, 0, 0], 0.9: [0, 0, 0]})}}
    siphon = {"arm_left": {"rotation": kf({0: al, 0.4: [-150, 0, -40], 1.4: [-155, 0, -45], 1.7: al})},
              # the scythe is raised high out to the right side, blade up and away from the hood
              "arm_right": {"rotation": kf({0: ar, 0.4: [-150, 0, -35], 1.4: [-155, 0, -38], 1.7: ar})},
              "arm_right_lower": {"rotation": kf({0: fr, 0.4: [-5, 0, 0], 1.4: [-5, 0, 0], 1.7: fr})},
              "hand_right": {"rotation": kf({0: hr, 0.4: [60, 0, 0], 1.4: [60, 0, 0], 1.7: hr})},
              "body": {"rotation": kf({0: [0, 0, 0], 0.4: [-15, 0, 0], 1.4: [-18, 0, 0], 1.7: [0, 0, 0]})},
              "head": {"rotation": kf({0: [0, 0, 0], 0.4: [-25, 0, 0], 1.4: [-28, 0, 0], 1.7: [0, 0, 0]})},
              "root": {"position": kf({0: [0, 0, 0], 0.4: [0, 3, 0], 1.4: [0, 3, 0], 1.7: [0, 0, 0]})}}
    siphon.update(tatters(1.7, 3, 16, base=-10))
    step = {"root": {"scale": kf({0: [1, 1, 1], 0.15: [1.3, 0.2, 1.3], 0.25: [0.01, 0.01, 0.01], 0.45: [0.01, 0.01, 0.01],
                                  0.55: [1.3, 0.2, 1.3], 0.7: [1, 1, 1]})},
            "void_wisp": {"scale": kf({0: [1, 1, 1], 0.15: [3, 1.5, 3], 0.55: [3, 1.5, 3], 0.7: [1, 1, 1]})}}
    hurt = {"body": {"rotation": kf({0: [0, 0, 0], 0.08: [10, 8, 0], 0.2: [-4, -4, 0], 0.3: [0, 0, 0]})},
            "head": {"rotation": kf({0: [0, 0, 0], 0.08: [15, 0, 0], 0.3: [0, 0, 0]})},
            "hood_tip": {"rotation": kf({0: list(HOOD_TIP_REST), 0.08: [HOOD_TIP_REST[0] + 10, 0, 0], 0.3: list(HOOD_TIP_REST)})}}
    # Death: the body leaves the robe. The empty robe folds in on itself and settles on the ground
    # like dropped cloth, the head sinks, the arms go limp and the scythe tips over; the void
    # wisps of the death effect rise out of it (BaseMobDeathEffects).
    # the arms fold in and sink under the cloth; the scythe hangs on the right arm, so it gets the
    # inverse scale at the same keys and keeps its size while it tips over beside the robe
    SHRINK = {0: 1.0, 0.25: 0.85, 0.5: 0.6, 0.75: 0.3, 1.0: 0.12}
    arm_shrink = kf({t: [v] * 3 for t, v in SHRINK.items()})
    death = {"root": {"scale": kf({0: [1, 1, 1], 0.3: [1.06, 0.86, 1.06], 0.7: [1.25, 0.35, 1.25], 1.0: [1.35, 0.12, 1.35]}),
                      "position": kf({0: [0, 0, 0], 0.7: [0, -2.0, 0], 1.0: [0, -2.6, 0]})},
             "head": {"rotation": kf({0: [0, 0, 0], 0.5: [25, 0, 0], 1.0: [40, 0, 0]})},
             "arm_left": {"rotation": kf({0: al, 0.5: [-5, 0, 0], 1.0: [0, 0, 12]}), "scale": arm_shrink},
             "arm_right": {"rotation": kf({0: ar, 0.5: [-15, 0, 0], 1.0: [-10, 0, -12]}), "scale": arm_shrink},
             "scythe": {"rotation": kf({0: list(SCYTHE_REST), 0.4: [70, 0, 15], 1.0: [15, 0, 30]}),
                        "scale": kf({t: [1 / v] * 3 for t, v in SHRINK.items()})}}
    return {"idle": clip(3.0, idle, loop=True), "float_walk": clip(1.2, walk, loop=True), "cleave": clip(0.9, cleave),
            "rift_cast": clip(1.2, rift), "death_mark": clip(1.0, mark), "snare": clip(0.9, snare),
            "siphon": clip(1.7, siphon), "shadow_step": clip(0.7, step), "hurt": clip(0.3, hurt),
            "death": {**clip(1.0, death), "loop": False}}  # entity is removed after 20 ticks




# ---------------------------------------------------------------- texture
# Hand-painted at vanilla density (1 texel per model pixel; the hood front gets 2 for the eyes).
# No per-texel noise: every tone comes from a rule on integer model coordinates - fold tables per
# column, light from above, AO where parts meet, tear depths per column, feature pixels at fixed
# places. Coordinates below are authored like the boxes (y without HOVER).
import math as _m
from types import SimpleNamespace

from surface import hexc as _c, texels as _texels
from umr_mob import to_geo_hd

FACE_DENSITY = {"head:north": 2}


def post_geo(geo: dict) -> None:
    """Per-face UVs at 1 texel per model pixel (build_mob builds per-face UVs only above density 1,
    the painter needs them); the hood front gets 2 texels per pixel for the eyes."""
    hd = to_geo_hd(bones(), "geometry.void_reaper", density=1, bounds=(2, 3), sizes=(64, 128, 256),
                   face_density=FACE_DENSITY)
    geo.clear()
    geo.update(hd)


# heavy dark-violet cloth, deep fold -> lit crest; SHEEN only on raised crests in the light
CLOTH = ["#060409", "#120b1d", "#1e1431", "#2c1f47", "#3e2c62", "#553f84"]
SHEEN = "#8a6cc4"
TRIM = ["#3a0610", "#6e0c1c", "#a8182c", "#d83444"]           # crimson: shadow, base, lit, highlight
ROPE = ["#4a4034", "#7a6e5a", "#a89a7e", "#cfc3a4"]          # hemp cord belt
BONE_C = ["#4a4236", "#7c725e", "#a99f86", "#d3caae", "#efe8d2"]
WOOD = ["#160d09", "#26160e", "#3a2416", "#523420", "#6c472c"]
WRAP = ["#1c0a0c", "#3c1216", "#5e1e20"]                     # leather wrap on the grips
IRON = ["#1a1a22", "#34343f", "#55556a", "#82829a", "#c4c4d4"]
CRYSTAL = ["#12061e", "#2a1048", "#45197a", "#6a2cb0", "#9a5ae0", "#c496ff", "#ead6ff"]
VOID = "#030106"
EYE = ["#24040a", "#4e0a16", "#e8203a", "#ffc4b4"]          # halo far, halo near, iris, hot core

_FACE = {(0, 0, -1): "north", (0, 0, 1): "south", (1, 0, 0): "west", (-1, 0, 0): "east",
         (0, 1, 0): "up", (0, -1, 0): "down"}


def _ctx(bone: str, cube: dict, tx: int, ty: int, p, n) -> SimpleNamespace:
    face = _FACE[tuple(n)]
    uv = cube["uv"][face]
    (ox, oy, oz), (sx, sy, sz) = cube["origin"], cube["size"]
    py = p[1] - HOVER
    return SimpleNamespace(
        bone=bone, face=face, i=tx - int(uv["uv"][0]), j=ty - int(uv["uv"][1]),
        w=int(uv["uv_size"][0]), h=int(uv["uv_size"][1]), side=face not in ("up", "down"),
        px=p[0], py=py, pz=p[2], x=_m.floor(p[0]), y=_m.floor(py), z=_m.floor(p[2]),
        size=tuple(cube["size"]), bottom=oy - HOVER, top=oy - HOVER + sy, x0=ox, x1=ox + sx, z0=oz, z1=oz + sz)


def _r(ramp, k):
    return _c(ramp[max(0, min(len(ramp) - 1, k))])


def _col(c) -> int:
    """Integer column across a side face (x on north/south, z on east/west)."""
    return c.x if c.face in ("north", "south") else c.z


def _row(c) -> int:
    """Rows above the cube's bottom edge (0 = lowest row)."""
    return _m.floor(c.py - c.bottom)


# ------------------------------------------------ folds: 2 crest, 1 lit flank, 0 mid, -1 shadow flank, -2 deep fold
# A few broad folds per face (3, of different width) instead of uniform columns. Each fold is a
# crest line that is gathered at the cord belt and fans out to the hem (and up to the chest under
# the cape): crest x = gather + (hem x - gather) * spread, spread growing with the distance from the
# belt, so near the belt the folds run diagonally into the knot. Across a fold the tone steps
# softly crest -> mid -> shadow -> deep valley, about one pixel per step.
BELT_Y = 13
# face -> (gather point, crests at full spread as (position, half width))
FOLD_CRESTS = {
    "north": (-0.5, ((-4.0, 1.5), (0.6, 1.0), (4.4, 1.3))),
    "south": (0.0, ((-4.2, 1.2), (-0.2, 1.5), (4.3, 1.1))),
    "west": (0.5, ((-2.0, 1.5), (2.8, 1.4))),      # the narrow side faces carry two folds
    "east": (0.5, ((-2.4, 1.4), (2.4, 1.6))),
}


def _spread(t: float) -> float:
    return 0.6 + 0.4 * max(0.0, min(1.0, t))


def _fold_at(face: str, u: float, t: float, shift: float = 0.0) -> int:
    """Fold level at face column centre ``u`` for fan amount ``t`` (0 at the belt, 1 fully fanned).
    Soft three-step profile: crest (1 px at the belt, up to 2 px fanned), a lit flank on both sides
    (wider towards the light at -x), mid tone, then the shadow sinking into a valley halfway to the
    next fold; the valley only goes fully dark where the folds are far apart."""
    if face not in FOLD_CRESTS:
        return 0
    g, crests = FOLD_CRESTS[face]
    t = max(0.0, min(1.0, t))
    s = _spread(t)
    pos = [(g + (x + shift - g) * s, w) for x, w in crests]
    for p, w in pos:
        d = u - p
        cw = (0.3 + 0.4 * t) * w
        if abs(d) < cw:
            return 2 if t > 0.35 else 1
        if abs(d) < cw + 0.2 + 0.3 * t + (0.45 if d < 0 else 0.0):
            return 1
    for (p0, _), (p1, _) in zip(pos, pos[1:]):
        m, gap = (p0 + p1) / 2, p1 - p0
        dm = abs(u - m)
        if dm < 0.5:
            return -2 if gap >= 3.8 else -1
        if dm < 1.3 and gap >= 3.4:
            return -1
    return 0

def _robe_t(c) -> float:
    """Fan amount below the belt: 0 at the belt, 1 at the hem (y 3)."""
    return (BELT_Y - (c.y + 0.5)) / 10.0


def _fold(c, shift: int = 0, t: float | None = None) -> int:
    if not c.side:
        return 0
    return _fold_at(c.face, _col(c) + 0.5, _robe_t(c) if t is None else t, shift)


# tear depth (rows cut away from the bottom) per column of the hem and the torn panels
TEAR_N = {-6: 1, -5: 0, -4: 2, -3: 1, -2: 0, -1: 1, 0: 0, 1: 2, 2: 1, 3: 0, 4: 2, 5: 1}
TEAR_S = {-6: 2, -5: 1, -4: 0, -3: 2, -2: 1, -1: 0, 0: 2, 1: 1, 2: 0, 3: 1, 4: 2, 5: 0}
TEAR_W = {-5: 1, -4: 2, -3: 0, -2: 1, -1: 2, 0: 0, 1: 1, 2: 2, 3: 0, 4: 1, 5: 2}
TEAR_E = {-5: 2, -4: 0, -3: 1, -2: 2, -1: 0, 0: 1, 1: 2, 2: 0, 3: 1, 4: 2, 5: 1}
_TEARS = {"north": TEAR_N, "south": TEAR_S, "west": TEAR_W, "east": TEAR_E}


def _tear(c, shift: int = 0, scale: int = 1) -> int:
    return _TEARS[c.face].get(((_col(c) + shift + 6) % 12) - 6, 1) * scale if c.side else 0


def _cloth(k: int, fold: int, sheen_ok: bool = False):
    """Cloth tone: k is the light level (3 = mid), fold the fold table value."""
    if sheen_ok and fold == 2 and k + fold >= 6:
        return _c(SHEEN)
    return _r(CLOTH, k + fold)


# ------------------------------------------------ robe, body, cape, tatters, sleeves
def _gather_crease(c) -> bool:
    """Where the cord belt bunches the cloth: short diagonal creases pulled into the knot, two
    rows under the belt on the front and back, broken off before they reach the fold crests."""
    if c.face not in ("north", "south") or not 11 <= c.y <= 12:
        return False
    k = c.x + (c.y - 11) * (1 if c.x < 0 else -1)
    return k in (-4, -2, 2, 4) if c.face == "north" else k in (-3, 3)


def _robe(c):
    tier = {10: "waist", 6: "mid", 3: "hem"}[round(c.bottom)]
    if c.face == "down":
        return None if tier == "hem" else _r(CLOTH, 0)     # open skirt: one looks up into the dark
    if c.face == "up":
        return _r(CLOTH, 4 + (1 if _fold_at("north", c.x + 0.5, 1.0) == 2 else 0))   # flare shelves catch the light
    f, row = _fold(c), _row(c)
    if tier == "hem":
        tear = _tear(c)
        if row < tear:
            return None
        k = 2 + (1 if row == 2 else 0) - (1 if row == tear else 0)   # frayed lowest row in shadow
        return _cloth(k, f)
    if tier == "mid":
        if row == 0:
            return _r(TRIM, 2 if f > 0 else 1 if f > -2 else 0)       # crimson trim band above the hem
        return _cloth(3 + (1 if row == 3 else 0), f, sheen_ok=row == 3)
    # waist tier: cord belt on the top row, AO under it, cord ends hanging at the front
    if row == 3:
        if c.face == "north" and c.x in (-1, 0):
            return _r(ROPE, 3 if c.x == 0 else 2)                     # the knot
        return _r(ROPE, 2 if (_col(c) + (0 if c.face in ("north", "west") else 1)) % 2 else 1)  # twisted cord
    if c.face == "north" and c.x == -1 and row in (1, 2):
        return _r(ROPE, 2 if row == 2 else 1)                         # cord end, right
    if c.face == "north" and c.x == 1 and row in (0, 1, 2):
        return _r(ROPE, 2 if row == 2 else 1 if row == 1 else 0)      # cord end, left (longer)
    if _gather_crease(c):
        return _r(CLOTH, 1)
    return _cloth(3 - (1 if row == 2 else 0), f)


def _body(c):
    """Under-robe between belt and cape: recessed, so darker; the folds fan up from the belt to the
    chest, the front overlap is only a thin dark seam."""
    if not c.side:
        return _r(CLOTH, 1)
    k = 2 - (1 if c.y >= 18 else 0)                                   # shadow under the cape
    if c.face == "north" and c.x == -1:
        return _r(CLOTH, 1)                                           # overlap seam
    f = _fold(c, t=(c.y + 0.5 - BELT_Y) / 6.0)
    return _cloth(k, max(-1, min(1, f)))


def _mantle(c):
    if c.size == tuple(DRAPE):                                        # torn panel down the back
        if c.face == "down":
            return None
        if c.face == "up":
            return _r(CLOTH, 1)
        row = _row(c)
        tear = _tear(c, 3, 1) + (1 if _col(c) % 3 == 0 else 0)
        if row < tear:
            return None
        k = 3 - (1 if row >= 5 else 0) - (1 if row == tear else 0) - (1 if row <= 1 else 0)
        return _cloth(k, _fold(c, 1, t=(19 - c.y) / 7.0 + 0.4))
    if c.face == "down":
        return _r(CLOTH, 0)
    if c.face == "up":
        # shoulders catch the light; folds radiate from the neck
        r = max(abs(c.px), abs(c.pz) * 1.4)
        return _c(SHEEN) if (c.x in (-5, 4) and -2 <= c.z <= 1) else _r(CLOTH, 5 if r > 3.5 else 4)
    row = _row(c)
    if c.face == "north" and c.x in (-1, 0) and row in (2, 3):        # bone clasp at the throat
        return _r(BONE_C, (4 if row == 3 else 2) if c.x == 0 else (3 if row == 3 else 1))
    f = _fold(c, t=(24 - c.y) / 5.0 + 0.2)                            # folds fan down from the neck
    if row == 0:
        # thin cape edge: a dark crimson piping that only lights up on the fold crests
        return _r(TRIM, 1) if f > 0 else _r(TRIM, 0) if f > -2 else _r(CLOTH, 1)
    return _cloth(3 + (1 if row == 4 else 0), f, sheen_ok=row == 4)


def _tatter(c):
    if c.face == "down":
        return None
    if c.face == "up":
        return _r(CLOTH, 1)
    row = _row(c)
    salt = len(c.bone)
    tear = _tear(c, salt)
    if row < tear:
        return None
    top = c.top - c.bottom
    k = 2 + (1 if row >= top - 2 else 0) - (1 if row == tear else 0)
    return _cloth(k, _fold(c, t=1.0))                                 # the hem folds run on into the strips

def _sleeve(c):
    s = c.size
    cuff = s in ((4, 4, 4), (4, 2, 2))
    if c.face == "down":
        return _c(VOID) if cuff else _r(CLOTH, 0)                     # inside of the wide sleeve
    if c.face == "up":
        return _r(CLOTH, 4)
    row = _row(c)
    left = c.px > 0
    f = {0: 1, 1: 2, 2: 0, 3: -1}[(_col(c) + (0 if left else 2)) % 4]
    if cuff:
        if row == 0 and (c.size == (4, 2, 2) or c.face == "north" or (c.side and c.face != "south" and c.pz < 0)):
            return _r(TRIM, 2 if f > 0 else 1)                        # crimson edge along the lowest hem of the cuff
        return _cloth(3 - (1 if row == 1 else 0), f)
    top = round(c.top - c.bottom) - 1
    return _cloth(3 + (1 if row == top else 0) - (1 if row == 0 else 0), f, sheen_ok=row == top)


# ------------------------------------------------ hood
HOOD_N = {-5: 0, -4: 1, -3: 2, -2: 0, -1: -1, 0: 1, 1: 2, 2: 0, 3: -1, 4: 1}
# Hood sides and back use the robe's broad-fold function (_fold_at). The folds fan out under the
# crown (t = 1) and gather towards the hood point low at the back (t = 0): on the back the gather
# point is the centre seam, on the sides it is the back edge (+z) where the point hangs.
HOOD_Y0, HOOD_Y1 = 24, 31
# back: the two panels bulge either side of the seam, a narrower fold runs down each back corner
FOLD_CRESTS["hood_south"] = (0.0, ((-4.6, 1.0), (-1.6, 1.4), (1.6, 1.4), (4.6, 1.0)))
FOLD_CRESTS["hood_west"] = (4.0, ((-2.6, 1.3), (0.4, 1.5), (3.2, 1.0)))  # column = z, the point is at +z
FOLD_CRESTS["hood_east"] = (4.0, ((-2.2, 1.4), (0.8, 1.3), (3.3, 1.0)))


def _hood_t(c) -> float:
    """Fan amount on the hood: 0 low at the neck where the folds run into the point, 1 at the crown."""
    return (c.y + 0.5 - HOOD_Y0) / (HOOD_Y1 - HOOD_Y0 - 1)


def _hood_seam(c) -> bool:
    """Centre seam down the back: one column (x 0 on odd-width faces, x -1 on even ones)."""
    return c.face == "south" and c.size[0] >= 3 and abs(c.px + 0.25) < 0.5


def _hood_cloth(c, shift: int = 0):
    """Broad folds falling from the crown and gathering at the hood point; lit at the crown, dark
    at the neck, a centre seam down the back."""
    if c.face == "down":
        return _r(CLOTH, 1)
    if c.face == "up":
        return _c(SHEEN) if c.x == 0 and c.size == (6, 1, 6) else _r(CLOTH, 4)
    if c.face == "north":
        f = HOOD_N.get(_col(c) + shift, 0)
        k = 3 + (1 if c.y >= 30 else 0) - (1 if c.y <= 25 else 0)
        return _c(SHEEN) if k + f >= 6 and c.y >= 30 else _r(CLOTH, k + f)
    t = _hood_t(c)
    k = 3 + (1 if c.y >= 30 else 0) - (1 if c.y <= 25 else 0)   # light from above, the neck in shadow
    if _hood_seam(c):
        return _r(CLOTH, k - 1 - (1 if c.y <= 25 else 0))       # stitched seam, one step under the cloth
    f = _fold_at("hood_" + c.face, _col(c) + 0.5, t)
    return _cloth(k, f, sheen_ok=c.y >= 30)                     # only the crests at the crown shine


def _opening(c):
    """Back of the hood opening (2 texels per pixel): darkness with two glowing crimson eyes."""
    i, j = c.i, c.j                                       # 18 x 14, opening = i 2..15
    eyes = {(5, 4), (6, 4), (11, 4), (12, 4)}
    core = {(6, 4), (11, 4)}                              # hot inner corner of each eye
    if (i, j) in core:
        return (_c(EYE[3]), True)
    if (i, j) in eyes:
        return (_c(EYE[2]), True)
    if (i, j) in {(5, 5), (6, 5), (11, 5), (12, 5)}:
        return (_c(EYE[1]), True)                         # lower lid glow
    near = any(abs(i - a) <= 1 and abs(j - b) <= 1 for a, b in eyes)
    if near:
        return (_c(EYE[1] if j == 4 else EYE[0]), True)   # faint red halo
    far = any(abs(i - a) <= 2 and abs(j - b) <= 2 for a, b in eyes)
    if far and j in (3, 4, 5):
        return (_c(EYE[0]), True)
    if j == 0 or i in (2, 15):
        return _c("#0c0714")                              # rim of the opening, barely lit
    return _c(VOID)


def _head(c):
    s = c.size
    if s == (9, 7, 5):                                    # shell
        if c.face == "north":
            return _opening(c)
        return _hood_cloth(c)
    if s == (1, 7, 2):                                    # cheek flaps
        inner = (c.face == "west" and c.px < 0) or (c.face == "east" and c.px > 0)
        if inner:
            return _r(CLOTH, 0 if c.z >= -4 else 1)       # inner side, falling into shadow
        if c.face == "north":
            edge = (c.i == 1) if c.px < 0 else (c.i == 0)  # texel next to the opening
            if edge:
                return _r(TRIM, 1 if c.j < 10 else 0)     # crimson lining, fading into the shadow
            return _r(CLOTH, 4 if c.j < 6 else 3 if c.j < 11 else 2)
        if c.face in ("down", "up"):
            return _r(CLOTH, 1)
        return _hood_cloth(c)
    if s == (9, 1, 2):                                    # brim
        if c.face == "down":
            return _c(VOID)
        if c.face == "north":
            return _r(TRIM, 2) if c.j == 1 else _r(CLOTH, 5)
        return _hood_cloth(c)
    if s == (6, 1, 6) and c.face == "north":              # crown edge catching the light
        return _c(SHEEN) if c.j == 0 and abs(c.px) < 2 else _r(CLOTH, 5 if c.j == 0 else 4)
    if s == (2, 2, 1) and c.face == "north":              # peak
        if c.j == 3:
            return _r(TRIM, 1)
        return _c(SHEEN) if c.j == 0 else _r(CLOTH, 5 if c.j == 1 else 4)
    return _hood_cloth(c)


def _hood_tip(c):
    if c.face == "down":
        return _r(CLOTH, 2)                               # the narrowing steps must not read as holes
    return _hood_cloth(c, 1)


# ------------------------------------------------ bone hands
def _bone(c):
    s = c.size
    lit = {"up": 4, "north": 3, "west": 3, "east": 2, "south": 2, "down": 1}[c.face]
    if c.bone == "thumb_right":
        return _r(BONE_C, lit + (1 if c.face == "north" else 0))
    if s == (1, 6, 1):                                    # forearm: wrist joint, elbow knob, a crack
        row = _row(c)
        if row == 0:
            return _r(BONE_C, 1)                          # wrist joint
        if row == 3 and c.face in ("north", "east"):
            return _r(BONE_C, lit - 1)
        return _r(BONE_C, lit + (1 if row in (1, 4) and c.face != "down" else 0) - (1 if row == 5 else 0))
    if s == (3, 2, 2):                                    # closed fist round the snath
        if c.face == "up":
            return _r(BONE_C, 4 if (c.i + c.j) % 2 == 0 else 2)    # knuckles with the gaps between
        if c.face == "down":
            return _r(BONE_C, 1)
        if c.j == 1:
            return _r(BONE_C, 1 if c.i == 0 else 2)       # finger joint line
        return _r(BONE_C, lit + (1 if c.i == 0 else 0))  # knuckle row
    # finger bones
    row = _row(c)
    if s == (1, 2, 1):
        return _r(BONE_C, lit if row == 1 else lit - 1 if c.face != "up" else lit)
    return _r(BONE_C, lit)


# ------------------------------------------------ scythe
GRAIN = [2, 2, 3, 2, 1, 2, 3, 3, 2, 1, 1, 2, 3, 2, 2, 1]   # long streaks along the snath


def _scythe(c):
    s = c.size
    y = c.y
    if s == (2, 3, 2):                                    # iron collar with rivets
        if c.face == "up":
            return _r(IRON, 3)
        if c.face == "down":
            return _r(IRON, 0)
        row = _row(c)
        if row in (0, 2):
            return _r(IRON, 1 if row == 0 else 3)         # banded edges, lit on top
        rivet = c.i == (0 if c.face in ("north", "west") else 1)
        return _r(IRON, 4) if rivet else _r(IRON, 2)
    if s == (1, 2, 1):                                    # finial spike
        return _r(IRON, 3 if _row(c) == 1 or c.face == "up" else 2)
    # snath
    if c.face in ("up", "down"):
        return _r(WOOD, 2)
    shade = {"north": 0, "west": 1, "south": -1, "east": 0}[c.face]
    off = {"north": 0, "west": 5, "south": 9, "east": 13}[c.face]
    grip = 6 <= y <= 10 or 18 <= y <= 20
    if grip:
        if y in (6, 10, 18, 20):
            return _r(WRAP, 2) if y in (10, 20) else _r(WRAP, 0)   # binding at both ends
        return _r(WRAP, 2 if (y + {"north": 0, "west": 1, "south": 2, "east": 3}[c.face]) % 3 == 0 else 1)  # spiral wrap
    return _r(WOOD, GRAIN[(y + off) % len(GRAIN)] + shade)


def _blade(c):
    """Violet crystal: dark spine, facet bands, a bright bevel and a glowing cutting edge below."""
    if c.face == "down":
        return (_r(CRYSTAL, 5), True)                     # the edge seen from below: lilac glow
    if c.face == "up":
        return _r(CRYSTAL, 1)
    if c.face in ("north", "south"):
        return _r(CRYSTAL, 2) if c.j < c.h - 1 else (_r(CRYSTAL, 5), True)
    j, h = c.j, c.h
    if j == h - 1:
        return (_r(CRYSTAL, 6 if (c.z + (1 if c.face == "west" else 0)) % 3 == 0 else 5), True)  # cutting edge, glinting
    if j == h - 2 and h > 2:
        return _r(CRYSTAL, 4)                             # bevel
    # facets: diagonal light lines across the dark crystal, the spine darkest
    line = (c.z - j) % 3 == 0
    if j == 0 and not line:
        return _r(CRYSTAL, 1)
    return _r(CRYSTAL, 4 if line else 2 + (1 if (c.z - j) % 3 == 1 else 0))


def _wisp(c):
    """Void smoke under the robe: a dark puff that breaks up downwards into strands."""
    if c.face == "up":
        return _r(CRYSTAL, 1)
    if c.face == "down":
        return None
    gaps = {0: (2,), 1: (0, 2), 2: (1,), 3: (0, 3)}.get(c.i % 4, ())
    if c.j == c.h - 1 and c.i % 2 == 1:
        return None
    if c.j == 1 and c.i in gaps and c.i % 3 == 0:
        return None
    if c.j == 0 and c.i in (1, 2):
        return (_r(CRYSTAL, 3), True)
    return _r(CRYSTAL, 2 if c.j == 0 else 1)


def _paint(bone: str, c):
    if bone == "scythe_gem":
        return (_r(CRYSTAL, 6 if c.face in ("north", "east") else 5), True)
    if bone.startswith("scythe_blade"):
        return _blade(c)
    if bone == "scythe":
        return _scythe(c)
    if bone == "thumb_right" or bone.startswith("hand_") or bone.endswith("_lower"):
        return _bone(c)
    if bone == "void_wisp":
        return _wisp(c)
    if bone == "head":
        return _head(c)
    if bone == "hood_tip":
        return _hood_tip(c)
    if bone == "mantle":
        return _mantle(c)
    if bone.startswith("tatter"):
        return _tatter(c)
    if bone.startswith("arm_"):
        return _sleeve(c)
    if bone == "robe":
        return _robe(c)
    return _body(c)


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
    "name": "Void Reaper", "name_de": "Leerensensenmann", "faction": "Void",
    "summary": "Schwebender Kapuzenschnitter der Leere mit Knochenhänden und Kristallsense: spaltet, öffnet Risse, markiert Opfer, saugt Leben und verschwindet im Schatten.",
    "abilities": ["Sensenspalter (Cleave)", "Leerenriss", "Todesmal", "Fesselschlinge", "Lebensentzug (Siphon)", "Schattenschritt"],
    "sounds": [], "triggers": ["cleave", "rift_cast", "death_mark", "snare", "siphon", "shadow_step"],
    "density": 1, "post_geo": post_geo, "bones": bones, "clips": clips, "clips_absolute": True, "scale": 1.0,
    "bounds": (2, 3), "materials": [("*", _material)],
}
