"""Rooted Husk (V2 rules, docs/UMR_V2_PLAN.md): rebuilt on the vanilla husk.

Build (faces -Z, left = +X): the vanilla husk's head, body, arms and legs in their exact vanilla
sizes and positions, painted from the vanilla husk.png, plus the four vanilla outer layers (hat,
jacket, sleeves, trousers) on which roots grow: they climb from the ground up the legs, across the
robe to the shoulder, wrap the head cloth and break out as small root antlers; a root mass bursts
from the back, rootlets spread at the feet. Glowing eye slits.
Weapon: a stone axe held the way vanilla holds a tool: the haft runs through the fist, the head
points forward and up. The chop is a two-handed overhead swing like chopping wood (lift over the
head with the weight on the back foot, swing down with a forward lean).
Motion: a heavy, root-bound shamble: short steps, the body rolls over each foot.
Hitbox 1.10 x 2.15.
"""
from __future__ import annotations

import math

from surface import VanillaModel, VanillaPart, hash01, hexc, surface_material
from umr_mob import Bone, box, clip, cycle, death_topple, hurt_flinch, kf, strike, wave

HUSK = VanillaModel("husk.png", [
    VanillaPart("head", (0, 0), (-4, -8, -4, 8, 8, 8)),
    VanillaPart("body", (16, 16), (-4, 0, -2, 8, 12, 4)),
    VanillaPart("right_arm", (40, 16), (-3, -2, -2, 4, 12, 4), pivot=(-5, 2, 0)),
    VanillaPart("left_arm", (40, 16), (-1, -2, -2, 4, 12, 4), pivot=(5, 2, 0), mirror=True),
    VanillaPart("right_leg", (0, 16), (-2, 0, -2, 4, 12, 4), pivot=(-1.9, 12, 0)),
    VanillaPart("left_leg", (0, 16), (-2, 0, -2, 4, 12, 4), pivot=(1.9, 12, 0), mirror=True),
])

BARK = ["#2a1a0e", "#43291a", "#5e3c22", "#7a5230", "#9a6c40"]
MOSS = ["#3e5a1c", "#5d7f2a", "#86a83a"]
STONE = ["#4a4a4e", "#6a6a6e", "#8a8a8c", "#b4b4b2"]
WOOD = ["#4e3420", "#6e4c2c", "#8c6438"]
EYE = ["#b8e04a", "#e8ff9a"]

# Root strands (geo coordinates, on the outer layers). Each: (points, radius).
ROOTS = [
    # left leg front, from the ground up across the robe to the right shoulder
    ([(2.4, -0.2, -2.3), (1.6, 3.5, -2.3), (2.6, 7.5, -2.3), (1.2, 12.2, -2.3), (-1.0, 16.0, -2.3),
      (-3.0, 20.0, -2.3), (-4.3, 23.0, -1.2), (-6.0, 24.3, -0.5)], 0.55),
    ([(1.2, 12.2, -2.3), (2.8, 15.5, -2.3), (4.3, 17.0, -1.0)], 0.4),
    # right leg back up to the back root mass
    ([(-2.2, -0.2, 2.3), (-2.8, 4.0, 2.3), (-1.6, 9.0, 2.3), (-0.4, 12.5, 2.3), (0.4, 16.0, 2.3)], 0.55),
    ([(0.4, 16.0, 2.3), (-1.5, 20.0, 2.3), (-0.5, 23.6, 2.3), (0.5, 24.3, 0.5)], 0.45),
    ([(0.4, 16.0, 2.3), (3.0, 18.5, 2.3), (4.3, 20.5, 1.0)], 0.4),
    # around the right leg's outer side
    ([(-4.2, 1.0, -1.0), (-4.2, 5.0, 0.5), (-4.2, 9.0, -0.5)], 0.4),
    # right arm (axe arm): a strand spiralling down the sleeve
    ([(-6.0, 24.3, -0.5), (-8.3, 22.0, 0.5), (-8.3, 18.0, -1.0), (-7.0, 15.0, -2.3), (-5.2, 13.0, -2.3)], 0.45),
    # left arm, front of the sleeve
    ([(4.3, 20.5, 1.0), (6.0, 24.3, 0.6), (8.3, 21.0, -0.5), (6.8, 17.0, -2.3), (5.5, 13.5, -2.3)], 0.42),
    # head: roots wrap the cloth and climb to the antlers
    ([(-4.5, 24.5, -2.0), (-4.5, 27.5, 0.5), (-3.5, 32.5, 1.5), (-1.0, 32.5, -0.5), (2.0, 32.5, 1.0),
      (4.5, 30.0, 2.0), (4.5, 26.0, -1.0)], 0.5),
    ([(-2.5, 32.5, -1.0), (-2.5, 32.5, -4.5), (-4.5, 29.0, -4.5)], 0.38),
    ([(2.5, 32.5, -1.0), (1.0, 31.0, -4.5)], 0.32),
]


