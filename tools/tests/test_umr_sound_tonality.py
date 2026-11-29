"""Owner brief for the UMR mob sounds: Minecraft-like organic creature and material sounds, never an
instrument or a struck metal plate. Every generated file (tools/sounds/generate_umr_sounds.py and
tools/generate_octopus_sounds.py) must be free of sustained tonal peaks and long ringing, as measured by
tools/sounds/analyze_sound_tonality.py. Whether a sound fits its mob is still a listening question."""
from __future__ import annotations

import sys
from pathlib import Path

import pytest

sf = pytest.importorskip("soundfile")

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools/sounds"))
import analyze_sound_tonality as tonality  # noqa: E402
from generate_umr_sounds import RECIPES, folder_and_event  # noqa: E402

SOUNDS = ROOT / "src/main/resources/assets/usless_mobs/sounds"
OCTOPUS_EVENTS = ("ambient", "ink", "grab", "camouflage", "squeeze")


def generated_files() -> list[Path]:
    files = []
    for key, (_category, _recipe, variants) in RECIPES.items():
        mob, event = folder_and_event(key)
        files += [SOUNDS / "entity" / mob / f"{event}_{v}.ogg" for v in range(1, max(2, variants) + 1)]
    files += [SOUNDS / "entity/octopus" / f"{event}_{v}.ogg" for event in OCTOPUS_EVENTS for v in (1, 2)]
    return files


FILES = generated_files()


@pytest.mark.parametrize("path", FILES, ids=[p.relative_to(SOUNDS).as_posix() for p in FILES])
def test_generated_sound_has_no_ringing_or_pure_tone(path: Path):
    x, rate = sf.read(path)
    m = tonality.analyse(x, rate)
    assert m["ring_ms"] <= tonality.MAX_RING_MS, f"a partial rings for {m['ring_ms']:.0f} ms"
    assert m["tonal"] <= tonality.MAX_TONAL_FRACTION, f"{m['tonal']:.0%} of the frames carry a narrow tonal peak"
    assert m["hnr_p90"] <= tonality.MAX_HNR_P90, f"harmonic-to-noise ratio {m['hnr_p90']:.1f} dB"
    assert m["beep"] <= tonality.MAX_BEEP, f"pure-tone (beep) concentration {m['beep']:.2f}"


def test_analyser_separates_tones_from_organic_noise():
    import numpy as np
    from umr_sfx import RATE, rattle, shaped, timeline

    t = timeline(0.6)
    bell = sum(g * np.sin(2 * np.pi * 880 * r * t) * np.exp(-d * t) for r, g, d in ((1, 1, 3), (2.76, 0.4, 5)))
    sweep = np.sin(2 * np.pi * np.cumsum(np.linspace(5200, 2800, len(t))) / RATE) * np.exp(-t * 10)
    assert not tonality.passes(tonality.analyse(bell * 0.5, RATE))
    assert not tonality.passes(tonality.analyse(sweep * 0.5, RATE))
    hiss = shaped(0.6, [(5000, 2000, 1.0)], 1) * 0.2
    assert tonality.passes(tonality.analyse(hiss, RATE))
    assert tonality.passes(tonality.analyse(rattle(0.6, 2) * 0.2, RATE))
