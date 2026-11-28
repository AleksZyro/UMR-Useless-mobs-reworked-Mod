"""Void Reaper: floating hooded reaper, a skeleton inside a heavy torn robe, crystal scythe.

Hitbox 0.70 x 2.00. Keeps the entity's clip contract: idle, float_walk, cleave, rift_cast,
death_mark, snare, siphon, shadow_step, hurt, death (VoidReaperEntity, existing renderer).

Humanoid pass: a skeletal figure wears the robe.
* A clean Minecraft-skeleton face in an open hood (side, top and back panels round a hollow,
  the back rounded off in steps into the cowl): a bone cranium set back in the hood with square
  dark sockets holding the crimson glow, a nose hole and a teeth row, and a hinged ``jaw`` that
  drops open in siphon and death_mark. A neck vertebra shows in the V of a heavy cowl.
* Arms read like vanilla skeleton arms: 2-wide bones (upper arm, forearm) and a simple bony hand
  whose chunky fingers (``fingers_*``, ``fingers_*_tip``) close round the snath; a thumb lies over
  the top. The right hand keeps the scythe; the left hand hangs half open and closes on the upper
  grip in the cleave.
* The monk sleeve is cloth of its own (``sleeve_*`` on the upper arm, the wide hanging cuff
  ``sleeve_*_cuff``) and swings and droops separately from the bones.
* Torso: chest wider than the waist.
* Robe: a belted waist piece on the root (the torso twists above it) and four separate panels
  (front, back, two sides) that trail and billow behind; the six tatters hang from the panels.
Arm joint pivots, the fist hole and the scythe are unchanged from the approved grips, so the
forward-kinematics cleave poses (CLEAVE) still put both fists on the two grips.
Clips state full poses (``clips_absolute``); the build subtracts the rest rotation.
Faces -Z; model left = +X.
"""
from __future__ import annotations

from umr_mob import Bone, box, clip, cycle, kf, mirror, wave

HOVER = 3
ARM_REST = {"arm_left": (-10, 0, -5), "arm_right": (-5, 0, 8)}
# The right hand holds the scythe like a staff: elbow bent, forearm forward, the snath standing
# upright through the closed fist ACROSS the forearm (the fist's hole runs along the hand's Z, so
# with the forearm level the shaft is vertical). The left forearm hangs slightly bent.
FOREARM_REST = {"arm_right_lower": (-50, 0, 0), "hand_right": (-35, 0, -12),
                "arm_left_lower": (-18, 0, 0), "hand_left": (-8, 0, 0)}
# finger joints: 0 = closed round the snath; the free left claw hangs half open
FINGERS_OPEN = {"fingers_left": (0, 0, -55), "fingers_left_tip": (0, 0, -35)}
FINGERS_SPREAD = {"fingers_left": [0, 0, -80], "fingers_left_tip": [0, 0, -15]}
HEAD_REST = (7, 0, 0)       # the hood hangs forward: a slight hunch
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
# Robe tatters: name -> (parent panel, pivot, cube, rest rotation, sway phase, sway amount factor).
# Tops sit 0.5 inside the hem (no coplanar faces), bottoms at different heights.
TATTERS = {
    "tatter_mid": ("robe_front", (-1, 3, -3.9), box(-2.5, -0.5, -4.4, 3, 4, 2), (0, 0, 0), 0.35, 1.0),
    "tatter_front": ("robe_front", (3, 3, -3.9), box(1.5, 0.5, -4.4, 3, 3, 2), (0, 0, 0), 0.85, 0.8),
    "tatter_left": ("robe_left", (5.5, 3, 0.5), box(4.1, -1.5, -1.5, 2, 5, 4), (0, 0, -6), 0.1, 1.0),
    "tatter_right": ("robe_right", (-5.5, 3, 1.5), box(-6.1, 0, -0.5, 2, 4, 4), (0, 0, 6), 0.6, 0.9),
    "tatter_back": ("robe_back", (0.5, 3, 4.9), box(-1.5, -1.5, 3.9, 4, 5, 2), (0, 0, 0), 0.5, 1.2),
    "tatter_back_side": ("robe_back", (-3, 3, 4.9), box(-4.5, -0.5, 3.9, 3, 4, 2), (0, 0, 0), 0.15, 1.0),
}


def _rest() -> dict:
    out = {**ARM_REST, **FOREARM_REST, **FINGERS_OPEN, "scythe": SCYTHE_REST, "head": HEAD_REST,
           "hood_tip": HOOD_TIP_REST}
    out.update({n: t[3] for n, t in TATTERS.items() if any(t[3])})
    return out


