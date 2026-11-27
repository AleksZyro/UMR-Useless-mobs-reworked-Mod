"""Living Polar Bear: heavy white bear with shoulder hump, black nose/claws.

Hitbox 1.90 x 1.40. Neutral; rears up and swipes when attacking.
"""
from __future__ import annotations

from umr_mob import (Bone, box, breathe, clip, cycle, death_topple, faces, hurt_flinch, kf, mirror,
                     quad_walk, shaded, wave)

FUR = ["#4f5a68", "#8f9bab", "#d3dae2", "#eef2f6", "#ffffff"]
CREAM = ["#9c9583", "#c4bca7", "#e0d9c6", "#f0ebdd", "#fbf8ef"]
DARK = "#16181c"


def bones() -> list[Bone]:
    b = [Bone("root", None, (0, 0, 0)),
         Bone("body", "root", (0, 14, 0), cubes=[box(-7, 9, -9, 14, 11, 20), box(-6, 19, -9, 12, 3, 9)]),
         Bone("neck", "body", (0, 16, -9), rotation=(10, 0, 0), cubes=[box(-4, 12, -13, 8, 7, 5)]),
         Bone("head", "neck", (0, 16, -13), cubes=[box(-4.5, 11, -20, 9, 8, 7)]),
         Bone("snout", "head", (0, 13, -20), cubes=[box(-2.5, 11, -24, 5, 4, 4)]),
         Bone("ear_left", "head", (3, 19, -16), cubes=[box(2.5, 18, -17, 2, 2, 1)]),
         Bone("tail", "body", (0, 17, 11), rotation=(-30, 0, 0), cubes=[box(-1.5, 15, 11, 3, 3, 2)])]
    legs = []
    for z, label in ((-6, "front"), (7, "back")):
        upper = f"leg_{label}_left"
        legs.append(Bone(upper, "body", (4.5, 11, z), cubes=[box(2.5, 5, z - 2.5, 5, 7, 5)]))
        legs.append(Bone(f"{upper}_lower", upper, (4.5, 5, z), cubes=[box(2.5, 0, z - 2.5, 5, 5, 5)]))
    return b + legs + mirror(b + legs)


def paint_fur(p, cube, name):
    f = p.shade(cube, FUR)
    for key in ("north", "south", "east", "west"):  # soft fur tufts and a cool shadow band low on the sides
        r = f[key]
        p.speckle(r, [FUR[3], FUR[4]], every=3, seed=r[2])
        for dx in range(r[2]):
            p.px(r, dx, r[3] - 1, FUR[0])
            if r[3] > 4:
                p.px(r, dx, r[3] - 2, FUR[1])
    p.speckle(f["up"], [FUR[2]], every=4)


def paint_head(p, cube, name):
    f = p.shade(cube, FUR)
    if name == "head":
        r = f["north"]
        p.px(r, 2, 2, DARK); p.px(r, r[2] - 3, 2, DARK)  # eyes
    if name == "snout":
        p.fill(f["north"], CREAM[2])
        r = f["north"]
        p.fill((r[0] + 1, r[1], 3, 2), DARK)  # nose
        p.px(r, 2, 3, DARK)
        p.fill(f["up"], CREAM[3])


def paint_leg(p, cube, name):
    f = paint_fur(p, cube, name) or faces(cube)
    if name.endswith("_lower"):
        r = f["north"]
        for dx in range(0, r[2], 2):
            p.px(r, dx, r[3] - 1, DARK)  # claws
        p.fill(f["down"], CREAM[0])


def clips() -> dict:
    idle = breathe("body", 3.0, 0.02)
    idle["head"] = {"rotation": cycle(4.0, 8, lambda ph: [3 * wave(ph), 8 * wave(ph, 0.25), 0])}
    idle["ear_left"] = {"rotation": kf({0: [0, 0, 0], 2.0: [0, 0, 0], 2.1: [0, 0, -20], 2.3: [0, 0, 0], 4.0: [0, 0, 0]})}
    idle["body"]["scale"] = cycle(4.0, 6, lambda ph: [1 + 0.02 * wave(ph), 1 + 0.025 * wave(ph), 1])
    walk = quad_walk(1.0, swing=22, knee=20, bob=0.5)
    walk["head"] = {"rotation": cycle(1.0, 8, lambda ph: [3 * wave(ph, 0.25), 0, 0])}
    rear = {"body": {"rotation": kf({0: [0, 0, 0], 0.35: [-40, 0, 0], 0.6: [-40, 0, 0], 0.8: [10, 0, 0], 1.1: [0, 0, 0]}),
                     "position": kf({0: [0, 0, 0], 0.35: [0, 3, 2], 0.6: [0, 3, 2], 0.8: [0, 0, -1], 1.1: [0, 0, 0]})},
            "leg_back_left": {"rotation": kf({0: [0, 0, 0], 0.35: [40, 0, 0], 0.6: [40, 0, 0], 0.8: [-10, 0, 0], 1.1: [0, 0, 0]})},
            "leg_back_right": {"rotation": kf({0: [0, 0, 0], 0.35: [40, 0, 0], 0.6: [40, 0, 0], 0.8: [-10, 0, 0], 1.1: [0, 0, 0]})},
            "leg_front_left": {"rotation": kf({0: [0, 0, 0], 0.35: [-50, 0, -15], 0.6: [-70, 0, -10], 0.8: [20, 0, 0], 1.1: [0, 0, 0]})},
            "leg_front_right": {"rotation": kf({0: [0, 0, 0], 0.35: [-50, 0, 15], 0.6: [-30, 0, 20], 0.8: [20, 0, 0], 1.1: [0, 0, 0]})},
            "head": {"rotation": kf({0: [0, 0, 0], 0.35: [25, 0, 0], 0.8: [-15, 0, 0], 1.1: [0, 0, 0]})}}
    return {"idle": clip(4.0, idle, loop=True), "walk": clip(1.0, walk, loop=True), "attack": clip(1.1, rear),
            "hurt": hurt_flinch("body", 6), "death": death_topple("root", lift=7, roll=90, length=1.0)}


SPEC = {
    "name": "Living Polar Bear", "name_de": "Lebendiger Eisbär", "faction": "Living",
    "summary": "Mächtiger Eisbär mit Schulterbuckel; verteidigt sich, richtet sich auf und schlägt mit der Pranke zu.",
    "abilities": ["Neutral, verteidigt Junge und sich selbst", "Aufrichten mit Prankenhieb", "Eigene Brumm- und Schmerzlaute"],
    "sounds": ["polar_bear/ambient", "polar_bear/hurt", "polar_bear/death"],
    "bones": bones, "clips": clips, "scale": 1.0, "bounds": (3, 2),
    "materials": [("head", paint_head), ("snout", paint_head), ("leg_", paint_leg), ("*", paint_fur)],
}
