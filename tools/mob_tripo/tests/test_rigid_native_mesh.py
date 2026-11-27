import copy
import json

import numpy as np
import pytest

from tools.mob_tripo.rigid_cuboid_runtime import build_grouped_bbmodel, load_rigid_cuboid_bbmodel

BONES = (('root', None, (0, 24, 0)), ('head', 'root', (0, 20, -1)))


def document():
    return {'meta': {'model_format': 'free'}, 'resolution': {'width': 16, 'height': 16},
            'elements': [{'type': 'mesh', 'uuid': 'triangle', 'name': 'triangle',
                          'rig_bone': 'head', 'origin': [0, 0, 0], 'rotation': [0, 0, 0],
                          'vertices': {'a': [-2, 1, -1], 'b': [2, 1, -1], 'c': [0, 5, 1]},
                          'faces': {'f': {'vertices': ['a', 'b', 'c'], 'texture': 0,
                                          'uv': {'a': [0, 16], 'b': [16, 16], 'c': [8, 0]}}}}]}


def export(tmp_path, doc):
    path = tmp_path / 'mesh.bbmodel'
    path.write_text(json.dumps(doc))
    return path, load_rigid_cuboid_bbmodel(path, 'test', BONES, lambda _: 'root')


def test_native_mesh_is_exported_whole_with_per_vertex_uvs(tmp_path):
    path, rig = export(tmp_path, document())
    np.testing.assert_array_equal(rig.positions, [[-2, 23, -1], [2, 23, -1], [0, 19, 1]])
    np.testing.assert_array_equal(rig.uvs, [[0, 1], [1, 1], [.5, 0]])
    np.testing.assert_array_equal(rig.triangles, [[0, 1, 2]])
    np.testing.assert_array_equal(rig.bone_indices[:, 0], 1)
    np.testing.assert_array_equal(rig.weights[:, 0], 1)
    np.testing.assert_array_equal(rig.weights[:, 1:], 0)
    grouped = tmp_path / 'grouped.bbmodel'
    build_grouped_bbmodel(path, grouped, BONES, lambda _: 'root')
    doc = json.loads(grouped.read_text())
    assert doc['elements'] == document()['elements']
    assert doc['outliner'][0]['children'][0]['children'] == ['triangle']


@pytest.mark.parametrize('mutation', ['origin', 'rotation', 'owner', 'nan', 'degenerate', 'quad', 'uv', 'format', 'shading'])
def test_unsupported_meshes_fail_loudly_instead_of_silently_disappearing(tmp_path, mutation):
    doc = document()
    mesh = doc['elements'][0]
    if mutation == 'origin': mesh['origin'] = [1, 0, 0]
    if mutation == 'rotation': mesh['rotation'] = [1, 0, 0]
    if mutation == 'owner': mesh.pop('rig_bone')
    if mutation == 'nan': mesh['vertices']['a'][0] = float('nan')
    if mutation == 'degenerate': mesh['vertices']['c'] = mesh['vertices']['a']
    if mutation == 'quad': mesh['faces']['f']['vertices'].append('a')
    if mutation == 'uv': mesh['faces']['f']['uv'].pop('a')
    if mutation == 'format': doc['meta']['model_format'] = 'bedrock'
    if mutation == 'shading': mesh['shading'] = 'smooth'
    with pytest.raises(ValueError):
        export(tmp_path, doc)
