"""Living Ocelot (V2 rules, docs/UMR_V2_PLAN.md).

Design reference: Andrin's Minecraft-native ocelot concept
(Modelle/References/ocelot-native-v3/ocelot-anatomy-concept-v1.png, six views in
ocelot-six-views-v1) and the fur study v2 (restrained tan ochre #C49A59, ivory #DDD0AD, about five
broken elongated rosettes per flank square, slim leg spots, calm unspotted areas).
Natural reference (Leopardus pardalis): chain rosettes along the flanks, cream chest bib and belly,
white eye ring with dark tear stripe, two cheek stripes, dark ear backs with a pale spot, ringed
tail with a dark tip, dark paw pads.

Build: ribcage and narrower hips as one silhouette (no side shields), short thick neck, head with
cheek volumes, split cream muzzle and a hinged jaw, small forward block ears, legs in three rigid
groups (upper, lower, paw) with elbow and hock bends, wide three-toed paws, six-part tail.
Layers: a chest-bib fur layer and a cheek ruff layer (inflated overlays like a player's second
skin layer). Gaits: sneak (vanilla crouch while stalking), walk, run (vanilla sprint, rotary gallop).
Faces -Z, model left = +X. Hitbox 1.45 x 0.90, renderer scale 0.8.
"""
from __future__ import annotations

import math

from surface import cell_spots, hash01, hexc, surface_material
from umr_mob import Bone, box, clip, cycle, death_topple, hurt_flinch, kf, mirror, natural_quad, strike, wave

TAN_DARK, TAN, TAN_LIGHT = "#a97d43", "#c49a59", "#d3ad6c"
IVORY, IVORY_LIGHT, IVORY_DARK = "#ddd0ad", "#eae1c6", "#c9b98f"
MARK, MARK_MID, ROSETTE_IN = "#3f2414", "#6b3f20", "#a5763c"
EAR_BACK, EAR_IN, NOSE, PAD = "#3a2416", "#d9a08e", "#7a3f30", "#5e3a2c"
IRIS, IRIS_LIGHT, PUPIL = "#3e9a3c", "#7ccf62", "#10180f"
TAIL = ("tail", "tail_2", "tail_3", "tail_4", "tail_5", "tail_6")


def bones() -> list[Bone]:
    core = [
        Bone("root", None, (0, 0, 0)),
        Bone("body", "root", (0, 12, 0), cubes=[box(-3.5, 8, -10, 7, 8, 11)]),
        Bone("chest_layer", "body", (0, 12, 0), cubes=[box(-3.5, 8, -10, 7, 8, 11, inflate=0.3)]),
        Bone("hips", "body", (0, 12, 1), cubes=[box(-3, 9, 1, 6, 6, 9)]),
        Bone("neck", "body", (0, 13, -10), rotation=(-12, 0, 0), cubes=[box(-2.5, 10, -13, 5, 6, 4)]),
        Bone("head", "neck", (0, 14.5, -13), rotation=(12, 0, 0), cubes=[box(-3.5, 12, -19, 7, 6, 6), box(-1.5, 12.5, -20, 3, 2, 1)]),
        Bone("head_layer", "head", (0, 14.5, -13), cubes=[box(-3.5, 12, -19, 7, 6, 6, inflate=0.3)]),
        Bone("jaw", "head", (0, 12.5, -18.5), cubes=[box(-1, 11.5, -19.8, 2, 1, 2)]),
    ]
    tail_rot = (-32, -8, -4, 6, 10, 8)
    for i, name in enumerate(TAIL):
        z = 9.5 + 3 * i
        core.append(Bone(name, "hips" if i == 0 else TAIL[i - 1], (0, 14, z), rotation=(tail_rot[i], 0, 0),
                         cubes=[box(-1, 13, z, 2, 2, 3)]))
    left = [
        Bone("ear_left", "head", (2.5, 18, -16), rotation=(0, 0, -8), cubes=[box(1.5, 18, -16.5, 2, 2, 1)]),
        Bone("leg_front_left", "body", (1.9, 13, -6), rotation=(-6, 0, 0), cubes=[box(0.4, 6, -7.5, 3, 7, 3)]),
        Bone("leg_front_left_lower", "leg_front_left", (1.9, 6.5, -6), rotation=(8, 0, 0), cubes=[box(0.4, 2, -7, 3, 5, 3)]),
        Bone("paw_front_left", "leg_front_left_lower", (1.9, 2.5, -5.5), rotation=(-2, 0, 0), cubes=[box(0.4, 0, -8.5, 3, 2, 4)]),
        Bone("leg_back_left", "hips", (1.7, 13, 5), rotation=(14, 0, 0), cubes=[box(0.2, 7, 2.5, 3, 7, 5)]),
        Bone("leg_back_left_lower", "leg_back_left", (1.7, 7.5, 6.5), rotation=(-30, 0, 0), cubes=[box(0.2, 2, 5.5, 3, 6, 3)]),
        Bone("paw_back_left", "leg_back_left_lower", (1.7, 2.5, 7), rotation=(16, 0, 0), cubes=[box(0.2, 0, 4.5, 3, 2, 4)]),
    ]
    return core + left + mirror(left)


