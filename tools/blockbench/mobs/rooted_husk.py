"""Rooted Husk: root-wrapped bark husk with glowing green eye slits and a stone axe.

Hitbox 1.10 x 2.15. Melee: overhead axe chop (triggered at swing start).
"""
from __future__ import annotations

from umr_mob import Bone, box, clip, faces, kf
from mobs._biped import skeleton, standard_clips

BARK = ["#1d120a", "#3b2516", "#5d3d23", "#83593a", "#a87b52"]
ROOT = ["#2a1a0e", "#4d3220", "#6e4a2e"]
MOSS = ["#4a6b1f", "#7aa32f", "#b5d65a"]
EYE = "#9bff5c"
STONE = ["#3d3d42", "#5f5f66", "#8a8a92", "#b4b4bc"]


def bones() -> list[Bone]:
    extras = [
        Bone("root_tendril_left", "leg_left_lower", (2, 2, 2), rotation=(-25, 0, -20), cubes=[box(1.5, -1, 2, 1, 3, 1)]),
        Bone("shoulder_moss_left", "body", (4, 24, 0), cubes=[box(3, 23, -2.5, 5, 2, 5)]),
        Bone("axe", "hand_right", (-6, 11, -1),
             cubes=[box(-6.5, 4, -1.5, 1, 12, 1), box(-7, 13, -3.5, 2, 4, 3)]),
        Bone("crown_root", "head", (0, 32, 0), cubes=[box(-3, 32, -1, 1, 3, 1), box(1, 32, 1, 1, 2, 1), box(-1, 32, 2, 1, 4, 1)]),
    ]
    return skeleton(limb=4, extras=extras, lean=6)


def paint_bark(p, cube, name):
    f = p.shade(cube, BARK)
    for key in ("north", "south", "east", "west"):  # vertical bark grain + root wraps
        r = f[key]
        p.stripes(r, BARK[1], every=3, vertical=True)
        for dy in range(2, r[3], 4):
            for dx in range(r[2]):
                if (dx + dy) % 3 != 0:
                    p.px(r, dx, dy, ROOT[2])
    p.speckle(f["up"], [MOSS[1], MOSS[2]], every=3)
    if name == "head":
        r = f["north"]
        p.fill(r, BARK[1])
        for ex in (1, r[2] - 3):  # slit eyes
            p.px(r, ex, 3, EYE, glow=True); p.px(r, ex + 1, 3, EYE, glow=True)
        for dx in range(2, r[2] - 2):
            p.px(r, dx, 6, BARK[0])  # mouth crack


def paint_moss(p, cube, name):
    f = p.shade(cube, MOSS + [MOSS[2]])
    for r in f.values():
        p.speckle(r, [BARK[2]], every=3)


def paint_axe(p, cube, name):
    size = cube["size"]
    if size[1] == 12:
        p.shade(cube, ROOT + [BARK[3]])
    else:
        f = p.shade(cube, STONE + [STONE[3]])
        p.fill(f["north"], STONE[3]) if False else None
        for key in ("east", "west"):
            r = f[key]
            for dy in range(r[3]):
                p.px(r, r[2] - 1, dy, STONE[3])  # sharpened edge


def clips() -> dict:
    c = standard_clips(attack_arm="arm_right", walk_period=1.2, death_lift=4)
    c["attack"] = clip(0.9, {
        "arm_right": {"rotation": kf({0: [0, 0, 0], 0.3: [-160, 0, 10], 0.45: [-160, 0, 10], 0.6: [-20, 0, 0], 0.9: [0, 0, 0]})},
        "arm_left": {"rotation": kf({0: [0, 0, 0], 0.3: [-140, 0, -10], 0.45: [-140, 0, -10], 0.6: [-30, 0, 0], 0.9: [0, 0, 0]})},
        "body": {"rotation": kf({0: [0, 0, 0], 0.3: [-12, 0, 0], 0.6: [18, 0, 0], 0.9: [0, 0, 0]})}})
    return c


SPEC = {
    "name": "Rooted Husk", "name_de": "Verwurzelter Wüstenzombie", "faction": "Living",
    "summary": "Von Wurzeln durchwachsener Husk mit Steinaxt; holt weit aus und schlägt beidhändig zu.",
    "abilities": ["Beidhändiger Axthieb", "Wurzelranken an Beinen und Kopf", "Leuchtende Augenschlitze"],
    "sounds": ["rooted_husk/ambient", "rooted_husk/hurt", "rooted_husk/death"],
    "bones": bones, "clips": clips, "scale": 1.0, "bounds": (2, 3),
    "materials": [("axe", paint_axe), ("shoulder_moss", paint_moss), ("*", paint_bark)],
}
