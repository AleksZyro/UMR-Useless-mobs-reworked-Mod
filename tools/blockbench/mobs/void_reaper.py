"""Void Reaper: a silent harvester of souls from the Void (MIDDLE WAY: Minecraft proportions, visibly
reworked; personality pass kept).

Hitbox 0.70 x 2.00. Keeps the entity's clip contract: idle, float_walk, cleave, rift_cast,
death_mark, snare, siphon, shadow_step, hurt, death (VoidReaperEntity, VoidReaperRenderer).

Character: elegant, ominous, unhurried. It floats, it never runs, and the Void leaks from it.
Build (faces -Z, model left = +X), vanilla skeleton/illager proportions with shaped parts:
* a shaped Minecraft skull (``skull``: cranium, brow ridge, two cheekbones; hinged ``jaw``) set
  back in a DEEP hood (open shell, a brim that overhangs and dips to a point over the face, two
  cheek flaps, a drape over the shoulders) - the skull sits in shadow, the crimson eyes glow;
* the hood's peak (three tapering steps) rises from the crown and leans back;
* skeleton arms split at the elbow (``arm_*`` upper arm in a sleeve, ``forearm_*`` with a bell
  cuff, bony wrist) and bony fists (``hand_*``) that close round the snath;
* the robe in separate pieces: shoulder mantle with a glowing clasp, torso, crimson sash, a flared
  skirt, two front panels and a back panel that swing on their own, three tatters; below it the
  robe trails off into void smoke (``void_wisp``) instead of legs;
* signature: three soul wisps circling the reaper (``soul_orb_0..2``): a bright core inside a
  translucent glow shell with a small flame tip (the shell and tip live only in the glowmask);
* the scythe: snath with a pommel, two raised crimson grip wraps and an iron collar; the blade is
  a crescent with a thick spine that sweeps down to a hooked point, and a back spur; glowing edge.
  The two-handed cleave was solved with forward kinematics on the arm bones; the forearms and
  hands stay straight (rotation 0) during the grip, so the solved grip is unchanged.
Clips state full poses (``clips_absolute``); the build subtracts the rest rotation.

Texture: density 2 (two texels per model pixel), calm pixel art with a few tones per material:
violet cloth with deliberate vertical folds (lit edge + two-texel shadow), light from above,
crimson trims; bone in five tones; the cloth darkens into the void towards the hems with sparse
glowing End specks and a faint glowing hem line.
"""
from __future__ import annotations

import math as _m

from surface import hexc as _c, texels as _texels
from umr_mob import Bone, clip, cycle, kf, wave

DEN = 2                 # texels per model pixel
SLEEVE_INFLATE = 0.25

TAGS: dict = {}


def K(kind: str, x: float, y: float, z: float, sx: float, sy: float, sz: float, part: str = "", inflate: float = 0) -> tuple:
    return ((x, y, z), (sx, sy, sz), inflate, kind, part)


def _key(bone: str, origin, size, inflate) -> tuple:
    return bone, tuple(round(v, 3) for v in origin), tuple(round(v, 3) for v in size), round(inflate or 0, 3)


# ---------------------------------------------------------------------------------------- rest pose
# Right arm a little forward and out; the scythe's rest rotation (solved with forward kinematics)
# stands the snath upright with the blade pointing out to the right and forward. The left forearm
# hangs with a relaxed bend; it is straightened for the two-handed grip in the cleave.
REST = {
    "arm_right": (-30, 0, 10),
    "arm_left": (-4, 0, -4),
    "forearm_left": (-14, 0, 0),
    "scythe": (47.6, 48.2, 27.8),
}
PK = -40                # rest lean of the hood peak (leans back)
GRIP = 8                # the left fist holds the snath 8 px above the right fist in the cleave
FIST = 13               # the fist point on the arm (1 px above the arm's lower end at y 12)

# Two-handed reaping sweep (absolute poses). Solved with forward kinematics on the built geo: for
# each key the shaft direction and body twist are set, the right fist is placed 9 px from its shoulder
# so that the upper grip (8 px further up the snath) lies exactly 9 px from the left shoulder, the arm
# rotations point the arms at the fists and the scythe rotation turns the snath along the shaft with
# the blade forward of it. Keys every 0.02 s through the swing keep both fists on the snath (Euler
# interpolation between far-apart keys would let the grip slip). Grab (0.16): the left hand takes
# the upright snath in front; wind-up (0.30-0.38): torso turned to
# the left, the snath raised out to the left in front of the chest; hit (0.50): the snath level across
# the front at chest height, blade forward; follow (0.62): torso turned right, the snath points ahead
# and the blade sweeps out to the right; recover (0.76): still two-handed, the snath brought upright
# in front before the left hand lets go.
CLEAVE_PATH = {
    0.16: {"body": [-3.0, -15.0, 0.0], "arm_right": [-39.0, -6.0, 0.0], "scythe": [38.9, -6.4, 17.4], "arm_left": [-94.0, 51.2, 0.0]},
    0.23: {"body": [-4.5, -25.0, 0.0], "arm_right": [-53.0, 8.0, 0.0], "scythe": [42.1, -38.6, 15.1], "arm_left": [-95.5, 43.3, 0.0]},
    0.3: {"body": [-6.0, -35.0, 0.0], "arm_right": [-70.0, 17.0, 0.0], "scythe": [46.2, -64.0, 11.7], "arm_left": [-95.1, 39.4, 0.0]},
    0.38: {"body": [-6.0, -39.0, 0.0], "arm_right": [-73.0, 15.0, 0.0], "scythe": [53.2, -63.9, 7.3], "arm_left": [-98.0, 37.3, 0.0]},
    0.4: {"body": [-4.0, -31.2, 0.0], "arm_right": [-76.0, 14.0, 0.0], "scythe": [54.2, -67.5, 10.5], "arm_left": [-96.9, 33.5, 0.0]},
    0.42: {"body": [-2.0, -23.3, 0.0], "arm_right": [-77.0, 13.0, 0.0], "scythe": [49.2, -71.1, 19.2], "arm_left": [-93.7, 30.1, 0.0]},
    0.44: {"body": [0.0, -15.5, 0.0], "arm_right": [-76.0, 12.0, 0.0], "scythe": [35.8, -73.4, 35.8], "arm_left": [-88.4, 27.3, 0.0]},
    0.46: {"body": [2.0, -7.7, 0.0], "arm_right": [-73.0, 10.0, 0.0], "scythe": [16.9, -72.7, 58.8], "arm_left": [-81.2, 24.1, 0.0]},
    0.48: {"body": [4.0, 0.2, 0.0], "arm_right": [-69.0, 4.0, 0.0], "scythe": [6.1, -69.0, 77.6], "arm_left": [-73.1, 17.7, 0.0]},
    0.5: {"body": [6.0, 8.0, 0.0], "arm_right": [-67.0, -5.0, 0.0], "scythe": [5.0, -67.0, 90.0], "arm_left": [-67.2, 8.8, 0.0]},
    0.52: {"body": [6.7, 12.5, 0.0], "arm_right": [-64.0, -36.0, 0.0], "scythe": [45.2, -64.8, 91.7], "arm_left": [-64.2, -18.0, 0.0]},
    0.54: {"body": [7.3, 17.0, 0.0], "arm_right": [-63.0, -64.0, 0.0], "scythe": [87.8, -65.3, 90.2], "arm_left": [-61.5, -33.7, 0.0]},
    0.56: {"body": [8.0, 21.5, 0.0], "arm_right": [-62.0, -77.0, 0.0], "scythe": [119.0, -65.2, 86.3], "arm_left": [-59.0, -30.4, 0.0]},
    0.58: {"body": [8.7, 26.0, 0.0], "arm_right": [-62.0, -84.0, 0.0], "scythe": [144.2, -64.9, 82.1], "arm_left": [-57.7, -20.4, 0.0]},
    0.6: {"body": [9.3, 30.5, 0.0], "arm_right": [-64.0, -87.0, 0.0], "scythe": [163.1, -66.0, 78.6], "arm_left": [-59.1, -9.9, 0.0]},
    0.62: {"body": [10.0, 35.0, 0.0], "arm_right": [-65.0, -89.0, 0.0], "scythe": [177.0, -65.9, 76.8], "arm_left": [-59.8, -0.6, 0.0]},
    0.655: {"body": [8.5, 28.8, 0.0], "arm_right": [-57.0, -83.0, 0.0], "scythe": [143.3, -51.0, 108.0], "arm_left": [-69.2, 3.2, 0.0]},
    0.69: {"body": [7.0, 22.5, 0.0], "arm_right": [-46.0, -67.0, 0.0], "scythe": [124.1, -18.0, 118.9], "arm_left": [-80.7, 14.1, 0.0]},
    0.725: {"body": [5.5, 16.2, 0.0], "arm_right": [-40.0, -44.0, 0.0], "scythe": [108.6, 18.5, 111.5], "arm_left": [-91.0, 31.1, 0.0]},
    0.76: {"body": [4.0, 10.0, 0.0], "arm_right": [-38.0, -28.0, 0.0], "scythe": [84.0, 41.5, 82.5], "arm_left": [-95.0, 47.4, 0.0]},
}


