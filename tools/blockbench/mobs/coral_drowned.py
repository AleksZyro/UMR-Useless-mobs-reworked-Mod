"""Coral Drowned: a sunken sailor of the deep reef, claimed by the ocean (MIDDLE WAY rework).

A slow, relentless guardian of the reef and its treasures - half man, half reef.
Hitbox 1.40 x 1.95. Melee (trident or fist), a forward coral surge wave and a water-bending bend.

Model (faces -Z, model left = +X): vanilla drowned proportions (8x8x8 head, 8x12x4 body, 4-wide
limbs, vanilla pivots), visibly reworked:
* a shaped head: a brow ridge as two angled brow bones (inner ends low = the angry V), a nose,
  small ears, a lower jaw bone that can open (snarl in the thrust, roar in the surge);
* arms split at the elbow (upper arm 7 px + forearm 5 px, the forearm reaches 1 px into the upper
  arm so the bent elbow has no gap), legs split at the knee (thigh 6 + shin 6, bare feet with toes);
* the sailor: a red bandana with a knot and two torn tails, a striped Breton shirt with a V neck,
  torn short sleeves as their own layer and a sailor's collar flap on the back, a frayed rope belt,
  canvas trousers torn below the knee (a ragged cuff layer on each shin), and torn cloth as separate
  hanging rag panels (a shirt tail over the right hip, one at the back, a trouser rag per shin);
* the reef growing ON him: a branching pink coral crown (stem, an outer branch with a bent tip, an
  inner branch) and a cluster of blue tube corals through the bandana, a yellow horn-coral lattice
  fan on the right shoulder, a pink brain coral on the lower back, an orange starfish on the chest,
  a kelp strand with gas bladders dripping from the left forearm.
The right arm keeps the hand bone ``hand_right`` (no cube, never rotated or animated: GeckoLib
applies a hand bone's own rotation twice to the held item). It is a child of ``forearm_right`` at
the vanilla grip, 12 px below the shoulder pivot. The trident's shaft is perpendicular to the
forearm, so the arm chain (body + upper arm + forearm) about -84 at rest = trident upright, and
about +4 in the thrust = trident level.

Texture: density 2 (two texels per model pixel), painted by rules, no noise: wet teal skin
(5 tones, light from above, darker backs and undersides, AO at the joints, a few wet glints,
barnacle crowns), Breton stripes with folds, gathers above the belt and a torn hole, canvas
trousers with knee creases, a seam and a navy patch, a polka-dot bandana, twisted rope, corals
with polyps, ribs, rings and grooves. The eyes glow (glowmask).

Clips: idle (waterlogged sway: body rocks, head looks round, arms and forearms drift, jaw and cloth
float with lag), walk (heavy shamble: knee folds in the swing, a soft knee on landing, forward lean,
side lurch, cloth trails), attack (draw back with the elbow bent, lunge-thrust with the arm straight
and the trident level, jaw snarls), surge (raises the trident to the sky and roars, trembling, then
slams it forward at 22 ticks), bend (arms sweep down, then push the water forward), hurt, death.
"""
from __future__ import annotations

import math

from surface import hexc as _c, texels as _texels
from umr_mob import Bone, box, clip, cycle, kf, to_geo_hd, wave

D = 2                                   # texels per model pixel

# ------------------------------------------------------------------------------------------ model
REST = {
    "body": (4, 0, 0),                  # a slight waterlogged hunch
    "head": (-4, 0, 0),                 # ... the head stays level, glaring ahead
    "arm_left": (-62, 0, 0),            # zombie reach, elbow a little bent
    "forearm_left": (-22, 0, 0),        # chain -80 like the vanilla drowned arm
    "arm_right": (-60, 0, 0),
    "forearm_right": (-28, 0, 0),       # chain -84: the trident in the fist stands upright
    "leg_left": (-2, 0, 0),
    "shin_left": (4, 0, 0),
    "leg_right": (-2, 0, 0),
    "shin_right": (4, 0, 0),
    "brow_left": (0, 0, -14),           # inner ends low: the angry V
    "brow_right": (0, 0, 14),
    "kelp": (80, 0, 0),                 # undoes the arm chain: the kelp hangs straight down
    "collar": (8, 0, 0),
    "shirt_rag_front": (-6, 0, 0),
    "shirt_rag_back": (6, 0, 0),
    "bandana_tail": (8, 0, 0),
    "coral_head": (-6, 0, 6),
    "coral_branch_out": (0, 0, 30),
    "coral_head_tip": (0, 0, -32),
    "coral_branch_in": (4, 0, -34),
    "coral_tube": (4, 0, -8),
    "coral_fan": (-12, -18, -20),
    "rag_leg_left": (-4, 0, 0),
    "rag_leg_right": (-4, 0, 0),
}
TAGS: dict = {}
SKIN_IN = -0.05                          # forearm/shin inset: overlaps the upper part without z-fighting


def _key(name, cube):
    return name, tuple(round(v, 3) for v in cube[0]), tuple(cube[1])


def _bone(name, parent, pivot, cubes=()):
    out = []
    for tag, cube in cubes:
        TAGS[_key(name, cube)] = tag
        out.append(cube)
    return Bone(name, parent, pivot, REST.get(name, (0, 0, 0)), out)


def _arm(side: int) -> list[Bone]:
    s, n = side, "left" if side > 0 else "right"
    x0 = 4 if s > 0 else -8
    out = [
        _bone(f"arm_{n}", "body", (5 * s, 22, 0), [
            ("upper_arm", box(x0, 17, -2, 4, 7, 4)),
            ("sleeve", box(x0, 19, -2, 4, 5, 4, inflate=0.3))]),
        _bone(f"forearm_{n}", f"arm_{n}", (6 * s, 17, 0), [
            ("forearm", box(x0, 12, -2, 4, 6, 4, inflate=SKIN_IN))]),
    ]
    return out


def _leg(side: int) -> list[Bone]:
    s, n = side, "left" if side > 0 else "right"
    x0 = 0 if s > 0 else -4
    return [
        _bone(f"leg_{n}", "root", (2 * s, 12, 0), [("thigh", box(x0, 6, -2, 4, 6, 4))]),
        _bone(f"shin_{n}", f"leg_{n}", (2 * s, 6, 0), [
            ("shin", box(x0, 0, -2, 4, 7, 4, inflate=SKIN_IN)),
            ("cuff", box(x0, 3.5, -2, 4, 2.5, 4, inflate=0.25)),
            ("toes", box(x0, 0, -3, 4, 1, 1))]),
        # a torn trouser rag hanging from the cuff on the outer front
        _bone(f"rag_leg_{n}", f"shin_{n}", (2 * s + 0.5 * s, 3.5, -2.3), [
            ("rag_leg", box(x0 + (1.5 if s > 0 else 0.5), 0.5, -2.3, 2, 3, 0))]),
    ]


