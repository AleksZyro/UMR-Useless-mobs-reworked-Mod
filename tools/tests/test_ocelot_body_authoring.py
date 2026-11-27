import copy
import json
from pathlib import Path

import pytest

from tools.mob_tripo.tests.test_ocelot_limb_anatomy import sphere_clearance
from tools.mob_tripo.cuboid_cohesion import connected_components

ROOT = Path(__file__).resolve().parents[2]


def bones(doc):
    result = {}
    def visit(nodes,parent=None):
        for node in nodes:
            if isinstance(node,dict):
                result[node['name']] = (parent,node)
                visit(node['children'],node['name'])
    visit(doc['outliner'])
    return result


def test_body_candidate_preserves_limbs_face_texture_and_clips(tmp_path):
    from tools.visual_qa.author_ocelot_body import build, SOURCE, BODY_BONES
    path = build(tmp_path/'body')
    old, doc = json.loads(SOURCE.read_text()), json.loads(path.read_text())
    protected = lambda d:[e for e in d['elements'] if e['rig_bone'] not in BODY_BONES]
    assert protected(doc) == protected(old)
    assert doc['textures'] == old['textures'] and doc['animations'] == old['animations']
    assert (path.parent/'ocelot.png').read_bytes() == (SOURCE.parent/'ocelot.png').read_bytes()
    assert set(bones(doc)) == set(bones(old))
    for name,(parent,node) in bones(doc).items():
        assert parent == bones(old)[name][0]
        if name not in {'spine_mid','chest'}:
            assert node['origin'] == bones(old)[name][1]['origin']
    assert not any('crest' in e['name'] for e in doc['elements'])
    with pytest.raises(ValueError,match='exists'):
        build(path.parent)


@pytest.mark.parametrize('joint',['spine_mid','chest','neck','head','front_upper_left','front_upper_right','hind_thigh_left','hind_thigh_right'])
def test_torso_and_limb_connections_have_shared_joint_interior(tmp_path,joint):
    from tools.visual_qa.author_ocelot_body import build
    doc = json.loads(build(tmp_path/'body').read_text())
    parent,node = bones(doc)[joint]
    for owner in [joint,parent]:
        clearance = max(sphere_clearance(e,node['origin']) for e in doc['elements'] if e['rig_bone'] == owner)
        assert clearance >= .2-1e-6,(joint,owner,clearance)


@pytest.mark.parametrize('owner',['chest','spine_mid','pelvis','neck'])
def test_bevelled_body_masses_are_connected_without_external_plates(tmp_path,owner):
    from tools.visual_qa.author_ocelot_body import build
    doc = json.loads(build(tmp_path/'body').read_text())
    cubes = [e for e in doc['elements'] if e['rig_bone']==owner]
    # Same unrotated-bone Y-up coordinates; existing cube SAT helper explicitly
    # accepts only Free-format documents. This adapter does not export anything.
    free = copy.deepcopy(doc)
    free['meta']['model_format']='free'
    assert len(connected_components(cubes,free)) == 1
    assert any(abs(e.get('rotation',[0,0,0])[2]) == 45 for e in cubes)


def test_body_vertices_stay_inside_existing_body_hitbox(tmp_path):
    import itertools
    import numpy as np
    from tools.visual_qa.author_ocelot_body import build
    from tools.mob_tripo.rigid_cuboid_runtime import _cube_transform
    doc = json.loads(build(tmp_path/'body').read_text())
    free = copy.deepcopy(doc)
    free['meta']['model_format']='free'
    points=[]
    for cube in doc['elements']:
        if cube['rig_bone'].startswith('tail_'): continue
        transform=_cube_transform(cube,free)
        for point in itertools.product(*zip(cube['from'],cube['to'])):
            p=np.array(transform(point))+[0,0,4.105]
            points.append(p)
    points=np.array(points)
    assert 2*np.hypot(points[:,0],points[:,2]).max()/16 <= 1.7
    assert points[:,1].min() >= 0
    assert points[:,1].max()/16 <= 1.15


def test_body_study_is_explicit_and_preserves_existing_qa_choices():
    runner=(ROOT/'tools/visual_qa/run-gecko-idle-review.ps1').read_text()
    assert '[switch]$BodyStudy' in runner
    assert 'geckolib_body_candidate/ocelot' in runner
    gradle=(ROOT/'build.gradle').read_text()
    assert 'umrQaBodyStudy' in gradle
    assert 'geckolib_walk_upright_candidate/ocelot' in gradle


@pytest.mark.parametrize('flags,accepted',[
    ('-BodyStudy',True),
    ('-BodyStudy -Walk -WalkStyle upright',True),
    ('-BodyStudy -Walk',False),
    ('-BodyStudy -WalkStyle upright',False),
])
def test_body_study_clip_selection_before_any_world_access(flags,accepted):
    import subprocess
    # Execute only the real parameter validation, before paths/worlds/processes.
    source=(ROOT/'tools/visual_qa/run-gecko-idle-review.ps1').read_text()
    prefix=source.split('$qaRoot=',1)[0]
    result=subprocess.run(['powershell','-NoProfile','-NonInteractive','-Command',
        '& {\n'+prefix+"\nWrite-Output 'VALIDATED'\n} -ReviewName parameter-test "+flags],
        capture_output=True,text=True,timeout=20)
    assert (result.returncode == 0 and 'VALIDATED' in result.stdout) == accepted, result.stderr


def test_actual_body_idle_uses_archived_geometry_and_moves_chest():
    from tools.visual_qa.audit_gecko_idle import audit
    from tools.visual_qa.gecko_review_inputs import audit_archive
    review=ROOT/'Modelle/Exports/model_qa/ocelot-gecko-body-idle-20260903'
    assert audit_archive(review/'inputs')['runtime_files'] == 3
    result=audit(review,review/'inputs/ocelot.bbmodel')
    assert result['frames'] == 12 and result['bones'] == 26
    assert len(result['moving_bones']) == 10
    assert {'chest','neck','head'} <= set(result['moving_bones'])
    assert not result['visual_approval']