ORB_N = 3               # soul wisps circling the reaper (signature)
ORB_Y = 17              # orbit height (model px)
ORB_R = 10              # orbit radius


def _arm(side: int) -> list[Bone]:
    """Upper arm (bone in a sleeve) + forearm (bony wrist in a bell cuff) + bony fist. side +1 = left."""
    s = "left" if side > 0 else "right"
    x = 5 * side
    lo = min(x - 1, x + 1)
    rest_fore = REST.get(f"forearm_{s}", (0, 0, 0))
    return [
        Bone(f"arm_{s}", "body", (x, 22, 0), rotation=REST[f"arm_{s}"], cubes=[
            K("bone", lo, 18, -1, 2, 6, 2),
            K("sleeve", x - 2, 18, -2, 4, 6, 4, inflate=SLEEVE_INFLATE)]),
        Bone(f"forearm_{s}", f"arm_{s}", (x, 18, 0), rotation=rest_fore, cubes=[
            K("wrist", lo, 13, -1, 2, 5, 2),
            K("cuff", x - 2.5, 14.5, -2.5, 5, 4, 5)]),
        # the right fist is carried by the scythe bone (same pivot), so it closes square round the
        # snath at any scythe angle; the hand bone stays as the joint
        Bone(f"hand_{s}", f"forearm_{s}", (x, FIST, 0), cubes=[
            K("hand", x - 1.5, 11.5, -1.5, 3, 3, 3)] if side > 0 else []),
    ]


def bones() -> list[Bone]:
    out = [
        Bone("root", None, (0, 0, 0)),
        # the body pivots at the waist and carries no cloth itself: the robe is its own bone so the
        # death can collapse it empty while head and arms fall
        Bone("body", "root", (0, 14, 0)),
        # robe (pivot at the hem, so a scale collapses it downwards onto the ground): torso, a
        # shoulder mantle with a clasp, a crimson sash with a hanging knot
        Bone("robe", "body", (0, 5, 0), cubes=[
            K("robe", -4, 12, -3, 8, 12, 6),
            K("mantle", -5, 20, -3.75, 10, 4, 7.5),
            K("clasp", -1, 20.5, -4.5, 2, 2, 1),
            K("sash", -4.5, 12, -3.5, 9, 1.5, 7),
            K("sash_end", 4.25, 8, -1.5, 1, 4, 1)]),
        # the flared skirt hangs from the waist and drifts
        Bone("robe_skirt", "robe", (0, 12, 0), cubes=[K("skirt", -4.5, 5, -3.5, 9, 7, 7)]),
        # separate front panels (parted in the middle) and a back panel that swing on their own
        Bone("panel_left", "robe_skirt", (2.25, 12, -4), cubes=[K("panel", 0.25, 2.5, -4.25, 4, 9.5, 1)]),
        Bone("panel_right", "robe_skirt", (-2.25, 12, -4), cubes=[K("panel", -4.25, 2.5, -4.25, 4, 9.5, 1)]),
        Bone("panel_back", "robe_skirt", (0, 12, 4), cubes=[K("panel_back", -2.5, 2, 3.25, 5, 10, 1)]),
        # the void smoke the robe trails off into instead of legs (three tapering puffs)
        Bone("void_wisp", "robe_skirt", (0, 5, 0), cubes=[
            K("smoke", -3, 2, -2, 6, 3, 4), K("smoke", -2, 0, -1.5, 4, 2, 3), K("smoke", -1, -1.5, -1, 2, 1.5, 2)]),
        # three ragged cloth tatters below the hem
        Bone("tatter_front", "robe_skirt", (0, 5, -3), cubes=[K("tatter", -1, 0.5, -3.4, 2, 5, 1)]),
        Bone("tatter_back", "robe_skirt", (3, 5, 3), cubes=[K("tatter", 2.5, 0, 2.4, 1.5, 5.5, 1)]),
        Bone("tatter_side", "robe_skirt", (-4, 5, 0), cubes=[K("tatter", -5, 0.5, -1, 1, 5, 2)]),
        # the hood: an open shell round the skull, a brim that overhangs and dips to a point over the
        # face, two cheek flaps and a drape over the shoulders; the skull sits back in its shadow
        Bone("head", "body", (0, 24, 0), cubes=[
            K("hood", -4.5, 23.5, -4.5, 9, 9, 9),
            K("brim", -5, 31, -6.5, 10, 2, 2),
            K("brimtip", -3, 30.5, -7.5, 6, 2, 1),
            K("brimtip", -1, 30, -8.25, 2, 1.5, 1),
            K("cheek", -5, 23, -6.5, 1, 8, 2),
            K("cheek", 4, 23, -6.5, 1, 8, 2),
            K("drape", -4, 21, 4.25, 8, 4, 1)]),
        # the shaped skull: cranium, brow ridge, cheekbones; its own bone so it can drop out of the
        # empty hood in the death
        Bone("skull", "head", (0, 24, 0), cubes=[
            K("cranium", -3.5, 25.5, -3.5, 7, 6.5, 7),
            K("brow", -3.5, 29.5, -4.5, 7, 1.5, 1),
            K("cheekbone", -3.5, 26, -4.25, 2, 1.5, 1),
            K("cheekbone", 1.5, 26, -4.25, 2, 1.5, 1)]),
        # hinged jaw: the hinge sits at the back, positive X drops the chin open
        Bone("jaw", "skull", (0, 26, 1.5), cubes=[K("jaw", -3, 24, -3.5, 6, 2, 5)]),
        # the hood's peak rises from the back of the crown in three tapering steps and leans back
        Bone("hood_peak", "head", (0, 32.5, 2.5), rotation=(PK, 0, 0), cubes=[
            K("peak", -3, 32.5, -0.5, 6, 2, 5), K("peak", -2, 34.5, 0.5, 4, 2, 3), K("peak", -1, 36.5, 1.25, 2, 1.5, 1.5)]),
        *_arm(1),
        *_arm(-1),
        # the scythe, pivot in the right fist; authored along +Y (snath) with the blade along -Z
        Bone("scythe", "hand_right", (-5, FIST, 0), rotation=REST["scythe"], cubes=[
            K("snath", -6, 2, -1, 2, 34, 2),
            K("grip_hand", -6.5, 11.5, -1.5, 3, 3, 3),
            K("pommel", -6.5, 0.5, -1.5, 3, 1.5, 3),
            K("wrap", -6.25, 9.5, -1.25, 2.5, 6.5, 2.5),
            K("wrap", -6.25, 18.5, -1.25, 2.5, 5, 2.5),
            K("collar", -6.5, 31, -1.5, 3, 2.5, 3),
            K("finial", -5.5, 36, -0.5, 1, 1.5, 1)]),
        # crescent blade: thick spine, sweeping down to a hooked point; a spur behind the collar
        Bone("scythe_blade", "scythe", (-5, 34, 0), cubes=[
            K("blade", -5.5, 31.5, -3, 1, 4, 2),
            K("blade", -5.5, 32, -7, 1, 4, 4),
            K("blade", -5.5, 31, -10.5, 1, 4.5, 3.5),
            K("blade", -5.5, 29.5, -13.5, 1, 4.5, 3),
            K("blade", -5.5, 27.5, -15.5, 1, 4, 2),
            K("blade", -5.5, 25.5, -16.5, 1, 3, 1),
            K("blade", -5.5, 24, -17.5, 1, 2.5, 1),
            K("spine", -6, 35.5, -9, 2, 1, 6.5),
            K("spur", -5.5, 32.5, 1.5, 1, 1.5, 2),
            K("spur", -5.5, 31, 2.5, 1, 1.5, 1)]),
    ]
    # soul wisps: a bright core in a translucent glow shell with a flame tip; every clip moves them
    # round the reaper with position keys (periodic, so loops close without a rotation seam)
    out += [Bone(f"soul_orb_{k}", "root", (0, ORB_Y, 0), cubes=[
        K("orb_core", -0.75, ORB_Y - 0.75, -0.75, 1.5, 1.5, 1.5),
        K("orb_halo", -1.5, ORB_Y - 1.5, -1.5, 3, 3, 3),
        K("orb_tip", -0.5, ORB_Y + 1.5, -0.5, 1, 1.5, 1)]) for k in range(ORB_N)]
    TAGS.clear()
    for b in out:
        for c in b.cubes:
            TAGS[_key(b.name, c[0], c[1], c[2])] = (c[3], c[4])
    return [Bone(b.name, b.parent, b.pivot, b.rotation, [(c[0], c[1], c[2]) if c[2] else (c[0], c[1]) for c in b.cubes])
            for b in out]