def bones() -> list[Bone]:
    TAGS.clear()
    return [
        Bone("root", None, (0, 0, 0)),
        _bone("body", "root", (0, 12, 0), [("torso", box(-4, 12, -2, 8, 12, 4))]),
        _bone("head", "body", (0, 24, 0), [
            ("skull", box(-4, 24, -4, 8, 8, 8)),
            ("nose", box(-1, 25.5, -5, 2, 2, 1)),
            ("ear", box(4, 26, -0.5, 1, 2, 1)),
            ("ear", box(-5, 26, -0.5, 1, 2, 1))]),
        _bone("brow_left", "head", (2.25, 28.5, -4.5), [("brow", box(0.5, 28, -5, 3.5, 1, 1))]),
        _bone("brow_right", "head", (-2.25, 28.5, -4.5), [("brow", box(-4, 28, -5, 3.5, 1, 1))]),
        _bone("jaw", "head", (0, 25.5, 1), [("jaw", box(-3.5, 23.5, -4.5, 7, 2, 6))]),
        *_arm(1), *_arm(-1),
        # held-item anchor: vanilla grip, 12 px below the shoulder pivot; never rotated or animated
        Bone("hand_right", "forearm_right", (-5, 10, 0)),
        *_leg(1), *_leg(-1),
        # sailor's bandana: a wrap over the crown and brow, a knot at the back, two torn tails
        _bone("bandana", "head", (0, 30, 0), [
            ("wrap", box(-4, 30, -4, 8, 2, 8, inflate=0.5)),
            ("knot", box(-1.5, 28.5, 4.5, 3, 2, 1))]),
        _bone("bandana_tail", "bandana", (0, 29.5, 5.2), [
            ("tail_long", box(-2.5, 24, 5.1, 2, 5.5, 0)),
            ("tail_short", box(0.5, 25.5, 5.5, 2, 4, 0))]),
        # sailor's collar: a square flap hanging down the back
        _bone("collar", "body", (0, 24, 2.3), [("collar", box(-4, 19.5, 2.3, 8, 4.5, 0))]),
        # torn shirt tails as their own rag panels, hanging from under the belt
        _bone("shirt_rag_front", "body", (-2.5, 12.5, -2.4), [("shirt_rag", box(-4, 8, -2.4, 3, 4.5, 0))]),
        _bone("shirt_rag_back", "body", (1.5, 12.5, 2.4), [("shirt_rag", box(0, 8.5, 2.4, 3.5, 4, 0))]),
        # frayed rope belt round the hips, knot on the left hip and a hanging end
        _bone("belt", "body", (0, 13, 0), [
            ("rope", box(-4, 12, -2, 8, 2, 4, inflate=0.6)),
            ("rope_knot", box(4.5, 11.5, -1, 1, 2, 2))]),
        _bone("rope_end", "belt", (5, 11.5, 0), [("rope_end", box(4.6, 7.5, -0.5, 1, 4, 1))]),
        # an orange starfish stuck to the chest (model left), a little askew
        _bone("starfish", "body", (2, 17.5, -2.3), [("starfish", box(-0.5, 15, -2.3, 5, 5, 0))]),
        # pink brain coral on the lower back (model left)
        _bone("brain_coral", "body", (1.5, 16.5, 2), [
            ("brain", box(-0.5, 15, 2, 4, 3, 1)),
            ("brain_top", box(0, 15.5, 3, 3, 2, 1))]),
        # coral crown: the branching pink coral (model left) ...
        _bone("coral_head", "head", (1.5, 32, 0), [("coral_stem", box(0.5, 32, -1, 2, 4, 2))]),
        _bone("coral_branch_out", "coral_head", (2, 35.5, 0), [("coral_branch", box(1.25, 35.5, -0.75, 1.5, 3.5, 1.5))]),
        _bone("coral_head_tip", "coral_branch_out", (2, 38.8, 0), [("coral_tip", box(1.25, 38.8, -0.75, 1.5, 2, 1.5))]),
        _bone("coral_branch_in", "coral_head", (1, 34.5, 0), [
            ("coral_branch", box(0.25, 34.5, -0.75, 1.5, 3, 1.5)),
            ("coral_tip", box(0.25, 37.5, -0.75, 1.5, 1.5, 1.5))]),
        # ... and a cluster of blue tube corals (model right)
        _bone("coral_tube", "head", (-2, 32, 0), [
            ("tube", box(-3.5, 32, -2.5, 2, 4, 2)),
            ("tube", box(-2.5, 32, 0.5, 2, 3, 2)),
            ("tube", box(-4, 32, 1.5, 1.5, 2, 1.5))]),
        # yellow horn-coral lattice fan on the right shoulder: crusted foot and one flat fan
        _bone("coral_fan", "body", (-4, 24, 2), [
            ("fan_foot", box(-5, 24, 1, 3, 1, 2)),
            ("fan", box(-10.5, 25, 2, 7, 6, 0))]),
        # a kelp strand dripping from the left forearm (hangs straight down at rest)
        _bone("kelp", "forearm_left", (6, 13, 2.3), [("kelp", box(4.5, 5, 2.3, 3, 8, 0))]),
    ]


def post_geo(geo: dict) -> None:
    """Density 2 everywhere (two texels per model pixel), per-face UVs."""
    hd = to_geo_hd(bones(), "geometry.coral_drowned", D, bounds=(2, 3), sizes=(128, 256, 512))
    geo.clear()
    geo.update(hd)


