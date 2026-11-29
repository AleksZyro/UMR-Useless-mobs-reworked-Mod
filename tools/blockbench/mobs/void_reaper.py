"""Void Reaper: a floating vanilla skeleton in an illager robe with a chunky scythe (VANILLA-PLUS rule).

Hitbox 0.70 x 2.00. Keeps the entity's clip contract: idle, float_walk, cleave, rift_cast,
death_mark, snare, siphon, shadow_step, hurt, death (VoidReaperEntity, VoidReaperRenderer).

Build (faces -Z, model left = +X), vanilla parts in vanilla sizes and pivots:
* the vanilla skeleton head (8x8x8, pivot at the neck) with the skeleton.png face; the two
  eye sockets glow crimson (glowmask);
* the vanilla skeleton arms (2x12x2, pivots +-5 / 22);
* an illager robe: one 8x18x6 cube hanging from the shoulders (the evoker's jacket), hollow at the
  bottom, the hem torn into a few ragged pixels. There are no legs: the reaper floats.
Extra parts, chunky and few:
* a hood: the head cube again, inflated by 0.5 like an illager hat layer, open at the face, with a
  two-step peak at the back of the crown;
* short sleeves (4x6x4, inflated 0.25) over the upper arms;
* a void wisp inside the hollow robe that glows through the torn hem;
* the scythe, made like a Minecraft tool scaled up: a 2x2 snath with two grip wraps, an iron collar
  and a stair-stepped 1 px thick blade whose lower edge glows.
The scythe hangs on the right arm (pivot in the fist). At rest it stands upright beside the reaper;
in the cleave both fists hold the snath (poses solved with forward kinematics on the built geo).
Clips state full poses (``clips_absolute``); the build subtracts the rest rotation.

Texture: 1 texel per model pixel everywhere. Skull and arm bones are the vanilla skeleton.png
pixels; robe, hood and sleeves are painted flat like Mojang's illager cloth (dark violet/black,
2-4 tones, a crimson stripe down the front, a crimson hem band and crimson hood rim).
"""
from __future__ import annotations

import math as _m

from surface import VanillaModel, VanillaPart, hexc as _c, texels as _texels
from umr_mob import Bone, clip, cycle, kf, to_geo_hd, wave

# ---------------------------------------------------------------------------------------- vanilla
# SkeletonModel.createBodyLayer (skeleton.png 64x32): head and the two thin arms.
SKELETON = VanillaModel("skeleton.png", [
    VanillaPart("head", (0, 0), (-4, -8, -4, 8, 8, 8)),
    VanillaPart("rarm", (40, 16), (-1, -2, -1, 2, 12, 2), pivot=(-5, 2, 0)),
    VanillaPart("larm", (40, 16), (-1, -2, -1, 2, 12, 2), pivot=(5, 2, 0), mirror=True),
])
HOOD_INFLATE = 0.5      # illager hat layer (CubeDeformation 0.45, rounded to the half pixel)
SLEEVE_INFLATE = 0.25

TAGS: dict = {}


def K(kind: str, x: float, y: float, z: float, sx: int, sy: int, sz: int, part: str = "", inflate: float = 0) -> tuple:
    return ((x, y, z), (sx, sy, sz), inflate, kind, part)


def _key(bone: str, origin, size, inflate) -> tuple:
    return bone, tuple(round(v, 3) for v in origin), tuple(size), round(inflate or 0, 3)


# ---------------------------------------------------------------------------------------- rest pose
# Right arm a little forward and out; the scythe's rest rotation (solved with forward kinematics)
# stands the snath upright with the blade pointing out to the right and forward.
REST = {
    "arm_right": (-30, 0, 10),
    "arm_left": (-4, 0, -4),
    "scythe": (47.6, 48.2, 27.8),
}
PK = -45                # rest lean of the hood peak (leans back)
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


