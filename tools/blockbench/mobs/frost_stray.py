"""Frost Stray: the vanilla Minecraft stray with a few chunky frost additions (VANILLA-PLUS rule).

Hitbox 1.10 x 1.95. Ranged: bow shot ("attack") and a charged ice volley ("volley").
Build (faces -Z, model left = +X): the exact vanilla skeleton model in its vanilla sizes and pivots -
8x8x8 skull, 8x12x4 ribcage, 2x12x2 arms and legs (the ribs live in the texture, as in vanilla) - plus
the vanilla stray clothing layer as inflated (+0.25) cubes: hood, robe, 4x12x4 sleeves and leg rags
(the sleeves sit 1 px outwards, exactly like the vanilla STRAY_OUTER_LAYER). Frost story, four chunky
groups only:
* an ice crown of five 2x2 crystal spikes standing on the hood (front one tallest);
* an ice crystal cluster on each shoulder (three crystals leaning apart);
* four short icicles hanging under the deepest drips of the leg rags (front and back);
* pale blue glowing eyes (the vanilla stray's pale eye pixels, glowmask).
Bow (approved shape, unchanged): grip, two-segment limbs with frozen recurved tips and a two-half
string, held at the end of the right arm. The stave lies along Z through the hand, so with the arm
raised level (vanilla skeleton aim pose) it stands upright, string towards the archer.
Texture: 1 texel per model pixel everywhere. Skeleton and clothing are the vanilla stray.png and
stray_overlay.png pixels (sampled onto the per-face UVs); the drip tips of the rags are painted as
rime. Ice: five flat tones, lit top, cyan core, dark-blue shade. "_raid" (Kristallbrecher) uses the
same UVs: the clothing recoloured glacier blue with a few ice plates and white-hot eyes.
"""
from __future__ import annotations

import math as _m

from surface import VanillaModel, VanillaPart, hexc as _c, texels as _texels
from umr_mob import Bone, clip, cycle, kf, to_geo_hd, wave


# ---------------------------------------------------------------------------------------- vanilla
# SkeletonModel.createBodyLayer (stray.png, 64x32) and the stray outer layer
# HumanoidModel.createMesh(new CubeDeformation(0.25F), 0) (stray_overlay.png, 64x32).
SKELETON = VanillaModel("stray.png", [
    VanillaPart("head", (0, 0), (-4, -8, -4, 8, 8, 8)),
    VanillaPart("body", (16, 16), (-4, 0, -2, 8, 12, 4)),
    VanillaPart("rarm", (40, 16), (-1, -2, -1, 2, 12, 2), pivot=(-5, 2, 0)),
    VanillaPart("larm", (40, 16), (-1, -2, -1, 2, 12, 2), pivot=(5, 2, 0), mirror=True),
    VanillaPart("rleg", (0, 16), (-1, 0, -1, 2, 12, 2), pivot=(-2, 12, 0)),
    VanillaPart("lleg", (0, 16), (-1, 0, -1, 2, 12, 2), pivot=(2, 12, 0), mirror=True),
])
CLOTHES = VanillaModel("stray_overlay.png", [
    VanillaPart("head", (0, 0), (-4, -8, -4, 8, 8, 8)),
    VanillaPart("body", (16, 16), (-4, 0, -2, 8, 12, 4)),
    VanillaPart("rarm", (40, 16), (-3, -2, -2, 4, 12, 4), pivot=(-5, 2, 0)),
    VanillaPart("larm", (40, 16), (-1, -2, -2, 4, 12, 4), pivot=(5, 2, 0), mirror=True),
    VanillaPart("rleg", (0, 16), (-2, 0, -2, 4, 12, 4), pivot=(-1.9, 12, 0)),
    VanillaPart("lleg", (0, 16), (-2, 0, -2, 4, 12, 4), pivot=(1.9, 12, 0), mirror=True),
])
OUTER = 0.25   # CubeDeformation of the clothing layer

# Cube tags: (bone, origin, size, inflate) -> (kind, vanilla part)
TAGS: dict = {}


