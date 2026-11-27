"""Runtime samples must survive the editor coordinate conversion."""
import copy
import json
import shutil
import subprocess
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[2]


def test_reflects_rotation_and_converts_translation_to_pixels():
    from tools.visual_qa.blockbench_pose_replay import editor_channels
    matrix = np.array([[0,-1,0,1],[1,0,0,2],[0,0,1,3],[0,0,0,1]], float)
    rotation, position = editor_channels(matrix)
    np.testing.assert_allclose(rotation, [0,0,-90], atol=1e-6)
    np.testing.assert_allclose(position, [16,-32,48])


def test_rejects_uv_mismatch_instead_of_silently_reusing_wrong_texture_mapping():
    from tools.mob_tripo.weighted_runtime import decode_umskin1
    from tools.visual_qa.blockbench_pose_replay import build_replay
    folder = ROOT / 'Modelle/Exports/ocelot_v2/body_frame_candidate'
    document = json.loads(next(folder.glob('*Rig*.bbmodel')).read_text())
    document['elements'][0]['faces']['north']['uv'][0] += 1
    rig = decode_umskin1((folder/'ocelot.skinmesh').read_bytes())
    with pytest.raises(ValueError, match='UV'): build_replay(document, rig, [])


@pytest.mark.parametrize('mob,folder', [('ocelot','ocelot_v2/body_frame_candidate'),
                                       ('rooted_husk','rooted_husk_v1/pivot_frame_candidate')])
def test_real_candidate_geometry_hierarchy_and_sample_roundtrip(mob, folder):
    from tools.mob_tripo.weighted_runtime import decode_umskin1
    from tools.visual_qa.blockbench_pose_replay import build_replay, verify_replay
    directory = ROOT / 'Modelle/Exports' / folder
    source = next(directory.glob('*Rig*.bbmodel'))
    document = json.loads(source.read_text())
    original = copy.deepcopy(document)
    rig = decode_umskin1((directory / (mob+'.skinmesh')).read_bytes())
    capture_dir = ROOT / 'Modelle/Exports/model_qa/pose-export-fixed-20260902'
    samples = [json.loads(p.read_text()) for p in capture_dir.glob('umr-qa-'+mob+'-combat-*.pose.json')]
    assert len(samples) > 80
    result = build_replay(document, rig, samples)
    assert document == original
    assert len(result['animations']) == 1
    assert result['textures'] == original['textures']
    assert [e['faces'] for e in result['elements']] == [e['faces'] for e in original['elements']]
    evidence = verify_replay(result, rig, samples)
    assert evidence['max_vertex_error_pixels'] < 1e-4
    assert evidence['editor_ui_verified'] is False
    bad = copy.deepcopy(result)
    first = next(iter(bad['animations'][0]['animators'].values()))
    first['keyframes'][1]['data_points'][0]['x'] = '10'
    with pytest.raises(ValueError): verify_replay(bad, rig, samples)


@pytest.mark.parametrize('damage', ['empty_anchor', 'nan'])
def test_rejects_corrupt_editor_channel_including_geometry_free_anchor(damage):
    from tools.mob_tripo.weighted_runtime import decode_umskin1
    from tools.visual_qa.blockbench_pose_replay import verify_replay
    directory = ROOT / 'Modelle/Exports/model_qa/pose-export-fixed-20260902'
    document = json.loads((directory / 'editor/rooted_husk Captured Combat Replay.bbmodel').read_text())
    rig = decode_umskin1((ROOT / 'Modelle/Exports/rooted_husk_v1/pivot_frame_candidate/rooted_husk.skinmesh').read_bytes())
    samples = [json.loads(p.read_text()) for p in directory.glob('umr-qa-rooted_husk-combat-*.pose.json')]
    anchor = next(a for a in document['animations'][0]['animators'].values() if a['name'] == 'axe_anchor')
    anchor['keyframes'][1]['data_points'][0]['x'] = 'nan' if damage == 'nan' else '10'
    with pytest.raises(ValueError): verify_replay(document, rig, samples)


@pytest.mark.skipif(not shutil.which('node') or not Path('C:/Users/Andrin/AppData/Local/Programs/Blockbench/resources/app.asar').is_file(),
                    reason='Requires installed Blockbench 5.1.6 and Node')
def test_replay_using_installed_blockbench_animator_and_three():
    directory = ROOT / 'Modelle/Exports/model_qa/pose-export-fixed-20260902'
    for mob in ['ocelot', 'rooted_husk']:
        result = subprocess.run(['node', str(ROOT / 'tools/visual_qa/verify_blockbench_replay.mjs'),
                                 str(directory / f'editor/{mob} Captured Combat Replay.bbmodel'), str(directory),
                                 'C:/Users/Andrin/AppData/Local/Programs/Blockbench/resources/app.asar'],
                                capture_output=True, text=True, timeout=30)
        assert result.returncode == 0, result.stderr
        report = json.loads(result.stdout)
        assert report['max_matrix_error'] < 1e-4
        assert report['samples'] == 89
        assert report['editor_ui_verified'] is False