# ---------------------------------------------------------------------------------------- clips
def clips() -> dict:
    ar, al, sc = list(REST["arm_right"]), list(REST["arm_left"]), list(REST["scythe"])
    fl = list(REST["forearm_left"])
    Z = [0, 0, 0]
    ONE = [1, 1, 1]

    def add(a, d):
        return [a[i] + d[i] for i in range(3)]

    def keyed(points: dict) -> dict:
        return {"rotation": kf(points)}

    def float_bob(length: float, amount: float, reps: int = 1) -> dict:
        return {"position": cycle(length, 8 * reps, lambda ph: [0, amount * wave((ph * reps) % 1.0), 0])}

    def orbit(ph: float, k: int, turns: float, r: float = ORB_R, lift: float = 0.0) -> list:
        """Orb k on the ring at clip phase ph: whole turns per clip keep loops and actions closed."""
        a = 2 * _m.pi * (turns * ph + k / ORB_N)
        bob = 1.2 * _m.sin(2 * _m.pi * (2 * ph + k / ORB_N))
        return [round(r * _m.cos(a), 3), round(lift + bob, 3), round(r * _m.sin(a), 3)]

    def orbs(length: float, turns: int, steps: int = 24, r: float = ORB_R) -> dict:
        return {f"soul_orb_{k}": {"position": cycle(length, steps, lambda ph, k=k: orbit(ph, k, turns, r))}
                for k in range(ORB_N)}

    def drift(length: float, reps: int, lean: float = 0.0, amp: float = 1.0) -> dict:
        """Cloth that drifts behind the motion: skirt, smoke tail and tatters, each a beat later."""
        def track(base, a, z, lag, r=reps):
            return {"rotation": cycle(length, 8 * r, lambda ph: [base + a * amp * wave((ph * r) % 1.0, -lag),
                                                                  0, z * amp * wave(ph, -lag)])}
        return {"robe_skirt": track(lean * 0.5, 2.0, 1.5, 0.12),
                "void_wisp": track(lean * 1.2, 5.0, 4.0, 0.25),
                "tatter_front": track(lean * 1.6, 7.0, 3.0, 0.3),
                "tatter_back": track(lean * 1.4, 8.0, -3.0, 0.4),
                "tatter_side": track(lean * 1.0, 6.0, 5.0, 0.35),
                "panel_left": track(lean * 0.9, 3.5, 2.0, 0.2),
                "panel_right": track(lean * 0.9, 3.5, -2.0, 0.27),
                "panel_back": track(lean * 1.3, -4.0, 2.5, 0.22)}

    def cloth_keys(points: dict) -> dict:
        """Hand-keyed follow-through: points {t: [x, z]}; tail and tatters swing further and later."""
        end = max(points)
        out = {}
        for bone, k, lag in (("robe_skirt", 0.5, 0.0), ("void_wisp", 1.2, 0.04), ("tatter_front", 1.6, 0.06),
                             ("tatter_back", 1.5, 0.08), ("tatter_side", 1.3, 0.07),
                             ("panel_left", 0.9, 0.03), ("panel_right", 0.9, 0.05), ("panel_back", 1.1, 0.04)):
            keys = {}
            for t, v in points.items():
                tt = t if t in (0, end) else round(min(t + lag, end - 0.02), 3)
                keys[tt] = [round(v[0] * k, 2), 0, round(v[1] * k, 2)]
            out[bone] = keyed(keys)
        return out

    # ---- idle: an unhurried hover. The bob is slow and deep; the cloth, smoke and tatters drift a
    # beat behind it; the head turns slowly to look round under the hood; the souls circle.
    L = 4.0
    idle = {
        "root": float_bob(L, 1.3, 2),
        "body": {"rotation": cycle(L, 16, lambda ph: [1.5 * wave(2 * ph % 1.0, 0.2), 0, 0])},
        "head": {"rotation": cycle(L, 16, lambda ph: [3 + 2 * wave(ph, 0.4), 18 * wave(ph), 0])},
        "hood_peak": {"rotation": cycle(L, 16, lambda ph: [PK + 3 * wave(2 * ph % 1.0, 0.45), 0, -4 * wave(ph, 0.2)])},
        "arm_left": {"rotation": cycle(L, 16, lambda ph: [al[0] - 3 * wave(2 * ph % 1.0, 0.3), 0, al[2] - 3 * wave(2 * ph % 1.0)])},
        "forearm_left": {"rotation": cycle(L, 16, lambda ph: [fl[0] - 6 * wave(2 * ph % 1.0, 0.4), 0, 0])},
        "forearm_right": {"rotation": cycle(L, 16, lambda ph: [-2 * wave(2 * ph % 1.0, 0.4), 0, 0])},
        "jaw": {"rotation": cycle(L, 16, lambda ph: [2 + 2 * wave(2 * ph % 1.0, 0.1), 0, 0])},
        "arm_right": {"rotation": cycle(L, 16, lambda ph: [ar[0] + 1.5 * wave(2 * ph % 1.0, 0.3), ar[1], ar[2] + 1.5 * wave(2 * ph % 1.0)])},
        **drift(L, 2),
        **orbs(L, 1),
    }

    # ---- float_walk: it never runs. A slow glide, leaning in a little; arms barely move, the
    # head stays level (eyes on the target), the robe, smoke and tatters stream back behind it.
    W = 2.0
    walk = {
        "root": float_bob(W, 0.9),
        "body": {"rotation": cycle(W, 8, lambda ph: [7, 2 * wave(ph), 0])},
        "head": {"rotation": cycle(W, 8, lambda ph: [-6, -2 * wave(ph), 0])},
        "hood_peak": {"rotation": cycle(W, 8, lambda ph: [PK - 14 + 4 * wave(ph, 0.3), 0, 0])},
        "arm_left": {"rotation": cycle(W, 8, lambda ph: [al[0] + 8 + 5 * wave(ph), 0, al[2]])},
        "forearm_left": {"rotation": cycle(W, 8, lambda ph: [fl[0] - 8 - 6 * wave(ph, 0.15), 0, 0])},
        "arm_right": {"rotation": cycle(W, 8, lambda ph: [ar[0] - 2 * wave(ph), ar[1], ar[2]])},
        **drift(W, 1, lean=12, amp=1.3),
        **orbs(W, 1),
    }

    # ---- cleave: two-handed reaping sweep (forward kinematics poses); the robe trails the arc
    C = 0.9
    cleave = {}
    for name, rest in (("body", Z), ("arm_right", ar), ("arm_left", al), ("scythe", sc)):
        keys = {0: rest, C: rest}
        keys.update({t: list(pose[name]) for t, pose in CLEAVE_PATH.items()})
        cleave[name] = keyed(keys)
    cleave["forearm_left"] = keyed({0: fl, 0.1: [-30, 0, 0], 0.16: Z, 0.76: Z, 0.84: [-20, 0, 0], C: fl})
    cleave["head"] = keyed({0: Z, 0.3: [-4, -24, 0], 0.46: [4, 0, 0], 0.62: [6, 20, 0], C: Z})
    cleave["jaw"] = keyed({0: Z, 0.3: [4, 0, 0], 0.48: [16, 0, 0], 0.62: [6, 0, 0], C: Z})
    cleave["hood_peak"] = keyed({0: [PK, 0, 0], 0.3: [PK + 4, 0, 8], 0.5: [PK - 6, 0, -10], 0.66: [PK - 2, 0, 6], C: [PK, 0, 0]})
    cleave["root"] = {"position": kf({0: Z, 0.3: [0, 1.5, 0], 0.5: [0, -1, -1.5], C: Z})}
    cleave.update(cloth_keys({0: [0, 0], 0.3: [-4, 8], 0.5: [10, -10], 0.66: [6, -14], 0.8: [-3, 4], C: [0, 0]}))
    cleave.update(orbs(C, 1, r=ORB_R + 1))

    # ---- rift_cast: the evoker's spell pose with the left arm (raised out, weaving), the scythe
    # lifted forward in the right hand; the souls widen their ring
    R = 1.2
    rift = {
        "arm_left": keyed({0: al, 0.3: [-20, 0, -120], 0.6: [-10, 0, -130], 0.9: [-20, 0, -120], R: al}),
        "forearm_left": keyed({0: fl, 0.3: [-35, 0, 0], 0.6: [-10, 0, 0], 0.9: [-35, 0, 0], R: fl}),
        "jaw": keyed({0: Z, 0.3: [12, 0, 0], 0.6: [6, 0, 0], 0.9: [12, 0, 0], R: Z}),
        "arm_right": keyed({0: ar, 0.3: [-70, 0, 20], 0.9: [-75, 0, 22], R: ar}),
        "scythe": keyed({0: sc, 0.3: [70, 20, -10], 0.9: [75, 20, -10], R: sc}),
        "body": keyed({0: Z, 0.3: [-6, 0, 0], 0.9: [-6, 0, 0], R: Z}),
        "head": keyed({0: Z, 0.3: [-14, 0, 0], 0.9: [-16, 0, 0], R: Z}),
        "hood_peak": keyed({0: [PK, 0, 0], 0.3: [PK + 10, 0, 0], 0.9: [PK + 10, 0, 0], R: [PK, 0, 0]}),
        "root": {"position": kf({0: Z, 0.3: [0, 2, 0], 0.9: [0, 2, 0], R: Z})},
        **cloth_keys({0: [0, 0], 0.3: [-5, 3], 0.6: [-6, -3], 0.9: [-5, 3], R: [0, 0]}),
        **orbs(R, 1, r=ORB_R + 2),
    }

    # ---- death_mark: the left arm points at the victim, the hooded head tilts, very still
    M = 1.0
    mark = {
        "arm_left": keyed({0: al, 0.3: [-90, 8, 0], 0.8: [-92, 8, 0], M: al}),
        "forearm_left": keyed({0: fl, 0.3: Z, 0.8: Z, M: fl}),
        "body": keyed({0: Z, 0.3: [-4, -10, 0], 0.8: [-4, -10, 0], M: Z}),
        "head": keyed({0: Z, 0.3: [-6, 6, 14], 0.8: [-8, 6, 14], M: Z}),
        "hood_peak": keyed({0: [PK, 0, 0], 0.3: [PK + 4, 0, -8], 0.8: [PK + 4, 0, -8], M: [PK, 0, 0]}),
        **cloth_keys({0: [0, 0], 0.3: [3, -4], 0.8: [2, -3], M: [0, 0]}),
        **orbs(M, 0),
    }

    # ---- snare: the free arm flings out to the side and pulls back in, the body rocks
    S = 0.9
    snare = {
        "arm_left": keyed({0: al, 0.3: [-50, 0, -80], 0.6: [-60, 0, -5], S: al}),
        "forearm_left": keyed({0: fl, 0.3: [-5, 0, 0], 0.6: [-60, 0, 0], S: fl}),
        "jaw": keyed({0: Z, 0.3: [10, 0, 0], 0.6: [2, 0, 0], S: Z}),
        "arm_right": keyed({0: ar, 0.3: add(ar, [-10, 0, 12]), 0.6: add(ar, [-4, 0, 2]), S: ar}),
        "body": keyed({0: Z, 0.3: [-8, 8, 0], 0.6: [10, -6, 0], S: Z}),
        "head": keyed({0: Z, 0.3: [-8, 0, 0], 0.6: [8, 0, 0], S: Z}),
        "hood_peak": keyed({0: [PK, 0, 0], 0.3: [PK + 8, 0, 0], 0.6: [PK - 10, 0, 0], S: [PK, 0, 0]}),
        **cloth_keys({0: [0, 0], 0.3: [-6, 6], 0.6: [10, -4], S: [0, 0]}),
        **orbs(S, 0),
    }

    # ---- siphon: the scythe is raised high beside the hood, the head thrown back, the reaper rises;
    # the souls spiral in to its chest and vanish into it, then are let out again round the ring
    P = 1.7

    def siphon_orb(ph, k):
        t = ph * P
        if t <= 0.4:
            r, lift, s = ORB_R - 2 * t / 0.4, 2 * t / 0.4, 1.0
        elif t <= 1.1:
            u = (t - 0.4) / 0.7
            r, lift, s = (ORB_R - 2) * (1 - u) + 1.5 * u, 2 + 3 * u, 1.0 - 0.6 * u
        elif t <= 1.3:
            u = (t - 1.1) / 0.2
            r, lift, s = 1.5 * (1 - u), 5, 0.4 * (1 - u) + 0.05 * u
        else:
            u = (t - 1.3) / 0.4
            r, lift, s = ORB_R * u, 5 * (1 - u), 0.05 + 0.95 * u
        pos = orbit(ph, k, 2, r, lift)
        pos[2] = round(pos[2] - 3 * min(1.0, lift / 5), 3)     # the chest is in front of the orbit centre
        return pos, [round(s, 3)] * 3

    siphon = {
        "arm_left": keyed({0: al, 0.4: [-150, 0, 25], 1.4: [-155, 0, 28], P: al}),   # raised: +Z spreads out
        "forearm_left": keyed({0: fl, 0.4: [-25, 0, 0], 1.4: [-30, 0, 0], P: fl}),
        "jaw": keyed({0: Z, 0.4: [24, 0, 0], 0.9: [28, 0, 0], 1.4: [24, 0, 0], P: Z}),
        "arm_right": keyed({0: ar, 0.4: [-150, 0, -30], 1.4: [-155, 0, -33], P: ar}),
        "scythe": keyed({0: sc, 0.4: [91.1, -64.3, 55.1], 1.4: [96.5, -69.1, 47.5], P: sc}),  # snath upright beside the hood
        "body": keyed({0: Z, 0.4: [-12, 0, 0], 1.4: [-14, 0, 0], P: Z}),
        "head": keyed({0: Z, 0.4: [-25, 0, 0], 1.4: [-28, 0, 0], P: Z}),
        "hood_peak": keyed({0: [PK, 0, 0], 0.4: [PK + 18, 0, 0], 1.4: [PK + 20, 0, 0], P: [PK, 0, 0]}),
        "root": {"position": kf({0: Z, 0.4: [0, 3, 0], 1.4: [0, 3.5, 0], P: Z})},
        **cloth_keys({0: [0, 0], 0.4: [-6, 3], 0.9: [-8, -3], 1.4: [-6, 3], P: [0, 0]}),
    }
    for k in range(ORB_N):
        siphon[f"soul_orb_{k}"] = {
            "position": cycle(P, 34, lambda ph, k=k: siphon_orb(ph, k)[0]),
            "scale": cycle(P, 34, lambda ph, k=k: siphon_orb(ph, k)[1])}

    # ---- shadow_step: it melts down into its own void smoke, is gone, and rises out of it again
    T = 0.7
    step = {
        "root": {"scale": kf({0: ONE, 0.08: [0.95, 1.06, 0.95], 0.18: [1.15, 0.45, 1.15], 0.28: [1.5, 0.06, 1.5],
                              0.32: [0.01, 0.01, 0.01], 0.44: [0.01, 0.01, 0.01], 0.48: [1.4, 0.08, 1.4],
                              0.58: [0.8, 1.15, 0.8], 0.64: [1.04, 0.97, 1.04], T: ONE}),
                 "position": kf({0: Z, 0.08: [0, 1, 0], 0.28: [0, -1, 0], 0.48: [0, -1, 0], 0.58: [0, 1.5, 0], T: Z})},
        "void_wisp": {"scale": kf({0: ONE, 0.18: [1.8, 1.0, 1.8], 0.28: [2.6, 1.0, 2.6], 0.48: [2.6, 1.0, 2.6],
                                   0.58: [1.4, 1.0, 1.4], T: ONE})},
        "head": keyed({0: Z, 0.08: [12, 0, 0], 0.28: [20, 0, 0], 0.48: [-10, 0, 0], 0.58: [-6, 0, 0], T: Z}),
        **cloth_keys({0: [0, 0], 0.18: [-10, 0], 0.48: [12, 0], 0.58: [-6, 0], T: [0, 0]}),
        **orbs(T, 0, r=ORB_R - 2),
    }

    # ---- hurt: a short knock back, head and arms a beat behind
    def rattle(base, a):
        return keyed({0: base, 0.06: add(base, a), 0.14: add(base, [-x * 0.5 for x in a]),
                      0.22: add(base, [x * 0.2 for x in a]), 0.3: base})
    hurt = {"body": rattle(Z, [-10, 6, 0]), "head": rattle(Z, [-10, -6, 4]),
            "arm_left": rattle(al, [-10, 0, -10]), "arm_right": rattle(ar, [-6, 0, 6]),
            "hood_peak": rattle([PK, 0, 0], [12, 0, 0]),
            "forearm_left": rattle(fl, [-16, 0, 0]), "forearm_right": rattle(Z, [-6, 0, 0]),
            "jaw": rattle(Z, [18, 0, 0]),
            "panel_left": rattle(Z, [10, 0, 0]), "panel_right": rattle(Z, [10, 0, 0]),
            "panel_back": rattle(Z, [-10, 0, 0]),
            "robe_skirt": rattle(Z, [8, 0, 0]), "void_wisp": rattle(Z, [14, 0, 0]),
            "tatter_front": rattle(Z, [16, 0, 0]), "tatter_back": rattle(Z, [18, 0, 0]),
            "tatter_side": rattle(Z, [14, 0, 6]),
            **orbs(0.3, 0)}

    # ---- death (1 s, the entity is removed after 20 ticks): a jolt, the souls fly out and fade;
    # the robe collapses empty onto the ground, the hood sinks onto the pile, the skull drops out
    # of it and rolls in front; the arms fall limp and the scythe tips over.
    D = 1.0
    death = {
        "root": {"position": kf({0: Z, 0.18: [0, 1.5, 0], 0.5: [0, -4, 0], D: [0, -4.5, 0]})},
        "body": keyed({0: Z, 0.18: [-10, 0, 0], 0.5: [6, 0, 0], D: [4, 0, 0]}),
        "robe": {"scale": kf({0: ONE, 0.18: [1, 1.04, 1], 0.4: [1.08, 0.6, 1.08], 0.55: [1.2, 0.22, 1.2],
                              0.62: [1.24, 0.17, 1.24], D: [1.25, 0.16, 1.25]})},
        "void_wisp": {"scale": kf({0: ONE, 0.3: [1.6, 0.8, 1.6], 0.6: [0.8, 0.4, 0.8], 0.8: [0.01, 0.01, 0.01],
                                   D: [0.01, 0.01, 0.01]})},
        "tatter_front": keyed({0: Z, 0.2: [-20, 0, 0], 0.55: [-70, 0, 0], D: [-80, 0, 0]}),
        "tatter_back": keyed({0: Z, 0.2: [24, 0, 0], 0.55: [75, 0, 0], D: [85, 0, 0]}),
        "tatter_side": keyed({0: Z, 0.2: [0, 0, 20], 0.55: [0, 0, 70], D: [0, 0, 80]}),
        "panel_left": keyed({0: Z, 0.2: [-14, 0, -6], 0.55: [-60, 0, -14], D: [-72, 0, -16]}),
        "panel_right": keyed({0: Z, 0.2: [-14, 0, 6], 0.55: [-60, 0, 14], D: [-72, 0, 16]}),
        "panel_back": keyed({0: Z, 0.2: [16, 0, 0], 0.55: [62, 0, 0], D: [74, 0, 0]}),
        "jaw": keyed({0: Z, 0.18: [30, 0, 0], 0.5: [8, 0, 0], 0.75: [26, 0, 4], D: [22, 0, 4]}),
        "forearm_left": keyed({0: fl, 0.18: [-40, 0, 0], 0.55: [-4, 0, 0], D: [-2, 0, 0]}),
        "forearm_right": keyed({0: Z, 0.18: [-30, 0, 0], 0.55: [-6, 0, 0], D: [-4, 0, 0]}),
        "head": {"rotation": kf({0: Z, 0.18: [-24, 0, 0], 0.5: [10, 0, 6], D: [16, 0, 8]}),
                 "position": kf({0: Z, 0.18: [0, 0.5, 0], 0.5: [0, -12, 0], 0.6: [0, -13.5, 0], D: [0, -14, 0]})},
        "skull": {"rotation": kf({0: Z, 0.5: Z, 0.7: [-30, 10, 24], 0.82: [-22, 14, 30], 0.9: [-26, 14, 28], D: [-26, 14, 28]}),
                  "position": kf({0: Z, 0.5: Z, 0.62: [0, -2, -3], 0.72: [0, -5.5, -6], 0.8: [0, -4.5, -7.5],
                                  0.88: [0, -5.5, -8.5], D: [0, -5.5, -8.5]})},
        "hood_peak": keyed({0: [PK, 0, 0], 0.18: [PK + 16, 0, 0], 0.5: [PK - 10, 0, 0], 0.75: [PK + 20, 0, 0], D: [PK + 16, 0, 0]}),
        "arm_left": {"rotation": kf({0: al, 0.18: [-30, 0, -40], 0.55: [-6, 0, -18], D: [0, 0, -24]}),
                     "position": kf({0: Z, 0.4: [0, -5, 0], 0.6: [0, -11, 0], D: [0, -12, 0]})},
        "arm_right": {"rotation": kf({0: ar, 0.18: [-40, 0, 40], 0.55: [-10, 0, 18], D: [-6, 0, 24]}),
                      "position": kf({0: Z, 0.4: [0, -5, 0], 0.6: [0, -11, 0], D: [0, -12, 0]})},
        "scythe": keyed({0: sc, 0.18: add(sc, [-6, 0, -6]), 0.5: add(sc, [20, 0, 30]), 0.7: add(sc, [44, 0, 58]),
                         0.8: add(sc, [40, 0, 54]), D: add(sc, [42, 0, 56])}),
    }
    for k in range(ORB_N):
        pts, scl = {}, {}
        for i in range(11):
            t = round(i / 10, 2)
            u = min(1.0, t / 0.7)
            pts[t] = orbit(0.1 * u, k, 1, ORB_R + 10 * u, 6 * u)
            scl[t] = [round(max(0.01, 1 - u ** 1.5), 3)] * 3
        death[f"soul_orb_{k}"] = {"position": kf(pts), "scale": kf(scl)}

    return {"idle": clip(L, idle, loop=True), "float_walk": clip(W, walk, loop=True), "cleave": clip(C, cleave),
            "rift_cast": clip(R, rift), "death_mark": clip(M, mark), "snare": clip(S, snare),
            "siphon": clip(P, siphon), "shadow_step": clip(T, step), "hurt": clip(0.3, hurt),
            "death": {**clip(D, death), "loop": False}}  # entity is removed after 20 ticks