# ------------------------------------------------------------------------------------------ clips
def clips() -> dict:
    # ---- idle: waterlogged, as if still under water. The body rocks slowly, the head lags and
    # looks round, the reaching arms drift with the forearms a beat behind, the body bobs a little
    # (buoyancy), the slack jaw breathes; cloth, kelp, rope and corals float with growing lag.
    P = 4.0

    def cyc(fn):
        return {"rotation": cycle(P, 8, fn)}
    idle = {
        "root": {"position": cycle(P, 8, lambda ph: [0, 0.25 + 0.25 * wave(2 * ph, 0.25), 0])},
        "body": cyc(lambda ph: [1.5 * wave(ph, 0.1), 2 * wave(ph, 0.6), 3 * wave(ph)]),
        "head": cyc(lambda ph: [2 * wave(ph, 0.35), 12 * wave(ph, 0.1), -2.5 * wave(ph, 0.15)]),
        "jaw": cyc(lambda ph: [2 + 2 * wave(ph, 0.3), 0, 0]),
        "brow_left": cyc(lambda ph: [0, 0, -2 * max(0.0, wave(ph, 0.4))]),
        "brow_right": cyc(lambda ph: [0, 0, 2 * max(0.0, wave(ph, 0.4))]),
        "arm_left": cyc(lambda ph: [5 * wave(ph, 0.2), 2 * wave(ph, 0.4), -3 * wave(ph, 0.1) - 2]),
        "forearm_left": cyc(lambda ph: [5 * wave(ph, 0.4), 0, 0]),
        "arm_right": cyc(lambda ph: [3 * wave(ph, 0.45), 0, 2 * wave(ph, 0.15) + 1.5]),
        "forearm_right": cyc(lambda ph: [2 * wave(ph, 0.65), 0, 0]),
        "leg_left": cyc(lambda ph: [0, 0, -1.5 * wave(ph)]),
        "leg_right": cyc(lambda ph: [0, 0, -1.5 * wave(ph)]),
        "bandana_tail": cyc(lambda ph: [4 + 6 * wave(ph), 4 * wave(ph, 0.2), 7 * wave(ph, 0.6)]),
        "collar": cyc(lambda ph: [3 + 3 * wave(ph, 0.5), 0, 2 * wave(ph, 0.7)]),
        "shirt_rag_front": cyc(lambda ph: [-3 * wave(ph, 0.55), 0, 4 * wave(ph, 0.7)]),
        "shirt_rag_back": cyc(lambda ph: [4 * wave(ph, 0.6), 0, -4 * wave(ph, 0.75)]),
        "rag_leg_left": cyc(lambda ph: [-4 * wave(ph, 0.6), 0, 3 * wave(ph, 0.8)]),
        "rag_leg_right": cyc(lambda ph: [-4 * wave(ph, 0.7), 0, -3 * wave(ph, 0.9)]),
        "kelp": cyc(lambda ph: [6 * wave(ph, 0.5), 0, 9 * wave(ph, 0.7)]),
        "rope_end": cyc(lambda ph: [4 * wave(ph, 0.5), 0, -3 * wave(ph, 0.3)]),
        "starfish": cyc(lambda ph: [0, 0, 4 * wave(ph, 0.25)]),
        "coral_head": cyc(lambda ph: [2 * wave(ph, 0.2), 0, 3 * wave(ph, 0.45)]),
        "coral_branch_out": cyc(lambda ph: [0, 0, 4 * wave(ph, 0.55)]),
        "coral_head_tip": cyc(lambda ph: [0, 0, 5 * wave(ph, 0.65)]),
        "coral_branch_in": cyc(lambda ph: [0, 0, -4 * wave(ph, 0.6)]),
        "coral_tube": cyc(lambda ph: [2 * wave(ph, 0.3), 0, -2 * wave(ph, 0.55)]),
        "coral_fan": cyc(lambda ph: [4 * wave(ph, 0.15), 0, 3 * wave(ph, 0.4)]),
    }

    # ---- walk: a heavy waterlogged shamble. Thighs swing like the vanilla zombie, the knee folds
    # in the swing and gives a little on landing; the body leans forward and lurches onto each
    # stance leg, the whole mob drops on every footfall, the head keeps its glare on the target,
    # the forearms dangle a beat behind and cloth/kelp trail.
    T = 1.3

    def wc(fn):
        return {"rotation": cycle(T, 12, fn)}

    def thigh(ph, off):
        return 28 * wave(ph, off + 0.25)

    def knee(ph, off):
        s = wave(ph, off + 0.05)
        return 30 * max(0.0, s) + 5 * max(0.0, -s)
    walk = {
        "leg_left": wc(lambda ph: [thigh(ph, 0), 0, -1.5]),
        "shin_left": wc(lambda ph: [knee(ph, 0), 0, 0]),
        "leg_right": wc(lambda ph: [thigh(ph, 0.5), 0, 1.5]),
        "shin_right": wc(lambda ph: [knee(ph, 0.5), 0, 0]),
        "root": {"position": cycle(T, 12, lambda ph: [0, 0.2 - 0.8 * abs(wave(ph, 0.25)), 0])},
        "body": wc(lambda ph: [6 + 1.5 * wave(2 * ph, 0.1), 4 * wave(ph, 0.25), 4 * wave(ph)]),
        "head": wc(lambda ph: [-5 + 2 * wave(2 * ph, 0.2), -3 * wave(ph, 0.3), -3 * wave(ph, 0.1)]),
        "jaw": wc(lambda ph: [3 + 1.5 * wave(2 * ph, 0.3), 0, 0]),
        "arm_left": wc(lambda ph: [-4 + 5 * wave(2 * ph, 0.15), 0, -2 - 2 * wave(ph, 0.1)]),
        "forearm_left": wc(lambda ph: [6 * wave(2 * ph, 0.35), 0, 0]),
        "arm_right": wc(lambda ph: [-4 + 3 * wave(2 * ph, 0.35), 0, 2 + 2 * wave(ph, 0.1)]),
        "forearm_right": wc(lambda ph: [2 * wave(2 * ph, 0.55), 0, 0]),
        # the front shirt tail rides on the right thigh, the trouser rags trail
        "shirt_rag_front": wc(lambda ph: [min(0.0, thigh(ph, 0.5)) * 0.9 + 3 * wave(2 * ph, 0.4), 0, 4 * wave(ph, 0.3)]),
        "shirt_rag_back": wc(lambda ph: [10 + 5 * wave(2 * ph, 0.4), 0, -4 * wave(ph, 0.35)]),
        "rag_leg_left": wc(lambda ph: [10 + 8 * wave(ph, 0.45), 0, 0]),
        "rag_leg_right": wc(lambda ph: [10 + 8 * wave(ph, 0.95), 0, 0]),
        "collar": wc(lambda ph: [10 + 5 * wave(2 * ph, 0.4), 0, 3 * wave(ph, 0.3)]),
        "bandana_tail": wc(lambda ph: [16 + 6 * wave(2 * ph, 0.4), 0, 8 * wave(ph, 0.35)]),
        "kelp": wc(lambda ph: [8 * wave(2 * ph, 0.45), 0, 10 * wave(ph, 0.4)]),
        "rope_end": wc(lambda ph: [8 * wave(ph, 0.5), 0, -3 * wave(2 * ph, 0.3)]),
        "coral_head": wc(lambda ph: [3 * wave(2 * ph, 0.1), 0, 3 * wave(ph, 0.3)]),
        "coral_branch_out": wc(lambda ph: [0, 0, 4 * wave(ph, 0.4)]),
        "coral_head_tip": wc(lambda ph: [0, 0, 5 * wave(ph, 0.5)]),
        "coral_branch_in": wc(lambda ph: [0, 0, -4 * wave(ph, 0.45)]),
        "coral_tube": wc(lambda ph: [2 * wave(2 * ph, 0.2), 0, -2 * wave(ph, 0.4)]),
        "coral_fan": wc(lambda ph: [5 * wave(2 * ph, 0.2), 0, 3 * wave(ph, 0.35)]),
    }

    # ---- attack: trident lunge. Anticipation: the right shoulder winds back, the elbow bends and
    # draws the trident back with the prongs a little up, weight on the back foot. Thrust: body
    # pitches forward, a big step of the left foot with a bent front knee, the root lunges 3.5 px,
    # the arm drives out straight and the trident comes level (chain about +4); the jaw snarls and
    # the brows knit. Overshoot, then a slow heavy recovery. Offsets from the rest pose.
    A = 0.75
    t1, t2, t3 = 0.26, 0.36, 0.46

    def k(a, b, c):
        return {"rotation": kf({0: [0, 0, 0], t1: a, t2: b, t3: c, A: [0, 0, 0]})}
    swipe = {
        "arm_right": k([70, 0, 6], [46, 0, -2], [44, 0, 0]),
        "forearm_right": k([10, 0, 0], [28, 0, 0], [28, 0, 0]),
        "arm_left": k([16, 0, -10], [-8, 0, 4], [-6, 0, 2]),
        "forearm_left": k([12, 0, 0], [-8, 0, 0], [-6, 0, 0]),
        "body": k([-6, -18, 0], [14, 14, 0], [12, 10, 0]),
        "head": k([6, 15, 0], [-12, -12, 0], [-10, -8, 0]),
        "jaw": k([2, 0, 0], [16, 0, 0], [12, 0, 0]),
        "brow_left": k([0, 0, -4], [0, 0, -8], [0, 0, -6]),
        "brow_right": k([0, 0, 4], [0, 0, 8], [0, 0, 6]),
        "leg_left": k([8, 0, 0], [-30, 0, 0], [-26, 0, 0]),
        "shin_left": k([6, 0, 0], [20, 0, 0], [16, 0, 0]),
        "leg_right": k([-6, 0, 0], [18, 0, 0], [16, 0, 0]),
        "shin_right": k([8, 0, 0], [6, 0, 0], [6, 0, 0]),
        "bandana_tail": k([-8, 0, 4], [26, 0, -6], [18, 0, 0]),
        "collar": k([-6, 0, 0], [20, 0, 0], [14, 0, 0]),
        "shirt_rag_front": k([6, 0, 0], [-24, 0, 0], [-16, 0, 0]),
        "shirt_rag_back": k([-4, 0, 0], [18, 0, 0], [12, 0, 0]),
        "rag_leg_left": k([0, 0, 0], [14, 0, 0], [10, 0, 0]),
        "rag_leg_right": k([-6, 0, 0], [10, 0, 0], [6, 0, 0]),
        "kelp": k([-10, 0, 0], [20, 0, 6], [12, 0, 0]),
        "rope_end": k([-6, 0, 0], [16, 0, 0], [10, 0, 0]),
        "coral_fan": k([-6, 0, 4], [10, 0, -4], [6, 0, 0]),
        "coral_head": k([-4, 0, 0], [8, 0, 0], [5, 0, 0]),
        "coral_branch_out": k([0, 0, -4], [0, 0, 6], [0, 0, 3]),
        "coral_tube": k([-3, 0, 0], [6, 0, 0], [4, 0, 0]),
    }
    swipe["root"] = {"position": kf({0: [0, 0, 0], t1: [0, 0, 1.2], t2: [0, -1.0, -3.5], t3: [0, -0.9, -3.2], A: [0, 0, 0]})}

    # ---- surge: raises the trident to the sky and roars to call the sea. Rise (0-0.32), the call
    # held with a tremble (0.32-0.9), a last draw back (0.98), then the trident is slammed forward
    # and down as the wave is released (Java: 22 ticks = 1.1 s), follow-through and settle.
    S = 1.45

    def tremble(base, amp, keys=(0.32, 0.45, 0.58, 0.71, 0.84)):
        return {t: [base[0] + (amp if n % 2 else -amp), base[1], base[2] + (amp * 0.6 if n % 2 else 0)] for n, t in enumerate(keys)}

    def hold(base, keys=(0.32, 0.84)):
        return {t: base for t in keys}
    surge = {
        "arm_right": {"rotation": kf({0: [0, 0, 0], **tremble([-38, 0, 8], 2), 0.98: [-46, 0, 10], 1.1: [30, 0, 0], 1.2: [32, 0, 0], S: [0, 0, 0]})},
        "forearm_right": {"rotation": kf({0: [0, 0, 0], **hold([14, 0, 0]), 0.98: [12, 0, 0], 1.1: [16, 0, 0], 1.2: [18, 0, 0], S: [0, 0, 0]})},
        "arm_left": {"rotation": kf({0: [0, 0, 0], **tremble([-56, 0, -24], 3), 0.98: [-64, 0, -26], 1.1: [36, 0, -6], 1.2: [40, 0, -4], S: [0, 0, 0]})},
        "forearm_left": {"rotation": kf({0: [0, 0, 0], **hold([12, 0, 0]), 0.98: [8, 0, 0], 1.1: [14, 0, 0], 1.2: [12, 0, 0], S: [0, 0, 0]})},
        "body": {"rotation": kf({0: [0, 0, 0], 0.32: [-8, 0, 0], 0.58: [-9, 0, 2], 0.84: [-8, 0, -2], 0.98: [-12, 0, 0], 1.1: [18, 0, 0], 1.2: [16, 0, 0], S: [0, 0, 0]})},
        "head": {"rotation": kf({0: [0, 0, 0], 0.32: [-14, 0, 0], 0.84: [-16, 0, 0], 0.98: [-10, 0, 0], 1.1: [4, 0, 0], S: [0, 0, 0]})},
        "jaw": {"rotation": kf({0: [0, 0, 0], 0.32: [16, 0, 0], 0.58: [20, 0, 0], 0.84: [16, 0, 0], 0.98: [4, 0, 0], 1.1: [18, 0, 0], 1.25: [6, 0, 0], S: [0, 0, 0]})},
        "brow_left": {"rotation": kf({0: [0, 0, 0], 0.32: [0, 0, -6], 0.84: [0, 0, -6], 1.1: [0, 0, -8], S: [0, 0, 0]})},
        "brow_right": {"rotation": kf({0: [0, 0, 0], 0.32: [0, 0, 6], 0.84: [0, 0, 6], 1.1: [0, 0, 8], S: [0, 0, 0]})},
        "leg_left": {"rotation": kf({0: [0, 0, 0], 0.32: [4, 0, -4], 0.98: [6, 0, -4], 1.1: [-24, 0, 0], 1.2: [-22, 0, 0], S: [0, 0, 0]})},
        "shin_left": {"rotation": kf({0: [0, 0, 0], 0.32: [-2, 0, 0], 0.98: [4, 0, 0], 1.1: [18, 0, 0], 1.2: [16, 0, 0], S: [0, 0, 0]})},
        "leg_right": {"rotation": kf({0: [0, 0, 0], 0.32: [-4, 0, 4], 0.98: [-6, 0, 4], 1.1: [16, 0, 0], 1.2: [14, 0, 0], S: [0, 0, 0]})},
        "shin_right": {"rotation": kf({0: [0, 0, 0], 0.32: [-2, 0, 0], 0.98: [6, 0, 0], 1.1: [6, 0, 0], S: [0, 0, 0]})},
        "root": {"position": kf({0: [0, 0, 0], 0.32: [0, 0.8, 0.5], 0.84: [0, 1.0, 0.5], 0.98: [0, 0.6, 1.0], 1.1: [0, -1.0, -2.5], 1.2: [0, -0.9, -2.3], S: [0, 0, 0]})},
        "bandana_tail": {"rotation": kf({0: [0, 0, 0], 0.32: [-22, 0, 8], 0.58: [-30, 0, -8], 0.84: [-24, 0, 8], 1.1: [30, 0, 0], 1.25: [10, 0, 0], S: [0, 0, 0]})},
        "collar": {"rotation": kf({0: [0, 0, 0], 0.32: [-14, 0, 4], 0.58: [-18, 0, -4], 0.84: [-14, 0, 4], 1.1: [22, 0, 0], 1.25: [8, 0, 0], S: [0, 0, 0]})},
        "shirt_rag_front": {"rotation": kf({0: [0, 0, 0], 0.32: [10, 0, 6], 0.58: [14, 0, -6], 0.84: [10, 0, 6], 1.1: [-20, 0, 0], 1.25: [-6, 0, 0], S: [0, 0, 0]})},
        "shirt_rag_back": {"rotation": kf({0: [0, 0, 0], 0.32: [-12, 0, -6], 0.58: [-16, 0, 6], 0.84: [-12, 0, -6], 1.1: [18, 0, 0], 1.25: [6, 0, 0], S: [0, 0, 0]})},
        "rag_leg_left": {"rotation": kf({0: [0, 0, 0], 0.45: [8, 0, 6], 0.84: [6, 0, -6], 1.1: [14, 0, 0], S: [0, 0, 0]})},
        "rag_leg_right": {"rotation": kf({0: [0, 0, 0], 0.45: [8, 0, -6], 0.84: [6, 0, 6], 1.1: [12, 0, 0], S: [0, 0, 0]})},
        "kelp": {"rotation": kf({0: [0, 0, 0], 0.32: [-20, 0, 10], 0.58: [-26, 0, -10], 0.84: [-20, 0, 10], 1.1: [24, 0, 0], 1.25: [8, 0, 0], S: [0, 0, 0]})},
        "rope_end": {"rotation": kf({0: [0, 0, 0], 0.45: [-10, 0, 6], 0.84: [-8, 0, -6], 1.1: [16, 0, 0], S: [0, 0, 0]})},
        "coral_fan": {"rotation": kf({0: [0, 0, 0], 0.32: [10, 0, 4], 0.98: [8, 0, 4], 1.1: [-12, 0, -4], 1.25: [4, 0, 0], S: [0, 0, 0]})},
        "coral_head": {"rotation": kf({0: [0, 0, 0], 0.32: [8, 0, 0], 0.98: [6, 0, 0], 1.1: [-10, 0, 0], 1.25: [3, 0, 0], S: [0, 0, 0]})},
        "coral_branch_out": {"rotation": kf({0: [0, 0, 0], 0.45: [0, 0, 6], 0.71: [0, 0, -5], 1.1: [0, 0, -7], S: [0, 0, 0]})},
        "coral_head_tip": {"rotation": kf({0: [0, 0, 0], 0.45: [0, 0, 8], 0.71: [0, 0, -6], 1.1: [0, 0, -8], S: [0, 0, 0]})},
        "coral_branch_in": {"rotation": kf({0: [0, 0, 0], 0.45: [0, 0, -6], 0.71: [0, 0, 5], 1.1: [0, 0, 6], S: [0, 0, 0]})},
        "coral_tube": {"rotation": kf({0: [0, 0, 0], 0.32: [6, 0, 0], 1.1: [-8, 0, 0], 1.25: [2, 0, 0], S: [0, 0, 0]})},
        "starfish": {"rotation": kf({0: [0, 0, 0], 0.45: [0, 0, 8], 0.71: [0, 0, -6], 1.1: [0, 0, 4], S: [0, 0, 0]})},
    }

    # ---- bend: arms sweep down and out, then push the water forward in a fan (elbows extend)
    bend = {
        "arm_left": {"rotation": kf({0: [0, 0, 0], 0.25: [52, 0, -24], 0.42: [-6, 0, -16], 0.55: [-4, 0, -12], 0.8: [0, 0, 0]})},
        "forearm_left": {"rotation": kf({0: [0, 0, 0], 0.25: [20, 0, 0], 0.42: [12, 0, 0], 0.55: [8, 0, 0], 0.8: [0, 0, 0]})},
        "arm_right": {"rotation": kf({0: [0, 0, 0], 0.25: [50, 0, 24], 0.42: [-2, 0, 16], 0.55: [-2, 0, 12], 0.8: [0, 0, 0]})},
        "forearm_right": {"rotation": kf({0: [0, 0, 0], 0.25: [24, 0, 0], 0.42: [8, 0, 0], 0.55: [6, 0, 0], 0.8: [0, 0, 0]})},
        "body": {"rotation": kf({0: [0, 0, 0], 0.25: [-8, 0, 0], 0.42: [10, 0, 0], 0.8: [0, 0, 0]})},
        "head": {"rotation": kf({0: [0, 0, 0], 0.25: [-6, 0, 0], 0.42: [4, 0, 0], 0.8: [0, 0, 0]})},
        "jaw": {"rotation": kf({0: [0, 0, 0], 0.25: [4, 0, 0], 0.42: [12, 0, 0], 0.8: [0, 0, 0]})},
        "leg_left": {"rotation": kf({0: [0, 0, 0], 0.25: [-8, 0, -6], 0.42: [-10, 0, -6], 0.8: [0, 0, 0]})},
        "shin_left": {"rotation": kf({0: [0, 0, 0], 0.25: [8, 0, 0], 0.42: [10, 0, 0], 0.8: [0, 0, 0]})},
        "leg_right": {"rotation": kf({0: [0, 0, 0], 0.25: [6, 0, 6], 0.42: [8, 0, 6], 0.8: [0, 0, 0]})},
        "shin_right": {"rotation": kf({0: [0, 0, 0], 0.25: [4, 0, 0], 0.42: [4, 0, 0], 0.8: [0, 0, 0]})},
        "root": {"position": kf({0: [0, 0, 0], 0.25: [0, -0.6, 0], 0.42: [0, -0.6, -0.8], 0.8: [0, 0, 0]})},
        "bandana_tail": {"rotation": kf({0: [0, 0, 0], 0.25: [-10, 0, 0], 0.45: [18, 0, 0], 0.8: [0, 0, 0]})},
        "collar": {"rotation": kf({0: [0, 0, 0], 0.25: [-8, 0, 0], 0.45: [14, 0, 0], 0.8: [0, 0, 0]})},
        "shirt_rag_front": {"rotation": kf({0: [0, 0, 0], 0.25: [8, 0, 0], 0.45: [-12, 0, 0], 0.8: [0, 0, 0]})},
        "shirt_rag_back": {"rotation": kf({0: [0, 0, 0], 0.25: [-6, 0, 0], 0.45: [12, 0, 0], 0.8: [0, 0, 0]})},
        "kelp": {"rotation": kf({0: [0, 0, 0], 0.25: [-14, 0, 0], 0.45: [14, 0, 0], 0.8: [0, 0, 0]})},
        "coral_fan": {"rotation": kf({0: [0, 0, 0], 0.3: [8, 0, 0], 0.5: [-8, 0, 0], 0.8: [0, 0, 0]})},
    }

    # ---- hurt: a jolt back, the loose cloth and kelp flick
    hurt = {
        "body": {"rotation": kf({0: [0, 0, 0], 0.08: [-8, 6, 0], 0.18: [3, -3, 0], 0.3: [0, 0, 0]})},
        "head": {"rotation": kf({0: [0, 0, 0], 0.08: [-10, 4, 0], 0.3: [0, 0, 0]})},
        "jaw": {"rotation": kf({0: [0, 0, 0], 0.08: [10, 0, 0], 0.3: [0, 0, 0]})},
        "arm_left": {"rotation": kf({0: [0, 0, 0], 0.08: [-12, 0, -4], 0.3: [0, 0, 0]})},
        "forearm_left": {"rotation": kf({0: [0, 0, 0], 0.12: [10, 0, 0], 0.3: [0, 0, 0]})},
        "arm_right": {"rotation": kf({0: [0, 0, 0], 0.08: [-8, 0, 4], 0.3: [0, 0, 0]})},
        "forearm_right": {"rotation": kf({0: [0, 0, 0], 0.12: [6, 0, 0], 0.3: [0, 0, 0]})},
        "root": {"position": kf({0: [0, 0, 0], 0.1: [0, 0, 0.8], 0.3: [0, 0, 0]})},
        "bandana_tail": {"rotation": kf({0: [0, 0, 0], 0.1: [-14, 0, 6], 0.2: [8, 0, -4], 0.3: [0, 0, 0]})},
        "collar": {"rotation": kf({0: [0, 0, 0], 0.1: [-10, 0, 0], 0.2: [6, 0, 0], 0.3: [0, 0, 0]})},
        "shirt_rag_front": {"rotation": kf({0: [0, 0, 0], 0.1: [-10, 0, 4], 0.2: [4, 0, 0], 0.3: [0, 0, 0]})},
        "kelp": {"rotation": kf({0: [0, 0, 0], 0.1: [12, 0, 6], 0.2: [-6, 0, 0], 0.3: [0, 0, 0]})},
        "coral_fan": {"rotation": kf({0: [0, 0, 0], 0.1: [8, 0, 0], 0.2: [-4, 0, 0], 0.3: [0, 0, 0]})},
    }

    # ---- death: like a vanilla mob it tips over sideways (90 degrees), the arms sag toward the
    # ground with slack elbows, the jaw drops
    Dl = 1.0
    death = {
        "root": {"rotation": kf({0: [0, 0, 0], 0.15: [0, 0, 20], 0.35: [0, 0, 62], 0.55: [0, 0, 94], 0.68: [0, 0, 88], Dl: [0, 0, 90]}),
                 "position": kf({0: [0, 0, 0], 0.35: [0, 1, 0], 0.55: [0, 2, 0], Dl: [0, 2, 0]})},
        "arm_left": {"rotation": kf({0: [0, 0, 0], 0.4: [16, 0, 0], 0.7: [34, 0, 6], Dl: [32, 0, 6]})},
        "forearm_left": {"rotation": kf({0: [0, 0, 0], 0.4: [6, 0, 0], 0.7: [12, 0, 0], Dl: [12, 0, 0]})},
        "arm_right": {"rotation": kf({0: [0, 0, 0], 0.4: [12, 0, 0], 0.7: [26, 0, 0], Dl: [24, 0, 0]})},
        "forearm_right": {"rotation": kf({0: [0, 0, 0], 0.4: [6, 0, 0], 0.7: [12, 0, 0], Dl: [12, 0, 0]})},
        "head": {"rotation": kf({0: [0, 0, 0], 0.4: [10, 0, 0], 0.7: [6, 0, -10], Dl: [6, 0, -8]})},
        "jaw": {"rotation": kf({0: [0, 0, 0], 0.4: [6, 0, 0], 0.7: [12, 0, 0], Dl: [12, 0, 0]})},
        "leg_left": {"rotation": kf({0: [0, 0, 0], 0.4: [-10, 0, 0], Dl: [-6, 0, 0]})},
        "shin_left": {"rotation": kf({0: [0, 0, 0], 0.4: [8, 0, 0], Dl: [10, 0, 0]})},
        "leg_right": {"rotation": kf({0: [0, 0, 0], 0.4: [8, 0, 0], Dl: [4, 0, 0]})},
        "shin_right": {"rotation": kf({0: [0, 0, 0], 0.4: [4, 0, 0], Dl: [6, 0, 0]})},
        "bandana_tail": {"rotation": kf({0: [0, 0, 0], 0.4: [-10, 0, -10], 0.7: [0, 0, 30], Dl: [0, 0, 26]})},
        "collar": {"rotation": kf({0: [0, 0, 0], 0.4: [-6, 0, 0], 0.7: [0, 0, 18], Dl: [0, 0, 16]})},
        "kelp": {"rotation": kf({0: [0, 0, 0], 0.4: [-10, 0, 0], 0.7: [0, 0, 24], Dl: [0, 0, 20]})},
        "coral_fan": {"rotation": kf({0: [0, 0, 0], 0.6: [0, 0, 14], 0.75: [0, 0, 8], Dl: [0, 0, 10]})},
    }

    return {"idle": clip(P, idle, loop=True), "walk": clip(T, walk, loop=True), "attack": clip(A, swipe),
            "surge": clip(S, surge), "bend": clip(0.8, bend), "hurt": clip(0.3, hurt),
            "death": clip(Dl, death, loop="hold_on_last_frame")}


