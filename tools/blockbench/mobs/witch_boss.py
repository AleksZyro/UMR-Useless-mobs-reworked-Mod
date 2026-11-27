"""Witch Boss: tall hunched witch queen with a four-segment crooked hat, flared sleeves and a split robe.

Hitbox 1.15 x 1.95. Abilities: scare pulse, summon root spirits, life brew, rabbit curse.
Anatomy pass: hunched back, long crooked nose with wart, pointed chin, hanging hair strands,
hat brim + gold band + three bending segments, flared sleeves, long-nailed hands, potion belt,
front/back robe panels that swing independently over the hidden legs. Faces -Z; model left = +X.
"""
from __future__ import annotations

from umr_mob import SHEET_TWEAKS, Bone, box, clip, cycle, death_topple, hurt_flinch, kf, mirror, natural_biped, sheet_mat, strike, wave

SHEET_TWEAKS["witch_boss"] = {"autocontrast": 3.0}  # dark violet study is low in range


def bones() -> list[Bone]:
    core = [
        Bone("root", None, (0, 0, 0)),
        Bone("waist", "root", (0, 12, 0)),
        Bone("belt", "waist", (0, 12, 0), cubes=[box(-4.5, 11, -2.5, 9, 2, 5), box(2, 8.5, -3.5, 1, 2, 1),
                                                  box(-3, 8.5, -3.5, 1, 2, 1), box(-0.5, 9, -3.5, 1, 2, 1)]),
        Bone("skirt_front", "waist", (0, 12, -1), cubes=[box(-5, 0, -3.5, 10, 12, 3)]),
        Bone("skirt_back", "waist", (0, 12, 1), cubes=[box(-5, 0, -0.5, 10, 12, 4)]),
        Bone("body", "waist", (0, 12, 0), rotation=(10, 0, 0), cubes=[box(-4, 13, -2, 8, 11, 4)]),
        Bone("collar", "body", (0, 23, 0), cubes=[box(-4.5, 22, -2.5, 9, 2, 5)]),
        Bone("head", "body", (0, 24, -1), rotation=(-10, 0, 0), cubes=[box(-4, 24, -5, 8, 9, 8), box(-1, 23, -5.5, 2, 1, 1)]),
        Bone("nose", "head", (0, 28, -5), rotation=(10, 0, 0), cubes=[box(-1, 25, -7, 2, 4, 2), box(0.5, 25.5, -7.5, 1, 1, 1)]),
        # hair falling down the back of the head under the brim: no bald patch between the side strands
        Bone("hair_back", "head", (0, 31, 3), cubes=[box(-4.5, 22, 3, 9, 10, 1)]),
        Bone("hat", "head", (0, 33, -1), cubes=[box(-6.5, 33, -7.5, 13, 1, 13), box(-4.5, 34, -5.5, 9, 4, 9)]),
        Bone("hat_band", "hat", (0, 34, -1), cubes=[box(-5, 34, -6, 10, 1, 10)]),
        Bone("hat_mid", "hat", (0, 38, -1), rotation=(-12, 0, 0), cubes=[box(-3, 38, -4, 6, 4, 6)]),
        Bone("hat_tip", "hat_mid", (0, 42, -1), rotation=(-25, 0, 0), cubes=[box(-1.5, 42, -2.5, 3, 4, 3)]),
        Bone("hat_point", "hat_tip", (0, 46, -1), rotation=(-30, 0, 0), cubes=[box(-0.5, 46, -1.5, 1, 2, 1)]),
    ]
    left = [
        Bone("hair_left", "head", (4, 30, 0), cubes=[box(3.5, 21, -2, 1, 9, 5)]),
        Bone("arm_left", "body", (5, 22, 0), cubes=[box(4, 16, -2, 4, 7, 4)]),
        Bone("arm_left_lower", "arm_left", (6, 16, 0), cubes=[box(3.5, 10, -2.5, 5, 6, 5)]),
        Bone("hand_left", "arm_left_lower", (6, 10, -1), cubes=[box(4.5, 8, -1.5, 3, 2, 3), box(4.5, 7, -2, 1, 1, 1),
                                                                 box(6.5, 7, -2, 1, 1, 1)]),
        Bone("leg_left", "waist", (2, 12, 0), cubes=[box(0, 6, -2, 4, 6, 4)]),
        Bone("leg_left_lower", "leg_left", (2, 6, 0), cubes=[box(0, 1, -2, 4, 5, 4), box(0, 0, -3.5, 4, 1, 5), box(1, 0, -5, 2, 1, 2)]),
    ]
    return core + left + mirror(left)


