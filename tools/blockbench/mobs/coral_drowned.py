"""Coral Drowned: teal drowned with pink coral antlers, coral growths and glowing cyan eyes.

Hitbox 1.40 x 1.95. Melee plus a forward coral surge wave.
"""
from __future__ import annotations

from umr_mob import Bone, box, clip, kf
from mobs._biped import skeleton, standard_clips

SKIN = ["#041818", "#0c3a3a", "#1f7470", "#4bb8a8", "#9be8d8"]
CLOTH = ["#0e1420", "#232f45", "#3f5272", "#6f87b0", "#a4b8d8"]
CORAL = ["#7a1f3c", "#c23a63", "#f06a8e", "#ffa6bd"]
EYE = "#8af7ff"


def bones() -> list[Bone]:
    extras = [
        Bone("antler_left", "head", (2, 32, 0), rotation=(0, 0, -20),
             cubes=[box(1.5, 32, -0.5, 1, 5, 1), box(2.5, 35, -0.5, 2, 1, 1), box(0.5, 36, -0.5, 1, 2, 1)]),
        Bone("coral_growth_left", "body", (4, 22, 0), cubes=[box(3.5, 22, -2, 3, 3, 3), box(4.5, 25, -1, 1, 2, 1)]),
        Bone("coral_hip", "body", (-3, 14, -2), cubes=[box(-4, 13, -3, 2, 2, 1)]),
    ]
    return skeleton(limb=4, extras=extras, lean=4)


def paint_skin(p, cube, name):
    f = p.shade(cube, SKIN)
    for r in f.values():
        p.speckle(r, [SKIN[1], SKIN[3]], every=4, seed=r[1])
    if name == "head":
        r = f["north"]
        for ex in (1, r[2] - 3):
            p.px(r, ex, 3, EYE, glow=True); p.px(r, ex + 1, 3, EYE, glow=True)
        for dx in range(2, r[2] - 2):
            p.px(r, dx, 6, SKIN[0])
    if name in ("body", "leg_left", "leg_right"):  # ragged clothes
        for key in ("north", "south", "east", "west"):
            r = f[key]
            top = 0 if name == "body" else 0
            for dy in range(top, r[3] - (3 if name == "body" else 2)):
                for dx in range(r[2]):
                    p.px(r, dx, dy, CLOTH[2] if (dx + dy) % 5 else CLOTH[3])
            for dx in range(0, r[2], 2):
                p.px(r, dx, r[3] - (3 if name == "body" else 2), CLOTH[1])


def paint_coral(p, cube, name):
    f = p.shade(cube, [CORAL[0], CORAL[0], CORAL[1], CORAL[2], CORAL[3]])
    for r in f.values():
        p.speckle(r, [CORAL[3]], every=2, seed=r[0])


def clips() -> dict:
    c = standard_clips(attack_arm="arm_right", walk_period=1.1, death_lift=4)
    c["idle"]["bones"]["arm_left"] = {"rotation": kf({0: [-70, 0, 0], 1.5: [-75, 0, -3], 3.0: [-70, 0, 0]})}
    c["idle"]["bones"]["arm_right"] = {"rotation": kf({0: [-70, 0, 0], 1.5: [-65, 0, 3], 3.0: [-70, 0, 0]})}
    surge = {"arm_left": {"rotation": kf({0: [0, 0, 0], 0.5: [-150, 0, -15], 0.8: [-60, 0, 0], 1.1: [0, 0, 0]})},
             "arm_right": {"rotation": kf({0: [0, 0, 0], 0.5: [-150, 0, 15], 0.8: [-60, 0, 0], 1.1: [0, 0, 0]})},
             "body": {"rotation": kf({0: [0, 0, 0], 0.5: [-15, 0, 0], 0.8: [22, 0, 0], 1.1: [0, 0, 0]})},
             "antler_left": {"rotation": kf({0: [0, 0, 0], 0.5: [0, 0, -15], 0.8: [0, 0, 10], 1.1: [0, 0, 0]})},
             "antler_right": {"rotation": kf({0: [0, 0, 0], 0.5: [0, 0, 15], 0.8: [0, 0, -10], 1.1: [0, 0, 0]})}}
    c["surge"] = clip(1.1, surge)
    return c


SPEC = {
    "name": "Coral Drowned", "name_de": "Korallen-Ertrunkener", "faction": "Living",
    "summary": "Ertrunkener mit Korallengeweih: stürmt durchs Wasser und schleudert eine Korallen-Brandungswelle.",
    "abilities": ["Korallenwelle (Surge) nach vorne", "Nahkampfschlag", "Leuchtende Augen unter Wasser"],
    "sounds": ["coral_drowned/ambient", "coral_drowned/hurt", "coral_drowned/death", "coral_drowned/surge"],
    "triggers": ["surge"],
    "bones": bones, "clips": clips, "scale": 1.0, "bounds": (2, 3),
    "materials": [("antler", paint_coral), ("coral_", paint_coral), ("*", paint_skin)],
}
