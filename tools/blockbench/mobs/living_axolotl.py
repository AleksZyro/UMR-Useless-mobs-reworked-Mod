"""Living Axolotl (V2 rules, docs/UMR_V2_PLAN.md; rework 28.11.2026).

Natural reference (Ambystoma mexicanum, leucistic like the vanilla "lucy" variant): a broad, flat
head that is wider than the body, a wide smiling mouth whose corners run back under the small dark
eyes, three feathery external gill rami per side on deep red stalks fanning out behind the head,
soft smooth skin with costal grooves along the flanks, a low dorsal fin crest that starts behind
the head and grows into a tall, laterally flat tail fin (with a smaller ventral fin), short limbs
with four splayed toes in front and five behind.

Build (faces -Z, left = +X, vanilla 1.20.1 AxolotlModel proportions: 8 px head, 10 px body, 12 px
tail): cranium + rounded snout step, hinged jaw, torso and narrower hips (so the body undulates in
two segments), gill rami as a stalk cube with a feathered frond plane, legs in upper/lower parts
with flat splayed feet, tail muscle in two tapering segments with the fin as a cut-out plane.
Texture at vanilla density (1 texel per model pixel), painted by rules: light from above, darker
undersides and seams, deliberate costal grooves and fin rays, exact eye/mouth pixels. Only the
face (eyes with highlight, smile) and the fine gill filaments and toes use 2 texels per pixel.
Gaits: walk (salamander S-bend with diagonal legs), swim (legs folded back, a travelling wave runs
from the shoulders through the hips into the tail, gills stream back).
"""
from __future__ import annotations

import math

from surface import hexc, surface_material
from umr_mob import Bone, box, clip, cycle, death_topple, hurt_flinch, kf, mirror, strike, wave

# skin ramp (leucistic pink), light -> dark
HI, SKIN, MID, SHADE, DEEP = "#fcd8ec", "#fbc6e4", "#f2acd4", "#e08cbf", "#c8629e"
TOP, DORSAL = "#f4b3d8", "#e89ac6"  # back: reads light under top light, pigmented along the spine
BELLY, SEAM = "#e9a2cb", "#b8508c"
# gills: stalk/rachis deep red, filaments red-pink with bright tips
STALK_TOP, STALK, STALK_LOW = "#b93473", "#9a2765", "#741c4e"
FIL_DARK, FIL_MID, FIL, FIL_LIGHT = "#a82b6a", "#c43a77", "#d94884", "#f06f9c"
# fins: paler, translucent-looking skin with rays
FIN_HI, FIN, FIN_RAY, FIN_LOW = "#fdeaf5", "#f8cde6", "#eab0d3", "#e7a4cb"
EYE, EYE_HI, LIP, LIP_DEEP = "#170b12", "#f3e6ee", "#a8407c", "#7c2357"

GILLS = ((5.5, 44, 34), (4.6, 22, 46), (3.7, 2, 56))  # (base y, lift X, outward Y) per ramus
FRONT_Z, BACK_Z = -2.5, 5.5
LEG_SPLAY = 25
DROP = 1.0