# ---------------------------------------------------------------- texture
def _wobble(z: float, y: float = 0.0) -> float:
    return 0.35 * math.sin(z * 0.9 + y) + 0.25 * math.sin(z * 2.1 + 1.3)


def _rosettes(p, n, cell: float, salt: int, density: float = 0.95):
    """Bold broken rosettes like the concept (2-3 px across, stretched along the body): dark broken
    ring around a warm tan centre, some solid spots; a few cells stay empty for calm fur."""
    s_ = [math.floor(c) + 0.5 for c in p]  # one decision per model pixel (2x2 texels)
    q = (s_[0], s_[1] / 1.1, s_[2] / 2.0)  # chains stretched along the body like the real coat
    d, cid = cell_spots(q, cell, jitter=0.28, salt=salt)
    if hash01(cid, salt, 1) > density:
        return None
    if hash01(cid, salt, 2) > 0.65:
        return hexc(MARK) if d < 0.3 else None  # solid spot
    if d < 0.2:
        return hexc(ROSETTE_IN)
    if d < 0.42:
        gap = hash01(int(s_[0]), int(s_[1]), int(s_[2]), cid) < 0.2
        return None if gap else hexc(MARK)
    return None


def _coat(p, n, bottom: float, top: float):
    """Tan coat with a darker spine, ivory belly; the borders wobble instead of forming bands."""
    x, y, z = p
    if n[1] < 0:
        return hexc(IVORY_LIGHT if abs(x) < 1.5 else IVORY)
    if n[1] > 0:
        return hexc(TAN_DARK if abs(x) < 1.2 + 0.3 * math.sin(z * 1.3) else TAN)
    t = (y - bottom) / (top - bottom) + 0.08 * _wobble(z, y)
    if t < 0.16:
        return hexc(IVORY)
    if t < 0.26:
        return hexc(IVORY_DARK if hash01(int(z * 2), int(y * 2)) < 0.5 else TAN_LIGHT)
    if t > 0.9:
        return hexc(TAN_DARK)
    return hexc(TAN_LIGHT if t < 0.4 else TAN)


def _eye(ax: float, y: float, side: int, cx: float, cy: float):
    ex, ey = (ax - cx) / 1.05, (y - cy) / 0.55
    r = ex * ex + ey * ey * (1 + 0.8 * ex * ex)
    if r > 1.0:
        return None
    if r > 0.62:
        return hexc(MARK)
    if abs(ex) < 0.14:
        return hexc(PUPIL)
    return hexc(IRIS_LIGHT if ey > 0.2 and ex * side < 0 else IRIS)


