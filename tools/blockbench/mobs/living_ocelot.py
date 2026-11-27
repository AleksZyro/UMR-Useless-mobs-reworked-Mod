"""Living Ocelot: slim golden cat with black rosettes, long ringed tail.

Hitbox 1.45 x 0.90. Hostile hunter: scratch attack and a pounce bite.
"""
from __future__ import annotations

from umr_mob import (Bone, box, clip, cycle, death_topple, hurt_flinch, kf, mirror, quad_walk, shaded, wave)

GOLD = ["#5a3a0c", "#9a6414", "#d39a26", "#ecbd4a", "#f8dc86"]
BELLY = "#f6ebcf"
SPOT = "#1c140c"
EYE = ["#7fd34a", "#0b0d08"]


def bones() -> list[Bone]:
    b = [Bone("root", None, (0, 0, 0)),
         Bone("body", "root", (0, 10, 0), cubes=[box(-3, 7, -8, 6, 6, 16)]),
         Bone("head", "body", (0, 12, -8), cubes=[box(-3, 9, -13, 6, 6, 5)]),
         Bone("muzzle", "head", (0, 10, -13), cubes=[box(-1.5, 9, -15, 3, 2, 2)]),
         Bone("ear_left", "head", (2, 15, -11), cubes=[box(1, 15, -12, 2, 2, 1)]),
         Bone("tail", "body", (0, 12, 8), rotation=(-25, 0, 0), cubes=[box(-1, 11, 8, 2, 2, 6)]),
         Bone("tail_2", "tail", (0, 12, 14), rotation=(25, 0, 0), cubes=[box(-1, 11, 14, 2, 2, 6)]),
         Bone("tail_3", "tail_2", (0, 12, 20), rotation=(15, 0, 0), cubes=[box(-0.5, 11.5, 20, 1, 1, 5)])]
    legs = []
    for z, label in ((-6, "front"), (6, "back")):
        upper = f"leg_{label}_left"
        legs.append(Bone(upper, "body", (2, 8, z), cubes=[box(1, 4, z - 1, 2, 4, 2)]))
        legs.append(Bone(f"{upper}_lower", upper, (2, 4, z), cubes=[box(1, 0, z - 1, 2, 4, 2)]))
    return b + legs + mirror(b + legs)


def paint_coat(p, cube, name):
    f = p.shade(cube, GOLD)
    p.fill(f["down"], BELLY)
    for key in ("up", "east", "west"):  # open rosettes: ring of 3 dark pixels around a gold centre
        r = f[key]
        for cy in range(1, r[3] - 1, 3):
            for cx in range(1 + (cy // 3) % 2 * 2, r[2] - 1, 4):
                for dx, dy in ((-1, 0), (1, 0), (0, -1)):
                    p.px(r, cx + dx, cy + dy, SPOT)
    if name.startswith("tail"):
        for key in ("north", "south", "east", "west", "up", "down"):
            p.stripes(f[key], SPOT, every=3, vertical=True)


def paint_head(p, cube, name):
    f = p.shade(cube, GOLD)
    if name == "head":
        r = f["north"]
        for ex in (1, r[2] - 2):
            p.px(r, ex, 2, EYE[0], glow=True)
            p.px(r, ex, 3, EYE[1])
        p.px(r, r[2] // 2 - 1, 0, SPOT); p.px(r, r[2] // 2, 0, SPOT)  # forehead stripe
    if name == "muzzle":
        p.fill(f["north"], BELLY)
        p.px(f["north"], 1, 0, "#e88a9a")
    if name.startswith("ear"):
        p.fill(f["north"], SPOT)


def paint_leg(p, cube, name):
    f = p.shade(cube, GOLD)
    p.speckle(f["east"], [SPOT], every=2)
    p.speckle(f["west"], [SPOT], every=2, seed=1)
    if name.endswith("_lower"):
        p.fill(f["down"], BELLY)


def clips() -> dict:
    tail_idle = lambda amp, off: {"rotation": cycle(2.4, 8, lambda ph: [0, amp * wave(ph, off), 0])}
    idle = {"tail": tail_idle(14, 0), "tail_2": tail_idle(18, 0.15), "tail_3": tail_idle(22, 0.3),
            "head": {"rotation": cycle(3.6, 8, lambda ph: [0, 12 * wave(ph), 0])},
            "ear_left": {"rotation": kf({0: [0, 0, 0], 1.6: [0, 0, 0], 1.7: [0, 0, -25], 1.9: [0, 0, 0], 3.6: [0, 0, 0]})}}
    idle["head"] = {"rotation": cycle(2.4, 8, lambda ph: [0, 10 * wave(ph), 0])}
    walk = quad_walk(0.6, swing=30, knee=24, bob=0.3)
    walk.update({"tail": tail_idle(10, 0), "tail_2": tail_idle(12, 0.2)})
    for k in ("tail", "tail_2"):
        walk[k] = {"rotation": cycle(0.6, 8, lambda ph, k=k: [0, 10 * wave(ph, 0.2 if k == "tail_2" else 0), 0])}
    scratch = {"leg_front_left": {"rotation": kf({0: [0, 0, 0], 0.12: [-70, 0, 0], 0.22: [20, 0, 0], 0.4: [0, 0, 0]})},
               "body": {"rotation": kf({0: [0, 0, 0], 0.12: [-10, 0, 0], 0.4: [0, 0, 0]})},
               "head": {"rotation": kf({0: [0, 0, 0], 0.12: [10, 0, 0], 0.4: [0, 0, 0]})}}
    pounce = {"body": {"rotation": kf({0: [0, 0, 0], 0.25: [8, 0, 0], 0.45: [-25, 0, 0], 0.7: [12, 0, 0], 1.0: [0, 0, 0]}),
                       "position": kf({0: [0, 0, 0], 0.25: [0, -2, 1], 0.45: [0, 4, -5], 0.7: [0, 0, -6], 1.0: [0, 0, 0]})},
              "head": {"rotation": kf({0: [0, 0, 0], 0.45: [15, 0, 0], 0.7: [-10, 0, 0], 1.0: [0, 0, 0]})}}
    for side in ("left", "right"):
        pounce[f"leg_front_{side}"] = {"rotation": kf({0: [0, 0, 0], 0.25: [20, 0, 0], 0.45: [-75, 0, 0], 0.7: [-20, 0, 0], 1.0: [0, 0, 0]})}
        pounce[f"leg_back_{side}"] = {"rotation": kf({0: [0, 0, 0], 0.25: [-25, 0, 0], 0.45: [55, 0, 0], 0.7: [10, 0, 0], 1.0: [0, 0, 0]})}
    return {"idle": clip(2.4, idle, loop=True), "walk": clip(0.6, walk, loop=True), "attack": clip(0.4, scratch),
            "pounce": clip(1.0, pounce), "hurt": hurt_flinch("body", 10),
            "death": death_topple("root", lift=3, roll=90, length=1.0)}


SPEC = {
    "name": "Living Ocelot", "name_de": "Lebendiger Ozelot", "faction": "Living",
    "summary": "Goldener Jäger mit offenen Rosetten: schleicht, kratzt und springt Beute mit einem Biss an.",
    "abilities": ["Prankenkratzer", "Sprungbiss (Pounce)", "Geschmeidiges Schleichen"],
    "sounds": [], "triggers": ["pounce"],
    "bones": bones, "clips": clips, "scale": 1.0, "bounds": (2, 1.5),
    "materials": [("head", paint_head), ("muzzle", paint_head), ("ear_", paint_head), ("leg_", paint_leg),
                  ("*", paint_coat)],
}
