"""Bring the quiet corrupted silverfish sounds up to the UMR loudness target of their kind.

The 16 silverfish OGGs are approved assets without a generator in this repository, so they cannot be
regenerated. This script only re-levels the files that measured far below their target (death, nova,
panic, ambient) with the shared umr_sfx.finish: DC removed, faded, gained to the target under the
-1.5 dBFS peak ceiling (no limiter). The sound itself is not changed. Run it once on the original files (git history):
each run decodes and re-encodes, so repeated runs add a little Vorbis generation loss.

Usage: python tools/sounds/level_silverfish_sounds.py
"""
from __future__ import annotations

import sys
from pathlib import Path

import soundfile as sf

sys.path.insert(0, str(Path(__file__).resolve().parent))
from generate_umr_sounds import LOUDNESS_TARGETS, loudness_kind  # noqa: E402
from umr_sfx import RATE, finish, loudness, write_ogg  # noqa: E402

FOLDER = Path(__file__).resolve().parents[2] / "src/main/resources/assets/usless_mobs/sounds/entity/corrupted_silverfish"
LEVELLED = ("ambient_1", "ambient_2", "ambient_3", "death_1", "nova_1", "panic_1")


def main() -> int:
    for name in LEVELLED:
        path = FOLDER / f"{name}.ogg"
        samples, rate = sf.read(path)
        assert rate == RATE and samples.ndim == 1, path
        target = LOUDNESS_TARGETS[loudness_kind(name.rsplit("_", 1)[0])]
        before = loudness(samples)
        out = write_ogg(path, finish(samples, target))
        print(f"UMR_SILVERFISH_LEVEL {name} {before:.1f} -> {loudness(out):.1f} LUFS (target {target:.0f})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
