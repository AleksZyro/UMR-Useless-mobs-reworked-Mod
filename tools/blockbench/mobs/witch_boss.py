"""Witch Boss: tall violet witch with a bent hat, gold-trimmed robe and glowing eyes.

Hitbox 1.15 x 1.95. Abilities: scare pulse, summon root spirits, life brew, rabbit curse.
The robe skirt hides the legs; the legs still animate inside it for the walk sway.
"""
from __future__ import annotations

from umr_mob import Bone, box, clip, cycle, kf, wave
from mobs._biped import skeleton, standard_clips

ROBE = ["#1a0a2a", "#32124f", "#4e1f7a", "#6e33a6", "#9659d2"]
GOLD = ["#6b4a12", "#c9952c", "#f2d06b"]
SKIN = ["#3c5a2c", "#5b7d3f", "#7ea05a", "#a2c27a", "#c8df9e"]
EYE = "#e78cff"


def bones() -> list[Bone]:
    extras = [
        Bone("skirt", "waist", (0, 12, 0), cubes=[box(-5, 0, -3.5, 10, 12, 7)]),
        Bone("hat", "head", (0, 32, 0), cubes=[box(-6, 32, -6, 12, 1, 12), box(-4, 33, -4, 8, 4, 8)]),
        Bone("hat_mid", "hat", (0, 37, 0), rotation=(-12, 0, 0), cubes=[box(-3, 37, -3, 6, 4, 6)]),
        Bone("hat_tip", "hat_mid", (0, 41, 0), rotation=(-25, 0, 0), cubes=[box(-1.5, 41, -1.5, 3, 4, 3)]),
        Bone("nose", "head", (0, 27, -4), cubes=[box(-1, 26, -6, 2, 3, 2)]),
    ]
    return skeleton(limb=4, extras=extras)


def paint_robe(p, cube, name):
    f = p.shade(cube, ROBE)
    for key in ("north", "south", "east", "west"):
        r = f[key]
        for dx in range(r[2]):
            p.px(r, dx, r[3] - 1, GOLD[1])  # gold hem
        if name in ("body", "skirt") and key == "north":
            for dy in range(r[3] - 1):
                p.px(r, r[2] // 2, dy, GOLD[1] if dy % 3 else GOLD[2])  # centre seam
                p.px(r, r[2] // 2 - 1, dy, GOLD[0])
    if name.startswith("hat"):
        for key in ("north", "south", "east", "west"):
            r = f[key]
            if name == "hat":
                for dx in range(r[2]):
                    p.px(r, dx, 0, GOLD[2])
        p.speckle(f["up"], [ROBE[4]], every=3)


def paint_skin(p, cube, name):
    f = p.shade(cube, SKIN)
    if name == "head":
        r = f["north"]
        for ex in (1, r[2] - 3):
            p.px(r, ex, 3, EYE, glow=True); p.px(r, ex + 1, 3, EYE, glow=True)
        for dx in range(2, r[2] - 2):
            p.px(r, dx, 6, SKIN[0])
        p.px(r, 2, 7, SKIN[0])  # wart


def clips() -> dict:
    c = standard_clips(attack_arm="arm_right", walk_period=1.3, death_lift=5)
    c["walk"]["bones"]["skirt"] = {"rotation": cycle(1.3, 8, lambda ph: [3 * wave(ph), 0, 4 * wave(ph, 0.25)])}
    c["idle"]["bones"]["hat_tip"] = {"rotation": cycle(3.0, 6, lambda ph: [6 * wave(ph), 0, 4 * wave(ph, 0.3)])}
    pulse = {"arm_left": {"rotation": kf({0: [0, 0, 0], 0.4: [-20, 0, -80], 0.6: [-10, 0, -100], 1.0: [0, 0, 0]})},
             "arm_right": {"rotation": kf({0: [0, 0, 0], 0.4: [-20, 0, 80], 0.6: [-10, 0, 100], 1.0: [0, 0, 0]})},
             "body": {"rotation": kf({0: [0, 0, 0], 0.4: [-8, 0, 0], 0.6: [6, 0, 0], 1.0: [0, 0, 0]})},
             "head": {"rotation": kf({0: [0, 0, 0], 0.4: [-15, 0, 0], 1.0: [0, 0, 0]})}}
    summon = {"arm_left": {"rotation": kf({0: [0, 0, 0], 0.5: [-175, 0, -15], 1.1: [-175, 0, -20], 1.5: [0, 0, 0]})},
              "arm_right": {"rotation": kf({0: [0, 0, 0], 0.5: [-175, 0, 15], 1.1: [-175, 0, 20], 1.5: [0, 0, 0]})},
              "head": {"rotation": kf({0: [0, 0, 0], 0.5: [-25, 0, 0], 1.1: [-25, 0, 0], 1.5: [0, 0, 0]})},
              "root": {"position": kf({0: [0, 0, 0], 0.5: [0, 1.5, 0], 1.1: [0, 1.5, 0], 1.5: [0, 0, 0]})}}
    brew = {"arm_right": {"rotation": kf({0: [0, 0, 0], 0.3: [-110, 0, 30], 0.9: [-115, 0, 35], 1.2: [0, 0, 0]})},
            "arm_right_lower": {"rotation": kf({0: [0, 0, 0], 0.3: [-50, 0, 0], 0.9: [-55, 0, 0], 1.2: [0, 0, 0]})},
            "head": {"rotation": kf({0: [0, 0, 0], 0.3: [-30, 0, 0], 0.9: [-30, 0, 0], 1.2: [0, 0, 0]})}}
    curse = {"arm_right": {"rotation": kf({0: [0, 0, 0], 0.3: [-90, 15, 0], 0.8: [-92, 15, 0], 1.0: [0, 0, 0]})},
             "body": {"rotation": kf({0: [0, 0, 0], 0.3: [0, -20, 0], 1.0: [0, 0, 0]})}}
    c.update({"pulse": clip(1.0, pulse), "summon": clip(1.5, summon), "brew": clip(1.2, brew), "curse": clip(1.0, curse)})
    return c


SPEC = {
    "name": "Witch Boss", "name_de": "Hexenmeisterin", "faction": "Living", "boss": True,
    "summary": "Hohe Hexe in violetter Robe: stösst eine Schreckwelle aus, ruft Wurzelgeister, braut Lebenstränke und verflucht Spieler.",
    "abilities": ["Schreckpuls", "Wurzelgeister beschwören", "Lebensgebräu (Heilung)", "Hasenfluch-Jagd"],
    "sounds": [], "triggers": ["pulse", "summon", "brew", "curse"],
    "bones": bones, "clips": clips, "scale": 1.0, "bounds": (2, 3.5),
    "materials": [("head", paint_skin), ("nose", paint_skin), ("hand_", paint_skin), ("*", paint_robe)],
}