# ---------------------------------------------------------------------------------------- texture
SKIN = ["#163733", "#224f48", "#2f685e", "#3f8475", "#55a08c", "#82c8b0"]   # wet teal, dark -> wet glint
MOSS = ["#2f4f22", "#46692c"]
BARN = ["#3a3a33", "#76705f", "#a9a28c", "#d6d0b8"]                       # opening, shadow, flank, lit
NAVY = ["#141c33", "#1f2b4d", "#2d3f6b"]                                   # Breton stripes (dark)
CREAM = ["#7c8275", "#a3a793", "#c4c6b0"]                                  # Breton stripes (faded white)
TROUS = ["#3a3226", "#574b37", "#776849", "#978662", "#b2a27a"]            # sun-faded canvas
RED = ["#4e1619", "#7a2427", "#9e3532", "#c2584a", "#e08a74"]
DOT = "#e3d7bd"
ROPE = ["#4f3c22", "#7c6239", "#a88a55", "#cdb37a"]
STAR = ["#7a3212", "#b4501b", "#e07a2c", "#ffaa52", "#ffdc9c"]
KELP = ["#24440f", "#3d6c1b", "#5a9628", "#7fbd38", "#c9d65a"]
PINK = ["#5e1a3e", "#a8387e", "#e472ae", "#f8a2cc", "#ffd4ea"]
BRAIN = ["#6e2448", "#b84f84", "#e98cb6", "#f9b6d4"]
HORN = ["#6b5c12", "#a89322", "#d8c43a", "#f2e463", "#fff7a6"]
TUBE = ["#101a4e", "#22379a", "#3a58d0", "#6f8ef0", "#a9c0ff"]
EYE = {"E": "#d4fff6", "e": "#62e6cf"}