def K(kind: str, x: float, y: float, z: float, sx: int, sy: int, sz: int, part: str = "", inflate: float = 0) -> tuple:
    return ((x, y, z), (sx, sy, sz), inflate, kind, part)


def _key(bone: str, origin, size, inflate) -> tuple:
    return bone, tuple(round(v, 3) for v in origin), tuple(size), round(inflate or 0, 3)


# ---------------------------------------------------------------------------------------- model
def _spike(name: str, cx: float, cz: float, h: int, tip: int, tilt: tuple[float, float]) -> Bone:
    """A chunky 2x2 ice crystal standing on the hood top (y 32, the hood is 0.25 thicker) with a
    1x1 point; ``tilt`` = (X, Z) lean in degrees (positive X leans forward, positive Z towards +X)."""
    cubes = [K("crown", cx - 1, 32, cz - 1, 2, h, 2)]
    if tip:
        cubes.append(K("crown", cx - 0.5, 32 + h, cz - 0.5, 1, tip, 1))
    return Bone(name, "ice_crown", (cx, 32, cz), rotation=(tilt[0], 0, tilt[1]), cubes=cubes)


def _shoulder(side: int) -> list[Bone]:
    """Three crystals leaning apart on the shoulder (sitting on the sleeve top at y 24.25)."""
    s = "left" if side > 0 else "right"
    x = 6 * side

    def c(x0, w, *rest):            # mirror a cube's x range for the right shoulder
        return x0 if side > 0 else -(x0 + w)
    return [
        Bone(f"frost_shoulder_{s}", "body", (x, 24, 0), rotation=(0, 0, 14 * side), cubes=[
            K("ice", c(5, 2), 24, -1, 2, 4, 2), K("ice", c(5.5, 1), 28, -0.5, 1, 1, 1)]),
        Bone(f"frost_shoulder_{s}_back", "body", (x - 0.5 * side, 24, 1), rotation=(-28, 0, 24 * side), cubes=[
            K("ice", c(4.5, 2), 24, 0.5, 2, 3, 2)]),
        Bone(f"frost_shoulder_{s}_front", "body", (x + 0.5 * side, 24, -1.2), rotation=(26, 0, 34 * side), cubes=[
            K("ice", c(6, 1), 24, -1.7, 1, 2, 1)]),
    ]


# icicles under the deepest drips of the leg rags: (x range start for the right leg, z start, length)
# right leg rag columns run from x -3.9; the front drip reaches y 3 at x -2.9..-1.9, the back at
# x -2.9..-1.9 as well (stray_overlay.png, leg front u 4..7, back u 12..15).
ICICLES = [(-2.9, -2.4, 2), (-2.9, 1.4, 2)]


