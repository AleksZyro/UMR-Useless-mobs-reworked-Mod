"""Witch Boss / Hexenmeisterin (humanoid rework 28.11.2026): an articulated vanilla-style old witch.

Owner direction: still Minecraft, not horror. So the head stays the vanilla witch's villager head
(8 x 10 x 8) with the big nose and its wart, a grey unibrow and simple eyes; limbs are chunky.
Faces -Z, model left = +X, hitbox 1.15 x 1.95. Every part is a real bone:
* posture: pelvis -> waist -> chest in a gentle stoop with a rounded upper back, head kept level;
* head: skull with a brow ridge, the villager nose (+ wart) and a hinged lower jaw (mutters, cackles,
  drinks); the open mouth shows a dark roof with two old teeth;
* long pale hair: three back strands and two side locks, each with a swinging lower segment;
* the tall bent hat: brim, banded crown with a gold buckle and four ever smaller drooping segments
  (hat_mid, hat_upper, hat_tip, hat_point), charms on strings under the brim;
* arms: puffed shoulder, upper sleeve, elbow, forearm, a flared bell sleeve with a hanging drape as
  its own cloth bone, wrist with a chunky palm, a finger block, an index finger and a thumb. The left
  hand points and splays; the right fingers are curled into a fist round the potion;
* robe: laced bodice, a shoulder shawl with V points and a brooch, a separately swinging skirt (two
  front panels with a slit that shows the plum underskirt, two side panels, a back panel), each
  flaring out in three tiers to a stepped, gold-trimmed hem;
* a leather belt with a buckle, three swinging potion vials and a pouch;
* legs: thigh, shin (striped stockings), foot with a pointed, curled shoe.

The held potion (Java: HeldItemAnchor.fist("hand_right")) is drawn at bone ``hand_right``, an empty
grip bone inside the right fist that is never rotated: GeckoLib's item layer applies that bone's
rotation a second time, so the wrist (``wrist_right``) does the turning and the item simply follows
the fist. The grip pivot puts the bottle's body in the fist; it stands upright when the X offsets of
arm_right + arm_right_lower + wrist_right sum to -90 (HOLD). Brew poses are FK-solved against the
item layer (neck of the bottle at the right mouth corner beside the nose).

Texture: vanilla density (1 texel per model pixel) everywhere, painted by rules, no per-texel noise.
"""
from __future__ import annotations

import math as _m
from types import SimpleNamespace

from surface import hexc as _c, texels as _texels
from umr_mob import Bone, clip, cycle, kf, mirror, to_geo_hd, wave

from mobs._ease import ease_clip_bones, lag_bones, warp_clip_bones


def K(kind: str, x: float, y: float, z: float, sx: int, sy: int, sz: int) -> tuple:
    """A cube tagged with the material kind it is painted with."""
    return ((x, y, z), (sx, sy, sz), 0, kind)


KINDS: dict = {}

# rest posture (offsets in clips are added to these): a gentle old-woman stoop, head level
R_WAIST, R_CHEST, R_HEAD = 5, 11, -16
R_ARM = (-14, 0, -3)


# ============================================================================== geometry
def bones() -> list[Bone]:
    core = [
        Bone("root", None, (0, 0, 0)),
        Bone("hips", "root", (0, 12, 0), cubes=[K("under", -3.5, 10, -2.5, 7, 3, 5)]),
        # skirt: plum underskirt behind the front slit, then the panels of the over-robe
        Bone("skirt_under", "hips", (0, 13, -2.5), cubes=[K("under", -2, 2, -3, 4, 11, 1)]),
        Bone("skirt_back", "hips", (0, 13, 3), cubes=[
            K("robe", -4.5, 8, 2.5, 9, 5, 1), K("robe", -5, 4, 3, 10, 4, 1), K("hem", -5.5, 2, 3.5, 11, 2, 1),
            K("tatter", -4.5, 1, 3.5, 2, 1, 1), K("tatter", -1, 1, 3.5, 2, 1, 1), K("tatter", 2.5, 1, 3.5, 2, 1, 1)]),
        Bone("belt", "hips", (0, 13, 0), cubes=[K("belt", -5, 12, -4, 10, 2, 8), K("buckle", -1.5, 11.5, -4.5, 3, 3, 1)]),
        Bone("vial_green", "belt", (2.5, 12, -4.5), rotation=(0, 0, 4), cubes=[
            K("vial_green", 1.5, 8, -5.5, 2, 3, 2), K("cork", 2, 11, -5, 1, 1, 1)]),
        Bone("vial_red", "belt", (-3, 12, -4.5), rotation=(0, 0, -5), cubes=[
            K("vial_red", -4, 8.5, -5.5, 2, 3, 2), K("cork", -3.5, 11.5, -5, 1, 1, 1)]),
        Bone("vial_violet", "belt", (5.5, 12, 0.5), cubes=[
            K("vial_violet", 5, 7.5, -1, 2, 4, 3), K("cork", 5.5, 11.5, 0, 1, 1, 1)]),
        Bone("pouch", "belt", (-5.5, 12, 1.5), cubes=[
            K("pouch", -7.5, 8, -0.5, 3, 3, 4), K("flap", -8, 10, -1, 1, 2, 5), K("cord", -6, 11, 1, 1, 1, 1)]),
        # torso: waist, a broader chest, a rounded upper back
        Bone("waist", "hips", (0, 13, 0), rotation=(R_WAIST, 0, 0), cubes=[K("bodice", -3.5, 13, -2.5, 7, 4, 5)]),
        Bone("chest", "waist", (0, 17, 0), rotation=(R_CHEST, 0, 0), cubes=[
            K("bodice", -4, 17, -3, 8, 4, 6), K("hump", -3.5, 18, 3, 7, 3, 1)]),
        Bone("shawl", "chest", (0, 23, 0), cubes=[
            K("shawl", -5, 21, -3.5, 10, 2, 7), K("shawl_v", -2, 19, -4, 4, 2, 1), K("shawl_v", -1, 18, -4, 2, 1, 1),
            K("shawl_v", -2.5, 19, 4, 5, 2, 1), K("shawl_v", -1, 18, 4, 2, 1, 1), K("brooch", -1, 21, -4.2, 2, 2, 1)]),
        # head: the vanilla witch's villager head (8 x 10 x 8) split into skull and a hinged jaw,
        # a brow ridge, the big villager nose with its wart
        Bone("head", "chest", (0, 23, 0), rotation=(R_HEAD, 0, 0), cubes=[
            K("cranium", -4, 25, -4, 8, 8, 8), K("brow", -3, 29, -5, 6, 1, 1)]),
        Bone("jaw", "head", (0, 25, 3), cubes=[K("jaw", -4, 23, -4, 8, 2, 8)]),
        Bone("nose", "head", (0, 27, -4), cubes=[K("nose", -1, 23, -6, 2, 4, 2), K("wart", 1, 24, -6, 1, 1, 1)]),
        Bone("hair_back_mid", "head", (0, 32, 4.5), cubes=[K("hair", -2, 21, 4, 4, 11, 1)]),
        Bone("hair_back_mid_tip", "hair_back_mid", (0, 21, 4.5), cubes=[K("hair_tip", -1.5, 17, 4, 3, 4, 1)]),
        # hat: brim, banded crown, four ever smaller drooping segments
        Bone("hat", "head", (0, 33, 0), cubes=[
            K("brim", -7, 33, -7, 14, 1, 14), K("crown", -4.5, 34, -4.5, 9, 4, 9), K("band", -5, 34, -5, 10, 1, 10),
            K("buckle", -1, 34, -5.5, 2, 2, 1)]),
        Bone("hat_mid", "hat", (0, 38, 0), rotation=(-12, 0, 6), cubes=[K("crown", -3.5, 37.5, -3.5, 7, 4, 7)]),
        Bone("hat_upper", "hat_mid", (0, 41.5, 0), rotation=(-14, 0, 7), cubes=[K("crown", -2.5, 41, -2.5, 5, 3, 5)]),
        Bone("hat_tip", "hat_upper", (0, 44, 0), rotation=(-22, 0, 9), cubes=[K("crown", -1.5, 43.5, -1.5, 3, 3, 3)]),
        Bone("hat_point", "hat_tip", (0, 46.5, 0), rotation=(-34, 0, 12), cubes=[
            K("crown", -1, 46, -1, 2, 2, 2), K("point", -0.5, 48, -0.5, 1, 2, 1)]),
        Bone("charm_back", "hat", (0, 33, 6.5), cubes=[K("charm", -1, 28, 6.5, 2, 5, 0)]),
    ]
    left = [
        Bone("skirt_front_left", "hips", (2.5, 13, -3), cubes=[
            K("robe", 0.5, 8, -3.5, 4, 5, 1), K("robe", 1, 4, -4, 4, 4, 1), K("hem", 1.5, 2, -4.5, 4, 2, 1),
            K("tatter", 4, 1, -4.5, 2, 1, 1)]),
        Bone("skirt_side_left", "hips", (4, 13, 0), cubes=[
            K("robe", 3.5, 8, -2.5, 1, 5, 5), K("robe", 4, 4, -3, 1, 4, 6), K("hem", 4.5, 2, -3.5, 1, 2, 7),
            K("tatter", 4.5, 1, -1.5, 1, 1, 2), K("tatter", 4.5, 1, 1.5, 1, 1, 2)]),
        Bone("hair_back_left", "head", (3, 32, 4.5), cubes=[K("hair", 2, 22, 4, 2, 10, 1)]),
        Bone("hair_back_left_tip", "hair_back_left", (3, 22, 4.5), cubes=[K("hair_tip", 2, 19, 4, 2, 3, 1)]),
        Bone("hair_left", "head", (4.5, 31, 0), cubes=[K("hair", 4, 23, -1, 1, 8, 4)]),
        Bone("hair_left_tip", "hair_left", (4.5, 23, 0), cubes=[K("hair_tip", 4, 20, -0.5, 1, 3, 3)]),
        Bone("charm_left", "hat", (5.5, 33, -5), rotation=(0, 45, 0), cubes=[K("charm", 4.5, 29, -5, 2, 4, 0)]),
        # arm: puffed shoulder, upper sleeve, elbow, forearm in a bell sleeve (own cloth bone), hand
        Bone("arm_left", "chest", (5.5, 21, 0), rotation=R_ARM, cubes=[
            K("shoulder", 3.5, 20, -2, 4, 2, 4), K("sleeve", 4, 15, -1.5, 3, 6, 3)]),
        Bone("arm_left_lower", "arm_left", (5.5, 15, 0), rotation=(-6, 0, 0), cubes=[K("forearm", 4.5, 11, -1, 2, 4, 2)]),
        Bone("sleeve_left", "arm_left_lower", (5.5, 15, 0), cubes=[
            K("bell", 3.5, 12, -2, 4, 3, 4), K("cuff", 3, 10, -2.5, 5, 2, 5), K("drape", 3.5, 7, 1.5, 4, 3, 1)]),
        Bone("wrist_left", "arm_left_lower", (5.5, 11, 0), cubes=[K("palm", 4, 8, -1.5, 3, 3, 3)]),
        Bone("index_left", "wrist_left", (5.5, 8, -1), cubes=[K("finger", 5, 5.5, -1.5, 1, 3, 1)]),
        Bone("fingers_left", "wrist_left", (5.5, 8, 0.5), cubes=[K("finger", 4.5, 6, -0.5, 2, 2, 2)]),
        Bone("thumb_left", "wrist_left", (4, 9, -1), cubes=[K("thumb", 3.75, 7, -1.75, 1, 2, 1)]),
        # empty grip bone (see module doc); mirrored it carries the held potion
        Bone("hand_left", "wrist_left", (4.5, 6, 3.9)),
        # leg: slightly bent knees under the robe
        Bone("leg_left", "hips", (2, 12, 0), rotation=(-6, 0, -2), cubes=[K("thigh", 0.5, 7, -1.5, 3, 5, 3)]),
        Bone("leg_left_lower", "leg_left", (2, 7, 0), rotation=(10, 0, 0), cubes=[K("stocking", 0.5, 2, -1.5, 3, 5, 3)]),
        Bone("foot_left", "leg_left_lower", (2, 2, 0), rotation=(-4, 0, 2), cubes=[
            K("shoe", 0.5, 0, -2.5, 3, 2, 5), K("shoe", 1, 0, -4.5, 2, 1, 2), K("shoe", 1.5, 0, -5.5, 1, 1, 1),
            K("shoe_curl", 1.5, 1, -6, 1, 1, 1)]),
    ]
    right = mirror(left)
    # the right hand is a fist round the potion: fingers and index curled in (rest pose)
    for b in right:
        if b.name in ("index_right", "fingers_right"):
            b.rotation = (0, 0, -80)
        if b.name == "thumb_right":
            b.rotation = (-30, 0, -20)
    out = core + left + right
    KINDS.clear()
    for b in out:
        for c in b.cubes:
            KINDS[(b.name, tuple(round(v, 3) for v in c[0]), tuple(c[1]))] = c[3]
    return out


FACE_DENSITY: dict = {}   # vanilla texel density everywhere, the face too (clean villager-style pixel art)


def post_geo(geo: dict) -> None:
    """Per-face UVs at 1 texel per model pixel (head, jaw and nose at 2)."""
    hd = to_geo_hd(bones(), "geometry.witch_boss", density=1, bounds=(2, 3.5), sizes=(64, 128, 256),
                   face_density=FACE_DENSITY)
    geo.clear()
    geo.update(hd)


# ============================================================================== clips
# Potion hold: the X offsets of arm_right + arm_right_lower + wrist_right sum to -90 (the rest
# posture of the chain sums to 0), so the bottle in the fist stands upright; forearm about level.
HOLD_ARM, HOLD_LOWER, HOLD_WRIST = [-6, 4, -3], [-84, 0, 0], [0, 0, 0]
# Drinking (FK-solved with GeckoLib's item layer, see module doc): lift at 0.35, drink 0.5..0.9.
BREW_ARM_LIFT, BREW_LOWER_LIFT, BREW_WRIST_LIFT = [-71, 6, 6], [-74, 0, 0], [7, -52, 10]
BREW_ARM, BREW_LOWER, BREW_WRIST = [-98, 25, 11], [-63, 0, 0], [-14, -30, -5]
HOLD_KEYS = {"arm_right": HOLD_ARM, "arm_right_lower": HOLD_LOWER, "wrist_right": HOLD_WRIST}


def _from_hold(bones: dict, length: float) -> dict:
    """Start and end an action clip in the potion hold."""
    for name, hold in HOLD_KEYS.items():
        track = bones.setdefault(name, {}).get("rotation")
        if not track:
            bones[name]["rotation"] = kf({0: hold, length: hold})
            continue
        keys = {float(t): v for t, v in track.items()}
        times = sorted(keys)
        keys[times[0]] = hold
        keys[times[-1]] = hold
        bones[name]["rotation"] = kf(keys)
    return bones


def _k(points: dict, ch: str = "rotation") -> dict:
    return {ch: kf(points)}


