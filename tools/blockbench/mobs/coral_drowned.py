"""Coral Drowned: a vanilla Minecraft drowned that a living reef has started to grow on.

Hitbox 1.40 x 1.95. Melee (trident or fist), a forward coral surge wave and a water-bending bend.
Model (faces -Z, model left = +X), VANILLA-PLUS: the exact vanilla drowned (DrownedModel /
HumanoidModel 1.20.1): 8x8x8 head, 8x12x4 body, 4x12x4 arms and legs with the vanilla pivots, and
its outer layer as the same six boxes inflated by 0.25 (the torn shirt, trousers and seaweed hair of
drowned_outer_layer.png). The legs sit at x +-2 instead of vanilla's +-1.9 so their front faces do
not z-fight. Only three chunky coral additions tell the variant's story:
* a pink branching coral (2-px-thick stem, two forks) growing out of the top of the head (left),
* a yellow horn-coral fan on the right shoulder (one flat fan plane on a crusted foot),
* a pink brain-coral lump on the upper back (a block with a cap).
The right arm keeps a hand bone ``hand_right`` (no cube, pivot 12 px below the shoulder pivot,
never rotated) where the held trident is drawn (HeldItemAnchor.fist). Like the vanilla drowned
both arms reach forward; the right arm rests a little lower (-72) so the trident stands upright.

Texture: vanilla texel density 1 everywhere. The vanilla body is sampled 1:1 from drowned.png and
drowned_outer_layer.png (Modelle/References/vanilla_1.20.1), with a few hand-placed barnacle
crowns, the vanilla cyan eyes glowing (glowmask) and coral painted Mojang-style with 3-4 flat tones
(lit tops, dark undersides, polyp dots, a groove maze on the brain coral).

Clips (vanilla-style motion): idle (zombie arm bob, slow head turn, the coral sways), walk (vanilla
zombie walk: legs swing, arms stay forward and bob), attack (the trident drops level and is thrust
forward with a lunge), surge (the vanilla throw pose: trident raised overhead, then hurled
forward), bend (arms sweep down, then push the water forward), hurt, death (tips over sideways).
"""
from __future__ import annotations

from surface import VanillaModel, VanillaPart, hexc as _c, texels as _texels
from umr_mob import Bone, box, clip, cycle, kf, strike, to_geo_hd, wave

# ------------------------------------------------------------------------------------------ model
ARM_LEFT_REST = (-80, 0, 0)      # vanilla zombie reach (-PI / 2.25)
ARM_RIGHT_REST = (-72, 0, 0)     # a little lower: the trident in the fist stands upright
O = 0.25                         # vanilla outer layer (DrownedOuterLayer: CubeDeformation 0.25)


def _limb(x0: float, y0: float) -> list:
    return [box(x0, y0, -2, 4, 12, 4), box(x0, y0, -2, 4, 12, 4, inflate=O)]


def bones() -> list[Bone]:
    return [
        Bone("root", None, (0, 0, 0)),
        Bone("body", "root", (0, 12, 0), cubes=[box(-4, 12, -2, 8, 12, 4), box(-4, 12, -2, 8, 12, 4, inflate=O)]),
        Bone("head", "body", (0, 24, 0), cubes=[box(-4, 24, -4, 8, 8, 8), box(-4, 24, -4, 8, 8, 8, inflate=O)]),
        Bone("arm_left", "body", (5, 22, 0), rotation=ARM_LEFT_REST, cubes=_limb(4, 12)),
        Bone("arm_right", "body", (-5, 22, 0), rotation=ARM_RIGHT_REST, cubes=_limb(-8, 12)),
        # held-item anchor: vanilla grip, 12 px below the shoulder pivot; never rotated
        Bone("hand_right", "arm_right", (-5, 10, 0)),
        Bone("leg_left", "root", (2, 12, 0), cubes=_limb(0, 0)),
        Bone("leg_right", "root", (-2, 12, 0), cubes=_limb(-4, 0)),
        # pink branching coral out of the top of the head: stem, an outer and an inner fork
        Bone("coral_head", "head", (2, 32, 0), rotation=(-6, 0, 8), cubes=[
            box(1, 32, -1, 2, 5, 2),                 # stem
            box(3, 34, -1, 2, 2, 2),                 # outer fork
            box(4, 36, -1, 2, 3, 2),                 # outer tip
            box(-1, 35, -1, 2, 2, 2)]),              # inner fork
        Bone("coral_head_tip", "coral_head", (0, 37, 0), cubes=[box(-2, 37, -1, 2, 2, 2)]),
        # yellow horn-coral fan on the right shoulder: crusted foot and one flat fan
        Bone("coral_fan", "body", (-4, 24, 2), rotation=(-12, -18, -20), cubes=[
            box(-5, 24, 1, 3, 1, 2),                 # foot crust on the shoulder
            box(-10, 25, 2, 7, 6, 0)]),              # fan
        # pink brain coral lump on the upper back
        Bone("brain_coral", "body", (1, 19, 2), cubes=[
            box(-2, 17, 2, 5, 4, 2), box(-1, 21, 2, 3, 1, 1)]),
    ]


