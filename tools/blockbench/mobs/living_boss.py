"""Living Warden (living_boss): bark colossus with moss, branching antlers and glowing green crystals.

Hitbox 3.70 x 2.95, rendered at 2x. Attacks: root wave (front stomp), ground rupture
(rear up + slam), root cage (roar), heart/root pulse, calling root spirits.
"""
from __future__ import annotations

from umr_mob import sheet_mat

from umr_mob import (natural_quad, Bone, box, breathe, clip, cycle, death_topple, hurt_flinch, kf, mirror, quad_walk, wave)

BARK = ["#140c07", "#2e1d10", "#4d321c", "#71502e", "#986f45"]
MOSS = ["#2f4a14", "#4f7a22", "#7fae38", "#b4dc62"]
CRYSTAL = ["#2f9e2a", "#6bff5a", "#d4ffc8"]
STONE = ["#2a2a2e", "#46464c", "#6a6a72"]


def bones() -> list[Bone]:
    core = [
        Bone("root", None, (0, 0, 0)),
        Bone("body", "root", (0, 16, 0), cubes=[box(-7, 11, -11, 14, 13, 11), box(-6, 24, -9, 12, 4, 8)]),
        Bone("hips", "body", (0, 16, 0), cubes=[box(-6, 12, 0, 12, 11, 11)]),
        Bone("moss_mantle", "body", (0, 24, -5), cubes=[box(-7.5, 22, -11.5, 15, 3, 12), box(-6.5, 28, -9.5, 13, 1, 8)]),
        Bone("belly_roots", "body", (0, 11, -3), cubes=[box(-4, 6, -6, 1, 5, 1), box(2, 7, -2, 1, 4, 1),
                                                        box(-1, 5, 1, 1, 6, 1), box(3, 8, 4, 1, 3, 1)]),
        Bone("crystal_back", "body", (0, 28, -3), cubes=[box(-1, 29, -7, 2, 4, 2), box(-1, 28, -2, 2, 3, 2), box(-1, 23, 4, 2, 3, 2)]),
        Bone("tail", "hips", (0, 20, 11), rotation=(30, 0, 0), cubes=[box(-1.5, 14, 11, 3, 6, 3)]),
        Bone("tail_tip", "tail", (0, 14, 12.5), rotation=(15, 0, 0), cubes=[box(-1, 9, 11.5, 2, 5, 2)]),
        Bone("neck", "body", (0, 20, -11), cubes=[box(-4, 14, -15, 8, 8, 5)]),
        Bone("head", "neck", (0, 19, -15), cubes=[box(-5, 13, -23, 10, 9, 8), box(-5.5, 20, -23.5, 11, 2, 3), box(-3, 14, -27, 6, 5, 4)]),
        Bone("jaw", "head", (0, 14, -17), cubes=[box(-3.5, 11, -26, 7, 3, 9)]),
        Bone("crystal_face", "head", (0, 22, -23), cubes=[box(-1, 22, -24, 2, 3, 1)]),
    ]
    left = [
        Bone("moss_drape_left", "moss_mantle", (7.5, 22, -6), cubes=[box(7.5, 15, -9, 1, 7, 6)]),
        Bone("tusk_left", "jaw", (3, 13, -25), rotation=(-10, 0, -10), cubes=[box(2.5, 13, -26, 1, 4, 1)]),
        Bone("antler_left", "head", (4, 22, -18), rotation=(-15, 0, -25), cubes=[
            box(3.5, 22, -18.5, 1, 7, 1), box(4.5, 25, -18.5, 3, 1, 1), box(3.5, 26, -20.5, 1, 1, 2)]),
        Bone("antler_left_upper", "antler_left", (4, 29, -18), rotation=(0, 0, -20), cubes=[
            box(3.5, 29, -18.5, 1, 5, 1), box(4.5, 32, -18.5, 2, 1, 1), box(2.5, 33, -18.5, 1, 2, 1)]),
        Bone("crystal_antler_left", "antler_left_upper", (4, 34, -18), cubes=[box(3.5, 34, -18.5, 1, 2, 1)]),
        Bone("leaf_cluster_left", "antler_left", (5, 26, -19), cubes=[box(4.5, 26, -20, 2, 2, 2)]),
    ]
    for z, label in ((-7, "front"), (7, "back")):
        upper = f"leg_{label}_left"
        left += [Bone(upper, "body" if label == "front" else "hips", (5, 15, z),
                      cubes=[box(3, 7, z - 3, 6, 9, 6), box(2.5, 10, z - 3.5, 7, 1, 7)]),
                 Bone(f"{upper}_lower", upper, (6, 7, z), cubes=[box(3.5, 1, z - 2.5, 5, 6, 5), box(3, 0, z - 3, 6, 1, 6),
                                                                 box(3, 0, z - 4, 1, 1, 1), box(5, 0, z - 4, 1, 1, 1), box(7, 0, z - 4, 1, 1, 1)]),
                 Bone(f"crystal_{label}_left", upper, (9, 11, z), cubes=[box(9, 11, z - 1, 1, 2, 2)])]
    return core + left + mirror(left)


