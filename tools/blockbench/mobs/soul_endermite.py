"""Soul Endermite (V2 rules, docs/UMR_V2_PLAN.md): rebuilt on the vanilla endermite silhouette.

Build (faces -Z, left = +X, ground y = 0): the vanilla endermite's four segments (head 4x3x2,
body 6x4x5, abdomen 3x3x1, tail 1x2x1) with a carapace plate layer over the body (vanilla-style
inflated overlay), two small glowing eyes, mandibles and antennae, and four pairs of jointed legs
like a real mite. Glossy black chitin with crimson plate rims and glowing soul spots (the mob's
own crimson dust particles), a paler violet-black underside with a gradient.
Motion after real mites: an alternating tetrapod gait (L1 R2 L3 R4 against R1 L2 R3 L4), the
segments sway a little like the vanilla endermite's wiggle, the antennae feel ahead. Bite: rear
up, mandibles open, snap. Death: flips onto its back and the legs curl in.
Hitbox 0.40 x 0.30. Clip contract (SoulEndermite): idle, move, attack, hurt, death.
"""
from __future__ import annotations

import math

from surface import hash01, hexc, surface_material
from umr_mob import Bone, box, clip, cycle, hurt_flinch, kf, mirror, wave

CHITIN = ["#07040a", "#0f0812", "#1a0e1e", "#2e1a36", "#54305e"]  # [4] = glossy highlight
UNDER = ["#1c1020", "#2a1830", "#3a2240"]
CRIMSON = ["#4a0610", "#8a0c1c", "#c81e2e", "#ff5a5a", "#ffc4b8"]
LEG_Z = (-2.5, -1.0, 0.5, 2.0)        # four leg pairs along the body segment
# Leg Z rotation: in GeckoLib a positive Z lowers a +X leg (checked in the client).
LEG_YAW = (-35.0, -12.0, 12.0, 35.0)  # front pairs reach forward, rear pairs back


def bones() -> list[Bone]:
    b = [Bone("root", None, (0, 0, 0)),
         Bone("body", "root", (0, 2.5, -0.5), cubes=[box(-3, 0.5, -3, 6, 4, 5)]),
         Bone("body_layer", "body", (0, 2.5, -0.5), cubes=[box(-3, 0.5, -3, 6, 4, 5, inflate=0.25)]),
         Bone("head", "body", (0, 2, -3), cubes=[box(-2, 0.5, -5, 4, 3, 2)]),
         Bone("abdomen", "body", (0, 2, 2), cubes=[box(-1.5, 0.5, 2, 3, 3, 1)]),
         Bone("tail", "abdomen", (0, 1.5, 3), cubes=[box(-0.5, 0.5, 3, 1, 2, 1)])]
    left = [Bone("antenna_left", "head", (1, 3, -5), rotation=(-25, -20, 0), cubes=[box(0.5, 2.5, -8, 1, 1, 3)]),
            Bone("mandible_left", "head", (1, 1, -5), rotation=(0, -12, 0), cubes=[box(0.5, 0.5, -6, 1, 1, 1)])]
    for i, (z, yaw) in enumerate(zip(LEG_Z, LEG_YAW)):
        left += [Bone(f"leg_{i}_left", "body", (3, 1.5, z), rotation=(0, yaw, 25), cubes=[box(3, 1, z - 0.5, 2, 1, 1)]),
                 Bone(f"leg_{i}_left_lower", f"leg_{i}_left", (5, 1.5, z), rotation=(0, 0, 45),
                      cubes=[box(5, 1, z - 0.5, 2, 1, 1)])]
    return b + left + mirror(left)


# ---------------------------------------------------------------- texture
def _chitin(p, n, salt: int):
    """Glossy black plates: lit upper rows, dark lower rows, a few crimson-glowing soul spots on top."""
    x, y, z = p
    k = hash01(math.floor(x * 3), math.floor(y * 3), math.floor(z * 3), salt)
    if n[1] < 0:
        t = max(0.0, min(1.0, (z + 5) / 9))
        return hexc(UNDER[2 - int(t * 2.99)])
    if n[1] > 0:
        if k > 0.955:
            return (hexc(CRIMSON[3]), True)  # glowing soul spot
        return hexc(CHITIN[3] if k < 0.2 else CHITIN[1] if k < 0.6 else CHITIN[2])
    t = max(0.0, min(1.0, (y - 0.5) / 4))  # gloss band near the top of the sides
    return hexc(CHITIN[4] if t > 0.82 else CHITIN[2] if t > 0.4 else CHITIN[1])


