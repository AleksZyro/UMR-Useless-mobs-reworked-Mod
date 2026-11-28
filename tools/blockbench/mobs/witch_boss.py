"""Witch Boss / Hexenmeisterin (rework 28.11.2026, vanilla texel density).

An elder version of the vanilla witch: villager head (8 x 10 x 8) with the long nose and its wart,
the tall crooked four-segment hat (brim, crown with band and gold buckle, three segments bending
back like vanilla's hat2..hat4), hanging charms on strings under the brim, long pale grey hair,
a hunched bodice with a shoulder mantle (gold trim, brooch), flared bell sleeves with gold cuffs,
long-nailed green hands, a leather belt with a buckle and three potion vials, and a layered robe
that flares at the hem (front slit shows the plum underskirt). Striped stockings and pointed
curled shoes under the hem. Faces -Z; model left = +X. Hitbox 1.15 x 1.95.

Texture at 1 texel per model pixel (the face gets 2 for the eyes, brows and wrinkles), painted
by rules: light from above, AO under belt/mantle/brim, hand-placed fold tables that follow
gravity, gold trim on every hem, no per-texel noise.
Abilities: scare pulse, summon root spirits, life brew, rabbit curse.
"""
from __future__ import annotations

import math as _m
from types import SimpleNamespace

from surface import hexc as _c, texels as _texels
from umr_mob import (Bone, box, clip, cycle, death_topple, hurt_flinch, kf, mirror, natural_biped, strike,
                     to_geo_hd, wave)


# ============================================================================== geometry
# Everything above the robe is authored 2 px lower than it sits (head bottom at 23 like the old
# model) and lifted by LIFT, so the long robe gets its length without re-deriving every painter
# coordinate; _ctx maps those bones back into the authoring frame.
LIFT = 2
LOWER = {"root", "waist", "skirt_front", "skirt_back", "leg_left", "leg_right", "leg_left_lower", "leg_right_lower"}


def bones() -> list[Bone]:
    out = []
    for b in _authored():
        if b.name not in LOWER:
            b = Bone(b.name, b.parent, (b.pivot[0], b.pivot[1] + LIFT, b.pivot[2]), b.rotation,
                     [((c[0][0], c[0][1] + LIFT, c[0][2]),) + tuple(c[1:]) for c in b.cubes])
        out.append(b)
    return out


def _authored() -> list[Bone]:
    core = [
        Bone("root", None, (0, 0, 0)),
        Bone("waist", "root", (0, 14, 0)),
        # robe: three tiers that bell out towards the hem (front and back panels swing apart)
        Bone("skirt_front", "waist", (0, 14, -0.5), cubes=[
            box(-4.5, 6, -3.5, 9, 8, 3), box(-4.5, 2, -3.5, 9, 4, 3, inflate=0.5), box(-5.5, 0, -4.5, 11, 2, 4)]),
        Bone("skirt_back", "waist", (0, 14, -0.5), cubes=[
            box(-4.5, 6, -0.5, 9, 8, 4), box(-4.5, 2, -0.5, 9, 4, 4, inflate=0.5), box(-5.5, 0, -0.5, 11, 2, 5)]),
        # leather belt with a gold buckle and three potion vials (corks tucked under the belt)
        Bone("belt", "waist", (0, 12, 0), cubes=[
            box(-5, 9.5, -4, 10, 3, 8), box(-1.5, 9, -4.5, 3, 4, 1),
            box(1.5, 6, -5.4, 2, 3, 2), box(2, 9, -4.9, 1, 1, 1),         # green vial, front left
            box(-3.5, 6.5, -5.4, 2, 3, 2), box(-3, 9.5, -4.9, 1, 1, 1),   # red vial, front right
            box(4.9, 6, -1.5, 2, 3, 3), box(5, 9, -0.5, 1, 1, 1)]),       # violet flask, left hip
        # hunched bodice and the shoulder mantle
        Bone("body", "waist", (0, 12, 0), rotation=(10, 0, 0), cubes=[box(-4, 12, -2.5, 8, 10, 5)]),
        Bone("collar", "body", (0, 21, 0), cubes=[box(-5, 19, -3.5, 10, 4, 7)]),
        Bone("head", "body", (0, 23, -1), rotation=(-10, 0, 0), cubes=[box(-4, 23, -5, 8, 10, 8), box(-1, 22, -5, 2, 1, 2)]),
        # long hooked nose with the wart on its left flank
        Bone("nose", "head", (0, 27, -5), rotation=(8, 0, 0), cubes=[
            box(-1, 23, -8, 2, 4, 3), box(-0.5, 22, -8.5, 1, 2, 1), box(0.5, 25, -8, 1, 1, 1)]),
        Bone("hair_back", "head", (0, 32, 3.5), cubes=[box(-4.5, 19, 3, 9, 13, 1)]),
        Bone("hat", "head", (0, 33, -1), cubes=[box(-6.5, 33, -7.5, 13, 1, 13), box(-4.5, 34, -5.5, 9, 4, 9)]),
        Bone("hat_band", "hat", (0, 34, -1), cubes=[box(-5, 34, -6, 10, 1, 10), box(-1, 33.6, -6.5, 2, 2, 1)]),
        Bone("hat_mid", "hat", (0, 38, -1), rotation=(-10, 0, 5), cubes=[box(-3.5, 37.5, -4.5, 7, 4, 7)]),
        Bone("hat_tip", "hat_mid", (0, 41.5, -1), rotation=(-16, 0, 6), cubes=[box(-2, 41, -3, 4, 4, 4)]),
        Bone("hat_point", "hat_tip", (0, 45, -1), rotation=(-22, 0, 8), cubes=[box(-1, 44.5, -2, 2, 3, 2),
                                                                              box(-0.5, 47.5, -1.5, 1, 2, 1)]),
        # coin charm on a string behind the head (plane, both sides painted)
        Bone("charm_back", "hat", (0, 33, 5), cubes=[box(-1, 28, 5, 2, 5, 0)]),
    ]
    left = [
        Bone("hair_left", "head", (4.5, 31, 1), cubes=[box(4, 20, -1, 1, 11, 4)]),
        # charm on a string under the brim, turned 45 degrees so it reads from the front and side
        Bone("charm_left", "hat", (5.5, 33, -5), rotation=(0, 45, 0), cubes=[box(4.5, 29, -5, 2, 4, 0)]),
        Bone("arm_left", "body", (5, 22, 0), cubes=[box(4, 15.5, -2, 4, 7, 4)]),
        Bone("arm_left_lower", "arm_left", (6, 15.5, 0), cubes=[box(3.5, 10.5, -2.5, 5, 5, 5), box(3, 8.5, -3, 6, 2, 6)]),
        Bone("hand_left", "arm_left_lower", (6, 3, 1), cubes=[box(4.5, 6.5, -1.5, 3, 3, 3), box(4.5, 5.5, -1.5, 1, 1, 1),
                                                                 box(6.5, 5.5, -1.5, 1, 1, 1)]),
        Bone("leg_left", "waist", (2, 14, 0), cubes=[box(0.5, 6, -1.5, 3, 8, 3)]),
        Bone("leg_left_lower", "leg_left", (2, 6, 0), cubes=[box(0.5, 2, -1.5, 3, 4, 3), box(0, 0, -3, 4, 2, 5),
                                                              box(1, 0, -6, 2, 1, 3), box(1.5, 1, -6, 1, 1, 1)]),
    ]
    return core + left + mirror(left)


