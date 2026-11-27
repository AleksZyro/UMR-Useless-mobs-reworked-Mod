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


import math as _m
from surface import hash01 as _h, hexc as _c, surface_material as _surface

# vanilla bat browns pushed darker for the "Schattenmaus", violet shadow glow in the eyes
FUR = ["#201808", "#2a2018", "#392c18", "#4c3e30", "#6e5c40"]
MEMBRANE, MEMBRANE_VEIN, BONE_C = "#241a12", "#3a2c1c", "#736539"
EAR_IN, EYE, EYE_HI, FANG = "#7a4d58", "#b86bff", "#efd6ff", "#e8e0d0"


def _fur(p, n):
    k = _h(_m.floor(p[0] * 2), _m.floor(p[1] * 2), _m.floor(p[2] * 2), 31)
    if n[1] < 0:  # paler chest and belly
        return _c(FUR[4] if k < 0.6 else FUR[3])
    return _c(FUR[1] if k < 0.5 else FUR[2] if k < 0.85 else FUR[0])


def _segment_dist(px, pz, a, b):
    (ax_, az), (bx, bz) = a, b
    dx, dz = bx - ax_, bz - az
    t = max(0.0, min(1.0, ((px - ax_) * dx + (pz - az) * dz) / (dx * dx + dz * dz)))
    return _m.hypot(px - (ax_ + t * dx), pz - (az + t * dz))


def _membrane(ax, z, wrist, fingers, edge_z, scallop):
    """Membrane plane: finger bones radiate from the wrist, the trailing edge is scalloped."""
    for f in fingers:
        if _segment_dist(ax, z, wrist, f) < 0.28:
            return _c(BONE_C)
    if z > edge_z - 0.9 * abs(_m.sin((ax - scallop) * _m.pi / 3.5)):
        return None  # scallop between the finger tips
    vein = abs(_m.sin(ax * 2.1 + z * 0.7)) < 0.12
    return _c(MEMBRANE_VEIN if vein else MEMBRANE)


def _paint(bone, p, n):
    x, y, z = p
    ax = abs(x)
    if bone == "head":
        if n[2] < 0:
            if 9.6 < y < 10.4 and 0.9 < ax < 1.9:  # glowing shadow eyes
                return (_c(EYE_HI if ax < 1.2 and y > 10.1 else EYE), True)
            return _fur(p, (0, 1, 0))
        return _fur(p, n)
    if bone == "snout":
        if n[2] < 0 and y < 8.2 and 0.35 < ax < 0.75:
            return _c(FANG)  # little fangs
        if n[2] < 0 and y > 8.8:
            return _c("#3a2420")  # nose leaf
        return _c(FUR[2])
    if bone.startswith("ear_"):
        return _c(EAR_IN) if n[2] < 0 and 12.6 < y < 14.6 and abs(ax - 2.0) < 0.5 else _c(FUR[1])
    if bone.startswith("wing_"):
        outer = bone.endswith("_outer")
        if abs(p[1] - 9.5) > 0.01 or n[1] == 0:  # the arm bone along the leading edge
            if outer and ax > 17.0:
                return _c(FANG)  # wing claw at the tip
            return _c(FUR[3] if n[1] >= 0 else FUR[2])
        if outer:
            return _membrane(ax, z, (10.5, -1.0), [(17.5, -1.0), (16.0, 6.0), (12.5, 6.0)], 6.0, 10.5)
        return _membrane(ax, z, (10.5, -1.0), [(4.0, 7.0), (7.5, 7.0), (10.5, 7.0)], 7.0, 2.5)
    if bone == "tail":
        return _membrane(ax, z, (0.0, 4.5), [(1.5, 8.5), (-1.5, 8.5)], 8.5, 0.0)
    if bone.startswith("leg_"):
        return _c(FANG) if y < 2.4 else _c(FUR[1])
    return _fur(p, n)


def _materials() -> list:
    return [("*", _surface(_paint))]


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
    "min_contrast": (52.5, "dark cave bat: vanilla bat.png itself measures p5-p95 = 52.5; this one must not be flatter"),
}