# Antlers lean outwards: in GeckoLib a positive Z tips a +X (left) upright part outwards.
def bones() -> list[Bone]:
    b = [Bone("root", None, (0, 0, 0)),
         Bone("body", "root", (0, 12, 0), rotation=(5, 0, 0), cubes=[box(-4, 12, -2, 8, 12, 4)]),
         Bone("body_layer", "body", (0, 12, 0), cubes=[box(-4, 12, -2, 8, 12, 4, inflate=0.3)]),
         Bone("back_roots", "body", (0, 18, 2), cubes=[box(-3, 15, 2.25, 6, 6, 1), box(-1.5, 17, 3.25, 3, 3, 1),
                                                       box(1, 20, 2.75, 1, 3, 1), box(-2, 21, 2.75, 1, 2, 1)]),
         Bone("head", "body", (0, 24, 0), rotation=(-6, 0, 0), cubes=[box(-4, 24, -4, 8, 8, 8)]),
         Bone("head_layer", "head", (0, 24, 0), cubes=[box(-4, 24, -4, 8, 8, 8, inflate=0.5)]),
         # root antlers: a gnarled beam with a forward brow tine, a back tine and a forked tip
         Bone("antler_left", "head", (2.5, 32.5, -1), rotation=(-10, 0, 20), cubes=[
             box(2, 32.5, -1.5, 1, 4, 1), box(2, 32.5, -1.5, 2, 1, 1)]),
         Bone("antler_left_brow", "antler_left", (2.5, 33.5, -1.5), rotation=(-35, 0, 0), cubes=[box(2, 33, -4.5, 1, 1, 3)]),
         Bone("antler_left_back", "antler_left", (2.5, 35.5, -0.5), rotation=(30, 0, 0), cubes=[box(2, 35, -0.5, 1, 1, 2)]),
         Bone("antler_left_tip", "antler_left", (2.5, 36.5, -1), rotation=(0, 0, 25), cubes=[
             box(2, 36.5, -1.5, 1, 2, 1), box(2, 38.5, -2.5, 1, 1, 1), box(2, 38.5, -0.5, 1, 1, 1)]),
         Bone("antler_right", "head", (-2.5, 32.5, -1), rotation=(-10, 0, -25), cubes=[
             box(-3, 32.5, -1.5, 1, 5, 1), box(-4, 32.5, -1.5, 2, 1, 1)]),
         Bone("antler_right_brow", "antler_right", (-2.5, 34.5, -1.5), rotation=(-40, 0, 0), cubes=[box(-3, 34, -4.5, 1, 1, 3)]),
         Bone("antler_right_back", "antler_right", (-2.5, 36.5, -0.5), rotation=(25, 0, 0), cubes=[box(-3, 36, -0.5, 1, 1, 2)]),
         Bone("antler_right_tip", "antler_right", (-2.5, 37.5, -1), rotation=(0, 0, -30), cubes=[
             box(-3, 37.5, -1.5, 1, 2, 1), box(-3, 39.5, -2.5, 1, 1, 1)]),
         Bone("arm_right", "body", (-5, 22, 0), cubes=[box(-8, 12, -2, 4, 12, 4)]),
         Bone("arm_right_layer", "arm_right", (-5, 22, 0), cubes=[box(-8, 12, -2, 4, 12, 4, inflate=0.3)]),
         # the haft runs through the fist (vanilla tool hold): butt behind, head forward and up
         Bone("axe", "arm_right", (-6, 13, 0), rotation=(-55, 0, 0), cubes=[
             box(-6.5, 12.5, -14, 1, 1, 18),          # haft: through the fist, butt knob behind
             box(-7, 12, 3.5, 2, 2, 1),               # butt knob
             box(-7, 11.5, -13, 2, 3, 4),             # root lashing round the head
             box(-7, 9, -12.5, 2, 3, 3),              # stone cheek, thick at the haft
             box(-6.5, 6.5, -13.5, 1, 3, 5),          # flared bit, knapped thin
             box(-6.5, 14.5, -12.5, 1, 2, 2)]),       # blunt poll on the back of the head
         Bone("arm_left", "body", (5, 22, 0), cubes=[box(4, 12, -2, 4, 12, 4)]),
         Bone("arm_left_layer", "arm_left", (5, 22, 0), cubes=[box(4, 12, -2, 4, 12, 4, inflate=0.3)]),
         Bone("leg_right", "root", (-1.9, 12, 0), cubes=[box(-3.9, 0, -2, 4, 12, 4)]),
         Bone("leg_right_layer", "leg_right", (-1.9, 12, 0), cubes=[box(-3.9, 0, -2, 4, 12, 4, inflate=0.3)]),
         Bone("rootlets_right", "leg_right", (-1.9, 0, 0), cubes=[box(-4.5, 0, -3, 1, 1, 2), box(-2, 0, -3.5, 1, 1, 2),
                                                                   box(-4, 0, 2, 1, 1, 1)]),
         Bone("leg_left", "root", (1.9, 12, 0), cubes=[box(-0.1, 0, -2, 4, 12, 4)]),
         Bone("leg_left_layer", "leg_left", (1.9, 12, 0), cubes=[box(-0.1, 0, -2, 4, 12, 4, inflate=0.3)]),
         Bone("rootlets_left", "leg_left", (1.9, 0, 0), cubes=[box(3.5, 0, -2.5, 1, 1, 2), box(1, 0, -3.5, 1, 1, 2),
                                                               box(3, 0, 2, 1, 1, 1)])]
    return b


