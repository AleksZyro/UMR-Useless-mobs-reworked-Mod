import json
import math
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[2]


def groups(doc):
    result = {}
    def visit(nodes):
        for node in nodes:
            if isinstance(node, dict):
                result[node['name']] = node
                visit(node['children'])
    visit(doc['outliner'])
    return result


def rotate(vector, angle):
    c, s = math.cos(angle), math.sin(angle)
    return np.array([c*vector[0]-s*vector[1], s*vector[0]+c*vector[1]])


def test_leg_ik_preserves_lengths_and_places_flat_paw_at_requested_target():
    from tools.visual_qa.ocelot_walk_kinematics import solve_leg
    for knee, ankle in [([5.8,-5.7],[2.65,-6.25]), ([5.7,5],[2.65,4.2])]:
        hip = np.array([10, -5.5 if knee[1] < 0 else 5.6])
        knee, ankle = np.array(knee), np.array(ankle)
        for lift in [0, .4, .9]:
            for forward in [-1.4, 0, 1.4]:
                target = ankle + [.6+lift, forward]
                upper, lower, paw = solve_leg(hip, knee, ankle, target)
                actual = hip + rotate(knee-hip, upper) + rotate(ankle-knee, upper+lower)
                np.testing.assert_allclose(actual, target, atol=1e-9)
                assert abs(upper+lower+paw) < 1e-10
                assert max(abs(upper),abs(lower),abs(paw)) < math.radians(90)


def test_unreachable_target_is_rejected_not_clamped_or_stretched():
    from tools.visual_qa.ocelot_walk_kinematics import solve_leg
    with pytest.raises(ValueError, match='Unreachable'):
        solve_leg([10,0], [6,0], [2,0], [-20,0])


def test_stance_is_planted_when_the_body_moves_forward():
    from tools.visual_qa.ocelot_walk_kinematics import foot_path, DUTY, AMPLITUDE
    speed = 2*AMPLITUDE/DUTY
    for phase in np.linspace(0, DUTY, 27):
        z, lift = foot_path(phase)
        assert lift == pytest.approx(0, abs=1e-10)
        assert z-speed*phase == pytest.approx(-AMPLITUDE, abs=1e-9)
    assert foot_path((1+DUTY)/2)[1] > .8


def test_foot_path_has_no_loop_or_liftoff_velocity_jump():
    from tools.visual_qa.ocelot_walk_kinematics import foot_path, DUTY
    epsilon = 1e-6
    for phase in [0, DUTY, 1]:
        point = np.array(foot_path(phase))
        before = (point-np.array(foot_path(phase-epsilon)))/epsilon
        after = (np.array(foot_path(phase+epsilon))-point)/epsilon
        np.testing.assert_allclose(before, after, atol=.002)


def test_authored_walk_preserves_model_and_provides_continuous_entry_loop_exit(tmp_path):
    from tools.visual_qa.author_ocelot_walk import build, SOURCE
    path = build(tmp_path/'candidate')
    doc, original = json.loads(path.read_text()), json.loads(SOURCE.read_text())
    for field in ('elements','outliner','textures','resolution'):
        assert doc[field] == original[field]
    assert doc['animations'][0] == original['animations'][0]
    start, loop, stop = doc['animations'][1:]
    assert [a['loop'] for a in [start,loop,stop]] == ['once','loop','once']
    assert len(loop['animators']) == 18
    for uid, animator in loop['animators'].items():
        first, last = [animator['keyframes'][i]['data_points'][0] for i in (0,-1)]
        assert first == last
        assert start['animators'][uid]['keyframes'][-1]['data_points'][0] == first
        assert stop['animators'][uid]['keyframes'][0]['data_points'][0] == last
        assert set(start['animators'][uid]['keyframes'][0]['data_points'][0].values()) == {0}
        assert set(stop['animators'][uid]['keyframes'][-1]['data_points'][0].values()) == {0}
        assert {k['channel'] for k in animator['keyframes']} <= {'rotation','position'}
    with pytest.raises(ValueError, match='exists'):
        build(path.parent)


