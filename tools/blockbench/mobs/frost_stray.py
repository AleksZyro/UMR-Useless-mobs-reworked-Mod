"""Frost Stray: the Minecraft stray, reworked the MIDDLE WAY - vanilla proportions (8 px skull,
8x12x4 ribcage, 2 px limb bones, 32 px tall) with a shaped skull, a real hood and cloth, played as a
lonely, ancient frost archer - a frost king of the dead: cold, patient, deadly calm.

Hitbox 1.10 x 1.95. Ranged: bow shot ("attack") and a charged ice volley ("volley").
Build (faces -Z, model left = +X):
* skull: the vanilla 8x8x8 head, split into an 8x6x8 cranium (face rows 0-5) and a flush 8x2x8 jaw
  (face rows 6-7, hinged at the back) that chatters in the cold, opens for the frost breath and
  drops in death; at rest the front reads as one plain vanilla 8x8 face (no brow/cheek cubes);
* hood: a 1 px cloth shell round the skull (two-step rounded top, sides, back) with a brim that
  overhangs the face 1 px and drops to a 2 px point over the forehead (the forehead lies in its
  shadow), and a raised back seam from which the hood tail hangs;
* torso: the vanilla 8x12x4 ribcage under a robe (+0.25) with a V neck that shows the sternum and
  ribs, a bone toggle on the belt; a shoulder mantle with an ice clasp; a back cloak panel;
* arms and legs split at elbow and knee (2x6x2 bone segments, the vanilla 2 px thickness): loose
  upper sleeves and ragged cuffs, thigh rags; bare shins rimed from the feet up.
Character: the ICE CROWN of five crystals on the hood (front one tallest), a QUIVER of ice arrows
slung across the back (tips over the left shoulder, its mouth frozen under an ice lid), the hood
tail and two cloak tails blown back in the wind, the frost breath puff (hidden in the mouth at
rest), calm glowing slit eyes, and a slow, precise draw.
The frost covers the WHOLE body, in chunky Minecraft-sized groups readable from every side: ice
crystals on both shoulders over a frost crust on the mantle, a frozen front hem (ice band with
icicles), ice spurs on both elbows and a frosted draw wrist, frost-rimed knuckles, ice boots and
shin greaves on the feet, rime climbing up the robe, cloak and cloak tails from their hems, rime on
the sleeve tops.
Bow: a custom frost bow (see _bow_bones) - chunky leather grip with an ice gem, 2 px dark wood limbs
with an ice-crusted back, ice tips with glowing points and recurve nocks, a 1 px string in two
halves. Held in the right hand (forearm end), its plane just outside the wrist so the string clears
the arm; the stave lies along Z, so with the arm raised level (vanilla skeleton aim pose) it stands
upright, string towards the archer.
Texture: density 1 (vanilla texel size) everywhere, flat vanilla-style tones (2-4 per material). The
face is the vanilla stray/skeleton face pixel for pixel in the vanilla stray bone tones: dark 2x2
sockets whose lower pixels glow pale blue (glowmask), a dark 2 px nose, the dark teeth row, a light
chin. Teal-grey rag cloth with dark fold lines and ragged hems (long drips rimed), crisp ice.
"_raid" (Kristallbrecher) uses the same UVs: glacier-blue cloth, white eyes.
"""
from __future__ import annotations

import math as _m

from surface import hexc as _c, texels as _texels
from umr_mob import Bone, clip, cycle, kf, to_geo_hd, wave


# Cube tags: (bone, origin, size, inflate) -> kind
TAGS: dict = {}
ROBE = 0.25   # inflate of the robe over the ribcage


def K(kind: str, x: float, y: float, z: float, sx: float, sy: float, sz: float, inflate: float = 0) -> tuple:
    return ((x, y, z), (sx, sy, sz), inflate, kind)


def _key(bone: str, origin, size, inflate) -> tuple:
    return bone, tuple(round(v, 3) for v in origin), tuple(round(v, 3) for v in size), round(inflate or 0, 3)


# ---------------------------------------------------------------------------------------- model
def _spike(name: str, cx: float, cz: float, h: int, tip: int, tilt: tuple[float, float]) -> Bone:
    """A chunky 2x2 ice crystal standing on the rounded hood top (y 34) with a 1x1 point; ``tilt`` = (X, Z)
    lean in degrees (positive X leans forward, positive Z towards +X)."""
    cubes = [K("crown", cx - 1, 34, cz - 1, 2, h, 2)]
    if tip:
        cubes.append(K("crown", cx - 0.5, 34 + h, cz - 0.5, 1, tip, 1))
    return Bone(name, "ice_crown", (cx, 34, cz), rotation=(tilt[0], 0, tilt[1]), cubes=cubes)


def _shoulder() -> list[Bone]:
    """Frost on both shoulders: three crystals leaning apart on the right (bow) shoulder, two on the
    left (the back of the left shoulder stays free for the arrow tips over it)."""
    return [
        Bone("frost_shoulder_left", "body", (6, 24, 0), rotation=(0, 0, 16), cubes=[
            K("ice", 5, 24, -1, 2, 3, 2), K("ice", 5.5, 27, -0.5, 1, 1, 1)]),
        Bone("frost_shoulder_left_front", "body", (5.5, 24, -1.2), rotation=(24, 0, 30), cubes=[
            K("ice", 5, 24, -1.7, 1, 2, 1)]),
        Bone("frost_shoulder_right", "body", (-6, 24, 0), rotation=(0, 0, -14), cubes=[
            K("ice", -7, 24, -1, 2, 4, 2), K("ice", -6.5, 28, -0.5, 1, 1, 1)]),
        Bone("frost_shoulder_right_back", "body", (-5.5, 24, 1), rotation=(-28, 0, -24), cubes=[
            K("ice", -6.5, 24, 0.5, 2, 3, 2)]),
        Bone("frost_shoulder_right_front", "body", (-5.5, 24, -1.2), rotation=(26, 0, -34), cubes=[
            K("ice", -7, 24, -1.7, 1, 2, 1)]),
    ]


# the quiver: a 3x11x2 leather tube on the cloak (z 3.25), tilted so its top points at the left
# shoulder; three ice arrow tips of stepped length stand out of it as one chunky bundle.
QUIVER_PIVOT = (0, 18, 3.3)
QUIVER_TILT = 30          # degrees about Z, top towards +X (model left)


def _quiver() -> list[Bone]:
    px, py, pz = QUIVER_PIVOT
    return [
        Bone("quiver", "body", QUIVER_PIVOT, rotation=(0, 0, QUIVER_TILT), cubes=[
            K("quiver", px - 1.5, py - 5.5, pz, 3, 11, 2),
            # the quiver mouth frozen over: an ice lid the arrows stick out of
            K("ice", px - 2, py + 5, pz - 0.5, 4, 1, 3)]),
        Bone("quiver_arrows", "quiver", (px, py + 5.5, pz + 1), cubes=[
            K("arrow", px - 1.5, py + 4.5, pz + 0.5, 1, 4, 1),
            K("arrow", px - 0.5, py + 4.5, pz + 0.5, 1, 6, 1),
            K("arrow", px + 0.5, py + 4.5, pz + 0.5, 1, 3, 1)]),
    ]


# cloth in the wind: (bone, parent, pivot, cube origin, size, rest tilt X). The hood tail hangs from
# the back of the hood, the cloak tails from the hem of the back cloak; all lean back in the wind.
WIND = [
    ("hood_tail", "head", (0, 30, 5.25), (-2, 24, 4.75), (4, 6, 1), 12),
    ("cloak_tail_left", "body", (2, 12, 2.75), (0, 3, 2.25), (4, 9, 1), 8),
    ("cloak_tail_right", "body", (-2, 12, 2.75), (-4, 3, 2.25), (4, 9, 1), 8),
]

# the frozen robe hem (front): a 1 px ice band over the hem and icicles of 2 and 3 px under it
HEM_ICE = [K("ice", -4.5, 11, -3, 9, 1, 1)] + [
    K("icicle", x, 11 - h, -3, w, h, 1) for x, w, h in ((-4, 2, 2), (-1.5, 1, 3), (1, 2, 2), (3.25, 1, 3))]

# frost breath: a 2x2x2 puff hidden inside the skull behind the teeth until a clip blows it out
BREATH = (0, 25.5, -2)
JAW_PIVOT = (0, 26, 3)       # hinge at the back of the mouth: the 8x2 chin drops open


def _arm(side: int) -> list[Bone]:
    """Upper arm (bone + loose sleeve) and forearm (bone + ragged cuff), split at the elbow."""
    s = "left" if side > 0 else "right"
    x = 5 * side
    return [
        Bone(f"arm_{s}", "body", (x, 22, 0), cubes=[
            K("bone_upper", x - 1, 18, -1, 2, 6, 2), K("sleeve", x - 2, 17, -2, 4, 7, 4)]),
        Bone(f"forearm_{s}", f"arm_{s}", (x, 18, 0), cubes=[
            K("bone_lower", x - 1, 12, -1, 2, 6, 2), K("cuff", x - 1.5, 14, -1.5, 3, 4, 3),
            # a chunky ice spur frozen onto the back of the elbow
            K("ice", x - 1, 15, 1, 2, 3, 2)]
            # the draw hand: a frost-crusted wrist (the bow hand stays clear for the string)
            + ([K("ice", x - 1.5, 13, -1.5, 3, 1, 3)] if side > 0 else [])),
    ]


