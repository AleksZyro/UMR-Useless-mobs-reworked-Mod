from pathlib import Path
import json
import re

import numpy as np
import pytest

from tools.visual_qa.audit_ocelot_attack_clock import report, frames

ROOT=Path(__file__).resolve().parents[2]
REVIEWS=ROOT/'Modelle/Exports/model_qa'


def test_recorded_bite_and_scratch_both_reverse_before_fix():
    result=report(REVIEWS/'ocelot-attack-clock-before-20260903')
    assert result['backwards_bite_steps']>0
    assert result['backwards_scratch_steps']>0
    assert result['max_adjacent_angle_degrees']>30


def test_ocelot_uses_shared_clock_and_rebases_on_action_change():
    src=(ROOT/'src/main/java/com/Momik/usless_mobs/client/GeckoIdlePilotRenderer.java').read_text()
    assert 'new VisualAttackClock()' in src
    assert 'clockAction != entity.getActionState()' in src
    assert 'visualAttackClock.reset()' in src
    assert 'visualAttackClock.sample(' in src


def test_entry_blends_from_actual_previous_pose():
    src=(ROOT/'src/main/java/com/Momik/usless_mobs/client/GeckoIdlePilotRenderer.java').read_text()
    assert 'entryFrom = new java.util.HashMap<>(lastRenderedPose)' in src
    assert 'entry_blend_weight' in src
    assert 'setCustomAnimations' in src


@pytest.mark.parametrize('name',['ocelot-attack-clock-smooth-20260903','ocelot-attack-entry-supported-20260903'])
def test_corrected_runtime_is_forward_only_and_still_uses_original_clip_pose(name):
    from tools.tests.test_ocelot_attack_authoring import sample
    from tools.visual_qa.gecko_review_inputs import audit_archive
    review=REVIEWS/name
    assert audit_archive(review/'inputs')['runtime_files']==3
    result=report(review)
    assert result['backwards_bite_steps']==result['backwards_scratch_steps']==0
    assert result['max_received_phase_skew_ticks']<1.1
    doc=json.loads((review/'inputs/ocelot.bbmodel').read_text())
    clips={c['name']:c for c in doc['animations']}
    trace=frames(review)
    count={1:0,2:0}
    for f in trace:
        action=f['entity_action']
        if not action or f['controller_state']!='RUNNING': continue
        if f.get('entry_blend_weight',1)<.999999: continue
        count[action]+=1
        bones={b['name']:b for b in f['bones']}
        clip=clips[f['clip']]
        for animator in clip['animators'].values():
            for channel in {k['channel'] for k in animator['keyframes']}:
                value=sample(clip,animator['name'],channel,f['controller_tick']/20)
                if channel=='rotation': value=np.deg2rad(value)
                np.testing.assert_allclose(bones[animator['name']][channel],value,atol=2e-6)
    assert min(count.values())>30
    for a,b in zip(trace,trace[1:]):
        if not a['entity_action'] or a['entity_action']!=b['entity_action']: continue
        if a['controller_state']!=b['controller_state'] or a['controller_state']!='RUNNING': continue
        dt=b['age_in_ticks']-a['age_in_ticks']
        if dt>1: continue
        assert -.00002<=b['controller_tick']-a['controller_tick']<=1.2*dt+.00004
    pictures=list(review.glob('*.pose.json'))
    assert len(pictures)==12
    for path in pictures:
        f=json.loads(path.read_text())
        assert f['render_frame']==f['capture_frame']
        assert f['render_ready_tick']==f['capture_ready_tick']
        assert (review/f['screenshot']).is_file()
    log=(review/'client.log').read_text()
    hits=re.findall(r'QA_COMBAT_DAMAGE[^\n]*amount=([\d.]+)[^\n]*action=(\d+) progress=([\d.]+)',log)
    assert [float(h[0]) for h in hits]==[5,2.75,2.75,5]
    np.testing.assert_allclose([float(h[2]) for h in hits],[.5,7/24,17/24,.5],atol=1e-6)
    assert 'QA_GECKO_ATTACK_END health=984.5 damageEvents=4' in log


def test_actual_entry_keeps_pose_continuous_and_hind_paws_supported():
    review=REVIEWS/'ocelot-attack-entry-supported-20260903'
    result=report(review)
    entries=[edge for edge in result['action_edges'] if edge['to']]
    assert len(entries)==3
    assert max(edge['angle_step_degrees'] for edge in entries)<.01
    assert result['max_hind_paw_displacement_pixels']<.05
    assert result['min_hind_paw_vertical_delta_pixels']>-.04
    trace=frames(review)
    assert any(0<f.get('entry_blend_weight',1)<1 for f in trace)


def test_first_entry_attempt_exposes_support_and_late_packet_limits():
    result=report(REVIEWS/'ocelot-attack-entry-smooth-20260903')
    assert result['max_hind_paw_displacement_pixels']>.08
    assert result['max_received_phase_skew_ticks']>1.2


def test_support_correction_matches_fixed_author_pivots():
    from tools.tests.test_ocelot_walk_authoring import groups
    doc=json.loads((ROOT/'Modelle/Exports/geckolib_attack_candidate/ocelot/ocelot.bbmodel').read_text())
    nodes=groups(doc)
    np.testing.assert_allclose(nodes['pelvis']['origin'],[0,14.4,5.7])
    for side in ('left','right'):
        for part,y,z in [('thigh',10,5.6),('shin',5.7,5),('paw',2.65,4.2)]:
            node=nodes[f'hind_{part}_{side}']
            np.testing.assert_allclose(node['origin'][1:],[y,z])
            np.testing.assert_allclose(node.get('rotation',[0,0,0]),[0,0,0])