@pytest.mark.parametrize('style',['baseline','upright'])
def test_exported_keyframe_interpolation_keeps_stance_feet_near_ground(tmp_path,style):
    from tools.visual_qa.author_ocelot_walk import build, LEGS, LENGTH, ROOT_DROP
    from tools.visual_qa.ocelot_walk_kinematics import foot_path
    doc = json.loads(build(tmp_path/'candidate',style=style).read_text())
    nodes = groups(doc)
    tracks = {a['name']: a for a in doc['animations'][2]['animators'].values()}
    def value(name, time):
        keys = tracks[name]['keyframes']
        return np.array([np.interp(time, [k['time'] for k in keys],
                        [k['data_points'][0][axis] for k in keys]) for axis in 'xyz'])
    for chain, offset in LEGS:
        hip, knee, ankle = [np.array(nodes[name]['origin'][1:]) for name in chain]
        for time in np.linspace(0,LENGTH,241):
            angles = [math.radians(value(name,time)[0]) for name in chain]
            root_y = value('root',time)[1]
            actual = hip + [root_y,0] + rotate(knee-hip,angles[0]) + rotate(ankle-knee,angles[0]+angles[1])
            z, lift = foot_path(time/LENGTH+offset)
            target = ankle+[lift,z] if style == 'baseline' else [ankle[0]+lift*.65/.9,hip[1]+z]
            np.testing.assert_allclose(actual, target, atol=.08)
            assert actual[0] >= ankle[0]-.04
            assert abs(sum(angles)) < 1e-7


def test_walk_review_uses_its_own_files_and_matches_forward_stride():
    source = (ROOT/'src/main/java/com/Momik/usless_mobs/client/GeckoIdlePilotRenderer.java').read_text()
    assert 'thenLoop("animation.ocelot.walk")' in source
    assert 'WALK_QA ? Pilot.WALK : Pilot.IDLE' in source
    qa = (ROOT/'src/main/java/com/Momik/usless_mobs/client/BackgroundVisualQa.java').read_text()
    assert 'GeckoIdlePilotRenderer.WALK_QA' in qa
    assert 'qaStepDistance = 2.8D / .65D / 24D / 16D' in qa
    gradle = (ROOT/'build.gradle').read_text()
    assert "Modelle/Exports/geckolib_walk_candidate/ocelot" in gradle
    runner = (ROOT/'tools/visual_qa/run-gecko-idle-review.ps1').read_text()
    assert '[switch]$Walk' in runner
    assert '$qaKind' in runner and '$qaCandidate' in runner


def test_actual_gecko_parser_preserves_walk_channels_and_all_four_clips():
    import hashlib
    directory = ROOT/'Modelle/Exports/geckolib_walk_candidate/ocelot'
    doc = json.loads((directory/'ocelot.bbmodel').read_text())
    baked = json.loads((directory/'ocelot.animation.baked.json').read_text())
    assert baked['source_sha256'] == hashlib.sha256((directory/'ocelot.animation.json').read_bytes()).hexdigest()
    assert len(baked['clips']) == 4
    for clip in doc['animations']:
        evidence = baked['clips'][clip['name']]
        for animator in clip['animators'].values():
            keys = animator['keyframes']
            channel = keys[0]['channel']
            vectors = np.array([[k['data_points'][0][a] for a in 'xyz'] for k in keys])
            if channel == 'rotation':
                vectors = np.deg2rad(vectors)
            for sample in evidence['bones'][animator['name']]:
                expected = [np.interp(sample['tick']/20,[k['time'] for k in keys],vectors[:,i]) for i in range(3)]
                np.testing.assert_allclose(sample[channel],expected,atol=1e-8)


@pytest.mark.parametrize('run',['ocelot-gecko-walk-20260903','ocelot-gecko-upright-walk-20260903','ocelot-gecko-body-20260903'])
def test_actual_client_walk_tracks_are_current_and_not_frozen(run):
    from tools.visual_qa.audit_gecko_idle import audit
    directory = ROOT/'Modelle/Exports/model_qa'/run
    result = audit(directory,directory/'inputs/ocelot.bbmodel',
                   clip_name='animation.ocelot.walk',capture_kind='gecko_walk')
    assert result['frames'] == 12
    assert len(result['moving_bones']) == 18
    assert not result['visual_approval']


