"""Shared humanoid skeleton (vanilla proportions, 32 px tall) for UMR bipeds.

Bones: root > waist > body > head; arm_left(+_lower, hand_left) on the body; leg_left(+_lower)
on the waist; right side mirrored. ``limb`` = arm/leg thickness (4 vanilla, 2 skeleton).
"""
from __future__ import annotations

from umr_mob import strike, natural_biped, Bone, box, clip, cycle, death_topple, hurt_flinch, kf, mirror, wave, biped_walk


def skeleton(limb: int = 4, body_w: int = 8, body_d: int = 4, head: int = 8, extras: list[Bone] | None = None,
             lean: float = 0.0) -> list[Bone]:
    half = body_w / 2
    b = [Bone("root", None, (0, 0, 0)),
         Bone("waist", "root", (0, 12, 0)),
         Bone("body", "waist", (0, 12, 0), rotation=(lean, 0, 0), cubes=[box(-half, 12, -body_d / 2, body_w, 12, body_d)]),
         Bone("head", "body", (0, 24, 0), cubes=[box(-head / 2, 24, -head / 2, head, head, head)])]
    ax = half + limb / 2
    left = [Bone("arm_left", "body", (ax, 22, 0), cubes=[box(half, 16, -limb / 2, limb, 7, limb)]),
            Bone("arm_left_lower", "arm_left", (ax, 16, 0), cubes=[box(half, 11, -limb / 2, limb, 5, limb)]),
            Bone("hand_left", "arm_left_lower", (ax, 11, -1)),
            Bone("leg_left", "waist", (limb / 2, 12, 0), cubes=[box(0, 6, -limb / 2, limb, 6, limb)]),
            Bone("leg_left_lower", "leg_left", (limb / 2, 6, 0), cubes=[box(0, 0, -limb / 2, limb, 6, limb)])]
    if limb < 4:  # skeletons keep a gap between the legs and narrower shoulders
        left = [Bone("arm_left", "body", (half + 1, 22, 0), cubes=[box(half, 16, -1, 2, 7, 2)]),
                Bone("arm_left_lower", "arm_left", (half + 1, 16, 0), cubes=[box(half, 11, -1, 2, 5, 2)]),
                Bone("hand_left", "arm_left_lower", (half + 1, 11, -1)),
                Bone("leg_left", "waist", (2, 12, 0), cubes=[box(1, 6, -1, 2, 6, 2)]),
                Bone("leg_left_lower", "leg_left", (2, 6, 0), cubes=[box(1, 0, -1, 2, 6, 2)])]
    b += left
    extras = extras or []
    return b + extras + mirror(left + [e for e in extras if "_left" in e.name])


def standard_clips(attack_arm: str = "arm_right", walk_period: float = 1.0, death_lift: float = 2.0) -> dict:
    idle = {"body": {"rotation": cycle(3.0, 6, lambda ph: [1.5 * wave(ph), 0, 0])},
            "head": {"rotation": cycle(4.0, 8, lambda ph: [2 * wave(ph, 0.3), 10 * wave(ph), 0])},
            "arm_left": {"rotation": cycle(3.0, 6, lambda ph: [3 * wave(ph), 0, -3 - 2 * wave(ph)])},
            "arm_right": {"rotation": cycle(3.0, 6, lambda ph: [-3 * wave(ph), 0, 3 + 2 * wave(ph)])}}
    walk = natural_biped(walk_period)
    side = 1 if attack_arm.endswith("left") else -1
    swing = strike((0.18, 0.3, 0.38, 0.6), {attack_arm: ([-140, 0, side * 10], [-25, 0, 0], [-5, 0, 0]),
                                           "body": ([4, side * -18, 0], [-6, side * 14, 0], [-2, side * 4, 0]),
                                           "head": ([0, side * -8, 0], [6, side * 6, 0], [0, 0, 0])})
    return {"idle": clip(3.0, idle, loop=True), "walk": clip(walk_period, walk, loop=True),
            "attack": clip(0.6, swing), "hurt": hurt_flinch("body", 8),
            "death": death_topple("root", lift=death_lift, roll=90, length=1.0)}