# ---------------------------------------------------------------------------------------- texture
# Density 2. Calm pixel art: a few tones per material, light from above, deliberate folds.
CLOTH = {"deep": "#0c0814", "shade": "#1b112c", "base": "#2b1d4a", "lit": "#3d2b66", "top": "#4f3a80"}
TRIM = {"dark": "#5c0a1a", "base": "#8e1428", "lit": "#c42038", "hi": "#e8485a"}
EYE = {"outer": "#c0142c", "inner": "#ff5a6a"}
BONE = {"hi": "#e2dcc6", "lit": "#c6c0a8", "base": "#a49e88", "shade": "#7a7564", "dark": "#4a463c", "deep": "#1c1916"}
# the skull sits in the hood's shadow: its tones are one step darker than the arm bones
SKULL = {"hi": "#b4ae98", "lit": "#98927e", "base": "#7c7766", "shade": "#5c5849", "dark": "#38352d", "deep": "#141210"}
WOOD = ["#1e140c", "#2e1f12", "#43301c", "#5a4228"]          # dark, base, light, highlight
WRAP = ["#2e0610", "#58101c", "#7a1626", "#9e2436"]
IRON = ["#24242c", "#45455a", "#73738a", "#aeaec2"]
BLADE = ["#160a26", "#2a1448", "#41206e", "#5e36a0", "#a27ae6", "#e6d4ff"]  # outline .. glowing edge
VOID = {"deep": "#0a0612", "base": "#170d2a", "mid": "#2a1650", "glow": "#7a46d0"}
SPECK = ["#c9a6ff", "#6fe3d6", "#f2eaff"]                      # End-sky specks: lilac, teal, white
SOUL = ["#8a50e0", "#b48cf0", "#f4ecff"]
HALO = ["#2a1a52", "#46307e", "#6a4cb0"]                       # glow-only shell, additive