def _hold_cycle(period: float, steps: int, body_pitch) -> dict:
    """Right arm in the potion hold; the wrist cancels the torso's pitch so the bottle stays upright."""
    return {"arm_right": {"rotation": cycle(period, steps, lambda ph: [HOLD_ARM[0] + 2 * wave(ph, 0.4), HOLD_ARM[1], HOLD_ARM[2]])},
            "arm_right_lower": {"rotation": cycle(period, steps, lambda ph: [HOLD_LOWER[0] - 2 * wave(ph, 0.4), 0, 0])},
            "wrist_right": {"rotation": cycle(period, steps, lambda ph: [-body_pitch(ph), 0, 0])}}


def clips() -> dict:
    # ---------------------------------------------------------------- idle: breathing, sway, glances
    L = 4.0
    breath = lambda ph: 1.6 * wave(2 * ph)                    # two breaths per loop (chest + waist)
    idle = {
        "hips": {"rotation": cycle(L, 12, lambda ph: [0, 0, 1.5 * wave(ph)])},
        "waist": {"rotation": cycle(L, 12, lambda ph: [0.6 * wave(2 * ph, 0.1), 0, -1 * wave(ph)])},
        "chest": {"rotation": cycle(L, 12, lambda ph: [breath(ph), 0, -0.6 * wave(ph, 0.1)])},
        # head: glance left, back, glance right, a little cock of the head
        "head": _k({0: [0, 0, 0], 0.5: [0, 0, 0], 0.8: [-3, 28, 4], 1.4: [-2, 26, 5], 1.7: [0, 0, 0],
                    2.3: [2, 0, 0], 2.6: [-1, -24, -6], 3.2: [0, -22, -5], 3.6: [0, 0, 0], L: [0, 0, 0]}),
        # muttering: the jaw works twice
        "jaw": _k({0: [0, 0, 0], 1.0: [0, 0, 0], 1.1: [7, 0, 0], 1.2: [2, 0, 0], 1.3: [6, 0, 0], 1.42: [0, 0, 0],
                   2.8: [0, 0, 0], 2.9: [8, 0, 0], 3.05: [1, 0, 0], 3.15: [5, 0, 0], 3.3: [0, 0, 0], L: [0, 0, 0]}),
        "arm_left": {"rotation": cycle(L, 12, lambda ph: [-4 + 2 * wave(ph, 0.2), 0, 1.5 * wave(ph)])},
        "arm_left_lower": {"rotation": cycle(L, 12, lambda ph: [-16 + 3 * wave(ph, 0.3), 0, 0])},
        "wrist_left": {"rotation": cycle(L, 12, lambda ph: [6 + 3 * wave(ph, 0.4), 0, -3])},
        # fidgeting fingers: they rub and curl one after the other
        "index_left": {"rotation": cycle(L / 2, 8, lambda ph: [-10 - 14 * max(0.0, wave(ph)), 0, 8 * max(0.0, wave(ph))])},
        "fingers_left": {"rotation": cycle(L / 2, 8, lambda ph: [-6 - 16 * max(0.0, wave(ph, -0.15)), 0, 10 * max(0.0, wave(ph, -0.15))])},
        "thumb_left": {"rotation": cycle(L / 2, 8, lambda ph: [-4 - 12 * max(0.0, wave(ph, -0.3)), 0, 10 * max(0.0, wave(ph, -0.3))])},
        "sleeve_left": {"rotation": cycle(L, 12, lambda ph: [2 * wave(ph, 0.35), 0, 0])},
        "sleeve_right": {"rotation": cycle(L, 12, lambda ph: [2 * wave(ph, 0.6), 0, 0])},
        "skirt_back": {"rotation": cycle(L, 12, lambda ph: [1 * wave(ph, 0.3), 0, 0])},
        "skirt_side_left": {"rotation": cycle(L, 12, lambda ph: [0, 0, -1.2 * wave(ph, 0.2)])},
        "skirt_side_right": {"rotation": cycle(L, 12, lambda ph: [0, 0, -1.2 * wave(ph, 0.2)])},
        "hat_mid": {"rotation": cycle(L, 12, lambda ph: [1 * wave(ph, 0.3), 0, 1 * wave(ph)])},
        "hat_upper": {"rotation": cycle(L, 12, lambda ph: [2 * wave(ph, 0.4), 0, 2 * wave(ph, 0.1)])},
        "hat_tip": {"rotation": cycle(L, 12, lambda ph: [3 * wave(ph, 0.5), 0, 3 * wave(ph, 0.2)])},
        "hat_point": {"rotation": cycle(L, 12, lambda ph: [5 * wave(ph, 0.6), 0, 5 * wave(ph, 0.3)])},
        "vial_green": {"rotation": cycle(L, 12, lambda ph: [2 * wave(ph, 0.2), 0, 2 * wave(ph, 0.1)])},
        "vial_red": {"rotation": cycle(L, 12, lambda ph: [2 * wave(ph, 0.4), 0, 2 * wave(ph, 0.3)])},
        "vial_violet": {"rotation": cycle(L, 12, lambda ph: [0, 0, 3 * wave(ph, 0.15)])},
        "pouch": {"rotation": cycle(L, 12, lambda ph: [0, 0, -2 * wave(ph, 0.25)])},
    }
    for name, off in (("hair_back_mid", 0.1), ("hair_back_left", 0.25), ("hair_back_right", 0.0),
                      ("hair_left", 0.35), ("hair_right", 0.6)):
        idle[name] = {"rotation": cycle(L, 12, lambda ph, off=off: [1.5 * wave(ph, off), 0, 1.2 * wave(ph, off + 0.25)])}
        idle[f"{name}_tip"] = {"rotation": cycle(L, 12, lambda ph, off=off: [2.5 * wave(ph, off - 0.12), 0, 2 * wave(ph, off + 0.1)])}
    for name, off in (("charm_left", 0.1), ("charm_right", 0.6), ("charm_back", 0.35)):
        idle[name] = {"rotation": cycle(L, 12, lambda ph, off=off: [5 * wave(ph, off), 0, 3 * wave(ph, off + 0.3)])}
    idle.update(_hold_cycle(L, 12, lambda ph: breath(ph) + 0.6 * wave(2 * ph, 0.1)))

    # ---------------------------------------------------------------- walk: an old woman's hobble
    # The right (bad) leg takes a shorter, stiffer step; she dips onto the left (good) leg. The knee
    # folds in the swing phase, the foot rolls heel to toe, hips twist against the shoulders.
    P = 1.4
    sw = lambda ph, off=0.0: max(0.0, _m.sin(2 * _m.pi * (ph - 0.25 + off)))  # swing phase of a leg
    walk = {
        "leg_left": {"rotation": cycle(P, 12, lambda ph: [-18 * wave(ph), 0, 0])},
        "leg_right": {"rotation": cycle(P, 12, lambda ph: [12 * wave(ph), 0, 0])},
        "leg_left_lower": {"rotation": cycle(P, 12, lambda ph: [34 * sw(ph, 0.5), 0, 0])},
        "leg_right_lower": {"rotation": cycle(P, 12, lambda ph: [22 * sw(ph), 0, 0])},
        "foot_left": {"rotation": cycle(P, 12, lambda ph: [10 * wave(ph, 0.05) - 12 * sw(ph, 0.5), 0, 0])},
        "foot_right": {"rotation": cycle(P, 12, lambda ph: [-8 * wave(ph, 0.05) - 8 * sw(ph), 0, 0])},
        "hips": {"rotation": cycle(P, 12, lambda ph: [0, 6 * wave(ph), 3 * wave(ph, 0.05)])},
        "root": {"position": cycle(P, 12, lambda ph: [0, 0.6 * max(0.0, wave(ph, 0.25)) - 0.9 * max(0.0, -wave(ph, 0.25)), 0])},
        "waist": {"rotation": cycle(P, 12, lambda ph: [1 + 1.5 * wave(2 * ph, 0.1), -3 * wave(ph), -1.5 * wave(ph, 0.05)])},
        "chest": {"rotation": cycle(P, 12, lambda ph: [2 + 1.5 * wave(2 * ph, 0.15), -5 * wave(ph), -2 * wave(ph, 0.1)])},
        "head": {"rotation": cycle(P, 12, lambda ph: [-1.5 * wave(2 * ph, 0.25), 6 * wave(ph), 2.5 * wave(ph, 0.15)])},
        "jaw": {"rotation": cycle(P, 12, lambda ph: [2 + 2 * max(0.0, wave(2 * ph, 0.3)), 0, 0])},
        "arm_left": {"rotation": cycle(P, 12, lambda ph: [16 * wave(ph), 0, 2])},
        "arm_left_lower": {"rotation": cycle(P, 12, lambda ph: [-18 - 12 * max(0.0, -wave(ph, -0.1)), 0, 0])},
        "wrist_left": {"rotation": cycle(P, 12, lambda ph: [10 * wave(ph, -0.2), 0, -3])},
        "sleeve_left": {"rotation": cycle(P, 12, lambda ph: [6 + 6 * wave(ph, -0.15), 0, 0])},
        "sleeve_right": {"rotation": cycle(P, 12, lambda ph: [4 + 3 * wave(2 * ph, -0.1), 0, 0])},
        "index_left": {"rotation": cycle(P, 12, lambda ph: [6 * wave(ph, -0.3), 0, 0])},
        "fingers_left": {"rotation": cycle(P, 12, lambda ph: [7 * wave(ph, -0.35), 0, 0])},
        "thumb_left": {"rotation": cycle(P, 12, lambda ph: [6 * wave(ph, -0.4), 0, 0])},
        # skirt: the front panels are kicked by the knees, the back panel trails, the sides sway
        "skirt_front_left": {"rotation": cycle(P, 12, lambda ph: [-14 * max(0.0, -wave(ph, -0.05)), 0, 0])},
        "skirt_front_right": {"rotation": cycle(P, 12, lambda ph: [-10 * max(0.0, wave(ph, -0.05)), 0, 0])},
        "skirt_under": {"rotation": cycle(P, 12, lambda ph: [-4 * abs(wave(ph, -0.05)), 0, 0])},
        "skirt_back": {"rotation": cycle(P, 12, lambda ph: [8 + 4 * wave(2 * ph, -0.1), 0, 2 * wave(ph, -0.1)])},
        "skirt_side_left": {"rotation": cycle(P, 12, lambda ph: [3 * wave(ph, -0.1), 0, -4 * max(0.0, wave(ph, -0.15))])},
        "skirt_side_right": {"rotation": cycle(P, 12, lambda ph: [-3 * wave(ph, -0.1), 0, 4 * max(0.0, -wave(ph, -0.15))])},
        "hat_mid": {"rotation": cycle(P, 12, lambda ph: [2 * wave(2 * ph, -0.1), 0, 1.5 * wave(ph)])},
        "hat_upper": {"rotation": cycle(P, 12, lambda ph: [3 * wave(2 * ph, -0.2), 0, 2.5 * wave(ph, -0.1)])},
        "hat_tip": {"rotation": cycle(P, 12, lambda ph: [5 * wave(2 * ph, -0.3), 0, 4 * wave(ph, -0.2)])},
        "hat_point": {"rotation": cycle(P, 12, lambda ph: [8 * wave(2 * ph, -0.4), 0, 6 * wave(ph, -0.3)])},
        "vial_green": {"rotation": cycle(P, 12, lambda ph: [6 * wave(2 * ph, -0.2), 0, 5 * wave(ph, -0.15)])},
        "vial_red": {"rotation": cycle(P, 12, lambda ph: [6 * wave(2 * ph, -0.3), 0, 5 * wave(ph, -0.35)])},
        "vial_violet": {"rotation": cycle(P, 12, lambda ph: [8 * wave(ph, -0.2), 0, 3 * wave(2 * ph, -0.2)])},
        "pouch": {"rotation": cycle(P, 12, lambda ph: [-8 * wave(ph, -0.2), 0, -3 * wave(2 * ph, -0.2)])},
    }
    for name, off in (("hair_back_mid", 0.1), ("hair_back_left", 0.2), ("hair_back_right", 0.0),
                      ("hair_left", 0.3), ("hair_right", 0.5)):
        walk[name] = {"rotation": cycle(P, 12, lambda ph, off=off: [4 + 3 * wave(2 * ph, -0.1 - off / 4), 0, 3 * wave(ph, -off)])}
        walk[f"{name}_tip"] = {"rotation": cycle(P, 12, lambda ph, off=off: [3 + 5 * wave(2 * ph, -0.25 - off / 4), 0, 4 * wave(ph, -0.15 - off)])}
    for name, off in (("charm_left", 0.0), ("charm_right", 0.5), ("charm_back", 0.25)):
        walk[name] = {"rotation": cycle(P, 12, lambda ph, off=off: [10 * wave(2 * ph, off - 0.2), 0, 8 * wave(ph, off)])}
    walk.update(_hold_cycle(P, 12, lambda ph: 3 + 1.5 * wave(2 * ph, 0.1) + 1.5 * wave(2 * ph, 0.15)))

    # ---------------------------------------------------------------- attack: overhead smash with the potion arm
    T1, T2, T3, T4 = 0.22, 0.34, 0.45, 0.7
    strike = {
        "arm_right": _k({0: HOLD_ARM, T1: [-165, -10, 18], T2: [-40, 15, -6], T3: [-30, 10, -4], T4: HOLD_ARM}),
        "arm_right_lower": _k({0: HOLD_LOWER, T1: [-55, 0, 0], T2: [-8, 0, 0], T3: [-14, 0, 0], T4: HOLD_LOWER}),
        "wrist_right": _k({0: HOLD_WRIST, T1: [-25, 0, 0], T2: [15, 0, 0], T3: [5, 0, 0], T4: HOLD_WRIST}),
        "waist": _k({0: [0, 0, 0], T1: [-6, 12, 0], T2: [8, -14, 0], T3: [6, -8, 0], T4: [0, 0, 0]}),
        "chest": _k({0: [0, 0, 0], T1: [-8, 10, 0], T2: [12, -10, 0], T3: [9, -5, 0], T4: [0, 0, 0]}),
        "head": _k({0: [0, 0, 0], T1: [-6, -8, 0], T2: [4, 8, 0], T3: [0, 4, 0], T4: [0, 0, 0]}),
        "jaw": _k({0: [0, 0, 0], T1: [6, 0, 0], T2: [22, 0, 0], T3: [14, 0, 0], T4: [0, 0, 0]}),
        "arm_left": _k({0: [0, 0, 0], T1: [18, 0, -10], T2: [-24, 0, -6], T3: [-16, 0, -4], T4: [0, 0, 0]}),
        "arm_left_lower": _k({0: [0, 0, 0], T1: [-30, 0, 0], T2: [-10, 0, 0], T4: [0, 0, 0]}),
        "index_left": _k({0: [0, 0, 0], T2: [-20, 0, 18], T4: [0, 0, 0]}),
        "thumb_left": _k({0: [0, 0, 0], T2: [-20, 0, -14], T4: [0, 0, 0]}),
        "leg_left": _k({0: [0, 0, 0], T1: [6, 0, 0], T2: [-14, 0, 0], T4: [0, 0, 0]}),
        "leg_left_lower": _k({0: [0, 0, 0], T2: [16, 0, 0], T4: [0, 0, 0]}),
        "sleeve_right": _k({0: [0, 0, 0], T1: [20, 0, 0], T2: [-30, 0, 0], T3: [12, 0, 0], T4: [0, 0, 0]}),
        "skirt_front_left": _k({0: [0, 0, 0], T2: [-10, 0, 0], T4: [0, 0, 0]}),
        "skirt_back": _k({0: [0, 0, 0], T2: [10, 0, 0], T4: [0, 0, 0]}),
        "hat_tip": _k({0: [0, 0, 0], T1: [-10, 0, 0], T2: [16, 0, 0], T3: [-6, 0, 0], T4: [0, 0, 0]}),
        "hat_point": _k({0: [0, 0, 0], T1: [-18, 0, 0], T2: [28, 0, 0], T3: [-10, 0, 0], T4: [0, 0, 0]}),
        "hair_back_mid": _k({0: [0, 0, 0], T1: [6, 0, 0], T2: [-6, 0, 0], T4: [0, 0, 0]}),
        "hair_back_mid_tip": _k({0: [0, 0, 0], T2: [10, 0, 0], T3: [-6, 0, 0], T4: [0, 0, 0]}),
    }

    # ---------------------------------------------------------------- pulse: crouch, then fling everything out
    A, B, E = 0.35, 0.5, 1.0
    pulse = {
        "root": _k({0: [0, 0, 0], A: [0, -1.2, 0], B: [0, 0.6, 0], 0.7: [0, 0, 0], E: [0, 0, 0]}, "position"),
        "leg_left": _k({0: [0, 0, 0], A: [-14, 0, 0], B: [4, 0, -4], E: [0, 0, 0]}),
        "leg_right": _k({0: [0, 0, 0], A: [-14, 0, 0], B: [4, 0, 4], E: [0, 0, 0]}),
        "leg_left_lower": _k({0: [0, 0, 0], A: [26, 0, 0], B: [-6, 0, 0], E: [0, 0, 0]}),
        "leg_right_lower": _k({0: [0, 0, 0], A: [26, 0, 0], B: [-6, 0, 0], E: [0, 0, 0]}),
        "foot_left": _k({0: [0, 0, 0], A: [-10, 0, 0], B: [2, 0, 0], E: [0, 0, 0]}),
        "foot_right": _k({0: [0, 0, 0], A: [-10, 0, 0], B: [2, 0, 0], E: [0, 0, 0]}),
        "waist": _k({0: [0, 0, 0], A: [10, 0, 0], B: [-14, 0, 0], 0.75: [-8, 0, 0], E: [0, 0, 0]}),
        "chest": _k({0: [0, 0, 0], A: [12, 0, 0], B: [-18, 0, 0], 0.75: [-10, 0, 0], E: [0, 0, 0]}),
        "head": _k({0: [0, 0, 0], A: [12, 0, 0], B: [-20, 0, 0], 0.75: [-12, 0, 0], E: [0, 0, 0]}),
        "jaw": _k({0: [0, 0, 0], A: [2, 0, 0], B: [28, 0, 0], 0.75: [22, 0, 0], E: [0, 0, 0]}),
        "arm_left": _k({0: [0, 0, 0], A: [-30, 0, 20], B: [-10, 0, -100], 0.75: [-12, 0, -90], E: [0, 0, 0]}),
        "arm_right": _k({0: HOLD_ARM, A: [-30, 0, -20], B: [-10, 0, 100], 0.75: [-12, 0, 90], E: HOLD_ARM}),
        "arm_left_lower": _k({0: [0, 0, 0], A: [-70, 0, 0], B: [-4, 0, 0], E: [0, 0, 0]}),
        "arm_right_lower": _k({0: HOLD_LOWER, A: [-70, 0, 0], B: [-4, 0, 0], E: HOLD_LOWER}),
        "wrist_left": _k({0: [0, 0, 0], A: [-20, 0, 0], B: [0, 0, 20], E: [0, 0, 0]}),
        "index_left": _k({0: [0, 0, 0], A: [-40, 0, 0], B: [-10, 0, 25], E: [0, 0, 0]}),
        "fingers_left": _k({0: [0, 0, 0], A: [-40, 0, 0], B: [0, 0, 10], E: [0, 0, 0]}),
        "thumb_left": _k({0: [0, 0, 0], A: [-40, 0, 0], B: [10, 0, 0], E: [0, 0, 0]}),
        "sleeve_left": _k({0: [0, 0, 0], A: [-10, 0, 0], B: [30, 0, 0], 0.7: [-8, 0, 0], E: [0, 0, 0]}),
        "sleeve_right": _k({0: [0, 0, 0], A: [-10, 0, 0], B: [30, 0, 0], 0.7: [-8, 0, 0], E: [0, 0, 0]}),
        "skirt_front_left": _k({0: [0, 0, 0], A: [2, 0, 0], B: [-26, 0, -6], 0.75: [-10, 0, -2], E: [0, 0, 0]}),
        "skirt_front_right": _k({0: [0, 0, 0], A: [2, 0, 0], B: [-26, 0, 6], 0.75: [-10, 0, 2], E: [0, 0, 0]}),
        "skirt_back": _k({0: [0, 0, 0], A: [-2, 0, 0], B: [26, 0, 0], 0.75: [10, 0, 0], E: [0, 0, 0]}),
        "skirt_side_left": _k({0: [0, 0, 0], B: [0, 0, -24], 0.75: [0, 0, -8], E: [0, 0, 0]}),
        "skirt_side_right": _k({0: [0, 0, 0], B: [0, 0, 24], 0.75: [0, 0, 8], E: [0, 0, 0]}),
        "hat_mid": _k({0: [0, 0, 0], B: [10, 0, 0], E: [0, 0, 0]}),
        "hat_tip": _k({0: [0, 0, 0], B: [24, 0, 0], 0.75: [-8, 0, 0], E: [0, 0, 0]}),
        "hat_point": _k({0: [0, 0, 0], B: [38, 0, 0], 0.75: [-12, 0, 0], E: [0, 0, 0]}),
    }
    for name in ("hair_back_mid", "hair_back_left", "hair_back_right"):
        pulse[name] = _k({0: [0, 0, 0], B: [30, 0, 0], 0.75: [12, 0, 0], E: [0, 0, 0]})
        pulse[name + "_tip"] = _k({0: [0, 0, 0], B: [20, 0, 0], 0.75: [-6, 0, 0], E: [0, 0, 0]})
    for name, s in (("hair_left", -1), ("hair_right", 1)):
        pulse[name] = _k({0: [0, 0, 0], B: [20, 0, 18 * s], E: [0, 0, 0]})
    _from_hold(pulse, E)

    # ---------------------------------------------------------------- summon: arms up in a V, cackling
    U, H, E = 0.5, 1.1, 1.5
    cackle = {0: [0, 0, 0], U: [10, 0, 0], 0.62: [24, 0, 0], 0.72: [12, 0, 0], 0.82: [26, 0, 0], 0.92: [12, 0, 0],
              1.02: [24, 0, 0], H: [16, 0, 0], E: [0, 0, 0]}
    summon = {
        "root": _k({0: [0, 0, 0], U: [0, 1.5, 0], H: [0, 2, 0], 1.3: [0, -0.4, 0], E: [0, 0, 0]}, "position"),
        "foot_left": _k({0: [0, 0, 0], U: [22, 0, 0], H: [26, 0, 0], 1.3: [0, 0, 0], E: [0, 0, 0]}),
        "foot_right": _k({0: [0, 0, 0], U: [22, 0, 0], H: [26, 0, 0], 1.3: [0, 0, 0], E: [0, 0, 0]}),
        "leg_left": _k({0: [0, 0, 0], U: [6, 0, 0], H: [6, 0, 0], E: [0, 0, 0]}),
        "leg_right": _k({0: [0, 0, 0], U: [6, 0, 0], H: [6, 0, 0], E: [0, 0, 0]}),
        "leg_left_lower": _k({0: [0, 0, 0], U: [-12, 0, 0], H: [-12, 0, 0], E: [0, 0, 0]}),
        "leg_right_lower": _k({0: [0, 0, 0], U: [-12, 0, 0], H: [-12, 0, 0], E: [0, 0, 0]}),
        "waist": _k({0: [0, 0, 0], U: [-8, 0, 0], H: [-10, 0, 0], E: [0, 0, 0]}),
        "chest": _k({0: [0, 0, 0], U: [-14, 0, 0], H: [-16, 0, 0], E: [0, 0, 0]}),
        "head": _k({0: [0, 0, 0], U: [-14, 0, 0], H: [-20, 0, 0], E: [0, 0, 0]}),
        "jaw": _k(cackle),
        "arm_left": _k({0: [0, 0, 0], U: [-150, 0, 30], H: [-158, 0, 34], E: [0, 0, 0]}),
        "arm_right": _k({0: HOLD_ARM, U: [-150, 0, -30], H: [-158, 0, -34], E: HOLD_ARM}),
        "arm_left_lower": _k({0: [0, 0, 0], U: [-24, 0, 0], H: [-12, 0, 0], E: [0, 0, 0]}),
        "arm_right_lower": _k({0: HOLD_LOWER, U: [-24, 0, 0], H: [-12, 0, 0], E: HOLD_LOWER}),
        "wrist_left": _k({0: [0, 0, 0], U: [10, 0, 0], H: [20, 0, 0], E: [0, 0, 0]}),
        "wrist_right": _k({0: HOLD_WRIST, U: [10, 0, 0], H: [20, 0, 0], E: HOLD_WRIST}),
        "index_left": _k({0: [0, 0, 0], U: [-15, 0, 22], H: [-20, 0, 26], E: [0, 0, 0]}),
        "fingers_left": _k({0: [0, 0, 0], U: [-10, 0, 6], H: [-12, 0, 8], E: [0, 0, 0]}),
        "thumb_left": _k({0: [0, 0, 0], U: [-15, 0, -14], H: [-18, 0, -18], E: [0, 0, 0]}),
        "sleeve_left": _k({0: [0, 0, 0], U: [-20, 0, 0], H: [-14, 0, 0], E: [0, 0, 0]}),
        "sleeve_right": _k({0: [0, 0, 0], U: [-20, 0, 0], H: [-14, 0, 0], E: [0, 0, 0]}),
        "hat_tip": _k({0: [0, 0, 0], U: [10, 0, 0], H: [14, 0, 0], E: [0, 0, 0]}),
        "hat_point": _k({0: [0, 0, 0], U: [16, 0, 0], H: [22, 0, 0], 1.3: [-8, 0, 0], E: [0, 0, 0]}),
        "skirt_back": _k({0: [0, 0, 0], U: [-4, 0, 0], 1.3: [6, 0, 0], E: [0, 0, 0]}),
    }
    for name in ("hair_back_mid", "hair_back_left", "hair_back_right"):
        summon[name] = _k({0: [0, 0, 0], U: [12, 0, 0], H: [16, 0, 0], E: [0, 0, 0]})
    _from_hold(summon, E)

    # ---------------------------------------------------------------- brew: lift the potion to the mouth and drink
    brew = {
        "arm_right": _k({0: HOLD_ARM, 0.35: BREW_ARM_LIFT, 0.5: BREW_ARM, 0.9: BREW_ARM, 1.2: HOLD_ARM}),
        "arm_right_lower": _k({0: HOLD_LOWER, 0.35: BREW_LOWER_LIFT, 0.5: BREW_LOWER, 0.9: BREW_LOWER, 1.2: HOLD_LOWER}),
        "wrist_right": _k({0: HOLD_WRIST, 0.35: BREW_WRIST_LIFT, 0.5: BREW_WRIST, 0.9: BREW_WRIST, 1.2: HOLD_WRIST}),
        "head": _k({0: [0, 0, 0], 0.35: [-8, 0, 0], 0.5: [-24, 0, 0], 0.7: [-26, 0, 0], 0.9: [-27, 0, 0], 1.2: [0, 0, 0]}),
        "jaw": _k({0: [0, 0, 0], 0.35: [8, 0, 0], 0.5: [14, 0, 0], 0.9: [14, 0, 0], 1.0: [2, 0, 0], 1.2: [0, 0, 0]}),
        "chest": _k({0: [0, 0, 0], 0.35: [-4, 0, 0], 0.5: [-8, 0, 0], 0.9: [-9, 0, 0], 1.2: [0, 0, 0]}),
        "arm_left": _k({0: [0, 0, 0], 0.35: [-8, 0, -12], 0.9: [-10, 0, -14], 1.2: [0, 0, 0]}),
        "arm_left_lower": _k({0: [0, 0, 0], 0.35: [-50, 0, 0], 0.9: [-55, 0, 0], 1.2: [0, 0, 0]}),
        "hair_back_mid": _k({0: [0, 0, 0], 0.9: [10, 0, 0], 1.2: [0, 0, 0]}),
        "hair_back_left": _k({0: [0, 0, 0], 0.9: [8, 0, 0], 1.2: [0, 0, 0]}),
        "hair_back_right": _k({0: [0, 0, 0], 0.9: [8, 0, 0], 1.2: [0, 0, 0]}),
        "hat_point": _k({0: [0, 0, 0], 0.5: [14, 0, 0], 0.9: [18, 0, 0], 1.05: [-6, 0, 0], 1.2: [0, 0, 0]}),
        "sleeve_right": _k({0: [0, 0, 0], 0.35: [20, 0, 0], 0.5: [30, 0, 0], 0.9: [30, 0, 0], 1.2: [0, 0, 0]}),
    }

    # ---------------------------------------------------------------- curse: the left hand points, the fingers splay
    E = 1.0
    curse = {
        "arm_left": _k({0: [0, 0, 0], 0.2: [-70, 0, 0], 0.32: [-100, -6, 0], 0.8: [-96, -6, 0], E: [0, 0, 0]}),
        "arm_left_lower": _k({0: [0, 0, 0], 0.2: [-40, 0, 0], 0.32: [0, 0, 0], 0.8: [-4, 0, 0], E: [0, 0, 0]}),
        "wrist_left": _k({0: [0, 0, 0], 0.32: [10, 0, 0], 0.8: [6, 0, 0], E: [0, 0, 0]}),
        "index_left": _k({0: [0, 0, 0], 0.32: [-12, 0, 0], 0.8: [-10, 0, 0], E: [0, 0, 0]}),
        "fingers_left": _k({0: [0, 0, 0], 0.32: [20, 0, 28], 0.8: [24, 0, 30], E: [0, 0, 0]}),
        "thumb_left": _k({0: [0, 0, 0], 0.32: [30, 0, -30], 0.8: [34, 0, -32], E: [0, 0, 0]}),
        "sleeve_left": _k({0: [0, 0, 0], 0.32: [40, 0, 0], 0.45: [28, 0, 0], 0.8: [34, 0, 0], E: [0, 0, 0]}),
        "arm_right": _k({0: HOLD_ARM, 0.3: [6, 6, 10], 0.8: [4, 6, 10], E: HOLD_ARM}),
        "arm_right_lower": _k({0: HOLD_LOWER, 0.3: [-90, 0, 0], 0.8: [-88, 0, 0], E: HOLD_LOWER}),
        "wrist_right": _k({0: HOLD_WRIST, 0.3: [-6, 0, 0], 0.8: [-6, 0, 0], E: HOLD_WRIST}),
        "waist": _k({0: [0, 0, 0], 0.3: [2, 5, 0], E: [0, 0, 0]}),
        "chest": _k({0: [0, 0, 0], 0.3: [4, 8, 0], 0.8: [4, 7, 0], E: [0, 0, 0]}),
        "head": _k({0: [0, 0, 0], 0.3: [-2, -12, -6], 0.8: [-2, -11, -6], E: [0, 0, 0]}),
        "jaw": _k({0: [0, 0, 0], 0.3: [16, 0, 0], 0.42: [6, 0, 0], 0.52: [18, 0, 0], 0.62: [6, 0, 0],
                   0.72: [16, 0, 0], 0.85: [4, 0, 0], E: [0, 0, 0]}),
        "leg_left": _k({0: [0, 0, 0], 0.3: [-12, 0, 0], E: [0, 0, 0]}),
        "leg_left_lower": _k({0: [0, 0, 0], 0.3: [10, 0, 0], E: [0, 0, 0]}),
        "skirt_front_left": _k({0: [0, 0, 0], 0.3: [-10, 0, 0], E: [0, 0, 0]}),
        "hat_point": _k({0: [0, 0, 0], 0.3: [-14, 0, 0], 0.45: [10, 0, 0], E: [0, 0, 0]}),
    }
    _from_hold(curse, E)

    # ---------------------------------------------------------------- hurt: flinch with a squawk
    hurt = {
        "chest": _k({0: [0, 0, 0], 0.08: [-10, 10, 0], 0.18: [4, -5, 0], 0.3: [0, 0, 0]}),
        "waist": _k({0: [0, 0, 0], 0.08: [-5, 4, 0], 0.3: [0, 0, 0]}),
        "head": _k({0: [0, 0, 0], 0.08: [-14, -6, 4], 0.3: [0, 0, 0]}),
        "jaw": _k({0: [0, 0, 0], 0.08: [22, 0, 0], 0.22: [8, 0, 0], 0.3: [0, 0, 0]}),
        "arm_left": _k({0: [0, 0, 0], 0.08: [-25, 0, -18], 0.3: [0, 0, 0]}),
        "arm_left_lower": _k({0: [0, 0, 0], 0.08: [-30, 0, 0], 0.3: [0, 0, 0]}),
        "index_left": _k({0: [0, 0, 0], 0.08: [-10, 0, 20], 0.3: [0, 0, 0]}),
        "thumb_left": _k({0: [0, 0, 0], 0.08: [-10, 0, -20], 0.3: [0, 0, 0]}),
        "hat_tip": _k({0: [0, 0, 0], 0.1: [18, 0, 0], 0.3: [0, 0, 0]}),
        "hat_point": _k({0: [0, 0, 0], 0.1: [32, 0, 0], 0.22: [-8, 0, 0], 0.3: [0, 0, 0]}),
        "hair_back_mid": _k({0: [0, 0, 0], 0.12: [10, 0, 0], 0.3: [0, 0, 0]}),
        "skirt_back": _k({0: [0, 0, 0], 0.12: [6, 0, 0], 0.3: [0, 0, 0]}),
    }
    _from_hold(hurt, 0.3)

    # ---------------------------------------------------------------- death: buckle, sway, topple onto her side
    D = 1.6
    death = {
        "root": {"rotation": kf({0: [0, 0, 0], 0.45: [6, 0, -6], 0.9: [10, 0, 60], 1.05: [8, 0, 96], 1.2: [8, 0, 88], D: [8, 0, 90]}),
                 "position": kf({0: [0, 0, 0], 0.45: [0, -2, 0], 0.9: [0, 2, 0], 1.05: [0, 4.5, 0], D: [0, 4.5, 0]})},
        "leg_left": _k({0: [0, 0, 0], 0.45: [-24, 0, 0], 1.05: [-30, 0, 0], D: [-30, 0, 0]}),
        "leg_right": _k({0: [0, 0, 0], 0.45: [-20, 0, 0], 1.05: [-10, 0, 0], D: [-12, 0, 0]}),
        "leg_left_lower": _k({0: [0, 0, 0], 0.45: [40, 0, 0], 1.05: [50, 0, 0], D: [50, 0, 0]}),
        "leg_right_lower": _k({0: [0, 0, 0], 0.45: [36, 0, 0], 1.05: [20, 0, 0], D: [22, 0, 0]}),
        "waist": _k({0: [0, 0, 0], 0.45: [10, 0, 0], 1.05: [14, 0, 0], D: [12, 0, 0]}),
        "chest": _k({0: [0, 0, 0], 0.45: [14, 0, 0], 1.05: [8, 0, 0], D: [10, 0, 0]}),
        "head": _k({0: [0, 0, 0], 0.45: [-16, 0, 0], 1.05: [10, 0, 10], 1.2: [4, 0, 6], D: [6, 0, 8]}),
        "jaw": _k({0: [0, 0, 0], 0.3: [26, 0, 0], 0.9: [18, 0, 0], 1.2: [12, 0, 0], D: [14, 0, 0]}),
        "arm_left": _k({0: [0, 0, 0], 0.45: [-50, 0, -30], 1.05: [-60, 0, -40], D: [-58, 0, -38]}),
        "arm_left_lower": _k({0: [0, 0, 0], 0.45: [-30, 0, 0], D: [-10, 0, 0]}),
        "arm_right": _k({0: HOLD_ARM, 0.45: [-30, 0, 30], 1.05: [-20, 0, 50], D: [-18, 0, 48]}),
        "arm_right_lower": _k({0: HOLD_LOWER, 0.45: [-40, 0, 0], D: [-20, 0, 0]}),
        "wrist_right": _k({0: HOLD_WRIST, D: [10, 0, 0]}),
        "index_left": _k({0: [0, 0, 0], 0.45: [-30, 0, 20], D: [-40, 0, 10]}),
        "fingers_left": _k({0: [0, 0, 0], 0.45: [-30, 0, 0], D: [-50, 0, 0]}),
        "thumb_left": _k({0: [0, 0, 0], 0.45: [-30, 0, -20], D: [-40, 0, -10]}),
        "hat": {"position": kf({0: [0, 0, 0], 0.9: [0, 2, 0], 1.2: [0, 1, -5], D: [0, -1, -7]}),
                "rotation": kf({0: [0, 0, 0], 0.9: [-10, 0, 0], 1.2: [-40, 0, 10], D: [-55, 0, 18]})},
        "hat_point": _k({0: [0, 0, 0], 1.05: [30, 0, 0], 1.25: [-10, 0, 0], D: [10, 0, 0]}),
        "skirt_back": _k({0: [0, 0, 0], 1.05: [-12, 0, 0], D: [-6, 0, 0]}),
        "skirt_side_left": _k({0: [0, 0, 0], 1.05: [0, 0, -14], D: [0, 0, -10]}),
    }
    for name in ("hair_back_mid", "hair_back_left", "hair_back_right", "hair_left", "hair_right"):
        death[name] = _k({0: [0, 0, 0], 1.05: [0, 0, -40], 1.25: [0, 0, -55], D: [0, 0, -50]})

    # ---------------------------------------------------------------- timing against the Java side
    # attack: the potion leaves on the trigger tick (performRangedAttack / curseBrew), the action
    # controller blends 2 ticks in: a short wind-up (0.1) and the release at 0.18 s (tick ~6), then
    # a longer follow-through and settle.
    strike = warp_clip_bones(_from_hold(strike, T4), ((0, 0), (T1, 0.1), (T2, 0.18), (T3, 0.28), (T4, 0.6)))
    # pulse: the scream and its damage are instant, so the crouch is short (0.18) and the fling lands
    # at 0.3 s (tick 8) while the cackle is still ringing; the long recoil keeps the weight.
    pulse = warp_clip_bones(pulse, ((0, 0), (A, 0.18), (B, 0.3), (0.7, 0.5), (0.75, 0.56), (1.0, 0.9)))
    # summon: the spirits appear on the trigger tick: the arms fly up by 0.3 s, the cackle follows.
    summon = warp_clip_bones(summon, ((0, 0), (U, 0.3), (H, 0.95), (1.3, 1.12), (1.5, 1.4)))
    # death: the entity is removed 20 ticks after death (2-tick blend), only 0.9 s are ever seen:
    # the topple lands at 0.68 s and she lies still by 0.8 s.
    DW = 0.65
    death = warp_clip_bones(death, ((0, 0), (D, D * DW)))
    D = round(D * DW, 3)
    # every hand-keyed action eases in and out of its poses (GeckoLib interpolates linearly)
    # overlapping action: hat, hair, charms, sleeves, skirt panels, vials and pouch trail the body
    loose = ("hat_", "hair_", "charm_", "sleeve_", "skirt_", "vial_", "pouch")
    strike, pulse, summon, brew, curse, hurt = (
        lag_bones(c, loose, 0.05, n) for c, n in ((strike, 0.6), (pulse, 0.9), (summon, 1.4), (brew, 1.2), (curse, 1.0), (hurt, 0.3)))
    strike, pulse, summon, brew, curse, hurt, death = (
        ease_clip_bones(c) for c in (strike, pulse, summon, brew, curse, hurt, death))
    return {"idle": clip(L, idle, loop=True), "walk": clip(P, walk, loop=True), "attack": clip(0.6, strike),
            "pulse": clip(0.9, pulse), "summon": clip(1.4, summon), "brew": clip(1.2, brew), "curse": clip(1.0, curse),
            "hurt": clip(0.3, hurt), "death": clip(D, death, loop="hold_on_last_frame"), **boss_clips()}


