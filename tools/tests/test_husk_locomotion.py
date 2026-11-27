from pathlib import Path
import json
import re

ROOT = Path(__file__).resolve().parents[2]


def test_walk_selection_depends_on_recent_rendered_movement():
    src = (ROOT/'src/main/java/com/Momik/usless_mobs/client/GeckoHuskPilotRenderer.java').read_text()
    assert 'lastWalkMovementTime' in src
    assert 'walking ? Pilot.WALK : Pilot.IDLE' in src
    assert 'walkBlendDuration = moving ? 3 : 5' in src
    assert 'setCustomAnimations' in src
    assert 'locomotion_moving' in src


def test_qa_exercises_two_starts_and_complete_stops_without_input():
    src = (ROOT/'src/main/java/com/Momik/usless_mobs/client/BackgroundVisualQa.java').read_text()
    assert 'runGeckoHuskLocomotionSequence' in src
    assert 'QA_HUSK_LOCOMOTION_FRAME' in src
    assert 'QA_HUSK_LOCOMOTION_START' in src


def test_support_solver_matches_the_loaded_candidate_bind_geometry():
    from tools.tests.test_ocelot_walk_authoring import groups
    source = ROOT/'Modelle/Exports/geckolib_husk_walk_candidate/rooted_husk/rooted_husk.bbmodel'
    nodes = groups(json.loads(source.read_text()))
    for side in ('left','right'):
        assert nodes['thigh_'+side]['origin'][1:] == [10,0]
        assert nodes['shin_'+side]['origin'][1:] == [5,0]
        assert nodes['foot_'+side]['origin'][1:] == [1,-.5]
        for part in ('thigh_','shin_','foot_'):
            assert not any(nodes[part+side].get('rotation',[0,0,0]))


def test_historical_fixed_key_transition_exposes_snap_and_floor_penetration():
    from tools.visual_qa.audit_husk_locomotion import report
    data = report(ROOT/'Modelle/Exports/model_qa/rooted-husk-locomotion-20260903')
    assert data['max_adjacent_angle_step_degrees'] > 20
    assert data['lowest_sole_blocks'] < -.01


def test_real_locomotion_starts_stops_and_settles_without_sinking():
    from tools.visual_qa.audit_husk_locomotion import report
    from tools.visual_qa.gecko_review_inputs import audit_archive
    from tools.visual_qa.audit_husk_walk import report as stance
    review = ROOT/'Modelle/Exports/model_qa/rooted-husk-locomotion-supported-20260903'
    assert audit_archive(review/'inputs')['mob'] == 'rooted_husk'
    result = report(review)
    assert [edge['moving'] for edge in result['movement_edges']] == [True,False,True,False]
    assert result['lowest_sole_blocks'] > -.00001
    assert result['max_adjacent_angle_step_degrees'] < 15
    assert result['last_clip'] == 'animation.rooted_husk.idle'
    assert result['last_state'] == 'RUNNING' and not result['last_moving']
    assert stance(review)['max_world_stance_drift_blocks'] < .005
    paths = list(review.glob('*.pose.json'))
    assert len(paths) == 12
    for path in paths:
        data = json.loads(path.read_text())
        assert data['render_frame'] == data['capture_frame']
        assert data['axe_draws'] == 1
        assert (review/data['screenshot']).is_file()
    final = json.loads((review/'umr-qa-rooted_husk-gecko_walk-front.pose.json').read_text())
    bones = {b['name']:b for b in final['bones']}
    for name in ('root','thigh_left','thigh_right','shin_left','shin_right','foot_left','foot_right'):
        assert max(abs(v) for v in bones[name]['rotation']+bones[name]['position']) < 1e-5
    log = (review/'client.log').read_text()
    assert len(re.findall('QA_MOTION_SAMPLE scene=rooted_husk',log)) == 115