def _tl(cube, p, n):
    """Face-local texel (i, j, W, H): i left -> right seen from outside, j top -> bottom."""
    (x0, y0, z0), (sx, sy, sz) = cube["origin"], cube["size"]
    if n[2] == -1:
        u, v, w, h = p[0] - x0, y0 + sy - p[1], sx, sy
    elif n[2] == 1:
        u, v, w, h = x0 + sx - p[0], y0 + sy - p[1], sx, sy
    elif n[0] == 1:
        u, v, w, h = p[2] - z0, y0 + sy - p[1], sz, sy
    elif n[0] == -1:
        u, v, w, h = z0 + sz - p[2], y0 + sy - p[1], sz, sy
    else:
        u, v, w, h = x0 + sx - p[0], p[2] - z0, sx, sz
    W, H = max(1, round(w * D)), max(1, round(h * D))
    return min(max(int(u * D), 0), W - 1), min(max(int(v * D), 0), H - 1), W, H


def _face_base(n, ramp_len=6):
    """Light from above, a little from the front: tone index per face orientation."""
    if n[1] == 1:
        return 4
    if n[1] == -1:
        return 1
    if n[2] == 1:
        return 2
    return 3


def _sk(t):
    return _c(SKIN[min(max(t, 0), len(SKIN) - 1)])


