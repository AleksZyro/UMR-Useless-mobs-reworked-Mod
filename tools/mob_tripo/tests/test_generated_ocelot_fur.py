"""Integration checks for packaging generated art, not aesthetic approval."""
import base64
import json
from pathlib import Path
import subprocess

import numpy as np
from PIL import Image
import pytest

ROOT = Path(__file__).resolve().parents[3]
BASE = ROOT / 'Modelle/Exports/ocelot_v3/head_cranium_candidate'
SHEET = ROOT / 'Modelle/References/ocelot-native-v3/ocelot-fur-swatches-v1.png'
SCRIPT = ROOT / 'tools/mob_tripo/pack-ocelot-generated-fur.ps1'


def run_pack(output, sheet=SHEET):
    return subprocess.run(['powershell', '-NoProfile', '-ExecutionPolicy', 'Bypass', '-File', str(SCRIPT),
                           '-BaseCandidate', str(BASE), '-Sheet', str(sheet),
                           '-OutputDirectory', str(output)], capture_output=True, text=True)


@pytest.fixture
def packed(tmp_path, sheet):
    output = tmp_path / 'candidate'
    originals = {p.name: p.read_bytes() for p in BASE.iterdir() if p.is_file()}
    result = run_pack(output, sheet)
    assert result.returncode == 0, result.stdout + result.stderr
    assert {p.name: p.read_bytes() for p in BASE.iterdir() if p.is_file()} == originals
    return output


@pytest.fixture(params=['ocelot-fur-swatches-v1.png', 'ocelot-fur-swatches-v2.png'])
def sheet(request):
    return SHEET.with_name(request.param)


def test_geometry_bones_uvs_and_palette_are_unchanged(packed):
    assert (packed / 'ocelot.skinmesh').read_bytes() == (BASE / 'ocelot.skinmesh').read_bytes()
    for name in ('ocelot-source.bbmodel', 'ocelot-rig-review.bbmodel'):
        original = json.loads((BASE / name).read_text())
        candidate = json.loads((packed / name).read_text())
        source = candidate['textures'][0]['source']
        assert base64.b64decode(source.split(',', 1)[1]) == (packed / 'ocelot.png').read_bytes()
        candidate['textures'][0]['source'] = original['textures'][0]['source']
        assert candidate == original
    before = np.array(Image.open(BASE / 'ocelot.png').convert('RGBA'))
    after = np.array(Image.open(packed / 'ocelot.png').convert('RGBA'))
    assert after.shape == before.shape == (256, 256, 4)
    np.testing.assert_array_equal(before[:64], after[:64])
    np.testing.assert_array_equal(before[160:], after[160:])
    assert np.all(after[64:160, :, 3] == 255)
    assert not np.array_equal(before[64:160], after[64:160])


def test_all_twenty_four_tiles_receive_the_expected_generated_swatch(packed, sheet):
    atlas = np.array(Image.open(packed / 'ocelot.png').convert('RGB'))
    sheet = np.array(Image.open(sheet).convert('RGB'))
    size = sheet.shape[0] // 2
    mapping = [0, 5, 0, 0, 5, 0, 0, 5, 0, 1, 1, 1, 4, 4, 4, 1, 1, 1, 2, 2, 2, 3, 3, 3]
    for tile, sample in enumerate(mapping):
        # Centre-of-pixel nearest-neighbour samples; no painted/generated-by-code pixels.
        xs = ((np.arange(32) + .5) * size / 32).astype(int) + sample % 3 * size
        ys = ((np.arange(32) + .5) * size / 32).astype(int) + sample // 3 * size
        expected = sheet[ys[:, None], xs[None, :]]
        actual = atlas[64 + tile // 8 * 32:96 + tile // 8 * 32, tile % 8 * 32:32 + tile % 8 * 32]
        np.testing.assert_array_equal(actual, expected)


def test_existing_candidate_is_never_overwritten(packed):
    before = {p.name: p.read_bytes() for p in packed.iterdir()}
    result = run_pack(packed)
    assert result.returncode != 0
    assert {p.name: p.read_bytes() for p in packed.iterdir()} == before


def test_invalid_sheet_layout_is_rejected_before_creating_candidate(tmp_path):
    output = tmp_path / 'invalid'
    result = run_pack(output, BASE / 'ocelot.png')
    assert result.returncode != 0
    assert not output.exists()
