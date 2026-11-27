"""Octopus: deep-blue octopus with a bulbous mantle and eight curling three-part arms.

Hitbox 1.50 x 1.40. Abilities: tentacle grab + squeeze, ink cloud, camouflage.
Arms are yaw-rotated copies of one arm pointing -Z, so they radiate evenly.
"""
from __future__ import annotations

import math

from umr_mob import Bone, box, clip, cycle, death_topple, hurt_flinch, kf, mirror, shaded, wave

BLUE = ["#08132e", "#102552", "#1b3c80", "#2c5cb3", "#4f86dc"]
SPOT = ["#7fd7ff", "#d6f6ff"]
SUCKER = "#e9d7e4"
EYE = ["#f3e7a2", "#090b10"]
ARMS = 8


def bones() -> list[Bone]:
    b = [Bone("root", None, (0, 0, 0)),
         Bone("body", "root", (0, 6, 0), cubes=[box(-4.5, 2, -4.5, 9, 7, 9)]),
         Bone("eye_left", "body", (3.5, 9, -2), cubes=[box(3, 8, -3.5, 2, 3, 3)]),
         Bone("siphon", "body", (-4.5, 5, 1), rotation=(0, 0, 20), cubes=[box(-6, 4, 0, 2, 2, 3)]),
         Bone("mantle", "body", (0, 9, 2), rotation=(-28, 0, 0),
              cubes=[box(-5, 8, -3, 10, 8, 11), box(-4, 16, -2, 8, 5, 9), box(-2.5, 21, -0.5, 5, 3, 6)])]
    for i in range(ARMS):
        yaw = 22.5 + i * 45
        b.append(Bone(f"arm_{i}", "body", (0, 3, 0), rotation=(0, yaw, 0), cubes=[box(-1.5, 1, -11, 3, 2, 7)]))
        b.append(Bone(f"arm_{i}_mid", f"arm_{i}", (0, 2, -11), rotation=(-10, 0, 0), cubes=[box(-1, 1, -17, 2, 2, 6)]))
        b.append(Bone(f"arm_{i}_tip", f"arm_{i}_mid", (0, 2, -17), rotation=(-40, 0, 0), cubes=[box(-0.5, 1.5, -22, 1, 1, 5)]))
    return b + mirror([x for x in b if x.name == "eye_left"])


def _materials() -> list:
    from umr_mob import sheet_mat
    return [("mantle", sheet_mat("octopus", {"up": 0, "down": 2, "*": 1})),
            ("eye_", sheet_mat("octopus", {"east": 3, "west": 3, "*": 2}, fit=(3,))),
            ("siphon", sheet_mat("octopus", {"*": 7})),
            ("body", sheet_mat("octopus", {"up": 0, "down": 5, "*": 2})),
            ("arm_", sheet_mat("octopus", {"down": 5, "*": 4}, shade=0.12))]

def arm_curl(i: int, base: float, amp: float, phase_shift: float = 0.0):
    return lambda ph: [base + amp * wave(ph, i / ARMS + phase_shift), 0, 0]


def clips() -> dict:
    idle = {"mantle": {"scale": cycle(2.5, 6, lambda ph: [1 + 0.04 * wave(ph), 1 - 0.03 * wave(ph), 1 + 0.04 * wave(ph)])}}
    for i in range(ARMS):
        idle[f"arm_{i}_mid"] = {"rotation": cycle(2.5, 8, arm_curl(i, 0, 6))}
        idle[f"arm_{i}_tip"] = {"rotation": cycle(2.5, 8, arm_curl(i, 0, 12, 0.15))}
    crawl = {"body": {"position": cycle(0.9, 6, lambda ph: [0, 0.5 * abs(wave(ph)), 0])},
             "mantle": {"rotation": cycle(0.9, 6, lambda ph: [4 * wave(ph), 0, 3 * wave(ph, 0.25)])}}
    for i in range(ARMS):
        off = 0.5 * (i % 2)
        crawl[f"arm_{i}"] = {"rotation": cycle(0.9, 6, lambda ph, off=off: [-14 * max(0, wave(ph, off)), 8 * wave(ph, off), 0])}
        crawl[f"arm_{i}_tip"] = {"rotation": cycle(0.9, 6, arm_curl(i, -6, 14))}
    grab = {"body": {"rotation": kf({0: [0, 0, 0], 0.25: [-10, 0, 0], 0.5: [6, 0, 0], 0.8: [0, 0, 0]})}}
    for i in (3, 4):  # the two front arms (yaw 157.5 / 202.5 point towards -Z after rotation)
        grab[f"arm_{i}"] = {"rotation": kf({0: [0, 0, 0], 0.25: [-40, 0, 0], 0.5: [-10, 0, 0], 0.8: [0, 0, 0]})}
        grab[f"arm_{i}_tip"] = {"rotation": kf({0: [0, 0, 0], 0.25: [10, 0, 0], 0.5: [-60, 0, 0], 0.8: [0, 0, 0]})}
    for i in (0, 7):
        grab[f"arm_{i}"] = {"rotation": kf({0: [0, 0, 0], 0.25: [-40, 0, 0], 0.5: [-10, 0, 0], 0.8: [0, 0, 0]})}
        grab[f"arm_{i}_tip"] = {"rotation": kf({0: [0, 0, 0], 0.25: [10, 0, 0], 0.5: [-60, 0, 0], 0.8: [0, 0, 0]})}
    squeeze = {f"arm_{i}_mid": {"rotation": kf({0: [0, 0, 0], 0.3: [-45, 0, 0], 0.9: [-50, 0, 0], 1.2: [0, 0, 0]})} for i in range(ARMS)}
    squeeze.update({f"arm_{i}_tip": {"rotation": kf({0: [0, 0, 0], 0.3: [-60, 0, 0], 0.9: [-70, 0, 0], 1.2: [0, 0, 0]})} for i in range(ARMS)})
    squeeze["mantle"] = {"scale": kf({0: [1, 1, 1], 0.3: [0.9, 1.1, 0.9], 0.9: [0.92, 1.08, 0.92], 1.2: [1, 1, 1]})}
    ink = {"mantle": {"scale": kf({0: [1, 1, 1], 0.2: [1.15, 0.9, 1.15], 0.35: [0.85, 1.12, 0.85], 0.7: [1, 1, 1]}),
                      "rotation": kf({0: [0, 0, 0], 0.2: [12, 0, 0], 0.7: [0, 0, 0]})}}
    return {"idle": clip(2.5, idle, loop=True), "walk": clip(0.9, crawl, loop=True), "attack": clip(0.8, grab),
            "grab": clip(0.8, grab), "squeeze": clip(1.2, squeeze), "ink": clip(0.7, ink),
            "hurt": hurt_flinch("body", 10), "death": death_topple("root", lift=3, roll=90, length=1.0)}


SPEC = {
    "name": "Octopus", "name_de": "Oktopus", "faction": "Living",
    "summary": "Kluger Riffoktopus: packt mit den Vorderarmen zu, quetscht Beute, versprüht Tinte und tarnt sich.",
    "abilities": ["Fangarm-Griff", "Würgegriff (Squeeze)", "Tintenwolke", "Tarnung"],
    "sounds": ["octopus/ambient", "octopus/grab", "octopus/squeeze", "octopus/ink", "octopus/camouflage"],
    "triggers": ["grab", "squeeze", "ink"],
    "bones": bones, "clips": clips, "scale": 1.0, "bounds": (3, 2), "density": 2,
    "materials": _materials(),
}