# barnacle crowns: (bone, normal, face texel centre (i, j)) - placed by hand, 3x3 at density 2
BARNACLES = [("arm_left", (1, 0, 0), (3, 4)), ("shin_right", (0, 0, -1), (2, 11)),
             ("body", (0, 0, 1), (11, 18)), ("forearm_left", (1, 0, 0), (5, 6))]
# moss patches (bone, normal, list of texels)
MOSS_PATCH = {("forearm_right", (-1, 0, 0)): [(4, 3), (5, 3), (5, 4), (6, 4), (4, 4)],
              ("shin_left", (0, 0, 1)): [(2, 9), (3, 9), (3, 10), (4, 10), (2, 10)]}


def _barnacle(bone, n, i, j):
    for b, nn, (ci, cj) in BARNACLES:
        if b != bone or tuple(nn) != tuple(n):
            continue
        di, dj = i - ci, j - cj
        if di == 0 and dj == 0:
            return _c(BARN[0])
        if abs(di) + abs(dj) == 1:
            return _c(BARN[3] if dj < 0 else BARN[2])
        if abs(di) == 1 and dj == 1:
            return _c(BARN[1])
    return None


def _skin(bone, n, i, j, W, H, top_lit=False, ao_bottom=True):
    b = _barnacle(bone, n, i, j)
    if b:
        return b
    if (i, j) in MOSS_PATCH.get((bone, tuple(n)), ()):
        return _c(MOSS[(i + j) % 2])
    t = _face_base(n)
    if n[1] == 0:
        if j == 0 and top_lit:
            t += 1
        elif j == H - 1 and ao_bottom:
            t -= 1
    return _sk(t)


# ---- face (head front, 16 x 16 texels, row 0 = top): eyes slant down toward the nose (angry),
# a tear streak runs from each outer corner and the lower lids sag (sad). Under the bandana and
# brows the forehead is plain skin. Viewer-left half; the right half mirrors it.
FACE_HALF = ["ssssssss",
             "ssssssss",
             "SSSSSSSS",
             "SSSSSSSS",
             "SSSSSSSS",
             "SSSSSSSS",
             "SSSSSSdd",
             "SdDDDDdS",
             "SDeeDDdS",
             "SDeEeDdS",
             "SdDeeDSS",
             "SwddSSSS",
             "SwSSSSSd",
             "SSwSSSdd",
             "SSwSSSSS",
             "dddddddd"]
FACE_TONE = {"s": 4, "S": 3, "d": 2, "D": 1}


def _head(tag, cube, p, n):
    i, j, W, H = _tl(cube, p, n)
    if tag == "skull":
        if n[2] == -1:
            ch = FACE_HALF[j][i if i < 8 else 15 - i]
            if ch in EYE:
                return _c(EYE[ch]), True
            if ch == "w":
                return _c("#7fdccf")                           # wet tear streak
            return _sk(FACE_TONE[ch])
        if n[1] == -1:
            return _sk(0)
        if n[2] == 1:                                          # back of the head (bald, wet)
            return _sk(1 if j >= H - 2 else 2)
        # sides: lit temple, a darker cheek, the jaw hinge
        if j >= H - 3:
            return _sk(2)
        if j == 8 and 9 <= i <= 11:
            return _sk(2)                                      # cheekbone shadow
        return _sk(3 if i < W - 4 else 2)
    if tag == "nose":
        if n[1] == 1:
            return _sk(4)
        if n[1] == -1:
            return _sk(0)
        if n[2] == -1:
            if j == H - 1:
                return _sk(1 if i in (1, 2) else 2)            # nostrils
            return _sk(4 if j == 0 else 3)
        return _sk(2)
    if tag == "ear":
        if n[1] == 1:
            return _sk(4)
        if n[1] == -1:
            return _sk(0)
        if n[0] != 0:
            return _sk(1 if i == 1 and 1 <= j <= 2 else 3 if j == 0 else 2)   # ear hole
        return _sk(2)
    if tag == "brow":
        if n[1] == 1:
            return _sk(4)
        if n[1] == -1:
            return _sk(0)
        return _sk(2 if j == 0 else 1)
    if tag == "jaw":
        if n[1] == -1:
            return _sk(1)
        if n[1] == 1:
            return _sk(2)
        if n[2] == -1:
            # down-turned mouth: a dark line with corners dropping
            if j == 1 and 3 <= i <= 10:
                return _sk(0)
            if j == 2 and i in (2, 11):
                return _sk(0)
            if j == 0 and i in (6, 7):
                return _sk(2)                                  # shadow under the nose
            if j == H - 1:
                return _sk(2)
            return _sk(3)
        return _sk(2 if j < H - 1 else 1)
    return None


# ---- Breton shirt
def _stripe_navy(y):
    return int(math.floor(y * D)) % 5 < 2


def _shirt(n, y, i, j, W, H, fold_cols=(), lit_cols=()):
    t = 1
    if n[1] == 1:
        t = 2
    elif n[1] == -1:
        t = 0
    elif n[2] == 1:
        t = 0 if _stripe_navy(y) else 1
    if i in fold_cols:
        t = max(0, t - 1)
    elif i in lit_cols:
        t = min(2, t + 1)
    return _c((NAVY if _stripe_navy(y) else CREAM)[t])


def _torso(cube, p, n):
    i, j, W, H = _tl(cube, p, n)
    y = p[1]
    b = _barnacle("body", n, i, j)
    if b:
        return b
    if y < 14 and n[1] != 1:                                   # trouser waist under the belt
        return _c(TROUS[1])
    if n[1] == 1:                                              # shoulders
        return _shirt(n, y, i, j, W, H)
    if n[1] == -1:
        return _c(TROUS[0])
    if n[2] == -1:
        # V neck: skin inside, a navy and a cream trim
        if j <= 5:
            d = abs(i - 7.5) - (5 - j)
            if d < 0:
                return _sk(2 if j == 0 else 3 if j > 2 else 2)
            if d < 1:
                return _c(NAVY[0])
            if d < 2:
                return _c(CREAM[2])
        # a torn hole low on the right belly (viewer left), ragged dark rim, skin inside
        hole = {(3, 14): 2, (4, 14): 1, (3, 15): 2, (4, 15): 2, (5, 15): 1, (4, 16): 2}
        rim = {(2, 14), (3, 13), (4, 13), (5, 14), (6, 15), (5, 16), (4, 17), (3, 16), (2, 15)}
        if (i, j) in hole:
            return _sk(hole[(i, j)])
        if (i, j) in rim:
            return _c(NAVY[0])
        # gathers where the shirt is tucked into the belt
        if j >= H - 6 and i % 3 == 1:
            return _shirt(n, y, i, j, W, H, fold_cols=(i,))
        # two long folds from the belt toward the chest
        folds = (4, 12) if j > 9 else ()
        lits = (5, 13) if j > 9 else ()
        return _shirt(n, y, i, j, W, H, folds, lits)
    if n[2] == 1:
        folds = (7,) if j > 8 else ()
        return _shirt(n, y, i, j, W, H, folds, (8,) if j > 8 else ())
    # sides: lit front edge, darker back edge
    return _shirt(n, y, i, j, W, H, (W - 1,), (0,) if j < 6 else ())


SLEEVE_TEAR = {(1, 0), (2, 0), (5, 0), (6, 0), (2, 1), (5, 1)}      # holes from the bottom edge (i, rows up)


