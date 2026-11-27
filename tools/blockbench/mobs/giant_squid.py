"""Giant Squid: abyssal crimson kraken on the Living Squid skeleton, rendered at 2.3x.

Hitbox 5.80 x 3.20. Hostile: telegraphs and performs a tentacle grab and an ink burst.
"""
from __future__ import annotations

from umr_mob import clip, kf, shaded
from mobs import living_squid as base

RED = ["#16040b", "#3d0d20", "#6e1a38", "#a83656", "#e07a8c"]
BELLY = ["#c98a92", "#e8c0c2"]
ARM = ["#12030a", "#330a1a", "#5c1430", "#8f2a48", "#c45a72"]
HOOK = "#e7d9c2"
EYE = ["#05070d", "#7ff3ff"]


def paint_mantle(p, cube, name):
    f = p.shade(cube, RED)
    p.fill(f["down"], BELLY[0])
    p.speckle(f["down"], [BELLY[1]], every=2)
    up = f["up"]
    for dy in range(0, up[3], 2):  # scarred ridges across the back
        for dx in range(1, up[2] - 1):
            if (dx + dy) % 5 == 0:
                p.px(up, dx, dy, RED[4])
    for key in ("east", "west"):
        r = f[key]
        for dx in range(0, r[2], 3):
            p.px(r, dx, r[3] // 2, RED[1])


def paint_head(p, cube, name):
    f = p.shade(cube, RED)
    p.fill(f["down"], BELLY[0])
    for key in ("east", "west"):
        r = f[key]
        p.eyes(r, [(r[2] // 2 - 1, 2)], EYE[0], glow=False, size=2)
        p.px(r, r[2] // 2 - 1, 2, EYE[1], glow=True)
        p.px(r, r[2] // 2, 3, EYE[1], glow=True)


def paint_arm(p, cube, name):
    f = p.shade(cube, ARM)
    p.fill(f["down"], BELLY[0])
    p.speckle(f["down"], [HOOK], every=1)
    if "club" in name:
        for key in ("east", "west", "down"):
            p.speckle(f[key], [HOOK], every=1, seed=2)


def clips() -> dict:
    c = base.clips()
    grab = {}
    for side, s in (("left", 1), ("right", -1)):
        grab[f"tentacle_{side}"] = {"rotation": kf({0: [0, 0, 0], 0.4: [-35, s * 40, 0], 0.7: [-50, s * 10, 0],
                                                   1.0: [20, -s * 15, 0], 1.4: [0, 0, 0]})}
        grab[f"tentacle_{side}_club"] = {"rotation": kf({0: [0, 0, 0], 0.4: [-30, 0, 0], 0.7: [40, 0, 0], 1.4: [0, 0, 0]})}
    grab["body"] = {"rotation": kf({0: [0, 0, 0], 0.4: [-8, 0, 0], 0.7: [6, 0, 0], 1.4: [0, 0, 0]})}
    ink = {"mantle": {"scale": kf({0: [1, 1, 1], 0.3: [1.12, 1.12, 0.92], 0.45: [0.88, 0.88, 1.08], 0.8: [1, 1, 1]})},
           "body": {"position": kf({0: [0, 0, 0], 0.45: [0, 0, -2], 0.8: [0, 0, 0]})}}
    for i in range(base.ARMS):
        ink[f"arm_{i}"] = {"rotation": kf({0: [0, 0, 0], 0.3: base.arm_wave(i, 30, 0)(0.25), 0.8: [0, 0, 0]})}
    c["grab"] = clip(1.4, grab)
    c["ink"] = clip(0.8, ink)
    return c


SPEC = {
    "name": "Giant Squid", "name_de": "Riesenkalmar", "faction": "Living", "boss": True,
    "summary": "Abyssischer Riesenkalmar der Walruinen: kündigt Angriffe an, packt mit Fangarmen zu und hüllt Gegner in Tinte.",
    "abilities": ["Fangarm-Griff mit Ankündigung", "Tintenstoss mit Blindheit", "Leuchtende Augen in der Tiefe"],
    "sounds": [], "triggers": ["grab", "ink"],
    "bones": base.bones, "clips": clips, "scale": 2.3, "bounds": (7, 4),
    "materials": [("mantle", paint_mantle), ("body", paint_head), ("fin_", shaded(RED)),
                  ("arm_", paint_arm), ("tentacle_", paint_arm), ("*", shaded(RED))],
}
