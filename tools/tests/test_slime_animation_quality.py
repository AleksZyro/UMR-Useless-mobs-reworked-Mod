import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
JAVA = ROOT / "src/main/java/com/Momik/usless_mobs/entity"
ANIMATIONS = ROOT / "src/main/resources/assets/usless_mobs/animations"


def _source(name: str) -> str:
    return (JAVA / name).read_text(encoding="utf-8")


def _animations(name: str) -> dict:
    return json.loads((ANIMATIONS / name).read_text(encoding="utf-8"))["animations"]


def test_king_slime_selects_idle_jump_and_death_animation():
    source = _source("KingSlimeEntity.java")
    animations = _animations("king_slime.animation.json")

    assert "JUMP_ANIM" in source and "DEATH_ANIM" in source
    assert "this.isDeadOrDying()" in source
    assert "this.onGround() ? IDLE_ANIM : JUMP_ANIM" in source
    assert "animation.king_slime.jump" in animations
    assert "animation.king_slime.death" in animations
    assert "crown" in animations["animation.king_slime.death"]["bones"]


def test_celestial_slime_has_airborne_and_death_motion():
    source = _source("CelestialSlimeEntity.java")
    animations = _animations("celestial_slime.animation.json")

    assert "JUMP_ANIM" in source and "DEATH_ANIM" in source
    assert "this.isDeadOrDying()" in source
    assert "this.onGround() ? IDLE_ANIM : JUMP_ANIM" in source
    assert "animation.celestial_slime.jump" in animations
    assert "animation.celestial_slime.death" in animations
