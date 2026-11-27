import json
import math
from pathlib import Path

import numpy as np
import pytest

from tools.tests.test_ocelot_walk_authoring import groups, rotate

ROOT=Path(__file__).resolve().parents[2]


def sample(clip,name,channel,time):
    track=next(a for a in clip['animators'].values() if a['name']==name)
    keys=[k for k in track['keyframes'] if k['channel']==channel]
    return np.array([np.interp(time,[k['time'] for k in keys],
                    [k['data_points'][0][a] for k in keys]) for a in 'xyz'])


def test_attack_clips_preserve_geometry_and_existing_work(tmp_path):
    from tools.visual_qa.author_ocelot_attacks import build,SOURCE
    path=build(tmp_path/'candidate')
    doc,old=json.loads(path.read_text()),json.loads(SOURCE.read_text())
    for field in ('elements','outliner','textures','resolution'):
        assert doc[field]==old[field]
    assert doc['animations'][:-2]==old['animations']
    assert (path.parent/'ocelot.png').read_bytes()==(SOURCE.parent/'ocelot.png').read_bytes()
    bite,scratch=doc['animations'][-2:]
    assert [c['name'] for c in (bite,scratch)]==['animation.ocelot.pounce_bite','animation.ocelot.rear_scratch']
    assert [c['length'] for c in (bite,scratch)]==[.5,1.2]
    for clip in (bite,scratch):
        assert clip['loop']=='once'
        for track in clip['animators'].values():
            for channel in {k['channel'] for k in track['keyframes']}:
                assert channel in ('rotation','position')
                np.testing.assert_allclose(sample(clip,track['name'],channel,0),0,atol=1e-6)
                np.testing.assert_allclose(sample(clip,track['name'],channel,clip['length']),0,atol=1e-6)
    with pytest.raises(ValueError,match='exists'): build(path.parent)


def test_attack_contacts_match_server_and_jaw_closes_on_bite(tmp_path):
    from tools.visual_qa.author_ocelot_attacks import build
    doc=json.loads(build(tmp_path/'candidate').read_text())
    assert doc['umr_attack_review']['contacts_ticks']=={'pounce_bite':[5],'rear_scratch':[7,17]}
    source=(ROOT/'src/main/java/com/Momik/usless_mobs/entity/LivingOcelotEntity.java').read_text()
    for literal in ('POUNCE_TICKS = 10','SCRATCH_TICKS = 24','remaining == 5','remaining == 17 || remaining == 7'):
        assert literal in source
    bite=doc['animations'][-2]
    assert sample(bite,'jaw','rotation',.15)[0] < -20
    assert abs(sample(bite,'jaw','rotation',.25)[0]) < 1
    assert sample(bite,'root','position',.25)[2] < -1
    assert not doc['umr_attack_review']['runtime_integrated']


@pytest.mark.parametrize('index',[-2,-1])
def test_attack_stance_uses_rigid_lengths_and_keeps_hind_paws_planted(tmp_path,index):
    from tools.visual_qa.author_ocelot_attacks import build
    doc=json.loads(build(tmp_path/'candidate').read_text())
    nodes=groups(doc); clip=doc['animations'][index]
    pivot=np.array(nodes['pelvis']['origin'][1:])
    for side in ('left','right'):
        chain=[f'hind_{part}_{side}' for part in ('thigh','shin','paw')]
        hip,knee,ankle=[np.array(nodes[n]['origin'][1:]) for n in chain]
        for time in np.linspace(0,clip['length'],241):
            pitch=math.radians(sample(clip,'pelvis','rotation',time)[0])
            shift=sample(clip,'root','position',time)[1:]
            a,b,c=[math.radians(sample(clip,n,'rotation',time)[0]) for n in chain]
            foot=hip+rotate(knee-hip,a)+rotate(ankle-knee,a+b)
            world=pivot+rotate(foot-pivot,pitch)+shift
            np.testing.assert_allclose(world,ankle,atol=.045)
            assert abs(pitch+a+b+c)<1e-6


def test_scratch_has_independent_arms_and_raised_body(tmp_path):
    from tools.visual_qa.author_ocelot_attacks import build
    clip=json.loads(build(tmp_path/'candidate').read_text())['animations'][-1]
    assert sample(clip,'pelvis','rotation',.35)[0] >= 20
    left=sample(clip,'front_upper_left','rotation',.35)[0]
    right=sample(clip,'front_upper_right','rotation',.35)[0]
    assert abs(left-right)>15
    assert sample(clip,'front_upper_right','rotation',.85)[0]==pytest.approx(left)


