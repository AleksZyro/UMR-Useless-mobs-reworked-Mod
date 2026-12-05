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


def _vec(v) -> list[float]:
    return list(v["vector"] if isinstance(v, dict) else v)


def _at(keys: dict, t: float) -> list[float]:
    ks = sorted((float(k), _vec(v)) for k, v in keys.items())
    if t <= ks[0][0]:
        return ks[0][1]
    for (t0, a), (t1, b) in zip(ks, ks[1:]):
        if t <= t1:
            f = (t - t0) / (t1 - t0) if t1 > t0 else 1.0
            return [x + (y - x) * f for x, y in zip(a, b)]
    return ks[-1][1]


def settle_into_loop(action: dict, loop: dict, window: float = 0.12, lead: float = 0.06, step: float = 0.02) -> None:
    """Make a one-shot start and end exactly on the first frame of ``loop`` (toolkit clips, in place).

    Used with ``umrActionsBlendIntoLoop`` (actions on the locomotion controller): after the action
    GeckoLib restarts the loop at frame 0 and blends there from the action's last pose, so an action
    that ends on that frame flows straight into the loop. Channels the loop animates and the action
    does not are held at the loop's first frame (otherwise they would snap to the rest pose while
    the action plays). Every other loop channel eases (smoothstep) out of the loop's first frame
    over the first ``lead`` seconds and back into it over the last ``window`` seconds, so the clip
    also still returns to its first pose (audit_clip_timing)."""
    length = float(action["animation_length"])
    t0 = max(0.0, length - window)
    t1 = min(lead, t0)
    for bone, chans in loop["bones"].items():
        for ch, keys in chans.items():
            if not isinstance(keys, dict) or not keys:
                continue
            target = _at(keys, 0.0)
            own = action["bones"].get(bone, {}).get(ch)
            if not isinstance(own, dict) or not own:
                action["bones"].setdefault(bone, {})[ch] = {"0": target, f"{length:.4g}": target}
                continue
            out = {k: _vec(v) for k, v in own.items() if t1 + 1e-6 < float(k) < t0 - 1e-6}
            for a_, b_, into in ((0.0, t1, False), (t0, length, True)):
                n = max(1, round((b_ - a_) / step))
                for i in range(n + 1):
                    t = a_ + (b_ - a_) * i / n
                    u = (t - a_) / (b_ - a_) if b_ > a_ else 1.0
                    w = u * u * (3 - 2 * u)
                    w = w if into else 1 - w
                    a = _at(own, t)
                    out[f"{t:.4g}"] = [round(x + (y - x) * w, 3) for x, y in zip(a, target)]
            action["bones"][bone][ch] = dict(sorted(out.items(), key=lambda kv: float(kv[0])))