def post_geo(geo: dict) -> None:
    """Vanilla texel density everywhere (1 texel per model pixel), per-face UVs."""
    hd = to_geo_hd(bones(), "geometry.coral_drowned", 1, bounds=(2, 3), sizes=(64, 128, 256))
    geo.clear()
    geo.update(hd)


# ------------------------------------------------------------------------------------------ clips
def _bob(period: float, phase: float = 0.0, x: float = 3.0, z: float = 3.0, side: int = 1):
    """Vanilla bobArms: a slow X/Z wobble of the reaching arms."""
    return {"rotation": cycle(period, 8, lambda ph: [x * wave(ph, phase), 0, side * z * (0.5 + 0.5 * wave(ph, phase + 0.25))])}


def clips() -> dict:
    # ---- idle: vanilla arm bob, a slow look round, the coral sways in the current
    P = 4.0
    idle = {
        "arm_left": _bob(P, 0.0, side=-1),
        "arm_right": _bob(P, 0.35, 2.0, 2.0, side=1),
        "head": {"rotation": cycle(P, 8, lambda ph: [2 * wave(ph, 0.3), 14 * wave(ph), 0])},
        "body": {"rotation": cycle(P, 8, lambda ph: [1.2 * wave(ph, 0.1), 0, 0.8 * wave(ph, 0.4)])},
        "coral_head": {"rotation": cycle(P, 8, lambda ph: [2 * wave(ph, 0.2), 0, 3 * wave(ph, 0.45)])},
        "coral_head_tip": {"rotation": cycle(P, 8, lambda ph: [0, 0, 5 * wave(ph, 0.6)])},
        "coral_fan": {"rotation": cycle(P, 8, lambda ph: [4 * wave(ph, 0.15), 0, 3 * wave(ph, 0.4)])},
    }

    # ---- walk: the vanilla zombie walk. Legs swing (cos(limbSwing * 0.6662) * 1.4 * amount),
    # body and head stay still, the arms keep reaching forward with a small bob.
    T = 1.15
    walk = {
        "leg_left": {"rotation": cycle(T, 12, lambda ph: [32 * wave(ph, 0.25), 0, 0])},
        "leg_right": {"rotation": cycle(T, 12, lambda ph: [-32 * wave(ph, 0.25), 0, 0])},
        "arm_left": {"rotation": cycle(T, 12, lambda ph: [3 * wave(2 * ph), 0, -1.5 * wave(ph)])},
        "arm_right": {"rotation": cycle(T, 12, lambda ph: [2 * wave(2 * ph, 0.25), 0, 1.5 * wave(ph)])},
        "body": {"rotation": cycle(T, 12, lambda ph: [0, 2 * wave(ph, 0.25), 0])},
        "root": {"position": cycle(T, 12, lambda ph: [0, 0.4 * abs(wave(ph, 0.25)) - 0.2, 0])},
        "coral_head": {"rotation": cycle(T, 12, lambda ph: [3 * wave(2 * ph, 0.1), 0, 3 * wave(ph, 0.3)])},
        "coral_head_tip": {"rotation": cycle(T, 12, lambda ph: [0, 0, 5 * wave(ph, 0.45)])},
        "coral_fan": {"rotation": cycle(T, 12, lambda ph: [5 * wave(2 * ph, 0.2), 0, 3 * wave(ph, 0.35)])},
    }

    # ---- attack: forward thrust. The trident arm drops from its upright carry and draws back with
    # the shaft level (prongs forward), the right shoulder winds back; then arm, body and a step
    # of the left foot drive the trident straight forward. Rotations are offsets from the rest.
    swipe = strike((0.2, 0.32, 0.42, 0.65), {
        "arm_right": ([80, 0, 4], [42, 0, -2], [46, 0, 0]),       # absolute +8 -> -30 -> -26
        "arm_left": ([10, 0, -6], [-4, 0, 2], [-2, 0, 0]),
        "body": ([-4, -16, 0], [10, 12, 0], [8, 8, 0]),
        "head": ([4, 14, 0], [-8, -10, 0], [-6, -6, 0]),
        "leg_left": ([6, 0, 0], [-22, 0, 0], [-18, 0, 0]),
        "leg_right": ([-4, 0, 0], [14, 0, 0], [12, 0, 0]),
        "coral_fan": ([-6, 0, 4], [10, 0, -4], [6, 0, 0]),
        "coral_head": ([-4, 0, 0], [8, 0, 0], [5, 0, 0]),
    })
    swipe["root"] = {"position": kf({0: [0, 0, 0], 0.2: [0, 0, 1], 0.32: [0, -0.6, -2.5], 0.42: [0, -0.5, -2.2], 0.65: [0, 0, 0]})}

    # ---- surge: the vanilla drowned throw pose (trident raised overhead, the other arm up too),
    # lean back, then hurl the wave forward and settle.
    surge = {
        "arm_right": {"rotation": kf({0: [0, 0, 0], 0.45: [-86, 0, 6], 0.6: [-88, 0, 6], 0.75: [30, 0, 0], 0.85: [34, 0, 0], 1.1: [0, 0, 0]})},
        "arm_left": {"rotation": kf({0: [0, 0, 0], 0.45: [-76, 0, -14], 0.6: [-78, 0, -14], 0.75: [20, 0, 0], 0.85: [24, 0, 0], 1.1: [0, 0, 0]})},
        "body": {"rotation": kf({0: [0, 0, 0], 0.45: [-12, 0, 0], 0.6: [-14, 0, 0], 0.75: [18, 0, 0], 0.85: [16, 0, 0], 1.1: [0, 0, 0]})},
        "head": {"rotation": kf({0: [0, 0, 0], 0.45: [-10, 0, 0], 0.75: [-8, 0, 0], 1.1: [0, 0, 0]})},
        "leg_left": {"rotation": kf({0: [0, 0, 0], 0.45: [6, 0, 0], 0.75: [-24, 0, 0], 0.85: [-22, 0, 0], 1.1: [0, 0, 0]})},
        "leg_right": {"rotation": kf({0: [0, 0, 0], 0.45: [-6, 0, 0], 0.75: [16, 0, 0], 0.85: [14, 0, 0], 1.1: [0, 0, 0]})},
        "root": {"position": kf({0: [0, 0, 0], 0.45: [0, 0, 1], 0.75: [0, -0.8, -2.5], 1.1: [0, 0, 0]})},
        "coral_fan": {"rotation": kf({0: [0, 0, 0], 0.45: [10, 0, 4], 0.75: [-12, 0, -4], 0.95: [4, 0, 0], 1.1: [0, 0, 0]})},
        "coral_head": {"rotation": kf({0: [0, 0, 0], 0.45: [8, 0, 0], 0.75: [-10, 0, 0], 0.95: [3, 0, 0], 1.1: [0, 0, 0]})},
        "coral_head_tip": {"rotation": kf({0: [0, 0, 0], 0.5: [0, 0, 8], 0.8: [0, 0, -8], 1.1: [0, 0, 0]})},
    }

    # ---- bend: arms sweep down and out, then push the water forward in a fan
    bend = {
        "arm_left": {"rotation": kf({0: [0, 0, 0], 0.25: [70, 0, -24], 0.42: [-6, 0, -16], 0.55: [-4, 0, -12], 0.8: [0, 0, 0]})},
        "arm_right": {"rotation": kf({0: [0, 0, 0], 0.25: [62, 0, 24], 0.42: [-4, 0, 16], 0.55: [-2, 0, 12], 0.8: [0, 0, 0]})},
        "body": {"rotation": kf({0: [0, 0, 0], 0.25: [-8, 0, 0], 0.42: [10, 0, 0], 0.8: [0, 0, 0]})},
        "head": {"rotation": kf({0: [0, 0, 0], 0.25: [-6, 0, 0], 0.42: [4, 0, 0], 0.8: [0, 0, 0]})},
        "leg_left": {"rotation": kf({0: [0, 0, 0], 0.25: [-8, 0, -6], 0.42: [-10, 0, -6], 0.8: [0, 0, 0]})},
        "leg_right": {"rotation": kf({0: [0, 0, 0], 0.25: [6, 0, 6], 0.42: [8, 0, 6], 0.8: [0, 0, 0]})},
        "root": {"position": kf({0: [0, 0, 0], 0.25: [0, -0.6, 0], 0.42: [0, -0.6, -0.8], 0.8: [0, 0, 0]})},
        "coral_fan": {"rotation": kf({0: [0, 0, 0], 0.3: [8, 0, 0], 0.5: [-8, 0, 0], 0.8: [0, 0, 0]})},
    }

    # ---- hurt: a jolt back
    hurt = {
        "body": {"rotation": kf({0: [0, 0, 0], 0.08: [-8, 6, 0], 0.18: [3, -3, 0], 0.3: [0, 0, 0]})},
        "head": {"rotation": kf({0: [0, 0, 0], 0.08: [-10, 4, 0], 0.3: [0, 0, 0]})},
        "arm_left": {"rotation": kf({0: [0, 0, 0], 0.08: [-12, 0, -4], 0.3: [0, 0, 0]})},
        "arm_right": {"rotation": kf({0: [0, 0, 0], 0.08: [-8, 0, 4], 0.3: [0, 0, 0]})},
        "root": {"position": kf({0: [0, 0, 0], 0.1: [0, 0, 0.8], 0.3: [0, 0, 0]})},
        "coral_fan": {"rotation": kf({0: [0, 0, 0], 0.1: [8, 0, 0], 0.2: [-4, 0, 0], 0.3: [0, 0, 0]})},
    }

    # ---- death: like a vanilla mob it tips over sideways (vanilla 90 degrees over 20 ticks), the
    # arms sag toward the ground
    D = 1.0
    death = {
        "root": {"rotation": kf({0: [0, 0, 0], 0.15: [0, 0, 20], 0.35: [0, 0, 62], 0.55: [0, 0, 94], 0.68: [0, 0, 88], D: [0, 0, 90]}),
                 "position": kf({0: [0, 0, 0], 0.35: [0, 1, 0], 0.55: [0, 2, 0], D: [0, 2, 0]})},
        "arm_left": {"rotation": kf({0: [0, 0, 0], 0.4: [20, 0, 0], 0.7: [44, 0, 6], D: [42, 0, 6]})},
        "arm_right": {"rotation": kf({0: [0, 0, 0], 0.4: [16, 0, 0], 0.7: [36, 0, 0], D: [34, 0, 0]})},
        "head": {"rotation": kf({0: [0, 0, 0], 0.4: [10, 0, 0], 0.7: [6, 0, -10], D: [6, 0, -8]})},
        "leg_left": {"rotation": kf({0: [0, 0, 0], 0.4: [-10, 0, 0], D: [-6, 0, 0]})},
        "leg_right": {"rotation": kf({0: [0, 0, 0], 0.4: [8, 0, 0], D: [4, 0, 0]})},
        "coral_fan": {"rotation": kf({0: [0, 0, 0], 0.6: [0, 0, 14], 0.75: [0, 0, 8], D: [0, 0, 10]})},
    }

    return {"idle": clip(P, idle, loop=True), "walk": clip(T, walk, loop=True), "attack": clip(0.65, swipe),
            "surge": clip(1.1, surge), "bend": clip(0.8, bend), "hurt": clip(0.3, hurt),
            "death": clip(D, death, loop="hold_on_last_frame")}


