from __future__ import annotations

import json
from collections import defaultdict
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
ASSETS = ROOT / "src/main/resources/assets/usless_mobs"
MODELS = ASSETS / "models/item"


def test_runtime_discovered_mob_loot_items_have_inventory_models():
    for item_id in ("web_gland", "pressurized_ink_sac"):
        model = MODELS / f"{item_id}.json"
        assert model.is_file(), f"missing inventory model for {item_id}"
        data = json.loads(model.read_text(encoding="utf-8"))
        assert data["parent"] == "minecraft:item/generated"
        assert data["textures"]["layer0"]
TEXTURES = ASSETS / "textures/item"

ALLOWED_PRIMARY_ALIASES = {
    "usless_mobs:item/slime_kompass_00": {"slime_kompass", "slime_kompass_00"},
    "usless_mobs:item/site_compass_00": {"site_compass", "site_compass_00"},
    "usless_mobs:item/soul_compass/soul_compass_00": {"soul_compass", "soul_compass_00"},
}


def primary_texture(model: dict) -> str | None:
    textures = model.get("textures", {})
    return textures.get("layer0") or textures.get("main")


def test_all_primary_item_textures_are_local_present_and_unaliased():
    users: dict[str, set[str]] = defaultdict(set)

    for model_path in MODELS.glob("*.json"):
        model = json.loads(model_path.read_text(encoding="utf-8"))
        reference = primary_texture(model)
        if reference is None:
            continue
        assert reference.startswith("usless_mobs:item/"), (
            model_path.stem,
            "uses a vanilla or foreign primary texture",
            reference,
        )
        relative = reference.removeprefix("usless_mobs:item/")
        assert (TEXTURES / f"{relative}.png").is_file(), (
            model_path.stem,
            "missing primary texture",
            reference,
        )
        users[reference].add(model_path.stem)

    duplicates = {reference: item_ids for reference, item_ids in users.items() if len(item_ids) > 1}
    assert duplicates == ALLOWED_PRIMARY_ALIASES
