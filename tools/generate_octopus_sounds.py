"""Generate deterministic original OGG layers for the UMR Octopus.

Owner brief: Minecraft-like but organic - no tones. The octopus is a soft, wet body under water, so every
layer is water and flesh: a breathing mantle (low water swell and a gurgle), suckers letting go (tiny
squelches), ink jets, a slithering skin shift for the camouflage and a rubbery squeeze. Built from the shared
umr_sfx kit and finished like every other UMR mob sound (generate_umr_sounds.render: DC removed, faded,
trimmed, loudness of its kind, a little grit only for very spiky sounds).
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools/sounds"))
from generate_umr_sounds import LOUDNESS_TARGETS, loudness_kind, render, sucker_pops  # noqa: E402
from umr_sfx import (bubbles, creak, crackle, curve, decay, env, gurgle, moving_band, place, reverb,  # noqa: E402
                     smooth_noise, squelch, thud, underwater, whoosh, write_ogg)

OUTPUT = ROOT / "src/main/resources/assets/usless_mobs/sounds/entity/octopus"
SEED = 0x0C70_505


def ambient(v: int) -> np.ndarray:  # the mantle breathes water in and out, a sucker lets go
    dur = 0.92
    seed = SEED + 10 * v
    c = 220 * (1 + 0.3 * np.clip(smooth_noise(dur, seed + 1, 2.0), -2, 2))
    mantle = moving_band(dur, c, c * 0.9, seed) * curve([(0, 0), (0.4, 1), (0.6, 0.7), (1, 0)], dur)
    gulp = gurgle(dur, seed + 2, 7, 220, 600) * env(dur, 0.1, 0.3) * 0.4
    pops = sucker_pops(dur, [0.3 + 0.04 * v, 0.62], seed + 3) * 0.5
    return reverb(underwater(mantle + gulp + pops, seed + 4), 0.4, 0.28, seed + 5, 1000)


def ink(v: int) -> np.ndarray:  # the mantle squeezes and a cloud of ink jets out
    dur = 0.5
    seed = SEED + 100 + 10 * v
    pump = thud(0.2, seed, 130, 14, 0.2)
    jet = moving_band(dur, curve([(0, 250), (0.25, 750), (1, 300)], dur), 320, seed + 1) * env(dur, 0.01, 0.35)
    fizz = bubbles(dur, list(np.linspace(0.08, 0.35, 6) + 0.01 * v), seed + 2, 300, 900) * 0.4
    return underwater(place(dur, pump, 0.0, 1.0) + jet + fizz, seed + 3)


def grab(v: int) -> np.ndarray:  # an arm whips out and its suckers clamp on one by one
    dur = 0.7
    seed = SEED + 200 + 10 * v
    lash = whoosh(0.28, seed, 300, 1000, 0.6)
    pops = sucker_pops(dur, list(np.linspace(0.25, 0.55, 5) + 0.012 * v), seed + 1)
    return reverb(underwater(place(dur, lash, 0.0) + pops * 1.2, seed + 2), 0.35, 0.25, seed + 3, 1000)


def camouflage(v: int) -> np.ndarray:  # the skin ripples and slithers as it changes colour
    dur = 0.8
    seed = SEED + 300 + 10 * v
    shape = curve([(0, 0), (0.3, 1), (0.7, 0.8), (1, 0)], dur)
    slither = moving_band(dur, curve([(0, 500), (0.5, 1300), (1, 700)], dur), 600, seed) * shape
    skin = crackle(dur, seed + 1, 260, 1400, 700, shape) * shape * 0.35
    settle = place(dur, squelch(0.25, seed + 2, 700, 300, 0.4, 0.3), 0.5, 0.5)
    return reverb(underwater(slither + skin + settle, seed + 3), 0.4, 0.28, seed + 4, 1200)


def squeeze(v: int) -> np.ndarray:  # a rubbery body squeezed tight through a gap
    dur = 0.4
    seed = SEED + 400 + 10 * v
    rub = creak(dur, seed, curve([(0, 60), (0.5, 110), (1, 70)], dur), [(500, 300, 1.0), (1300, 700, 0.4)], 0.35)
    rub = rub * env(dur, 0.02, 0.2) * 0.6
    squish = squelch(dur, seed + 1, 800, 280, 0.7, 0.5) * decay(dur, 4, 0.01)
    return underwater(rub + squish, seed + 2)


SOUNDS_JSON = ROOT / "src/main/resources/assets/usless_mobs/sounds.json"
GENERATORS = {"ambient": ambient, "ink": ink, "grab": grab, "camouflage": camouflage, "squeeze": squeeze}
VARIANTS = 2


def register_sounds() -> None:
    """Every octopus event lists all its variants and has its own subtitle; volume/pitch stay as authored."""
    data = json.loads(SOUNDS_JSON.read_text(encoding="utf-8"))
    for event in GENERATORS:
        key = f"octopus_{event}"
        old = data.get(key, {}).get("sounds", [{}])[0]
        extra = {k: old[k] for k in ("volume", "pitch") if isinstance(old, dict) and k in old}
        data[key] = {"category": "hostile", "subtitle": f"subtitles.usless_mobs.{key}",
                     "sounds": [{"name": f"usless_mobs:entity/octopus/{event}_{v}", **extra} for v in range(1, VARIANTS + 1)]}
    SOUNDS_JSON.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")


def main() -> None:
    for v in range(1, VARIANTS + 1):
        for event, generator in GENERATORS.items():
            name = f"{event}_{v}"
            target = LOUDNESS_TARGETS[loudness_kind(event)]
            finished, drive = render(generator, v, target)
            write_ogg(OUTPUT / f"{name}.ogg", finished)
            print(f"OCTOPUS_SOUND_PASS name={name}" + (f" grit={drive:g}" if drive else ""))
    register_sounds()


if __name__ == "__main__":
    main()
