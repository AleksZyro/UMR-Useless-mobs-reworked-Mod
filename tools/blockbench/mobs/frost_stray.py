"""Frost Stray (V2 rules, docs/UMR_V2_PLAN.md): rebuilt on the vanilla stray.

Build (faces -Z, left = +X): the vanilla skeleton's thin bones in their exact sizes and places,
painted from the vanilla stray.png (the ribs stay cut out like vanilla), and the vanilla stray
clothing layer (hood and ragged icicle cloak, stray_overlay.png) as inflated outer layers around
them. Frost additions: a crown of ice spikes on the hood and pale blue glowing eye sockets.
Bow: held the way the vanilla skeleton holds it, in the right hand with the grip in the fist; when
it aims, both arms come up level, the bow stands upright, the left hand draws inwards to the face,
the limbs bend and spring back on release. The body turns side-on like an archer.
Hitbox 1.10 x 1.95. Ranged: bow shot ("attack") and a charged ice volley ("volley").
"""
from __future__ import annotations

import math

from surface import VanillaModel, VanillaPart, hash01, hexc, surface_material
from umr_mob import Bone, box, clip, cycle, death_topple, hurt_flinch, kf, strike, wave

STRAY = VanillaModel("stray.png", [
    VanillaPart("head", (0, 0), (-4, -8, -4, 8, 8, 8)),
    VanillaPart("body", (16, 16), (-4, 0, -2, 8, 12, 4)),
    VanillaPart("right_arm", (40, 16), (-1, -2, -1, 2, 12, 2), pivot=(-5, 2, 0)),
    VanillaPart("left_arm", (40, 16), (-1, -2, -1, 2, 12, 2), pivot=(5, 2, 0), mirror=True),
    VanillaPart("right_leg", (0, 16), (-1, 0, -1, 2, 12, 2), pivot=(-2, 12, 0)),
    VanillaPart("left_leg", (0, 16), (-1, 0, -1, 2, 12, 2), pivot=(2, 12, 0), mirror=True),
])
CLOTH = VanillaModel("stray_overlay.png", [
    VanillaPart("head", (0, 0), (-4, -8, -4, 8, 8, 8)),
    VanillaPart("body", (16, 16), (-4, 0, -2, 8, 12, 4)),
    VanillaPart("right_arm", (40, 16), (-3, -2, -2, 4, 12, 4), pivot=(-5, 2, 0)),
    VanillaPart("left_arm", (40, 16), (-3, -2, -2, 4, 12, 4), pivot=(5, 2, 0), mirror=True),
    VanillaPart("right_leg", (0, 16), (-2, 0, -2, 4, 12, 4), pivot=(-1.9, 12, 0)),
    VanillaPart("left_leg", (0, 16), (-2, 0, -2, 4, 12, 4), pivot=(1.9, 12, 0), mirror=True),
], tolerance=0.8)

ICE = ["#5aa6d0", "#8fd3f4", "#bfe9ff", "#eefbff"]
WOOD = ["#5e5668", "#8a8296", "#b2abbd"]  # frost-silvered bow wood
STRING = "#e6f2f6"
EYE = ["#7fd4ff", "#dff6ff"]

PARTS = {"head": "head", "body": "body", "arm_right": "right_arm", "arm_left": "left_arm",
         "leg_right": "right_leg", "leg_left": "left_leg"}