def _limb(bone, tag, cube, p, n):
    i, j, W, H = _tl(cube, p, n)
    if tag == "upper_arm":
        return _skin(bone, n, i, j, W, H)
    if tag == "sleeve":
        if n[1] == 0 and (i % 8, H - 1 - j) in SLEEVE_TEAR:
            return None                                        # torn hem
        if n[1] == -1:
            return _c(NAVY[0])
        return _shirt(n, p[1], i, j, W, H, (W - 1,) if n[0] else (), (0,) if n[0] else ())
    if tag == "forearm":
        if n[1] == -1:                                         # the fist: four fingers
            return _sk(1 if i in (1, 3, 5) and j >= 2 else 2)
        if n[1] == 1:
            return _sk(3)
        b = _barnacle(bone, n, i, j)
        if b:
            return b
        if (i, j) in MOSS_PATCH.get((bone, tuple(n)), ()):
            return _c(MOSS[(i + j) % 2])
        t = _face_base(n)
        if j <= 1:
            t -= 1                                             # shaded under the sleeve / elbow
        if j == H - 4:
            t -= 1                                             # wrist crease
        if j >= H - 3:
            t = t if i not in (2, 4, 6) else t - 1             # finger lines on the hand
        if n[2] == -1 and i == 1 and 3 <= j <= 5:
            t = 5                                              # wet glint
        return _sk(t)
    if tag == "thigh":
        return _trousers(bone, n, i, j, W, H)
    if tag == "shin":
        if n[1] == -1:
            return _sk(0)
        if n[1] == 1:
            return _c(TROUS[1])
        b = _barnacle(bone, n, i, j)
        if b:
            return b
        if (i, j) in MOSS_PATCH.get((bone, tuple(n)), ()):
            return _c(MOSS[(i + j) % 2])
        t = _face_base(n)
        if j >= H - 2:
            t -= 1                                             # the foot sits in its own shade
        if j == H - 3:
            t -= 1                                             # ankle crease
        if n[2] == -1 and i == 1 and 9 <= j <= 10:
            t = 5                                              # wet glint on the shin
        return _sk(t)
    if tag == "cuff":
        if n[1] == 0 and j == H - 1 and (i % 8) in (1, 2, 5):
            return None                                        # ragged torn edge
        if n[1] == 0 and j == H - 2 and (i % 8) == 2:
            return None
        if n[1] == -1:
            return _c(TROUS[0])
        if n[1] == 1:
            return _c(TROUS[2])
        t = 2 if n[2] != 1 else 1
        if j == 0:
            t += 1                                             # fold catching light
        if j == H - 1 or (j == H - 2 and (i % 8) in (1, 5)):
            t -= 1
        return _c(TROUS[t])
    if tag == "toes":
        if n[1] == 1:
            return _sk(4)
        if n[1] == -1:
            return _sk(0)
        if n[2] == -1:
            return _sk(1 if i in (2, 5) else 3 if j == 0 else 2)
        return _sk(2)
    return None


def _trousers(bone, n, i, j, W, H):
    if n[1] == 1:
        return _c(TROUS[2])
    if n[1] == -1:
        return _c(TROUS[0])
    t = 2
    if n[2] == 1:
        t = 1
    if j == 0:
        t -= 1                                                 # shadow under the belt / shirt
    # knee creases: a dark fold with a lit ridge above it
    if n[2] == -1 and j in (H - 3, H - 5) and 1 <= i <= W - 2:
        t = 1
    elif n[2] == -1 and j in (H - 4, H - 6) and 2 <= i <= W - 3:
        t = 3
    if n[0] != 0 and i == W // 2:
        t = 1                                                  # side seam
        if j % 3 == 1:
            t = 3                                              # stitches
    # a navy patch with cream stitches on the left thigh front
    if bone == "leg_left" and n[2] == -1 and 1 <= i <= 5 and 2 <= j <= 6:
        if i in (1, 5) or j in (2, 6):
            return _c(CREAM[1]) if (i + j) % 2 == 0 else _c(NAVY[1])
        return _c(NAVY[2] if j == 3 else NAVY[1])
    return _c(TROUS[t])


