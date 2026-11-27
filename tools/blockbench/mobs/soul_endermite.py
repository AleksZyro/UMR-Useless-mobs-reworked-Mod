"""Soul Endermite: tiny black-crimson mite with glowing soul spots and twitching legs.

Hitbox 0.40 x 0.30. Clip contract (SoulEndermite): idle, move, attack, hurt, death.
"""
from __future__ import annotations

from umr_mob import Bone, box, clip, cycle, death_topple, hurt_flinch, kf, mirror, wave

SHELL = ["#050206", "#1f0a16", "#4a1028", "#8a2346", "#ff9cbb"]
SOUL = ["#ff4f6d", "#ffc2cf"]


def bones() -> list[Bone]:
    b = [Bone("root", None, (0, 0, 0)),
         Bone("head", "root", (0, 2, -3), cubes=[box(-1.5, 0.5, -5, 3, 3, 2)]),
         Bone("seg1", "root", (0, 2, -3), cubes=[box(-2, 0, -3, 4, 3, 2)]),
         Bone("seg2", "seg1", (0, 2, -1), cubes=[box(-2.5, 0, -1, 5, 4, 3)]),
         Bone("seg3", "seg2", (0, 2, 2), cubes=[box(-2, 0, 2, 4, 3, 2)]),
         Bone("seg4", "seg3", (0, 2, 4), cubes=[box(-1, 0, 4, 2, 2, 2)]),
         Bone("leg_front_left", "seg1", (2, 1, -2), rotation=(0, 0, 25), cubes=[box(2, 0, -2.5, 2, 1, 1)]),
         Bone("leg_back_left", "seg2", (2.5, 1, 1), rotation=(0, 0, 25), cubes=[box(2.5, 0, 0.5, 2, 1, 1)])]
    return b + mirror(b)


def paint(p, cube, name):
    f = p.shade(cube, SHELL)
    for key in ("up", "east", "west"):
        r = f[key]
        if name.startswith("seg"):
            p.px(r, r[2] // 2, r[3] // 2, SOUL[0], glow=True)
            p.px(r, 0, r[3] // 2, SOUL[1], glow=True)
            for dx in range(r[2]):
                p.px(r, dx, 0, SHELL[4])  # bright plate edge
    if name == "head":
        r = f["north"]
        p.px(r, 0, 1, SOUL[1], glow=True); p.px(r, r[2] - 1, 1, SOUL[1], glow=True)


def clips() -> dict:
    segs = ("seg1", "seg2", "seg3", "seg4")
    idle = {s: {"rotation": cycle(1.6, 6, lambda ph, i=i: [0, 4 * wave(ph, i * 0.15), 0])} for i, s in enumerate(segs)}
    move = {s: {"rotation": cycle(0.4, 6, lambda ph, i=i: [0, 14 * wave(ph, i * 0.2), 0])} for i, s in enumerate(segs)}
    for leg, off in (("leg_front_left", 0), ("leg_back_right", 0), ("leg_front_right", 0.5), ("leg_back_left", 0.5)):
        s = 1 if "left" in leg else -1
        move[leg] = {"rotation": cycle(0.4, 6, lambda ph, off=off, s=s: [0, 25 * wave(ph, off), s * 10 * max(0, wave(ph, off))])}
    attack = {"head": {"rotation": kf({0: [0, 0, 0], 0.1: [-20, 0, 0], 0.2: [15, 0, 0], 0.35: [0, 0, 0]})},
              "root": {"position": kf({0: [0, 0, 0], 0.1: [0, 0, 1], 0.2: [0, 0, -2], 0.35: [0, 0, 0]})}}
    return {"idle": clip(1.6, idle, loop=True), "move": clip(0.4, move, loop=True), "attack": clip(0.35, attack),
            "hurt": hurt_flinch("seg2", 15), "death": death_topple("root", lift=2, roll=180, length=1.0)}


SPEC = {
    "name": "Soul Endermite", "name_de": "Seelen-Endermite", "faction": "Void",
    "summary": "Winzige Seelenmilbe: schwarzrote Panzersegmente mit glühenden Seelenpunkten, flinke Bisse.",
    "abilities": ["Schneller Biss", "Glühende Seelenpunkte", "Schwärmt um Leerenkreaturen"],
    "sounds": [], "bones": bones, "clips": clips, "scale": 1.0, "bounds": (1, 1),
    "materials": [("*", paint)],
}