def bones() -> list[Bone]:
    return [Bone("root", None, (0, 0, 0)),
            Bone("body", "root", (0, 12, 0), cubes=[box(-4, 12, -2, 8, 12, 4)]),
            Bone("body_layer", "body", (0, 12, 0), cubes=[box(-4, 12, -2, 8, 12, 4, inflate=0.25)]),
            Bone("head", "body", (0, 24, 0), cubes=[box(-4, 24, -4, 8, 8, 8)]),
            Bone("head_layer", "head", (0, 24, 0), cubes=[box(-4, 24, -4, 8, 8, 8, inflate=0.25)]),
            Bone("ice_crown", "head_layer", (0, 32.25, 0), cubes=[
                box(-0.5, 32.25, -4, 1, 4, 1), box(-2.5, 32.25, -3.5, 1, 3, 1), box(1.5, 32.25, -3.5, 1, 3, 1),
                box(-3.5, 32.25, -1.5, 1, 2, 1), box(2.5, 32.25, -1.5, 1, 2, 1), box(-0.5, 32.25, 2.5, 1, 2, 1)]),
            Bone("arm_right", "body", (-5, 22, 0), cubes=[box(-6, 12, -1, 2, 12, 2)]),
            Bone("arm_right_layer", "arm_right", (-5, 22, 0), cubes=[box(-8, 12, -2, 4, 12, 4, inflate=0.25)]),
            # vanilla bow hold: grip in the fist; at rest the stave lies along Z through the hand, so
            # with the arm raised level it stands upright, string towards the archer (local +Y)
            # The stave is a D-shaped self bow: a thick wrapped grip, each limb in two segments that
            # curve towards the string, frozen recurved tips with nocks; the string runs tip to tip.
            Bone("bow", "arm_right", (-5, 12.5, 0), cubes=[box(-5.5, 11.5, -1.5, 1, 2, 3)]),
            Bone("bow_upper", "bow", (-5, 12.5, -1.5), rotation=(-8, 0, 0), cubes=[box(-5.5, 12, -5.5, 1, 1, 4)]),
            Bone("bow_upper_tip", "bow_upper", (-5, 12.5, -5.5), rotation=(-22, 0, 0), cubes=[
                box(-5.5, 12, -8.5, 1, 1, 3), box(-5.5, 13, -8.5, 1, 1, 1)]),
            Bone("bow_lower", "bow", (-5, 12.5, 1.5), rotation=(8, 0, 0), cubes=[box(-5.5, 12, 1.5, 1, 1, 4)]),
            Bone("bow_lower_tip", "bow_lower", (-5, 12.5, 5.5), rotation=(22, 0, 0), cubes=[
                box(-5.5, 12, 5.5, 1, 1, 3), box(-5.5, 13, 7.5, 1, 1, 1)]),
            Bone("bow_string", "bow", (-5, 14.6, 0), cubes=[box(-5, 14.1, -7.5, 0, 1, 15)]),
            Bone("arm_left", "body", (5, 22, 0), cubes=[box(4, 12, -1, 2, 12, 2)]),
            Bone("arm_left_layer", "arm_left", (5, 22, 0), cubes=[box(4, 12, -2, 4, 12, 4, inflate=0.25)]),
            Bone("leg_right", "root", (-2, 12, 0), cubes=[box(-3, 0, -1, 2, 12, 2)]),
            Bone("leg_right_layer", "leg_right", (-2, 12, 0), cubes=[box(-3.9, 0, -2, 4, 12, 4, inflate=0.25)]),
            Bone("leg_left", "root", (2, 12, 0), cubes=[box(1, 0, -1, 2, 12, 2)]),
            Bone("leg_left_layer", "leg_left", (2, 12, 0), cubes=[box(-0.1, 0, -2, 4, 12, 4, inflate=0.25)])]


# ---------------------------------------------------------------- texture
def _ice(p, n):
    k = hash01(math.floor(p[0] * 4), math.floor(p[1] * 4), math.floor(p[2] * 4), 61)
    if n[1] > 0 or k > 0.9:
        return (hexc(ICE[3]), True)
    return (hexc(ICE[2] if k > 0.45 else ICE[1]), k > 0.75)