# ---------------------------------------------------------------- model
def bones() -> list[Bone]:
    core = [
        Bone("root", None, (0, 4, 0)),  # pivot at mid-body height: the death roll keeps it on the ground
        Bone("body", "root", (0, 4, 0), cubes=[box(-3.5, 2, -4, 7, 4, 8)]),
        Bone("dorsal_fin", "body", (0, 6, 0), cubes=[box(0, 5, -3, 0, 3, 7)]),
        Bone("hips", "body", (0, 4, 4), cubes=[box(-2.5, 2.5, 4, 5, 3, 3), box(0, 5, 4, 0, 3, 3)]),
        # broad flat head: cranium wider than the body, a one-pixel rounded snout step in front
        Bone("head", "body", (0, 4.5, -4), cubes=[box(-4.5, 3, -8, 9, 3, 4), box(-3.5, 3, -9, 7, 3, 1)]),
        Bone("jaw", "head", (0, 3, -4.5), cubes=[box(-3.5, 2, -9, 7, 1, 5)]),
        Bone("tail", "hips", (0, 4, 7), cubes=[box(-1.5, 3, 7, 3, 2, 5), box(0, 1, 7, 0, 7, 5)]),
        # tail tip: the muscle stays on the pixel grid (y 3..5, the same axis as the fin) and ends at
        # z 16; the fin plane runs on past it and closes symmetrically around the axis at z 19
        Bone("tail_2", "tail", (0, 4, 12), cubes=[box(-1, 3, 12, 2, 2, 4), box(0, 1, 12, 0, 7, 7)]),
    ]
    left: list[Bone] = []
    for k, (y, rx, ry) in enumerate(GILLS):  # three gill rami per side: stalk + feathered frond plane
        stalk = f"gill_left_{k}"
        left += [Bone(stalk, "head", (4, y, -5.5), rotation=(rx, ry, 0), cubes=[box(3.5, y - 0.5, -5.5, 1, 1, 4)]),
                 Bone(f"{stalk}_fronds", stalk, (4, y, -5.5), cubes=[box(4, y - 1.5, -4.5, 0, 3, 5)])]
    # front leg on the torso, hind leg on the hips; upper sideways, lower down, flat splayed foot
    for label, parent, z, x in (("front", "body", FRONT_Z, 3.5), ("back", "hips", BACK_Z, 2.5)):
        upper = f"leg_{label}_left"
        foot = box(x + 0.5, 0.8, z - 2, 3, 0, 3) if label == "front" else box(x + 0.5, 0.8, z - 1.5, 3, 0, 3)
        # the forearm/shank splays outward (elbows out like a crawling salamander); the foot is
        # rotated back so it lies flat on the ground
        left += [Bone(upper, parent, (x, 3, z), cubes=[box(x, 2.5, z - 0.5, 2, 1, 1)]),
                 Bone(f"{upper}_lower", upper, (x + 1.5, 3, z), rotation=(0, 0, -LEG_SPLAY),
                      cubes=[box(x + 1, 0.75, z - 0.5, 1, 2, 1)]),
                 Bone(f"paw_{label}_left", f"{upper}_lower", (x + 1.5, 0.75, z), rotation=(0, 0, LEG_SPLAY),
                      cubes=[foot])]
    # authored with the ground at y = DROP; the whole rig sits DROP lower so the belly hangs just
    # above the ground (painting shifts back, see _paint)
    out = []
    for b in core + left + mirror(left):
        out.append(Bone(b.name, b.parent, (b.pivot[0], b.pivot[1] - DROP, b.pivot[2]), b.rotation,
                        [((c[0][0], c[0][1] - DROP, c[0][2]),) + tuple(c[1:]) for c in b.cubes]))
    return out


# ---------------------------------------------------------------- texture
def _seg_dist(px, pz, ax, az, bx, bz) -> float:
    vx, vz = bx - ax, bz - az
    t = max(0.0, min(1.0, ((px - ax) * vx + (pz - az) * vz) / (vx * vx + vz * vz)))
    return math.hypot(px - ax - t * vx, pz - az - t * vz)


def _fin_top(z: float) -> float:
    """Upper edge of the continuous dorsal crest + tail fin (model y over model z)."""
    if z < -2:
        return 6.0
    if z < 2:
        return 7.0
    if z < 11:
        return 8.0
    return 8.0 - (z - 11) * 3.0 / 8  # tapers to y 5 at the tip: two rows centred on the axis


def _fin_bottom(z: float) -> float:
    """Lower edge of the ventral tail fin."""
    if z < 9:
        return 3.0
    if z < 12:
        return 3.0 - (z - 9) / 3
    return 2.0 + (z - 12) / 7  # a shallow ventral lobe that closes back to the axis (y 3) at the tip


def _fin(p, n, axis_y: float):
    x, y, z = p
    top, bot = _fin_top(z), _fin_bottom(z)
    if y > top or y < bot:
        return None
    edge = y > top - 1 or y < bot + 1 or z > 18
    if edge:  # pale, translucent-looking margin
        return hexc(FIN_HI if y > axis_y else FIN)
    d = abs(y - axis_y)
    ray = int(math.floor(z)) % 3 == 0 and d > 1.2  # faint fin rays, one every three pixels
    if y < axis_y:
        return hexc(FIN_LOW if ray else FIN)
    return hexc(FIN_RAY if ray else FIN)


