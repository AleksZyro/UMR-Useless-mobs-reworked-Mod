"""Living Polar Bear: heavy white bear with shoulder hump, black nose/claws.

Hitbox 1.90 x 1.40. Neutral; rears up and swipes when attacking.
"""
from __future__ import annotations

from umr_mob import (natural_quad, Bone, box, breathe, clip, cycle, death_topple, faces, faces_any, hurt_flinch, kf, mirror,
                     quad_walk, shaded, wave)

FUR = ["#4f5a68", "#8f9bab", "#d3dae2", "#eef2f6", "#ffffff"]
CREAM = ["#9c9583", "#c4bca7", "#e0d9c6", "#f0ebdd", "#fbf8ef"]
DARK = "#16181c"


def bones() -> list[Bone]:
    """Real polar bear: long neck, small long head, hindquarters above the shoulders, big paws."""
    b = [Bone("root", None, (0, 0, 0)),
         Bone("body", "root", (0, 15, 0), cubes=[box(-7, 9, -12, 14, 12, 12)]),
         Bone("hips", "body", (0, 15, 0), cubes=[box(-7, 10, 0, 14, 13, 13)]),
         Bone("neck", "body", (0, 17, -12), rotation=(18, 0, 0), cubes=[box(-4.5, 11, -19, 9, 9, 8)]),
         Bone("head", "neck", (0, 15, -19), cubes=[box(-4.5, 10.5, -26, 9, 8, 7)]),
         Bone("snout", "head", (0, 13, -26), cubes=[box(-3, 10.5, -31, 6, 5, 5)]),
         Bone("ear_left", "head", (3.5, 18.5, -23), cubes=[box(2.5, 18.5, -23.5, 2, 2, 1)]),
         Bone("tail", "hips", (0, 20, 13), rotation=(-30, 0, 0), cubes=[box(-1.5, 18, 13, 3, 3, 2)])]
    legs = []
    for z, label, parent, top in ((-8, "front", "body", 11), (8, "back", "hips", 12)):
        upper = f"leg_{label}_left"
        legs.append(Bone(upper, parent, (5, top, z), cubes=[box(2.5, 5, z - 2.5, 5, top - 5, 5)]))
        legs.append(Bone(f"{upper}_lower", upper, (5, 5, z),
                         cubes=[box(2.5, 1, z - 2.5, 5, 4, 5), box(2, 0, z - 3.5, 6, 1, 6)]))
    return b + legs + mirror(b + legs)


def _materials() -> list:
    from umr_mob import SHEET_TWEAKS, sheet_mat
    SHEET_TWEAKS["living_polar_bear"] = {"autocontrast": 7.0}  # white fur study came out flat
    face =sheet_mat("living_polar_bear", {"north": 3, "up": 4, "down": 2, "*": 4}, fit=(3,), fit_faces=("north",))
    snout_base = sheet_mat("living_polar_bear", {"up": 4, "down": 2, "*": 8})

    def snout(p, cube, name):
        snout_base(p, cube, name)
        r = faces_any(cube)["north"]
        w, h = r[2], r[3]
        p.fill((r[0] + w // 2 - 5, r[1] + 1, 10, 7), "#14161a")  # black nose pad
        p.fill((r[0] + w // 2 - 3, r[1] + h - 5, 6, 2), "#2a2d33")  # mouth line

    def paw(p, cube, name):
        base = sheet_mat("living_polar_bear", {"down": 6, "*": 2})
        base(p, cube, name)
        if cube["size"][1] == 1:  # pad slab: dark claws along the front
            r = faces_any(cube)["north"]
            for dx in range(0, r[2], 6):
                p.fill((r[0] + dx + 1, r[1], 3, r[3]), "#1b1d22")
    return [("snout", snout), ("head", face),
            ("ear_", sheet_mat("living_polar_bear", {"*": 5})),
            ("neck", sheet_mat("living_polar_bear", {"down": 2, "*": 7})),
            ("leg_front_left_lower", paw), ("leg_front_right_lower", paw),
            ("leg_back_left_lower", paw), ("leg_back_right_lower", paw),
            ("leg_", sheet_mat("living_polar_bear", {"*": 2})),
            ("*", sheet_mat("living_polar_bear", {"up": 0, "down": 2, "*": 1}))]

def clips() -> dict:
    idle = breathe("body", 3.0, 0.02)
    idle["head"] = {"rotation": cycle(4.0, 8, lambda ph: [3 * wave(ph), 8 * wave(ph, 0.25), 0])}
    idle["ear_left"] = {"rotation": kf({0: [0, 0, 0], 2.0: [0, 0, 0], 2.1: [0, 0, -20], 2.3: [0, 0, 0], 4.0: [0, 0, 0]})}
    idle["body"]["scale"] = cycle(4.0, 6, lambda ph: [1 + 0.02 * wave(ph), 1 + 0.025 * wave(ph), 1])
    walk = natural_quad(1.3, swing=20, knee=28, tail=("tail",), roll=3.5, bob=0.7, head_counter=5)
    walk["neck"] = {"rotation": cycle(1.3, 12, lambda ph: [3 * wave(2 * ph, 0.3), 4 * wave(ph, 0.1), 0])}
    rear = {"body": {"rotation": kf({0: [0, 0, 0], 0.15: [6, 0, 0], 0.4: [-42, 0, 0], 0.6: [-40, 0, 0], 0.78: [12, 0, 0], 0.9: [-3, 0, 0], 1.1: [0, 0, 0]}),
                     "position": kf({0: [0, 0, 0], 0.15: [0, -1, 0], 0.4: [0, 3, 2], 0.6: [0, 3, 2], 0.78: [0, -0.5, -1], 1.1: [0, 0, 0]})},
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
    "bones": bones, "clips": clips, "scale": 1.0, "bounds": (3, 2), "density": 2,
    "materials": _materials(),
}
