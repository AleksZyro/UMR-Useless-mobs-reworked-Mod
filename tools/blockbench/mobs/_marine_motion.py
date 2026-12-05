"""Shared motion helpers for the marine mobs (giant/living/glow squid, octopus, living axolotl).

GeckoLib interpolates keys linearly, so every eased curve is baked here into keys one game tick
(0.05 s) apart: ``env`` builds an eased scalar envelope from sparse keys, ``track`` samples a vector
function densely over a clip, ``damped`` gives the follow-through wobble of a trailing appendage.
"""
from __future__ import annotations

import math
from typing import Callable, Sequence

from umr_mob import kf

TICK = 0.05


def ease(u: float, mode: str = "io") -> float:
    u = min(1.0, max(0.0, u))
    if mode == "lin":
        return u
    if mode == "in":
        return u * u
    if mode == "out":
        return 1 - (1 - u) ** 2
    if mode == "snap":  # very fast start, long settle (jets, strikes)
        return 1 - (1 - u) ** 3
    if mode == "back":  # overshoots ~8 % and settles
        c = 1.70158
        return 1 + (c + 1) * (u - 1) ** 3 + c * (u - 1) ** 2
    return u * u * (3 - 2 * u)


def env(keys: Sequence[tuple], period: float | None = None) -> Callable[[float], float]:
    """Piecewise eased scalar. ``keys``: (t, value[, mode]) where mode eases INTO that key.
    With ``period`` the time wraps (loop envelopes; first and last key should match)."""
    ks = sorted((k[0], k[1], k[2] if len(k) > 2 else "io") for k in keys)

    def f(t: float) -> float:
        if period:
            t %= period
        if t <= ks[0][0]:
            return ks[0][1]
        for (t0, v0, _), (t1, v1, m) in zip(ks, ks[1:]):
            if t <= t1:
                return v0 + (v1 - v0) * ease((t - t0) / (t1 - t0), m) if t1 > t0 else v1
        return ks[-1][1]
    return f


def damped(t: float, freq: float = 2.0, decay: float = 4.0) -> float:
    """Follow-through wobble that starts at t = 0 (0 before), e.g. a tentacle tip after a jet."""
    if t <= 0:
        return 0.0
    return math.exp(-decay * t) * math.sin(2 * math.pi * freq * t)


def thin(points: list[tuple[float, list[float]]], tol: float = 0.04) -> dict:
    """Drop keys that linear interpolation between the kept neighbours reproduces within ``tol``
    (degrees or pixels; a scale channel uses tol / 25). First and last keys always stay."""
    if all(abs(c - 1) < 0.2 for c in points[0][1]) and all(0.3 < c < 3 for _, v in points for c in v):
        tol /= 25

    def fits(a: int, b: int) -> bool:
        (ta, va), (tb, vb) = points[a], points[b]
        for m in range(a + 1, b):
            tm, vm = points[m]
            u = (tm - ta) / (tb - ta)
            if any(abs(x + (y - x) * u - z) > tol for x, y, z in zip(va, vb, vm)):
                return False
        return True

    kept, anchor = [0], 0
    for j in range(2, len(points)):
        if not fits(anchor, j):
            anchor = j - 1
            kept.append(anchor)
    kept.append(len(points) - 1)
    return kf({points[i][0]: points[i][1] for i in sorted(set(kept))})


def track(length: float, fn: Callable[[float], list[float]], step: float = TICK) -> dict:
    """Keys of ``fn(t)`` every ``step`` seconds over the clip, both ends included."""
    n = max(1, round(length / step))
    return thin([(i * length / n, [round(v, 3) for v in fn(i * length / n)]) for i in range(n + 1)])


def loop_track(length: float, fn: Callable[[float], list[float]], step: float = TICK) -> dict:
    """Like ``track`` for a loop: the last key repeats the first exactly (no pop at the seam)."""
    n = max(1, round(length / step))
    return thin([(i * length / n, [round(v, 3) for v in fn((i % n) * length / n)]) for i in range(n + 1)])


def venv(keys: Sequence[tuple], period: float | None = None) -> Callable[[float], list[float]]:
    """Vector version of ``env``: keys (t, [x, y, z][, mode]); eased component-wise."""
    ks = sorted(((k[0], list(k[1]), k[2] if len(k) > 2 else "io") for k in keys), key=lambda k: k[0])

    def f(t: float) -> list[float]:
        if period:
            t %= period
        if t <= ks[0][0]:
            return list(ks[0][1])
        for (t0, v0, _), (t1, v1, m) in zip(ks, ks[1:]):
            if t <= t1:
                e = ease((t - t0) / (t1 - t0), m) if t1 > t0 else 1.0
                return [a + (b - a) * e for a, b in zip(v0, v1)]
        return list(ks[-1][1])
    return f


def vadd(*vs: Sequence[float]) -> list[float]:
    return [sum(c) for c in zip(*vs)]


def vscale(v: Sequence[float], s: float) -> list[float]:
    return [c * s for c in v]