def _paint(bone: str, p, n):
    x, y, z = p
    side = 1 if x >= 0 else -1
    ax = abs(x)
    if bone == "body":
        if n[2] < 0:  # chest front: ivory bib framed by tan
            return hexc(IVORY_LIGHT if ax < 2.2 - (y - 8) * 0.12 else TAN_LIGHT)
        return _rosettes(p, n, 2.0, 1) or _coat(p, n, 8, 16)  # about five rosettes per flank square (concept)
    if bone == "hips":
        if n[2] > 0:  # rump
            return hexc(IVORY) if y < 10.5 and ax < 1.6 else (_rosettes(p, n, 2.6, 2, 0.6) or hexc(TAN))
        return _rosettes(p, n, 2.0, 2) or _coat(p, n, 9, 15)
    if bone == "chest_layer":  # soft ivory fringe along the bib and belly edge
        if n[2] < 0 and y < 10.0 and ax < 2.0:
            return hexc(IVORY_LIGHT if int(x * 2) % 3 else IVORY)  # bib tuft
        return None
    if bone == "neck":
        if n[2] < 0 or n[1] < 0 or y < 11.5:
            return hexc(IVORY_LIGHT)
        if n[0] != 0 and abs(y - 13.5 - 0.3 * math.sin(z)) < 0.3:
            return hexc(MARK)  # necklace streak
        return _rosettes(p, n, 2.2, 3, 0.6) or hexc(TAN)
    if bone == "head":
        if z < -19.01:  # muzzle block: split cream muzzle, dark nose, whisker dots
            if n[2] < 0:
                if y > 13.85 and ax < 0.75 - (y - 13.85) * 0.5:
                    return hexc(NOSE)
                if ax < 0.22 and y < 14.0:
                    return hexc(MARK_MID)  # philtrum split
                if 12.9 < y < 13.6 and 0.8 < ax < 1.5 and (int(ax * 4) + int(y * 4)) % 3 == 0:
                    return hexc(MARK_MID)
                return hexc(IVORY_LIGHT)
            if n[1] > 0:
                return hexc(TAN_LIGHT)
            return hexc(IVORY)
        if n[2] < 0:  # face
            eye = _eye(ax, y, side, 1.85, 15.9) if 15.2 < y < 16.6 else None
            if eye:
                return eye
            if 16.45 <= y < 16.75 and 0.9 < ax < 2.9:
                return hexc(MARK)  # brow line above the eye
            if 14.95 < y <= 15.3 and 0.9 < ax < 2.9:
                return hexc(IVORY_LIGHT)  # white eye ring
            if 0.7 < ax < 1.0 and 12.0 < y <= 15.3:
                return hexc(MARK)  # tear stripe
            if y > 16.8 and ax < 1.4 and int((ax + 0.25) * 2) % 2 == 0:
                return hexc(MARK_MID)  # forehead streaks
            if y < 13.2 or (ax > 2.9 and y < 14.5):
                return hexc(IVORY)
            return hexc(TAN_LIGHT if y < 15 else TAN)
        if n[1] < 0:
            return hexc(IVORY_LIGHT)  # chin and throat
        if n[0] != 0:  # sides: two cheek stripes running back from the eye
            if z < -14.5 and (abs(y - 14.6 - (z + 17) * 0.12) < 0.25 or abs(y - 13.6 - (z + 17) * 0.1) < 0.25):
                return hexc(MARK)
            return hexc(IVORY) if y < 13.0 else (_rosettes(p, n, 2.0, 5, 0.6) or hexc(TAN))
        if n[1] > 0 and ax < 1.6 and int((ax + 0.25) * 2) % 2 == 0 and z < -15:
            return hexc(MARK_MID)
        return _rosettes(p, n, 2.0, 5, 0.6) or hexc(TAN if n[2] > 0 else TAN_LIGHT)
    if bone == "head_layer":  # fur ruff around the jaw line
        if n[0] != 0 and y < 12.9 and -18.5 < z < -14.5:
            return hexc(IVORY_LIGHT if int(z * 2) % 3 else IVORY)  # tidy jowl ruff
        return None
    if bone.startswith("cheek_"):
        if n[0] != 0 and abs(y - 14.4 - (z + 17) * 0.12) < 0.25:
            return hexc(MARK)
        return hexc(IVORY_LIGHT if y < 13.5 or n[1] < 0 else TAN_LIGHT)
    if bone == "jaw":
        return hexc(MARK_MID) if n[1] > 0 else hexc(IVORY_LIGHT)
    if bone.startswith("ear_"):
        if n[2] > 0:  # back of the ear: dark with the pale ocelot spot
            return hexc(IVORY_LIGHT) if 18.6 < y < 19.4 and abs(ax - 2.5) < 0.45 else hexc(EAR_BACK)
        if n[2] < 0:  # small pink inner ear framed by tan and a dark tip
            if y > 19.5:
                return hexc(EAR_BACK)
            return hexc(EAR_IN) if abs(ax - 2.5) < 0.45 and y < 19.3 else hexc(TAN_LIGHT)
        return hexc(EAR_BACK)
    if bone in TAIL:
        i = TAIL.index(bone)
        z0 = 9.5 + 3 * i
        if i == 5 and z - z0 > 1.0:
            return hexc(MARK)  # dark tip
        ring = (z - z0) > 1.6
        if n[1] < 0:
            return hexc(IVORY if not ring else MARK_MID)
        return hexc(MARK if ring and i >= 2 else (MARK_MID if ring else TAN))
    if bone.startswith("paw_"):
        front = "front" in bone
        z0 = -8.5 if front else 4.5
        if n[1] < 0:  # soles: three toe pads in front, the big pad behind
            fz, fx = z - z0, (x * side) - (0.4 if front else 0.2)
            if fz < 1.4 and 0.2 < fx < 2.8 and int(fx) != int(fx + 0.35):
                return hexc(IVORY)
            if fz < 1.4 or 2.0 < fz < 3.2:
                return hexc(PAD)
            return hexc(IVORY)
        fx = (x * side) - (0.4 if front else 0.2)
        if n[2] < 0 or (n[1] > 0 and z < z0 + 1.5):
            return hexc(MARK_MID) if abs(fx - 1.0) < 0.15 or abs(fx - 2.0) < 0.15 else hexc(IVORY_DARK)
        if n[1] > 0:
            return hexc(TAN_LIGHT)
        return hexc(IVORY_DARK if y < 1.0 else TAN_LIGHT)
    if bone.startswith("leg_"):
        inside = (n[0] < 0) == (side > 0) and n[0] != 0
        if inside or n[1] < 0:
            return hexc(IVORY)
        lower = bone.endswith("_lower")
        if lower and y < 3.3:
            return hexc(TAN_LIGHT)
        d, cid = cell_spots((p[0], p[1] / 1.6, p[2]), 1.25, jitter=0.3, salt=7)
        if d < 0.24 and hash01(cid, 8) < 0.8:
            return hexc(MARK)  # solid leg spots, smaller towards the paw like the real animal
        return hexc(TAN_LIGHT if n[2] < 0 else TAN)
    return hexc(TAN)


