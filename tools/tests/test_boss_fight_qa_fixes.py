"""Regressions found by the full-AI boss fight QA (BossFightQa, 01.12.2026).

Each test pins the code-level guard for one bug that only showed up in a real fight:
- giant squid: a dash that left the water kept its velocity forever (flew 200 blocks off);
- witch boss: the inherited vanilla healing drink (~1.5 HP/s) out-healed a steady player;
- witch boss: an unlimited life brew loop held her around 80 % health;
- witch boss: the hurt-dodge hop teleported her through walls and off the arena edge;
- witch boss: the blink accepted any spot after 12 tries (no sight, any height).
"""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
JAVA = ROOT / "src/main/java/com/Momik/usless_mobs"


def read(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def method_body(source: str, signature: str) -> str:
    start = source.index(signature)
    depth = 0
    for i in range(source.index("{", start), len(source)):
        depth += {"{": 1, "}": -1}.get(source[i], 0)
        if depth == 0:
            return source[start:i + 1]
    raise AssertionError(f"unbalanced body: {signature}")


def test_squid_dash_ends_when_the_body_leaves_the_water():
    squid = read(JAVA / "entity/GiantSquidEntity.java")
    motion = method_body(squid, "private void applyMotion()")
    guard = motion.index("dashTicks > 0 && !isInWaterOrBubble()")
    assert "dashTicks = 0" in motion[guard:guard + 400]
    assert guard < motion.index("setDeltaMovement(dashVelocity)")
    assert "flopVelocity = Vec3.ZERO" in motion


def test_witch_boss_does_not_drink_the_vanilla_healing_potion():
    witch = read(JAVA / "entity/WitchBossEntity.java")
    ai = method_body(witch, "public void aiStep()")
    assert ai.index("super.aiStep()") < ai.index("blockVanillaHealingDrink()")
    block = method_body(witch, "private void blockVanillaHealingDrink()")
    assert "Potions.HEALING" in block and "setUsingItem(false)" in block
    assert "5CD17E52-A79A-43D3-A529-90FDE04B181E" in witch  # vanilla Witch.SPEED_MODIFIER_DRINKING_UUID


def test_witch_life_brew_is_capped_per_phase():
    witch = read(JAVA / "entity/WitchBossEntity.java")
    assert re.search(r"LIFE_BREWS_PER_PHASE = 2;", witch)
    assert "lifeBrewsThisPhase < LIFE_BREWS_PER_PHASE) offer.accept(Ability.LIFE_BREW" in witch
    assert "lifeBrewsThisPhase++" in method_body(witch, "private void lifeBrew()")
    assert "lifeBrewsThisPhase = 0" in witch  # reset when the new phase begins


def test_witch_dodge_only_moves_to_a_reachable_safe_spot():
    witch = read(JAVA / "entity/WitchBossEntity.java")
    dodge = method_body(witch, "private void rabbitDodge(")
    assert "safeDodgeSpot(candidate)" in dodge
    assert "if (dest != null)" in dodge
    safe = method_body(witch, "private boolean safeDodgeSpot(")
    assert "noCollision(this, box)" in safe
    assert "expandTowards(0.0D, -3.0D, 0.0D)" in safe  # ground within three blocks
    assert "ClipContext.Block.COLLIDER" in safe  # no hop through walls or glass


def test_witch_blink_requires_sight_and_the_targets_level():
    witch = read(JAVA / "entity/WitchBossEntity.java")
    blink = method_body(witch, "private boolean blink(")
    assert "attempt < 12" not in blink
    assert "!this.hasLineOfSight(target) || Math.abs(this.getY() - anchor.y) > 4.0D" in blink