def bones() -> list[Bone]:
    y = HOVER

    def b(x0, y0, z0, sx, sy, sz):
        return box(x0, y0 + y, z0, sx, sy, sz)

    core = [
        Bone("root", None, (0, 0, 0)),
        # ---- torso: chest wider and deeper than the waist
        Bone("body", "root", (0, 14 + y, 0), cubes=[
            b(-4, 18, -2.5, 8, 6, 5),            # chest (under-robe), dark V at the neck
            b(-3.5, 13, -2, 7, 5, 4),            # waist
            b(-1, 22.5, -1, 2, 3, 2)]),          # neck bone up into the hood
        # ---- heavy cowl: yoke over the shoulders and two front flaps leaving a V at the throat
        Bone("mantle", "body", (0, 23 + y, 0), cubes=[
            b(-5.5, 20, -1.5, 11, 4, 5),         # yoke
            b(-5.5, 19, -3.5, 4, 5, 2),          # front flap, model right
            b(1.5, 19, -3.5, 4, 5, 2)]),         # front flap, model left
        Bone("cape_drape", "mantle", (0, 20.5 + y, 3.5), cubes=[b(-4.5, 12.5, 3.25, 9, 8, 1)]),
        # ---- open hood: side, top and back panels round a hollow, the skull sits back inside
        Bone("head", "body", (0, 24 + y, 0), rotation=HEAD_REST, cubes=[
            b(-4.5, 24, -5, 1, 7, 7),            # side panel, model right
            b(3.5, 24, -5, 1, 7, 7),             # side panel, model left
            b(-4.5, 31, -5, 9, 1, 6),            # top panel with the brim
            b(-3, 32, -5, 6, 1, 6),              # crown, rounds the top
            b(-1, 31, -6, 2, 2, 1),              # peak at the front of the crown
            # the back rounds off in steps, each lower and narrower, down into the cowl
            b(-4, 24, 1, 8, 7, 1),               # back panel, top at 31
            b(-3.5, 24, 2, 7, 6, 1),             # step, top at 30
            b(-3, 24, 3, 6, 4, 1),               # step, top at 28
            b(-2, 24, 4, 4, 3, 1)]),             # step, top at 27
        # the hood's point hangs from the last step down over the cape
        Bone("hood_tip", "head", (0, 27 + y, 4.75), rotation=HOOD_TIP_REST, cubes=[
            b(-1.5, 22.5, 4.25, 3, 4, 1), b(-0.5, 20, 4.5, 1, 3, 1)]),
        # a clean skeleton face set back in the hood (front two pixels behind the brim)
        Bone("skull", "head", (0, 26 + y, 0), cubes=[b(-3, 25.5, -3, 6, 5, 3)]),
        # hinged jaw: the hinge sits at the back, positive X drops the chin open
        Bone("jaw", "skull", (0, 25.5 + y, 0), cubes=[b(-2.5, 23.5, -2.75, 5, 2, 3)]),
        # ---- robe: belted waist piece on the root, four panels hang from it
        Bone("robe", "root", (0, 14 + y, 0), cubes=[b(-4.5, 10, -3, 9, 4, 6)]),
        Bone("void_wisp", "robe", (0, 2 + y, 0), cubes=[b(-2, -2, -1.5, 4, 3, 3)]),
        Bone("robe_front", "robe", (0, 10.5 + y, -2.5), cubes=[
            b(-5.5, 6, -3.5, 11, 5, 2), b(-6, 3, -4.5, 12, 3, 2)]),
        Bone("robe_back", "robe", (0, 10.5 + y, 3), cubes=[
            b(-5.5, 6, 2.5, 11, 5, 2), b(-6, 3, 3.5, 12, 3, 2)]),
        # ---- scythe (unchanged): the snath runs straight through the right fist
        Bone("scythe", "hand_right", (-5.5, 8 + y, 0), rotation=SCYTHE_REST, cubes=[
            b(-6, -6, -0.5, 1, 36, 1),           # snath, its foot rests on the ground at idle
            b(-6.5, 26, -1, 2, 3, 2),            # iron collar where the blade is fixed
            b(-6, 29, -0.5, 1, 2, 1)]),          # finial above the collar
        Bone("scythe_gem", "scythe", (-7, 27.5 + y, 0), cubes=[b(-7.5, 27, -0.5, 1, 1, 1)]),
        Bone("scythe_blade", "scythe", (-5.5, 28 + y, -1), rotation=(-6, 0, 0), cubes=[b(-6, 25.5, -6, 1, 4, 5)]),
        Bone("scythe_blade_mid", "scythe_blade", (-5.5, 28 + y, -6), rotation=(14, 0, 0), cubes=[b(-6, 26, -11, 1, 3, 5)]),
        Bone("scythe_blade_tip", "scythe_blade_mid", (-5.5, 28 + y, -11), rotation=(24, 0, 0), cubes=[
            b(-6, 27, -15, 1, 2, 4), b(-6, 27.5, -17, 1, 1, 2)]),
    ]
    for name, (parent, pivot, (o, s), rest, _, _) in TATTERS.items():
        core.append(Bone(name, parent, (pivot[0], pivot[1] + y, pivot[2]), rotation=rest,
                         cubes=[((o[0], o[1] + y, o[2]), s)]))
    left = [
        Bone("robe_left", "robe", (4, 10.5 + y, 0.5), cubes=[b(3.5, 6, -2, 2, 5, 5), b(4, 3, -3, 2, 3, 7)]),
        # bony upper arm: shoulder ball and humerus down to the elbow
        Bone("arm_left", "body", (5, 23 + y, 0), cubes=[b(4.5, 15.5, -1, 2, 7, 2)]),
        # monk sleeve, cloth of its own: narrow at the shoulder ...
        Bone("sleeve_left", "arm_left", (5.5, 23 + y, 0), cubes=[b(4, 18, -1.5, 3, 5, 3)]),
        # ... and a wide cuff that hangs from it, lower at the back
        Bone("sleeve_left_cuff", "sleeve_left", (5.5, 18.5 + y, 0), cubes=[b(4, 13, -2, 4, 5, 4), b(4, 11, 0, 4, 2, 2)]),
        # forearm: one 2-wide bone, like a vanilla skeleton's arm
        Bone("arm_left_lower", "arm_left", (5.5, 15 + y, 0), cubes=[b(4.5, 9.5, -1, 2, 6, 2)]),
        # simple bony hand round the snath (x 5.5, y 8): back of the hand on the outer side, a thumb
        # over the top, the fingers as two chunky joints that pass under the snath and up its inner side
        Bone("hand_left", "arm_left_lower", (5.5, 9 + y, 0), cubes=[
            b(6, 7.5, -1.5, 1, 2, 3), b(4, 8.5, -2.5, 2, 1, 1)]),
        Bone("fingers_left", "hand_left", (6.5, 7.5 + y, 0), cubes=[b(5, 6.5, -1.5, 2, 1, 3)]),
        Bone("fingers_left_tip", "fingers_left", (5, 7 + y, 0), cubes=[b(4, 6.5, -1.5, 1, 2, 3)]),
    ]
    out = core + left + mirror(left)
    rest = _rest()
    for bone in out:
        if bone.name in rest:
            bone.rotation = tuple(rest[bone.name])
        elif bone.name.startswith("fingers_right"):
            bone.rotation = (0, 0, 0)        # closed round the snath
    return out


