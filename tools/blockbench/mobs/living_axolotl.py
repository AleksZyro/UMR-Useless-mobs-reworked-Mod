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
    """Real axolotl: wide flat head, three feathery gill stalks per side, dorsal fin from mid-back
    around a laterally flattened tail, short splayed legs."""
    b = [Bone("root", None, (0, 0, 0)),
         Bone("body", "root", (0, 4, 0), cubes=[box(-3, 1.5, -7, 6, 4, 14), box(0, 5.5, -1, 0, 2, 8)]),
         Bone("head", "body", (0, 4, -7), cubes=[box(-4.5, 1, -12, 9, 5, 5)]),
         Bone("tail", "body", (0, 4, 7), cubes=[box(-2, 2, 7, 4, 3, 7), box(0, 5, 7, 0, 2, 7), box(0, 0, 9, 0, 2, 5)]),
         Bone("tail_tip", "tail", (0, 4, 14), cubes=[box(-1, 2.5, 14, 2, 2, 7), box(0, 0.5, 14, 0, 6, 8)])]
    gills = []
    for i, (y, rz) in enumerate(((5.5, -35), (4, -5), (2.5, 25))):
        gills.append(Bone(f"gill_{i}_left", "head", (4.5, y, -9), rotation=(0, -25, rz),
                          cubes=[box(4.5, y - 0.5, -9.5, 4, 1, 1), box(5, y + 0.5, -9, 3, 2, 0)]))
    legs = []
    for z, label in ((-5, "front"), (5, "back")):
        legs.append(Bone(f"leg_{label}_left", "body", (3, 3, z), rotation=(0, 0, 35),
                         cubes=[box(3, 0, z - 1, 2, 3, 2), box(3, 0, z - 1.5, 3, 0, 3)]))
    return b + gills + legs + mirror(b + gills + legs)


def _materials() -> list:
    from umr_mob import sheet_mat
    return [("gill_", sheet_mat("living_axolotl", {"*": 4}, shade=0.05)),
            ("head", sheet_mat("living_axolotl", {"north": 3, "down": 2, "*": 8}, fit=(3,), fit_faces=("north",))),
            ("tail", sheet_mat("living_axolotl", {"up": 6, "down": 2, "east": 5, "west": 5, "*": 6})),
            ("leg_", sheet_mat("living_axolotl", {"down": 7, "up": 7, "*": 1})),
            ("*", sheet_mat("living_axolotl", {"up": 0, "down": 2, "east": 1, "west": 1, "*": 1}))]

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
    "bones": bones, "clips": clips, "scale": 1.0, "bounds": (2, 1), "density": 2,
    "materials": _materials(),
}