def bones() -> list[Bone]:
    def limb(name, parent, pivot, bone_cube, cloth_cube, part, extra=()):
        return Bone(name, parent, pivot, cubes=[
            K("bone", *bone_cube, part=part), K("cloth", *cloth_cube, part=part, inflate=OUTER), *extra])

    out = [
        Bone("root", None, (0, 0, 0)),
        Bone("body", "root", (0, 24, 0), cubes=[
            K("bone", -4, 12, -2, 8, 12, 4, part="body"), K("cloth", -4, 12, -2, 8, 12, 4, part="body", inflate=OUTER)]),
        Bone("head", "body", (0, 24, 0), cubes=[
            K("bone", -4, 24, -4, 8, 8, 8, part="head"), K("cloth", -4, 24, -4, 8, 8, 8, part="head", inflate=OUTER)]),
        Bone("ice_crown", "head", (0, 32, 0)),
        _spike("ice_crown_front", 0, -2.5, 4, 2, (12, 0)),
        _spike("ice_crown_front_left", 2.6, -1.6, 3, 1, (8, 20)),
        _spike("ice_crown_front_right", -2.6, -1.6, 3, 1, (8, -20)),
        _spike("ice_crown_back_left", 2, 2, 2, 1, (-16, 14)),
        _spike("ice_crown_back_right", -2, 2, 2, 1, (-16, -14)),
        *_shoulder(1), *_shoulder(-1),
        limb("arm_left", "body", (5, 22, 0), (4, 12, -1, 2, 12, 2), (4, 12, -2, 4, 12, 4), "larm"),
        limb("arm_right", "body", (-5, 22, 0), (-6, 12, -1, 2, 12, 2), (-8, 12, -2, 4, 12, 4), "rarm"),
        limb("leg_left", "root", (2, 12, 0), (1, 0, -1, 2, 12, 2), (-0.1, 0, -2, 4, 12, 4), "lleg",
             [K("icicle", -(x0 + 1), 3 - n, z0, 1, n, 1) for x0, z0, n in ICICLES]),
        limb("leg_right", "root", (-2, 12, 0), (-3, 0, -1, 2, 12, 2), (-3.9, 0, -2, 4, 12, 4), "rleg",
             [K("icicle", x0, 3 - n, z0, 1, n, 1) for x0, z0, n in ICICLES]),
    ]
    # The approved bow, held at the end of the right arm: grip centre (-5, 11, 0); the stave lies
    # along Z through the hand, so with the arm raised level it stands upright, string towards the archer.
    gx, gy = -5.5, 11
    out += [
        Bone("bow", "arm_right", (-5, gy, 0), cubes=[K("bow", gx, gy - 1, -1.5, 1, 2, 3)]),
        Bone("bow_upper", "bow", (-5, gy, -1.5), rotation=(-8, 0, 0), cubes=[K("bow", gx, gy - 0.5, -5.5, 1, 1, 4)]),
        Bone("bow_upper_tip", "bow_upper", (-5, gy, -5.5), rotation=(-22, 0, 0), cubes=[
            K("bow", gx, gy - 0.5, -8.5, 1, 1, 3), K("bow", gx, gy + 0.5, -8.5, 1, 1, 1)]),
        Bone("bow_lower", "bow", (-5, gy, 1.5), rotation=(8, 0, 0), cubes=[K("bow", gx, gy - 0.5, 1.5, 1, 1, 4)]),
        Bone("bow_lower_tip", "bow_lower", (-5, gy, 5.5), rotation=(22, 0, 0), cubes=[
            K("bow", gx, gy - 0.5, 5.5, 1, 1, 3), K("bow", gx, gy + 0.5, 7.5, 1, 1, 1)]),
        # the string in two halves hinged at the nocks, so the draw can pull it into a V
        Bone("bow_string", "bow", (-5.1, gy + 2.1, 0)),
        Bone("bow_string_upper", "bow_string", (-5.1, gy + 2.1, -7.5), cubes=[K("bow", -5.1, gy + 1.6, -7.5, 0, 1, 7.5)]),
        Bone("bow_string_lower", "bow_string", (-5.1, gy + 2.1, 7.5), cubes=[K("bow", -5.1, gy + 1.6, 0, 0, 1, 7.5)]),
    ]
    TAGS.clear()
    for b in out:
        for c in b.cubes:
            TAGS[_key(b.name, c[0], c[1], c[2])] = (c[3], c[4])
    return out


def post_geo(geo: dict) -> None:
    """Vanilla texel density: per-face UVs at 1 texel per model pixel (the build only switches to
    per-face UVs for density > 1, the surface painter needs them)."""
    hd = to_geo_hd(bones(), "geometry.frost_stray", 1, bounds=(2, 3), sizes=(64, 128, 256))
    geo.clear()
    geo.update(hd)


# ---------------------------------------------------------------------------------------- clips
# Vanilla HumanoidModel BOW_AND_ARROW: rightArm.xRot = leftArm.xRot = -PI/2, rightArm.yRot = -0.1,
# leftArm.yRot = 0.5 (the left hand reaches across to the string). Geo signs checked in the bestiary.
AIM_R = [-90, -6, 0]
AIM_L = [-90, 29, 0]