def clips() -> dict:
    REST = _rest()

    def R(name: str) -> list:
        return list(REST.get(name, (0, 0, 0)))

    al, ar = R("arm_left"), R("arm_right")
    ll, hl, fr, hr = R("arm_left_lower"), R("hand_left"), R("arm_right_lower"), R("hand_right")
    fo, fot = R("fingers_left"), R("fingers_left_tip")
    hd = R("head")
    FC = [0, 0, 0]

    def add(a, d):
        return [a[i] + d[i] for i in range(3)]

    def cloth(length: float, reps: int, amp: float, trail: float = 0.0, flare: float = 0.0) -> dict:
        """Secondary cloth motion over the whole clip (``reps`` swings, every track ends at
        ``length``): tatters, the four robe panels, the cape drape, the hood point, the sleeves and
        their cuffs. ``trail`` (deg) streams everything back (+X) as when floating forward,
        ``flare`` spreads the panels outwards; the back panel and the tatters move most."""
        def cyc(fn, n=8):
            return cycle(length, n * reps, lambda ph: fn((ph * reps) % 1.0))
        out = {}
        for name, (_, _, _, rest, phase, k) in TATTERS.items():
            side = 3 * (1 if rest[2] > 0 else -1 if rest[2] < 0 else 0)
            out[name] = {"rotation": cyc(lambda ph, r=rest, f=phase, k=k, s=side: [
                0.8 * trail + k * amp * wave(ph, f), 0, r[2] - s * wave(ph, f + 0.2)])}
        out["robe_front"] = {"rotation": cyc(lambda ph: [0.35 * trail - 0.5 * flare + 0.3 * amp * wave(ph, 0.1), 0, 0])}
        out["robe_back"] = {"rotation": cyc(lambda ph: [trail + 0.5 * flare + 0.5 * amp * wave(ph, 0.35), 0, 0])}
        out["robe_left"] = {"rotation": cyc(lambda ph: [0.6 * trail + 0.3 * amp * wave(ph, 0.6), 0,
                                                        -flare - 0.25 * amp * wave(ph, 0.8)])}
        out["robe_right"] = {"rotation": cyc(lambda ph: [0.6 * trail + 0.3 * amp * wave(ph, 0.1), 0,
                                                         flare + 0.25 * amp * wave(ph, 0.3)])}
        out["cape_drape"] = {"rotation": cyc(lambda ph: [0.9 * trail + 0.4 * amp * wave(ph, 0.45), 0, 0])}
        out["hood_tip"] = {"rotation": cyc(lambda ph: [0.4 * trail + 0.25 * amp * wave(ph, 0.5), 0, 0.2 * amp * wave(ph, 0.7)])}
        for s, sg in (("left", 1), ("right", -1)):
            out[f"sleeve_{s}"] = {"rotation": cyc(lambda ph, sg=sg: [0.2 * trail + 0.15 * amp * wave(ph, 0.55), 0,
                                                                     -sg * 0.15 * amp * wave(ph, 0.75)])}
            out[f"sleeve_{s}_cuff"] = {"rotation": cyc(lambda ph, sg=sg: [0.7 * trail + 0.45 * amp * wave(ph, 0.7 + 0.2 * sg), 0,
                                                                          -sg * 0.2 * amp * wave(ph, 0.9)])}
        out["void_wisp"] = {"scale": cyc(lambda ph: [1 + 0.25 * wave(ph), 1 + 0.4 * wave(ph, 0.25), 1 + 0.25 * wave(ph)]),
                            "rotation": cycle(length, 8, lambda ph: [0, ph * 360, 0])}
        return out

    def keyed(points: dict) -> dict:
        return {"rotation": kf(points)}

    # ---------------------------------------------------------------- idle: hover, look round
    L = 4.0
    idle = cloth(L, 2, 7)
    idle.update({
        "root": {"position": cycle(L, 16, lambda ph: [0, 1.2 * wave(2 * ph % 1.0), 0])},
        "body": {"rotation": cycle(L, 16, lambda ph: [1.5 * wave(2 * ph % 1.0, 0.2), 2 * wave(ph, 0.1), 0])},
        "robe": {"rotation": cycle(L, 16, lambda ph: [3 * wave(2 * ph % 1.0, 0.35), -1.5 * wave(ph, 0.1), 2 * wave(ph, 0.4)])},
        # the skull turns to look round, a little ahead of the body, and the jaw works slightly
        "head": {"rotation": cycle(L, 16, lambda ph: [hd[0] + 3 * wave(ph, 0.4), 18 * wave(ph), 3 * wave(ph, 0.25)])},
        "jaw": {"rotation": cycle(L, 16, lambda ph: [2 + 2 * wave(2 * ph % 1.0, 0.6), 0, 0])},
        "arm_left": {"rotation": cycle(L, 16, lambda ph: [al[0] + 4 * wave(2 * ph % 1.0, 0.1), 0, al[2] - 2 * wave(ph, 0.3)])},
        "arm_left_lower": {"rotation": cycle(L, 16, lambda ph: [ll[0] - 6 * wave(2 * ph % 1.0, 0.25), 0, 0])},
        "hand_left": {"rotation": cycle(L, 16, lambda ph: [hl[0] + 6 * wave(2 * ph % 1.0, 0.35), 0, 0])},
        # the claw flexes slowly, the tips lag the first joints
        "fingers_left": {"rotation": cycle(L, 16, lambda ph: [0, 0, fo[2] + 12 * wave(ph, 0.2)])},
        "fingers_left_tip": {"rotation": cycle(L, 16, lambda ph: [0, 0, fot[2] + 14 * wave(ph, 0.05)])},
        "arm_right": {"rotation": cycle(L, 16, lambda ph: [ar[0] + 2.5 * wave(2 * ph % 1.0, 0.6), 0, ar[2]])},
        "scythe_gem": {"scale": cycle(L, 16, lambda ph: [1 + 0.12 * wave(4 * ph % 1.0)] * 3)},
    })

    # ---------------------------------------------------------------- float_walk: robe streams back
    W = 1.2
    walk = cloth(W, 2, 9, trail=22, flare=4)
    walk.update({
        "root": {"position": cycle(W, 8, lambda ph: [0, 1.0 * wave(ph), 0])},
        # shoulders and hips counter-rotate a little; the skull keeps looking ahead
        "body": {"rotation": cycle(W, 8, lambda ph: [10, 4 * wave(ph), 2 * wave(ph, 0.25)])},
        "robe": {"rotation": cycle(W, 8, lambda ph: [7 + 2 * wave(ph, 0.3), -3 * wave(ph), 3 * wave(ph, 0.5)])},
        "head": {"rotation": cycle(W, 8, lambda ph: [hd[0] - 13, -4 * wave(ph), 0])},
        "jaw": {"rotation": cycle(W, 8, lambda ph: [3, 0, 0])},
        "arm_left": {"rotation": cycle(W, 8, lambda ph: [al[0] + 18 + 5 * wave(ph, 0.5), 0, al[2] - 4])},
        "arm_left_lower": {"rotation": cycle(W, 8, lambda ph: [ll[0] - 8 + 6 * wave(ph, 0.65), 0, 0])},
        "fingers_left": {"rotation": cycle(W, 8, lambda ph: [0, 0, fo[2] + 10 + 6 * wave(ph, 0.8)])},
        "fingers_left_tip": {"rotation": cycle(W, 8, lambda ph: [0, 0, fot[2] + 12 + 6 * wave(ph, 0.9)])},
        "arm_right": {"rotation": cycle(W, 8, lambda ph: [ar[0] + 8, 0, ar[2]])},
    })

    # ---------------------------------------------------------------- cleave
    # Cleave = reaping, not chopping: both hands on the snath (right fist on the lower grip, left
    # fist on the upper grip, the shaft running through both fists), the scythe held across the body
    # at chest height with the blade on the left end pointing forward and its edge facing back along
    # the snath. Wind-up turns the torso to the left and carries the blade out to the left side, the
    # torso then unwinds to the right and the blade sweeps a level arc across the front (edge
    # leading) and out to the front-right. The poses are solved with forward kinematics on the built
    # geo so the left fist sits on the upper grip and both fists line up with the shaft (CLEAVE).
    # The robe piece twists only a third as far (hips under the turning chest) and the cloth lags.
    rest = {"arm_right": ar, "arm_right_lower": fr, "hand_right": hr, "scythe": R("scythe"),
            "arm_left": al, "arm_left_lower": ll, "hand_left": hl, "body": [0, 0, 0]}
    times = {"windup": 0.28, "windup_hold": 0.36, "hit": 0.48, "follow": 0.6}
    C = 0.9
    cleave = cloth(C, 2, 10)
    for bone_name in rest:
        keys = {0: rest[bone_name], C: rest[bone_name]}
        for key, t in times.items():
            pose = CLEAVE["windup" if key == "windup_hold" else key][bone_name]
            if key == "windup_hold" and bone_name == "body":
                pose = [pose[0], pose[1] - 4, pose[2]]       # the wind-up keeps coiling a little
            keys[t] = list(pose)
        cleave[bone_name] = keyed(keys)
    body_y = {t: v[1] for t, v in cleave["body"]["rotation"].items()}
    cleave["robe"] = {"rotation": {t: [0, round(0.33 * v, 3), 0] for t, v in body_y.items()}}
    # the head stays on the target while the torso turns under it; the jaw snaps at the hit
    cleave["head"] = keyed({0: hd, 0.28: add(hd, [-4, 22, 0]), 0.48: add(hd, [6, -4, 0]), 0.6: add(hd, [8, -16, 0]), C: hd})
    cleave["jaw"] = keyed({0: FC, 0.36: [4, 0, 0], 0.48: [16, 0, 0], 0.62: [6, 0, 0], C: FC})
    # the left claw closes on the upper grip before the sweep and lets go after it
    cleave["fingers_left"] = keyed({0: fo, 0.22: FC, 0.7: FC, C: fo})
    cleave["fingers_left_tip"] = keyed({0: fot, 0.22: FC, 0.7: FC, C: fot})
    # cloth follow-through: the panels swing out against the turn, overshoot and settle
    cleave["robe_front"] = keyed({0: FC, 0.28: [-6, 0, 0], 0.48: [12, 0, 0], 0.64: [-5, 0, 0], C: FC})
    cleave["robe_back"] = keyed({0: FC, 0.28: [10, 0, 0], 0.48: [-6, 0, 0], 0.66: [16, 0, 0], C: FC})
    cleave["robe_left"] = keyed({0: FC, 0.28: [0, 0, -14], 0.5: [0, 0, 8], 0.68: [0, 0, -6], C: FC})
    cleave["robe_right"] = keyed({0: FC, 0.28: [0, 0, 6], 0.5: [0, 0, -16], 0.68: [0, 0, 8], C: FC})
    cleave["sleeve_left_cuff"] = keyed({0: FC, 0.28: [30, 0, 0], 0.48: [10, 0, 0], 0.62: [45, 0, 0], C: FC})
    cleave["sleeve_right_cuff"] = keyed({0: FC, 0.28: [35, 0, 0], 0.48: [15, 0, 0], 0.62: [40, 0, 0], C: FC})
    cleave["cape_drape"] = keyed({0: FC, 0.3: [6, 0, 0], 0.5: [-4, 0, 0], 0.66: [14, 0, 0], C: FC})

    # ---------------------------------------------------------------- rift_cast
    # the left claw thrusts forward and spreads, the right presents the scythe upright in front
    # (never over the hood); the sleeves droop back off the raised forearms
    rift = cloth(1.2, 2, 9, trail=-4, flare=6)
    rift.update({
        "arm_left": keyed({0: al, 0.4: [-95, 0, -15], 1.0: [-100, 0, -20], 1.2: al}),
        "arm_left_lower": keyed({0: ll, 0.25: [-40, 0, 0], 0.4: [-6, 0, 0], 1.0: [-4, 0, 0], 1.2: ll}),
        "hand_left": keyed({0: hl, 0.4: [-40, 0, 0], 1.0: [-45, 0, 0], 1.2: hl}),
        "fingers_left": keyed({0: fo, 0.3: FC, 0.45: FINGERS_SPREAD["fingers_left"], 1.0: FINGERS_SPREAD["fingers_left"], 1.2: fo}),
        "fingers_left_tip": keyed({0: fot, 0.3: FC, 0.45: FINGERS_SPREAD["fingers_left_tip"], 1.0: FINGERS_SPREAD["fingers_left_tip"], 1.2: fot}),
        "arm_right": keyed({0: ar, 0.4: [-95, 0, -15], 1.0: [-100, 0, -18], 1.2: ar}),
        "arm_right_lower": keyed({0: fr, 0.4: [-10, 0, 0], 1.0: [-8, 0, 0], 1.2: fr}),
        "hand_right": keyed({0: hr, 0.4: [15, 0, 0], 1.0: [20, 0, 0], 1.2: hr}),
        "sleeve_left_cuff": keyed({0: FC, 0.3: [25, 0, 0], 0.5: [70, 0, 0], 1.0: [65, 0, 0], 1.2: FC}),
        "sleeve_right_cuff": keyed({0: FC, 0.3: [25, 0, 0], 0.5: [70, 0, 0], 1.0: [65, 0, 0], 1.2: FC}),
        "body": keyed({0: FC, 0.25: [6, 0, 0], 0.45: [-6, 0, 0], 1.0: [-5, 0, 0], 1.2: FC}),
        "head": keyed({0: hd, 0.4: add(hd, [-15, 0, 0]), 1.2: hd}),
        "jaw": keyed({0: FC, 0.4: [14, 0, 0], 0.6: [10, 0, 0], 1.0: [14, 0, 0], 1.2: FC}),
        "scythe_gem": {"scale": kf({0: [1, 1, 1], 0.4: [1.6, 1.6, 1.6], 1.0: [1.8, 1.8, 1.8], 1.2: [1, 1, 1]})},
    })

    # ---------------------------------------------------------------- death_mark
    # the claw points at the victim, the skull tilts and the jaw drops open in a silent scream
    mark = cloth(1.0, 2, 8, flare=3)
    mark.update({
        "arm_left": keyed({0: al, 0.3: [-90, -10, 0], 0.8: [-92, -10, 0], 1.0: al}),
        "arm_left_lower": keyed({0: ll, 0.3: [-4, 0, 0], 0.8: [-6, 0, 0], 1.0: ll}),
        "hand_left": keyed({0: hl, 0.3: [-20, 0, 0], 0.5: [-35, 0, 0], 1.0: hl}),
        "fingers_left": keyed({0: fo, 0.3: [0, 0, -20], 0.8: [0, 0, -20], 1.0: fo}),
        "fingers_left_tip": keyed({0: fot, 0.3: [0, 0, -5], 0.8: [0, 0, -5], 1.0: fot}),
        "sleeve_left_cuff": keyed({0: FC, 0.3: [40, 0, 0], 0.45: [70, 0, 0], 0.8: [65, 0, 0], 1.0: FC}),
        "body": keyed({0: FC, 0.3: [-4, -8, 0], 0.8: [-4, -8, 0], 1.0: FC}),
        "head": keyed({0: hd, 0.3: add(hd, [-6, 0, 15]), 0.8: add(hd, [-8, 0, 15]), 1.0: hd}),
        "jaw": keyed({0: FC, 0.25: [8, 0, 0], 0.4: [30, 0, 0], 0.75: [28, 0, 0], 1.0: FC}),
    })

    # ---------------------------------------------------------------- snare
    # both arms fling out, the panels flare and snap back; the snath stays upright beside the reaper
    snare = cloth(0.9, 2, 8)
    snare.update({
        "arm_left": keyed({0: al, 0.3: [-60, 0, -70], 0.6: [-30, 0, 0], 0.9: al}),
        "arm_left_lower": keyed({0: ll, 0.3: [-5, 0, 0], 0.6: [-30, 0, 0], 0.9: ll}),
        "fingers_left": keyed({0: fo, 0.3: FINGERS_SPREAD["fingers_left"], 0.6: FC, 0.9: fo}),
        "fingers_left_tip": keyed({0: fot, 0.3: FINGERS_SPREAD["fingers_left_tip"], 0.6: FC, 0.9: fot}),
        "arm_right": keyed({0: ar, 0.3: [-40, 0, 45], 0.6: [-15, 0, 10], 0.9: ar}),
        "hand_right": keyed({0: hr, 0.3: [0, 59, 0], 0.6: hr, 0.9: hr}),
        "body": keyed({0: FC, 0.3: [-8, 0, 0], 0.6: [12, 0, 0], 0.9: FC}),
        "head": keyed({0: hd, 0.3: add(hd, [-8, 0, 0]), 0.6: add(hd, [8, 0, 0]), 0.9: hd}),
        "jaw": keyed({0: FC, 0.3: [18, 0, 0], 0.5: [4, 0, 0], 0.9: FC}),
        "mantle": keyed({0: FC, 0.3: [-6, 0, 0], 0.6: [8, 0, 0], 0.9: FC}),
        "robe_front": keyed({0: FC, 0.3: [-16, 0, 0], 0.6: [8, 0, 0], 0.9: FC}),
        "robe_back": keyed({0: FC, 0.3: [18, 0, 0], 0.6: [-6, 0, 0], 0.9: FC}),
        "robe_left": keyed({0: FC, 0.3: [0, 0, -28], 0.6: [0, 0, 8], 0.9: FC}),
        "robe_right": keyed({0: FC, 0.3: [0, 0, 28], 0.6: [0, 0, -8], 0.9: FC}),
        "sleeve_left_cuff": keyed({0: FC, 0.3: [-10, 0, 30], 0.6: [20, 0, -10], 0.9: FC}),
        "sleeve_right_cuff": keyed({0: FC, 0.3: [-10, 0, -30], 0.6: [20, 0, 10], 0.9: FC}),
    })

    # ---------------------------------------------------------------- siphon
    # both arms high (the scythe raised out to the right, blade up and away from the hood), the
    # skull thrown back with the jaw wide open, the robe billowing up round the rising body
    S = 1.7
    siphon = cloth(S, 3, 14, trail=-10, flare=14)
    siphon.update({
        "arm_left": keyed({0: al, 0.4: [-150, 0, -40], 1.4: [-155, 0, -45], S: al}),
        "arm_left_lower": keyed({0: ll, 0.4: [-10, 0, 0], 1.4: [-14, 0, 0], S: ll}),
        "fingers_left": keyed({0: fo, 0.4: FINGERS_SPREAD["fingers_left"], 1.4: FINGERS_SPREAD["fingers_left"], S: fo}),
        "fingers_left_tip": keyed({0: fot, 0.4: FINGERS_SPREAD["fingers_left_tip"], 0.9: [0, 0, -40], 1.4: FINGERS_SPREAD["fingers_left_tip"], S: fot}),
        "arm_right": keyed({0: ar, 0.4: [-150, 0, -35], 1.4: [-155, 0, -38], S: ar}),
        "arm_right_lower": keyed({0: fr, 0.4: [-5, 0, 0], 1.4: [-5, 0, 0], S: fr}),
        "hand_right": keyed({0: hr, 0.4: [60, 0, 0], 1.4: [60, 0, 0], S: hr}),
        "sleeve_left_cuff": keyed({0: FC, 0.3: [40, 0, 0], 0.55: [100, 0, 0], 1.4: [95, 0, 0], S: FC}),
        "sleeve_right_cuff": keyed({0: FC, 0.3: [40, 0, 0], 0.55: [100, 0, 0], 1.4: [95, 0, 0], S: FC}),
        "sleeve_left": keyed({0: FC, 0.55: [20, 0, 0], 1.4: [20, 0, 0], S: FC}),
        "sleeve_right": keyed({0: FC, 0.55: [20, 0, 0], 1.4: [20, 0, 0], S: FC}),
        "body": keyed({0: FC, 0.4: [-15, 0, 0], 1.4: [-18, 0, 0], S: FC}),
        "head": keyed({0: hd, 0.4: add(hd, [-28, 0, 0]), 1.4: add(hd, [-32, 0, 0]), S: hd}),
        "jaw": keyed({0: FC, 0.3: [10, 0, 0], 0.5: [32, 0, 0], 0.8: [26, 0, 0], 1.1: [34, 0, 0], 1.4: [30, 0, 0], S: FC}),
        "root": {"position": kf({0: [0, 0, 0], 0.4: [0, 3, 0], 1.4: [0, 3, 0], S: [0, 0, 0]})},
    })

    # ---------------------------------------------------------------- shadow_step
    step = cloth(0.7, 1, 6)
    step.update({
        "root": {"scale": kf({0: [1, 1, 1], 0.15: [1.3, 0.2, 1.3], 0.25: [0.01, 0.01, 0.01], 0.45: [0.01, 0.01, 0.01],
                              0.55: [1.3, 0.2, 1.3], 0.7: [1, 1, 1]})},
        "void_wisp": {"scale": kf({0: [1, 1, 1], 0.15: [3, 1.5, 3], 0.55: [3, 1.5, 3], 0.7: [1, 1, 1]})},
        "robe_front": keyed({0: FC, 0.15: [-35, 0, 0], 0.55: [-35, 0, 0], 0.7: FC}),
        "robe_back": keyed({0: FC, 0.15: [35, 0, 0], 0.55: [35, 0, 0], 0.7: FC}),
        "robe_left": keyed({0: FC, 0.15: [0, 0, -35], 0.55: [0, 0, -35], 0.7: FC}),
        "robe_right": keyed({0: FC, 0.15: [0, 0, 35], 0.55: [0, 0, 35], 0.7: FC}),
    })

    # ---------------------------------------------------------------- hurt
    hurt = {
        "body": keyed({0: FC, 0.08: [10, 8, 0], 0.2: [-4, -4, 0], 0.3: FC}),
        "head": keyed({0: hd, 0.08: add(hd, [15, 0, 0]), 0.3: hd}),
        "jaw": keyed({0: FC, 0.06: [18, 0, 0], 0.16: [0, 0, 0], 0.22: [6, 0, 0], 0.3: FC}),
        "hood_tip": keyed({0: FC, 0.08: [10, 0, 0], 0.3: FC}),
        "robe_front": keyed({0: FC, 0.1: [10, 0, 0], 0.22: [-4, 0, 0], 0.3: FC}),
        "robe_back": keyed({0: FC, 0.1: [-8, 0, 0], 0.22: [10, 0, 0], 0.3: FC}),
        "sleeve_left_cuff": keyed({0: FC, 0.1: [-15, 0, 0], 0.22: [12, 0, 0], 0.3: FC}),
        "sleeve_right_cuff": keyed({0: FC, 0.1: [-15, 0, 0], 0.22: [12, 0, 0], 0.3: FC}),
        "fingers_left": keyed({0: fo, 0.08: FINGERS_SPREAD["fingers_left"], 0.3: fo}),
    }

    # ---------------------------------------------------------------- death
    # The skeleton gives out and leaves an empty robe heap: the jaw drops, the skull lolls back,
    # the arms go limp and the scythe slips; then the whole figure falls to the ground, the bones
    # sink and crumble into the robe (body down and smaller), the empty hood flops forward on top,
    # and the robe panels splay out flat round the collapsed waist. The void wisps of the death
    # effect rise out of it (BaseMobDeathEffects). The entity is removed after 20 ticks.
    SHRINK = {0: 1.0, 0.3: 0.95, 0.55: 0.8, 0.8: 0.65, 1.0: 0.6}
    death = {
        "root": {"position": kf({0: [0, 0, 0], 0.3: [0, -1, 0], 0.65: [0, -9, 0], 1.0: [0, -10, 0]})},
        "body": {"rotation": kf({0: FC, 0.3: [-6, 0, 0], 0.65: [20, 0, 4], 1.0: [24, 0, 4]}),
                 "position": kf({0: [0, 0, 0], 0.3: [0, 0, 0], 0.65: [0, -3, 0], 1.0: [0, -4, 0]}),
                 "scale": kf({t: [v] * 3 for t, v in SHRINK.items()})},
        "head": keyed({0: hd, 0.3: add(hd, [-18, 0, 0]), 0.65: add(hd, [50, 0, 8]), 1.0: add(hd, [70, 0, 10])}),
        "jaw": keyed({0: FC, 0.15: [30, 0, 0], 0.5: [22, 0, 0], 1.0: [10, 0, 0]}),
        "arm_left": keyed({0: al, 0.4: [-5, 0, -2], 1.0: [10, 0, 8]}),
        "arm_left_lower": keyed({0: ll, 0.4: [0, 0, 0], 1.0: [0, 0, 0]}),
        "arm_right": keyed({0: ar, 0.4: [-15, 0, 4], 1.0: [5, 0, -8]}),
        "arm_right_lower": keyed({0: fr, 0.4: [-30, 0, 0], 1.0: [-5, 0, 0]}),
        "fingers_right": keyed({0: FC, 0.3: [0, 0, 50], 1.0: [0, 0, 60]}),
        "scythe": keyed({0: R("scythe"), 0.4: [70, 0, 15], 0.75: [20, 0, 35], 1.0: [10, 0, 38]}),
        "robe": {"scale": kf({0: [1, 1, 1], 0.55: [1, 1, 1], 1.0: [1.1, 0.7, 1.1]})},
        "robe_front": keyed({0: FC, 0.5: [-10, 0, 0], 0.8: [-45, 0, 0], 1.0: [-52, 0, 0]}),
        "robe_back": keyed({0: FC, 0.5: [12, 0, 0], 0.8: [48, 0, 0], 1.0: [55, 0, 0]}),
        "robe_left": keyed({0: FC, 0.5: [0, 0, -12], 0.8: [0, 0, -45], 1.0: [0, 0, -52]}),
        "robe_right": keyed({0: FC, 0.5: [0, 0, 12], 0.8: [0, 0, 45], 1.0: [0, 0, 52]}),
        "cape_drape": keyed({0: FC, 0.6: [20, 0, 0], 1.0: [50, 0, 0]}),
        "sleeve_left_cuff": keyed({0: FC, 0.5: [20, 0, 0], 1.0: [30, 0, 0]}),
        "sleeve_right_cuff": keyed({0: FC, 0.5: [20, 0, 0], 1.0: [30, 0, 0]}),
        "void_wisp": {"scale": kf({0: [1, 1, 1], 0.5: [1.6, 0.6, 1.6], 0.8: [0.01, 0.01, 0.01], 1.0: [0.01, 0.01, 0.01]})},
    }
    return {"idle": clip(L, idle, loop=True), "float_walk": clip(W, walk, loop=True), "cleave": clip(C, cleave),
            "rift_cast": clip(1.2, rift), "death_mark": clip(1.0, mark), "snare": clip(0.9, snare),
            "siphon": clip(S, siphon), "shadow_step": clip(0.7, step), "hurt": clip(0.3, hurt),
            "death": {**clip(1.0, death), "loop": False}}  # entity is removed after 20 ticks


