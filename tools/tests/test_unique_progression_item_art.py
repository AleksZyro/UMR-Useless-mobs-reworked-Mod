import json
from pathlib import Path

from PIL import Image


ROOT = Path(__file__).resolve().parents[2]
ASSETS = ROOT / "src/main/resources/assets/usless_mobs"


UNIQUE_ICON_ITEMS = (
    "awakened_bearclaw_necklace",
    "awakened_celestial_crystal",
    "awakened_living_crystal",
    "awakened_void_crystal",
    "balance_catalyst",
    "celestial_vitality_template",
    "void_vitality_template",
    "balance_upgrade_template",
    "true_void_template",
    "true_celestial_template",
    "true_living_template",
    "helping_soul",
    "living_crystal",
    "void_core",
    "void_slime_core_sword",
    "celestial_slime_core_sword",
    "balance_slime_core_sword",
    "glow_flare",
    "potion_of_life",
    "lore_tome",
    "netherite_slime_core_sword",
    "bear_claw",
    "bearclaw_necklace",
    "frost_core",
    "living_core",
    "nature_crystal",
    "living_tissue",
    "axolotl_gills",
    "coral_scale",
    "tentacle",
    "glowbait_fishing_rod",
    "ice_arrow",
    "true_living_axe",
    "true_celestial_sword",
    "true_void_sword",
)


def test_major_progression_items_have_unique_named_textures():
    pixel_payloads: dict[bytes, str] = {}

    for item_id in UNIQUE_ICON_ITEMS:
        model_path = ASSETS / f"models/item/{item_id}.json"
        model = json.loads(model_path.read_text(encoding="utf-8"))
        if model.get("loader") == "forge:separate_transforms":
            # pack-style 3D swords: the inventory icon is the gui perspective sprite
            assert model["textures"]["particle"] == f"usless_mobs:item/{item_id}"
            model = model["perspectives"]["gui"]
        textures = model["textures"]
        primary_texture = textures.get("layer0", textures.get("main"))
        assert primary_texture == f"usless_mobs:item/{item_id}"
        if "particle" in textures:
            assert textures["particle"] == primary_texture

        texture_path = ASSETS / f"textures/item/{item_id}.png"
        assert texture_path.is_file(), (item_id, "missing unique texture")
        with Image.open(texture_path) as source:
            image = source.convert("RGBA")
            assert image.width == image.height
            assert image.width in {16, 32, 64, 128, 256}
            assert image.getchannel("A").getbbox() is not None
            payload = image.tobytes()

        assert payload not in pixel_payloads, (
            item_id,
            "duplicates",
            pixel_payloads.get(payload),
        )
        pixel_payloads[payload] = item_id
