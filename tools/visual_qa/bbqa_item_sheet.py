"""Contact sheets for item QA captures (BlockbenchItemQa, run-blockbench-mob-qa.ps1 -OutDir).

Usage: python tools/visual_qa/bbqa_item_sheet.py run/audit27
Writes <case>/contact_sheet.png for every case folder (all views, labelled) and
_overview.png at the root (front-most view of every case).
"""
import sys
from pathlib import Path

from PIL import Image, ImageDraw

TILE = (480, 270)
COLS = 4
ORDER = ["fp_idle", "fp_swing_mid", "fp_block", "front", "front34", "side_r", "side_l", "back34", "back",
         "head_front", "head_34", "head_side", "head_back"]


def sort_key(path: Path):
    stem = path.stem
    return (ORDER.index(stem) if stem in ORDER else len(ORDER), stem)


def tile(path: Path) -> Image.Image:
    im = Image.open(path).convert("RGB").resize(TILE)
    draw = ImageDraw.Draw(im)
    draw.rectangle((0, 0, 8 + 7 * len(path.stem), 15), fill=(0, 0, 0))
    draw.text((4, 2), path.stem, fill=(255, 255, 255))
    return im


def sheet(paths, title: str) -> Image.Image:
    rows = (len(paths) + COLS - 1) // COLS
    out = Image.new("RGB", (COLS * TILE[0], rows * TILE[1] + 20), (32, 32, 32))
    ImageDraw.Draw(out).text((6, 4), title, fill=(255, 220, 120))
    for i, path in enumerate(paths):
        out.paste(tile(path), ((i % COLS) * TILE[0], 20 + (i // COLS) * TILE[1]))
    return out


def main(root: Path) -> None:
    overview = []
    for case in sorted(p for p in root.iterdir() if p.is_dir()):
        shots = sorted((p for p in case.glob("*.png") if p.name != "contact_sheet.png"), key=sort_key)
        if not shots:
            continue
        sheet(shots, case.name).save(case / "contact_sheet.png")
        overview.append(shots[0] if shots[0].stem != "fp_idle" else next(
            (s for s in shots if s.stem in ("tp_front34", "front34")), shots[0]))
        print(f"{case.name}: {len(shots)} views -> {case / 'contact_sheet.png'}")
    if overview:
        out = sheet(overview, root.name + " overview")
        draw = ImageDraw.Draw(out)
        for i, path in enumerate(overview):
            x, y = (i % COLS) * TILE[0], 20 + (i // COLS) * TILE[1]
            draw.rectangle((x, y + TILE[1] - 16, x + 8 + 7 * len(path.parent.name), y + TILE[1]), fill=(80, 0, 0))
            draw.text((x + 4, y + TILE[1] - 14), path.parent.name, fill=(255, 255, 255))
        out.save(root / "_overview.png")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