# ============================================================================== boss fight clips (01.12.2026)
# Every telegraphed ability is three clips, chained by WitchBossEntity.umrAbilityAnimation:
#   <x>_intro  (one-shot, rest/potion hold -> the ability's charge pose; then GeckoLib loops)
#   <x>_hold   (loop around the charge pose for as long as the Java telegraph lasts: the telegraph
#               shortens with the phase, so the hold, not the clip, carries the variable wait)
#   <x>_end    (one-shot release from the charge pose back to the potion hold; the hit key is
#               documented per clip and the Java side triggers the clip that many ticks early).
# Poses are offsets from the rest posture (GeckoLib adds the geo rotation). ``.pos`` = position channel.
def _base(name: str) -> list:
    if name.endswith(".pos"):
        return [0, 0, 0]
    return list(HOLD_KEYS.get(name, [0, 0, 0]))


def _seq(points: dict) -> dict:
    """{t: pose}: every bone named in any pose gets a key at every t (unnamed -> rest / potion hold)."""
    names = set().union(*[set(p) for p in points.values()])
    out: dict = {}
    for n in sorted(names):
        bone, ch = (n[:-4], "position") if n.endswith(".pos") else (n, "rotation")
        out.setdefault(bone, {})[ch] = kf({t: list(p.get(n, _base(n))) for t, p in points.items()})
    return out


