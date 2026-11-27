"""Non-promoting UV-only re-export; refuse any accidental geometry change."""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import sys

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from tools.mob_tripo.minecraft_native_ocelot import OCELOT_BONES, classify_from_metadata
from tools.mob_tripo.rigid_cuboid_runtime import load_rigid_cuboid_bbmodel, embedded_texture
from tools.mob_tripo.weighted_runtime import decode_umskin1, encode_umskin1


def build(output):
    base = ROOT/'Modelle/Exports/ocelot_v3/generated_fur_v2_candidate'
    source = base/'ocelot-rig-review.bbmodel'
    if output.exists():
        raise ValueError('Choose a new candidate directory; never overwrite')
    rig = load_rigid_cuboid_bbmodel(source, 'ocelot', OCELOT_BONES, classify_from_metadata)
    payload = encode_umskin1(rig)
    old = decode_umskin1((base/'ocelot.skinmesh').read_bytes())
    new = decode_umskin1(payload)
    assert old.bone_names == new.bone_names
    for field in ('parents', 'pivots', 'positions', 'triangles', 'bone_indices', 'weights'):
        np.testing.assert_array_equal(getattr(old, field), getattr(new, field), err_msg=field)
    assert not np.array_equal(old.uvs, new.uvs), 'Expected the proven UV correction'
    assert embedded_texture(source) == (base/'ocelot.png').read_bytes()
    report = {'scope': 'uv_only_candidate_not_promoted', 'source_sha256': hashlib.sha256(source.read_bytes()).hexdigest(),
              'mesh_sha256': hashlib.sha256(payload).hexdigest(), 'changed_uv_vertices': int(np.any(old.uvs != new.uvs, axis=1).sum()),
              'vertices': len(new.positions), 'triangles': len(new.triangles), 'bones': len(new.bone_names),
              'geometry_and_rig_unchanged': True, 'texture_unchanged': True, 'visual_approval': False}
    output.mkdir(parents=True)
    for name in ('ocelot-source.bbmodel', 'ocelot-rig-review.bbmodel', 'ocelot.png'):
        shutil.copyfile(base/name, output/name)
    (output/'ocelot.skinmesh').write_bytes(payload)
    (output/'uv-correction.json').write_text(json.dumps(report, indent=2))
    return report


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', type=Path)
    print(json.dumps(build(parser.parse_args().output)))
