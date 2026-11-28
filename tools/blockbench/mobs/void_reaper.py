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
ARM_REST = {"arm_left": (-10, 0, -5), "arm_right": (-25, 0, 5)}
SCYTHE_REST = (25, 0, -5)  # cancels the arm rest so the snath stands upright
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
            box(-6, -2 + y, -0.5, 1, 32, 1),            # snath, foot just above the ground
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
        Bone("hand_left", "arm_left_lower", (5.5, 9 + y, 0), cubes=[box(4.5, 7 + y, -1, 2, 2, 2), box(4.5, 5 + y, -1, 1, 2, 1),
                                                                     box(5.5, 6 + y, -1, 1, 1, 1)]),
    ]
    # the right fist closes round the snath: thumb on the inner side
    thumb = [Bone("thumb_right", "hand_right", (-4.5, 8 + y, 0), cubes=[box(-4.5, 7.5 + y, -1.5, 1, 1, 1)])]
    out = core + left + mirror(left) + thumb
    for b in out:
        if b.name in ARM_REST:
            b.rotation = ARM_REST[b.name]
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

    cleave = {"arm_right": {"rotation": kf({0: ar, 0.3: [-170, 0, 30], 0.38: [-175, 0, 32], 0.52: [-35, 0, -25], 0.62: [-25, 0, -15], 0.9: ar})},
              "arm_left": {"rotation": kf({0: al, 0.3: [-60, 0, -20], 0.52: [-20, 0, -5], 0.9: al})},
              "body": {"rotation": kf({0: [0, 0, 0], 0.3: [-12, 32, 0], 0.52: [18, -38, 0], 0.62: [14, -30, 0], 0.9: [0, 0, 0]})},
              "head": {"rotation": kf({0: [0, 0, 0], 0.3: [-10, 20, 0], 0.52: [10, -20, 0], 0.9: [0, 0, 0]})}}
    cleave.update(tatters(0.9, 2, 14))
    rift = {"arm_left": {"rotation": kf({0: al, 0.4: [-95, 0, -15], 1.0: [-100, 0, -20], 1.2: al})},
            "arm_right": {"rotation": kf({0: ar, 0.4: [-95, 0, 15], 1.0: [-100, 0, 20], 1.2: ar})},
            "hand_left": {"rotation": kf({0: [0, 0, 0], 0.4: [-40, 0, 0], 1.0: [-45, 0, 0], 1.2: [0, 0, 0]})},
            "head": {"rotation": kf({0: [0, 0, 0], 0.4: [-15, 0, 0], 1.2: [0, 0, 0]})},
            "scythe_gem": {"scale": kf({0: [1, 1, 1], 0.4: [1.6, 1.6, 1.6], 1.0: [1.8, 1.8, 1.8], 1.2: [1, 1, 1]})}}
    mark = {"arm_left": {"rotation": kf({0: al, 0.3: [-90, -10, 0], 0.8: [-92, -10, 0], 1.0: al})},
            "hand_left": {"rotation": kf({0: [0, 0, 0], 0.3: [-20, 0, 0], 0.5: [-35, 0, 0], 1.0: [0, 0, 0]})},
            "head": {"rotation": kf({0: [0, 0, 0], 0.3: [0, 0, 15], 1.0: [0, 0, 0]})}}
    snare = {"arm_left": {"rotation": kf({0: al, 0.3: [-60, 0, -70], 0.6: [-30, 0, 0], 0.9: al})},
             "arm_right": {"rotation": kf({0: ar, 0.3: [-60, 0, 70], 0.6: [-30, 0, 0], 0.9: ar})},
             "body": {"rotation": kf({0: [0, 0, 0], 0.3: [-8, 0, 0], 0.6: [12, 0, 0], 0.9: [0, 0, 0]})},
             "mantle": {"rotation": kf({0: [0, 0, 0], 0.3: [-6, 0, 0], 0.6: [8, 0, 0], 0.9: [0, 0, 0]})}}
    siphon = {"arm_left": {"rotation": kf({0: al, 0.4: [-150, 0, -40], 1.4: [-155, 0, -45], 1.7: al})},
              "arm_right": {"rotation": kf({0: ar, 0.4: [-150, 0, 40], 1.4: [-155, 0, 45], 1.7: ar})},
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
             "scythe": {"rotation": kf({0: list(SCYTHE_REST), 0.4: [25, 0, 15], 1.0: [25, 0, 75]}),
                        "scale": kf({t: [1 / v] * 3 for t, v in SHRINK.items()})}}
    return {"idle": clip(3.0, idle, loop=True), "float_walk": clip(1.2, walk, loop=True), "cleave": clip(0.9, cleave),
            "rift_cast": clip(1.2, rift), "death_mark": clip(1.0, mark), "snare": clip(0.9, snare),
            "siphon": clip(1.7, siphon), "shadow_step": clip(0.7, step), "hurt": clip(0.3, hurt),
            "death": {**clip(1.0, death), "loop": False}}  # entity is removed after 20 ticks