def _hold(pose: dict, period: float, mods: dict, steps: int = 12) -> dict:
    """Loop around ``pose``; mods: bone -> fn(phase) -> offset (zero at phase 0 keeps the seam on the pose)."""
    out: dict = {}
    for n in sorted(set(pose) | set(mods)):
        bone, ch = (n[:-4], "position") if n.endswith(".pos") else (n, "rotation")
        p = list(pose.get(n, _base(n)))
        fn = mods.get(n, lambda ph: [0, 0, 0])
        out.setdefault(bone, {})[ch] = cycle(period, steps, lambda ph, p=p, fn=fn: [a + b for a, b in zip(p, fn(ph))])
    return out


def _w(ax: float = 0, ay: float = 0, az: float = 0, f: int = 1, off: float = 0.0):
    return lambda ph: [ax * wave(f * ph, off), ay * wave(f * ph, off), az * wave(f * ph, off)]


LOOSE = ("hat_", "hair_", "charm_", "sleeve_", "skirt_", "vial_", "pouch")


def _finish(bones: dict, length: float) -> dict:
    return ease_clip_bones(lag_bones(bones, LOOSE, 0.05, length))


def _chain(name: str, pose: dict, intro_len: float, hold_len: float, mods: dict, release: dict, rel_len: float,
           intro_mid: dict | None = None) -> dict:
    """intro (rest -> pose), hold (loop on pose), end (pose -> release keys -> rest)."""
    intro_pts = {0: {}, intro_len: pose}
    if intro_mid:
        intro_pts = {0: {}, intro_len * 0.55: {**pose, **intro_mid}, intro_len: pose}
    # every bone of the chain is keyed in all three clips, so no bone snaps between them
    names = set(pose) | set(mods) | set().union(*[set(p) for p in release.values()])
    full = {n: list(pose.get(n, _base(n))) for n in names}
    intro_pts = {t: ({n: list(p.get(n, _base(n))) for n in names} if t else {}) for t, p in intro_pts.items()}
    intro_pts[intro_len] = full
    rel = {0: full, **{t: {**{n: _base(n) for n in names}, **p} for t, p in release.items()}, rel_len: {}}
    return {f"{name}_intro": clip(intro_len, _finish(_seq(intro_pts), intro_len)),
            f"{name}_hold": clip(hold_len, _hold(full, hold_len, mods), loop=True),
            f"{name}_end": clip(rel_len, _finish(_seq(rel), rel_len))}


