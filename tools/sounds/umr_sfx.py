"""Small deterministic sound synthesis kit for UMR mob sounds (numpy + soundfile only).

Building blocks:
- ``voice``: an animal voice built additively from harmonics of a moving pitch, weighted by
  moving formant peaks (meows, growls, squeaks, groans).
- ``shaped``: noise coloured in the frequency domain (hiss, water, wind, wood grain).
- ``chirp``, ``clicks``: sweeps and short transients (echolocation, mandibles, ice ticks).
- ``reverb``: convolution with a decaying noise tail (cave, water, open air).
Everything is seeded, so a build always produces the same files.
"""
from __future__ import annotations

from pathlib import Path

import numpy as np

RATE = 44_100


def rng(seed: int) -> np.random.Generator:
    return np.random.default_rng(seed)


def n_samples(dur: float) -> int:
    return max(1, int(dur * RATE))


def timeline(dur: float) -> np.ndarray:
    return np.arange(n_samples(dur)) / RATE


def curve(points: list[tuple[float, float]], dur: float) -> np.ndarray:
    """Piecewise-linear control curve over ``dur`` from (time fraction, value) points."""
    t = np.linspace(0.0, 1.0, n_samples(dur))
    xs, ys = zip(*points)
    return np.interp(t, xs, ys)


def env(dur: float, attack: float = 0.01, release: float = 0.2, power: float = 1.0) -> np.ndarray:
    """Rise over ``attack`` seconds, hold, then fall over ``release`` seconds with a curved tail."""
    n = n_samples(dur)
    e = np.ones(n, dtype=np.float64)
    a = min(n, max(1, int(attack * RATE)))
    r = min(n - a, max(1, int(release * RATE)))
    e[:a] = np.linspace(0.0, 1.0, a) ** 0.7
    if r > 0:
        e[n - r:] *= np.linspace(1.0, 0.0, r) ** (1.0 + power)
    return e


def decay(dur: float, rate: float, attack: float = 0.003) -> np.ndarray:
    t = timeline(dur)
    a = np.minimum(1.0, t / max(attack, 1e-4))
    return a * np.exp(-t * rate)


def voice(f0: np.ndarray, formants: list[tuple[np.ndarray | float, float, float]], seed: int,
          jitter: float = 0.01, breath: float = 0.08, harmonics: int = 48, tilt: float = 1.0) -> np.ndarray:
    """Additive voice: harmonics k*f0 weighted by Gaussian formant peaks (centre, width, gain).
    ``tilt`` > 1 gives a darker, softer source; jitter adds natural pitch wobble."""
    g = rng(seed)
    n = len(f0)
    wob = np.cumsum(g.normal(0, 1, n))
    wob = (wob - np.convolve(wob, np.ones(2000) / 2000, mode="same")) / 400.0
    f = f0 * (1.0 + jitter * np.clip(wob, -3, 3))
    phase = 2 * np.pi * np.cumsum(f) / RATE
    out = np.zeros(n)
    for k in range(1, harmonics + 1):
        fk = f * k
        if np.min(fk) > RATE / 2 - 500:
            break
        gain = np.zeros(n)
        for centre, width, amp in formants:
            c = centre if isinstance(centre, np.ndarray) else np.full(n, centre)
            gain += amp * np.exp(-0.5 * ((fk - c) / width) ** 2)
        gain *= (1.0 / k ** (0.5 * tilt)) * (fk < RATE / 2 - 500)
        out += gain * np.sin(k * phase + g.uniform(0, 2 * np.pi))
    if breath:
        centre = np.mean(formants[0][0]) if isinstance(formants[0][0], np.ndarray) else formants[0][0]
        air = shaped((n + 2) / RATE, [(centre, formants[0][1] * 3, 1.0)], seed + 7)[:n]  # exact length, never off by one
        out += breath * air * np.std(out) * 4
    return out


def white(dur: float, seed: int) -> np.ndarray:
    return rng(seed).normal(0.0, 1.0, n_samples(dur))


def shaped(dur: float, bands: list[tuple[float, float, float]], seed: int, lowpass: float | None = None) -> np.ndarray:
    """Noise with a spectrum made of Gaussian bands (centre Hz, width Hz, gain)."""
    x = white(dur, seed)
    spec = np.fft.rfft(x)
    freqs = np.fft.rfftfreq(len(x), 1.0 / RATE)
    h = np.zeros_like(freqs)
    for centre, width, gain in bands:
        h += gain * np.exp(-0.5 * ((freqs - centre) / width) ** 2)
    if lowpass:
        h *= 1.0 / (1.0 + (freqs / lowpass) ** 4)
    y = np.fft.irfft(spec * h, n=len(x))
    return y / (np.std(y) + 1e-12)