# ---------------------------------------------------------------- animation
def clips() -> dict:
    idle = {"body": {"scale": cycle(3.0, 12, lambda ph: [1 + 0.015 * wave(ph), 1 + 0.02 * wave(ph), 1])},
            "neck": {"rotation": cycle(6.0, 12, lambda ph: [3 * wave(ph, 0.2), 0, 0])},
            "head": {"rotation": cycle(6.0, 12, lambda ph: [2 * wave(ph, 0.3), 18 * wave(ph), 3 * wave(ph, 0.6)])},
            "ear_left": {"rotation": kf({0: [0, 0, 0], 2.2: [0, 0, 0], 2.3: [0, 0, -30], 2.45: [0, 0, 0], 6.0: [0, 0, 0]})},
            "ear_right": {"rotation": kf({0: [0, 0, 0], 4.1: [0, 0, 0], 4.2: [0, 0, 30], 4.35: [0, 0, 0], 6.0: [0, 0, 0]})}}
    for i, t in enumerate(TAIL):  # lazy S-curve sway travelling to the tip
        idle[t] = {"rotation": cycle(3.0, 12, lambda ph, i=i: [2 * wave(ph, 0.1 * i), (4 + 3 * i) * wave(ph, 0.09 * i), 0])}
    walk = natural_quad(0.9, swing=22, knee=26, tail=TAIL, roll=2.0, bob=0.3, head_counter=3)
    for side, off in (("left", 0.0), ("right", 0.5)):
        walk[f"paw_front_{side}"] = {"rotation": cycle(0.9, 12, lambda ph, o=off: [-25 * max(0.0, wave(ph, o + 0.3)), 0, 0])}
        walk[f"paw_back_{side}"] = {"rotation": cycle(0.9, 12, lambda ph, o=off: [-22 * max(0.0, wave(ph, o + 0.05)), 0, 0])}
    walk["hips"] = {"rotation": cycle(0.9, 12, lambda ph: [0, 0, -2 * wave(ph, 0.375)])}

    # Sneak: shoulders up, belly low, head low and level, long slow placed steps, tail low with a twitching tip.
    sneak = natural_quad(1.6, swing=14, knee=38, tail=(), roll=1.0, bob=0.1, head_counter=1)
    sneak["body"]["position"] = cycle(1.6, 12, lambda ph: [0, -2.2 + 0.1 * abs(wave(ph)), 0])
    sneak["neck"] = {"rotation": cycle(1.6, 12, lambda ph: [14, 0, 0])}
    sneak["head"] = {"rotation": cycle(1.6, 12, lambda ph: [-12, 2 * wave(ph), 0])}
    for leg, o in (("leg_front_left", 0.25), ("leg_front_right", 0.75)):
        sneak[leg]["rotation"] = cycle(1.6, 12, lambda ph, o=o: [-14 + 14 * wave(ph, o), 0, 0])
    sneak["tail"] = {"rotation": cycle(1.6, 12, lambda ph: [-14, 2 * wave(ph), 0])}
    sneak["tail_6"] = {"rotation": cycle(0.8, 12, lambda ph: [0, 26 * wave(ph), 0])}

    # Run: rotary gallop (hind pair then fore pair), spine flex, ears back, tail straight out for balance.
    rp = 0.44
    run: dict = {}
    for leg, off in (("back_left", 0.0), ("back_right", 0.08), ("front_left", 0.5), ("front_right", 0.58)):
        run[f"leg_{leg}"] = {"rotation": cycle(rp, 12, lambda ph, o=off: [44 * wave(ph, o), 0, 0])}
        run[f"leg_{leg}_lower"] = {"rotation": cycle(rp, 12, lambda ph, o=off: [40 * max(0.0, wave(ph, o - 0.2)), 0, 0])}
        run[f"paw_{leg}"] = {"rotation": cycle(rp, 12, lambda ph, o=off: [-30 * max(0.0, wave(ph, o + 0.1)), 0, 0])}
    run["body"] = {"rotation": cycle(rp, 12, lambda ph: [5 * wave(ph, 0.25), 0, 0]),
                   "position": cycle(rp, 12, lambda ph: [0, 1.1 * max(0.0, wave(ph, 0.3)), 0])}
    run["hips"] = {"rotation": cycle(rp, 12, lambda ph: [-6 * wave(ph, 0.25), 0, 0])}
    run["neck"] = {"rotation": cycle(rp, 12, lambda ph: [8 + 4 * wave(ph, 0.5), 0, 0])}
    run["head"] = {"rotation": cycle(rp, 12, lambda ph: [-6 - 4 * wave(ph, 0.5), 0, 0])}
    run["tail"] = {"rotation": cycle(rp, 12, lambda ph: [26 + 4 * wave(ph), 0, 0])}
    for t in TAIL[1:]:
        run[t] = {"rotation": cycle(rp, 12, lambda ph: [-3 + 3 * wave(ph, 0.3), 0, 0])}
    run["ear_left"] = {"rotation": cycle(rp, 12, lambda ph: [30, 0, 0])}
    run["ear_right"] = {"rotation": cycle(rp, 12, lambda ph: [30, 0, 0])}

    scratch = strike((0.12, 0.22, 0.3, 0.5), {
        "leg_front_left": ([-35, 0, 10], [-85, 0, 0], [18, 0, 0]),
        "paw_front_left": ([-40, 0, 0], [25, 0, 0], [0, 0, 0]),
        "body": ([-6, -10, 0], [4, 8, 0], [0, 0, 0]),
        "head": ([10, 8, 0], [-6, -4, 0], [0, 0, 0]),
        "jaw": ([28, 0, 0], [10, 0, 0], [0, 0, 0]),
        "ear_left": ([30, 0, 0], [30, 0, 0], [10, 0, 0]),
        "ear_right": ([30, 0, 0], [30, 0, 0], [10, 0, 0])})
    pounce = {"body": {"rotation": kf({0: [0, 0, 0], 0.15: [4, 0, -3], 0.25: [4, 0, 3], 0.32: [6, 0, 0],
                                       0.45: [-22, 0, 0], 0.7: [12, 0, 0], 1.0: [0, 0, 0]}),
                       "position": kf({0: [0, 0, 0], 0.15: [0, -2, 1], 0.32: [0, -2.5, 1], 0.45: [0, 6, -6],
                                       0.7: [0, 0, -7], 1.0: [0, 0, 0]})},
              "head": {"rotation": kf({0: [0, 0, 0], 0.32: [10, 0, 0], 0.45: [18, 0, 0], 0.7: [-12, 0, 0], 1.0: [0, 0, 0]})},
              "jaw": {"rotation": kf({0: [0, 0, 0], 0.4: [38, 0, 0], 0.62: [42, 0, 0], 0.7: [0, 0, 0], 1.0: [0, 0, 0]})},
              "hips": {"rotation": kf({0: [0, 0, 0], 0.08: [0, 0, 6], 0.16: [0, 0, -6], 0.24: [0, 0, 6], 0.32: [0, 0, 0], 1.0: [0, 0, 0]})},
              "tail_6": {"rotation": kf({0: [0, 0, 0], 0.08: [0, 30, 0], 0.16: [0, -30, 0], 0.24: [0, 30, 0],
                                         0.32: [0, 0, 0], 1.0: [0, 0, 0]})}}
    for side in ("left", "right"):
        pounce[f"leg_front_{side}"] = {"rotation": kf({0: [0, 0, 0], 0.32: [25, 0, 0], 0.45: [-80, 0, 0], 0.7: [-25, 0, 0], 1.0: [0, 0, 0]})}
        pounce[f"paw_front_{side}"] = {"rotation": kf({0: [0, 0, 0], 0.45: [-30, 0, 0], 0.7: [10, 0, 0], 1.0: [0, 0, 0]})}
        pounce[f"leg_back_{side}"] = {"rotation": kf({0: [0, 0, 0], 0.32: [-30, 0, 0], 0.45: [55, 0, 0], 0.7: [10, 0, 0], 1.0: [0, 0, 0]})}
        pounce[f"leg_back_{side}_lower"] = {"rotation": kf({0: [0, 0, 0], 0.32: [35, 0, 0], 0.45: [-15, 0, 0], 1.0: [0, 0, 0]})}
    hurt = hurt_flinch("body", 10)
    hurt["bones"]["ear_left"] = {"rotation": kf({0: [0, 0, 0], 0.1: [35, 0, 0], 0.3: [0, 0, 0]})}
    hurt["bones"]["ear_right"] = {"rotation": kf({0: [0, 0, 0], 0.1: [35, 0, 0], 0.3: [0, 0, 0]})}
    death = death_topple("root", lift=3, roll=90, length=1.0)
    return {"idle": clip(6.0, idle, loop=True), "walk": clip(0.9, walk, loop=True),
            "sneak": clip(1.6, sneak, loop=True), "run": clip(rp, run, loop=True),
            "attack": clip(0.5, scratch), "pounce": clip(1.0, pounce), "hurt": hurt, "death": death}


SPEC = {
    "name": "Living Ocelot", "name_de": "Lebendiger Ozelot", "faction": "Living",
    "summary": "Kräftige Raubkatze im Minecraft-Stil: gebrochene Kettenrosetten wie das echte Tier, schleicht geduckt an, sprintet im Galopp und springt mit einem Biss an.",
    "abilities": ["Anschleichen (geduckt)", "Galopp-Sprint", "Sprungbiss (Pounce)", "Prankenkratzer"],
    "sounds": [], "triggers": ["pounce"],
    "bones": bones, "clips": clips, "scale": 0.8, "bounds": (3, 2), "density": 2,
    "materials": [("*", surface_material(_paint))],
}
