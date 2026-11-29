"""Animation clips for the Webbed Cave Spider (GeckoLib 4 animation.json; VANILLA-PLUS 29.11.2026).

Rotation signs match the geometry (measured in Blockbench 5.2.2): for a left (+X) leg a negative
Z lifts it and a positive Y swings it forward; the right side mirrors Y and Z. Positive X on the
abdomen raises its rear, positive X on the body tips the head down. Forward is -Z.

Clips (names are the Java contract), with vanilla spider motion:
* idle: the abdomen breathes, the head tilts, one front leg tastes the air;
* walk: SpiderModel.setupAnim exactly - every leg swings by -cos(2 a + phase) * 0.4 rad and lifts
  by |sin(a + phase)| * 0.4 rad, the four leg pairs a quarter cycle apart (hind 0, middle hind pi,
  middle front pi/2, front 3 pi/2), right and left opposite;
* attack: rears up, front legs raised, then lunges and bites down;
* web_cast: abdomen tip up, the draglines flick, the hind legs brace;
* hurt: a flinch, legs pulled in;
* death: like the vanilla spider it flips onto its back (180 degrees), the legs curl in.
Usage: python tools/blockbench/web_cave_spider_anim.py [--out FILE]
"""
from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

ROOT = Path(__file__).resolve().parents[2]
DEFAULT_OUT = ROOT / "Modelle" / "Blockbench" / "web_cave_spider" / "web_cave_spider.animation.json"
PREFIX = "animation.web_cave_spider."
PAIRS = ("front", "mid_front", "mid_back", "back")
SIDES = ("left", "right")
# vanilla phase per pair (f3..f6 / f7..f10 in SpiderModel.setupAnim)
PHASE = {"back": 0.0, "mid_back": math.pi, "mid_front": math.pi / 2, "front": 1.5 * math.pi}


def sign(side: str) -> int:
    return 1 if side == "left" else -1


def kf(points: dict[float, list[float]]) -> dict[str, list[float]]:
    return {f"{t:.4g}": [round(v, 3) for v in val] for t, val in sorted(points.items())}


def leg_rot(side: str, swing: float, lift: float) -> list[float]:
    """swing > 0 = forward, lift > 0 = leg up, in degrees relative to rest."""
    s = sign(side)
    return [0, s * swing, -s * lift]


def _legs(times, pose) -> dict:
    """pose(pair, side, t) -> (swing, lift) at each key time."""
    return {f"leg_{pair}_{side}": {"rotation": kf({t: leg_rot(side, *pose(pair, side, t)) for t in times})}
            for pair in PAIRS for side in SIDES}


def idle() -> dict:
    bones: dict = {
        "abdomen": {"scale": kf({0: [1, 1, 1], 1.0: [1.03, 1.04, 1.02], 2.0: [1, 1, 1]}),
                    "rotation": kf({0: [0, 0, 0], 1.0: [2, 0, 0], 2.0: [0, 0, 0]})},
        "body": {"position": kf({0: [0, 0, 0], 1.0: [0, -0.15, 0], 2.0: [0, 0, 0]})},
        "head": {"rotation": kf({0: [0, 0, 0], 0.8: [-3, 6, 0], 1.4: [-3, 6, 0], 2.0: [0, 0, 0]})},
        "web_strand_left": {"rotation": kf({0: [0, 0, 0], 1.0: [4, 0, -3], 2.0: [0, 0, 0]})},
        "web_strand_right": {"rotation": kf({0: [0, 0, 0], 1.0: [4, 0, 3], 2.0: [0, 0, 0]})},
    }
    # one front leg tastes the air now and then
    bones["leg_front_left"] = {"rotation": kf({0: leg_rot("left", 0, 0), 1.1: leg_rot("left", 8, 22),
                                                1.4: leg_rot("left", 4, 14), 1.8: leg_rot("left", 0, 0),
                                                2.0: leg_rot("left", 0, 0)})}
    return {"loop": True, "animation_length": 2.0, "bones": bones}


def walk(period: float = 0.7, steps: int = 16) -> dict:
    """The vanilla spider walk over one cycle of limbSwing * 0.6662 (pi), amount 1."""
    times = [i * period / steps for i in range(steps + 1)]
    amp = math.degrees(0.4)

    def pose(pair, side, t):
        a = math.pi * t / period
        swing = -math.cos(2 * a + PHASE[pair]) * amp
        lift = abs(math.sin(a + PHASE[pair])) * amp
        # vanilla: right yRot += f, left yRot -= f; both lift by |sin|
        return (swing if side == "right" else -swing) * sign(side), lift

    bones = _legs(times, pose)
    bones["body"] = {"rotation": kf({t: [0, 1.5 * math.sin(2 * math.pi * t / period), 0] for t in times})}
    bones["abdomen"] = {"rotation": kf({t: [1.5 * math.sin(4 * math.pi * t / period), 0, 0] for t in times})}
    return {"loop": True, "animation_length": period, "bones": bones}


