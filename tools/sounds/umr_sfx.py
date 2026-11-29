"""Small deterministic sound synthesis kit for UMR mob sounds (numpy + soundfile only).

Owner brief: Minecraft-like but upgraded - organic creature and material sounds, never an instrument,
a bell or a struck metal plate. So nothing here makes a pure or sustained tone. Building blocks:

- ``creature_voice``: a throat - a jittery, shimmering glottal pulse train with aspiration noise (and
  optional vocal fry / growl roughness) through moving formant resonances (meows, growls, groans, squeaks).
- ``shaped``: noise coloured by broad bands (breath, hiss, wind, water, wood grain).
- ``moving_band``: noise through a band that moves over time (whooshes, swishes, inhales, gulps).
- ``tick`` / ``ticks`` / ``rattle`` / ``crackle``: short noise bursts through low-Q bands, decaying in
  milliseconds (clicks, mandibles, bone knocks, cracks, frost) - no sine partials.
- ``creak``: stick-slip friction - an irregular impulse train through heavily damped wood bands.
- ``thud``: a low-passed noise burst with a fast decay (footfalls, impacts, body hits).
- ``bubbles`` / ``gurgle`` / ``squelch`` / ``splash``: water and gel; a bubble is a 5-20 ms damped
  rising blip inside noise (the only sine, and it is gone before it can ring).
- ``reverb``: a short noise-tail room (no metallic comb filters).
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


def fit(x: np.ndarray, dur: float) -> np.ndarray:
    """Cut or zero-pad ``x`` to exactly ``dur`` seconds."""
    n = n_samples(dur)
    out = np.zeros(n)
    m = min(n, len(x))
    out[:m] = x[:m]
    return out


def norm(x: np.ndarray) -> np.ndarray:
    return x / (np.std(x) + 1e-12)


def white(dur: float, seed: int) -> np.ndarray:
    return rng(seed).normal(0.0, 1.0, n_samples(dur))


def shaped(dur: float, bands: list[tuple[float, float, float]], seed: int, lowpass: float | None = None) -> np.ndarray:
    """Noise with a spectrum made of Gaussian bands (centre Hz, width Hz, gain). Keep widths broad
    (about a third of the centre or more): a very narrow band of noise starts to sound like a tone."""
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


def smooth_noise(dur: float, seed: int, rate: float) -> np.ndarray:
    """A slow random control signal (about ``rate`` Hz), zero mean, unit deviation."""
    return norm(lowpass(white(dur, seed), rate, 2))


# ---------------------------------------------------------------- time-varying filtering (STFT)
_N_FFT, _HOP = 1024, 256


def stft_filter(x: np.ndarray, gain) -> np.ndarray:
    """Filter ``x`` with a magnitude response that may change over time.
    ``gain(times, freqs)`` gets the frame centre times (s, shape (F, 1)) and bin frequencies (shape (1, B))
    and returns the gain per frame and bin (broadcastable to (F, B))."""
    n = len(x)
    pad = np.concatenate([np.zeros(_N_FFT), x, np.zeros(2 * _N_FFT)])
    count = 1 + (len(pad) - _N_FFT) // _HOP
    w = np.sqrt(np.hanning(_N_FFT + 1)[:-1])
    idx = np.arange(_N_FFT)[None, :] + _HOP * np.arange(count)[:, None]
    spec = np.fft.rfft(pad[idx] * w, axis=1)
    times = ((np.arange(count) * _HOP + _N_FFT / 2 - _N_FFT) / RATE)[:, None]
    freqs = np.fft.rfftfreq(_N_FFT, 1.0 / RATE)[None, :]
    frames = np.fft.irfft(spec * gain(np.clip(times, 0, None), freqs), n=_N_FFT, axis=1) * w
    out = np.zeros(len(pad))
    weight = np.zeros(len(pad))
    w2 = w * w
    for i in range(count):
        s = i * _HOP
        out[s:s + _N_FFT] += frames[i]
        weight[s:s + _N_FFT] += w2
    out = out / np.maximum(weight, 1e-6)
    return out[_N_FFT:_N_FFT + n]


def _at(value, times: np.ndarray, dur: float) -> np.ndarray:
    """Sample a control (number or per-sample curve of a sound ``dur`` long) at the frame times."""
    if isinstance(value, np.ndarray):
        t = np.linspace(0.0, dur, len(value))
        return np.interp(times, t, value)
    return np.full(times.shape, float(value))


def resonance(freqs: np.ndarray, centre, bandwidth) -> np.ndarray:
    """Magnitude of a damped second-order resonance (peak ~1): the shape of a formant or a hollow body."""
    c = np.maximum(centre, 20.0)
    q = c / np.maximum(bandwidth, 1.0)
    r = freqs / c
    return 1.0 / np.sqrt((1.0 - r * r) ** 2 + (r / q) ** 2) / q


def formant_filter(x: np.ndarray, formants: list[tuple], tilt: float = 0.0) -> np.ndarray:
    """Formants (centre Hz or curve, bandwidth Hz or curve, gain) moving over the sound's length.
    ``tilt`` in dB per octave above 500 Hz (negative = darker)."""
    dur = len(x) / RATE

    def gain(times, freqs):
        g = np.zeros((times.shape[0], freqs.shape[1]))
        for centre, bw, amp in formants:
            g = g + amp * resonance(freqs, _at(centre, times, dur), _at(bw, times, dur))
        if tilt:
            g = g * (np.maximum(freqs, 500.0) / 500.0) ** (tilt / 6.02)
        return g

    return stft_filter(x, gain)


def moving_band(dur: float, centre, width, seed: int, source: np.ndarray | None = None) -> np.ndarray:
    """Noise (or ``source``) through a broad Gaussian band whose centre/width follow curves: whooshes,
    swishes, inhales and gulps."""
    x = white(dur, seed) if source is None else fit(source, dur)

    def gain(times, freqs):
        c = _at(centre, times, dur)
        w = _at(width, times, dur)
        return np.exp(-0.5 * ((freqs - c) / np.maximum(w, 10.0)) ** 2)

    return norm(stft_filter(x, gain))


# ---------------------------------------------------------------- voices
def glottal(f0: np.ndarray, seed: int, jitter: float = 0.03, shimmer: float = 0.25, fry: float = 0.0,
            open_quotient: float = 0.6) -> tuple[np.ndarray, np.ndarray]:
    """A throat's pulse train: Rosenberg glottal-flow derivative pulses, every cycle a little off in
    period (``jitter``) and strength (``shimmer``); ``fry`` is the chance of an irregular, creaky cycle.
    Returns (excitation, flow) - the flow gates the breath noise."""
    g = rng(seed)
    n = len(f0)
    extra = RATE // 10
    out = np.zeros(n + extra)
    flow = np.zeros(n + extra)
    pos = float(g.uniform(0, RATE / max(f0[0], 20)))
    while pos < n:
        f = max(float(f0[int(pos)]), 15.0)
        period = RATE / f * max(0.5, 1.0 + jitter * g.normal())
        amp = max(0.1, 1.0 + shimmer * g.normal())
        if fry and g.random() < fry:
            period *= g.uniform(1.3, 2.4)
            amp *= g.uniform(0.3, 1.6)
        to = min(extra - 2, max(4, int(period * open_quotient)))
        tp = max(2, int(to * 0.62))
        tn = max(2, to - tp)
        pulse = np.concatenate([0.5 * (1 - np.cos(np.pi * np.arange(tp) / tp)),
                                np.cos(0.5 * np.pi * np.arange(tn) / tn)])
        s = int(pos)
        d = np.diff(np.concatenate([[0.0], pulse, [0.0]]))
        out[s:s + len(d)] += amp * d
        flow[s:s + len(pulse)] += amp * pulse
        pos += period
    return out[:n], flow[:n]


def creature_voice(f0: np.ndarray, formants: list[tuple], seed: int, jitter: float = 0.03,
                   shimmer: float = 0.25, breath: float = 0.4, fry: float = 0.0, wander: float = 0.03,
                   rough: float = 0.0, tilt: float = -3.0) -> np.ndarray:
    """An animal / monster voice: a rough glottal source (pitch wandering by ``wander``, cycle jitter,
    shimmer, fry) plus pulsed aspiration noise (``breath`` 0..1 = share of noise), filtered by moving
    formants. ``rough`` adds a fast random amplitude flutter (growl, snarl)."""
    n = len(f0)
    dur = (n + 1) / RATE

    def same(x):  # exactly n samples
        return np.concatenate([x, np.zeros(max(0, n - len(x)))])[:n]

    f = f0 * (1.0 + wander * np.clip(same(smooth_noise(dur, seed + 11, 7.0)), -2.5, 2.5))
    src, flow = glottal(f, seed, jitter, shimmer, fry)
    gate = 0.35 + lowpass(flow, 400, 2) / (np.max(flow) + 1e-9)
    asp = highpass(same(white(dur, seed + 13)), 300, 2) * gate
    x = (1.0 - breath) * norm(src) + breath * 1.6 * norm(asp)
    if rough:
        flutter = 1.0 + rough * np.clip(same(smooth_noise(dur, seed + 17, 45.0)), -1.5, 1.5)
        x = x * np.maximum(flutter, 0.0)
    return norm(formant_filter(x, formants, tilt))


# ---------------------------------------------------------------- transients and textures
def tick(centre: float, width: float, seed: int, length: float = 0.03, rate: float = 300.0) -> np.ndarray:
    """One click / knock: a noise burst through a broad band, gone in a few milliseconds."""
    return shaped(length, [(centre, width, 1.0)], seed) * decay(length, rate, 0.0004)


def place(dur: float, part: np.ndarray, at: float, gain: float = 1.0) -> np.ndarray:
    out = np.zeros(n_samples(dur))
    s = int(at * RATE)
    if s >= len(out) or s < 0:
        return out
    e = min(len(out), s + len(part))
    out[s:e] += part[:e - s] * gain
    return out


def ticks(dur: float, times, centre: float, width: float, seed: int, rate: float = 300.0,
          spread: float = 0.15, gains=None) -> np.ndarray:
    """Several ticks; each one's band is shifted by up to +-``spread`` so no two are the same."""
    g = rng(seed)
    out = np.zeros(n_samples(dur))
    for i, at in enumerate(times):
        c = centre * g.uniform(1 - spread, 1 + spread)
        amp = gains[i] if gains is not None else g.uniform(0.55, 1.0)
        out = out + place(dur, tick(c, width, int(g.integers(1 << 30)), 0.04, rate * g.uniform(0.8, 1.25)), at, amp)
    return out


