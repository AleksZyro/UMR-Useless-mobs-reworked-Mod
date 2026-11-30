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
