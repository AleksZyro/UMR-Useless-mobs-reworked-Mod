from pathlib import Path
import json
import re
import subprocess

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[2]


@pytest.mark.parametrize('flags,accepted', [
    ('-Mob rooted_husk -HeadStudy -BodyStudy -LimbStudy -AttackStudy axe_entity', True),
    ('-AttackStudy axe_entity', False),
    ('-Mob rooted_husk -AttackStudy axe_entity', False),
    ('-Mob rooted_husk -HeadStudy -BodyStudy -LimbStudy -MaterialStudy -AttackStudy axe_entity', False),
])
def test_real_husk_attack_requires_complete_explicit_candidate(flags, accepted):
    prefix = (ROOT/'tools/visual_qa/run-gecko-idle-review.ps1').read_text().split('$qaRoot=', 1)[0]
    result = subprocess.run(['powershell', '-NoProfile', '-NonInteractive', '-Command',
        '& {\n'+prefix+"\nWrite-Output 'VALIDATED'\n} -ReviewName parameter-test "+flags],
        capture_output=True, text=True, timeout=20)
    assert (result.returncode == 0 and 'VALIDATED' in result.stdout) == accepted, result.stderr


def test_controller_syncs_once_clip_to_entity_duration_without_retiming_gameplay():
    renderer = (ROOT/'src/main/java/com/Momik/usless_mobs/client/GeckoHuskPilotRenderer.java').read_text()
    entity = (ROOT/'src/main/java/com/Momik/usless_mobs/entity/RootedHuskEntity.java').read_text()
    assert 'thenPlay("animation.rooted_husk.axe_strike")' in renderer
    assert 'entity.getAxeAttackDurationTicks()' in renderer
    assert 'getAnimationState() == State.RUNNING' in renderer
    assert 'currentAnimation.animation().name().equals(syncedClip)' in renderer
    assert 'entity_state_not_preview_loop' in renderer
    assert 'public int getAxeAttackDurationTicks()' in entity
    assert 'AXE_DURATION = 12' in entity and 'AXE_CONTACT_REMAINING = 4' in entity


def test_entity_review_uses_real_humanoid_target_and_damage_observation():
    src = (ROOT/'src/main/java/com/Momik/usless_mobs/client/BackgroundVisualQa.java').read_text()
    assert 'runGeckoHuskAttackSequence' in src
    assert 'EntityType.HUSK.create(level)' in src
    assert 'GeckoHuskPilotRenderer.entityStateReview()' in src
    assert 'startHuskAttackProbe(husk)' in src


@pytest.mark.parametrize('review_name', [
    'rooted-husk-gecko-entity-v2-20260903',
    'rooted-husk-gecko-contact-20260903',
])
def test_captured_husk_attacks_match_synced_time_and_original_bone_keyframes(review_name):
    from tools.tests.test_ocelot_attack_authoring import sample
    from tools.visual_qa.gecko_review_inputs import audit_archive
    review = ROOT/'Modelle/Exports/model_qa'/review_name
    assert audit_archive(review/'inputs')['mob'] == 'rooted_husk'
    doc = json.loads((review/'inputs/rooted_husk.bbmodel').read_text())
    clip = next(c for c in doc['animations'] if c['name'] == 'animation.rooted_husk.axe_strike')
    frames = [json.loads(p.read_text()) for p in review.glob('*.pose.json')]
    assert len(frames) == 12
    active = []
    for frame in frames:
        assert frame['playback_scope'] == 'entity_state_not_preview_loop'
        assert frame['render_frame'] == frame['capture_frame'] and frame['render_frame'] > 0
        assert frame['render_ready_tick'] == frame['capture_ready_tick']
        assert frame['capture_stage'] == 'render_tick_end'
        assert (review/frame['screenshot']).is_file()
        assert frame['axe_draws'] == 1 and frame['axe_anchor'] == 'axe_anchor'
        if not frame['entity_attack_active']:
            assert frame['clip'] == 'animation.rooted_husk.idle'
            continue
        active.append(frame)
        assert frame['clip'] == clip['name']
        assert frame['entity_attack_duration'] == 12
        # On the first frame GeckoLib may still initialise its zero-time queue.
        if frame['controller_state'] != 'RUNNING':
            assert frame['controller_tick'] == 0 and frame['entity_attack_progress'] <= 1/12
            continue
        assert frame['controller_tick'] == pytest.approx(frame['entity_attack_progress']*12, abs=1e-5)
        bones = {b['name']: b for b in frame['bones']}
        for track in clip['animators'].values():
            expected = np.deg2rad(sample(clip, track['name'], 'rotation', frame['controller_tick']/20))
            np.testing.assert_allclose(bones[track['name']]['rotation'], expected, atol=2e-6)
    assert len(active) >= 9
    if 'contact' in review_name:
        assert sum(8 <= f['controller_tick'] < 9 for f in active) >= 2
    log = (review/'client.log').read_text()
    hits = re.findall(r'QA_COMBAT_DAMAGE scene=rooted_husk[^\n]*amount=([\d.]+)[^\n]*progress=([\d.]+)', log)
    assert len(hits) == 3
    assert all(float(amount) > 0 for amount, _ in hits)
    np.testing.assert_allclose([float(progress) for _, progress in hits], [8/12]*3, atol=1e-6)
    assert re.search(r'QA_GECKO_HUSK_ATTACK_END health=9[\d.]+ damageEvents=3', log)