def bones() -> list[Bone]:
    out = [
        Bone("root", None, (0, 0, 0)),
        # the illager robe hangs from the shoulders; the body pivots at the waist
        Bone("body", "root", (0, 14, 0), cubes=[K("robe", -4, 6, -3, 8, 18, 6)]),
        Bone("void_wisp", "body", (0, 7, 0), cubes=[K("wisp", -3, 6.5, -2, 6, 2, 4)]),
        Bone("head", "body", (0, 24, 0), cubes=[
            K("skull", -4, 24, -4, 8, 8, 8, part="head"),
            K("hood", -4, 24, -4, 8, 8, 8, inflate=HOOD_INFLATE)]),
        # the hood's peak rises from the back of the crown and leans back
        Bone("hood_peak", "head", (0, 31.5, 2.5), rotation=(PK, 0, 0), cubes=[
            K("peak", -2, 31.5, 0.5, 4, 2, 4), K("peak", -1, 33.5, 1.5, 2, 2, 2)]),
        Bone("arm_left", "body", (5, 22, 0), rotation=REST["arm_left"], cubes=[
            K("bone", 4, 12, -1, 2, 12, 2, part="larm"),
            K("sleeve", 3, 18, -2, 4, 6, 4, inflate=SLEEVE_INFLATE)]),
        Bone("arm_right", "body", (-5, 22, 0), rotation=REST["arm_right"], cubes=[
            K("bone", -6, 12, -1, 2, 12, 2, part="rarm"),
            K("sleeve", -7, 18, -2, 4, 6, 4, inflate=SLEEVE_INFLATE)]),
        # the scythe, pivot in the right fist; authored along +Y (snath) with the blade along -Z
        Bone("scythe", "arm_right", (-5, FIST, 0), rotation=REST["scythe"], cubes=[
            K("snath", -6, 2, -1, 2, 34, 2),
            K("collar", -6.5, 31, -1.5, 3, 2, 3)]),
        Bone("scythe_blade", "scythe", (-5, 34, 0), cubes=[
            K("blade", -5.5, 32, -5, 1, 4, 5),
            K("blade", -5.5, 31, -9, 1, 4, 4),
            K("blade", -5.5, 29, -12, 1, 4, 3),
            K("blade", -5.5, 27, -14, 1, 3, 2),
            K("blade", -5.5, 25, -15, 1, 3, 1)]),
    ]
    TAGS.clear()
    for b in out:
        for c in b.cubes:
            TAGS[_key(b.name, c[0], c[1], c[2])] = (c[3], c[4])
    return [Bone(b.name, b.parent, b.pivot, b.rotation, [(c[0], c[1], c[2]) if c[2] else (c[0], c[1]) for c in b.cubes])
            for b in out]


def post_geo(geo: dict) -> None:
    """Vanilla texel density: per-face UVs at 1 texel per model pixel (the painter needs them)."""
    hd = to_geo_hd(bones(), "geometry.void_reaper", 1, bounds=(2, 3), sizes=(64, 128, 256))
    geo.clear()
    geo.update(hd)