# ---------------------------------------------------------------- texture
# Hand-painted at vanilla density (1 texel per model pixel; the skull's front faces get 2 for the
# sockets, cheekbones and teeth). No per-texel noise: every tone comes from a rule on integer model
# coordinates - fold tables per column, light from above, AO where parts meet, tear depths per
# column, feature pixels at fixed places. Coordinates below are authored like the boxes (y without
# HOVER).
import math as _m
from types import SimpleNamespace

from surface import hexc as _c, texels as _texels
from umr_mob import to_geo_hd

FACE_DENSITY = {"skull:north": 2, "jaw:north": 2}


def post_geo(geo: dict) -> None:
    """Per-face UVs at 1 texel per model pixel (build_mob builds per-face UVs only above density 1,
    the painter needs them); the skull's front faces get 2 texels per pixel."""
    hd = to_geo_hd(bones(), "geometry.void_reaper", density=1, bounds=(2, 3), sizes=(64, 128, 256),
                   face_density=FACE_DENSITY)
    geo.clear()
    geo.update(hd)


# heavy dark-violet cloth, deep fold -> lit crest; SHEEN only on raised crests in the light
CLOTH = ["#060409", "#120b1d", "#1e1431", "#2c1f47", "#3e2c62", "#553f84"]
SHEEN = "#8a6cc4"
TRIM = ["#3a0610", "#6e0c1c", "#a8182c", "#d83444"]           # crimson: shadow, base, lit, highlight
ROPE = ["#4a4034", "#7a6e5a", "#a89a7e", "#cfc3a4"]          # hemp cord belt
BONE_C = ["#2e2820", "#4a4236", "#7c725e", "#a99f86", "#d3caae", "#efe8d2"]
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
FOLD_CRESTS = {
    "north": (-0.5, ((-4.0, 1.5), (0.6, 1.0), (4.4, 1.3))),
    "south": (0.0, ((-4.2, 1.2), (-0.2, 1.5), (4.3, 1.1))),
    "west": (0.5, ((-2.0, 1.5), (2.8, 1.4))),      # the narrow side faces carry two folds
    "east": (0.5, ((-2.4, 1.4), (2.4, 1.6))),
}


