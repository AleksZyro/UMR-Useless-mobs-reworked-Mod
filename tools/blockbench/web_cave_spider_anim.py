"""Animation clips for the Webbed Cave Spider (GeckoLib 4 animation.json).

Rotation signs match the geometry (measured in Blockbench 5.2.2): for a left (+X) leg a negative
Z lifts the femur and a positive Y swings it forward; the right side mirrors Y and Z. On the lower
leg bones (patella/tibia, metatarsus/tarsus) a positive Z (left) folds the joint further down.
Positive X on the abdomen raises its rear, positive X on the body tips the head down. Forward is -Z.

Clips (names are the Java contract): idle, walk (alternating tetrapod gait: L1 R2 L3 R4 swing
while the other four stand, with a small back-to-front wave), attack (rear up, fangs open, lunge
and strike), web_cast (abdomen up, spinnerets flick, back legs brace), hurt, death (rolls onto
its back, legs curl in over the sternum and twitch once).
Usage: python tools/blockbench/web_cave_spider_anim.py [--out FILE]
"""
from __future__ import annotations

import argparse
import copy
import itertools
import json
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import web_cave_spider  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
DEFAULT_OUT = ROOT / "Modelle" / "Blockbench" / "web_cave_spider" / "web_cave_spider.animation.json"
PREFIX = "animation.web_cave_spider."
PAIRS = ("front", "mid_front", "mid_back", "back")
SIDES = ("left", "right")
# Alternating tetrapod: these four move together, the other four half a cycle later.
GROUP_A = {("front", "left"), ("mid_back", "left"), ("mid_front", "right"), ("back", "right")}


def sign(side: str) -> int:
    return 1 if side == "left" else -1


def kf(points: dict[float, list[float]]) -> dict[str, list[float]]:
    return {f"{t:.4g}": [round(v, 3) for v in val] for t, val in sorted(points.items())}


def leg_rot(side: str, swing: float, lift: float) -> list[float]:
    """swing > 0 = forward, lift > 0 = femur up, in degrees relative to rest."""
    s = sign(side)
    return [0, s * swing, -s * lift]


def fold(side: str, curl: float) -> list[float]:
    """curl > 0 = fold a lower leg joint further down / under the body."""
    return [0, 0, sign(side) * curl]


def tibia_rot(side: str, curl: float) -> list[float]:  # kept for older callers
    return fold(side, curl)


def _smooth(u: float) -> float:
    return u * u * (3 - 2 * u)


# ------------------------------------------------------------------ forward kinematics on the rig
_REST = {b.name: b for b in web_cave_spider.build_bones(web_cave_spider.VARIANTS["F"])}


def _posed(rotations: dict[str, list[float]]) -> dict:
    bones = {}
    for name, b in _REST.items():
        b = copy.copy(b)
        if name in rotations:
            b.rotation = tuple(r + a for r, a in zip(b.rotation, rotations[name]))
        bones[name] = b
    return bones


def _toe(bones: dict, pair: str, side: str) -> float:
    """Height of the claw (underside of the tarsus end) in model space."""
    tip = bones[f"leg_{pair}_{side}_tip"]
    (o, s), = tip.cubes
    x = o[0] + s[0] if side == "left" else o[0]
    return web_cave_spider.world_point(bones, tip.name, (x, o[1], o[2] + 0.5))[1]


def _min_y(bones: dict) -> float:
    return min(web_cave_spider.world_point(bones, n, corner)[1]
               for n, b in bones.items() if "strand" not in n for o, s in b.cubes
               for corner in itertools.product(*[(o[i], o[i] + s[i]) for i in range(3)]))


def _leg_pose(pair: str, side: str, swing: float, lift: float) -> dict[str, list[float]]:
    up = max(0.0, lift)
    name = f"leg_{pair}_{side}"
    return {name: leg_rot(side, swing, lift), f"{name}_lower": fold(side, 0.45 * up),
            f"{name}_tip": fold(side, -0.3 * up)}


def _planted_lift(pair: str, side: str, swing: float, height: float) -> float:
    """Femur lift that puts the claw ``height`` above its rest height for a given swing
    (keeps the stance foot on the ground while the leg rotates under the body)."""
    target = _toe(_REST, pair, side) + height
    lo, hi = -25.0, 45.0
    for _ in range(30):
        mid = (lo + hi) / 2
        if _toe(_posed(_leg_pose(pair, side, swing, mid)), pair, side) < target:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


