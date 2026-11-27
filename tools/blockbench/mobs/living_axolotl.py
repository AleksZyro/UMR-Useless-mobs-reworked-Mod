"""Living Axolotl (V2 rules, docs/UMR_V2_PLAN.md).

Base = vanilla 1.20.1 AxolotlModel converted to geo (faces -Z, left = +X): flat 8x4x10 body with a
dorsal fin plane, 8x5x5 head, top gill fringe, side gills, legs and tail as thin planes; colours
from vanilla axolotl_lucy.png. Natural reference (Ambystoma mexicanum, leucistic): three pairs of
feathery gill rami on red stalks, wide smiling mouth, small dark eyes, four toes in front and
five behind, a tail of muscle with a fin all round it, a fin crest from the neck along the back.
Refinements: a hinged jaw (Mobliste "Blasenstoss" water shot), three gill rami per side with
fringed planes, legs with upper/lower parts and toe planes, a muscular tail in two segments.
Gaits: walk (salamander S-wave with diagonal legs) and swim (legs folded, tail drives).
"""
from __future__ import annotations

import math

from surface import hash01, hexc, surface_material
from umr_mob import Bone, box, clip, cycle, death_topple, hurt_flinch, kf, mirror, strike, wave

PINK_LIGHT, PINK, PINK_MID, PINK_SHADE, PINK_DEEP = "#fde0f0", "#fbc1e3", "#f3add6", "#e384bc", "#c8629e"
GILL, GILL_LIGHT, GILL_DARK, GILL_STALK = "#e26196", "#f27093", "#a62d74", "#d64e8a"
FIN, FIN_RAY, EYE, MOUTH = "#f8cfe6", "#e8a2cb", "#1a0f14", "#b14283"


def bones() -> list[Bone]:
    core = [
        Bone("root", None, (0, 0, 0)),
        Bone("body", "root", (0, 4, 1), cubes=[box(-4, 2, -4, 8, 4, 10)]),
        Bone("dorsal_fin", "body", (0, 6, 1), cubes=[box(0, 6, -3, 0, 2, 9)]),
        Bone("head", "body", (0, 4, -4), cubes=[box(-4, 3, -9, 8, 4, 5)]),
        Bone("jaw", "head", (0, 3, -5), cubes=[box(-3.5, 2, -8.5, 7, 1, 4)]),
        Bone("gills_top", "head", (0, 7, -5), rotation=(-12, 0, 0), cubes=[box(-3, 7, -5, 6, 2, 0)]),
        Bone("tail", "body", (0, 4, 6), cubes=[box(-1, 3, 6, 2, 2, 6), box(0, 2, 6, 0, 5, 6)]),
        Bone("tail_2", "tail", (0, 4, 12), cubes=[box(-0.5, 3.5, 12, 1, 1, 6), box(0, 2.5, 12, 0, 4, 7)]),
    ]
    left = []
    for k, (y, rz) in enumerate(((8.5, -38), (6.5, -12), (4.5, 14))):  # three gill rami per side
        stalk = f"gill_left_{k}"
        left += [Bone(stalk, "head", (4, y, -5.5), rotation=(0, -20, rz), cubes=[box(4, y - 0.5, -6, 3, 1, 1)]),
                 Bone(f"{stalk}_fronds", stalk, (5.5, y, -5.5), cubes=[box(4.5, y - 1.5, -5.5, 3, 3, 0)])]
    for z, label in ((-2.5, "front"), (4.5, "back")):
        upper = f"leg_{label}_left"
        left += [Bone(upper, "body", (4, 3, z), cubes=[box(4, 2.5, z - 0.5, 2, 1, 1)]),
                 Bone(f"{upper}_lower", upper, (5.5, 3, z), cubes=[box(5, 0.5, z - 0.5, 1, 2, 1)]),
                 Bone(f"paw_{label}_left", f"{upper}_lower", (5.5, 0.5, z), cubes=[box(4.5, 0.01, z - 1.5, 3, 0, 2)])]
    return core + left + mirror(left)