@pytest.mark.parametrize('run',['ocelot-gecko-walk-20260903','ocelot-gecko-upright-walk-20260903','ocelot-gecko-body-20260903'])
def test_actual_client_walk_keeps_paw_height_and_matches_forward_speed(run):
    import re
    from tools.visual_qa.author_ocelot_walk import LEGS
    directory = ROOT/'Modelle/Exports/model_qa'/run
    doc = json.loads((directory/'inputs/ocelot.bbmodel').read_text())
    nodes = groups(doc)
    max_lift = .73 if doc['umr_walk_review'].get('style') == 'upright' else .98
    for path in directory.glob('*gecko_walk-*.pose.json'):
        data = json.loads(path.read_text())
        bones = {b['name']:b for b in data['bones']}
        for chain, _ in LEGS:
            hip, knee, ankle = [np.array(nodes[name]['origin'][1:]) for name in chain]
            angles = [bones[name]['rotation'][0] for name in chain]
            actual = hip + [bones['root']['position'][1],0] + rotate(knee-hip,angles[0]) + rotate(ankle-knee,angles[0]+angles[1])
            assert ankle[0]-.04 <= actual[0] <= ankle[0]+max_lift
            assert abs(sum(angles)) < 1e-6
    lines = [line for line in (directory/'client.log').read_text().splitlines() if 'QA_MOTION_SAMPLE' in line]
    assert len(lines) == 180
    speed = doc['umr_walk_review']['matching_blocks_per_tick']
    for line in lines:
        assert 'onGround=true' in line
        assert float(re.search(r'forwardDistance=([^ ]+)',line)[1]) == pytest.approx(speed,abs=1e-10)


@pytest.mark.parametrize('fault',['missing_position','root_frozen','paw_rotated'])
def test_walk_audit_rejects_bad_position_or_paw_channels(tmp_path,fault):
    import shutil
    from tools.visual_qa.audit_gecko_idle import audit
    directory = ROOT/'Modelle/Exports/model_qa/ocelot-gecko-walk-20260903'
    for path in directory.glob('*gecko_walk-*'):
        shutil.copyfile(path,tmp_path/path.name)
    for path in tmp_path.glob('*.pose.json'):
        data = json.loads(path.read_text())
        for bone in data['bones']:
            if fault == 'missing_position': bone.pop('position')
            if fault == 'root_frozen' and bone['name'] == 'root': bone['position'] = [0,-.6,0]
            if fault == 'paw_rotated' and bone['name'] == 'front_paw_left': bone['rotation'][0] = 5
        path.write_text(json.dumps(data))
    with pytest.raises(ValueError):
        audit(tmp_path,directory/'inputs/ocelot.bbmodel',clip_name='animation.ocelot.walk',capture_kind='gecko_walk')


def test_upright_walk_centres_steps_under_hips_and_reduces_stance_bend(tmp_path):
    from tools.visual_qa.author_ocelot_walk import build, LEGS, LENGTH
    from tools.visual_qa.ocelot_walk_kinematics import foot_path, DUTY
    baseline = json.loads(build(tmp_path/'baseline').read_text())
    upright = json.loads(build(tmp_path/'upright',style='upright').read_text())
    for field in ('elements','outliner','textures','resolution'):
        assert upright[field] == baseline[field]
    nodes = groups(upright)
    old_tracks = {a['name']:a for a in baseline['animations'][2]['animators'].values()}
    tracks = {a['name']:a for a in upright['animations'][2]['animators'].values()}
    def vector(name, frame):
        return list(tracks[name]['keyframes'][frame]['data_points'][0].values())
    for chain, offset in LEGS:
        hip, knee, ankle = [np.array(nodes[name]['origin'][1:]) for name in chain]
        old_bend, new_bend = [], []
        for frame in range(25):
            phase = (frame/24+offset)%1
            if phase > DUTY: continue
            angles = [math.radians(vector(name,frame)[0]) for name in chain]
            actual = hip + [vector('root',frame)[1],0] + rotate(knee-hip,angles[0]) + rotate(ankle-knee,angles[0]+angles[1])
            np.testing.assert_allclose(actual,[ankle[0],hip[1]+foot_path(phase)[0]],atol=1e-6)
            new_bend.append(abs(math.degrees(angles[1])))
            old_bend.append(abs(old_tracks[chain[1]]['keyframes'][frame]['data_points'][0]['x']))
        assert np.mean(new_bend) < .75*np.mean(old_bend)
    assert upright['umr_walk_review']['matching_blocks_per_tick'] == baseline['umr_walk_review']['matching_blocks_per_tick']


def test_upright_review_is_opt_in_and_uses_separate_candidate():
    gradle = (ROOT/'build.gradle').read_text()
    assert 'umrQaWalkStyle' in gradle
    assert 'Modelle/Exports/geckolib_walk_upright_candidate/ocelot' in gradle
    runner = (ROOT/'tools/visual_qa/run-gecko-idle-review.ps1').read_text()
    assert "[ValidateSet('baseline','upright')]" in runner
    assert "$WalkStyle -ne 'baseline' -and -not $Walk" in runner
    assert '-PumrQaWalkStyle=$WalkStyle' in runner
