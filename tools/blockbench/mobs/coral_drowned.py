"""Coral Drowned: a sunken sailor of the deep reef, claimed by the ocean (VANILLA-PLUS + personality).

A slow, relentless guardian of the reef and its treasures - half man, half reef.
Hitbox 1.40 x 1.95. Melee (trident or fist), a forward coral surge wave and a water-bending bend.
Model (faces -Z, model left = +X): the exact vanilla drowned (DrownedModel / HumanoidModel 1.20.1):
8x8x8 head, 8x12x4 body, 4x12x4 arms and legs with the vanilla pivots, and its outer layer as the
same six boxes inflated by 0.25. The legs sit at x +-2 instead of vanilla's +-1.9 so their front
faces do not z-fight. Story, in a few chunky groups:
* the sailor: a faded red sailor's bandana wrapped round the head (knot and two torn tails at the
  back that float like underwater), a striped Breton shirt (the vanilla torn shirt recoloured) and
  a frayed rope belt with a knot and a hanging end on the left hip;
* the reef growing ON him: a coral crown (the tall pink branch coral plus two blue tube corals)
  bursting through the bandana, the yellow horn-coral fan on the right shoulder, a pink brain coral
  on the upper back and an orange starfish stuck to the chest;
* a kelp strand dripping from the left forearm;
* the face: glowing cyan eyes under a heavy V-shaped scowl (angry), a down-turned mouth and two
  water streaks running from the eyes (sad).
The right arm keeps a hand bone ``hand_right`` (no cube, pivot 12 px below the shoulder pivot,
never rotated) where the held trident is drawn (HeldItemAnchor.fist). Like the vanilla drowned
both arms reach forward; the right arm rests a little lower (-72) so the trident stands upright.
The trident's shaft is perpendicular to the arm: arm world angle about +8 = shaft level.

Texture: vanilla texel density 1 everywhere. Skin, trousers and seaweed are sampled 1:1 from
drowned.png and drowned_outer_layer.png (Modelle/References/vanilla_1.20.1); the shirt keeps the
vanilla tears and shading but is painted navy / off-white striped; the face is hand-placed. Coral,
cloth, rope, starfish and kelp are painted Mojang-style with 3-5 flat tones (lit tops, dark
undersides, a few feature pixels).

Clips: idle (waterlogged underwater sway: the body rocks slowly, the arms drift as if floating,
bandana tails and kelp wave with lag), walk (heavy shamble: forward lean, side lurch onto each
stance leg, a heavy drop on each footfall, trailing cloth/kelp), attack (draw back with the
trident level, then a powerful lunge-thrust with a step and follow-through), surge (raises the
trident to the sky and calls the sea, trembling, then slams it forward when the wave is released at
22 ticks), bend (arms sweep down, then push the water forward), hurt, death (tips over sideways).
"""
from __future__ import annotations

from surface import VanillaModel, VanillaPart, hexc as _c, texels as _texels
from umr_mob import Bone, box, clip, cycle, kf, to_geo_hd, wave

# ------------------------------------------------------------------------------------------ model
ARM_LEFT_REST = (-80, 0, 0)      # vanilla zombie reach (-PI / 2.25)
ARM_RIGHT_REST = (-72, 0, 0)     # a little lower: the trident in the fist stands upright
KELP_REST = (80, 0, 0)           # undoes the arm reach so the kelp hangs straight down
O = 0.25                         # vanilla outer layer (DrownedOuterLayer: CubeDeformation 0.25)


def _limb(x0: float, y0: float) -> list:
    return [box(x0, y0, -2, 4, 12, 4), box(x0, y0, -2, 4, 12, 4, inflate=O)]