# ---------------------------------------------------------------------------------------- clips
def clips() -> dict:
    ar, al, sc = list(REST["arm_right"]), list(REST["arm_left"]), list(REST["scythe"])
    Z = [0, 0, 0]

    def add(a, d):
        return [a[i] + d[i] for i in range(3)]

    def keyed(points: dict) -> dict:
        return {"rotation": kf(points)}

    def float_bob(length: float, amount: float, reps: int = 1) -> dict:
        return {"position": cycle(length, 8 * reps, lambda ph: [0, amount * wave((ph * reps) % 1.0), 0])}

    def wisp(length: float, reps: int = 2) -> dict:
        return {"rotation": cycle(length, 8, lambda ph: [0, ph * 360, 0]),
                "scale": cycle(length, 8 * reps, lambda ph: [1 + 0.15 * wave((ph * reps) % 1.0)] * 3)}

    # ---- idle: a slow hover, the vanilla arm bob, a look round; the peak lags the head
    L = 4.0
    idle = {
        "root": float_bob(L, 1.0, 2),
        "body": {"rotation": cycle(L, 16, lambda ph: [1.5 * wave(2 * ph % 1.0, 0.2), 0, 0])},
        "head": {"rotation": cycle(L, 16, lambda ph: [2 * wave(ph, 0.4), 16 * wave(ph), 0])},
        "hood_peak": {"rotation": cycle(L, 16, lambda ph: [PK + 3 * wave(2 * ph % 1.0, 0.45), 0, -4 * wave(ph, 0.2)])},
        "arm_left": {"rotation": cycle(L, 16, lambda ph: [al[0] - 3 * wave(2 * ph % 1.0, 0.3), 0, al[2] - 3 * wave(2 * ph % 1.0)])},
        "arm_right": {"rotation": cycle(L, 16, lambda ph: [ar[0] + 1.5 * wave(2 * ph % 1.0, 0.3), ar[1], ar[2] + 1.5 * wave(2 * ph % 1.0)])},
        "void_wisp": wisp(L),
    }

    # ---- float_walk: glides forward leaning in, the free arm swings a little, the peak trails
    W = 1.2
    walk = {
        "root": float_bob(W, 0.8),
        "body": {"rotation": cycle(W, 8, lambda ph: [8, 3 * wave(ph), 0])},
        "head": {"rotation": cycle(W, 8, lambda ph: [-8, -3 * wave(ph), 0])},
        "hood_peak": {"rotation": cycle(W, 8, lambda ph: [PK - 12 + 4 * wave(ph, 0.3), 0, 0])},
        "arm_left": {"rotation": cycle(W, 8, lambda ph: [al[0] + 18 * wave(ph), 0, al[2]])},
        "arm_right": {"rotation": cycle(W, 8, lambda ph: [ar[0] - 4 * wave(ph), ar[1], ar[2]])},
        "void_wisp": wisp(W, 1),
    }

    # ---- cleave: two-handed reaping sweep (forward kinematics poses)
    C = 0.9
    cleave = {}
    for name, rest in (("body", Z), ("arm_right", ar), ("arm_left", al), ("scythe", sc)):
        keys = {0: rest, C: rest}
        keys.update({t: list(pose[name]) for t, pose in CLEAVE_PATH.items()})
        cleave[name] = keyed(keys)
    cleave["head"] = keyed({0: Z, 0.3: [-4, -20, 0], 0.5: [6, 6, 0], 0.62: [6, 18, 0], C: Z})
    cleave["hood_peak"] = keyed({0: [PK, 0, 0], 0.3: [PK + 4, 0, 8], 0.5: [PK - 6, 0, -10], 0.66: [PK - 2, 0, 6], C: [PK, 0, 0]})
    cleave["root"] = {"position": kf({0: Z, 0.3: [0, 1, 0], 0.5: [0, -1, -1], C: Z})}

    # ---- rift_cast: the evoker's spell pose with the left arm (raised out, weaving), the scythe
    # lifted forward in the right hand
    R = 1.2
    rift = {
        "arm_left": keyed({0: al, 0.3: [-20, 0, -120], 0.6: [-10, 0, -130], 0.9: [-20, 0, -120], R: al}),
        "arm_right": keyed({0: ar, 0.3: [-70, 0, 20], 0.9: [-75, 0, 22], R: ar}),
        "scythe": keyed({0: sc, 0.3: [70, 20, -10], 0.9: [75, 20, -10], R: sc}),
        "body": keyed({0: Z, 0.3: [-6, 0, 0], 0.9: [-6, 0, 0], R: Z}),
        "head": keyed({0: Z, 0.3: [-14, 0, 0], 0.9: [-16, 0, 0], R: Z}),
        "hood_peak": keyed({0: [PK, 0, 0], 0.3: [PK + 10, 0, 0], 0.9: [PK + 10, 0, 0], R: [PK, 0, 0]}),
        "root": {"position": kf({0: Z, 0.3: [0, 1.5, 0], 0.9: [0, 1.5, 0], R: Z})},
        "void_wisp": {"scale": kf({0: [1, 1, 1], 0.3: [1.4, 1.2, 1.4], 0.9: [1.4, 1.2, 1.4], R: [1, 1, 1]})},
    }

    # ---- death_mark: the left arm points at the victim, the head tilts
    M = 1.0
    mark = {
        "arm_left": keyed({0: al, 0.3: [-90, 8, 0], 0.8: [-92, 8, 0], M: al}),
        "body": keyed({0: Z, 0.3: [-4, -10, 0], 0.8: [-4, -10, 0], M: Z}),
        "head": keyed({0: Z, 0.3: [-6, 6, 14], 0.8: [-8, 6, 14], M: Z}),
        "hood_peak": keyed({0: [PK, 0, 0], 0.3: [PK + 4, 0, -8], 0.8: [PK + 4, 0, -8], M: [PK, 0, 0]}),
    }

    # ---- snare: the free arm flings out to the side and pulls back in, the body rocks
    S = 0.9
    snare = {
        "arm_left": keyed({0: al, 0.3: [-50, 0, -80], 0.6: [-60, 0, -5], S: al}),
        "arm_right": keyed({0: ar, 0.3: add(ar, [-10, 0, 12]), 0.6: add(ar, [-4, 0, 2]), S: ar}),
        "body": keyed({0: Z, 0.3: [-8, 8, 0], 0.6: [10, -6, 0], S: Z}),
        "head": keyed({0: Z, 0.3: [-8, 0, 0], 0.6: [8, 0, 0], S: Z}),
        "hood_peak": keyed({0: [PK, 0, 0], 0.3: [PK + 8, 0, 0], 0.6: [PK - 10, 0, 0], S: [PK, 0, 0]}),
    }

    # ---- siphon: both arms raised, the head thrown back, the reaper rises; the scythe is held up high
