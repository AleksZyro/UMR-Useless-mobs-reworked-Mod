"""Frost Stray: ice-blue skeleton with an ice crown, ragged frost cloak and an ice bow.

Hitbox 1.10 x 1.95. Ranged: bow shot and a charged ice volley.
"""
from __future__ import annotations

from umr_mob import Bone, box, clip, kf
from mobs._biped import skeleton, standard_clips

BONE = ["#5a7d99", "#8fb3cc", "#c4dcec", "#e4f1fa", "#ffffff"]
ICE = ["#0f3a66", "#2a6fb0", "#5aa8e6", "#a6dcff", "#e8f8ff"]
CLOAK = ["#0b1d33", "#14304f", "#21497a", "#33679f", "#4f8bc8"]
EYE = "#7fe9ff"


def bones() -> list[Bone]:
    extras = [
        Bone("crown", "head", (0, 32, 0), cubes=[box(-4, 32, -4, 8, 1, 8), box(-3.5, 33, -4, 1, 3, 1),
                                                   box(-0.5, 33, -4, 1, 4, 1), box(2.5, 33, -4, 1, 3, 1)]),
        Bone("cloak", "body", (0, 24, 2), rotation=(8, 0, 0), cubes=[box(-4, 11, 2, 8, 13, 1)]),
        Bone("bow", "hand_left", (5, 11, -1), rotation=(0, 0, 0),
             cubes=[box(4.5, 8, -2, 1, 6, 1), box(4.5, 13, -3, 1, 4, 1), box(4.5, 4, -3, 1, 4, 1)]),
    ]
    return skeleton(limb=2, body_w=8, body_d=4, extras=extras)


def paint_bone(p, cube, name):
    f = p.shade(cube, BONE)
    if name == "body":  # ribs
        for key in ("north", "south"):
            r = f[key]
            p.fill(r, BONE[1])
            for dy in range(1, r[3] - 3, 2):
                for dx in range(1, r[2] - 1):
                    p.px(r, dx, dy, BONE[3])
            for dy in range(r[3]):
                p.px(r, r[2] // 2, dy, BONE[2])
    if name == "head":
        r = f["north"]
        for ex in (1, r[2] - 3):
            p.fill((r[0] + ex, r[1] + 3, 2, 2), "#0a1622")
            p.px(r, ex, 3, EYE, glow=True)
        for dx in range(2, r[2] - 2, 2):
            p.px(r, dx, 6, "#0a1622")
        p.speckle(f["up"], [ICE[3]], every=2)


def paint_ice(p, cube, name):
    f = p.shade(cube, ICE)
    for r in f.values():
        p.speckle(r, [ICE[4]], every=2, seed=r[0])
        for dy in range(r[3]):
            p.px(r, 0, dy, ICE[4], glow=True) if name == "crown" and dy == 0 else None


def paint_cloak(p, cube, name):
    f = p.shade(cube, CLOAK)
    for key in ("north", "south"):
        r = f[key]
        for dx in range(r[2]):  # ragged frozen hem
            if dx % 2 == 0:
                p.px(r, dx, r[3] - 1, ICE[3], alpha=255)
        p.stripes(r, CLOAK[3], every=3)


def clips() -> dict:
    c = standard_clips(attack_arm="arm_left", walk_period=1.0, death_lift=3)
    draw = {"arm_left": {"rotation": kf({0: [0, 0, 0], 0.2: [-85, 0, 0], 0.7: [-88, 0, 0], 0.8: [-80, 0, 0], 1.0: [0, 0, 0]})},
            "arm_right": {"rotation": kf({0: [0, 0, 0], 0.2: [-85, -30, 0], 0.7: [-80, -45, 0], 0.75: [-80, 0, 0], 1.0: [0, 0, 0]})},
            "head": {"rotation": kf({0: [0, 0, 0], 0.2: [0, -10, 0], 1.0: [0, 0, 0]})}}
    volley = {"arm_left": {"rotation": kf({0: [0, 0, 0], 0.5: [-170, 0, -20], 1.2: [-175, 0, -25], 1.4: [-90, 0, 0], 1.7: [0, 0, 0]})},
              "arm_right": {"rotation": kf({0: [0, 0, 0], 0.5: [-170, 0, 20], 1.2: [-175, 0, 25], 1.4: [-90, 0, 0], 1.7: [0, 0, 0]})},
              "crown": {"scale": kf({0: [1, 1, 1], 0.5: [1.1, 1.3, 1.1], 1.2: [1.15, 1.4, 1.15], 1.4: [1, 1, 1]})},
              "body": {"rotation": kf({0: [0, 0, 0], 0.5: [-10, 0, 0], 1.4: [8, 0, 0], 1.7: [0, 0, 0]})}}
    c["attack"] = clip(1.0, draw)
    c["volley"] = clip(1.7, volley)
    return c


SPEC = {
    "name": "Frost Stray", "name_de": "Frost-Eiswanderer", "faction": "Living",
    "summary": "Eisblaues Skelett mit Eiskrone: schiesst mit dem Eisbogen und lädt eine Salve aus Eissplittern.",
    "abilities": ["Eisbogen-Schuss mit Verlangsamung", "Aufgeladene Eissalve", "Leuchtende Eiskrone"],
    "sounds": ["frost_stray/ambient", "frost_stray/hurt", "frost_stray/death", "frost_stray/volley"],
    "triggers": ["volley"],
    "bones": bones, "clips": clips, "scale": 1.0, "bounds": (2, 3),
    "materials": [("crown", paint_ice), ("bow", paint_ice), ("cloak", paint_cloak), ("*", paint_bone)],
}