def _skin(p, n, lo, hi, grooves: bool = False, x_half: float = 3.5):
    """Body skin: light from above, darker flanks downward, belly in shadow, a darker dorsal band."""
    x, y, z = p
    if n[1] < 0:
        return hexc(BELLY)
    if n[1] > 0:
        ax = abs(x)
        if ax < 1.0:
            return hexc(DORSAL)  # subtle dorsal pigmentation along the spine
        return hexc(SKIN if ax > x_half - 0.5 else TOP)
    if n[2] != 0:
        return hexc(SHADE)  # front/back caps sit in the seams
    t = (y - lo) / max(1e-6, hi - lo)
    if t < 0.25:
        return hexc(SHADE)
    if grooves and t < 0.75 and int(math.floor(z)) % 2 == 0:
        return hexc(MID)  # costal grooves: vertical folds along the flank
    return hexc(SKIN)


def _head(p, n):
    x, y, z = p
    ax = abs(x)
    eye_z = -8.0 <= z <= -7.0
    if n[1] > 0:  # top
        if ax > 3.5 and eye_z:
            return hexc(EYE)  # the eye bead seen from above
        if ax > 3.5 and -7.0 < z <= -6.0:
            return hexc(SHADE)  # lid fold behind the eye
        if ax < 1.0 and z > -7:
            return hexc(DORSAL)
        return hexc(SKIN if 2.5 < ax < 3.5 or z < -8 else TOP)
    if n[1] < 0:
        return hexc(BELLY)
    if n[2] < 0:  # front: snout face (x within 3.5) and the cranium corners
        if ax > 3.5:  # cranium corner: eye on top, mouth corner below
            if y > 5.0:
                return hexc(EYE)
            if 3.5 < y < 4.0:
                return hexc(LIP)
            return hexc(SKIN if y > 4.0 else MID)
        if y < 3.5 and ax < 2.5:
            return hexc(LIP_DEEP if ax < 1.5 else LIP)  # the wide smile, deepest in the middle
        if 3.5 < y < 4.0 and 2.5 <= ax <= 3.5:
            return hexc(LIP)  # mouth corners curl up
        if y < 3.5:
            return hexc(MID)
        if y > 5.5 and 1.0 < ax < 1.5:
            return hexc(MID)  # nostrils (tiny, barely visible like the real ones)
        return hexc(HI if y > 5.0 else SKIN)
    if n[2] > 0:
        return hexc(SHADE)
    # sides (2 texels per pixel): eye with highlight, smile running back under it, gill base
    if eye_z and y > 5.0:
        if z < -7.5 and y > 5.5:
            return hexc(EYE_HI)
        return hexc(EYE)
    if -7.0 < z <= -6.5 and y > 5.0:
        return hexc(MID)  # lid fold behind the eye
    mouth_y = 3.5 + max(0.0, (z + 8.0)) * 0.25
    if z < -6.0 and mouth_y <= y < mouth_y + 0.5:
        return hexc(LIP)
    if z > -5.0 and 3.5 < y < 5.5:
        return hexc(DEEP if z > -4.5 else SHADE)  # where the gill stalks root
    if y < 4.0:
        return hexc(MID)
    return hexc(SKIN)


def _fronds(bone: str, p, n):
    """Feathered gill ramus: a deep red rachis, filaments slanting back with bright tips."""
    k = int(bone.split("_")[2])
    x, y, z = p
    base_y = GILLS[k][0]
    s = z + 4.5  # distance along the ramus from its root (0..5)
    d = y - base_y
    ad = abs(d)
    reach = min(1.5, 0.6 + s * 0.6) if s < 4.0 else 1.5 - (s - 4.0) * 1.0
    if ad > reach:
        return None
    if ad < 0.5:
        return hexc(FIL_DARK)  # rachis
    col = math.floor(s * 2) % 2  # neighbouring filaments alternate in tone
    if ad > reach - 0.5:
        if col:
            return None  # free filament tips: a fringed edge
        return hexc(FIL_LIGHT if d > 0 else FIL)
    return hexc(FIL if col == 0 else FIL_MID)


