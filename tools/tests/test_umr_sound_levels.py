"""Objective signal checks for every generated UMR mob sound (tools/sounds/generate_umr_sounds.py and
tools/generate_octopus_sounds.py): no clipping, peaks under -1 dBFS, no DC, no clicks at the file edges,
no long silent lead-in or tail, sane lengths, and loudness at the target of its kind. Whether a sound
fits its mob can only be judged by listening; this guards the measurable part."""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pytest

sf = pytest.importorskip("soundfile")

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools/sounds"))
from generate_umr_sounds import LOUDNESS_TARGETS, RECIPES, folder_and_event, loudness_kind  # noqa: E402
from umr_sfx import loudness  # noqa: E402

SOUNDS = ROOT / "src/main/resources/assets/usless_mobs/sounds"
LANG = ROOT / "src/main/resources/assets/usless_mobs/lang"
OCTOPUS = ("ambient_1", "ink_1", "grab_1", "camouflage_1", "squeeze_1")


def generated_files() -> list[tuple[Path, str]]:
    files = []
    for key, (_category, _recipe, variants) in RECIPES.items():
        mob, event = folder_and_event(key)
        for v in range(1, max(2, variants) + 1):
            files.append((SOUNDS / "entity" / mob / f"{event}_{v}.ogg", loudness_kind(event)))
    for name in OCTOPUS:
        files.append((SOUNDS / "entity/octopus" / f"{name}.ogg", loudness_kind(name.rsplit("_", 1)[0])))
    return files


FILES = generated_files()


@pytest.mark.parametrize("path,kind", FILES, ids=[p.relative_to(SOUNDS).as_posix() for p, _ in FILES])
def test_generated_sound_signal_is_clean(path: Path, kind: str):
    data, rate = sf.read(path, always_2d=True)
    assert rate == 44_100 and data.shape[1] == 1, "mono 44.1 kHz"
    x = data[:, 0]
    duration = len(x) / rate
    peak = float(np.max(np.abs(x)))
    assert np.sum(np.abs(x) >= 0.9999) == 0, "clipped samples"
    assert 20 * np.log10(peak) <= -1.0, f"peak {20 * np.log10(peak):.2f} dBFS"
    assert abs(float(np.mean(x))) <= 0.01, "DC offset"
    assert max(abs(x[0]), abs(x[1]), abs(x[-1]), abs(x[-2])) <= 0.02, "no fade: click at an edge"
    audible = np.nonzero(np.abs(x) > 10 ** (-50 / 20))[0]
    assert audible[0] / rate <= 0.15, "leading silence"
    assert (len(x) - 1 - audible[-1]) / rate <= 0.15, "trailing silence"
    assert duration >= 0.08
    if kind == "ambient":
        assert duration <= 4.0
    target = LOUDNESS_TARGETS[kind]
    level = loudness(x, rate)
    # never louder than the target; quieter only where the peak ceiling holds a transient sound back
    assert target - 5.0 <= level <= target + 1.0, f"{level:.1f} LUFS for target {target}"


def test_loudness_is_consistent_within_each_kind():
    by_kind: dict[str, list[float]] = {}
    for path, kind in FILES:
        x, rate = sf.read(path)
        by_kind.setdefault(kind, []).append(loudness(x, rate))
    for kind, levels in by_kind.items():
        median = float(np.median(levels))
        assert abs(median - LOUDNESS_TARGETS[kind]) <= 1.0, (kind, median)
        assert max(abs(level - median) for level in levels) <= 6.0, kind


def test_every_generated_event_has_a_subtitle_in_every_language():
    sounds = json.loads((ROOT / "src/main/resources/assets/usless_mobs/sounds.json").read_text(encoding="utf-8"))
    langs = {p.name: json.loads(p.read_text(encoding="utf-8")) for p in LANG.glob("*.json")}
    assert langs
    for key in RECIPES:
        subtitle = sounds[key].get("subtitle")
        assert subtitle, key
        for name, lang in langs.items():
            assert subtitle in lang, f"{subtitle} missing in {name}"
