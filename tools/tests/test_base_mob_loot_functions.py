import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
CATALOG = ROOT / "tools/umr_core/core_mob_catalog.json"
ITEM_ROOT = ROOT / "src/main/java/com/Momik/usless_mobs/item"


def _catalogue() -> list[dict[str, object]]:
    return json.loads(CATALOG.read_text(encoding="utf-8"))


def test_every_core_mob_has_a_base_reward():
    mobs = _catalogue()
    assert len(mobs) == 22
    missing = [
        str(mob["id"])
        for mob in mobs
        if not mob["base_drops"] and mob["base_role"] != "utility"
    ]
    assert missing == []


def test_further_endgame_rewards_are_not_base_drops():
    blocked = {
        "void_vitality_template",
        "celestial_vitality_template",
        "balance_upgrade_template",
        "true_void_template",
        "true_celestial_template",
        "true_living_template",
        "void_talisman",
        "celestial_talisman",
        "living_talisman",
    }
    declared = {str(drop) for mob in _catalogue() for drop in mob["base_drops"]}
    assert blocked.isdisjoint(declared)


def test_active_loot_has_cooldowns_and_server_guards():
    for name in (
        "VoidSlimeballItem",
        "CelestialCrystalItem",
        "FrostCoreItem",
        "CoralScaleItem",
        "WebGlandItem",
        "PressurizedInkSacItem",
        "LivingCoreItem",
    ):
        source = (ITEM_ROOT / f"{name}.java").read_text(encoding="utf-8")
        assert "level.isClientSide" in source, name
        assert "addCooldown" in source, name
        assert "instabuild" in source, name