def clips() -> dict:
    # ---- idle: vanilla arm bob (zRot cos(age*0.09), xRot sin(age*0.067)), a slow look round, the
    # crown crystals shimmer (tiny scale breath).
    L = 6.0
    idle = {
        "arm_left": {"rotation": cycle(L / 2, 12, lambda ph: [-3 * wave(ph, 0.3), 0, -3 - 3 * wave(ph)])},
        "arm_right": {"rotation": cycle(L / 2, 12, lambda ph: [3 * wave(ph, 0.3), 0, 3 + 3 * wave(ph)])},
        "head": {"rotation": cycle(L, 12, lambda ph: [-2 + 2 * wave(2 * ph, 0.3), 14 * wave(ph), 0])},
        "ice_crown": {"scale": cycle(L / 2, 6, lambda ph: [1, 1 + 0.04 * wave(ph), 1])},
    }

    # ---- walk: the vanilla humanoid walk (legs cos(swing*0.6662)*1.4*amount, arms opposite at half
    # that), plus the idle arm bob.
    P = 1.2
    walk = {
        "leg_left": {"rotation": cycle(P, 12, lambda ph: [32 * wave(ph), 0, 0])},
        "leg_right": {"rotation": cycle(P, 12, lambda ph: [-32 * wave(ph), 0, 0])},
        "arm_left": {"rotation": cycle(P, 12, lambda ph: [-24 * wave(ph), 0, -3])},
        "arm_right": {"rotation": cycle(P, 12, lambda ph: [24 * wave(ph), 0, 3])},
        "ice_crown": {"rotation": cycle(P, 12, lambda ph: [0, 0, 1.5 * wave(2 * ph, 0.2)])},
    }

    # ---- attack: the vanilla skeleton bow pose - both arms raised level, the left one angled in to
    # the string - the string drawn back into a V and the limbs bending (0.3 -> 0.68 s), release with
    # a small kick of the bow arm and the string snapping past rest, then back down.
    T = (0.22, 0.68, 0.74, 0.86, 1.0)    # raise, full draw, release, recoil, settle

    def shot(a, b, c, d):
        return {"rotation": kf({0: [0, 0, 0], T[0]: a, T[1]: b, T[2]: c, T[3]: d, T[4]: [0, 0, 0]})}
    attack = {
        "arm_right": shot(AIM_R, AIM_R, [-94, -6, 0], [-97, -6, 0]),
        "arm_left": shot(AIM_L, [-88, 34, 0], [-86, 22, 0], [-88, 26, 0]),
        "head": shot([-2, 0, 0], [-3, 0, 0], [-3, 0, 0], [-4, 0, 0]),
        "body": shot([0, -4, 0], [0, -6, 0], [0, -6, 0], [-2, -4, 0]),
        "bow_upper": shot([-2, 0, 0], [-12, 0, 0], [5, 0, 0], [-2, 0, 0]),
        "bow_lower": shot([2, 0, 0], [12, 0, 0], [-5, 0, 0], [2, 0, 0]),
        "bow_upper_tip": shot([-1, 0, 0], [-6, 0, 0], [4, 0, 0], [0, 0, 0]),
        "bow_lower_tip": shot([1, 0, 0], [6, 0, 0], [-4, 0, 0], [0, 0, 0]),
        "bow_string_upper": shot([4, 0, 0], [30, 0, 0], [-8, 0, 0], [3, 0, 0]),
        "bow_string_lower": shot([-4, 0, 0], [-30, 0, 0], [8, 0, 0], [-3, 0, 0]),
    }

    # ---- volley: both arms raised to the sky gathering the cold (the crown flares), then thrust
    # forward level like a zombie's reach, a little crouch into it.
    vt = (0, 0.5, 1.2, 1.4, 1.7)

    def v(*poses):
        return {"rotation": kf(dict(zip(vt, [[0, 0, 0], *poses, [0, 0, 0]])))}
    volley = {
        "arm_left": v([-170, 0, -12], [-176, 0, -16], [-90, 0, -4]),
        "arm_right": v([-170, 0, 12], [-176, 0, 16], [-90, 0, 4]),
        "head": v([-18, 0, 0], [-22, 0, 0], [6, 0, 0]),
        "body": v([-4, 0, 0], [-6, 0, 0], [8, 0, 0]),
        "leg_left": v([0, 0, 0], [0, 0, 0], [-8, 0, 0]),
        "leg_right": v([0, 0, 0], [0, 0, 0], [6, 0, 0]),
    }
    volley["ice_crown"] = {"scale": kf({0: [1, 1, 1], 0.5: [1.12, 1.3, 1.12], 1.2: [1.18, 1.45, 1.18],
                                        1.35: [0.92, 0.85, 0.92], 1.5: [1, 1, 1], 1.7: [1, 1, 1]})}
    volley["root"] = {"position": kf({0: [0, 0, 0], 0.5: [0, 0.6, 0], 1.2: [0, 1, 0], 1.4: [0, -0.4, 0], 1.7: [0, 0, 0]})}

    # ---- hurt: a short knock back, the head and arms a beat behind.
    def rattle(a):
        return {"rotation": kf({0: [0, 0, 0], 0.06: a, 0.14: [-x * 0.5 for x in a], 0.22: [x * 0.2 for x in a], 0.3: [0, 0, 0]})}
    hurt = {"body": rattle([-8, 6, 0]), "head": rattle([-10, -6, 4]),
            "arm_left": rattle([-10, 0, -8]), "arm_right": rattle([-8, 0, 8])}

    # ---- death: the vanilla fall onto the side (LivingEntityRenderer: zRot 90 deg with a sqrt
    # ease over 20 ticks), the crown tipping off a little as it hits.
    D = 1.0
    fall = {0: [0, 0, 0]}
    for i in range(1, 11):
        t = i / 10
        fall[round(t, 2)] = [0, 0, round(90 * min(1.0, _m.sqrt(t * 1.6 if t < 0.625 else 1.0)), 2)]
    death = {
        "root": {"rotation": kf(fall)},
        "arm_left": {"rotation": kf({0: [0, 0, 0], 0.4: [-10, 0, -10], 0.7: [-20, 0, -6], D: [-18, 0, -6]})},
        "arm_right": {"rotation": kf({0: [0, 0, 0], 0.4: [-8, 0, 8], 0.7: [-24, 0, 12], D: [-22, 0, 12]})},
        "head": {"rotation": kf({0: [0, 0, 0], 0.3: [-14, 0, 0], 0.7: [6, 0, 0], D: [4, 0, 0]})},
        "ice_crown": {"position": kf({0: [0, 0, 0], 0.62: [0, 0, 0], 0.75: [0, 0.6, -0.4], D: [0, -0.3, -0.6]}),
                      "rotation": kf({0: [0, 0, 0], 0.62: [0, 0, 0], 0.8: [16, 0, 10], D: [14, 0, 10]})},
    }
    return {"idle": clip(L, idle, loop=True), "walk": clip(P, walk, loop=True), "attack": clip(1.0, attack),
            "volley": clip(1.7, volley), "hurt": clip(0.3, hurt), "death": clip(D, death, loop="hold_on_last_frame")}


