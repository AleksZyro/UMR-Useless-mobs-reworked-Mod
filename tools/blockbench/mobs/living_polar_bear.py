"""Living Polar Bear: a vanilla Minecraft polar bear with a slightly shaggier coat (VANILLA-PLUS,
29.11.2026; the owner wants every mob to look like Minecraft).

Model (faces -Z, model left = +X): the exact vanilla PolarBearModel 1.20.1 cuboids, sizes and
pivots, laid out unrotated in geo space (vanilla rotates the body part by 90 degrees):
* body: the high rump block 14 x 11 x 14 and the lower chest block 12 x 10 x 12;
* head 7 x 7 x 7 with the 5 x 3 x 3 muzzle and two 2 x 2 x 1 ears (own bones so they can flick);
* hind legs 4 x 10 x 8, front legs 4 x 10 x 6, at the vanilla pivots.
The head and the front legs hang on the body (pivot over the hind hips, like vanilla's body pivot)
so they follow it when the bear rears up; the hind legs stay planted.
Only two additions tell the "living" variant: a shaggy fur fringe (the two body blocks again,
inflated by 0.5 px, only their lowest one or two texel rows painted, ragged) and a short tail stub.

Texture: vanilla texel density (1 texel per model pixel everywhere). The vanilla parts are
sampled 1:1 from polarbear.png (Modelle/References/vanilla_1.20.1); the undersides take vanilla's
own darkest fur tone (#bdb6ac) so the coat is lit from above, the soles get a black pad. Fringe
and tail are painted in the vanilla palette (four creams and greys, no noise).

Clips (vanilla-bear motion): idle (breathing, slow look round, sniff, ear flick), walk (vanilla
diagonal quadruped walk), run (bounding gallop, front and hind pairs together), attack (vanilla
standing pose: rears up on the hind legs, forepaws raised, then the swipe/slam down), charge
(head low lunge with both forepaws), hurt, death (tips over sideways like every vanilla mob).
Hitbox 1.40 x 1.40.
"""
from __future__ import annotations

import math

from surface import VanillaModel, VanillaPart, hexc as _c, texels as _texels
from umr_mob import Bone, box, clip, cycle, kf, to_geo_hd, wave

FUR = 0.5  # the shaggy fringe overlay


# ------------------------------------------------------------------------------------------ model
def bones() -> list[Bone]:
    main, chest = box(-7, 8, -1, 14, 11, 14), box(-6, 8, -13, 12, 10, 12)
    return [
        Bone("root", None, (0, 0, 0)),
        # vanilla body pivot (-2, 9, 12) -> geo (0, 15, 12): over the hind hips
        Bone("body", "root", (0, 15, 12), cubes=[main, chest]),
        Bone("fur", "body", (0, 15, 12), cubes=[main + (FUR,), chest + (FUR,)]),
        Bone("tail", "body", (0, 17, 13), cubes=[box(-1.5, 14, 13, 3, 3, 2)]),
        Bone("head", "body", (0, 14, -16), cubes=[box(-3.5, 10, -19, 7, 7, 7), box(-2.5, 10, -22, 5, 3, 3)]),
        Bone("ear_left", "head", (3.5, 16, -16.5), cubes=[box(2.5, 16, -17, 2, 2, 1)]),
        Bone("ear_right", "head", (-3.5, 16, -16.5), cubes=[box(-4.5, 16, -17, 2, 2, 1)]),
        Bone("leg_front_left", "body", (3.5, 10, -8), cubes=[box(1.5, 0, -10, 4, 10, 6)]),
        Bone("leg_front_right", "body", (-3.5, 10, -8), cubes=[box(-5.5, 0, -10, 4, 10, 6)]),
        Bone("leg_back_left", "root", (4.5, 10, 6), cubes=[box(2.5, 0, 4, 4, 10, 8)]),
        Bone("leg_back_right", "root", (-4.5, 10, 6), cubes=[box(-6.5, 0, 4, 4, 10, 8)]),
    ]


