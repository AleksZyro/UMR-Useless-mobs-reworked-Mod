from pathlib import Path

from PIL import Image

from tools.item_art import export_generated_icons as exporter


def test_corrupted_leggings_icon_is_the_authored_16x16_pixel_art_not_an_export():
    """The leggings icon is owned by build_armor_pixel_art.py (hand-authored 16x16, binary alpha); the exporter
    must not register a master for it, or a rerun would overwrite the authored icon."""
    import importlib.util
    root = Path(__file__).resolve().parents[3]
    assert all(item != "corrupted_crystal_leggings" for item, *_ in exporter.SINGLE_ICONS.values())
    spec = importlib.util.spec_from_file_location("build_armor_pixel_art",
                                                  root / "tools/armor_graphics/build_armor_pixel_art.py")
    art = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(art)
    rel = art.ICON_PATHS["corrupted_crystal_leggings"]
    assert "endermite" in Path(rel).parts
    expected = art.build_icons()[rel]
    with Image.open(root / rel) as image:
        assert image.size == (16, 16) and image.mode == "RGBA"
        assert image.getchannel("A").getextrema() == (0, 255)
        assert image.tobytes() == expected.convert("RGBA").tobytes()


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
