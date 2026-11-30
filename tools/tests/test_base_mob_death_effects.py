from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
EVENT = ROOT / "src/main/java/com/Momik/usless_mobs/event/BaseMobDeathEffects.java"


def test_death_effects_are_server_side_event_driven_and_do_not_touch_loot():
    source = EVENT.read_text(encoding="utf-8")

    assert "LivingDeathEvent" in source
    assert "@SubscribeEvent" in source
    assert "instanceof ServerLevel" in source
    assert "sendParticles" in source
    assert "dropAllDeathLoot" not in source
    assert "dropCustomDeathLoot" not in source
    assert "tickDeath" not in source


def test_every_exact_mesh_family_has_a_distinct_effect_route():
    source = EVENT.read_text(encoding="utf-8")

    for family in (
        "BlueSlimeEntity", "KingSlimeEntity", "EnderSlimeEntity",
        "CelestialSlimeEntity", "CorruptedSilverfishEntity",
        "LivingBossEntity", "FrostStrayEntity", "WebCaveSpiderEntity",
        "GiantSquidEntity", "GiantGlowSquidEntity",
        "CoralDrownedEntity", "OctopusEntity", "WitchBossEntity",
        "HelpingAllayEntity", "LivingSquidEntity", "LivingGlowSquidEntity",
        "LivingPolarBearEntity", "LivingAxolotlEntity", "LivingOcelotEntity",
        "LivingBatEntity", "RootedHuskEntity",
        "SoulEndermite", "VoidReaperEntity",
    ):
        assert family in source

    assert "Math.min(48" in source