def _leg(side: int) -> list[Bone]:
    """Thigh (bone + rag wrap hanging over the knee) and shin, split at the knee."""
    s = "left" if side > 0 else "right"
    x = 2 * side
    return [
        Bone(f"leg_{s}", "root", (x, 12, 0), cubes=[
            K("bone_upper", x - 1, 6, -1, 2, 6, 2), K("legrag", x - 1.9, 5, -2, 4, 7, 4)]),
        Bone(f"shin_{s}", f"leg_{s}", (x, 6, 0), cubes=[
            K("shin", x - 1, 0, -1, 2, 6, 2),
            # frozen feet: a chunky ice boot with the toe pushed forward, an ice greave over the shin
            K("ice", x - 1.5, 0, -2.5, 3, 2, 4), K("ice", x - 1, 2, -2, 2, 3, 1)]),
    ]


def bones() -> list[Bone]:
    bx, by, bz = BREATH
    out = [
        Bone("root", None, (0, 0, 0)),
        Bone("body", "root", (0, 24, 0), cubes=[
            K("ribs", -4, 12, -2, 8, 12, 4), K("robe", -4, 12, -2, 8, 12, 4, inflate=ROBE),
            K("mantle", -5, 20.5, -3, 10, 4, 6), K("cloak", -4, 12, 2.25, 8, 9, 1),
            # frost crust settled on both shoulders of the mantle
            K("ice", 2, 24.5, -2.5, 3, 1, 5), K("ice", -5, 24.5, -2.5, 3, 1, 5)]),
        # the frozen front hem: an ice band with chunky icicles hanging from it, hinged at the hips so
        # the clips can let it ride on the leading thigh
        Bone("hem_ice", "body", (0, 12, 0), cubes=list(HEM_ICE)),
        Bone("head", "body", (0, 24, 0), cubes=[
            # the vanilla 8x8x8 skull, split into the cranium (face rows 0-5) and the jaw (rows 6-7)
            K("skull", -4, 26, -4, 8, 6, 8),
            # the hood: a two-step rounded top, sides, the back, and the brim overhanging the face
            # 1 px with its centre point dropping over the brow
            K("hood", -5, 32, -5, 10, 1, 10), K("hood", -4, 33, -4, 8, 1, 8),
            K("hood", 4, 24, -5, 1, 8, 10), K("hood", -5, 24, -5, 1, 8, 10),
            K("hood", -4, 24, 4, 8, 8, 1), K("brim", -5, 31, -6, 10, 2, 1), K("brim", -1, 30, -6, 2, 1, 1)]),
        Bone("jaw", "head", JAW_PIVOT, cubes=[K("jaw", -4, 24, -4, 8, 2, 8)]),
        # the hood's back seam rises into a low peak over the crown; the hood tail hangs from it
        Bone("hood_peak", "head", (0, 32, 4), cubes=[K("peak", -2, 28.5, 4, 4, 5, 1.5)]),
        Bone("frost_breath", "head", BREATH, cubes=[K("breath", bx - 1, by - 1, bz - 1, 2, 2, 2)]),
        Bone("ice_crown", "head", (0, 34, 0)),
        _spike("ice_crown_front", 0, -2.5, 4, 2, (12, 0)),
        _spike("ice_crown_front_left", 2.6, -1.8, 3, 1, (8, 20)),
        _spike("ice_crown_front_right", -2.6, -1.8, 3, 1, (8, -20)),
        _spike("ice_crown_back_left", 2.9, 1.2, 2, 1, (-12, 22)),
        _spike("ice_crown_back_right", -2.9, 1.2, 2, 1, (-12, -22)),
        *_shoulder(), *_quiver(),
        *[Bone(n, par, piv, rotation=(tilt, 0, 0), cubes=[K("rag", *o, *sz)]) for n, par, piv, o, sz, tilt in WIND],
        *_arm(1), *_arm(-1), *_leg(1), *_leg(-1),
    ]
    out += _bow_bones()
    TAGS.clear()
    for b in out:
        for c in b.cubes:
            TAGS[_key(b.name, c[0], c[1], c[2])] = c[3]
    return [Bone(b.name, b.parent, b.pivot, b.rotation,
                 [(c[0], tuple(int(v) if float(v).is_integer() else v for v in c[1]), c[2]) for c in b.cubes])
            for b in out]


# ---------------------------------------------------------------------------------------- the bow
# The frost bow, held in the right hand (the vanilla skeleton's bow hand, forearm end). A Minecraft
# bow built from chunky segments: a 3x3x4 leather grip, per side a 2x2 limb and a 2x2 ice-crusted tip
# bent back towards the string (recurve nub at the end), a glowing ice point, and a 1 px string in
# two halves hinged at the nocks (the draw pulls it into a V). The stave lies along Z through the
# hand, string side +Y (towards the elbow): with the arm raised level (vanilla aim) it stands
# upright in front of the archer, string towards him. The bow plane sits 2 px outside the forearm
# (x -7) so the string passes beside the wrist instead of through it.
BOW_X, BOW_Y = -7.0, 11.0          # bow plane, stave centre line height at the grip
BOW_LIMB, BOW_TIP = -8.0, -18.0    # rest bend of the limbs / the tips (upper side; lower mirrored)


def _rot_yz(dy: float, dz: float, deg: float) -> tuple[float, float]:
    """Geo X rotation of (dy, dz) (positive tips a -Z end down)."""
    a = _m.radians(deg)
    return dy * _m.cos(a) + dz * _m.sin(a), -dy * _m.sin(a) + dz * _m.cos(a)


def bow_nock() -> tuple[float, float]:
    """Upper nock (y, z) at rest: the string side of the limb tip's end (lower one mirrored in z)."""
    ty, tz = _rot_yz(0, -4, BOW_LIMB)                  # tip pivot after the limb bend
    ny, nz = _rot_yz(1.5, -3, BOW_LIMB + BOW_TIP)      # nub top end, relative to the tip pivot
    return round((BOW_Y + ty + ny) * 4) / 4, round((tz - 2 + nz) * 4) / 4


def _bow_bones() -> list[Bone]:
    x, gy = BOW_X, BOW_Y
    ny, nz = bow_nock()
    bones_ = [Bone("bow", "forearm_right", (-5, gy, 0), cubes=[K("bow_grip", x - 1.5, gy - 1.5, -2, 3, 3, 4)])]
    for name, sgn in (("upper", -1), ("lower", 1)):
        z0 = 2 * sgn                                    # grip end
        z1, z2 = 6 * sgn, 9 * sgn                       # limb end, tip end
        bones_ += [
            Bone(f"bow_{name}", "bow", (x, gy, z0), rotation=(BOW_LIMB * -sgn, 0, 0),
                 cubes=[K("bow_limb", x - 1, gy - 1, min(z0, z1), 2, 2, 4)]),
            Bone(f"bow_{name}_tip", f"bow_{name}", (x, gy, z1), rotation=(BOW_TIP * -sgn, 0, 0),
                 cubes=[K("bow_tip", x - 1, gy - 1, min(z1, z2), 2, 2, 3),
                        K("bow_tip", x - 1, gy + 1, z2 - (1 if sgn > 0 else 0), 2, 1, 1),   # recurve nub / nock
                        K("bow_crystal", x - 0.5, gy - 0.5, z2 + (0 if sgn > 0 else -1), 1, 1, 1)]),
        ]
    bones_ += [
        Bone("bow_string", "bow", (x, ny, 0)),
        Bone("bow_string_upper", "bow_string", (x, ny, nz), cubes=[K("bow_string", x - 0.5, ny - 0.5, nz, 1, 1, -nz)]),
        Bone("bow_string_lower", "bow_string", (x, ny, -nz), cubes=[K("bow_string", x - 0.5, ny - 0.5, 0, 1, 1, -nz)]),
    ]
    return bones_


# ---------------------------------------------------------------------------------------- draw solver
# A small forward-kinematics model of the rig (GeckoLib / bestiary conventions: Z*Y*X Euler, geo X and Y
# angles negated in the mirrored frame), used to put the draw hand exactly on the string's V and to
# bend the two string halves so they meet in that hand at every key of the draw.
def _mat(rx: float, ry: float, rz: float):
    a, b, c = (_m.radians(v) for v in (-rx, -ry, rz))
    ca, sa, cb, sb, cc, sc = _m.cos(a), _m.sin(a), _m.cos(b), _m.sin(b), _m.cos(c), _m.sin(c)
    X = ((1, 0, 0), (0, ca, -sa), (0, sa, ca))
    Y = ((cb, 0, sb), (0, 1, 0), (-sb, 0, cb))
    Z = ((cc, -sc, 0), (sc, cc, 0), (0, 0, 1))
    mul = lambda A, B: tuple(tuple(sum(A[i][k] * B[k][j] for k in range(3)) for j in range(3)) for i in range(3))  # noqa: E731
    return mul(mul(Z, Y), X)


def fk(pose: dict, bone: str, point: tuple, pos: dict | None = None) -> tuple:
    """Model-space position of ``point`` (model coordinates of the rest pose, inside ``bone``) under ``pose``
    ({bone: [x, y, z] clip rotation}) and optional clip positions ``pos``."""
    rig = {b.name: b for b in bones()}
    pv = lambda b: (-rig[b].pivot[0], rig[b].pivot[1], rig[b].pivot[2])  # noqa: E731
    v = [-point[0], point[1], point[2]]
    b = bone
    while b:
        base = rig[b].rotation or (0, 0, 0)
        r = pose.get(b, (0, 0, 0))
        R = _mat(base[0] + r[0], base[1] + r[1], base[2] + r[2])
        loc = [v[k] - pv(b)[k] for k in range(3)]
        v = [sum(R[i][k] * loc[k] for k in range(3)) + pv(b)[i] for i in range(3)]
        if pos and b in pos:
            q = pos[b]
            v = [v[0] - q[0], v[1] + q[1], v[2] + q[2]]
        b = rig[b].parent
    return (-v[0], v[1], v[2])