def rattle(dur: float, seed: int, count: int = 8, start: float = 0.0, spread: float = 0.3,
           centre: float = 2200.0, rate: float = 320.0) -> np.ndarray:
    """Dry bones knocking together: a loose cluster of hollow knocks (low-Q, a few ms each)."""
    g = rng(seed)
    times = sorted(start + spread * g.beta(1.3, 1.8) for _ in range(count))
    out = np.zeros(n_samples(dur))
    for at in times:
        c = centre * g.uniform(0.6, 1.4)
        knock = tick(c, c * 0.45, int(g.integers(1 << 30)), 0.03, rate * g.uniform(0.8, 1.3))
        knock = knock + 0.5 * tick(c * 0.45, c * 0.25, int(g.integers(1 << 30)), 0.03, rate * 0.7)
        out = out + place(dur, knock, at, g.uniform(0.4, 1.0))
    return out


def crackle(dur: float, seed: int, density: float, centre: float = 2500.0, width: float = 1500.0,
            envelope: np.ndarray | None = None) -> np.ndarray:
    """Dense tiny random ticks (``density`` per second): frost crackle, sticky gel, crumbling earth."""
    g = rng(seed)
    n = n_samples(dur)
    imp = np.zeros(n)
    count = max(1, int(density * dur))
    pos = g.integers(0, n, count)
    imp[pos] = g.normal(0, 1, count)
    if envelope is not None:
        imp = imp * fit(envelope, dur)
    spec = np.fft.rfft(imp)
    freqs = np.fft.rfftfreq(n, 1.0 / RATE)
    y = np.fft.irfft(spec * np.exp(-0.5 * ((freqs - centre) / width) ** 2), n=n)
    return y / (np.std(y) + 1e-12)


