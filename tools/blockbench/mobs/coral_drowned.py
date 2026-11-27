"""Coral Drowned: drowned zombie overgrown with staghorn coral, brain coral, barnacles and kelp.

Hitbox 1.40 x 1.95. Melee plus a forward coral surge wave.
Anatomy pass: torn shirt with a hanging flap, slack jaw, branching staghorn antlers (two segments),
brain coral boulder on the back, barnacle clusters, kelp strands that trail behind arms and head.
Faces -Z; model left = +X.
"""
from __future__ import annotations

from umr_mob import Bone, box, clip, cycle, death_topple, hurt_flinch, kf, mirror, natural_biped, sheet_mat, strike, wave


def bones() -> list[Bone]:
    core = [
        Bone("root", None, (0, 0, 0)),
        Bone("waist", "root", (0, 12, 0), cubes=[box(-4, 10, -2, 8, 2, 4)]),
        Bone("body", "waist", (0, 12, 0), rotation=(5, 0, 0), cubes=[
            box(-4, 12, -2, 8, 12, 4)]),
        Bone("brain_coral", "body", (0, 20, 3), cubes=[box(-3, 18, 2, 6, 5, 3), box(-2, 23, 2.5, 4, 1, 2)]),
        Bone("shirt_flap", "body", (1, 12, -2), cubes=[box(-1, 8, -2.5, 4, 4, 1)]),
        Bone("head", "body", (0, 24, 0), cubes=[box(-4, 25, -4, 8, 7, 8)]),
        Bone("jaw", "head", (0, 26, 1), rotation=(10, 0, 0), cubes=[box(-3.5, 23.5, -3.5, 7, 2, 6)]),
        Bone("barnacle_cheek", "head", (-4, 27, -1), cubes=[box(-5, 27, -2, 1, 2, 2), box(-5, 29, 0, 1, 1, 1)]),
        Bone("kelp_head", "head", (1, 25, 4), rotation=(15, 0, 0), cubes=[box(0.5, 18, 3.5, 1, 7, 1)]),
        Bone("kelp_head_tip", "kelp_head", (1, 18, 4), cubes=[box(0.5, 14, 3.5, 1, 4, 1)]),
        Bone("coral_hip", "waist", (-3, 11, -2), cubes=[box(-4, 10, -3, 2, 2, 1), box(-4.5, 12, -3, 1, 2, 1)]),
    ]
    left = [
        Bone("antler_left", "head", (2, 32, 0), rotation=(0, 0, -20), cubes=[
            box(1.5, 32, -0.5, 1, 4, 1), box(2.5, 34, -0.5, 2, 1, 1), box(0.5, 35, -0.5, 1, 2, 1)]),
        Bone("antler_left_tip", "antler_left", (2, 36, 0), rotation=(0, 0, -15), cubes=[
            box(1.5, 36, -0.5, 1, 3, 1), box(2.5, 38, -0.5, 1, 1, 1), box(4, 35, -0.5, 1, 2, 1)]),
        Bone("barnacle_left", "body", (5, 23, 0), cubes=[box(3.5, 22, -2.5, 4, 3, 5), box(5, 25, -1, 2, 1, 2)]),
        Bone("arm_left", "body", (6, 22, 0), rotation=(-70, 0, 0), cubes=[box(4, 16, -2, 4, 7, 4)]),
        Bone("arm_left_lower", "arm_left", (6, 16, 0), cubes=[box(4, 11, -2, 4, 5, 4)]),
        Bone("kelp_arm_left", "arm_left_lower", (6, 13, 2), cubes=[box(5.5, 7, 1.5, 1, 6, 1)]),
        Bone("hand_left", "arm_left_lower", (6, 11, -1), cubes=[box(4, 9, -2, 4, 2, 4), box(4.5, 8, -2, 1, 1, 1)]),
        Bone("leg_left", "waist", (2, 12, 0), cubes=[box(0, 6, -2, 4, 6, 4)]),
        Bone("leg_left_lower", "leg_left", (2, 6, 0), cubes=[box(0, 0, -2, 4, 6, 4), box(-0.5, 4, -2.5, 5, 1, 5)]),
    ]
    return core + left + mirror(left)


