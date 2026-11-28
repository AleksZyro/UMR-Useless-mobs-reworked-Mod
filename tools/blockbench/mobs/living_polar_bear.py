"""Living Polar Bear (V2 rules, docs/UMR_V2_PLAN.md).

Vanilla look: the PolarBearModel palette (#f6f6f6 coat, #eeeede/#e6e2de cream, #d5d6cd and
#bdb6ac shade, #182018 nose and eyes). Natural reference (Ursus maritimus): long neck and small
long head with a Roman nose, hindquarters higher than the shoulders, huge snowshoe paws with black
pads and short dark claws, creamy-yellow lower coat, small round ears, short tail.
Layers: a shaggy fur layer over chest, belly and the backs of the legs ("trousers") as an
inflated overlay. Gaits: walk (pacing, head swing) and run (transverse gallop, used by the
Mobliste "Sprintangriff" charge). Attack: vanilla standing threat and swipe. Faces -Z, left = +X.
Hitbox 1.90 x 1.40.
"""
from __future__ import annotations

import math

from surface import cell_spots, hash01, hexc, surface_material
from umr_mob import Bone, box, clip, cycle, death_topple, hurt_flinch, kf, mirror, natural_quad, strike, wave

# Ursus maritimus: warm white back, yellowish cream flanks (the coat stains yellow), warm grey shadow
WHITE, COAT, CREAM, CREAM_DARK, SHADE, DEEP = "#fdfcf6", "#f6f3e8", "#eee8d6", "#e5dcc6", "#d8d0bc", "#c4bba6"
HIGHLIGHT, STREAK = "#ffffff", "#e2dac6"
NOSE, PAD, CLAW, EAR_IN, GUM = "#141414", "#232323", "#2f2b26", "#8c8176", "#4a2e30"
NOSE_HI, LIP, EYE_RIM = "#3a3a3a", "#1c1c1c", "#6e675a"


def bones() -> list[Bone]:
    core = [
        Bone("root", None, (0, 0, 0)),
        Bone("body", "root", (0, 15, 0), cubes=[box(-7, 9, -12, 14, 12, 12)]),
        Bone("body_layer", "body", (0, 15, 0), cubes=[box(-7, 9, -12, 14, 12, 12, inflate=0.4)]),
        Bone("hips", "body", (0, 15, 0), cubes=[box(-7, 10, 0, 14, 13, 13)]),
        Bone("hips_layer", "hips", (0, 15, 0), cubes=[box(-7, 10, 0, 14, 13, 13, inflate=0.4)]),
        Bone("neck", "body", (0, 17, -12), rotation=(10, 0, 0), cubes=[box(-4.5, 11, -19, 9, 9, 8)]),
        Bone("head", "neck", (0, 15, -19), rotation=(-8, 0, 0), cubes=[box(-4.5, 10.5, -26, 9, 8, 7)]),
        Bone("snout", "head", (0, 13, -26), cubes=[box(-3, 12, -31, 6, 4, 5)]),
        Bone("jaw", "head", (0, 12, -25), cubes=[box(-2.5, 10, -30.5, 5, 2, 5)]),
        Bone("tail", "hips", (0, 20, 13), rotation=(-30, 0, 0), cubes=[box(-1.5, 18, 13, 3, 3, 2)]),
    ]
    left = [Bone("ear_left", "head", (3.5, 18.5, -23), cubes=[box(2.5, 18.5, -23.5, 2, 2, 1)])]
    for z, label, parent, top in ((-8, "front", "body", 11), (8, "back", "hips", 12)):
        upper = f"leg_{label}_left"
        left += [Bone(upper, parent, (5, top, z), cubes=[box(2.5, 5, z - 2.5, 5, top - 5, 5)]),
                 Bone(f"{upper}_layer", upper, (5, top, z), cubes=[box(2.5, 5, z - 2.5, 5, top - 5, 5, inflate=0.4)]),
                 Bone(f"{upper}_lower", upper, (5, 5, z), cubes=[box(2.5, 1, z - 2.5, 5, 4, 5)]),
                 Bone(f"paw_{label}_left", f"{upper}_lower", (5, 1, z),
                      cubes=[box(2, 0, z - 3.5, 6, 1, 6), box(2.5, 0, z - 4.5, 1, 1, 1), box(4, 0, z - 4.5, 1, 1, 1),
                             box(5.5, 0, z - 4.5, 1, 1, 1), box(6.8, 0, z - 4.5, 1, 1, 1)])]
    return core + left + mirror(left)