def _solve(fn, x0: list, steps: int = 200) -> list:
    """Damped Gauss-Newton on a residual vector fn(x) (numeric Jacobian)."""
    x = list(x0)
    for _ in range(steps):
        r = fn(x)
        if sum(e * e for e in r) < 1e-6:
            break
        J = []
        for k in range(len(x)):
            d = list(x); d[k] += 0.01
            J.append([(a - b) / 0.01 for a, b in zip(fn(d), r)])     # J[k][i] = d r_i / d x_k
        n = len(x)
        A = [[sum(J[i][m] * J[j][m] for m in range(len(r))) + (0.02 if i == j else 0) for j in range(n)] for i in range(n)]
        g = [sum(J[i][m] * r[m] for m in range(len(r))) for i in range(n)]
        # solve A dx = -g (Gaussian elimination)
        M = [A[i] + [-g[i]] for i in range(n)]
        for i in range(n):
            piv = M[i][i]
            for j in range(i, n + 1):
                M[i][j] /= piv
            for k in range(n):
                if k != i:
                    f = M[k][i]
                    for j in range(i, n + 1):
                        M[k][j] -= f * M[i][j]
        x = [x[i] + M[i][n] for i in range(n)]
    return x


HAND = (5, 13, 0)              # centre of the left (draw) hand, model px at rest


def _bow_frame(pose: dict, y: float, z: float) -> tuple:
    """Model point of the bow plane point (y, z) (bow-local, rest coordinates)."""
    return fk(pose, "bow", (BOW_X, y, z))


def draw_keys(pose: dict, pull: float, limb: float, tip: float, guess: list) -> dict:
    """For a body/right-arm ``pose``, a string pulled ``pull`` px back from its rest line and the limbs
    bent by (limb, tip) degrees over rest: the left arm/forearm angles that put the draw hand on the V,
    and the rotation/scale/position of both string halves so they end exactly in that hand."""
    ny, nz = bow_nock()
    apex = (BOW_Y + (ny - BOW_Y) + pull, 0.0)            # bow-local (y, z): straight back from the grip
    target = _bow_frame(pose, *apex)

    def res(x):
        q = dict(pose); q["arm_left"] = (x[0], x[1], x[2]); q["forearm_left"] = (x[4], 0, x[3])
        h = fk(q, "forearm_left", HAND)
        return [h[k] - target[k] for k in range(3)] + [0.01 * x[2], 0.01 * x[4]]
    x = _solve(res, guess)
    out = {"arm_left": [round(x[0], 2), round(x[1], 2), round(x[2], 2)], "forearm_left": [round(x[4], 2), 0, round(x[3], 2)],
           "_x": x}
    # the nocks after the limbs bend (bow-local, rest frame of the bow bone)
    bend = {"upper": (-limb, -tip), "lower": (limb, tip)}
    for name, sgn in (("upper", -1), ("lower", 1)):
        lb, tb = bend[name]
        q = {f"bow_{name}": (lb, 0, 0), f"bow_{name}_tip": (tb, 0, 0)}
        nub = (BOW_X, BOW_Y + 1.5, 9 * sgn)              # nub centre line at the tip end (rest coords)
        rest_n = fk({}, f"bow_{name}_tip", nub)
        bent_n = fk(q, f"bow_{name}_tip", nub)
        # string pivot at the rest nock (ny, nz*-sgn): move it with the nock, point it at the apex
        n0 = (ny, nz if sgn < 0 else -nz)
        n1 = (n0[0] + bent_n[1] - rest_n[1], n0[1] + bent_n[2] - rest_n[2])
        dy, dz = apex[0] - n1[0], apex[1] - n1[1]
        length = _m.hypot(dy, dz)
        # rest direction of the half: towards the grip (+z upper, -z lower); geo X angle that turns it onto (dy, dz)
        ang = _m.degrees(_m.atan2(dy, dz * -sgn)) * -sgn
        out[f"bow_string_{name}"] = {"rotation": [round(ang, 2), 0, 0], "scale": [1, 1, round(length / abs(nz), 3)],
                                     "position": [0, round(n1[0] - n0[0], 3), round(n1[1] - n0[1], 3)]}
    out["_target"] = target
    return out


# ---------------------------------------------------------------------------------------- clips
# Vanilla HumanoidModel BOW_AND_ARROW: rightArm.xRot = leftArm.xRot = -PI/2, rightArm.yRot = -0.1,
# leftArm.yRot = 0.5 (the left hand reaches across to the string). Geo signs checked in the bestiary.
SKY = -112                       # volley: the bow arm raised 22 deg above level, the body leaning back 7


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
    (sinking a little in the cold), then shrinks away and is put back inside in one hundredth of a
    second (so it never travels back in sight)."""
    pos, scl = {0: [0, 0, 0]}, {0: [1, 1, 1]}
    for t in starts:
        pos.update({t: [0, 0, 0], t + 0.13 * dur: [0, -0.2, -3.4], t + 0.6 * dur: [0, rise * 0.7, -reach * 0.75],
                    t + dur: [0, rise, -reach], t + dur + 0.01: [0, 0, 0]})
        scl.update({t: [0.6, 0.6, 0.6], t + 0.13 * dur: [1, 1, 1], t + 0.6 * dur: [size, size, size],
                    t + dur: [0.15, 0.15, 0.15], t + dur + 0.01: [0.6, 0.6, 0.6]})
    pos[length], scl[length] = [0, 0, 0], [1, 1, 1]
    return {"position": kf(pos), "scale": kf(scl)}


def _jaw(length: float, opens=(), chatters=()) -> dict:
    """Jaw: (start, duration, angle) breaths open it softly and close it again; chatters are quick
    cold rattles of the teeth, (start, count)."""
    pts = {0: [0, 0, 0]}
    for t, d, a in opens:
        pts.update({t: [0, 0, 0], t + 0.25 * d: [a, 0, 0], t + 0.7 * d: [a * 0.8, 0, 0], t + d: [0, 0, 0]})
    for t, n in chatters:
        for k in range(n):
            pts.update({round(t + 0.08 * k, 3): [0, 0, 0], round(t + 0.08 * k + 0.04, 3): [5, 0, 0]})
        pts[round(t + 0.08 * n, 3)] = [0, 0, 0]
    pts[length] = [0, 0, 0]
    return {"rotation": kf(pts)}


# the aim stance and the full draw
# archer stance: the feet turn 20 deg and the chest 30 deg more, the draw shoulder coming in behind the
# bow (the left hand could not reach a string in front of the right shoulder otherwise); the bow arm
# and the head turn back by the same amount, so the arrow and the gaze stay straight on the target.
AIM_ROOT, AIM_BODY = 20, 30
AIM_TURN = AIM_ROOT + AIM_BODY
AIM_R = [-90, -AIM_TURN - 3, 0]        # the bow arm level, straight ahead (vanilla's slight inward tilt)
VOL_BODY = 40                          # the volley: a fuller side-on stance under the sky
SKY_R = [SKY, -AIM_ROOT - VOL_BODY - 3, 0]
DRAW_PULL, VOLLEY_PULL = 4.0, 3.5      # px the string is drawn back from its rest line
LIMB_PER_PX, TIP_PER_PX = 1.25, 1.0    # extra limb / tip bend per px of draw (deg)


def _smooth(f: float) -> float:
    return f * f * (3 - 2 * f)


def _hem(leg_l: float, leg_r: float) -> float:
    """The frozen front hem rides on the leading thigh (2 deg ahead of it), so its icicles never cut
    into the thigh rags; a leg swinging back leaves it hanging."""
    lead = min(leg_l, leg_r)
    return round(lead - 2, 2) if lead < 0 else 0.0


def _lerp_keys(keys: dict, t: float) -> list:
    ks = sorted(keys.items())
    if t <= ks[0][0]:
        return list(ks[0][1])
    for (t0, a), (t1, b) in zip(ks, ks[1:]):
        if t <= t1:
            u = (t - t0) / max(1e-6, t1 - t0)
            return [x + (y - x) * u for x, y in zip(a, b)]
    return list(ks[-1][1])


def _hem_track(track: dict) -> dict:
    """hem_ice keys for a clip that turns or leans the body over still legs: the hem turns back against
    the body (it hangs from the hips, which stay with the legs) and rides on the leading thigh."""
    body = track.get("body", {}).get("rotation", {0.0: [0, 0, 0]})
    ll = track.get("leg_left", {}).get("rotation", {0.0: [0, 0, 0]})
    lr = track.get("leg_right", {}).get("rotation", {0.0: [0, 0, 0]})
    rot, pos = {}, {}
    for t in sorted(set(body) | set(ll) | set(lr)):
        b = _lerp_keys(body, t)
        rot[t] = [round(-b[0] + _hem(_lerp_keys(ll, t)[0], _lerp_keys(lr, t)[0]), 2), round(-b[1], 2), round(-b[2], 2)]
        # the body turns about its pivot 12 px above the hips: move the hem back to where the hips are
        R = _mat(*b)
        v = (0, -12, 0)
        back = [sum(R[k][i] * v[k] for k in range(3)) - v[i] for i in range(3)]     # R^T v - v (three frame)
        pos[t] = [round(-back[0], 3), round(back[1], 3), round(back[2], 3)]
    return {"rotation": rot, "position": pos}


def _add(track: dict, bone: str, keys: dict, channel: str = "rotation") -> None:
    track.setdefault(bone, {})[channel] = {float(t): list(v) for t, v in keys.items()}


def _kfs(track: dict) -> dict:
    return {b: {ch: kf(k) for ch, k in chans.items()} for b, chans in track.items()}


def _draw_track(pose: dict, t_nock: float, t_full: float, t_rel: float, pull: float = DRAW_PULL,
                back: float | None = None) -> dict:
    """The draw for a held body/bow-arm ``pose``: from t_nock (hand on the resting string) an eased pull to
    full draw at t_full, held to t_rel, then the release (string snapping past rest and shivering out, the
    hand flying back open) and the way back to rest (by ``back``, else 0.5 s after the release). The left
    arm, both string halves (rotation, length, nock position) and the limbs come from the draw solver,
    so the string's V ends exactly in the draw hand at every key."""
    end = t_rel + 0.5 if back is None else back
    keys: dict = {"arm_left": {0.0: [0, 0, 0]}, "forearm_left": {0.0: [0, 0, 0]}}
    for n in ("upper", "lower"):
        keys[f"bow_string_{n}:rotation"] = {0.0: [0, 0, 0]}
        keys[f"bow_string_{n}:position"] = {0.0: [0, 0, 0]}
        keys[f"bow_string_{n}:scale"] = {0.0: [1, 1, 1]}
        keys[f"bow_{n}"] = {0.0: [0, 0, 0]}
        keys[f"bow_{n}_tip"] = {0.0: [0, 0, 0]}
    state = {"guess": [-88 if pose["arm_right"][0] > -100 else -115, 40, 0, 20, 0]}

    def put(t, pl, arm=True):
        d = draw_keys(pose, pl, LIMB_PER_PX * pl, TIP_PER_PX * pl, state["guess"])
        if arm:
            state["guess"] = d["_x"]
            keys["arm_left"][t], keys["forearm_left"][t] = d["arm_left"], d["forearm_left"]
        for n, sg in (("upper", -1), ("lower", 1)):
            sd = d[f"bow_string_{n}"]
            for ch in ("rotation", "position", "scale"):
                keys[f"bow_string_{n}:{ch}"][t] = sd[ch]
            keys[f"bow_{n}"][t] = [sg * LIMB_PER_PX * pl, 0, 0]
            keys[f"bow_{n}_tip"][t] = [sg * TIP_PER_PX * pl, 0, 0]
    put(t_nock, 0.0)
    # the hand reaches over to the string, from below and behind it
    keys["arm_left"][round(t_nock - 0.14, 3)] = [v * 0.55 for v in keys["arm_left"][t_nock]]
    keys["forearm_left"][round(t_nock - 0.14, 3)] = [v * 0.3 for v in keys["forearm_left"][t_nock]]
    n = 6
    for k in range(1, n + 1):                              # eased pull, the hand riding the V
        put(round(t_nock + (t_full - t_nock) * k / n, 3), pull * _smooth(k / n))
    put(t_rel, pull)
    full_arm, full_fore = keys["arm_left"][t_rel], keys["forearm_left"][t_rel]
    # release: the string snaps forward past rest and shivers out; the hand flies back open
    for dt, pl in ((0.03, -1.1), (0.07, 0.55), (0.11, -0.25), (0.16, 0.0)):
        put(round(t_rel + dt, 3), pl, arm=False)
    keys["arm_left"][round(t_rel + 0.05, 3)] = [full_arm[0] - 6, full_arm[1] + 16, full_arm[2] - 4]
    keys["forearm_left"][round(t_rel + 0.05, 3)] = [full_fore[0], 0, full_fore[2] - 22]
    keys["arm_left"][round(t_rel + 0.16, 3)] = [full_arm[0] - 2, full_arm[1] + 10, full_arm[2] - 2]
    keys["forearm_left"][round(t_rel + 0.16, 3)] = [full_fore[0], 0, full_fore[2] - 14]
    keys["arm_left"][round(end - 0.18, 3)] = [-30, 8, -3]
    keys["forearm_left"][round(end - 0.18, 3)] = [-12, 0, 0]
    track: dict = {}
    for k, pts in keys.items():
        pts[round(end, 3)] = [1, 1, 1] if k.endswith(":scale") else [0, 0, 0]
        bone, _, ch = k.partition(":")
        track.setdefault(bone, {})[ch or "rotation"] = dict(sorted(pts.items()))
    return track


