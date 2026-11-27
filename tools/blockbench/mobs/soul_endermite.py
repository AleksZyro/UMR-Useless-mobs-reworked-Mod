"""Soul Endermite: tiny glossy black mite with crimson-rimmed plates, glowing soul spots and jointed legs.

Hitbox 0.40 x 0.30. Clip contract (SoulEndermite): idle, move, attack, hurt, death.
Anatomy pass: head with mandibles and two antennae, five tapering carapace segments (each a bone so
the body ripples), three pairs of two-part legs on the front segments, glowing spots on the back.
Faces -Z; model left = +X.
"""
from __future__ import annotations

from umr_mob import SHEET_TWEAKS, Bone, box, clip, cycle, death_topple, hurt_flinch, kf, mirror, sheet_mat, wave

SHEET_TWEAKS["soul_endermite"] = {"autocontrast": 4.0}  # glossy black study
LEGS = (("front", "seg1", -2.5, 30), ("mid", "seg2", -0.5, 0), ("back", "seg3", 1.5, -30))


def bones() -> list[Bone]:
    core = [
        Bone("root", None, (0, 0, 0)),
        Bone("seg1", "root", (0, 1.5, -3), cubes=[box(-2, 0.5, -3.5, 4, 2, 2)]),
        Bone("head", "seg1", (0, 1.5, -3.5), cubes=[box(-1.5, 0.5, -5.5, 3, 2, 2)]),
        Bone("seg2", "seg1", (0, 1.5, -1.5), cubes=[box(-2.5, 0.5, -1.5, 5, 3, 2)]),
        Bone("seg3", "seg2", (0, 1.5, 0.5), cubes=[box(-2.5, 0.5, 0.5, 5, 3, 2)]),
        Bone("seg4", "seg3", (0, 1.5, 2.5), cubes=[box(-2, 0.5, 2.5, 4, 2, 2)]),
        Bone("seg5", "seg4", (0, 1.5, 4.5), cubes=[box(-1, 0.5, 4.5, 2, 1, 2)]),
    ]
    left = [Bone("antenna_left", "head", (1, 2.5, -5.5), rotation=(-30, -20, 0), cubes=[box(0.5, 2.5, -8.5, 1, 1, 3)]),
            Bone("mandible_left", "head", (1, 1, -5.5), rotation=(0, -15, 0), cubes=[box(0.5, 0.5, -6.5, 1, 1, 1)])]
    for leg, parent, z, yaw in LEGS:
        left += [Bone(f"leg_{leg}_left", parent, (2, 1.5, z), rotation=(0, yaw, -30), cubes=[box(2, 1, z - 0.5, 2, 1, 1)]),
                 Bone(f"leg_{leg}_left_lower", f"leg_{leg}_left", (4, 1.5, z), rotation=(0, 0, 60),
                      cubes=[box(4, 1, z - 0.5, 2, 1, 1)])]
    return core + left + mirror(left)