def bones() -> list[Bone]:
    return [
        Bone("root", None, (0, 0, 0)),
        Bone("body", "root", (0, 12, 0), cubes=[box(-4, 12, -2, 8, 12, 4), box(-4, 12, -2, 8, 12, 4, inflate=O)]),
        Bone("head", "body", (0, 24, 0), cubes=[box(-4, 24, -4, 8, 8, 8), box(-4, 24, -4, 8, 8, 8, inflate=O)]),
        Bone("arm_left", "body", (5, 22, 0), rotation=ARM_LEFT_REST, cubes=_limb(4, 12)),
        Bone("arm_right", "body", (-5, 22, 0), rotation=ARM_RIGHT_REST, cubes=_limb(-8, 12)),
        # held-item anchor: vanilla grip, 12 px below the shoulder pivot; never rotated
        Bone("hand_right", "arm_right", (-5, 10, 0)),
        Bone("leg_left", "root", (2, 12, 0), cubes=_limb(0, 0)),
        Bone("leg_right", "root", (-2, 12, 0), cubes=_limb(-4, 0)),
        # sailor's bandana: a wrap over the crown and brow, a knot at the back, two torn tails
        Bone("bandana", "head", (0, 30, 0), cubes=[
            box(-4, 30, -4, 8, 2, 8, inflate=0.5),   # wrap (covers the top of the head)
            box(-1.5, 28.5, 4.5, 3, 2, 1)]),         # knot
        Bone("bandana_tail", "bandana", (0, 29.5, 5.2), rotation=(8, 0, 0), cubes=[
            box(-2.5, 24.5, 5.1, 2, 5, 0),           # longer tail
            box(0.5, 25.5, 5.5, 2, 4, 0)]),          # shorter tail
        # coral crown: the tall pink branch coral (left) ...
        Bone("coral_head", "head", (2, 32, 0), rotation=(-6, 0, 8), cubes=[
            box(1, 32, -1, 2, 5, 2),                 # stem
            box(3, 34, -1, 2, 2, 2),                 # outer fork
            box(4, 36, -1, 2, 3, 2),                 # outer tip
            box(-1, 35, -1, 2, 2, 2)]),              # inner fork
        Bone("coral_head_tip", "coral_head", (0, 37, 0), cubes=[box(-2, 37, -1, 2, 2, 2)]),
        # ... and two blue tube corals (right, front and back)
        Bone("coral_tube", "head", (-2, 32, 0), rotation=(4, 0, -8), cubes=[
            box(-3, 32, -3, 2, 4, 2),
            box(-3.5, 32, 0.5, 2, 3, 2)]),
        # yellow horn-coral fan on the right shoulder: crusted foot and one flat fan
        Bone("coral_fan", "body", (-4, 24, 2), rotation=(-12, -18, -20), cubes=[
            box(-5, 24, 1, 3, 1, 2),                 # foot crust on the shoulder
            box(-10, 25, 2, 7, 6, 0)]),              # fan
        # pink brain coral lump on the upper back
        Bone("brain_coral", "body", (1, 19, 2), cubes=[
            box(-2, 17, 2, 5, 4, 2), box(-1, 21, 2, 3, 1, 1)]),
        # an orange starfish stuck to the chest (model left), a little askew
        Bone("starfish", "body", (1, 17.5, -2.75), rotation=(0, 0, 14), cubes=[box(-1.5, 15, -3.25, 5, 5, 1)]),
        # frayed rope belt round the hips, knot on the left hip and a hanging end
        Bone("belt", "body", (0, 13, 0), cubes=[
            box(-4, 12, -2, 8, 2, 4, inflate=0.6),
            box(4.5, 11.5, -1, 1, 2, 2)]),
        Bone("rope_end", "belt", (5, 11.5, 0), cubes=[box(4.6, 7.5, -0.5, 1, 4, 1)]),
        # a kelp strand dripping from the left forearm (hangs straight down at rest)
        Bone("kelp", "arm_left", (6, 13, 2.3), rotation=KELP_REST, cubes=[box(4.5, 5, 2.3, 3, 8, 0)]),
    ]


def post_geo(geo: dict) -> None:
    """Vanilla texel density everywhere (1 texel per model pixel), per-face UVs."""
    hd = to_geo_hd(bones(), "geometry.coral_drowned", 1, bounds=(2, 3), sizes=(64, 128, 256))
    geo.clear()
    geo.update(hd)


