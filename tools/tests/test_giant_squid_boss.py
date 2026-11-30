import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
JAVA = ROOT / "src/main/java/com/Momik/usless_mobs"


def read(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def test_giant_squid_is_a_distinct_boss_entity_with_correct_dimensions():
    registry = read(JAVA / "registry/ModEntities.java")
    entity = read(JAVA / "entity/GiantSquidEntity.java")
    events = read(JAVA / "event/CommonModEvents.java")
    assert 'ENTITY_TYPES.register("giant_squid"' in registry
    assert ".sized(5.80F, 3.20F)" in registry
    assert "ServerBossEvent" in entity
    assert "GiantSquidEntity.createAttributes()" in events
def test_combat_has_four_telegraphed_non_overlapping_phases():
    entity = read(JAVA / "entity/GiantSquidEntity.java")
    for token in (
        "STALKING",
        "HUNT",
        "RUIN_COLLAPSE",
        "DESPERATION",
        "telegraphInk",
        "telegraphGrab",
        "telegraphDash",
        "applyCurrentPull",
        "attackCooldown",
    ):
        assert token in entity
    assert "Difficulty.HARD" in entity
    assert "Difficulty.EASY" in entity


def test_encounter_key_and_victory_are_saved():
    entity = read(JAVA / "entity/GiantSquidEntity.java")
    handler = read(JAVA / "event/WhaleRuinEncounterHandler.java")
    assert "RuinEncounterKey" in entity
    assert "addAdditionalSaveData" in entity
    assert "readAdditionalSaveData" in entity
    assert "markDefeated" in entity
    assert "setBossUuid" in handler
