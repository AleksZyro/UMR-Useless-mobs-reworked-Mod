"""Separate feline limb study; no runtime promotion or old candidate overwrite."""
import argparse
import json
from pathlib import Path
import uuid

from tools.mob_tripo import ocelot_angled_anatomy as previous
from tools.mob_tripo.minecraft_native_ocelot import OCELOT_BONES, classify_from_metadata
from tools.mob_tripo.rigid_cuboid_runtime import build_grouped_bbmodel, embedded_texture, load_rigid_cuboid_bbmodel
from tools.mob_tripo.weighted_runtime import encode_umskin1


def build_source(path):
    previous.build_source(path)
    doc = json.loads(path.read_text())
    elements = [e for e in doc['elements'] if not e['rig_bone'].startswith(('front_', 'hind_'))]

    def piece(name, bone, lower, upper, *, origin=None, angle=0, cream=False):
        faces = {}
        size = [upper[i] - lower[i] for i in range(3)]
        for face in ('north', 'east', 'south', 'west', 'up', 'down'):
            variant = 0 if face in ('east', 'west') else (1 if face == 'up' else 2)
            tile = (21 if cream else 15) + variant
            u, v = (tile % 8) * 32, 64 + (tile // 8) * 32
            axes = (0, 1) if face in ('north', 'south') else ((2, 1) if face in ('east', 'west') else (0, 2))
            width, height = [max(1, round(size[axis] * 4)) for axis in axes]
            if max(width, height) > 30:
                raise ValueError('Limb face exceeds its atlas tile at four texels per model pixel')
            # Crop a real-scale patch rather than squeezing an entire fur tile
            # onto every toe and narrow shin. Leave one-pixel tile gutters.
            u += 1 + (30 - width) // 2
            v += 1 + (30 - height) // 2
            faces[face] = {'texture': 0, 'uv': [u, v, u + width, v + height]}
        element = {'type': 'cube', 'name': name, 'rig_bone': bone,
                   'uuid': str(uuid.uuid5(uuid.NAMESPACE_URL, 'umr-limb-study-' + name)),
                   'from': lower, 'to': upper, 'autouv': 0, 'inflate': 0, 'faces': faces}
        if angle:
            element.update(origin=origin, rotation=[angle, 0, 0])
        elements.append(element)

    for side, sign in (('left', -1), ('right', 1)):
        x = sign * 2.9
        for region in ('front', 'hind'):
            front = region == 'front'
            upper = f'front_upper_{side}' if front else f'hind_thigh_{side}'
            lower = f'front_lower_{side}' if front else f'hind_shin_{side}'
            paw = f'{region}_paw_{side}'
            name = f'anatomy_{region}_{side}'
            hip_z, knee_y, knee_z, ankle_z = (-5.5, 5.8, -5.7, -6.25) if front else (5.6, 5.7, 5.0, 4.2)
            hip = [x, 10, hip_z]
            knee = [x, knee_y, knee_z]
            # Broad proximal muscle, narrower shaft and covered joint head.
            width = 1.23 if front else 1.48
            depth = 1.42 if front else 1.78
            piece(name + '_muscle', upper,
                  [x-width, 7.6, hip_z-depth], [x+width, 11.3, hip_z+depth],
                  origin=hip, angle=4 if front else 8)
            piece(name + '_shaft', upper,
                  [x-.86, 5.15, hip_z-.9], [x+.86, 9.2, hip_z+1.0],
                  origin=hip, angle=3 if front else 8)
            piece(name + '_joint', upper,
                  [x-.98, knee_y-.65, knee_z-.92], [x+.98, knee_y+.85, knee_z+1.0])
            # Sloping radius/tibia meets the unchanged ankle pivot, not a floating
            # ornamental plate. Small caps cover both ends under limb rotation.
            piece(name + '_shin', lower,
                  [x-.63, 2.15, knee_z-.7], [x+.63, knee_y+.4, knee_z+.7],
                  origin=knee, angle=10 if front else 15)
            piece(name + '_knee', lower,
                  [x-.76, knee_y-.65, knee_z-.8], [x+.76, knee_y+.45, knee_z+.8])
            piece(name + '_ankle', lower,
                  [x-.63, 2.2, ankle_z-.65], [x+.63, 3.4, ankle_z+.65])
            # Low forefoot, narrower raised heel and stepped toe fronts produce a
            # paw silhouette; only the low sole/toes are cream, not the whole foot.
            piece(name + '_paw_heel', paw,
                  [x-.79, 1.0, ankle_z-.85], [x+.79, 3.05, ankle_z+.8])
            piece(name + '_paw_dome', paw,
                  [x-1.07, .8, ankle_z-1.6], [x+1.07, 2.15, ankle_z+.3],
                  origin=[x, 1.6, ankle_z-.55], angle=-12)
            piece(name + '_paw_sole', paw,
                  [x-1.12, .2, ankle_z-1.8], [x+1.12, 1.05, ankle_z+.3], cream=True)
            for i, offset in enumerate((-.74, 0, .74)):
                tip = ankle_z - (2.15 if i == 1 else 1.98)
                piece(name + f'_toe_{i}', paw,
                      [x+offset-.33, .22, tip], [x+offset+.33, 1.25, ankle_z-1.25], cream=True)
    doc.update(name='Ocelot v3 Limb Anatomy Study', elements=elements,
               outliner=[e['uuid'] for e in elements])
    path.write_text(json.dumps(doc, separators=(',', ':')), encoding='utf-8')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output_dir', type=Path)
    args = parser.parse_args()
    if args.output_dir.exists():
        raise SystemExit('Choose a new output directory; candidates are never overwritten')
    source = args.output_dir / 'ocelot-source.bbmodel'
    build_source(source)
    rig = load_rigid_cuboid_bbmodel(source, 'ocelot', OCELOT_BONES, classify_from_metadata)
    (args.output_dir / 'ocelot.skinmesh').write_bytes(encode_umskin1(rig))
    (args.output_dir / 'ocelot.png').write_bytes(embedded_texture(source))
    build_grouped_bbmodel(source, args.output_dir / 'ocelot-rig-review.bbmodel', OCELOT_BONES,
                         classify_from_metadata, project_name='Ocelot v3 Limb Anatomy Study')
    print(f'CANDIDATE_ONLY bones={len(rig.bone_names)} triangles={len(rig.triangles)}')


if __name__ == '__main__':
    main()
