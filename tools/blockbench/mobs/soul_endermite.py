"""Soul Endermite (rework 28.11.2026, vanilla texel density).

A vanilla endermite corrupted into a soul-eating mite. The vanilla silhouette stays: four
segments in a row (head 4x3x2, body 6x4x5, abdomen 3x3x1, tail 1x2x1, exactly the vanilla
EndermiteModel sizes and spacing). On top of that, like a real mite / woodlouse:
* three overlapping dorsal plates (7x1x2) laid like roof tiles (front edge tucked under the
  plate in front, rear edge raised) plus a head shield that overhangs the eyes like a brow;
* four pairs of jointed legs (femur up and out to a high knee, tibia down to the ground), the
  front pairs reaching forward, the rear pairs back; the rest pose is solved so every foot
  stands on the ground;
* a pair of mandibles and two-part antennae.
Texture: 1 texel per model pixel (the face 2 for the eyes), painted by hand, no noise: glossy
black-violet chitin, every plate with a specular line along its front, a dark gap under the
plate in front and a crimson rim on its rear edge (glowing), glowing crimson soul spots in
fixed positions, two small glowing eyes with a highlight, a paler violet underside.
Motion: alternating tetrapod gait (L0 R1 L2 R3 against R0 L1 R2 L3) with a real stance/swing
cycle (the foot sweeps back on the ground, lifts and swings forward; the knee is solved every
frame so the planted foot stays on the ground), the segments wiggle like the vanilla endermite,
the antennae feel ahead. Bite: rear up, mandibles spread, lunge and snap. Death: convulse, flip
onto the back, legs curl in.
Faces -Z, model left = +X, ground y = 0. Hitbox 0.40 x 0.30 (Elder: renderer scale 1.6).
Clip contract (SoulEndermite.java): idle, move, attack, hurt, death.
"""
from __future__ import annotations

import math

from surface import hexc, surface_material
from mobs._fk_gait import Rig, Sampler, _mul, close_ends, eased, lift_root, newton, smooth
from umr_mob import Bone, box, clip, cycle, kf, mirror, to_geo_hd, wave

# ---------------------------------------------------------------- palette (3-6 tones per material)
VOID = "#07040a"                       # plate gaps, mouth, claw tips
CH_DK, CH, CH_MID, CH_HI, GLOSS = "#1a0e22", "#2a1834", "#3a2448", "#523868", "#7e6296"  # chitin
UND_DK, UND, UND_HI = "#4a3462", "#5e4478", "#78609a"                                   # underside
RIM_DK, RIM, RIM_HI = "#5a0a16", "#a3142a", "#d4283a"                                   # crimson
SOUL, SOUL_HI = "#f03644", "#ffc8bc"                                                    # glow

LEG_Z = (-1.9, -0.6, 0.7, 2.0)       # four leg pairs along the body segment
LEG_YAW = (-46.0, -16.0, 16.0, 44.0)  # front pairs reach forward, rear pairs back
FEMUR_LIFT = -32.0                    # femur rises to a high knee (negative Z raises a +X limb)
LEG_Y = 1.5                           # leg socket height (centre line)
SEG = 3.0                             # femur and tibia length
FOOT_Y = 0.35                         # tibia tip centre line height (box bottom ~0 when steep)
PLATE_TILT = 12.0                     # shingled plates: front edge down, rear edge up


# ---------------------------------------------------------------- kinematics (GeckoLib convention)
# Yaw: this module states yaw as "positive = tip of a +X limb swings to -Z (forward)"; the geo
# (and GeckoLib, checked in the bestiary viewer) uses the opposite sign, so geo yaw = -design yaw.
# X and Z follow the brief: positive X tips a -Z end down, positive Z lowers a +X limb.
def _geo(rot):
    return (rot[0], -rot[1], rot[2])


def _rot(v, euler):
    """Design euler (deg) applied as GeckoLib does (Z outermost, then Y, then X), y up."""
    x, y, z = v
    ax, ay, az = (math.radians(-a) for a in euler)
    y, z = y * math.cos(ax) - z * math.sin(ax), y * math.sin(ax) + z * math.cos(ax)
    x, z = x * math.cos(ay) + z * math.sin(ay), -x * math.sin(ay) + z * math.cos(ay)
    x, y = x * math.cos(az) - y * math.sin(az), x * math.sin(az) + y * math.cos(az)
    return x, y, z