# ---------------------------------------------------------------- texture
def _fur(p, n, lo: float, hi: float, along: str = "z"):
    """Warm white back to yellowish cream flank to a warm grey belly (gradient), with guard-hair
    streaks running the way the fur grows: along the body, down the legs."""
    x, y, z = p
    if along == "y":  # legs: streaks hang down
        cell = (math.floor(x * 2), math.floor(y * 0.75), math.floor(z * 2))
    else:  # body and neck: streaks run front to back
        cell = (math.floor(x * 2), math.floor(y * 2), math.floor(z * 0.75))
    stroke = hash01(*cell, 5)
    if n[1] < 0:  # belly and undersides: shaded, a little darker towards the middle
        mid = abs(x) < 3.0
        return hexc(DEEP if (mid and stroke < 0.6) or stroke < 0.12 else SHADE)
    if n[1] > 0:  # back: bright, light streaks
        return hexc(HIGHLIGHT if stroke > 0.82 else WHITE if stroke > 0.35 else COAT)
    t = (y - lo) / max(1e-6, hi - lo) + 0.05 * math.sin(z * 0.5 + y)
    ramp = [SHADE, CREAM_DARK, CREAM, COAT, COAT, WHITE]  # the coat stays white; only the lowest flank is shaded
    i = min(len(ramp) - 1, max(0, int(t * len(ramp) + (stroke - 0.5) * 0.8)))
    if stroke > 0.9 and i < len(ramp) - 1:
        i += 1  # a light guard hair
    elif stroke < 0.1:
        return hexc(STREAK)  # a darker strand between the guard hairs
    return hexc(ramp[i])


def _paint(bone: str, p, n):
    x, y, z = p
    ax = abs(x)
    if bone in ("body", "hips"):
        return _fur(p, n, 9 if bone == "body" else 10, 21 if bone == "body" else 23)
    if bone in ("body_layer", "hips_layer") or bone.endswith("_layer"):
        # shaggy fringe: belly edge and the back of the legs, cut in 1-2 px steps (tidy, not noise)
        bottom = 9 if bone == "body_layer" else 10 if bone == "hips_layer" else 5
        step = 1.0 + (int(z if n[0] != 0 else x) % 3 == 0)
        if n[0] != 0 and y < bottom + step:
            return hexc(CREAM if int(z) % 2 else CREAM_DARK)
        if bone.startswith("leg_back") and n[2] > 0 and y < 9:
            return hexc(CREAM_DARK if int(x) % 2 else CREAM)  # trousers
        return None
    if bone == "neck":
        return _fur(p, n, 11, 20)
    if bone == "head":
        if n[2] < 0:  # face: exactly one pair of small dark eyes
            if 15.4 < y < 16.2 and 2.4 < ax < 3.2:
                return hexc(WHITE) if ax < 2.55 and y > 15.95 else hexc(NOSE)  # small dark eye, wet glint
            if 15.2 < y < 16.4 and 2.2 < ax < 3.4:
                return hexc(EYE_RIM)  # the bare dark skin round the eye
            return _fur(p, n, 10.5, 18.5)
        if bone == "head" and n[1] > 0:
            return hexc(WHITE)
        return _fur(p, n, 10.5, 18.5)
    if bone == "snout":
        if n[2] < 0:  # broad black nose on top of the muzzle front
            # rounded nose leather: wide on top, narrowing towards the lip, two nostril slits
            if (y > 15.3 and ax < 1.3 and not (y > 15.75 and ax > 1.0)) or (14.8 < y <= 15.3 and ax < 0.9):
                if 14.95 < y < 15.3 and 0.3 < ax < 0.75:
                    return hexc("#000000")
                return hexc(NOSE_HI) if y > 15.6 and ax < 0.45 else hexc(NOSE)
            if y < 12.4:
                return hexc(LIP)  # black lip line
            return hexc(CREAM)
        if n[1] > 0:
            return hexc(NOSE) if z < -30.4 and ax < 1.2 else hexc(COAT)
        if n[0] != 0 and 12.0 < y < 12.45 and z < -27.5:
            return hexc(LIP)  # the lip runs along the side of the muzzle
        return hexc(CREAM if y > 13 else CREAM_DARK)
    if bone == "jaw":
        if n[1] > 0:
            return hexc(GUM)
        return hexc(NOSE) if n[2] < 0 and y > 11.6 else hexc(CREAM_DARK)
    if bone.startswith("ear_"):
        return hexc(EAR_IN) if n[2] < 0 and abs(ax - 3.5) < 0.5 and y < 20 else hexc(COAT)
    if bone == "tail":
        return hexc(COAT if n[1] >= 0 else SHADE)
    if bone.startswith("paw_"):
        zf = z - (-8 if "front" in bone else 8)
        if zf < -3.5:  # claw cubes
            return hexc(CLAW)
        if n[1] < 0:  # black pads, furred heel between them
            toe = zf < -1.6 and int((ax - 2) * 1.0) % 2 == 0
            return hexc(PAD) if toe or (-0.8 < zf < 1.6 and 3 < ax < 7) else hexc(SHADE)
        return hexc(CREAM_DARK if y < 0.6 else CREAM)
    if bone.startswith("leg_"):
        lower = bone.endswith("_lower")
        return _fur(p, n, 0 if lower else 4, 12, along="y") if n[1] == 0 else hexc(SHADE if n[1] < 0 else COAT)
    return hexc(COAT)


