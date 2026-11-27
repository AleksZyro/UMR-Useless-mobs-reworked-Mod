import copy
import json
from pathlib import Path
import shutil
import subprocess

import numpy as np
import pytest

from tools.mob_tripo.rigid_cuboid_runtime import build_grouped_bbmodel, load_rigid_cuboid_bbmodel

ROOT = Path(__file__).resolve().parents[3]
ARCHIVE = Path('C:/Users/Andrin/AppData/Local/Programs/Blockbench/resources/app.asar')
BONES = (('root', None, (0, 24, 0)), ('arm', 'root', (1, 18, -2)))


def document(rotation):
    return {'meta': {'model_format': 'free'}, 'resolution': {'width': 16, 'height': 16},
            'elements': [{'type': 'cube', 'uuid': 'probe', 'name': 'probe',
                          'from': [-2, 4, -1], 'to': [3, 8, 2], 'origin': [1, 6, -2],
                          'rotation': rotation, 'rig_bone': 'arm',
                          'faces': {'north': {'texture': 0, 'uv': [1, 2, 5, 7]}}}]}


def export(tmp_path, doc):
    path = tmp_path / 'probe.bbmodel'
    path.write_text(json.dumps(doc))
    return load_rigid_cuboid_bbmodel(path, 'probe', BONES, lambda _: 'root')


@pytest.mark.parametrize('rotation', [[90, 0, 0], [0, 90, 0], [0, 0, -90], [17, -31, 43]])
def test_rotated_whole_cube_matches_installed_blockbench(tmp_path, rotation):
    if not ARCHIVE.is_file() or not shutil.which('node'):
        pytest.skip('Independent oracle requires installed Blockbench 5.1.6 and Node')
    doc = document(rotation)
    corners = [[-2, 4, -1], [-2, 8, -1], [3, 8, -1], [3, 4, -1]]
    result = subprocess.run(['node', str(ROOT / 'tools/visual_qa/blockbench_cuboid_oracle.mjs'), str(ARCHIVE)],
                            input=json.dumps({'points': corners, 'origin': [1, 6, -2], 'rotation': rotation}),
                            text=True, capture_output=True, check=True)
    expected = np.array(json.loads(result.stdout)['points'], dtype=np.float32)
    expected[:, 1] = 24 - expected[:, 1]
    center = (expected.min(axis=0) + expected.max(axis=0)) / 2
    expected[:, [0, 2]] -= center[[0, 2]]
    rig = export(tmp_path, doc)
    np.testing.assert_allclose(rig.positions, expected, atol=2e-6)
    expected_pivots = np.array([b[2] for b in BONES], dtype=np.float32)
    expected_pivots[:, [0, 2]] -= center[[0, 2]]
    np.testing.assert_allclose(rig.pivots, expected_pivots, atol=2e-6)
    original = export(tmp_path, document([0, 0, 0]))
    np.testing.assert_array_equal(rig.uvs, original.uvs)
    np.testing.assert_array_equal(rig.triangles, original.triangles)
    np.testing.assert_array_equal(rig.bone_indices, original.bone_indices)
    np.testing.assert_array_equal(rig.weights, original.weights)
    # Rotation preserves every pairwise distance: no stretched or sliced part.
    for i in range(4):
        for j in range(4):
            assert np.linalg.norm(rig.positions[i] - rig.positions[j]) == pytest.approx(
                np.linalg.norm(original.positions[i] - original.positions[j]), abs=2e-6)


def test_grouped_editor_retains_cube_rotation_origin_and_owner(tmp_path):
    doc = document([17, -31, 43])
    export(tmp_path, doc)
    output = tmp_path / 'review.bbmodel'
    build_grouped_bbmodel(tmp_path / 'probe.bbmodel', output, BONES, lambda _: 'root')
    grouped = json.loads(output.read_text())
    assert grouped['elements'] == doc['elements']
    assert grouped['outliner'][0]['children'][0]['children'] == ['probe']


@pytest.mark.parametrize('field,value', [('rotation', [0, float('nan'), 0]), ('rotation', [15, 0]),
                                        ('origin', None), ('origin', [0, float('inf'), 0]),
                                        ('from', [float('nan'), 4, -1])])
def test_invalid_rotated_geometry_is_rejected(tmp_path, field, value):
    doc = copy.deepcopy(document([15, 0, 0]))
    doc['elements'][0][field] = value
    with pytest.raises(ValueError, match='finite'):
        export(tmp_path, doc)


@pytest.mark.parametrize('field,value', [('rescale', True), ('inflate', 0.2), ('stretch', [1, 2, 1])])
def test_unsupported_rotated_shape_modifiers_fail_closed(tmp_path, field, value):
    doc = document([15, 0, 0])
    doc['elements'][0][field] = value
    with pytest.raises(ValueError, match='not supported'):
        export(tmp_path, doc)


def test_unknown_format_cannot_silently_choose_wrong_euler_order(tmp_path):
    doc = document([15, 0, 0])
    doc['meta']['model_format'] = 'unreviewed'
    with pytest.raises(ValueError, match='free-format'):
        export(tmp_path, doc)


def test_fallback_classification_uses_transformed_center_in_both_exports(tmp_path):
    doc = document([0, 0, 180])
    del doc['elements'][0]['rig_bone']
    path = tmp_path / 'probe.bbmodel'
    path.write_text(json.dumps(doc))
    # Raw centre x=.5; rotation around origin x=1 moves it to x=1.5.
    classifier = lambda center: 'arm' if center[0] > 1 else 'root'
    rig = load_rigid_cuboid_bbmodel(path, 'probe', BONES, classifier)
    np.testing.assert_array_equal(rig.bone_indices[:, 0], 1)
    output = tmp_path / 'grouped.bbmodel'
    build_grouped_bbmodel(path, output, BONES, classifier)
    assert json.loads(output.read_text())['outliner'][0]['children'][0]['children'] == ['probe']