def clips() -> dict:
    # ---- idle: a proud, upright archer standing in the icy wind. Chin a little up, the bow held
    # low and ready, a patient look along the horizon (hold, slow turn, hold), two calm frost
    # breaths per loop (the jaw opens for each), a short cold chatter of the teeth, the hood and
    # cloak tails blown back and fluttering in gusts, the crown crystals breathing with a shimmer.
    L = 6.0
    idle = {
        "head": {"rotation": cycle(L, 24, lambda ph: [-4 + 1.2 * wave(2 * ph, 0.3), 16 * _plateau(ph), 0])},
        "body": {"rotation": cycle(L, 12, lambda ph: [-1.5 + 0.6 * wave(2 * ph), 2 * _plateau(ph), 0])},
        "arm_right": {"rotation": cycle(L / 2, 12, lambda ph: [-6 + 1.5 * wave(ph, 0.3), 4, 4 + 1.5 * wave(ph)])},
        "forearm_right": {"rotation": cycle(L / 2, 12, lambda ph: [-16 + 1.5 * wave(ph, 0.2), 0, 0])},
        "arm_left": {"rotation": cycle(L / 2, 12, lambda ph: [-1.5 * wave(ph, 0.3), 0, -3 - 1.5 * wave(ph)])},
        "forearm_left": {"rotation": cycle(L / 2, 12, lambda ph: [-6 - 1.5 * wave(ph, 0.1), 0, 0])},
        "shin_left": {"rotation": cycle(L, 6, lambda ph: [2, 0, 0])},
        "shin_right": {"rotation": cycle(L, 6, lambda ph: [3, 0, 0])},
        "ice_crown": {"scale": cycle(L / 2, 6, lambda ph: [1, 1 + 0.04 * wave(ph), 1])},
        "hood_tail": {"rotation": cycle(L, 36, lambda ph: [16 * _gust(ph - 0.04) + 3 * wave(9 * ph), 0, 4 * wave(6 * ph, 0.2)])},
        "cloak_tail_left": {"rotation": cycle(L, 36, lambda ph: [14 * _gust(ph) + 3 * wave(12 * ph), 0, -3 * wave(6 * ph)])},
        "cloak_tail_right": {"rotation": cycle(L, 36, lambda ph: [14 * _gust(ph - 0.02) + 3 * wave(12 * ph, 0.4), 0, 3 * wave(6 * ph, 0.3)])},
        "frost_breath": _breath((0.9, 3.9), L, rise=-0.3, size=1.25, reach=7),
        "jaw": _jaw(L, opens=((0.85, 0.7, 9), (3.85, 0.7, 9)), chatters=((5.1, 5),)),
    }

    # ---- walk: measured, silent hunter steps - shorter strides than vanilla, the knee lifting the
    # foot through each swing, the weight rolled softly over each foot (a small dip at every plant),
    # the body tall, the head steady and turning against the step, the bow held low and ready,
    # only the free arm swinging (the forearm trailing a little). The wind tails trail behind.
    P = 1.2
    walk = {
        "leg_left": {"rotation": cycle(P, 12, lambda ph: [22 * wave(ph), 0, 0])},
        "leg_right": {"rotation": cycle(P, 12, lambda ph: [-22 * wave(ph), 0, 0])},
        "hem_ice": {"rotation": cycle(P, 12, lambda ph: [_hem(22 * wave(ph), -22 * wave(ph)), 0, 0])},
        "shin_left": {"rotation": cycle(P, 12, lambda ph: [4 + 26 * max(0.0, -wave(ph, 0.25)), 0, 0])},
        "shin_right": {"rotation": cycle(P, 12, lambda ph: [4 + 26 * max(0.0, wave(ph, 0.25)), 0, 0])},
        "arm_left": {"rotation": cycle(P, 12, lambda ph: [-16 * wave(ph), 0, -3])},
        "forearm_left": {"rotation": cycle(P, 12, lambda ph: [-8 - 6 * wave(ph, -0.1), 0, 0])},
        "arm_right": {"rotation": cycle(P, 12, lambda ph: [-10 + 4 * wave(ph), 4, 4])},
        "forearm_right": {"rotation": cycle(P, 12, lambda ph: [-18 + 2 * wave(ph, 0.1), 0, 0])},
        "body": {"rotation": cycle(P, 12, lambda ph: [-1, 3 * wave(ph), 0])},
        "head": {"rotation": cycle(P, 12, lambda ph: [-3, -3 * wave(ph), 0])},
        "root": {"position": cycle(P, 12, lambda ph: [0, 0.1 - 0.35 * abs(wave(ph)), 0])},
        "ice_crown": {"rotation": cycle(P, 12, lambda ph: [0, 0, 1.2 * wave(2 * ph, 0.2)])},
        "hood_tail": {"rotation": cycle(P, 12, lambda ph: [24 + 5 * wave(2 * ph, 0.1), 0, 3 * wave(ph)])},
        "cloak_tail_left": {"rotation": cycle(P, 12, lambda ph: [26 + 6 * wave(2 * ph), 0, -3 * wave(ph)])},
        "cloak_tail_right": {"rotation": cycle(P, 12, lambda ph: [26 + 6 * wave(2 * ph, 0.25), 0, 3 * wave(ph)])},
    }

    # ---- attack (1.5 s): triggered when the stray starts drawing (vanilla RangedBowAttackGoal: the
    # arrow flies after 20 ticks of use), so the release key sits at exactly 1.0 s, on the shot and
    # its bowstring sound. Anticipation (the bow dips, the body coils), the bow swings up level while
    # the body turns its draw shoulder in and the head stays on the target, the draw hand takes the
    # string (0.42), a slow eased draw into the full V (0.88) - the hand exactly on the V, the limbs
    # bending - a dead-still aim, then a crisp release: the string snaps past rest and shivers out,
    # the draw hand flies back open, the bow arm kicks up, a short frost breath; the cloth flicks a
    # beat later and everything settles back to rest.
    A = {"ant": 0.12, "up": 0.3, "nock": 0.42, "full": 0.88, "rel": 1.0, "end": 1.5}
    aim_pose = {"root": [0, AIM_ROOT, 0], "arm_right": AIM_R, "forearm_right": [0, 0, 0], "body": [0, AIM_BODY, 0]}
    attack = _draw_track(aim_pose, A["nock"], A["full"], A["rel"])
    _add(attack, "arm_right", {0: [0, 0, 0], A["ant"]: [8, 0, 6], A["up"] - 0.08: [-70, AIM_R[1] * 0.7, 2],
                               A["up"]: [-93, AIM_R[1], 0], A["nock"]: AIM_R, A["rel"]: AIM_R,
                               A["rel"] + 0.03: [-98, AIM_R[1], 0], A["rel"] + 0.1: [-95, AIM_R[1], 0],
                               1.26: [-58, AIM_R[1] * 0.5, 3], 1.4: [-12, AIM_R[1] * 0.1, 1], A["end"]: [0, 0, 0]})
    _add(attack, "forearm_right", {0: [0, 0, 0], A["ant"]: [-14, 0, 0], A["up"]: [2, 0, 0], A["nock"]: [0, 0, 0],
                                   A["rel"]: [0, 0, 0], 1.26: [-10, 0, 0], 1.4: [-4, 0, 0], A["end"]: [0, 0, 0]})
    _add(attack, "body", {0: [0, 0, 0], A["ant"]: [2, -5, 0], A["up"]: [0, AIM_BODY * 0.9, 0], A["nock"]: [0, AIM_BODY, 0],
                          A["rel"]: [0, AIM_BODY, 0], A["rel"] + 0.05: [-2.5, AIM_BODY + 3, 0],
                          1.26: [-0.5, AIM_BODY * 0.4, 0], A["end"]: [0, 0, 0]})
    _add(attack, "head", {0: [0, 0, 0], A["ant"]: [2, 8, 0], A["up"]: [-3, -AIM_TURN * 0.9, 5], A["nock"]: [-3, -AIM_TURN, 6],
                          A["full"]: [-4, -AIM_TURN - 1, 8], A["rel"]: [-4, -AIM_TURN - 1, 8],
                          A["rel"] + 0.06: [-7, -AIM_TURN + 3, 8], 1.26: [-2, -AIM_TURN * 0.4, 0], A["end"]: [0, 0, 0]})
    _add(attack, "root", {0: [0, 0, 0], A["ant"]: [0, -3, 0], A["up"]: [0, AIM_ROOT * 0.9, 0], A["nock"]: [0, AIM_ROOT, 0],
                          A["rel"]: [0, AIM_ROOT, 0], 1.26: [0, AIM_ROOT * 0.4, 0], A["end"]: [0, 0, 0]})
    for n, a in (("hood_tail", 1.0), ("cloak_tail_left", 0.9), ("cloak_tail_right", 0.85)):
        _add(attack, n, {0: [0, 0, 0], A["ant"] + 0.04: [6 * a, 0, 0], A["up"] + 0.06: [14 * a, 0, 2 * a],
                         A["nock"] + 0.1: [9 * a, 0, 0], A["rel"]: [8 * a, 0, 0], A["rel"] + 0.08: [24 * a, 0, 4 * a],
                         A["rel"] + 0.2: [12 * a, 0, -2 * a], 1.38: [3 * a, 0, 0], A["end"]: [0, 0, 0]})
    attack["hem_ice"] = _hem_track(attack)
    attack = _kfs(attack)
    attack["frost_breath"] = _breath((A["rel"] + 0.02,), A["end"], dur=0.3, rise=-0.2, size=1.1, reach=5)
    attack["jaw"] = _jaw(A["end"], opens=((A["rel"], 0.3, 10),))

    # ---- volley (1.7 s; the ice arrows fly at 0.9 s = the 18-tick warmup): a short gathering crouch
    # (knees bending), then the bow is raised to the sky, drawn slowly with the crown flaring - the
    # draw hand on the V again - released at 0.9 with a kick that rocks the body, the gaze held on the
    # sky while the arrows fall, a long frost breath, then the archer lowers the bow.
    vt = (0, 0.22, 0.48, 0.86, 0.9, 1.02, 1.32, 1.7)   # rest, gather, raised, full draw, release, recoil, hold, rest
    sky_pose = {"root": [0, AIM_ROOT, 0], "arm_right": SKY_R, "forearm_right": [0, 0, 0], "body": [-7, VOL_BODY, 0]}
    volley = _draw_track(sky_pose, vt[2], vt[3], vt[4], pull=VOLLEY_PULL, back=vt[7])
    _add(volley, "arm_right", {0: [0, 0, 0], vt[1]: [-20, -6, 8], vt[2] - 0.08: [SKY_R[0] + 22, SKY_R[1] * 0.8, 2],
                               vt[2]: SKY_R, vt[4]: SKY_R, vt[4] + 0.04: [SKY_R[0] - 7, SKY_R[1], 0],
                               vt[5]: [SKY_R[0] - 4, SKY_R[1], 0], vt[6]: [SKY_R[0] + 4, SKY_R[1], 0],
                               1.5: [-60, SKY_R[1] * 0.4, 3], vt[7]: [0, 0, 0]})
    _add(volley, "forearm_right", {0: [0, 0, 0], vt[1]: [-20, 0, 0], vt[2]: [0, 0, 0], vt[6]: [0, 0, 0],
                                   1.5: [-8, 0, 0], vt[7]: [0, 0, 0]})
    _add(volley, "body", {0: [0, 0, 0], vt[1]: [5, -4, 0], vt[2]: [-7, VOL_BODY, 0], vt[4]: [-7, VOL_BODY, 0],
                          vt[4] + 0.04: [-10, VOL_BODY + 3, 0], vt[5]: [-8, VOL_BODY + 1, 0], vt[6]: [-6, VOL_BODY * 0.8, 0],
                          1.5: [-2, VOL_BODY * 0.3, 0], vt[7]: [0, 0, 0]})
    vturn = AIM_ROOT + VOL_BODY
    # the head thrown back to the sky and rolled off the bow (it would cut into the hood otherwise)
    _add(volley, "head", {0: [0, 0, 0], vt[1]: [8, 3, 0], vt[2]: [-32, -vturn * 0.6, -16], vt[3]: [-35, -vturn * 0.6, -20],
                          vt[4]: [-35, -vturn * 0.6, -20], vt[4] + 0.05: [-38, -vturn * 0.55, -16], vt[6]: [-28, -vturn * 0.5, -10],
                          1.5: [-8, -vturn * 0.3, 0], vt[7]: [0, 0, 0]})

    def v(*poses):
        return dict(zip(vt, [[0, 0, 0], *poses, [0, 0, 0]]))
    legs = ((-6, -12), (6, -8), (6, -8), (7, -9), (6, -8), (5, -6))
    _add(volley, "leg_left", v(*[[a, 0, 0] for a, _ in legs]))
    _add(volley, "leg_right", v(*[[b, 0, 0] for _, b in legs]))
    _add(volley, "shin_left", v([14, 0, 0], [2, 0, 0], [2, 0, 0], [4, 0, 0], [2, 0, 0], [2, 0, 0]))
    _add(volley, "shin_right", v([20, 0, 0], [6, 0, 0], [6, 0, 0], [8, 0, 0], [6, 0, 0], [4, 0, 0]))
    _add(volley, "hood_tail", v([6, 0, 0], [16, 0, 0], [20, 0, 0], [34, 0, 6], [24, 0, -3], [18, 0, 0]))
    _add(volley, "cloak_tail_left", v([4, 0, 0], [12, 0, 0], [18, 0, 0], [30, 0, -6], [22, 0, 3], [14, 0, 0]))
    _add(volley, "cloak_tail_right", v([4, 0, 0], [12, 0, 0], [18, 0, 0], [28, 0, 6], [20, 0, -3], [14, 0, 0]))
    _add(volley, "root", {0: [0, 0, 0], vt[1]: [0, -3, 0], vt[2]: [0, AIM_ROOT, 0], vt[6]: [0, AIM_ROOT, 0],
                          1.5: [0, AIM_ROOT * 0.4, 0], vt[7]: [0, 0, 0]})
    volley["hem_ice"] = _hem_track(volley)
    volley = _kfs(volley)
    volley["ice_crown"] = {"scale": kf({0: [1, 1, 1], 0.22: [0.94, 0.9, 0.94], 0.48: [1.12, 1.3, 1.12],
                                        0.86: [1.2, 1.5, 1.2], 0.9: [0.9, 0.82, 0.9], 1.02: [1.06, 1.12, 1.06],
                                        1.32: [1, 1, 1], 1.7: [1, 1, 1]})}
    volley["root"]["position"] = kf({0: [0, 0, 0], 0.22: [0, -0.8, 0], 0.48: [0, 0.2, 0], 0.86: [0, 0.3, 0],
                                      0.9: [0, -0.5, 0], 1.02: [0, -0.2, 0], 1.7: [0, 0, 0]})
    volley["frost_breath"] = _breath((0.94,), 1.7, dur=0.7, rise=0.6, size=1.5, reach=6)
    volley["jaw"] = _jaw(1.7, opens=((0.92, 0.75, 12),))

    # ---- hurt (0.45 s, the vanilla 10-tick hurt flash): a sharp knock back of the body, the head, arms
    # and forearms a beat behind it (overlapping action), a damped rattle back through rest, the jaw
    # clattering, the cloth whipped last.
    H = 0.45

    def rattle(a, d=0.0):
        return {"rotation": kf({0: [0, 0, 0], 0.06 + d: a, 0.15 + d: [-x * 0.45 for x in a],
                                0.25 + d: [x * 0.18 for x in a], 0.35 + d: [-x * 0.05 for x in a], H: [0, 0, 0]})}
    hurt = {"body": rattle([-8, 6, 0]), "head": rattle([-10, -6, 4], 0.03),
            "arm_left": rattle([-10, 0, -8], 0.02), "arm_right": rattle([-8, 0, 8], 0.02),
            "forearm_left": rattle([-12, 0, 0], 0.04), "forearm_right": rattle([-10, 0, 0], 0.04),
            "jaw": {"rotation": kf({0: [0, 0, 0], 0.05: [12, 0, 0], 0.1: [2, 0, 0], 0.15: [8, 0, 0], 0.2: [1, 0, 0],
                                    0.26: [4, 0, 0], 0.33: [0, 0, 0], H: [0, 0, 0]})},
            "hood_tail": rattle([24, 0, 6], 0.05), "cloak_tail_left": rattle([20, 0, -6], 0.05),
            "cloak_tail_right": rattle([22, 0, 6], 0.06)}
    hurt["hem_ice"] = {ch: kf(k) for ch, k in _hem_track(
        {"body": {"rotation": {float(t): v for t, v in hurt["body"]["rotation"].items()}}}).items()}

    # ---- death (1.0 s = 20 ticks): the vanilla fall onto the side (LivingEntityRenderer: zRot 90 deg
    # with a sqrt ease), the knees giving way first, the body hitting the ground at 0.62 with a small
    # bounce, the limbs flopping on, the jaw dropping and clacking, and the crown hopping off and
    # landing with a click at 0.86 - on the second, rattling hit of the death sound.
    D = 1.0
    fall = {0: [0, 0, 0]}
    for i in range(1, 7):
        t = round(0.625 * i / 6, 3)
        fall[t] = [0, 0, round(90 * _m.sqrt(t / 0.625), 2)]
    fall.update({0.7: [0, 0, 87], 0.78: [0, 0, 90], D: [0, 0, 90]})
    death = {
        "root": {"rotation": kf(fall)},
        "arm_left": {"rotation": kf({0: [0, 0, 0], 0.4: [-10, 0, -10], 0.62: [-18, 0, -8], 0.7: [-24, 0, -4], D: [-20, 0, -6]})},
        "forearm_left": {"rotation": kf({0: [0, 0, 0], 0.4: [-14, 0, 0], 0.62: [-20, 0, 0], 0.72: [-28, 0, 0], D: [-22, 0, 0]})},
        "arm_right": {"rotation": kf({0: [0, 0, 0], 0.4: [-8, 0, 8], 0.62: [-20, 0, 10], 0.7: [-27, 0, 14], D: [-22, 0, 12]})},
        "forearm_right": {"rotation": kf({0: [0, 0, 0], 0.4: [-10, 0, 0], 0.62: [-16, 0, 0], 0.72: [-24, 0, 0], D: [-18, 0, 0]})},
        "leg_left": {"rotation": kf({0: [0, 0, 0], 0.25: [-10, 0, 0], 0.62: [-15, 0, 0], 0.7: [-18, 0, 0], D: [-14, 0, 0]})},
        "leg_right": {"rotation": kf({0: [0, 0, 0], 0.25: [-6, 0, 0], 0.62: [-20, 0, 0], 0.7: [-24, 0, 0], D: [-20, 0, 0]})},
        "shin_left": {"rotation": kf({0: [0, 0, 0], 0.25: [20, 0, 0], 0.62: [25, 0, 0], 0.7: [28, 0, 0], D: [24, 0, 0]})},
        "shin_right": {"rotation": kf({0: [0, 0, 0], 0.25: [14, 0, 0], 0.62: [32, 0, 0], 0.7: [36, 0, 0], D: [32, 0, 0]})},
        "head": {"rotation": kf({0: [0, 0, 0], 0.3: [-14, 0, 0], 0.62: [2, 0, 0], 0.7: [8, 0, 0], D: [4, 0, 0]})},
        "jaw": {"rotation": kf({0: [0, 0, 0], 0.3: [16, 0, 0], 0.62: [10, 0, 0], 0.7: [19, 0, 0], 0.86: [12, 0, 0],
                                0.92: [17, 0, 0], D: [16, 0, 0]})},
        "ice_crown": {"position": kf({0: [0, 0, 0], 0.62: [0, 0, 0], 0.76: [0, 0.8, -0.4], 0.86: [0, -0.3, -0.6], D: [0, -0.3, -0.6]}),
                      "rotation": kf({0: [0, 0, 0], 0.62: [0, 0, 0], 0.76: [10, 0, 6], 0.86: [16, 0, 10], 0.92: [13, 0, 9], D: [14, 0, 10]})},
        "hood_tail": {"rotation": kf({0: [0, 0, 0], 0.3: [18, 0, 0], 0.66: [-2, 0, 0], 0.76: [-12, 0, 0], D: [-10, 0, 0]})},
        "cloak_tail_left": {"rotation": kf({0: [0, 0, 0], 0.3: [16, 0, 0], 0.66: [0, 0, 0], 0.78: [-8, 0, 0], D: [-6, 0, 0]})},
        "cloak_tail_right": {"rotation": kf({0: [0, 0, 0], 0.3: [14, 0, 0], 0.68: [0, 0, 0], 0.8: [-8, 0, 0], D: [-6, 0, 0]})},
    }
    death["hem_ice"] = {"rotation": kf({t: [_hem(_lerp_keys({float(k): v for k, v in death["leg_left"]["rotation"].items()}, t)[0],
                                              _lerp_keys({float(k): v for k, v in death["leg_right"]["rotation"].items()}, t)[0]), 0, 0]
                                        for t in (0, 0.25, 0.62, 0.7, D)})}
    return {"idle": clip(L, idle, loop=True), "walk": clip(P, walk, loop=True), "attack": clip(A["end"], attack),
            "volley": clip(1.7, volley), "hurt": clip(H, hurt), "death": clip(D, death, loop="hold_on_last_frame")}