FACE_DENSITY = {"head:north": 2}


def post_geo(geo: dict) -> None:
    """Per-face UVs at 1 texel per model pixel (build_mob only builds per-face UVs above density 1,
    the surface painter needs them); the face gets 2 texels per pixel."""
    hd = to_geo_hd(bones(), "geometry.witch_boss", density=1, bounds=(2, 3.5), sizes=(64, 128, 256),
                   face_density=FACE_DENSITY)
    geo.clear()
    geo.update(hd)


# ============================================================================== clips
HOLD_UPPER = (-15, 0, 4)   # potion arm: upper arm slightly forward
HOLD_LOWER = -75           # elbow bent, forearm level
# The hand pivot sits low in the fist (the held item is drawn at the pivot plus the grip offset, so
# this puts the bottle's lower half inside the closed fist). GeckoLib's
# BlockAndItemGeoLayer applies the hand bone's own rotation a second time to the item, so the bottle
# direction is forearm chain + 2 x hand. Upright: body 10 + upper + lower + 2 x hand = -90.
HOLD_HAND = -5             # bottle upright (10 - 15 - 75 - 10 = -90)
# Drinking (FK solve on the built geo with GeckoLib's item layer, which adds the hand rotation a
# second time to the held potion): the fist comes up in front of the right half of the face, the
# elbow below it and out to the right so the bell cuff stays beside the bottle (from the front and
# from the side the cuff is right of the bottle, never over it), the wrist bent in (hand Z) and back
# so the bottle tips base-up with its neck pointing back and down into the right corner of the
# mouth, beside the nose. Head -24..-26 and body -8 tip her back while she drinks; the neck tip
# then sits ~1 px in front of the lips (mouth row y 27.5 at x -1.5, authored frame).
BREW_UPPER_LIFT = [-55, 0, 0]      # 0.35 s: fist below the chin on the right, bottle already tipping
BREW_LOWER_LIFT = -100
BREW_HAND_LIFT = [-25, 10, 20]
BREW_UPPER = [-85, 1, 0]           # drinking: neck in the mouth corner, base up and forward
BREW_LOWER = -93
BREW_HAND = [-16, 22, 42]
HOLD_KEYS = {"arm_right": list(HOLD_UPPER), "arm_right_lower": [HOLD_LOWER, 0, 0], "hand_right": [HOLD_HAND, 0, 0]}


def _from_hold(bones: dict, length: float) -> dict:
    """Start and end an action clip in the idle bent-arm potion hold (instead of the arm hanging
    straight with the bottle pointing forward): the first and last keys of the potion arm become
    the hold pose; a missing track holds it through the clip."""
    for name, hold in HOLD_KEYS.items():
        track = bones.setdefault(name, {}).get("rotation")
        if not track:
            bones[name]["rotation"] = kf({0: hold, length: hold})
            continue
        times = sorted(float(t) for t in track)
        keys = {float(t): v for t, v in track.items()}
        keys[times[0]] = hold
        keys[times[-1]] = hold
        bones[name]["rotation"] = kf(keys)
    return bones