def _foot_y(femur, tibia_z):
    """Height of the tibia tip (left leg) for a femur euler and a tibia Z angle."""
    knee = _rot((SEG, 0, 0), femur)
    tip = _rot(_rot((SEG, 0, 0), (0, 0, tibia_z)), femur)
    return LEG_Y + knee[1] + tip[1]


def _plant(femur, target=FOOT_Y):
    """Tibia Z angle that puts the foot on the ground (bisection; more Z = lower foot)."""
    lo, hi = 0.0, 170.0
    for _ in range(40):
        mid = (lo + hi) / 2
        if _foot_y(femur, mid) > target:
            lo = mid
        else:
            hi = mid
    return round((lo + hi) / 2, 2)


def _rest_tibia(i):
    return _plant((0, LEG_YAW[i], FEMUR_LIFT))


# ---------------------------------------------------------------- geometry
def bones() -> list[Bone]:
    b = [Bone("root", None, (0, 0, 0)),
         Bone("body", "root", (0, 2.5, -0.5), cubes=[box(-3, 0.5, -2.5, 6, 4, 5)]),
         Bone("head", "body", (0, 2, -2.5), cubes=[box(-2, 0.5, -4.5, 4, 3, 2)]),
         Bone("head_shield", "head", (0, 3.5, -3.75), cubes=[box(-2.5, 3, -4.75, 5, 1, 2)]),
         Bone("abdomen", "body", (0, 2, 2.5), cubes=[box(-1.5, 0.5, 2.5, 3, 3, 1)]),
         Bone("tail", "abdomen", (0, 1.5, 3.5), cubes=[box(-0.5, 0.5, 3.5, 1, 2, 1)])]
    for k, z0 in enumerate((-2.75, -0.75, 1.25)):
        b.append(Bone(f"plate_{k}", "body", (0, 4.5, z0 + 1), rotation=(PLATE_TILT, 0, 0),
                      cubes=[box(-3.5, 4, z0, 7, 1, 2)]))
    left = [Bone("antenna_left", "head", (1.25, 3.5, -4.5), rotation=_geo((-14, 24, 0)),
                 cubes=[box(0.75, 3, -7.5, 1, 1, 3)]),
            Bone("antenna_left_tip", "antenna_left", (1.25, 3.5, -7.5), rotation=_geo((20, 10, 0)),
                 cubes=[box(0.75, 3, -9.5, 1, 1, 2)]),
            Bone("mandible_left", "head", (1, 1, -4.5), rotation=_geo((0, -14, 0)),
                 cubes=[box(0.5, 0.5, -6.5, 1, 1, 2)])]
    for i, (z, yaw) in enumerate(zip(LEG_Z, LEG_YAW)):
        left += [Bone(f"leg_{i}_left", "body", (3, LEG_Y, z), rotation=_geo((0, yaw, FEMUR_LIFT)),
                      cubes=[box(3, LEG_Y - 0.5, z - 0.5, 3, 1, 1)]),
                 Bone(f"leg_{i}_left_lower", f"leg_{i}_left", (6, LEG_Y, z), rotation=(0, 0, _rest_tibia(i)),
                      cubes=[box(6, LEG_Y - 0.5, z - 0.5, 3, 1, 1)])]
    return b + left + mirror(left)


FACE_DENSITY = {"head:north": 2}  # the eyes: 1 px eyes with a highlight need 2 texels per pixel


def _post_geo(geo: dict) -> None:
    """Per-face UVs at 1 texel per model pixel (build_mob only builds per-face UVs above density 1)."""
    desc = geo["minecraft:geometry"][0]["description"]
    hd = to_geo_hd(bones(), desc["identifier"], density=1,
                   bounds=(desc["visible_bounds_width"], desc["visible_bounds_height"]),
                   sizes=(64, 128, 256), face_density=FACE_DENSITY)
    geo.clear()
    geo.update(hd)


# ---------------------------------------------------------------- texture
_ORIGIN = {}


def _local(bone, p):
    """Point relative to the bone's (first) cube origin; right-side bones mirrored to the left."""
    if not _ORIGIN:
        for bn in bones():
            if bn.cubes:
                (ox, oy, oz), (sx, _, _), *_ = bn.cubes[0]
                _ORIGIN[bn.name] = (ox if "_right" not in bn.name else -(ox + sx), oy, oz)
    o = _ORIGIN[bone]
    x = p[0] if "_right" not in bone else -p[0]
    return x - o[0], p[1] - o[1], p[2] - o[2]