# ---------------------------------------------------------------- texture (one material per part)
import math as _m

from surface import hash01 as _h, hexc as _c, surface_material as _surface

CLOTH = ["#07050b", "#150e22", "#251a3a", "#3a2a58", "#52397a"]
TRIM = ["#5a0a18", "#9a1426", "#e0283c"]
BONE_C = ["#6e6658", "#9c9282", "#c8c0aa", "#e4dcc8"]
VOID = ["#030106", "#1a0a2a", "#5a1e8a", "#b060f0"]
SHAFT = ["#120c14", "#22182a", "#34263c"]
SHEEN = "#7a5ab4"  # violet sheen on the raised folds


def _fold(along: float, y: float) -> float:
    """Vertical cloth folds in -1.5..1.5; they widen towards the hem, where the robe flares."""
    height = max(0.0, min(1.0, (y - HOVER) / 30))
    u = along * (0.95 + 0.5 * height) + 0.45 * _m.sin(y * 0.31)
    return _m.sin(u * 1.4) + 0.5 * _m.sin(u * 2.7 + 1.1)


def _cloth(p, n, salt: int = 1):
    """Heavy void cloth: vertical folds (deep folds near black, raised folds with a violet sheen),
    darker towards the hem; ledges between robe tiers read as shadowed overhangs."""
    x, y, z = p
    k = _h(_m.floor(x * 4), _m.floor(y * 4), _m.floor(z * 4), salt)
    if n[1] < 0:
        return _c(CLOTH[0])
    if n[1] > 0:
        return _c(CLOTH[2] if k < 0.7 else CLOTH[1])
    along = x if n[2] != 0 else z
    height = max(0.0, min(1.0, (y - HOVER) / 30))
    v = _fold(along + salt * 0.37, y) + 0.9 * (height - 0.5) + 0.3 * (k - 0.5)
    if v < -1.05:
        return _c(CLOTH[0])
    if v < -0.35:
        return _c(CLOTH[1])
    if v < 0.35:
        return _c(CLOTH[2])
    if v < 0.95:
        return _c(CLOTH[3])
    return _c(SHEEN if _h(_m.floor(along * 2), _m.floor(y * 1.5), 3, salt) > 0.4 else CLOTH[4])


def _hood(p, n, salt: int):
    """Hood cloth: a few broad folds falling from the crown, lit at the top, dark at the neck."""
    x, y, z = p
    k = _h(_m.floor(x * 4), _m.floor(y * 4), _m.floor(z * 4), salt)
    if n[1] < 0:
        return _c(CLOTH[0])
    if n[1] > 0:
        return _c(CLOTH[3] if k < 0.7 else CLOTH[2])
    along = x if n[2] != 0 else z
    v = 0.8 * _m.sin(along * 1.3 + 0.6) + 1.6 * ((y - HOVER - 24) / 9) - 0.6 + 0.3 * (k - 0.5)
    return _c(CLOTH[0] if v < -0.9 else CLOTH[1] if v < -0.2 else CLOTH[2] if v < 0.45 else
              CLOTH[3] if v < 0.95 else SHEEN)