def test_attack_preview_is_opt_in_separate_and_not_claimed_as_damage_sync():
    runner=(ROOT/'tools/visual_qa/run-gecko-idle-review.ps1').read_text()
    assert "[ValidateSet('none','pounce_bite','rear_scratch','entity_state','axe_strike','axe_entity','axe_recovery','axe_combined')][string]$AttackStudy='none'" in runner
    assert 'geckolib_attack_candidate/ocelot' in runner
    renderer=(ROOT/'src/main/java/com/Momik/usless_mobs/client/GeckoIdlePilotRenderer.java').read_text()
    assert 'attack_preview_loop_not_gameplay' in renderer
    assert 'umr.qa.geckoAttack' in renderer
    qa=(ROOT/'src/main/java/com/Momik/usless_mobs/client/BackgroundVisualQa.java').read_text()
    assert 'int captureStep = attacking ? 7 : 10' in qa


@pytest.mark.parametrize('flags,accepted',[
    ('-AttackStudy pounce_bite',True),('-AttackStudy rear_scratch',True),
    ('-AttackStudy unknown',False),('-AttackStudy rear_scratch -BodyStudy',False),
    ('-AttackStudy pounce_bite -Walk',False),('-AttackStudy rear_scratch -WalkStyle upright',False),
])
def test_attack_preview_parameter_guard(flags,accepted):
    import subprocess
    prefix=(ROOT/'tools/visual_qa/run-gecko-idle-review.ps1').read_text().split('$qaRoot=',1)[0]
    result=subprocess.run(['powershell','-NoProfile','-NonInteractive','-Command',
        '& {\n'+prefix+"\nWrite-Output 'VALIDATED'\n} -ReviewName parameter-test "+flags],
        capture_output=True,text=True,timeout=20)
    assert (result.returncode==0 and 'VALIDATED' in result.stdout)==accepted,result.stderr


@pytest.mark.parametrize('fault',['scope','position'])
def test_attack_evidence_rejects_missing_preview_scope_or_positions(tmp_path,fault):
    import shutil
    from tools.visual_qa.audit_gecko_idle import audit
    review=ROOT/'Modelle/Exports/model_qa/ocelot-gecko-scratch-20260903'
    for path in review.glob('*gecko_attack-*'):
        shutil.copyfile(path,tmp_path/path.name)
    for path in tmp_path.glob('*.pose.json'):
        data=json.loads(path.read_text())
        if fault=='scope': data.pop('playback_scope')
        else: next(b for b in data['bones'] if b['name']=='spine_mid').pop('position')
        path.write_text(json.dumps(data))
    with pytest.raises(ValueError):
        audit(tmp_path,review/'inputs/ocelot.bbmodel',clip_name='animation.ocelot.rear_scratch',capture_kind='gecko_attack')


@pytest.mark.parametrize('run,clip',[('scratch','rear_scratch'),('bite','pounce_bite')])
def test_actual_attack_preview_preserves_hind_stance(run,clip):
    from tools.visual_qa.audit_gecko_idle import audit
    from tools.visual_qa.gecko_review_inputs import audit_archive
    review=ROOT/f'Modelle/Exports/model_qa/ocelot-gecko-{run}-20260903'
    assert audit_archive(review/'inputs')['runtime_files']==3
    result=audit(review,review/'inputs/ocelot.bbmodel',clip_name='animation.ocelot.'+clip,capture_kind='gecko_attack')
    assert result['frames']==12 and len(result['moving_bones'])==24
    nodes=groups(json.loads((review/'inputs/ocelot.bbmodel').read_text()))
    pivot=np.array(nodes['pelvis']['origin'][1:])
    for path in review.glob('*.pose.json'):
        bones={b['name']:b for b in json.loads(path.read_text())['bones']}
        pitch=bones['pelvis']['rotation'][0]
        shift=np.array(bones['root']['position'][1:])
        for side in ('left','right'):
            chain=[f'hind_{part}_{side}' for part in ('thigh','shin','paw')]
            hip,knee,ankle=[np.array(nodes[n]['origin'][1:]) for n in chain]
            a,b,c=[bones[n]['rotation'][0] for n in chain]
            foot=hip+rotate(knee-hip,a)+rotate(ankle-knee,a+b)
            np.testing.assert_allclose(pivot+rotate(foot-pivot,pitch)+shift,ankle,atol=.045)
            assert abs(pitch+a+b+c)<1e-6


def test_actual_parser_preserves_all_six_clips_and_attack_values():
    import hashlib
    directory=ROOT/'Modelle/Exports/geckolib_attack_candidate/ocelot'
    doc=json.loads((directory/'ocelot.bbmodel').read_text())
    baked=json.loads((directory/'ocelot.animation.baked.json').read_text())
    assert baked['source_sha256']==hashlib.sha256((directory/'ocelot.animation.json').read_bytes()).hexdigest()
    assert len(baked['clips'])==6
    for clip in doc['animations'][-2:]:
        evidence=baked['clips'][clip['name']]
        assert not evidence['loop']
        assert evidence['length_ticks']==clip['length']*20
        for animator in clip['animators'].values():
            for channel in {k['channel'] for k in animator['keyframes']}:
                for frame in evidence['bones'][animator['name']]:
                    value=sample(clip,animator['name'],channel,frame['tick']/20)
                    if channel=='rotation': value=np.deg2rad(value)
                    np.testing.assert_allclose(frame[channel],value,atol=1e-8)