def _paint(bone, p, n):
    x, y, z = p
    if bone == "ice_crown":
        return _ice(p, n)
    if bone == "bow_string":
        return hexc(STRING) if abs(y - 14.6) < 0.2 else None
    if bone.startswith("bow"):
        tip = bone.endswith("_tip") and abs(z) > 7.4
        k = hash01(math.floor(z * 4), math.floor(y * 4), 3, 67)
        if tip:
            return _ice(p, n)  # frozen limb tips
        if bone == "bow":
            return hexc(WOOD[0] if math.floor(z * 3) % 2 else "#2a2830")  # leather-wrapped grip
        return hexc(WOOD[2] if n[1] > 0 else WOOD[1] if k < 0.8 else WOOD[0])
    if bone.endswith("_layer"):
        part = PARTS[bone[:-6]]
        c = CLOTH.sample(p, n, (part,))
        if c is None:
            return None
        if n[1] < 0:  # undersides of the rags darker
            return (int(c[0] * 0.8), int(c[1] * 0.8), int(c[2] * 0.85), c[3])
        return c
    c = STRAY.sample(p, n, (PARTS[bone],))
    if c is None:
        return None  # vanilla cut-outs (between the ribs, round the bones) stay open
    if bone == "head" and n[2] < 0:
        lum = 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]
        if 27.0 < y < 30.0 and lum < 90:
            return (hexc(EYE[1] if 28.0 < y < 29.0 and 1.0 < abs(x) < 2.0 else EYE[0]), True)  # frost glow in the sockets
    if n[1] < 0:
        return (int(c[0] * 0.82), int(c[1] * 0.82), int(c[2] * 0.86), c[3])
    return c


def _paint_raid(bone, p, n):
    """Kristallbrecher-Stray (Living-Raid variant): glacier-blue rags studded with ice crystal plates,
    brighter eyes. Same model, so every clip and the bow hold stay identical."""
    c = _paint(bone, p, n)
    if c is None or bone.startswith("bow") or bone == "ice_crown":
        return c
    col, glows = (c if isinstance(c, tuple) and len(c) == 2 and not isinstance(c[0], int) else (c, False))
    if glows:
        return (hexc("#e6fbff"), True)  # eyes burn brighter
    if bone.endswith("_layer") and n[1] >= 0:
        x, y, z = p
        k = hash01(math.floor(x * 1.5), math.floor(y * 1.5), math.floor(z * 1.5), 97)
        if k > 0.78:  # ice crystal plates grown on the rags
            edge = hash01(math.floor(x * 4), math.floor(y * 4), math.floor(z * 4), 98) > 0.7
            return (hexc(ICE[3] if edge else ICE[2]), edge)
        r, g, b, a = col
        return (int(r * 0.62), int(g * 0.78), min(255, int(b * 1.05) + 18), a)  # glacier-blue cloth
    return col


