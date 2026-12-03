import hashlib
import json
from pathlib import Path

from PIL import Image


ROOT = Path(__file__).resolve().parents[2]
RUNTIME = ROOT / "src/main/resources/assets/usless_mobs/textures/entity"
REVIEW = ROOT / "Modelle/Exports/slime_texture_review"
KING_GEO = ROOT / "src/main/resources/assets/usless_mobs/geo/king_slime.geo.json"

# Andrin, 03.12.2026: "Schleim passt" - the slimes as they are in the game are approved. The reference is the
# runtime texture itself (pinned by SHA-256), no longer the old pixel art in Grafiken/entity. A deliberate new
# approval updates the hash here.
APPROVED_SLIME_TEXTURES = {
    "blauer_schleim.png": "ee90b13ebc11de226ca0b52f5a2905b4a7a602d4df66fbc0a90a54c265101ea5",
    "goldener_schleim.png": "670bf312fa916f45b531a0efa3442fc12b65c63e654a481b94378502ac50413f",
    "ender_schleim.png": "4da43e5c9e4f4c70ce60be5c8a1534d10df0cf192f132abb9dfb0bfdaaee2f2c",
    "king_slime_geo.png": "790f3d45f6cb4e24bfbfe624cee282d75adbd9e27e826bd0aa9f5477415b68a0",   # K1
    "king_slime_crown.png": "8e8b2c5cf3da21a6509dc1baec46b80cbe2894e3acb2761f86e804678a8748ba",
    "celestial_slime.png": "9193fc771274a6fd1829ddb9d498f58a7d29f1fcf5d9dfdb7d421ebd98be958d",   # C1
    "celestial_slime_glowmask.png": "66c2e571a19461c273e0138b73039937a4794396e9613de49c163049f50d607f",
}

EXPECTED_RUNTIME_SIZES = {
    "blauer_schleim.png": (64, 32),
    "goldener_schleim.png": (64, 32),
    "ender_schleim.png": (64, 32),
    "king_slime_geo.png": (128, 128),  # round-2 K1 rework, approved 2026-12-01
    "celestial_slime.png": (128, 128),  # round-2 C1, approved 2026-12-01
    "celestial_slime_glowmask.png": (128, 128),
}


def test_runtime_slime_textures_are_the_approved_ones():
    """Prevent generated noise or stray pixels from replacing the approved slimes."""
    for name, digest in APPROVED_SLIME_TEXTURES.items():
        runtime = RUNTIME / name
        assert runtime.is_file(), f"Missing runtime texture: {runtime}"
        assert hashlib.sha256(runtime.read_bytes()).hexdigest() == digest, (
            f"Runtime texture differs from the approved slime: {name}"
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
