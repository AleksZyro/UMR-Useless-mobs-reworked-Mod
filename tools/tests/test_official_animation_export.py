import copy
import json
import subprocess
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[2]
SCRIPT = ROOT/'tools/visual_qa/blockbench_animation_export.mjs'
ASAR = 'C:/Users/Andrin/AppData/Local/Programs/Blockbench/resources/app.asar'
PLUGIN = 'C:/Users/Andrin/AppData/Roaming/Blockbench/plugins/geckolib.js'


def document():
    return {'outliner': [{'uuid': 'head-id', 'name': 'head', 'children': []}],
            'animations': [{'name': 'animation.probe.idle', 'length': 1, 'loop': 'loop', 'snapping': 20,
                            'animators': {'head-id': {'name': 'head', 'type': 'bone', 'keyframes': [
                                {'channel': channel, 'time': time, 'interpolation': 'linear',
                                 'easing': 'linear', 'data_points': [{'x': x, 'y': y, 'z': z}]}
                                for channel in ('position', 'rotation')
                                for time, x, y, z in [(0,0,0,0), (.5,10,20,30), (1,0,0,0)]]}}}]}


def run(doc, tmp_path):
    source, output = tmp_path/'source.bbmodel', tmp_path/'result.animation.json'
    source.write_text(json.dumps(doc))
    result = subprocess.run(['node', str(SCRIPT), str(source), str(output), ASAR, PLUGIN],
                            capture_output=True, text=True)
    return result, output


def test_official_plugin_export_preserves_names_times_and_coordinate_signs(tmp_path):
    result, output = run(document(), tmp_path)
    assert result.returncode == 0, result.stderr
    clip = json.loads(output.read_text())['animations']['animation.probe.idle']
    assert clip['loop'] and clip['animation_length'] == 1
    head = clip['bones']['head']
    assert head['rotation']['0.5']['vector'] == [-10,-20,30]
    assert head['position']['0.5']['vector'] == [-10,20,30]
    assert list(head['rotation']) == ['0.0', '0.5', '1.0']


@pytest.mark.parametrize('fault', ['missing_bone', 'duplicate_time', 'expression', 'bezier'])
def test_unsupported_animation_rejected_without_partial_output(tmp_path, fault):
    doc = document()
    animator = doc['animations'][0]['animators']['head-id']
    if fault == 'missing_bone': doc['outliner'] = []
    if fault == 'duplicate_time': animator['keyframes'].append(copy.deepcopy(animator['keyframes'][0]))
    if fault == 'expression': animator['keyframes'][0]['data_points'][0]['x'] = 'query.anim_time'
    if fault == 'bezier': animator['keyframes'][0]['interpolation'] = 'bezier'
    result, output = run(doc, tmp_path)
    assert result.returncode != 0 and not output.exists()
    expected = {'missing_bone': 'Missing bone', 'duplicate_time': 'Duplicate channel time',
                'expression': 'Numeric values only', 'bezier': 'Unsupported keyframe'}
    assert expected[fault] in result.stderr


def test_existing_output_protected(tmp_path):
    output = tmp_path/'result.animation.json'
    output.write_bytes(b'protected')
    result, _ = run(document(), tmp_path)
    assert result.returncode != 0 and output.read_bytes() == b'protected'


@pytest.mark.parametrize('snapping,time,accepted', [(40,.025,True),(20,.025,False),(40,.013,False)])
def test_explicit_half_tick_keys_are_preserved_without_quantisation(tmp_path,snapping,time,accepted):
    doc = document()
    doc['animations'][0]['snapping'] = snapping
    for key in doc['animations'][0]['animators']['head-id']['keyframes']:
        if key['time'] == .5:
            key['time'] = time
    result, output = run(doc,tmp_path)
    assert (result.returncode == 0) == accepted
    if accepted:
        track = json.loads(output.read_text())['animations']['animation.probe.idle']['bones']['head']['rotation']
        assert track['0.025']['vector'] == [-10,-20,30]
    else:
        assert not output.exists()
