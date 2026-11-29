"""Frost Stray: the Minecraft stray, reworked the MIDDLE WAY - vanilla proportions (8 px skull,
8x12x4 ribcage, 2 px limb bones, 32 px tall) with a shaped skull, a real hood and cloth, played as a
lonely, ancient frost archer - a frost king of the dead: cold, patient, deadly calm.

Hitbox 1.10 x 1.95. Ranged: bow shot ("attack") and a charged ice volley ("volley").
Build (faces -Z, model left = +X):
* skull: an 8x6x8 cranium with two brow ridges over the eye sockets, cheekbones beside the nasal
  cavity, an upper tooth row and a separate hinged jaw (7 wide, chin a little forward) that chatters
  in the cold, opens for the frost breath and drops in death;
* hood: a 1 px cloth shell round the skull (two-step rounded top, sides, back) with a brim that
  overhangs the face 1 px and drops to a peak point over the brow (the forehead lies in its
  shadow), and a raised back seam from which the hood tail hangs;
* torso: the vanilla 8x12x4 ribcage under a robe (+0.25) with a V neck that shows the sternum and
  ribs, a bone toggle on the belt; a shoulder mantle with an ice clasp; a back cloak panel;
* arms and legs split at elbow and knee (2x6x2 bone segments, the vanilla 2 px thickness): loose
  upper sleeves and ragged cuffs, thigh rags; bare shins rimed from the feet up.
Character, as before: the ICE CROWN of five crystals on the hood (front one tallest), a QUIVER of
ice arrows slung across the back (tips over the left shoulder), an ice crystal cluster on the right
(bow) shoulder, the hood tail and two cloak tails blown back in the wind, the frost breath puff
(hidden in the mouth at rest), calm glowing slit eyes, and a slow, precise draw.
Bow (approved shape, unchanged): grip, two-segment limbs with frozen recurved tips and a two-half
string, held in the right hand (forearm end). The stave lies along Z through the hand, so with the
arm raised level (vanilla skeleton aim pose) it stands upright, string towards the archer.
Texture: density 2 (2 texels per model pixel), painted deliberately: bone in five calm tones (light
from above, joint knobs, rime on the brows and joint tops, frost crust climbing the shins), layered
teal-grey rag cloth with fold lines, lit top bands and ragged hems with rimed drip tips, crisp ice
with clean highlights. "_raid" (Kristallbrecher) uses the same UVs: glacier-blue cloth, white eyes.
"""
from __future__ import annotations

import math as _m

from surface import hexc as _c, texels as _texels
from umr_mob import Bone, clip, cycle, kf, wave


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
    """Three crystals leaning apart on the right (bow) shoulder, on the sleeve top beside the mantle.
    The left shoulder stays free for the arrows over it."""
    return [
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
            K("quiver", px - 1.5, py - 5.5, pz, 3, 11, 2)]),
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

# ragged hems, in texels cut off the bottom of each texel column (repeating)
HEM_LONG = (1, 4, 2, 0, 3, 5, 1, 2, 0, 4, 2, 6, 1, 3)
HEM_SHORT = (0, 2, 1, 0, 3, 1, 0, 2, 0, 1, 3, 0)
HEM_ROBE = (1, 0, 3, 1, 2, 0, 4, 1, 0, 2, 3, 0, 1)

# frost breath: a 2x2x2 puff hidden inside the skull behind the teeth until a clip blows it out
BREATH = (0, 25.5, -2)
JAW_PIVOT = (0, 25.5, 1.5)


def _arm(side: int) -> list[Bone]:
    """Upper arm (bone + loose sleeve) and forearm (bone + ragged cuff), split at the elbow."""
    s = "left" if side > 0 else "right"
    x = 5 * side
    return [
        Bone(f"arm_{s}", "body", (x, 22, 0), cubes=[
            K("bone_upper", x - 1, 18, -1, 2, 6, 2), K("sleeve", x - 2, 17, -2, 4, 7, 4)]),
        Bone(f"forearm_{s}", f"arm_{s}", (x, 18, 0), cubes=[
            K("bone_lower", x - 1, 12, -1, 2, 6, 2), K("cuff", x - 1.5, 14, -1.5, 3, 4, 3)]),
    ]


def _leg(side: int) -> list[Bone]:
    """Thigh (bone + rag wrap hanging over the knee) and shin, split at the knee."""
    s = "left" if side > 0 else "right"
    x = 2 * side
    return [
        Bone(f"leg_{s}", "root", (x, 12, 0), cubes=[
            K("bone_upper", x - 1, 6, -1, 2, 6, 2), K("legrag", x - 1.9, 5, -2, 4, 7, 4)]),
        Bone(f"shin_{s}", f"leg_{s}", (x, 6, 0), cubes=[K("shin", x - 1, 0, -1, 2, 6, 2)]),
    ]


