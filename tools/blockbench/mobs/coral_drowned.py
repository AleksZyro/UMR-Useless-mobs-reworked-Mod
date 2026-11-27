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
        Bone("body_layer", "body", (0, 12, 0), cubes=[box(-4, 12, -2, 8, 12, 4, inflate=0.25)]),
        Bone("shirt_flap", "body", (1, 12, -2), cubes=[box(-1, 8, -2.5, 4, 4, 1)]),
        Bone("head", "body", (0, 24, 0), cubes=[box(-4, 25, -4, 8, 7, 8)]),
        Bone("head_layer", "head", (0, 24, 0), cubes=[box(-4, 25, -4, 8, 7, 8, inflate=0.5)]),
        Bone("jaw", "head", (0, 26, 1), rotation=(10, 0, 0), cubes=[box(-3.5, 23.5, -3.5, 7, 2, 6)]),
        Bone("barnacle_cheek", "head", (-4, 27, -1), cubes=[box(-5, 27, -2, 1, 2, 2), box(-5, 29, 0, 1, 1, 1)]),
        Bone("kelp_head", "head", (1, 25, 4), rotation=(15, 0, 0), cubes=[box(0.5, 18, 3.5, 1, 7, 1)]),
        Bone("kelp_head_tip", "kelp_head", (1, 18, 4), cubes=[box(0.5, 14, 3.5, 1, 4, 1)]),
        Bone("coral_hip", "waist", (-3, 11, -2), cubes=[box(-4, 10, -3, 2, 2, 1), box(-4.5, 12, -3, 1, 2, 1)]),
    ]
    left = [
        # staghorn coral grows out of the temple and branches sideways and up (Andrin: corals at the side)
        Bone("antler_left", "head", (4, 29.5, 0.5), rotation=(0, 0, -15), cubes=[
            box(4, 29, 0, 4, 1, 1), box(5.5, 30, 0, 1, 2, 1), box(6.5, 28, 0, 1, 1, 1)]),
        Bone("antler_left_tip", "antler_left", (8, 29.5, 0.5), rotation=(0, 0, -30), cubes=[
            box(8, 29, 0, 3, 1, 1), box(9.5, 30, 0, 1, 2, 1), box(10.5, 28, 0, 1, 1, 1)]),
        Bone("barnacle_left", "body", (5, 23, 0), cubes=[box(3.5, 22, -2.5, 4, 3, 5), box(5, 25, -1, 2, 1, 2)]),
        Bone("arm_left", "body", (6, 22, 0), rotation=(-70, 0, 0), cubes=[box(4, 16, -2, 4, 7, 4)]),
        Bone("arm_left_layer", "arm_left", (6, 22, 0), cubes=[box(4, 16, -2, 4, 7, 4, inflate=0.25)]),
        Bone("arm_left_lower", "arm_left", (6, 16, 0), cubes=[box(4, 11, -2, 4, 5, 4)]),
        Bone("kelp_arm_left", "arm_left_lower", (6, 13, 2), cubes=[box(5.5, 7, 1.5, 1, 6, 1)]),
        Bone("hand_left", "arm_left_lower", (6, 11, -1), cubes=[box(4, 9, -2, 4, 2, 4), box(4.5, 8, -2, 1, 1, 1)]),
        Bone("leg_left", "waist", (2, 12, 0), cubes=[box(0, 6, -2, 4, 6, 4)]),
        Bone("leg_left_layer", "leg_left", (2, 12, 0), cubes=[box(0, 6, -2, 4, 6, 4, inflate=0.25)]),
        Bone("leg_left_lower", "leg_left", (2, 6, 0), cubes=[box(0, 0, -2, 4, 6, 4)]),
        Bone("leg_left_lower_layer", "leg_left_lower", (2, 6, 0), cubes=[box(0, 0, -2, 4, 6, 4, inflate=0.25)]),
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
    bend = {"arm_left": {"rotation": kf({0: [0, 0, 0], 0.25: [35, 0, -45], 0.42: [-35, 0, -8], 0.55: [-30, 0, -4], 0.8: [0, 0, 0]})},
            "arm_right": {"rotation": kf({0: [0, 0, 0], 0.25: [35, 0, 45], 0.42: [-35, 0, 8], 0.55: [-30, 0, 4], 0.8: [0, 0, 0]})},
            "body": {"rotation": kf({0: [0, 0, 0], 0.25: [-10, 0, 0], 0.42: [12, 0, 0], 0.8: [0, 0, 0]})},
            "jaw": {"rotation": kf({0: [0, 0, 0], 0.25: [18, 0, 0], 0.42: [28, 0, 0], 0.8: [0, 0, 0]})},
            "kelp_arm_left": {"rotation": kf({0: [0, 0, 0], 0.25: [-30, 0, 0], 0.42: [40, 0, 0], 0.8: [0, 0, 0]})},
            "kelp_arm_right": {"rotation": kf({0: [0, 0, 0], 0.25: [-30, 0, 0], 0.42: [40, 0, 0], 0.8: [0, 0, 0]})}}
    hurt = hurt_flinch("body", 10)
    hurt["bones"]["jaw"] = {"rotation": kf({0: [0, 0, 0], 0.1: [20, 0, 0], 0.3: [0, 0, 0]})}
    death = death_topple("root", lift=4, roll=90, length=1.0)
    death["bones"]["arm_left"] = {"rotation": kf({0: [0, 0, 0], 0.6: [60, 0, -20], 1.0: [70, 0, -30]})}
    death["bones"]["arm_right"] = {"rotation": kf({0: [0, 0, 0], 0.6: [60, 0, 20], 1.0: [70, 0, 30]})}
    return {"idle": clip(3.0, idle, loop=True), "walk": clip(period, walk, loop=True), "attack": clip(0.6, swipe),
            "surge": clip(1.1, surge), "bend": clip(0.8, bend), "hurt": hurt, "death": death}


# ---------------------------------------------------------------- texture (vanilla drowned palette)
import math as _m
from surface import hash01 as _h, hexc as _c, surface_material as _surface

SKIN = ["#27514b", "#3b5e5d", "#506e6a", "#56847e", "#4d9280"]
EYE_GLOW, EYE_HI, EYE_DARK = "#65e0dd", "#8ff1d7", "#317088"
SHIRT = ["#4b3324", "#583d2b", "#644631", "#78593c"]
WEED = ["#227000", "#298200", "#329400", "#54b972"]
CORAL = ["#7a1f3c", "#c23a63", "#f06a8e", "#ffa6bd"]
BRAIN = ["#9c4a2e", "#d2703f", "#f09a5a", "#ffc08a"]
BARNACLE = ["#7d786b", "#a8a294", "#d9d4c7"]


def _mottle(p, bias: int = 0):
    """Drowned skin: teal mottling in pixel clusters, darker below, lighter on top."""
    k = _h(_m.floor(p[0]), _m.floor(p[1]), _m.floor(p[2]), 21)
    i = 0 if k < 0.55 else 1 if k < 0.82 else 2 if k < 0.95 else 3
    return _c(SKIN[max(0, min(4, i + bias))])


def _paint(bone, p, n):
    x, y, z = p
    ax = abs(x)
    if bone == "head":
        if n[2] < 0:
            if 28.0 < y < 29.0 and 1.0 < ax < 3.0:  # glowing eyes
                return (_c(EYE_HI if ax > 2.5 and y > 28.5 else EYE_GLOW), True)
            if 29.0 <= y < 29.5 and 1.0 < ax < 3.0:
                return _c(SKIN[0])  # brow shadow
            if 26.6 < y < 27.6 and ax < 1.0:
                return _c(SKIN[0])  # nose
            return _mottle(p, 1)
        return _mottle(p, 1 if n[1] > 0 else 0)
    if bone == "head_layer":  # seaweed hair: full on top, strands of varied length on the sides
        if n[1] > 0:
            return _c(WEED[int(_h(_m.floor(x * 2), _m.floor(z * 2), 3) * 4)])
        if n[1] < 0:
            return None
        col = _m.floor((z if n[0] != 0 else x) * 2)
        length = 1.0 + 3.5 * _h(col, 5 if n[0] != 0 else 6, 1 if n[2] < 0 else 2)
        if n[2] < 0:
            length = min(length, 1.2)  # short fringe over the forehead, eyes stay free
        if y > 32.5 - length:
            return _c(WEED[1] if col % 2 else WEED[2])
        return None
    if bone == "jaw":
        return _c("#10201d") if n[1] > 0 else _mottle(p)
    if bone == "body":
        return _mottle(p)
    if bone == "body_layer":  # torn shirt with holes and a ragged hem
        if n[1] != 0:
            return None
        hem = 13.0 + 1.6 * _h(_m.floor((z if n[0] != 0 else x) * 2), 8)
        if y < hem:
            return None
        if _h(_m.floor(x * 1.5), _m.floor(y * 1.5), _m.floor(z * 1.5), 9) < 0.12:
            return None  # holes show the skin
        if abs((y - 12) - (x + 4) * 1.4) < 0.4 and n[2] < 0:
            return _c(WEED[1])  # a strand of kelp across the chest
        return _c(SHIRT[int(_h(_m.floor(x), _m.floor(y), _m.floor(z), 10) * 4)])
    if bone == "shirt_flap":
        return _c(SHIRT[2] if n[2] != 0 else SHIRT[1])
    if bone.startswith("arm_") and bone.endswith("_layer"):  # sleeve rags on the upper arm
        if n[1] != 0 or y < 18.5 + 1.5 * _h(_m.floor(z * 2), _m.floor(x * 2), 12):
            return None
        return _c(SHIRT[1 + int(_h(_m.floor(y), _m.floor(z), 13) * 3)])
    if bone.startswith("leg_") and bone.endswith("_layer"):  # torn trousers ending at the shin
        if n[1] != 0:
            return None
        lower = "lower" in bone
        if lower and y < 3.2 + 1.8 * _h(_m.floor((z if n[0] != 0 else x) * 2), 14):
            return None
        if _h(_m.floor(x * 1.5), _m.floor(y * 1.5), _m.floor(z * 1.5), 15) < 0.1:
            return None
        return _c(SHIRT[int(_h(_m.floor(x), _m.floor(y), 16) * 3)])
    if bone.startswith("antler") or bone == "coral_hip":  # pink staghorn with pale tips
        tip = (bone.startswith("antler") and (ax > 9.8 or y > 31.5)) or (bone == "coral_hip" and y > 13.5)
        return _c(CORAL[3] if tip else CORAL[2] if n[1] > 0 else CORAL[1])
    if bone == "brain_coral":  # meandering ridges
        v = _m.sin(x * 2.2 + _m.sin(z * 1.7) * 2) + _m.sin(y * 2.0 + _m.sin(x * 1.3) * 2)
        return _c(BRAIN[3] if v > 1.1 else BRAIN[2] if v > 0 else BRAIN[1] if v > -1.1 else BRAIN[0])
    if bone.startswith("barnacle"):
        r = _h(_m.floor(x * 2), _m.floor(y * 2), _m.floor(z * 2), 17)
        return _c(BARNACLE[0] if r < 0.25 else BARNACLE[2] if r > 0.7 else BARNACLE[1])
    if bone.startswith("kelp"):
        return _c(WEED[0] if abs((x if n[0] == 0 else z) - round(x if n[0] == 0 else z)) < 0.15 else WEED[2])
    if bone.startswith("hand_") or bone.startswith("arm_") and bone.endswith("_lower"):
        if _h(_m.floor(x * 2), _m.floor(y * 2), _m.floor(z * 2), 18) < 0.08:
            return _c(BARNACLE[2])  # small barnacles on the forearm
        return _mottle(p)
    return _mottle(p)


SPEC = {
    "name": "Coral Drowned", "name_de": "Korallen-Ertrunkener", "faction": "Living",
    "summary": "Ertrunkener, von Korallen überwuchert: Hirschhorn-Korallengeweih, Seepocken und Tangsträhnen. Stürmt nach vorne und schleudert eine Korallenwelle.",
    "abilities": ["Wasserbändigen: drei Wassergeschosse im Fächer", "Korallenwelle (Surge) nach vorne", "Prankenhieb mit Ausholbewegung", "Leuchtende Augen unter Wasser"],
    "sounds": ["coral_drowned/ambient", "coral_drowned/hurt", "coral_drowned/death", "coral_drowned/surge"],
    "triggers": ["surge", "bend"],
    "density": 2, "bones": bones, "clips": clips, "scale": 1.0, "bounds": (2, 3),
    "materials": [("*", _surface(_paint))],
}