# ---------------------------------------------------------------------------------------- texture
ICE = ["#1d4a73", "#3479b0", "#62bde6", "#aee6f8", "#effcff"]    # deep, shade, cyan core, light, top
RIME = "#d6eff6"
WOOD = ["#4a4352", "#6e6679", "#968fa3"]                         # frost-silvered bow wood
LEATHER = ["#1c1a20", "#2e2934", "#4a4152"]
STRING = "#e6f2f6"

# the vanilla stray's pale eye pixels (stray.png head front, row 12): outer, inner | inner, outer
EYE_PIXELS = {(9, 12): 0, (10, 12): 1, (13, 12): 1, (14, 12): 0}
EYES = {False: ["#7fd2ff", "#d2f6ff"], True: ["#c8f2ff", "#ffffff"]}

# Kristallbrecher: the grey-teal rags recoloured by brightness to glacier blue
RAID_CLOTH = ["#0f2234", "#183552", "#21476c", "#2d5b85", "#3d73a0", "#5590bd"]
RAID_MAP = {"394e4f": 1, "465b5c": 2, "445c5d": 2, "576c6d": 3, "617677": 4}   # vanilla rag tones
# ice plates grown onto the raid rags: (vanilla part, face, u, v) of the top-left texel of a 2x2 facet
RAID_PLATES = [("body", "south", 34, 22), ("body", "north", 22, 23), ("rarm", "north", 45, 21),
               ("larm", "north", 45, 21), ("rleg", "north", 4, 21), ("lleg", "south", 13, 22),
               ("head", "west", 17, 9), ("head", "east", 2, 9)]

