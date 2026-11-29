"""Measure how tonal / ringing every generated UMR mob sound is (numpy + soundfile only).

Owner brief: Minecraft-like organic creature and material sounds, never an instrument or a struck
metal plate. Ringing metal and bells show up as narrow spectral peaks that stay at one frequency for a
long time; organic sounds (breath, growl, hiss, squelch, rattle) are noisy or have rough, wandering
harmonics. Per file this reports:

- ``flat``: median spectral flatness of the active frames inside the band each frame occupies (100 Hz - 10 kHz,
  bins within 40 dB of the frame peak); ~0 = pure tone or bell, ~0.2-0.55 = noise-like
- ``beep``: how much of the energy around each 11.6 ms frame's strongest bin above 1 kHz sits in that
  bin and its neighbours (median); a sine or fast sine sweep (a "beep" squeak that long frames smear)
  is ~0.7-1.0, noise, clicks and rough voices ~0.2-0.45
- ``hnr``: harmonic-to-noise ratio in dB (normalised autocorrelation, Boersma 1993), median and 90th percentile
  of the active frames; a sustained pure tone or bell reaches 20-40 dB, rough voices stay well below 10 dB
- ``tonal``: fraction of active frames that contain a narrow peak >= 20 dB above the local spectral median
- ``ring_ms``: the longest time one narrow peak (>= 15 dB prominence) stays within +-1 FFT bin (21.5 Hz):
  this is the decay of a tonal partial - a bell or plate rings for hundreds of milliseconds
- ``peak_db``: the strongest prominence of any narrow peak

Usage: python tools/sounds/analyze_sound_tonality.py [--json out.json] [folder ...]
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
SOUNDS = ROOT / "src/main/resources/assets/usless_mobs/sounds/entity"
N_FFT = 2048
HOP = 512
SMOOTH_BINS = 15            # +-15 bins (~ +-320 Hz) local spectral median
TRACK_DB = 15.0             # prominence a peak needs to count for a ringing track
TONAL_DB = 20.0             # prominence for the "tonal frame" fraction
ACTIVE_DB = 30.0            # frames within this of the loudest frame are analysed
PEAK_FLOOR_DB = 40.0        # peaks more than this below the frame's maximum are ignored

# limits the regenerated sounds have to meet (see tools/tests/test_umr_sound_tonality.py)
MAX_RING_MS = 160.0
MAX_TONAL_FRACTION = 0.35
MAX_HNR_P90 = 12.0
MAX_BEEP = 0.6


def _frames(x: np.ndarray) -> np.ndarray:
    if len(x) < N_FFT:
        x = np.concatenate([x, np.zeros(N_FFT - len(x))])
    count = 1 + (len(x) - N_FFT) // HOP
    idx = np.arange(N_FFT)[None, :] + HOP * np.arange(count)[:, None]
    return x[idx]


def _local_level(db: np.ndarray, half: int, gap: int = 2) -> np.ndarray:
    """Mean dB level of the +-``half`` neighbouring bins, leaving out +-``gap`` bins around the centre."""
    padded = np.pad(db, ((0, 0), (half + 1, half)), mode="edge")
    c = np.cumsum(padded, axis=1)
    n = db.shape[1]
    outer = c[:, 2 * half + 1:2 * half + 1 + n] - c[:, :n]
    inner = c[:, half + gap + 1:half + gap + 1 + n] - c[:, half - gap:half - gap + n]
    return (outer - inner) / (2 * (half - gap))


def _flatness(frames: np.ndarray, rate: int, lo: float, hi: float) -> np.ndarray:
    n = frames.shape[1]
    spec = np.abs(np.fft.rfft(frames * np.hanning(n), axis=1)) ** 2
    freqs = np.fft.rfftfreq(n, 1.0 / rate)
    spec = spec[:, (freqs >= lo) & (freqs <= hi)] + 1e-24
    out = np.zeros(len(spec))
    for i, row in enumerate(spec):  # flatness inside the band the frame occupies (within 40 dB of its peak)
        on = np.nonzero(row >= row.max() * 1e-4)[0]
        band = row[on[0]:on[-1] + 1]
        out[i] = np.exp(np.mean(np.log(band))) / np.mean(band)
    return out


def _hnr(frames: np.ndarray, rate: int) -> np.ndarray:
    if len(frames) == 0:
        return np.array([-20.0])
    w = np.hanning(N_FFT)
    nfft = 2 * N_FFT
    wac = np.fft.irfft(np.abs(np.fft.rfft(w, nfft)) ** 2, nfft)[:N_FFT]
    wac /= wac[0]
    lo, hi = int(rate / 1500), int(rate / 60)
    y = (frames - frames.mean(axis=1, keepdims=True)) * w
    ac = np.fft.irfft(np.abs(np.fft.rfft(y, nfft, axis=1)) ** 2, nfft, axis=1)[:, :N_FFT]
    r = (ac / np.maximum(ac[:, :1], 1e-24)) / np.maximum(wac, 1e-3)
    r_max = np.clip(np.max(r[:, lo:hi], axis=1), 1e-6, 0.999999)
    return 10 * np.log10(r_max / (1 - r_max))


def _beep(x: np.ndarray, rate: int) -> float:
    """Pure-tone concentration on 11.6 ms frames above 1 kHz: for each frame's strongest bin (86 Hz bins),
    the share of the energy within +-8 bins (+-690 Hz) that sits in that bin and its two neighbours.
    Taken where a frame carries real energy above 1 kHz, held over 3 frames (~23 ms, so a 10 ms water
    bubble does not count), median over those frames. A sine or a fast sine sweep (a "beep" squeak that
    long frames smear) is ~0.7-1.0; hiss, clicks, rough voices and filter edges stay around 0.2-0.45.
    Complements ``ring_ms``."""
    n, hop, half = 512, 256, 8
    if len(x) < n:
        x = np.concatenate([x, np.zeros(n - len(x))])
    idx = np.arange(n)[None, :] + hop * np.arange(1 + (len(x) - n) // hop)[:, None]
    fr = x[idx]
    spec = np.abs(np.fft.rfft(fr * np.hanning(n), axis=1)) ** 2 + 1e-24
    freqs = np.fft.rfftfreq(n, 1.0 / rate)
    band = (freqs >= 1000) & (freqs <= 16_000)
    lo = int(np.argmax(band))
    hi = spec[:, band]
    e_hi = hi.sum(axis=1)
    e_db = 10 * np.log10(e_hi)
    use = (e_db >= e_db.max() - 20.0) & (e_hi >= 0.3 * spec.sum(axis=1))
    k = np.argmax(hi, axis=1) + lo
    rows = np.arange(len(spec))
    padded = np.pad(spec, ((0, 0), (half, half)))
    win = np.stack([padded[rows, k + half + d] for d in range(-half, half + 1)], axis=1)
    top = win[:, half - 1:half + 2].sum(axis=1) / win.sum(axis=1)
    top = np.where(use, top, 0.0)
    if len(top) >= 3:
        held = np.minimum(np.minimum(top[:-2], top[1:-1]), top[2:])
        use = use[:-2] & use[1:-1] & use[2:]
        top = held
    if not np.any(use):
        return 0.0
    return float(np.median(top[use]))


def analyse(x: np.ndarray, rate: int) -> dict:
    x = np.asarray(x, dtype=np.float64)
    frames = _frames(x)
    spec = np.abs(np.fft.rfft(frames * np.hanning(N_FFT), axis=1)) ** 2 + 1e-18
    energy = spec.sum(axis=1)
    edb = 10 * np.log10(energy)
    active = edb >= edb.max() - ACTIVE_DB
    freqs = np.fft.rfftfreq(N_FFT, 1.0 / rate)
    flat = _flatness(frames, rate, 100, 10_000)
    db = 10 * np.log10(spec)
    prom = db - _local_level(db, SMOOTH_BINS)
    local_max = np.zeros_like(db, dtype=bool)
    local_max[:, 1:-1] = (db[:, 1:-1] > db[:, :-2]) & (db[:, 1:-1] >= db[:, 2:])
    loud = db >= (db.max(axis=1, keepdims=True) - PEAK_FLOOR_DB)
    # 60 Hz - 16 kHz: the Vorbis encoder's own low-pass edge (~19 kHz) leaves narrow artefact peaks in
    # quiet frames that are not part of the sound and are inaudible in game
    useful = ((freqs >= 60) & (freqs <= 16_000))[None, :]
    peaks = local_max & loud & useful & active[:, None]
    track_peaks = peaks & (prom >= TRACK_DB)
    tonal_frames = np.any(peaks & (prom >= TONAL_DB), axis=1)
    # longest ringing track: a peak that persists within +-1 bin from frame to frame
    run = np.zeros(spec.shape[1], dtype=np.int32)
    longest = 0
    for t in range(len(frames)):
        prev = run
        cont = np.maximum(np.maximum(np.roll(prev, 1), np.roll(prev, -1)), prev)
        run = np.where(track_peaks[t], cont + 1, 0).astype(np.int32)
        longest = max(longest, int(run.max(initial=0)))
    ring_ms = 0.0 if longest == 0 else ((longest - 1) * HOP + N_FFT) / rate * 1000.0
    if longest <= 1:
        ring_ms = 0.0 if longest == 0 else N_FFT / rate * 1000.0
    hnr = _hnr(frames[active], rate)
    peak_db = float(np.max(np.where(peaks, prom, 0.0)))
    return {
        "dur_s": round(len(x) / rate, 3),
        "flat": round(float(np.median(flat[active])), 3),
        "beep": round(_beep(x, rate), 3),
        "hnr_med": round(float(np.median(hnr)), 1),
        "hnr_p90": round(float(np.percentile(hnr, 90)), 1),
        "tonal": round(float(np.mean(tonal_frames[active])), 3),
        "ring_ms": round(ring_ms, 0),
        "peak_db": round(peak_db, 1),
    }


def passes(m: dict) -> bool:
    return (m["ring_ms"] <= MAX_RING_MS and m["tonal"] <= MAX_TONAL_FRACTION and m["hnr_p90"] <= MAX_HNR_P90
            and m["beep"] <= MAX_BEEP)


def analyse_folder(folders: list[Path]) -> dict[str, dict]:
    import soundfile as sf
    results = {}
    for folder in folders:
        for path in sorted(folder.rglob("*.ogg")):
            x, rate = sf.read(path)
            if x.ndim > 1:
                x = x.mean(axis=1)
            results[path.relative_to(SOUNDS).as_posix() if path.is_relative_to(SOUNDS) else str(path)] = analyse(x, rate)
    return results


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("folders", nargs="*", type=Path)
    ap.add_argument("--json", type=Path)
    ap.add_argument("--skip", default="corrupted_silverfish", help="comma separated mob folders to skip")
    args = ap.parse_args(argv)
    skip = set(filter(None, args.skip.split(",")))
    folders = args.folders or [p for p in sorted(SOUNDS.iterdir()) if p.is_dir() and p.name not in skip]
    results = analyse_folder(folders)
    print(f"{'file':44s} {'dur':>5s} {'flat':>5s} {'beep':>5s} {'hnrM':>5s} {'hnr90':>5s} {'tonal':>5s} {'ring':>5s} {'peak':>5s}")
    fails = 0
    for name, m in results.items():
        ok = passes(m)
        fails += not ok
        print(f"{name:44s} {m['dur_s']:5.2f} {m['flat']:5.3f} {m['beep']:5.3f} {m['hnr_med']:5.1f} {m['hnr_p90']:5.1f} "
              f"{m['tonal']:5.2f} {m['ring_ms']:5.0f} {m['peak_db']:5.1f}{'' if ok else '  TONAL'}")
    vals = list(results.values())
    if vals:
        print(f"UMR_TONALITY files={len(vals)} fail={fails} "
              f"median_flat={np.median([v['flat'] for v in vals]):.3f} "
              f"median_beep={np.median([v['beep'] for v in vals]):.3f} "
              f"median_hnr_p90={np.median([v['hnr_p90'] for v in vals]):.1f} "
              f"median_ring_ms={np.median([v['ring_ms'] for v in vals]):.0f} "
              f"max_ring_ms={max(v['ring_ms'] for v in vals):.0f} "
              f"median_tonal={np.median([v['tonal'] for v in vals]):.2f}")
    if args.json:
        args.json.write_text(json.dumps(results, indent=1), encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
