"""Living Axolotl: teal axolotl with purple gill fronds, dark spots and a finned tail.

Hitbox 1.60 x 0.65. Swims with a tail wave, crawls on land, bites prey.
"""
from __future__ import annotations

from umr_mob import (Bone, box, clip, cycle, death_topple, hurt_flinch, kf, mirror, quad_walk, shaded, wave)

TEAL = ["#0a2f3a", "#145465", "#21808f", "#38a7b2", "#68cfd2"]
BELLY = "#9fe0d6"
SPOT = "#0b1f2a"
GILL = ["#5a1f78", "#8c3bb5", "#c27ae6"]
EYE = "#06090c"


def bones() -> list[Bone]:
    b = [Bone("root", None, (0, 0, 0)),
         Bone("body", "root", (0, 4, 0), cubes=[box(-3, 2, -6, 6, 4, 12)]),
         Bone("head", "body", (0, 4, -6), cubes=[box(-4, 1.5, -11, 8, 5, 5)]),
         Bone("tail", "body", (0, 4, 6), cubes=[box(-2, 2.5, 6, 4, 3, 6), box(0, 5.5, 6, 0, 2, 6)]),
         Bone("tail_tip", "tail", (0, 4, 12), cubes=[box(-1, 3, 12, 2, 2, 6), box(0, 1, 12, 0, 6, 7)])]
    gills = []
    for i, (y, rz) in enumerate(((6.5, -35), (5, -5), (3.5, 25))):
        gills.append(Bone(f"gill_{i}_left", "head", (4, y, -7.5), rotation=(0, -20, rz), cubes=[box(4, y - 0.5, -8, 4, 1, 1)]))
    legs = []
    for z, label in ((-4, "front"), (4, "back")):
        legs.append(Bone(f"leg_{label}_left", "body", (3, 3, z), rotation=(0, 0, 30), cubes=[box(3, 0, z - 1, 2, 3, 2)]))
    return b + gills + legs + mirror(b + gills + legs)


def paint_body(p, cube, name):
    f = p.shade(cube, TEAL)
    p.fill(f["down"], BELLY)
    for key in ("up", "east", "west"):
        p.speckle(f[key], [SPOT], every=4, seed=len(name))
    if name == "head":
        for key, ex in (("east", 1), ("west", None)):
            r = f[key]
            p.px(r, ex if ex is not None else r[2] - 2, 1, EYE)
        r = f["north"]
        p.px(r, 2, r[3] - 2, EYE); p.px(r, r[2] - 3, r[3] - 2, EYE)  # eyes on the face corners
        for dx in range(2, r[2] - 2):
            p.px(r, dx, r[3] - 1, TEAL[1])  # smile line


def paint_fin(p, cube, name):
    f = p.shade(cube, TEAL)
    for key in ("east", "west"):
        r = f[key]
        if r[2] and r[3]:
            p.fill(r, TEAL[3], alpha=220)
            for dx in range(r[2]):
                p.px(r, dx, 0, TEAL[4])
    if name.startswith("tail"):
        p.speckle(f["up"], [SPOT], every=3)


def paint_gill(p, cube, name):
    f = p.shade(cube, GILL + [GILL[2]])
    for key in ("north", "south", "up"):
        r = f[key]
        for dx in range(0, r[2], 2):
            p.px(r, dx, 0, GILL[2])


def clips() -> dict:
    gill = lambda period, amp: {f"gill_{i}_{s}": {"rotation": cycle(period, 6, lambda ph, i=i, s=s: [0, 0, (1 if s == "left" else -1) * -amp * wave(ph, i * 0.15)])}
                                for i in range(3) for s in ("left", "right")}
    idle = gill(1.6, 10)
    idle["tail"] = {"rotation": cycle(3.0, 6, lambda ph: [0, 6 * wave(ph), 0])}
    idle["tail_tip"] = {"rotation": cycle(3.0, 6, lambda ph: [0, 8 * wave(ph, 0.2), 0])}
    walk = quad_walk(0.7, swing=32, knee=0, lowers=False, bob=0.2)
    walk.update(gill(0.7, 14))
    walk["body"]["rotation"] = cycle(0.7, 8, lambda ph: [0, 10 * wave(ph), 0])
    walk["tail"] = {"rotation": cycle(0.7, 8, lambda ph: [0, -18 * wave(ph, 0.15), 0])}
    walk["tail_tip"] = {"rotation": cycle(0.7, 8, lambda ph: [0, -26 * wave(ph, 0.3), 0])}
    walk["head"] = {"rotation": cycle(0.7, 8, lambda ph: [0, -8 * wave(ph), 0])}
    bite = {"body": {"position": kf({0: [0, 0, 0], 0.15: [0, 0, 1], 0.3: [0, 0, -3], 0.5: [0, 0, 0]})},
            "head": {"rotation": kf({0: [0, 0, 0], 0.15: [-15, 0, 0], 0.3: [10, 0, 0], 0.5: [0, 0, 0]})}}
    bite.update(gill(0.5, 25))
    return {"idle": clip(3.0, idle, loop=True), "walk": clip(0.7, walk, loop=True), "attack": clip(0.5, bite),
            "hurt": hurt_flinch("body", 12), "death": death_topple("root", lift=3, roll=180, length=1.0)}


SPEC = {
    "name": "Living Axolotl", "name_de": "Lebendiger Axolotl", "faction": "Living",
    "summary": "Türkiser Axolotl mit violetten Kiemen: jagt im Wasser mit Schwanzschlägen und schnappt nach Beute.",
    "abilities": ["Schnapp-Biss", "Schneller Schwanzschlag-Schwimmer", "Krabbelt an Land"],
    "sounds": [],
    "bones": bones, "clips": clips, "scale": 1.0, "bounds": (2, 1),
    "materials": [("gill_", paint_gill), ("tail", paint_fin), ("*", paint_body)],
}
