"""Rooted Husk: hunched desert husk overgrown by roots, slack jaw, root antlers and a two-handed stone axe.

Hitbox 1.10 x 2.15. Melee: heavy overhead two-handed chop (triggered at swing start).
Anatomy pass: pelvis, hunched torso wrapped by root bands, root hump on the back, brow ridge,
hinged jaw, branching root antlers, hanging arm vines, rooted toes. Faces -Z; model left = +X.
"""
from __future__ import annotations

from umr_mob import Bone, box, clip, cycle, death_topple, hurt_flinch, kf, mirror, natural_biped, sheet_mat, strike, wave


def bones() -> list[Bone]:
    core = [
        Bone("root", None, (0, 0, 0)),
        Bone("waist", "root", (0, 12, 0), cubes=[box(-4, 10, -2, 8, 3, 4), box(-3, 8, -2.5, 6, 3, 1)]),  # pelvis + rag
        Bone("body", "waist", (0, 12, 0), rotation=(12, 0, 0), cubes=[
            box(-4, 12, -2, 8, 12, 4),
            box(-4.5, 15, -2.5, 9, 1, 5), box(-4.5, 20, -2.5, 9, 1, 5),        # root bands
            box(-3, 17, 2, 6, 6, 2), box(-1, 19, 4, 2, 3, 1)]),                 # root hump
        Bone("head", "body", (0, 24, -1), rotation=(-10, 0, 0), cubes=[box(-4, 25, -5, 8, 7, 8), box(-4, 30, -5.5, 8, 1, 1)]),
        Bone("jaw", "head", (0, 26, 1), rotation=(6, 0, 0), cubes=[box(-3.5, 23.5, -4.5, 7, 2, 6)]),
        Bone("crown_root", "head", (0, 32, 0), cubes=[box(-1, 32, 0, 1, 3, 1), box(1, 32, 1, 1, 2, 1)]),
        Bone("axe", "hand_right", (-6, 10, -1), cubes=[
            box(-6.5, 3, -1.5, 1, 15, 1),                                       # haft
            box(-7.5, 15, -5, 3, 5, 4), box(-7, 14.5, -1.5, 2, 1, 1),           # stone head + lashing
            box(-7, 16, -6, 2, 3, 1)]),                                         # chipped edge
    ]
    left = [
        Bone("antler_left", "head", (2.5, 32, -1), rotation=(-10, 0, -25), cubes=[
            box(2, 32, -1.5, 1, 4, 1), box(2, 35, -2.5, 1, 1, 1), box(2, 36, -1.5, 1, 2, 1)]),
        Bone("antler_left_tip", "antler_left", (2.5, 36, -1), rotation=(0, 0, -30), cubes=[box(2, 36, -1.5, 1, 3, 1)]),
        Bone("shoulder_moss_left", "body", (5, 24, 0), cubes=[box(3, 23, -2.5, 5, 2, 5)]),
        Bone("arm_left", "body", (6, 22, 0), cubes=[box(4, 16, -2, 4, 7, 4)]),
        Bone("arm_left_lower", "arm_left", (6, 16, 0), cubes=[box(4, 11, -2, 4, 5, 4), box(3.5, 13, -2.5, 5, 1, 5)]),
        Bone("vine_left", "arm_left_lower", (7.5, 12, 1), rotation=(5, 0, 8), cubes=[box(7.5, 7, 1, 1, 5, 1), box(7.5, 6, 0, 1, 1, 1)]),
        Bone("hand_left", "arm_left_lower", (6, 11, -1), cubes=[box(4, 9, -2, 4, 2, 4)]),
        Bone("leg_left", "waist", (2, 12, 0), cubes=[box(0, 6, -2, 4, 6, 4)]),
        Bone("leg_left_lower", "leg_left", (2, 6, 0), cubes=[box(0, 1, -2, 4, 5, 4), box(0, 0, -3, 4, 1, 5)]),
        Bone("root_tendril_left", "leg_left_lower", (3, 2, 2), rotation=(-25, 0, -20), cubes=[box(3, -1, 2, 1, 3, 1)]),
        Bone("root_toe_left", "leg_left_lower", (1, 1, -3), rotation=(20, 0, 0), cubes=[box(1, 0, -5, 1, 1, 2), box(3, 0, -4.5, 1, 1, 2)]),
    ]
    return core + left + mirror(left)


