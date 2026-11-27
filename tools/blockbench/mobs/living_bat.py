"""Living Bat: bark-brown bat with veined leaf-membrane wings, moss tufts and green eyes.

Hitbox 0.90 x 0.65 (ambient flyer). Flaps constantly; dives to bite.
"""
from __future__ import annotations

from umr_mob import (Bone, box, clip, cycle, death_topple, faces, hurt_flinch, kf, mirror, shaded, wave)

BARK = ["#140c06", "#33210f", "#5e3f22", "#8f6438", "#c79a62"]
MEMBRANE = ["#1c120a", "#3b2618", "#b08454"]
MOSS = ["#4f7020", "#86b435", "#c4e66a"]
EYE = "#8dff5a"


def bones() -> list[Bone]:
    b = [Bone("root", None, (0, 0, 0)),
         Bone("body", "root", (0, 8, 0), cubes=[box(-2.5, 5, -3, 5, 5, 7)]),
         Bone("head", "body", (0, 9, -3), cubes=[box(-2.5, 7, -7, 5, 5, 4)]),
         Bone("ear_left", "head", (1.5, 12, -5), rotation=(0, 0, -15), cubes=[box(1, 12, -5.5, 2, 3, 1)]),
         Bone("wing_left", "body", (2.5, 9, -1), rotation=(0, 0, -10),
              cubes=[box(2.5, 9, -2, 7, 1, 1), box(2.5, 9.5, -1, 7, 0, 6)]),
         Bone("wing_left_outer", "wing_left", (9.5, 9, -1), rotation=(0, 0, 15),
              cubes=[box(9.5, 9, -2, 6, 1, 1), box(9.5, 9.5, -1, 6, 0, 5)]),
         Bone("tail", "body", (0, 7, 4), cubes=[box(-1.5, 7, 4, 3, 0, 4)]),
         Bone("leg_left", "body", (1.5, 5, 2), cubes=[box(1, 2, 1.5, 1, 3, 1)])]
    return b + mirror(b)


def paint_body(p, cube, name):
    f = p.shade(cube, BARK)
    for key in ("up", "east", "west", "south"):  # bark grain + moss tufts
        r = f[key]
        p.stripes(r, BARK[1], every=3, vertical=False, offset=1)
        p.speckle(r, [MOSS[1], MOSS[2]], every=4, seed=r[0])
    if name == "head":
        r = f["north"]
        p.fill(r, BARK[2])
        p.px(r, 1, 1, EYE, glow=True); p.px(r, r[2] - 2, 1, EYE, glow=True)
        p.px(r, r[2] // 2, 3, "#e8dcc6"); p.px(r, r[2] // 2 - 1, 3, "#e8dcc6")  # tiny fangs


def paint_wing(p, cube, name):
    f = faces(cube)
    size = cube["size"]
    if size[1] == 0:  # membrane plane: veins radiate from the arm bone
        for key in ("up", "down"):
            r = f[key]
            p.fill(r, MEMBRANE[1])
            for dy in range(r[3]):
                for dx in range(r[2]):
                    if dx == (dy * r[2]) // max(1, r[3]) or (dy == r[3] - 1 and dx % 2 == 0):
                        p.px(r, dx, dy, MEMBRANE[2])
            p.speckle(r, [MOSS[0]], every=5, seed=r[1])
    else:
        p.shade(cube, BARK)


def clips() -> dict:
    def flap(period: float, amp: float) -> dict:
        return {
            "wing_left": {"rotation": cycle(period, 8, lambda ph: [0, 0, -amp * wave(ph)])},
            "wing_right": {"rotation": cycle(period, 8, lambda ph: [0, 0, amp * wave(ph)])},
            "wing_left_outer": {"rotation": cycle(period, 8, lambda ph: [0, 0, -amp * 0.8 * wave(ph, 0.12)])},
            "wing_right_outer": {"rotation": cycle(period, 8, lambda ph: [0, 0, amp * 0.8 * wave(ph, 0.12)])},
            "body": {"position": cycle(period, 8, lambda ph: [0, 0.8 * wave(ph, 0.5), 0])},
        }
    idle = flap(0.5, 35)
    idle["head"] = {"rotation": cycle(2.0, 8, lambda ph: [0, 15 * wave(ph), 0])}
    fly = flap(0.3, 50)
    fly["body"]["rotation"] = cycle(0.3, 8, lambda ph: [8, 0, 0])
    dive = {"body": {"rotation": kf({0: [0, 0, 0], 0.15: [-20, 0, 0], 0.35: [35, 0, 0], 0.6: [0, 0, 0]}),
                     "position": kf({0: [0, 0, 0], 0.15: [0, 2, 1], 0.35: [0, -2, -3], 0.6: [0, 0, 0]})},
            "wing_left": {"rotation": kf({0: [0, 0, 0], 0.15: [0, 0, -60], 0.35: [0, 0, 40], 0.6: [0, 0, 0]})},
            "wing_right": {"rotation": kf({0: [0, 0, 0], 0.15: [0, 0, 60], 0.35: [0, 0, -40], 0.6: [0, 0, 0]})}}
    return {"idle": clip(2.0, idle, loop=True), "walk": clip(0.3, fly, loop=True), "attack": clip(0.6, dive),
            "hurt": hurt_flinch("body", 14), "death": death_topple("root", lift=3, roll=180, length=1.0)}


SPEC = {
    "name": "Living Bat", "name_de": "Lebendige Fledermaus", "faction": "Living",
    "summary": "Borkenbraune Fledermaus mit geäderten Blatthäuten und Moos; grüne Augen leuchten im Höhlendunkel.",
    "abilities": ["Ständiger Flatterflug", "Sturzbiss", "Leuchtende Augen"],
    "sounds": ["living_bat/ambient", "living_bat/hurt", "living_bat/death"],
    "bones": bones, "clips": clips, "scale": 1.0, "bounds": (2, 1),
    "materials": [("wing_", paint_wing), ("tail", paint_wing), ("*", paint_body)],
}
