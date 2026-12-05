"""Synthetic log fixtures test the audit, not Minecraft or visual quality."""
import importlib.util
from pathlib import Path
import subprocess
import sys

import pytest

ROOT = Path(__file__).resolve().parents[2]


def audit(text):
    path = ROOT / 'tools/visual_qa/audit_ocelot_combat.py'
    assert path.is_file(), 'Missing combat-evidence audit'
    spec = importlib.util.spec_from_file_location('combat_audit', path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.audit(text)


GOOD = '''QA_COMBAT_START scene=ocelot targetAssignedOnce=true health=1000.0 distance=3.0
QA_COMBAT_DAMAGE scene=ocelot tick=38 amount=2.75 healthBefore=1000.0 action=2 progress=0.2916667 distance=1.1056933
QA_COMBAT_DAMAGE scene=ocelot tick=48 amount=2.75 healthBefore=997.25 action=2 progress=0.7083334 distance=1.1056933
QA_COMBAT_DAMAGE scene=ocelot tick=76 amount=5.0 healthBefore=994.5 action=1 progress=0.5 distance=1.1056933
QA_COMBAT_END scene=ocelot health=989.5 damageEvents=3
QA_SCENE_CLEANUP_COMPLETE scene=ocelot
QA_HITBOX_STATE_RESTORED value=false
'''


def test_accepts_paired_contacts_and_confirmed_health_loss():
    result = audit(GOOD)
    assert result['scratch_pairs'] == 1
    assert result['damage_events'] == 3
    assert result['health_loss'] == 10.5
    assert result['visual_approval'] is False


@pytest.mark.parametrize('before,after', [
    ('distance=1.1056933', 'distance=2.635'),
    ('tick=48', 'tick=43'),
    ('progress=0.7083334', 'progress=0.35714287'),
    ('healthBefore=997.25', 'healthBefore=1000.0'),
    ('health=989.5', 'health=990.0'),
    ('damageEvents=3', 'damageEvents=2'),
    ('QA_SCENE_CLEANUP_COMPLETE', 'NOT_CLEANED'),
    ('QA_HITBOX_STATE_RESTORED', 'NOT_RESTORED'),
    ('amount=2.75', 'amount=NaN'),
])
def test_rejects_inconsistent_or_failed_evidence(before, after):
    with pytest.raises(ValueError):
        audit(GOOD.replace(before, after))


def test_rejects_only_one_scratch_even_when_health_and_count_match():
    text = '\n'.join(line for line in GOOD.splitlines() if 'tick=48' not in line)
    text = text.replace('healthBefore=994.5', 'healthBefore=997.25')
    text = text.replace('health=989.5', 'health=992.25').replace('damageEvents=3', 'damageEvents=2')
    with pytest.raises(ValueError, match='scratch'):
        audit(text)


def test_rejects_empty_and_combined_runs():
    for text in ('', GOOD + GOOD):
        with pytest.raises(ValueError):
            audit(text)


def test_runner_requires_combat_audit_for_ocelot():
    runner = (ROOT / 'tools/visual_qa/run-pilot-review.ps1').read_text()
    assert 'audit_ocelot_combat.py' in runner
    assert 'Combat evidence audit failed' in runner


def test_cli_accepts_windows_log_prefixes(tmp_path):
    log = tmp_path / 'windows.log'
    log.write_bytes(('Forge \u2014 test\n' + GOOD).encode('cp1252'))
    result = subprocess.run([sys.executable, str(ROOT / 'tools/visual_qa/audit_ocelot_combat.py'), str(log)],
                            capture_output=True, text=True)
    assert result.returncode == 0, result.stdout
    assert 'OCELOT_COMBAT_EVIDENCE_PASS' in result.stdout