def clips() -> dict:
    period = 1.3
    idle = {"body": {"rotation": cycle(3.0, 6, lambda ph: [2 * wave(ph), 0, 0])},
            "head": {"rotation": cycle(4.0, 8, lambda ph: [3 * wave(ph, 0.3), 16 * wave(ph), 3 * wave(ph, 0.6)])},
            "arm_left": {"rotation": cycle(3.0, 6, lambda ph: [-15 + 3 * wave(ph), 0, -6])},
            "arm_left_lower": {"rotation": cycle(3.0, 6, lambda ph: [-30 + 4 * wave(ph, 0.2), 0, 0])},
            "arm_right": {"rotation": cycle(3.0, 6, lambda ph: [-15 + 3 * wave(ph, 0.5), 0, 6])},
            "arm_right_lower": {"rotation": cycle(3.0, 6, lambda ph: [-30 + 4 * wave(ph, 0.7), 0, 0])},
            "hat_mid": {"rotation": cycle(3.0, 6, lambda ph: [2 * wave(ph), 0, 2 * wave(ph, 0.3)])},
            "hat_tip": {"rotation": cycle(3.0, 6, lambda ph: [5 * wave(ph, 0.15), 0, 4 * wave(ph, 0.45)])},
            "hat_point": {"rotation": cycle(3.0, 6, lambda ph: [8 * wave(ph, 0.3), 0, 6 * wave(ph, 0.6)])},
            "hair_left": {"rotation": cycle(3.6, 6, lambda ph: [3 * wave(ph), 0, 2 * wave(ph, 0.3)])},
            "hair_right": {"rotation": cycle(3.6, 6, lambda ph: [3 * wave(ph, 0.5), 0, -2 * wave(ph, 0.8)])}}
    walk = natural_biped(period, swing=20, knee=26, arm_swing=14)
    walk["skirt_front"] = {"rotation": cycle(period, 8, lambda ph: [-6 * abs(wave(ph)), 0, 3 * wave(ph, 0.25)])}
    walk["skirt_back"] = {"rotation": cycle(period, 8, lambda ph: [6 * abs(wave(ph, 0.1)), 0, 3 * wave(ph, 0.35)])}
    walk["body"] = {"rotation": cycle(period, 8, lambda ph: [2 + 2 * wave(ph, 0.25), 5 * wave(ph), 0])}
    walk["hat_tip"] = {"rotation": cycle(period / 2, 6, lambda ph: [6 * wave(ph), 0, 0])}
    walk["hat_point"] = {"rotation": cycle(period / 2, 6, lambda ph: [10 * wave(ph, 0.2), 0, 0])}

    strike_clip = strike((0.2, 0.32, 0.42, 0.65), {
        "arm_right": ([-150, 15, -10], [-50, -25, 10], [-60, -10, 0]),
        "arm_right_lower": ([-40, 0, 0], [0, 0, 0], [-10, 0, 0]),
        "body": ([4, 18, 0], [16, -18, 0], [12, -6, 0]),
        "head": ([-15, 10, 0], [-5, -10, 0], [-10, 0, 0])})
    pulse = {"arm_left": {"rotation": kf({0: [0, 0, 0], 0.4: [-20, 0, -80], 0.55: [-10, 0, -110], 1.0: [0, 0, 0]})},
             "arm_right": {"rotation": kf({0: [0, 0, 0], 0.4: [-20, 0, 80], 0.55: [-10, 0, 110], 1.0: [0, 0, 0]})},
             "body": {"rotation": kf({0: [0, 0, 0], 0.4: [6, 0, 0], 0.55: [-18, 0, 0], 1.0: [0, 0, 0]})},
             "head": {"rotation": kf({0: [0, 0, 0], 0.4: [10, 0, 0], 0.55: [-15, 0, 0], 1.0: [0, 0, 0]})},
             "skirt_front": {"rotation": kf({0: [0, 0, 0], 0.55: [-18, 0, 0], 1.0: [0, 0, 0]})},
             "skirt_back": {"rotation": kf({0: [0, 0, 0], 0.55: [18, 0, 0], 1.0: [0, 0, 0]})},
             "hat_point": {"rotation": kf({0: [0, 0, 0], 0.55: [40, 0, 0], 1.0: [0, 0, 0]})}}
    summon = {"arm_left": {"rotation": kf({0: [0, 0, 0], 0.5: [-175, 0, -15], 1.1: [-178, 0, -22], 1.5: [0, 0, 0]})},
              "arm_right": {"rotation": kf({0: [0, 0, 0], 0.5: [-175, 0, 15], 1.1: [-178, 0, 22], 1.5: [0, 0, 0]})},
              "arm_left_lower": {"rotation": kf({0: [0, 0, 0], 0.5: [-20, 0, 0], 1.1: [-5, 0, 0], 1.5: [0, 0, 0]})},
              "arm_right_lower": {"rotation": kf({0: [0, 0, 0], 0.5: [-20, 0, 0], 1.1: [-5, 0, 0], 1.5: [0, 0, 0]})},
              "body": {"rotation": kf({0: [0, 0, 0], 0.5: [-16, 0, 0], 1.1: [-18, 0, 0], 1.5: [0, 0, 0]})},
              "head": {"rotation": kf({0: [0, 0, 0], 0.5: [-20, 0, 0], 1.1: [-22, 0, 0], 1.5: [0, 0, 0]})},
              "root": {"position": kf({0: [0, 0, 0], 0.5: [0, 2, 0], 1.1: [0, 2.5, 0], 1.3: [0, -0.5, 0], 1.5: [0, 0, 0]})}}
    brew = {"arm_right": {"rotation": kf({0: [0, 0, 0], 0.3: [-110, 0, 30], 0.9: [-118, 0, 35], 1.2: [0, 0, 0]})},
            "arm_right_lower": {"rotation": kf({0: [0, 0, 0], 0.3: [-60, 0, 0], 0.9: [-65, 0, 0], 1.2: [0, 0, 0]})},
            "head": {"rotation": kf({0: [0, 0, 0], 0.3: [-30, 0, 0], 0.9: [-32, 0, 0], 1.2: [0, 0, 0]})},
            "body": {"rotation": kf({0: [0, 0, 0], 0.3: [-10, 0, 0], 0.9: [-12, 0, 0], 1.2: [0, 0, 0]})}}
    curse = {"arm_right": {"rotation": kf({0: [0, 0, 0], 0.25: [-95, 15, 0], 0.4: [-88, 18, 0], 0.8: [-92, 15, 0], 1.0: [0, 0, 0]})},
             "hand_right": {"rotation": kf({0: [0, 0, 0], 0.25: [0, 0, 0], 0.4: [-30, 0, 0], 0.8: [-20, 0, 0], 1.0: [0, 0, 0]})},
             "body": {"rotation": kf({0: [0, 0, 0], 0.3: [4, -20, 0], 1.0: [0, 0, 0]})},
             "head": {"rotation": kf({0: [0, 0, 0], 0.3: [5, 15, 8], 1.0: [0, 0, 0]})}}
    hurt = hurt_flinch("body", 10)
    hurt["bones"]["hat_point"] = {"rotation": kf({0: [0, 0, 0], 0.1: [35, 0, 0], 0.3: [0, 0, 0]})}
    death = death_topple("root", lift=5, roll=90, length=1.2)
    death["bones"]["hat"] = {"position": kf({0: [0, 0, 0], 0.4: [0, 3, 0], 1.2: [0, -2, -6]}),
                             "rotation": kf({0: [0, 0, 0], 1.2: [-50, 0, 20]})}
    return {"idle": clip(3.0, idle, loop=True), "walk": clip(period, walk, loop=True), "attack": clip(0.65, strike_clip),
            "pulse": clip(1.0, pulse), "summon": clip(1.5, summon), "brew": clip(1.2, brew), "curse": clip(1.0, curse),
            "hurt": hurt, "death": death}