def creak(dur: float, seed: int, rate, bands: list[tuple[float, float, float]] | None = None,
          irregular: float = 0.3) -> np.ndarray:
    """Creaking wood / bark / leather: stick-slip friction - an irregular impulse train (``rate`` pulses
    per second, number or curve) through heavily damped body bands, so it reads as friction, not pitch."""
    g = rng(seed)
    n = n_samples(dur)
    r = fit(rate, dur) if isinstance(rate, np.ndarray) else np.full(n, float(rate))
    amp_env = 0.6 + 0.4 * np.clip(smooth_noise(dur, seed + 3, 6.0), -1.5, 1.5)
    imp = np.zeros(n)
    pos = 0.0
    while pos < n:
        i = int(pos)
        imp[i] += amp_env[i] * g.uniform(0.3, 1.0) * (1 if g.random() < 0.8 else -1)
        pos += RATE / max(float(r[i]), 5.0) * max(0.2, 1.0 + irregular * g.normal())
    bands = bands or [(450, 250, 1.0), (1100, 600, 0.6), (2400, 1200, 0.3)]
    ir_len = 0.025
    ir = shaped(ir_len, bands, seed + 5) * decay(ir_len, 220, 0.0003)
    m = n + len(ir)
    y = np.fft.irfft(np.fft.rfft(imp, m) * np.fft.rfft(ir, m), n=m)[:n]
    return y / (np.std(y) + 1e-12)