# ---------------------------------------------------------------- texture
def _skin(p, n, lo, hi):
    x, y, z = p
    if n[1] < 0:
        return hexc(PINK_LIGHT)
    speck = hash01(math.floor(x * 2), math.floor(y * 2), math.floor(z * 2), 4) < 0.06
    if n[1] > 0:
        return hexc(PINK_MID if speck else PINK)
    t = (y - lo) / max(1e-6, hi - lo)
    if speck and t > 0.4:
        return hexc(PINK_SHADE)
    return hexc(PINK_LIGHT if t < 0.3 else PINK if t < 0.75 else PINK_MID)


def _fin(p, n, along: float, edge: bool):
    if edge:
        return hexc(PINK_SHADE)
    return hexc(FIN_RAY if int(along) % 3 == 0 else FIN)


def _paint(bone: str, p, n):
    x, y, z = p
    ax = abs(x)
    if bone == "body":
        return _skin(p, n, 2, 6)
    if bone == "dorsal_fin":
        return _fin(p, n, z, y > 7.5)
    if bone == "head":
        if n[2] < 0:  # face: wide smile and small dark eyes
            if 4.6 < y < 5.6 and 2.4 < ax < 3.4:
                return hexc(EYE) if not (ax < 2.65 and y > 5.35) else hexc(PINK_LIGHT)
            if abs(y - (3.6 + 0.12 * ax * ax)) < 0.2 and ax < 3.6:
                return hexc(MOUTH)
            return hexc(PINK_LIGHT if y < 4.2 else PINK)
        if n[0] != 0 and z < -7.5 and 4.6 < y < 5.6:
            return hexc(EYE)  # eye seen from the side
        return _skin(p, n, 3, 7)
    if bone == "jaw":
        return hexc(MOUTH if n[1] > 0 else PINK_LIGHT)
    if bone == "gills_top":
        if int((x + 4) * 2) % 2 == 1 and y > 7.6:
            return None  # fringed edge
        return hexc(GILL_LIGHT if y > 8.4 else GILL)
    if bone.startswith("gill_") and bone.endswith("_fronds"):
        u = (ax - 4.5)
        if int(u * 2) % 2 == 1 and abs(y - round(y)) < 0.25:
            return None  # gaps between filaments
        return hexc(GILL_LIGHT if u > 2.2 else GILL if int(u * 2) % 2 == 0 else GILL_DARK)
    if bone.startswith("gill_"):
        return hexc(GILL_STALK)
    if bone in ("tail", "tail_2"):
        if ax > 0.01 or n[0] == 0:  # muscle core
            return _skin(p, n, 2.5, 5)
        top = y > (6.6 if bone == "tail" else 6.1) or y < (2.4 if bone == "tail" else 2.9)
        return _fin(p, n, z, top or (bone == "tail_2" and z > 18.5))
    if bone.startswith("paw_"):
        u = ax - 4.5
        toes = 4 if "front" in bone else 5
        zf = z - (-4.0 if "front" in bone else 3.0)
        if zf < 0.9 and int(u * toes / 3 * 2) % 2 == 1:
            return None  # gaps between the toes
        return hexc(PINK_SHADE if zf < 0.6 else PINK_MID)
    if bone.startswith("leg_"):
        return hexc(PINK_MID if n[1] >= 0 else PINK)
    return hexc(PINK)


# ---------------------------------------------------------------- animation
def _gills(period: float, amp: float, base: float = 0.0) -> dict:
    out = {"gills_top": {"rotation": cycle(period, 12, lambda ph: [base + amp * 0.6 * wave(ph), 0, 0])}}
    for k in range(3):
        for side, s in (("left", 1), ("right", -1)):
            out[f"gill_{side}_{k}"] = {"rotation": cycle(period, 12, lambda ph, k=k, s=s:
                                                         [0, s * (-base - amp * 0.5 * wave(ph, 0.1 * k)), s * amp * wave(ph, 0.12 * k)])}
    return out


