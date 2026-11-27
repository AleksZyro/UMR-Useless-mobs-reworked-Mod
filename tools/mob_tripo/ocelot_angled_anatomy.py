"""Non-promoting silhouette study using verified whole-cuboid rest rotations."""
import argparse
import json
from pathlib import Path

from tools.mob_tripo import ocelot_anatomy_v3 as previous
from tools.mob_tripo.minecraft_native_ocelot import OCELOT_BONES, classify_from_metadata
from tools.mob_tripo.rigid_cuboid_runtime import build_grouped_bbmodel, embedded_texture, load_rigid_cuboid_bbmodel
from tools.mob_tripo.weighted_runtime import encode_umskin1


def build_source(path):
    previous.build_source(path)
    doc = json.loads(path.read_text())
    # Surface masses only. Joint pivots, limbs, face, eyes, ears and tail stay
    # unchanged; broad white neck plates are replaced by a tucked throat.
    doc['elements'] = [e for e in doc['elements'] if not e['name'].startswith('neck_ruff_')]
    changes = {
        'anatomy_chest_crest': ([-2.85, 14.35, -7.0], [2.85, 15.55, -2.9], [0, 14.8, -4.7], [8, 0, 0]),
        'anatomy_rib_top': ([-2.75, 14.55, -3.25], [2.75, 15.4, 1.3], [0, 14.8, -0.5], [4, 0, 0]),
        'anatomy_pelvis_crest': ([-2.85, 14.5, 4.4], [2.85, 15.4, 8.0], [0, 14.8, 6.2], [-8, 0, 0]),
        'neck': ([-2.1, 10.65, -11.3], [2.1, 15.3, -7.1], [0, 13.7, -8.4], [-12, 0, 0]),
        'neck_top': ([-1.8, 15.1, -10.7], [1.8, 15.75, -7.25], [0, 13.7, -8.4], [-12, 0, 0]),
        'anatomy_breast': ([-2.2, 9.0, -7.4], [2.2, 10.8, -5.2], [0, 10.5, -6.2], [-12, 0, 0]),
    }
    found = set()
    for element in doc['elements']:
        if element['name'] in changes:
            lower, upper, origin, rotation = changes[element['name']]
            element.update({'from': lower, 'to': upper, 'origin': origin, 'rotation': rotation})
            found.add(element['name'])
    if found != set(changes):
        raise ValueError('Source anatomy changed; recheck silhouette edits')
    doc['name'] = 'Ocelot v3 Angled Anatomy Study'
    doc['outliner'] = [e['uuid'] for e in doc['elements']]
    path.write_text(json.dumps(doc, separators=(',', ':')), encoding='utf-8')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output_dir', type=Path)
    args = parser.parse_args()
    if args.output_dir.exists():
        raise SystemExit('Choose a new directory; never overwrite review candidates')
    source = args.output_dir / 'ocelot-source.bbmodel'
    build_source(source)
    rig = load_rigid_cuboid_bbmodel(source, 'ocelot', OCELOT_BONES, classify_from_metadata)
    (args.output_dir / 'ocelot.skinmesh').write_bytes(encode_umskin1(rig))
    (args.output_dir / 'ocelot.png').write_bytes(embedded_texture(source))
    build_grouped_bbmodel(source, args.output_dir / 'ocelot-rig-review.bbmodel', OCELOT_BONES,
                         classify_from_metadata, project_name='Ocelot v3 Angled Anatomy Study')
    print(f'CANDIDATE_ONLY bones={len(rig.bone_names)} triangles={len(rig.triangles)}')


if __name__ == '__main__':
    main()
