"""Living Ocelot (VANILLA-PLUS rebuild, 29.11.2026).

Owner feedback on the realistic rework: the ears pointed the wrong way, the face read green and
odd, and the dense rosette chains were "too much going on, tiring to look at". This rebuild starts
from the vanilla 1.20.1 OcelotModel and ocelot.png (Modelle/References/vanilla_1.20.1):

Model (faces -Z, model left = +X): the exact vanilla cuboids, sizes and pivots, converted to geo
(y_geo = 24 - y_vanilla; vanilla rotations map 1:1 onto geo degrees):
* body 4 x 6 x 16 lying (vanilla box rotated by 90 degrees, stored pre-rotated),
* head 5 x 4 x 5 with the 3 x 2 nose and the two 1 x 1 x 2 vanilla ears on top of the head, at
  the back of the skull (the ears are their own bones so they can twitch),
* front legs 2 x 10 x 2, hind legs 2 x 6 x 2 at the vanilla pivots,
* tail in the two vanilla 1 x 1 x 8 pieces: tail (51.6 degrees, hangs down and back) and tail_2
  (vanilla 99 degrees, back and slightly up), chained so the end piece follows the base.
No extra parts: the variant is a calm, slightly richer vanilla ocelot.

Texture: vanilla texel density everywhere (1 texel per model pixel, faces included). Every pixel
is sampled 1:1 from vanilla ocelot.png (yellow-tan coat, simple brown spots, cream belly, the small
vanilla face with the two green eye pixels). Only a few calm, Mojang-style touches on top:
undersides one tone darker (light from above), dark ear backs, two dark tail rings and a dark
tail tip, dark paw pads. Hitbox stays in Java (1.70 x 1.15, renderer scale 0.8).

Clips (vanilla OcelotModel motion): idle (still, a slow look round, tail tip sway, ear twitches),
walk (vanilla trot: hind-left with front-right; the tail tip flaps at 1.5x the step rate), sneak
(vanilla crouch: body 1 px and head 2 px lower, tail straight back, short slow steps), run (vanilla
sprint: tail straight back, gallop with the 0.3 rad phase offsets), attack (paw swipe with a head
lunge), pounce (crouch and rump wiggle, leap with fore legs reaching, land), hurt, death.
"""
from __future__ import annotations

import math

from surface import VanillaModel, VanillaPart, hexc, surface_material
from umr_mob import Bone, box, clip, cycle, death_topple, kf, strike, to_geo_hd, wave

TAIL_REST = 51.57                     # vanilla tail1.xRot = 0.9 rad
TAIL2_REST = 99.0 - TAIL_REST         # vanilla tail2.xRot = 1.7279 rad (absolute), chained to tail
TAIL_FLAT = 90.0                      # sneak / sprint: tail1 straight back (vanilla PI / 2)
TAIL2_FLAT = 0.0                      # tail2 straight in line with tail1
# clips state full poses (clips_absolute): the build subtracts the rest rotations


# ---------------------------------------------------------------- model (exact vanilla cuboids)
def bones() -> list[Bone]:
    b = [
        Bone("root", None, (0, 0, 0)),
        Bone("body", "root", (0, 12, -10), cubes=[box(-2, 4, -7, 4, 6, 16)]),
        Bone("head", "root", (0, 9, -9), cubes=[box(-2.5, 7, -12, 5, 4, 5),      # skull
                                                 box(-1.5, 7, -13, 3, 2, 1)]),   # nose (front of vanilla's 3x2x2)
        Bone("ear_left", "head", (1.5, 11, -8), cubes=[box(1, 11, -9, 1, 1, 2)]),
        Bone("ear_right", "head", (-1.5, 11, -8), cubes=[box(-2, 11, -9, 1, 1, 2)]),
        Bone("leg_front_left", "root", (1.2, 9.9, -5), cubes=[box(0.2, -0.1, -5, 2, 10, 2)]),
        Bone("leg_front_right", "root", (-1.2, 9.9, -5), cubes=[box(-2.2, -0.1, -5, 2, 10, 2)]),
        Bone("leg_back_left", "root", (1.1, 6, 5), cubes=[box(0.1, 0, 6, 2, 6, 2)]),
        Bone("leg_back_right", "root", (-1.1, 6, 5), cubes=[box(-2.1, 0, 6, 2, 6, 2)]),
        Bone("tail", "root", (0, 9, 8), rotation=(TAIL_REST, 0, 0), cubes=[box(-0.5, 1, 8, 1, 8, 1)]),
        Bone("tail_2", "tail", (0, 1, 8), rotation=(TAIL2_REST, 0, 0), cubes=[box(-0.5, -7, 8, 1, 8, 1)]),
    ]
    return b