def _foot(bone: str, p, n):
    x, y, z = p
    ax = abs(x)
    front = "front" in bone
    wx, wz = (5.0, FRONT_Z + 0.3) if front else (4.0, BACK_Z)
    # toe directions (angle from -z towards +x): four forward-outward, five fanning outward-back
    angles = (-30, 5, 40, 75) if front else (15, 50, 85, 120, 155)
    length = 1.35 if front else 1.45
    if n[1] < 0:
        colour = BELLY
    else:
        colour = None
    best = 9.0
    tip = False
    for a in angles:
        r = math.radians(a)
        tx, tz = wx + math.sin(r) * length, wz - math.cos(r) * length
        dist = _seg_dist(ax, z, wx, wz, tx, tz)
        if dist < best:
            best = dist
            tip = math.hypot(ax - tx, z - tz) < 0.45
    palm = math.hypot(ax - wx, z - wz) < 0.75
    if not palm and best > 0.3:
        return None
    if colour:
        return hexc(colour)
    if palm:
        return hexc(SKIN)
    return hexc(HI if tip else MID)


def _paint(bone: str, p, n):
    x, y, z = p
    y += DROP  # back into the authoring frame of bones()
    p = (x, y, z)
    ax = abs(x)
    if bone == "body":
        if n[2] < 0 or n[2] > 0:
            return hexc(SHADE)
        if n[1] == 0 and z < -3.0:
            return hexc(MID if y > 3 else SHADE)  # neck seam behind the head
        return _skin(p, n, 2, 6, grooves=True)
    if bone in ("dorsal_fin", "hips") and ax < 0.01 and n[0] != 0:
        return _fin(p, n, 4.0)
    if bone == "hips":
        return _skin(p, n, 2.5, 5.5, grooves=True, x_half=2.5)
    if bone == "head":
        return _head(p, n)
    if bone == "jaw":
        if n[1] > 0:
            return hexc(LIP_DEEP)  # mouth floor, only seen when it opens
        if n[1] < 0:
            return hexc(BELLY)
        if n[2] < 0:
            return hexc(SKIN if y > 2.5 else MID)  # pale chin below the lip line
        return hexc(MID if y > 2.5 else SHADE)
    if bone in ("tail", "tail_2"):
        if ax < 0.01 and n[0] != 0:
            return _fin(p, n, 4.0)
        if n[1] > 0:
            return hexc(MID)
        if n[1] < 0:
            return hexc(BELLY)
        if n[2] != 0:
            return hexc(SHADE)
        # tail muscle with faint myomere folds
        lo, hi = 3, 5
        return hexc(MID if (y - lo) / (hi - lo) < 0.5 else SKIN)
    if bone.endswith("_fronds"):
        return _fronds(bone, p, n)
    if bone.startswith("gill_"):
        if n[1] > 0:
            return hexc(STALK_TOP)
        if n[1] < 0:
            return hexc(STALK_LOW)
        return hexc(STALK)
    if bone.startswith("paw_"):
        return _foot(bone, p, n)
    if bone.startswith("leg_"):
        if n[1] > 0:
            return hexc(SKIN)
        if n[1] < 0:
            return hexc(SHADE)
        return hexc(MID if y > 1.5 else SHADE)
    return hexc(SKIN)


# ---------------------------------------------------------------- animation
GILL_NAMES = [f"gill_{side}_{k}" for side in ("left", "right") for k in range(3)]


def _gills(period: float, amp: float, back: float = 0.0, steps: int = 12) -> dict:
    """Gill rami flutter; ``back`` > 0 folds them back towards the body (streamlined)."""
    out = {}
    for k in range(3):
        for side, s in (("left", 1), ("right", -1)):
            out[f"gill_{side}_{k}"] = {"rotation": cycle(period, steps, lambda ph, k=k, s=s: [
                amp * 0.6 * wave(ph, 0.12 * k) - back * 0.3 * (1 - k),
                s * (-back + amp * 0.5 * wave(ph, 0.25 + 0.12 * k)), 0])}
    return out