def attack() -> dict:
    bones: dict = {
        "body": {"rotation": kf({0: [0, 0, 0], 0.15: [-16, 0, 0], 0.28: [6, 0, 0], 0.5: [0, 0, 0]}),
                 "position": kf({0: [0, 0, 0], 0.15: [0, 1.2, 1], 0.28: [0, -0.3, -3], 0.5: [0, 0, 0]})},
        "head": {"rotation": kf({0: [0, 0, 0], 0.15: [-8, 0, 0], 0.28: [14, 0, 0], 0.5: [0, 0, 0]})},
        "abdomen": {"rotation": kf({0: [0, 0, 0], 0.15: [12, 0, 0], 0.28: [-4, 0, 0], 0.5: [0, 0, 0]})},
    }
    key = {"front": ((10, 40), (18, -6)), "mid_front": ((6, 18), (4, -4)),
           "mid_back": ((0, -6), (-4, 4)), "back": ((0, -10), (-6, 6))}
    for pair, (up, hit) in key.items():
        for side in SIDES:
            bones[f"leg_{pair}_{side}"] = {"rotation": kf({0: leg_rot(side, 0, 0), 0.15: leg_rot(side, *up),
                                                          0.28: leg_rot(side, *hit), 0.5: leg_rot(side, 0, 0)})}
    return {"animation_length": 0.5, "bones": bones}


def web_cast() -> dict:
    bones: dict = {
        "abdomen": {"rotation": kf({0: [0, 0, 0], 0.2: [32, 0, 0], 0.45: [32, 0, 0], 0.6: [0, 0, 0]})},
        "body": {"rotation": kf({0: [0, 0, 0], 0.2: [6, 0, 0], 0.45: [6, 0, 0], 0.6: [0, 0, 0]})},
        "web_strand_left": {"rotation": kf({0: [0, 0, 0], 0.2: [-30, 0, 0], 0.3: [20, 0, -10], 0.45: [-20, 0, 0], 0.6: [0, 0, 0]})},
        "web_strand_right": {"rotation": kf({0: [0, 0, 0], 0.2: [-30, 0, 0], 0.3: [20, 0, 10], 0.45: [-20, 0, 0], 0.6: [0, 0, 0]})},
    }
    for side in SIDES:
        # the hind legs brace and comb the silk out; the front legs bend so the tipped body rests on them
        bones[f"leg_back_{side}"] = {"rotation": kf({0: leg_rot(side, 0, 0), 0.2: leg_rot(side, -10, 12),
                                                     0.32: leg_rot(side, -18, 18), 0.45: leg_rot(side, -10, 12),
                                                     0.6: leg_rot(side, 0, 0)})}
        bones[f"leg_mid_back_{side}"] = {"rotation": kf({0: leg_rot(side, 0, 0), 0.2: leg_rot(side, 0, 8),
                                                         0.45: leg_rot(side, 0, 8), 0.6: leg_rot(side, 0, 0)})}
        bones[f"leg_front_{side}"] = {"rotation": kf({0: leg_rot(side, 0, 0), 0.2: leg_rot(side, 4, -6),
                                                      0.45: leg_rot(side, 4, -6), 0.6: leg_rot(side, 0, 0)})}
    return {"animation_length": 0.6, "bones": bones}


def hurt() -> dict:
    bones: dict = {
        "body": {"rotation": kf({0: [0, 0, 0], 0.08: [-6, 8, 0], 0.18: [3, -5, 0], 0.3: [0, 0, 0]})},
        "abdomen": {"rotation": kf({0: [0, 0, 0], 0.08: [8, 0, 0], 0.3: [0, 0, 0]})},
    }
    for pair in PAIRS:
        for side in SIDES:   # the legs flinch up and in
            bones[f"leg_{pair}_{side}"] = {"rotation": kf({0: leg_rot(side, 0, 0), 0.08: leg_rot(side, 0, 12),
                                                           0.3: leg_rot(side, 0, 0)})}
    return {"animation_length": 0.3, "bones": bones}


def death() -> dict:
    """Vanilla spiders flip onto their back (LivingEntityRenderer flip degrees 180). The legs
    first kick, then curl in over the belly; the root is lifted while the body is on its side so
    nothing passes through the ground, and the flipped body rests on its back."""
    roll = {0: 0, 0.15: 0, 0.4: 95, 0.6: 180, 1.0: 180}
    lift = {0: 0, 0.15: 1, 0.4: 12, 0.6: 13, 1.0: 13}
    bones: dict = {"root": {"rotation": kf({t: [0, 0, r] for t, r in roll.items()}),
                            "position": kf({t: [0, h, 0] for t, h in lift.items()})}}
    curl = {0: 0, 0.15: -20, 0.4: 10, 0.6: 35, 0.75: 28, 0.85: 38, 1.0: 38}
    for pair in PAIRS:
        for side in SIDES:
            gather = {"front": -12, "mid_front": -4, "mid_back": 4, "back": 12}[pair]
            bones[f"leg_{pair}_{side}"] = {"rotation": kf({t: leg_rot(side, gather * max(0, c) / 38, -c)
                                                           for t, c in curl.items()})}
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