from surface import hexc as _c, texels as _texels

SKIN_WITCH = ["#819a2b", "#bcd83f", "#cbe941", "#cfee41"]  # sampled from the face tile


def _nose(p, cube, name):
    """Hooked nose in the face's own green, a dark wart and nostrils underneath."""
    for tx, ty, (x, y, z), n in _texels(cube):
        wart = cube["size"] == [1, 1, 1]
        if wart:
            col = "#5f7a1e" if n[1] <= 0 else "#819a2b"
        elif n[1] < 0:
            col = "#32271b" if abs(abs(x) - 0.5) < 0.25 and z < -6.2 else SKIN_WITCH[0]
        elif n[1] > 0 or y > 28.2:
            col = SKIN_WITCH[3]
        else:
            col = SKIN_WITCH[2] if n[2] < 0 else SKIN_WITCH[1]
        p.img.putpixel((tx, ty), _c(col))


SPEC = {
    "face_density": {'head:north': 5},  # whole study tile, crisp 1:1 on the face (no squashed blur)
    "name": "Witch Boss", "name_de": "Hexenmeisterin", "faction": "Living", "boss": True,
    "summary": "Gebeugte Hexenkönigin mit krummem Hut, Hakennase und weiten Ärmeln: stösst eine Schreckwelle aus, ruft Wurzelgeister, braut Lebenstränke und verflucht Spieler.",
    "abilities": ["Schreckpuls", "Wurzelgeister beschwören", "Lebensgebräu (Heilung)", "Hasenfluch-Jagd"],
    "sounds": [], "triggers": ["pulse", "summon", "brew", "curse"],
    "density": 2, "bones": bones, "clips": clips, "scale": 1.0, "bounds": (2, 3.5),
    "materials": [("head", sheet_mat("witch_boss", {"north": 3, "*": 6}, fit=(3,), glow=(3,), fit_faces=("north",))),
                  ("nose", _nose), ("hair", sheet_mat("witch_boss", {"*": 4})),
                  ("hat_band", sheet_mat("witch_boss", {"*": 5})),
                  ("hat_mid", sheet_mat("witch_boss", {"*": 4})), ("hat_tip", sheet_mat("witch_boss", {"*": 4})),
                  ("hat_point", sheet_mat("witch_boss", {"*": 4})), ("hat", sheet_mat("witch_boss", {"up": 4, "*": 4})),
                  ("collar", sheet_mat("witch_boss", {"*": 1})), ("belt", sheet_mat("witch_boss", {"*": 8})),
                  ("skirt", sheet_mat("witch_boss", {"*": 7})), ("body", sheet_mat("witch_boss", {"north": 2, "*": 0})),
                  ("hand_", sheet_mat("witch_boss", {"*": 6})), ("leg_", sheet_mat("witch_boss", {"*": 0})),
                  ("*", sheet_mat("witch_boss", {"*": 0}))],
}