def _wave_spine(period: float, amps: dict[str, float], lag: float, steps: int = 12) -> dict:
    """Travelling (lag > 0) or standing (lag = 0) yaw wave along head -> body -> hips -> tail."""
    out = {}
    for i, (bone, a) in enumerate(amps.items()):
        out[bone] = {"rotation": cycle(period, steps, lambda ph, a=a, i=i: [0, a * wave(ph, -lag * i), 0])}
    return out


def clips() -> dict:
    idle = _gills(2.4, 7)
    idle["body"] = {"scale": cycle(2.4, 12, lambda ph: [1 + 0.02 * wave(ph), 1 + 0.03 * wave(ph), 1])}
    idle["tail"] = {"rotation": cycle(4.8, 12, lambda ph: [0, 5 * wave(ph), 0])}
    idle["tail_2"] = {"rotation": cycle(4.8, 12, lambda ph: [0, 8 * wave(ph, -0.15), 0])}
    idle["head"] = {"rotation": cycle(4.8, 12, lambda ph: [2 * wave(ph, 0.3), 6 * wave(ph), 0])}
    idle["jaw"] = {"rotation": cycle(2.4, 12, lambda ph: [2.5 * max(0.0, wave(ph, 0.1)), 0, 0])}  # buccal pumping

    period = 0.9  # salamander walk: shoulders and hips bend opposite, diagonal legs step together
    walk = _gills(period, 8)
    walk.update(_wave_spine(period, {"head": -7, "body": 10, "hips": -14, "tail": -12, "tail_2": -14}, 0.08))
    for leg, off, s in (("front_left", 0.0, 1), ("back_right", 0.0, -1), ("front_right", 0.5, -1), ("back_left", 0.5, 1)):
        # leg swings forward (negative Y on the left) while it is lifted (negative Z on the left)
        walk[f"leg_{leg}"] = {"rotation": cycle(period, 12, lambda ph, o=off, s=s: [
            0, s * -30 * wave(ph, o), s * -16 * max(0.0, wave(ph, o + 0.25))])}
        walk[f"leg_{leg}_lower"] = {"rotation": cycle(period, 12, lambda ph, o=off, s=s: [
            0, 0, s * 14 * max(0.0, wave(ph, o + 0.25))])}

    sp = 1.0  # swim: legs folded back against the flanks, a travelling wave drives head to tail tip
    swim = _gills(sp / 2, 6, back=26)
    swim.update(_wave_spine(sp, {"head": -5, "body": 7, "hips": 14, "tail": 22, "tail_2": 30}, 0.12))
    for side, s in (("left", 1), ("right", -1)):
        for label in ("front", "back"):
            leg = f"leg_{label}_{side}"
            swim[leg] = {"rotation": cycle(sp, 12, lambda ph, s=s: [0, s * (68 + 4 * wave(ph)), s * -6])}
            swim[f"{leg}_lower"] = {"rotation": cycle(sp, 12, lambda ph, s=s: [0, 0, s * -78])}

    # bite: the vanilla melee hit triggers "attack" when the damage lands, so the wind-up is a
    # single tick, the snap lands at 0.1 s, then a salamander head-shake tug and a settle
    from mobs._marine_motion import env, loop_track, track, venv
    bite = {"head": {"rotation": track(0.5, venv([(0, [0, 0, 0]), (0.04, [-12, 0, 0], "out"), (0.1, [10, 0, 0], "snap"),
                                                   (0.18, [2, 8, 0]), (0.26, [3, -7, 0]), (0.34, [1, 3, 0]), (0.5, [0, 0, 0])]))},
            "jaw": {"rotation": track(0.5, venv([(0, [0, 0, 0]), (0.04, [30, 0, 0], "out"), (0.1, [0, 0, 0], "snap"),
                                                  (0.36, [0, 0, 0]), (0.42, [6, 0, 0]), (0.5, [0, 0, 0])]))},
            "body": {"rotation": track(0.5, venv([(0, [0, 0, 0]), (0.04, [3, 0, 0]), (0.1, [-3, 0, 0], "snap"), (0.26, [0, -3, 0]), (0.5, [0, 0, 0])])),
                     "position": track(0.5, venv([(0, [0, 0, 0]), (0.1, [0, 0, -1.5], "snap"), (0.3, [0, 0, -0.5]), (0.5, [0, 0, 0])]))},
            "tail": {"rotation": track(0.5, venv([(0, [0, 0, 0]), (0.14, [0, -8, 0]), (0.3, [0, 6, 0]), (0.5, [0, 0, 0])]))},
            "tail_2": {"rotation": track(0.5, venv([(0, [0, 0, 0]), (0.18, [0, -12, 0]), (0.34, [0, 8, 0]), (0.5, [0, 0, 0])]))}}
    # bubble shot: the water bolt leaves on the trigger tick, so the cheeks puff for one tick and
    # the mouth pops open at 0.1 s with the gills flaring, then it gulps and settles
    bubble = {"head": {"rotation": track(0.7, venv([(0, [0, 0, 0]), (0.05, [-8, 0, 0], "out"), (0.1, [6, 0, 0], "snap"), (0.3, [2, 0, 0]), (0.7, [0, 0, 0])]))},
              "jaw": {"rotation": track(0.7, venv([(0, [0, 0, 0]), (0.05, [12, 0, 0]), (0.1, [40, 0, 0], "snap"), (0.3, [30, 0, 0]),
                                                    (0.45, [4, 0, 0]), (0.52, [8, 0, 0]), (0.7, [0, 0, 0])]))},
              "body": {"scale": track(0.7, venv([(0, [1, 1, 1]), (0.05, [1.08, 1.1, 1], "out"), (0.12, [0.95, 0.94, 1], "snap"), (0.4, [1.01, 1.01, 1]), (0.7, [1, 1, 1])])),
                       "position": track(0.7, venv([(0, [0, 0, 0]), (0.12, [0, 0, 0.8], "snap"), (0.4, [0, 0, 0.2]), (0.7, [0, 0, 0])]))}}
    flare_ = env([(0, 0), (0.1, 1, "snap"), (0.35, 0.6), (0.7, 0)])
    for k in range(3):
        for side, s in (("left", 1), ("right", -1)):
            bubble[f"gill_{side}_{k}"] = {"rotation": track(0.7, lambda t, k=k, s=s: [
                -6 * flare_(t), s * (14 + 4 * k) * flare_(t) + s * 4 * flare_(t) * math.sin(2 * math.pi * (t / 0.2 - 0.12 * k)), 0])}
    hurt = hurt_flinch("body", 12)
    death = death_topple("root", lift=0, roll=180, length=1.0)
    for name in GILL_NAMES:  # the rami go limp and lie back
        s = 1 if "_left" in name else -1
        death["bones"][name] = {"rotation": kf({0: [0, 0, 0], 0.6: [0, s * -20, 0], 1.0: [-12, s * -24, 0]})}
    death["bones"]["tail"] = {"rotation": kf({0: [0, 0, 0], 0.5: [0, 18, 0], 1.0: [0, 10, 0]})}
    death["bones"]["tail_2"] = {"rotation": kf({0: [0, 0, 0], 0.5: [0, 24, 0], 1.0: [0, 16, 0]})}
    death["bones"]["jaw"] = {"rotation": kf({0: [0, 0, 0], 0.6: [14, 0, 0], 1.0: [10, 0, 0]})}
    # play dead (vanilla Axolotl.isPlayingDead, about 10 s): it flops onto its side, the legs hang
    # limp, the gills fold flat, the tail lies curled; only a slow shallow breath and the odd gill twitch
    PD = 4.0
    play_dead = {"root": {"rotation": loop_track(PD, lambda t: [0, 0, -84]),
                          "position": loop_track(PD, lambda t: [0, 1.4, 0])},
                 "body": {"scale": loop_track(PD, lambda t: [1 + 0.012 * math.sin(2 * math.pi * t / PD), 1 + 0.015 * math.sin(2 * math.pi * t / PD), 1])},
                 "head": {"rotation": loop_track(PD, lambda t: [4, -6, 0])},
                 "jaw": {"rotation": loop_track(PD, lambda t: [7, 0, 0])},
                 "tail": {"rotation": loop_track(PD, lambda t: [0, 14, 0])},
                 "tail_2": {"rotation": loop_track(PD, lambda t: [0, 20, 0])}}
    twitch = env([(0, 0), (2.6, 0), (2.7, 1, "out"), (2.9, 0), (PD, 0)])
    for k in range(3):
        for side, s in (("left", 1), ("right", -1)):
            play_dead[f"gill_{side}_{k}"] = {"rotation": loop_track(PD, lambda t, k=k, s=s: [
                -10 - 4 * k, s * (-26 + (5 if k == 1 else 2) * twitch(t)), 0])}
    for leg, s, back in (("front_left", 1, -1), ("front_right", -1, -1), ("back_left", 1, 1), ("back_right", -1, 1)):
        play_dead[f"leg_{leg}"] = {"rotation": loop_track(PD, lambda t, s=s, b=back: [0, s * 18 * b, s * 10])}
        play_dead[f"leg_{leg}_lower"] = {"rotation": loop_track(PD, lambda t, s=s: [0, 0, s * 12])}
    intro, get_up = _play_dead_transitions(play_dead)
    return {"idle": clip(4.8, idle, loop=True), "walk": clip(period, walk, loop=True), "swim": clip(sp, swim, loop=True),
            "attack": clip(0.5, bite), "bubble": clip(0.7, bubble), "hurt": hurt, "death": death,
            "play_dead": clip(PD, play_dead, loop=True),
            "play_dead_intro": clip(PD_IN, intro), "play_dead_end": clip(PD_OUT, get_up)}