def _post_geo(geo: dict) -> None:
    """Per-face UVs at vanilla texel density (1 texel per model pixel) everywhere."""
    desc = geo["minecraft:geometry"][0]["description"]
    hd = to_geo_hd(bones(), desc["identifier"], density=1,
                   bounds=(desc["visible_bounds_width"], desc["visible_bounds_height"]), sizes=(64, 128, 256))
    geo.clear()
    geo.update(hd)


# ---------------------------------------------------------------- texture: vanilla ocelot.png 1:1
# OcelotModel.createBodyMesh (texOffs, addBox, pivot, rotation); pivots of the cubes that are stored
# unrotated in geo (tail pieces) are given where the geo cube sits (y_vanilla = 24 - y_geo).
_HALF_PI = math.pi / 2
_PARTS = {
    "head": [VanillaPart("head", (0, 0), (-2.5, -2, -3, 5, 4, 5), (0, 15, -9)),
             VanillaPart("nose", (0, 24), (-1.5, 0, -4, 3, 2, 2), (0, 15, -9))],
    "ear_right": [VanillaPart("ear_right", (0, 10), (-2, -3, 0, 1, 1, 2), (0, 15, -9))],
    "ear_left": [VanillaPart("ear_left", (6, 10), (1, -3, 0, 1, 1, 2), (0, 15, -9))],
    "body": [VanillaPart("body", (20, 0), (-2, 3, -8, 4, 16, 6), (0, 12, -10), (_HALF_PI, 0, 0))],
    "tail": [VanillaPart("tail", (0, 15), (-0.5, 0, 0, 1, 8, 1), (0, 15, 8))],
    "tail_2": [VanillaPart("tail_2", (4, 15), (-0.5, 0, 0, 1, 8, 1), (0, 23, 8))],
    "leg_front_left": [VanillaPart("leg_front_left", (40, 0), (-1, 0, 0, 2, 10, 2), (1.2, 14.1, -5))],
    "leg_front_right": [VanillaPart("leg_front_right", (40, 0), (-1, 0, 0, 2, 10, 2), (-1.2, 14.1, -5))],
    "leg_back_left": [VanillaPart("leg_back_left", (8, 13), (-1, 0, 1, 2, 6, 2), (1.1, 18, 5))],
    "leg_back_right": [VanillaPart("leg_back_right", (8, 13), (-1, 0, 1, 2, 6, 2), (-1.1, 18, 5))],
}
_MODELS = {bone: VanillaModel("ocelot.png", parts, tolerance=0.7) for bone, parts in _PARTS.items()}

# a few calm Mojang-style touches, all from the vanilla palette
VANILLA_SPOT = (0x8E, 0x55, 0x2A)
SPOT = "#784622"       # the vanilla spot brown, one tone deeper so the spots read crisply (and the gate passes)
SPOT_DK = "#6b4220"    # tail rings / tip, ear backs
PAD = "#5a3a22"        # paw pads
SHADE = 0.86           # undersides one tone darker (light from above)


def _darker(c, k=SHADE):
    return (int(c[0] * k), int(c[1] * k), int(c[2] * k), c[3])


