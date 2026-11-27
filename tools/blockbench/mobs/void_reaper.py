"""Void Reaper: floating hooded reaper on a tattered robe, violet eyes, void scythe.

Hitbox 0.70 x 2.00. Keeps the entity's clip contract: idle, float_walk, cleave, rift_cast,
death_mark, snare, siphon, shadow_step, hurt, death (VoidReaperEntity, existing renderer).
"""
from __future__ import annotations

from umr_mob import Bone, box, clip, cycle, faces, kf, mirror, wave

ROBE = ["#05040a", "#0f0b1c", "#1d1533", "#2f2352", "#4a3a7a"]
TRIM = ["#1c5c63", "#2fa3a8", "#6ff1ea"]
BONE = ["#6b6478", "#a59cb8", "#d9d2ea"]
EYE = ["#c86bff", "#f4d9ff"]
BLADE = ["#1a1030", "#5b3fa6", "#b68cff", "#efe0ff"]
HOVER = 3


def bones() -> list[Bone]:
    y = HOVER
    b = [Bone("root", None, (0, 0, 0)),
         Bone("body", "root", (0, 14 + y, 0), cubes=[box(-4, 13 + y, -2.5, 8, 11, 5)]),
         Bone("robe", "body", (0, 14 + y, 0), cubes=[box(-5, 5 + y, -3, 10, 9, 6)]),
         Bone("robe_tatters", "robe", (0, 5 + y, 0), cubes=[box(-4, 0 + y, -2, 8, 5, 4)]),
         Bone("head", "body", (0, 24 + y, 0), cubes=[box(-4, 24 + y, -4, 8, 8, 8), box(-4, 31 + y, -5, 8, 1, 1)]),
         Bone("arm_left", "body", (5, 23 + y, 0), rotation=(-10, 0, -5), cubes=[box(4, 15 + y, -1, 2, 8, 2)]),
         Bone("arm_left_lower", "arm_left", (5, 15 + y, 0), cubes=[box(4.5, 9 + y, -0.5, 1, 6, 1)]),
         Bone("scythe", "arm_right_lower", (-5, 9 + y, -1),
              cubes=[box(-5.5, -2 + y, -1.5, 1, 26, 1), box(-5.5, 22 + y, -11.5, 1, 2, 10), box(-5.5, 20 + y, -12.5, 1, 2, 2)])]
    right = [Bone("arm_right", "body", (-5, 23 + y, 0), rotation=(-25, 0, 5), cubes=[box(-6, 15 + y, -1, 2, 8, 2)]),
             Bone("arm_right_lower", "arm_right", (-5, 15 + y, 0), cubes=[box(-5.5, 9 + y, -0.5, 1, 6, 1)])]
    left_arms = [x for x in b if x.name.startswith("arm_left")]
    return [x for x in b if not x.name.startswith("arm_left")] + left_arms + right


