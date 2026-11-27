from pathlib import Path
import json
import re
import subprocess
import numpy as np
import pytest

ROOT=Path(__file__).resolve().parents[2]


def test_attack_controller_uses_entity_state_and_once_clips():
    src=(ROOT/'src/main/java/com/Momik/usless_mobs/client/GeckoIdlePilotRenderer.java').read_text()
    assert 'state.getData(DataTickets.ENTITY)' in src
    assert 'thenPlay("animation.ocelot.pounce_bite")' in src
    assert 'thenPlay("animation.ocelot.rear_scratch")' in src
    assert 'controller_tick' in src and 'entity_attack_progress' in src
    assert 'entity_state_not_preview_loop' in src


@pytest.mark.parametrize('flags,accepted',[
    ('-AttackStudy entity_state',True),('-AttackStudy entity_state -Walk',False),
    ('-AttackStudy entity_state -BodyStudy',False),
])
def test_entity_state_selection_cannot_mix_candidates(flags,accepted):
    prefix=(ROOT/'tools/visual_qa/run-gecko-idle-review.ps1').read_text().split('$qaRoot=',1)[0]
    result=subprocess.run(['powershell','-NoProfile','-NonInteractive','-Command',
        '& {\n'+prefix+"\nWrite-Output 'VALIDATED'\n} -ReviewName parameter-test "+flags],
        capture_output=True,text=True,timeout=20)
    assert (result.returncode==0 and 'VALIDATED' in result.stdout)==accepted,result.stderr


def test_controller_clock_uses_synced_attack_time_only_while_running_matching_clip():
    src=(ROOT/'src/main/java/com/Momik/usless_mobs/client/GeckoIdlePilotRenderer.java').read_text()
    assert 'entity.getAttackDurationTicks()' in src
    assert 'getAnimationState() == State.RUNNING' in src
    assert 'currentAnimation.animation().name().equals(syncedClip)' in src
    assert 'observedTick = syncedTick' in src


def test_historical_entity_capture_proves_the_original_clock_offset():
    review=ROOT/'Modelle/Exports/model_qa/ocelot-gecko-entity-combat-v2-20260903'
    differences=[]
    for path in review.glob('*.pose.json'):
        frame=json.loads(path.read_text())
        if frame['entity_action']:
            duration=24 if frame['entity_action']==2 else 10
            differences.append(frame['controller_tick']-frame['entity_attack_progress']*duration)
    assert len(differences)==11
    assert max(differences)>.15


def test_real_synchronised_attacks_match_entity_time_and_authored_pose():
    from tools.tests.test_ocelot_attack_authoring import sample
    from tools.visual_qa.gecko_review_inputs import audit_archive
    review=ROOT/'Modelle/Exports/model_qa/ocelot-gecko-entity-synced-20260903'
    assert audit_archive(review/'inputs')['runtime_files']==3
    doc=json.loads((review/'inputs/ocelot.bbmodel').read_text())
    clips={c['name']:c for c in doc['animations']}
    paths=list(review.glob('*.pose.json'))
    assert len(paths)==12
    actions=[]
    for path in paths:
        frame=json.loads(path.read_text())
        assert frame['playback_scope']=='entity_state_not_preview_loop'
        assert frame['render_frame']==frame['capture_frame'] and frame['render_frame']>0
        assert frame['render_ready_tick']==frame['capture_ready_tick']
        assert frame['capture_stage']=='render_tick_end'
        assert (review/frame['screenshot']).is_file()
        action=frame['entity_action']; actions.append(action)
        expected={0:'idle',1:'pounce_bite',2:'rear_scratch'}[action]
        assert frame['clip']=='animation.ocelot.'+expected
        if not action: continue
        duration=24 if action==2 else 10
        assert frame['controller_state']=='RUNNING'
        assert frame['controller_tick']==pytest.approx(frame['entity_attack_progress']*duration,abs=1e-5)
        clip=clips[frame['clip']]
        bones={b['name']:b for b in frame['bones']}
        for animator in clip['animators'].values():
            for channel in {k['channel'] for k in animator['keyframes']}:
                value=sample(clip,animator['name'],channel,frame['controller_tick']/20)
                if channel=='rotation': value=np.deg2rad(value)
                np.testing.assert_allclose(bones[animator['name']][channel],value,atol=2e-6)
    assert actions.count(1)==5 and actions.count(2)==6 and actions.count(0)==1
    log=(review/'client.log').read_text()
    events=re.findall(r'QA_COMBAT_DAMAGE[^\n]*amount=([\d.]+)[^\n]*action=(\d+) progress=([\d.]+)',log)
    assert len(events)==4
    assert [float(e[0]) for e in events]==[5,2.75,2.75,5]
    np.testing.assert_allclose([float(e[2]) for e in events],[.5,7/24,17/24,.5],atol=1e-6)
    assert 'QA_GECKO_ATTACK_END health=984.5 damageEvents=4' in log
