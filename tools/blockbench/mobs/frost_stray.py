"""Frost Stray: the vanilla Minecraft stray with a few chunky frost additions (VANILLA-PLUS rule),
played as a lonely, ancient frost archer - a frost king of the dead: cold, patient, deadly calm.

Hitbox 1.10 x 1.95. Ranged: bow shot ("attack") and a charged ice volley ("volley").
Build (faces -Z, model left = +X): the exact vanilla skeleton model in its vanilla sizes and pivots -
8x8x8 skull, 8x12x4 ribcage, 2x12x2 arms and legs (the ribs live in the texture, as in vanilla) - plus
the vanilla stray clothing layer as inflated (+0.25) cubes: hood, robe, 4x12x4 sleeves and leg rags.
Character, in a few chunky groups:
* the ICE CROWN of five 2x2 crystal spikes on the hood (front one tallest) - the signature;
* a QUIVER of ice arrows slung diagonally across the back (right hip to left shoulder), the glowing
  arrow tips showing over the left shoulder - the draw hand's side;
* an ice crystal cluster on the right (bow) shoulder only, so the silhouette is asymmetric:
  crystals right, arrows left;
* the cloth in the wind: a hood tail and two tattered cloak tails at the back hem, blown back and
  fluttering in every clip;
* a frost breath puff (a 2x2x2 rime cube hidden inside the skull at rest; the clips push it out of
  the mouth, let it grow and drift, then shrink it away);
* cold calm eyes: narrow glowing slits in dark sockets (glowmask); frost creeping up from the feet.
Bow (approved shape, unchanged): grip, two-segment limbs with frozen recurved tips and a two-half
string, held at the end of the right arm. The stave lies along Z through the hand, so with the arm
raised level (vanilla skeleton aim pose) it stands upright, string towards the archer.
Texture: 1 texel per model pixel everywhere. Skeleton and clothing are the vanilla stray.png and
stray_overlay.png pixels (sampled onto the per-face UVs); rags and tails painted in the vanilla rag
tones with rimed drip tips. Ice: five flat tones, lit top, cyan core, dark-blue shade. "_raid"
(Kristallbrecher) uses the same UVs: the clothing recoloured glacier blue with a few ice plates and
white-hot eyes.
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


def _shoulder() -> list[Bone]:
    """Three crystals leaning apart on the right (bow) shoulder, sitting on the sleeve top at y 24.25.
    The left shoulder stays free for the arrows over it."""
    return [
        Bone("frost_shoulder_right", "body", (-6, 24, 0), rotation=(0, 0, -14), cubes=[
            K("ice", -7, 24, -1, 2, 4, 2), K("ice", -6.5, 28, -0.5, 1, 1, 1)]),
        Bone("frost_shoulder_right_back", "body", (-5.5, 24, 1), rotation=(-28, 0, -24), cubes=[
            K("ice", -6.5, 24, 0.5, 2, 3, 2)]),
        Bone("frost_shoulder_right_front", "body", (-5.5, 24, -1.2), rotation=(26, 0, -34), cubes=[
            K("ice", -7, 24, -1.7, 1, 2, 1)]),
    ]


# the quiver: a 3x11x2 leather tube on the back of the robe (z 2.25), tilted so its top points at
# the left shoulder; three ice arrow tips of stepped length stand out of it as one chunky bundle.
QUIVER_PIVOT = (0, 18, 2.3)
QUIVER_TILT = 30          # degrees about Z, top towards +X (model left)


def _quiver() -> list[Bone]:
    px, py, pz = QUIVER_PIVOT
    return [
        Bone("quiver", "body", QUIVER_PIVOT, rotation=(0, 0, QUIVER_TILT), cubes=[
            K("quiver", px - 1.5, py - 5.5, pz, 3, 11, 2)]),
        Bone("quiver_arrows", "quiver", (px, py + 5.5, pz + 1), cubes=[
            K("arrow", px - 1.5, py + 4.5, pz + 0.5, 1, 4, 1),
            K("arrow", px - 0.5, py + 4.5, pz + 0.5, 1, 6, 1),
            K("arrow", px + 0.5, py + 4.5, pz + 0.5, 1, 3, 1)]),
    ]


# cloth in the wind: (bone, parent, pivot, cube origin, size, rest tilt X). The hood tail hangs from
# the back of the hood, the cloak tails from the back hem of the robe; all lean back in the wind.
WIND = [
    ("hood_tail", "head", (0, 25.5, 4.1), (-2, 19.5, 4.05), (4, 6, 1), 14),
    ("cloak_tail_left", "body", (2, 12.25, 2.3), (0, 4.25, 2.3), (4, 8, 1), 10),
    ("cloak_tail_right", "body", (-2, 12.25, 2.3), (-4, 4.25, 2.3), (4, 8, 1), 10),
]
# ragged hem of the wind tails: rows cut off the bottom of each column (by x, from -X to +X)
TAIL_CUT = {"hood_tail": (2, 0, 1, 3), "cloak_tail_left": (1, 3, 0, 2), "cloak_tail_right": (2, 0, 3, 1)}

# frost breath: a 2x2x2 puff hidden inside the skull behind the mouth until a clip blows it out
BREATH = (0, 25.2, -2.5)     # mouth height (row 14 of the face), below the eyes


def bones() -> list[Bone]:
    def limb(name, parent, pivot, bone_cube, cloth_cube, part, extra=()):
        return Bone(name, parent, pivot, cubes=[
            K("bone", *bone_cube, part=part), K("cloth", *cloth_cube, part=part, inflate=OUTER), *extra])

    bx, by, bz = BREATH
    out = [
        Bone("root", None, (0, 0, 0)),
        Bone("body", "root", (0, 24, 0), cubes=[
            K("bone", -4, 12, -2, 8, 12, 4, part="body"), K("cloth", -4, 12, -2, 8, 12, 4, part="body", inflate=OUTER)]),
        Bone("head", "body", (0, 24, 0), cubes=[
            K("bone", -4, 24, -4, 8, 8, 8, part="head"), K("cloth", -4, 24, -4, 8, 8, 8, part="head", inflate=OUTER)]),
        Bone("frost_breath", "head", BREATH, cubes=[K("breath", bx - 1, by - 1, bz - 1, 2, 2, 2)]),
        Bone("ice_crown", "head", (0, 32, 0)),
        _spike("ice_crown_front", 0, -2.5, 4, 2, (12, 0)),
        _spike("ice_crown_front_left", 2.6, -1.6, 3, 1, (8, 20)),
        _spike("ice_crown_front_right", -2.6, -1.6, 3, 1, (8, -20)),
        _spike("ice_crown_back_left", 2, 2, 2, 1, (-16, 14)),
        _spike("ice_crown_back_right", -2, 2, 2, 1, (-16, -14)),
        *_shoulder(), *_quiver(),
        *[Bone(n, par, piv, rotation=(tilt, 0, 0), cubes=[K("rag", *o, *sz)]) for n, par, piv, o, sz, tilt in WIND],
        limb("arm_left", "body", (5, 22, 0), (4, 12, -1, 2, 12, 2), (4, 12, -2, 4, 12, 4), "larm"),
        limb("arm_right", "body", (-5, 22, 0), (-6, 12, -1, 2, 12, 2), (-8, 12, -2, 4, 12, 4), "rarm"),
        limb("leg_left", "root", (2, 12, 0), (1, 0, -1, 2, 12, 2), (-0.1, 0, -2, 4, 12, 4), "lleg"),
        limb("leg_right", "root", (-2, 12, 0), (-3, 0, -1, 2, 12, 2), (-3.9, 0, -2, 4, 12, 4), "rleg"),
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
SKY = -148                       # volley: the arms raised to the sky (about 58 degrees above level)


def _gust(ph: float) -> float:
    """Irregular icy wind, about 0..1: a slow swell with a quicker gust on top (periodic in ph);
    the loop starts in a lull, so the cloth leans little more than its rest tilt at ph 0."""
    ph += 0.8
    return 0.5 + 0.32 * wave(ph, 0.1) + 0.18 * wave(3 * ph, 0.35)


def _plateau(ph: float) -> float:
    """-1..1 with long holds at both ends: a patient look to one side, a slow turn, a hold."""
    return max(-1.0, min(1.0, 1.7 * wave(ph)))


def _breath(starts, length: float, dur: float = 0.9, rise: float = 1.0, size: float = 1.5,
            reach: float = 6.0) -> dict:
    """Frost breath: the puff hidden in the skull slides out of the mouth, grows and drifts forward
    (sinking a little in the cold), then shrinks away and is put back inside in one hundredth of a second (so it never
    travels back in sight)."""
    pos, scl = {0: [0, 0, 0]}, {0: [1, 1, 1]}
    for t in starts:
        pos.update({t: [0, 0, 0], t + 0.13 * dur: [0, 0.2, -3.2], t + 0.6 * dur: [0, rise * 0.7, -reach * 0.75],
                    t + dur: [0, rise, -reach], t + dur + 0.01: [0, 0, 0]})
        scl.update({t: [0.6, 0.6, 0.6], t + 0.13 * dur: [1, 1, 1], t + 0.6 * dur: [size, size, size],
                    t + dur: [0.15, 0.15, 0.15], t + dur + 0.01: [0.6, 0.6, 0.6]})
    pos[length], scl[length] = [0, 0, 0], [1, 1, 1]
    return {"position": kf(pos), "scale": kf(scl)}


def clips() -> dict:
    # ---- idle: a proud, upright archer standing in the icy wind. Chin a little up, the bow arm
    # lowered but ready, a patient look along the horizon (hold, slow turn, hold), two calm frost
    # breaths per loop, the hood and cloak tails blown back and fluttering in gusts, the crown
    # crystals breathing with a faint shimmer.
    L = 6.0
    idle = {
        "head": {"rotation": cycle(L, 24, lambda ph: [-4 + 1.2 * wave(2 * ph, 0.3), 16 * _plateau(ph), 0])},
        "body": {"rotation": cycle(L, 12, lambda ph: [-1.5 + 0.6 * wave(2 * ph), 2 * _plateau(ph), 0])},
        "arm_right": {"rotation": cycle(L / 2, 12, lambda ph: [-10 + 1.5 * wave(ph, 0.3), 4, 4 + 1.5 * wave(ph)])},
        "arm_left": {"rotation": cycle(L / 2, 12, lambda ph: [-1.5 * wave(ph, 0.3), 0, -3 - 1.5 * wave(ph)])},
        "ice_crown": {"scale": cycle(L / 2, 6, lambda ph: [1, 1 + 0.04 * wave(ph), 1])},
        "hood_tail": {"rotation": cycle(L, 36, lambda ph: [16 * _gust(ph - 0.04) + 3 * wave(9 * ph), 0, 4 * wave(6 * ph, 0.2)])},
        "cloak_tail_left": {"rotation": cycle(L, 36, lambda ph: [18 * _gust(ph) + 4 * wave(12 * ph), 0, -3 * wave(6 * ph)])},
        "cloak_tail_right": {"rotation": cycle(L, 36, lambda ph: [18 * _gust(ph - 0.02) + 4 * wave(12 * ph, 0.4), 0, 3 * wave(6 * ph, 0.3)])},
        "frost_breath": _breath((0.9, 3.9), L, rise=-0.3, size=1.25, reach=7),
    }

    # ---- walk: measured, silent hunter steps - shorter strides than vanilla, the weight rolled
    # softly over each foot (a small dip at every plant), the body stays tall, the head steady and
    # turning against the step, the bow arm held low and ready, only the free arm swinging. The
    # wind tails trail behind.
    P = 1.2
    walk = {
        "leg_left": {"rotation": cycle(P, 12, lambda ph: [22 * wave(ph), 0, 0])},
        "leg_right": {"rotation": cycle(P, 12, lambda ph: [-22 * wave(ph), 0, 0])},
        "arm_left": {"rotation": cycle(P, 12, lambda ph: [-16 * wave(ph), 0, -3])},
        "arm_right": {"rotation": cycle(P, 12, lambda ph: [-14 + 4 * wave(ph), 4, 4])},
        "body": {"rotation": cycle(P, 12, lambda ph: [-1, 3 * wave(ph), 0])},
        "head": {"rotation": cycle(P, 12, lambda ph: [-3, -3 * wave(ph), 0])},
        "root": {"position": cycle(P, 12, lambda ph: [0, 0.1 - 0.35 * abs(wave(ph)), 0])},
        "ice_crown": {"rotation": cycle(P, 12, lambda ph: [0, 0, 1.2 * wave(2 * ph, 0.2)])},
        "hood_tail": {"rotation": cycle(P, 12, lambda ph: [24 + 5 * wave(2 * ph, 0.1), 0, 3 * wave(ph)])},
        "cloak_tail_left": {"rotation": cycle(P, 12, lambda ph: [34 + 7 * wave(2 * ph), 0, -3 * wave(ph)])},
        "cloak_tail_right": {"rotation": cycle(P, 12, lambda ph: [34 + 7 * wave(2 * ph, 0.25), 0, 3 * wave(ph)])},
    }

    # ---- attack: slow, precise draw - the bow comes up level, the string is drawn back steadily
    # into a V while the limbs bend (0.18 -> 0.62 s), a dead-still aim (0.62 -> 0.72), then a crisp
    # release: the string snaps past rest, the bow arm kicks up, the draw hand flies back open
    # behind the ear and a short frost breath is let out; the cloth flicks with the shot, settles.
    T = (0.18, 0.62, 0.72, 0.745, 0.82, 1.0)    # raised, full draw, still aim, release, recoil, settle

    def shot(a, b, c, d, e=(0, 0, 0)):
        return {"rotation": kf({0: [0, 0, 0], T[0]: a, T[1]: b, T[2]: b, T[3]: c, T[4]: d, T[5]: list(e)})}
    attack = {
        "arm_right": shot(AIM_R, AIM_R, [-99, -6, 0], [-96, -6, 0]),
        "arm_left": shot(AIM_L, [-88, 38, 0], [-84, 52, -6], [-86, 44, -4]),
        "head": shot([-3, -4, 0], [-3, -8, 0], [-5, -8, 0], [-4, -6, 0]),
        "body": shot([0, -6, 0], [0, -10, 0], [-2, -12, 0], [-1, -9, 0]),
        "bow_upper": shot([-2, 0, 0], [-14, 0, 0], [6, 0, 0], [-2, 0, 0]),
        "bow_lower": shot([2, 0, 0], [14, 0, 0], [-6, 0, 0], [2, 0, 0]),
        "bow_upper_tip": shot([-1, 0, 0], [-7, 0, 0], [5, 0, 0], [0, 0, 0]),
        "bow_lower_tip": shot([1, 0, 0], [7, 0, 0], [-5, 0, 0], [0, 0, 0]),
        "bow_string_upper": shot([4, 0, 0], [32, 0, 0], [-10, 0, 0], [3, 0, 0]),
        "bow_string_lower": shot([-4, 0, 0], [-32, 0, 0], [10, 0, 0], [-3, 0, 0]),
        "hood_tail": shot([10, 0, 0], [8, 0, 0], [24, 0, 4], [16, 0, -2]),
        "cloak_tail_left": shot([12, 0, 0], [10, 0, 0], [28, 0, -4], [20, 0, 2]),
        "cloak_tail_right": shot([12, 0, 0], [10, 0, 0], [24, 0, 4], [18, 0, -2]),
        "frost_breath": _breath((T[3],), 1.0, dur=0.24, rise=-0.2, size=1.1, reach=5),
    }

    # ---- volley (1.7 s; the ice arrows fly at 0.9 s = the 18-tick warmup): a short gathering crouch,
    # then the bow is raised to the sky, drawn slowly with the crown flaring, released at 0.9 with a
    # kick that rocks the body, the gaze held on the sky while the arrows fall, a long frost breath,
    # then the archer lowers the bow.
    vt = (0, 0.22, 0.48, 0.86, 0.9, 1.02, 1.32, 1.7)   # rest, gather, raised, full draw, release, recoil, hold, rest

    def v(*poses):
        return {"rotation": kf(dict(zip(vt, [[0, 0, 0], *poses, [0, 0, 0]])))}
    volley = {
        "arm_right": v([-20, -6, 8], [SKY, -6, 0], [SKY, -6, 0], [SKY - 8, -6, 0], [SKY - 5, -6, 0], [SKY + 4, -6, 0]),
        "arm_left": v([-14, 10, -6], [SKY + 4, 29, 0], [SKY + 6, 40, 0], [SKY + 10, 54, -6], [SKY + 8, 46, -4], [SKY + 12, 34, 0]),
        "head": v([8, 0, 0], [-26, -4, 0], [-30, -6, 0], [-34, -6, 0], [-32, -6, 0], [-28, -4, 0]),
        "body": v([5, 0, 0], [-5, -6, 0], [-7, -10, 0], [-9, -12, 0], [-8, -9, 0], [-5, -6, 0]),
        "leg_left": v([5, 0, 0], [6, 0, 0], [6, 0, 0], [7, 0, 0], [6, 0, 0], [5, 0, 0]),
        "leg_right": v([-5, 0, 0], [-8, 0, 0], [-8, 0, 0], [-9, 0, 0], [-8, 0, 0], [-6, 0, 0]),
        "bow_upper": v([0, 0, 0], [-2, 0, 0], [-14, 0, 0], [6, 0, 0], [-2, 0, 0], [0, 0, 0]),
        "bow_lower": v([0, 0, 0], [2, 0, 0], [14, 0, 0], [-6, 0, 0], [2, 0, 0], [0, 0, 0]),
        "bow_string_upper": v([0, 0, 0], [4, 0, 0], [32, 0, 0], [-10, 0, 0], [3, 0, 0], [0, 0, 0]),
        "bow_string_lower": v([0, 0, 0], [-4, 0, 0], [-32, 0, 0], [10, 0, 0], [-3, 0, 0], [0, 0, 0]),
        "hood_tail": v([6, 0, 0], [16, 0, 0], [20, 0, 0], [34, 0, 6], [24, 0, -3], [18, 0, 0]),
        "cloak_tail_left": v([4, 0, 0], [14, 0, 0], [22, 0, 0], [38, 0, -6], [26, 0, 3], [18, 0, 0]),
        "cloak_tail_right": v([4, 0, 0], [14, 0, 0], [22, 0, 0], [34, 0, 6], [24, 0, -3], [18, 0, 0]),
    }
    volley["ice_crown"] = {"scale": kf({0: [1, 1, 1], 0.22: [0.94, 0.9, 0.94], 0.48: [1.12, 1.3, 1.12],
                                        0.86: [1.2, 1.5, 1.2], 0.9: [0.9, 0.82, 0.9], 1.02: [1.06, 1.12, 1.06],
                                        1.32: [1, 1, 1], 1.7: [1, 1, 1]})}
    volley["root"] = {"position": kf({0: [0, 0, 0], 0.22: [0, -0.6, 0], 0.48: [0, 0.2, 0], 0.86: [0, 0.3, 0],
                                      0.9: [0, -0.5, 0], 1.02: [0, -0.2, 0], 1.7: [0, 0, 0]})}
    volley["frost_breath"] = _breath((0.94,), 1.7, dur=0.7, rise=0.6, size=1.5, reach=6)

    # ---- hurt: a short knock back, the head and arms a beat behind, the cloth whipped.
    def rattle(a):
        return {"rotation": kf({0: [0, 0, 0], 0.06: a, 0.14: [-x * 0.5 for x in a], 0.22: [x * 0.2 for x in a], 0.3: [0, 0, 0]})}
    hurt = {"body": rattle([-8, 6, 0]), "head": rattle([-10, -6, 4]),
            "arm_left": rattle([-10, 0, -8]), "arm_right": rattle([-8, 0, 8]),
            "hood_tail": rattle([24, 0, 6]), "cloak_tail_left": rattle([20, 0, -6]), "cloak_tail_right": rattle([22, 0, 6])}

    # ---- death: the vanilla fall onto the side (LivingEntityRenderer: zRot 90 deg with a sqrt
    # ease over 20 ticks), the crown tipping off a little as it hits, the cloth settling.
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
        "hood_tail": {"rotation": kf({0: [0, 0, 0], 0.3: [18, 0, 0], 0.7: [-6, 0, 0], D: [-10, 0, 0]})},
        "cloak_tail_left": {"rotation": kf({0: [0, 0, 0], 0.3: [16, 0, 0], 0.7: [-4, 0, 0], D: [-8, 0, 0]})},
        "cloak_tail_right": {"rotation": kf({0: [0, 0, 0], 0.3: [14, 0, 0], 0.7: [-4, 0, 0], D: [-8, 0, 0]})},
    }
    return {"idle": clip(L, idle, loop=True), "walk": clip(P, walk, loop=True), "attack": clip(1.0, attack),
            "volley": clip(1.7, volley), "hurt": clip(0.3, hurt), "death": clip(D, death, loop="hold_on_last_frame")}


# ---------------------------------------------------------------------------------------- texture
ICE = ["#1d4a73", "#3479b0", "#62bde6", "#aee6f8", "#effcff"]    # deep, shade, cyan core, light, top
RIME = "#d6eff6"
WOOD = ["#4a4352", "#6e6679", "#968fa3"]                         # frost-silvered bow wood
LEATHER = ["#1c1a20", "#2e2934", "#4a4152"]
STRING = "#e6f2f6"
QUIVER = ["#23283a", "#353d52", "#4d5871", "#6c7a96"]            # frost-dulled blue-grey leather
STITCH = "#8b98b3"
FLETCH = ["#9fb6c4", "#e6f2f6"]                                  # white goose fletching, shade | lit
RAG = ["#394e4f", "#465b5c", "#576c6d", "#617677"]               # the vanilla stray rag tones

# the vanilla stray's pale eye pixels (stray.png head front, row 12): outer, inner | inner, outer
EYE_PIXELS = {(9, 12): 0, (10, 12): 1, (13, 12): 1, (14, 12): 0}
EYES = {False: ["#62c4f4", "#d2f6ff"], True: ["#c8f2ff", "#ffffff"]}
# cold, calm stare: a heavy dark lid row over each eye and a shadowed row under it, so the eyes
# read as narrow glowing slits in deep sockets (not the wide-eyed vanilla look)
SOCKETS = {(9, 11): "#56696b", (10, 11): "#56696b", (13, 11): "#56696b", (14, 11): "#56696b",
           (9, 13): "#6a8183", (10, 13): "#6a8183", (13, 13): "#6a8183", (14, 13): "#6a8183"}

# frost creeping up from the feet: jagged frost line per pixel column (repeats every 8 columns)
FROST_JAG = (2, 4, 1, 3, 0, 2, 5, 1)
FROST_CLOTH = {"394e4f": "#4c6f7b", "465b5c": "#5c8290", "445c5d": "#5c8290", "576c6d": "#7aa3b0",
               "617677": "#9cc6d2"}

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


def _frost_line(point, normal, base: float, step: float) -> float:
    """Height (model px above the sole) the frost reaches at this surface column."""
    across = point[2] if normal[0] else point[0]
    return base + step * FROST_JAG[int(_m.floor(across + 16)) % 8]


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
    hexed = "%02x%02x%02x" % col[:3]
    # frost creeping up the leg rags from the feet: the lowest rows turn frost-pale
    frosted = part in ("rleg", "lleg") and side and point[1] < _frost_line(point, normal, 4, 0.6)
    if not raid:
        return _c(FROST_CLOTH[hexed]) if frosted and hexed in FROST_CLOTH else col
    if hexed in RAID_MAP:
        return _c(RAID_CLOTH[min(RAID_MAP[hexed] + (2 if frosted else 0), 5)])
    lum = _lum(col)
    if col[2] > col[0] + 30:             # the pale-blue gem of the vanilla strap stays ice
        return _c(ICE[3])
    return _c(ICE[4] if lum > 210 else ICE[3])   # the light strap and its stitches turn to ice


def _bone(part, point, normal, raid: bool):
    col, u, v, face = _vanilla(SKELETON, part, point, normal)
    if col is None:
        return None
    if part == "head" and face == "north":
        if (u, v) in EYE_PIXELS:
            return (_c(EYES[raid][EYE_PIXELS[(u, v)]]), True)
        if (u, v) in SOCKETS:
            return _c(SOCKETS[(u, v)])
    if part in ("rleg", "lleg"):
        if normal[1] < 0:                                   # frozen sole
            return _c(ICE[3])
        if normal[1] == 0:
            line = _frost_line(point, normal, 1, 1)
            if point[1] < line:                              # rime crust climbing the shin
                if point[1] < 1:
                    return _c(ICE[4])
                return _c(ICE[3] if point[1] > line - 1 else RIME)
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


def _quiver_px(face: str, j: int, h: int, col: int, lit: bool):
    """Leather tube: light rim, an ice-blue band below it, stitched seam down the back, dark cap."""
    if face in ("up", "down"):
        return _c(QUIVER[0])
    if j == 0:
        return _c(QUIVER[3] if lit else QUIVER[2])
    if j == 2:
        return _c(ICE[2] if lit else ICE[1])
    if j == h - 2:
        return _c(QUIVER[3] if lit else QUIVER[2])
    if j == h - 1:
        return _c(QUIVER[0])
    if face == "south" and col == 1 and j % 2:
        return _c(STITCH)
    return _c(QUIVER[2] if lit else QUIVER[1])


def _arrow(face: str, j: int, lit: bool):
    """Ice arrow standing out of the quiver: glowing white-cyan point, cyan head, white fletching."""
    if face == "up":
        return (_c(ICE[4]), True)
    if face == "down":
        return None
    if j == 0:
        return (_c(ICE[4]), True)
    if j == 1:
        return (_c(ICE[3] if lit else ICE[2]), True)
    return _c(FLETCH[1] if lit else FLETCH[0])


def _rag(name: str, cube: dict, face: str, point, raid: bool):
    """Wind-blown hood/cloak tail in the vanilla rag tones: lighter top, a fold per column, darker
    hem and a ragged bottom whose drip tips are rimed (like the vanilla rags' drips here)."""
    (x0, y0, _), (sx, sy, _) = cube["origin"], cube["size"]
    if face == "down":
        return None
    col = min(max(int(point[0] - x0), 0), sx - 1)
    if face == "east":
        col = 0
    elif face == "west":
        col = sx - 1
    cut = TAIL_CUT[name][col]
    r = int(point[1] - y0)                     # rows from the bottom
    if face != "up":
        if r < cut:
            return None
        if r == cut:
            return _c(ICE[3] if raid else RIME)
    tone = (2, 1, 2, 3)[col] - (1 if face == "north" else 0)
    if face == "up" or r >= sy - 1:
        tone += 1
    elif r <= cut + 2:
        tone -= 1
    tone = min(max(tone, 0), 3)
    return _c(RAID_CLOTH[tone + 1] if raid else RAG[tone])


def _breath_px(face: str, j: int):
    """Frost breath puff: near-white mist, a pale-cyan underside."""
    if face == "up":
        return _c(ICE[4])
    if face == "down":
        return _c(ICE[3])
    return _c(ICE[4] if j == 0 else RIME)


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
            elif kind == "quiver":
                out = _quiver_px(face, j, h, tx - int(uv["uv"][0]), face in ("south", "west"))
            elif kind == "arrow":
                out = _arrow(face, j, face in ("south", "west", "north"))
            elif kind == "rag":
                out = _rag(name, cube, face, point, raid)
            elif kind == "breath":
                out = _breath_px(face, j)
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
    "summary": "Ein uralter, einsamer Frostbogenschütze der Eiswüste: das bekannte Streuner-Skelett im zerlumpten Kapuzenmantel, kalt, geduldig und tödlich ruhig. Die Krone aus fünf Eiskristallen zeichnet ihn als Frostkönig der Toten, auf dem Rücken trägt er einen Köcher voller Eispfeile, Kapuzenzipfel und Mantelfetzen flattern im eisigen Wind, sein Atem gefriert zu Frostwölkchen und Reif kriecht ihm von den Füssen hoch. Er zieht den Bogen langsam und präzise, hält das Ziel eisern und reisst ihn zur Eissalve in den Himmel.",
    "abilities": ["Eisbogen-Schuss mit Verlangsamung", "Aufgeladene Eissalve", "Leuchtende Eiskrone"],
    "sounds": ["frost_stray/ambient", "frost_stray/hurt", "frost_stray/death", "frost_stray/volley"],
    "triggers": ["volley"],
    "density": 1, "post_geo": post_geo, "bones": bones, "clips": clips, "scale": 1.0, "bounds": (2, 3),
    "materials": [("*", _material(False))],
    "texture_variants": {"_raid": [("*", _material(True))]},
}