# ---------------------------------------------------------------------------------------- texture
# 1 texel per model pixel everywhere (vanilla density), flat vanilla-style tones, 2-4 per material.
# bone, dark -> light: the vanilla stray.png bone tones
BONE = ["#6a8183", "#839594", "#acbabd", "#c5d6d5", "#e6f2f6"]
HOLLOW = "#2a3537"                 # sockets, mouth row, gaps between the ribs
NOSE = "#4a5d60"
RIME = ["#bfe2ee", "#ecf9fc"]      # frost rime: crust, lit crystal edge
# the stray's teal-grey rags, dark -> light
RAG = ["#2b3a3c", "#384a4c", "#465b5c", "#576c6d", "#6b8283"]
RAG_FROST = ["#6f95a0", "#a9cdd6"]
RAID_CLOTH = ["#0f2234", "#183552", "#21476c", "#2d5b85", "#3d73a0", "#5590bd"]
ICE = ["#1d4a73", "#3479b0", "#62bde6", "#aee6f8", "#effcff"]    # deep, shade, cyan core, light, top
WOOD = ["#2c3346", "#43506a", "#64748f"]                         # frost-darkened blue-grey bow wood
LEATHER = ["#1c1a20", "#2e2934", "#4a4152"]
STRING = "#dff3fa"
QUIVER = ["#23283a", "#353d52", "#4d5871", "#6c7a96"]            # frost-dulled blue-grey leather
STITCH = "#8b98b3"
FLETCH = ["#9fb6c4", "#e6f2f6"]                                  # white goose fletching, shade | lit
EYES = {False: ["#8fd6f6", "#dcf6ff"], True: ["#e4f8ff", "#ffffff"]}   # pale-blue glow: outer | inner

