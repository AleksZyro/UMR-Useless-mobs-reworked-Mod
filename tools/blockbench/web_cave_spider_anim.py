"""Animation clips for the Webbed Cave Spider (GeckoLib 4 animation.json).

Rotation signs match the geometry (measured in Blockbench 5.2.2): for a left
(+X) leg a negative Z lifts the femur and a positive Y swings it forward; the
right side mirrors Y and Z. Positive X on the abdomen raises its rear.
Forward is -Z.

Clips: idle, walk (alternating tetrapod gait), attack, web_cast, hurt, death.
Usage: python tools/blockbench/web_cave_spider_anim.py [--out FILE]
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DEFAULT_OUT = ROOT / "Modelle" / "Blockbench" / "web_cave_spider" / "web_cave_spider.animation.json"
PREFIX = "animation.web_cave_spider."
PAIRS = ("front", "mid_front", "mid_back", "back")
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


def tibia_rot(side: str, curl: float) -> list[float]:
    """curl > 0 = fold the tibia further under the body."""
    return [0, 0, sign(side) * curl]


def idle() -> dict:
    bones: dict = {
        "abdomen": {"scale": kf({0: [1, 1, 1], 1.0: [1.03, 1.04, 1.02], 2.0: [1, 1, 1]})},
        "spinnerets": {"rotation": kf({0: [0, 0, 0], 1.0: [6, 0, 0], 2.0: [0, 0, 0]})},
        "fang_left": {"rotation": kf({0: [0, 0, 0], 0.5: [0, 0, -6], 0.7: [0, 0, 0], 2.0: [0, 0, 0]})},
        "fang_right": {"rotation": kf({0: [0, 0, 0], 0.5: [0, 0, 6], 0.7: [0, 0, 0], 2.0: [0, 0, 0]})},
    }
    # One front leg tastes the ground now and then.
    bones["leg_front_left"] = {"rotation": kf({0: leg_rot("left", 0, 0), 1.2: leg_rot("left", 4, 10),
                                                1.5: leg_rot("left", 0, 0), 2.0: leg_rot("left", 0, 0)})}
    return {"loop": True, "animation_length": 2.0, "bones": bones}


def walk(period: float = 0.8) -> dict:
    bones: dict = {"body": {"position": kf({0: [0, 0, 0], period / 4: [0, 0.4, 0], period / 2: [0, 0, 0],
                                            3 * period / 4: [0, 0.4, 0], period: [0, 0, 0]})},
                   "abdomen": {"rotation": kf({0: [0, 0, -3], period / 2: [0, 0, 3], period: [0, 0, -3]})}}
    for pair in PAIRS:
        for side in ("left", "right"):
            phase = 0 if (pair, side) in GROUP_A else period / 2
            pts_u, pts_l = {}, {}
            for i in range(5):
                t = i * period / 4
                local = ((t - phase) % period) / period  # 0..1, first half = swing forward in the air
                if local < 0.5:
                    swing = -14 + 28 * (local / 0.5)
                    lift = 14 * (1 - abs(local - 0.25) / 0.25) if 0 < local < 0.5 else 0
                else:
                    swing = 14 - 28 * ((local - 0.5) / 0.5)
                    lift = 0
                pts_u[t] = leg_rot(side, swing, lift)
                pts_l[t] = tibia_rot(side, -lift * 0.6)
            name = f"leg_{pair}_{side}"
            bones[name] = {"rotation": kf(pts_u)}
            bones[f"{name}_lower"] = {"rotation": kf(pts_l)}
    return {"loop": True, "animation_length": period, "bones": bones}


def attack() -> dict:
    bones: dict = {
        "body": {"rotation": kf({0: [0, 0, 0], 0.15: [-12, 0, 0], 0.3: [3, 0, 0], 0.5: [0, 0, 0]}),
                 "position": kf({0: [0, 0, 0], 0.15: [0, 1, 1], 0.3: [0, 0, -3], 0.5: [0, 0, 0]})},
        "fang_left": {"rotation": kf({0: [0, 0, 0], 0.15: [-25, 0, -15], 0.3: [30, 0, 10], 0.5: [0, 0, 0]})},
        "fang_right": {"rotation": kf({0: [0, 0, 0], 0.15: [-25, 0, 15], 0.3: [30, 0, -10], 0.5: [0, 0, 0]})},
    }
    for side in ("left", "right"):
        bones[f"leg_front_{side}"] = {"rotation": kf({0: leg_rot(side, 0, 0), 0.15: leg_rot(side, 10, 35),
                                                      0.3: leg_rot(side, 18, 4), 0.5: leg_rot(side, 0, 0)})}
    return {"animation_length": 0.5, "bones": bones}


def web_cast() -> dict:
    bones: dict = {
        "abdomen": {"rotation": kf({0: [0, 0, 0], 0.2: [35, 0, 0], 0.45: [35, 0, 0], 0.6: [0, 0, 0]})},
        "spinnerets": {"rotation": kf({0: [0, 0, 0], 0.2: [-20, 0, 0], 0.3: [10, 0, 0], 0.45: [-20, 0, 0], 0.6: [0, 0, 0]})},
        "body": {"rotation": kf({0: [0, 0, 0], 0.2: [6, 0, 0], 0.45: [6, 0, 0], 0.6: [0, 0, 0]})},
    }
    for side in ("left", "right"):
        bones[f"leg_back_{side}"] = {"rotation": kf({0: leg_rot(side, 0, 0), 0.2: leg_rot(side, -8, 2),
                                                     0.45: leg_rot(side, -8, 2), 0.6: leg_rot(side, 0, 0)})}
    return {"animation_length": 0.6, "bones": bones}


def hurt() -> dict:
    return {"animation_length": 0.3, "bones": {
        "body": {"rotation": kf({0: [0, 0, 0], 0.08: [-6, 8, 0], 0.18: [3, -5, 0], 0.3: [0, 0, 0]})},
        "abdomen": {"rotation": kf({0: [0, 0, 0], 0.08: [8, 0, 0], 0.3: [0, 0, 0]})},
    }}


def death() -> dict:
    bones: dict = {
        "root": {"rotation": kf({0: [0, 0, 0], 0.25: [0, 0, 40], 0.55: [0, 0, 180], 1.0: [0, 0, 180]}),
                 "position": kf({0: [0, 0, 0], 0.25: [0, 8, 0], 0.33: [0, 12, 0], 0.4: [0, 14, 0], 0.55: [0, 14.5, 0], 0.7: [0, 14, 0], 1.0: [0, 14, 0]})},
    }
    for pair in PAIRS:
        for side in ("left", "right"):
            name = f"leg_{pair}_{side}"
            bones[name] = {"rotation": kf({0: leg_rot(side, 0, 0), 0.55: leg_rot(side, 0, 25),
                                           0.75: leg_rot(side, 0, 40), 1.0: leg_rot(side, 0, 40)})}
            bones[f"{name}_lower"] = {"rotation": kf({0: tibia_rot(side, 0), 0.55: tibia_rot(side, 25),
                                                      0.75: tibia_rot(side, 45), 1.0: tibia_rot(side, 45)})}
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
