from pathlib import Path

from PIL import Image

from tools.item_art import export_generated_icons as exporter


def test_single_corrupted_leggings_master_is_registered_and_transparent():
    item_id, output, size = exporter.SINGLE_ICONS["corrupted_crystal_leggings_transparent_v1.png"]
    assert item_id == "corrupted_crystal_leggings"
    assert "endermite" in output.parts
    assert size == 128
    with Image.open(exporter.GENERATED / "corrupted_crystal_leggings_transparent_v1.png") as image:
        assert image.mode == "RGBA"
        alpha = image.getchannel("A")
        assert alpha.getextrema() == (0, 255)


def test_single_icon_export_is_64_square_and_keeps_transparency(tmp_path: Path):
    source = Image.new("RGBA", (80, 120), (0, 0, 0, 0))
    for x in range(20, 60):
        for y in range(10, 110):
            source.putpixel((x, y), (80, 30, 140, 255))
    exporter.export_icon(source, "sample", tmp_path)
    with Image.open(tmp_path / "sample.png") as icon:
        assert icon.size == (64, 64)
        assert icon.mode == "RGBA"
        assert icon.getpixel((0, 0))[3] == 0


def test_bat_wing_chroma_master_is_registered_and_green_is_removed():
    item_id, output = exporter.SINGLE_CHROMA_ICONS["bat_wing_master_v1.png"]
    assert item_id == "bat_wing"
    assert output.parts[-1] == "living"
    sample = Image.new("RGB", (2, 1))
    sample.putdata(((0, 255, 0), (70, 25, 30)))
    cleaned = exporter.remove_chroma_green(sample)
    assert cleaned.getpixel((0, 0))[3] == 0
    assert cleaned.getpixel((1, 0)) == (70, 25, 30, 255)
