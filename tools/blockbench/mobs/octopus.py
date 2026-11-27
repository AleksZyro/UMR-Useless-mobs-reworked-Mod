"""Octopus: deep-blue octopus with a bulbous mantle and eight curling three-part arms.

Hitbox 1.50 x 1.40. Abilities: tentacle grab + squeeze, ink cloud, camouflage.
Arms are yaw-rotated copies of one arm pointing -Z, so they radiate evenly.
"""
from __future__ import annotations

import math

from umr_mob import Bone, box, clip, cycle, death_topple, hurt_flinch, kf, shaded, wave

BLUE = ["#08132e", "#102552", "#1b3c80", "#2c5cb3", "#4f86dc"]
SPOT = ["#7fd7ff", "#d6f6ff"]
SUCKER = "#e9d7e4"
EYE = ["#f3e7a2", "#090b10"]
ARMS = 8


def bones() -> list[Bone]:
    b = [Bone("root", None, (0, 0, 0)),
         Bone("body", "root", (0, 5, 0), cubes=[box(-4, 3, -4, 8, 5, 8)]),
         Bone("mantle", "body", (0, 8, 1), rotation=(-12, 0, 0),
              cubes=[box(-4.5, 8, -3.5, 9, 8, 9), box(-3.5, 16, -2.5, 7, 3, 7)])]
    for i in range(ARMS):
        yaw = 22.5 + i * 45
        b.append(Bone(f"arm_{i}", "body", (0, 4, 0), rotation=(0, yaw, 0), cubes=[box(-1, 2, -9, 2, 2, 6)]))
        b.append(Bone(f"arm_{i}_mid", f"arm_{i}", (0, 3, -9), rotation=(-12, 0, 0), cubes=[box(-1, 2, -13, 2, 1, 4)]))
        b.append(Bone(f"arm_{i}_tip", f"arm_{i}_mid", (0, 3, -13), rotation=(-35, 0, 0), cubes=[box(-0.5, 2, -16, 1, 1, 3)]))
    return b


def paint_mantle(p, cube, name):
    f = p.shade(cube, BLUE)
    for key in ("up", "north", "south", "east", "west"):
        p.speckle(f[key], [SPOT[0], SPOT[1]], every=3, seed=len(key))


def paint_body(p, cube, name):
    f = p.shade(cube, BLUE)
    for key in ("east", "west"):  # goat-like slit eyes on the sides
        r = f[key]
        cx = r[2] // 2 - 1
        p.fill((r[0] + cx, r[1] + 1, 3, 2), EYE[0])
        p.px(r, cx, 1, EYE[1]); p.px(r, cx + 1, 1, EYE[1]); p.px(r, cx + 2, 1, EYE[1])


def paint_arm(p, cube, name):
    f = p.shade(cube, BLUE)
    p.speckle(f["down"], [SUCKER], every=1)
    p.speckle(f["up"], [SPOT[0]], every=4, seed=1)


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
    "bones": bones, "clips": clips, "scale": 1.0, "bounds": (3, 2),
    "materials": [("mantle", paint_mantle), ("body", paint_body), ("arm_", paint_arm), ("*", shaded(BLUE))],
}
