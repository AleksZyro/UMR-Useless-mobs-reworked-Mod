"""Frost Stray: anatomical ice skeleton with a hinged jaw, an ice crown, a ragged frost cloak and an ice bow.

Hitbox 1.10 x 1.95. Ranged: bow shot and a charged ice volley.
Anatomy pass: pelvis, spine, three ribs + sternum, clavicle, neck, skull with separate jaw,
paired forearm bones, hands, kneecaps and feet. Faces -Z; model left = +X.
"""
from __future__ import annotations

from umr_mob import Bone, box, clip, cycle, death_topple, hurt_flinch, kf, mirror, natural_biped, sheet_mat, strike, wave


def bones() -> list[Bone]:
    core = [
        Bone("root", None, (0, 0, 0)),
        Bone("waist", "root", (0, 12, 0), cubes=[box(-3, 11, -1.5, 6, 2, 3), box(-1, 10, -0.5, 2, 1, 1)]),
        Bone("body", "waist", (0, 12, 0), rotation=(4, 0, 0), cubes=[
            box(-1, 12, 0, 2, 12, 2),                                          # spine
            box(-4, 15, -2, 8, 1, 4), box(-4, 17, -2, 8, 1, 4), box(-4, 19, -2, 8, 1, 4),  # ribs
            box(-0.5, 15, -2.5, 1, 6, 1),                                      # sternum
            box(-5, 22, -1.5, 10, 2, 3),                                       # clavicle / shoulders
            box(-1, 24, -1, 2, 1, 2)]),                                        # neck
        Bone("head", "body", (0, 25, 0), cubes=[box(-4, 25, -4, 8, 7, 8)]),
        Bone("jaw", "head", (0, 26, 1), cubes=[box(-3, 23.5, -3.5, 6, 2, 5)]),
        Bone("crown", "head", (0, 32, 0), cubes=[
            box(-4.5, 32, -4.5, 9, 1, 9),
            box(-0.5, 33, -5, 1, 5, 1), box(-2.5, 33, -4.5, 1, 4, 1), box(1.5, 33, -4.5, 1, 4, 1),
            box(-4, 33, -3, 1, 3, 1), box(3, 33, -3, 1, 3, 1), box(-0.5, 33, 3.5, 1, 3, 1)]),
        Bone("cloak", "body", (0, 23, 2), rotation=(6, 0, 0), cubes=[box(-4, 13, 2, 8, 10, 1)]),
        Bone("cloak_strip_mid", "cloak", (0, 13, 2.5), cubes=[box(-1, 7, 2, 2, 6, 1)]),
        Bone("bow", "hand_left", (5, 10, -1.5), cubes=[box(4.5, 7, -2.5, 1, 4, 1)]),
        Bone("bow_upper", "bow", (5, 11, -2), cubes=[box(4.5, 11, -2, 1, 4, 1), box(4.5, 15, -1, 1, 2, 1)]),
        Bone("bow_lower", "bow", (5, 7, -2), cubes=[box(4.5, 3, -2, 1, 4, 1), box(4.5, 1, -1, 1, 2, 1)]),
    ]
    left = [
        Bone("pauldron_left", "body", (5, 23, 0), cubes=[box(4, 22, -2, 3, 3, 4)]),
        Bone("arm_left", "body", (5, 22, 0), cubes=[box(4, 16, -1, 2, 7, 2)]),
        Bone("arm_left_lower", "arm_left", (5, 16, 0), cubes=[box(4, 11, -1, 1, 5, 1), box(5, 11, 0, 1, 5, 1)]),
        Bone("hand_left", "arm_left_lower", (5, 11, -0.5), cubes=[box(4, 9, -1.5, 2, 2, 2), box(4.5, 8, -1.5, 1, 1, 1)]),
        Bone("leg_left", "waist", (2, 12, 0), cubes=[box(1, 6, -1, 2, 6, 2)]),
        Bone("leg_left_lower", "leg_left", (2, 6, 0), cubes=[box(1.5, 1, -0.5, 1, 5, 1), box(1.5, 5, -1.5, 1, 1, 1),
                                                              box(1, 0, -2.5, 2, 1, 3)]),
        Bone("cloak_strip_left", "cloak", (2.5, 13, 2.5), rotation=(0, 0, -4), cubes=[box(1, 8, 2, 3, 5, 1)]),
    ]
    return core + left + mirror([b for b in left if b.name != "bow"])