def post_geo(geo: dict) -> None:
    """Vanilla texel density everywhere (1 texel per model pixel), per-face UVs."""
    hd = to_geo_hd(bones(), "geometry.living_polar_bear", 1, bounds=(3, 2.5), sizes=(64, 128, 256))
    geo.clear()
    geo.update(hd)


# ---------------------------------------------------------------------------------------- texture
# vanilla parts exactly as in PolarBearModel.createBodyLayer (texOffs, addBox, pose)
_R = math.pi / 2
BASE = VanillaModel("polarbear.png", [
    VanillaPart("head", (0, 0), (-3.5, -3, -3, 7, 7, 7), (0, 10, -16)),
    VanillaPart("mouth", (0, 44), (-2.5, 1, -6, 5, 3, 3), (0, 10, -16)),
    VanillaPart("ear_right", (26, 0), (-4.5, -4, -1, 2, 2, 1), (0, 10, -16)),
    VanillaPart("ear_left", (26, 0), (2.5, -4, -1, 2, 2, 1), (0, 10, -16), mirror=True),
    VanillaPart("body_main", (0, 19), (-5, -13, -7, 14, 14, 11), (-2, 9, 12), (_R, 0, 0)),
    VanillaPart("body_chest", (39, 0), (-4, -25, -7, 12, 12, 10), (-2, 9, 12), (_R, 0, 0)),
    VanillaPart("leg_back_right", (50, 22), (-2, 0, -2, 4, 10, 8), (-4.5, 14, 6)),
    VanillaPart("leg_back_left", (50, 22), (-2, 0, -2, 4, 10, 8), (4.5, 14, 6)),
    VanillaPart("leg_front_right", (50, 40), (-2, 0, -2, 4, 10, 6), (-3.5, 14, -8)),
    VanillaPart("leg_front_left", (50, 40), (-2, 0, -2, 4, 10, 6), (3.5, 14, -8)),
])

# vanilla polarbear.png palette, light -> dark, plus its near-black
WHITE, CREAM, PALE, GREY, SHADE, BLACK = "#f6f6f6", "#eeeede", "#e6e2de", "#d5d6cd", "#bdb6ac", "#182018"
SHADE_DEEP = "#a9a39a"  # one step below vanilla's darkest fur: the belly between the legs


def _local(cube, p, n):
    """Face-local (i, j, w, h) in pixels: i left->right seen from outside, j top->bottom."""
    (x0, y0, z0), (sx, sy, sz) = cube["origin"], cube["size"]
    if n[2] == -1:
        return int(p[0] - x0), int(y0 + sy - p[1]), sx, sy
    if n[2] == 1:
        return int(x0 + sx - p[0]), int(y0 + sy - p[1]), sx, sy
    if n[0] == 1:
        return int(p[2] - z0), int(y0 + sy - p[1]), sz, sy
    if n[0] == -1:
        return int(z0 + sz - p[2]), int(y0 + sy - p[1]), sz, sy
    return int(p[0] - x0), int(p[2] - z0), sx, sz


def _part(bone: str, cube) -> str:
    if bone == "body":
        return "body_main" if cube["size"][0] == 14 else "body_chest"
    if bone == "head":
        return "head" if cube["size"][0] == 7 else "mouth"
    return bone


# ragged fringe: how many texel rows hang down in each column (a deliberate 1-2-2-1-2-1 rhythm)
RAG = (2, 1, 2, 2, 1, 2, 1, 1, 2, 2, 1, 2)


def _fur(cube, p, n):
    """Overlay: only the lowest one or two rows of the side, front and back faces (the shaggy
    belly fringe); everything else stays transparent."""
    if n[1] != 0:
        return None
    i, j, w, h = _local(cube, p, n)
    k = h - 1 - j  # 0 = lowest row
    length = RAG[(i + (3 if n[0] else 0)) % len(RAG)]
    if k >= length:
        return None
    if n[2] == -1 and cube["size"][0] == 14:
        return None  # the rump's front face is hidden inside the chest
    return _c(GREY if k == 0 and length == 2 else PALE)


