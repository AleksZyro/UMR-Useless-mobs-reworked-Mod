"""Bindings not exercised by the dedicated server (renderer/particle packet guards)."""
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[2]
JAVA = ROOT / 'src/main/mobs/endermite/java/net/mysith'


def test_shake_renderer_uses_only_synced_sunlight():
    source = (JAVA / 'client/CorruptedSilverfishCuboidRenderer.java').read_text()
    assert re.search(r'boolean isShaking\(CorruptedSilverfishEntity entity\)\s*\{\s*return entity.isInDirectSunlight\(\);\s*}', source)
    entity = (JAVA / 'silverfish/CorruptedSilverfishEntity.java').read_text()
    assert 'SynchedEntityData.defineId(' in entity
    assert 'this.entityData.set(IN_DIRECT_SUNLIGHT, this.hasDirectSunlight())' in entity


def test_zero_particles_never_send_count_zero_packets():
    source = (JAVA / 'silverfish/CorruptedSilverfishEntity.java').read_text()
    effect = source.split('protected boolean emitCrystalEffect(')[1].split('private void panicBurst')[0]
    assert re.search(r'if \(effect.dust > 0\)\s*\{\s*serverLevel.sendParticles\(ModParticles.SILVERFISH_SPARK', effect)
    assert re.search(r'if \(effect.chips > 0\)\s*\{\s*serverLevel.sendParticles\(ModParticles.SILVERFISH_SHARD', effect)


def test_lunge_has_no_warning_line_or_spark_trail():
    source = (JAVA / 'silverfish/CorruptedSilverfishAttackGoal.java').read_text()
    assert 'SILVERFISH_SPARK' not in source
    assert source.count('sendParticles(') == 1  # Only the circle's showRing helper.
    start = source.split('public void start()')[1].split('public boolean canContinueToUse()')[0]
    assert re.search(r'if \(attack == Attack.NOVA\)\s*\{\s*mob.emitCrystalEffect\(CorruptedSilverfishEntity.CrystalEffect.CHARGE', start)


def test_bite_does_not_stack_ground_strike_on_lunge():
    source = (JAVA / 'silverfish/CorruptedSilverfishEntity.java').read_text()
    attack = source.split('public boolean doHurtTarget(')[1].split('public void aiStep()')[0]
    assert re.search(r'if \(this.crystalAttackGoal == null \|\| !this.crystalAttackGoal.isLunging\(\)\)\s*\{\s*this.triggerAnim\("action", "attack"\)', attack)


def test_existing_assets_and_controller_are_outside_this_patch():
    before = ROOT / 'output/silverfish-combat-v09-20261013/before/CorruptedSilverfishEntity.java'
    entity = JAVA / 'silverfish/CorruptedSilverfishEntity.java'
    assert entity.read_text().split('public void registerControllers(')[1] == before.read_text().split('public void registerControllers(')[1]