def idle() -> dict:
    bones: dict = {
        "abdomen": {"scale": kf({0: [1, 1, 1], 1.0: [1.03, 1.04, 1.02], 2.0: [1, 1, 1]}),
                    "rotation": kf({0: [0, 0, 0], 1.0: [1.5, 0, 0], 2.0: [0, 0, 0]})},
        "body": {"position": kf({0: [0, 0, 0], 1.0: [0, -0.15, 0], 2.0: [0, 0, 0]})},
        "spinnerets": {"rotation": kf({0: [0, 0, 0], 1.0: [6, 0, 0], 2.0: [0, 0, 0]})},
        "fang_left": {"rotation": kf({0: [0, 0, 0], 0.5: [0, 0, -6], 0.7: [0, 0, 0], 2.0: [0, 0, 0]})},
        "fang_right": {"rotation": kf({0: [0, 0, 0], 0.5: [0, 0, 6], 0.7: [0, 0, 0], 2.0: [0, 0, 0]})},
        # The pedipalps tap the ground in turn, as resting spiders do.
        "palp_left": {"rotation": kf({0: [0, 0, 0], 0.3: [-14, 0, 0], 0.5: [6, 0, 0], 0.7: [0, 0, 0], 2.0: [0, 0, 0]})},
        "palp_right": {"rotation": kf({0: [0, 0, 0], 1.0: [0, 0, 0], 1.3: [-14, 0, 0], 1.5: [6, 0, 0], 1.7: [0, 0, 0], 2.0: [0, 0, 0]})},
        "head": {"rotation": kf({0: [0, 0, 0], 1.2: [-2, 2, 0], 2.0: [0, 0, 0]})},
    }
    # One front leg tastes the air now and then.
    bones["leg_front_left"] = {"rotation": kf({0: leg_rot("left", 0, 0), 1.2: leg_rot("left", 6, 14),
                                                1.5: leg_rot("left", 2, 4), 1.8: leg_rot("left", 0, 0),
                                                2.0: leg_rot("left", 0, 0)})}
    bones["leg_front_left_lower"] = {"rotation": kf({0: fold("left", 0), 1.2: fold("left", -10),
                                                      1.8: fold("left", 0), 2.0: fold("left", 0)})}
    return {"loop": True, "animation_length": 2.0, "bones": bones}


def walk(period: float = 0.8, steps: int = 12) -> dict:
    bones: dict = {
        "body": {"rotation": kf({i * period / steps: [0, 2 * math.sin(2 * math.pi * i / steps), 0]
                                 for i in range(steps + 1)})},
        "abdomen": {"rotation": kf({i * period / steps: [1.5 * math.sin(4 * math.pi * i / steps), -3 * math.sin(2 * math.pi * i / steps), 0]
                                    for i in range(steps + 1)})},
        "palp_left": {"rotation": kf({0: [-6, 0, 0], period / 2: [4, 0, 0], period: [-6, 0, 0]})},
        "palp_right": {"rotation": kf({0: [4, 0, 0], period / 2: [-6, 0, 0], period: [4, 0, 0]})},
    }
    amp = {"front": 12, "mid_front": 14, "mid_back": 14, "back": 12}
    for k, pair in enumerate(PAIRS):
        for side in SIDES:
            # Back legs lead a little (metachronal wave runs from back to front).
            phase0 = (0.0 if (pair, side) in GROUP_A else 0.5) + 0.04 * (3 - k)
            channels: dict = {}
            for i in range(steps + 1):
                t = i * period / steps
                ph = (i / steps - phase0) % 1.0
                if ph < 0.5:                                   # swing: lift, reach forward, set down
                    u = ph / 0.5
                    swing = -amp[pair] + 2 * amp[pair] * _smooth(u)
                    height = 3.0 * math.sin(math.pi * u)
                else:                                          # stance: claw planted, body moves over it
                    u = (ph - 0.5) / 0.5
                    swing = amp[pair] - 2 * amp[pair] * u
                    height = 0.0
                lift = _planted_lift(pair, side, swing, height)
                for bone, rot in _leg_pose(pair, side, swing, lift).items():
                    channels.setdefault(bone, {})[t] = rot
            for bone, keys in channels.items():
                bones[bone] = {"rotation": kf(keys)}
    return {"loop": True, "animation_length": period, "bones": bones}