def clips() -> dict:
    period = 1.3
    idle = {"body": {"rotation": cycle(3.2, 6, lambda ph: [2.5 * wave(ph), 0, 1.5 * wave(ph, 0.3)])},
            "head": {"rotation": cycle(4.0, 8, lambda ph: [3 * wave(ph, 0.3), 14 * wave(ph), 4 * wave(ph, 0.7)])},
            "jaw": {"rotation": cycle(3.2, 6, lambda ph: [2 + 5 * max(0, wave(ph, 0.1)), 0, 0])},
            "arm_left": {"rotation": cycle(3.2, 6, lambda ph: [-6 + 3 * wave(ph), 0, -4])},
            "arm_right": {"rotation": cycle(3.2, 6, lambda ph: [-18 + 3 * wave(ph), 0, 4])},
            "vine_left": {"rotation": cycle(2.4, 6, lambda ph: [6 * wave(ph), 0, 4 * wave(ph, 0.25)])},
            "vine_right": {"rotation": cycle(2.4, 6, lambda ph: [6 * wave(ph, 0.5), 0, -4 * wave(ph, 0.75)])},
            "antler_left_tip": {"rotation": cycle(3.2, 4, lambda ph: [0, 0, 2 * wave(ph)])},
            "antler_right_tip": {"rotation": cycle(3.2, 4, lambda ph: [0, 0, -2 * wave(ph)])}}
    walk = natural_biped(period, swing=22, knee=26, arm_swing=12)
    walk["body"] = {"rotation": cycle(period, 8, lambda ph: [2 + 2 * wave(ph, 0.25), 6 * wave(ph), 4 * wave(ph)])}
    walk["head"] = {"rotation": cycle(period, 8, lambda ph: [-2 + 3 * wave(ph, 0.5), -5 * wave(ph), 0])}
    walk["jaw"] = {"rotation": cycle(period / 2, 4, lambda ph: [2 + 4 * max(0, wave(ph)), 0, 0])}
    walk["arm_right"] = {"rotation": cycle(period, 8, lambda ph: [-20 + 6 * wave(ph, 0.5), 0, 4])}  # carries the axe
    walk["vine_left"] = {"rotation": cycle(period / 2, 6, lambda ph: [14 * wave(ph, 0.2), 0, 0])}
    walk["vine_right"] = {"rotation": cycle(period / 2, 6, lambda ph: [14 * wave(ph, 0.7), 0, 0])}

    chop = strike((0.38, 0.52, 0.62, 0.9), {
        "arm_right": ([-170, 10, 8], [-35, 0, 0], [-20, 0, 0]),
        "arm_left": ([-165, -25, -10], [-40, -20, 0], [-20, -5, 0]),
        "arm_left_lower": ([-25, 0, 0], [-10, 0, 0], [0, 0, 0]),
        "body": ([-6, 0, 0], [30, 0, 0], [20, 0, 0]),
        "head": ([-25, 0, 0], [5, 0, 0], [-8, 0, 0]),
        "jaw": ([28, 0, 0], [10, 0, 0], [8, 0, 0]),
        "leg_left": ([-10, 0, 0], [-25, 0, 0], [-15, 0, 0]),
        "leg_right": ([6, 0, 0], [15, 0, 0], [8, 0, 0])})
    hurt = hurt_flinch("body", 12)
    hurt["bones"]["jaw"] = {"rotation": kf({0: [0, 0, 0], 0.1: [24, 0, 0], 0.3: [0, 0, 0]})}
    death = death_topple("root", lift=4, roll=90, length=1.2)
    death["bones"]["jaw"] = {"rotation": kf({0: [0, 0, 0], 0.4: [29, 0, 0], 1.2: [22, 0, 0]})}
    death["bones"]["antler_left"] = {"rotation": kf({0: [0, 0, 0], 1.2: [0, 0, -25]})}
    return {"idle": clip(3.2, idle, loop=True), "walk": clip(period, walk, loop=True), "attack": clip(0.9, chop),
            "hurt": hurt, "death": death}


def _axe(p, cube, name):
    tile = 7 if cube["size"][1] == 15 else 6
    sheet_mat("rooted_husk", {"*": tile})(p, cube, name)


SPEC = {
    "face_density": {'head:north': 6},  # whole study tile, crisp 1:1 on the face (no squashed blur)
    "name": "Rooted Husk", "name_de": "Verwurzelter Wüstenzombie", "faction": "Living",
    "summary": "Gebeugter Husk, von Wurzeln durchwachsen: Wurzelgeweih, hängender Kiefer und eine schwere Steinaxt, die er beidhändig niederschlägt.",
    "abilities": ["Beidhändiger Axthieb mit Ausholbewegung", "Wurzelranken an Armen, Beinen und Kopf", "Leuchtende Augenschlitze"],
    "sounds": ["rooted_husk/ambient", "rooted_husk/hurt", "rooted_husk/death"],
    "density": 2, "bones": bones, "clips": clips, "scale": 1.0, "bounds": (2, 3),
    "materials": [("head", sheet_mat("rooted_husk", {"north": 4, "up": 3, "*": 1}, fit=(4,), glow=(4,), fit_faces=("north",))),
                  ("jaw", sheet_mat("rooted_husk", {"*": 1})),
                  ("axe", _axe), ("shoulder_moss", sheet_mat("rooted_husk", {"*": 3})),
                  ("crown_root", sheet_mat("rooted_husk", {"*": 2})), ("antler", sheet_mat("rooted_husk", {"*": 2})),
                  ("root_", sheet_mat("rooted_husk", {"*": 2})), ("vine", sheet_mat("rooted_husk", {"*": 3})),
                  ("body", sheet_mat("rooted_husk", {"up": 3, "*": 1})),
                  ("leg_", sheet_mat("rooted_husk", {"*": 8})), ("*", sheet_mat("rooted_husk", {"*": 0}))],
}