# ------------------------------------------------------------------------------------------ clips
def clips() -> dict:
    # ---- idle: waterlogged, as if still under water. The body rocks slowly side to side, the
    # head lags behind and looks round, the reaching arms drift like floating, the whole body bobs
    # up a little (buoyancy); bandana tails, kelp, rope and corals wave with growing lag.
    P = 4.0
    idle = {
        "root": {"position": cycle(P, 8, lambda ph: [0, 0.25 + 0.25 * wave(2 * ph, 0.25), 0])},
        "body": {"rotation": cycle(P, 8, lambda ph: [1.5 * wave(ph, 0.1), 2 * wave(ph, 0.6), 3 * wave(ph)])},
        "head": {"rotation": cycle(P, 8, lambda ph: [2 * wave(ph, 0.35), 12 * wave(ph, 0.1), -2.5 * wave(ph, 0.15)])},
        "arm_left": {"rotation": cycle(P, 8, lambda ph: [5 * wave(ph, 0.2), 2 * wave(ph, 0.4), -3 * wave(ph, 0.1) - 2])},
        "arm_right": {"rotation": cycle(P, 8, lambda ph: [3 * wave(ph, 0.45), 0, 2 * wave(ph, 0.15) + 1.5])},
        "leg_left": {"rotation": cycle(P, 8, lambda ph: [0, 0, -1.5 * wave(ph)])},
        "leg_right": {"rotation": cycle(P, 8, lambda ph: [0, 0, -1.5 * wave(ph)])},
        "bandana_tail": {"rotation": cycle(P, 8, lambda ph: [4 + 6 * wave(ph), 4 * wave(ph, 0.2), 7 * wave(ph, 0.6)])},
        "kelp": {"rotation": cycle(P, 8, lambda ph: [6 * wave(ph, 0.5), 0, 9 * wave(ph, 0.7)])},
        "rope_end": {"rotation": cycle(P, 8, lambda ph: [4 * wave(ph, 0.5), 0, -3 * wave(ph, 0.3)])},
        "starfish": {"rotation": cycle(P, 8, lambda ph: [0, 0, 4 * wave(ph, 0.25)])},
        "coral_head": {"rotation": cycle(P, 8, lambda ph: [2 * wave(ph, 0.2), 0, 3 * wave(ph, 0.45)])},
        "coral_head_tip": {"rotation": cycle(P, 8, lambda ph: [0, 0, 5 * wave(ph, 0.6)])},
        "coral_tube": {"rotation": cycle(P, 8, lambda ph: [2 * wave(ph, 0.3), 0, -2 * wave(ph, 0.55)])},
        "coral_fan": {"rotation": cycle(P, 8, lambda ph: [4 * wave(ph, 0.15), 0, 3 * wave(ph, 0.4)])},
    }

    # ---- walk: a heavy waterlogged shamble. Vanilla zombie leg swing, but the body leans forward
    # and lurches onto each stance leg, the whole mob drops heavily on every footfall, the head
    # keeps its glare on the target, the arms drag a beat behind and cloth/kelp trail.
    T = 1.3
    walk = {
        "leg_left": {"rotation": cycle(T, 12, lambda ph: [30 * wave(ph, 0.25), 0, -1.5])},
        "leg_right": {"rotation": cycle(T, 12, lambda ph: [-30 * wave(ph, 0.25), 0, 1.5])},
        "root": {"position": cycle(T, 12, lambda ph: [0, 0.2 - 0.8 * abs(wave(ph, 0.25)), 0])},
        "body": {"rotation": cycle(T, 12, lambda ph: [6 + 1.5 * wave(2 * ph, 0.1), 4 * wave(ph, 0.25), 4 * wave(ph)])},
        "head": {"rotation": cycle(T, 12, lambda ph: [-5 + 2 * wave(2 * ph, 0.2), -3 * wave(ph, 0.3), -3 * wave(ph, 0.1)])},
        "arm_left": {"rotation": cycle(T, 12, lambda ph: [-4 + 5 * wave(2 * ph, 0.15), 0, -2 - 2 * wave(ph, 0.1)])},
        "arm_right": {"rotation": cycle(T, 12, lambda ph: [-4 + 3 * wave(2 * ph, 0.35), 0, 2 + 2 * wave(ph, 0.1)])},
        "bandana_tail": {"rotation": cycle(T, 12, lambda ph: [16 + 6 * wave(2 * ph, 0.4), 0, 8 * wave(ph, 0.35)])},
        "kelp": {"rotation": cycle(T, 12, lambda ph: [8 * wave(2 * ph, 0.45), 0, 10 * wave(ph, 0.4)])},
        "rope_end": {"rotation": cycle(T, 12, lambda ph: [8 * wave(ph, 0.5), 0, -3 * wave(2 * ph, 0.3)])},
        "coral_head": {"rotation": cycle(T, 12, lambda ph: [3 * wave(2 * ph, 0.1), 0, 3 * wave(ph, 0.3)])},
        "coral_head_tip": {"rotation": cycle(T, 12, lambda ph: [0, 0, 5 * wave(ph, 0.45)])},
        "coral_tube": {"rotation": cycle(T, 12, lambda ph: [2 * wave(2 * ph, 0.2), 0, -2 * wave(ph, 0.4)])},
        "coral_fan": {"rotation": cycle(T, 12, lambda ph: [5 * wave(2 * ph, 0.2), 0, 3 * wave(ph, 0.35)])},
    }

    # ---- attack: trident lunge. Anticipation: the right shoulder winds back, the arm drops and
    # draws the trident back with the prongs a little up, weight on the back foot. Thrust: body
    # pitches forward, a big step of the left foot, the root lunges 3.5 px and the arm drives the
    # trident level (arm world angle about +8). Overshoot, then a slow heavy recovery.
    # Rotations are offsets from the rest pose (right arm rest -72).
    A = 0.75
    t1, t2, t3 = 0.26, 0.36, 0.46
    def k(a, b, c):
        return {"rotation": kf({0: [0, 0, 0], t1: a, t2: b, t3: c, A: [0, 0, 0]})}
    swipe = {
        "arm_right": k([92, 0, 6], [64, 0, -2], [68, 0, 0]),      # absolute +20 -> -8 (+14 body = level)
        "arm_left": k([16, 0, -10], [-8, 0, 4], [-6, 0, 2]),
        "body": k([-6, -18, 0], [14, 14, 0], [12, 10, 0]),
        "head": k([6, 15, 0], [-12, -12, 0], [-10, -8, 0]),
        "leg_left": k([8, 0, 0], [-28, 0, 0], [-24, 0, 0]),
        "leg_right": k([-6, 0, 0], [16, 0, 0], [14, 0, 0]),
        "bandana_tail": k([-8, 0, 4], [26, 0, -6], [18, 0, 0]),
        "kelp": k([-10, 0, 0], [20, 0, 6], [12, 0, 0]),
        "rope_end": k([-6, 0, 0], [16, 0, 0], [10, 0, 0]),
        "coral_fan": k([-6, 0, 4], [10, 0, -4], [6, 0, 0]),
        "coral_head": k([-4, 0, 0], [8, 0, 0], [5, 0, 0]),
        "coral_tube": k([-3, 0, 0], [6, 0, 0], [4, 0, 0]),
    }
    swipe["root"] = {"position": kf({0: [0, 0, 0], t1: [0, 0, 1.2], t2: [0, -1.0, -3.5], t3: [0, -0.9, -3.2], A: [0, 0, 0]})}

    # ---- surge: raises the trident to the sky and calls the sea. Rise (0-0.32), the call held
    # with a tremble (0.32-0.9), a last draw back (0.98), then the trident is slammed forward
    # and down as the wave is released (Java: 22 ticks = 1.1 s), follow-through and settle.
    S = 1.45
    def tremble(base, amp, keys=(0.32, 0.45, 0.58, 0.71, 0.84)):
        return {t: [base[0] + (amp if n % 2 else -amp), base[1], base[2] + (amp * 0.6 if n % 2 else 0)] for n, t in enumerate(keys)}
    surge = {
        "arm_right": {"rotation": kf({0: [0, 0, 0], **tremble([-36, 0, 8], 2), 0.98: [-46, 0, 10], 1.1: [34, 0, 0], 1.2: [38, 0, 0], S: [0, 0, 0]})},
        "arm_left": {"rotation": kf({0: [0, 0, 0], **tremble([-62, 0, -24], 3), 0.98: [-70, 0, -26], 1.1: [42, 0, -6], 1.2: [46, 0, -4], S: [0, 0, 0]})},
        "body": {"rotation": kf({0: [0, 0, 0], 0.32: [-8, 0, 0], 0.58: [-9, 0, 2], 0.84: [-8, 0, -2], 0.98: [-12, 0, 0], 1.1: [18, 0, 0], 1.2: [16, 0, 0], S: [0, 0, 0]})},
        "head": {"rotation": kf({0: [0, 0, 0], 0.32: [-14, 0, 0], 0.84: [-16, 0, 0], 0.98: [-10, 0, 0], 1.1: [4, 0, 0], S: [0, 0, 0]})},
        "leg_left": {"rotation": kf({0: [0, 0, 0], 0.32: [4, 0, -4], 0.98: [6, 0, -4], 1.1: [-24, 0, 0], 1.2: [-22, 0, 0], S: [0, 0, 0]})},
        "leg_right": {"rotation": kf({0: [0, 0, 0], 0.32: [-4, 0, 4], 0.98: [-6, 0, 4], 1.1: [16, 0, 0], 1.2: [14, 0, 0], S: [0, 0, 0]})},
        "root": {"position": kf({0: [0, 0, 0], 0.32: [0, 0.8, 0.5], 0.84: [0, 1.0, 0.5], 0.98: [0, 0.6, 1.0], 1.1: [0, -1.0, -2.5], 1.2: [0, -0.9, -2.3], S: [0, 0, 0]})},
        "bandana_tail": {"rotation": kf({0: [0, 0, 0], 0.32: [-22, 0, 8], 0.58: [-30, 0, -8], 0.84: [-24, 0, 8], 1.1: [30, 0, 0], 1.25: [10, 0, 0], S: [0, 0, 0]})},
        "kelp": {"rotation": kf({0: [0, 0, 0], 0.32: [-20, 0, 10], 0.58: [-26, 0, -10], 0.84: [-20, 0, 10], 1.1: [24, 0, 0], 1.25: [8, 0, 0], S: [0, 0, 0]})},
        "rope_end": {"rotation": kf({0: [0, 0, 0], 0.45: [-10, 0, 6], 0.84: [-8, 0, -6], 1.1: [16, 0, 0], S: [0, 0, 0]})},
        "coral_fan": {"rotation": kf({0: [0, 0, 0], 0.32: [10, 0, 4], 0.98: [8, 0, 4], 1.1: [-12, 0, -4], 1.25: [4, 0, 0], S: [0, 0, 0]})},
        "coral_head": {"rotation": kf({0: [0, 0, 0], 0.32: [8, 0, 0], 0.98: [6, 0, 0], 1.1: [-10, 0, 0], 1.25: [3, 0, 0], S: [0, 0, 0]})},
        "coral_head_tip": {"rotation": kf({0: [0, 0, 0], 0.45: [0, 0, 8], 0.71: [0, 0, -6], 1.1: [0, 0, -8], S: [0, 0, 0]})},
        "coral_tube": {"rotation": kf({0: [0, 0, 0], 0.32: [6, 0, 0], 1.1: [-8, 0, 0], 1.25: [2, 0, 0], S: [0, 0, 0]})},
        "starfish": {"rotation": kf({0: [0, 0, 0], 0.45: [0, 0, 8], 0.71: [0, 0, -6], 1.1: [0, 0, 4], S: [0, 0, 0]})},
    }

    # ---- bend: arms sweep down and out, then push the water forward in a fan
    bend = {
        "arm_left": {"rotation": kf({0: [0, 0, 0], 0.25: [70, 0, -24], 0.42: [-6, 0, -16], 0.55: [-4, 0, -12], 0.8: [0, 0, 0]})},
        "arm_right": {"rotation": kf({0: [0, 0, 0], 0.25: [62, 0, 24], 0.42: [-4, 0, 16], 0.55: [-2, 0, 12], 0.8: [0, 0, 0]})},
        "body": {"rotation": kf({0: [0, 0, 0], 0.25: [-8, 0, 0], 0.42: [10, 0, 0], 0.8: [0, 0, 0]})},
        "head": {"rotation": kf({0: [0, 0, 0], 0.25: [-6, 0, 0], 0.42: [4, 0, 0], 0.8: [0, 0, 0]})},
        "leg_left": {"rotation": kf({0: [0, 0, 0], 0.25: [-8, 0, -6], 0.42: [-10, 0, -6], 0.8: [0, 0, 0]})},
        "leg_right": {"rotation": kf({0: [0, 0, 0], 0.25: [6, 0, 6], 0.42: [8, 0, 6], 0.8: [0, 0, 0]})},
        "root": {"position": kf({0: [0, 0, 0], 0.25: [0, -0.6, 0], 0.42: [0, -0.6, -0.8], 0.8: [0, 0, 0]})},
        "bandana_tail": {"rotation": kf({0: [0, 0, 0], 0.25: [-10, 0, 0], 0.45: [18, 0, 0], 0.8: [0, 0, 0]})},
        "kelp": {"rotation": kf({0: [0, 0, 0], 0.25: [-14, 0, 0], 0.45: [14, 0, 0], 0.8: [0, 0, 0]})},
        "coral_fan": {"rotation": kf({0: [0, 0, 0], 0.3: [8, 0, 0], 0.5: [-8, 0, 0], 0.8: [0, 0, 0]})},
    }

    # ---- hurt: a jolt back, the loose cloth and kelp flick
    hurt = {
        "body": {"rotation": kf({0: [0, 0, 0], 0.08: [-8, 6, 0], 0.18: [3, -3, 0], 0.3: [0, 0, 0]})},
        "head": {"rotation": kf({0: [0, 0, 0], 0.08: [-10, 4, 0], 0.3: [0, 0, 0]})},
        "arm_left": {"rotation": kf({0: [0, 0, 0], 0.08: [-12, 0, -4], 0.3: [0, 0, 0]})},
        "arm_right": {"rotation": kf({0: [0, 0, 0], 0.08: [-8, 0, 4], 0.3: [0, 0, 0]})},
        "root": {"position": kf({0: [0, 0, 0], 0.1: [0, 0, 0.8], 0.3: [0, 0, 0]})},
        "bandana_tail": {"rotation": kf({0: [0, 0, 0], 0.1: [-14, 0, 6], 0.2: [8, 0, -4], 0.3: [0, 0, 0]})},
        "kelp": {"rotation": kf({0: [0, 0, 0], 0.1: [12, 0, 6], 0.2: [-6, 0, 0], 0.3: [0, 0, 0]})},
        "coral_fan": {"rotation": kf({0: [0, 0, 0], 0.1: [8, 0, 0], 0.2: [-4, 0, 0], 0.3: [0, 0, 0]})},
    }

    # ---- death: like a vanilla mob it tips over sideways (vanilla 90 degrees over 20 ticks), the
    # arms sag toward the ground
    D = 1.0
    death = {
        "root": {"rotation": kf({0: [0, 0, 0], 0.15: [0, 0, 20], 0.35: [0, 0, 62], 0.55: [0, 0, 94], 0.68: [0, 0, 88], D: [0, 0, 90]}),
                 "position": kf({0: [0, 0, 0], 0.35: [0, 1, 0], 0.55: [0, 2, 0], D: [0, 2, 0]})},
        "arm_left": {"rotation": kf({0: [0, 0, 0], 0.4: [20, 0, 0], 0.7: [44, 0, 6], D: [42, 0, 6]})},
        "arm_right": {"rotation": kf({0: [0, 0, 0], 0.4: [16, 0, 0], 0.7: [36, 0, 0], D: [34, 0, 0]})},
        "head": {"rotation": kf({0: [0, 0, 0], 0.4: [10, 0, 0], 0.7: [6, 0, -10], D: [6, 0, -8]})},
        "leg_left": {"rotation": kf({0: [0, 0, 0], 0.4: [-10, 0, 0], D: [-6, 0, 0]})},
        "leg_right": {"rotation": kf({0: [0, 0, 0], 0.4: [8, 0, 0], D: [4, 0, 0]})},
        "bandana_tail": {"rotation": kf({0: [0, 0, 0], 0.4: [-10, 0, -10], 0.7: [0, 0, 30], D: [0, 0, 26]})},
        "kelp": {"rotation": kf({0: [0, 0, 0], 0.4: [-10, 0, 0], 0.7: [0, 0, 24], D: [0, 0, 20]})},
        "coral_fan": {"rotation": kf({0: [0, 0, 0], 0.6: [0, 0, 14], 0.75: [0, 0, 8], D: [0, 0, 10]})},
    }

    return {"idle": clip(P, idle, loop=True), "walk": clip(T, walk, loop=True), "attack": clip(A, swipe),
            "surge": clip(S, surge), "bend": clip(0.8, bend), "hurt": clip(0.3, hurt),
            "death": clip(D, death, loop="hold_on_last_frame")}