# ---------------------------------------------------------------------------------------- texture
# vanilla parts exactly as in DrownedModel.createBodyLayer (texOffs, addBox, pivot)
_PARTS = [("head", (0, 0), (-4, -8, -4, 8, 8, 8), (0, 0, 0)),
          ("body", (16, 16), (-4, 0, -2, 8, 12, 4), (0, 0, 0)),
          ("arm_right", (40, 16), (-3, -2, -2, 4, 12, 4), (-5, 2, 0)),
          ("arm_left", (32, 48), (-1, -2, -2, 4, 12, 4), (5, 2, 0)),
          ("leg_right", (0, 16), (-2, 0, -2, 4, 12, 4), (-2, 12, 0)),
          ("leg_left", (16, 48), (-2, 0, -2, 4, 12, 4), (2, 12, 0))]
BASE = VanillaModel("drowned.png", [VanillaPart(n, uv, b, pv) for n, uv, b, pv in _PARTS])
OUTER = VanillaModel("drowned_outer_layer.png", [VanillaPart(n, uv, b, pv) for n, uv, b, pv in _PARTS])

EYE = "#8ff1d7"                                   # vanilla drowned eye colour (glowing here)
BARN = ["#3a3a33", "#76705f", "#a9a28c", "#d6d0b8"]   # opening, shadow, flank, lit crown
PINK = ["#5e1a3e", "#a8387e", "#e472ae", "#f8a2cc", "#ffd4ea"]       # branching coral
BRAIN = ["#6e2448", "#b84f84", "#e98cb6", "#f9b6d4"]                 # vanilla brain coral
HORN = ["#6b5c12", "#a89322", "#d8c43a", "#f2e463", "#fff7a6"]       # vanilla horn coral fan