def clips() -> dict:
    period = 1.3
    sway = lambda a, off=0.0: cycle(3.0, 6, lambda ph: [a * wave(ph, off), 0, 0.6 * a * wave(ph, off + 0.3)])
    idle = {"body": {"rotation": cycle(3.0, 6, lambda ph: [1.5 * wave(ph), 0, 0])},
            "head": {"rotation": cycle(6.0, 8, lambda ph: [2 * wave(ph, 0.3), 14 * wave(ph), 2 * wave(ph, 0.6)])},
            # left hand hangs, right hand (the potion hand) held in front of the belly
            "arm_left": {"rotation": cycle(3.0, 6, lambda ph: [-6 + 2 * wave(ph), 0, -3])},
            "arm_left_lower": {"rotation": cycle(3.0, 6, lambda ph: [-18 + 3 * wave(ph, 0.2), 0, 0])},
            # the potion is held like a real bottle: forearm level in front of the belly, the fist
            # closed round the neck-less body of the bottle, the bottle standing upright (the held
            # sprite leans ~22 deg off the fist's -Z, so the wrist tips back: HOLD_HAND)
            "arm_right": {"rotation": cycle(3.0, 6, lambda ph: [HOLD_UPPER[0] + 2 * wave(ph, 0.5), HOLD_UPPER[1], HOLD_UPPER[2]])},
            "arm_right_lower": {"rotation": cycle(3.0, 6, lambda ph: [HOLD_LOWER + 2 * wave(ph, 0.7), 0, 0])},
            "hand_right": {"rotation": cycle(3.0, 6, lambda ph: [HOLD_HAND - 2 * wave(ph, 0.6) - 2 * wave(ph, 0.5), 0, 0])},
            "hat_mid": {"rotation": cycle(3.0, 6, lambda ph: [1.5 * wave(ph), 0, 1.5 * wave(ph, 0.3)])},
            "hat_tip": {"rotation": cycle(3.0, 6, lambda ph: [3 * wave(ph, 0.15), 0, 3 * wave(ph, 0.45)])},
            "hat_point": {"rotation": cycle(3.0, 6, lambda ph: [5 * wave(ph, 0.3), 0, 4 * wave(ph, 0.6)])},
            "hair_back": {"rotation": sway(1.5, 0.2)}, "hair_left": {"rotation": sway(2)},
            "hair_right": {"rotation": sway(2, 0.5)}, "charm_left": {"rotation": sway(6, 0.1)},
            "charm_right": {"rotation": sway(6, 0.6)}, "charm_back": {"rotation": sway(5, 0.35)}}

    walk = natural_biped(period, swing=20, knee=26, arm_swing=14, lower_arm=14)
    # the potion arm keeps the bottle upright while she walks: only the shoulder swings a little,
    # the wrist counters it so the bottle stays vertical
    walk["arm_right"] = {"rotation": cycle(period, 12, lambda ph: [HOLD_UPPER[0] - 6 * wave(ph, 0.5), HOLD_UPPER[1], HOLD_UPPER[2]])}
    walk["arm_right_lower"] = {"rotation": cycle(period, 12, lambda ph: [HOLD_LOWER - 3 * wave(ph, 0.6), 0, 0])}
    walk["hand_right"] = {"rotation": cycle(period, 12, lambda ph: [HOLD_HAND + 6 * wave(ph, 0.5) + 3 * wave(ph, 0.6) - 2, 0, 0])}
    walk["body"] = {"rotation": cycle(period, 12, lambda ph: [2 + 1.5 * wave(2 * ph), 5 * wave(ph), 1.5 * wave(ph, 0.25)])}
    walk["skirt_front"] = {"rotation": cycle(period, 12, lambda ph: [-4 * abs(wave(ph)), 0, 2 * wave(ph, 0.25)])}
    walk["skirt_back"] = {"rotation": cycle(period, 12, lambda ph: [3 * abs(wave(ph, 0.1)), 0, 2 * wave(ph, 0.35)])}
    walk["hat_mid"] = {"rotation": cycle(period / 2, 6, lambda ph: [2 * wave(ph), 0, 0])}
    walk["hat_tip"] = {"rotation": cycle(period / 2, 6, lambda ph: [4 * wave(ph, 0.1), 0, 0])}
    walk["hat_point"] = {"rotation": cycle(period / 2, 6, lambda ph: [8 * wave(ph, 0.2), 0, 0])}
    walk["hair_back"] = {"rotation": cycle(period / 2, 6, lambda ph: [3 + 3 * wave(ph, 0.25), 0, 0])}
    for s, off in (("left", 0.0), ("right", 0.5)):
        walk[f"hair_{s}"] = {"rotation": cycle(period / 2, 6, lambda ph, off=off: [3 * wave(ph, off + 0.25), 0, 0])}
        walk[f"charm_{s}"] = {"rotation": cycle(period, 8, lambda ph, off=off: [10 * wave(ph, off + 0.3), 0, 5 * wave(ph, off)])}
    walk["charm_back"] = {"rotation": cycle(period / 2, 6, lambda ph: [8 * wave(ph, 0.3), 0, 0])}

    # attack: overhead swing of the right (potion) arm, wind-up -> slam -> overshoot
    strike_clip = strike((0.2, 0.32, 0.42, 0.65), {
        "arm_right": ([-150, -15, 15], [-45, 20, -5], [-55, 10, 0]),
        "arm_right_lower": ([-40, 0, 0], [-5, 0, 0], [-12, 0, 0]),
        "body": ([-6, 16, 0], [14, -16, 0], [10, -6, 0]),
        "head": ([-10, 8, 0], [-4, -10, 0], [-8, 0, 0]),
        "arm_left": ([10, 0, -12], [-20, 0, -8], [-12, 0, -6])})
    strike_clip["skirt_front"] = {"rotation": kf({0: [0, 0, 0], 0.32: [-8, 0, 0], 0.65: [0, 0, 0]})}
    strike_clip["hat_point"] = {"rotation": kf({0: [0, 0, 0], 0.2: [-15, 0, 0], 0.36: [25, 0, 0], 0.65: [0, 0, 0]})}
    strike_clip["hand_right"] = {"rotation": kf({0: [0, 0, 0], 0.2: [0, 0, 0], 0.42: [0, 0, 0], 0.65: [0, 0, 0]})}
    _from_hold(strike_clip, 0.65)

    # pulse: both arms flung outwards, the robe blown open
    pulse = {"arm_left": {"rotation": kf({0: [0, 0, 0], 0.4: [-20, 0, -20], 0.55: [-15, 0, -95], 1.0: [0, 0, 0]})},
             "arm_right": {"rotation": kf({0: [0, 0, 0], 0.4: [-20, 0, 20], 0.55: [-15, 0, 95], 1.0: [0, 0, 0]})},
             "arm_left_lower": {"rotation": kf({0: [0, 0, 0], 0.4: [-60, 0, 0], 0.55: [-5, 0, 0], 1.0: [0, 0, 0]})},
             "arm_right_lower": {"rotation": kf({0: [0, 0, 0], 0.4: [-60, 0, 0], 0.55: [-5, 0, 0], 1.0: [0, 0, 0]})},
             "body": {"rotation": kf({0: [0, 0, 0], 0.4: [8, 0, 0], 0.55: [-16, 0, 0], 1.0: [0, 0, 0]})},
             "head": {"rotation": kf({0: [0, 0, 0], 0.4: [10, 0, 0], 0.55: [-14, 0, 0], 1.0: [0, 0, 0]})},
             "skirt_front": {"rotation": kf({0: [0, 0, 0], 0.55: [-18, 0, 0], 1.0: [0, 0, 0]})},
             "skirt_back": {"rotation": kf({0: [0, 0, 0], 0.55: [16, 0, 0], 1.0: [0, 0, 0]})},
             "hair_back": {"rotation": kf({0: [0, 0, 0], 0.55: [25, 0, 0], 1.0: [0, 0, 0]})},
             "hat_point": {"rotation": kf({0: [0, 0, 0], 0.55: [35, 0, 0], 1.0: [0, 0, 0]})}}
    _from_hold(pulse, 1.0)

    # summon: both arms raised high and spread (with the arm raised, +Z spreads the left arm outwards), she rises a little on her toes
    up = {0: [0, 0, 0], 0.5: [-155, 0, 0], 1.1: [-162, 0, 0], 1.5: [0, 0, 0]}
    summon = {"arm_left": {"rotation": kf({t: [v[0], 0, 28 if 0 < t < 1.5 else 0] for t, v in up.items()})},
              "arm_right": {"rotation": kf({t: [v[0], 0, -28 if 0 < t < 1.5 else 0] for t, v in up.items()})},
              "arm_left_lower": {"rotation": kf({0: [0, 0, 0], 0.5: [-25, 0, 0], 1.1: [-10, 0, 0], 1.5: [0, 0, 0]})},
              "arm_right_lower": {"rotation": kf({0: [0, 0, 0], 0.5: [-25, 0, 0], 1.1: [-10, 0, 0], 1.5: [0, 0, 0]})},
              "hand_left": {"rotation": kf({0: [0, 0, 0], 0.5: [20, 0, 0], 1.1: [30, 0, 0], 1.5: [0, 0, 0]})},
              "hand_right": {"rotation": kf({0: [0, 0, 0], 0.5: [20, 0, 0], 1.1: [30, 0, 0], 1.5: [0, 0, 0]})},
              "body": {"rotation": kf({0: [0, 0, 0], 0.5: [-14, 0, 0], 1.1: [-16, 0, 0], 1.5: [0, 0, 0]})},
              "head": {"rotation": kf({0: [0, 0, 0], 0.5: [-18, 0, 0], 1.1: [-22, 0, 0], 1.5: [0, 0, 0]})},
              "hair_back": {"rotation": kf({0: [0, 0, 0], 0.5: [12, 0, 0], 1.1: [16, 0, 0], 1.5: [0, 0, 0]})},
              "root": {"position": kf({0: [0, 0, 0], 0.5: [0, 2, 0], 1.1: [0, 2.5, 0], 1.3: [0, -0.5, 0], 1.5: [0, 0, 0]})}}
    _from_hold(summon, 1.5)

    # brew: lift the potion in the right fist to the mouth, tip the head back and drink
    # (starts and ends in the idle hold; at 0.35 the bottle comes up to the lips still upright-ish,
    # 0.5-0.9 the base tips up and the head goes back while she drinks)
    hu, hl, hh = list(HOLD_UPPER), [HOLD_LOWER, 0, 0], [HOLD_HAND, 0, 0]
    brew = {"arm_right": {"rotation": kf({0: hu, 0.35: BREW_UPPER_LIFT, 0.5: BREW_UPPER, 0.9: BREW_UPPER, 1.2: hu})},
            "arm_right_lower": {"rotation": kf({0: hl, 0.35: [BREW_LOWER_LIFT, 0, 0], 0.5: [BREW_LOWER, 0, 0], 0.9: [BREW_LOWER, 0, 0], 1.2: hl})},
            "hand_right": {"rotation": kf({0: hh, 0.35: BREW_HAND_LIFT, 0.5: BREW_HAND, 0.9: BREW_HAND, 1.2: hh})},
            "head": {"rotation": kf({0: [0, 0, 0], 0.35: [-8, 0, 0], 0.5: [-24, 0, 0], 0.9: [-26, 0, 0], 1.2: [0, 0, 0]})},
            "body": {"rotation": kf({0: [0, 0, 0], 0.35: [-4, 0, 0], 0.5: [-8, 0, 0], 0.9: [-9, 0, 0], 1.2: [0, 0, 0]})},
            "arm_left": {"rotation": kf({0: [0, 0, 0], 0.35: [-10, 0, -8], 0.9: [-12, 0, -10], 1.2: [0, 0, 0]})},
            "hair_back": {"rotation": kf({0: [0, 0, 0], 0.9: [8, 0, 0], 1.2: [0, 0, 0]})}}

    # curse: point the right hand at the target, left arm drawn back, body twisted into the point
    curse = {"arm_right": {"rotation": kf({0: [0, 0, 0], 0.25: [-95, -6, 0], 0.4: [-88, -4, 0], 0.8: [-92, -6, 0], 1.0: [0, 0, 0]})},
             "arm_right_lower": {"rotation": kf({0: [0, 0, 0], 0.25: [-5, 0, 0], 1.0: [0, 0, 0]})},
             "hand_right": {"rotation": kf({0: [0, 0, 0], 0.25: [0, 0, 0], 0.4: [-25, 0, 0], 0.8: [-18, 0, 0], 1.0: [0, 0, 0]})},
             "arm_left": {"rotation": kf({0: [0, 0, 0], 0.3: [25, 0, -12], 0.8: [22, 0, -10], 1.0: [0, 0, 0]})},
             "arm_left_lower": {"rotation": kf({0: [0, 0, 0], 0.3: [-30, 0, 0], 1.0: [0, 0, 0]})},
             "body": {"rotation": kf({0: [0, 0, 0], 0.3: [6, -18, 0], 1.0: [0, 0, 0]})},
             "head": {"rotation": kf({0: [0, 0, 0], 0.3: [6, 14, 6], 1.0: [0, 0, 0]})}}
    _from_hold(curse, 1.0)

    hurt = hurt_flinch("body", 10)
    hurt["bones"]["hat_point"] = {"rotation": kf({0: [0, 0, 0], 0.1: [35, 0, 0], 0.3: [0, 0, 0]})}
    hurt["bones"]["head"] = {"rotation": kf({0: [0, 0, 0], 0.08: [-12, 0, 0], 0.3: [0, 0, 0]})}
    death = death_topple("root", lift=5, roll=90, length=1.2)
    death["bones"]["hat"] = {"position": kf({0: [0, 0, 0], 0.4: [0, 3, 0], 1.2: [0, -2, -6]}),
                             "rotation": kf({0: [0, 0, 0], 1.2: [-50, 0, 20]})}
    death["bones"]["arm_left"] = {"rotation": kf({0: [0, 0, 0], 0.6: [-40, 0, -30], 1.2: [-30, 0, -20]})}
    death["bones"]["arm_right"] = {"rotation": kf({0: [0, 0, 0], 0.6: [-20, 0, 40], 1.2: [-10, 0, 30]})}
    return {"idle": clip(3.0, idle, loop=True), "walk": clip(period, walk, loop=True), "attack": clip(0.65, strike_clip),
            "pulse": clip(1.0, pulse), "summon": clip(1.5, summon), "brew": clip(1.2, brew), "curse": clip(1.0, curse),
            "hurt": hurt, "death": death}


