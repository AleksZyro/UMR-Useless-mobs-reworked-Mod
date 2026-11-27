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

from umr_mob import SHEET_TWEAKS, Bone, box, clip, cycle, kf, mirror, sheet_mat, wave

HOVER = 3
SHEET_TWEAKS["void_reaper"] = {"autocontrast": 4.0}  # near-black study; spread the folds
ARM_REST = {"arm_left": (-10, 0, -5), "arm_right": (-25, 0, 5)}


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
        Bone("scythe", "hand_right", (-5.5, 8 + y, -0.5), cubes=[box(-6, -4 + y, -1, 1, 28, 1), box(-7.5, 12 + y, -1, 2, 1, 1)]),
        Bone("scythe_gem", "scythe", (-5.5, 24 + y, -0.5), cubes=[box(-6.5, 23 + y, -1.5, 2, 2, 2)]),
        Bone("scythe_blade", "scythe", (-5.5, 22 + y, -1), cubes=[
            box(-6, 22 + y, -7, 1, 2, 6), box(-6, 21 + y, -11, 1, 2, 4), box(-6, 19 + y, -13, 1, 3, 2)]),
    ]
    left = [
        Bone("tatter_left", "robe", (3, 6 + y, 0), rotation=(0, 0, -4), cubes=[box(1.5, 1 + y, -3, 3, 5, 6)]),
        Bone("arm_left", "body", (5, 23 + y, 0), rotation=ARM_REST["arm_left"], cubes=[box(4, 15 + y, -1.5, 3, 8, 3)]),
        Bone("arm_left_lower", "arm_left", (5.5, 15 + y, 0), cubes=[box(5, 9 + y, -0.5, 1, 6, 1), box(4, 14 + y, -2, 3, 1, 4)]),
        Bone("hand_left", "arm_left_lower", (5.5, 9 + y, 0), cubes=[box(4.5, 7 + y, -1, 2, 2, 2), box(4.5, 5 + y, -1, 1, 2, 1),
                                                                     box(5.5, 6 + y, -1, 1, 1, 1)]),
    ]
    out = core + left + mirror(left)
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
            "body": {"rotation": cycle(1.2, 8, lambda ph: [14, 0, 2 * wave(ph)])},
            "robe": {"rotation": cycle(1.2, 8, lambda ph: [-20, 0, 4 * wave(ph)])},
            "head": {"rotation": cycle(1.2, 8, lambda ph: [-10, 0, 0])},
            "hood_tip": {"rotation": cycle(0.6, 6, lambda ph: [50 + 8 * wave(ph), 0, 0])},
            "arm_left": {"rotation": cycle(1.2, 8, lambda ph: [al[0] + 15, 0, al[2] - 5])},
            "arm_right": {"rotation": cycle(1.2, 8, lambda ph: [ar[0] + 10, 0, ar[2]])}}
    walk.update(tatters(1.2, 2, 12, base=-25))

    cleave = {"arm_right": {"rotation": kf({0: ar, 0.3: [-170, 0, 30], 0.38: [-175, 0, 32], 0.52: [-35, 0, -25], 0.62: [-25, 0, -15], 0.9: ar})},
              "arm_left": {"rotation": kf({0: al, 0.3: [-60, 0, -20], 0.52: [-20, 0, -5], 0.9: al})},
              "body": {"rotation": kf({0: [0, 0, 0], 0.3: [-12, 32, 0], 0.52: [18, -38, 0], 0.62: [14, -30, 0], 0.9: [0, 0, 0]})},
              "scythe_blade": {"rotation": kf({0: [0, 0, 0], 0.3: [10, 0, 0], 0.52: [-15, 0, 0], 0.9: [0, 0, 0]})},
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
    death = {"root": {"scale": kf({0: [1, 1, 1], 0.4: [1.1, 0.9, 1.1], 0.9: [0.2, 1.6, 0.2], 1.0: [0.01, 0.01, 0.01]}),
                      "position": kf({0: [0, 0, 0], 0.9: [0, 4, 0], 1.0: [0, 4, 0]})},
             "arm_left": {"rotation": kf({0: al, 0.4: [-160, 0, -30], 1.0: [-170, 0, -35]})},
             "arm_right": {"rotation": kf({0: ar, 0.4: [-160, 0, 30], 1.0: [-170, 0, 35]})}}
    return {"idle": clip(3.0, idle, loop=True), "float_walk": clip(1.2, walk, loop=True), "cleave": clip(0.9, cleave),
            "rift_cast": clip(1.2, rift), "death_mark": clip(1.0, mark), "snare": clip(0.9, snare),
            "siphon": clip(1.7, siphon), "shadow_step": clip(0.7, step), "hurt": clip(0.3, hurt),
            "death": {**clip(1.0, death), "loop": False}}  # entity is removed after 20 ticks


def _scythe(p, cube, name):
    shaft = cube["size"][1] == 28 or cube["size"][0] == 2 and cube["size"][1] == 1
    sheet_mat("void_reaper", {"*": 6 if shaft else 5}, glow=() if shaft else (5,))(p, cube, name)


SPEC = {
    "face_density": {'head:north': 6},  # whole study tile, crisp 1:1 on the face (no squashed blur)
    "name": "Void Reaper", "name_de": "Leerensensenmann", "faction": "Void",
    "summary": "Schwebender Kapuzenschnitter der Leere mit Knochenhänden und Kristallsense: spaltet, öffnet Risse, markiert Opfer, saugt Leben und verschwindet im Schatten.",
    "abilities": ["Sensenspalter (Cleave)", "Leerenriss", "Todesmal", "Fesselschlinge", "Lebensentzug (Siphon)", "Schattenschritt"],
    "sounds": [], "triggers": ["cleave", "rift_cast", "death_mark", "snare", "siphon", "shadow_step"],
    "density": 2, "bones": bones, "clips": clips, "clips_absolute": True, "scale": 1.0, "bounds": (2, 3),
    "materials": [("scythe_blade", sheet_mat("void_reaper", {"*": 5}, glow=(5,))),
                  ("scythe_gem", sheet_mat("void_reaper", {"*": 7}, glow=(7,))), ("scythe", _scythe),
                  ("head", sheet_mat("void_reaper", {"north": 2, "*": 8}, fit=(2,), glow=(2,), fit_faces=("north",))),
                  ("hood_tip", sheet_mat("void_reaper", {"*": 8})), ("mantle", sheet_mat("void_reaper", {"north": 1, "*": 8})),
                  ("hand_", sheet_mat("void_reaper", {"*": 4})), ("arm_left_lower", sheet_mat("void_reaper", {"*": 4})),
                  ("arm_right_lower", sheet_mat("void_reaper", {"*": 4})), ("arm_", sheet_mat("void_reaper", {"*": 0})),
                  ("tatter", sheet_mat("void_reaper", {"*": 3})), ("void_wisp", sheet_mat("void_reaper", {"*": 7}, glow=(7,))),
                  ("body", sheet_mat("void_reaper", {"north": 1, "*": 0})), ("*", sheet_mat("void_reaper", {"*": 0}))],
}