# barnacle crowns on the outer layer: (bone, outward normal, centre (u, v) on that face in model
# pixels: u along the face's horizontal axis, v = height) and size (2 = 3x3 cross, 1 = 2 px)
BARNACLES = [
    ("arm_left", (1, 0, 0), (0.5, 19.5), 2),       # outer upper arm, near the shoulder
    ("arm_left", (1, 0, 0), (-1.5, 17.5), 1),
    ("leg_right", (0, 0, -1), (-2.5, 3.5), 2),     # front of the right shin
    ("leg_right", (0, 0, -1), (-1.5, 1.5), 1),
    ("head", (-1, 0, 0), (2.5, 29.5), 2),          # right side of the head, behind the eye
    ("body", (0, 0, 1), (-2.5, 14.5), 2),          # lower back
    ("body", (0, 0, 1), (-0.5, 13.5), 1),
]
# pink coral crust spreading on the outer layer round the foot of the head coral (top face x, z)
HEAD_CRUST = {(1, -2): 2, (3, 0): 2, (0, 1): 1, (2, 1): 3, (3, -1): 1, (0, -1): 3}


def _face_uv(p, n):
    """(u, v) on a face in model pixels: u along X for front/back/top, along Z for the sides;
    v = height (Z for top/bottom)."""
    if n[0]:
        return p[2], p[1]
    if n[1]:
        return p[0], p[2]
    return p[0], p[1]