def clips() -> dict:
    period = 1.0
    idle = {"body": {"rotation": cycle(3.0, 6, lambda ph: [1.5 * wave(ph), 0, 0])},
            "head": {"rotation": cycle(4.0, 8, lambda ph: [2 * wave(ph, 0.3), 12 * wave(ph), 2 * wave(ph, 0.6)])},
            "jaw": {"rotation": cycle(2.0, 6, lambda ph: [3 + 3 * max(0, wave(ph)), 0, 0])},
            "arm_left": {"rotation": cycle(3.0, 6, lambda ph: [-10 + 3 * wave(ph), 0, -3])},
            "arm_right": {"rotation": cycle(3.0, 6, lambda ph: [-3 * wave(ph), 0, 3 + 2 * wave(ph)])},
            "cloak": {"rotation": cycle(3.0, 6, lambda ph: [2 * wave(ph, 0.2), 0, 0])},
            "cloak_strip_left": {"rotation": cycle(2.2, 6, lambda ph: [5 * wave(ph, 0.1), 0, 2 * wave(ph)])},
            "cloak_strip_mid": {"rotation": cycle(2.2, 6, lambda ph: [6 * wave(ph, 0.3), 0, 0])},
            "cloak_strip_right": {"rotation": cycle(2.2, 6, lambda ph: [5 * wave(ph, 0.5), 0, -2 * wave(ph)])},
            "crown": {"scale": cycle(2.0, 4, lambda ph: [1, 1 + 0.03 * wave(ph), 1])}}
    walk = natural_biped(period)
    walk["jaw"] = {"rotation": cycle(period / 2, 4, lambda ph: [2 + 3 * max(0, wave(ph)), 0, 0])}
    walk["cloak"] = {"rotation": cycle(period, 8, lambda ph: [8 + 4 * wave(ph, 0.25), 0, 2 * wave(ph)])}
    for name, off in (("cloak_strip_left", 0.1), ("cloak_strip_mid", 0.25), ("cloak_strip_right", 0.4)):
        walk[name] = {"rotation": cycle(period / 2, 6, lambda ph, off=off: [10 * wave(ph, off), 0, 3 * wave(ph, off + 0.25)])}

    draw = strike((0.25, 0.7, 0.78, 1.0), {
        "arm_left": ([-88, -6, 0], [-82, -6, 0], [-10, 0, 0]),
        "arm_right": ([-85, -40, 0], [-80, 5, 0], [0, 0, 0]),
        "arm_right_lower": ([-30, 0, 0], [0, 0, 0], [0, 0, 0]),
        "bow_upper": ([-12, 0, 0], [6, 0, 0], [0, 0, 0]),
        "bow_lower": ([12, 0, 0], [-6, 0, 0], [0, 0, 0]),
        "body": ([0, 20, 0], [0, 14, 0], [0, 0, 0]),
        "head": ([0, -18, 0], [0, -14, 0], [0, 0, 0])})

    volley = {"arm_left": {"rotation": kf({0: [0, 0, 0], 0.5: [-170, 0, -20], 1.2: [-175, 0, -25], 1.4: [-90, 0, 0], 1.7: [0, 0, 0]})},
              "arm_right": {"rotation": kf({0: [0, 0, 0], 0.5: [-170, 0, 20], 1.2: [-175, 0, 25], 1.4: [-90, 0, 0], 1.7: [0, 0, 0]})},
              "crown": {"scale": kf({0: [1, 1, 1], 0.5: [1.15, 1.35, 1.15], 1.2: [1.2, 1.5, 1.2], 1.35: [0.9, 0.8, 0.9], 1.5: [1, 1, 1]})},
              "jaw": {"rotation": kf({0: [0, 0, 0], 0.5: [18, 0, 0], 1.2: [22, 0, 0], 1.35: [30, 0, 0], 1.7: [0, 0, 0]})},
              "head": {"rotation": kf({0: [0, 0, 0], 0.5: [-20, 0, 0], 1.2: [-22, 0, 0], 1.4: [10, 0, 0], 1.7: [0, 0, 0]})},
              "body": {"rotation": kf({0: [0, 0, 0], 0.5: [-12, 0, 0], 1.4: [10, 0, 0], 1.7: [0, 0, 0]})},
              "cloak": {"rotation": kf({0: [0, 0, 0], 0.5: [14, 0, 0], 1.4: [29, 0, 0], 1.7: [0, 0, 0]})},
              "root": {"position": kf({0: [0, 0, 0], 0.5: [0, 1, 0], 1.2: [0, 1.5, 0], 1.4: [0, -0.5, 0], 1.7: [0, 0, 0]})}}
    hurt = hurt_flinch("body", 10)
    hurt["bones"]["jaw"] = {"rotation": kf({0: [0, 0, 0], 0.1: [25, 0, 0], 0.3: [0, 0, 0]})}
    death = death_topple("root", lift=3, roll=90, length=1.0)
    death["bones"]["jaw"] = {"rotation": kf({0: [0, 0, 0], 0.3: [35, 0, 0], 1.0: [30, 0, 0]})}
    death["bones"]["crown"] = {"position": kf({0: [0, 0, 0], 0.5: [0, 2, -1], 1.0: [0, -1, -4]}),
                               "rotation": kf({0: [0, 0, 0], 1.0: [40, 0, 25]})}
    return {"idle": clip(3.0, idle, loop=True), "walk": clip(period, walk, loop=True), "attack": clip(1.0, draw),
            "volley": clip(1.7, volley), "hurt": hurt, "death": death}


