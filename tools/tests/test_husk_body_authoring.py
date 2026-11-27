import copy
import json
from pathlib import Path
import subprocess

import pytest

from tools.tests.test_husk_head_authoring import ownership
from tools.tests.test_ocelot_body_authoring import bones
from tools.mob_tripo.tests.test_ocelot_limb_anatomy import sphere_clearance
from tools.mob_tripo.cuboid_cohesion import connected_components

ROOT=Path(__file__).resolve().parents[2]


def test_husk_body_preserves_head_limbs_bones_texture_and_clips(tmp_path):
    from tools.visual_qa.author_husk_body import build,SOURCE,BODY_BONES
    old=json.loads(SOURCE.read_text()); doc=json.loads(build(tmp_path/'body').read_text())
    og,oo=ownership(old); ng,no=ownership(doc)
    assert [e for e in doc['elements'] if no[e['uuid']] not in BODY_BONES]==[
        e for e in old['elements'] if oo[e['uuid']] not in BODY_BONES]
    assert set(no)=={e['uuid'] for e in doc['elements']}
    assert doc['textures']==old['textures'] and doc['animations']==old['animations']
    for name,node in ng.items(): assert node['origin']==og[name]['origin']
    assert (tmp_path/'body/rooted_husk.png').read_bytes()==(SOURCE.parent/'rooted_husk.png').read_bytes()
    with pytest.raises(ValueError,match='exists'): build(tmp_path/'body')


@pytest.mark.parametrize('joint',['spine_lower','chest','neck','head'])
def test_husk_torso_joints_have_real_overlapping_interiors(tmp_path,joint):
    from tools.visual_qa.author_husk_body import build
    doc=json.loads(build(tmp_path/'body').read_text()); _,owners=ownership(doc)
    parent,node=bones(doc)[joint]
    for owner in (parent,joint):
        clearance=max(sphere_clearance(e,node['origin']) for e in doc['elements'] if owners[e['uuid']]==owner)
        assert clearance>=.2-1e-6,(joint,owner,clearance)


def test_husk_torso_parts_are_connected_and_waist_narrows(tmp_path):
    from tools.visual_qa.author_husk_body import build,BODY_BONES
    doc=json.loads(build(tmp_path/'body').read_text()); _,owners=ownership(doc)
    free=copy.deepcopy(doc); free['meta']['model_format']='free'
    for owner in BODY_BONES:
        assert len(connected_components([e for e in doc['elements'] if owners[e['uuid']]==owner],free))==1,owner
    parts={e['name']:e for e in doc['elements']}
    width=lambda name:parts[name]['to'][0]-parts[name]['from'][0]
    assert width('waist_core')<width('chest_core')


@pytest.mark.parametrize('flags,accepted',[
    ('-Mob rooted_husk -HeadStudy -BodyStudy',True),
    ('-Mob rooted_husk -BodyStudy',False),
    ('-Mob rooted_husk -HeadStudy -BodyStudy -Walk',False),
])
def test_husk_body_opt_in(flags,accepted):
    prefix=(ROOT/'tools/visual_qa/run-gecko-idle-review.ps1').read_text().split('$qaRoot=',1)[0]
    result=subprocess.run(['powershell','-NoProfile','-NonInteractive','-Command',
        '& {\n'+prefix+"\nWrite-Output 'VALIDATED'\n} -ReviewName parameter-test "+flags],
        capture_output=True,text=True,timeout=20)
    assert (result.returncode==0 and 'VALIDATED' in result.stdout)==accepted,result.stderr


def test_husk_front_is_clean_but_other_views_keep_hitboxes():
    src=(ROOT/'src/main/java/com/Momik/usless_mobs/client/BackgroundVisualQa.java').read_text()
    sequence=src.split('String prefix = attacking',1)[1].split('private static void moveGeckoIdleCamera',1)[0]
    assert 'if (GeckoHuskPilotRenderer.enabled()) minecraft.getEntityRenderDispatcher().setRenderHitBoxes(false)' in sequence
    assert sequence.index('readyTicks == 200')<sequence.index('setRenderHitBoxes(false)')<sequence.index('readyTicks == 215')
    renderer=(ROOT/'src/main/java/com/Momik/usless_mobs/client/GeckoHuskPilotRenderer.java').read_text()
    assert '"hitboxes_visible",Minecraft.getInstance().getEntityRenderDispatcher().shouldRenderHitBoxes()' in renderer


def test_actual_body_front_hides_overlay_without_losing_other_views():
    review=ROOT/'Modelle/Exports/model_qa/rooted-husk-gecko-body-20260903'
    frames=[json.loads(p.read_text()) for p in review.glob('*.pose.json')]
    assert len(frames)==12
    assert sum(d['hitboxes_visible'] is True for d in frames)==11
    front,=[d for d in frames if d['screenshot'].endswith('-front.png')]
    assert front['hitboxes_visible'] is False
    assert 'QA_HITBOX_STATE_RESTORED' in (review/'client.log').read_text()