# ---------------------------------------------------------------- texture
def _seg_dist(p, a, b):
    ab = [b[i] - a[i] for i in range(3)]
    ap = [p[i] - a[i] for i in range(3)]
    t = max(0.0, min(1.0, sum(ab[i] * ap[i] for i in range(3)) / max(1e-9, sum(v * v for v in ab))))
    return math.dist(p, [a[i] + t * ab[i] for i in range(3)])


def _root_hit(p):
    """(distance / radius) to the nearest root strand, or None when the point is off every root."""
    best = None
    for pts, r in ROOTS:
        for a, b in zip(pts, pts[1:]):
            d = _seg_dist(p, a, b) / (r * 1.3)
            if d < 1 and (best is None or d < best):
                best = d
    return best


def _bark(p, d, n):
    """Root bark: light ridge in the middle, dark edges, small knots."""
    k = hash01(math.floor(p[0] * 4), math.floor(p[1] * 4), math.floor(p[2] * 4), 41)
    if k > 0.93:
        return hexc(BARK[0])  # knot
    idx = 3 if d < 0.35 else 2 if d < 0.7 else 1
    if n[1] > 0:
        idx = min(4, idx + 1)
    return hexc(BARK[idx])


def _paint(bone, p, n):
    x, y, z = p
    if bone.endswith("_layer"):
        d = _root_hit(p)
        if d is not None:
            return _bark(p, d, n)
        # moss and tiny leaves cling beside the roots on the head and shoulders
        if (bone == "head_layer" or y > 22.5) and n[1] >= 0:
            near = any(_seg_dist(p, a, b) < r * 1.9 for pts, r in ROOTS for a, b in zip(pts, pts[1:]))
            if near and hash01(math.floor(x * 4), math.floor(y * 4), math.floor(z * 4), 43) < 0.45:
                k = hash01(math.floor(x * 4), math.floor(y * 4), math.floor(z * 4), 47)
                return hexc(MOSS[0] if k < 0.4 else MOSS[1] if k < 0.85 else MOSS[2])
        return None
    if bone in ("back_roots",) or bone.startswith("antler") or bone.startswith("rootlets"):
        k = hash01(math.floor(x * 4), math.floor(y * 4), math.floor(z * 4), 53)
        if bone.startswith("antler") and n[1] > 0 and k < 0.3:
            return hexc(MOSS[1])
        return hexc(BARK[3 if n[1] > 0 else 1 if n[1] < 0 else (2 if k < 0.7 else 0)])
    if bone == "axe":
        if 12.4 < y < 13.6 and abs(x + 6.0) < 0.55 and (z > -11 or z < -13.05):
            if z > 3.2:
                return hexc(WOOD[0])  # butt end grain
            stripe = math.floor(z * 2) % 4 == 0
            return hexc(WOOD[0] if stripe else WOOD[1] if n[1] <= 0 else WOOD[2])  # worn haft
        if y > 11.4 and -13.05 <= z <= -8.95 and y < 14.6:
            return hexc(BARK[3] if math.floor(y * 4 + z * 2) % 3 else BARK[1])  # root lashing wound round
        if z > 3.4:
            return hexc(BARK[2])  # root-knot butt
        k = hash01(math.floor(y * 4), math.floor(z * 4), math.floor(x * 4), 59)
        if y < 7.4:
            return hexc(STONE[3] if k < 0.7 else STONE[2])  # the knapped edge, pale and sharp
        if y < 9.5 and n[0] != 0:
            return hexc(STONE[2] if k < 0.5 else STONE[1])  # flake scars towards the edge
        return hexc(STONE[2] if k < 0.2 else STONE[1] if k < 0.8 else STONE[0])
    part = {"head": ("head",), "body": ("body",), "arm_right": ("right_arm",), "arm_left": ("left_arm",),
            "leg_right": ("right_leg",), "leg_left": ("left_leg",)}.get(bone)
    c = HUSK.sample(p, n, part)
    if c is None:
        return hexc("#6a5d4a")
    if bone == "head" and n[2] < 0 and 27.0 < y < 28.0 and 0.9 < abs(x) < 3.1:
        lum = 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]
        if lum < 70:
            return (hexc(EYE[1] if abs(x) < 2.0 else EYE[0]), True)  # the eye slits glow green
    if n[1] < 0:  # undersides a little darker
        return (int(c[0] * 0.82), int(c[1] * 0.82), int(c[2] * 0.82), c[3])
    return c