# ============================================================================== palette
SKIN = ["#33461a", "#4c6522", "#66852b", "#7f9f35", "#9bb944", "#b8d462"]   # sickly green, dark -> light
WRINKLE = "#40581d"
WART = ["#3a2814", "#5a4020", "#7a5a30"]
EYE_SOCKET = "#22142a"
IRIS = ["#9a3cff", "#c88cff", "#f4e4ff"]                                     # glowing violet, core, glint
HAIR = ["#3e4047", "#5c5f68", "#7d808a", "#a2a5ad", "#c6c8cd", "#e4e5e8"]   # pale grey
ROBE = ["#140a1e", "#22122f", "#311a42", "#422457", "#55316c", "#6a4285"]   # dark purple
UNDER = ["#2a0e26", "#43183c", "#5c2352", "#77306a"]                        # plum underskirt
GOLD = ["#4a300a", "#80561a", "#b8862a", "#e2b84a", "#fbe58c"]
HAT = ["#100a17", "#1b1226", "#281c36", "#372748", "#47355b"]
BAND = ["#3a0f22", "#5e1a36", "#84284a"]
LEATHER = ["#21140c", "#352214", "#4c321e", "#664629"]
STOCK = ["#17121c", "#2b2236", "#4d3d5e"]
SHOE = ["#120d0c", "#221917", "#352826", "#4a3a36"]
NAIL = ["#1d1a12", "#3c3626"]
CORK = ["#6b4a2a", "#a07848"]
GLASS = "#e8f2ff"
LIQUID = {"green": ["#1f6b1f", "#3cb03c", "#8af07a"], "red": ["#6e1426", "#b8283f", "#f06a7e"],
          "violet": ["#3c1a6e", "#7040c0", "#b890ff"]}
