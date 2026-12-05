"""Structural guard only; runGameTestServer is the behavioural proof."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def test_husk_cases_live_in_separate_nonrelease_source_set():
    build = (ROOT / 'build.gradle').read_text()
    assert 'source sourceSets.gametest' in build
    assert "project.file('run-gametest')" in build
    source = ROOT / 'src/gametest/java/com/Momik/usless_mobs/gametest/HuskContactGameTests.java'
    assert source.is_file()
    code = source.read_text()
    for case in ['delayedSingleHit', 'targetChanged', 'aiDisabled', 'targetMovedAway',
                 'wallBlocksContact', 'targetRemoved', 'attackerKilled']:
        assert 'void ' + case + '(' in code
    assert 'helper.succeed()' in code
    assert 'targetSelector.removeAllGoals' in code
    assert not (ROOT / 'src/main/java/com/Momik/usless_mobs/gametest/HuskContactGameTests.java').exists()
    fixture = ROOT / 'src/gametest/structures/umr_combat_empty.snbt'
    assert fixture.is_file()
