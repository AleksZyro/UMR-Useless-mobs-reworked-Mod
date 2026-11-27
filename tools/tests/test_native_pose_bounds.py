import copy
import json
from pathlib import Path

import numpy as np
import pytest

ROOT=Path(__file__).resolve().parents[2]


def fixture():
    return {'meta':{'model_format':'geckolib_model'},'elements':[
        {'type':'cube','uuid':'cube','rig_bone':'child','from':[0,0,-2],'to':[1,1,-1]}],
        'outliner':[{'name':'root','uuid':'root','origin':[0,0,0],'children':[
            {'name':'child','uuid':'child','origin':[0,0,0],'children':['cube']}]}],
        'animations':[{'name':'test','length':1,'animators':{
            'root':{'name':'root','keyframes':[{'channel':'rotation','time':0,'interpolation':'linear','data_points':[{'x':90,'y':0,'z':0}]}]},
            'child':{'name':'child','keyframes':[{'channel':'position','time':0,'interpolation':'linear','data_points':[{'x':1,'y':0,'z':0}]}]}}}]}


def test_bounds_apply_parent_rotation_and_child_translation():
    from tools.visual_qa.native_pose_bounds import bounds
    result=bounds(fixture(),'test',0,centre_z=0)
    np.testing.assert_allclose(result['minimum'],[1,1,0],atol=1e-10)
    np.testing.assert_allclose(result['maximum'],[2,2,1],atol=1e-10)


def test_bounds_reject_unsupported_scale_not_silently_ignore_it():
    from tools.visual_qa.native_pose_bounds import bounds
    doc=fixture(); doc['animations'][0]['animators']['root']['keyframes'][0]['channel']='scale'
    with pytest.raises(ValueError,match='channel'): bounds(doc,'test',0)


def test_native_rear_scratch_exceeds_current_standing_height():
    from tools.visual_qa.native_pose_bounds import bounds
    path=ROOT/'Modelle/Exports/geckolib_attack_candidate/ocelot/ocelot.bbmodel'
    doc=json.loads(path.read_text())
    result=bounds(doc,'animation.ocelot.rear_scratch',.35)
    assert result['maximum'][1]/16 > 1.15
    assert result['minimum'][1]/16 > -.01


def test_native_hitbox_is_gated_and_restored_from_synced_action_changes():
    source=(ROOT/'src/main/java/com/Momik/usless_mobs/entity/LivingOcelotEntity.java').read_text()
    assert 'nativePilotDimensions' in source
    assert 'EntityDimensions.scalable(1.85F, 1.60F)' in source
    assert 'getBlockCollisions(this, NATIVE_REAR_DIMENSIONS.makeBoundingBox(position()))' in source
    assert 'onSyncedDataUpdated' in source and 'refreshDimensions()' in source


def test_scratch_body_and_full_tail_fit_their_separate_envelopes():
    from tools.visual_qa.native_pose_bounds import bounds
    doc=json.loads((ROOT/'Modelle/Exports/geckolib_attack_candidate/ocelot/ocelot.bbmodel').read_text())
    for time in np.linspace(0,1.2,241):
        body=bounds(doc,'animation.ocelot.rear_scratch',time)
        full=bounds(doc,'animation.ocelot.rear_scratch',time,include_tail=True)
        assert body['maximum'][1]/16+.01 <= 1.60
        assert body['horizontal_radius']/8 <= 1.85
        assert full['maximum'][1]/16+.01 <= 1.65
        assert full['horizontal_radius']/8 <= 1.85+2*.75


def test_actual_client_changes_only_scratch_dimensions_and_keeps_damage():
    from tools.visual_qa.gecko_review_inputs import audit_archive
    review=ROOT/'Modelle/Exports/model_qa/ocelot-gecko-dimensions-20260903'
    assert audit_archive(review/'inputs')['runtime_files']==3
    paths=list(review.glob('*.pose.json'))
    assert len(paths)==12
    actions=[]
    for path in paths:
        frame=json.loads(path.read_text()); action=frame['entity_action']; actions.append(action)
        assert frame['render_frame']==frame['capture_frame']
        assert frame['render_ready_tick']==frame['capture_ready_tick']
        assert frame['capture_stage']=='render_tick_end'
        assert frame['entity_width']==pytest.approx(1.85 if action==2 else 1.7)
        assert frame['entity_height']==pytest.approx(1.6 if action==2 else 1.15)
        if action:
            assert frame['controller_tick']==pytest.approx(frame['entity_attack_progress']*(24 if action==2 else 10),abs=1e-5)
    assert set(actions)=={0,1,2} and actions.count(2)>=4
    assert 'QA_GECKO_ATTACK_END health=984.5 damageEvents=4' in (review/'client.log').read_text()