def _spread(t: float) -> float:
    return 0.6 + 0.4 * max(0.0, min(1.0, t))


def _fold_at(face: str, u: float, t: float, shift: float = 0.0) -> int:
    """Fold level at face column centre ``u`` for fan amount ``t`` (0 at the belt, 1 fully fanned)."""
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


# ------------------------------------------------ robe: waist piece and the four panels
def _gather_crease(c) -> bool:
    """Where the cord belt bunches the cloth: short diagonal creases pulled into the knot."""
    if c.face not in ("north", "south") or not 11 <= c.y <= 12:
        return False
    k = c.x + (c.y - 11) * (1 if c.x < 0 else -1)
    return k in (-4, -2, 2, 4) if c.face == "north" else k in (-3, 3)


def _waist(c):
    """Belted waist piece: cord belt on the top row, AO under it, cord ends hanging at the front."""
    if c.face in ("up", "down"):
        return _r(CLOTH, 0 if c.face == "down" else 2)
    f, row = _fold(c), _row(c)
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


# panel -> (outer face, inner face, tear table of its own, column axis)
PANELS = {
    "robe_front": ("north", "south", TEAR_N, "x"),
    "robe_back": ("south", "north", TEAR_S, "x"),
    "robe_left": ("west", "east", TEAR_W, "z"),
    "robe_right": ("east", "west", TEAR_E, "z"),
}