_FACE = {(0, 0, -1): "north", (0, 0, 1): "south", (1, 0, 0): "west", (-1, 0, 0): "east",
         (0, 1, 0): "up", (0, -1, 0): "down"}
_SEED = {"north": 1, "south": 2, "west": 3, "east": 4, "up": 5, "down": 6}

GLOW_ONLY = "glow-only"


def _speck(i: int, j: int, seed: int, every: int = 13) -> int | None:
    """A sparse, fixed star pattern (about one speck in ``every`` texels); returns the speck colour
    index or None. Deterministic diagonal lattice, not per-texel noise."""
    if (i * 5 + j * 3 + seed * 7) % every:
        return None
    r = (i + j + seed) % 5
    return 1 if r == 0 else (2 if r == 3 else 0)        # teal is the rare one


def _fold(face: str, i: int, j: int, h: int, seed: int = 0, start: float = 0.3, period: int = 7) -> str | None:
    """Deliberate vertical cloth folds: per fold a lit texel and a two-texel shadow beside it; each
    fold starts at its own height (folds open downwards)."""
    k, ph = divmod(i + seed + _SEED[face], period)
    if j < int(h * start) + (k * 5 + seed) % 4:
        return None
    return "lit" if ph == 0 else ("shade" if ph in (1, 2) else None)


