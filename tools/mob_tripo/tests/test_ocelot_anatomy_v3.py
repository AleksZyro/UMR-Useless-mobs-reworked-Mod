import base64
import io
import json
from pathlib import Path

import numpy as np
from PIL import Image


def test_tail_fur_does_not_repeat_body_rosettes():
    from tools.mob_tripo.ocelot_anatomy_v3 import _atlas
    atlas = _atlas()
    for tile in (18, 19, 20):
        x, y = (tile % 8) * 32, 64 + (tile // 8) * 32
        pixels = np.asarray(atlas.crop((x, y, x + 32, y + 32)))
        assert not (pixels[:, :, 0] < 90).any()


def test_v3_keeps_whole_rigid_parts_without_outer_plates(tmp_path):
    from tools.mob_tripo.ocelot_anatomy_v3 import build_source
    from tools.mob_tripo.minecraft_native_ocelot import OCELOT_BONES, classify_from_metadata
    from tools.mob_tripo.rigid_cuboid_runtime import load_rigid_cuboid_bbmodel
    path = tmp_path / 'candidate.bbmodel'
    build_source(path)
    document = json.loads(path.read_text())
    names = [e['name'] for e in document['elements']]
    assert not any(n.startswith(('shoulder_', 'hip_cap_', 'haunch_', 'rosette_', 'dorsal_stripe_')) for n in names)
    rig = load_rigid_cuboid_bbmodel(path, 'ocelot', OCELOT_BONES, classify_from_metadata)
    assert len(rig.bone_names) == 26
    np.testing.assert_array_equal(rig.weights[:, 0], 1)
    np.testing.assert_array_equal(rig.weights[:, 1:], 0)
    for bone in ['ear_left', 'ear_right', 'jaw', 'front_paw_left', 'hind_paw_right']:
        assert (rig.bone_indices[:, 0] == rig.bone_names.index(bone)).any()
    body = rig.positions[[not rig.bone_names[i].startswith('tail_') for i in rig.bone_indices[:, 0]]]
    np.testing.assert_allclose((body.min(axis=0) + body.max(axis=0))[[0, 2]], 0, atol=1e-5)
    assert 2 * np.hypot(body[:, 0], body[:, 2]).max() / 16 <= 1.70
    assert (24 - body[:, 1].min()) / 16 <= 1.15
    head = rig.positions[rig.bone_indices[:, 0] == rig.bone_names.index('head')]
    tail = rig.positions[rig.bone_indices[:, 0] == rig.bone_names.index('tail_tip_end')]
    assert head[:, 2].mean() < tail[:, 2].mean()
    texture = Image.open(io.BytesIO(base64.b64decode(document['textures'][0]['source'].split(',')[1])))
    assert texture.size == (256, 256)
    # Check usable fur regions, not an arbitrary palette-size quality score.
    patch = texture.crop((0, 64, 32, 96))
    assert len(patch.getcolors(1024)) > 4
    pixels = np.asarray(patch)
    assert ((pixels[:, :, 0] < 90) & (pixels[:, :, 1] < 70)).any()
    assert ((pixels[:, :, 0] > 180) & (pixels[:, :, 1] > 100)).any()
    for element in document['elements']:
        assert element['rig_bone'] in rig.bone_names
        assert all(a < b for a, b in zip(element['from'], element['to']))
        for face in element['faces'].values():
            assert all(0 <= x <= 256 for x in face['uv'])
            assert texture.crop(tuple(face['uv'])).getchannel('A').getextrema() == (255, 255)


def test_v3_exports_deterministically_without_modifying_v2(tmp_path):
    from tools.mob_tripo.ocelot_anatomy_v3 import build_source
    a, b = tmp_path / 'a.bbmodel', tmp_path / 'b.bbmodel'
    build_source(a)
    build_source(b)
    assert a.read_bytes() == b.read_bytes()
    root = Path(__file__).resolve().parents[3]
    import hashlib
    assert hashlib.sha256((root / 'Modelle/Exports/ocelot_v2/body_frame_candidate/ocelot.skinmesh').read_bytes()).hexdigest() == '5ac4c3bf7506bbf8b00a614c739956db53679b5ece0afef129a6db25821f0ece'