def clips() -> dict:
    segs = ("seg1", "seg2", "seg3", "seg4", "seg5")
    idle = {s: {"rotation": cycle(1.6, 6, lambda ph, i=i: [0, 3 * wave(ph, i * 0.15), 0])} for i, s in enumerate(segs)}
    idle["antenna_left"] = {"rotation": cycle(1.6, 12, lambda ph: [8 * wave(2 * ph), 6 * wave(2 * ph, 0.3), 0])}
    idle["antenna_right"] = {"rotation": cycle(1.6, 12, lambda ph: [8 * wave(2 * ph, 0.5), -6 * wave(2 * ph, 0.8), 0])}
    idle["mandible_left"] = {"rotation": cycle(1.6, 16, lambda ph: [0, -10 * max(0, wave(2 * ph)), 0])}
    idle["mandible_right"] = {"rotation": cycle(1.6, 16, lambda ph: [0, 10 * max(0, wave(2 * ph)), 0])}
    move = {s: {"rotation": cycle(0.4, 8, lambda ph, i=i: [0, 12 * wave(ph, i * 0.18), 0])} for i, s in enumerate(segs)}
    move["root"] = {"position": cycle(0.4, 8, lambda ph: [0, 0.15 * abs(wave(2 * ph)), 0])}
    move["antenna_left"] = {"rotation": cycle(0.4, 6, lambda ph: [10 + 6 * wave(ph), 0, 0])}
    move["antenna_right"] = {"rotation": cycle(0.4, 6, lambda ph: [10 + 6 * wave(ph, 0.5), 0, 0])}
    # Alternating tripod gait: front-left, mid-right, back-left swing together, then the other three.
    for leg, _, _, _ in LEGS:
        for side, s in (("left", 1), ("right", -1)):
            group = (leg == "mid") != (side == "left")
            off = 0.0 if group else 0.5
            move[f"leg_{leg}_{side}"] = {"rotation": cycle(0.4, 8, lambda ph, off=off, s=s: [0, s * 28 * wave(ph, off),
                                                                                                -s * 14 * max(0, wave(ph, off + 0.25))])}
            move[f"leg_{leg}_{side}_lower"] = {"rotation": cycle(0.4, 8, lambda ph, off=off, s=s: [0, 0, s * 12 * max(0, wave(ph, off + 0.25))])}
    attack = {"head": {"rotation": kf({0: [0, 0, 0], 0.1: [-25, 0, 0], 0.18: [18, 0, 0], 0.35: [0, 0, 0]})},
              "mandible_left": {"rotation": kf({0: [0, 0, 0], 0.1: [0, -35, 0], 0.18: [0, 10, 0], 0.35: [0, 0, 0]})},
              "mandible_right": {"rotation": kf({0: [0, 0, 0], 0.1: [0, 35, 0], 0.18: [0, -10, 0], 0.35: [0, 0, 0]})},
              "seg2": {"rotation": kf({0: [0, 0, 0], 0.1: [8, 0, 0], 0.18: [-6, 0, 0], 0.35: [0, 0, 0]})},
              "root": {"position": kf({0: [0, 0, 0], 0.1: [0, 0.3, 1], 0.18: [0, 0, -2], 0.35: [0, 0, 0]})}}
    death = death_topple("root", lift=2, roll=180, length=1.0)
    for leg, _, _, _ in LEGS:  # legs curl up when it flips
        death["bones"][f"leg_{leg}_left_lower"] = {"rotation": kf({0: [0, 0, 0], 0.6: [0, 0, 50], 1.0: [0, 0, 60]})}
        death["bones"][f"leg_{leg}_right_lower"] = {"rotation": kf({0: [0, 0, 0], 0.6: [0, 0, -50], 1.0: [0, 0, -60]})}
    return {"idle": clip(1.6, idle, loop=True), "move": clip(0.4, move, loop=True), "attack": clip(0.35, attack),
            "hurt": hurt_flinch("seg2", 15), "death": {**death, "loop": False}}  # removed after 20 ticks


SPEC = {
    "face_density": {'head:north': 14},  # whole study tile, crisp 1:1 on the face (no squashed blur)
    "name": "Soul Endermite", "name_de": "Seelen-Endermite", "faction": "Void",
    "summary": "Winzige Seelenmilbe: glänzende schwarze Panzersegmente mit purpurnen Rändern, glühende Seelenpunkte, sechs Gelenkbeine und schnappende Mandibeln.",
    "abilities": ["Schneller Mandibelbiss", "Glühende Seelenpunkte", "Schwärmt um Leerenkreaturen"],
    "sounds": [], "density": 2, "bones": bones, "clips": clips, "scale": 1.0, "bounds": (1, 1),
    "materials": [("head", sheet_mat("soul_endermite", {"north": 3, "*": 0}, fit=(3,), glow=(3,), fit_faces=("north",))),
                  ("antenna", sheet_mat("soul_endermite", {"*": 5})), ("mandible", sheet_mat("soul_endermite", {"*": 5})),
                  ("seg5", sheet_mat("soul_endermite", {"*": 8})), ("leg_", sheet_mat("soul_endermite", {"*": 4})),
                  ("seg2", sheet_mat("soul_endermite", {"up": 1, "down": 2, "*": 6}, glow=(1,))),
                  ("seg3", sheet_mat("soul_endermite", {"up": 7, "down": 2, "*": 6}, glow=(7,))),
                  ("*", sheet_mat("soul_endermite", {"up": 0, "down": 2, "*": 6}))],
}