def clips() -> dict:
    period = 1.15
    idle = {"body": {"rotation": cycle(3.0, 6, lambda ph: [2 * wave(ph), 0, 1.5 * wave(ph, 0.4)])},
            "head": {"rotation": cycle(4.0, 8, lambda ph: [3 * wave(ph, 0.3), 12 * wave(ph), 5 * wave(ph, 0.6)])},
            "jaw": {"rotation": cycle(2.5, 6, lambda ph: [6 * max(0, wave(ph)), 0, 0])},
            "arm_left": {"rotation": cycle(3.0, 6, lambda ph: [-5 + 4 * wave(ph), 0, -3 * wave(ph, 0.2)])},
            "arm_right": {"rotation": cycle(3.0, 6, lambda ph: [2 + 4 * wave(ph, 0.5), 0, 3 * wave(ph, 0.7)])},
            "kelp_head": {"rotation": cycle(2.6, 8, lambda ph: [8 * wave(ph), 0, 6 * wave(ph, 0.25)])},
            "kelp_head_tip": {"rotation": cycle(2.6, 8, lambda ph: [10 * wave(ph, 0.2), 0, 8 * wave(ph, 0.45)])},
            "kelp_arm_left": {"rotation": cycle(2.2, 6, lambda ph: [70 + 10 * wave(ph), 0, 6 * wave(ph, 0.3)])},
            "kelp_arm_right": {"rotation": cycle(2.2, 6, lambda ph: [70 + 10 * wave(ph, 0.5), 0, 6 * wave(ph, 0.8)])},
            "shirt_flap": {"rotation": cycle(3.0, 6, lambda ph: [-4 * wave(ph, 0.3), 0, 3 * wave(ph)])}}
    walk = natural_biped(period, swing=24, knee=28, arm_swing=0)
    walk["arm_left"] = {"rotation": cycle(period, 8, lambda ph: [-10 + 8 * wave(ph), 0, -4])}
    walk["arm_right"] = {"rotation": cycle(period, 8, lambda ph: [-10 - 8 * wave(ph), 0, 4])}
    walk["kelp_head"] = {"rotation": cycle(period, 8, lambda ph: [20 + 10 * wave(ph), 0, 6 * wave(ph, 0.25)])}
    walk["kelp_arm_left"] = {"rotation": cycle(period / 2, 6, lambda ph: [85 + 12 * wave(ph), 0, 0])}
    walk["kelp_arm_right"] = {"rotation": cycle(period / 2, 6, lambda ph: [85 + 12 * wave(ph, 0.5), 0, 0])}
    walk["jaw"] = {"rotation": cycle(period / 2, 4, lambda ph: [4 * max(0, wave(ph)), 0, 0])}

    swipe = strike((0.18, 0.3, 0.4, 0.6), {
        "arm_right": ([-80, 20, -10], [30, -30, 10], [10, -10, 0]),
        "arm_left": ([-20, 0, 0], [-5, 0, 0], [-2, 0, 0]),
        "body": ([0, 18, 0], [10, -20, 0], [6, -6, 0]),
        "jaw": ([20, 0, 0], [2, 0, 0], [0, 0, 0]),
        "head": ([-10, 10, 0], [4, -10, 0], [0, 0, 0])})
    surge = {"arm_left": {"rotation": kf({0: [0, 0, 0], 0.5: [-90, 0, -15], 0.75: [25, 0, 0], 0.85: [35, 0, 0], 1.1: [0, 0, 0]})},
             "arm_right": {"rotation": kf({0: [0, 0, 0], 0.5: [-90, 0, 15], 0.75: [25, 0, 0], 0.85: [35, 0, 0], 1.1: [0, 0, 0]})},
             "body": {"rotation": kf({0: [0, 0, 0], 0.5: [-20, 0, 0], 0.75: [23, 0, 0], 0.85: [19, 0, 0], 1.1: [0, 0, 0]})},
             "head": {"rotation": kf({0: [0, 0, 0], 0.5: [-25, 0, 0], 0.75: [-5, 0, 0], 1.1: [0, 0, 0]})},
             "jaw": {"rotation": kf({0: [0, 0, 0], 0.5: [25, 0, 0], 0.8: [20, 0, 0], 1.1: [0, 0, 0]})},
             "antler_left": {"rotation": kf({0: [0, 0, 0], 0.5: [0, 0, -15], 0.75: [0, 0, 15], 1.1: [0, 0, 0]})},
             "antler_right": {"rotation": kf({0: [0, 0, 0], 0.5: [0, 0, 15], 0.75: [0, 0, -15], 1.1: [0, 0, 0]})},
             "root": {"position": kf({0: [0, 0, 0], 0.5: [0, 1, 1], 0.75: [0, 0, -3], 1.1: [0, 0, 0]})}}
    hurt = hurt_flinch("body", 10)
    hurt["bones"]["jaw"] = {"rotation": kf({0: [0, 0, 0], 0.1: [20, 0, 0], 0.3: [0, 0, 0]})}
    death = death_topple("root", lift=4, roll=90, length=1.0)
    death["bones"]["arm_left"] = {"rotation": kf({0: [0, 0, 0], 0.6: [60, 0, -20], 1.0: [70, 0, -30]})}
    death["bones"]["arm_right"] = {"rotation": kf({0: [0, 0, 0], 0.6: [60, 0, 20], 1.0: [70, 0, 30]})}
    return {"idle": clip(3.0, idle, loop=True), "walk": clip(period, walk, loop=True), "attack": clip(0.6, swipe),
            "surge": clip(1.1, surge), "hurt": hurt, "death": death}