PD_IN, PD_OUT = 0.55, 0.6


def _play_dead_transitions(play_dead: dict) -> tuple[dict, dict]:
    """Flop-over intro (LivingAxolotlEntity plays it, then loops play_dead) and the get-up when
    play-dead ends; the intro ends exactly on play_dead's first frame, the get-up starts there and
    ends in the neutral pose the loops start from (GeckoLib blends from there into idle/swim).

    Intro (0.55 s): a small lean the other way (anticipation), it tips over (accelerating), lands
    on its side past the rest angle with a little bounce of the body, the legs flail once and go
    limp, the gills fold flat, the tail curls last. Get-up (0.6 s): a gill twitch, a push with the
    legs, it rolls back upright (slight overshoot), the gills flare open again and settle."""
    from mobs._marine_motion import env, track, venv

    def first(keys: dict) -> list[float]:
        return list(keys[min(keys, key=float)])

    pd0 = {b: {ch: first(k) for ch, k in chans.items()} for b, chans in play_dead.items()}
    roll_in = venv([(0, [0, 0, 0]), (0.1, [0, 0, 7], "out"), (0.32, [0, 0, -94], "in"), (0.42, [0, 0, -80], "out"),
                    (PD_IN, pd0["root"]["rotation"])])
    lift_in = venv([(0, [0, 0, 0]), (0.1, [0, 0.2, 0], "out"), (0.32, [0, 1.8, 0], "in"), (0.42, [0, 1.2, 0], "out"),
                    (PD_IN, pd0["root"]["position"])])
    roll_out = venv([(0, pd0["root"]["rotation"]), (0.12, [0, 0, -88], "out"), (0.38, [0, 0, 6], "io"),
                     (0.48, [0, 0, -2]), (PD_OUT, [0, 0, 0])])
    lift_out = venv([(0, pd0["root"]["position"]), (0.12, [0, 1.6, 0], "out"), (0.38, [0, 0.2, 0], "io"),
                     (0.46, [0, -0.15, 0]), (PD_OUT, [0, 0, 0])])
    # share of the way into the limp pose per body part: (intro envelope, get-up envelope)
    legs_in = env([(0, 0), (0.18, -0.15, "out"), (0.32, 1.25, "io"), (0.42, 0.9), (PD_IN, 1)])
    legs_out = env([(0, 1), (0.1, 1.1, "out"), (0.3, -0.35, "io"), (0.44, 0.1), (PD_OUT, 0)])
    gills_in = env([(0, 0), (0.12, -0.2, "out"), (0.38, 1.1, "io"), (PD_IN, 1)])
    gills_out = env([(0, 1), (0.06, 0.85, "out"), (0.14, 1), (0.42, -0.4, "io"), (0.52, 0.1), (PD_OUT, 0)])
    tail_in = env([(0, 0), (0.22, 0.1), (0.44, 1.15, "io"), (PD_IN, 1)])
    tail_out = env([(0, 1), (0.2, 0.9), (0.44, -0.25, "io"), (PD_OUT, 0)])
    head_in = env([(0, 0), (0.1, -0.3, "out"), (0.36, 1.1, "io"), (PD_IN, 1)])
    head_out = env([(0, 1), (0.16, 1.1), (0.4, -0.2, "io"), (PD_OUT, 0)])

    def group(bone: str):
        if bone.startswith("leg_"):
            return legs_in, legs_out
        if bone.startswith("gill_"):
            return gills_in, gills_out
        if bone.startswith("tail"):
            return tail_in, tail_out
        return head_in, head_out

    intro, get_up = {}, {}
    for bone, chans in pd0.items():
        for ch, v in chans.items():
            n = [1.0, 1.0, 1.0] if ch == "scale" else [0.0, 0.0, 0.0]
            if bone == "root":
                fi, fo = (roll_in, roll_out) if ch == "rotation" else (lift_in, lift_out)
            else:
                ei, eo = group(bone)
                fi = lambda t, v=v, n=n, e=ei: [a + (b - a) * e(t) for a, b in zip(n, v)]
                fo = lambda t, v=v, n=n, e=eo: [a + (b - a) * e(t) for a, b in zip(n, v)]
            ki, ko = track(PD_IN, fi, 0.025), track(PD_OUT, fo, 0.025)
            ki[max(ki, key=float)] = list(v)        # exact seam with play_dead's first frame
            ko[min(ko, key=float)] = list(v)
            ko[max(ko, key=float)] = n
            intro.setdefault(bone, {})[ch] = ki
            get_up.setdefault(bone, {})[ch] = ko
    return intro, get_up


