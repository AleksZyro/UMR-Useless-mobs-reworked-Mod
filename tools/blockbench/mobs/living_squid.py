"""Living Squid: deep-blue squid, mantle forward, eight arms and two club tentacles trailing.

Hitbox 2.60 x 1.30 (horizontal swimmer). Passive; swims with a mantle pulse and arm wave.
"""
from __future__ import annotations

import math

from umr_mob import Bone, box, clip, cycle, death_topple, hurt_flinch, kf, mirror, shaded, wave

BLUE = ["#0e2250", "#173a7d", "#2457ad", "#3b7fd6", "#6aa8f0"]
ARM = ["#0b1b42", "#13306a", "#1f4c98", "#2f6cc0", "#4f8ee0"]
MARK = "#b9e6ff"
EYE = ["#05070d", "#d9f4ff"]

ARMS = 8


def bones() -> list[Bone]:
    b = [Bone("root", None, (0, 0, 0)),
         Bone("body", "root", (0, 8, 0), cubes=[box(-4, 4, -3, 8, 7, 6)]),
         Bone("mantle", "body", (0, 8, -3), cubes=[box(-4, 4, -13, 8, 8, 10)]),
         Bone("mantle_tip", "mantle", (0, 8, -13), cubes=[box(-3, 5, -18, 6, 6, 5), box(-2, 6, -21, 4, 4, 3)]),
         Bone("fin_left", "mantle_tip", (3, 8, -16), cubes=[box(3, 8, -21, 5, 0, 7)])]
    # Arms in a ring behind the head, trailing towards +Z.
    for i in range(ARMS):
        a = math.radians(22.5 + i * 45)
        x, y = round(2.5 * math.cos(a), 1), round(7.5 + 2.2 * math.sin(a), 1)
        b.append(Bone(f"arm_{i}", "body", (x, y, 3), cubes=[box(x - 1, y - 1, 3, 2, 2, 6)]))
        b.append(Bone(f"arm_{i}_tip", f"arm_{i}", (x, y, 9), cubes=[box(x - 0.5, y - 0.5, 9, 1, 1, 6)]))
    b.append(Bone("tentacle_left", "body", (2.5, 6, 3), rotation=(0, 6, 0), cubes=[box(2, 5.5, 3, 1, 1, 12)]))
    b.append(Bone("tentacle_left_club", "tentacle_left", (2.5, 6, 15), cubes=[box(1.5, 5, 15, 2, 2, 4)]))
    return b + mirror(b)


def paint_mantle(p, cube, name):
    f = p.shade(cube, BLUE)
    up = f["up"]
    cx = up[2] // 2
    for dy in range(up[3]):  # dorsal stripe with short side branches every third row
        p.px(up, cx - 1, dy, MARK)
        p.px(up, cx, dy, MARK)
        if dy % 3 == 1:
            p.px(up, cx - 2, dy, MARK)
            p.px(up, cx + 1, dy, MARK)
    for key in ("east", "west"):  # lateral line
        r = f[key]
        for dx in range(r[2]):
            p.px(r, dx, 1, BLUE[4] if dx % 2 else BLUE[3])