# ---------------------------------------------------------------------------------------- texture
# vanilla parts exactly as in DrownedModel.createBodyLayer (texOffs, addBox, pivot)
_PARTS = [("head", (0, 0), (-4, -8, -4, 8, 8, 8), (0, 0, 0)),
          ("body", (16, 16), (-4, 0, -2, 8, 12, 4), (0, 0, 0)),
          ("arm_right", (40, 16), (-3, -2, -2, 4, 12, 4), (-5, 2, 0)),
          ("arm_left", (32, 48), (-1, -2, -2, 4, 12, 4), (5, 2, 0)),
          ("leg_right", (0, 16), (-2, 0, -2, 4, 12, 4), (-2, 12, 0)),
          ("leg_left", (16, 48), (-2, 0, -2, 4, 12, 4), (2, 12, 0))]
BASE = VanillaModel("drowned.png", [VanillaPart(n, uv, b, pv) for n, uv, b, pv in _PARTS])
OUTER = VanillaModel("drowned_outer_layer.png", [VanillaPart(n, uv, b, pv) for n, uv, b, pv in _PARTS])

BARN = ["#3a3a33", "#76705f", "#a9a28c", "#d6d0b8"]   # opening, shadow, flank, lit crown
PINK = ["#5e1a3e", "#a8387e", "#e472ae", "#f8a2cc", "#ffd4ea"]       # branching coral
BRAIN = ["#6e2448", "#b84f84", "#e98cb6", "#f9b6d4"]                 # vanilla brain coral
HORN = ["#6b5c12", "#a89322", "#d8c43a", "#f2e463", "#fff7a6"]       # vanilla horn coral fan
TUBE = ["#16205e", "#2a3fa8", "#3f5fd8", "#7d9af2"]                  # vanilla tube coral
NAVY = ["#1d2840", "#2a3a5a", "#3a4f78"]                             # Breton stripes (dark)
CREAM = ["#7f8a80", "#a9b0a0", "#cfd2bd"]                            # Breton stripes (faded white)
RED = ["#4e1619", "#7a2427", "#9e3532", "#c2584a", "#d9cdb4"]        # bandana (+ white dots)
ROPE = ["#4f3c22", "#7c6239", "#a88a55", "#cdb37a"]
STAR = ["#8a3a14", "#c25a1f", "#e88232", "#ffb45e", "#ffe0a0"]
KELP = ["#2c4e14", "#467a20", "#63a12d", "#86c43c"]