# ---- cloth panels and the bandana
def _bandana(tag, cube, p, n):
    i, j, W, H = _tl(cube, p, n)
    if tag == "knot":
        if n[1] == 1:
            return _c(RED[3])
        if n[1] == -1:
            return _c(RED[0])
        if j == H - 1:
            return _c(RED[1])
        return _c(RED[3] if i in (2, 3) and j < 2 else RED[2])
    if n[1] == 1:                                              # crown of the wrap: dot grid
        if i % 4 == 1 and j % 4 == (1 if (i // 4) % 2 == 0 else 3):
            return _c(DOT)
        return _c(RED[3] if j > 1 else RED[4] if j == 0 else RED[3])
    if n[1] == -1:
        return _c(RED[0])
    if j == 0:
        return _c(RED[4])                                      # rolled top edge catches the light
    if j == 1:
        return _c(RED[2])
    if j == H - 1:
        if n[2] != -1 and i % 6 in (2, 3):
            return None                                        # frayed hem (not over the brow)
        return _c(RED[1])
    if i % 4 == (1 if j == 2 else 3):
        return _c(DOT)
    return _c(RED[2] if n[2] != 1 else RED[1])


def _tail(tag, cube, p, n):
    if n[2] == 0:
        return None
    i, j, W, H = _tl(cube, p, n)
    if j >= H - 2 and (i + (H - 1 - j)) % 3 == 0:
        return None                                            # ragged torn ends
    if j == 0:
        return _c(RED[1])
    if j % 4 == 2 and i == (1 if (j // 4) % 2 == 0 else 2):
        return _c(DOT)
    return _c(RED[2] if i < W // 2 or n[2] == 1 else RED[1])


def _collar(cube, p, n):
    i, j, W, H = _tl(cube, p, n)
    if n[2] == -1:
        return _c(NAVY[0])
    if j == H - 1 and i % 5 == 2:
        return None                                            # frayed hem
    if (i in (1, W - 2) and j < H - 1) or (j == H - 3 and 1 <= i <= W - 2):
        return _c(CREAM[2])                                    # the white trim
    return _c(NAVY[2] if j < 2 else NAVY[1])


def _shirt_rag(cube, p, n):
    i, j, W, H = _tl(cube, p, n)
    if n[2] == 0:
        return None
    # torn bottom: a jagged hem, longer on one side
    cut = H - (1 + (i * 3) % 4)
    if j > cut:
        return None
    if n[2] == 1 and cube["origin"][2] < 0 or n[2] == -1 and cube["origin"][2] > 0:
        return _c((NAVY if _stripe_navy(p[1]) else CREAM)[0])  # the inner side, in shadow
    t = 1 if i not in (1,) else 0
    if j == 0:
        t = 0
    return _c((NAVY if _stripe_navy(p[1]) else CREAM)[t])


def _rag_leg(cube, p, n):
    i, j, W, H = _tl(cube, p, n)
    if n[2] == 0:
        return None
    if j >= H - 2 and (i * 2 + (H - 1 - j)) % 3 != 1:
        return None                                            # frayed threads
    if j >= 3 and i == 3 and j < H - 2:
        return None                                            # torn slit
    if n[2] == 1:
        return _c(TROUS[0])
    return _c(TROUS[3] if j == 0 else TROUS[1] if i == 0 else TROUS[2])


# ---- rope
def _rope(tag, cube, p, n):
    i, j, W, H = _tl(cube, p, n)
    if n[1] == 1:
        return _c(ROPE[3] if (i + j) % 4 < 2 else ROPE[2])
    if n[1] == -1:
        return _c(ROPE[0])
    if tag == "rope_end" and j >= H - 2:
        return _c(ROPE[3] if (i + j) % 2 else ROPE[2])        # frayed pale end
    strand = (i + j) % 4 < 2                                   # strands twist diagonally
    if j == 0:
        return _c(ROPE[3] if strand else ROPE[2])
    if j == H - 1:
        return _c(ROPE[1] if strand else ROPE[0])
    return _c(ROPE[2] if strand else ROPE[1])


# ---- corals
def _branch(tag, cube, p, n):
    """Branching coral: lit tops, dark undersides, rows of polyps (a pale bump over a shadow
    pixel), pale growing tips."""
    i, j, W, H = _tl(cube, p, n)
    tip = tag == "coral_tip"
    if n[1] == 1:
        return _c(PINK[4] if tip else PINK[3])
    if n[1] == -1:
        return _c(PINK[0])
    if tip:
        return _c(PINK[4] if j < H - 1 else PINK[3])
    polyp = j % 4 == 1 and (i + (j // 4)) % 3 == 1
    under = j % 4 == 2 and (i + (j // 4)) % 3 == 1
    if polyp:
        return _c(PINK[4])
    if under:
        return _c(PINK[1])
    if j == H - 1:
        return _c(PINK[1])
    return _c(PINK[2] if n[2] != 1 else PINK[1])


def _tube(cube, p, n):
    """Tube coral: a dark open mouth on top with a pale rim, ringed sides, dark foot."""
    i, j, W, H = _tl(cube, p, n)
    if n[1] == 1:
        return _c(TUBE[4] if i in (0, W - 1) or j in (0, H - 1) else TUBE[0])
    if n[1] == -1:
        return _c(TUBE[0])
    if j == 0:
        return _c(TUBE[4])
    if j == 1:
        return _c(TUBE[3])
    if j == H - 1:
        return _c(TUBE[1])
    if j % 3 == 0:
        return _c(TUBE[1])                                     # growth rings
    return _c(TUBE[2] if n[2] != 1 else TUBE[1])


FAN_OUTLINE = ["...oooooooo...",
               ".oooxxxxxxooo.",
               "ooxxxxxxxxxxoo",
               "oxxxxxxxxxxxxo",
               ".xxxxxxxxxxxx.",
               ".xxxxxxxxxxxx.",
               "..xxxxxxxxxx..",
               "..xxxxxxxxxx..",
               "...xxxxxxxx...",
               "....xxxxxx....",
               ".....xxxx.....",
               "......xx......"]
FAN_HOLES = {(4, 3), (9, 3), (2, 5), (11, 5), (4, 7), (9, 7)}


def _fan_cell(i, j, W, H):
    """Horn-coral fan (14 x 12 texels): five ribs radiating from the foot, pale growing rim,
    a few lace holes between the ribs."""
    ch = FAN_OUTLINE[j][i]
    if ch == "." or (i, j) in FAN_HOLES:
        return None
    dx, dy = i - 6.5, 11.5 - j
    r = math.hypot(dx, dy)
    if r < 2.0:
        return "base"
    ang = math.degrees(math.atan2(dx, dy))
    if min(abs(ang - a) for a in (-52, -26, 0, 26, 52)) * math.pi / 180 * r < 0.62:
        return "rib"
    return "rim" if ch == "o" else "arc"


def _fan(tag, cube, p, n):
    i, j, W, H = _tl(cube, p, n)
    if tag == "fan_foot":
        if n[1] == 1:
            return _c(HORN[2] if (i + j) % 3 else HORN[1])
        return _c(HORN[0] if n[1] == -1 else HORN[1])
    if n[2] == 0:
        return None
    col = i if n[2] == -1 else W - 1 - i                       # same picture on both sides
    cell = _fan_cell(col, j, W, H)
    if cell is None:
        return None
    return _c({"base": HORN[1], "rib": HORN[2], "arc": HORN[3], "rim": HORN[4]}[cell])


def _brain(tag, cube, p, n):
    """Brain coral: meandering grooves (a smooth wave field, not noise), lit top."""
    i, j, W, H = _tl(cube, p, n)
    if n[1] == -1:
        return _c(BRAIN[0])
    groove = math.sin(i * 1.25 + 1.7 * math.sin(j * 0.95 + (2 if n[0] else 0))) > 0.62
    if n[1] == 1:
        return _c(BRAIN[1] if groove else BRAIN[3])
    if groove:
        return _c(BRAIN[1])
    return _c(BRAIN[3] if j == 0 else BRAIN[2])


STARFISH = ["....XX....",
            "....XX....",
            "...XXXX...",
            "XXXXXXXXXX",
            ".XXXXXXXX.",
            "..XXXXXX..",
            "..XXXXXX..",
            ".XXX..XXX.",
            ".XX....XX.",
            "XX......XX"]
STAR_DOTS = {(4, 1), (5, 2), (1, 3), (8, 3), (2, 7), (7, 7), (1, 8), (8, 8), (4, 4), (5, 5)}


def _star(cube, p, n):
    if n[2] == 0:
        return None
    i, j, W, H = _tl(cube, p, n)
    col = i if n[2] == -1 else W - 1 - i
    if STARFISH[j][col] != "X":
        return None
    if n[2] == 1:
        return _c(STAR[0])
    edge = any(not (0 <= j + dj < H and 0 <= col + di < W) or STARFISH[j + dj][col + di] != "X"
               for di, dj in ((0, 1), (1, 0), (-1, 0)))
    if (col, j) in STAR_DOTS:
        return _c(STAR[4])                                     # tubercles
    if edge:
        return _c(STAR[1])
    if 3 <= col <= 6 and 3 <= j <= 6:
        return _c(STAR[3])                                     # raised central disc
    return _c(STAR[2])


KELP_SHAPE = ["..X...",
              "..XX..",
              ".XXXX.",
              "XX.X..",
              "...XX.",
              "..XXXX",
              "..X.oX",
              ".XX...",
              "XXX...",
              "Xo.X..",
              "...XX.",
              "...XXX",
              "..X..X",
              ".XX...",
              ".X....",
              "..X..."]
KELP_STEM = {(2, 0), (2, 1), (3, 1), (3, 2), (3, 3), (3, 4), (3, 5), (2, 6), (2, 7), (2, 8),
             (3, 9), (3, 10), (3, 11), (2, 12), (2, 13), (1, 14), (2, 15)}


def _kelp(cube, p, n):
    if n[2] == 0:
        return None
    i, j, W, H = _tl(cube, p, n)
    col = i if n[2] == -1 else W - 1 - i
    ch = KELP_SHAPE[j][col]
    if ch == ".":
        return None
    if ch == "o":
        return _c(KELP[4])                                     # gas bladder
    if (col, j) in KELP_STEM:
        return _c(KELP[1])
    return _c(KELP[3] if j % 4 < 2 else KELP[2])


def _paint(bone, cube, p, n):
    tag = TAGS.get(_key(bone, (cube["origin"], cube["size"])))
    if tag in ("skull", "nose", "brow", "jaw", "ear"):
        return _head(tag, cube, p, n)
    if tag == "torso":
        return _torso(cube, p, n)
    if tag in ("upper_arm", "sleeve", "forearm", "thigh", "shin", "cuff", "toes"):
        return _limb(bone, tag, cube, p, n)
    if tag in ("wrap", "knot"):
        return _bandana(tag, cube, p, n)
    if tag in ("tail_long", "tail_short"):
        return _tail(tag, cube, p, n)
    if tag == "collar":
        return _collar(cube, p, n)
    if tag == "shirt_rag":
        return _shirt_rag(cube, p, n)
    if tag == "rag_leg":
        return _rag_leg(cube, p, n)
    if tag in ("rope", "rope_knot", "rope_end"):
        return _rope(tag, cube, p, n)
    if tag in ("coral_stem", "coral_branch", "coral_tip"):
        return _branch(tag, cube, p, n)
    if tag == "tube":
        return _tube(cube, p, n)
    if tag in ("fan", "fan_foot"):
        return _fan(tag, cube, p, n)
    if tag in ("brain", "brain_top"):
        return _brain(tag, cube, p, n)
    if tag == "starfish":
        return _star(cube, p, n)
    if tag == "kelp":
        return _kelp(cube, p, n)
    raise KeyError(f"untagged cube on {bone}: {cube['origin']} {cube['size']}")


def _material(painter, cube, name):
    if not TAGS:
        bones()
    for tx, ty, point, normal in _texels(cube):
        out = _paint(name, cube, point, normal)
        colour, glow = out if isinstance(out, tuple) and len(out) == 2 and not isinstance(out[0], int) else (out, False)
        if colour is None:
            continue
        painter.img.putpixel((tx, ty), colour)
        if glow:
            painter.glow.putpixel((tx, ty), colour)


SPEC = {
    "name": "Coral Drowned", "name_de": "Korallen-Ertrunkener", "faction": "Living",
    "summary": "Ein versunkener Matrose des tiefen Riffs, den das Meer sich geholt hat: rotes Seemannstuch, gestreiftes Hemd mit Matrosenkragen, zerrissene Hose und Seilgürtel, aus dem Kopf wächst eine verzweigte Korallenkrone, auf der Schulter ein Hornkorallenfächer, am Rücken eine Hirnkoralle, auf der Brust klebt ein Seestern, vom Arm tropft Seetang. Langsamer, unerbittlicher Wächter des Riffs mit traurig-wütendem Blick; ruft mit erhobenem Dreizack das Meer.",
    "abilities": ["Wasserbändigen: drei Wassergeschosse im Fächer", "Korallenwelle (Surge): hebt den Dreizack und ruft das Meer", "Dreizackstoss mit kräftigem Ausfallschritt", "Leuchtende Augen unter Wasser"],
    "sounds": ["coral_drowned/ambient", "coral_drowned/hurt", "coral_drowned/death", "coral_drowned/surge"],
    "triggers": ["surge", "bend"],
    "density": D, "post_geo": post_geo, "bones": bones, "clips": clips, "scale": 1.0, "bounds": (2, 3),
    "materials": [("*", _material)],
}