def _cloth(face, i, j, w, h, seed=0, start=0.3):
    """Generic cloth: lit top edge, folds, darker bottom row; up = top tone, down = deep."""
    if face == "up":
        return _c(CLOTH["top"])
    if face == "down":
        return _c(CLOTH["deep"])
    if j == 0:
        return _c(CLOTH["lit"])
    f = _fold(face, i, j, h, seed, start)
    if j >= h - 1:
        return _c(CLOTH["shade"] if f != "shade" else CLOTH["deep"])
    return _c(CLOTH[f] if f else CLOTH["base"])


def _rag(i: int, seed: int, depth: int) -> int:
    """Ragged hem: how many of the lowest texel rows are torn away in column i (stepped points)."""
    pattern = (0, 1, 2, 3, 2, 1, 0, 0, 1, 3, 2, 0, 1, 2)
    return min(depth, pattern[(i + 3 * seed) % len(pattern)])


def _void_hem(face, i, j, w, h, seed, fade, depth, glow_line=True):
    """Bottom ``fade`` rows of a cloth face darken into the void, carry End specks, and end in a
    torn hem whose lowest remaining texel glows faintly. Returns a colour, (colour, glow), None
    (torn away) or False (not in the hem zone)."""
    rag = _rag(i, seed, depth)
    if j >= h - rag:
        return None
    if j < h - fade:
        return False
    if glow_line and j == h - rag - 1:
        return (_c(VOID["glow"]), True)
    sp = _speck(i, j, seed, 9)
    if sp is not None and j >= h - fade + 2:
        return (_c(SPECK[sp]), True)
    u = (j - (h - fade)) / max(1, fade)
    return _c(CLOTH["shade"] if u < 0.3 else (VOID["mid"] if u < 0.6 else VOID["base"]))


# ---- cloth pieces
def _robe(face, i, j, w, h, p):
    if face in ("up", "down"):
        return _c(CLOTH["top"] if face == "up" else CLOTH["deep"])
    if face == "north" and abs(p[0]) < 0.5:
        return _c(TRIM["base"] if j % 6 else TRIM["lit"])                    # crimson seam
    if face == "north" and abs(p[0]) < 1.0:
        return _c(CLOTH["shade"])
    if face == "south" and abs(p[0]) < 2 and p[1] > 20:
        return _c(CLOTH["shade"])                                             # shadow of the drape
    return _cloth(face, i, j, w, h, seed=2, start=0.35)