def paint_bark(p, cube, name):
    f = p.shade(cube, BARK)
    for key in ("north", "south", "east", "west"):
        r = f[key]
        p.stripes(r, BARK[1], every=3, vertical=True)
        for dy in range(1, r[3], 5):
            for dx in range(r[2]):
                if (dx + dy) % 4:
                    p.px(r, dx, dy, BARK[3])
    p.speckle(f["up"], [MOSS[2], MOSS[3]], every=2)
    for key in ("east", "west", "north"):
        r = f[key]
        for dx in range(r[2]):  # moss drips along the top edge
            if dx % 3 != 1:
                p.px(r, dx, 0, MOSS[2])
            if dx % 5 == 0 and r[3] > 2:
                p.px(r, dx, 1, MOSS[1])
    if name == "head":
        r = f["north"]
        for ex in (1, r[2] - 3):
            p.px(r, ex, 3, CRYSTAL[1], glow=True); p.px(r, ex + 1, 3, CRYSTAL[2], glow=True)
    if name.endswith("_lower"):
        r = f["north"]
        for dx in range(0, r[2], 2):
            p.px(r, dx, r[3] - 1, STONE[2])  # stone claws


def paint_crystal(p, cube, name):
    f = p.shade(cube, [CRYSTAL[0], CRYSTAL[0], CRYSTAL[1], CRYSTAL[2], CRYSTAL[2]])
    for r in f.values():
        x0, y0, w, h = r
        for dy in range(h):
            for dx in range(w):
                p.glow.putpixel((x0 + dx, y0 + dy), p.img.getpixel((x0 + dx, y0 + dy)))


def paint_antler(p, cube, name):
    f = p.shade(cube, BARK)
    for r in f.values():
        p.speckle(r, [MOSS[2]], every=3, seed=r[0])


