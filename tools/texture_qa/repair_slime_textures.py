"""Repair the two runtime slime atlases that were accidentally contact sheets."""

from __future__ import annotations

from pathlib import Path
import shutil

from PIL import Image, ImageDraw, ImageFont


ROOT = Path(__file__).resolve().parents[2]
APPROVED = ROOT / "Grafiken/entity"
RUNTIME = ROOT / "src/main/resources/assets/usless_mobs/textures/entity"
REVIEW = ROOT / "Modelle/Exports/slime_texture_review"


ENDER_PALETTE = {
    (52, 159, 188, 180): (91, 53, 173, 180),
    (36, 133, 132, 255): (69, 39, 139, 255),
    (44, 150, 151, 180): (79, 44, 156, 180),
    (55, 166, 188, 180): (104, 60, 189, 180),
    (57, 157, 206, 255): (111, 72, 210, 255),
    (10, 39, 61, 255): (27, 11, 53, 255),
    (53, 152, 191, 255): (97, 58, 190, 255),
    (40, 141, 140, 180): (72, 38, 149, 180),
    (55, 169, 200, 180): (105, 64, 205, 180),
    (4, 16, 52, 255): (12, 5, 33, 255),
    (47, 98, 52, 8): (60, 30, 90, 8),
}

ENDER_ACCENT_CLUSTERS = (
    ((10, 2), (11, 2)),
    ((20, 6), (21, 6)),
    ((3, 10), (4, 10)),
    ((26, 13), (27, 13)),
    ((8, 18), (9, 18)),
    ((16, 24), (17, 24)),
)


def build_ender_atlas(template: Image.Image) -> Image.Image:
    """Recolour the known-good Vanilla slime UV layout without changing alpha."""
    source = template.convert("RGBA")
    if source.size != (64, 32):
        raise ValueError(f"Ender Slime template must be 64x32, got {source.size}")
    result = Image.new("RGBA", source.size)
    result.putdata(tuple(ENDER_PALETTE.get(pixel, pixel) for pixel in source.getdata()))
    pixels = result.load()
    accent_colours = ((46, 178, 196, 255), (78, 208, 210, 255))
    for cluster_index, cluster in enumerate(ENDER_ACCENT_CLUSTERS):
        colour = accent_colours[cluster_index % len(accent_colours)]
        for x, y in cluster:
            if pixels[x, y][3] == 0:
                raise ValueError(f"Ender accent lies outside the Vanilla UV island: {(x, y)}")
            pixels[x, y] = (*colour[:3], pixels[x, y][3])
    return result


def build_king_atlas(source: Image.Image) -> Image.Image:
    """Map the approved six-view artwork into the GeoModel's declared 64x64 atlas."""
    rgba = source.convert("RGBA")
    if rgba.size == (64, 64):
        return rgba.copy()
    if rgba.size != (1536, 1024):
        raise ValueError(f"Unexpected King Slime source size: {rgba.size}")
    return rgba.resize((64, 64), Image.Resampling.BOX)


def save_pair(image: Image.Image, name: str) -> None:
    for directory in (APPROVED, RUNTIME):
        directory.mkdir(parents=True, exist_ok=True)
        image.save(directory / name, optimize=True)


def build_contact_sheet() -> Image.Image:
    canvas = Image.new("RGBA", (1152, 720), (15, 17, 23, 255))
    draw = ImageDraw.Draw(canvas)
    font = ImageFont.load_default()
    entries = (
        ("BLUE SLIME — 64x32", "blauer_schleim.png"),
        ("GOLDEN SLIME — 64x32", "goldener_schleim.png"),
        ("ENDER SLIME — REPAIRED 64x32", "ender_schleim.png"),
        ("KING SLIME — REPAIRED 64x64", "king_slime_geo.png"),
    )
    for index, (label, name) in enumerate(entries):
        column, row = index % 2, index // 2
        left, top = column * 576, row * 360
        draw.rectangle((left + 12, top + 12, left + 563, top + 347),
                       fill=(23, 27, 36, 255), outline=(61, 69, 85, 255), width=2)
        with Image.open(RUNTIME / name) as source:
            texture = source.convert("RGBA")
        scale = min(8, 512 // texture.width, 288 // texture.height)
        preview = texture.resize((texture.width * scale, texture.height * scale),
                                 Image.Resampling.NEAREST)
        x = left + (576 - preview.width) // 2
        y = top + 35 + (300 - preview.height) // 2
        canvas.alpha_composite(preview, (x, y))
        draw.text((left + 24, top + 326), label, fill=(235, 239, 246, 255), font=font)
    return canvas


def main() -> None:
    REVIEW.mkdir(parents=True, exist_ok=True)
    for name in ("ender_schleim.png", "king_slime_geo.png"):
        backup = REVIEW / name.replace(".png", "_before_repair.png")
        if not backup.exists():
            shutil.copyfile(APPROVED / name, backup)

    with Image.open(APPROVED / "blauer_schleim.png") as template:
        save_pair(build_ender_atlas(template), "ender_schleim.png")
    with Image.open(REVIEW / "king_slime_geo_before_repair.png") as source:
        save_pair(build_king_atlas(source), "king_slime_geo.png")
    build_contact_sheet().save(REVIEW / "slime_runtime_after_repair.png", optimize=True)

    print("SLIME_TEXTURE_REPAIR_PASS ender=64x32 king=64x64")


if __name__ == "__main__":
    main()