# beside the hood, snath upright, blade out to the right (rotation solved with forward kinematics)
    P = 1.7
    siphon = {
        "arm_left": keyed({0: al, 0.4: [-150, 0, 25], 1.4: [-155, 0, 28], P: al}),   # raised: +Z spreads out
        "arm_right": keyed({0: ar, 0.4: [-150, 0, -30], 1.4: [-155, 0, -33], P: ar}),
        "scythe": keyed({0: sc, 0.4: [91.1, -64.3, 55.1], 1.4: [96.5, -69.1, 47.5], P: sc}),  # snath upright beside the hood
        "body": keyed({0: Z, 0.4: [-12, 0, 0], 1.4: [-14, 0, 0], P: Z}),
        "head": keyed({0: Z, 0.4: [-25, 0, 0], 1.4: [-28, 0, 0], P: Z}),
        "hood_peak": keyed({0: [PK, 0, 0], 0.4: [PK + 18, 0, 0], 1.4: [PK + 20, 0, 0], P: [PK, 0, 0]}),
        "root": {"position": kf({0: Z, 0.4: [0, 3, 0], 1.4: [0, 3, 0], P: Z})},
        "void_wisp": {"scale": kf({0: [1, 1, 1], 0.4: [1.5, 1.3, 1.5], 1.4: [1.5, 1.3, 1.5], P: [1, 1, 1]})},
    }

    # ---- shadow_step: squashes into the floor, vanishes and comes back
    T = 0.7
    step = {
        "root": {"scale": kf({0: [1, 1, 1], 0.15: [1.3, 0.2, 1.3], 0.25: [0.01, 0.01, 0.01], 0.45: [0.01, 0.01, 0.01],
                              0.55: [1.3, 0.2, 1.3], T: [1, 1, 1]})},
        "void_wisp": {"scale": kf({0: [1, 1, 1], 0.15: [2.2, 1.5, 2.2], 0.55: [2.2, 1.5, 2.2], T: [1, 1, 1]})},
    }

    # ---- hurt: a short knock back, head and arms a beat behind
    def rattle(base, a):
        return keyed({0: base, 0.06: add(base, a), 0.14: add(base, [-x * 0.5 for x in a]),
                      0.22: add(base, [x * 0.2 for x in a]), 0.3: base})
    hurt = {"body": rattle(Z, [-10, 6, 0]), "head": rattle(Z, [-10, -6, 4]),
            "arm_left": rattle(al, [-10, 0, -10]), "arm_right": rattle(ar, [-6, 0, 6]),
            "hood_peak": rattle([PK, 0, 0], [12, 0, 0])}

    # ---- death: the vanilla fall onto the side while sinking to the ground; the arms go limp and
    # the scythe tips away
    D = 1.0
    fall = {0: Z}
    for i in range(1, 11):
        t = i / 10
        fall[round(t, 2)] = [0, 0, round(90 * min(1.0, _m.sqrt(t * 1.6 if t < 0.625 else 1.0)), 2)]
    death = {
        "root": {"rotation": kf(fall), "position": kf({0: Z, 0.3: [0, -2, 0], 0.62: [0, -5, 0], D: [0, -5, 0]})},
        "arm_left": keyed({0: al, 0.4: [-10, 0, -10], 0.7: [-20, 0, -6], D: [-18, 0, -6]}),
        "arm_right": keyed({0: ar, 0.4: [-20, 0, 12], 0.7: [-10, 0, 14], D: [-10, 0, 14]}),
        "scythe": keyed({0: sc, 0.4: add(sc, [10, 0, 10]), 0.7: add(sc, [30, 0, 20]), D: add(sc, [32, 0, 20])}),
        "head": keyed({0: Z, 0.3: [-14, 0, 0], 0.7: [6, 0, 0], D: [4, 0, 0]}),
        "hood_peak": keyed({0: [PK, 0, 0], 0.62: [PK, 0, 0], 0.8: [PK + 16, 0, 0], D: [PK + 12, 0, 0]}),
        "void_wisp": {"scale": kf({0: [1, 1, 1], 0.5: [1.4, 0.6, 1.4], 0.8: [0.01, 0.01, 0.01], D: [0.01, 0.01, 0.01]})},
    }
    return {"idle": clip(L, idle, loop=True), "float_walk": clip(W, walk, loop=True), "cleave": clip(C, cleave),
            "rift_cast": clip(R, rift), "death_mark": clip(M, mark), "snare": clip(S, snare),
            "siphon": clip(P, siphon), "shadow_step": clip(T, step), "hurt": clip(0.3, hurt),
            "death": {**clip(D, death), "loop": False}}  # entity is removed after 20 ticks


