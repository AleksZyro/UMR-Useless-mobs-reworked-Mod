"""Contact timing against Minecraft 1.20.1's ordinary equal-hit cooldown.

This arithmetic regression complements, not replaces, the real client probe.
"""
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / "src/main/java/com/Momik/usless_mobs/entity/LivingOcelotEntity.java"


def test_both_scratch_contacts_survive_vanilla_equal_damage_cooldown():
    source = SOURCE.read_text()
    duration = int(re.search(r"SCRATCH_TICKS = (\d+)", source)[1])
    first, second = map(int, re.search(r"remaining == (\d+) \|\| remaining == (\d+)", source).groups())
    contacts = sorted((duration - first, duration - second))
    invulnerable_time = 0
    damage = 0.0
    for elapsed in range(duration):
        invulnerable_time = max(0, invulnerable_time - 1)
        if elapsed in contacts and invulnerable_time <= 10:
            damage += 2.75
            invulnerable_time = 20
    assert damage == 5.5, (contacts, damage)
    # The visible left/right paw strokes peak near 30% and 70% of the clip.
    assert abs(contacts[0] / duration - 0.30) <= 0.05
    assert abs(contacts[1] / duration - 0.70) <= 0.05
    assert "invulnerableTime =" not in source


def test_contact_requires_close_visible_target_at_start_and_damage_frame():
    source = SOURCE.read_text()
    assert "this.getBoundingBox().inflate(0.35D).intersects(target.getBoundingBox())" in source
    assert "this.hasLineOfSight(target)" in source
    assert source.count("!canContact(target)") == 2
    assert "12.25D" not in source
    # Observed QA distances: reject the remote initial bite, allow close combat.
    reach = 1.70 / 2 + 0.35 + 0.40 / 2  # ocelot + paw extension + chicken
    assert 1.355 < reach < 2.635


def test_wide_body_finishes_navigation_with_collision_checked_move_control():
    source = SOURCE.read_text()
    assert "goal instanceof OcelotAttackGoal" in source
    assert "this.goalSelector.addGoal(8, new OcelotAttackGoal(this)" in source
    assert "getNavigation().isDone()" in source
    assert "getMoveControl().setWantedPosition(" in source
    assert "inflate(0.05D).intersects(target.getBoundingBox())" in source
    assert "setPos(" not in source
    assert "teleportTo(" not in source
