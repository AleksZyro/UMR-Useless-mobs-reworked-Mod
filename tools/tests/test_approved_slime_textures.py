import json
from pathlib import Path

from PIL import Image


ROOT = Path(__file__).resolve().parents[2]
RUNTIME = ROOT / "src/main/resources/assets/usless_mobs/textures/entity"
APPROVED = ROOT / "Grafiken/entity"
REVIEW = ROOT / "Modelle/Exports/slime_texture_review"
KING_GEO = ROOT / "src/main/resources/assets/usless_mobs/geo/king_slime.geo.json"

APPROVED_SLIME_TEXTURES = (
    "blauer_schleim.png",
    "goldener_schleim.png",
    "ender_schleim.png",
    "king_slime_geo.png",
)

EXPECTED_RUNTIME_SIZES = {
    "blauer_schleim.png": (64, 32),
    "goldener_schleim.png": (64, 32),
    "ender_schleim.png": (64, 32),
    "king_slime_geo.png": (128, 128),  # round-2 K1 rework, approved 2026-12-01
}


def test_runtime_slime_textures_match_the_approved_handmade_artwork():
    """Prevent generated noise or stray pixels from replacing approved pixel art."""
    for name in APPROVED_SLIME_TEXTURES:
        runtime = RUNTIME / name
        approved = APPROVED / name

        assert approved.is_file(), f"Missing approved artwork: {approved}"
        assert runtime.is_file(), f"Missing runtime texture: {runtime}"
        assert runtime.read_bytes() == approved.read_bytes(), (
            f"Runtime texture drifted from approved artwork: {name}"
        )


def test_runtime_slime_textures_match_their_model_uv_dimensions():
    for name, expected_size in EXPECTED_RUNTIME_SIZES.items():
        with Image.open(RUNTIME / name) as image:
            assert image.size == expected_size, (
                f"{name} must match its runtime UV atlas {expected_size}, got {image.size}"
            )


def test_king_slime_texture_matches_every_declared_geo_uv():
    geometry = json.loads(KING_GEO.read_text(encoding="utf-8"))["minecraft:geometry"][0]
    description = geometry["description"]
    atlas_size = (description["texture_width"], description["texture_height"])
    with Image.open(RUNTIME / "king_slime_geo.png") as image:
        assert image.size == atlas_size == (128, 128)

    for bone in geometry["bones"]:
        if bone["name"] == "crown":
            continue  # the crown has its own texture (king_slime_crown.png); see test_king_slime_crown_material
        for cube in bone.get("cubes", ()):
            for face, mapping in cube["uv"].items():
                start = mapping["uv"]
                size = mapping["uv_size"]
                end = (start[0] + size[0], start[1] + size[1])
                assert all(0 <= coordinate <= limit for coordinate, limit in zip(start, atlas_size)), (
                    f"{bone['name']}.{face} starts outside the King Slime atlas: {start}"
                )
                assert all(0 <= coordinate <= limit for coordinate, limit in zip(end, atlas_size)), (
                    f"{bone['name']}.{face} ends outside the King Slime atlas: {end}"
                )


def test_ender_slime_uses_a_clean_vanilla_atlas_without_white_speckles():
    with Image.open(RUNTIME / "ender_schleim.png") as image:
        pixels = tuple(image.convert("RGBA").getdata())
    opaque = tuple(pixel for pixel in pixels if pixel[3] > 0)
    near_white = tuple(
        pixel for pixel in opaque
        if pixel[0] >= 235 and pixel[1] >= 235 and pixel[2] >= 235
    )
    assert not near_white
    assert any(pixel[0] >= 70 and pixel[2] >= 120 for pixel in opaque)
    assert any(pixel[1] >= 130 and pixel[2] >= 150 for pixel in opaque)
    assert len(set(opaque)) >= 10


def test_repaired_slimes_have_a_readable_nearest_neighbour_contact_sheet():
    path = REVIEW / "slime_runtime_after_repair.png"
    assert path.is_file()
    with Image.open(path) as image:
        assert image.size == (1152, 720)
        assert len(set(image.convert("RGBA").getdata())) >= 20


def test_original_contact_sheet_sources_are_preserved_for_review():
    expected = {
        "ender_schleim_before_repair.png": (1024, 512),
        "king_slime_geo_before_repair.png": (1536, 1024),
    }
    for name, size in expected.items():
        with Image.open(REVIEW / name) as image:
            assert image.size == size
