import json

import numpy as np

from tools.mob_tripo import ocelot_anatomy_v3, ocelot_angled_anatomy
from tools.mob_tripo.minecraft_native_ocelot import OCELOT_BONES, classify_from_metadata
from tools.mob_tripo.rigid_cuboid_runtime import load_rigid_cuboid_bbmodel


def test_silhouette_study_preserves_appendages_and_fits_body_hitbox(tmp_path):
    old, new = tmp_path / 'old.bbmodel', tmp_path / 'new.bbmodel'
    ocelot_anatomy_v3.build_source(old)
    ocelot_angled_anatomy.build_source(new)
    before, after = json.loads(old.read_text()), json.loads(new.read_text())
    protected = lambda doc: [e for e in doc['elements'] if e['rig_bone'] not in ('chest', 'spine_mid', 'pelvis', 'neck')]
    assert protected(before) == protected(after)
    assert before['textures'] == after['textures']
    assert len([e for e in after['elements'] if any(e.get('rotation', [0, 0, 0]))]) == 6
    rig = load_rigid_cuboid_bbmodel(new, 'ocelot', OCELOT_BONES, classify_from_metadata)
    assert len(rig.triangles) == 1344
    np.testing.assert_array_equal(rig.weights[:, 0], 1)
    np.testing.assert_array_equal(rig.weights[:, 1:], 0)
    body = rig.positions[[not rig.bone_names[i].startswith('tail_') for i in rig.bone_indices[:, 0]]]
    assert 2 * np.hypot(body[:, 0], body[:, 2]).max() / 16 <= 1.70
    assert (24 - body[:, 1].min()) / 16 <= 1.15
    assert np.isfinite(rig.positions).all()
    # Bounds and hard weights are mechanical gates, not joint/visual approval.