def _tail(cube, p, n):
    i, j, w, h = _local(cube, p, n)
    if n[1] == 1:
        return _c(WHITE)
    if n[1] == -1:
        return _c(SHADE)
    if n[2] == 1:
        if j == 0 and i in (0, w - 1):
            return None  # rounded tip
        return _c(PALE if j < h - 1 else GREY)
    return _c(CREAM if j == 0 else PALE if j < h - 1 else GREY)


def _vanilla(bone, cube, p, n):
    part = _part(bone, cube)
    col = BASE.sample(p, n, only=[part])
    if col is None:
        return None
    if n[1] == -1 and sum(col[:3]) > 300:
        i, j, w, h = _local(cube, p, n)
        if bone.startswith("leg_"):
            # sole: vanilla shade with a black pad in the middle
            if 1 <= i <= w - 2 and 1 <= j <= h - 2 and not (i in (1, w - 2) and j in (1, h - 2)):
                return _c(BLACK)
            return _c(SHADE)
        if bone == "body" and 2 <= i <= w - 3 and 2 <= j <= h - 3:
            return _c(SHADE_DEEP)
        return _c(SHADE)  # undersides take vanilla's darkest fur: the coat is lit from above
    return col


def _paint(bone, cube, p, n):
    if bone == "fur":
        return _fur(cube, p, n)
    if bone == "tail":
        return _tail(cube, p, n)
    return _vanilla(bone, cube, p, n)


def _material(painter, cube, name):
    for tx, ty, point, normal in _texels(cube):
        colour = _paint(name, cube, point, normal)
        if colour is not None:
            painter.img.putpixel((tx, ty), colour)


# ------------------------------------------------------------------------------------------ clips
LEGS = ("leg_front_left", "leg_front_right", "leg_back_left", "leg_back_right")
# vanilla QuadrupedModel: right hind with left front, left hind with right front
DIAGONAL = {"leg_front_left": 0.0, "leg_back_right": 0.0, "leg_front_right": 0.5, "leg_back_left": 0.5}