VOID = "#0b0510"

_FACE = {(0, 0, -1): "north", (0, 0, 1): "south", (1, 0, 0): "west", (-1, 0, 0): "east",
         (0, 1, 0): "up", (0, -1, 0): "down"}


def _ctx(bone: str, cube: dict, tx: int, ty: int, p, n) -> SimpleNamespace:
    face = _FACE[tuple(n)]
    uv = cube["uv"][face]
    i, j = tx - int(uv["uv"][0]), ty - int(uv["uv"][1])
    (ox, oy, oz), (sx, sy, sz) = cube["origin"], cube["size"]
    if bone not in LOWER:                                          # back into the authoring frame
        oy, p = oy - LIFT, (p[0], p[1] - LIFT, p[2])
    return SimpleNamespace(bone=bone, face=face, i=i, j=j, w=int(uv["uv_size"][0]), h=int(uv["uv_size"][1]),
                           side=face not in ("up", "down"), x=_m.floor(p[0]), y=_m.floor(p[1]), z=_m.floor(p[2]),
                           px=p[0], py=p[1], pz=p[2], top=oy + sy, bottom=oy, size=(sx, sy, sz), origin=(ox, oy, oz))


def _r(ramp, k):
    return _c(ramp[max(0, min(len(ramp) - 1, k))])


def _col(c) -> int:
    """Integer column across a side face (x on north/south, z on east/west)."""
    return c.x if c.face in ("north", "south") else c.z


# ============================================================================== robe
# fold tables: +1 = lit ridge, -1 = crease. Folds fall straight down and are shared by the upper
# skirt and the hem so they read as one long fold that deepens at the flare.
FOLD_X = {-6: 0, -5: 1, -4: 0, -3: -1, -2: 0, -1: 1, 0: 1, 1: 0, 2: -1, 3: 0, 4: 1, 5: 0}
FOLD_Z = {-5: 0, -4: 1, -3: 0, -2: -1, -1: 0, 0: 1, 1: 1, 2: 0, 3: -1, 4: 0}


def _fold(c) -> int:
    return (FOLD_X if c.face in ("north", "south") else FOLD_Z).get(_col(c), 0)