# The face: the vanilla stray/skeleton face, 8x8 at 1 texel per pixel (rows 0-5 on the cranium,
# rows 6-7 on the jaw). Vanilla stray tones; the sockets are dark 2x2 squares (the skeleton's dark
# socket row plus a dark lid row above it) whose lower pixels glow pale blue; a dark 2 px nose; the
# dark teeth row of the vanilla mouth; a light chin.
FACE = (
    "mmsmmlmm",
    "mllslllm",
    "llWmllll",
    "mHHmmHHm",
    "mEemseEm",
    "ssmNNsss",
    "dHHHHHHd",
    "mmllllmm",
)
_FACE_TONE = {"d": BONE[1], "s": "#9caeac", "m": BONE[2], "l": BONE[3], "W": BONE[4], "H": HOLLOW, "N": NOSE}

_FACE = {(0, 0, -1): "north", (0, 0, 1): "south", (1, 0, 0): "west", (-1, 0, 0): "east",
         (0, 1, 0): "up", (0, -1, 0): "down"}
SHIN_FROST = (1, 2, 2, 1)          # rime crust height on the shins, px per column

# ragged hems, in px cut off the bottom of each column (repeating)
HEM_LONG = (0, 2, 1, 0, 3, 1, 0, 2, 1, 3, 0, 1)
HEM_SHORT = (0, 1, 0, 0, 1, 0, 1, 0, 0)
HEM_ROBE = (0, 1, 0, 0, 1, 0, 1, 1, 0, 0, 1)
# frost crust climbing up from the hems, px per column (repeating): robe and cloak / cuffs and thigh rags
RIME_ROBE = (2, 1, 3, 2, 1, 2, 3, 1, 2, 1, 3)
RIME_CUFF = (1, 0, 1, 1, 0, 2, 1, 0)
RIME_TAIL = (2, 3, 1, 2, 4, 2, 1, 3, 2)          # the wind tails: frozen stiff from the hem up


