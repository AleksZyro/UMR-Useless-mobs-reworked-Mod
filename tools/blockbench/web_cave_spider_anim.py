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


# ------------------------------------------------------------------ planted walk (polish 29.11.2026)
from mobs import _fk_gait as fk  # noqa: E402

_RIG = fk.Rig(list(_REST.values()))
_CLAW_UP = {}


def _claw(pair: str, side: str):
    (o, s), = _REST[f"leg_{pair}_{side}_tip"].cubes
    return (o[0] + s[0] if side == "left" else o[0], o[1], o[2] + 0.5)


def _solve_leg(par, pair: str, side: str, target, guess=(0.0, 0.0, 0.0)):
    """Femur swing/lift and knee curl (tarsus follows at -0.6 x curl) that put the claw on
    ``target`` (geo point in model space); Newton on forward kinematics, GeckoLib maths."""
    name = f"leg_{pair}_{side}"
    claw = _claw(pair, side)

    def at(v):
        sw, li, cu = v
        m1 = fk._mul(par, _RIG.local(name, {"rotation": leg_rot(side, sw, li)}))
        m2 = fk._mul(m1, _RIG.local(name + "_lower", {"rotation": fold(side, cu)}))
        m3 = fk._mul(m2, _RIG.local(name + "_tip", {"rotation": fold(side, -0.6 * cu)}))
        return _RIG.point({"x": m3}, "x", claw) if False else fk._apply(m3, (-claw[0], claw[1], claw[2]))

    def err(v):
        q = at(v)
        return [-q[0] - target[0], q[1] - target[1], q[2] - target[2]]

    v = list(guess)
    for _ in range(14):
        e = err(v)
        if sum(abs(x) for x in e) < 1e-3:
            break
        J = []
        for k in range(3):
            w = list(v)
            w[k] += 0.5
            ek = err(w)
            J.append([(ek[i] - e[i]) / 0.5 for i in range(3)])
        # solve J^T columns: J[k][i] = d e_i / d v_k
        a = [[J[k][i] for k in range(3)] for i in range(3)]
        det = (a[0][0] * (a[1][1] * a[2][2] - a[1][2] * a[2][1]) - a[0][1] * (a[1][0] * a[2][2] - a[1][2] * a[2][0])
               + a[0][2] * (a[1][0] * a[2][1] - a[1][1] * a[2][0]))
        if abs(det) < 1e-9:
            break
        inv = [[(a[(j + 1) % 3][(i + 1) % 3] * a[(j + 2) % 3][(i + 2) % 3] - a[(j + 1) % 3][(i + 2) % 3] * a[(j + 2) % 3][(i + 1) % 3]) / det
                for j in range(3)] for i in range(3)]
        d = [-sum(inv[i][j] * e[j] for j in range(3)) for i in range(3)]
        n = max(1.0, max(abs(x) for x in d) / 12)
        v = [v[i] + d[i] / n for i in range(3)]
    return v, sum(abs(x) for x in err(v))


def walk(period: float = 0.25, steps: int = 16, stride: float = 9.0, duty: float = 0.5, lift: float = 2.6) -> dict:
    """Alternating tetrapod (L1 R2 L3 R4 against R1 L2 R3 L4) with a small back-to-front
    metachronal lag. Every claw is solved with forward kinematics: in stance it lies on the
    ground (y = 0) and moves straight back at the body's speed, in swing it lifts ~3 px and reaches
    forward. Stride 9 px in 0.125 s of stance: the claws sweep back at 72 model px/s, at render
    scale 0.7 that is 50.4 px/s = 3.15 blocks/s at playback rate 1.0. WebCaveSpiderEntity plays
    it at the measured ground speed / 3.15 (wander 3.19 b/s -> 1.01, chase 4.99 b/s -> 1.58)."""
    bones: dict = {
        "body": {"rotation": kf({i * period / steps: [0, 1.5 * math.sin(2 * math.pi * i / steps), 1.0 * math.sin(4 * math.pi * i / steps)]
                                 for i in range(steps + 1)}),
                 "position": kf({i * period / steps: [0, 0.15 * math.cos(4 * math.pi * i / steps), 0] for i in range(steps + 1)})},
        "abdomen": {"rotation": kf({i * period / steps: [1.5 * math.sin(4 * math.pi * i / steps + 1.2), -3 * math.sin(2 * math.pi * i / steps - 0.6), 0]
                                    for i in range(steps + 1)})},
        "palp_left": {"rotation": kf({0: [-6, 0, 0], period / 2: [4, 0, 0], period: [-6, 0, 0]})},
        "palp_right": {"rotation": kf({0: [4, 0, 0], period / 2: [-6, 0, 0], period: [4, 0, 0]})},
    }
    smp = fk.Sampler({"bones": bones})
    rest = _RIG.matrices({})
    worst = 0.0
    for k, pair in enumerate(PAIRS):
        for side in SIDES:
            phase0 = (0.0 if (pair, side) in GROUP_A else 0.5) + 0.05 * (3 - k)
            home = _RIG.point(rest, f"leg_{pair}_{side}_tip", _claw(pair, side))
            channels: dict = {}
            guess = (0.0, 0.0, 0.0)
            for i in range(steps + 1):
                t = i * period / steps
                ph = (i / steps - phase0) % 1.0
                if ph < duty:                                  # stance: claw on the ground, sweeping back
                    u = ph / duty
                    dz, dy = -stride / 2 + stride * u, 0.0
                else:                                          # swing: lift, reach forward, set down
                    u = (ph - duty) / (1 - duty)
                    dz, dy = stride / 2 - stride * _smooth(u), lift * math.sin(math.pi * u)
                mats = _RIG.matrices(smp(t))
                target = (home[0], dy + 0.45, home[2] + dz)    # claw edge 0.45 up: lowest corner at y ~ 0
                v, res = _solve_leg(mats["body"], pair, side, target, guess)
                for _ in range(2):                             # put the lowest claw corner exactly on dy
                    name = f"leg_{pair}_{side}"
                    pose = {name: {"rotation": leg_rot(side, v[0], v[1])}, name + "_lower": {"rotation": fold(side, v[2])},
                            name + "_tip": {"rotation": fold(side, -0.6 * v[2])}}
                    low = _RIG.lowest(_RIG.rechain(mats, pose, {name}), [name + "_tip"])[1]
                    target = (target[0], target[1] + dy - low, target[2])
                    v, res = _solve_leg(mats["body"], pair, side, target, v)
                worst = max(worst, res)
                guess = v
                sw, li, cu = v
                name = f"leg_{pair}_{side}"
                channels.setdefault(name, {})[t] = leg_rot(side, sw, li)
                channels.setdefault(name + "_lower", {})[t] = fold(side, cu)
                channels.setdefault(name + "_tip", {})[t] = fold(side, -0.6 * cu)
            for bone, keys in channels.items():
                bones[bone] = {"rotation": kf(keys)}
    WALK_RESIDUAL[0] = worst
    return {"loop": True, "animation_length": period, "bones": bones}


