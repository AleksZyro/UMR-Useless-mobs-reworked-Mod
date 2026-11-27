import json
from pathlib import Path
import subprocess

import pytest

ROOT=Path(__file__).resolve().parents[2]


def test_axe_clip_preserves_geometry_and_has_closed_once_cycle(tmp_path):
    from tools.visual_qa.author_husk_attack import build,SOURCE
    old=json.loads(SOURCE.read_text()); path=build(tmp_path/'attack'); doc=json.loads(path.read_text())
    for key in ('elements','outliner','textures'): assert doc[key]==old[key]
    assert doc['animations'][:-1]==old['animations']
    clip=doc['animations'][-1]
    assert clip['name']=='animation.rooted_husk.axe_strike'
    assert clip['length']==.6 and clip['loop']=='once'
    for track in clip['animators'].values():
        keys=track['keyframes']; assert len(keys)==13
        assert keys[0]['time']==0 and keys[-1]['time']==.6
        assert all(float(keys[i]['data_points'][0][a])==0 for i in (0,-1) for a in 'xyz')
        assert all(k['channel']=='rotation' and k['interpolation']=='linear' for k in keys)
    assert doc['umr_attack_review']['contact_tick']==8
    assert not doc['umr_attack_review']['damage_synchronization_verified']
    with pytest.raises(ValueError,match='exists'): build(path.parent)


def test_axe_windup_is_larger_than_contact_pose_and_feet_stay_fixed(tmp_path):
    from tools.visual_qa.author_husk_attack import build
    doc=json.loads(build(tmp_path/'attack').read_text()); clip=doc['animations'][-1]
    tracks={a['name']:a['keyframes'] for a in clip['animators'].values()}
    assert not any(n.startswith(('foot','shin','thigh','pelvis','root')) for n in tracks)
    x=lambda bone,tick:float(tracks[bone][tick]['data_points'][0]['x'])
    assert x('upper_arm_right',5)>100 and 40<x('upper_arm_right',8)<85
    assert abs(x('chest',8)+x('neck',8)+x('head',8))<1e-6
    assert {'upper_arm_right','lower_arm_right','hand_right','upper_arm_left'}<=set(tracks)


@pytest.mark.parametrize('flags,accepted',[
    ('-Mob rooted_husk -HeadStudy -BodyStudy -LimbStudy -AttackStudy axe_strike',True),
    ('-AttackStudy axe_strike',False),
    ('-Mob rooted_husk -AttackStudy axe_strike',False),
    ('-Mob rooted_husk -HeadStudy -BodyStudy -LimbStudy -MaterialStudy -AttackStudy axe_strike',False),
])
def test_axe_preview_is_explicit_not_ocelot_or_pending_material(flags,accepted):
    prefix=(ROOT/'tools/visual_qa/run-gecko-idle-review.ps1').read_text().split('$qaRoot=',1)[0]
    result=subprocess.run(['powershell','-NoProfile','-NonInteractive','-Command',
        '& {\n'+prefix+"\nWrite-Output 'VALIDATED'\n} -ReviewName parameter-test "+flags],
        capture_output=True,text=True,timeout=20)
    assert (result.returncode==0 and 'VALIDATED' in result.stdout)==accepted,result.stderr


def test_retained_real_axe_preview_has_all_tracks_and_one_hand_item():
    from tools.visual_qa.audit_gecko_idle import audit
    from tools.visual_qa.gecko_review_inputs import audit_archive
    review=ROOT/'Modelle/Exports/model_qa/rooted-husk-gecko-axe-20260903'
    assert audit_archive(review/'inputs')['mob']=='rooted_husk'
    result=audit(review,review/'inputs/rooted_husk.bbmodel',
                 clip_name='animation.rooted_husk.axe_strike',capture_kind='gecko_attack')
    assert result['frames']==12 and result['bones']==19
    assert len(result['moving_bones'])==8 and not result['visual_approval']
    for path in review.glob('*.pose.json'):
        data=json.loads(path.read_text())
        assert data['axe_draws']==1 and data['axe_anchor']=='axe_anchor'
        assert data['playback_scope']=='attack_preview_loop_not_gameplay'
