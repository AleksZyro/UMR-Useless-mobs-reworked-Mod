"""Living Bat: bark-brown bat with veined leaf-membrane wings, moss tufts and green eyes.

Hitbox 0.90 x 0.65 (ambient flyer). Flaps constantly; dives to bite.
"""
from __future__ import annotations

from umr_mob import (Bone, box, clip, cycle, death_topple, faces, faces_any, hurt_flinch, kf, mirror, shaded, wave)

BARK = ["#140c06", "#33210f", "#5e3f22", "#8f6438", "#c79a62"]
MEMBRANE = ["#1c120a", "#3b2618", "#b08454"]
MOSS = ["#4f7020", "#86b435", "#c4e66a"]
EYE = "#8dff5a"


def bones() -> list[Bone]:
    """Flying fox: fox-like snout, large ears, arm bone along the leading edge of a wide two-part
    membrane wing, tail membrane between the legs."""
    b = [Bone("root", None, (0, 0, 0)),
         Bone("body", "root", (0, 8, 0), cubes=[box(-2.5, 5, -3.5, 5, 5, 8)]),
         Bone("head", "body", (0, 9, -3.5), cubes=[box(-2.5, 7, -7.5, 5, 5, 4)]),
         Bone("snout", "head", (0, 8.5, -7.5), cubes=[box(-1, 7.5, -9.5, 2, 2, 2)]),
         Bone("ear_left", "head", (1.5, 12, -5), rotation=(0, 0, -15), cubes=[box(1, 12, -5.5, 2, 3, 1)]),
         Bone("wing_left", "body", (2.5, 9.5, -1), rotation=(0, 0, -10),
              cubes=[box(2.5, 9, -2, 8, 1, 1), box(2.5, 9.5, -1, 8, 0, 8)]),
         Bone("wing_left_outer", "wing_left", (10.5, 9.5, -1), rotation=(0, 0, 15),
              cubes=[box(10.5, 9, -2, 7, 1, 1), box(10.5, 9.5, -1, 7, 0, 7)]),
         Bone("tail", "body", (0, 7, 4.5), cubes=[box(-2, 7, 4.5, 4, 0, 4)]),
         Bone("leg_left", "body", (1.5, 5, 3), cubes=[box(1, 2, 2.5, 1, 3, 1)])]
    return b + mirror(b)


def _materials() -> list:
    from umr_mob import SHEET_TWEAKS, sheet_mat
    SHEET_TWEAKS["living_bat"] = {"autocontrast": 3.0}
    membrane = sheet_mat("living_bat", {"*": 3}, shade=0)
    bone = sheet_mat("living_bat", {"*": 1}, shade=0.1)
    snout_base = sheet_mat("living_bat", {"*": 0})

    def wing(p, cube, name):
        (membrane if cube["size"][1] == 0 else bone)(p, cube, name)

    def snout(p, cube, name):
        snout_base(p, cube, name)
        r = faces_any(cube)["north"]
        p.fill((r[0] + 1, r[1] + 1, 2, 2), "#1a0f08"); p.fill((r[0] + r[2] - 3, r[1] + 1, 2, 2), "#1a0f08")
    return [("wing_", wing), ("tail", membrane), ("snout", snout),
            ("head", sheet_mat("living_bat", {"north": 5, "*": 0}, fit=(5,), glow=(5,), fit_faces=("north",))),
            ("ear_", sheet_mat("living_bat", {"*": 6})),
            ("leg_", sheet_mat("living_bat", {"*": 8})),
            ("*", sheet_mat("living_bat", {"up": 2, "down": 7, "*": 0}))]

def clips() -> dict:
    def flap(period: float, amp: float) -> dict:
        """Figure-eight stroke: the extended wing sweeps forward on the downstroke, the hand wing
        folds and the wing swings back on the upstroke; the body rises a little behind the beat."""
        out = {}
        for side, s in (("left", 1), ("right", -1)):
            out[f"wing_{side}"] = {"rotation": cycle(period, 12, lambda ph, s=s: [0, s * 14 * wave(ph, 0.25), -s * amp * wave(ph)])}
            out[f"wing_{side}_outer"] = {"rotation": cycle(period, 12, lambda ph, s=s: [0, s * 10 * wave(ph, 0.3),
                                                                                       -s * (amp * 0.6 * wave(ph, 0.1) + 35 * max(0.0, wave(ph, 0.5)))])}
        out["body"] = {"position": cycle(period, 12, lambda ph: [0, 0.9 * wave(ph, 0.6), 0]),
                       "rotation": cycle(period, 12, lambda ph: [4 * wave(ph, 0.6), 0, 0])}
        out["head"] = {"rotation": cycle(period, 12, lambda ph: [-3 * wave(ph, 0.6), 0, 0])}
        out["leg_left"] = {"rotation": cycle(period, 12, lambda ph: [20 + 6 * wave(ph, 0.4), 0, 0])}
        out["leg_right"] = {"rotation": cycle(period, 12, lambda ph: [20 + 6 * wave(ph, 0.4), 0, 0])}
        return out
    idle = flap(0.5, 35)
    idle["ear_left"] = {"rotation": cycle(0.5, 6, lambda ph: [0, 0, -6 * wave(ph)])}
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
    "bones": bones, "clips": clips, "scale": 1.0, "bounds": (2, 1), "density": 2,
    "materials": _materials(),
}