def _slit(c) -> int | None:
    """Front opening of the over-robe: 0 = underskirt, 1 = gold edge, None = outside.
    Widens downwards (inverted V)."""
    if c.face != "north" or c.bone != "skirt_front":
        return None
    half = 1 + (13 - c.y) // 4            # y 13..10 -> 1, ... y 2 -> 3
    off = c.px  # centre between x -1 and 0
    d = abs(off) - half
    if d < 0:
        return 0
    if d < 1:
        return 1
    return None


def _skirt(c):
    tier = 3 if c.bottom == 0 else 2 if c.bottom == 2 else 1
    if c.face == "down":
        return _c(VOID) if not (c.i in (0, c.w - 1) or c.j in (0, c.h - 1)) else _r(ROBE, 0)
    if c.face == "up":
        return _r(GOLD, 3) if tier == 3 else _r(ROBE, 4 if tier == 2 else 2)  # each flare shelf catches light
    if tier == 3:                                                   # gold-trimmed hem
        return _r(GOLD, 1) if c.y == 0 else _r(GOLD, 4 if _fold(c) > 0 else 3 if _fold(c) == 0 else 2)
    slit = _slit(c)
    if slit == 0:
        return _r(UNDER, 2 + _fold(c) - (1 if c.y >= 13 else 0) + (1 if c.y <= 3 else 0))
    if slit == 1:
        return _r(GOLD, 3 if c.y % 2 else 2)
    k = 3 + _fold(c)
    if tier == 2:
        k += -1 if _fold(c) < 0 else 0                             # creases deepen as the robe flares
        if c.y == 5:
            k += 1                                                  # lit shoulder of the flare
        if c.y == 2 and _col(c) % 3 == 0:
            return _r(GOLD, 2)                                      # embroidered studs above the trim
    else:
        if c.y >= 13:
            k -= 2                                                  # shadow under the belt
        elif c.y == 12:
            k -= 1
    return _r(ROBE, k)


CRESCENT = {(0, 18), (-1, 18), (1, 17), (0, 17), (1, 16), (1, 15), (0, 15), (0, 14), (-1, 14)}  # back: a "C" moon


def _body(c):
    if c.face in ("up", "down"):
        return _r(ROBE, 1)
    k = 3 + (1 if c.y >= 18 else 0) - (1 if c.y <= 13 else 0)   # light from above, belt AO
    if c.face == "north":
        if c.x in (-1, 0):                                        # laced front panel
            if c.y in (14, 16, 18) and c.x == -1:
                return _r(GOLD, 3)                                # a row of small gold buttons
            return _r(UNDER, 2 if c.y >= 17 else 1)
        if c.x in (-2, 1):
            return _r(GOLD, 2 if c.y >= 18 else 1)                # dark gold edging of the panel
        if c.x in (-4, 3):
            k -= 1                                                # side darts
    elif c.face == "south":
        if (c.x, c.y) in CRESCENT:
            return _r(GOLD, 3 if c.y >= 16 else 2)
        if (c.x, c.y) == (-2, 16):
            return _r(GOLD, 4)                                    # little star beside the moon
        if c.x in (-4, 3):
            k -= 1
    else:
        k += -1 if c.z == 1 else (1 if c.z == -2 else 0)
    return _r(ROBE, k)


def _collar(c):
    """Shoulder mantle: folds radiate from the neck, gold trim on the scalloped lower edge,
    a gold brooch with a glowing violet stone at the front."""
    if c.face == "up":
        r = max(abs(c.px) / 5.0, abs(c.pz) / 3.5)
        k = 4 if r > 0.8 else 3
        if (c.x + c.z) % 3 == 0 and r > 0.55:
            k -= 1
        return _r(ROBE, k)
    if c.face == "down":
        return _r(ROBE, 0)
    if c.face == "north" and c.x in (-1, 0) and c.y in (21, 22):
        if (c.x, c.y) == (0, 21):
            return _r(IRIS, 1), True
        if (c.x, c.y) == (-1, 21):
            return _r(IRIS, 0), True
        return _r(GOLD, 4 if c.x == -1 else 3)
    if c.y == 19:
        return _r(GOLD, 3 if _col(c) % 2 else 2)
    if c.y == 20:
        return _r(GOLD, 1) if _col(c) % 2 == 0 else _r(ROBE, 2)   # scallops
    k = 4 if c.y == 22 else 3
    if _col(c) % 3 == 0:
        k -= 1
    return _r(ROBE, k)


def _sleeve(c):
    cuff = c.size[1] == 2
    if cuff:
        if c.face == "down":
            inner = 0 < c.i < c.w - 1 and 0 < c.j < c.h - 1
            return _c(VOID) if inner else _r(UNDER, 0)
        if c.face == "up":
            return _r(UNDER, 3)
        return _r(GOLD, 3 if _col(c) % 2 else 2) if c.y == 9 else _r(UNDER, 2)   # gold trim on the cuff edge
    if c.face == "up":
        return _r(ROBE, 4)
    if c.face == "down":
        return _r(ROBE, 0)
    k = 3 + (1 if c.y >= c.top - 1 else 0)
    if _col(c) % 3 == 1:
        k -= 1                                                    # long folds down the sleeve
    if c.bone.startswith("arm") and "lower" not in c.bone and c.y < 17:
        k -= 1                                                    # the bell of the lower sleeve shades it
    return _r(ROBE, k)


