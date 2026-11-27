"""Living Warden (living_boss): bark colossus with moss, branching antlers and glowing green crystals.

Hitbox 3.70 x 2.95, rendered at 2x. Attacks: root wave (front stomp), ground rupture
(rear up + slam), root cage (roar), heart/root pulse, calling root spirits.
"""
from __future__ import annotations

from umr_mob import (Bone, box, breathe, clip, cycle, death_topple, hurt_flinch, kf, mirror, quad_walk, wave)

BARK = ["#140c07", "#2e1d10", "#4d321c", "#71502e", "#986f45"]
MOSS = ["#2f4a14", "#4f7a22", "#7fae38", "#b4dc62"]
CRYSTAL = ["#2f9e2a", "#6bff5a", "#d4ffc8"]
STONE = ["#2a2a2e", "#46464c", "#6a6a72"]


def bones() -> list[Bone]:
    b = [Bone("root", None, (0, 0, 0)),
         Bone("body", "root", (0, 16, 0), cubes=[box(-7, 11, -11, 14, 12, 22), box(-6, 23, -9, 12, 3, 12)]),
         Bone("crystal_back", "body", (0, 26, -3), cubes=[box(-1, 26, -5, 2, 4, 2), box(-1, 26, 1, 2, 3, 2), box(-1, 26, 6, 2, 2, 2)]),
         Bone("head", "body", (0, 18, -11), cubes=[box(-5, 12, -20, 10, 10, 9)]),
         Bone("jaw", "head", (0, 14, -12), cubes=[box(-4, 10, -20, 8, 3, 8)]),
         Bone("crystal_face", "head", (0, 18, -20), cubes=[box(-1, 17, -21, 2, 3, 1)]),
         Bone("antler_left", "head", (4, 22, -15), rotation=(0, 0, -20),
              cubes=[box(3.5, 22, -15.5, 1, 6, 1), box(4.5, 26, -15.5, 3, 1, 1), box(6.5, 27, -15.5, 1, 3, 1),
                     box(2.5, 27, -15.5, 1, 3, 1)]),
         Bone("crystal_antler_left", "antler_left", (7, 30, -15), cubes=[box(6.5, 30, -15.5, 1, 2, 1)])]
    legs = []
    for z, label in ((-7, "front"), (7, "back")):
        upper = f"leg_{label}_left"
        legs.append(Bone(upper, "body", (5, 13, z), cubes=[box(3, 6, z - 3, 6, 8, 6)]))
        legs.append(Bone(f"{upper}_lower", upper, (6, 6, z), cubes=[box(3, 0, z - 3, 6, 6, 6)]))
        legs.append(Bone(f"crystal_{label}_left", upper, (9, 10, z), cubes=[box(9, 9, z - 1, 1, 2, 2)]))
    return b + legs + mirror(b + legs)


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
    for c in ("crystal_back", "crystal_face"):
        idle[c] = {"scale": cycle(2.0, 6, lambda ph: [1 + 0.08 * wave(ph)] * 3)}
    walk = quad_walk(1.6, swing=18, knee=16, bob=0.8)
    walk["head"] = {"rotation": cycle(1.6, 8, lambda ph: [4 * wave(ph, 0.25), 0, 3 * wave(ph)])}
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
    return {"idle": clip(4.0, idle, loop=True), "walk": clip(1.6, walk, loop=True), "attack": clip(0.8, bite),
            "root_wave": clip(1.4, stomp), "rupture": clip(1.7, rupture), "root_cage": clip(1.5, roar),
            "roar": clip(1.5, roar), "pulse": clip(0.8, pulse),
            "hurt": hurt_flinch("body", 4), "death": death_topple("root", lift=8, roll=90, length=1.0)}


SPEC = {
    "name": "Living Warden", "name_de": "Lebendiger Wächter", "faction": "Living", "boss": True,
    "summary": "Waldkoloss aus Borke und Moos mit Geweihkrone und grünen Kristallen: Wurzelwelle, Erdbruch, Wurzelkäfig und Herzpuls.",
    "abilities": ["Wurzelwelle (Stampfen)", "Erdbruch (Aufbäumen und Aufschlag)", "Wurzelkäfig (Brüllen)",
                  "Herz- und Wurzelpuls", "Ruft Wurzelgeister und lebende Schwärme"],
    "sounds": [], "triggers": ["root_wave", "rupture", "root_cage", "roar", "pulse"],
    "bones": bones, "clips": clips, "scale": 2.0, "bounds": (5, 4),
    "materials": [("crystal", paint_crystal), ("antler", paint_antler), ("*", paint_bark)],
}
