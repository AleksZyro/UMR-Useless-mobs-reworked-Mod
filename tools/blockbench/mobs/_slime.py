"""Shared jelly-cube slime: one 16x14x16 body (same footprint as the old models, so the
renderer's size scaling and the King Slime crown placement stay valid) painted as layered
jelly with an inner core, big eyes and a mouth. Clip contract: idle, jump, land, death.
"""
from __future__ import annotations

import math

from umr_mob import Bone, box, clip, kf


def bones() -> list[Bone]:
    return [Bone("root", None, (0, 0, 0)),
            Bone("body", "root", (0, 7, 0), cubes=[box(-8, 0, -8, 16, 14, 16)])]


def painter(ramp: list[str], core: str, eye: str, eye_glow: bool, sparkle: str | None = None):
    """ramp dark -> light (5). Outer rim lighter, inner core darker square, face on north."""
    def paint(p, cube, name):
        f = p.shade(cube, ramp)
        for key, r in f.items():
            x0, y0, w, h = r
            # jelly rim: 1 px light frame, darker inner core block
            for dy in range(h):
                for dx in range(w):
                    if dx in (0, w - 1) or dy in (0, h - 1):
                        p.px(r, dx, dy, ramp[4] if key != "down" else ramp[2])
                    elif 3 <= dx < w - 3 and 3 <= dy < h - 3 and key != "up":
                        p.px(r, dx, dy, core)
            if sparkle:
                p.speckle(r, [sparkle], every=4, seed=x0)
            for dx, dy in ((2, 1), (3, 1), (2, 2)):  # glossy highlight
                p.px(r, dx, dy, "#ffffff")
        r = f["north"]
        w, h = r[2], r[3]
        for ex in (3, w - 6):  # big eyes
            for oy in range(3):
                for ox in range(3):
                    p.px(r, ex + ox, 4 + oy, eye, glow=eye_glow)
            p.px(r, ex, 4, "#ffffff", glow=eye_glow)
        for dx in range(w // 2 - 2, w // 2 + 2):
            p.px(r, dx, 10, ramp[0])  # mouth
    return paint


PIVOT = 7.0  # body pivot height; scale keys are paired with a position so the bottom stays on the ground


def _ease(mode: str, a: float) -> float:
    a = min(max(a, 0.0), 1.0)
    if mode == "in":      # accelerate (falling, collapsing)
        return a * a
    if mode == "out":     # decelerate (rebound, settle)
        return 1 - (1 - a) * (1 - a)
    if mode == "lin":
        return a
    return 0.5 - 0.5 * math.cos(math.pi * a)  # "io"


def track(points: list, step: float = 0.025) -> dict[float, list[float]]:
    """Eased key poses -> dense linear keys (GeckoLib interpolates linearly). points: (t, value, ease of
    the segment that ends at this key)."""
    pts = sorted(points, key=lambda q: q[0])
    end = pts[-1][0]
    grid = sorted({round(q[0], 4) for q in pts} | {round(i * step, 4) for i in range(int(end / step) + 1)})
    out = {}
    for t in grid:
        if t > end + 1e-9:
            continue
        for k in range(1, len(pts)):
            t0, v0 = pts[k - 1][0], pts[k - 1][1]
            t1, v1, mode = pts[k][0], pts[k][1], (pts[k][2] if len(pts[k]) > 2 else "io")
            if t <= t1 + 1e-9:
                f = _ease(mode, (t - t0) / max(1e-9, t1 - t0))
                out[t] = [a + (b - a) * f for a, b in zip(v0, v1)]
                break
        else:
            out[t] = list(pts[0][1]) if t <= pts[0][0] else list(pts[-1][1])
    return out


def vol(y: float) -> list[float]:
    side = (1 / y) ** 0.5
    return [side, y, side]


def body_channels(scale_pts: list, rot_pts: list, step: float = 0.025, pivot: float = PIVOT) -> dict:
    """Scale (bottom-anchored) + rotation on one shared time grid so other bones (the King's crown) can
    be derived key by key."""
    sc = track(scale_pts, step)
    rt = track(rot_pts, step)
    times = sorted(set(sc) | set(rt))
    sc = {t: _at(sc, t) for t in times}
    rt = {t: _at(rt, t) for t in times}
    out = {"scale": kf(sc), "rotation": kf(rt)}
    if pivot:
        out["position"] = kf({t: [0, pivot * (v[1] - 1), 0] for t, v in sc.items()})
    return out


def _at(keys: dict, t: float) -> list[float]:
    ts = sorted(keys)
    if t <= ts[0]:
        return keys[ts[0]]
    for a, b in zip(ts, ts[1:]):
        if t <= b:
            f = (t - a) / max(1e-9, b - a)
            return [x + (y - x) * f for x, y in zip(keys[a], keys[b])]
    return keys[ts[-1]]


def clips(weight: float = 1.0, pivot: float = PIVOT, puddle: float = 1.9) -> dict:
    """Jelly physics, volume-preserving squash and stretch anchored at the bottom face.

    The entity controller plays ``jump`` while airborne (loop) and ``land`` once on touchdown before
    ``idle`` loops (KingSlimeEntity / CelestialSlimeEntity IDLE_ANIM = land -> idle, 2-tick blends).
    jump: launch stretch -> rounder at the apex -> elongates again while falling (seamless loop for long
    falls). land: contact -> impact squash -> overshoot rebound -> damped wobble -> rest. ``weight`` > 1
    slows the settle and shrinks the overshoot (the big King Slime). ``pivot``: height of the body bone's
    pivot above its bottom face in the geometry the clips play on (King runtime 7, Celestial runtime 0).
    ``puddle``: how far the dead jelly spreads (the King is rendered 2.5-4x, so it spreads less)."""
    w, pd = weight, puddle
    a = 1 / w  # overshoot amplitude factor
    idle = {"body": body_channels(
        [(i * 2.0 / 16, vol(1 - 0.045 * math.sin(2 * math.pi * i / 16) - 0.012 * math.sin(4 * math.pi * i / 16)), "lin")
         for i in range(17)],
        [(i * 2.0 / 16, [1.0 * math.sin(4 * math.pi * i / 16), 0, 1.4 * math.sin(2 * math.pi * i / 16)], "lin")
         for i in range(17)], step=0.125, pivot=pivot)}
    jl = 0.6
    jump = {"body": body_channels(
        [(0, vol(1 + 0.2 * a)), (0.1, vol(1 + 0.28 * a), "out"), (0.28, vol(1.04), "io"),
         (0.44, vol(1 + 0.12 * a), "in"), (jl, vol(1 + 0.2 * a), "io")],
        [(0, [-3, 0, 0]), (0.1, [-4, 0, 0], "out"), (0.28, [0, 0, 0]), (0.44, [3, 0, 0]), (jl, [-3, 0, 0])], pivot=pivot)}
    T = lambda t: round(t * w, 4)
    land = {"body": body_channels(
        [(0, vol(1)), (T(0.07), vol(1 - 0.4 * min(1, 0.9 * w)), "in"), (T(0.12), vol(1 - 0.42 * min(1, 0.9 * w)), "lin"),
         (T(0.23), vol(1 + 0.16 * a), "out"), (T(0.33), vol(1 - 0.1 * a)), (T(0.43), vol(1 + 0.05 * a)),
         (T(0.52), vol(1 - 0.02 * a)), (T(0.6), vol(1), "out")],
        [(0, [0, 0, 0]), (T(0.07), [3, 0, 0], "in"), (T(0.23), [-2.5, 0, 1.5], "out"), (T(0.33), [1.2, 0, -1]),
         (T(0.43), [-0.5, 0, 0.5]), (T(0.6), [0, 0, 0], "out")], pivot=pivot)}
    death = {"body": body_channels(
        [(0, vol(1)), (0.1, vol(1.12), "out"), (0.2, vol(0.9)), (0.3, vol(1.05)),
         (0.55, [1 + 0.5 * (pd - 1), 0.42, 1 + 0.5 * (pd - 1)], "in"), (0.68, [pd + 0.05, 0.19 / pd, pd + 0.05], "in"),
         (0.8, [pd - 0.1, 0.32 / pd, pd - 0.1], "out"), (1.0, [pd, 0.13 / pd, pd], "io")],
        [(0, [0, 0, 0]), (0.1, [0, 0, 3.5], "out"), (0.2, [0, 0, -3]), (0.3, [0, 0, 1.5]), (0.55, [0, 0, 0])], pivot=pivot)}
    return {"idle": clip(2.0, idle, loop=True), "jump": clip(jl, jump, loop=True), "land": clip(T(0.6), land),
            "death": clip(1.0, death, loop="hold_on_last_frame")}
