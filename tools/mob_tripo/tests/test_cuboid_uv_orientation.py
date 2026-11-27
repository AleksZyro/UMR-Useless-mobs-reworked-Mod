"""Compare spatial corner/UV pairs, not unordered UV rectangle sets."""
import json
import subprocess
from pathlib import Path

import numpy as np
import pytest

from tools.mob_tripo.rigid_cuboid_runtime import load_rigid_cuboid_bbmodel, _face_corners

ROOT = Path(__file__).resolve().parents[3]
ARCHIVE = 'C:/Users/Andrin/AppData/Local/Programs/Blockbench/resources/app.asar'
ORACLE = ROOT/'tools/visual_qa/blockbench_cube_uv_oracle.mjs'
SOURCES = {
    'ocelot': ROOT/'Modelle/Exports/ocelot_v3/generated_fur_v2_candidate/ocelot-rig-review.bbmodel',
    'rooted_husk': ROOT/'Modelle/Exports/rooted_husk_v1/pivot_frame_candidate/rooted_husk Rigid Rig QA.bbmodel',
}


def oracle(document):
    p = subprocess.run(['node', str(ORACLE), ARCHIVE], input=json.dumps({
        'width': document['resolution']['width'], 'height': document['resolution']['height'],
        'elements': document['elements']}), text=True, capture_output=True)
    assert p.returncode == 0, p.stderr
    return json.loads(p.stdout)['elements']


def compare_corners(actual, expected):
    actual, expected = np.asarray(actual), np.asarray(expected)
    assert len(actual) == len(expected) == 4
    matched = set()
    for row in actual:
        distances = np.linalg.norm(expected[:, :3]-row[:3], axis=1)
        nearest = int(np.argmin(distances))
        assert distances[nearest] < 3e-6
        assert nearest not in matched
        matched.add(nearest)
        np.testing.assert_allclose(row[3:], expected[nearest, 3:], atol=1e-7)


@pytest.mark.parametrize('rotation', [0, 90, 180, 270])
@pytest.mark.parametrize('rectangle', [[3, 5, 27, 19], [27, 19, 3, 5]])
def test_custom_export_uvs_match_installed_blockbench_at_each_corner(tmp_path, rotation, rectangle):
    cube = {'uuid': 'cube', 'type': 'cube', 'from': [-2, 1, -4], 'to': [2, 7, 4],
            'faces': {f: {'texture': 0, 'uv': rectangle, 'rotation': rotation}
                      for f in _face_corners([-2, 1, -4], [2, 7, 4])}}
    document = {'meta': {'model_format': 'free'}, 'resolution': {'width': 64, 'height': 32},
                'elements': [cube]}
    source = tmp_path/'cube.bbmodel'
    source.write_text(json.dumps(document))
    rig = load_rigid_cuboid_bbmodel(source, 'test', [('root', None, (0, 24, 0))], lambda _: 'root')
    author = rig.positions.copy()
    author[:, 1] = 24-author[:, 1]
    expected = oracle(document)[0]['faces']
    for i, face in enumerate(cube['faces']):
        compare_corners(np.c_[author[i*4:i*4+4], rig.uvs[i*4:i*4+4]], expected[face])


@pytest.mark.parametrize('name', SOURCES)
def test_actual_geckolib_bake_matches_blockbench_spatial_uv_assignment(name):
    document = json.loads(SOURCES[name].read_text())
    preview = {e['uuid']: e for e in oracle(document)}
    baked = json.loads((ROOT/f'Modelle/Exports/geckolib_pipeline_probe/{name}.baked.json').read_text())
    bones = {b['name']: b for b in baked['bones']}
    def walk(nodes):
        for node in nodes:
            if isinstance(node, str): continue
            ids = [c for c in node['children'] if isinstance(c, str)]
            assert len(ids) == len(bones[node['name']]['cubes'])
            for uid, cube in zip(ids, bones[node['name']]['cubes']):
                for quad in cube['quads']:
                    actual = np.array(quad['vertices'])
                    actual[:, :3] *= 16
                    compare_corners(actual, preview[uid]['faces'][quad['direction']])
            walk(node['children'])
    walk(document['outliner'])


def test_uv_candidate_reproduces_current_export_and_refuses_overwrite(tmp_path):
    from tools.visual_qa.build_uv_corrected_ocelot import build
    output = tmp_path/'candidate'
    report = build(output)
    assert report['changed_uv_vertices'] == 2034
    assert report['geometry_and_rig_unchanged'] and report['texture_unchanged']
    current = ROOT/'Modelle/Exports/ocelot_v3/uv_corrected_candidate'
    assert (output/'ocelot.skinmesh').read_bytes() == (current/'ocelot.skinmesh').read_bytes()
    protected = {f.name: f.read_bytes() for f in output.iterdir()}
    with pytest.raises(ValueError, match='never overwrite'):
        build(output)
    assert {f.name: f.read_bytes() for f in output.iterdir()} == protected