def clips() -> dict:
    idle = breathe("body", 4.0, 0.02)
    idle["head"] = {"rotation": cycle(5.0, 8, lambda ph: [3 * wave(ph), 10 * wave(ph, 0.25), 0])}
    idle["jaw"] = {"rotation": cycle(5.0, 8, lambda ph: [4 + 4 * wave(ph), 0, 0])}
    idle["neck"] = {"rotation": cycle(5.0, 8, lambda ph: [2 * wave(ph, 0.1), 4 * wave(ph, 0.2), 0])}
    idle["belly_roots"] = {"rotation": cycle(3.0, 8, lambda ph: [4 * wave(ph), 0, 3 * wave(ph, 0.3)])}
    idle["tail"] = {"rotation": cycle(4.0, 8, lambda ph: [3 * wave(ph), 8 * wave(ph, 0.2), 0])}
    idle["tail_tip"] = {"rotation": cycle(4.0, 8, lambda ph: [4 * wave(ph, 0.2), 12 * wave(ph, 0.4), 0])}
    idle["moss_drape_left"] = {"rotation": cycle(3.5, 8, lambda ph: [0, 0, 3 * wave(ph)])}
    idle["moss_drape_right"] = {"rotation": cycle(3.5, 8, lambda ph: [0, 0, -3 * wave(ph, 0.3)])}
    for c in ("crystal_back", "crystal_face"):
        idle[c] = {"scale": cycle(2.0, 6, lambda ph: [1 + 0.08 * wave(ph)] * 3)}
    walk = natural_quad(1.8, swing=18, knee=26, roll=2.5, bob=1.2, head_counter=3)
    walk["head"] = {"rotation": cycle(1.8, 12, lambda ph: [4 * wave(2 * ph, 0.25), 0, 3 * wave(ph)])}
    walk["neck"] = {"rotation": cycle(1.8, 12, lambda ph: [3 * wave(2 * ph), 3 * wave(ph), 0])}
    walk["hips"] = {"rotation": cycle(1.8, 12, lambda ph: [0, 0, -2.5 * wave(ph, 0.375)])}
    walk["tail"] = {"rotation": cycle(1.8, 12, lambda ph: [4 * wave(2 * ph), 12 * wave(ph, 0.3), 0])}
    walk["tail_tip"] = {"rotation": cycle(1.8, 12, lambda ph: [5 * wave(2 * ph, 0.2), 16 * wave(ph, 0.45), 0])}
    walk["belly_roots"] = {"rotation": cycle(0.9, 8, lambda ph: [8 * wave(ph), 0, 4 * wave(ph, 0.3)])}
    walk["moss_drape_left"] = {"rotation": cycle(0.9, 8, lambda ph: [0, 0, 6 * wave(ph)])}
    walk["moss_drape_right"] = {"rotation": cycle(0.9, 8, lambda ph: [0, 0, -6 * wave(ph, 0.5)])}
    bite = {"head": {"rotation": kf({0: [0, 0, 0], 0.3: [-20, 0, 0], 0.5: [15, 0, 0], 0.8: [0, 0, 0]})},
            "jaw": {"rotation": kf({0: [0, 0, 0], 0.3: [35, 0, 0], 0.5: [0, 0, 0], 0.8: [0, 0, 0]})},
            "body": {"position": kf({0: [0, 0, 0], 0.3: [0, 0, 1], 0.5: [0, 0, -3], 0.8: [0, 0, 0]})}}
    stomp = {"leg_front_left": {"rotation": kf({0: [0, 0, 0], 0.6: [-55, 0, 0], 0.8: [-60, 0, 0], 1.0: [8, 0, 0], 1.4: [0, 0, 0]})},
             "leg_front_right": {"rotation": kf({0: [0, 0, 0], 0.6: [-55, 0, 0], 0.8: [-60, 0, 0], 1.0: [8, 0, 0], 1.4: [0, 0, 0]})},
             "body": {"rotation": kf({0: [0, 0, 0], 0.6: [-15, 0, 0], 0.8: [-17, 0, 0], 1.0: [5, 0, 0], 1.4: [0, 0, 0]}),
                      "position": kf({0: [0, 0, 0], 0.6: [0, 3, 2], 1.0: [0, -1, 0], 1.4: [0, 0, 0]})}}
    rupture = {"body": {"rotation": kf({0: [0, 0, 0], 0.7: [-35, 0, 0], 1.0: [-38, 0, 0], 1.2: [10, 0, 0], 1.7: [0, 0, 0]}),
                        "position": kf({0: [0, 0, 0], 0.7: [0, 5, 4], 1.0: [0, 6, 4], 1.2: [0, -1, -1], 1.7: [0, 0, 0]})},
               "leg_front_left": {"rotation": kf({0: [0, 0, 0], 0.7: [-40, 0, -10], 1.0: [-45, 0, -10], 1.2: [10, 0, 0], 1.7: [0, 0, 0]})},
               "leg_front_right": {"rotation": kf({0: [0, 0, 0], 0.7: [-40, 0, 10], 1.0: [-45, 0, 10], 1.2: [10, 0, 0], 1.7: [0, 0, 0]})},
               "leg_back_left": {"rotation": kf({0: [0, 0, 0], 0.7: [35, 0, 0], 1.2: [-5, 0, 0], 1.7: [0, 0, 0]})},
               "leg_back_right": {"rotation": kf({0: [0, 0, 0], 0.7: [35, 0, 0], 1.2: [-5, 0, 0], 1.7: [0, 0, 0]})}}
    roar = {"head": {"rotation": kf({0: [0, 0, 0], 0.4: [-30, 0, 0], 1.2: [-32, 0, 0], 1.5: [0, 0, 0]})},
            "jaw": {"rotation": kf({0: [0, 0, 0], 0.4: [40, 0, 0], 1.2: [42, 0, 0], 1.5: [0, 0, 0]})},
            "crystal_back": {"scale": kf({0: [1, 1, 1], 0.4: [1.3, 1.5, 1.3], 1.2: [1.3, 1.5, 1.3], 1.5: [1, 1, 1]})},
            "body": {"position": kf({0: [0, 0, 0], 0.4: [0, 1, 1], 1.5: [0, 0, 0]})}}
    pulse = {"body": {"scale": kf({0: [1, 1, 1], 0.2: [1.06, 1.06, 1.04], 0.4: [0.98, 0.98, 1], 0.8: [1, 1, 1]})}}
    for c in ("crystal_back", "crystal_face", "crystal_antler_left", "crystal_antler_right",
              "crystal_front_left", "crystal_front_right", "crystal_back_left", "crystal_back_right"):
        pulse[c] = {"scale": kf({0: [1, 1, 1], 0.2: [1.6, 1.6, 1.6], 0.8: [1, 1, 1]})}
    return {"idle": clip(4.0, idle, loop=True), "walk": clip(1.8, walk, loop=True), "attack": clip(0.8, bite),
            "root_wave": clip(1.4, stomp), "rupture": clip(1.7, rupture), "root_cage": clip(1.5, roar),
            "roar": clip(1.5, roar), "pulse": clip(0.8, pulse),
            "hurt": hurt_flinch("body", 4), "death": death_topple("root", lift=8, roll=90, length=1.0)}


