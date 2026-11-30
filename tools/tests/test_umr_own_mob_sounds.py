"""Every UMR mob uses its own sounds: no vanilla SoundEvents for a mob's voice or abilities, and the
mobs that extend a vanilla class override the voice they would otherwise inherit."""
from __future__ import annotations

import re
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
SRC = ROOT / "src/main/java/com/Momik/usless_mobs"
MOB_FILES = [
    "entity/BlueSlimeEntity.java", "entity/CelestialSlimeEntity.java", "entity/CoralDrownedEntity.java",
    "entity/EnderSlimeEntity.java", "entity/FrostStrayEntity.java", "entity/GiantSquidEntity.java", "entity/GiantGlowSquidEntity.java",
    "entity/HelpingAllayEntity.java", "entity/KingSlimeEntity.java", "entity/LivingAxolotlEntity.java",
    "entity/LivingBatEntity.java", "entity/LivingBossEntity.java", "entity/LivingGlowSquidEntity.java",
    "entity/LivingOcelotEntity.java", "entity/LivingPolarBearEntity.java", "entity/LivingSquidEntity.java",
    "entity/OctopusEntity.java", "entity/RootedHuskEntity.java", "entity/WaterShotProjectile.java",
    "entity/WebCaveSpiderEntity.java", "entity/WitchBossEntity.java", "entity/WitchDecoyEntity.java",
    "entity/WitchHoundEntity.java", "event/LivingMobReworkHandler.java", "event/SlimeKillTracker.java",
]
VOICE = {
    "entity/KingSlimeEntity.java": ("getHurtSound", "getDeathSound", "getSquishSound", "getJumpSound"),
    "entity/BlueSlimeEntity.java": ("getHurtSound", "getDeathSound", "getSquishSound", "getJumpSound"),
    "entity/EnderSlimeEntity.java": ("getHurtSound", "getDeathSound", "getSquishSound", "getJumpSound"),
    "entity/CelestialSlimeEntity.java": ("getHurtSound", "getDeathSound", "getSquishSound", "getJumpSound", "attackSound"),
    "entity/HelpingAllayEntity.java": ("getAmbientSound", "getHurtSound", "getDeathSound"),
    "entity/OctopusEntity.java": ("getAmbientSound", "getHurtSound", "getDeathSound", "getSquirtSound"),
    "entity/GiantGlowSquidEntity.java": ("getAmbientSound", "getHurtSound", "getDeathSound", "getSquirtSound"),
}


@pytest.mark.parametrize("rel", MOB_FILES)
def test_mob_code_plays_no_vanilla_sound_event(rel):
    source = (SRC / rel).read_text(encoding="utf-8")
    assert not re.findall(r"SoundEvents\.[A-Z_]+", source), rel


@pytest.mark.parametrize("rel,methods", VOICE.items())
def test_mob_overrides_its_inherited_voice(rel, methods):
    source = (SRC / rel).read_text(encoding="utf-8")
    for method in methods:
        body = re.search(method + r"\([^)]*\)\s*\{\s*return ([^;]+);", source)
        assert body and "ModSounds." in body.group(1), (rel, method)
