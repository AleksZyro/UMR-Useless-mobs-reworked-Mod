"""Void Reaper: floating hooded reaper, tattered robe fading into void smoke, bone hands and a crystal scythe.

Hitbox 0.70 x 2.00. Keeps the entity's clip contract: idle, float_walk, cleave, rift_cast,
death_mark, snare, siphon, shadow_step, hurt, death (VoidReaperEntity, existing renderer).
Anatomy pass: hood with overhanging brim and a tip falling back, shoulder mantle, three robe
tatters that sway separately, a void-smoke wisp below the hem, sleeves with bare bone forearms
and fingers, scythe with shaft grip, void gem and a three-part curved crystal blade.
Clips state full poses (``clips_absolute``); the build subtracts the rest rotation.
Faces -Z; model left = +X.
"""
from __future__ import annotations

from umr_mob import Bone, box, clip, cycle, kf, mirror, wave

HOVER = 3
ARM_REST = {"arm_left": (-10, 0, -5), "arm_right": (-25, 0, 5)}
SCYTHE_REST = (25, 0, -5)  # cancels the arm rest so the snath stands upright


def bones() -> list[Bone]:
    y = HOVER
    core = [
        Bone("root", None, (0, 0, 0)),
        Bone("body", "root", (0, 14 + y, 0), cubes=[box(-4, 13 + y, -2.5, 8, 11, 5)]),
        Bone("mantle", "body", (0, 23 + y, 0), cubes=[box(-5, 20 + y, -3, 10, 4, 6)]),
        Bone("robe", "body", (0, 14 + y, 0), cubes=[box(-4.5, 6 + y, -3, 9, 8, 6)]),
        Bone("tatter_mid", "robe", (0, 6 + y, 0), cubes=[box(-1.5, 0 + y, -2.5, 3, 6, 5)]),
        Bone("void_wisp", "robe", (0, 2 + y, 0), cubes=[box(-2, -2 + y, -1.5, 4, 3, 3)]),
        Bone("head", "body", (0, 24 + y, 0), cubes=[box(-4, 24 + y, -4, 8, 8, 8), box(-4, 31 + y, -5, 8, 1, 1)]),
        Bone("hood_tip", "head", (0, 31 + y, 3), rotation=(35, 0, 0), cubes=[box(-2, 30 + y, 3, 4, 2, 3)]),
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
    left = [
        Bone("tatter_left", "robe", (3, 6 + y, 0), rotation=(0, 0, -4), cubes=[box(1.5, 1 + y, -3, 3, 5, 6)]),
        Bone("arm_left", "body", (5, 23 + y, 0), rotation=ARM_REST["arm_left"], cubes=[box(4, 15 + y, -1.5, 3, 8, 3)]),
        Bone("arm_left_lower", "arm_left", (5.5, 15 + y, 0), cubes=[box(5, 9 + y, -0.5, 1, 6, 1), box(4, 14 + y, -2, 3, 1, 4)]),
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
        """Robe tatter sway over the whole clip (``reps`` swings), so every track ends at ``length``."""
        def cyc(fn):
            return cycle(length, 8 * reps, lambda ph: fn((ph * reps) % 1.0))
        return {"tatter_left": {"rotation": cyc(lambda ph: [base + amp * wave(ph, 0.1), 0, -4 + 3 * wave(ph, 0.3)])},
                "tatter_mid": {"rotation": cyc(lambda ph: [base + amp * wave(ph, 0.35), 0, 0])},
                "tatter_right": {"rotation": cyc(lambda ph: [base + amp * wave(ph, 0.6), 0, 4 - 3 * wave(ph, 0.8)])},
                "void_wisp": {"scale": cyc(lambda ph: [1 + 0.25 * wave(ph), 1 + 0.4 * wave(ph, 0.25), 1 + 0.25 * wave(ph)]),
                              "rotation": cycle(length, 8, lambda ph: [0, ph * 360, 0])}}

    idle = {"root": {"position": cycle(3.0, 8, lambda ph: [0, 1.2 * wave(ph), 0])},
            "robe": {"rotation": cycle(3.0, 8, lambda ph: [4 * wave(ph, 0.2), 0, 2 * wave(ph, 0.4)])},
            "head": {"rotation": cycle(4.0, 8, lambda ph: [3 * wave(ph, 0.4), 15 * wave(ph), 0])},
            "hood_tip": {"rotation": cycle(4.0, 8, lambda ph: [35 + 4 * wave(ph, 0.2), 0, 3 * wave(ph, 0.5)])},
            "arm_left": {"rotation": cycle(3.0, 8, lambda ph: [al[0] + 4 * wave(ph, 0.1), 0, al[2]])},
            "arm_right": {"rotation": cycle(3.0, 8, lambda ph: [ar[0] + 3 * wave(ph, 0.6), 0, ar[2]])},
            "hand_left": {"rotation": cycle(3.0, 8, lambda ph: [6 * wave(ph, 0.3), 0, 0])},
            "scythe_gem": {"scale": cycle(1.5, 6, lambda ph: [1 + 0.12 * wave(ph)] * 3)}}
    idle.update(tatters(3.0, 2, 8))
    walk = {"root": {"position": cycle(1.2, 8, lambda ph: [0, 1.0 * wave(ph), 0])},
            "body": {"rotation": cycle(1.2, 8, lambda ph: [7, 0, 2 * wave(ph)])},
            "robe": {"rotation": cycle(1.2, 8, lambda ph: [-14, 0, 4 * wave(ph)])},
            "head": {"rotation": cycle(1.2, 8, lambda ph: [-10, 0, 0])},
            "hood_tip": {"rotation": cycle(0.6, 6, lambda ph: [50 + 8 * wave(ph), 0, 0])},
            "arm_left": {"rotation": cycle(1.2, 8, lambda ph: [al[0] + 15, 0, al[2] - 5])},
            "arm_right": {"rotation": cycle(1.2, 8, lambda ph: [ar[0] + 10, 0, ar[2]])}}
    walk.update(tatters(1.2, 2, 12, base=-25))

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
            "hood_tip": {"rotation": kf({0: [35, 0, 0], 0.08: [10, 0, 0], 0.3: [35, 0, 0]})}}
    # Death: the body leaves the robe. The empty robe folds in on itself and settles on the ground
    # like dropped cloth, the head sinks, the arms go limp and the scythe tips over; the void
    # wisps of the death effect rise out of it (BaseMobDeathEffects).
    death = {"root": {"scale": kf({0: [1, 1, 1], 0.3: [1.06, 0.86, 1.06], 0.7: [1.25, 0.35, 1.25], 1.0: [1.35, 0.12, 1.35]}),
                      "position": kf({0: [0, 0, 0], 0.7: [0, -2.0, 0], 1.0: [0, -2.6, 0]})},
             "head": {"rotation": kf({0: [0, 0, 0], 0.5: [25, 0, 0], 1.0: [40, 0, 0]})},
             "arm_left": {"rotation": kf({0: al, 0.5: [-5, 0, -20], 1.0: [10, 0, -35]})},
             "arm_right": {"rotation": kf({0: ar, 0.5: [-5, 0, 20], 1.0: [10, 0, 35]})},
             "scythe": {"rotation": kf({0: list(SCYTHE_REST), 0.4: [25, 0, 15], 1.0: [25, 0, 75]})}}
    return {"idle": clip(3.0, idle, loop=True), "float_walk": clip(1.2, walk, loop=True), "cleave": clip(0.9, cleave),
            "rift_cast": clip(1.2, rift), "death_mark": clip(1.0, mark), "snare": clip(0.9, snare),
            "siphon": clip(1.7, siphon), "shadow_step": clip(0.7, step), "hurt": clip(0.3, hurt),
            "death": {**clip(1.0, death), "loop": False}}  # entity is removed after 20 ticks


# ---------------------------------------------------------------- texture (one material per part)
import math as _m

from surface import hash01 as _h, hexc as _c, surface_material as _surface

CLOTH = ["#07050b", "#0e0a16", "#171026", "#221836", "#2f2247"]
TRIM = ["#5a0a18", "#9a1426", "#e0283c"]
BONE_C = ["#6e6658", "#9c9282", "#c8c0aa", "#e4dcc8"]
VOID = ["#030106", "#1a0a2a", "#5a1e8a", "#b060f0"]
SHAFT = ["#120c14", "#22182a", "#34263c"]


def _cloth(p, n, salt: int = 1):
    """Heavy void robe: vertical folds on the sides, darker towards the hem, a faint violet sheen
    on the upper folds."""
    x, y, z = p
    k = _h(_m.floor(x * 3), _m.floor(y * 2), _m.floor(z * 3), salt)
    if n[1] < 0:
        return _c(CLOTH[0])
    if n[1] > 0:
        return _c(CLOTH[3] if k < 0.7 else CLOTH[2])
    along = x if abs(n[2]) > abs(n[0]) else z
    fold = _m.sin(along * 1.6 + 0.4 * _m.sin(y * 0.5))
    height = max(0.0, min(1.0, (y - HOVER) / 26))  # 0 at the hem, 1 at the shoulders
    idx = 1 + int(round(2.2 * height * (0.5 + 0.5 * fold)))
    if k > 0.94:
        idx = min(4, idx + 1)
    return _c(CLOTH[max(0, min(4, idx))])


def _ragged(p, cube) -> bool:
    """True where a tatter's lower edge is torn away (cut-out notches)."""
    (x0, y0, _), _ = cube["origin"], cube["size"]
    depth = 0.6 + 1.4 * _h(_m.floor(p[0] * 2 + p[2] * 2), 7, 3, 71)
    return p[1] - y0 < depth


def _reaper_material():
    def material(pt, cube, name):
        size = cube["size"]

        def fn(bone, p, n):
            x, y, z = p
            if bone == "scythe_gem":
                return (_c(VOID[3] if n[0] < 0 else VOID[2]), True)
            if bone.startswith("scythe_blade"):
                y0 = cube["origin"][1]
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
            if bone.startswith("hand_") or (bone.endswith("_lower") and size != [3, 1, 4]):
                k = _h(_m.floor(x * 4), _m.floor(y * 4), _m.floor(z * 4), 79)
                joint = abs((y * 2) % 2 - 1) < 0.12
                return _c(BONE_C[0] if joint else BONE_C[3] if n[1] > 0 else BONE_C[2] if k < 0.7 else BONE_C[1])
            if bone == "void_wisp":
                k = _h(_m.floor(x * 2), _m.floor(y * 2), _m.floor(z * 2), 83)
                if k < 0.3:
                    return None  # the smoke breaks up
                return (_c(VOID[2] if k > 0.8 else VOID[1]), k > 0.8)
            if bone == "head":
                if n[2] < 0 and z < -3.9:
                    inner = abs(x) < 3.0 and HOVER + 25.0 < y < HOVER + 31.0
                    if inner:
                        if HOVER + 28.4 < y < HOVER + 29.3 and 1.0 < abs(x) < 2.3:
                            return (_c("#ffb0a0" if abs(x) < 1.5 else TRIM[2]), True)  # eyes in the dark
                        return _c(VOID[0])  # the hood holds only darkness
                    return _c(CLOTH[3])  # hood rim
                return _cloth(p, n, 5)
            if bone == "mantle":
                if n[2] < 0 and abs(x) < 0.8 and y < HOVER + 22.0:
                    return (_c(TRIM[2]), True)  # crimson clasp
                if n[1] == 0 and y < HOVER + 20.4:
                    return _c(TRIM[0])  # trimmed mantle edge
                return _cloth(p, n, 9)
            if bone.startswith("tatter"):
                if _ragged(p, cube) and n[1] == 0:
                    return None
                return _cloth(p, n, 11)
            if bone == "robe" and n[1] == 0 and y - cube["origin"][1] < 0.5:
                return _c(TRIM[0])  # crimson hem line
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
