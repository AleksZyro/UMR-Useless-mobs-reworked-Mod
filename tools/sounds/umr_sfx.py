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


PEAK_CEILING = 0.84          # -1.5 dBFS sample peak before encoding; Vorbis overshoot stays below -1 dBFS
SILENCE_DB = -48.0           # tail below this (dBFS, after levelling) is inaudible in game and is trimmed;
                             # 2 dB above the -50 dBFS audit line because Vorbis noise lifts faint tails
SILENCE_PAD = 0.05           # keep this much after the last audible sample and fade through it
LEADING_KEEP = 0.15          # leading silence longer than this is cut down to it (intended pauses stay)


def _biquad_response(b: list[float], a: list[float], w: np.ndarray) -> np.ndarray:
    z = np.exp(-1j * w)
    return (b[0] + b[1] * z + b[2] * z * z) / (a[0] + a[1] * z + a[2] * z * z)


def k_weighted(x: np.ndarray, rate: int = RATE) -> np.ndarray:
    """ITU-R BS.1770 K-weighting (high-shelf + RLB high-pass), applied in the frequency domain."""
    f0, gain_db, q = 1681.974450955533, 3.999843853973347, 0.7071752369554196
    k = np.tan(np.pi * f0 / rate)
    vh = 10 ** (gain_db / 20)
    vb = vh ** 0.4996667741545416
    a0 = 1 + k / q + k * k
    shelf_b = [(vh + vb * k / q + k * k) / a0, 2 * (k * k - vh) / a0, (vh - vb * k / q + k * k) / a0]
    shelf_a = [1.0, 2 * (k * k - 1) / a0, (1 - k / q + k * k) / a0]
    f0, q = 38.13547087602444, 0.5003270373238773
    k = np.tan(np.pi * f0 / rate)
    a0 = 1 + k / q + k * k
    hp_b = [1.0, -2.0, 1.0]
    hp_a = [1.0, 2 * (k * k - 1) / a0, (1 - k / q + k * k) / a0]
    n = len(x)
    nfft = 1 << int(np.ceil(np.log2(n + rate)))  # zero padding so the filter tail does not wrap around
    w = np.pi * np.arange(nfft // 2 + 1) / (nfft // 2)
    h = _biquad_response(shelf_b, shelf_a, w) * _biquad_response(hp_b, hp_a, w)
    return np.fft.irfft(np.fft.rfft(x, nfft) * h, nfft)[:n]


def loudness(x: np.ndarray, rate: int = RATE) -> float:
    """Approximate integrated loudness in LUFS (BS.1770: 400 ms blocks, 75 % overlap, -70 / -10 LU gates).
    Sounds shorter than one block are measured as a single block."""
    y = k_weighted(np.asarray(x, dtype=np.float64), rate)
    block, hop = int(0.4 * rate), int(0.1 * rate)
    if len(y) < block:
        powers = np.array([np.mean(y ** 2)])
    else:
        powers = np.array([np.mean(y[s:s + block] ** 2) for s in range(0, len(y) - block + 1, hop)])
    powers = powers + 1e-20
    levels = -0.691 + 10 * np.log10(powers)
    gated = powers[levels > -70]
    if len(gated) == 0:
        return -99.0
    relative = -0.691 + 10 * np.log10(np.mean(gated)) - 10
    final = powers[(levels > -70) & (levels > relative)]
    return float(-0.691 + 10 * np.log10(np.mean(final if len(final) else gated)))


def trim_silence(x: np.ndarray, threshold: float) -> tuple[np.ndarray, bool]:
    """Cut an inaudible tail (and an over-long silent lead-in) below the absolute ``threshold``,
    keeping a short pad. Returns the trimmed signal and whether the end was cut."""
    audible = np.nonzero(np.abs(x) > threshold)[0]
    if len(audible) == 0:
        raise ValueError("silent sound")
    start = max(0, audible[0] - int(LEADING_KEEP * RATE))
    end = min(len(x), audible[-1] + 1 + int(SILENCE_PAD * RATE))
    return x[start:end].copy(), end < len(x)


def finish(x: np.ndarray, target_lufs: float | None = None, peak: float = PEAK_CEILING,
           fade: float = 0.012) -> np.ndarray:
    """Remove DC, set the level, trim inaudible silence, fade both ends (no clicks), set the level again.
    With ``target_lufs`` the sound is gained to that integrated loudness, but never above the
    ``peak`` ceiling; without it, it is peak-normalised to ``peak`` (old behaviour). The silence
    threshold is absolute (SILENCE_DB dBFS) because it is applied after the level is set."""
    x = np.asarray(x, dtype=np.float64)
    x = x - np.mean(x)
    x = _level(x, target_lufs, peak)  # first pass sets the level the silence threshold refers to
    f = min(len(x) // 4, int(fade * RATE))
    if f > 0:
        x[:f] *= np.linspace(0, 1, f)
    for rnd in range(2):  # trimming and fades shift loudness/peak a little, so trim and level twice
        x, cut_tail = trim_silence(x, 10 ** (SILENCE_DB / 20))
        if rnd and not cut_tail:
            break  # the end is already faded; fading it again would only steepen it
        x = x - np.mean(x)
        f = min(len(x) // 4, int(fade * RATE))
        if f > 0:
            x[-f:] *= np.linspace(1, 0, f)
        tail = min(len(x) // 4, int(SILENCE_PAD * RATE))
        if cut_tail and tail > f:  # the padded tail fades out smoothly instead of stopping on reverb noise
            x[-tail:] *= np.linspace(1, 0, tail) ** 2
        x = _level(x, target_lufs, peak)
    return x


def _level(x: np.ndarray, target_lufs: float | None, peak: float) -> np.ndarray:
    m = float(np.max(np.abs(x)))
    if m <= 0:
        raise ValueError("silent sound")
    if target_lufs is None:
        return x / m * peak
    return x * min(10 ** ((target_lufs - loudness(x)) / 20), peak / m)


def write_ogg(path: Path, x: np.ndarray, max_peak_db: float = -1.05) -> np.ndarray:
    """Write mono 44.1 kHz OGG Vorbis and read it back: if encoding pushed a peak over ``max_peak_db``
    (dense, bright sounds can overshoot), lower the gain by the overshoot and write again."""
    import soundfile as sf
    path.parent.mkdir(parents=True, exist_ok=True)
    out = np.asarray(x, dtype=np.float32)
    for _ in range(4):
        sf.write(path, out, RATE, format="OGG", subtype="VORBIS")
        decoded, _rate = sf.read(path)
        over = 20 * np.log10(float(np.max(np.abs(decoded))) + 1e-12) - max_peak_db
        if over <= 0:
            break
        out = (out * 10 ** (-(over + 0.1) / 20)).astype(np.float32)
    return out


def save(path: Path, x: np.ndarray, target_lufs: float | None = None) -> np.ndarray:
    """Finish and write the sound as mono 44.1 kHz OGG Vorbis; returns the finished samples."""
    return write_ogg(path, finish(x, target_lufs))