def _c(h, glow=False):
    return (hexc(h), True) if glow else hexc(h)


# soul spots (plate index -> top-row-1 columns): placed by hand, symmetric
_PLATE_SPOTS = {0: (), 1: (1, 5), 2: (3,)}


def _plate(k, lp, n):
    cx, cz = int(lp[0]), int(lp[2])                 # column 0..6, row 0 (front) / 1 (rear)
    if n[1] > 0:
        if cz == 0:                                 # specular line along the front of the plate
            return _c(GLOSS if cx == 3 else CH_HI if 2 <= cx <= 4 else CH_MID if cx in (1, 5) else CH)
        if cx in _PLATE_SPOTS[k]:
            return _c(SOUL, True)                   # glowing soul spot
        return _c(RIM_DK if cx in (0, 6) else CH_DK)
    if n[2] > 0:                                    # rear edge: crimson rim (glows)
        return _c(RIM if cx in (0, 6) else RIM_HI, True)
    if n[2] < 0 or n[1] < 0:
        return _c(VOID)                             # tucked front edge / underside: dark gap
    return _c(CH if cz == 0 else RIM)               # flank ends of the plate


def _body(lp, n):
    lx, ly, lz = lp
    row = 3 - int(ly)                               # 0 = top row
    col = int(lz)                                   # 0 (front) .. 4 (rear)
    if n[1] < 0:                                    # belly: pale violet sternites
        return _c(UND_DK if col in (1, 3) else UND_HI if 1 <= lx < 5 else UND)
    if n[0] != 0:                                   # flanks: pleural plates under the dorsal shingles
        if row == 0:
            return _c(CH_DK)                        # shadowed under the plate overhang
        if row == 1:
            return _c(CH_MID if col in (0, 2, 4) else CH)
        if row == 2:
            if col == 2:
                return _c(RIM_HI, True)             # glowing spiracle (soul vent)
            return _c(CH_DK)
        return _c(UND if col in (0, 2, 4) else UND_DK)  # wraps into the pale underside
    if n[2] < 0:
        return _c(CH if row == 1 else CH_DK if row < 3 else UND_DK)
    if n[1] > 0:
        return _c(CH_DK)
    return _c(RIM_DK if row == 0 else CH_DK if row < 3 else UND_DK)  # rear face behind the abdomen


def _head(lp, n):
    lx, ly, lz = lp
    if n[2] < 0:                                    # the face, 8 x 6 texels
        col, row = int(lx * 2), int((3 - ly) * 2)
        mx = min(col, 7 - col)                      # 0 = outer edge .. 3 = centre
        if row in (1, 2) and mx in (1, 2):          # eyes: 2x2 each, highlight upper outer
            if row == 1 and mx == 1:
                return _c(SOUL_HI, True)
            if row == 2 and mx == 2:
                return _c(RIM_HI, True)
            return _c(SOUL, True)
        if row == 0:
            return _c(VOID)                         # shadow under the brow
        if row in (1, 2):
            return _c(VOID if mx == 0 else CH_DK)   # dark eye sockets
        if row == 3:
            return _c(CH_MID if mx >= 2 else CH)    # clypeus
        if mx >= 2:
            return _c(RIM_DK if row == 5 and mx == 3 else VOID)  # mouth with a red throat
        return _c(CH_DK)
    if n[1] < 0:
        return _c(UND)
    if n[1] > 0:
        return _c(CH_DK)
    if n[2] > 0:
        return _c(CH_DK)
    row = int(3 - ly)                               # cheeks
    return _c(CH if row == 0 else CH_DK if row == 1 else UND_DK)


def _shield(lp, n):
    cx, cz = int(lp[0]), int(lp[2])
    if n[1] > 0:
        if cz == 0:
            return _c(GLOSS if cx == 2 else CH_HI if 1 <= cx <= 3 else CH_MID)
        return _c(RIM_DK if cx in (0, 4) else CH_DK)
    if n[2] > 0:
        return _c(RIM_HI if 1 <= cx <= 3 else RIM, True)
    if n[2] < 0:
        return _c(CH_MID if 1 <= cx <= 3 else CH)   # brow edge catches the light
    if n[1] < 0:
        return _c(VOID)
    return _c(CH if cz == 0 else RIM)


