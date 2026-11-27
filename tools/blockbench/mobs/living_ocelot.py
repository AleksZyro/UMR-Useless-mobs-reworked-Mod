"""Living Ocelot: slim golden cat with black rosettes, long ringed tail.

Hitbox 1.45 x 0.90. Hostile hunter: scratch attack and a pounce bite.
"""
from __future__ import annotations

from umr_mob import (natural_quad, Bone, box, clip, cycle, death_topple, faces_any, hurt_flinch, kf, mirror, quad_walk, shaded, wave)

GOLD = ["#5a3a0c", "#9a6414", "#d39a26", "#ecbd4a", "#f8dc86"]
BELLY = "#f6ebcf"
SPOT = "#1c140c"
EYE = ["#7fd34a", "#0b0d08"]


def bones() -> list[Bone]:
    """Real ocelot: slim body, small head on a short neck, round ears, short thick ringed tail."""
    b = [Bone("root", None, (0, 0, 0)),
         Bone("body", "root", (0, 10, 0), cubes=[box(-3.5, 7, -9, 7, 7, 18)]),
         Bone("neck", "body", (0, 12, -9), rotation=(12, 0, 0), cubes=[box(-2.5, 9, -12, 5, 5, 4)]),
         Bone("head", "neck", (0, 13, -12), cubes=[box(-3, 10, -17, 6, 6, 5)]),
         Bone("muzzle", "head", (0, 11, -17), cubes=[box(-1.5, 10, -19, 3, 3, 2)]),
         Bone("ear_left", "head", (2, 16, -14), cubes=[box(1, 16, -14.5, 2, 2, 1)]),
         Bone("tail", "body", (0, 13, 9), rotation=(-30, 0, 0), cubes=[box(-1.5, 11.5, 9, 3, 3, 5)]),
         Bone("tail_2", "tail", (0, 13, 14), rotation=(20, 0, 0), cubes=[box(-1, 12, 14, 2, 2, 5)]),
         Bone("tail_3", "tail_2", (0, 13, 19), rotation=(15, 0, 0), cubes=[box(-1, 12, 19, 2, 2, 3)])]
    legs = []
    for z, label, top in ((-6, "front", 8), (6, "back", 9)):
        upper = f"leg_{label}_left"
        legs.append(Bone(upper, "body", (2.5, top, z), cubes=[box(1, 4, z - 1.5, 3, top - 4, 3)]))
        legs.append(Bone(f"{upper}_lower", upper, (2.5, 4, z), cubes=[box(1, 0, z - 1.5, 3, 4, 3)]))
    return b + legs + mirror(b + legs)


def _materials() -> list:
    from umr_mob import sheet_mat
    muzzle_base = sheet_mat("living_ocelot", {"*": 2})

    def muzzle(p, cube, name):
        muzzle_base(p, cube, name)
        r = faces_any(cube)["north"]
        p.fill((r[0] + r[2] // 2 - 2, r[1], 4, 3), "#d98a99")  # pink nose
        p.fill((r[0] + r[2] // 2 - 1, r[1] + 3, 2, 4), "#3a2a20")  # philtrum
    return [("muzzle", muzzle),
            ("head", sheet_mat("living_ocelot", {"north": 3, "*": 4, "down": 2}, fit=(3,), fit_faces=("north",))),
            ("ear_", sheet_mat("living_ocelot", {"*": 5})),
            ("neck", sheet_mat("living_ocelot", {"down": 2, "*": 4})),
            ("tail", sheet_mat("living_ocelot", {"*": 7}, shade=0.1)),
            ("leg_front_left_lower", sheet_mat("living_ocelot", {"down": 8, "*": 6})),
            ("leg_front_right_lower", sheet_mat("living_ocelot", {"down": 8, "*": 6})),
            ("leg_back_left_lower", sheet_mat("living_ocelot", {"down": 8, "*": 6})),
            ("leg_back_right_lower", sheet_mat("living_ocelot", {"down": 8, "*": 6})),
            ("leg_", sheet_mat("living_ocelot", {"*": 6})),
            ("*", sheet_mat("living_ocelot", {"up": 0, "down": 2, "*": 1}))]

def clips() -> dict:
    tail_idle = lambda amp, off: {"rotation": cycle(2.4, 8, lambda ph: [0, amp * wave(ph, off), 0])}
    idle = {"tail": tail_idle(14, 0), "tail_2": tail_idle(18, 0.15), "tail_3": tail_idle(22, 0.3),
            "head": {"rotation": cycle(3.6, 8, lambda ph: [0, 12 * wave(ph), 0])},
            "ear_left": {"rotation": kf({0: [0, 0, 0], 1.6: [0, 0, 0], 1.7: [0, 0, -25], 1.9: [0, 0, 0], 3.6: [0, 0, 0]})}}
    idle["head"] = {"rotation": cycle(2.4, 8, lambda ph: [0, 10 * wave(ph), 0])}
    walk = natural_quad(0.75, swing=26, knee=32, tail=("tail", "tail_2", "tail_3"), roll=2.5, bob=0.35, head_counter=3)
    scratch = {"leg_front_left": {"rotation": kf({0: [0, 0, 0], 0.1: [-20, 0, 8], 0.22: [-75, 0, 0], 0.3: [25, 0, 0], 0.36: [10, 0, 0], 0.5: [0, 0, 0]})},
               "body": {"rotation": kf({0: [0, 0, 0], 0.12: [-10, 0, 0], 0.4: [0, 0, 0]})},
               "head": {"rotation": kf({0: [0, 0, 0], 0.12: [10, 0, 0], 0.4: [0, 0, 0]})}}
    pounce = {"body": {"rotation": kf({0: [0, 0, 0], 0.25: [8, 0, 0], 0.45: [-25, 0, 0], 0.7: [12, 0, 0], 1.0: [0, 0, 0]}),
                       "position": kf({0: [0, 0, 0], 0.25: [0, -2, 1], 0.45: [0, 4, -5], 0.7: [0, 0, -6], 1.0: [0, 0, 0]})},
              "head": {"rotation": kf({0: [0, 0, 0], 0.45: [15, 0, 0], 0.7: [-10, 0, 0], 1.0: [0, 0, 0]})}}
    for side in ("left", "right"):
        pounce[f"leg_front_{side}"] = {"rotation": kf({0: [0, 0, 0], 0.25: [20, 0, 0], 0.45: [-75, 0, 0], 0.7: [-20, 0, 0], 1.0: [0, 0, 0]})}
        pounce[f"leg_back_{side}"] = {"rotation": kf({0: [0, 0, 0], 0.25: [-25, 0, 0], 0.45: [55, 0, 0], 0.7: [10, 0, 0], 1.0: [0, 0, 0]})}
    return {"idle": clip(2.4, idle, loop=True), "walk": clip(0.6, walk, loop=True), "attack": clip(0.5, scratch),
            "pounce": clip(1.0, pounce), "hurt": hurt_flinch("body", 10),
            "death": death_topple("root", lift=3, roll=90, length=1.0)}


SPEC = {
    "name": "Living Ocelot", "name_de": "Lebendiger Ozelot", "faction": "Living",
    "summary": "Goldener Jäger mit offenen Rosetten: schleicht, kratzt und springt Beute mit einem Biss an.",
    "abilities": ["Prankenkratzer", "Sprungbiss (Pounce)", "Geschmeidiges Schleichen"],
    "sounds": [], "triggers": ["pounce"],
    "bones": bones, "clips": clips, "scale": 1.0, "bounds": (2, 1.5), "density": 2,
    "materials": _materials(),
}