# The face (base layer, front of the head, row 0 = top, col 0 = viewer's left): eyes glowing cyan
# under a V-shaped scowl (inner brow ends drop between the eyes = angry), water streaks running from
# the outer eye corners and a down-turned mouth (= sad).
FACE = ["SSSSSSSS",
        "SSSSSSSS",
        "SSSSSSSS",
        "SDDSSDDS",
        "sEEDDEEs",
        "SwSSSSwS",
        "SwSMMSwS",
        "SSMSSMSS"]
FACE_COL = {"S": "#27514b", "s": "#2c5f63", "D": "#14302d", "E": "#8ff1d7", "w": "#2f8f96",
            "M": "#6fd6c8"}

# barnacle crowns on the outer layer: (bone, outward normal, centre (u, v) on that face in model
# pixels: u along the face's horizontal axis, v = height) and size (2 = 3x3 cross, 1 = 2 px)
BARNACLES = [
    ("arm_left", (1, 0, 0), (0.5, 19.5), 2),       # outer upper arm, near the shoulder
    ("leg_right", (0, 0, -1), (-2.5, 3.5), 2),     # front of the right shin
    ("leg_right", (0, 0, -1), (-1.5, 1.5), 1),
    ("body", (0, 0, 1), (-2.5, 15.5), 2),          # lower back
]


