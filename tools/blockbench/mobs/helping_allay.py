"""Helping Allay: small turquoise spirit with crystal wings, gold-violet chest gem and a light tail.

Hitbox 0.95 x 0.90. Support companion: reveal, shield, heal, bond, teleport actions.
"""
from __future__ import annotations

from umr_mob import sheet_mat

from umr_mob import Bone, box, clip, cycle, death_topple, faces, hurt_flinch, kf, mirror, wave

BODY = ["#0a3a44", "#126170", "#1f8e9c", "#3fc0c8", "#86ecee"]
WING = ["#9fe6ff", "#d9f7ff", "#ffffff"]
GEM = ["#5a1f8a", "#a24ee0", "#e8b4ff"]
GOLD = ["#8a6418", "#d9a838", "#ffe08a"]
EYE = "#d6ffff"


def bones() -> list[Bone]:
    core = [Bone("root", None, (0, 0, 0)),
            Bone("body", "root", (0, 8, 0), cubes=[box(-2, 5, -1.5, 4, 5, 3)]),
            Bone("head", "body", (0, 10, 0), cubes=[box(-2.5, 10, -2.5, 5, 5, 5)]),
            Bone("circlet", "head", (0, 14, 0), cubes=[box(-3, 14, -3, 6, 1, 6), box(-0.5, 15, -3.5, 1, 1, 1)]),
            Bone("tail", "body", (0, 5, 0), cubes=[box(-1.5, 3, -1, 3, 2, 2)]),
            Bone("tail_mid", "tail", (0, 3, 0), cubes=[box(-1, 1, -0.5, 2, 2, 1)]),
            Bone("tail_tip", "tail_mid", (0, 1, 0), cubes=[box(-0.5, -1, -0.5, 1, 2, 1)]),
            Bone("sparkles", "root", (0, 9, 0), cubes=[box(4, 12, 0, 1, 1, 1), box(-5, 8, 1, 1, 1, 1), box(1, 4, -4, 1, 1, 1),
                                                       box(-2, 13, 3, 1, 1, 1)])]
    left = [Bone("arm_left", "body", (2, 9.5, 0), rotation=(0, 0, -10), cubes=[box(2, 7, -0.5, 1, 3, 1)]),
            Bone("arm_left_lower", "arm_left", (2.5, 7, 0), cubes=[box(2, 5, -0.5, 1, 2, 1)]),
            Bone("wing_left", "body", (1, 9, 1.5), rotation=(0, -25, 0), cubes=[box(1, 6, 1.5, 0, 6, 7)]),
            Bone("wing_left_tip", "wing_left", (1, 9, 8.5), rotation=(0, -15, 0), cubes=[box(1, 8, 8.5, 0, 4, 3)]),
            Bone("wing_left_low", "body", (1, 7, 1.5), rotation=(0, -40, 0), cubes=[box(1, 3, 1.5, 0, 4, 5)])]
    return core + left + mirror(left)


def paint_body(p, cube, name):
    f = p.shade(cube, BODY)
    if name == "head":
        r = f["north"]
        p.fill(r, BODY[3])
        p.px(r, 1, 2, EYE, glow=True); p.px(r, r[2] - 2, 2, EYE, glow=True)
        p.px(r, 1, 3, BODY[0]); p.px(r, r[2] - 2, 3, BODY[0])
        for dx in range(r[2]):
            p.px(r, dx, 0, GOLD[1])  # circlet
    if name == "body":
        r = f["north"]
        p.px(r, 1, 1, GOLD[1]); p.px(r, 2, 1, GOLD[1])
        p.px(r, 1, 2, GEM[1], glow=True); p.px(r, 2, 2, GEM[2], glow=True)
        p.px(r, 1, 3, GOLD[0]); p.px(r, 2, 3, GOLD[0])
    if name == "tail":
        for r in f.values():
            p.fill(r, BODY[4], alpha=210)
        p.glow.paste((134, 236, 238, 255), (f["down"][0], f["down"][1], f["down"][0] + f["down"][2], f["down"][1] + f["down"][3]))