def _claw(p, cube, name):
    sheet_mat("living_boss", {"north": 6, "down": 6, "*": 0})(p, cube, name)


SPEC = {
    "face_density": {'head:north': 5},  # whole study tile, crisp 1:1 on the face (no squashed blur)
    "name": "Living Warden", "name_de": "Lebendiger Wächter", "faction": "Living", "boss": True,
    "summary": "Waldkoloss aus Borke und Moos mit Geweihkrone und grünen Kristallen: Wurzelwelle, Erdbruch, Wurzelkäfig und Herzpuls.",
    "abilities": ["Wurzelwelle (Stampfen)", "Erdbruch (Aufbäumen und Aufschlag)", "Wurzelkäfig (Brüllen)",
                  "Herz- und Wurzelpuls", "Ruft Wurzelgeister und lebende Schwärme"],
    "sounds": [], "triggers": ["root_wave", "rupture", "root_cage", "roar", "pulse"],
    "density": 2, "bones": bones, "clips": clips, "scale": 2.0, "bounds": (5, 4),
    "materials": [("crystal", sheet_mat("living_boss", {"*": 3}, glow=(3,), shade=0)),
            ("antler", sheet_mat("living_boss", {"*": 4})), ("leaf_cluster", sheet_mat("living_boss", {"*": 8})),
            ("moss", sheet_mat("living_boss", {"*": 1})), ("tusk", sheet_mat("living_boss", {"*": 6})),
            ("belly_roots", sheet_mat("living_boss", {"*": 2})), ("tail", sheet_mat("living_boss", {"*": 2})),
            ("neck", sheet_mat("living_boss", {"up": 1, "down": 7, "*": 0})),
            ("head", sheet_mat("living_boss", {"north": 5, "up": 1, "*": 0}, fit=(5,), glow=(5,), fit_faces=("north",))),
            ("jaw", sheet_mat("living_boss", {"down": 7, "*": 0})),
            ("leg_front_left_lower", _claw), ("leg_front_right_lower", _claw), ("leg_back_left_lower", _claw), ("leg_back_right_lower", _claw),
            ("leg_", sheet_mat("living_boss", {"*": 2})),
            ("*", sheet_mat("living_boss", {"up": 1, "down": 7, "*": 0}))],
}