# ---------------------------------------------------------------- animation
def clips() -> dict:
    idle = {"body": {"scale": cycle(4.0, 12, lambda ph: [1 + 0.015 * wave(ph), 1 + 0.02 * wave(ph), 1])},
            "neck": {"rotation": cycle(8.0, 12, lambda ph: [4 * wave(ph, 0.3), 10 * wave(ph), 0])},
            "head": {"rotation": cycle(8.0, 12, lambda ph: [3 * wave(2 * ph), 6 * wave(ph, 0.2), 0])},
            "snout": {"rotation": kf({0: [0, 0, 0], 2.0: [0, 0, 0], 2.15: [-4, 0, 0], 2.3: [0, 0, 0],
                                      2.45: [-4, 0, 0], 2.6: [0, 0, 0], 8.0: [0, 0, 0]})},  # sniffing
            "ear_left": {"rotation": kf({0: [0, 0, 0], 5.0: [0, 0, 0], 5.1: [0, 0, -25], 5.25: [0, 0, 0], 8.0: [0, 0, 0]})},
            "tail": {"rotation": cycle(4.0, 12, lambda ph: [0, 6 * wave(ph), 0])}}
    walk = natural_quad(1.3, swing=20, knee=26, roll=3.0, bob=0.5, head_counter=4)
    walk["neck"] = {"rotation": cycle(1.3, 12, lambda ph: [3 * wave(2 * ph), 9 * wave(ph, 0.1), 0])}  # bear head swing
    walk["hips"] = {"rotation": cycle(1.3, 12, lambda ph: [0, -3 * wave(ph), -2.5 * wave(ph, 0.375)])}
    for side, off in (("left", 0.0), ("right", 0.5)):
        walk[f"paw_front_{side}"] = {"rotation": cycle(1.3, 12, lambda ph, o=off: [-18 * max(0.0, wave(ph, o + 0.3)), 0, 0])}
        walk[f"paw_back_{side}"] = {"rotation": cycle(1.3, 12, lambda ph, o=off: [-14 * max(0.0, wave(ph, o + 0.05)), 0, 0])}

    rp = 0.6  # transverse gallop: hind pair, then fore pair; the back bunches and stretches
    run: dict = {}
    for leg, off in (("back_left", 0.0), ("back_right", 0.1), ("front_left", 0.5), ("front_right", 0.6)):
        run[f"leg_{leg}"] = {"rotation": cycle(rp, 12, lambda ph, o=off: [38 * wave(ph, o), 0, 0])}
        run[f"leg_{leg}_lower"] = {"rotation": cycle(rp, 12, lambda ph, o=off: [34 * max(0.0, wave(ph, o - 0.2)), 0, 0])}
        run[f"paw_{leg}"] = {"rotation": cycle(rp, 12, lambda ph, o=off: [-26 * max(0.0, wave(ph, o + 0.1)), 0, 0])}
    run["body"] = {"rotation": cycle(rp, 12, lambda ph: [6 * wave(ph, 0.25), 0, 0]),
                   "position": cycle(rp, 12, lambda ph: [0, 1.6 * max(0.0, wave(ph, 0.3)), 0])}
    run["hips"] = {"rotation": cycle(rp, 12, lambda ph: [-7 * wave(ph, 0.25), 0, 0])}
    run["neck"] = {"rotation": cycle(rp, 12, lambda ph: [-10 + 5 * wave(ph, 0.5), 0, 0])}  # head low, driving
    run["head"] = {"rotation": cycle(rp, 12, lambda ph: [6, 0, 0])}

    rear = {"body": {"rotation": kf({0: [0, 0, 0], 0.35: [-55, 0, 0], 0.65: [-58, 0, 0], 0.85: [8, 0, 0], 1.1: [0, 0, 0]}),
                     "position": kf({0: [0, 0, 0], 0.35: [0, 6, 4], 0.65: [0, 6.5, 4], 0.85: [0, -1, -2], 1.1: [0, 0, 0]})},
            "hips": {"rotation": kf({0: [0, 0, 0], 0.35: [40, 0, 0], 0.65: [42, 0, 0], 0.85: [-6, 0, 0], 1.1: [0, 0, 0]})},
            "neck": {"rotation": kf({0: [0, 0, 0], 0.35: [30, 0, 0], 0.85: [-10, 0, 0], 1.1: [0, 0, 0]})},
            "jaw": {"rotation": kf({0: [0, 0, 0], 0.3: [30, 0, 0], 0.65: [32, 0, 0], 0.85: [10, 0, 0], 1.1: [0, 0, 0]})}}
    for side, s in (("left", 1), ("right", -1)):
        rear[f"leg_front_{side}"] = {"rotation": kf({0: [0, 0, 0], 0.35: [-30, 0, s * -12], 0.65: [-60, 0, s * -18],
                                                     0.85: [20, 0, 0], 1.1: [0, 0, 0]})}
        rear[f"leg_back_{side}"] = {"rotation": kf({0: [0, 0, 0], 0.35: [-40, 0, 0], 0.85: [4, 0, 0], 1.1: [0, 0, 0]})}
    charge = strike((0.12, 0.24, 0.34, 0.7), {
        "body": ([-14, 0, 0], [12, 0, 0], [4, 0, 0]),
        "neck": ([16, 0, 0], [-18, 0, 0], [-4, 0, 0]),
        "jaw": ([34, 0, 0], [8, 0, 0], [0, 0, 0]),
        "leg_front_left": ([-80, 0, -10], [20, 0, 0], [4, 0, 0]),
        "leg_front_right": ([-70, 0, 10], [25, 0, 0], [6, 0, 0]),
        "paw_front_left": ([-30, 0, 0], [20, 0, 0], [0, 0, 0]),
        "paw_front_right": ([-30, 0, 0], [20, 0, 0], [0, 0, 0])})
    hurt = hurt_flinch("body", 6)
    death = death_topple("root", lift=5, roll=90, length=1.4)
    return {"idle": clip(8.0, idle, loop=True), "walk": clip(1.3, walk, loop=True), "run": clip(rp, run, loop=True),
            "attack": clip(1.1, rear), "charge": clip(0.7, charge), "hurt": hurt, "death": death}


SPEC = {
    "name": "Living Polar Bear", "name_de": "Lebendiger Eisbär", "faction": "Living",
    "summary": "Vanilla-Eisbär im echten Körperbau: langer Hals, hohe Hüfte, Schneeschuh-Pfoten. Stürmt im Galopp heran (Sprintangriff) und richtet sich zum Prankenhieb auf.",
    "abilities": ["Sprintangriff: Galopp, Aufprall mit 1,5-fachem Schaden und Rückstoss", "Aufrichten und Prankenhieb",
                  "Zottiges Fell mit Überzug-Schicht"],
    "sounds": ["polar_bear/ambient", "polar_bear/hurt", "polar_bear/death"], "triggers": ["charge"],
    "bones": bones, "clips": clips, "scale": 1.0, "bounds": (3, 2.5), "density": 4,
    "face_density": {"head:north": 8, "snout:north": 10},  # crisp eyes, nose leather and nostrils
    "min_contrast": (55, "white fur: vanilla polarbear.png itself measures p5-p95 = 32.9"),
    "materials": [("*", surface_material(_paint))],
}