def paint_wing(p, cube, name):
    for key, r in faces(cube).items():
        if r[2] == 0 or r[3] == 0:
            continue
        for dy in range(r[3]):
            for dx in range(r[2]):
                edge = dx == 0 or dy == 0 or dx == r[2] - 1 or dy == r[3] - 1
                p.px(r, dx, dy, WING[2] if edge else WING[0], alpha=255 if edge else 170)
        for dx in range(1, r[2] - 1, 2):
            p.px(r, dx, r[3] // 2, WING[1], glow=True)


def clips() -> dict:
    def flutter(period: float, amp: float) -> dict:
        out = {}
        for side, s in (("left", 1), ("right", -1)):
            out[f"wing_{side}"] = {"rotation": cycle(period, 8, lambda ph, s=s: [0, -s * (25 + amp * wave(ph)), 0])}
            out[f"wing_{side}_low"] = {"rotation": cycle(period, 8, lambda ph, s=s: [0, -s * (40 + amp * wave(ph, 0.15)), 0])}
        out["root"] = {"position": cycle(period * 4, 8, lambda ph: [0, 1.0 * wave(ph), 0])}
        out["tail"] = {"rotation": cycle(period * 2, 8, lambda ph: [10 * wave(ph), 0, 6 * wave(ph, 0.25)])}
        out["tail_mid"] = {"rotation": cycle(period * 2, 8, lambda ph: [14 * wave(ph, 0.15), 0, 8 * wave(ph, 0.4)])}
        out["tail_tip"] = {"rotation": cycle(period * 2, 8, lambda ph: [18 * wave(ph, 0.3), 0, 10 * wave(ph, 0.55)])}
        for side, s in (("left", 1), ("right", -1)):
            out[f"wing_{side}_tip"] = {"rotation": cycle(period, 8, lambda ph, s=s: [0, -s * (15 + amp * 0.6 * wave(ph, 0.2)), 0])}
        out["sparkles"] = {"rotation": cycle(4.8, 12, lambda ph: [0, ph * 360, 0]),
                           "scale": cycle(period * 2, 6, lambda ph: [1 + 0.15 * wave(ph)] * 3)}
        out["head"] = {"rotation": cycle(period * 6, 8, lambda ph: [4 * wave(ph, 0.3), 10 * wave(ph), 4 * wave(ph, 0.6)])}
        return out

    idle = flutter(0.4, 20)
    idle["arm_left"] = {"rotation": cycle(1.6, 6, lambda ph: [6 * wave(ph), 0, -10])}
    idle["arm_right"] = {"rotation": cycle(1.6, 6, lambda ph: [-6 * wave(ph), 0, 10])}
    fly = flutter(0.25, 30)
    fly["body"] = {"rotation": cycle(0.25, 4, lambda ph: [15, 0, 0])}
    arms_up = lambda t: {"arm_left": {"rotation": kf({0: [0, 0, -10], t * 0.3: [-160, 0, -20], t * 0.8: [-160, 0, -25], t: [0, 0, -10]})},
                         "arm_right": {"rotation": kf({0: [0, 0, 10], t * 0.3: [-160, 0, 20], t * 0.8: [-160, 0, 25], t: [0, 0, 10]})}}
    reveal = arms_up(1.0)
    reveal["head"] = {"rotation": kf({0: [0, 0, 0], 0.3: [0, -40, 0], 0.6: [0, 40, 0], 1.0: [0, 0, 0]})}
    shield = {"arm_left": {"rotation": kf({0: [0, 0, -10], 0.25: [-90, 0, -70], 0.8: [-90, 0, -75], 1.0: [0, 0, -10]})},
              "arm_right": {"rotation": kf({0: [0, 0, 10], 0.25: [-90, 0, 70], 0.8: [-90, 0, 75], 1.0: [0, 0, 10]})},
              "wing_left": {"rotation": kf({0: [0, -25, 0], 0.25: [0, -80, 0], 0.8: [0, -85, 0], 1.0: [0, -25, 0]})},
              "wing_right": {"rotation": kf({0: [0, 25, 0], 0.25: [0, 80, 0], 0.8: [0, 85, 0], 1.0: [0, 25, 0]})}}
    heal = arms_up(1.2)
    heal["root"] = {"position": kf({0: [0, 0, 0], 0.4: [0, 2, 0], 0.9: [0, 2, 0], 1.2: [0, 0, 0]})}
    heal["sparkles"] = {"scale": kf({0: [1, 1, 1], 0.4: [1.8, 1.8, 1.8], 0.9: [2.2, 2.2, 2.2], 1.2: [1, 1, 1]}),
                        "rotation": kf({0: [0, 0, 0], 1.2: [0, 720, 0]})}
    heal["head"] = {"rotation": kf({0: [0, 0, 0], 0.4: [-25, 0, 0], 0.9: [-25, 0, 0], 1.2: [0, 0, 0]})}
    bond = {"body": {"rotation": kf({0: [0, 0, 0], 0.5: [0, 360, 0], 0.8: [0, 360, 0]})},
            "root": {"position": kf({0: [0, 0, 0], 0.4: [0, 1.5, 0], 0.8: [0, 0, 0]})}}
    teleport = {"root": {"scale": kf({0: [1, 1, 1], 0.2: [0.3, 1.6, 0.3], 0.35: [0.05, 2, 0.05], 0.5: [1, 1, 1]})}}
    return {"idle": clip(1.6, idle, loop=True), "walk": clip(1.0, fly, loop=True),
            "attack": clip(1.0, reveal), "reveal": clip(1.0, reveal), "shield": clip(1.0, shield), "heal": clip(1.2, heal),
            "bond": clip(0.8, bond), "teleport": clip(0.5, teleport),
            "hurt": hurt_flinch("body", 12), "death": death_topple("root", lift=3, roll=90, length=1.0)}


SPEC = {
    "face_density": {'head:north': 9, 'body:north': 9},  # whole study tile, crisp 1:1 on the face (no squashed blur)
    "name": "Helping Allay", "name_de": "Helfender Allay", "faction": "Living",
    "summary": "Treuer Begleitgeist mit Kristallflügeln: deckt Gefahren auf, schirmt ab, heilt und teleportiert zum Besitzer zurück.",
    "abilities": ["Gefahren aufdecken (Leuchten)", "Schutzschild", "Heilung", "Bindung an Besitzer", "Rück-Teleport"],
    "sounds": ["helping_allay/reveal", "helping_allay/shield", "helping_allay/heal", "helping_allay/return"],
    "triggers": ["reveal", "shield", "heal", "bond", "teleport"],
    "density": 2, "bones": bones, "clips": clips, "clips_absolute": True, "scale": 1.0, "bounds": (1.5, 1.5),
    "materials": [("head", sheet_mat("helping_allay", {"north": 3, "up": 6, "*": 0}, fit=(3,), glow=(3,), fit_faces=("north",))),
            ("body", sheet_mat("helping_allay", {"north": 8, "*": 0}, fit=(8,), glow=(8,), fit_faces=("north",))),
            ("circlet", sheet_mat("helping_allay", {"*": 2}, glow=(2,))), ("sparkles", sheet_mat("helping_allay", {"*": 7}, glow=(7,))),
            ("tail", sheet_mat("helping_allay", {"*": 4}, glow=(4,))), ("arm_", sheet_mat("helping_allay", {"*": 5})),
            ("wing_", sheet_mat("helping_allay", {"*": 1}, glow=(1,), shade=0)), ("*", sheet_mat("helping_allay", {"*": 0}))],
}
