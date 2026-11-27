"""Structural safeguards; the real client remains the contact/pose evidence."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ENTITY = ROOT / 'src/main/java/com/Momik/usless_mobs/entity/RootedHuskEntity.java'
CLIENT = ROOT / 'src/main/java/com/Momik/usless_mobs/client'


def test_husk_schedules_damage_instead_of_hitting_before_windup():
    source = ENTITY.read_text()
    start = source.split('public boolean doHurtTarget(Entity target)', 1)[1].split('\n    private ', 1)[0]
    assert 'super.doHurtTarget(target)' not in start
    assert 'this.entityData.set(AXE_TICKS, AXE_DURATION)' in start
    assert 'AXE_DURATION = 12' in source
    assert 'AXE_CONTACT_REMAINING = 4' in source
    assert 'remaining == AXE_CONTACT_REMAINING' in source
    assert 'private boolean applyAxeHit(Entity target)' in source
    assert source.count('super.doHurtTarget(target)') == 1


def test_husk_rechecks_range_los_and_cancelled_target_before_damage():
    source = ENTITY.read_text()
    assert 'inflate(0.45D).intersects(target.getBoundingBox())' in source
    assert 'this.hasLineOfSight(target)' in source
    assert 'this.getTarget() != target' in source
    assert 'this.isNoAi()' in source
    assert 'this.isAlive()' in source
    assert 'this.level().isClientSide' in source
    assert 'invulnerableTime =' not in source


def test_husk_renderer_and_observer_follow_same_synced_clock():
    rig = (CLIENT / 'ExactWeightedRig.java').read_text()
    qa = (CLIENT / 'BackgroundVisualQa.java').read_text()
    pose = (CLIENT / 'ExactWeightedRigPose.java').read_text()
    assert 'husk.getAxeAttackProgress(partialTicks)' in rig
    assert 'husk.getAxeAttackProgress(0)' in qa
    assert 'huskAxeLift(attackProgress)' in pose
    assert '2.0F / 3.0F' in pose
    assert '0.35F' in pose