# ============================================================================== belt and vials
def _belt(c):
    sx, sy, sz = c.size
    if (sx, sy, sz) == (10, 3, 8):
        if c.face == "up":
            return _r(LEATHER, 3)
        if c.face == "down":
            return _r(LEATHER, 0)
        if c.y == 12:
            return _r(LEATHER, 3)
        if c.y == 10:
            return _r(LEATHER, 1)
        return _r(LEATHER, 2) if _col(c) % 2 else _r(LEATHER, 3) if c.face == "north" else _r(LEATHER, 2)
    if (sx, sy, sz) == (3, 4, 1):                                  # buckle
        if c.face == "north":
            if c.x == -1 and c.y in (10, 11):
                return _r(LEATHER, 0)
            if c.x == 0 and c.y in (10, 11):
                return _r(GOLD, 2)
            return _r(GOLD, 4 if c.y == 12 else 3)
        return _r(GOLD, 2 if c.face != "down" else 1)
    if (sx, sy, sz) == (1, 1, 1):                                  # cork
        return _r(CORK, 1 if c.face in ("up", "north") else 0)
    liquid = "green" if c.px > 1 and c.px < 4 else ("red" if c.px < 0 else "violet")
    ramp = LIQUID[liquid]
    glow = liquid == "green"
    if c.face == "up":
        return _r(ramp, 2), glow
    if c.face == "down":
        return _r(ramp, 0)
    if c.y == int(c.top) - 1 and c.top % 1 == 0 or c.py > c.top - 1:
        return _c(GLASS) if c.i == 0 else _r(ramp, 2)             # glass neck / meniscus
    if c.i == 0 and c.y == int(c.top) - 2:
        return _c(GLASS), glow
    return _r(ramp, 1 if c.i == 0 else 0 if c.i == c.w - 1 else 1), glow


# ============================================================================== head
FACE_MAP = [  # 16 x 20, col 0 = model right (x -4), row 0 = top (y 33); see legend in _face
    "dhHHhdhHHhdhHHhd",
    "dhHhhdhLLhdhhHhd",
    "dhhdSLLKKLLSdhhd",
    "dhsLLLKKKKLLLshd",
    "DsSLwwLLLLwwLSsD",
    "DsbbbSLLLLSbbbsD",
    "DssbbbbSSbbbbssD",
    "DsseVgeSSegVessD",
    "DsseVVesseVVessD",
    "DsSssSSSSSSssSsD",
    "DsSSSSSSSSSSSSsD",
    "DsSLSSSSSSSSLrsD",
    "DsLLwSSSSSSwLLsD",
    "DssLSwSSSSwSLssD",
    "DssSmmSSSSmmSssD",
    "DssmsSSSSSSsmssD",
    "DsssSSSSSSSSsssD",
    "DDssSSSSSSSSssDD",
    "DDDsssSSSSsssDDD",
    "DDDDssssssssDDDD",
]
FACE_KEY = {"H": ("hair", 4), "h": ("hair", 2), "d": ("hair", 1), "S": ("skin", 3), "L": ("skin", 4),
            "K": ("skin", 5), "s": ("skin", 2), "D": ("skin", 1), "w": ("wrinkle", 0), "b": ("brow", 0),
            "e": ("socket", 0), "V": ("iris", 0), "g": ("iris", 2), "m": ("mouth", 0), "r": ("wart", 1)}


def _face(c):
    ch = FACE_MAP[c.j][c.i]
    kind, k = FACE_KEY[ch]
    if kind == "hair":
        return _r(HAIR, k)
    if kind == "skin":
        return _r(SKIN, k)
    if kind == "wrinkle":
        return _c(WRINKLE)
    if kind == "brow":
        return _r(HAIR, 0)
    if kind == "socket":
        return _c(EYE_SOCKET)
    if kind == "iris":
        return _r(IRIS, 0 if ch == "V" and c.j == 8 else 1 if ch == "V" else 2), True
    if kind == "mouth":
        return _r(SKIN, 0)
    return _r(WART, k)


STRAND = [3, 3, 4, 4, 3, 2, 2, 3, 4, 4, 3, 3, 2, 3, 4, 3]     # hand-placed strand clusters


def _hair_tone(n: int, row_from_top: int) -> tuple:
    k = STRAND[n % len(STRAND)]
    if row_from_top == 0:
        k -= 1                                                   # shadow of the brim
    return _r(HAIR, k)


def _head(c):
    if c.size == (2, 1, 2):                                       # pointed chin
        return _r(SKIN, 0 if c.face == "down" else 3 if c.face == "north" else 2)
    if c.face == "north":
        return _face(c)
    if c.face == "up":
        return _r(HAIR, 3)
    if c.face == "down":
        return _r(SKIN, 0) if c.z < -2 else _r(HAIR, 1)
    if c.face == "south" or c.y >= 30 or c.z >= -1:
        return _hair_tone(_col(c) + 2, 32 - c.y)
    # cheek in front of the hair: skin with a wrinkle line and jaw shadow
    if c.y <= 23:
        return _r(SKIN, 1)
    if c.y == 27 and c.z == -4:
        return _c(WRINKLE)
    return _r(SKIN, 3 if c.y >= 29 else 2)


CUT_BACK = {-5: 1, -4: 0, -3: 2, -2: 0, -1: 1, 0: 0, 1: 3, 2: 1, 3: 0, 4: 2}   # ragged hair ends (rows)
CUT_SIDE = {-1: 2, 0: 0, 1: 3, 2: 1}


def _hair(c):
    if c.face == "down":
        return None
    if c.face == "up":
        return _r(HAIR, 2)
    if c.bone == "hair_back":
        col, cut = c.x, CUT_BACK.get(c.x if c.face in ("north", "south") else -5, 0)
    else:
        col, cut = c.z, CUT_SIDE.get(c.z if c.face in ("west", "east") else 2, 0)
    if c.y < c.bottom + cut:
        return None
    if c.face in ("west", "east") and c.bone == "hair_back" or c.face in ("north", "south") and c.bone != "hair_back":
        return _r(HAIR, 1)
    tone = _hair_tone(col + (5 if c.bone.startswith("hair_") and c.bone != "hair_back" else 0), int(c.top) - 1 - c.y)
    if c.bone != "hair_back":                                     # side locks sit in the brim's shade
        tone = _r(HAIR, STRAND[(col + 5) % len(STRAND)] - 1 - (1 if c.y >= 29 else 0))
    if c.y == c.bottom + cut:                                    # lighter strand tips
        return _r(HAIR, 4)
    return tone


