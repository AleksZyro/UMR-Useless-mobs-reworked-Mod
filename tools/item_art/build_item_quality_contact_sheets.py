from __future__ import annotations

import json
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont


ROOT = Path(__file__).resolve().parents[2]
ASSET_ROOTS = (
    ROOT / "src/main/resources/assets/usless_mobs",
    ROOT / "src/main/mobs/endermite/resources/assets/usless_mobs",
)
OUTPUT = ROOT / "Modelle/Exports/item_quality_review/contact_sheets"

CELL_WIDTH = 256
CELL_HEIGHT = 184
COLUMNS = 5
ROWS = 5


def primary_texture(model: dict) -> str | None:
    textures = model.get("textures", {})
    return textures.get("layer0") or textures.get("main")


def texture_path(reference: str, textures: Path) -> Path | None:
    prefix = "usless_mobs:item/"
    if not reference.startswith(prefix):
        return None
    return textures / f"{reference.removeprefix(prefix)}.png"


def inventory() -> list[tuple[str, Path]]:
    result: list[tuple[str, Path]] = []
    ignored_suffixes = tuple(f"_{index:02d}" for index in range(32))
    seen: set[str] = set()
    for assets in ASSET_ROOTS:
        models = assets / "models/item"
        textures = assets / "textures/item"
        for model_path in sorted(models.glob("*.json")):
            if model_path.stem.endswith(ignored_suffixes) or model_path.stem in seen:
                continue
            model = json.loads(model_path.read_text(encoding="utf-8"))
            reference = primary_texture(model)
            if not reference:
                continue
            path = texture_path(reference, textures)
            if path and path.is_file():
                seen.add(model_path.stem)
                result.append((model_path.stem, path))
    result.sort(key=lambda entry: entry[0])
    return result


def checkerboard(size: tuple[int, int], step: int = 12) -> Image.Image:
    image = Image.new("RGB", size, "#171923")
    draw = ImageDraw.Draw(image)
    for y in range(0, size[1], step):
        for x in range(0, size[0], step):
            if (x // step + y // step) % 2:
                draw.rectangle((x, y, x + step - 1, y + step - 1), fill="#202331")
    return image


def draw_entry(canvas: Image.Image, index: int, item_id: str, path: Path) -> None:
    column = index % COLUMNS
    row = index // COLUMNS
    left = column * CELL_WIDTH
    top = row * CELL_HEIGHT
    draw = ImageDraw.Draw(canvas)
    draw.rectangle((left, top, left + CELL_WIDTH - 1, top + CELL_HEIGHT - 1), outline="#343849")

    preview = checkerboard((144, 144))
    with Image.open(path) as source:
        icon = source.convert("RGBA")
    source_size = icon.size
    scale = min(128 / icon.width, 128 / icon.height)
    icon = icon.resize(
        (max(1, round(icon.width * scale)), max(1, round(icon.height * scale))),
        Image.Resampling.NEAREST,
    )
    preview.paste(icon, ((144 - icon.width) // 2, (144 - icon.height) // 2), icon)
    canvas.paste(preview, (left + (CELL_WIDTH - 144) // 2, top + 5))

    label = item_id if len(item_id) <= 34 else item_id[:31] + "..."
    draw.text((left + 8, top + 152), label, fill="#f1f3f8", font=ImageFont.load_default())
    draw.text((left + 8, top + 166), f"{path.name} | {source_size[0]}x{source_size[1]}", fill="#9ea5ba", font=ImageFont.load_default())


def main() -> None:
    OUTPUT.mkdir(parents=True, exist_ok=True)
    entries = inventory()
    page_size = COLUMNS * ROWS
    for page_index, offset in enumerate(range(0, len(entries), page_size), start=1):
        canvas = Image.new("RGB", (CELL_WIDTH * COLUMNS, CELL_HEIGHT * ROWS), "#10121a")
        for index, (item_id, path) in enumerate(entries[offset:offset + page_size]):
            draw_entry(canvas, index, item_id, path)
        output = OUTPUT / f"items_{page_index:02d}.png"
        canvas.save(output, optimize=True)
        print(output)


if __name__ == "__main__":
    main()