def attack() -> dict:
    bones: dict = {
        "body": {"rotation": kf({0: [0, 0, 0], 0.15: [-14, 0, 0], 0.28: [5, 0, 0], 0.5: [0, 0, 0]}),
                 "position": kf({0: [0, 0, 0], 0.15: [0, 1.2, 1], 0.28: [0, -0.2, -3], 0.5: [0, 0, 0]})},
        "abdomen": {"rotation": kf({0: [0, 0, 0], 0.15: [10, 0, 0], 0.28: [-4, 0, 0], 0.5: [0, 0, 0]})},
        "fang_left": {"rotation": kf({0: [0, 0, 0], 0.15: [-25, 0, -15], 0.28: [30, 0, 10], 0.5: [0, 0, 0]})},
        "fang_right": {"rotation": kf({0: [0, 0, 0], 0.15: [-25, 0, 15], 0.28: [30, 0, -10], 0.5: [0, 0, 0]})},
        "palp_left": {"rotation": kf({0: [0, 0, 0], 0.15: [-20, -12, 0], 0.28: [10, 0, 0], 0.5: [0, 0, 0]})},
        "palp_right": {"rotation": kf({0: [0, 0, 0], 0.15: [-20, 12, 0], 0.28: [10, 0, 0], 0.5: [0, 0, 0]})},
    }
    for side in SIDES:
        bones[f"leg_front_{side}"] = {"rotation": kf({0: leg_rot(side, 0, 0), 0.15: leg_rot(side, 8, 38),
                                                      0.28: leg_rot(side, 16, 22), 0.5: leg_rot(side, 0, 0)})}
        bones[f"leg_front_{side}_lower"] = {"rotation": kf({0: fold(side, 0), 0.15: fold(side, -18),
                                                            0.28: fold(side, 0), 0.5: fold(side, 0)})}
        bones[f"leg_mid_front_{side}"] = {"rotation": kf({0: leg_rot(side, 0, 0), 0.15: leg_rot(side, 6, 16),
                                                          0.28: leg_rot(side, 4, 0), 0.5: leg_rot(side, 0, 0)})}
        # Hind legs push off: they rise with the pitched-up body so the claws stay on the ground.
        bones[f"leg_back_{side}"] = {"rotation": kf({0: leg_rot(side, 0, 0), 0.15: leg_rot(side, 0, 10),
                                                     0.28: leg_rot(side, -6, 2), 0.5: leg_rot(side, 0, 0)})}
        bones[f"leg_mid_back_{side}"] = {"rotation": kf({0: leg_rot(side, 0, 0), 0.15: leg_rot(side, 0, 5),
                                                         0.28: leg_rot(side, -4, 2), 0.5: leg_rot(side, 0, 0)})}
    return {"animation_length": 0.5, "bones": bones}


def web_cast() -> dict:
    bones: dict = {
        "abdomen": {"rotation": kf({0: [0, 0, 0], 0.2: [35, 0, 0], 0.45: [35, 0, 0], 0.6: [0, 0, 0]})},
        "spinnerets": {"rotation": kf({0: [0, 0, 0], 0.2: [-20, 0, 0], 0.3: [10, 0, 0], 0.45: [-20, 0, 0], 0.6: [0, 0, 0]})},
        "body": {"rotation": kf({0: [0, 0, 0], 0.2: [6, 0, 0], 0.45: [6, 0, 0], 0.6: [0, 0, 0]})},
        "web_strand_left": {"rotation": kf({0: [0, 0, 0], 0.3: [-30, 0, 0], 0.45: [-50, 0, 0], 0.6: [0, 0, 0]})},
        "web_strand_right": {"rotation": kf({0: [0, 0, 0], 0.3: [-30, 0, 0], 0.45: [-50, 0, 0], 0.6: [0, 0, 0]})},
    }
    for side in SIDES:
        # Back legs brace and pull the silk out (comb motion of the hind tarsi).
        bones[f"leg_back_{side}"] = {"rotation": kf({0: leg_rot(side, 0, 0), 0.2: leg_rot(side, -8, 14),
                                                     0.32: leg_rot(side, -14, 18), 0.45: leg_rot(side, -8, 14),
                                                     0.6: leg_rot(side, 0, 0)})}
        bones[f"leg_back_{side}_lower"] = {"rotation": kf({0: fold(side, 0), 0.2: fold(side, 10),
                                                           0.32: fold(side, -6), 0.45: fold(side, 10),
                                                           0.6: fold(side, 0)})}
        # The body tips forward: the front legs bend up so their claws stay on the ground.
        bones[f"leg_front_{side}"] = {"rotation": kf({0: leg_rot(side, 0, 0), 0.2: leg_rot(side, 4, 13),
                                                      0.45: leg_rot(side, 4, 13), 0.6: leg_rot(side, 0, 0)})}
        bones[f"leg_mid_front_{side}"] = {"rotation": kf({0: leg_rot(side, 0, 0), 0.2: leg_rot(side, 0, 6),
                                                          0.45: leg_rot(side, 0, 6), 0.6: leg_rot(side, 0, 0)})}
    return {"animation_length": 0.6, "bones": bones}