def _nose(c):
    sx, sy, sz = c.size
    if (sx, sy, sz) == (1, 1, 1):                                # the wart
        return _r(WART, 2 if c.face == "up" else 0 if c.face == "down" else 1)
    if c.face == "down":
        if (sx, sy, sz) == (2, 4, 3) and c.z == -7:
            return _c(EYE_SOCKET)                                # nostrils
        return _r(SKIN, 1)
    if c.face == "up":
        return _r(SKIN, 2)
    if c.face == "north":
        if (sx, sy, sz) == (1, 2, 1):
            return _r(SKIN, 3 if c.y == 23 else 2)               # hooked tip, turned down
        return _r(SKIN, 4 if c.y >= 25 else 3)                   # bony bridge catches the light
    return _r(SKIN, 1 if c.y == 23 else 3 if c.y >= 25 else 2)


def _hand(c):
    if c.size == (1, 1, 1):                                       # long dark nails
        return _r(NAIL, 1 if c.face in ("north", "up") else 0)
    if c.face == "up":
        return _r(SKIN, 4)
    if c.face == "down":
        return _r(SKIN, 1)
    if c.face == "north":
        return _r(SKIN, 1) if c.x in (-6, 5) and c.y < 9 else _r(SKIN, 4 if c.y == 8 else 3)
    return _r(SKIN, 2 if c.y < 8 else 3)


# ============================================================================== hat
PATCH = {(1, 39), (2, 39), (1, 40)}                    # sewn patch on the crooked segment


def _hat(c):
    sx, sy, sz = c.size
    if (sx, sy, sz) == (13, 1, 13):                              # brim
        edge = c.i in (0, c.w - 1) or c.j in (0, c.h - 1)
        if c.face == "up":
            return _r(HAT, 4 if edge else 3)
        if c.face == "down":
            return _r(HAT, 1 if edge else 0)
        return _r(HAT, 2 if _col(c) % 3 else 1)
    if c.face == "up":
        return _r(HAT, 4)
    if c.face == "down":
        return _r(HAT, 0)
    if c.bone == "hat_mid" and c.face == "north" and (c.x, c.y) in PATCH:
        return _r(ROBE, 4 if c.y == 40 else 3)
    k = 3 if c.py > c.top - 1 else 2
    if c.bone == "hat" and c.y == 34:
        k = 1                                                    # AO above the band (band sits here)
    if _col(c) % 3 == 0:
        k -= 1                                                   # felt creases
    return _r(HAT, k)


def _band(c):
    if c.size == (2, 2, 1):                                      # gold buckle on the band
        if c.face == "north":
            return _r(GOLD, 0) if c.y == 34 and c.x == -1 else _r(GOLD, 4 if c.y == 35 else 3)
        return _r(GOLD, 2)
    if c.face == "up":
        return _r(BAND, 2)
    if c.face == "down":
        return _r(BAND, 0)
    return _r(BAND, 2 if _col(c) % 4 == 1 else 1)


def _charm(c):
    """Planes: a string hanging from the brim with a charm at the bottom. Columns are chosen by
    model x so both sides of the plane agree (the string is on the inner column)."""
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
    sx, sy, sz = c.size
    if (sx, sy, sz) in ((3, 8, 3), (3, 4, 3)):                   # striped stockings
        if c.face in ("up", "down"):
            return _r(STOCK, 0)
        return _r(STOCK, 2 if c.y % 2 else 0) if c.y % 2 else _r(STOCK, 1)
    if (sx, sy, sz) == (4, 2, 5):                                # shoe
        if c.face == "up":
            if c.z == -3 and c.x in (-3, -2, 1, 2):
                return _r(GOLD, 3)                               # buckle on the instep
            return _r(SHOE, 3)
        if c.face == "down":
            return _r(SHOE, 0)
        return _r(SHOE, 2 if c.y == 1 else 1)
    if c.face == "up":
        return _r(SHOE, 3)
    return _r(SHOE, 2 if c.face == "north" else 1)


# ============================================================================== dispatch
def _paint(bone: str, c):
    if bone.startswith("skirt"):
        return _skirt(c)
    if bone == "body":
        return _body(c)
    if bone == "collar":
        return _collar(c)
    if bone == "belt":
        return _belt(c)
    if bone == "head":
        return _head(c)
    if bone == "nose":
        return _nose(c)
    if bone.startswith("hair"):
        return _hair(c)
    if bone == "hat_band":
        return _band(c)
    if bone.startswith("hat"):
        return _hat(c)
    if bone.startswith("charm"):
        return _charm(c)
    if bone.startswith("hand"):
        return _hand(c)
    if bone.startswith("arm"):
        return _sleeve(c)
    if bone.startswith("leg"):
        return _leg(c)
    return _r(ROBE, 2)


def _material(p, cube, name):
    for tx, ty, point, normal in _texels(cube):
        c = _ctx(name, cube, tx, ty, point, normal)
        out = _paint(name, c)
        colour, glow = out if isinstance(out, tuple) and len(out) == 2 and not isinstance(out[0], int) else (out, False)
        if colour is None:
            continue
        p.img.putpixel((tx, ty), colour)
        if glow:
            p.glow.putpixel((tx, ty), colour)


SPEC = {
    "name": "Witch Boss", "name_de": "Hexenmeisterin", "faction": "Living", "boss": True,
    "summary": "Uralte Hexe mit fahlgrüner Haut, violett glühenden Augen und hohem krummem Hut: stösst eine Schreckwelle aus, ruft Wurzelgeister, trinkt Lebenstränke und verflucht Spieler.",
    "abilities": ["Schreckpuls", "Wurzelgeister beschwören", "Lebensgebräu (Heilung)", "Hasenfluch-Jagd"],
    "sounds": [], "triggers": ["pulse", "summon", "brew", "curse"],
    "density": 1, "post_geo": post_geo, "bones": bones, "clips": clips, "scale": 1.0, "bounds": (2, 3.5),
    "materials": [("*", _material)],
}
