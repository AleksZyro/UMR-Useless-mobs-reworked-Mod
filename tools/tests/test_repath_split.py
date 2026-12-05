"""UMR / UMR Repath split (docs/UMR_V2_PLAN.md): Repath data lives only in the optional built-in pack."""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools" / "repath"))

import split_repath_data as split  # noqa: E402

MAIN = ROOT / "src/main/resources/data"
PACK = ROOT / "src/main/resources/repath"


def test_pack_metadata_is_present():
    meta = json.loads((PACK / "pack.mcmeta").read_text(encoding="utf-8"))
    assert meta["pack"]["pack_format"] == 15


CORE_RECIPE_DIRS = (MAIN / "usless_mobs/recipes", ROOT / "src/main/mobs/endermite/resources/data/usless_mobs/recipes")


def _ingredient_ids(value):
    if isinstance(value, dict):
        if isinstance(value.get("item"), str):
            yield value["item"]
        for nested in value.values():
            if isinstance(nested, (dict, list)):
                yield from _ingredient_ids(nested)
    elif isinstance(value, list):
        for nested in value:
            yield from _ingredient_ids(nested)


def test_no_main_recipe_crafts_repath_content():
    leaks = [f.name for d in CORE_RECIPE_DIRS for f in d.rglob("*.json")
             if split.is_repath(split.recipe_result(json.loads(f.read_text(encoding="utf-8"))) or "")]
    assert not leaks


def test_no_core_recipe_needs_a_repath_ingredient():
    """Without Repath its items are never dropped, so a core recipe must not depend on them."""
    blocked = []
    for d in CORE_RECIPE_DIRS:
        for f in d.rglob("*.json"):
            recipe = json.loads(f.read_text(encoding="utf-8"))
            inputs = {k: v for k, v in recipe.items() if k not in ("result", "type")}
            blocked += [f"{f.name}:{i}" for i in _ingredient_ids(inputs) if split.is_repath(i)]
    assert not blocked


def test_main_advancements_never_depend_on_pack_advancements():
    pack_ids = {"usless_mobs:" + f.relative_to(PACK / "data/usless_mobs/advancements").with_suffix("").as_posix()
                for f in (PACK / "data/usless_mobs/advancements").rglob("*.json")}
    for f in (MAIN / "usless_mobs/advancements").rglob("*.json"):
        parent = json.loads(f.read_text(encoding="utf-8")).get("parent")
        assert parent not in pack_ids, f"{f.name} hangs under Repath advancement {parent}"


def test_path_structures_only_generate_with_repath():
    modifiers = {f.stem for f in (MAIN / "usless_mobs/forge/biome_modifier").glob("*.json")}
    assert not modifiers & {"celestial_spire_modifier", "living_grove_modifier", "void_shrine_modifier"}
    assert (PACK / "data/usless_mobs/forge/biome_modifier/void_shrine_modifier.json").is_file()


def test_shared_loot_is_filtered_without_repath():
    glm = json.loads((MAIN / "forge/loot_modifiers/global_loot_modifiers.json").read_text(encoding="utf-8"))
    assert "usless_mobs:strip_repath_items" in glm["entries"]
    assert (MAIN / "usless_mobs/loot_modifiers/strip_repath_items.json").is_file()


def test_bosses_are_repath_and_list_mobs_are_core():
    for boss in ("king_schleim", "celestial_slime", "void_reaper", "living_boss", "witch_boss"):
        assert split.is_repath(f"usless_mobs:{boss}")
    for core in ("blauer_schleim_spawn_egg", "goldener_schleimball", "living_ocelot_spawn_egg",
                 "giant_squid_spawn_egg", "tentacle", "ice_arrow", "bear_claw"):
        assert not split.is_repath(f"usless_mobs:{core}")