def paint_robe(p, cube, name):
    f = p.shade(cube, ROBE)
    for key in ("north", "south", "east", "west"):
        r = f[key]
        if name == "robe_tatters":
            for dx in range(r[2]):  # torn hem: every other column cut short
                for dy in range(r[3] - (2 if dx % 2 else 0), r[3]):
                    p.img.putpixel((r[0] + dx, r[1] + dy), (0, 0, 0, 0))
        if name in ("robe", "body"):
            for dy in range(r[3]):
                p.px(r, 0, dy, TRIM[1])
            if key == "north":
                for dy in range(1, r[3], 3):
                    p.px(r, r[2] // 2, dy, TRIM[2], glow=True)


def paint_head(p, cube, name):
    f = p.shade(cube, ROBE)
    r = f["north"]
    if r[3] > 2:
        p.fill((r[0] + 1, r[1] + 2, r[2] - 2, r[3] - 3), "#000000")  # empty hood
        for ex in (2, r[2] - 3):
            p.px(r, ex, 4, EYE[0], glow=True)
        p.px(r, 2, 3, EYE[1], glow=True); p.px(r, r[2] - 3, 3, EYE[1], glow=True)
    for key in ("east", "west", "up"):
        p.speckle(f[key], [ROBE[3]], every=3)


def paint_bone(p, cube, name):
    p.shade(cube, [BONE[0], BONE[0], BONE[1], BONE[2], BONE[2]])


def paint_scythe(p, cube, name):
    size = cube["size"]
    if size[1] == 26:
        f = p.shade(cube, ROBE)
        for r in f.values():
            p.stripes(r, TRIM[0], every=4, vertical=False)
    else:
        f = p.shade(cube, BLADE)
        for key in ("east", "west"):
            r = f[key]
            for dx in range(r[2]):
                p.px(r, dx, r[3] - 1, BLADE[3], glow=True)


def clips() -> dict:
    float_bob = {"root": {"position": cycle(3.0, 8, lambda ph: [0, 1.2 * wave(ph), 0])},
                 "robe": {"rotation": cycle(3.0, 8, lambda ph: [4 * wave(ph, 0.2), 0, 2 * wave(ph, 0.4)])},
                 "robe_tatters": {"rotation": cycle(1.5, 8, lambda ph: [8 * wave(ph, 0.3), 0, 4 * wave(ph)])}}
    idle = dict(float_bob)
    idle["head"] = {"rotation": cycle(4.0, 8, lambda ph: [0, 15 * wave(ph), 0])}
    walk = {"root": {"position": cycle(1.2, 8, lambda ph: [0, 1.0 * wave(ph), 0])},
            "body": {"rotation": cycle(1.2, 8, lambda ph: [14, 0, 2 * wave(ph)])},
            "robe": {"rotation": cycle(1.2, 8, lambda ph: [-20, 0, 4 * wave(ph)])},
            "robe_tatters": {"rotation": cycle(0.6, 8, lambda ph: [-25 + 10 * wave(ph), 0, 0])}}
    cleave = {"arm_right": {"rotation": kf({0: [-25, 0, 5], 0.35: [-170, 0, 30], 0.55: [-40, 0, -20], 0.9: [-25, 0, 5]})},
              "body": {"rotation": kf({0: [0, 0, 0], 0.35: [-10, 30, 0], 0.55: [15, -35, 0], 0.9: [0, 0, 0]})}}
    rift = {"arm_left": {"rotation": kf({0: [-10, 0, -5], 0.4: [-95, 0, -15], 1.0: [-100, 0, -20], 1.2: [-10, 0, -5]})},
            "arm_right": {"rotation": kf({0: [-25, 0, 5], 0.4: [-95, 0, 15], 1.0: [-100, 0, 20], 1.2: [-25, 0, 5]})},
            "head": {"rotation": kf({0: [0, 0, 0], 0.4: [-15, 0, 0], 1.2: [0, 0, 0]})}}
    mark = {"arm_left": {"rotation": kf({0: [-10, 0, -5], 0.3: [-90, -10, 0], 0.8: [-92, -10, 0], 1.0: [-10, 0, -5]})},
            "head": {"rotation": kf({0: [0, 0, 0], 0.3: [0, 0, 15], 1.0: [0, 0, 0]})}}
    snare = {"arm_left": {"rotation": kf({0: [-10, 0, -5], 0.3: [-60, 0, -70], 0.6: [-30, 0, 0], 0.9: [-10, 0, -5]})},
             "arm_right": {"rotation": kf({0: [-25, 0, 5], 0.3: [-60, 0, 70], 0.6: [-30, 0, 0], 0.9: [-25, 0, 5]})},
             "body": {"rotation": kf({0: [0, 0, 0], 0.3: [-8, 0, 0], 0.6: [12, 0, 0], 0.9: [0, 0, 0]})}}
    siphon = {"arm_left": {"rotation": kf({0: [-10, 0, -5], 0.4: [-150, 0, -40], 1.4: [-155, 0, -45], 1.7: [-10, 0, -5]})},
              "arm_right": {"rotation": kf({0: [-25, 0, 5], 0.4: [-150, 0, 40], 1.4: [-155, 0, 45], 1.7: [-25, 0, 5]})},
              "body": {"rotation": kf({0: [0, 0, 0], 0.4: [-15, 0, 0], 1.4: [-18, 0, 0], 1.7: [0, 0, 0]})},
              "root": {"position": kf({0: [0, 0, 0], 0.4: [0, 3, 0], 1.4: [0, 3, 0], 1.7: [0, 0, 0]})}}
    step = {"root": {"scale": kf({0: [1, 1, 1], 0.15: [1.3, 0.2, 1.3], 0.25: [0.01, 0.01, 0.01], 0.45: [0.01, 0.01, 0.01],
                                  0.55: [1.3, 0.2, 1.3], 0.7: [1, 1, 1]})}}
    hurt = {"body": {"rotation": kf({0: [0, 0, 0], 0.08: [10, 8, 0], 0.2: [-4, -4, 0], 0.3: [0, 0, 0]})},
            "head": {"rotation": kf({0: [0, 0, 0], 0.08: [15, 0, 0], 0.3: [0, 0, 0]})}}
    death = {"root": {"scale": kf({0: [1, 1, 1], 0.4: [1.1, 0.9, 1.1], 0.9: [0.2, 1.6, 0.2], 1.0: [0.01, 0.01, 0.01]}),
                      "position": kf({0: [0, 0, 0], 0.9: [0, 4, 0], 1.0: [0, 4, 0]})}}
    return {"idle": clip(3.0, idle, loop=True), "float_walk": clip(1.2, walk, loop=True), "cleave": clip(0.9, cleave),
            "rift_cast": clip(1.2, rift), "death_mark": clip(1.0, mark), "snare": clip(0.9, snare),
            "siphon": clip(1.7, siphon), "shadow_step": clip(0.7, step), "hurt": clip(0.3, hurt),
            "death": clip(1.0, death, loop="hold_on_last_frame")}


SPEC = {
    "name": "Void Reaper", "name_de": "Leerensensenmann", "faction": "Void",
    "summary": "Schwebender Kapuzenschnitter der Leere: spaltet mit der Sense, öffnet Risse, markiert Opfer, saugt Leben und verschwindet im Schatten.",
    "abilities": ["Sensenspalter (Cleave)", "Leerenriss", "Todesmal", "Fesselschlinge", "Lebensentzug (Siphon)", "Schattenschritt"],
    "sounds": [], "triggers": ["cleave", "rift_cast", "death_mark", "snare", "siphon", "shadow_step"],
    "bones": bones, "clips": clips, "scale": 1.0, "bounds": (2, 3),
    "materials": [("scythe", paint_scythe), ("head", paint_head), ("arm_", paint_bone), ("*", paint_robe)],
}
