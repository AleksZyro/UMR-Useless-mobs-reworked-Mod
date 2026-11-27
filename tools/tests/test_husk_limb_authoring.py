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
PARTS=('upper_arm','lower_arm','hand','thigh','shin','foot')


def test_limb_candidate_preserves_torso_face_texture_clips_and_anchors(tmp_path):
    from tools.visual_qa.author_husk_limbs import build,SOURCE,LIMB_BONES
    old=json.loads(SOURCE.read_text()); path=build(tmp_path/'limbs'); doc=json.loads(path.read_text())
    og,oo=ownership(old); ng,no=ownership(doc)
    assert [e for e in doc['elements'] if no[e['uuid']] not in LIMB_BONES]==[
        e for e in old['elements'] if oo[e['uuid']] not in LIMB_BONES]
    for name,node in ng.items(): assert node['origin']==og[name]['origin']
    assert set(no)=={e['uuid'] for e in doc['elements']}
    assert doc['textures']==old['textures'] and doc['animations']==old['animations']
    assert (path.parent/'rooted_husk.png').read_bytes()==(SOURCE.parent/'rooted_husk.png').read_bytes()
    assert len(doc['elements'])<len(old['elements'])
    with pytest.raises(ValueError,match='exists'): build(path.parent)


@pytest.mark.parametrize('side',['left','right'])
@pytest.mark.parametrize('part',PARTS)
def test_each_limb_is_whole_connected_and_covers_its_joint(tmp_path,side,part):
    from tools.visual_qa.author_husk_limbs import build
    doc=json.loads(build(tmp_path/'limbs').read_text()); _,owners=ownership(doc)
    owner=part+'_'+side; parent,node=bones(doc)[owner]
    cubes=[e for e in doc['elements'] if owners[e['uuid']]==owner]
    free=copy.deepcopy(doc); free['meta']['model_format']='free'
    assert len(connected_components(cubes,free))==1
    for name in (parent,owner):
        clearance=max(sphere_clearance(e,node['origin']) for e in doc['elements'] if owners[e['uuid']]==name)
        assert clearance>=.2-1e-6,(owner,name,clearance)


@pytest.mark.parametrize('flags,accepted',[
    ('-Mob rooted_husk -HeadStudy -BodyStudy -LimbStudy',True),
    ('-LimbStudy',False),('-Mob rooted_husk -LimbStudy',False),
])
def test_limb_study_requires_the_complete_husk_candidate(flags,accepted):
    prefix=(ROOT/'tools/visual_qa/run-gecko-idle-review.ps1').read_text().split('$qaRoot=',1)[0]
    result=subprocess.run(['powershell','-NoProfile','-NonInteractive','-Command',
        '& {\n'+prefix+"\nWrite-Output 'VALIDATED'\n} -ReviewName parameter-test "+flags],
        capture_output=True,text=True,timeout=20)
    assert (result.returncode==0 and 'VALIDATED' in result.stdout)==accepted,result.stderr