def boss_clips() -> dict:
    out: dict = {}
    jaw_chant = lambda ph: [6 * max(0.0, wave(4 * ph)), 0, 0]

    # ---------------------------------------------------------------- barrage: a volley of 3-5 flasks
    # charge: leaning back, the right fist cocked over the shoulder, the left hand at the belt vials.
    # end: five alternating flings at 0.10 / 0.22 / 0.34 / 0.46 / 0.58 s (Java releases its 3-5 potions
    # spread over 3..13 ticks after the trigger), then a 0.5 s settle.
    pose = {"chest": [-6, 14, 0], "waist": [-3, 8, 0], "head": [4, -12, 0], "jaw": [10, 0, 0],
            "arm_right": [-150, -10, 16], "arm_right_lower": [-60, 0, 0], "wrist_right": [-20, 0, 0],
            "arm_left": [12, 0, -8], "arm_left_lower": [-52, 0, 0], "wrist_left": [10, 0, 0],
            "fingers_left": [-40, 0, 0], "index_left": [-35, 0, 0], "thumb_left": [-30, 0, 0],
            "leg_left": [-12, 0, 0], "leg_left_lower": [14, 0, 0], "leg_right": [8, 0, 0],
            "hat_point": [-10, 0, 0], "sleeve_right": [18, 0, 0]}
    rf, rc = {"arm_right": [-38, 14, -6], "arm_right_lower": [-8, 0, 0], "wrist_right": [15, 0, 0]}, \
        {"arm_right": [-140, -10, 14], "arm_right_lower": [-58, 0, 0], "wrist_right": [-20, 0, 0]}
    lf, lc = {"arm_left": [-104, -14, 4], "arm_left_lower": [-6, 0, 0], "fingers_left": [20, 0, 20]}, \
        {"arm_left": [-150, 10, -12], "arm_left_lower": [-40, 0, 0], "fingers_left": [-50, 0, 0]}
    twist_r = {"chest": [12, -14, 0], "waist": [6, -8, 0], "head": [2, 8, 0], "jaw": [20, 0, 0]}
    twist_l = {"chest": [12, 14, 0], "waist": [6, 8, 0], "head": [2, -8, 0], "jaw": [8, 0, 0]}
    keep = {k: v for k, v in pose.items() if k.startswith("leg")}
    out.update(_chain("barrage", pose, 0.4, 1.0, {
        "chest": _w(2, 0, 0, 2), "arm_right": _w(4, 0, 2, 2, 0.1), "fingers_left": _w(12, 0, 0, 4),
        "index_left": _w(10, 0, 0, 4, 0.2), "hat_point": _w(6, 0, 4, 1)}, {
        0.10: {**keep, **twist_r, **rf, **lc, "sleeve_right": [-25, 0, 0]},
        0.22: {**keep, **twist_l, **rc, **lf, "sleeve_left": [-25, 0, 0]},
        0.34: {**keep, **twist_r, **rf, **lc, "sleeve_right": [-25, 0, 0]},
        0.46: {**keep, **twist_l, **rc, **lf, "sleeve_left": [-25, 0, 0]},
        0.58: {**keep, **twist_r, **rf, "arm_left": [-20, 0, -10], "hat_point": [24, 0, 0]},
        0.78: {"chest": [4, -4, 0], "arm_right": [-30, 8, -4], "hat_point": [-8, 0, 0]}}, 1.1))

    # ---------------------------------------------------------------- cauldron rain: stirring the sky
    # charge: up on her toes, both arms overhead round an invisible cauldron, head back, cackling;
    # the hold stirs it in a circle. end: arms whip down and forward (pour) at 0.2 s = the potions drop.
    pose = {"root.pos": [0, 1.2, 0], "foot_left": [20, 0, 0], "foot_right": [20, 0, 0],
            "leg_left": [4, 0, 0], "leg_right": [4, 0, 0], "waist": [-8, 0, 0], "chest": [-12, 0, 0],
            "head": [-6, 0, 0], "jaw": [16, 0, 0],
            "arm_left": [-158, 0, 16], "arm_right": [-158, 0, -16], "arm_left_lower": [-22, 0, 0],
            "arm_right_lower": [-22, 0, 0], "wrist_left": [14, 0, 0], "wrist_right": [14, 0, 0],
            "index_left": [-15, 0, 20], "fingers_left": [-10, 0, 8], "thumb_left": [-15, 0, -14],
            "sleeve_left": [-24, 0, 0], "sleeve_right": [-24, 0, 0], "hat_point": [16, 0, 0], "hat_tip": [8, 0, 0]}
    stir = lambda a, off=0.0: (lambda ph: [a * wave(ph, off), a * 2.2 * wave(ph, off + 0.25), a * wave(ph, off + 0.25)])
    out.update(_chain("rain", pose, 0.5, 1.2, {
        "chest": stir(3), "waist": stir(2, -0.05), "arm_left": stir(5, 0.05), "arm_right": stir(5, 0.05),
        "head": stir(2, -0.1), "jaw": jaw_chant, "hat_point": stir(8, 0.15), "hat_tip": stir(5, 0.1)}, {
        0.10: {"root.pos": [0, 1.6, 0], "chest": [-16, 0, 0], "head": [-14, 0, 0], "jaw": [24, 0, 0],
               "arm_left": [-170, 0, 10], "arm_right": [-170, 0, -10], "foot_left": [22, 0, 0], "foot_right": [22, 0, 0]},
        0.20: {"root.pos": [0, -0.8, 0], "chest": [16, 0, 0], "waist": [8, 0, 0], "head": [4, 0, 0], "jaw": [20, 0, 0],
               "arm_left": [-74, 0, -30], "arm_right": [-74, 0, 30], "arm_left_lower": [-6, 0, 0],
               "arm_right_lower": [-6, 0, 0], "wrist_left": [-20, 0, 0], "wrist_right": [-20, 0, 0],
               "leg_left": [-10, 0, 0], "leg_right": [-10, 0, 0], "sleeve_left": [30, 0, 0], "sleeve_right": [30, 0, 0],
               "hat_point": [-20, 0, 0]},
        0.45: {"chest": [10, 0, 0], "head": [2, 0, 0], "jaw": [10, 0, 0], "arm_left": [-60, 0, -20],
               "arm_right": [-60, 0, 20], "hat_point": [14, 0, 0]}}, 1.0))

    # ---------------------------------------------------------------- hex circle: tracing the rune ring
    # charge: crouched, the left index traces a circle low over the ground, muttering.
    # end: a palm slam on the ground at 0.25 s = the circle ignites.
    pose = {"root.pos": [0, -1.8, 0], "waist": [14, 0, 0], "chest": [18, 0, 0], "head": [-24, 0, 0],
            "jaw": [6, 0, 0], "leg_left": [-30, 0, 0], "leg_left_lower": [40, 0, 0], "foot_left": [-10, 0, 0],
            "leg_right": [-22, 0, 0], "leg_right_lower": [34, 0, 0], "foot_right": [-10, 0, 0],
            "arm_left": [-62, 0, -8], "arm_left_lower": [-10, 0, 0], "wrist_left": [20, 0, 0],
            "index_left": [-10, 0, 0], "fingers_left": [-60, 0, 0], "thumb_left": [-40, 0, 0],
            "arm_right": [8, 0, 12], "arm_right_lower": [-84, 0, 0], "skirt_back": [12, 0, 0],
            "skirt_front_left": [-14, 0, 0], "skirt_front_right": [-12, 0, 0], "hat_point": [14, 0, 0]}
    out.update(_chain("hex", pose, 0.45, 1.6, {
        "arm_left": lambda ph: [10 * wave(ph), 18 * wave(ph, 0.25) - 18 * wave(0, 0.25), 6 * wave(ph)],
        "wrist_left": _w(0, 10, 0, 1, 0.1), "jaw": jaw_chant, "chest": _w(2, 3, 0, 1, 0.1),
        "head": _w(0, 4, 0, 1, 0.2), "hat_point": _w(6, 0, 4, 1, 0.3)}, {
        0.12: {**{k: v for k, v in pose.items() if k.startswith(("leg", "foot", "skirt"))},
               "root.pos": [0, -1.0, 0], "chest": [4, 0, 0], "head": [-10, 0, 0], "jaw": [18, 0, 0],
               "arm_left": [-128, 0, -10], "arm_left_lower": [-20, 0, 0], "wrist_left": [-10, 0, 0],
               "fingers_left": [20, 0, 26], "thumb_left": [30, 0, -30], "hat_point": [-12, 0, 0]},
        0.25: {**{k: v for k, v in pose.items() if k.startswith(("leg", "foot", "skirt"))},
               "root.pos": [0, -2.6, 0], "waist": [18, 0, 0], "chest": [26, 0, 0], "head": [-30, 0, 0], "jaw": [24, 0, 0],
               "arm_left": [-36, 0, -6], "arm_left_lower": [0, 0, 0], "wrist_left": [-30, 0, 0],
               "fingers_left": [20, 0, 26], "thumb_left": [30, 0, -30], "hat_point": [30, 0, 0], "hat_tip": [14, 0, 0]},
        0.45: {"root.pos": [0, -1.2, 0], "chest": [12, 0, 0], "head": [-12, 0, 0], "leg_left": [-14, 0, 0],
               "leg_left_lower": [18, 0, 0], "leg_right": [-10, 0, 0], "leg_right_lower": [14, 0, 0],
               "arm_left": [-40, 0, -6], "hat_point": [-10, 0, 0]}}, 0.8))

    # ---------------------------------------------------------------- polymorph: twirling the curse
    # charge: the left hand up at her chin, index twirling, a sly grin. end: a flick at 0.1 s = the bolt.
    pose = {"arm_left": [-84, -22, 0], "arm_left_lower": [-62, 0, 0], "wrist_left": [0, 0, 0],
            "index_left": [-10, 0, 0], "fingers_left": [-50, 0, 0], "thumb_left": [-30, 0, 0],
            "head": [2, -8, 10], "jaw": [8, 0, 0], "chest": [2, 6, 0], "sleeve_left": [24, 0, 0]}
    out.update(_chain("polymorph", pose, 0.35, 0.8, {
        "index_left": lambda ph: [15 * wave(ph), 0, 15 * wave(ph, 0.25) - 15],
        "wrist_left": lambda ph: [8 * wave(ph, 0.1), 0, 0], "jaw": _w(5, 0, 0, 2),
        "head": _w(0, 0, 3, 1, 0.3)}, {
        0.10: {"arm_left": [-102, -6, 0], "arm_left_lower": [0, 0, 0], "wrist_left": [18, 0, 0],
               "index_left": [-12, 0, 0], "fingers_left": [20, 0, 28], "thumb_left": [30, 0, -30],
               "chest": [6, 10, 0], "head": [-4, -12, -4], "jaw": [22, 0, 0], "sleeve_left": [44, 0, 0]},
        0.25: {"arm_left": [-92, -6, 0], "arm_left_lower": [-6, 0, 0], "wrist_left": [6, 0, 0],
               "fingers_left": [22, 0, 30], "thumb_left": [32, 0, -32], "chest": [4, 8, 0], "jaw": [10, 0, 0],
               "sleeve_left": [26, 0, 0]}}, 0.6))

    # ---------------------------------------------------------------- life drain: the clawing pull
    # charge: both hands clawed forward, mouth open, braced; the hold pulls twice a second (the Java
    # drain pulses every 10 ticks). end: she pulls the stolen life to her chest at 0.2 s.
    pose = {"arm_left": [-88, -10, -6], "arm_right": [-88, 10, 6], "arm_left_lower": [-12, 0, 0],
            "arm_right_lower": [-12, 0, 0], "wrist_left": [22, 0, 0], "wrist_right": [22, 0, 0],
            "fingers_left": [-50, 0, 0], "index_left": [-40, 0, 0], "thumb_left": [-30, 0, 0],
            "chest": [16, 0, 0], "waist": [4, 0, 0], "head": [-6, 0, 0], "jaw": [20, 0, 0],
            "leg_left": [-16, 0, 0], "leg_left_lower": [14, 0, 0], "leg_right": [10, 0, 0],
            "sleeve_left": [20, 0, 0], "sleeve_right": [20, 0, 0], "hair_back_mid": [-6, 0, 0]}
    pull = lambda a: (lambda ph: [a * max(0.0, wave(2 * ph)), 0, 0])
    out.update(_chain("drain", pose, 0.4, 1.0, {
        "arm_left": pull(14), "arm_right": pull(14), "arm_left_lower": pull(-12), "arm_right_lower": pull(-12),
        "chest": pull(-5), "head": pull(-4), "fingers_left": _w(10, 0, 0, 6), "index_left": _w(10, 0, 0, 6, 0.3),
        "jaw": _w(4, 0, 0, 4), "hair_back_mid": _w(6, 0, 0, 2, 0.15)}, {
        0.20: {"arm_left": [-42, 0, 24], "arm_right": [-42, 0, -24], "arm_left_lower": [-100, 0, 0],
               "arm_right_lower": [-100, 0, 0], "wrist_left": [0, 0, 0], "wrist_right": [0, 0, 0],
               "fingers_left": [-80, 0, 0], "index_left": [-80, 0, 0], "chest": [-10, 0, 0], "waist": [-4, 0, 0],
               "head": [-18, 0, 0], "jaw": [26, 0, 0], "hair_back_mid": [12, 0, 0]},
        0.40: {"arm_left": [-30, 0, 16], "arm_right": [-30, 0, -16], "arm_left_lower": [-80, 0, 0],
               "arm_right_lower": [-80, 0, 0], "chest": [-4, 0, 0], "head": [-6, 0, 0], "jaw": [6, 0, 0]}}, 0.7))

    # ---------------------------------------------------------------- root prison: calling the thorns up
    # charge: knees bent, both hands low with clawed palms up, glaring; the fingers flex. end: she
    # yanks both fists up at 0.12 s = the roots snap shut.
    pose = {"root.pos": [0, -1.0, 0], "leg_left": [-18, 0, -4], "leg_left_lower": [24, 0, 0],
            "leg_right": [-14, 0, 4], "leg_right_lower": [20, 0, 0], "chest": [17, 0, 0], "waist": [10, 0, 0],
            "head": [-10, 0, 0], "jaw": [4, 0, 0],
            "arm_left": [-30, 0, -22], "arm_right": [-30, 0, 22], "arm_left_lower": [-42, 0, 0],
            "arm_right_lower": [-42, 0, 0], "wrist_left": [-36, 0, 0], "wrist_right": [-36, 0, 0],
            "fingers_left": [-60, 0, 0], "index_left": [-50, 0, 0], "thumb_left": [-40, 0, 0]}
    out.update(_chain("roots", pose, 0.45, 1.2, {
        "arm_left": _w(3, 0, 2, 3), "arm_right": _w(3, 0, -2, 3, 0.15), "fingers_left": _w(14, 0, 0, 2),
        "index_left": _w(12, 0, 0, 2, 0.2), "thumb_left": _w(10, 0, 0, 2, 0.4), "chest": _w(1.5, 0, 0, 3),
        "jaw": _w(4, 0, 0, 2)}, {
        0.12: {"root.pos": [0, 1.0, 0], "leg_left": [-4, 0, 0], "leg_right": [-4, 0, 0], "chest": [-14, 0, 0],
               "waist": [-6, 0, 0], "head": [-4, 0, 0], "jaw": [26, 0, 0],
               "arm_left": [-132, 0, -18], "arm_right": [-132, 0, 18], "arm_left_lower": [-14, 0, 0],
               "arm_right_lower": [-14, 0, 0], "wrist_left": [10, 0, 0], "wrist_right": [10, 0, 0],
               "fingers_left": [-90, 0, 0], "index_left": [-90, 0, 0], "thumb_left": [-50, 0, 0],
               "hat_point": [-18, 0, 0], "skirt_back": [-8, 0, 0]},
        0.32: {"root.pos": [0, 0.2, 0], "chest": [-6, 0, 0], "head": [-8, 0, 0], "jaw": [12, 0, 0],
               "arm_left": [-110, 0, -14], "arm_right": [-110, 0, 14], "fingers_left": [-90, 0, 0],
               "index_left": [-90, 0, 0], "hat_point": [22, 0, 0], "skirt_back": [8, 0, 0]}}, 0.7))

    # ---------------------------------------------------------------- desperation ritual (levitating)
    # charge (0.8 s): the arms rise wide, palms up, head thrown back; the hold chants for as long as the
    # ritual runs. end = the life nova: arms crossed at 0.25, flung wide at 0.45 s (Java nova tick 9).
    # ritual_break_end: the ritual is broken: she clutches her chest and slumps, back to rest by 1.4 s.
    pose = {"arm_left": [-24, 0, -118], "arm_right": [-24, 0, 118], "arm_left_lower": [-10, 0, 0],
            "arm_right_lower": [-10, 0, 0], "wrist_left": [0, 0, -20], "wrist_right": [0, 0, 20],
            "index_left": [-10, 0, 24], "fingers_left": [0, 0, 10], "thumb_left": [10, 0, 0],
            "chest": [-14, 0, 0], "waist": [-8, 0, 0], "head": [-8, 0, 0], "jaw": [14, 0, 0],
            "hair_back_mid": [-22, 0, 0], "hair_back_left": [-20, 0, -6], "hair_back_right": [-20, 0, 6],
            "hair_left": [-10, 0, -14], "hair_right": [-10, 0, 14], "sleeve_left": [-30, 0, 0],
            "sleeve_right": [-30, 0, 0], "hat_point": [-16, 0, 0], "hat_tip": [-8, 0, 0]}
    out.update(_chain("ritual", pose, 0.8, 2.0, {
        "arm_left": _w(0, 0, -6, 1), "arm_right": _w(0, 0, 6, 1), "chest": _w(-3, 0, 0, 1, 0.1),
        "head": _w(-3, 0, 2, 1, 0.15), "jaw": jaw_chant, "hair_back_mid": _w(6, 0, 0, 2),
        "hair_back_left": _w(6, 0, 3, 2, 0.1), "hair_back_right": _w(6, 0, -3, 2, 0.2),
        "hair_left": _w(4, 0, -4, 2, 0.3), "hair_right": _w(4, 0, 4, 2, 0.4), "hat_point": _w(8, 0, 6, 1, 0.3),
        "sleeve_left": _w(8, 0, 0, 2, 0.25), "sleeve_right": _w(8, 0, 0, 2, 0.35)}, {
        0.25: {"arm_left": [-62, 0, 34], "arm_right": [-62, 0, -34], "arm_left_lower": [-70, 0, 0],
               "arm_right_lower": [-70, 0, 0], "chest": [20, 0, 0], "waist": [10, 0, 0], "head": [10, 0, 0],
               "jaw": [0, 0, 0], "hair_back_mid": [10, 0, 0], "hat_point": [20, 0, 0]},
        0.45: {"arm_left": [-8, 0, -140], "arm_right": [-8, 0, 140], "arm_left_lower": [0, 0, 0],
               "arm_right_lower": [0, 0, 0], "wrist_left": [0, 0, -30], "wrist_right": [0, 0, 30],
               "index_left": [-10, 0, 30], "fingers_left": [20, 0, 28], "thumb_left": [30, 0, -30],
               "chest": [-18, 0, 0], "waist": [-10, 0, 0], "head": [-22, 0, 0], "jaw": [30, 0, 0],
               "hair_back_mid": [-34, 0, 0], "hair_back_left": [-30, 0, -10], "hair_back_right": [-30, 0, 10],
               "sleeve_left": [-40, 0, 0], "sleeve_right": [-40, 0, 0], "hat_point": [-30, 0, 0]},
        0.75: {"arm_left": [-10, 0, -70], "arm_right": [-10, 0, 70], "chest": [-6, 0, 0], "head": [-10, 0, 0],
               "jaw": [8, 0, 0], "hat_point": [12, 0, 0]}}, 1.2))
    names = set(pose) | {"wrist_left", "wrist_right"}
    full = {n: list(pose.get(n, _base(n))) for n in names}
    brk = {0: full,
           0.10: {**{n: _base(n) for n in names}, "chest": [-20, 6, 0], "head": [-24, 0, 6], "jaw": [30, 0, 0],
                  "arm_left": [-30, 0, -90], "arm_right": [-30, 0, 90], "hair_back_mid": [-30, 0, 0]},
           0.40: {**{n: _base(n) for n in names}, "chest": [18, 0, 0], "waist": [8, 0, 0], "head": [4, 0, 8],
                  "jaw": [24, 0, 0], "arm_left": [-56, 0, 38], "arm_right": [-56, 0, -38],
                  "arm_left_lower": [-80, 0, 0], "arm_right_lower": [-80, 0, 0], "fingers_left": [-80, 0, 0],
                  "hair_back_mid": [16, 0, 0], "hair_left": [10, 0, 0], "hair_right": [10, 0, 0], "hat_point": [30, 0, 0]},
           0.90: {**{n: _base(n) for n in names}, "chest": [15, 0, 0], "waist": [7, 0, 0], "head": [2, 0, 6],
                  "jaw": [14, 0, 0], "arm_left": [-50, 0, 34], "arm_right": [-50, 0, -34],
                  "arm_left_lower": [-76, 0, 0], "arm_right_lower": [-76, 0, 0], "hair_back_mid": [10, 0, 0],
                  "hat_point": [18, 0, 0]},
           1.4: {}}
    out["ritual_break_end"] = clip(1.4, _finish(_seq(brk), 1.4))

    # ---------------------------------------------------------------- phase change: the big cackle
    # gather (crouch, arms in) to 0.3, burst at 0.55 s (Java shockwave tick 11): arms flung up in a V,
    # head back, the jaw chatters through the cackle while her shoulders shake; settle by 2.0 s.
    burst = {"root.pos": [0, 1.6, 0], "foot_left": [18, 0, 0], "foot_right": [18, 0, 0], "chest": [-18, 0, 0],
             "waist": [-8, 0, 0], "head": [-18, 0, 0], "arm_left": [-160, 0, 40], "arm_right": [-160, 0, -40],
             "arm_left_lower": [-10, 0, 0], "arm_right_lower": [-10, 0, 0], "wrist_left": [16, 0, 0],
             "wrist_right": [16, 0, 0], "index_left": [-15, 0, 24], "fingers_left": [-10, 0, 10],
             "thumb_left": [-15, 0, -18], "hair_back_mid": [-24, 0, 0], "hair_back_left": [-20, 0, 0],
             "hair_back_right": [-20, 0, 0], "skirt_back": [16, 0, 0], "skirt_front_left": [-16, 0, -4],
             "skirt_front_right": [-16, 0, 4], "hat_point": [-26, 0, 0], "hat_tip": [-12, 0, 0]}
    gather = {"root.pos": [0, -1.6, 0], "leg_left": [-20, 0, 0], "leg_right": [-20, 0, 0], "leg_left_lower": [34, 0, 0],
              "leg_right_lower": [34, 0, 0], "foot_left": [-12, 0, 0], "foot_right": [-12, 0, 0],
              "chest": [20, 0, 0], "waist": [10, 0, 0], "head": [10, 0, 0], "jaw": [4, 0, 0],
              "arm_left": [-40, 0, 30], "arm_right": [-40, 0, -30], "arm_left_lower": [-90, 0, 0],
              "arm_right_lower": [-90, 0, 0], "fingers_left": [-60, 0, 0], "hat_point": [20, 0, 0]}
    pts = {0: {}, 0.3: gather, 0.55: {**burst, "jaw": [28, 0, 0]}}
    for i, t in enumerate((0.65, 0.75, 0.85, 0.95, 1.05, 1.15, 1.25, 1.35)):
        shake = 4 if i % 2 else -4
        pts[t] = {**burst, "jaw": [26 if i % 2 == 0 else 10, 0, 0], "chest": [-18, 0, shake],
                  "head": [-18, 0, -shake], "arm_left": [-160, 0, 40 + shake], "arm_right": [-160, 0, -40 + shake]}
    pts[1.6] = {"root.pos": [0, 0.3, 0], "chest": [-4, 0, 0], "head": [-6, 0, 0], "jaw": [8, 0, 0],
                "arm_left": [-60, 0, 20], "arm_right": [-60, 0, -20], "hat_point": [14, 0, 0]}
    pts[2.0] = {}
    out["phase"] = clip(2.0, _finish(_seq(pts), 2.0))

    # ---------------------------------------------------------------- blink arrival: out of the smoke
    crouch = {"root.pos": [0, -2.4, 0], "leg_left": [-30, 0, 0], "leg_right": [-30, 0, 0], "leg_left_lower": [46, 0, 0],
              "leg_right_lower": [46, 0, 0], "foot_left": [-14, 0, 0], "foot_right": [-14, 0, 0],
              "chest": [26, 0, 0], "waist": [12, 0, 0], "head": [-18, 0, 0], "jaw": [12, 0, 0],
              "arm_left": [-30, 0, 30], "arm_right": [-30, 0, -30], "arm_left_lower": [-80, 0, 0],
              "arm_right_lower": [-80, 0, 0], "skirt_back": [-10, 0, 0], "hat_point": [24, 0, 0]}
    rise = {"root.pos": [0, 0.5, 0], "chest": [-6, 0, 0], "head": [-8, 0, 0], "jaw": [18, 0, 0],
            "arm_left": [-20, 0, -30], "arm_right": [-20, 0, 30], "skirt_back": [14, 0, 0], "hat_point": [-18, 0, 0]}
    out["blink"] = clip(0.5, _finish(_seq({0: {}, 0.06: crouch, 0.24: rise, 0.38: {"hat_point": [8, 0, 0]}, 0.5: {}}), 0.5))

    # ---------------------------------------------------------------- mirror images: the cloak twirl
    # arms wrap round her, a half twirl of the hips and the cape; at 0.5 s (Java tick 10) the arms fling
    # out and the illusions burst from the smoke.
    wrap = {"root": [0, 0, 0], "chest": [10, 0, 0], "arm_left": [-50, 0, 40], "arm_right": [-50, 0, -40],
            "arm_left_lower": [-90, 0, 0], "arm_right_lower": [-90, 0, 0], "head": [6, 0, 0],
            "skirt_side_left": [0, 0, -10], "skirt_side_right": [0, 0, 10]}
    fling = {"chest": [-12, 0, 0], "head": [-16, 0, 0], "jaw": [24, 0, 0], "arm_left": [-20, 0, -110],
             "arm_right": [-20, 0, 110], "wrist_left": [0, 0, -20], "wrist_right": [0, 0, 20],
             "fingers_left": [20, 0, 28], "thumb_left": [30, 0, -30], "skirt_side_left": [0, 0, -28],
             "skirt_side_right": [0, 0, 28], "skirt_back": [24, 0, 0], "skirt_front_left": [-20, 0, 0],
             "skirt_front_right": [-20, 0, 0], "hat_point": [-24, 0, 0]}
    out["mirror"] = clip(1.0, _finish(_seq({0: {}, 0.2: {**wrap, "root": [0, 70, 0]}, 0.38: {**wrap, "root": [0, 140, 0]},
                                             0.5: {**fling, "root": [0, 40, 0]}, 0.7: {**fling, "root": [0, 0, 0], "jaw": [10, 0, 0]},
                                             1.0: {}}), 1.0))

    # ---------------------------------------------------------------- hover: levitating (phase 3, ritual)
    # legs hang with the toes pointing down and sway out of phase, the skirt streams back and down, the
    # hair lifts as if in water, the arms float a little out; the body bobs (visual only, Java holds
    # the altitude).
    H = 3.0
    hover = {
        "root": {"position": cycle(H, 12, lambda ph: [0, 0.6 * wave(ph), 0])},
        "leg_left": {"rotation": cycle(H, 12, lambda ph: [8 + 4 * wave(ph, 0.1), 0, -3])},
        "leg_right": {"rotation": cycle(H, 12, lambda ph: [6 + 4 * wave(ph, 0.6), 0, 3])},
        "leg_left_lower": {"rotation": cycle(H, 12, lambda ph: [16 + 5 * wave(ph, 0.2), 0, 0])},
        "leg_right_lower": {"rotation": cycle(H, 12, lambda ph: [17 + 4 * wave(ph, 0.7), 0, 0])},
        "foot_left": {"rotation": cycle(H, 12, lambda ph: [32 + 4 * wave(ph, 0.3), 0, 0])},
        "foot_right": {"rotation": cycle(H, 12, lambda ph: [30 + 4 * wave(ph, 0.8), 0, 0])},
        "skirt_back": {"rotation": cycle(H, 12, lambda ph: [14 + 3 * wave(ph, 0.2), 0, 0])},
        "skirt_front_left": {"rotation": cycle(H, 12, lambda ph: [-4 + 3 * wave(ph, 0.25), 0, -2])},
        "skirt_front_right": {"rotation": cycle(H, 12, lambda ph: [-4 + 3 * wave(ph, 0.75), 0, 2])},
        "skirt_side_left": {"rotation": cycle(H, 12, lambda ph: [4, 0, -6 + 2 * wave(ph, 0.3)])},
        "skirt_side_right": {"rotation": cycle(H, 12, lambda ph: [4, 0, 6 - 2 * wave(ph, 0.8)])},
        "skirt_under": {"rotation": cycle(H, 12, lambda ph: [4 + 2 * wave(ph, 0.3), 0, 0])},
        "waist": {"rotation": cycle(H, 12, lambda ph: [-2 + 1 * wave(ph, 0.1), 0, 1 * wave(ph)])},
        "chest": {"rotation": cycle(H, 12, lambda ph: [-4 + 1.6 * wave(2 * ph), 0, -0.8 * wave(ph, 0.1)])},
        "head": {"rotation": cycle(H, 12, lambda ph: [-2 + 1.5 * wave(ph, 0.2), 4 * wave(ph, 0.4), 0])},
        "jaw": {"rotation": cycle(H, 12, lambda ph: [3 + 3 * max(0.0, wave(2 * ph, 0.3)), 0, 0])},
        "arm_left": {"rotation": cycle(H, 12, lambda ph: [-10 + 3 * wave(ph, 0.2), 0, -14 + 3 * wave(ph, 0.3)])},
        "arm_left_lower": {"rotation": cycle(H, 12, lambda ph: [-20 + 4 * wave(ph, 0.35), 0, 0])},
        "wrist_left": {"rotation": cycle(H, 12, lambda ph: [10 + 4 * wave(ph, 0.45), 0, -6])},
        "index_left": {"rotation": cycle(H, 12, lambda ph: [-8 + 6 * wave(ph, 0.5), 0, 10])},
        "fingers_left": {"rotation": cycle(H, 12, lambda ph: [-6 + 6 * wave(ph, 0.55), 0, 6])},
        "sleeve_left": {"rotation": cycle(H, 12, lambda ph: [6 + 4 * wave(ph, 0.4), 0, 0])},
        "sleeve_right": {"rotation": cycle(H, 12, lambda ph: [6 + 4 * wave(ph, 0.6), 0, 0])},
        "hat_mid": {"rotation": cycle(H, 12, lambda ph: [2 * wave(ph, 0.3), 0, 2 * wave(ph)])},
        "hat_tip": {"rotation": cycle(H, 12, lambda ph: [4 * wave(ph, 0.45), 0, 4 * wave(ph, 0.2)])},
        "hat_point": {"rotation": cycle(H, 12, lambda ph: [7 * wave(ph, 0.6), 0, 6 * wave(ph, 0.3)])},
        "vial_green": {"rotation": cycle(H, 12, lambda ph: [6 * wave(ph, 0.2), 0, 4 * wave(ph, 0.1)])},
        "vial_red": {"rotation": cycle(H, 12, lambda ph: [6 * wave(ph, 0.4), 0, 4 * wave(ph, 0.3)])},
        "vial_violet": {"rotation": cycle(H, 12, lambda ph: [0, 0, 5 * wave(ph, 0.15)])},
        "pouch": {"rotation": cycle(H, 12, lambda ph: [4 * wave(ph, 0.3), 0, -3 * wave(ph, 0.25)])},
    }
    for name, off in (("hair_back_mid", 0.1), ("hair_back_left", 0.25), ("hair_back_right", 0.0),
                      ("hair_left", 0.35), ("hair_right", 0.6)):
        hover[name] = {"rotation": cycle(H, 12, lambda ph, off=off: [-10 + 4 * wave(ph, off), 0, 3 * wave(ph, off + 0.25)])}
        hover[f"{name}_tip"] = {"rotation": cycle(H, 12, lambda ph, off=off: [-8 + 5 * wave(ph, off - 0.12), 0, 3 * wave(ph, off + 0.1)])}
    for name, off in (("charm_left", 0.1), ("charm_right", 0.6), ("charm_back", 0.35)):
        hover[name] = {"rotation": cycle(H, 12, lambda ph, off=off: [6 * wave(ph, off), 0, 5 * wave(ph, off + 0.3)])}
    hover.update(_hold_cycle(H, 12, lambda ph: -4 + 1.6 * wave(2 * ph) - 2 + 1 * wave(ph, 0.1)))
    out["hover"] = clip(H, hover, loop=True)
    return out


