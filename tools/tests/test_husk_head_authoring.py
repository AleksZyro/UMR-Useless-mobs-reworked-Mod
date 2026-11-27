import copy
import json
import subprocess
from pathlib import Path

import pytest

ROOT=Path(__file__).resolve().parents[2]


def ownership(doc):
    groups={}; owners={}
    def walk(nodes):
        for node in nodes:
            if not isinstance(node,dict): continue
            groups[node['name']]=node
            for child in node['children']:
                if isinstance(child,str):
                    assert child not in owners
                    owners[child]=node['name']
            walk(node['children'])
    walk(doc['outliner'])
    return groups,owners


def test_head_rebuild_preserves_every_other_part_and_texture(tmp_path):
    from tools.visual_qa.author_husk_head import build,SOURCE
    old=json.loads(SOURCE.read_text()); path=build(tmp_path/'head')
    doc=json.loads(path.read_text()); old_groups,old_owners=ownership(old)
    groups,owners=ownership(doc)
    assert [e for e in doc['elements'] if owners[e['uuid']]!='head']==[
        e for e in old['elements'] if old_owners[e['uuid']]!='head']
    for name,node in groups.items():
        assert node['origin']==old_groups[name]['origin']
    assert doc['animations']==old['animations'] and doc['textures']==old['textures']
    assert (path.parent/'rooted_husk.png').read_bytes()==(SOURCE.parent/'rooted_husk.png').read_bytes()
    assert len(doc['elements'])<len(old['elements'])
    assert set(owners)=={e['uuid'] for e in doc['elements']}
    with pytest.raises(ValueError,match='exists'): build(path.parent)


def test_recessed_eyes_and_nose_are_on_negative_z_and_head_is_connected(tmp_path):
    from tools.visual_qa.author_husk_head import build
    from tools.mob_tripo.cuboid_cohesion import connected_components
    doc=json.loads(build(tmp_path/'head').read_text()); _,owners=ownership(doc)
    cubes=[e for e in doc['elements'] if owners[e['uuid']]=='head']
    parts={e['name']:e for e in cubes}
    assert parts['face_nose']['from'][2]<parts['eye_left_recess']['from'][2]<-1.8
    assert parts['eye_left_recess']['to'][0]<0<parts['eye_right_recess']['from'][0]
    assert parts['brow_left']['from'][2]<parts['eye_left_recess']['from'][2]
    assert all(e['type']=='cube' and not e.get('inflate',0) for e in cubes)
    free=copy.deepcopy(doc); free['meta']['model_format']='free'
    assert len(connected_components(cubes,free))==1
    assert doc['umr_head_review']['forward_axis']=='-Z'
    assert not doc['umr_head_review']['visual_approval']


@pytest.mark.parametrize('flags,accepted',[
    ('-Mob rooted_husk -HeadStudy',True),('-HeadStudy',False),
    ('-Mob rooted_husk -HeadStudy -Walk',False),
])
def test_head_study_is_explicit_and_husk_only(flags,accepted):
    prefix=(ROOT/'tools/visual_qa/run-gecko-idle-review.ps1').read_text().split('$qaRoot=',1)[0]
    result=subprocess.run(['powershell','-NoProfile','-NonInteractive','-Command',
        '& {\n'+prefix+"\nWrite-Output 'VALIDATED'\n} -ReviewName parameter-test "+flags],
        capture_output=True,text=True,timeout=20)
    assert (result.returncode==0 and 'VALIDATED' in result.stdout)==accepted,result.stderr