_FACE = {(0, 0, -1): "north", (0, 0, 1): "south", (1, 0, 0): "west", (-1, 0, 0): "east",
         (0, 1, 0): "up", (0, -1, 0): "down"}


def _lum(c) -> float:
    return 0.299 * c[0] + 0.587 * c[1] + 0.114 * c[2]


def _vanilla(model: VanillaModel, part: str, point, normal):
    """(colour, u, v, face) of the vanilla pixel under a surface point of one vanilla part."""
    best = model.locate(point, normal, only=[part])
    if best is None or best[0] > model.tolerance:
        return None, None, None, None
    _, p, face, lp = best
    u, v = p.texel(face, lp)
    u = min(max(int(u), 0), model.img.size[0] - 1)
    v = min(max(int(v), 0), model.img.size[1] - 1)
    c = model.img.getpixel((u, v))
    return (c if c[3] else None), u, v, face


def _opaque(model, u, v) -> bool:
    w, h = model.img.size
    return 0 <= u < w and 0 <= v < h and model.img.getpixel((u, v))[3] > 0


def _cloth(part, point, normal, raid: bool):
    col, u, v, face = _vanilla(CLOTHES, part, point, normal)
    if col is None:
        return None
    side = face not in ("top", "bottom")
    if raid:
        for (pp, pf, u0, v0) in RAID_PLATES:
            if pp == part and pf == _FACE[tuple(normal)] and 0 <= u - u0 <= 1 and 0 <= v - v0 <= 1:
                return _c(ICE[(4, 3, 2, 1)[(v - v0) * 2 + (u - u0)]])
    # a drip tip of the ragged hem (nothing below it, nothing beside it) is frozen to rime
    if side and not _opaque(CLOTHES, u, v + 1) and not _opaque(CLOTHES, u - 1, v) and not _opaque(CLOTHES, u + 1, v):
        return _c(RIME) if not raid else _c(ICE[3])
    if not raid:
        return col
    hexed = "%02x%02x%02x" % col[:3]
    if hexed in RAID_MAP:
        return _c(RAID_CLOTH[RAID_MAP[hexed]])
    lum = _lum(col)
    if col[2] > col[0] + 30:             # the pale-blue gem of the vanilla strap stays ice
        return _c(ICE[3])
    return _c(ICE[4] if lum > 210 else ICE[3])   # the light strap and its stitches turn to ice


def _bone(part, point, normal, raid: bool):
    col, u, v, face = _vanilla(SKELETON, part, point, normal)
    if col is None:
        return None
    if part == "head" and face == "north" and (u, v) in EYE_PIXELS:
        return (_c(EYES[raid][EYE_PIXELS[(u, v)]]), True)
    return col


def _ice(face: str, j: int, h: int, lit: bool, glow: bool = False):
    """Crisp ice: light top edge, cyan core on the lit faces, darker blue shade on the far faces."""
    if face == "up":
        return (_c(ICE[4]), glow)
    if face == "down":
        return _c(ICE[1])
    if j == 0:
        return (_c(ICE[4] if lit else ICE[3]), glow)
    if j == h - 1 and h > 2:
        return _c(ICE[1] if lit else ICE[0])
    return (_c(ICE[2] if lit else ICE[1]), glow and lit)