def _abdomen(lp, n):
    lx, ly, _ = lp
    col, row = int(lx), int(3 - ly)
    if n[1] > 0:
        return _c(GLOSS if col == 1 else CH_HI)
    if n[1] < 0:
        return _c(UND)
    if n[2] > 0:
        if row == 0:
            return _c(RIM_HI, True)                 # crimson rim of the abdomen plate
        if row == 1:
            return _c(SOUL if col == 1 else CH_DK, col == 1)
        return _c(UND_DK)
    if n[2] < 0:
        return _c(CH_DK)
    return _c(CH_MID if row == 0 else CH_DK if row == 1 else UND_DK)


def _tail(lp, n):
    row = int(2 - lp[1])
    if n[2] > 0:
        return _c(SOUL if row == 0 else RIM, True)  # glowing tail tip
    if n[1] > 0:
        return _c(CH_HI)
    if n[1] < 0:
        return _c(UND)
    return _c(CH if row == 0 else UND_DK)


def _leg(lower, lp, n):
    i = int(lp[0])                                  # 0 = joint end .. 2 = distal end
    if not lower:
        if i == 2 or n[0] > 0:
            return _c(RIM_DK if n[1] >= 0 else VOID)  # dark crimson knee joint
        if n[1] > 0:
            return _c(CH_HI if i == 1 else CH_MID)  # glossy top of the femur
        if n[1] < 0:
            return _c(UND)
        return _c(CH if i == 1 else CH_DK)
    if i == 2 or n[0] > 0:
        return _c(VOID)                             # dark claw
    if n[1] > 0:
        return _c(CH_MID if i == 0 else CH)
    if n[1] < 0:
        return _c(UND_DK)
    return _c(CH_DK)


def _antenna(tip, lp, n):
    i = int(lp[2])                                  # 0 = distal (front) .. len-1 = base
    if tip:
        if n[2] < 0:
            return _c(RIM, True)                    # glowing feeler tip (end face only)
        if i == 0:
            return _c(RIM_DK)
        return _c(CH_MID if n[1] > 0 else CH_DK)
    if i == 0 or n[2] < 0:
        return _c(RIM_DK)                           # joint to the tip segment
    return _c(CH_HI if n[1] > 0 and i == 1 else CH_MID if n[1] > 0 else CH_DK)


def _mandible(lp, n):
    i = int(lp[2])                                  # 0 = tip .. 1 = base
    if i == 0 and n[0] < 0:
        return _c(RIM)                              # red biting edge on the inner side
    if n[2] < 0:
        return _c(RIM_DK)                           # dark red point
    if i == 0:
        return _c(RIM_DK)
    return _c(CH_MID if n[1] > 0 else CH_DK)


def _paint(bone, p, n):
    lp = _local(bone, p)
    if "_right" in bone:
        n = (-n[0], n[1], n[2])  # mirrored: paint the right side as the left
    if bone.startswith("plate_"):
        return _plate(int(bone[-1]), lp, n)
    if bone == "body":
        return _body(lp, n)
    if bone == "head":
        return _head(lp, n)
    if bone == "head_shield":
        return _shield(lp, n)
    if bone == "abdomen":
        return _abdomen(lp, n)
    if bone == "tail":
        return _tail(lp, n)
    if bone.startswith("leg_"):
        return _leg(bone.endswith("_lower"), lp, n)
    if bone.startswith("antenna_"):
        return _antenna(bone.endswith("_tip"), lp, n)
    if bone.startswith("mandible_"):
        return _mandible(lp, n)
    return _c(CH_DK)


# ---------------------------------------------------------------- animation
SIDES = (("left", 1), ("right", -1))


def _group(i: int, side: str) -> float:
    """Alternating tetrapod: L0 R1 L2 R3 step together, then R0 L1 R2 L3."""
    return 0.0 if (i % 2 == 0) == (side == "left") else 0.5


def _step(ph, sweep, lift):
    """Stance (first half): foot sweeps from front to back on the ground. Swing (second half):
    lifted and brought forward. Returns (yaw offset for a left leg, lift, planted)."""
    ph %= 1.0
    if ph < 0.5:
        return sweep * (4 * ph - 1), 0.0, True
    s = (ph - 0.5) / 0.5
    return sweep * (1 - 2 * s), lift * math.sin(math.pi * s), False


