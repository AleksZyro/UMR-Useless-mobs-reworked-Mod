import json
import math
from pathlib import Path
import subprocess
import re

import numpy as np
import pytest

from tools.tests.test_ocelot_walk_authoring import groups, rotate
from tools.tests.test_ocelot_attack_authoring import sample

ROOT = Path(__file__).resolve().parents[2]


def test_walk_preserves_complete_model_and_existing_attacks(tmp_path):
    from tools.visual_qa.author_husk_walk import build, SOURCE
    old = json.loads(SOURCE.read_text())
    doc = json.loads(build(tmp_path/'walk').read_text())
    for key in ('elements', 'outliner', 'textures', 'resolution'):
        assert doc[key] == old[key]
    assert doc['animations'][:-3] == old['animations']
    assert [c['loop'] for c in doc['animations'][-3:]] == ['once', 'loop', 'once']
    start, walk, stop = doc['animations'][-3:]
    for uid, track in walk['animators'].items():
        first, last = [track['keyframes'][i]['data_points'][0] for i in (0, -1)]
        assert first == last
        assert start['animators'][uid]['keyframes'][-1]['data_points'][0] == first
        assert stop['animators'][uid]['keyframes'][0]['data_points'][0] == first
        assert all(float(v) == 0 for v in stop['animators'][uid]['keyframes'][-1]['data_points'][0].values())
    with pytest.raises(ValueError, match='exists'):
        build(tmp_path/'walk')


def test_interpolated_rigid_legs_keep_flat_feet_at_authored_paths(tmp_path):
    from tools.visual_qa.author_husk_walk import build, foot_path, LENGTH, LEG_CHAINS
    doc = json.loads(build(tmp_path/'walk').read_text())
    nodes = groups(doc)
    clip = doc['animations'][-2]
    for chain, offset in LEG_CHAINS:
        hip, knee, ankle = [np.array(nodes[n]['origin'][1:]) for n in chain]
        for t in np.linspace(0, LENGTH, 401):
            angles = [math.radians(sample(clip, n, 'rotation', t)[0]) for n in chain]
            root_y = sample(clip, 'root', 'position', t)[1]
            actual = hip + [root_y, 0] + rotate(knee-hip, angles[0]) + rotate(ankle-knee, sum(angles[:2]))
            z, lift = foot_path(t/LENGTH+offset)
            np.testing.assert_allclose(actual, ankle+[lift, z], atol=.055)
            assert actual[0] >= ankle[0]-.035
            assert abs(sum(angles)) < 1e-7
            # Human-like knee bends backwards, never a reversed animal hock.
            assert angles[1] < 0


@pytest.mark.parametrize('flags,accepted', [
    ('-Mob rooted_husk -HeadStudy -BodyStudy -LimbStudy -Walk', True),
    ('-Mob rooted_husk -Walk', False),
    ('-Mob rooted_husk -HeadStudy -BodyStudy -LimbStudy -Walk -AttackStudy axe_entity', False),
    ('-Mob rooted_husk -HeadStudy -BodyStudy -LimbStudy -Walk -MaterialStudy', False),
])
def test_husk_walk_is_a_separate_complete_candidate(flags, accepted):
    prefix = (ROOT/'tools/visual_qa/run-gecko-idle-review.ps1').read_text().split('$qaRoot=', 1)[0]
    proc = subprocess.run(['powershell', '-NoProfile', '-NonInteractive', '-Command',
        '& {\n'+prefix+"\nWrite-Output 'VALIDATED'\n} -ReviewName parameter-test "+flags],
        capture_output=True, text=True, timeout=20)
    assert (proc.returncode == 0 and 'VALIDATED' in proc.stdout) == accepted, proc.stderr


def test_time_driven_walk_exposes_stance_drift():
    from tools.visual_qa.audit_husk_walk import report
    result = report(ROOT/'Modelle/Exports/model_qa/rooted-husk-gecko-walk-v2-20260903')
    assert result['render_samples'] > 100
    assert result['max_world_stance_drift_blocks'] > .03


def test_walk_phase_uses_interpolated_forward_distance_not_free_running_time():
    source = (ROOT/'src/main/java/com/Momik/usless_mobs/client/GeckoHuskPilotRenderer.java').read_text()
    assert 'syncedTick = walkTick % 20D' in source
    assert 'WALK_BLOCKS_PER_TICK' in source
    assert 'entity.xOld' in source and 'entity.zOld' in source


def test_real_distance_driven_walk_keeps_stance_feet_and_forward_motion():
    from tools.visual_qa.audit_husk_walk import report
    from tools.visual_qa.audit_gecko_idle import audit
    from tools.visual_qa.gecko_review_inputs import audit_archive
    review = ROOT/'Modelle/Exports/model_qa/rooted-husk-gecko-walk-planted-20260903'
    assert audit_archive(review/'inputs')['mob'] == 'rooted_husk'
    result = report(review)
    assert result['render_samples'] > 100 and result['stance_segments'] >= 3
    assert result['max_world_stance_drift_blocks'] < .005
    assert result['lowest_sole_relative_to_support_blocks'] > -.001
    assert result['max_foot_tilt_degrees'] < .001
    rig = audit(review,review/'inputs/rooted_husk.bbmodel',
                clip_name='animation.rooted_husk.walk',capture_kind='gecko_walk')
    assert rig['frames'] == 12 and len(rig['moving_bones']) == 15
    for path in review.glob('*.pose.json'):
        data = json.loads(path.read_text())
        assert data['axe_draws'] == 1 and data['playback_scope'] == 'walk_loop_controlled_motion'
    log = (review/'client.log').read_text()
    samples = re.findall(r'QA_MOTION_SAMPLE scene=rooted_husk[^\n]*forwardDistance=([\d.Ee+-]+) onGround=(\w+)',log)
    assert len(samples) == 180
    assert all(float(distance) == pytest.approx(.03432,abs=1e-9) and ground == 'true' for distance,ground in samples)