def bones() -> list[Bone]:
    bx, by, bz = BREATH
    out = [
        Bone("root", None, (0, 0, 0)),
        Bone("body", "root", (0, 24, 0), cubes=[
            K("ribs", -4, 12, -2, 8, 12, 4), K("robe", -4, 12, -2, 8, 12, 4, inflate=ROBE),
            K("mantle", -5, 20, -2.75, 10, 4.5, 5.5), K("cloak", -4, 12, 2.25, 8, 9, 1)]),
        Bone("head", "body", (0, 24, 0), cubes=[
            K("skull", -4, 26, -4, 8, 6, 8),
            K("brow", -4, 29, -5, 3, 1, 1), K("brow", 1, 29, -5, 3, 1, 1),
            K("cheek", -4, 26, -5, 2, 1, 1), K("cheek", 2, 26, -5, 2, 1, 1),
            # the hood: a two-step rounded top, sides, the back, and the brim overhanging the face
            # 1 px with its centre point dropping over the brow
            K("hood", -5, 32, -5, 10, 1, 10), K("hood", -4, 33, -4, 8, 1, 8),
            K("hood", 4, 24, -5, 1, 8, 10), K("hood", -5, 24, -5, 1, 8, 10),
            K("hood", -4, 24, 4, 8, 8, 1), K("brim", -5, 31, -6, 10, 2, 1), K("brim", -1.5, 30, -6, 3, 1, 1)]),
        Bone("jaw", "head", JAW_PIVOT, cubes=[K("jaw", -3.5, 24, -4.5, 7, 2, 6)]),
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
    # The approved bow, held in the right hand: grip centre (-5, 11, 0); the stave lies along Z
    # through the hand, so with the arm raised level it stands upright, string towards the archer.
    gx, gy = -5.5, 11
    out += [
        Bone("bow", "forearm_right", (-5, gy, 0), cubes=[K("bow", gx, gy - 1, -1.5, 1, 2, 3)]),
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
            TAGS[_key(b.name, c[0], c[1], c[2])] = c[3]
    return [Bone(b.name, b.parent, b.pivot, b.rotation,
                 [(c[0], tuple(int(v) if float(v).is_integer() else v for v in c[1]), c[2]) for c in b.cubes])
            for b in out]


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

    # ---- attack: slow, precise draw - the bow comes up level, the string is drawn back steadily
    # into a V while the limbs bend and the draw hand folds back at the elbow towards the cheek
    # (0.18 -> 0.62 s), a dead-still aim (0.62 -> 0.72), then a crisp release: the string snaps
    # past rest, the bow arm kicks up, the draw hand flies back open behind the ear, the jaw lets
    # out a short frost breath; the cloth flicks with the shot, settles.
    T = (0.18, 0.62, 0.72, 0.745, 0.82, 1.0)    # raised, full draw, still aim, release, recoil, settle

    def shot(a, b, c, d, e=(0, 0, 0)):
        return {"rotation": kf({0: [0, 0, 0], T[0]: a, T[1]: b, T[2]: b, T[3]: c, T[4]: d, T[5]: list(e)})}
    attack = {
        "arm_right": shot(AIM_R, AIM_R, [-99, -6, 0], [-96, -6, 0]),
        "arm_left": shot(AIM_L, [-88, 24, 0], [-84, 52, -6], [-86, 44, -4]),
        # positive Z folds the raised forearm in towards the bow line: the draw hand anchors under the chin
        "forearm_left": shot([0, 0, 12], [0, 0, 46], [0, 0, -12], [0, 0, -4]),
        "head": shot([-3, -4, 0], [-3, -8, 0], [-5, -8, 0], [-4, -6, 0]),
        "body": shot([0, -6, 0], [0, -10, 0], [-2, -12, 0], [-1, -9, 0]),
        "bow_upper": shot([-2, 0, 0], [-14, 0, 0], [6, 0, 0], [-2, 0, 0]),
        "bow_lower": shot([2, 0, 0], [14, 0, 0], [-6, 0, 0], [2, 0, 0]),
        "bow_upper_tip": shot([-1, 0, 0], [-7, 0, 0], [5, 0, 0], [0, 0, 0]),
        "bow_lower_tip": shot([1, 0, 0], [7, 0, 0], [-5, 0, 0], [0, 0, 0]),
        "bow_string_upper": shot([4, 0, 0], [32, 0, 0], [-10, 0, 0], [3, 0, 0]),
        "bow_string_lower": shot([-4, 0, 0], [-32, 0, 0], [10, 0, 0], [-3, 0, 0]),
        "hood_tail": shot([10, 0, 0], [8, 0, 0], [24, 0, 4], [16, 0, -2]),
        "cloak_tail_left": shot([10, 0, 0], [8, 0, 0], [22, 0, -4], [16, 0, 2]),
        "cloak_tail_right": shot([10, 0, 0], [8, 0, 0], [20, 0, 4], [14, 0, -2]),
        "frost_breath": _breath((T[3],), 1.0, dur=0.24, rise=-0.2, size=1.1, reach=5),
        "jaw": _jaw(1.0, opens=((T[3] - 0.02, 0.24, 10),)),
    }

    # ---- volley (1.7 s; the ice arrows fly at 0.9 s = the 18-tick warmup): a short gathering crouch
    # (knees bending), then the bow is raised to the sky, drawn slowly with the crown flaring,
    # released at 0.9 with a kick that rocks the body, the gaze held on the sky while the arrows
    # fall, a long frost breath, then the archer lowers the bow.
    vt = (0, 0.22, 0.48, 0.86, 0.9, 1.02, 1.32, 1.7)   # rest, gather, raised, full draw, release, recoil, hold, rest

    def v(*poses):
        return {"rotation": kf(dict(zip(vt, [[0, 0, 0], *poses, [0, 0, 0]])))}
    volley = {
        "arm_right": v([-20, -6, 8], [SKY, -6, 0], [SKY, -6, 0], [SKY - 8, -6, 0], [SKY - 5, -6, 0], [SKY + 4, -6, 0]),
        "forearm_right": v([-20, 0, 0], [0, 0, 0], [0, 0, 0], [0, 0, 0], [0, 0, 0], [0, 0, 0]),
        "arm_left": v([-14, 10, -6], [SKY + 4, 29, 0], [SKY + 6, 40, 0], [SKY + 10, 54, -6], [SKY + 8, 46, -4], [SKY + 12, 34, 0]),
        "forearm_left": v([-14, 0, 0], [0, 0, 10], [0, 0, 30], [0, 0, -10], [0, 0, -4], [0, 0, 6]),
        "head": v([8, 0, 0], [-26, -4, 0], [-30, -6, 0], [-34, -6, 0], [-32, -6, 0], [-28, -4, 0]),
        "body": v([5, 0, 0], [-5, -6, 0], [-7, -10, 0], [-9, -12, 0], [-8, -9, 0], [-5, -6, 0]),
        "leg_left": v([-6, 0, 0], [6, 0, 0], [6, 0, 0], [7, 0, 0], [6, 0, 0], [5, 0, 0]),
        "leg_right": v([-12, 0, 0], [-8, 0, 0], [-8, 0, 0], [-9, 0, 0], [-8, 0, 0], [-6, 0, 0]),
        "shin_left": v([14, 0, 0], [2, 0, 0], [2, 0, 0], [4, 0, 0], [2, 0, 0], [2, 0, 0]),
        "shin_right": v([20, 0, 0], [6, 0, 0], [6, 0, 0], [8, 0, 0], [6, 0, 0], [4, 0, 0]),
        "bow_upper": v([0, 0, 0], [-2, 0, 0], [-14, 0, 0], [6, 0, 0], [-2, 0, 0], [0, 0, 0]),
        "bow_lower": v([0, 0, 0], [2, 0, 0], [14, 0, 0], [-6, 0, 0], [2, 0, 0], [0, 0, 0]),
        "bow_string_upper": v([0, 0, 0], [4, 0, 0], [32, 0, 0], [-10, 0, 0], [3, 0, 0], [0, 0, 0]),
        "bow_string_lower": v([0, 0, 0], [-4, 0, 0], [-32, 0, 0], [10, 0, 0], [-3, 0, 0], [0, 0, 0]),
        "hood_tail": v([6, 0, 0], [16, 0, 0], [20, 0, 0], [34, 0, 6], [24, 0, -3], [18, 0, 0]),
        "cloak_tail_left": v([4, 0, 0], [12, 0, 0], [18, 0, 0], [30, 0, -6], [22, 0, 3], [14, 0, 0]),
        "cloak_tail_right": v([4, 0, 0], [12, 0, 0], [18, 0, 0], [28, 0, 6], [20, 0, -3], [14, 0, 0]),
    }
    volley["ice_crown"] = {"scale": kf({0: [1, 1, 1], 0.22: [0.94, 0.9, 0.94], 0.48: [1.12, 1.3, 1.12],
                                        0.86: [1.2, 1.5, 1.2], 0.9: [0.9, 0.82, 0.9], 1.02: [1.06, 1.12, 1.06],
                                        1.32: [1, 1, 1], 1.7: [1, 1, 1]})}
    volley["root"] = {"position": kf({0: [0, 0, 0], 0.22: [0, -0.8, 0], 0.48: [0, 0.2, 0], 0.86: [0, 0.3, 0],
                                      0.9: [0, -0.5, 0], 1.02: [0, -0.2, 0], 1.7: [0, 0, 0]})}
    volley["frost_breath"] = _breath((0.94,), 1.7, dur=0.7, rise=0.6, size=1.5, reach=6)
    volley["jaw"] = _jaw(1.7, opens=((0.92, 0.75, 12),))

    # ---- hurt: a short knock back, the head and arms a beat behind, the jaw rattling, the cloth whipped.
    def rattle(a):
        return {"rotation": kf({0: [0, 0, 0], 0.06: a, 0.14: [-x * 0.5 for x in a], 0.22: [x * 0.2 for x in a], 0.3: [0, 0, 0]})}
    hurt = {"body": rattle([-8, 6, 0]), "head": rattle([-10, -6, 4]),
            "arm_left": rattle([-10, 0, -8]), "arm_right": rattle([-8, 0, 8]),
            "forearm_left": rattle([-12, 0, 0]), "forearm_right": rattle([-10, 0, 0]),
            "jaw": {"rotation": kf({0: [0, 0, 0], 0.05: [12, 0, 0], 0.1: [2, 0, 0], 0.15: [8, 0, 0], 0.2: [1, 0, 0], 0.25: [4, 0, 0], 0.3: [0, 0, 0]})},
            "hood_tail": rattle([24, 0, 6]), "cloak_tail_left": rattle([20, 0, -6]), "cloak_tail_right": rattle([22, 0, 6])}

    # ---- death: the vanilla fall onto the side (LivingEntityRenderer: zRot 90 deg with a sqrt
    # ease over 20 ticks), the knees giving way first, the jaw dropping open, the crown tipping off
    # a little as it hits, the cloth settling.
    D = 1.0
    fall = {0: [0, 0, 0]}
    for i in range(1, 11):
        t = i / 10
        fall[round(t, 2)] = [0, 0, round(90 * min(1.0, _m.sqrt(t * 1.6 if t < 0.625 else 1.0)), 2)]
    death = {
        "root": {"rotation": kf(fall)},
        "arm_left": {"rotation": kf({0: [0, 0, 0], 0.4: [-10, 0, -10], 0.7: [-20, 0, -6], D: [-18, 0, -6]})},
        "forearm_left": {"rotation": kf({0: [0, 0, 0], 0.4: [-14, 0, 0], 0.7: [-24, 0, 0], D: [-22, 0, 0]})},
        "arm_right": {"rotation": kf({0: [0, 0, 0], 0.4: [-8, 0, 8], 0.7: [-24, 0, 12], D: [-22, 0, 12]})},
        "forearm_right": {"rotation": kf({0: [0, 0, 0], 0.4: [-10, 0, 0], 0.7: [-20, 0, 0], D: [-18, 0, 0]})},
        "leg_left": {"rotation": kf({0: [0, 0, 0], 0.25: [-10, 0, 0], 0.7: [-16, 0, 0], D: [-14, 0, 0]})},
        "leg_right": {"rotation": kf({0: [0, 0, 0], 0.25: [-6, 0, 0], 0.7: [-22, 0, 0], D: [-20, 0, 0]})},
        "shin_left": {"rotation": kf({0: [0, 0, 0], 0.25: [20, 0, 0], 0.7: [26, 0, 0], D: [24, 0, 0]})},
        "shin_right": {"rotation": kf({0: [0, 0, 0], 0.25: [14, 0, 0], 0.7: [34, 0, 0], D: [32, 0, 0]})},
        "head": {"rotation": kf({0: [0, 0, 0], 0.3: [-14, 0, 0], 0.7: [6, 0, 0], D: [4, 0, 0]})},
        "jaw": {"rotation": kf({0: [0, 0, 0], 0.3: [16, 0, 0], 0.72: [10, 0, 0], 0.8: [18, 0, 0], D: [16, 0, 0]})},
        "ice_crown": {"position": kf({0: [0, 0, 0], 0.62: [0, 0, 0], 0.75: [0, 0.6, -0.4], D: [0, -0.3, -0.6]}),
                      "rotation": kf({0: [0, 0, 0], 0.62: [0, 0, 0], 0.8: [16, 0, 10], D: [14, 0, 10]})},
        "hood_tail": {"rotation": kf({0: [0, 0, 0], 0.3: [18, 0, 0], 0.7: [-6, 0, 0], D: [-10, 0, 0]})},
        "cloak_tail_left": {"rotation": kf({0: [0, 0, 0], 0.3: [16, 0, 0], 0.7: [-4, 0, 0], D: [-6, 0, 0]})},
        "cloak_tail_right": {"rotation": kf({0: [0, 0, 0], 0.3: [14, 0, 0], 0.7: [-4, 0, 0], D: [-6, 0, 0]})},
    }
    return {"idle": clip(L, idle, loop=True), "walk": clip(P, walk, loop=True), "attack": clip(1.0, attack),
            "volley": clip(1.7, volley), "hurt": clip(0.3, hurt), "death": clip(D, death, loop="hold_on_last_frame")}


# ---------------------------------------------------------------------------------------- texture
# bone, dark -> light: gap, shade, mid, light, lit top
BONE = ["#566a6c", "#7d9294", "#a3b5b4", "#c5d3d0", "#e3ede9"]
HOLLOW = "#2a3537"                 # sockets, nasal cavity, mouth, gaps between the ribs
SOCKET = "#3d4d50"
RIME = ["#bfe2ee", "#ecf9fc"]      # frost rime: crust, lit crystal edge
# the stray's teal-grey rags, dark -> light
RAG = ["#2b3a3c", "#384a4c", "#465b5c", "#576c6d", "#6b8283"]
RAG_FROST = ["#6f95a0", "#a9cdd6"]
RAID_CLOTH = ["#0f2234", "#183552", "#21476c", "#2d5b85", "#3d73a0", "#5590bd"]
ICE = ["#1d4a73", "#3479b0", "#62bde6", "#aee6f8", "#effcff"]    # deep, shade, cyan core, light, top
WOOD = ["#4a4352", "#6e6679", "#968fa3"]                         # frost-silvered bow wood
LEATHER = ["#1c1a20", "#2e2934", "#4a4152"]
STRING = "#e6f2f6"
QUIVER = ["#23283a", "#353d52", "#4d5871", "#6c7a96"]            # frost-dulled blue-grey leather
STITCH = "#8b98b3"
FLETCH = ["#9fb6c4", "#e6f2f6"]                                  # white goose fletching, shade | lit
EYES = {False: ["#4fb8ee", "#d2f6ff"], True: ["#c8f2ff", "#ffffff"]}

_FACE = {(0, 0, -1): "north", (0, 0, 1): "south", (1, 0, 0): "west", (-1, 0, 0): "east",
         (0, 1, 0): "up", (0, -1, 0): "down"}
SHIN_FROST = (3, 4, 2, 4)          # rime crust height on the shins, texels per column


def _cl(t: int, lo: int = 0, hi: int = 4) -> int:
    return min(max(t, lo), hi)


class Px:
    """One texel of a face: face name, column i / row j (j = 0 at the top of side faces, at the
    front of up/down faces), face size w x h in texels, the model point and whether it is lit."""
    __slots__ = ("face", "i", "j", "w", "h", "p", "lit", "inner")

    def __init__(self, face, i, j, w, h, p, lit, inner):
        self.face, self.i, self.j, self.w, self.h, self.p, self.lit, self.inner = face, i, j, w, h, p, lit, inner


def _cloth(t: Px, raid: bool, *, hem=None, seed: int = 0, base: int | None = None, folds: int = 6,
           top_band: int = 2, frost_rows: int = 0):
    """Layered rag cloth: lit top band, a fold line every ``folds`` texels (highlight then shadow),
    darker towards the hem, a ragged hem whose longest drips end in a rimed tip."""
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
    if folds:
        k = (t.i + seed) % folds
        start = top_band + 1 + ((t.i + seed) // folds * 5 + seed) % 4    # staggered fold starts
        if t.j >= start and k == 0:
            tone -= 1
        elif t.j >= start + 1 and k == 1 and (t.lit or t.face == "south"):
            tone += 1
    if hem:
        cut = hem[(t.i + seed) % len(hem)]
        bottom = t.h - cut
        if t.j >= bottom:
            return None
        if t.j == bottom - 1:
            if cut == max(hem):
                return _c(ICE[3] if raid else RAG_FROST[1])     # the longest drip is rimed
            tone -= 1
        elif t.j == bottom - 2:
            tone -= 1
    if frost_rows and t.j >= t.h - frost_rows - (t.i * 3 + seed) % 3:
        return _c(ICE[3] if raid else RAG_FROST[1 if t.lit else 0]) if not raid else _c(RAID_CLOTH[4 if t.lit else 3])
    return _c(pal[_cl(tone)])


def _limb_bone(t: Px, kind: str, part: str):
    """A 2x2 bone segment: lit leading column, shaded far column, a joint knob at each end with a
    shadow line under it, rime on the upper knob; the forearm ends in a knuckled hand; the shins
    carry a frost crust climbing from the feet."""
    if t.face == "up":
        return _c(RIME[1] if kind != "bone_upper" else BONE[4])
    if t.face == "down":
        if part == "leg" and kind == "shin":
            return _c(ICE[3])
        return _c(BONE[2])
    tone = 3 if t.lit else 2
    if t.i == 0:
        tone += 1 if t.lit else 0
    elif t.i == t.w - 1:
        tone -= 1
    if t.j < 2:                       # upper knob
        tone += 1
    elif t.j == 2:
        tone -= 1
    if kind == "shin":
        crust = SHIN_FROST[t.i % 4] - (0 if t.lit else 1)
        if t.j >= t.h - 1:
            return _c(ICE[3] if t.lit else ICE[2])
        if t.j >= t.h - crust:
            return _c(RIME[1] if t.j == t.h - crust else RIME[0])
    elif kind == "bone_lower" and part == "arm":
        if t.j >= t.h - 2:            # the bony hand: knuckle row and fingers
            return _c(BONE[3] if (t.j == t.h - 2 and t.i % 2 == 0) else BONE[1])
        if t.j == t.h - 3:
            return _c(BONE[1])        # wrist
    elif t.j >= t.h - 2:              # lower knob
        tone += 1
    elif t.j == t.h - 3:
        tone -= 1
    if t.j == 0 and t.lit and kind in ("bone_lower", "shin"):
        return _c(RIME[1])            # rime on the elbow / knee knob
    return _c(BONE[_cl(tone)])


def _skull(t: Px, raid: bool):
    """Cranium: forehead, nose bridge between the brow ridges, oval sockets with calm glowing slits,
    the nasal cavity, the upper tooth row; the palate under it is dark."""
    i, j = t.i, t.j
    if t.face == "north":                       # 16 x 12 texels, i = 0 at -X
        e = i if i < 8 else 15 - i              # mirror: e = distance from the outer edge
        if j < 4:                               # forehead, shadowed by the hood brim
            return _c((BONE[1], BONE[1], BONE[2], BONE[3])[j])
        if j < 6:
            return _c(BONE[3] if e == 7 else BONE[2])
        if j < 10:                              # socket rows
            if 1 <= e <= 5:
                corner = e in (1, 5) and j in (6, 9)
                if corner:
                    return _c(BONE[1])
                if j == 8 and 2 <= e <= 4:      # the slit: brightest at its centre
                    return (_c(EYES[raid][1 if e == 3 else 0]), True)
                if j == 7:
                    return _c(HOLLOW)           # heavy dark lid
                return _c(SOCKET)
            if e == 7 and j >= 8:
                return _c(HOLLOW)               # nasal cavity
            if e == 6 and j == 9:
                return _c(BONE[1])
            return _c(BONE[3] if e >= 6 else BONE[2])
        if j == 10:
            return _c(HOLLOW if e == 7 else BONE[1] if e == 6 else BONE[2])
        # upper teeth (row 11): three teeth with dark gaps
        return _c(BONE[1] if e in (2, 5) else BONE[4])
    if t.face == "down":                        # palate, front at j 0
        if j == 0:
            return _c(BONE[3])
        return _c(HOLLOW if j < 6 else BONE[1])
    if t.face == "up":
        return _c(BONE[3])
    return _c(BONE[2] if t.j < t.h - 1 else BONE[1])


def _feature(t: Px, kind: str):
    """Brow ridges and cheekbones: lit top edge, shadow under the overhang, rime on the brows."""
    if t.face == "up":
        return _c(RIME[1] if kind == "brow" else BONE[4])
    if t.face == "down":
        return _c(BONE[0] if kind == "brow" else BONE[1])
    if t.face == "north":
        if t.j == 0:
            return _c(RIME[0] if kind == "brow" and t.i % 3 == 1 else BONE[4])
        return _c(BONE[2] if kind == "brow" else BONE[3])
    return _c(BONE[2])


def _jaw_px(t: Px):
    """Jaw: lower tooth row with dark gaps, a lit chin, shaded underside; dark inside the mouth."""
    if t.face == "up":
        return _c(HOLLOW)
    if t.face == "down":
        return _c(BONE[1])
    if t.face == "north":                        # 14 x 4
        e = t.i if t.i < 7 else 13 - t.i
        if t.j == 0:
            if e >= 3:
                return _c(BONE[1] if e == 4 else BONE[4])
            return _c(BONE[2])
        if t.j == 3:
            return _c(BONE[1])
        return _c(BONE[4] if e == 6 and t.j == 1 else BONE[3] if e >= 1 else BONE[2])
    return _c(BONE[2] if t.j < t.h - 1 else BONE[1])


def _ribs(t: Px):
    """Ribcage (seen through the robe's V neck): collar bones, the sternum, rib bars over dark gaps."""
    if t.face != "north":
        return _c(BONE[1])
    c = abs(t.i - 7.5)
    if t.j < 2:
        return _c(BONE[3] if t.j == 0 else BONE[2])
    if c < 1:
        return _c(BONE[4] if t.i == 7 else BONE[3])
    if t.j % 3 == 2:
        return _c(BONE[3] if c < 4 else BONE[2])
    return _c(HOLLOW)


V_NECK = (3, 3, 3, 3, 3, 2, 2, 2, 2, 2, 1, 1, 1)   # half width of the robe opening per texel row
V_MANTLE = (3, 3, 3, 3, 2, 2, 2, 1, 1)            # ... of the mantle opening over it


def _robe(t: Px, raid: bool):
    """Robe over the ribcage: V neck showing the ribs with lit lapel edges, folds, a dark belt with a
    bone toggle, a ragged hem."""
    pal = RAID_CLOTH[1:] if raid else RAG
    if t.face == "north":                       # 16 x 24
        c = abs(t.i - 7.5)
        if t.j < len(V_NECK):
            half = V_NECK[t.j]
            if c < half:
                return None
            if half <= c < half + 1:
                return _c(pal[4] if t.j < 9 else pal[3])     # lapel edge
        if t.j in (13, 14) and c < 1:            # the ice gem where the robe closes (as on the vanilla stray)
            return (_c(ICE[4] if (t.j == 13 and t.i == 7) else ICE[3] if t.j == 13 else ICE[2]), t.j == 13)
        if t.j in (18, 19):                     # belt with a bone toggle
            if c < 1:
                return _c(BONE[4] if t.j == 18 else BONE[2])
            return _c(pal[0] if t.j == 19 else pal[1])
        if t.j == 20:
            return _c(pal[1])
    if t.face == "up":
        return _c(pal[2])
    return _cloth(t, raid, hem=HEM_ROBE, seed=3, top_band=0)


def _mantle(t: Px, raid: bool):
    """Shoulder mantle: lit top with a rime edge, short ragged hem, an ice clasp at the throat."""
    pal = RAID_CLOTH[1:] if raid else RAG
    if t.face == "up":
        if t.i < 3 or t.i >= t.w - 3:            # rime settled on the shoulders
            return _c(RAG_FROST[1] if not raid else ICE[3]) if (t.i in (0, t.w - 1) or t.j in (0, t.h - 1)) else _c(RAG_FROST[0] if not raid else RAID_CLOTH[4])
        return _c(pal[4] if t.j == 0 else pal[3])
    if t.face == "north":
        c = abs(t.i - 9.5)
        half = V_MANTLE[min(t.j, len(V_MANTLE) - 1)]
        if c < half:
            return None
        if half <= c < half + 1:
            return _c(pal[4])
    return _cloth(t, raid, hem=HEM_SHORT, seed=5 if t.face == "south" else 1, top_band=2, folds=5)


def _hood(t: Px, raid: bool, kind: str, front: bool = False):
    """Hood cloth: lit top, a light rim round the face opening, folds sweeping diagonally from the
    top-front down to the back on the sides, dark inside and under the brim."""
    pal = RAID_CLOTH[1:] if raid else RAG
    if t.inner:
        return _c(pal[0])
    if kind == "peak":
        if t.face == "up":
            return _c(pal[3])
        return _cloth(t, raid, seed=4, top_band=1, folds=4)
    if kind == "brim":
        if t.face == "down":
            return _c(pal[0])
        if t.face == "up":
            return _c(pal[4])
        if t.face == "north":
            return _c(pal[4] if t.j == 0 else pal[1] if t.j == t.h - 1 else pal[3])
        return _c(pal[2])
    if t.face == "up":
        return _c(pal[4] if t.j < 2 else pal[3])
    if t.face == "down":
        return _c(pal[0])
    if t.face == "north":
        return _c(pal[4] if t.j < 2 else pal[3])
    if t.face in ("west", "east"):
        if front:
            return _c(pal[4] if t.j < t.h - 2 else pal[3])
        back = t.i if t.face == "west" else t.w - 1 - t.i      # texels from the front edge
        tone = 3 if t.j < 2 else 2
        if t.j >= t.h - 2:
            tone = 1
        elif (back - t.j // 2) % 7 == 0 and back > 1:
            tone -= 1
        elif (back - t.j // 2) % 7 == 1 and back > 2:
            tone += 1
        return _c(pal[_cl(tone)])
    return _cloth(t, raid, seed=2, top_band=2, folds=7)


def _ice(t: Px, glow: bool = False):
    """Crisp ice: light top edge, a clean highlight streak down the lit leading edge, cyan core on
    the lit faces, darker blue shade on the far faces and the base."""
    if t.face == "up":
        return (_c(ICE[4]), glow)
    if t.face == "down":
        return _c(ICE[1])
    if t.j == 0:
        return (_c(ICE[4] if t.lit else ICE[3]), glow)
    if t.j >= t.h - 2 and t.h > 4:
        return _c(ICE[1] if t.lit else ICE[0])
    if t.lit and t.i == 0:
        return (_c(ICE[4]), glow)
    return (_c(ICE[2] if t.lit else ICE[1]), glow and t.lit)


def _quiver_px(t: Px):
    """Leather tube: light rim, an ice-blue band below it, stitched seam down the back, dark cap."""
    r, R, c, lit = t.j // 2, t.h // 2, t.i // 2, t.face in ("south", "west")
    if t.face in ("up", "down"):
        return _c(QUIVER[0])
    if r == 0:
        return _c(QUIVER[3] if lit else QUIVER[2])
    if r == 2:
        return _c(ICE[2] if lit else ICE[1])
    if r == R - 2:
        return _c(QUIVER[3] if lit else QUIVER[2])
    if r == R - 1:
        return _c(QUIVER[0])
    if t.face == "south" and t.i in (2, 3) and t.j % 3 == 0:
        return _c(STITCH)
    return _c((QUIVER[2] if lit else QUIVER[1]) if t.i % 6 else QUIVER[1])


def _arrow(t: Px):
    """Ice arrow standing out of the quiver: glowing white-cyan point, cyan head, white fletching."""
    r = t.j // 2
    lit = t.face in ("south", "west", "north")
    if t.face == "up":
        return (_c(ICE[4]), True)
    if t.face == "down":
        return None
    if r == 0:
        return (_c(ICE[4] if t.i == 0 else ICE[3]), True)
    if r == 1:
        return (_c(ICE[3] if lit else ICE[2]), True)
    return _c(FLETCH[1] if (lit and t.i == 0) else FLETCH[0])


def _rag_tail(t: Px, raid: bool, name: str):
    hem = {"hood_tail": HEM_SHORT, "cloak_tail_left": HEM_LONG, "cloak_tail_right": HEM_LONG}[name]
    seed = {"hood_tail": 4, "cloak_tail_left": 0, "cloak_tail_right": 7}[name]
    if t.face == "up":
        return _c((RAID_CLOTH[1:] if raid else RAG)[3])
    return _cloth(t, raid, hem=hem, seed=seed, top_band=1, folds=4)


def _breath_px(t: Px):
    """Frost breath puff: near-white mist, a pale-cyan underside."""
    if t.face == "up":
        return _c(ICE[4])
    if t.face == "down":
        return _c(ICE[3])
    return _c(ICE[4] if t.j < 2 else RIME[1] if t.i % 3 else RIME[0])


def _bow(t: Px, bone: str, size):
    r = t.j // 2
    if bone.startswith("bow_string"):
        return _c(STRING)
    if bone == "bow":                                        # leather-wrapped grip, raised band
        if t.face == "down":
            return _c(LEATHER[0])
        if t.face == "up":
            return _c(LEATHER[2])
        return _c(LEATHER[2] if t.face in ("north", "south") and r == 0 else LEATHER[1] if t.j % 2 else LEATHER[0])
    az = abs(t.p[2])
    if bone.endswith("_tip") and (az >= 7 or tuple(size) == (1, 1, 1)):
        return _ice(Px(t.face, t.i, t.j, t.w, 2, t.p, t.face in ("north", "east", "west"), False))
    if t.face == "up":
        return _c(WOOD[2])                                   # belly towards the string, lit
    if t.face in ("down", "north", "south"):
        return _c(WOOD[0])
    if bone.endswith("_tip") and az < 6.6:
        return _c(WOOD[0])                                   # joint between the limb segments
    return _c(WOOD[1] if t.j % 2 == 0 else WOOD[2] if t.i % 4 == 0 else WOOD[1])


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
            elif kind in ("brow", "cheek"):
                out = _feature(t, kind)
            elif kind == "jaw":
                out = _jaw_px(t)
            elif kind == "ribs":
                out = _ribs(t)
            elif kind == "robe":
                out = _robe(t, raid)
            elif kind == "mantle":
                out = _mantle(t, raid)
            elif kind == "cloak":
                out = _cloth(t, raid, seed=1, top_band=0, folds=5) if face != "up" else _c((RAID_CLOTH[1:] if raid else RAG)[2])
            elif kind in ("hood", "brim", "peak"):
                out = _hood(t, raid, kind, front=point[2] - cube["origin"][2] < 0.5)
            elif kind == "sleeve":
                out = _cloth(t, raid, hem=HEM_SHORT, seed=2 if part else 0, top_band=2, folds=4)
            elif kind == "cuff":
                out = _cloth(t, raid, hem=HEM_SHORT, seed=6, top_band=1, folds=3)
            elif kind == "legrag":
                out = _cloth(t, raid, hem=HEM_LONG, seed=3 if point[0] > 0 else 8, top_band=0, folds=4, frost_rows=0)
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
            elif kind == "bow":
                out = _bow(t, name, cube["size"])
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
    "summary": "Ein uralter, einsamer Frostbogenschütze der Eiswüste: das bekannte Streuner-Skelett im zerlumpten Kapuzenmantel, kalt, geduldig und tödlich ruhig. Die Krone aus fünf Eiskristallen zeichnet ihn als Frostkönig der Toten, auf dem Rücken trägt er einen Köcher voller Eispfeile, Kapuzenzipfel und Mantelfetzen flattern im eisigen Wind, sein Atem gefriert zu Frostwölkchen, der Kiefer klappert in der Kälte und Reif kriecht ihm von den Füssen hoch. Er zieht den Bogen langsam und präzise, hält das Ziel eisern und reisst ihn zur Eissalve in den Himmel.",
    "abilities": ["Eisbogen-Schuss mit Verlangsamung", "Aufgeladene Eissalve", "Leuchtende Eiskrone"],
    "sounds": ["frost_stray/ambient", "frost_stray/hurt", "frost_stray/death", "frost_stray/volley"],
    "triggers": ["volley"],
    "density": 2, "bones": bones, "clips": clips, "scale": 1.0, "bounds": (2, 3),
    "materials": [("*", _material(False))],
    "texture_variants": {"_raid": [("*", _material(True))]},
}