def _gait(period, sweep, lift, steps=16, tuck=18.0):
    out = {}
    for i in range(4):
        rest_t = _rest_tibia(i)
        for side, s in SIDES:
            off = _group(i, side)

            def femur(ph, i=i, off=off):
                yaw, up, _ = _step(ph + off, sweep, lift)
                return [0, yaw, -up]                # left: +yaw = foot back, -Z = raise

            def tibia(ph, i=i, off=off):
                yaw, up, planted = _step(ph + off, sweep, lift)
                t = _plant((0, LEG_YAW[i] + yaw, FEMUR_LIFT - up)) - rest_t
                if not planted:
                    t -= tuck * math.sin(math.pi * ((ph + off) % 1.0 - 0.5) / 0.5)  # fold the foot up
                return [0, 0, t]

            out[f"leg_{i}_{side}"] = {"rotation": cycle(period, steps, lambda ph, f=femur, s=s: [
                v * (s if k else 1) for k, v in enumerate(f(ph))])}
            out[f"leg_{i}_{side}_lower"] = {"rotation": cycle(period, steps, lambda ph, f=tibia, s=s: [
                v * (s if k else 1) for k, v in enumerate(f(ph))])}
    return out


def clips() -> dict:
    # ---- idle: breathing abdomen, feeling antennae, chewing mandibles, a front leg taps the ground
    ip = 3.0
    idle = {"abdomen": {"scale": cycle(ip, 12, lambda ph: [1 + 0.05 * wave(2 * ph), 1 + 0.06 * wave(2 * ph), 1])},
            "body": {"position": cycle(ip, 12, lambda ph: [0, 0.06 * wave(2 * ph), 0])},
            "head": {"rotation": cycle(ip, 12, lambda ph: [2 * wave(ph, 0.2), 5 * wave(ph), 0])},
            "tail": {"rotation": cycle(ip, 12, lambda ph: [0, 6 * wave(ph, 0.4), 0])},
            "antenna_left": {"rotation": cycle(ip, 24, lambda ph: [6 * wave(3 * ph) + 6 * max(0.0, wave(ph, 0.1)),
                                                                    10 * wave(ph, 0.1), 0])},
            "antenna_right": {"rotation": cycle(ip, 24, lambda ph: [6 * wave(3 * ph, 0.35) + 6 * max(0.0, wave(ph, 0.6)),
                                                                     -10 * wave(ph, 0.6), 0])},
            "antenna_left_tip": {"rotation": cycle(ip, 24, lambda ph: [10 * wave(3 * ph, 0.15), 0, 0])},
            "antenna_right_tip": {"rotation": cycle(ip, 24, lambda ph: [10 * wave(3 * ph, 0.5), 0, 0])},
            "mandible_left": {"rotation": cycle(ip, 24, lambda ph: [0, 10 * max(0.0, wave(4 * ph)), 0])},
            "mandible_right": {"rotation": cycle(ip, 24, lambda ph: [0, -10 * max(0.0, wave(4 * ph)), 0])}}
    for side, s, t0 in (("left", 1, 0.15), ("right", -1, 0.62)):  # a front leg lifts, feels and sets down
        idle[f"leg_0_{side}"] = {"rotation": kf({0: [0, 0, 0], t0 * ip: [0, 0, 0], (t0 + 0.05) * ip: [0, -s * 8, -s * 22],
                                                 (t0 + 0.09) * ip: [0, -s * 12, -s * 16],
                                                 (t0 + 0.14) * ip: [0, 0, 0], ip: [0, 0, 0]})}
        idle[f"leg_0_{side}_lower"] = {"rotation": kf({0: [0, 0, 0], t0 * ip: [0, 0, 0], (t0 + 0.05) * ip: [0, 0, -s * 14],
                                                       (t0 + 0.09) * ip: [0, 0, -s * 8],
                                                       (t0 + 0.14) * ip: [0, 0, 0], ip: [0, 0, 0]})}

    # ---- move: quick scuttle, tetrapod gait; segments wiggle like the vanilla endermite
    # SoulEndermite (speed 0.45) runs at 43.17 * 0.45^2 = 8.74 blocks/s (Elder 0.40: 6.9 b/s): a
    # fast scuttle. Stride 5 px (the longest the front and rear pairs reach) in 0.063 s of stance:
    # the claws sweep back at 79 px/s = 4.96 b/s at playback rate 1.0; SoulEndermite plays it at
    # ground speed / 4.96 (1.76, Elder 1.39). Legs are replaced by the FK gait below.
    mp = 0.14
    move = _gait(mp, sweep=16.0, lift=24.0)
    move.update({
        "body": {"position": cycle(mp, 16, lambda ph: [0, 0.12 * abs(wave(2 * ph, 0.25)), 0]),
                 "rotation": cycle(mp, 16, lambda ph: [0, 2.5 * wave(ph), 1.5 * wave(ph, 0.25)])},
        "head": {"rotation": cycle(mp, 16, lambda ph: [0, -4 * wave(ph, 0.1), 0])},
        "abdomen": {"rotation": cycle(mp, 16, lambda ph: [0, -5 * wave(ph, 0.2), 0])},
        "tail": {"rotation": cycle(mp, 16, lambda ph: [0, -8 * wave(ph, 0.35), 0])},
        "antenna_left": {"rotation": cycle(mp, 16, lambda ph: [-6 + 5 * wave(2 * ph), -6 + 8 * wave(ph), 0])},
        "antenna_right": {"rotation": cycle(mp, 16, lambda ph: [-6 + 5 * wave(2 * ph, 0.5), 6 - 8 * wave(ph, 0.5), 0])},
        "antenna_left_tip": {"rotation": cycle(mp, 16, lambda ph: [8 * wave(2 * ph, 0.2), 0, 0])},
        "antenna_right_tip": {"rotation": cycle(mp, 16, lambda ph: [8 * wave(2 * ph, 0.7), 0, 0])},
    })

    # ---- attack: rear up with spread mandibles, lunge, snap shut, settle
    T = (0.0, 0.06, 0.12, 0.3)   # played while swinging (6 ticks): rear, snap at 0.12 s, settle by 0.3 s

    def strike(a, b, c):
        return kf({T[0]: [0, 0, 0], T[1]: a, T[2]: b, T[3]: c})

    z = [0, 0, 0]
    attack = {"body": {"rotation": strike([-18, 0, 0], [8, 0, 0], z),
                       "position": strike([0, 0.9, 0.6], [0, 0, -1.6], z)},
              "head": {"rotation": strike([-10, 0, 0], [12, 0, 0], z)},
              "abdomen": {"rotation": strike([10, 0, 0], [-4, 0, 0], z)},
              "antenna_left": {"rotation": strike([-18, 14, 0], [6, -4, 0], z)},
              "antenna_right": {"rotation": strike([-18, -14, 0], [6, 4, 0], z)},
              "mandible_left": {"rotation": strike([0, 34, 0], [0, -10, 0], z)},
              "mandible_right": {"rotation": strike([0, -34, 0], [0, 10, 0], z)}}
    for side, s in SIDES:
        attack[f"leg_0_{side}"] = {"rotation": strike([0, -s * 12, -s * 38], [0, s * 6, -s * 8], z)}
        attack[f"leg_0_{side}_lower"] = {"rotation": strike([0, 0, -s * 30], [0, 0, s * 12], z)}
        attack[f"leg_1_{side}"] = {"rotation": strike([0, 0, -s * 14], [0, 0, s * 4], z)}
        attack[f"leg_3_{side}"] = {"rotation": strike([0, 0, s * 16], [0, -s * 6, 0], z)}   # hind legs brace
        attack[f"leg_3_{side}_lower"] = {"rotation": strike([0, 0, -s * 12], [0, 0, 0], z)}

    # ---- hurt: jolt backwards, legs and antennae twitch
    # (hurtTime is 10 ticks: the clip fills 0.5 s so it does not stop early and snap to rest)
    hurt = {"body": {"rotation": eased({0: [0, 0, 0], 0.07: [-10, 12, 0], 0.17: [4, -6, 0], 0.28: [-1.5, 2, 0], 0.4: [0, 0, 0], 0.5: [0, 0, 0]}),
                     "position": eased({0: [0, 0, 0], 0.07: [0, 0.4, 0.8], 0.2: [0, -0.1, -0.1], 0.4: [0, 0, 0], 0.5: [0, 0, 0]})},
            "head": {"rotation": eased({0: [0, 0, 0], 0.09: [-8, -8, 0], 0.22: [3, 4, 0], 0.4: [0, 0, 0], 0.5: [0, 0, 0]})},
            "abdomen": {"rotation": eased({0: [0, 0, 0], 0.1: [6, -10, 0], 0.24: [-2, 5, 0], 0.42: [0, 0, 0], 0.5: [0, 0, 0]})},
            "antenna_left": {"rotation": eased({0: [0, 0, 0], 0.07: [-20, 18, 0], 0.2: [6, -6, 0], 0.36: [-2, 2, 0], 0.5: [0, 0, 0]})},
            "antenna_right": {"rotation": eased({0: [0, 0, 0], 0.07: [-20, -18, 0], 0.2: [6, 6, 0], 0.36: [-2, -2, 0], 0.5: [0, 0, 0]})}}
    for i in range(4):
        for side, s in SIDES:
            hurt[f"leg_{i}_{side}"] = {"rotation": eased({0: [0, 0, 0], 0.06: [0, 0, -s * (14 - 2 * i)],
                                                          0.16: [0, 0, -s * 2], 0.3: [0, 0, 0], 0.5: [0, 0, 0]})}

    # ---- death: convulse, flip onto the back, legs curl over the belly (entity removed at 20 ticks)
    death = {"root": {"rotation": kf({0: [0, 0, 0], 0.2: [0, 0, -8], 0.42: [0, 0, 120], 0.6: [0, 0, 186],
                                      0.72: [0, 0, 178], 1.0: [0, 0, 180]}),
                      "position": kf({0: [0, 0, 0], 0.2: [0, 0.5, 0], 0.42: [0, 4.0, 0], 0.6: [0, 5.4, 0],
                                      1.0: [0, 5.4, 0]})},
             "antenna_left": {"rotation": kf({0: [0, 0, 0], 0.3: [-20, 20, 0], 1.0: [14, -10, 0]})},
             "antenna_right": {"rotation": kf({0: [0, 0, 0], 0.3: [-20, -20, 0], 1.0: [14, 10, 0]})},
             "mandible_left": {"rotation": kf({0: [0, 0, 0], 0.3: [0, 30, 0], 1.0: [0, 14, 0]})},
             "mandible_right": {"rotation": kf({0: [0, 0, 0], 0.3: [0, -30, 0], 1.0: [0, -14, 0]})}}
    for i in range(4):
        for side, s in SIDES:
            flail = 18 if (i + (side == "left")) % 2 else -18
            death[f"leg_{i}_{side}"] = {"rotation": kf({0: [0, 0, 0], 0.1: [0, s * flail * 0.6, -s * 20],
                                                         0.2: [0, -s * flail * 0.6, s * 6], 0.5: [0, 0, s * 30],
                                                         0.75: [0, 0, s * 44], 0.85: [0, 0, s * 40],
                                                         1.0: [0, 0, s * 50]})}
            death[f"leg_{i}_{side}_lower"] = {"rotation": kf({0: [0, 0, 0], 0.1: [0, 0, -s * 20], 0.2: [0, 0, s * 10],
                                                               0.5: [0, 0, s * 30], 1.0: [0, 0, s * 40]})}
    for c in (idle, move, attack, hurt, death):  # design yaw -> geo yaw
        for chans in c.values():
            rot = chans.get("rotation")
            if rot:
                chans["rotation"] = {t: [v[0], -v[1] if v[1] else 0.0, v[2]] for t, v in rot.items()}
    _plant_gait(move, mp, stride=5.0, duty=0.45)
    _plant_claws(attack, T[3], legs=[(i, sd) for i in (1, 2, 3) for sd, _ in SIDES])
    # death: the last pose is reached at 0.85 s, before the entity is removed at 20 ticks, and held
    death = {b: {ch: dict({f"{float(t) * 0.85:.4g}": v for t, v in keys.items()},
                          **{"1": keys[max(keys, key=float)]}) for ch, keys in chans.items()}
             for b, chans in death.items()}
    lift_root(_rig(), death, 1.0)
    return close_ends({"idle": clip(ip, idle, loop=True), "move": clip(mp, move, loop=True), "attack": clip(T[3], attack),
            "hurt": clip(0.5, hurt), "death": {**clip(1.0, death), "loop": False}})  # held by SoulEndermite