def _panel(c):
    """A robe panel (2 px slab). Outer face: broad folds, crimson trim band, torn hem. The inner
    face is the dark inside of the skirt and is torn at exactly the same columns as the outer face,
    so the holes go through; the slab's narrow end faces are cloth one step darker."""
    outer, inner, tears, axis = PANELS[c.bone]
    hem = c.size[1] == 3
    if c.face == "down":
        return None if hem else _r(CLOTH, 0)
    if c.face == "up":
        return _r(CLOTH, 4 if hem else 2)                             # the flare shelf catches the light
    col = c.x if axis == "x" else c.z
    if c.face not in (outer, inner):                                  # narrow end of the slab
        col = (c.x if axis == "x" else c.z)
    row = _row(c)
    if hem:
        tear = tears.get(((col + 6) % 12) - 6, 1)
        if row < tear:
            return None
        if c.face == inner:
            return _r(CLOTH, 0 if row > tear else 1)
        f = _fold(c) if c.face == outer else 0
        k = 2 + (1 if row == 2 else 0) - (1 if row == tear else 0)    # frayed lowest row in shadow
        return _cloth(k - (1 if c.face != outer else 0), f)
    # mid tier: trim band at the bottom, the top row gathered under the belt
    if c.face == inner:
        return _r(CLOTH, 1 if row == 0 else 0)
    f = _fold(c) if c.face == outer else 0
    if row == 0:
        return _r(TRIM, 2 if f > 0 else 1 if f > -2 else 0)          # crimson trim band above the hem
    if row == 4:
        return _cloth(2, max(-1, min(0, f)))                          # tucked under the belt, in its shadow
    k = 3 + (1 if row == 3 else 0) - (1 if c.face != outer else 0)
    return _cloth(k, f, sheen_ok=row == 3 and c.face == outer)


