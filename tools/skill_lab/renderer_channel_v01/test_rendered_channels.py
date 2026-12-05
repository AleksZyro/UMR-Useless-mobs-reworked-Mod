import copy
import json
from pathlib import Path

import pytest
from audit_rendered_channels import audit, point, rotation

ROOT=Path(__file__).resolve().parents[3]
DATA=ROOT/'docs/research/iceandfire-corpus-20261011/renderer-channel-audit-20261013'

@pytest.fixture
def delivery(tmp_path):
    names=('nested.bbmodel','nested.geo.json','nested.animation.json','nested-schedule.json','nested-rendered.json')
    paths=[]
    for name in names:
        p=tmp_path/name;p.write_bytes((DATA/name).read_bytes());paths.append(p)
    return paths

def modify(path, fn):
    doc=json.loads(path.read_bytes());fn(doc);path.write_text(json.dumps(doc),encoding='utf8')

def test_actual_nested_capture_passes(delivery):
    assert audit(*delivery)['poses']==356

def test_matrix_rotation_order():
    assert point(rotation([90,0,90]),[0,1,0])==pytest.approx([0,0,1],abs=1e-12)

@pytest.mark.parametrize('mutation', ['vertex','uv','missing_pose','missing_rows','stale_hash'])
def test_bad_capture_fails(delivery,mutation):
    def corrupt(doc):
        poses=doc['diagnostic_poses'];p=poses['mixed-100']['render']
        if mutation=='vertex':p['vertices_xyz_uv'][0][0]+=.1
        elif mutation=='uv':p['vertices_xyz_uv'][0][3]+=.1
        elif mutation=='missing_pose':del poses['mixed-200']
        elif mutation=='missing_rows':p['vertices_xyz_uv'].append([0,0,0,0,0])
        else:doc['input_sha256']['animation']='0'*64
    modify(delivery[-1],corrupt)
    with pytest.raises(ValueError):audit(*delivery)

@pytest.mark.parametrize('mutation',['position_sign','parent_scale','child_pivot','nonlinear','nan_pivot','blend'])
def test_incompatible_authoring_fails(delivery,mutation):
    def corrupt(doc):
        root=doc['outliner'][0]
        if mutation=='nan_pivot':root['origin'][0]=float('nan')
        elif mutation=='blend':doc['animations'][0]['blend_weight']='query.life_time'
        elif mutation=='child_pivot':
            next(n for n in root['children'] if isinstance(n,dict))['origin'][0]+=.5
        else:
            for tr in doc['animations'][0]['animators'].values():
                for k in tr['keyframes']:
                    if mutation=='position_sign' and k['channel']=='position':k['data_points'][0]['x']*=-1
                    if mutation=='parent_scale' and tr['name']=='parent' and k['channel']=='scale':k['data_points'][0]={'x':1,'y':1,'z':1}
                    if mutation=='nonlinear':k['interpolation']='catmullrom'
    modify(delivery[0],corrupt)
    with pytest.raises(ValueError):audit(*delivery)