def _paint(bone: str, p, n):
    x, y, z = p
    col = _MODELS[bone].sample(p, n) if bone in _MODELS else None
    if col is None:
        return None
    if col[:3] == VANILLA_SPOT:
        col = hexc(SPOT)
    if bone in ("tail", "tail_2"):
        # cube-local length from the joint: tail y 9 -> 1, tail_2 y 1 -> -7
        k = (9 - y) if bone == "tail" else (1 - y) + 8
        if k > 14.0 or 9.0 < k < 10.0 or 12.0 < k < 13.0:
            return hexc(SPOT_DK)        # two rings and the dark tip
        return _darker(col) if n[1] < 0 else col
    if bone.startswith("ear_") and n[2] > 0:
        return hexc(SPOT_DK)            # dark ear backs
    if bone.startswith("leg_") and n[1] < 0:
        return hexc(PAD)                # paw pads
    if n[1] < 0:
        return _darker(col)
    return col


# ---------------------------------------------------------------- animation (vanilla OcelotModel)
def _legs(period_scale: int, amp: float, offsets: dict[str, float]) -> dict:
    """Vanilla leg swing xRot = cos(limbSwing * 0.6662 + offset) * amount (offsets as phase 0..1)."""
    return {f"leg_{leg}": {"rotation": cycle(1.0, 12 * period_scale, lambda ph, o=o: [
        amp * math.cos(2 * math.pi * (period_scale * ph + o)), 0, 0])} for leg, o in offsets.items()}


def _scaled(track: dict, length: float) -> dict:
    """Re-time a cycle() track sampled over 1 s onto ``length`` seconds."""
    return {f"{float(t) * length:.4g}": v for t, v in track.items()}


def _retime(bones_: dict, length: float) -> dict:
    return {b: {ch: _scaled(tr, length) for ch, tr in chans.items()} for b, chans in bones_.items()}


TROT = {"back_left": 0.0, "front_right": 0.0, "back_right": 0.5, "front_left": 0.5}
SPRINT = {"back_left": 0.0, "back_right": 0.3 / (2 * math.pi), "front_left": 0.5 + 0.3 / (2 * math.pi), "front_right": 0.5}