# ------------------------------------------------ torso
def _body(c):
    s = c.size
    if not c.side:
        return _r(CLOTH, 1)
    chest = s == (8, 6, 5)
    if chest and c.face == "north" and -2 <= c.x <= 1:
        return _r(CLOTH, 0) if abs(c.px) > 1 else _c(VOID)            # the open V at the throat
    k = 2 - (1 if c.y >= 18 else 0)                                   # shadow under the cowl
    if c.face == "north" and c.x == -1:
        return _r(CLOTH, 1)                                           # overlap seam
    f = _fold(c, t=(c.y + 0.5 - BELT_Y) / 6.0)
    return _cloth(k, max(-1, min(1, f)))


def _neck(c):
    """Neck bone: two segments, lit at the front."""
    return _r(BONE_C, (3 if c.face == "north" else 2) - (1 if _row(c) == 1 else 0))


# ------------------------------------------------ cowl and cape
def _mantle(c):
    if c.face == "down":
        return _r(CLOTH, 0)
    if c.face == "up":
        # shoulders catch the light; folds radiate from the neck
        r = max(abs(c.px), abs(c.pz) * 1.4)
        return _c(SHEEN) if (c.x in (-5, 4) and -1 <= c.z <= 1) else _r(CLOTH, 5 if r > 3.5 else 4)
    row = _row(c)
    flap = c.size == (4, 5, 2)
    if flap and c.face in ("west", "east") and abs(c.px) < 2:
        return _r(TRIM, 1) if row >= 1 else _r(TRIM, 0)               # crimson lining at the V's edge
    if flap and c.face == "north" and (c.x in (-2, 1)):
        return _r(TRIM, 2 if row >= 3 else 1)                         # lining turned out along the V
    f = _fold(c, t=(24 - c.y) / 5.0 + 0.2)                            # folds fan down from the neck
    if row == 0:
        return _r(TRIM, 1) if f > 0 else _r(TRIM, 0) if f > -2 else _r(CLOTH, 1)  # thin crimson piping
    return _cloth(3 + (1 if row == c.size[1] - 1 else 0), f, sheen_ok=row == c.size[1] - 1)


def _drape(c):
    if c.face == "down":
        return None
    if c.face == "up":
        return _r(CLOTH, 1)
    row = _row(c)
    tear = _tear(c, 3, 1) + (1 if _col(c) % 3 == 0 else 0)
    if row < tear:
        return None
    if c.face == "north":
        return _r(CLOTH, 0 if row > tear else 1)                      # inner side against the back
    k = 3 - (1 if row >= 6 else 0) - (1 if row == tear else 0) - (1 if row <= 1 else 0)
    return _cloth(k, _fold(c, 1, t=(20 - c.y) / 8.0 + 0.4))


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
    cuff = c.bone.endswith("_cuff")
    if c.face == "down":
        return _c(VOID) if cuff else _r(CLOTH, 0)                     # inside of the wide sleeve
    if c.face == "up":
        return _r(CLOTH, 4) if not cuff else _r(CLOTH, 1)
    row = _row(c)
    left = c.px > 0
    f = {0: 1, 1: 2, 2: 0, 3: -1}[(_col(c) + (0 if left else 2)) % 4]
    if cuff:
        lip = c.size == (4, 2, 2)
        if row == 0 and (lip or c.face == "north" or (c.side and c.face != "south" and c.pz < 0)):
            return _r(TRIM, 2 if f > 0 else 1)                        # crimson edge along the lowest hem
        k = 3 - (1 if row == 1 else 0) + (1 if row == c.size[1] - 1 else 0)
        return _cloth(k - 1 if row == c.size[1] - 1 else k, f)       # top row in the upper sleeve's shadow
    top = round(c.top - c.bottom) - 1
    return _cloth(3 + (1 if row == top else 0) - (1 if row == 0 else 0), f, sheen_ok=row == top)


# ------------------------------------------------ hood and skull
HOOD_N = {-5: 0, -4: 1, -3: 2, -2: 0, -1: -1, 0: 1, 1: 2, 2: 0, 3: -1, 4: 1}
HOOD_Y0, HOOD_Y1 = 24, 31
FOLD_CRESTS["hood_south"] = (0.0, ((-4.6, 1.0), (-1.6, 1.4), (1.6, 1.4), (4.6, 1.0)))
FOLD_CRESTS["hood_west"] = (4.0, ((-2.6, 1.3), (0.4, 1.5), (3.2, 1.0)))  # column = z, the point is at +z
FOLD_CRESTS["hood_east"] = (4.0, ((-2.2, 1.4), (0.8, 1.3), (3.3, 1.0)))


def _hood_t(c) -> float:
    return (c.y + 0.5 - HOOD_Y0) / (HOOD_Y1 - HOOD_Y0 - 1)


def _hood_seam(c) -> bool:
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
    k = 3 + (1 if c.y >= 30 else 0) - (1 if c.y <= 25 else 0)
    if _hood_seam(c):
        return _r(CLOTH, k - 1 - (1 if c.y <= 25 else 0))
    f = _fold_at("hood_" + c.face, _col(c) + 0.5, t)
    return _cloth(k, f, sheen_ok=c.y >= 30)


def _hood_inside(c):
    """Inside of the hood: almost black, a faint crimson glow from the eyes near the front."""
    if c.pz < -2.5 and 27 <= c.y <= 28:
        return _c(EYE[0])                                 # faint red spill from the eyes
    return _c(VOID) if c.pz > -4 or c.y < 30 else _r(CLOTH, 0)


def _head(c):
    s = c.size
    if s == (1, 7, 7):                                    # side panels
        inner = (c.face == "west" and c.px < 0) or (c.face == "east" and c.px > 0)
        if inner:
            return _hood_inside(c)
        if c.face == "north":                             # front edge round the opening
            return _r(TRIM, 1 if c.y >= 26 else 0) if c.y < 30 else _r(TRIM, 2)
        if c.face == "down":
            return _r(CLOTH, 1)
        if c.face == "up":
            return _r(CLOTH, 4)
        return _hood_cloth(c)
    if s == (9, 1, 6):                                    # top panel with the brim
        if c.face == "down":
            return _hood_inside(c) if abs(c.px) < 3.5 else _r(CLOTH, 1)
        if c.face == "north":
            return _r(TRIM, 2) if abs(c.px) < 3.5 else _r(TRIM, 1)    # crimson lining along the brim
        return _hood_cloth(c)
    if s == (8, 7, 1) and c.face == "north":              # back panel, inside
        return _c(VOID)
    if s in ((8, 7, 1), (7, 6, 1), (6, 4, 1), (4, 3, 1)) and c.face in ("south", "west", "east", "up"):
        # rounded back: the outer columns of each step turn away from the light
        half = s[0] / 2
        edge = abs(c.px) > half - 1 if c.face in ("south", "up") else True
        base = _hood_cloth(c)
        if edge and c.face != "up":
            k = 2 + (1 if c.y >= 29 else 0) - (1 if c.y <= 25 else 0)
            return _r(CLOTH, k)
        return base
    if s == (6, 1, 6) and c.face == "north":              # crown edge catching the light
        return _c(SHEEN) if c.j == 0 and abs(c.px) < 2 else _r(CLOTH, 5)
    if s == (2, 2, 1) and c.face == "north":              # peak
        if c.j == 1:
            return _r(TRIM, 1)
        return _c(SHEEN)
    return _hood_cloth(c)