def test_server_evidence_catches_old_bite_faults_and_passes_both_modes():
    evidence=ROOT/'Modelle/Exports/model_qa/ocelot-bite-dimensions-20260903/server-evidence'
    before=(evidence/'before.log').read_text()
    for case in ('bitedimensionsrestore','tightwallrejectsbitegrowth','lowceilingkeepsbite'):
        assert case+' failed!' in before
    for mode in ('native','default'):
        log=(evidence/(mode+'.log')).read_text()
        assert 'All 11 required tests passed' in log
        assert 'BUILD SUCCESSFUL' in log
        assert 'LogTestReporter]: ' not in log or ' failed!' not in log
    tested=(evidence/'OcelotDimensionsGameTests.java').read_text()
    assert 'tightWallRejectsBiteGrowth' in tested
    assert 'blocked?100:95' in tested


def test_bite_body_fits_explicit_native_box_at_all_sampled_angles():
    import re
    from tools.visual_qa.native_pose_bounds import bounds
    source=(ROOT/'src/main/java/com/Momik/usless_mobs/entity/LivingOcelotEntity.java').read_text()
    match=re.search(r'NATIVE_BITE_DIMENSIONS = EntityDimensions.scalable\(([\d.]+)F, ([\d.]+)F\)',source)
    assert match,'Native bite still has only the narrower idle box'
    width,height=map(float,match.groups())
    doc=json.loads((ROOT/'Modelle/Exports/geckolib_attack_candidate/ocelot/ocelot.bbmodel').read_text())
    required=[]
    for time in np.linspace(0,.5,241):
        body=bounds(doc,'animation.ocelot.pounce_bite',time)
        required.append(body['horizontal_radius']/8)
        assert body['horizontal_radius']/8<=width
        assert body['maximum'][1]/16<=height
    assert max(required)>1.72
    assert width<=1.75 and height<=1.15
    assert 'getBlockCollisions(this, NATIVE_BITE_DIMENSIONS.makeBoundingBox(position()))' in source


def test_actual_bite_box_and_rendered_bones_fit_together():
    from tools.visual_qa.native_pose_bounds import bounds
    from tools.visual_qa.gecko_review_inputs import audit_archive
    review=ROOT/'Modelle/Exports/model_qa/ocelot-bite-dimensions-20260903'
    assert audit_archive(review/'inputs')['runtime_files']==3
    doc=json.loads((review/'inputs/ocelot.bbmodel').read_text())
    pictures=list(review.glob('*.pose.json'))
    assert len(pictures)==12
    actions=[]
    for path in pictures:
        frame=json.loads(path.read_text())
        action=frame['entity_action']; actions.append(action)
        assert frame['entity_width']==pytest.approx({0:1.7,1:1.75,2:1.85}[action])
        assert frame['entity_height']==pytest.approx(1.6 if action==2 else 1.15)
        assert frame['capture_frame']==frame['render_frame']
        assert frame['capture_ready_tick']==frame['render_ready_tick']
        tracks={}
        for bone in frame['bones']:
            tracks[bone['name']]={'name':bone['name'],'keyframes':[
                {'channel':channel,'time':0,'interpolation':'linear','data_points':[
                    dict(zip('xyz',np.rad2deg(bone[channel]) if channel=='rotation' else bone[channel]))]}
                for channel in ('rotation','position')]}
        captured={**doc,'animations':[{'name':'captured','length':0,'animators':tracks}]}
        body=bounds(captured,'captured',0)
        assert body['horizontal_radius']/8<=frame['entity_width']
        assert body['maximum'][1]/16<=frame['entity_height']
    assert set(actions)=={0,1,2}
    assert 'QA_GECKO_ATTACK_END health=984.5 damageEvents=4' in (review/'client.log').read_text()