# ============================================================================== palette
SKIN = ["#2c3d16", "#41581d", "#587626", "#6f912f", "#88aa3c", "#a6c757"]   # sickly green, dark -> light
WRINKLE = "#3a5019"
LIP = ["#2a1a22", "#4a2c34", "#6b4048"]
WART = ["#3a2814", "#5a4020", "#7a5a30"]
SOCKET = ["#170c1c", "#2a1a24", "#3a2c22"]
IRIS = ["#9a3cff", "#c88cff", "#f4e4ff"]                                      # glowing violet, core, glint
HAIR = ["#3e4047", "#5c5f68", "#7d808a", "#a2a5ad", "#c6c8cd", "#e4e5e8"]    # pale grey
ROBE = ["#140a1e", "#22122f", "#311a42", "#422457", "#55316c", "#6a4285"]    # dark purple
UNDER = ["#2a0e26", "#43183c", "#5c2352", "#77306a"]                         # plum underskirt
GOLD = ["#4a300a", "#80561a", "#b8862a", "#e2b84a", "#fbe58c"]
HAT = ["#0e0915", "#1b1226", "#281c36", "#372748", "#4a385e"]
BAND = ["#3a0f22", "#5e1a36", "#84284a", "#a83a60"]
LEATHER = ["#21140c", "#352214", "#4c321e", "#664629", "#7e5a36"]
STOCK = ["#151019", "#2b2236", "#5a4670", "#7a6290"]
SHOE = ["#120d0c", "#221917", "#352826", "#4a3a36"]
NAIL = ["#1d1a12", "#3c3626"]
CORK = ["#6b4a2a", "#a07848"]
GLASS = ["#a8c0d8", "#e8f2ff"]
LIQUID = {"vial_green": ["#1f6b1f", "#3cb03c", "#8af07a"], "vial_red": ["#6e1426", "#b8283f", "#f06a7e"],
          "vial_violet": ["#3c1a6e", "#7040c0", "#b890ff"]}