def _hood_tip(c):
    if c.face == "down":
        return _r(CLOTH, 2)
    return _hood_cloth(c, 1)


# A clean Minecraft-skeleton face (2 texels per pixel on the front): bone grey-beige, a soft
# shadow from the hood's brim across the top rows, square dark sockets with the crimson glow, a
# nose hole and a teeth row. The cranium's sides fall into the hood's shadow.
EYES = ((1, 4), (7, 10))                                  # socket columns i0..i1 (texels)


def _skull_front(c):
    """12 x 10 texels: rows 0-1 forehead under the brim's shadow, 2-4 sockets, 5-6 nose,
    7 cheeks, 8-9 teeth."""
    i, j = c.i, c.j
    for i0, i1 in EYES:
        if i0 <= i <= i1 and 2 <= j <= 4:
            if j == 3 and i0 + 1 <= i <= i0 + 2:
                return (_c(EYE[2]) if i == i0 + 1 + (i0 > 5) else _c(EYE[3]), True)   # glowing eye
            return _r(SKULL, 0)                           # dark square socket
    if j in (5, 6) and i in (5, 6):
        return _r(SKULL, 0) if j == 6 or i == 5 else _r(SKULL, 1)                 # nose hole
    if j in (8, 9) and 2 <= i <= 9:
        return _r(BONE_C, 4) if (i + (j == 9)) % 2 == 0 else _r(SKULL, 1)        # teeth row
    if j == 0:
        return _r(BONE_C, 2)                              # soft shadow under the brim
    if j == 1:
        return _r(BONE_C, 3)
    return _r(BONE_C, 4 if j in (5, 6, 7) and 2 <= i <= 9 else 3)


SKULL = ["#2a2420", "#3e362e"]                            # socket dark, gap dark


def _skull(c):
    if c.face == "north":
        return _skull_front(c)
    if c.face == "up":
        return _r(BONE_C, 1)
    return _r(BONE_C, 2 if c.pz < -2 and c.face != "down" else 1)   # sides in the hood's shadow


def _jaw(c):
    """Jaw: lower teeth row along the top front, a plain bone chin."""
    if c.face == "north":                                 # 10 x 4 texels
        if c.j == 0:
            return _r(BONE_C, 4) if c.i % 2 == 1 and 1 <= c.i <= 8 else _r(SKULL, 1)
        return _r(BONE_C, 3 if c.j == 1 else 2)
    if c.face == "up":
        return _r(SKULL, 0)
    return _r(BONE_C, 1)


# ------------------------------------------------ bones of the arms and hands
def _bone(c):
    """Vanilla-skeleton style bones: light from above, the joint rows a step darker; the hand's
    fingers show as three columns with dark gaps between them."""
    s = c.size
    lit = {"up": 4, "north": 3, "west": 3, "east": 2, "south": 2, "down": 1}[c.face]
    row = _row(c)
    if s in ((2, 6, 2), (2, 7, 2)):                       # upper arm / forearm
        if row in (0, s[1] - 1):
            return _r(BONE_C, lit - 1)                    # joint ends
        return _r(BONE_C, lit)
    if s == (1, 2, 3):                                    # back of the hand
        return _r(BONE_C, lit - (1 if row == 0 else 0))
    if s == (2, 1, 1):                                    # thumb
        return _r(BONE_C, lit)
    if s in ((2, 1, 3), (1, 2, 3)):                       # fingers: three columns along z
        if c.face in ("north", "south"):
            return _r(BONE_C, lit - (1 if (s == (1, 2, 3) and row == 0) else 0))
        gap = _m.floor(c.pz + 1.5) == 1                   # the middle finger sits a step darker
        return _r(BONE_C, lit - (1 if gap else 0))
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
            return _r(IRON, 1 if row == 0 else 3)
        rivet = c.i == (0 if c.face in ("north", "west") else 1)
        return _r(IRON, 4) if rivet else _r(IRON, 2)
    if s == (1, 2, 1):                                    # finial spike
        return _r(IRON, 3 if _row(c) == 1 or c.face == "up" else 2)
    if c.face in ("up", "down"):
        return _r(WOOD, 2)
    shade = {"north": 0, "west": 1, "south": -1, "east": 0}[c.face]
    off = {"north": 0, "west": 5, "south": 9, "east": 13}[c.face]
    grip = 6 <= y <= 10 or 18 <= y <= 20
    if grip:
        if y in (6, 10, 18, 20):
            return _r(WRAP, 2) if y in (10, 20) else _r(WRAP, 0)
        return _r(WRAP, 2 if (y + {"north": 0, "west": 1, "south": 2, "east": 3}[c.face]) % 3 == 0 else 1)
    return _r(WOOD, GRAIN[(y + off) % len(GRAIN)] + shade)


def _blade(c):
    """Violet crystal: dark spine, facet bands, a bright bevel and a glowing cutting edge below."""
    if c.face == "down":
        return (_r(CRYSTAL, 5), True)
    if c.face == "up":
        return _r(CRYSTAL, 1)
    if c.face in ("north", "south"):
        return _r(CRYSTAL, 2) if c.j < c.h - 1 else (_r(CRYSTAL, 5), True)
    j, h = c.j, c.h
    if j == h - 1:
        return (_r(CRYSTAL, 6 if (c.z + (1 if c.face == "west" else 0)) % 3 == 0 else 5), True)
    if j == h - 2 and h > 2:
        return _r(CRYSTAL, 4)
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
    if bone.startswith(("hand_", "fingers_")) or bone.endswith("_lower"):
        return _bone(c)
    if bone.startswith("arm_"):
        return _bone(c)
    if bone.startswith("sleeve_"):
        return _sleeve(c)
    if bone == "void_wisp":
        return _wisp(c)
    if bone == "skull":
        return _skull(c)
    if bone == "jaw":
        return _jaw(c)
    if bone == "head":
        return _head(c)
    if bone == "hood_tip":
        return _hood_tip(c)
    if bone == "mantle":
        return _mantle(c)
    if bone == "cape_drape":
        return _drape(c)
    if bone.startswith("tatter"):
        return _tatter(c)
    if bone in PANELS:
        return _panel(c)
    if bone == "robe":
        return _waist(c)
    if c.size == (2, 3, 2):
        return _neck(c)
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
    "summary": "Schwebender Kapuzenschnitter der Leere: ein Skelett in zerrissener Robe mit Kristallsense; spaltet, öffnet Risse, markiert Opfer, saugt Leben und verschwindet im Schatten.",
    "abilities": ["Sensenspalter (Cleave)", "Leerenriss", "Todesmal", "Fesselschlinge", "Lebensentzug (Siphon)", "Schattenschritt"],
    "sounds": [], "triggers": ["cleave", "rift_cast", "death_mark", "snare", "siphon", "shadow_step"],
    "density": 1, "post_geo": post_geo, "bones": bones, "clips": clips, "clips_absolute": True, "scale": 1.0,
    "bounds": (2, 3), "materials": [("*", _material)],
}
