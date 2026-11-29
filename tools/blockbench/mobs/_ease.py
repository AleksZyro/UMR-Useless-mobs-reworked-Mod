"""Eased keyframes for hand-keyed action clips (void_reaper, rooted_husk, coral_drowned, witch_boss).

GeckoLib interpolates our keys linearly, so a sparse key dict moves at constant speed and stops dead
on every key (robotic). ``ease_kf`` passes a monotone cubic (Fritsch-Carlson) through the keys and
samples it every ``step`` seconds: motion eases out of and into every extreme or held pose, flows
through passing keys, and never overshoots a key (no new extremes, so poses stay where they were
authored). The authored keys are kept exactly.
"""
from __future__ import annotations

from umr_mob import kf


def _tangents(ts: list[float], vs: list[float]) -> list[float]:
    n = len(ts)
    d = [(vs[i + 1] - vs[i]) / (ts[i + 1] - ts[i]) for i in range(n - 1)]
    m = [0.0] * n
    for i in range(1, n - 1):
        if d[i - 1] * d[i] <= 0:
            m[i] = 0.0                                  # extreme or hold: ease in and out
        else:
            h0, h1 = ts[i] - ts[i - 1], ts[i + 1] - ts[i]
            w0, w1 = 2 * h1 + h0, h1 + 2 * h0           # weighted harmonic mean (monotone)
            m[i] = (w0 + w1) / (w0 / d[i - 1] + w1 / d[i])
    return m                                            # first and last key: start and stop at rest


def ease_points(points: dict, step: float = 0.05) -> dict:
    """Densify ``{t: [x, y, z]}`` along a monotone cubic through the keys."""
    ts = sorted(points)
    if len(ts) < 3 and all(points[t] == points[ts[0]] for t in ts):
        return dict(points)
    vals = [list(points[t]) for t in ts]
    dims = len(vals[0])
    tans = [_tangents(ts, [v[k] for v in vals]) for k in range(dims)]
    out = {t: list(points[t]) for t in ts}
    for i in range(len(ts) - 1):
        t0, t1 = ts[i], ts[i + 1]
        h = t1 - t0
        n = max(1, round(h / step))
        for j in range(1, n):
            s = j / n
            h00, h10 = 2 * s ** 3 - 3 * s ** 2 + 1, s ** 3 - 2 * s ** 2 + s
            h01, h11 = -2 * s ** 3 + 3 * s ** 2, s ** 3 - s ** 2
            out[round(t0 + s * h, 4)] = [h00 * vals[i][k] + h10 * h * tans[k][i] + h01 * vals[i + 1][k]
                                         + h11 * h * tans[k][i + 1] for k in range(dims)]
    return out


def ease_kf(points: dict, step: float = 0.05) -> dict:
    return kf(ease_points(points, step))


def ease_track(track: dict, step: float = 0.05) -> dict:
    """Ease every channel of a bone track built with ``kf`` (string time keys)."""
    out = {}
    for ch, keys in track.items():
        if isinstance(keys, dict) and len(keys) > 2:
            out[ch] = ease_kf({float(t): v for t, v in keys.items()}, step)
        else:
            out[ch] = keys
    return out


def ease_clip_bones(bones: dict, step: float = 0.05, skip: tuple = ()) -> dict:
    return {name: (track if name in skip else ease_track(track, step)) for name, track in bones.items()}


def warp_time(t: float, pts) -> float:
    """Piecewise-linear time remap through ``pts`` ((old, new), ...), e.g. to move a hit key."""
    for (a, wa), (b, wb) in zip(pts, pts[1:]):
        if a <= t <= b:
            return round(wa + (wb - wa) * (t - a) / (b - a), 4)
    return t


def warp_clip_bones(bones: dict, pts) -> dict:
    return {b: {ch: ({f"{warp_time(float(t), pts):.4g}": v for t, v in keys.items()} if isinstance(keys, dict) else keys)
                for ch, keys in tr.items()} for b, tr in bones.items()}


def lag_bones(bones: dict, prefixes: tuple, lag: float, end: float) -> dict:
    """Overlapping action: the inner keys of secondary bones (cloth, hair, props) are shifted
    ``lag`` seconds later (first and last key stay), so they trail the body by a frame or two."""
    out = {}
    for b, tr in bones.items():
        if not b.startswith(prefixes):
            out[b] = tr
            continue
        new = {}
        for ch, keys in tr.items():
            if not isinstance(keys, dict):
                new[ch] = keys
                continue
            ts = sorted(float(t) for t in keys)
            moved = {}
            for t in ts:
                v = keys[f"{t:.4g}"] if f"{t:.4g}" in keys else next(keys[k] for k in keys if float(k) == t)
                tt = t if t in (ts[0], ts[-1]) else min(round(t + lag, 4), end - 0.03)
                moved[tt] = v
            new[ch] = {f"{t:.4g}": moved[t] for t in sorted(moved)}
        out[b] = new
    return out
