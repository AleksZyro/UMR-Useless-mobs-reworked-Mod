"""Build a readable review sheet from real UMSKIN1 diagnostic renders.

The six source PNGs are never replaced.  A modest brightness/contrast lift is
recorded in the sidecar so the dark diagnostic lighting cannot hide the form
from the human reviewer; it does not change the candidate mesh or texture.
"""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

from PIL import Image, ImageDraw, ImageEnhance, ImageOps


VIEWS = ("front", "left", "right", "back", "top", "bottom")


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def build_contact_sheet(
    views_dir: Path,
    output: Path,
    *,
    brightness: float = 3.4,
    contrast: float = 1.12,
    flip_y: bool = False,
) -> dict:
    views_dir = views_dir.resolve()
    output = output.resolve()
    sources = []
    for view in VIEWS:
        path = views_dir / f"{view}.png"
        if not path.is_file():
            raise FileNotFoundError(path)
        sources.append({
            "view": view,
            "path": path,
            "sha256": _sha256(path),
        })

    tile_width, tile_height = 520, 360
    sheet = Image.new("RGB", (tile_width * 3, tile_height * 2), (20, 23, 28))
    for index, record in enumerate(sources):
        image = Image.open(record["path"]).convert("RGB")
        if flip_y:
            image = ImageOps.flip(image)
        image = ImageEnhance.Brightness(image).enhance(brightness)
        image = ImageEnhance.Contrast(image).enhance(contrast)
        body = ImageOps.contain(image, (tile_width - 24, tile_height - 58), method=Image.Resampling.LANCZOS)
        tile = Image.new("RGB", (tile_width, tile_height), (20, 23, 28))
        tile.paste(body, ((tile_width - body.width) // 2, 44 + (tile_height - 58 - body.height) // 2))
        draw = ImageDraw.Draw(tile)
        draw.rectangle((0, 0, tile_width, 34), fill=(8, 10, 13))
        draw.text((14, 10), f"UMSKIN1 {record['view'].upper()} – review display", fill=(245, 245, 245))
        sheet.paste(tile, ((index % 3) * tile_width, (index // 3) * tile_height))

    output.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(output, format="PNG", optimize=True)
    metadata = {
        "schema": 1,
        "format": "UMSKIN1 diagnostic render contact sheet",
        "views": [
            {"view": record["view"], "path": record["path"].relative_to(views_dir.parent.parent.parent.parent).as_posix(),
             "sha256": record["sha256"]}
            for record in sources
        ],
        "output": output.relative_to(output.parents[4]).as_posix() if len(output.parents) >= 5 else output.name,
        "display_transform": {
            "brightness": brightness,
            "contrast": contrast,
            "vertical_flip": flip_y,
        },
        "runtime_changed": False,
        "form_approved": False,
    }
    output.with_suffix(".json").write_text(json.dumps(metadata, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return metadata


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--views-dir", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--brightness", type=float, default=3.4)
    parser.add_argument("--contrast", type=float, default=1.12)
    parser.add_argument("--flip-y", action="store_true")
    args = parser.parse_args()
    print(json.dumps(build_contact_sheet(args.views_dir, args.output,
                                         brightness=args.brightness,
                                         contrast=args.contrast,
                                         flip_y=args.flip_y), ensure_ascii=False))


if __name__ == "__main__":
    main()