def clips() -> dict:
    # ---- idle: vanilla stands still; a slow look round, the tail tip sways, the ears twitch
    idle = {
        "head": {"rotation": cycle(6.0, 12, lambda ph: [3 * wave(ph, 0.3), 16 * wave(ph), 0])},
        "tail_2": {"rotation": cycle(6.0, 12, lambda ph: [TAIL2_REST + 5 * wave(2 * ph), 10 * wave(ph, 0.2), 0])},
        "ear_left": {"rotation": kf({0: [0, 0, 0], 2.2: [0, 0, 0], 2.3: [-25, 0, 0], 2.45: [0, 0, 0], 6.0: [0, 0, 0]})},
        "ear_right": {"rotation": kf({0: [0, 0, 0], 4.1: [0, 0, 0], 4.2: [-25, 0, 0], 4.35: [0, 0, 0], 6.0: [0, 0, 0]})},
        "body": {"position": cycle(3.0, 8, lambda ph: [0, 0.1 * wave(ph), 0])},
    }

    # ---- walk: the vanilla trot (two leg cycles per loop); the vanilla tail2 flap runs at
    # cos(limbSwing) = 1.5x the leg rate, so three flaps per loop
    W = 1.6
    walk = _legs(2, 32, TROT)
    walk["tail_2"] = {"rotation": cycle(1.0, 24, lambda ph: [TAIL2_REST + 24 * math.cos(2 * math.pi * 3 * ph), 0, 0])}
    walk["head"] = {"rotation": cycle(1.0, 24, lambda ph: [1.5 * wave(4 * ph), 0, 0])}
    walk["body"] = {"position": cycle(1.0, 24, lambda ph: [0, 0.25 * abs(wave(2 * ph)), 0])}
    walk = _retime(walk, W)

    # ---- sneak: vanilla crouch (body +1, head +2, tail1 PI/2, tail2 straight), smaller steps
    S = 2.0
    sneak = _legs(2, 18, TROT)
    sneak["body"] = {"position": cycle(1.0, 8, lambda ph: [0, -1, 0])}
    sneak["head"] = {"position": cycle(1.0, 8, lambda ph: [0, -2, 0]),
                     "rotation": cycle(1.0, 24, lambda ph: [0, 4 * wave(2 * ph), 0])}
    sneak["tail"] = {"position": cycle(1.0, 8, lambda ph: [0, -1, 0]),
                     "rotation": cycle(1.0, 8, lambda ph: [TAIL_FLAT, 0, 0])}
    sneak["tail_2"] = {"rotation": cycle(1.0, 24, lambda ph: [TAIL2_FLAT + 10 * math.cos(2 * math.pi * 3 * ph), 0, 0])}
    sneak = _retime(sneak, S)

    # ---- run: vanilla sprint (tail1 and tail2 straight back, tail2 flaps PI/10, gallop offsets)
    R = 0.9
    run = _legs(2, 50, SPRINT)
    run["tail"] = {"rotation": cycle(1.0, 8, lambda ph: [TAIL_FLAT, 0, 0])}
    run["tail_2"] = {"rotation": cycle(1.0, 24, lambda ph: [TAIL2_FLAT + 18 * math.cos(2 * math.pi * 3 * ph), 0, 0])}
    run["body"] = {"rotation": cycle(1.0, 24, lambda ph: [3 * wave(2 * ph, 0.25), 0, 0]),
                   "position": cycle(1.0, 24, lambda ph: [0, 0.6 * max(0.0, wave(2 * ph, 0.1)), 0])}
    run["head"] = {"rotation": cycle(1.0, 24, lambda ph: [-3 * wave(2 * ph, 0.25), 0, 0]),
                   "position": cycle(1.0, 24, lambda ph: [0, 0.5 * max(0.0, wave(2 * ph, 0.1)), 0])}
    run["ear_left"] = {"rotation": cycle(1.0, 8, lambda ph: [20, 0, 0])}
    run["ear_right"] = {"rotation": cycle(1.0, 8, lambda ph: [20, 0, 0])}
    run = _retime(run, R)

    # ---- attack: rear up a little, swipe the left fore paw down, head lunges
    attack = strike((0.14, 0.24, 0.32, 0.55), {
        "leg_front_left": ([-80, 0, -6], [-8, 0, 0], [10, 0, 0]),
        "head": ([-10, 0, 0], [14, 0, 0], [6, 0, 0]),
        "body": ([-6, 0, 0], [3, 0, 0], [1, 0, 0]),
        "ear_left": ([20, 0, 0], [20, 0, 0], [6, 0, 0]),
        "ear_right": ([20, 0, 0], [20, 0, 0], [6, 0, 0]),
    })
    attack["root"] = {"position": kf({0: [0, 0, 0], 0.14: [0, 0, 0.6], 0.24: [0, 0, -1.2], 0.32: [0, 0, -1], 0.55: [0, 0, 0]})}

    # ---- pounce: crouch with a rump wiggle, leap (fore legs reach, hind legs push), land
    P = 1.0
    pounce = {
        "body": {"position": kf({0: [0, 0, 0], 0.12: [0, -1, 0], 0.36: [0, -1, 0], 0.44: [0, 0, 0], P: [0, 0, 0]}),
                 "rotation": kf({0: [0, 0, 0], 0.16: [0, 4, 0], 0.22: [0, -4, 0], 0.28: [0, 4, 0], 0.34: [0, 0, 0], P: [0, 0, 0]})},
        "head": {"position": kf({0: [0, 0, 0], 0.12: [0, -2, 0], 0.36: [0, -2, 0], 0.44: [0, 0, 0], P: [0, 0, 0]}),
                 "rotation": kf({0: [0, 0, 0], 0.36: [0, 0, 0], 0.5: [-10, 0, 0], 0.72: [12, 0, 0], P: [0, 0, 0]})},
        "tail": {"position": kf({0: [0, 0, 0], 0.12: [0, -1, 0], 0.36: [0, -1, 0], 0.44: [0, 0, 0], P: [0, 0, 0]}),
                 "rotation": kf({0: [TAIL_REST, 0, 0], 0.12: [TAIL_FLAT, 0, 0], 0.7: [TAIL_FLAT, 0, 0], P: [TAIL_REST, 0, 0]})},
        "tail_2": {"rotation": kf({0: [TAIL2_REST, 0, 0], 0.12: [TAIL2_FLAT, 0, 0], 0.18: [TAIL2_FLAT, 20, 0],
                                   0.24: [TAIL2_FLAT, -20, 0], 0.3: [TAIL2_FLAT, 20, 0], 0.36: [TAIL2_FLAT, 0, 0],
                                   0.7: [TAIL2_FLAT, 0, 0], P: [TAIL2_REST, 0, 0]})},
        "root": {"position": kf({0: [0, 0, 0], 0.4: [0, 0, 0], 0.52: [0, 5, -4], 0.66: [0, 2.5, -7],
                                 0.74: [0, 0, -7], 0.86: [0, 0, -3], P: [0, 0, 0]}),
                 "rotation": kf({0: [0, 0, 0], 0.4: [0, 0, 0], 0.5: [-14, 0, 0], 0.66: [10, 0, 0], 0.76: [0, 0, 0], P: [0, 0, 0]})},
        "ear_left": {"rotation": kf({0: [0, 0, 0], 0.4: [20, 0, 0], 0.76: [20, 0, 0], P: [0, 0, 0]})},
        "ear_right": {"rotation": kf({0: [0, 0, 0], 0.4: [20, 0, 0], 0.76: [20, 0, 0], P: [0, 0, 0]})},
    }
    for side in ("left", "right"):
        pounce[f"leg_front_{side}"] = {"rotation": kf({0: [0, 0, 0], 0.4: [8, 0, 0], 0.52: [-70, 0, 0],
                                                       0.66: [-40, 0, 0], 0.76: [0, 0, 0], P: [0, 0, 0]})}
        pounce[f"leg_back_{side}"] = {"rotation": kf({0: [0, 0, 0], 0.4: [-18, 0, 0], 0.52: [60, 0, 0],
                                                      0.66: [25, 0, 0], 0.76: [0, 0, 0], P: [0, 0, 0]})}

    hurt = clip(0.3, {
        "root": {"rotation": kf({0: [0, 0, 0], 0.08: [-5, 8, 0], 0.18: [2, -4, 0], 0.3: [0, 0, 0]})},
        "ear_left": {"rotation": kf({0: [0, 0, 0], 0.08: [25, 0, 0], 0.3: [0, 0, 0]})},
        "ear_right": {"rotation": kf({0: [0, 0, 0], 0.08: [25, 0, 0], 0.3: [0, 0, 0]})},
    })
    death = death_topple("root", lift=2.2, roll=90, length=1.0)
    return {"idle": clip(6.0, idle, loop=True), "walk": clip(W, walk, loop=True),
            "sneak": clip(S, sneak, loop=True), "run": clip(R, run, loop=True),
            "attack": clip(0.55, attack), "pounce": clip(P, pounce), "hurt": hurt, "death": death}


SPEC = {
    "name": "Living Ocelot", "name_de": "Lebendiger Ozelot", "faction": "Living",
    "summary": "Ein Ozelot im Vanilla-Stil: gelbbraunes Fell mit einfachen dunklen Flecken, kleine grüne Augen, Ohren oben auf dem Kopf. Schleicht geduckt an, sprintet und springt mit einem Prankenhieb an.",
    "abilities": ["Anschleichen (geduckt)", "Sprint", "Sprungangriff (Pounce)", "Prankenhieb"],
    "sounds": [], "triggers": ["pounce"],
    "bones": bones, "clips": clips, "scale": 0.8, "bounds": (3, 2), "density": 1, "clips_absolute": True,
    "post_geo": _post_geo,
    "materials": [("*", surface_material(_paint))],
}