def _barnacle(bone, p, n):
    u, v = _face_uv(p, n)
    for b, nn, (cu, cv), size in BARNACLES:
        if b != bone or tuple(nn) != tuple(n):
            continue
        du, dv = round(u - cu), round(v - cv)
        if size == 2:
            if du == 0 and dv == 0:
                return _c(BARN[0])
            if abs(du) + abs(dv) == 1:
                return _c(BARN[3] if dv > 0 else BARN[2])      # crown lit from above
            if abs(du) == 1 and dv == -1:
                return _c(BARN[1])                              # shadow under the crown
        elif (du, dv) in ((0, 0), (1, 0)):
            return _c(BARN[3] if du == 0 else BARN[1])
    return None


def _vanilla(bone, cube, p, n):
    outer = bool(cube.get("inflate"))
    if outer:
        b = _barnacle(bone, p, n)
        if b:
            return b
        if bone == "head" and n[1] == 1:
            k = HEAD_CRUST.get((int(p[0] // 1), int(p[2] // 1)))
            if k is not None:
                return _c(PINK[k])
    model = OUTER if outer else BASE
    col = model.sample(p, n, only=[bone])
    if col is None:
        return None
    if not outer and bone == "head" and n[2] == -1:
        # vanilla eyes: the light cyan pixels on face rows 4 (v 12) -> glowing
        if 27 <= p[1] < 28 and "#%02x%02x%02x" % col[:3] == EYE:
            return (col, True)
    return col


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


def _branch(cube, p, n, tip: bool):
    """Branching coral: lit top, dark underside, polyp dots on the sides, pale growing tips."""
    i, j, w, h = _local(cube, p, n)
    if n[1] == 1:
        return _c(PINK[4] if tip else PINK[3])
    if n[1] == -1:
        return _c(PINK[0])
    if tip and j == 0:
        return _c(PINK[4])
    if (i + j) % 3 == 1 and 0 < j < h - 1:
        return _c(PINK[3])                                     # polyp
    if j == h - 1:
        return _c(PINK[1])                                     # shade where it grows out
    return _c(PINK[2])


FAN = ["X.XX.XX",
       "XXXXXXX",
       "XXX.XXX",
       ".XXXXX.",
       "..XXX..",
       "...X..."]
FAN_RIBS = {(3, 5), (3, 4), (3, 3), (2, 3), (4, 3), (1, 2), (5, 2), (3, 2), (0, 1), (6, 1), (3, 1)}


def _fan(cube, p, n):
    if cube["size"][2] != 0:                                   # crusted foot
        i, j, w, h = _local(cube, p, n)
        if n[1] == 1:
            return _c(HORN[2] if (i + j) % 2 else HORN[1])
        return _c(HORN[0] if n[1] == -1 else HORN[1])
    if n[2] == 0:
        return None
    i, j, w, h = _local(cube, p, n)
    col = i if n[2] == -1 else w - 1 - i                       # same picture on both sides
    if FAN[j][col] != "X":
        return None
    if (col, j) in FAN_RIBS:
        return _c(HORN[1] if j >= 4 else HORN[2])
    if j == 0 or col in (0, 6):
        return _c(HORN[4])                                     # pale growing rim
    return _c(HORN[3])


BRAIN_MAZE = [".X..X",
              "X.XX.",
              "..X.X",
              "XX..."]


def _brain(cube, p, n):
    i, j, w, h = _local(cube, p, n)
    if n[1] == -1:
        return _c(BRAIN[0])
    if n[1] == 1:
        return _c(BRAIN[1] if (i + 2 * j) % 3 == 0 else BRAIN[3])
    if n[2] == 1 and w == 5:                                   # the back: a groove maze
        return _c(BRAIN[1] if BRAIN_MAZE[j][i] == "X" else BRAIN[3] if j == 0 else BRAIN[2])
    if j == 0:
        return _c(BRAIN[3])
    return _c(BRAIN[1] if (i + j) % 2 == 0 and j == h - 1 else BRAIN[2] if (i + j) % 3 else BRAIN[1])


def _paint(bone, cube, p, n):
    if bone in ("head", "body", "arm_left", "arm_right", "leg_left", "leg_right"):
        return _vanilla(bone, cube, p, n)
    if bone.startswith("coral_head"):
        size = tuple(cube["size"])
        return _branch(cube, p, n, tip=bone.endswith("tip") or size == (2, 3, 2))
    if bone == "coral_fan":
        return _fan(cube, p, n)
    if bone == "brain_coral":
        return _brain(cube, p, n)
    return None


def _material(painter, cube, name):
    for tx, ty, point, normal in _texels(cube):
        out = _paint(name, cube, point, normal)
        colour, glow = out if isinstance(out, tuple) and len(out) == 2 and not isinstance(out[0], int) else (out, False)
        if colour is None:
            continue
        painter.img.putpixel((tx, ty), colour)
        if glow:
            painter.glow.putpixel((tx, ty), colour)


SPEC = {
    "name": "Coral Drowned", "name_de": "Korallen-Ertrunkener", "faction": "Living",
    "summary": "Ein Ertrunkener, auf dem ein lebendes Riff zu wachsen beginnt: eine rosa Astkoralle auf dem Kopf, ein gelber Korallenfächer auf der Schulter, eine Hirnkoralle am Rücken und Seepocken. Stürmt nach vorne und schleudert eine Korallenwelle.",
    "abilities": ["Wasserbändigen: drei Wassergeschosse im Fächer", "Korallenwelle (Surge) nach vorne", "Dreizackstoss oder Prankenhieb mit Ausholbewegung", "Leuchtende Augen unter Wasser"],
    "sounds": ["coral_drowned/ambient", "coral_drowned/hurt", "coral_drowned/death", "coral_drowned/surge"],
    "triggers": ["surge", "bend"],
    "density": 1, "post_geo": post_geo, "bones": bones, "clips": clips, "scale": 1.0, "bounds": (2, 3),
    "materials": [("*", _material)],
}
