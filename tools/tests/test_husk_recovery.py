from pathlib import Path
import json
import re
import subprocess

import pytest

ROOT = Path(__file__).resolve().parents[2]


@pytest.mark.parametrize('flags,accepted', [
    ('-Mob rooted_husk -HeadStudy -BodyStudy -LimbStudy -AttackStudy axe_recovery', True),
    ('-AttackStudy axe_recovery', False),
    ('-Mob rooted_husk -HeadStudy -BodyStudy -LimbStudy -MaterialStudy -AttackStudy axe_recovery', False),
])
def test_recovery_review_requires_the_same_explicit_husk_candidate(flags, accepted):
    prefix = (ROOT/'tools/visual_qa/run-gecko-idle-review.ps1').read_text().split('$qaRoot=', 1)[0]
    result = subprocess.run(['powershell', '-NoProfile', '-NonInteractive', '-Command',
        '& {\n'+prefix+"\nWrite-Output 'VALIDATED'\n} -ReviewName parameter-test "+flags],
        capture_output=True, text=True, timeout=20)
    assert (result.returncode == 0 and 'VALIDATED' in result.stdout) == accepted, result.stderr


def test_recovery_probe_uses_real_target_loss_and_bounded_render_trace():
    src = (ROOT/'src/main/java/com/Momik/usless_mobs/client/BackgroundVisualQa.java').read_text()
    assert 'QA_HUSK_RECOVERY_FRAME' in src
    assert 'QA_HUSK_RECOVERY_CANCEL' in src
    assert 'readyTicks >= 160 && readyTicks <= 180' in src
    assert 'runGeckoHuskRecoverySequence' in src


def test_historical_client_proves_cancel_snap():
    from tools.visual_qa.audit_husk_recovery import report
    result = report(ROOT/'Modelle/Exports/model_qa/rooted-husk-recovery-before-20260903')
    assert result['render_samples'] > 100
    assert result['largest_cancel_edge_degrees'] > 60
    assert result['final_clip'] == 'animation.rooted_husk.idle'


def test_only_return_to_idle_blends_so_attack_contact_clock_is_not_delayed():
    src = (ROOT/'src/main/java/com/Momik/usless_mobs/client/GeckoHuskPilotRenderer.java').read_text()
    assert 'state.getController().transitionLength(entity.isAxeAttacking() ? 0 : 5)' in src


def test_actual_smoothed_cancel_keeps_parts_continuous_and_stops_damage():
    from tools.visual_qa.audit_husk_recovery import report, frames
    from tools.visual_qa.gecko_review_inputs import audit_archive
    review = ROOT/'Modelle/Exports/model_qa/rooted-husk-recovery-smooth-20260903'
    assert audit_archive(review/'inputs')['mob'] == 'rooted_husk'
    result = report(review)
    assert result['render_samples'] > 100
    assert result['largest_cancel_edge_degrees'] < 5
    assert result['largest_later_step_degrees'] < 15
    assert 4.8 <= result['idle_running_after_ticks'] <= 5.3
    assert result['final_clip'] == 'animation.rooted_husk.idle'
    trace = frames(review)
    for frame in trace:
        assert frame['axe_draws'] == 1
        if frame['entity_attack_active'] and frame['controller_state'] == 'RUNNING':
            assert frame['controller_tick'] == pytest.approx(frame['entity_attack_progress']*12, abs=1e-5)
    # Bones not tracked by the idle clip must also return, not remain bent.
    final = {b['name']: b['rotation'] for b in trace[-1]['bones']}
    for name in ('lower_arm_right', 'lower_arm_left', 'hand_right'):
        assert max(abs(v) for v in final[name]) < 1e-5
    pictures = list(review.glob('*.pose.json'))
    assert len(pictures) == 12
    for path in pictures:
        data = json.loads(path.read_text())
        assert data['render_frame'] == data['capture_frame']
        assert (review/data['screenshot']).is_file()
    log = (review/'client.log').read_text()
    assert len(re.findall('QA_COMBAT_DAMAGE scene=rooted_husk', log)) == 1
    assert 'QA_HUSK_RECOVERY_END health=989.176 damageEvents=1' in log