def _mantle(face, i, j, w, h, p):
    """Shoulder mantle: light on the shoulders, a crimson trim band at its lower edge."""
    if face == "up":
        return _c(CLOTH["top"] if (i // 2) % 5 else CLOTH["lit"])
    if face == "down":
        return _c(CLOTH["deep"])
    if j >= h - 1:
        return _c(TRIM["dark"])
    if j == h - 2:
        return _c(TRIM["base"] if (i // 2) % 3 else TRIM["lit"])
    if j == 0:
        return _c(CLOTH["top"])
    f = _fold(face, i, j, h, 4, start=0.2, period=6)
    return _c(CLOTH[f] if f else CLOTH["lit" if j == 1 else "base"])


def _clasp(face, i, j, w, h):
    if face == "north":
        if (i, j) in ((1, 1), (2, 1), (1, 2), (2, 2)):
            return (_c(TRIM["hi"] if (i, j) == (1, 1) else TRIM["lit"]), True)  # the glowing gem
        return _c(IRON[3] if j == 0 else IRON[2])
    return _c(IRON[1] if face != "up" else IRON[2])


def _sash(face, i, j, w, h):
    if face in ("up", "down"):
        return _c(TRIM["dark"])
    return _c(WRAP[2] if (i + j) % 4 < 2 else WRAP[1]) if j < h - 1 else _c(WRAP[0])   # twisted cord


def _sash_end(face, i, j, w, h):
    if face in ("up", "down"):
        return _c(TRIM["dark"])
    if j >= h - 2:
        return None if i % 2 else _c(TRIM["base"])                           # tassel
    if j in (2, 3):
        return _c(WRAP[0])                                                    # knot binding
    return _c(WRAP[2] if (i + j) % 4 < 2 else WRAP[1])


def _skirt(face, i, j, w, h, p):
    if face == "up":
        return _c(CLOTH["shade"])
    if face == "down":
        return _c(VOID["deep"])
    hem = _void_hem(face, i, j, w, h, _SEED[face], fade=6, depth=2)
    if hem is not False:
        return hem
    if face == "north" and abs(p[0]) < 0.5:
        return _c(TRIM["dark"])
    return _cloth(face, i, j, w, h, seed=2, start=0.0)


def _panel(face, i, j, w, h, p, back=False):
    """A front (or back) panel: cloth with a crimson trim on its inner edge, folds, a long torn hem
    that darkens into the void."""
    if face == "up":
        return _c(CLOTH["lit"])
    if face == "down":
        return _c(VOID["deep"])
    seed = (7 if p[0] > 0 else 3) + (5 if back else 0)
    hem = _void_hem(face, i, j, w, h, seed, fade=7, depth=3)
    if hem is not False:
        return hem
    if not back and face in ("north", "south") and abs(p[0]) < 1.0:
        return _c(TRIM["lit"] if j == 0 else TRIM["base"]) if abs(p[0]) < 0.75 else _c(TRIM["dark"])
    if not back and face in ("west", "east") and abs(p[0]) < 1.0:
        return _c(TRIM["dark"])
    if back and face == "south" and abs(p[0]) < 1 and 3 <= j <= 8:
        return (_c(VOID["glow"]), True) if (j - 3) % 5 == 2 and abs(p[0]) < 0.5 else _c(TRIM["dark"])  # a small sigil
    return _cloth(face, i, j, w, h, seed=seed, start=0.0)


def _tatter(face, i, j, w, h):
    if face in ("up", "down"):
        return _c(CLOTH["shade"])
    if j >= h - 1 - (i % 2):
        return None if j == h - 1 else _c(VOID["mid"])
    if j == h - 3:
        return (_c(VOID["glow"]), True) if i % 3 == 0 else _c(VOID["base"])
    return _c(CLOTH["base"] if j < 3 else (CLOTH["shade"] if j < h - 4 else VOID["mid"]))


def _smoke(face, i, j, w, h, size):
    """Void smoke: near-black violet, End specks; the smaller puffs fray at the bottom edge."""
    small = size[1] < 3
    if face == "up":
        return _c(VOID["mid"])
    if face == "down":
        return None if (i + j) % 2 else _c(VOID["deep"])
    if small and j >= h - 1 and i % 2 == (1 if face in ("north", "west") else 0):
        return None
    sp = _speck(i, j, _SEED[face] + (5 if small else 0), 8)
    if sp is not None:
        return (_c(SPECK[sp]), True)
    if j <= 1:
        return _c(VOID["mid"])
    return _c(VOID["base"] if j < h - 2 else VOID["deep"])


def _sleeve(face, i, j, w, h):
    if face == "down":
        return _c(CLOTH["deep"])
    return _cloth(face, i, j, w, h, seed=1, start=0.25)


def _cuff(face, i, j, w, h):
    """Bell cuff of the sleeve: wide, crimson-trimmed, dark inside."""
    if face == "down":
        return _c(CLOTH["deep"] if 2 <= i < w - 2 and 2 <= j < h - 2 else CLOTH["shade"])
    if face == "up":
        return _c(CLOTH["lit"])
    if j >= h - 1:
        return _c(TRIM["dark"])
    if j == h - 2:
        return _c(TRIM["base"] if i % 4 else TRIM["lit"])
    return _cloth(face, i, j, w, h - 2, seed=5, start=0.1)


# ---- hood
def _hood(face, i, j, w, h, p):
    if face == "north":
        if abs(p[0]) < 3 and 24 <= p[1] < 31:
            return None                                                       # the face opening
        return _c(CLOTH["deep"])
    if face == "up":
        return _c(CLOTH["shade"] if abs(p[0]) < 0.5 else CLOTH["top"])        # seam over the crown
    if face == "down":
        return _c(CLOTH["deep"])
    if face == "south" and abs(p[0]) < 0.5 and j >= 2:
        return _c(CLOTH["shade"])
    return _cloth(face, i, j, w, h, seed=6, start=0.25)


def _brim(face, i, j, w, h, p, tip=False):
    if face == "up":
        return _c(CLOTH["top"])
    if face == "down":
        return _c(CLOTH["deep"])
    if face == "north":
        if j == 0:
            return _c(CLOTH["top"] if tip else CLOTH["lit"])
        if j == h - 1:
            return _c(TRIM["base"] if tip else TRIM["dark"])                  # crimson rim
        return _c(CLOTH["base"])
    if face == "south":
        return _c(CLOTH["deep"])
    return _c(CLOTH["lit"] if j == 0 else CLOTH["shade"])


def _cheek(face, i, j, w, h, p):
    inner = (face == "west" and p[0] < 0) or (face == "east" and p[0] > 0)
    if face == "up":
        return _c(CLOTH["lit"])
    if face == "down":
        return _c(CLOTH["shade"])
    if face == "north":
        return _c(TRIM["dark"] if j < h - 1 else CLOTH["shade"])
    if inner:
        return _c(CLOTH["deep"])
    return _cloth(face, i, j, w, h, seed=4, start=0.2)


def _drape(face, i, j, w, h):
    if face in ("up", "down"):
        return _c(CLOTH["shade"] if face == "up" else CLOTH["deep"])
    if j >= h - _rag(i, 2, 2):
        return None
    return _cloth(face, i, j, w, h, seed=3, start=0.0)


def _peak(face, i, j, w, h):
    if face == "up":
        return _c(CLOTH["top"])
    if face == "down":
        return _c(CLOTH["shade"])
    if j == 0:
        return _c(CLOTH["lit"])
    return _c(CLOTH["shade"] if (face in ("north", "south") and i == w // 2) or j >= h - 1 else CLOTH["base"])


# ---- skull and bones
def _cranium(face, i, j, w, h, p):
    """Cranium: a clean Minecraft skull face. Square dark sockets holding crimson eyes, a nose hole,
    an upper teeth row; the top of the face lies in the shadow of the hood."""
    x, y = p[0], p[1]
    if face == "north":
        if 27 <= y < 29.5 and 0.5 <= abs(x) < 2.5:                           # sockets (under the brow)
            if 27.5 <= y < 28.5 and 1.0 <= abs(x) < 2.0:
                inner = (abs(x) < 1.5) == (y >= 28)
                return (_c(EYE["inner"] if inner else EYE["outer"]), True)
            return _c(SKULL["deep"])
        if 26.5 <= y < 27.5 and abs(x) < 0.5:
            return _c(SKULL["deep"])                                           # nose hole
        if 26 <= y < 26.5 and abs(x) < 1.0:
            return _c(SKULL["dark"])
        if y < 26:
            return _c(SKULL["dark"] if abs(x) < 2.5 else SKULL["shade"])      # mouth line
        if y >= 31:
            return _c(SKULL["shade"])                                          # hood shadow
        if abs(x) >= 3:
            return _c(SKULL["shade"])
        return _c(SKULL["base"] if y < 29.5 else SKULL["lit"])
    if face == "up":
        return _c(SKULL["lit"] if abs(x) > 0.5 else SKULL["base"])              # suture
    if face == "down":
        return _c(SKULL["dark"])
    if face == "south":
        return _c(SKULL["base"] if j < h - 2 else SKULL["shade"])
    # temples: lighter above, a dark dent behind the cheekbone
    if 26.5 <= y < 28.5 and p[2] < -1:
        return _c(SKULL["shade"])
    return _c(SKULL["lit"] if j == 0 else SKULL["base"])


def _brow(face, i, j, w, h, p):
    if face == "up":
        return _c(SKULL["shade"])
    if face == "down":
        return _c(SKULL["deep"])                                               # shadow over the sockets
    if face == "north":
        if abs(p[0]) < 0.5:
            return _c(SKULL["base"])
        return _c(SKULL["hi"] if j == 0 else SKULL["lit"])
    return _c(SKULL["base"])


def _cheekbone(face, i, j, w, h):
    if face == "down":
        return _c(SKULL["dark"])
    if face in ("north", "up"):
        return _c(SKULL["hi"] if j == 0 and face == "north" else SKULL["lit"])
    return _c(SKULL["base"])


def _jaw(face, i, j, w, h, p):
    if face == "north":
        if j == 0:
            return _c(SKULL["lit"] if i % 3 else SKULL["shade"]) if 1 <= i < w - 1 else _c(SKULL["shade"])  # teeth
        if j == 1:
            return _c(SKULL["lit"])
        return _c(SKULL["base"] if 1 <= i < w - 1 else SKULL["shade"])
    if face == "up":
        return _c(SKULL["dark"])
    if face == "down":
        return _c(SKULL["dark"])
    return _c(SKULL["base"] if j < h - 1 else SKULL["shade"])


def _bone(face, i, j, w, h):
    """Arm bones (2 wide = 4 texels): radius and ulna read as two bones with a dark gap."""
    if face in ("up", "down"):
        return _c(BONE["shade"])
    return _c((BONE["lit"], BONE["base"], BONE["dark"], BONE["base"])[i % 4] if j % 7 else BONE["shade"])


def _wrist(face, i, j, w, h):
    if face in ("up", "down"):
        return _c(BONE["shade"])
    if j >= h - 2:
        return _c(BONE["lit"] if i % 4 in (0, 1) else BONE["base"])          # wrist knob
    return _c((BONE["lit"], BONE["base"], BONE["dark"], BONE["shade"])[i % 4])


def _grip_hand(face, i, j, w, h):
    """The right fist round the snath: fingers wrap across the shaft (horizontal finger lines),
    knuckles lit on top."""
    if face in ("up", "down"):
        return _c(BONE["lit"] if face == "up" and (i + j) % 3 else BONE["shade"])
    if face == "west":                                                        # thumb side
        return _c(BONE["hi"] if j == 1 and 1 <= i <= 3 else (BONE["lit"] if j < 3 else BONE["base"]))
    return _c((BONE["hi"], BONE["lit"], BONE["shade"], BONE["lit"], BONE["shade"], BONE["base"])[j % 6])


def _hand(face, i, j, w, h):
    """Bony fist (3 px = 6 texels): knuckle row on top, three fingers split by dark lines."""
    if face == "up":
        return _c(BONE["lit"] if i % 2 == 0 else BONE["base"])
    if face == "down":
        return _c(BONE["shade"])
    if i in (2, 4) and j >= 2 and face in ("north", "south"):
        return _c(BONE["shade"])                                              # lines between the fingers
    if j == 0:
        return _c(BONE["hi"])                                                 # knuckles
    if j >= h - 1:
        return _c(BONE["shade"])
    if face in ("west", "east") and j == 3:
        return _c(BONE["shade"])                                              # finger joint line
    return _c(BONE["lit"] if j < 3 else BONE["base"])


# ---- scythe
def _snath(face, i, j, w, h, y):
    if face in ("up", "down"):
        return _c(WOOD[2])
    if int(y) % 9 == 4 and i % 4 in (1, 2):
        return _c(WOOD[0])                                                    # knot
    return _c((WOOD[3], WOOD[2], WOOD[1], WOOD[1])[i % 4] if face in ("north", "west") else
              (WOOD[2], WOOD[1], WOOD[1], WOOD[0])[i % 4])


def _wrap(face, i, j, w, h):
    if face in ("up", "down"):
        return _c(WRAP[0])
    if j == 0 or j == h - 1:
        return _c(WRAP[0])                                                    # binding
    return _c(WRAP[3] if (i + j) % 5 == 0 else (WRAP[2] if (i + j) % 5 < 3 else WRAP[1]))


def _iron(face, i, j, w, h, kind):
    if face == "up":
        return _c(IRON[3])
    if face == "down":
        return _c(IRON[0])
    if j == 0:
        return _c(IRON[3])
    if kind == "collar" and j == h - 1:
        return _c(IRON[0])
    if kind == "collar" and i in (1, w - 2) and j == 2:
        return _c(IRON[3])                                                    # rivets
    return _c(IRON[2] if j < h // 2 else IRON[1])


def _blade(face, i, j, w, h, cube):
    """Crescent blade: dark spine outline at the top, violet body with a darker fuller line, a
    glowing cutting edge on the two lowest texel rows."""
    if face == "down":
        return (_c(BLADE[5]), True)
    if face == "up":
        return _c(BLADE[1])
    if j >= h - 1:
        return (_c(BLADE[5]), True)
    if j == h - 2:
        return (_c(BLADE[4]), True)
    if j == 0:
        return _c(BLADE[0])
    if face in ("north", "south"):
        return _c(BLADE[2])
    if j == h - 4:
        return _c(BLADE[1])                                                   # fuller groove
    return _c(BLADE[3] if j == 1 or (i + j) % 6 == 0 else BLADE[2])


def _spine(face, i, j, w, h):
    if face == "up":
        return _c(BLADE[3] if i % 3 else BLADE[2])
    if face == "down":
        return _c(BLADE[0])
    return _c(BLADE[2] if j == 0 else BLADE[1])


def _spur(face, i, j, w, h):
    if face == "down" or (j >= h - 1 and face != "up"):
        return (_c(BLADE[4]), True)
    return _c(BLADE[1] if j else BLADE[2])


# ---- soul wisps
def _orb_core(face, i, j, w, h):
    c = (w - 1) / 2
    return (_c(SOUL[2] if abs(i - c) < 1 and abs(j - c) < 1 else SOUL[1]), True)


def _orb_halo(face, i, j, w, h):
    """The translucent outer shell: only in the glowmask (additive), brightest in the face centre,
    the corners left out so it reads round."""
    c = (w - 1) / 2
    r = abs(i - c) + abs(j - c)
    if r <= 1:
        return (GLOW_ONLY, _c(HALO[2]))
    if r <= 3:
        return (GLOW_ONLY, _c(HALO[1]))
    if r <= 4 and min(i, j, w - 1 - i, h - 1 - j) > 0:
        return (GLOW_ONLY, _c(HALO[0]))
    return None


def _orb_tip(face, i, j, w, h):
    if face == "down":
        return None
    return (GLOW_ONLY, _c(HALO[2] if j >= 1 else HALO[1]))


def _material(p, cube, name):
    if not TAGS:
        bones()
    kind, _ = TAGS.get(_key(name, cube["origin"], cube["size"], cube.get("inflate", 0)), ("?", ""))
    size = tuple(cube["size"])
    for tx, ty, point, normal in _texels(cube):
        face = _FACE[tuple(normal)]
        uv = cube["uv"][face]
        i, j = tx - int(uv["uv"][0]), ty - int(uv["uv"][1])
        w, h = int(uv["uv_size"][0]), int(uv["uv_size"][1])
        n = (0, 0, 0)
        pt = tuple(point[k] - 1e-4 * normal[k] for k in range(3))           # just inside the face
        if kind == "robe":
            out = _robe(face, i, j, w, h, pt)
        elif kind == "mantle":
            out = _mantle(face, i, j, w, h, pt)
        elif kind == "clasp":
            out = _clasp(face, i, j, w, h)
        elif kind == "sash":
            out = _sash(face, i, j, w, h)
        elif kind == "sash_end":
            out = _sash_end(face, i, j, w, h)
        elif kind == "skirt":
            out = _skirt(face, i, j, w, h, pt)
        elif kind in ("panel", "panel_back"):
            out = _panel(face, i, j, w, h, pt, back=kind == "panel_back")
        elif kind == "smoke":
            out = _smoke(face, i, j, w, h, size)
        elif kind == "tatter":
            out = _tatter(face, i, j, w, h)
        elif kind == "sleeve":
            out = _sleeve(face, i, j, w, h)
        elif kind == "cuff":
            out = _cuff(face, i, j, w, h)
        elif kind == "hood":
            out = _hood(face, i, j, w, h, pt)
        elif kind in ("brim", "brimtip"):
            out = _brim(face, i, j, w, h, pt, tip=kind == "brimtip")
        elif kind == "cheek":
            out = _cheek(face, i, j, w, h, pt)
        elif kind == "drape":
            out = _drape(face, i, j, w, h)
        elif kind == "peak":
            out = _peak(face, i, j, w, h)
        elif kind == "cranium":
            out = _cranium(face, i, j, w, h, pt)
        elif kind == "brow":
            out = _brow(face, i, j, w, h, pt)
        elif kind == "cheekbone":
            out = _cheekbone(face, i, j, w, h)
        elif kind == "jaw":
            out = _jaw(face, i, j, w, h, pt)
        elif kind == "bone":
            out = _bone(face, i, j, w, h)
        elif kind == "wrist":
            out = _wrist(face, i, j, w, h)
        elif kind == "grip_hand":
            out = _grip_hand(face, i, j, w, h)
        elif kind == "hand":
            out = _hand(face, i, j, w, h)
        elif kind == "snath":
            out = _snath(face, i, j, w, h, pt[1])
        elif kind == "wrap":
            out = _wrap(face, i, j, w, h)
        elif kind in ("pommel", "collar", "finial"):
            out = _iron(face, i, j, w, h, kind)
        elif kind == "blade":
            out = _blade(face, i, j, w, h, cube)
        elif kind == "spine":
            out = _spine(face, i, j, w, h)
        elif kind == "spur":
            out = _spur(face, i, j, w, h)
        elif kind == "orb_core":
            out = _orb_core(face, i, j, w, h)
        elif kind == "orb_halo":
            out = _orb_halo(face, i, j, w, h)
        elif kind == "orb_tip":
            out = _orb_tip(face, i, j, w, h)
        else:
            out = None
        if isinstance(out, tuple) and len(out) == 2 and out[0] == GLOW_ONLY:
            p.glow.putpixel((tx, ty), out[1])                                 # translucent: glowmask only
            continue
        colour, glow = out if isinstance(out, tuple) and len(out) == 2 and not isinstance(out[0], int) else (out, False)
        if colour is None:
            continue
        p.img.putpixel((tx, ty), colour)
        if glow:
            p.glow.putpixel((tx, ty), colour)


SPEC = {
    "name": "Void Reaper", "name_de": "Leerensensenmann", "faction": "Void",
    "summary": "Schwebender Kapuzenschnitter der Leere: ein Skelettschädel mit karmesinrot glühenden Augen tief in einer spitzen Kapuze, eine Robe aus Mantel, Schärpe und schwingenden Bahnen, die unten in Leerenrauch zerfasert, drei kreisende Seelenlichter. Führt eine Sichelsense; spaltet mit beidhändigem Schwung, öffnet Risse, markiert Opfer, saugt Leben und verschwindet im Schatten.",
    "abilities": ["Sensenspalter (Cleave)", "Leerenriss", "Todesmal", "Fesselschlinge", "Lebensentzug (Siphon)", "Schattenschritt"],
    "sounds": [], "triggers": ["cleave", "rift_cast", "death_mark", "snare", "siphon", "shadow_step"],
    "density": DEN, "bones": bones, "clips": clips, "clips_absolute": True, "scale": 1.0,
    "bounds": (2, 3), "materials": [("*", _material)],
}