WALK_RESIDUAL = [0.0]


def _plant_legs(bones: dict, legs, length: float, step: float = 0.025) -> None:
    """Keep the claws of ``legs`` [(pair, side)] where they stand at rest while the body moves
    (FK solve at dense key times), in place."""
    smp = fk.Sampler({"bones": bones})
    rest = _RIG.matrices({})
    n = max(2, round(length / step))
    for pair, side in legs:
        name = f"leg_{pair}_{side}"
        home = _RIG.point(rest, name + "_tip", _claw(pair, side))
        chans: dict = {name: {}, name + "_lower": {}, name + "_tip": {}}
        guess = (0.0, 0.0, 0.0)
        for i in range(n + 1):
            t = length * i / n
            mats = _RIG.matrices(smp(t))
            v, _ = _solve_leg(mats["body"], pair, side, home, guess)
            guess = v
            chans[name][t] = leg_rot(side, v[0], v[1])
            chans[name + "_lower"][t] = fold(side, v[2])
            chans[name + "_tip"][t] = fold(side, -0.6 * v[2])
        for bone, keys in chans.items():
            bones[bone] = {"rotation": kf(keys)}


def _e(points: dict) -> dict:
    return fk.eased(points, 2)


def attack() -> dict:
    """Triggered as the bite lands (doHurtTarget): a quick rear-back (0.05 s), the lunge and the
    fang snap at 0.1 s with the front legs striking forward, follow-through, settle by 0.5 s. The
    six other claws stay planted."""
    z = [0, 0, 0]
    bones: dict = {
        "body": {"rotation": _e({0: z, 0.05: [-12, 0, 0], 0.1: [7, 0, 0], 0.2: [2, 0, 0], 0.5: z}),
                 "position": _e({0: z, 0.05: [0, 1.0, 0.8], 0.1: [0, -0.3, -2.4], 0.2: [0, 0, -1.0], 0.5: z})},
        "abdomen": {"rotation": _e({0: z, 0.05: [9, 0, 0], 0.12: [-5, 0, 0], 0.24: [2, 0, 0], 0.5: z})},
        "spinnerets": {"rotation": _e({0: z, 0.08: [8, 0, 0], 0.2: [-4, 0, 0], 0.5: z})},
        "fang_left": {"rotation": _e({0: z, 0.05: [-25, 0, -15], 0.1: [30, 0, 10], 0.22: [6, 0, 2], 0.5: z})},
        "fang_right": {"rotation": _e({0: z, 0.05: [-25, 0, 15], 0.1: [30, 0, -10], 0.22: [6, 0, -2], 0.5: z})},
        "palp_left": {"rotation": _e({0: z, 0.05: [-20, -12, 0], 0.1: [10, 0, 0], 0.26: [-3, 0, 0], 0.5: z})},
        "palp_right": {"rotation": _e({0: z, 0.05: [-20, 12, 0], 0.1: [10, 0, 0], 0.26: [-3, 0, 0], 0.5: z})},
        "head": {"rotation": _e({0: z, 0.05: [-4, 0, 0], 0.1: [5, 0, 0], 0.25: [0, 0, 0], 0.5: z})},
    }
    for side in SIDES:
        bones[f"leg_front_{side}"] = {"rotation": _e({0: leg_rot(side, 0, 0), 0.05: leg_rot(side, 6, 40),
                                                     0.1: leg_rot(side, 18, 28), 0.22: leg_rot(side, 8, 14), 0.36: leg_rot(side, 2, 5),
                                                     0.5: leg_rot(side, 0, 0)})}
        bones[f"leg_front_{side}_lower"] = {"rotation": _e({0: fold(side, 0), 0.05: fold(side, -20),
                                                           0.1: fold(side, 4), 0.22: fold(side, 2), 0.5: fold(side, 0)})}
    _plant_legs(bones, [(p, sd) for p in ("mid_front", "mid_back", "back") for sd in SIDES], 0.5)
    return {"animation_length": 0.5, "bones": bones}