def _icicle(face: str, j: int, h: int, lit: bool):
    """Hanging icicle: white where it grows out of the rag, pale cyan body, a cyan point (kept light
    so it reads as ice, not as a dark boot)."""
    if face == "up":
        return _c(ICE[4])
    if face == "down":
        return _c(ICE[2])
    if j == 0:
        return _c(ICE[4] if lit else ICE[3])
    return _c(ICE[2] if lit else ICE[1]) if j == h - 1 else _c(ICE[3] if lit else ICE[2])


def _bow(bone: str, face: str, j: int, size, point):
    if bone.startswith("bow_string"):
        return _c(STRING)
    if bone == "bow":                                        # leather-wrapped grip, raised band
        if face == "down":
            return _c(LEATHER[0])
        if face == "up":
            return _c(LEATHER[2])
        return _c(LEATHER[2] if face in ("north", "south") and j == 0 else LEATHER[1])
    az = abs(point[2])
    if bone.endswith("_tip") and (az >= 7 or tuple(size) == (1, 1, 1)):
        return _ice(face, j, 1, face in ("north", "east", "west"))   # frozen recurved tips and nocks
    if face == "up":
        return _c(WOOD[2])                                   # belly towards the string, lit
    if face in ("down", "north", "south"):
        return _c(WOOD[0])
    if bone.endswith("_tip") and az < 6.6:
        return _c(WOOD[0])                                   # joint between the limb segments
    return _c(WOOD[1])


def _material(raid: bool):
    def material(p, cube, name):
        if not TAGS:
            bones()
        kind, part = TAGS.get(_key(name, cube["origin"], cube["size"], cube.get("inflate", 0)), ("?", ""))
        for tx, ty, point, normal in _texels(cube):
            face = _FACE[tuple(normal)]
            uv = cube["uv"][face]
            j, h = ty - int(uv["uv"][1]), int(uv["uv_size"][1])
            # lit faces: front and the outer side (light from above-front)
            outer = (face == "west" and point[0] >= 0) or (face == "east" and point[0] < 0)
            lit = face == "north" or outer
            if kind == "bone":
                out = _bone(part, point, normal, raid)
            elif kind == "cloth":
                out = _cloth(part, point, normal, raid)
            elif kind == "crown":
                out = _ice(face, j, h, lit, glow=True)
            elif kind == "ice":
                out = _ice(face, j, h, lit)
            elif kind == "icicle":
                out = _icicle(face, j, h, lit)
            elif kind == "bow":
                out = _bow(name, face, j, cube["size"], point)
            else:
                out = None
            colour, glow = out if isinstance(out, tuple) and len(out) == 2 and not isinstance(out[0], int) else (out, False)
            if colour is None:
                continue
            p.img.putpixel((tx, ty), colour)
            if glow:
                p.glow.putpixel((tx, ty), colour)
    return material


SPEC = {
    "name": "Frost Stray", "name_de": "Frost-Eiswanderer", "faction": "Living",
    "summary": "Ein Vanilla-Streuner mit eisigem Einschlag: das bekannte Skelett im zerlumpten Kapuzenmantel, dazu eine Krone aus fünf Eiskristallen auf der Kapuze, Kristallbüschel auf den Schultern, Eiszapfen an den Mantelfetzen und blassblau leuchtende Augen. Spannt den Bogen in der Vanilla-Zielhaltung und ruft mit erhobenen Armen eine Eissalve herbei.",
    "abilities": ["Eisbogen-Schuss mit Verlangsamung", "Aufgeladene Eissalve", "Leuchtende Eiskrone"],
    "sounds": ["frost_stray/ambient", "frost_stray/hurt", "frost_stray/death", "frost_stray/volley"],
    "triggers": ["volley"],
    "density": 1, "post_geo": post_geo, "bones": bones, "clips": clips, "scale": 1.0, "bounds": (2, 3),
    "materials": [("*", _material(False))],
    "texture_variants": {"_raid": [("*", _material(True))]},
}