def clips() -> dict:
    # ---- idle: breathing, a slow look round, a sniff, an ear flick, the tail stub wags once
    P = 6.0
    idle = {
        "body": {"scale": cycle(3.0, 12, lambda ph: [1 + 0.01 * wave(ph), 1 + 0.015 * wave(ph), 1])},
        "head": {"rotation": kf({0: [0, 0, 0], 1.2: [4, 12, 0], 2.4: [4, 12, 0], 3.0: [0, 0, 0], 3.4: [-6, 0, 0],
                                 3.55: [-3, 0, 0], 3.7: [-6, 0, 0], 3.85: [-3, 0, 0], 4.2: [0, -10, 0],
                                 5.2: [2, -10, 0], P: [0, 0, 0]})},
        "ear_left": {"rotation": kf({0: [0, 0, 0], 1.6: [0, 0, 0], 1.7: [0, 0, -20], 1.8: [0, 0, 0], P: [0, 0, 0]})},
        "ear_right": {"rotation": kf({0: [0, 0, 0], 4.6: [0, 0, 0], 4.7: [0, 0, 20], 4.8: [0, 0, 0], P: [0, 0, 0]})},
        "tail": {"rotation": kf({0: [0, 0, 0], 2.0: [0, 0, 0], 2.15: [0, 14, 0], 2.3: [0, -14, 0], 2.45: [0, 0, 0], P: [0, 0, 0]})},
    }

    # ---- walk: the vanilla quadruped walk (cos(limbSwing * 0.6662) * 1.4 * amount on the
    # diagonal pairs), the heavy head swings a little and the body rolls with the steps
    T = 1.3
    walk = {leg: {"rotation": cycle(T, 12, lambda ph, o=o: [26 * wave(ph, o + 0.25), 0, 0])} for leg, o in DIAGONAL.items()}
    walk["head"] = {"rotation": cycle(T, 12, lambda ph: [3 * wave(2 * ph), 5 * wave(ph), 0])}
    walk["body"] = {"rotation": cycle(T, 12, lambda ph: [0, 0, 1.5 * wave(ph)]),
                    "position": cycle(T, 12, lambda ph: [0, 0.3 * abs(wave(ph)), 0])}
    walk["tail"] = {"rotation": cycle(T, 12, lambda ph: [0, 8 * wave(ph, 0.2), 0])}

    # ---- run: a bounding gallop, the front pair and the hind pair move (almost) together
    R = 0.6
    run = {}
    for leg, o in (("leg_front_left", 0.0), ("leg_front_right", 0.06), ("leg_back_left", 0.5), ("leg_back_right", 0.56)):
        run[leg] = {"rotation": cycle(R, 12, lambda ph, o=o: [40 * wave(ph, o), 0, 0])}
    run["body"] = {"rotation": cycle(R, 12, lambda ph: [4 * wave(ph, 0.25), 0, 0]),
                   "position": cycle(R, 12, lambda ph: [0, 0.6 * max(0.0, wave(ph, 0.1)), 0])}
    run["head"] = {"rotation": cycle(R, 12, lambda ph: [6 - 4 * wave(ph, 0.25), 0, 0])}  # head low, driving
    run["tail"] = {"rotation": cycle(R, 12, lambda ph: [-10 * wave(ph, 0.3), 0, 0])}

    # ---- attack: the vanilla standing pose (body up by about 0.35 pi round the hind hips,
    # forepaws raised, head kept level), a short hold, then the swipe down onto the target
    A = 1.2
    attack = {
        "body": {"rotation": kf({0: [0, 0, 0], 0.35: [-52, 0, 0], 0.55: [-56, 0, 0], 0.72: [6, 0, 0], 0.82: [3, 0, 0], A: [0, 0, 0]}),
                 "position": kf({0: [0, 0, 0], 0.35: [0, -1.5, 0], 0.55: [0, -1.5, 0], 0.72: [0, -0.5, 0], A: [0, 0, 0]})},
        "head": {"rotation": kf({0: [0, 0, 0], 0.35: [44, 0, 0], 0.55: [40, 0, 0], 0.72: [-6, 0, 0], A: [0, 0, 0]})},
        "leg_front_left": {"rotation": kf({0: [0, 0, 0], 0.35: [-24, 0, -10], 0.55: [-46, 0, -14], 0.72: [26, 0, 0], 0.82: [20, 0, 0], A: [0, 0, 0]})},
        "leg_front_right": {"rotation": kf({0: [0, 0, 0], 0.35: [-18, 0, 10], 0.55: [-40, 0, 14], 0.7: [30, 0, 0], 0.82: [22, 0, 0], A: [0, 0, 0]})},
        "leg_back_left": {"rotation": kf({0: [0, 0, 0], 0.35: [-8, 0, 0], 0.55: [-8, 0, 0], 0.72: [4, 0, 0], A: [0, 0, 0]})},
        "leg_back_right": {"rotation": kf({0: [0, 0, 0], 0.35: [-8, 0, 0], 0.55: [-8, 0, 0], 0.72: [4, 0, 0], A: [0, 0, 0]})},
        "tail": {"rotation": kf({0: [0, 0, 0], 0.35: [30, 0, 0], 0.72: [-10, 0, 0], A: [0, 0, 0]})},
        "ear_left": {"rotation": kf({0: [0, 0, 0], 0.35: [20, 0, 0], 0.72: [0, 0, 0], A: [0, 0, 0]})},
        "ear_right": {"rotation": kf({0: [0, 0, 0], 0.35: [20, 0, 0], 0.72: [0, 0, 0], A: [0, 0, 0]})},
    }

    # ---- charge: head down, both forepaws reach out and the bear lunges forward
    C = 0.7
    charge = {
        "body": {"rotation": kf({0: [0, 0, 0], 0.15: [-10, 0, 0], 0.3: [8, 0, 0], 0.42: [5, 0, 0], C: [0, 0, 0]}),
                 "position": kf({0: [0, 0, 0], 0.15: [0, 0.5, 1.5], 0.3: [0, -0.5, -3], 0.42: [0, -0.3, -2.5], C: [0, 0, 0]})},
        "head": {"rotation": kf({0: [0, 0, 0], 0.15: [-8, 0, 0], 0.3: [16, 0, 0], 0.42: [12, 0, 0], C: [0, 0, 0]})},
        "leg_front_left": {"rotation": kf({0: [0, 0, 0], 0.15: [-50, 0, -6], 0.3: [16, 0, 0], 0.42: [10, 0, 0], C: [0, 0, 0]})},
        "leg_front_right": {"rotation": kf({0: [0, 0, 0], 0.15: [-44, 0, 6], 0.3: [20, 0, 0], 0.42: [12, 0, 0], C: [0, 0, 0]})},
        "leg_back_left": {"rotation": kf({0: [0, 0, 0], 0.15: [-10, 0, 0], 0.3: [30, 0, 0], 0.42: [24, 0, 0], C: [0, 0, 0]})},
        "leg_back_right": {"rotation": kf({0: [0, 0, 0], 0.15: [-10, 0, 0], 0.3: [26, 0, 0], 0.42: [20, 0, 0], C: [0, 0, 0]})},
    }

    # ---- hurt: a jolt back, the head jerks up
    hurt = {
        "body": {"rotation": kf({0: [0, 0, 0], 0.08: [-5, 5, 0], 0.18: [2, -3, 0], 0.3: [0, 0, 0]}),
                 "position": kf({0: [0, 0, 0], 0.08: [0, 0, 1], 0.3: [0, 0, 0]})},
        "head": {"rotation": kf({0: [0, 0, 0], 0.08: [-12, -6, 0], 0.3: [0, 0, 0]})},
    }

    # ---- death: like every vanilla mob it tips over onto its side and stays there; the legs go
    # limp and the head sags
    D = 1.0
    death = {
        "root": {"rotation": kf({0: [0, 0, 0], 0.5: [0, 0, 94], 0.62: [0, 0, 88], D: [0, 0, 90]}),
                 "position": kf({0: [0, 0, 0], 0.5: [0, 7.5, 0], D: [0, 7.5, 0]})},
        "head": {"rotation": kf({0: [0, 0, 0], 0.5: [0, 0, 6], D: [8, 0, 10]})},
        "leg_front_left": {"rotation": kf({0: [0, 0, 0], 0.6: [-8, 0, 0], D: [-12, 0, 6]})},
        "leg_back_left": {"rotation": kf({0: [0, 0, 0], 0.6: [8, 0, 0], D: [12, 0, 6]})},
        "leg_front_right": {"rotation": kf({0: [0, 0, 0], 0.6: [-4, 0, 0], D: [-6, 0, 0]})},
        "leg_back_right": {"rotation": kf({0: [0, 0, 0], 0.6: [4, 0, 0], D: [6, 0, 0]})},
    }

    return {"idle": clip(P, idle, loop=True), "walk": clip(T, walk, loop=True), "run": clip(R, run, loop=True),
            "attack": clip(A, attack), "charge": clip(C, charge), "hurt": clip(0.3, hurt),
            "death": clip(D, death, loop="hold_on_last_frame")}


SPEC = {
    "name": "Living Polar Bear", "name_de": "Lebendiger Eisbär", "faction": "Living",
    "summary": "Ein Minecraft-Eisbär mit etwas zotteligerem Fell und Stummelschwanz. Stürmt im Galopp heran (Sprintangriff) und richtet sich wie der Vanilla-Eisbär zum Prankenhieb auf.",
    "abilities": ["Sprintangriff: Galopp, Aufprall mit 1,5-fachem Schaden und Rückstoss", "Aufrichten und Prankenhieb",
                  "Zotteliger Fellsaum"],
    "sounds": ["polar_bear/ambient", "polar_bear/hurt", "polar_bear/death"], "triggers": ["charge"],
    "density": 1, "post_geo": post_geo, "bones": bones, "clips": clips, "scale": 1.0, "bounds": (3, 2.5),
    "min_contrast": (55, "white fur: vanilla polarbear.png itself measures p5-p95 = 32.9"),
    "materials": [("*", _material)],
}
