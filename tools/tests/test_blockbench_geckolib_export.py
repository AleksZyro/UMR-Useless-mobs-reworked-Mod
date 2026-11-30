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