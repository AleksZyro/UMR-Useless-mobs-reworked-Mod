import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
CATALOG = ROOT / "tools/umr_core/core_mob_catalog.json"
ITEM_ROOT = ROOT / "src/main/java/com/Momik/usless_mobs/item"
ENTITY_ROOT = ROOT / "src/main/java/com/Momik/usless_mobs/entity"
COMBAT_DROP_ENTITIES = (
    "WebCaveSpiderEntity.java",
    "LivingSquidEntity.java",
    "GiantSquidEntity.java",
    "OctopusEntity.java",
    "RootedHuskEntity.java",
    "LivingGlowSquidEntity.java",
    "LivingBatEntity.java",
)


def _catalogue() -> list[dict[str, object]]:
    return json.loads(CATALOG.read_text(encoding="utf-8"))


def test_every_core_mob_has_a_base_reward():
    mobs = _catalogue()
    # 23 mobs (incl. the giant glow squid) + root spirit, witch hound, decoy (boss summons). The water shot is a
    # projectile and, like slime_spike and scythe_item, not part of the mob catalogue (tools/umr_core NON_GAMEPLAY).
    assert len(mobs) == 26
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


def test_combat_drops_require_player_credit_and_clamp_looting():
    for name in COMBAT_DROP_ENTITIES:
        source = (ENTITY_ROOT / name).read_text(encoding="utf-8")
        assert "recentlyHit" in source, name
        assert "Math.max(0, looting)" in source, name
        assert "spawnAtLocation" in source, name