def hurt() -> dict:
    bones: dict = {
        "body": {"rotation": kf({0: [0, 0, 0], 0.08: [-6, 8, 0], 0.18: [3, -5, 0], 0.3: [0, 0, 0]})},
        "abdomen": {"rotation": kf({0: [0, 0, 0], 0.08: [8, 0, 0], 0.3: [0, 0, 0]})},
    }
    for pair in PAIRS:
        for side in SIDES:   # legs flinch in towards the body
            bones[f"leg_{pair}_{side}"] = {"rotation": kf({0: leg_rot(side, 0, 0), 0.08: leg_rot(side, 0, 8),
                                                           0.3: leg_rot(side, 0, 0)})}
            bones[f"leg_{pair}_{side}_lower"] = {"rotation": kf({0: fold(side, 0), 0.08: fold(side, 10),
                                                                 0.3: fold(side, 0)})}
    return {"animation_length": 0.3, "bones": bones}


def death() -> dict:
    """A death spasm (legs thrown up), the spider rolls onto its back while the legs curl in over
    the sternum, one last twitch, hold. The root height of every key is fitted with forward
    kinematics so nothing passes through the ground while it rolls."""
    times = (0, 0.12, 0.25, 0.38, 0.5, 0.6, 0.7, 0.78, 0.86, 1.0)
    roll = (0, 0, 15, 70, 140, 180, 180, 180, 180, 180)
    # (femur lift, tibia fold, tarsus fold, gather fraction) per key
    legs = ((0, 0, 0, 0), (22, -15, -5, 0), (10, 10, 10, 0.3), (-20, 35, 35, 0.6), (-40, 50, 50, 0.8),
            (-55, 58, 60, 1), (-58, 58, 62, 1), (-48, 44, 50, 1), (-58, 58, 62, 1), (-58, 58, 62, 1))
    gather = {"front": -24, "mid_front": -6, "mid_back": 6, "back": 24}
    channels: dict = {}
    root_pos: dict = {}
    base = _min_y(_REST)

    def lerp(seq, t):
        for (t0, a), (t1, b) in zip(zip(times, seq), zip(times[1:], seq[1:])):
            if t0 <= t <= t1:
                f = (t - t0) / (t1 - t0)
                return [x + (y - x) * f for x, y in zip(a, b)] if isinstance(a, tuple) else a + (b - a) * f
        return seq[-1]

    for i in range(21):                     # keys every 0.05 s, root height fitted at each
        t = i * 0.05
        r = lerp(roll, t)
        lift, curl, tip, g = lerp(legs, t)
        rot = {"root": [0, 0, r], "palp_left": [30 * g, 0, 0], "palp_right": [30 * g, 0, 0]}
        for pair in PAIRS:
            for side in SIDES:
                name = f"leg_{pair}_{side}"
                rot[name] = leg_rot(side, gather[pair] * g, lift)
                rot[f"{name}_lower"] = fold(side, curl)
                rot[f"{name}_tip"] = fold(side, tip)
        for bone, v in rot.items():
            channels.setdefault(bone, {})[t] = v
        root_pos[t] = [0, round(max(0.0, base - _min_y(_posed(rot))), 2), 0]
    bones = {bone: {"rotation": kf(keys)} for bone, keys in channels.items()}
    bones["root"]["position"] = kf(root_pos)
    return {"animation_length": 1.0, "loop": "hold_on_last_frame", "bones": bones}


def build() -> dict:
    clips = {"idle": idle(), "walk": walk(), "attack": attack(), "web_cast": web_cast(),
             "hurt": hurt(), "death": death()}
    return {"format_version": "1.8.0",
            "animations": {PREFIX + k: v for k, v in clips.items()},
            "geckolib_format_version": 2}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--out", type=Path, default=DEFAULT_OUT)
    args = parser.parse_args(argv)
    data = build()
    args.out.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
    for name, clip in data["animations"].items():
        print(f"{name:42} {clip['animation_length']:.2f}s bones={len(clip['bones'])}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