# ---------------------------------------------------------------- animation
def clips() -> dict:
    idle = {"body": {"rotation": cycle(3.0, 8, lambda ph: [1.2 * wave(ph), 0, 0])},
            "head": {"rotation": cycle(4.5, 12, lambda ph: [2 * wave(ph, 0.3), 14 * wave(ph), 2 * wave(ph, 0.6)])},
            "arm_right": {"rotation": cycle(3.0, 8, lambda ph: [-10 + 2 * wave(ph), 0, -2])},
            "arm_left": {"rotation": cycle(3.0, 8, lambda ph: [-2 * wave(ph), 0, 3 + 1.5 * wave(ph)])},
            "ice_crown": {"scale": cycle(3.0, 6, lambda ph: [1, 1 + 0.04 * wave(ph), 1])}}

    # Skeleton walk: loose, light, the arms swing opposite to the legs, the bow arm less.
    period = 1.0
    walk = {"leg_left": {"rotation": cycle(period, 12, lambda ph: [28 * wave(ph), 0, 0])},
            "leg_right": {"rotation": cycle(period, 12, lambda ph: [-28 * wave(ph), 0, 0])},
            "arm_left": {"rotation": cycle(period, 12, lambda ph: [-24 * wave(ph), 0, 3])},
            "arm_right": {"rotation": cycle(period, 12, lambda ph: [-12 + 12 * wave(ph), 0, -2])},
            "body": {"rotation": cycle(period, 12, lambda ph: [2, 4 * wave(ph), 1.5 * wave(ph)])},
            "head": {"rotation": cycle(period, 12, lambda ph: [1.5 * wave(2 * ph), -4 * wave(ph), 0])}}

    # Bow shot like the vanilla skeleton (BOW_AND_ARROW pose), with a real draw and release:
    # both arms level, the left hand draws in to the face, the body turns side-on, the limbs bend.
    draw = strike((0.3, 0.7, 0.76, 1.0), {
        "arm_right": ([-88, 6, 0], [-90, 6, 0], [-84, 4, 0]),
        "arm_left": ([-88, 18, 0], [-86, 34, 0], [-80, 8, -10]),
        "body": ([0, -14, 0], [0, -18, 0], [0, -10, 0]),
        "head": ([-2, 14, 0], [-2, 18, 0], [0, 10, 0]),
        "bow_upper": ([-4, 0, 0], [-14, 0, 0], [6, 0, 0]),
        "bow_lower": ([4, 0, 0], [14, 0, 0], [-6, 0, 0]),
        "leg_left": ([-8, 0, 0], [-10, 0, 0], [-6, 0, 0]),
        "leg_right": ([6, 0, 0], [8, 0, 0], [4, 0, 0])})

    # Ice volley: lift both arms to the sky, the crown flares, then thrust both arms forward.
    volley = {"arm_left": {"rotation": kf({0: [0, 0, 0], 0.5: [-170, 0, 12], 1.2: [-175, 0, 16], 1.4: [-90, 0, 0], 1.7: [0, 0, 0]})},
              "arm_right": {"rotation": kf({0: [0, 0, 0], 0.5: [-170, 0, -12], 1.2: [-175, 0, -16], 1.4: [-90, 0, 0], 1.7: [0, 0, 0]})},
              "ice_crown": {"scale": kf({0: [1, 1, 1], 0.5: [1.15, 1.35, 1.15], 1.2: [1.2, 1.5, 1.2], 1.35: [0.9, 0.8, 0.9], 1.5: [1, 1, 1]})},
              "head": {"rotation": kf({0: [0, 0, 0], 0.5: [-20, 0, 0], 1.2: [-22, 0, 0], 1.4: [10, 0, 0], 1.7: [0, 0, 0]})},
              "body": {"rotation": kf({0: [0, 0, 0], 0.5: [-10, 0, 0], 1.4: [10, 0, 0], 1.7: [0, 0, 0]})},
              "root": {"position": kf({0: [0, 0, 0], 0.5: [0, 1, 0], 1.2: [0, 1.5, 0], 1.4: [0, -0.5, 0], 1.7: [0, 0, 0]})}}
    hurt = hurt_flinch("body", 10)
    death = death_topple("root", lift=3, roll=90, length=1.0)
    death["bones"]["ice_crown"] = {"position": kf({0: [0, 0, 0], 0.5: [0, 2, -1], 1.0: [0, -1, -4]}),
                                   "rotation": kf({0: [0, 0, 0], 1.0: [40, 0, 25]})}
    return {"idle": clip(3.0, idle, loop=True), "walk": clip(period, walk, loop=True), "attack": clip(1.0, draw),
            "volley": clip(1.7, volley), "hurt": hurt, "death": death}


SPEC = {
    "name": "Frost Stray", "name_de": "Frost-Eiswanderer", "faction": "Living",
    "summary": "Vanilla-Streuner mit Eiskrone: dünne Knochen mit echten Rippen, darüber die zerfetzte Eiskutte als Aussenschicht, frostblau leuchtende Augenhöhlen. Hält den Bogen wie ein Vanilla-Skelett, spannt ihn seitlich stehend und lässt die Wurfarme zurückschnellen.",
    "abilities": ["Eisbogen-Schuss mit Verlangsamung", "Aufgeladene Eissalve", "Leuchtende Eiskrone"],
    "sounds": ["frost_stray/ambient", "frost_stray/hurt", "frost_stray/death", "frost_stray/volley"],
    "triggers": ["volley"],
    "density": 4, "bones": bones, "clips": clips, "scale": 1.0, "bounds": (2, 3),
    "face_density": {"head:north": 8},
    "materials": [("*", surface_material(_paint))],
    "texture_variants": {"_raid": [("*", surface_material(_paint_raid))]},
}
