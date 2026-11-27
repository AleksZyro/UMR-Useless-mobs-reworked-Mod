import json
import base64
from pathlib import Path
import subprocess

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[2]
SCRIPT = ROOT/'tools/visual_qa/blockbench_geckolib_export.mjs'
ARCHIVE = 'C:/Users/Andrin/AppData/Local/Programs/Blockbench/resources/app.asar'
PLUGIN = 'C:/Users/Andrin/AppData/Roaming/Blockbench/plugins/geckolib.js'
SOURCES = [ROOT/'Modelle/Exports/ocelot_v3/generated_fur_v2_candidate/ocelot-rig-review.bbmodel',
           ROOT/'Modelle/Exports/rooted_husk_v1/pivot_frame_candidate/rooted_husk Rigid Rig QA.bbmodel']


def run(source, out):
    return subprocess.run(['node', str(SCRIPT), str(source), str(out), ARCHIVE, PLUGIN],
                          text=True,capture_output=True)


@pytest.mark.parametrize('source', SOURCES)
def test_actual_official_serializer_preserves_pivots_shapes_rotations_and_uvs(tmp_path, source):
    output = tmp_path/'pilot.geo.json'
    result = run(source, output)
    assert result.returncode == 0, result.stdout+result.stderr
    raw = json.loads(source.read_text())
    geo = json.loads(output.read_text())
    assert geo['format_version']=='1.12.0'
    model = geo['minecraft:geometry'][0]
    bones = {b['name']: b for b in model['bones']}
    elements = {e['uuid']: e for e in raw['elements']}
    count = 0
    def check(nodes, parent=None):
        nonlocal count
        for node in nodes:
            if isinstance(node,str): continue
            bone = bones[node['name']]
            assert bone.get('parent')==parent
            np.testing.assert_allclose(bone['pivot'],np.array(node['origin'])*[-1,1,1])
            owned = [elements[c] for c in node['children'] if isinstance(c,str)]
            assert len(bone.get('cubes',[]))==len(owned)
            for old, new in zip(owned,bone.get('cubes',[])):
                count += 1
                np.testing.assert_allclose(new['size'],np.array(old['to'])-old['from'])
                np.testing.assert_allclose(new['origin'],[-old['to'][0],old['from'][1],old['from'][2]])
                np.testing.assert_allclose(new.get('rotation',[0,0,0]),np.array(old.get('rotation',[0,0,0]))*[-1,-1,1])
                if 'pivot' in new: np.testing.assert_allclose(new['pivot'],np.array(old['origin'])*[-1,1,1])
                for face, data in old['faces'].items():
                    if data.get('texture') is None: continue
                    uv, size = map(np.array,(new['uv'][face]['uv'],new['uv'][face]['uv_size']))
                    if face in ('up','down'): uv,size=uv+size,-size
                    np.testing.assert_allclose(np.r_[uv,uv+size],data['uv'])
            check(node['children'],node['name'])
    check(raw['outliner'])
    assert count==len(raw['elements'])


def test_free_mesh_rejected_without_partial_export(tmp_path):
    source=ROOT/'Modelle/Exports/ocelot_v3/tapered_anatomy_candidate/ocelot-rig-review.bbmodel'
    output=tmp_path/'bad.geo.json'
    result=run(source,output)
    assert result.returncode != 0 and not output.exists()


def test_existing_export_is_never_overwritten(tmp_path):
    output=tmp_path/'existing.geo.json'
    output.write_bytes(b'protected')
    result=run(SOURCES[0],output)
    assert result.returncode != 0 and output.read_bytes()==b'protected'


@pytest.mark.parametrize('name,source', [('ocelot',SOURCES[0]),('rooted_husk',SOURCES[1])])
def test_actual_geckolib_bake_retains_cube_extents_pivots_and_uv_corner_sets(name,source):
    evidence=ROOT/f'Modelle/Exports/geckolib_pipeline_probe/{name}.baked.json'
    assert evidence.is_file(), 'Run the CPU-only actual GeckoLib probe first'
    baked=json.loads(evidence.read_text())
    assert baked['scope']=='actual_geckolib_geometry_bake_not_renderer_or_animation'
    raw=json.loads(source.read_text())
    elements={e['uuid']:e for e in raw['elements']}
    by_name={b['name']:b for b in baked['bones']}
    count=0
    def check(nodes):
        nonlocal count
        for group in nodes:
            if isinstance(group,str):continue
            actual=by_name[group['name']]
            np.testing.assert_allclose(actual['pivot'],group['origin'],atol=1e-5)
            source_cubes=[elements[c] for c in group['children'] if isinstance(c,str)]
            assert len(actual['cubes'])==len(source_cubes)
            for cube,result in zip(source_cubes,actual['cubes']):
                count+=1
                vertices=np.array([v for q in result['quads'] for v in q['vertices']])
                np.testing.assert_allclose(vertices[:,:3].min(axis=0)*16,cube['from'],atol=2e-6)
                np.testing.assert_allclose(vertices[:,:3].max(axis=0)*16,cube['to'],atol=2e-6)
                np.testing.assert_allclose(result['rotation'],np.deg2rad(cube.get('rotation',[0,0,0])),atol=1e-7)
                if any(cube.get('rotation',[0,0,0])):
                    np.testing.assert_allclose(result['pivot'],cube['origin'],atol=1e-6)
                for quad in result['quads']:
                    uv=np.array(quad['vertices'])[:,3:]*[raw['resolution']['width'],raw['resolution']['height']]
                    u0,v0,u1,v1=cube['faces'][quad['direction']]['uv']
                    expected={(u0,v0),(u0,v1),(u1,v0),(u1,v1)}
                    assert {tuple(np.round(pair,5)) for pair in uv}==expected
            check(group['children'])
    check(raw['outliner'])
    assert count==len(raw['elements'])==baked['cubes']
    assert baked['vertices']==count*24


@pytest.mark.parametrize('name,source', [('ocelot',SOURCES[0]),('rooted_husk',SOURCES[1])])
def test_exported_texture_is_the_exact_embedded_source(name,source):
    raw=json.loads(source.read_text())
    expected=base64.b64decode(raw['textures'][0]['source'].split(',',1)[1])
    actual=(ROOT/f'Modelle/Exports/geckolib_pipeline_probe/{name}.png').read_bytes()
    assert actual==expected
