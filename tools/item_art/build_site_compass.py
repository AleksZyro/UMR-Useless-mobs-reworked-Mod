"""Ortskompass (site_compass): the 32 needle frames of the slime compass, recoloured from slime green and gold to
amethyst and void teal, plus the item models with the usless_mobs:site_compass_angle overrides.

    python tools/item_art/build_site_compass.py
"""
from __future__ import annotations

import json
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
TEX = ROOT / "src/main/resources/assets/usless_mobs/textures/item"
MODELS = ROOT / "src/main/resources/assets/usless_mobs/models/item"

RECOLOUR = {
    (87, 145, 79, 255): (46, 108, 118, 255),     # slime green, dark -> void teal, dark
    (118, 190, 109, 255): (72, 172, 170, 255),   # slime green -> void teal
    (138, 90, 6, 255): (58, 34, 92, 255),        # gold rim, dark -> amethyst, dark
    (194, 129, 14, 255): (102, 62, 158, 255),    # gold rim -> amethyst
    (233, 177, 21, 255): (154, 104, 214, 255),   # gold rim, light -> amethyst, light
    (253, 245, 95, 255): (214, 186, 255, 255),   # gold highlight -> pale amethyst
}


def main() -> None:
    for i in range(32):
        src = Image.open(TEX / f"slime_kompass_{i:02d}.png").convert("RGBA")
        out = Image.new("RGBA", src.size)
        out.putdata([RECOLOUR.get(px, px) for px in src.getdata()])
        out.save(TEX / f"site_compass_{i:02d}.png")
        (MODELS / f"site_compass_{i:02d}.json").write_text(json.dumps(
            {"parent": "minecraft:item/generated", "textures": {"layer0": f"usless_mobs:item/site_compass_{i:02d}"}},
            indent=2) + "\n", encoding="utf-8")
    overrides = [{"predicate": {"usless_mobs:site_compass_angle": i / 32}, "model": f"usless_mobs:item/site_compass_{i:02d}"}
                 for i in range(1, 32)]
    (MODELS / "site_compass.json").write_text(json.dumps(
        {"parent": "minecraft:item/generated", "textures": {"layer0": "usless_mobs:item/site_compass_00"},
         "overrides": overrides}, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