# vanilla texel density everywhere; the face (eyes with a highlight, smile), the gill filaments and
# the splayed toes get 2 texels per pixel ("density" 2 only selects the per-face UV path)
_FACES = ("north", "south", "east", "west", "up", "down")
_FINE = {"head:north", "head:east", "head:west", "jaw:north"}
_FINE |= {f"gill_{s}_{k}_fronds:{f}" for s in ("left", "right") for k in range(3) for f in ("east", "west")}
_FINE |= {f"paw_{l}_{s}:{f}" for l in ("front", "back") for s in ("left", "right") for f in ("up", "down")}


def _face_density() -> dict:
    return {f"{b.name}:{f}": (2 if f"{b.name}:{f}" in _FINE else 1) for b in bones() for f in _FACES}


SPEC = {
    "name": "Living Axolotl", "name_de": "Lebendiger Axolotl", "faction": "Living",
    "summary": "Ein leuzistischer Axolotl mit breitem Lächelkopf, drei gefiederten Kiemenästen pro Seite, Rücken- und Schwanzflosse und gespreizten Zehen: läuft mit S-Schwung, schwimmt mit angelegten Beinen in einer Welle und spuckt einen Blasenstoss.",
    "abilities": ["Blasenstoss (kleines Wassergeschoss)", "Biss", "Passiv-aggressiv: verteidigt sich und Unterwasserfreunde"],
    "sounds": [], "triggers": ["bubble"],
    "bones": bones, "clips": clips, "scale": 1.0, "bounds": (2, 1),
    "density": 2, "face_density": _face_density(),
    "materials": [("*", surface_material(_paint))],
}