def thud(dur: float, seed: int, cutoff: float = 220.0, rate: float = 14.0, knock: float = 0.25) -> np.ndarray:
    """A heavy, soft impact: low-passed noise with a fast decay, darker as it dies, plus a dull knock."""
    t = timeline(dur)
    body = moving_band(dur, cutoff * (0.6 + 0.6 * np.exp(-t * rate * 1.5)), cutoff * 1.2, seed)  # broad: no hum
    hit = place(dur, tick(cutoff * 4, cutoff * 3, seed + 1, 0.03, 160), 0.0)
    return norm(body * decay(dur, rate, 0.002) + knock * norm(hit) * 0.5)


def bubble(seed: int, freq: float, length: float = 0.03) -> np.ndarray:
    """One water bubble: a 5-20 ms damped blip whose pitch rises as it closes, with a breath of noise."""
    g = rng(seed)
    t = timeline(length)
    f = freq * (1.0 + 0.9 * t / length)
    rate = max(170.0, freq * 0.22)
    blip = np.sin(2 * np.pi * np.cumsum(f) / RATE + g.uniform(0, 6)) * np.exp(-t * rate)
    blip = blip * np.minimum(1.0, t / 0.0015)
    fizz = shaped(length, [(freq * 2, freq * 1.5, 1.0)], seed + 1) * np.exp(-t * rate * 1.5)
    return blip + 0.6 * fizz


def bubbles(dur: float, times, seed: int, lo: float = 350.0, hi: float = 1100.0, gain_spread=(0.4, 1.0)) -> np.ndarray:
    g = rng(seed)
    out = np.zeros(n_samples(dur))
    for at in times:
        f = float(np.exp(g.uniform(np.log(lo), np.log(hi))))
        out = out + place(dur, bubble(int(g.integers(1 << 30)), f), at, g.uniform(*gain_spread))
    return out


def gurgle(dur: float, seed: int, rate: float = 14.0, lo: float = 250.0, hi: float = 900.0,
           wet: float = 1.0) -> np.ndarray:
    """A throat or pipe full of water: wet low noise churning, with irregular bubbles (``rate`` per second)."""
    g = rng(seed)
    churn = moving_band(dur, 380 + 160 * np.clip(smooth_noise(dur, seed + 1, 9.0), -2, 2), 220, seed + 2)
    churn = churn * (0.5 + 0.5 * np.clip(smooth_noise(dur, seed + 3, 12.0), -1, 2))
    count = max(1, int(rate * dur))
    times = np.sort(g.uniform(0.0, max(0.01, dur - 0.04), count))
    return norm(0.6 * churn + wet * 1.4 * norm(bubbles(dur, times, seed + 4, lo, hi)))