def _torn(p, n, cube, depth: float, salt: int) -> bool:
    """True where a cloth edge is torn away: V-shaped notches of random depth along the bottom."""
    along = p[0] if n[2] != 0 else p[2]
    t = along * 1.7 + salt * 0.31
    tri = 1 - abs(2 * (t - _m.floor(t)) - 1)
    d = p[1] - cube["origin"][1]
    return d < depth * (0.25 + 0.75 * _h(_m.floor(t), salt, 7, 71)) * tri + 0.12


def _reaper_material():
    def material(pt, cube, name):
        size = cube["size"]

        def fn(bone, p, n):
            x, y, z = p
            y0 = cube["origin"][1]
            d = y - y0  # height above the cube's bottom edge
            if bone == "scythe_gem":
                return (_c(VOID[3] if n[0] < 0 else VOID[2]), True)
            if bone.startswith("scythe_blade"):
                if y - y0 < 0.6 and n[1] <= 0:
                    return (_c(TRIM[2]), True)  # the cutting edge along the inner curve glows
                if y - y0 < 1.2 and n[0] != 0:
                    return _c(VOID[2])  # bevel above the edge
                k = _h(_m.floor(z * 2), _m.floor(y * 2), 1, 73)
                if n[1] > 0:
                    return _c(VOID[1])  # spine
                if y - y0 > cube["size"][1] - 0.6:
                    return _c(VOID[1])  # darker back of the blade
                # violet crystal face with lighter facets, so the blade reads against any background
                return (_c(VOID[3]), True) if k > 0.9 else _c(VOID[2] if k > 0.35 else "#46177a")
            if bone == "scythe":
                if size == [2, 3, 2]:
                    k = _h(_m.floor(y * 2), _m.floor(z * 2), _m.floor(x * 2), 75)
                    return _c(TRIM[0] if abs(y - (26.5 + HOVER)) < 0.5 else SHAFT[2] if k < 0.6 else SHAFT[1])  # collar
                if 6 + HOVER < y < 11 + HOVER or 18 + HOVER < y < 21 + HOVER:
                    return _c(TRIM[0] if _m.floor(y * 2) % 2 else SHAFT[0])  # wrapped grips where the hands hold
                k = _h(1, _m.floor(y * 2), 3, 77)
                return _c(SHAFT[2] if n[0] < 0 or k > 0.85 else SHAFT[1])  # snath, grain flecks
            if bone == "thumb_right":
                return _c(BONE_C[2])
            if bone.startswith("hand_") or bone.endswith("_lower"):
                k = _h(_m.floor(x * 4), _m.floor(y * 4), _m.floor(z * 4), 79)
                joint = abs((y * 2) % 2 - 1) < 0.12
                return _c(BONE_C[0] if joint else BONE_C[3] if n[1] > 0 else BONE_C[2] if k < 0.7 else BONE_C[1])
            if bone == "void_wisp":
                k = _h(_m.floor(x * 2), _m.floor(y * 2), _m.floor(z * 2), 83)
                if k < 0.3:
                    return None  # the smoke breaks up
                return (_c(VOID[2] if k > 0.8 else VOID[1]), k > 0.8)
            if bone == "head":
                if size == [9, 7, 5] and n[2] < 0:  # shell front: the back of the opening
                    if abs(x) < 3.5 and y < HOVER + 31.0:
                        if HOVER + 28.4 < y < HOVER + 29.3 and 1.0 < abs(x) < 2.3:
                            return (_c("#ffb0a0" if abs(x) < 1.5 else TRIM[2]), True)  # eyes in the dark
                        if HOVER + 28.1 < y < HOVER + 29.6 and 0.8 < abs(x) < 2.6:
                            return _c(TRIM[0])  # faint red halo round the eyes
                        return _c(VOID[0])  # the hood holds only darkness
                    return _c(CLOTH[1])
                if size == [1, 7, 2]:  # cheek flaps
                    if n[0] != 0 and n[0] * x < 0:
                        return _c(CLOTH[0] if z > -4.4 else CLOTH[1])  # inner side, falling into shadow
                    if n[2] < 0:
                        return _c(TRIM[0] if abs(x) < 3.75 else CLOTH[3])  # rim with a crimson lining edge
                if size == [9, 1, 2]:  # brim
                    if n[1] < 0:
                        return _c(VOID[0])
                    if n[2] < 0:
                        return _c(TRIM[0] if d < 0.3 else CLOTH[3])  # lining edge over the opening
                if size == [6, 1, 6] and n[2] < 0:
                    return _c(CLOTH[3] if abs(x) > 2.5 else SHEEN)  # crown edge catching the light
                if size == [2, 2, 1] and n[2] < 0:  # peak
                    return _c(SHEEN if d > 1.0 else CLOTH[3])
                return _hood(p, n, 5)
            if bone == "hood_tip":
                if n[1] < 0:
                    return _c(CLOTH[2])  # the narrowing steps must not read as dark holes
                return _hood(p, n, 21)
            if bone == "mantle":
                if size == DRAPE:  # torn cape panel down the back
                    if n[1] < 0 or (n[1] == 0 and _torn(p, n, cube, 2.2, 17)):
                        return None
                    return _cloth(p, n, 17)
                if n[2] < 0 and abs(x) < 0.8 and HOVER + 20.4 < y < HOVER + 22.0:
                    return (_c(TRIM[2]), True)  # crimson clasp
                if n[1] == 0:
                    if _torn(p, n, cube, 0.7, 19):
                        return None
                    if d < 0.55:
                        return _c(TRIM[0])  # trimmed cape edge
                return _cloth(p, n, 9)
            if bone.startswith("tatter"):
                if n[1] < 0 or (n[1] == 0 and _torn(p, n, cube, 2.2, 11 + len(bone))):
                    return None
                return _cloth(p, n, 11)
            if bone.startswith("arm_"):
                if size in (CUFF, CUFF_LIP):
                    if n[1] < 0:
                        return _c(VOID[0])  # inside of the wide sleeve
                    if n[1] == 0 and d < 0.4:
                        return _c(TRIM[0])  # crimson cuff edge
                return _cloth(p, n, 23)
            if bone == "robe":
                along = x if n[2] != 0 else z
                if size == HEM:
                    if n[1] < 0:
                        return None  # open skirt: from below one looks up into the dark robe
                    if n[1] == 0:
                        if _torn(p, n, cube, 1.6, 13):
                            return None
                        if 1.7 < d < 2.05 and _h(_m.floor(along * 3), 2, 5, 29) > 0.2:
                            return _c(TRIM[0])  # frayed crimson band above the torn hem
                if size == [9, 4, 6] and n[1] == 0:  # waist tier: twisted cord belt with a knot
                    top = cube["size"][1] - d
                    if n[2] < 0 and abs(x) < 0.75 and top < 1.1:
                        return _c(TRIM[1])  # knot
                    if n[2] < 0 and (0.25 < x < 0.65 or -0.7 < x < -0.3) and top < 3.4:
                        return _c(TRIM[0] if _m.floor(y * 3) % 2 else TRIM[1])  # hanging cord ends
                    if top < 0.55:
                        return _c(TRIM[0] if _m.floor((along + y) * 3) % 2 else "#3a0610")
                if n[2] < 0 and abs(x) < 0.25 and n[1] == 0:
                    return _c(CLOTH[0])  # the robe overlaps at the front: one deep seam fold
            return _cloth(p, n, 13)
        _surface(fn)(pt, cube, name)
    return material


SPEC = {
    "face_density": {"head:north": 8},  # crisp eyes in the hood
    "name": "Void Reaper", "name_de": "Leerensensenmann", "faction": "Void",
    "summary": "Schwebender Kapuzenschnitter der Leere mit Knochenhänden und Kristallsense: spaltet, öffnet Risse, markiert Opfer, saugt Leben und verschwindet im Schatten.",
    "abilities": ["Sensenspalter (Cleave)", "Leerenriss", "Todesmal", "Fesselschlinge", "Lebensentzug (Siphon)", "Schattenschritt"],
    "sounds": [], "triggers": ["cleave", "rift_cast", "death_mark", "snare", "siphon", "shadow_step"],
    "density": 4, "bones": bones, "clips": clips, "clips_absolute": True, "scale": 1.0, "bounds": (2, 3),
    "materials": [("*", _reaper_material())],
}