def paint_head(p, cube, name):
    f = p.shade(cube, BLUE)
    for key in ("east", "west"):
        r = f[key]
        p.eyes(r, [(r[2] // 2 - 1, 2)], EYE[0], glow=False, size=2)
        p.px(r, r[2] // 2 - 1, 2, EYE[1])


def paint_arm(p, cube, name):
    f = p.shade(cube, ARM)
    p.speckle(f["down"], [MARK], every=2)
    if "club" in name:
        p.speckle(f["east"], [MARK], every=2, seed=1)
        p.speckle(f["west"], [MARK], every=2, seed=1)


def paint_fin(p, cube, name):
    from umr_mob import faces
    for key, r in faces(cube).items():
        p.fill(r, BLUE[3])
        for dx in range(r[2]):
            p.px(r, dx, 0, BLUE[4])


def arm_wave(i: int, amp: float, speed_offset: float):
    a = math.radians(22.5 + i * 45)
    return lambda ph: [amp * math.sin(a) * wave(ph, speed_offset + i / ARMS) * -1,
                       amp * math.cos(a) * wave(ph, speed_offset + i / ARMS), 0]


def clips() -> dict:
    def arms(period: float, amp: float) -> dict:
        out = {}
        for i in range(ARMS):
            out[f"arm_{i}"] = {"rotation": cycle(period, 8, arm_wave(i, amp, 0))}
            out[f"arm_{i}_tip"] = {"rotation": cycle(period, 8, arm_wave(i, amp * 1.3, 0.15))}
        for side, s in (("left", 1), ("right", -1)):
            out[f"tentacle_{side}"] = {"rotation": cycle(period, 8, lambda ph, s=s: [amp * 0.6 * wave(ph, 0.3), s * amp * 0.5 * wave(ph, 0.1), 0])}
            out[f"tentacle_{side}_club"] = {"rotation": cycle(period, 8, lambda ph: [amp * wave(ph, 0.45), 0, 0])}
        return out

    idle = arms(3.0, 8)
    idle["mantle"] = {"scale": cycle(3.0, 6, lambda ph: [1 + 0.02 * wave(ph), 1 + 0.03 * wave(ph), 1])}
    idle["fin_left"] = {"rotation": cycle(3.0, 6, lambda ph: [0, 0, -8 * wave(ph)])}
    idle["fin_right"] = {"rotation": cycle(3.0, 6, lambda ph: [0, 0, 8 * wave(ph)])}

    swim = arms(1.2, 18)
    swim["mantle"] = {"scale": cycle(1.2, 6, lambda ph: [1 - 0.08 * wave(ph), 1 - 0.08 * wave(ph), 1 + 0.06 * wave(ph)])}
    swim["fin_left"] = {"rotation": cycle(1.2, 6, lambda ph: [0, 0, -25 * wave(ph, 0.25)])}
    swim["fin_right"] = {"rotation": cycle(1.2, 6, lambda ph: [0, 0, 25 * wave(ph, 0.25)])}
    swim["body"] = {"position": cycle(1.2, 6, lambda ph: [0, 0.4 * wave(ph, 0.25), 0])}

    flare = {f"arm_{i}": {"rotation": kf({0: [0, 0, 0], 0.15: arm_wave(i, 35, 0)(0.25), 0.4: [0, 0, 0]})} for i in range(ARMS)}
    flare["tentacle_left"] = {"rotation": kf({0: [0, 0, 0], 0.15: [-20, 25, 0], 0.3: [10, -5, 0], 0.5: [0, 0, 0]})}
    flare["tentacle_right"] = {"rotation": kf({0: [0, 0, 0], 0.15: [-20, -25, 0], 0.3: [10, 5, 0], 0.5: [0, 0, 0]})}
    return {
        "idle": clip(3.0, idle, loop=True),
        "walk": clip(1.2, swim, loop=True),
        "attack": clip(0.5, flare),
        "hurt": hurt_flinch("body", 10),
        "death": death_topple("root", lift=16, roll=180, length=1.0),
    }


SPEC = {
    "name": "Living Squid", "name_de": "Lebendiger Tintenfisch", "faction": "Living",
    "summary": "Friedlicher Tiefseekalmar mit leuchtend hellen Rückenzeichen; schwimmt mit pulsierendem Mantel.",
    "abilities": ["Friedlich", "Schwimmt mit Rückstoss aus dem Mantel", "Flieht bei Treffern"],
    "sounds": [],
    "bones": bones, "clips": clips, "scale": 1.0, "bounds": (3, 2),
    "materials": [("mantle", paint_mantle), ("body", paint_head), ("fin_", paint_fin),
                  ("arm_", paint_arm), ("tentacle_", paint_arm), ("*", shaded(BLUE))],
}