def squelch(dur: float, seed: int, f_start: float = 700.0, f_end: float = 250.0, wet: float = 1.0,
            sticky: float = 0.4) -> np.ndarray:
    """A wet gel squelch: low noise squeezed through a broad hollow that slides from ``f_start`` to
    ``f_end`` (fast attack, soft decay), sticky crackle while it deforms, and a few bubbles."""
    g = rng(seed)
    t = timeline(dur)
    c = f_end + (f_start - f_end) * np.exp(-t * 5.0 / dur)
    body = moving_band(dur, c, np.maximum(c * 0.8, 90.0), seed + 1, lowpass(white(dur, seed + 2), 2500, 2))
    body = body * decay(dur, 3.5 / dur, 0.006)
    stick = crackle(dur, seed + 3, 260, 1800, 900, decay(dur, 6.0 / dur, 0.002)) * sticky
    pops = bubbles(dur, list(dur * np.sort(g.uniform(0.15, 0.7, 3))), seed + 4, 250, 700) * 0.8 * wet
    return norm(body + 0.35 * stick + pops)


def splash(dur: float, seed: int, size: float = 1.0) -> np.ndarray:
    """Water hit or burst: a bright broad noise splash, falling droplets and a few bubbles."""
    g = rng(seed)
    t = timeline(dur)
    sheet = moving_band(dur, 2200 / size * (0.5 + 0.5 * np.exp(-t * 6)), 1600 / size, seed + 1)
    sheet = sheet * decay(dur, 9 / size, 0.003)
    drops = ticks(dur, list(np.sort(g.uniform(0.06, dur * 0.8, 6))), 3000 / size, 1400, seed + 2, 260) * 0.35
    pops = bubbles(dur, list(np.sort(g.uniform(0.03, dur * 0.6, 4))), seed + 3, 400 / size, 1400 / size) * 0.6
    return norm(sheet + drops + pops)


def whoosh(dur: float, seed: int, lo: float = 400.0, hi: float = 1600.0, peak: float = 0.5) -> np.ndarray:
    """Air moved by a swing or a body: noise whose band rises to ``hi`` at ``peak`` and falls again."""
    c = curve([(0, lo), (peak, hi), (1, lo * 0.8)], dur)
    e = curve([(0, 0), (peak, 1), (min(1.0, peak + 0.25), 0.25), (1, 0)], dur)
    return moving_band(dur, c, c * 0.6, seed) * e


def swish(dur: float, seed: int, cutoff: float = 2500.0, peak: float = 0.4) -> np.ndarray:
    """Cloth, robes, wings or leaves moving: high-passed noise with a soft swell and a grainy flutter."""
    x = highpass(white(dur, seed), cutoff, 2)
    grain = 0.7 + 0.3 * np.clip(smooth_noise(dur, seed + 1, 40.0), -2, 2)
    return norm(x * grain) * curve([(0, 0), (peak, 1), (1, 0)], dur)


def breath(dur: float, seed: int, centre: float = 900.0, width: float = 700.0, inhale: bool = False) -> np.ndarray:
    """A breath through a throat: broad noise with soft formants, swelling and fading."""
    x = shaped(dur, [(centre, width, 1.0), (centre * 2.6, width * 1.5, 0.45), (centre * 0.45, width * 0.4, 0.5)], seed)
    shape = curve([(0, 0), (0.75, 1), (1, 0)], dur) if inhale else curve([(0, 0), (0.15, 1), (1, 0)], dur)
    return x * shape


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


def lofi(x: np.ndarray, cutoff: float = 9000.0, drive: float = 1.4) -> np.ndarray:
    """Vanilla-like grit: a gentle top-end roll-off and a soft saturation."""
    y = lowpass(x, cutoff, 2)
    y = y / (np.max(np.abs(y)) + 1e-12)
    return np.tanh(drive * y) / np.tanh(drive)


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