def _cl(t: int, lo: int = 0, hi: int = 4) -> int:
    return min(max(t, lo), hi)


class Px:
    """One texel of a face: face name, column i / row j (j = 0 at the top of side faces, at the
    front of up/down faces), face size w x h in texels, the model point and whether it is lit."""
    __slots__ = ("face", "i", "j", "w", "h", "p", "lit", "inner")

    def __init__(self, face, i, j, w, h, p, lit, inner):
        self.face, self.i, self.j, self.w, self.h, self.p, self.lit, self.inner = face, i, j, w, h, p, lit, inner


def _cloth(t: Px, raid: bool, *, hem=None, seed: int = 0, base: int | None = None, folds: int = 3,
           top_band: int = 1, rime=None):
    """Rag cloth in vanilla style: a lit top row, a dark fold line every ``folds`` columns (starting a
    little below the top, staggered), a darker row above the ragged hem whose longest drips are rimed."""
    pal = RAID_CLOTH[1:] if raid else RAG
    if t.face == "down":
        return None if hem else _c(pal[0])
    if t.inner:
        return _c(pal[0])
    if t.face == "up":
        return _c(pal[3] if 0 < t.i < t.w - 1 else pal[2])
    tone = (2 if t.lit else 1) if base is None else base
    if t.j < top_band:
        tone += 1
    if folds and (t.i + seed) % folds == 0 and t.j >= top_band + ((t.i + seed) // folds + seed) % 3:
        tone -= 1
    bottom = t.h
    if hem:
        cut = hem[(t.i + seed) % len(hem)]
        bottom = t.h - cut
        if t.j >= bottom:
            return None
    if rime:                                    # frost crust climbing up from the hem, 1-3 px per column
        up = rime[(t.i + seed) % len(rime)]
        if t.j >= bottom - up:
            top = t.j == bottom - up
            if raid:
                return _c(ICE[3] if top else ICE[4])
            return _c(RAG_FROST[1] if top else RIME[0] if (t.i + t.j) % 3 else RIME[1])
    if hem:
        if t.j == bottom - 1:
            if cut == max(hem) >= 3:
                return _c(ICE[3] if raid else RAG_FROST[1])     # the longest drip is rimed
            tone -= 1
    return _c(pal[_cl(tone)])


def _limb_bone(t: Px, kind: str, part: str):
    """A 2x2 bone, vanilla style: lit front column, shaded far column, a light joint knob on top;
    the forearm ends in a knuckled hand; the shins carry a frost crust climbing from the feet."""
    if t.face == "up":
        return _c(BONE[4])
    if t.face == "down":
        return _c(ICE[3] if kind == "shin" else BONE[1])
    tone = 3 if t.lit else 2
    if t.i == t.w - 1:
        tone -= 1
    if t.j == 0:
        tone += 1
    if kind == "shin":
        crust = SHIN_FROST[(t.i + (0 if t.lit else 1)) % 4]
        if t.j == t.h - 1:
            return _c(ICE[3] if t.lit else ICE[2])
        if t.j >= t.h - 1 - crust:
            return _c(RIME[1] if t.j == t.h - 1 - crust else RIME[0])
    elif kind == "bone_lower" and part == "arm":
        if t.j == t.h - 1:            # the bony hand: frost-rimed knuckles
            return _c(RIME[1] if t.i % 2 == 0 else RIME[0])
        if t.j == t.h - 2:
            return _c(BONE[2] if t.lit else BONE[1])
    return _c(BONE[_cl(tone)])


def _skull(t: Px, raid: bool):
    """Cranium: the vanilla face rows 0-5 at 1 texel per pixel (glowing eye pixels); plain bone round
    the hidden sides, a dark palate under it (seen when the jaw drops)."""
    if t.face == "north":                       # 8 x 6, i = 0 at -X
        ch = FACE[t.j][t.i]
        if ch in "Ee":
            return (_c(EYES[raid][1 if ch == "e" else 0]), True)
        return _c(_FACE_TONE[ch])
    if t.face == "down":
        return _c(BONE[2] if t.j == 0 else HOLLOW)
    if t.face == "up":
        return _c(BONE[3])
    return _c(BONE[2] if t.j < t.h - 1 else BONE[1])


def _jaw_px(t: Px):
    """Jaw: the vanilla face rows 6-7 (dark teeth row, light chin); dark inside the mouth."""
    if t.face == "north":
        return _c(_FACE_TONE[FACE[6 + t.j][t.i]])
    if t.face == "up":
        return _c(HOLLOW)
    if t.face == "down":
        return _c(BONE[1])
    return _c(BONE[1] if t.j == 0 else BONE[2])


def _ribs(t: Px):
    """Ribcage (seen through the robe's V neck): collar row, the sternum, rib bars over dark gaps."""
    if t.face != "north":
        return _c(BONE[1])
    if t.j == 0:
        return _c(BONE[3])
    if t.i in (3, 4):
        return _c(BONE[4] if t.i == 3 else BONE[3])
    if t.j % 2 == 0:
        return _c(BONE[3] if 1 < t.i < 6 else BONE[2])
    return _c(HOLLOW)


V_NECK = (2, 2, 2, 1, 1)       # half width of the robe opening per row (in px from the centre line)
V_MANTLE = (2, 2, 1, 1)        # ... of the mantle opening over it


def _robe(t: Px, raid: bool):
    """Robe over the ribcage: V neck showing the ribs with lit lapel edges, the vanilla stray's ice
    gem where the robe closes, a dark belt with a bone toggle, a ragged hem."""
    pal = RAID_CLOTH[1:] if raid else RAG
    if t.face == "north":                       # 8 x 12
        c = abs(t.i - (t.w - 1) / 2)
        if t.j < len(V_NECK):
            half = V_NECK[t.j]
            if c < half:
                return None
            if c < half + 1:
                return _c(pal[4])               # lapel edge
        if t.j == 6 and c < 1:
            return (_c(ICE[4] if t.i == 3 else ICE[3]), t.i == 3)
        if t.j == 9:                            # belt with a bone toggle
            return _c(BONE[4] if c < 1 else pal[0])
    if t.face == "up":
        return _c(pal[2])
    return _cloth(t, raid, hem=HEM_ROBE, seed=3, top_band=0, rime=RIME_ROBE)


def _mantle(t: Px, raid: bool):
    """Shoulder mantle: lit top with rime on the shoulders, short ragged hem, a V opening at the throat."""
    pal = RAID_CLOTH[1:] if raid else RAG
    if t.face == "up":
        if t.i < 2 or t.i >= t.w - 2:            # rime settled on the shoulders
            edge = t.i in (0, t.w - 1) or t.j in (0, t.h - 1)
            if raid:
                return _c(ICE[3] if edge else RAID_CLOTH[4])
            return _c(RAG_FROST[1] if edge else RAG_FROST[0])
        return _c(pal[4] if t.j == 0 else pal[3])
    if t.face == "north":
        c = abs(t.i - (t.w - 1) / 2)
        half = V_MANTLE[min(t.j, len(V_MANTLE) - 1)]
        if c < half:
            return None
        if c < half + 1:
            return _c(pal[4])
    return _cloth(t, raid, hem=HEM_SHORT, seed=5 if t.face == "south" else 1, top_band=1, folds=3,
                  rime=RIME_CUFF if t.face == "south" else None)     # frost on the back hem only


def _hood(t: Px, raid: bool, kind: str, front: bool = False):
    """Hood cloth: lit top, a light rim round the face opening, diagonal folds on the sides, dark
    inside and under the brim."""
    pal = RAID_CLOTH[1:] if raid else RAG
    if t.inner:
        return _c(pal[0])
    if kind == "peak":
        if t.face == "up":
            return _c(pal[3])
        return _cloth(t, raid, seed=4, top_band=1, folds=3)
    if kind == "brim":
        if t.face == "down":
            return _c(pal[0])
        if t.face == "up":
            return _c(pal[4])
        if t.face == "north":
            return _c(pal[4] if t.j == 0 else pal[2])
        return _c(pal[2])
    if t.face == "up":
        return _c(pal[4] if t.j == 0 else pal[3])
    if t.face == "down":
        return _c(pal[0])
    if t.face == "north":
        return _c(pal[4] if t.j == 0 else pal[3])
    if t.face in ("west", "east"):
        if front:
            return _c(pal[4] if t.j < t.h - 1 else pal[3])
        back = t.i if t.face == "west" else t.w - 1 - t.i      # px from the front edge
        tone = 3 if t.j == 0 else 2
        if t.j == t.h - 1:
            tone = 1
        elif (back - t.j // 2) % 4 == 0 and back > 1:
            tone -= 1
        return _c(pal[_cl(tone)])
    return _cloth(t, raid, seed=2, top_band=1, folds=3)


def _ice(t: Px, glow: bool = False):
    """Crisp ice: light top edge, a highlight column on the lit leading edge, cyan core on the lit
    faces, darker blue on the far faces and at the base."""
    if t.face == "up":
        return (_c(ICE[4]), glow)
    if t.face == "down":
        return _c(ICE[1])
    if t.j == 0:
        return (_c(ICE[4] if t.lit else ICE[3]), glow)
    if t.j == t.h - 1 and t.h > 2:
        return _c(ICE[1] if t.lit else ICE[0])
    if t.lit and t.i == 0 and t.w > 1:
        return (_c(ICE[3]), glow)
    return (_c(ICE[2] if t.lit else ICE[1]), glow and t.lit)


def _icicle(t: Px):
    """A hanging icicle: frozen white root, cyan body, a darker blue drip at the point."""
    if t.face == "up":
        return _c(ICE[4])
    if t.face == "down":
        return _c(ICE[1])
    if t.j == 0:
        return _c(ICE[4] if t.lit else ICE[3])
    if t.j == t.h - 1:
        return _c(ICE[2] if t.lit else ICE[1])
    return _c(ICE[3] if t.lit and t.i == 0 else ICE[2] if t.lit else ICE[1])


def _quiver_px(t: Px):
    """Leather tube: light rim, an ice-blue band below it, stitched seam down the back, dark cap."""
    lit = t.face in ("south", "west")
    if t.face in ("up", "down"):
        return _c(QUIVER[0])
    if t.j == 0 or t.j == t.h - 2:
        return _c(QUIVER[3] if lit else QUIVER[2])
    if t.j == 2:
        return _c(ICE[2] if lit else ICE[1])
    if t.j == t.h - 1:
        return _c(QUIVER[0])
    if t.face == "south" and t.i == 1 and t.j % 2:
        return _c(STITCH)
    return _c(QUIVER[2] if lit else QUIVER[1])


def _arrow(t: Px):
    """Ice arrow standing out of the quiver: glowing white-cyan point, cyan head, white fletching."""
    lit = t.face in ("south", "west", "north")
    if t.face == "up":
        return (_c(ICE[4]), True)
    if t.face == "down":
        return None
    if t.j == 0:
        return (_c(ICE[4]), True)
    if t.j == 1:
        return (_c(ICE[3] if lit else ICE[2]), True)
    return _c(FLETCH[1] if lit else FLETCH[0])


def _rag_tail(t: Px, raid: bool, name: str):
    hem = {"hood_tail": HEM_SHORT, "cloak_tail_left": HEM_LONG, "cloak_tail_right": HEM_LONG}[name]
    seed = {"hood_tail": 4, "cloak_tail_left": 0, "cloak_tail_right": 7}[name]
    if t.face == "up":
        return _c((RAID_CLOTH[1:] if raid else RAG)[3])
    return _cloth(t, raid, hem=hem, seed=seed, top_band=1, folds=3,
                  rime=RIME_TAIL if name != "hood_tail" else None)


def _breath_px(t: Px):
    """Frost breath puff: near-white mist, a pale-cyan underside."""
    if t.face == "up":
        return _c(ICE[4])
    if t.face == "down":
        return _c(ICE[3])
    return _c(ICE[4] if t.j == 0 else RIME[1] if t.i % 2 else RIME[0])


def _bow(t: Px, kind: str):
    """The frost bow: frost-dark wood whose back (the side away from the string) is crusted with ice,
    a leather grip with a glowing ice gem, ice tips with a glowing point, a pale string."""
    if kind == "bow_string":
        return _c(STRING)
    if kind == "bow_crystal":
        return (_c(ICE[4]), True)
    if kind == "bow_tip":
        return _ice(t, glow=t.face in ("up", "north", "south"))
    if kind == "bow_grip":                                   # leather wrap in bands, an ice gem outside
        if t.face in ("north", "south"):
            return _c(LEATHER[0])
        if t.face == "east" and 1 <= t.i <= 2 and t.j == 1:
            return (_c(ICE[4] if t.i == 1 else ICE[3]), True)
        if t.face in ("up", "down"):
            return _c(LEATHER[2] if t.j % 2 == 0 else LEATHER[1])
        return _c(LEATHER[2] if t.i % 2 == 0 else LEATHER[1])
    # the limb: wood on the belly (string side, up), ice crust on the back (down)
    if t.face == "up":
        return _c(WOOD[2])
    if t.face == "down":
        return _c(ICE[3] if t.i % 2 == 0 else RIME[0])
    if t.face in ("north", "south"):
        return _c(WOOD[0])
    if t.j == t.h - 1:                                       # the frozen back edge seen from the side
        return _c(ICE[3] if (t.i + t.lit) % 3 else ICE[2])
    return _c(WOOD[1] if t.lit else WOOD[0])


HEAD_CENTRE = (0, 28, 0)


def _material(raid: bool):
    def material(p, cube, name):
        if not TAGS:
            bones()
        kind = TAGS.get(_key(name, cube["origin"], cube["size"], cube.get("inflate", 0)), "?")
        part = "leg" if name.startswith(("leg", "shin")) else "arm"
        for tx, ty, point, normal in _texels(cube):
            face = _FACE[tuple(normal)]
            uv = cube["uv"][face]
            i, j = tx - int(uv["uv"][0]), ty - int(uv["uv"][1])
            w, h = int(uv["uv_size"][0]), int(uv["uv_size"][1])
            # lit faces: front, top and the outer side (light from above-front)
            outer = (face == "west" and point[0] >= 0) or (face == "east" and point[0] < 0)
            lit = face in ("north", "up") or outer
            inner = False
            if kind in ("hood", "brim") and name == "head":
                to_c = [HEAD_CENTRE[k] - point[k] for k in range(3)]
                inner = sum(n * d for n, d in zip(normal, to_c)) > 0.3 and face != "down"
            t = Px(face, i, j, w, h, point, lit, inner)
            if kind in ("bone_upper", "bone_lower", "shin"):
                out = _limb_bone(t, kind, part)
            elif kind == "skull":
                out = _skull(t, raid)
            elif kind == "jaw":
                out = _jaw_px(t)
            elif kind == "ribs":
                out = _ribs(t)
            elif kind == "robe":
                out = _robe(t, raid)
            elif kind == "mantle":
                out = _mantle(t, raid)
            elif kind == "cloak":
                out = _cloth(t, raid, seed=1, top_band=0, rime=RIME_ROBE) if face != "up" else _c((RAID_CLOTH[1:] if raid else RAG)[2])
            elif kind in ("hood", "brim", "peak"):
                out = _hood(t, raid, kind, front=point[2] - cube["origin"][2] < 0.5)
            elif kind == "sleeve" and face == "up":         # rime settled on the sleeve tops
                out = _c((ICE[3] if raid else RAG_FROST[1]) if (i + j) % 2 else (ICE[4] if raid else RIME[0]))
            elif kind == "sleeve":
                out = _cloth(t, raid, hem=HEM_SHORT, seed=2, top_band=1)
            elif kind == "cuff":
                out = _cloth(t, raid, hem=HEM_SHORT, seed=6, top_band=1, rime=RIME_CUFF)
            elif kind == "legrag":
                out = _cloth(t, raid, hem=HEM_LONG, seed=3 if point[0] > 0 else 8, top_band=0)
            elif kind == "crown":
                out = _ice(t, glow=True)
            elif kind == "ice":
                out = _ice(t)
            elif kind == "quiver":
                out = _quiver_px(t)
            elif kind == "arrow":
                out = _arrow(t)
            elif kind == "rag":
                out = _rag_tail(t, raid, name)
            elif kind == "breath":
                out = _breath_px(t)
            elif kind.startswith("bow_"):
                out = _bow(t, kind)
            elif kind == "icicle":
                out = _icicle(t)
            else:
                out = None
            colour, glow = out if isinstance(out, tuple) and len(out) == 2 and not isinstance(out[0], int) else (out, False)
            if colour is None:
                continue
            p.img.putpixel((tx, ty), colour)
            if glow:
                p.glow.putpixel((tx, ty), colour)
    return material


def post_geo(geo: dict) -> None:
    """Vanilla texel density: per-face UVs at 1 texel per model pixel (the build only switches to
    per-face UVs for density > 1, the surface painter needs them)."""
    hd = to_geo_hd(bones(), "geometry.frost_stray", 1, bounds=(2, 3), sizes=(64, 128, 256))
    geo.clear()
    geo.update(hd)


SPEC = {
    "name": "Frost Stray", "name_de": "Frost-Eiswanderer", "faction": "Living",
    "summary": "Ein uralter, einsamer Frostbogenschütze der Eiswüste: das bekannte Streuner-Skelett im zerlumpten Kapuzenmantel, kalt, geduldig und tödlich ruhig. Die Krone aus fünf Eiskristallen zeichnet ihn als Frostkönig der Toten, auf dem Rücken trägt er einen Köcher voller Eispfeile, Kapuzenzipfel und Mantelfetzen flattern im eisigen Wind, sein Atem gefriert zu Frostwölkchen, der Kiefer klappert in der Kälte und Reif kriecht ihm von den Füssen hoch. Er zieht den Bogen langsam und präzise, hält das Ziel eisern und reisst ihn zur Eissalve in den Himmel.",
    "abilities": ["Eisbogen-Schuss mit Verlangsamung", "Aufgeladene Eissalve", "Leuchtende Eiskrone"],
    "sounds": ["frost_stray/ambient", "frost_stray/hurt", "frost_stray/death", "frost_stray/volley"],
    "triggers": ["volley"],
    "density": 1, "post_geo": post_geo, "bones": bones, "clips": clips, "scale": 1.0, "bounds": (2, 3),
    "materials": [("*", _material(False))],
    "texture_variants": {"_raid": [("*", _material(True))]},
}