VIAL_GLOW_ALL = False   # phase textures: every vial glows in the phase colour
# Boss phases (WitchBossEntity.umrTextureVariant): her eyes, the brooch, the charm crystal and the
# brews on her belt change colour with the phase - toxic green in phase 2, blood red in phase 3.
PHASE_STYLES = {
    "_p2": {"iris": ["#3cc81e", "#8cf05a", "#e8ffd8"],
            "liquid": {k: ["#1e6a12", "#46c22a", "#a8ff7a"] for k in ("vial_green", "vial_red", "vial_violet")}},
    "_p3": {"iris": ["#d0142c", "#ff5a5a", "#ffe0d8"],
            "liquid": {k: ["#6a0814", "#c81c30", "#ff7080"] for k in ("vial_green", "vial_red", "vial_violet")}},
}
TOOTH = ["#8a7c50", "#d8cc98"]
VOID = "#0b0510"

_FACE = {(0, 0, -1): "north", (0, 0, 1): "south", (1, 0, 0): "west", (-1, 0, 0): "east",
         (0, 1, 0): "up", (0, -1, 0): "down"}


def _ctx(bone: str, cube: dict, tx: int, ty: int, p, n) -> SimpleNamespace:
    face = _FACE[tuple(n)]
    uv = cube["uv"][face]
    i, j = tx - int(uv["uv"][0]), ty - int(uv["uv"][1])
    w, h = int(uv["uv_size"][0]), int(uv["uv_size"][1])
    kind = KINDS.get((bone, tuple(round(v, 3) for v in cube["origin"]), tuple(cube["size"])), "?")
    (ox, oy, oz), (sx, sy, sz) = cube["origin"], cube["size"]
    left = (ox + sx / 2) >= 0
    outer = face in ("west", "east") and ((face == "west") == left)
    return SimpleNamespace(bone=bone, kind=kind, face=face, i=i, j=j, w=w, h=h, px=p[0], py=p[1], pz=p[2],
                           x=_m.floor(p[0]), y=_m.floor(p[1]), z=_m.floor(p[2]), size=(sx, sy, sz),
                           origin=(ox, oy, oz), top=oy + sy, bottom=oy, left=left, outer=outer,
                           side=face not in ("up", "down"))


def _r(ramp, k):
    return _c(ramp[max(0, min(len(ramp) - 1, k))])


def _col(c) -> int:
    """Integer column across a side face (x on north/south, z on east/west)."""
    return c.x if c.face in ("north", "south") else c.z


def _lit(c) -> int:
    """Light from above: tops +1, front/outer 0, inner/back -1, undersides -2."""
    return {"up": 1, "down": -2, "north": 0, "south": -1}.get(c.face, 0 if c.outer else -1)


# ============================================================================== robe
FOLD = {-6: 0, -5: 1, -4: 0, -3: -1, -2: 0, -1: 1, 0: 1, 1: 0, 2: -1, 3: 0, 4: 1, 5: 0}


def _fold(c) -> int:
    return FOLD.get(_col(c), 0)


def _robe(c):
    """Over-robe panels: lit flare shelves, folds that fall straight and deepen at the flare, gold
    edging on the slit side of the front panels, embroidered dots above the hem."""
    if c.face == "down":
        return _c(VOID) if c.size[1] > 1 else _r(ROBE, 0)
    if c.face == "up":
        return _r(ROBE, 4)
    tier = 0 if c.bottom >= 8 else 1
    k = 3 + _fold(c) + (0 if c.face in ("north", "south") or c.outer else -1)
    if c.face == "south" and c.bone.startswith("skirt_front"):
        return _r(ROBE, 1)
    if c.face == "north" and c.bone.startswith("skirt_back"):
        return _r(ROBE, 1)
    if tier == 0 and c.y >= 12:
        k -= 2                                                      # shadow under the belt
    elif tier == 0 and c.y == 11:
        k -= 1
    if tier == 1:
        if c.y == c.top - 1:
            k += 1                                                  # lit shoulder of the flare
        if _fold(c) < 0:
            k -= 1
    if c.bone.startswith("skirt_front") and c.face == "north":
        edge = c.origin[0] if c.left else c.origin[0] + c.size[0] - 1
        if c.x == _m.floor(edge):
            return _r(GOLD, 3 if c.y % 2 else 2)                    # gold edge along the slit
    if c.bone.startswith("skirt_side") and c.face in ("north", "south"):
        k -= 1
    return _r(ROBE, k)


def _hem(c):
    if c.face == "down":
        return _r(GOLD, 0)
    if c.face == "up":
        return _r(GOLD, 3)
    if c.face == "south" and c.bone.startswith("skirt_front") or c.face == "north" and c.bone.startswith("skirt_back"):
        return _r(ROBE, 0)
    if c.y == 3:                                                   # embroidered band above the trim
        return _r(GOLD, 2) if _col(c) % 3 == 0 else _r(ROBE, 3 + _fold(c))
    return _r(GOLD, 3 + (1 if _fold(c) > 0 else 0) - (1 if _fold(c) < 0 else 0))


def _tatter(c):
    if c.face == "down":
        return _r(GOLD, 0)
    return _r(GOLD, 1 if c.face in ("south", "east", "west") else 2)


def _under(c):
    if c.face in ("up", "down"):
        return _r(UNDER, 0)
    k = 2 + (1 if c.y % 3 == 0 else 0) - (1 if c.y >= 11 else 0)   # horizontal pleat lines
    return _r(UNDER, k)


# ============================================================================== torso
def _bodice(c):
    if c.face == "down":
        return _r(ROBE, 0)
    if c.face == "up":
        return _r(ROBE, 3)
    k = 3 + (1 if c.y >= c.top - 1 else 0)
    if c.face == "north":
        if c.x in (-1, 0):                                         # laced front panel
            if (c.y + (0 if c.x == -1 else 1)) % 2 == 0:
                return _r(GOLD, 3)                                 # criss-cross lacing
            return _r(UNDER, 2)
        if c.x in (-2, 1):
            return _r(ROBE, 1)
        if c.x in (-4, 3):
            k -= 1
    elif c.face == "south":
        k -= 1
        if c.x in (-1, 0) and c.y in (15, 18, 19):
            return _r(GOLD, 2)                                     # a small crescent of gold thread
    else:
        k += _lit(c)
    return _r(ROBE, k)


def _hump(c):
    if c.face == "up":
        return _r(ROBE, 4)
    if c.face == "down":
        return _r(ROBE, 0)
    return _r(ROBE, 3 if c.y == 20 else 2)


def _shawl(c):
    """Shoulder shawl: lit top with radiating folds, gold trim on the lower edge and the points."""
    if c.face == "up":
        k = 4 if (c.x + c.z) % 3 else 3
        return _r(ROBE, k + (1 if abs(c.px) > 3.5 else 0))
    if c.face == "down":
        return _r(ROBE, 0)
    if c.kind == "shawl_v":
        if c.y == c.bottom:
            return _r(GOLD, 3 if c.face == "north" else 2)
        return _r(ROBE, 3 if c.face == "north" else 2)
    if c.y == 21:
        return _r(GOLD, 3 if _col(c) % 2 else 2)                   # gold trim
    k = 4 if c.face == "north" or c.outer else 3
    return _r(ROBE, k - (1 if _col(c) % 3 == 0 else 0))


def _brooch(c):
    if c.face == "north":
        if c.j == 1 and c.i == 0:
            return _r(IRIS, 1), True
        if c.j == 1:
            return _r(IRIS, 0), True
        return _r(GOLD, 4 if c.i == 0 else 3)
    return _r(GOLD, 2)


# ============================================================================== arms
def _sleeve(c):
    if c.face == "up":
        return _r(ROBE, 4)
    if c.face == "down":
        return _r(ROBE, 0)
    k = 3 + _lit(c) + (1 if c.y >= c.top - 1 else 0)
    if _col(c) % 3 == 1:
        k -= 1
    return _r(ROBE, k)


def _shoulder(c):
    """Bony shoulder pushing up through the cloth: a lit ridge, a dark seam under it."""
    if c.face == "up":
        return _r(ROBE, 5 if c.i in (1,) or c.j == 1 else 4)
    if c.face == "down":
        return _r(ROBE, 0)
    return _r(ROBE, 4 if c.j == 0 else 2)


def _bell(c):
    if c.face == "up":
        return _r(ROBE, 4)
    if c.face == "down":
        inner = 0 < c.i < c.w - 1 and 0 < c.j < c.h - 1
        return _c(VOID) if inner else _r(ROBE, 1)
    k = 3 + _lit(c) + (1 if c.y == c.top - 1 else 0)
    if _col(c) % 2 == 0:
        k -= 1                                                    # folds of the bell
    return _r(ROBE, k)


def _cuff(c):
    if c.face == "down":
        inner = 0 < c.i < c.w - 1 and 0 < c.j < c.h - 1
        return _c(VOID) if inner else _r(GOLD, 1)
    if c.face == "up":
        return _r(ROBE, 4)
    if c.j == c.h - 1:
        return _r(GOLD, 3 if _col(c) % 2 else 2)                  # gold trim on the cuff edge
    return _r(ROBE, 3 + _lit(c) - (1 if _col(c) % 2 else 0))


def _drape(c):
    if c.face in ("up", "down"):
        return _r(ROBE, 1)
    if c.j == c.h - 1:
        return _r(GOLD, 2)
    return _r(ROBE, 2 + (1 if c.face == "south" else 0) - (1 if c.j == 0 else 0))


def _skin_part(c):
    """Forearm, palm, thumb, fingers: bony green skin with knuckle lines and long dark nails."""
    if c.kind == "finger" and c.face != "up" and c.y == c.bottom:
        return _r(NAIL, 1 if c.face in ("north", "west", "east") else 0)
    if c.kind == "thumb" and c.y == c.bottom and c.face != "up":
        return _r(NAIL, 1)
    if c.face == "up":
        return _r(SKIN, 4)
    if c.face == "down":
        return _r(SKIN, 1)
    k = 3 + _lit(c)
    if c.kind == "palm" and c.y == c.bottom:
        k -= 1                                                    # knuckle crease
    if c.kind == "finger" and c.y == c.bottom + 1 + (1 if c.size[1] >= 4 else 0):
        k -= 1                                                    # knuckle joint
    if c.kind == "forearm" and c.face == "north":
        k = 2
    return _r(SKIN, k)


# ============================================================================== belt and vials
def _belt(c):
    if c.face == "up":
        return _r(LEATHER, 3)
    if c.face == "down":
        return _r(LEATHER, 0)
    if c.y == 13 and c.j == 0:
        return _r(LEATHER, 4 if c.face == "north" else 3)          # lit upper edge
    if _col(c) % 4 == 2:
        return _r(LEATHER, 1)                                     # stitch marks
    return _r(LEATHER, 2 + (0 if c.face == "north" or c.outer else -1))


def _buckle(c):
    if c.face == "north":
        if c.w >= 3 and c.i == 1 and c.j == 1:
            return _r(LEATHER, 1)                                 # the strap through the frame
        if c.w == 2 and c.j == 1 and c.i == 0:
            return _r(GOLD, 1)
        return _r(GOLD, 4 if c.j == 0 else 3)
    return _r(GOLD, 2 if c.face != "down" else 1)