def web_cast() -> dict:
    """WEB_CAST_ANIMATION_TICKS = 12 (0.6 s); the cast sound plays at the trigger. The abdomen
    snaps up (0.08 s), the spinnerets flick the silk out at 0.12 s, the hind legs comb it out in
    two pulls, then everything settles. Front and middle claws stay planted while the body tips."""
    z = [0, 0, 0]
    bones: dict = {
        "abdomen": {"rotation": _e({0: z, 0.08: [36, 0, 0], 0.14: [30, 0, 0], 0.4: [33, 0, 0], 0.6: z})},
        "spinnerets": {"rotation": _e({0: z, 0.08: [-22, 0, 0], 0.12: [14, 0, 0], 0.22: [-12, 0, 0], 0.32: [10, 0, 0],
                                       0.42: [-8, 0, 0], 0.6: z})},
        "body": {"rotation": _e({0: z, 0.08: [7, 0, 0], 0.4: [6, 0, 0], 0.6: z}),
                 "position": _e({0: z, 0.08: [0, -0.3, 0], 0.4: [0, -0.3, 0], 0.6: z})},
        "web_strand_left": {"rotation": _e({0: z, 0.12: [-40, 0, 0], 0.22: [-55, 0, 0], 0.34: [-35, 0, 0], 0.46: [-50, 0, 0], 0.6: z})},
        "web_strand_right": {"rotation": _e({0: z, 0.12: [-40, 0, 0], 0.22: [-55, 0, 0], 0.34: [-35, 0, 0], 0.46: [-50, 0, 0], 0.6: z})},
        "fang_left": {"rotation": _e({0: z, 0.1: [0, 0, -5], 0.6: z})},
        "fang_right": {"rotation": _e({0: z, 0.1: [0, 0, 5], 0.6: z})},
    }
    for side in SIDES:
        # the hind legs comb the silk out of the spinnerets (two pulls)
        bones[f"leg_back_{side}"] = {"rotation": _e({0: leg_rot(side, 0, 0), 0.1: leg_rot(side, -6, 16),
                                                    0.2: leg_rot(side, -16, 20), 0.3: leg_rot(side, -6, 16),
                                                    0.4: leg_rot(side, -16, 20), 0.6: leg_rot(side, 0, 0)})}
        bones[f"leg_back_{side}_lower"] = {"rotation": _e({0: fold(side, 0), 0.1: fold(side, 10), 0.2: fold(side, -6),
                                                          0.3: fold(side, 10), 0.4: fold(side, -6), 0.6: fold(side, 0)})}
    _plant_legs(bones, [(p, sd) for p in ("front", "mid_front", "mid_back") for sd in SIDES], 0.6)
    return {"animation_length": 0.6, "bones": bones}


def hurt() -> dict:
    """0.3 s: the body jolts back and sideways on planted claws, the front legs flinch up."""
    z = [0, 0, 0]
    bones: dict = {
        "body": {"rotation": _e({0: z, 0.06: [-7, 8, -3], 0.16: [3, -4, 1.5], 0.3: z}),
                 "position": _e({0: z, 0.06: [0, 0.4, 0.8], 0.16: [0, -0.2, -0.2], 0.3: z})},
        "abdomen": {"rotation": _e({0: z, 0.08: [9, -6, 0], 0.18: [-3, 3, 0], 0.3: z})},
        "fang_left": {"rotation": _e({0: z, 0.06: [-14, 0, -8], 0.3: z})},
        "fang_right": {"rotation": _e({0: z, 0.06: [-14, 0, 8], 0.3: z})},
    }
    for side in SIDES:
        bones[f"leg_front_{side}"] = {"rotation": _e({0: leg_rot(side, 0, 0), 0.06: leg_rot(side, -4, 18), 0.18: leg_rot(side, 0, 10),
                                                     0.3: leg_rot(side, 0, 0)})}
        bones[f"leg_front_{side}_lower"] = {"rotation": _e({0: fold(side, 0), 0.06: fold(side, 12), 0.3: fold(side, 0)})}
    _plant_legs(bones, [(p, sd) for p in ("mid_front", "mid_back", "back") for sd in SIDES], 0.3)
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
    clips = fk.close_ends({"idle": idle(), "walk": walk(), "attack": attack(), "web_cast": web_cast(),
                           "hurt": hurt(), "death": death()})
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