# ---------------------------------------------------------------------------------------- texture
# Flat Mojang-style cloth: base, fold shadow, lit edge, deep (inside/rag shadow).
CLOTH = {"deep": "#0c0814", "shade": "#191027", "base": "#281b45", "lit": "#38295d", "top": "#4a3778"}
TRIM = {"dark": "#5c0a1a", "base": "#8e1428", "lit": "#c42038", "hi": "#e8485a"}
EYE = {"outer": "#c0142c", "inner": "#ff4a5c"}
WOOD = ["#1e140c", "#2e1f12", "#43301c", "#5a4228"]          # dark, base, light, highlight
WRAP = ["#3a0812", "#6e1020", "#9a1a2e"]
IRON = ["#2a2a33", "#4a4a58", "#7a7a8c", "#b0b0c2"]
BLADE = ["#1a0b2c", "#2f1652", "#47237a", "#6a3cae", "#a27ae6", "#e2ccff"]  # outline .. glowing edge
WISP = ["#12081e", "#3a1866", "#8a50e0"]

_FACE = {(0, 0, -1): "north", (0, 0, 1): "south", (1, 0, 0): "west", (-1, 0, 0): "east",
         (0, 1, 0): "up", (0, -1, 0): "down"}

# ragged hem: how many of the two lowest rows are torn away, per face column
RAGS = {"north": [1, 0, 2, 0, 1, 2, 0, 1], "south": [0, 2, 1, 0, 2, 0, 1, 2],
        "west": [2, 0, 1, 2, 0, 1], "east": [1, 2, 0, 1, 0, 2]}


def _vanilla(model: VanillaModel, part: str, point, normal):
    best = model.locate(point, normal, only=[part])
    if best is None or best[0] > model.tolerance:
        return None, None, None, None
    _, p, face, lp = best
    u, v = p.texel(face, lp)
    u = min(max(int(u), 0), model.img.size[0] - 1)
    v = min(max(int(v), 0), model.img.size[1] - 1)
    c = model.img.getpixel((u, v))
    return (c if c[3] else None), u, v, face


def _shade(col, k: float):
    return (round(col[0] * k), round(col[1] * k), round(col[2] * k), 255)


# skeleton.png head front (u 8..15, v 8..15): the sockets are v 12, u 9-10 and 13-14
EYE_PIXELS = {(9, 12): "outer", (10, 12): "inner", (13, 12): "inner", (14, 12): "outer"}


def _skull(face, i, j, point, normal):
    col, u, v, vface = _vanilla(SKELETON, "head", point, normal)
    if col is None:
        return None
    if vface == "north" and (u, v) in EYE_PIXELS:
        return (_c(EYE[EYE_PIXELS[(u, v)]]), True)
    if vface == "north" and j <= 2:
        return _shade(col, 0.62 if j == 2 else 0.5)          # the hood's brim shades the brow
    if vface != "north":
        return _shade(col, 0.7)                               # sides sit in the hood's shadow
    return col


def _bone(part, point, normal):
    col, *_ = _vanilla(SKELETON, part, point, normal)
    return col