def _paint(bone, p, n):
    x, y, z = p
    ax = abs(x)
    if bone == "head":
        if n[2] < 0:
            if 2.1 < y < 2.9 and 0.6 < ax < 1.4:
                return (hexc(CRIMSON[4] if y > 2.6 and ax < 0.9 else CRIMSON[3]), True)  # small glowing eyes
            if y < 1.2:
                return hexc(CHITIN[0])  # mouth shadow
            return hexc(CHITIN[2] if (math.floor(x * 4) + math.floor(y * 4)) % 5 else CHITIN[3])
        return _chitin(p, n, 3)
    if bone == "body_layer":
        if n[1] < 0:
            return None  # the plate layer covers back and flanks only
        # four overlapping plates across the back, each with a crimson rim at its rear edge
        rel = (z + 3) / 5 * 4
        frac = rel - math.floor(rel)
        if n[1] > 0 or y > 2.5:
            if frac > 0.84:
                return (hexc(CRIMSON[2]), True) if n[1] > 0 else hexc(CRIMSON[1])
            if frac < 0.1:
                return hexc(CHITIN[0])  # shadow under the plate in front
            if n[1] == 0 and y < 2.9:
                return None  # plates stop above the leg joints
            return _chitin(p, n, 5 + int(rel))
        return None
    if bone == "body":
        return _chitin(p, n, 7)
    if bone in ("abdomen", "tail"):
        if n[2] > 0 and bone == "tail":
            return (hexc(CRIMSON[2]), True)  # glowing tail tip
        if n[1] > 0 and abs(z - (2.5 if bone == "abdomen" else 3.5)) < 0.15:
            return hexc(CRIMSON[1])
        return _chitin(p, n, 9)
    if bone.startswith("antenna_"):
        return hexc(CHITIN[4] if n[1] > 0 else CHITIN[3])
    if bone.startswith("mandible_"):
        return hexc(CRIMSON[0] if n[2] < 0 else CHITIN[0])  # dark-red biting edge
    if bone.startswith("leg_"):
        lower = bone.endswith("_lower")
        if lower and ax > 6.7:
            return hexc(CHITIN[0])  # dark claw tip
        if not lower and ax > 4.75:
            return hexc(CRIMSON[0])  # thin red knee joint
        return hexc(CHITIN[3] if n[1] > 0 else CHITIN[1])
    return _chitin(p, n, 1)


# ---------------------------------------------------------------- animation
def _group(i: int, side: str) -> float:
    """Alternating tetrapod: L0 R1 L2 R3 step together, then R0 L1 R2 L3."""
    return 0.0 if (i % 2 == 0) == (side == "left") else 0.5