def clips() -> dict:
    idle = _gills(2.4, 8)
    idle["body"] = {"scale": cycle(2.4, 12, lambda ph: [1 + 0.02 * wave(ph), 1 + 0.03 * wave(ph), 1])}
    idle["tail"] = {"rotation": cycle(4.8, 12, lambda ph: [0, 6 * wave(ph), 0])}
    idle["tail_2"] = {"rotation": cycle(4.8, 12, lambda ph: [0, 9 * wave(ph, 0.15), 0])}
    idle["head"] = {"rotation": cycle(4.8, 12, lambda ph: [2 * wave(ph, 0.3), 8 * wave(ph), 0])}

    period = 0.9  # salamander walk: the spine bends in an S, diagonal legs step together
    walk = _gills(period, 10)
    walk["body"] = {"rotation": cycle(period, 12, lambda ph: [0, 9 * wave(ph), 0])}
    walk["head"] = {"rotation": cycle(period, 12, lambda ph: [0, -8 * wave(ph, 0.05), 0])}
    walk["tail"] = {"rotation": cycle(period, 12, lambda ph: [0, -12 * wave(ph, 0.1), 0])}
    walk["tail_2"] = {"rotation": cycle(period, 12, lambda ph: [0, -16 * wave(ph, 0.25), 0])}
    for leg, off, s in (("front_left", 0.0, 1), ("back_right", 0.0, -1), ("front_right", 0.5, -1), ("back_left", 0.5, 1)):
        walk[f"leg_{leg}"] = {"rotation": cycle(period, 12, lambda ph, o=off, s=s: [0, s * 32 * wave(ph, o), s * -10 * max(0.0, wave(ph, o + 0.25))])}
        walk[f"leg_{leg}_lower"] = {"rotation": cycle(period, 12, lambda ph, o=off: [18 * max(0.0, wave(ph, o + 0.25)), 0, 0])}

    swim = _gills(0.8, 14, base=-18)  # gills stream back, legs tuck, the tail drives
    swim["tail"] = {"rotation": cycle(0.8, 12, lambda ph: [0, 22 * wave(ph), 0])}
    swim["tail_2"] = {"rotation": cycle(0.8, 12, lambda ph: [0, 32 * wave(ph, 0.18), 0])}
    swim["body"] = {"rotation": cycle(0.8, 12, lambda ph: [0, -6 * wave(ph, 0.4), 0])}
    for side, s in (("left", 1), ("right", -1)):
        for label in ("front", "back"):
            swim[f"leg_{label}_{side}"] = {"rotation": cycle(0.8, 12, lambda ph, s=s: [0, s * 70, s * -8])}

    bite = strike((0.12, 0.22, 0.3, 0.5), {"head": ([-14, 0, 0], [10, 0, 0], [0, 0, 0]),
                                           "jaw": ([30, 0, 0], [0, 0, 0], [6, 0, 0]),
                                           "body": ([4, 0, 0], [-3, 0, 0], [0, 0, 0])})
    bubble = {"head": {"rotation": kf({0: [0, 0, 0], 0.25: [-10, 0, 0], 0.4: [6, 0, 0], 0.7: [0, 0, 0]})},
              "jaw": {"rotation": kf({0: [0, 0, 0], 0.2: [10, 0, 0], 0.35: [40, 0, 0], 0.5: [36, 0, 0], 0.7: [0, 0, 0]})},
              "body": {"scale": kf({0: [1, 1, 1], 0.25: [1.08, 1.1, 1], 0.4: [0.95, 0.94, 1], 0.7: [1, 1, 1]})}}
    bubble.update({k: v for k, v in _gills(0.35, 22).items()})
    hurt = hurt_flinch("body", 12)
    death = death_topple("root", lift=1, roll=180, length=1.0)
    return {"idle": clip(4.8, idle, loop=True), "walk": clip(period, walk, loop=True), "swim": clip(0.8, swim, loop=True),
            "attack": clip(0.5, bite), "bubble": clip(0.7, bubble), "hurt": hurt, "death": death}


SPEC = {
    "name": "Living Axolotl", "name_de": "Lebendiger Axolotl", "faction": "Living",
    "summary": "Der Vanilla-Axolotl mit echten gefiederten Kiemenästen, Zehen und Flossensaum: läuft mit S-Schwung, schwimmt mit angelegten Beinen und spuckt einen Blasenstoss.",
    "abilities": ["Blasenstoss (kleines Wassergeschoss)", "Biss", "Passiv-aggressiv: verteidigt sich und Unterwasserfreunde"],
    "sounds": [], "triggers": ["bubble"],
    "bones": bones, "clips": clips, "scale": 1.0, "bounds": (2, 1), "density": 2,
    "materials": [("*", surface_material(_paint))],
}