SPEC = {
    "face_density": {'head:north': 6},  # whole study tile, crisp 1:1 on the face (no squashed blur)
    "name": "Frost Stray", "name_de": "Frost-Eiswanderer", "faction": "Living",
    "summary": "Eisblaues Skelett mit Eiskrone: spannt den Eisbogen, öffnet beim Laden der Eissalve den Kiefer und lässt die Krone aufleuchten.",
    "abilities": ["Eisbogen-Schuss mit Verlangsamung", "Aufgeladene Eissalve", "Leuchtende Eiskrone"],
    "sounds": ["frost_stray/ambient", "frost_stray/hurt", "frost_stray/death", "frost_stray/volley"],
    "triggers": ["volley"],
    "density": 2, "bones": bones, "clips": clips, "scale": 1.0, "bounds": (2, 3),
    "materials": [("head", sheet_mat("frost_stray", {"north": 2, "up": 8, "*": 0}, fit=(2,), glow=(2,), fit_faces=("north",))),
                  ("jaw", sheet_mat("frost_stray", {"*": 0})),
                  ("crown", sheet_mat("frost_stray", {"*": 3}, glow=(3,))),
                  ("pauldron", sheet_mat("frost_stray", {"up": 7, "*": 3}, glow=(3,))),
                  ("bow", sheet_mat("frost_stray", {"*": 6}, glow=(6,))),
                  ("cloak_strip", sheet_mat("frost_stray", {"down": 5, "*": 5})),
                  ("cloak", sheet_mat("frost_stray", {"down": 5, "*": 4})),
                  ("body", sheet_mat("frost_stray", {"north": 1, "south": 1, "*": 0})),
                  ("*", sheet_mat("frost_stray", {"*": 0}))],
}