def clips() -> dict:
    tau = 2 * math.pi
    idle = {"body": {"scale": cycle(2.0, 8, lambda ph: [1 + 0.02 * wave(ph), 1 + 0.03 * wave(ph), 1])},
            "head": {"rotation": cycle(2.0, 8, lambda ph: [2 * wave(ph, 0.2), 4 * wave(ph), 0])},
            "abdomen": {"rotation": cycle(2.0, 8, lambda ph: [0, 3 * wave(ph, 0.3), 0])},
            "tail": {"rotation": cycle(2.0, 8, lambda ph: [0, 5 * wave(ph, 0.45), 0])},
            "antenna_left": {"rotation": cycle(2.0, 16, lambda ph: [8 * wave(2 * ph), 10 * wave(ph, 0.1), 0])},
            "antenna_right": {"rotation": cycle(2.0, 16, lambda ph: [8 * wave(2 * ph, 0.4), -10 * wave(ph, 0.6), 0])},
            "mandible_left": {"rotation": cycle(2.0, 16, lambda ph: [0, -12 * max(0.0, wave(3 * ph)), 0])},
            "mandible_right": {"rotation": cycle(2.0, 16, lambda ph: [0, 12 * max(0.0, wave(3 * ph)), 0])}}

    # Mites scuttle: quick strides, the foot sweeps back on the ground and lifts on the way forward.
    mp = 0.36
    move = {"body": {"position": cycle(mp, 12, lambda ph: [0, 0.12 * abs(wave(2 * ph)), 0]),
                     "rotation": cycle(mp, 12, lambda ph: [0, 3 * wave(ph), 1.5 * wave(ph, 0.25)])},
            "head": {"rotation": cycle(mp, 12, lambda ph: [0, -4 * wave(ph), 0])},
            "abdomen": {"rotation": cycle(mp, 12, lambda ph: [0, -5 * wave(ph, 0.15), 0])},
            "tail": {"rotation": cycle(mp, 12, lambda ph: [0, -7 * wave(ph, 0.3), 0])},
            "antenna_left": {"rotation": cycle(mp, 12, lambda ph: [6 + 6 * wave(2 * ph), 8 * wave(ph), 0])},
            "antenna_right": {"rotation": cycle(mp, 12, lambda ph: [6 + 6 * wave(2 * ph, 0.5), -8 * wave(ph, 0.5), 0])}}
    for i in range(4):
        for side, s in (("left", 1), ("right", -1)):
            off = _group(i, side)
            # stance: the leg sweeps backwards (yaw); swing: lifted (Z) and brought forward
            move[f"leg_{i}_{side}"] = {"rotation": cycle(mp, 12, lambda ph, off=off, s=s: [
                0, s * 22 * math.cos(tau * (ph + off)), -s * 18 * max(0.0, math.sin(tau * (ph + off)))])}
            move[f"leg_{i}_{side}_lower"] = {"rotation": cycle(mp, 12, lambda ph, off=off, s=s: [
                0, 0, s * 10 * max(0.0, math.sin(tau * (ph + off)))])}

    attack = {"body": {"rotation": kf({0: [0, 0, 0], 0.1: [-14, 0, 0], 0.18: [8, 0, 0], 0.35: [0, 0, 0]}),
                       "position": kf({0: [0, 0, 0], 0.1: [0, 0.4, 0.6], 0.18: [0, 0, -1.6], 0.35: [0, 0, 0]})},
              "head": {"rotation": kf({0: [0, 0, 0], 0.1: [-12, 0, 0], 0.18: [10, 0, 0], 0.35: [0, 0, 0]})},
              "mandible_left": {"rotation": kf({0: [0, 0, 0], 0.1: [0, -40, 0], 0.18: [0, 12, 0], 0.35: [0, 0, 0]})},
              "mandible_right": {"rotation": kf({0: [0, 0, 0], 0.1: [0, 40, 0], 0.18: [0, -12, 0], 0.35: [0, 0, 0]})}}
    for side, s in (("left", 1), ("right", -1)):  # front legs lift and grab
        attack[f"leg_0_{side}"] = {"rotation": kf({0: [0, 0, 0], 0.1: [0, -s * 20, -s * 35], 0.18: [0, s * 10, s * 5],
                                                   0.35: [0, 0, 0]})}

    hurt = hurt_flinch("body", 15)

    death = {"root": {"rotation": kf({0: [0, 0, 0], 0.4: [0, 0, 120], 0.7: [0, 0, 180]}),
                      "position": kf({0: [0, 0, 0], 0.35: [0, 2, 0], 0.7: [0, 4.6, 0]})}}
    for i in range(4):  # legs curl in like a dying insect
        for side, s in (("left", 1), ("right", -1)):
            death[f"leg_{i}_{side}"] = {"rotation": kf({0: [0, 0, 0], 0.5: [0, 0, s * 30], 1.0: [0, 0, s * 50]})}
            death[f"leg_{i}_{side}_lower"] = {"rotation": kf({0: [0, 0, 0], 0.5: [0, 0, s * 50], 1.0: [0, 0, s * 70]})}
    return {"idle": clip(2.0, idle, loop=True), "move": clip(mp, move, loop=True), "attack": clip(0.35, attack),
            "hurt": hurt, "death": {**clip(1.0, death), "loop": False}}  # plays once; removed after 20 ticks


SPEC = {
    "name": "Soul Endermite", "name_de": "Seelen-Endermite", "faction": "Void",
    "summary": "Neu aufgebaut auf der Vanilla-Endermilbe: schwarzer Chitinpanzer mit Plattenschicht, karmesinrote Plattenränder und glühende Seelenpunkte, vier Beinpaare wie eine echte Milbe und schnappende Mandibeln.",
    "abilities": ["Schneller Mandibelbiss", "Glühende Seelenpunkte", "Schwärmt um Leerenkreaturen"],
    "sounds": [], "density": 4, "bones": bones, "clips": clips, "scale": 1.0, "bounds": (1, 1),
    "face_density": {"head:north": 12},
    "materials": [("*", surface_material(_paint))],
    "min_contrast": (40, "glossy black chitin: the vanilla endermite itself is a near-black body; the crimson rims and glow carry the contrast"),
}
