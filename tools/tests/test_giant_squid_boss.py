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
def test_combat_has_three_phases_with_transitions_and_a_desperation_move():
    entity = read(JAVA / "entity/GiantSquidEntity.java")
    for token in (
        "STALKING",
        "HUNT",
        "FRENZY",
        "HUNT_THRESHOLD = 0.66F",
        "FRENZY_THRESHOLD = 0.33F",
        "DESPERATION_THRESHOLD",
        "startTransition",
        "startMaelstrom",
        '"roar"',
        "refreshBossBar",
        "telegraphInk",
        "telegraphGrab",
        "telegraphDash",
        "telegraphSlam",
        "telegraphSweep",
        "telegraphVortex",
        "telegraphAbyss",
        "telegraphBreach",
        "applyCurrentPull",
        "attackCooldown",
        "tickStranded",
        "threat",
    ):
        assert token in entity, token
    assert "Difficulty.HARD" in entity
    assert "Difficulty.EASY" in entity
    # no attack may break or place blocks (mobGriefing never needed)
    assert "destroyBlock" not in entity and "setBlock" not in entity


def test_boss_clips_exist_for_every_triggered_ability():
    anim = json.loads((ROOT / "src/main/resources/assets/usless_mobs/animations/giant_squid.animation.json").read_text(encoding="utf-8"))
    glow = json.loads((ROOT / "src/main/resources/assets/usless_mobs/animations/giant_glow_squid.animation.json").read_text(encoding="utf-8"))
    for clip in ("slam", "sweep", "vortex", "abyss", "breach", "crush", "roar", "flop",
                 "attack_fast", "grab_fast", "ink_fast", "slam_fast", "sweep_fast"):
        assert f"animation.giant_squid.{clip}" in anim["animations"], clip
        assert f"animation.giant_glow_squid.{clip}" in glow["animations"], clip
    for clip in ("lure", "mines"):
        assert f"animation.giant_glow_squid.{clip}" in glow["animations"], clip
    # the fast variants release 0.6 s earlier (telegraph 14 instead of 26 ticks)
    for clip in ("attack", "grab", "ink", "slam", "sweep"):
        full = anim["animations"][f"animation.giant_squid.{clip}"]["animation_length"]
        fast = anim["animations"][f"animation.giant_squid.{clip}_fast"]["animation_length"]
        assert abs(full - fast - 0.6) < 1e-6, clip


def test_glow_squid_inherits_the_boss_and_swaps_ink_for_light():
    glow = read(JAVA / "entity/GiantGlowSquidEntity.java")
    assert "extends GiantSquidEntity" in glow
    for token in ("Attack.LURE", "Attack.MINES", "pool.remove(Attack.ABYSS)", "phaseBurst", "phaseColor"):
        assert token in glow, token


def test_encounter_key_and_victory_are_saved():
    entity = read(JAVA / "entity/GiantSquidEntity.java")
    handler = read(JAVA / "event/WhaleRuinEncounterHandler.java")
    assert "RuinEncounterKey" in entity
    assert "addAdditionalSaveData" in entity
    assert "readAdditionalSaveData" in entity
    assert "markDefeated" in entity
    assert "setBossUuid" in handler