# ---------------------------------------------------------------- planted legs (animation polish 29.11.2026)
_RIG = None


def _rig():
    global _RIG
    if _RIG is None:
        _RIG = Rig(bones())
    return _RIG


def _claw(i: int, side: str):
    (o, sz), = [c[:2] for c in _rig().bones[f"leg_{i}_{side}_lower"].cubes]
    return (o[0] + sz[0] if side == "left" else o[0], o[1], o[2] + 0.5)


def _leg_solve(mats, i, side, target, guess):
    """Femur yaw/lift and tibia angle (geo offsets) that put the claw on target (FK, GeckoLib maths)."""
    rig, name = _rig(), f"leg_{i}_{side}"
    par, claw = mats["body"], _claw(i, side)

    def f(v):
        m1 = _mul(par, rig.local(name, {"rotation": [0, v[0], v[1]]}))
        m2 = _mul(m1, rig.local(name + "_lower", {"rotation": [0, 0, v[2]]}))
        return rig.point({"x": m2}, "x", claw)
    return newton(f, target, guess)


def _plant_gait(move: dict, period: float, steps: int = 16, stride: float = 4.0, lift: float = 1.6, duty: float = 0.5) -> None:
    """Alternating tetrapod with planted claws: in stance a claw lies on the ground and moves straight
    back, in swing it lifts and reaches forward (replaces the leg channels of ``move``)."""
    rig = _rig()
    smp = Sampler({"bones": move})
    rest = rig.matrices({})
    for i in range(4):
        for side, _ in SIDES:
            off = _group(i, side) + 0.04 * (3 - i)
            home = rig.point(rest, f"leg_{i}_{side}_lower", _claw(i, side))
            ground = home[1] - rig.lowest(rest, [f"leg_{i}_{side}_lower"])[1]
            femur, tibia, guess = {}, {}, (0.0, 0.0, 0.0)
            for k in range(steps + 1):
                t = period * k / steps
                ph = (k / steps - off) % 1.0
                if ph < duty:
                    dz, dy = -stride / 2 + stride * ph / duty, 0.0
                else:
                    u = (ph - duty) / (1 - duty)
                    dz, dy = stride / 2 - stride * smooth(u), lift * math.sin(math.pi * u)
                v, _ = _leg_solve(rig.matrices(smp(t)), i, side, (home[0], ground + dy, home[2] + dz), guess)
                guess = v
                femur[t], tibia[t] = [0, v[0], v[1]], [0, 0, v[2]]
            move[f"leg_{i}_{side}"] = {"rotation": kf(femur)}
            move[f"leg_{i}_{side}_lower"] = {"rotation": kf(tibia)}