SPEC = {
    "name": "Coral Drowned", "name_de": "Korallen-Ertrunkener", "faction": "Living",
    "summary": "Ertrunkener, von Korallen überwuchert: Hirschhorn-Korallengeweih, Seepocken und Tangsträhnen. Stürmt nach vorne und schleudert eine Korallenwelle.",
    "abilities": ["Korallenwelle (Surge) nach vorne", "Prankenhieb mit Ausholbewegung", "Leuchtende Augen unter Wasser"],
    "sounds": ["coral_drowned/ambient", "coral_drowned/hurt", "coral_drowned/death", "coral_drowned/surge"],
    "triggers": ["surge"],
    "density": 2, "bones": bones, "clips": clips, "scale": 1.0, "bounds": (2, 3),
    "materials": [("head", sheet_mat("coral_drowned", {"north": 5, "*": 0}, fit=(5,), glow=(5,), fit_faces=("north",))),
                  ("jaw", sheet_mat("coral_drowned", {"*": 0})),
                  ("antler", sheet_mat("coral_drowned", {"*": 2})), ("barnacle", sheet_mat("coral_drowned", {"*": 4})), ("brain_coral", sheet_mat("coral_drowned", {"*": 3})),
                  ("kelp", sheet_mat("coral_drowned", {"*": 6})), ("coral_hip", sheet_mat("coral_drowned", {"*": 2})),
                  ("shirt_flap", sheet_mat("coral_drowned", {"*": 1})),
                  ("body", sheet_mat("coral_drowned", {"up": 4, "*": 1})),
                  ("hand_", sheet_mat("coral_drowned", {"*": 8})),
                  ("arm_left_lower", sheet_mat("coral_drowned", {"*": 8})), ("arm_right_lower", sheet_mat("coral_drowned", {"*": 8})),
                  ("leg_", sheet_mat("coral_drowned", {"*": 7})), ("*", sheet_mat("coral_drowned", {"*": 0}))],
}