def _robe(face, i, j, w, h):
    """The illager robe (8x18x6): flat dark violet, folds in the skirt, a crimson stripe down the
    front, a crimson hem band and a torn hem; hollow at the bottom."""
    if face == "down":
        return None
    if face == "up":
        return _c(CLOTH["top"])
    rag = RAGS[face][i]
    if j >= h - rag:
        return None
    if j >= h - 2:
        return _c(CLOTH["shade"] if j == h - 1 or rag else CLOTH["base"])   # frayed rows below the band
    if j in (h - 4, h - 3):
        return _c(TRIM["lit"] if j == h - 4 else TRIM["base"])                 # crimson hem band
    if face == "north" and i in (3, 4):                                       # the stripe down the front
        if j == 0:
            return _c(TRIM["base"])
        if j % 4 == 2:
            return _c(TRIM["hi"] if i == 3 else TRIM["lit"])                 # small stitched marks
        return _c(TRIM["lit"] if i == 3 else TRIM["base"])
    if j == 0:
        return _c(CLOTH["lit"])                                               # the shoulder line
    if face == "north" and j == 1 and i in (2, 5):
        return _c(CLOTH["shade"])                                             # stripe edge seam
    folds = {"north": {1: "shade", 2: "lit", 6: "shade", 5: "lit"},
             "south": {2: "shade", 3: "lit", 5: "shade", 6: "lit"},
             "west": {2: "shade", 3: "lit"}, "east": {3: "shade", 2: "lit"}}[face]
    if j >= 8 and i in folds:
        k = folds[i]
        if k == "lit" and not 9 <= j <= h - 6:
            return _c(CLOTH["base"])
        return _c(CLOTH[k])
    if face == "south" and i in (3, 4) and 1 <= j <= 3:
        return _c(CLOTH["shade"])                                             # shadow of the hood's back
    return _c(CLOTH["base"])


def _hood(face, i, j, w, h):
    """Inflated head layer: open face framed by a crimson rim, flat cloth, a seam at the back."""
    if face == "north":
        if 1 <= i <= w - 2 and j >= 2:
            return None                                                       # the face opening
        if j == 0:
            return _c(CLOTH["lit"])
        if j == 1 or i in (0, w - 1):
            return _c(TRIM["lit"] if j <= 2 else TRIM["base"] if j < h - 1 else TRIM["dark"])
        return _c(CLOTH["base"])
    if face == "up":
        return _c(CLOTH["top"])
    if face == "down":
        return _c(CLOTH["deep"])
    if j == 0:
        return _c(CLOTH["lit"])
    if face == "south":
        if i in (3, 4) and j >= 2:
            return _c(CLOTH["shade"] if i == 4 else CLOTH["base"])            # centre seam
        return _c(CLOTH["base"] if j < h - 1 else CLOTH["shade"])
    front = i == 0 if face == "west" else i == w - 1                          # column at the opening
    if front:
        return _c(TRIM["base"] if j >= 2 else TRIM["lit"])
    if (i == 2 if face == "west" else i == w - 3) and j >= 3:
        return _c(CLOTH["shade"])                                             # one fold down the side
    return _c(CLOTH["base"] if j < h - 1 else CLOTH["shade"])


def _peak(face, i, j, w, h, size):
    if face == "up":
        return _c(CLOTH["top"])
    if face == "down":
        return _c(CLOTH["shade"])
    if j == 0:
        return _c(CLOTH["lit"])
    if size == (4, 2, 4) and face in ("north", "south") and i == 2:
        return _c(CLOTH["shade"])
    return _c(CLOTH["base"])


def _sleeve(face, i, j, w, h):
    if face == "down":
        return _c(CLOTH["deep"])                                              # inside of the open sleeve
    if face == "up":
        return _c(CLOTH["top"])
    if j == h - 1:
        return _c(TRIM["base"] if i % 3 else TRIM["lit"])                      # crimson cuff
    if j == 0:
        return _c(CLOTH["lit"])
    if i == 1 and j >= 2:
        return _c(CLOTH["shade"])
    return _c(CLOTH["base"])


def _snath(face, j, y):
    """Dark wood like a scaled-up stick, two crimson grip wraps (lower grip round the right fist,
    upper grip GRIP px higher for the left fist)."""
    if face in ("up", "down"):
        return _c(WOOD[2])
    lower = FIST - 1 <= y <= FIST + 1
    upper = FIST + GRIP - 1 <= y <= FIST + GRIP + 1
    if lower or upper:
        return _c(WRAP[2] if (y + (face in ("west", "east"))) % 2 else WRAP[1])
    lit = face in ("north", "west")
    if y % 7 == 3:
        return _c(WOOD[0])                                                    # knot / grain mark
    return _c(WOOD[2] if lit else WOOD[1])


