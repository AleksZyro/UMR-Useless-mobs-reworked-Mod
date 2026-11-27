"""Living Glow Squid: upright teal squid with glowing markings and arm tips.

Hitbox 1.45 x 1.80 (upright like the concept). Passive; light pulses as it swims.
"""
from __future__ import annotations

from umr_mob import sheet_mat

import math

from umr_mob import Bone, box, clip, cycle, death_topple, hurt_flinch, kf, shaded, wave

TEAL = ["#04161c", "#08303a", "#0f4f5c", "#18737f", "#2aa3ad"]
GLOW = ["#5ff6e6", "#c8fff6"]
EYE = "#03080a"
ARMS = 10


def bones() -> list[Bone]:
    y0 = 6  # lift so the long arms clear the ground
    b = [Bone("root", None, (0, 0, 0)),
         Bone("body", "root", (0, 12 + y0, 0), cubes=[box(-4, 10 + y0, -4, 8, 6, 8)]),
         Bone("mantle", "body", (0, 16 + y0, 0), cubes=[box(-4, 16 + y0, -4, 8, 8, 8), box(-3, 24 + y0, -3, 6, 4, 6)]),
         Bone("mantle_tip", "mantle", (0, 28 + y0, 0), cubes=[box(-2, 28 + y0, -2, 4, 2, 4)])]
    for i in range(ARMS):
        a = math.radians(i * 360 / ARMS)
        x, z = round(2.8 * math.sin(a), 1), round(-2.8 * math.cos(a), 1)
        long = i in (0, 5)
        splay = (-SPLAY * math.cos(a), 0, -SPLAY * math.sin(a))
        b.append(Bone(f"arm_{i}", "body", (x, 10 + y0, z), rotation=splay, cubes=[box(x - 1, 4 + y0, z - 1, 2, 6, 2)]))
        b.append(Bone(f"arm_{i}_tip", f"arm_{i}", (x, 4 + y0, z),
                      cubes=[box(x - 0.5, (-6 if long else 0) + y0, z - 0.5, 1, 10 if long else 4, 1)]))
    return b


SPLAY = 18

def paint_body(p, cube, name):
    f = p.shade(cube, TEAL)
    for key in ("north", "south", "east", "west"):
        r = f[key]
        if name == "body":
            p.eyes(r, [(r[2] // 2 - 1, 2)], EYE, glow=False, size=2)
            p.px(r, r[2] // 2 - 1, 2, GLOW[1], glow=True)
        else:  # glowing rings and dots up the mantle
            for dx in range(0, r[2], 2):
                p.px(r, dx, r[3] - 2, GLOW[0], glow=True)
            p.px(r, r[2] // 2, 2, GLOW[1], glow=True)


def paint_arm(p, cube, name):
    f = p.shade(cube, TEAL)
    if name.endswith("_tip"):
        for key in ("north", "south", "east", "west"):
            r = f[key]
            for dy in range(r[3] - 2, r[3]):
                p.px(r, 0, dy, GLOW[0], glow=True)
        p.fill(f["down"], GLOW[1])
        p.glow.paste(p.img.crop((f["down"][0], f["down"][1], f["down"][0] + f["down"][2], f["down"][1] + f["down"][3])),
                     (f["down"][0], f["down"][1]))


def clips() -> dict:
    def arms(period: float, amp: float, spread: float = 0) -> dict:
        out = {}
        for i in range(ARMS):
            a = math.radians(i * 360 / ARMS)
            fn = lambda ph, a=a, i=i: [amp * -math.cos(a) * wave(ph, i / ARMS) + spread * -math.cos(a),
                                       0, amp * math.sin(a) * wave(ph, i / ARMS) + spread * math.sin(a)]
            out[f"arm_{i}"] = {"rotation": cycle(period, 8, fn)}
            out[f"arm_{i}_tip"] = {"rotation": cycle(period, 8, lambda ph, a=a, i=i: [amp * 1.4 * -math.cos(a) * wave(ph, i / ARMS + 0.2), 0,
                                                                                     amp * 1.4 * math.sin(a) * wave(ph, i / ARMS + 0.2)])}
        return out

    idle = arms(3.0, 6)
    idle["mantle"] = {"rotation": cycle(3.0, 6, lambda ph: [3 * wave(ph), 0, 2 * wave(ph, 0.25)])}
    swim = arms(1.0, 10)
    for i in range(ARMS):  # pulse: arms open, then snap shut to push
        a = math.radians(i * 360 / ARMS)
        swim[f"arm_{i}"] = {"rotation": cycle(1.0, 8, lambda ph, a=a: [-math.cos(a) * (25 * max(0, wave(ph)) - 5), 0,
                                                                     math.sin(a) * (25 * max(0, wave(ph)) - 5)])}
    swim["body"] = {"position": cycle(1.0, 8, lambda ph: [0, 0.8 * wave(ph, 0.25), 0])}
    swim["mantle"] = {"scale": cycle(1.0, 8, lambda ph: [1 - 0.08 * wave(ph), 1 + 0.06 * wave(ph), 1 - 0.08 * wave(ph)])}
    flash = {"mantle": {"scale": kf({0: [1, 1, 1], 0.15: [1.1, 1.05, 1.1], 0.4: [1, 1, 1]})}}
    flash.update({f"arm_{i}": {"rotation": kf({0: [0, 0, 0], 0.15: [-30 * math.cos(math.radians(i * 36)), 0, 30 * math.sin(math.radians(i * 36))],
                                                0.4: [0, 0, 0]})} for i in range(ARMS)})
    return {"idle": clip(3.0, idle, loop=True), "walk": clip(1.0, swim, loop=True), "attack": clip(0.4, flash),
            "hurt": hurt_flinch("body", 10), "death": death_topple("root", lift=4, roll=90, length=1.0)}


def _glow_arm(p, cube, name):
    if name.endswith("_tip"):
        sheet_mat("living_glow_squid", {"down": 5, "*": 5}, glow=(5,))(p, cube, name)
    else:
        sheet_mat("living_glow_squid", {"down": 6, "*": 4})(p, cube, name)


SPEC = {
    "name": "Living Glow Squid", "name_de": "Lebendiger Leuchtkalmar", "faction": "Living",
    "summary": "Türkiser Leuchtkalmar; Ringe am Mantel und Armspitzen glühen im Dunkeln.",
    "abilities": ["Friedlich", "Leuchtet in dunklem Wasser", "Pulsierender Schwimmstoss"],
    "sounds": [],
    "density": 2, "bones": bones, "clips": clips, "scale": 1.0, "bounds": (2, 3),
    "materials": [("body", sheet_mat("living_glow_squid", {"east": 7, "west": 7, "*": 8}, fit=(7,), glow=(7,))),
            ("mantle_tip", sheet_mat("living_glow_squid", {"*": 3}, glow=(3,))),
            ("mantle", sheet_mat("living_glow_squid", {"up": 0, "*": 1}, glow=(1,))),
            ("arm_", _glow_arm)],
}