# ---------------------------------------------------------------- animation
def clips() -> dict:
    idle = {"body": {"rotation": cycle(3.2, 8, lambda ph: [1.5 * wave(ph), 0, 1.2 * wave(ph, 0.3)])},
            "head": {"rotation": cycle(4.8, 12, lambda ph: [3 * wave(ph, 0.3), 16 * wave(ph), 4 * wave(ph, 0.6)])},
            "arm_left": {"rotation": cycle(3.2, 8, lambda ph: [-8 + 3 * wave(ph), 0, 2])},
            "arm_right": {"rotation": cycle(3.2, 8, lambda ph: [-12 + 2 * wave(ph, 0.2), 0, -2])},
            "antler_left_tip": {"rotation": cycle(3.2, 6, lambda ph: [0, 0, 2 * wave(ph)])},
            "antler_right_tip": {"rotation": cycle(3.2, 6, lambda ph: [0, 0, -2 * wave(ph, 0.4)])}}

    # Root-bound shamble: short heavy steps, the body rolls over the standing foot, arms barely swing.
    period = 1.5
    walk = {"root": {"position": cycle(period, 16, lambda ph: [0, -0.35 * abs(wave(ph)), 0])},
            "body": {"rotation": cycle(period, 16, lambda ph: [4 + 1.5 * wave(2 * ph, 0.25), 5 * wave(ph), 3.5 * wave(ph)])},
            "head": {"rotation": cycle(period, 16, lambda ph: [-2 + 2.5 * wave(2 * ph, 0.5), -4 * wave(ph), -2 * wave(ph)])},
            "leg_left": {"rotation": cycle(period, 16, lambda ph: [24 * wave(ph), 0, 0])},
            "leg_right": {"rotation": cycle(period, 16, lambda ph: [-24 * wave(ph), 0, 0])},
            "arm_left": {"rotation": cycle(period, 16, lambda ph: [-10 - 16 * wave(ph), 0, 3])},
            "arm_right": {"rotation": cycle(period, 16, lambda ph: [-14 + 8 * wave(ph), 0, -3])}}

    # Chopping wood: lift the axe over the head (weight back), swing down with a forward lean.
    chop = strike((0.38, 0.52, 0.64, 1.0), {
        "arm_right": ([-165, 0, 18], [-38, 0, 6], [-28, 0, 0]),
        "arm_left": ([-165, 0, -24], [-42, 0, -16], [-24, 0, -6]),
        "body": ([-8, 0, 0], [24, 0, 0], [16, 0, 0]),
        "head": ([-16, 0, 0], [6, 0, 0], [-4, 0, 0]),
        "leg_left": ([-14, 0, 0], [-26, 0, 0], [-16, 0, 0]),
        "leg_right": ([10, 0, 0], [18, 0, 0], [10, 0, 0])})
    hurt = hurt_flinch("body", 12)
    death = death_topple("root", lift=4, roll=90, length=1.2)
    return {"idle": clip(3.2, idle, loop=True), "walk": clip(period, walk, loop=True),
            "attack": clip(1.0, chop), "hurt": hurt, "death": death}


SPEC = {
    "name": "Rooted Husk", "name_de": "Verwurzelter Wüstenzombie", "faction": "Living",
    "summary": "Vanilla-Husk, von Wurzeln durchwachsen: Wurzeln klettern auf den Aussenschichten vom Boden über Beine, Robe und Kopftuch bis zu einem kleinen Wurzelgeweih. Hält die Steinaxt richtig in der Faust und schlägt sie beidhändig nieder wie beim Holzhacken.",
    "abilities": ["Beidhändiger Axthieb mit Ausholbewegung", "Wurzeln auf allen Aussenschichten", "Leuchtende Augenschlitze"],
    "sounds": ["rooted_husk/ambient", "rooted_husk/hurt", "rooted_husk/death"],
    "density": 4, "bones": bones, "clips": clips, "scale": 1.0, "bounds": (2, 3),
    "face_density": {"head:north": 8},
    "materials": [("*", surface_material(_paint))],
}
