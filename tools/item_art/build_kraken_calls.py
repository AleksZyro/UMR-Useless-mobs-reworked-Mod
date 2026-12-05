"""16x16 icons of the two kraken summoners (Call of the Deep / Glowing Call of the Deep): a spiral conch horn,
hand-authored grid, one palette per kraken. Light from the top left, 1 px outline, binary alpha.

    python tools/item_art/build_kraken_calls.py [--assets DIR]   (default: the mod assets)
"""
from __future__ import annotations

import argparse
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
ASSETS = ROOT / "src/main/resources/assets/usless_mobs"

# conch horn: mouthpiece bottom-left, spiral shell top-right, tentacle curling out of the bell
# o outline, 1 shadow, 2 base, 3 light, 4 highlight, i ink / glow dark, I ink light, m mouth (dark inside)
GRID = [
    "................",
    ".........oooo...",
    "........o3442o..",
    ".......o34oo32o.",
    "......o34o22o21o",
    "......o3o2mm2o1o",
    ".....o32o2mmo21o",
    ".....o321ooo221o",
    "....o3221222211o",
    "...o32222211111o",
    "..o32Ii22111oo..",
    ".o32IiiIo1o.....",
    "o42i.oIio.......",
    "o2o..oio........",
    ".o...o.o........",
    "................",
]
PALETTES = {
    "kraken_call": {"o": "#120a1e", "1": "#3a2a52", "2": "#5a4478", "3": "#8a72a8", "4": "#c8b6dc",
                    "m": "#06030c", "i": "#1c1430", "I": "#4a3c6a"},
    "glow_kraken_call": {"o": "#04201f", "1": "#0e5a54", "2": "#1a8a7c", "3": "#3ec8b4", "4": "#b8fff0",
                         "m": "#021412", "i": "#0e6a5e", "I": "#5ef2d8"},
}


def hx(s):
    return tuple(int(s[i:i + 2], 16) for i in (1, 3, 5)) + (255,)


def image(name: str) -> Image.Image:
    pal = PALETTES[name]
    img = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    for y, row in enumerate(GRID):
        assert len(row) == 16, (y, row)
        for x, ch in enumerate(row):
            if ch != ".":
                img.putpixel((x, y), hx(pal[ch]))
    return img


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--assets", type=Path, default=ASSETS)
    out = ap.parse_args().assets / "textures/item"
    out.mkdir(parents=True, exist_ok=True)
    for name in PALETTES:
        image(name).save(out / f"{name}.png")
        print(out / f"{name}.png")


if __name__ == "__main__":
    main()
