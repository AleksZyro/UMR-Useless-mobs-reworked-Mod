import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
JAVA = ROOT / "src/main/mobs/endermite/java/net/mysith/entity"
ASSETS = ROOT / "src/main/resources/assets/usless_mobs"


def _source(name: str) -> str:
    return (JAVA / name).read_text(encoding="utf-8")


def _animations(name: str) -> dict:
    return json.loads((ASSETS / "animations" / name).read_text(encoding="utf-8"))["animations"]


def _bones(name: str) -> set[str]:
    geometry = json.loads((ASSETS / "geo" / name).read_text(encoding="utf-8"))
    return {bone["name"] for bone in geometry["minecraft:geometry"][0]["bones"]}


def test_soul_endermite_selects_natural_combat_and_death_states():
    source = _source("SoulEndermite.java")
    animations = _animations("soul_endermite.animation.json")
    required = {
        "animation.soul_endermite.idle",
        "animation.soul_endermite.move",
        "animation.soul_endermite.attack",
        "animation.soul_endermite.hurt",
        "animation.soul_endermite.death",
    }

    assert required <= animations.keys()
    assert "this.isDeadOrDying()" in source
    assert "this.hurtTime > 0" in source
    assert "this.swinging" in source
    assert "state.isMoving()" in source
    assert animations["animation.soul_endermite.death"].get("loop") is False
    assert 1.0 <= animations["animation.soul_endermite.death"]["animation_length"] <= 3.0


def test_void_reaper_death_and_hurt_preempt_action_clips():
    source = _source("VoidReaperEntity.java")
    animations = _animations("void_reaper.animation.json")

    assert "animation.void_reaper.hurt" in animations
    assert "animation.void_reaper.death" in animations
    controller = source[source.index("public void registerControllers"):]
    assert controller.index("this.isDeadOrDying()") < controller.index("ACTION_CLEAVE")
    assert controller.index("this.hurtTime > 0") < controller.index("ACTION_CLEAVE")
    assert animations["animation.void_reaper.death"].get("loop") is False
    assert 1.0 <= animations["animation.void_reaper.death"]["animation_length"] <= 3.0


def test_endermite_and_reaper_clips_only_target_runtime_bones():
    for animation_file, geometry_file in (
        ("soul_endermite.animation.json", "soul_endermite.geo.json"),
        ("void_reaper.animation.json", "void_reaper.geo.json"),
    ):
        runtime_bones = _bones(geometry_file)
        for clip_name, clip in _animations(animation_file).items():
            unknown = set(clip.get("bones", {})) - runtime_bones
            assert not unknown, f"{clip_name} targets missing bones: {sorted(unknown)}"