def _plant_claws(c: dict, length: float, legs, step: float = 0.02) -> None:
    """Keep the given claws where they stand at rest while the body moves."""
    rig = _rig()
    smp = Sampler({"bones": c})
    rest = rig.matrices({})
    n = max(2, round(length / step))
    for i, side in legs:
        home = rig.point(rest, f"leg_{i}_{side}_lower", _claw(i, side))
        femur, tibia, guess = {}, {}, (0.0, 0.0, 0.0)
        for k in range(n + 1):
            t = length * k / n
            v, _ = _leg_solve(rig.matrices(smp(t)), i, side, home, guess)
            guess = v
            femur[t], tibia[t] = [0, v[0], v[1]], [0, 0, v[2]]
        c[f"leg_{i}_{side}"] = {"rotation": kf(femur)}
        c[f"leg_{i}_{side}_lower"] = {"rotation": kf(tibia)}


SPEC = {
    "name": "Soul Endermite", "name_de": "Seelen-Endermite", "faction": "Void",
    "summary": "Eine verderbte Endermilbe, die Seelen frisst: glänzende schwarz-violette Chitinplatten wie Dachziegel mit glühend karmesinroten Rändern, Seelenpunkte und Augen, vier gegliederte Beinpaare im Wechselschritt und schnappende Mandibeln.",
    "abilities": ["Schneller Mandibelbiss", "Glühende Seelenpunkte", "Schwärmt um Leerenkreaturen"],
    "sounds": [], "bones": bones, "clips": clips, "scale": 1.0, "bounds": (1.5, 1),
    "density": 1, "face_density": FACE_DENSITY, "post_geo": _post_geo,
    "materials": [("*", surface_material(_paint))],
    "min_contrast": (40, "glossy black chitin: the vanilla endermite itself is a near-black body; the crimson rims and glow carry the contrast"),
}