def _face_uv(p, n):
    if n[0]:
        return p[2], p[1]
    if n[1]:
        return p[0], p[2]
    return p[0], p[1]


def _barnacle(bone, p, n):
    u, v = _face_uv(p, n)
    for b, nn, (cu, cv), size in BARNACLES:
        if b != bone or tuple(nn) != tuple(n):
            continue
        du, dv = round(u - cu), round(v - cv)
        if size == 2:
            if du == 0 and dv == 0:
                return _c(BARN[0])
            if abs(du) + abs(dv) == 1:
                return _c(BARN[3] if dv > 0 else BARN[2])      # crown lit from above
            if abs(du) == 1 and dv == -1:
                return _c(BARN[1])                              # shadow under the crown
        elif (du, dv) in ((0, 0), (1, 0)):
            return _c(BARN[3] if du == 0 else BARN[1])
    return None


def _local(cube, p, n):
    """Face-local (i, j, w, h) in pixels: i left->right seen from outside, j top->bottom."""
    (x0, y0, z0), (sx, sy, sz) = cube["origin"], cube["size"]
    if n[2] == -1:
        i, j, w, h = p[0] - x0, y0 + sy - p[1], sx, sy
    elif n[2] == 1:
        i, j, w, h = x0 + sx - p[0], y0 + sy - p[1], sx, sy
    elif n[0] == 1:
        i, j, w, h = p[2] - z0, y0 + sy - p[1], sz, sy
    elif n[0] == -1:
        i, j, w, h = z0 + sz - p[2], y0 + sy - p[1], sz, sy
    else:
        i, j, w, h = p[0] - x0, p[2] - z0, sx, sz
    return min(max(int(i), 0), max(w - 1, 0)), min(max(int(j), 0), max(h - 1, 0)), w, h


