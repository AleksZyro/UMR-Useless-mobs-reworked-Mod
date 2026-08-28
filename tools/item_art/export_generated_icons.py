from __future__ import annotations

from collections import deque
from pathlib import Path

from PIL import Image


ROOT = Path(__file__).resolve().parents[2]
MASTER = ROOT / "Modelle/Exports/item_quality_review/generated_masters"
OUTPUT = ROOT / "src/main/resources/assets/usless_mobs/textures/item"


SHEETS = {
    "void_progression_master_v1.png": (
        2,
        2,
        ("awakened_void_crystal", "void_vitality_template", "true_void_template", "void_core"),
        "light",
    ),
    "celestial_progression_master_v1.png": (
        2,
        2,
        (
            "awakened_celestial_crystal",
            "celestial_vitality_template",
            "true_celestial_template",
            "celestial_slime_core_sword",
        ),
        "gray",
    ),
    "living_progression_master_v1.png": (
        3,
        2,
        (
            "awakened_living_crystal",
            "true_living_template",
            "living_crystal",
            "balance_catalyst",
            "awakened_bearclaw_necklace",
            "helping_soul",
        ),
        "gray",
    ),
    "slime_core_swords_master_v1.png": (
        3,
        1,
        ("void_slime_core_sword", None, "balance_slime_core_sword"),
        "gray",
    ),
    "balance_upgrade_template_master_v1.png": (
        1,
        1,
        ("balance_upgrade_template",),
        "gray",
    ),
    "utility_items_master_v1.png": (
        2,
        2,
        ("glow_flare", "potion_of_life", "lore_tome", "netherite_slime_core_sword"),
        "gray",
    ),
    "living_drops_master_v1.png": (
        3,
        2,
        ("bear_claw", "bearclaw_necklace", "frost_core", "living_core", "nature_crystal", "living_tissue"),
        "gray",
    ),
    "creature_drops_tools_master_v1.png": (
        3,
        2,
        ("axolotl_gills", "coral_scale", "tentacle", "glowbait_fishing_rod", "ice_arrow", "true_living_axe"),
        "gray",
    ),
    "true_swords_master_v1.png": (
        2,
        1,
        ("true_celestial_sword", "true_void_sword"),
        "gray",
    ),
}


def background_candidate(pixel: tuple[int, int, int, int], mode: str) -> bool:
    red, green, blue, _alpha = pixel
    chroma = max(red, green, blue) - min(red, green, blue)
    value = (red + green + blue) / 3
    if mode == "light":
        return chroma <= 12 and value >= 218
    return chroma <= 14 and 58 <= value <= 205


def remove_connected_background(image: Image.Image, mode: str) -> Image.Image:
    rgba = image.convert("RGBA")
    pixels = rgba.load()
    width, height = rgba.size
    queue: deque[tuple[int, int]] = deque()
    seen: set[tuple[int, int]] = set()

    for x in range(width):
        queue.append((x, 0))
        queue.append((x, height - 1))
    for y in range(height):
        queue.append((0, y))
        queue.append((width - 1, y))

    while queue:
        x, y = queue.popleft()
        if (x, y) in seen or not background_candidate(pixels[x, y], mode):
            continue
        seen.add((x, y))
        pixels[x, y] = (0, 0, 0, 0)
        if x:
            queue.append((x - 1, y))
        if x + 1 < width:
            queue.append((x + 1, y))
        if y:
            queue.append((x, y - 1))
        if y + 1 < height:
            queue.append((x, y + 1))
    return rgba


def export_icon(cell: Image.Image, item_id: str) -> None:
    alpha_box = cell.getchannel("A").getbbox()
    if alpha_box is None:
        raise ValueError(f"No foreground detected for {item_id}")
    cropped = cell.crop(alpha_box)
    side = max(cropped.size)
    padding = max(4, side // 14)
    square = Image.new("RGBA", (side + padding * 2, side + padding * 2))
    square.alpha_composite(cropped, ((side - cropped.width) // 2 + padding,
                                     (side - cropped.height) // 2 + padding))
    icon = square.resize((64, 64), Image.Resampling.NEAREST)
    icon.save(OUTPUT / f"{item_id}.png", optimize=True)


def main() -> None:
    for filename, (columns, rows, item_ids, background_mode) in SHEETS.items():
        with Image.open(MASTER / filename) as source:
            cleaned = remove_connected_background(source, background_mode)
        cell_width = cleaned.width // columns
        cell_height = cleaned.height // rows
        for index, item_id in enumerate(item_ids):
            if item_id is None:
                continue
            column = index % columns
            row = index // columns
            cell = cleaned.crop((
                column * cell_width,
                row * cell_height,
                (column + 1) * cell_width,
                (row + 1) * cell_height,
            ))
            export_icon(cell, item_id)
            print(OUTPUT / f"{item_id}.png")


if __name__ == "__main__":
    main()