def _vial(c):
    ramp = LIQUID[c.kind]
    glow = VIAL_GLOW_ALL or c.kind == "vial_green"
    if c.face == "up":
        return _r(ramp, 2), glow
    if c.face == "down":
        return _r(ramp, 0)
    if c.j == 0:
        return _r(GLASS, 1 if c.i == 0 else 0)                    # glass shoulder, air above the liquid
    if c.i == 0 and c.j == 1:
        return _r(GLASS, 1), glow                                 # glint
    return _r(ramp, 1 if c.i < c.w - 1 else 0), glow


def _cork(c):
    return _r(CORK, 1 if c.face in ("up", "north") else 0)


def _pouch(c):
    if c.kind == "cord":
        return _r(GOLD, 1)
    if c.face == "up":
        return _r(LEATHER, 4)
    if c.face == "down":
        return _r(LEATHER, 0)
    if c.kind == "flap":
        if c.j == c.h - 1:
            return _r(LEATHER, 1)
        if c.face == "east" and c.j == 0 and c.i == c.w // 2:
            return _r(GOLD, 3)                                    # a brass stud
        return _r(LEATHER, 3)
    return _r(LEATHER, 2 if c.face in ("north", "east") else 1)


# ============================================================================== head
# Villager-style face at vanilla density. Skull front 8 x 8 (col 0 = x -4, row 0 = y 32); the brow
# ridge (y 29, cols 1..6) sits in front of row 3 and the nose (cols 3..4, y 23..27) in front of rows
# 5..7. Simple vanilla eyes: white outer pixel, glowing violet iris inside.
FACE = [
    "hHhhhhHh",
    "hsLLLLsh",
    "sSSwwSSs",
    "sSSSSSSs",
    "sWVSSVWs",
    "sSSSSSSs",
    "swSSSSws",
    "dsSSSSsd",
]
JAW_FACE = [
    "dsmmmmsd",
    "ddsSSrdd",
]
FACE_KEY = {"h": ("hair", 2), "H": ("hair", 3), "s": ("skin", 2), "S": ("skin", 3), "L": ("skin", 4),
            "d": ("skin", 1), "w": ("wrinkle", 0), "W": ("white", 0), "V": ("iris", 0), "m": ("lip", 0),
            "r": ("wart", 1)}

STRAND = [3, 2, 4, 3, 2, 3, 4, 2, 3, 3, 2, 4, 3, 2, 4, 3]


def _face_px(ch):
    kind, k = FACE_KEY[ch]
    if kind == "hair":
        return _r(HAIR, k)
    if kind == "skin":
        return _r(SKIN, k)
    if kind == "wrinkle":
        return _c(WRINKLE)
    if kind == "white":
        return _c("#e8e4f0")
    if kind == "iris":
        return _r(IRIS, 0), True
    if kind == "lip":
        return _r(LIP, 0)
    return _r(WART, k)


def _hair_cap(c):
    """Hair on the sides, back and top of the skull: strands falling from the crown."""
    if c.face == "up":
        return _r(HAIR, 3)
    if c.face == "down":
        return _r(HAIR, 1)
    k = STRAND[(_col(c) + 4) % 16]
    if c.face == "south":
        k -= 1
    if c.j == 0:
        k -= 1                                                   # under the brim
    return _r(HAIR, k)


def _cranium(c):
    if c.face == "north":
        return _face_px(FACE[c.j][c.i])
    if c.face == "down":                                         # roof of the mouth, seen when the jaw opens
        if c.z <= -3:
            return _r(LIP, 0)
        if c.z == -2 and c.i in (2, 5):
            return _r(TOOTH, 1)
        return _c("#1a0a12")
    if c.face in ("west", "east") and c.z <= -2 and c.y <= 30:
        return _r(SKIN, 2 if c.y >= 27 else 1)                   # cheek in front of the side hair
    return _hair_cap(c)


def _jaw(c):
    if c.face == "north":
        return _face_px(JAW_FACE[c.j][c.i])
    if c.face == "up":
        if c.z <= -3:
            return _r(LIP, 1)
        if c.z == -2 and c.i in (2, 5):
            return _r(TOOTH, 1)                                  # two old teeth
        return _c("#1a0a12")
    if c.face == "down":
        return _r(SKIN, 0) if c.z <= 0 else _r(HAIR, 1)
    if c.face in ("west", "east") and c.z <= -1:
        return _r(SKIN, 1 if c.j else 2)
    return _hair_cap(c)


def _brow(c):
    """A bushy grey unibrow over the eyes."""
    if c.face == "up":
        return _r(SKIN, 4)
    if c.face == "down":
        return _r(SKIN, 0)
    if c.face == "north":
        return _r(HAIR, 3 if c.i in (0, 5) else 2 if c.i in (2, 3) else 4)
    return _r(HAIR, 2)


def _nose(c):
    if c.kind == "wart":
        return _r(WART, 2 if c.face == "up" else 0 if c.face == "down" else 1)
    if c.face == "down":
        return _r(SKIN, 1)
    if c.face == "up":
        return _r(SKIN, 4)
    if c.face == "north":
        if c.j == 3:
            return _r(SKIN, 2)                                   # rounded tip in shade
        return _r(SKIN, 4 if c.j == 0 else 3)
    if c.face == "south":
        return _r(SKIN, 1)
    return _r(SKIN, 3 if c.j <= 1 else 2)


def _hair(c):
    """Hanging strands: pale grey with darker partings, lighter tips, a dark inner side."""
    if c.face == "up":
        return _r(HAIR, 2)
    if c.face == "down":
        return _r(HAIR, 4 if c.kind == "hair_tip" else 1)
    if c.face == "north" and c.bone.startswith("hair_back"):
        return _r(HAIR, 1)                                       # the side facing the head
    if c.face in ("west", "east") and c.bone.startswith("hair_back"):
        return _r(HAIR, 2)
    col = c.i + (5 if "left" in c.bone else 9 if "right" in c.bone else 0)
    k = STRAND[col % 16]
    if c.face == "south" or (c.face in ("west", "east") and not c.outer):
        k -= 1
    if c.kind == "hair_tip" and c.j >= c.h - 1:
        k += 1                                                   # lighter frayed ends
    if c.kind == "hair" and c.j == 0:
        k -= 1                                                   # brim shade
    return _r(HAIR, k)


# ============================================================================== hat
PATCH = {(1, 40), (2, 40), (1, 41)}


def _hat(c):
    k = c.kind
    if k == "brim":
        edge = c.i in (0, c.w - 1) or c.j in (0, c.h - 1)
        if c.face == "up":
            return _r(HAT, 4 if edge else 3 if (c.i + c.j) % 5 else 2)
        if c.face == "down":
            return _r(HAT, 1 if edge else 0)
        return _r(HAT, 2 if _col(c) % 3 else 1)
    if k == "band":
        if c.face in ("up", "down"):
            return _r(BAND, 0)
        return _r(BAND, 3 if _col(c) % 4 == 1 else 2 if c.face == "north" or c.outer else 1)
    if c.face == "up":
        return _r(HAT, 4)
    if c.face == "down":
        return _r(HAT, 0)
    if c.bone == "hat_mid" and c.face == "north" and (c.x, c.y) in PATCH:
        return _r(ROBE, 4 if c.y == 41 else 3)                   # sewn patch
    if c.bone == "hat_upper" and c.face == "south" and c.j == 1:
        return _r(GOLD, 1) if c.i % 2 == 0 else _r(HAT, 2)       # crude stitches
    t = 3 if c.j == 0 else 2
    t += 0 if c.face == "north" or c.outer else -1
    if _col(c) % 3 == 0:
        t -= 1                                                   # felt creases
    if c.bone == "hat" and c.j == c.h - 1:
        t = 1                                                    # crown sits in the brim
    return _r(HAT, t)


def _charm(c):
    j = c.j
    inner = c.px < 0 if c.bone == "charm_back" else (c.px < 5.5 if c.bone == "charm_left" else c.px > -5.5)
    if c.bone == "charm_back":                                   # small gold coin
        if j < 3:
            return _r(HAIR, 1) if inner else None
        return _r(GOLD, (4 if inner else 3) if j == 3 else (2 if inner else 1))
    if j < 2:
        return _r(HAIR, 1) if inner else None
    if c.bone == "charm_left":                                   # violet crystal shard, glowing
        if j == 2:
            return _r(IRIS, 1 if inner else 0), True
        return (_r(IRIS, 0), True) if inner else None
    if j == 2:                                                   # bone fang
        return _c("#d8ccae") if inner else _c("#a89c7c")
    return _c("#8a7e64") if inner else None


# ============================================================================== legs
def _leg(c):
    k = c.kind
    if k == "thigh":
        return _r(STOCK, 1 if c.y % 2 else 0)
    if k == "stocking":
        if c.face in ("up", "down"):
            return _r(STOCK, 0)
        stripe = c.y % 2 == 0
        return _r(STOCK, (3 if c.face == "north" or c.outer else 2) if stripe else 0)
    # shoes
    if c.face == "up":
        if k == "shoe" and c.size == (3, 2, 4) and c.j == 0 and c.i == 1:
            return _r(GOLD, 3)                                   # buckle on the instep
        return _r(SHOE, 3)
    if c.face == "down":
        return _r(SHOE, 0)
    if c.size == (3, 2, 4) and c.j == 1:
        return _r(SHOE, 1)                                       # sole edge
    return _r(SHOE, 2 if c.face == "north" or c.outer else 1)


# ============================================================================== dispatch
PAINT = {
    "robe": _robe, "hem": _hem, "tatter": _tatter, "under": _under,
    "bodice": _bodice, "hump": _hump, "shawl": _shawl, "shawl_v": _shawl, "brooch": _brooch,
    "sleeve": _sleeve, "shoulder": _shoulder, "bell": _bell, "cuff": _cuff, "drape": _drape,
    "forearm": _skin_part, "palm": _skin_part, "thumb": _skin_part, "finger": _skin_part,
    "belt": _belt, "buckle": _buckle, "vial_green": _vial, "vial_red": _vial, "vial_violet": _vial, "cork": _cork,
    "pouch": _pouch, "flap": _pouch, "cord": _pouch,
    "cranium": _cranium, "brow": _brow, "jaw": _jaw, "nose": _nose, "wart": _nose,
    "hair": _hair, "hair_tip": _hair,
    "brim": _hat, "crown": _hat, "band": _hat, "point": _hat, "charm": _charm,
    "thigh": _leg, "stocking": _leg, "shoe": _leg, "shoe_curl": _leg,
}


def _paint(c):
    if c.kind == "buckle" and c.bone == "hat":
        return _buckle(c)
    return PAINT.get(c.kind, lambda c: _r(ROBE, 2))(c)


def _material(p, cube, name):
    if not KINDS:
        bones()
    for tx, ty, point, normal in _texels(cube):
        out = _paint(_ctx(name, cube, tx, ty, point, normal))
        colour, glow = out if isinstance(out, tuple) and len(out) == 2 and not isinstance(out[0], int) else (out, False)
        if colour is None:
            continue
        p.img.putpixel((tx, ty), colour)
        if glow:
            p.glow.putpixel((tx, ty), colour)


def _phase_material(suffix: str):
    style = PHASE_STYLES[suffix]

    def material(p, cube, name):
        global IRIS, LIQUID, VIAL_GLOW_ALL
        saved = IRIS, LIQUID, VIAL_GLOW_ALL
        IRIS, LIQUID, VIAL_GLOW_ALL = style["iris"], style["liquid"], True
        try:
            _material(p, cube, name)
        finally:
            IRIS, LIQUID, VIAL_GLOW_ALL = saved
    return material


SPEC = {
    "name": "Witch Boss", "name_de": "Hexe des Lebens", "faction": "Living", "boss": True,
    "summary": ("Uralte, gebeugte Hexe mit fahlgrüner Haut, violett glühenden Augen, Hakennase mit Warze, langem grauem "
                "Haar und krummem Hut; am Gürtel baumeln Phiolen. UMR-Repath-Boss (240 LP) in drei Phasen: "
                "Kräuterhexe (über 66 %), Wurzelzorn (66–33 %, Augen und Tränke werden giftgrün, Bossleiste grün) und "
                "Hexensabbat (unter 33 %, blutrot, sie schwebt). Jeder Phasenwechsel ist ein kreischendes Lachen mit "
                "Schockwelle (2 s unverwundbar). Sie hält 7–14 Blöcke Abstand, umkreist ihr Ziel, weicht zum Trinken "
                "zurück und blinzelt in einer Rauchwolke weg, wenn man sie in die Ecke drängt oder sie feststeckt. "
                "Bei 15 % beginnt das Lebensritual: 6 s schwebend, zieht allen Spielern in Sicht Leben ab; wer genug "
                "Schaden macht, bricht es (sie stürzt ab und ist 3 s betäubt), sonst heilt sie 15 % und entlädt eine "
                "Lebenswelle (Deckung schützt)."),
    "abilities": ["Trank-Salve: 3–5 Wurftränke im Fächer (Gift, Langsamkeit, Schwäche, ab Phase 2 ein Schadenstrank)",
                  "Kesselregen (ab Phase 2): markierter Kreis, dann fallen 6–9 Tränke vom Himmel; in Phase 3 auf mehrere Spieler",
                  "Hexenkreis: Runenring am Boden, 6 s Langsamkeit II, Schwäche und Magieschaden im Kreis",
                  "Verwandlungsfluch: langsamer, lenkender Fluchblitz; Treffer = 3–5 s Hasenform (Deckung blockt)",
                  "Lebensentzug (ab Phase 2): 2,5 s Strahl, 5 × 2 Schaden, heilt sie; Sichtlinie brechen oder 10 Schaden unterbricht",
                  "Dornenkerker (ab Phase 2): Wurzelring schliesst sich, wer drinsteht, ist 2,5–3 s gefesselt",
                  "Spiegelbilder (ab Phase 2): 2–4 durchscheinende Trugbilder ohne Aura, sie tauscht den Platz mit einem",
                  "Schreckpuls, Fluchtrank, Faulgebräu, Lebensgebräu, Wurzelgeister, Hasenfluch-Jagd mit Hexenhunden",
                  "Lebensritual bei 15 % (brechbar) und Lebenswelle"],
    "sounds": ["witch_boss/phase", "witch_boss/barrage", "witch_boss/cauldron", "witch_boss/hex", "witch_boss/polymorph",
               "witch_boss/drain", "witch_boss/roots", "witch_boss/roots_snap", "witch_boss/mirror", "witch_boss/ritual",
               "witch_boss/nova", "witch_boss/shriek"],
    "triggers": ["pulse", "summon", "brew", "curse", "phase", "blink", "mirror", "barrage_end", "rain_end", "hex_end",
                 "polymorph_end", "drain_end", "roots_end", "ritual_end", "ritual_break_end"],
    "density": 1, "post_geo": post_geo, "bones": bones, "clips": clips, "scale": 1.0, "bounds": (2, 3.5),
    "materials": [("*", _material)],
    "texture_variants": {suffix: [("*", _phase_material(suffix))] for suffix in PHASE_STYLES},
}