def lowpass(x: np.ndarray, cutoff: float, order: int = 4) -> np.ndarray:
    spec = np.fft.rfft(x)
    freqs = np.fft.rfftfreq(len(x), 1.0 / RATE)
    return np.fft.irfft(spec / (1.0 + (freqs / cutoff) ** order), n=len(x))


def highpass(x: np.ndarray, cutoff: float, order: int = 4) -> np.ndarray:
    spec = np.fft.rfft(x)
    freqs = np.fft.rfftfreq(len(x), 1.0 / RATE)
    return np.fft.irfft(spec * (1.0 - 1.0 / (1.0 + (freqs / cutoff) ** order)), n=len(x))


def chirp(f_start: float, f_end: float, dur: float, curve_power: float = 1.0) -> np.ndarray:
    t = np.linspace(0.0, 1.0, n_samples(dur))
    f = f_start + (f_end - f_start) * t ** curve_power
    return np.sin(2 * np.pi * np.cumsum(f) / RATE)


def tone(freq: np.ndarray | float, dur: float, partials: list[tuple[float, float, float]] = ((1, 1, 0),)) -> np.ndarray:
    """Bell or string tone: partials (ratio, gain, decay per second)."""
    t = timeline(dur)
    f = freq if isinstance(freq, np.ndarray) else np.full(len(t), freq)
    phase = 2 * np.pi * np.cumsum(f) / RATE
    return sum(g * np.sin(r * phase) * np.exp(-d * t) for r, g, d in partials)


def clicks(dur: float, times: list[float], freq: float, seed: int, width: float = 0.006, sharp: float = 900.0) -> np.ndarray:
    out = np.zeros(n_samples(dur))
    g = rng(seed)
    for at in times:
        s = int(at * RATE)
        w = int(width * RATE)
        if s + w > len(out):
            continue
        lt = np.arange(w) / RATE
        f = freq * g.uniform(0.85, 1.15)
        out[s:s + w] += np.sin(2 * np.pi * f * lt) * np.exp(-lt * sharp) * g.uniform(0.6, 1.0)
    return out


def place(dur: float, part: np.ndarray, at: float, gain: float = 1.0) -> np.ndarray:
    out = np.zeros(n_samples(dur))
    s = int(at * RATE)
    e = min(len(out), s + len(part))
    out[s:e] += part[:e - s] * gain
    return out


def mix(*parts: np.ndarray) -> np.ndarray:
    """Sum signals of different lengths (a reverb makes its input longer)."""
    out = np.zeros(max(len(p) for p in parts))
    for p in parts:
        out[:len(p)] += p
    return out


def reverb(x: np.ndarray, seconds: float, mix: float, seed: int, damp: float = 3000.0) -> np.ndarray:
    """Convolution with a decaying, darkened noise tail; the output is longer by the tail."""
    tail = white(seconds, seed) * np.exp(-timeline(seconds) * (6.9 / seconds))
    tail = lowpass(tail, damp, 2)
    tail[: int(0.004 * RATE)] = 0.0
    tail /= np.sqrt(np.sum(tail ** 2)) + 1e-12
    n = len(x) + len(tail)
    wet = np.fft.irfft(np.fft.rfft(x, n) * np.fft.rfft(tail, n), n=n)
    dry = np.concatenate([x, np.zeros(len(tail))])
    return dry * (1.0 - mix) + wet * mix * (np.std(x) / (np.std(wet) + 1e-12))


def underwater(x: np.ndarray, seed: int) -> np.ndarray:
    """Muffled and slightly wavering, like sound under water."""
    t = np.arange(len(x)) / RATE
    wobble = 1.0 + 0.04 * np.sin(2 * np.pi * 3.3 * t + rng(seed).uniform(0, 6))
    return lowpass(x, 1400, 3) * wobble


def finish(x: np.ndarray, peak: float = 0.84, fade: float = 0.012) -> np.ndarray:
    """Remove DC, short fades at both ends, normalise to ``peak`` (never clipping)."""
    x = x - np.mean(x)
    f = min(len(x) // 4, int(fade * RATE))
    if f > 0:
        x[:f] *= np.linspace(0, 1, f)
        x[-f:] *= np.linspace(1, 0, f)
    m = float(np.max(np.abs(x)))
    if m <= 0:
        raise ValueError("silent sound")
    return x / m * peak


def save(path: Path, x: np.ndarray) -> None:
    import soundfile as sf
    path.parent.mkdir(parents=True, exist_ok=True)
    sf.write(path, finish(x).astype(np.float32), RATE, format="OGG", subtype="VORBIS")
