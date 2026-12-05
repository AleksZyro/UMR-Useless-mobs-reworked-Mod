"""Density-2 (HD) worn textures for the armour that is not part of the True Path sets: crystal helmets, living root
boots, Schleimreaktor, corrupted crystal leggings (vanilla 64 x 32 layout, build_armor_pixel_art.py) and the worn
crowns (64 x 64, KingCrownWornModel, tools/item_art/build_worn_crowns.py).

The authored 1x art stays the design source. Like build_true_path_worn.py it is painted at density 2 with
tools/item_art/material_kit.hd: half-texel light and shadow on every plate edge, engraved inner frames and rivets on
metal plates and the per-material surfaces (bark, moss, obsidian, amethyst, iron, brass, gold, netherite, velvet).
The models keep their UV size (vanilla armour 64 x 32, crowns 64 x 64); only the PNGs are twice as large.

    python tools/armor_graphics/build_hd_extras.py --out-dir <assets/usless_mobs>   (proposal)
Without --out-dir nothing is written (the runtime copies are installed by hand on "einbauen").
"""
from __future__ import annotations

import argparse
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / "item_art"))
import build_armor_pixel_art as PA  # noqa: E402
import build_worn_crowns as CR  # noqa: E402
import material_kit as MK  # noqa: E402

PIXEL_RAMPS = [(PA.BARK5, "bark"), (PA.MOSS5, "moss"), (PA.LIFE5, None), (PA.OBSIDIAN5, "obsidian"),
               (PA.AMETHYST5, "crystal"), (PA.IRON5, "steel"), (PA.BRASS5, "gold"), (PA.SLIME5, "gel"),
               (PA.CHITIN5, "stone"), (PA.CORRUPT5, None)]
CROWN_MATERIAL = {"king_slime_krone": (CR.GOLD, "gold"), "netherite_kings_krone": (CR.NETH, "netherite"),
                  "royal_void_crown": (CR.VOID, "obsidian"), "royal_celestial_crown": (CR.CELESTIAL, "silver"),
                  "royal_living_crown": (CR.LIVING, "bark")}


def crown_ramps(P: dict, material: str) -> list:
    return [((P["out"], P["dk"], P["mid"], P["li"], P["hi"]), material),
            ((P["vel_dk"], P["vel"], P["vel_li"]), "cloth")]


def build() -> dict[str, "MK.Image"]:
    out = {}
    for rel, img in PA.build_layers().items():
        name = rel.split("/textures/", 1)[1]
        out[f"textures/{name}"] = MK.hd(img, PIXEL_RAMPS, factor=2)
    with tempfile.TemporaryDirectory() as tmp:
        for name, (P, material) in CROWN_MATERIAL.items():
            img = CR.paint(P, str(Path(tmp) / f"{name}.png"))
            out[f"textures/models/armor/{name}_worn.png"] = MK.hd(img, crown_ramps(P, material), factor=2)
    return out


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--out-dir", type=Path, help="assets/usless_mobs root of a proposal")
    a = ap.parse_args(argv)
    images = build()
    for rel, img in images.items():
        print(f"{rel}: {img.size[0]}x{img.size[1]}, {MK.colour_count(img)} colours")
        if a.out_dir:
            p = a.out_dir / rel
            p.parent.mkdir(parents=True, exist_ok=True)
            img.save(p)
    return 0


if __name__ == "__main__":
    sys.exit(main())