def _stripe(col, p, n):
    """The vanilla torn shirt recoloured as a faded Breton shirt: 2-px navy / cream stripes, the
    vanilla brown's four tones mapped onto three tones per stripe."""
    lum = sum(col[:3])
    tone = 0 if lum < 180 else 1 if lum < 240 else 2
    if n[1] == 1:
        tone = 2
    elif n[1] == -1:
        tone = 0
    ramp = NAVY if int(p[1] // 2) % 2 == 0 else CREAM
    return _c(ramp[tone])


def _vanilla(bone, cube, p, n):
    outer = bool(cube.get("inflate"))
    if outer:
        b = _barnacle(bone, p, n)
        if b:
            return b
        if bone == "head" and n[2] == -1:
            i, j, _, _ = _local(cube, p, n)
            if j >= 3 and 0 < i < 7:
                return None                                    # the face stays clear of seaweed
    model = OUTER if outer else BASE
    col = model.sample(p, n, only=[bone])
    if col is None:
        return None
    if outer and bone in ("body", "arm_left", "arm_right") and col[0] > col[1]:
        return _stripe(col, p, n)
    if not outer and bone == "head" and n[2] == -1:
        i, j, _, _ = _local(cube, p, n)
        ch = FACE[j][i]
        out = _c(FACE_COL[ch])
        return (out, True) if ch == "E" else out
    return col


def _bandana(cube, p, n):
    i, j, w, h = _local(cube, p, n)
    if tuple(cube["size"]) == (3, 2, 1):                       # knot
        if n[1] == 1:
            return _c(RED[3])
        return _c(RED[1] if j == h - 1 or n[1] == -1 else RED[2] if i != 1 else RED[3])
    if n[1] == 1:                                              # crown of the wrap
        if (i * 3 + j * 5) % 11 == 0:
            return _c(RED[4])                                  # faded white dots
        return _c(RED[3] if (i + j) % 7 else RED[2])
    if n[1] == -1:
        return _c(RED[0])
    # sides: a fold line on top, the lower edge frayed (a few missing pixels), dots
    if j == 0:
        return _c(RED[3])
    if j == h - 1:
        if n[2] != -1 and (i * 7 + int(n[0] + 2) * 3) % 5 == 0:
            return None                                        # torn hem (not on the brow)
        return _c(RED[1])
    if (i * 3 + j) % 5 == 0:
        return _c(RED[4])
    return _c(RED[2])


def _tail(cube, p, n):
    if n[2] == 0:
        return None
    i, j, w, h = _local(cube, p, n)
    if j == h - 1 and (i == 1) == (w == 2 and h == 5):
        return None                                            # ragged torn ends
    if j == 0:
        return _c(RED[1])
    if (i + j) % 4 == 2:
        return _c(RED[4]) if j == 2 else _c(RED[3])
    return _c(RED[2] if i == 0 else RED[1])


def _branch(cube, p, n, tip: bool):
    """Branching coral: lit top, dark underside, polyp dots on the sides, pale growing tips."""
    i, j, w, h = _local(cube, p, n)
    if n[1] == 1:
        return _c(PINK[4] if tip else PINK[3])
    if n[1] == -1:
        return _c(PINK[0])
    if tip and j == 0:
        return _c(PINK[4])
    if (i + j) % 3 == 1 and 0 < j < h - 1:
        return _c(PINK[3])                                     # polyp
    if j == h - 1:
        return _c(PINK[1])                                     # shade where it grows out
    return _c(PINK[2])


def _tube(cube, p, n):
    """Tube coral: a dark open mouth on top, a pale rim, ringed sides, dark foot."""
    i, j, w, h = _local(cube, p, n)
    if n[1] == 1:
        return _c(TUBE[0])
    if n[1] == -1:
        return _c(TUBE[0])
    if j == 0:
        return _c(TUBE[3])
    if j == h - 1:
        return _c(TUBE[1])
    return _c(TUBE[2] if (j + (i if n[0] == 0 else 1)) % 3 else TUBE[1])


FAN = ["X.XX.XX",
       "XXXXXXX",
       "XXX.XXX",
       ".XXXXX.",
       "..XXX..",
       "...X..."]
FAN_RIBS = {(3, 5), (3, 4), (3, 3), (2, 3), (4, 3), (1, 2), (5, 2), (3, 2), (0, 1), (6, 1), (3, 1)}


def _fan(cube, p, n):
    if cube["size"][2] != 0:                                   # crusted foot
        i, j, w, h = _local(cube, p, n)
        if n[1] == 1:
            return _c(HORN[2] if (i + j) % 2 else HORN[1])
        return _c(HORN[0] if n[1] == -1 else HORN[1])
    if n[2] == 0:
        return None
    i, j, w, h = _local(cube, p, n)
    col = i if n[2] == -1 else w - 1 - i                       # same picture on both sides
    if FAN[j][col] != "X":
        return None
    if (col, j) in FAN_RIBS:
        return _c(HORN[1] if j >= 4 else HORN[2])
    if j == 0 or col in (0, 6):
        return _c(HORN[4])                                     # pale growing rim
    return _c(HORN[3])


BRAIN_MAZE = [".X..X",
              "X.XX.",
              "..X.X",
              "XX..."]


def _brain(cube, p, n):
    i, j, w, h = _local(cube, p, n)
    if n[1] == -1:
        return _c(BRAIN[0])
    if n[1] == 1:
        return _c(BRAIN[1] if (i + 2 * j) % 3 == 0 else BRAIN[3])
    if n[2] == 1 and w == 5:                                   # the back: a groove maze
        return _c(BRAIN[1] if BRAIN_MAZE[j][i] == "X" else BRAIN[3] if j == 0 else BRAIN[2])
    if j == 0:
        return _c(BRAIN[3])
    return _c(BRAIN[1] if (i + j) % 2 == 0 and j == h - 1 else BRAIN[2] if (i + j) % 3 else BRAIN[1])


# five-armed starfish on a 5x5 plate; o = light centre, d = dark tip shading, x = body
STARFISH = ["..x..",
            "xxoxx",
            ".xox.",
            ".x.x.",
            "d...d"]


def _star(cube, p, n):
    i, j, w, h = _local(cube, p, n)
    if n[2] == -1:
        ch = STARFISH[j][i]
        if ch == ".":
            return None
        if ch == "o":
            return _c(STAR[4] if (i, j) == (2, 1) else STAR[3])
        if ch == "d":
            return _c(STAR[1])
        return _c(STAR[3] if j == 0 or (j == 1 and i in (0, 4)) else STAR[2])
    if n[2] == 1:
        return _c(STAR[0]) if STARFISH[j][w - 1 - i] != "." else None
    # 1-px edges: only where an arm touches the plate's border
    if n[1] == 1:
        return _c(STAR[3]) if STARFISH[0][i] != "." else None
    if n[1] == -1:
        return _c(STAR[0]) if STARFISH[-1][i] != "." else None
    col = 0 if n[0] == -1 else w - 1
    _, jj, _, _ = _local(cube, p, n)
    return _c(STAR[1]) if STARFISH[jj][col] != "." else None


def _rope(cube, p, n):
    """Twisted rope: diagonal strands in three tones, lit on top."""
    i, j, w, h = _local(cube, p, n)
    if n[1] == 1:
        return _c(ROPE[3] if (i + j) % 2 else ROPE[2])
    if n[1] == -1:
        return _c(ROPE[0])
    k = (i + j) % 2                                            # strands twist diagonally
    if j == 0:
        return _c(ROPE[3] if k == 0 else ROPE[2])
    return _c(ROPE[1] if k == 0 else ROPE[0]) if j == h - 1 else _c(ROPE[2] if k == 0 else ROPE[1])


def _rope_end(cube, p, n):
    i, j, w, h = _local(cube, p, n)
    if j == h - 1 and n[1] == 0:
        return _c(ROPE[3])                                     # frayed pale end
    return _rope(cube, p, n)


KELP_SHAPE = [".X.",
              ".XX",
              "XX.",
              ".XX",
              "XX.",
              ".X.",
              ".XX",
              ".X."]


def _kelp(cube, p, n):
    if n[2] == 0:
        return None
    i, j, w, h = _local(cube, p, n)
    col = i if n[2] == -1 else w - 1 - i
    if KELP_SHAPE[j][col] != "X":
        return None
    if col == 1:
        return _c(KELP[1] if j % 3 else KELP[0])               # stem
    return _c(KELP[3] if j % 2 else KELP[2])                   # leaflets


def _paint(bone, cube, p, n):
    if bone in ("head", "body", "arm_left", "arm_right", "leg_left", "leg_right"):
        return _vanilla(bone, cube, p, n)
    if bone == "bandana":
        return _bandana(cube, p, n)
    if bone == "bandana_tail":
        return _tail(cube, p, n)
    if bone.startswith("coral_head"):
        size = tuple(cube["size"])
        return _branch(cube, p, n, tip=bone.endswith("tip") or size == (2, 3, 2))
    if bone == "coral_tube":
        return _tube(cube, p, n)
    if bone == "coral_fan":
        return _fan(cube, p, n)
    if bone == "brain_coral":
        return _brain(cube, p, n)
    if bone == "starfish":
        return _star(cube, p, n)
    if bone == "belt":
        return _rope(cube, p, n)
    if bone == "rope_end":
        return _rope_end(cube, p, n)
    if bone == "kelp":
        return _kelp(cube, p, n)
    return None


def _material(painter, cube, name):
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
    "summary": "Ein versunkener Matrose des tiefen Riffs, den das Meer sich geholt hat: rotes Seemannstuch, gestreiftes Hemd und Seilgürtel, aus dem Kopf wächst eine Korallenkrone, auf der Schulter ein Korallenfächer, am Rücken eine Hirnkoralle, auf der Brust klebt ein Seestern, vom Arm tropft Seetang. Langsamer, unerbittlicher Wächter des Riffs mit traurig-wütendem Blick; ruft mit erhobenem Dreizack das Meer.",
    "abilities": ["Wasserbändigen: drei Wassergeschosse im Fächer", "Korallenwelle (Surge): hebt den Dreizack und ruft das Meer", "Dreizackstoss mit kräftigem Ausfallschritt", "Leuchtende Augen unter Wasser"],
    "sounds": ["coral_drowned/ambient", "coral_drowned/hurt", "coral_drowned/death", "coral_drowned/surge"],
    "triggers": ["surge", "bend"],
    "density": 1, "post_geo": post_geo, "bones": bones, "clips": clips, "scale": 1.0, "bounds": (2, 3),
    "materials": [("*", _material)],
}