def _collar(face, j):
    if face == "up":
        return _c(IRON[3])
    if face == "down":
        return _c(IRON[0])
    return _c(IRON[2] if j == 0 else IRON[1])


def _blade(face, y, z, cube):
    """Stair-stepped blade, 1 px thick: dark outline spine, violet body, glowing lower edge."""
    (_, y0, z0), (_, sy, sz) = cube["origin"], cube["size"]
    top, bottom = y0 + sy - 1, y0
    if face == "down":
        return (_c(BLADE[5]), True)
    if face == "up":
        return _c(BLADE[1])
    if face in ("north", "south"):
        return (_c(BLADE[4]), True) if y == bottom else _c(BLADE[1])
    if y == bottom:
        return (_c(BLADE[5]), True)                                           # the cutting edge
    if y == bottom + 1:
        return (_c(BLADE[4]), True) if sy > 2 else _c(BLADE[3])
    if y == top:
        return _c(BLADE[0] if z < -12 else BLADE[1])                          # dark spine outline
    return _c(BLADE[3] if (y + z) % 3 == 0 else BLADE[2])                     # diagonal facet glints


def _wisp(face, i, j):
    if face == "down":
        return (_c(WISP[2]), True) if (i + j) % 3 == 0 else _c(WISP[1])
    if face == "up":
        return _c(WISP[0])
    return (_c(WISP[2]), True) if j == 1 and i % 3 == 1 else _c(WISP[1] if j == 1 else WISP[0])


def _material(p, cube, name):
    if not TAGS:
        bones()
    kind, part = TAGS.get(_key(name, cube["origin"], cube["size"], cube.get("inflate", 0)), ("?", ""))
    for tx, ty, point, normal in _texels(cube):
        face = _FACE[tuple(normal)]
        uv = cube["uv"][face]
        i, j = tx - int(uv["uv"][0]), ty - int(uv["uv"][1])
        w, h = int(uv["uv_size"][0]), int(uv["uv_size"][1])
        y, z = _m.floor(point[1] - (1e-6 if normal[1] > 0 else 0)), _m.floor(point[2] - (1e-6 if normal[2] > 0 else 0))
        if kind == "skull":
            out = _skull(face, i, j, point, normal)
        elif kind == "bone":
            out = _bone(part, point, normal)
        elif kind == "robe":
            out = _robe(face, i, j, w, h)
        elif kind == "hood":
            out = _hood(face, i, j, w, h)
        elif kind == "peak":
            out = _peak(face, i, j, w, h, tuple(cube["size"]))
        elif kind == "sleeve":
            out = _sleeve(face, i, j, w, h)
        elif kind == "snath":
            out = _snath(face, j, y)
        elif kind == "collar":
            out = _collar(face, j)
        elif kind == "blade":
            out = _blade(face, y, z, cube)
        elif kind == "wisp":
            out = _wisp(face, i, j)
        else:
            out = None
        colour, glow = out if isinstance(out, tuple) and len(out) == 2 and not isinstance(out[0], int) else (out, False)
        if colour is None:
            continue
        p.img.putpixel((tx, ty), colour)
        if glow:
            p.glow.putpixel((tx, ty), colour)


SPEC = {
    "name": "Void Reaper", "name_de": "Leerensensenmann", "faction": "Void",
    "summary": "Schwebender Kapuzenschnitter der Leere: ein Vanilla-Skelett mit karmesinrot glühenden Augen in einer dunklen Illager-Robe mit Kapuze, ohne Beine, die Robe unten zerfetzt. Führt eine klobige Sense; spaltet mit beidhändigem Schwung, öffnet Risse, markiert Opfer, saugt Leben und verschwindet im Schatten.",
    "abilities": ["Sensenspalter (Cleave)", "Leerenriss", "Todesmal", "Fesselschlinge", "Lebensentzug (Siphon)", "Schattenschritt"],
    "sounds": [], "triggers": ["cleave", "rift_cast", "death_mark", "snare", "siphon", "shadow_step"],
    "density": 1, "post_geo": post_geo, "bones": bones, "clips": clips, "clips_absolute": True, "scale": 1.0,
    "bounds": (2, 3), "materials": [("*", _material)],
}
