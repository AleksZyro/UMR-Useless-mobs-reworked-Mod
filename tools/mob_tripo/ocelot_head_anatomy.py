"""Feline skull, muzzle and independent ear/jaw study; never promotes assets."""
import argparse
import json
from pathlib import Path
import uuid

from tools.mob_tripo import ocelot_limb_anatomy as previous
from tools.mob_tripo.minecraft_native_ocelot import OCELOT_BONES, classify_from_metadata
from tools.mob_tripo.rigid_cuboid_runtime import build_grouped_bbmodel, embedded_texture, load_rigid_cuboid_bbmodel
from tools.mob_tripo.weighted_runtime import encode_umskin1


def build_source(path):
    previous.build_source(path)
    doc = json.loads(path.read_text())
    elements = [e for e in doc['elements'] if e['rig_bone'] not in {'head', 'jaw', 'ear_left', 'ear_right'}]

    def piece(name, bone, lower, upper, *, colour=None, cream=False, rotation=None, origin=None):
        size = [upper[i]-lower[i] for i in range(3)]
        faces = {}
        for face in ('north', 'east', 'south', 'west', 'up', 'down'):
            if colour is not None:
                u, v = (colour % 8)*8, (colour // 8)*8
                uv = [u+2, v+2, u+6, v+6]
            else:
                variant = 0 if face in ('east', 'west') else (1 if face == 'up' else 2)
                tile = (21 if cream else 12)+variant
                axes = (0, 1) if face in ('north', 'south') else ((2, 1) if face in ('east', 'west') else (0, 2))
                width, height = [max(1, round(size[axis]*4)) for axis in axes]
                if max(width, height) > 30:
                    raise ValueError('Head face exceeds atlas tile at authored density')
                u, v = (tile % 8)*32+1+(30-width)//2, 64+(tile // 8)*32+1+(30-height)//2
                uv = [u, v, u+width, v+height]
            faces[face] = {'texture': 0, 'uv': uv}
        cube = {'type': 'cube', 'name': name, 'rig_bone': bone,
                'uuid': str(uuid.uuid5(uuid.NAMESPACE_URL, 'umr-head-study-'+name)),
                'from': lower, 'to': upper, 'inflate': 0, 'autouv': 0, 'faces': faces}
        if rotation is not None:
            cube.update(rotation=rotation, origin=origin)
        elements.append(cube)

    # The cranium itself encloses both ear pivots. An extra perched top plate
    # produced stacked horizontal ledges in the actual close-up review.
    piece('skull', 'head', [-2.15, 11.7, -14.85], [2.15, 16.25, -10.45])
    piece('forehead', 'head', [-2.35, 13.1, -15.1], [2.35, 15.95, -12.3])
    piece('palate_hinge', 'head', [-1.25, 10.65, -15.2], [1.25, 12.1, -13.5], cream=True)
    piece('nose_bridge', 'head', [-.62, 12.25, -15.85], [.62, 13.5, -14.7])
    for side, sign in (('left', -1), ('right', 1)):
        def bounds(a, b):
            return sorted((sign*a, sign*b))
        x0, x1 = bounds(1.25, 2.65)
        piece('cheek_'+side, 'head', [x0, 11.65, -14.75], [x1, 13.35, -11.0],
              rotation=[0, -sign*12, 0], origin=[sign*2, 12.5, -12.7])
        x0, x1 = bounds(1.8, 2.45)
        piece('temple_'+side, 'head', [x0, 13.0, -14.4], [x1, 15.3, -10.9],
              rotation=[0, 0, sign*6], origin=[sign*2.1, 14.1, -12.6])
        x0, x1 = bounds(.03, 1.35)
        piece('muzzle_'+side, 'head', [x0, 11.7, -16.2], [x1, 12.75, -14.85], cream=True)
        x0, x1 = bounds(1.1, 1.95)
        piece('muzzle_flank_'+side, 'head', [x0, 11.8, -15.35], [x1, 12.8, -14.2], cream=True)

        # Eye sockets overlap the actual front skull face. Successive thin
        # layers remain attached to head, never free-floating facial bones.
        x0, x1 = bounds(.57, 1.98)
        piece('eye_outline_'+side, 'head', [x0, 12.98, -15.2], [x1, 14.1, -15.02], colour=7)
        x0, x1 = bounds(.67, 1.88)
        piece('eye_'+side, 'head', [x0, 13.1, -15.27], [x1, 13.96, -15.15], colour=5)
        x0, x1 = bounds(1.05, 1.3)
        piece('pupil_'+side, 'head', [x0, 13.15, -15.33], [x1, 13.9, -15.24], colour=7)
        x0, x1 = bounds(1.02, 1.16)
        piece('eye_glint_'+side, 'head', [x0, 13.73, -15.37], [x1, 13.86, -15.3], colour=13)
        x0, x1 = bounds(.53, 2.04)
        piece('brow_'+side, 'head', [x0, 14.06, -15.2], [x1, 14.32, -15.05], colour=16)
        x0, x1 = bounds(.87, 1.16)
        piece('forehead_mark_'+side, 'head', [x0, 14.65, -15.16], [x1, 15.34, -15.04], colour=19)

        for i in range(2):
            y = 11.95+i*.3
            x0, x1 = bounds(1.15, 3.05-i*.15)
            piece(f'whisker_{side}_{i}', 'head', [x0, y, -16.23], [x1, y+.055, -16.1], colour=8,
                  rotation=[0, 0, sign*(7 if i else -5)], origin=[sign*1.15, y, -16.15])

        # Rounded stepped ear outline; base encloses its existing joint.
        x = sign*1.8
        bone = 'ear_'+side
        piece(bone+'_base', bone, [x-.8, 15.65, -12.3], [x+.8, 16.75, -10.9], colour=3)
        piece(bone+'_middle', bone, [x-.6, 16.55, -12.2], [x+.6, 17.45, -11.0], colour=16)
        piece(bone+'_cap', bone, [x-.38, 17.3, -12.05], [x+.38, 17.65, -11.15], colour=3)
        piece(bone+'_inner', bone, [x-.48, 16.08, -12.37], [x+.48, 16.9, -12.15], colour=12)
        piece(bone+'_ocellus', bone, [x-.35, 16.05, -10.97], [x+.35, 16.65, -10.84], colour=9)

    piece('nose', 'head', [-.44, 12.28, -16.46], [.44, 12.68, -16.12], colour=12)
    piece('nose_tip', 'head', [-.25, 12.12, -16.42], [.25, 12.33, -16.15], colour=16)
    piece('mouth_line', 'head', [-1.22, 11.55, -16.18], [1.22, 11.82, -15.7], colour=7)
    piece('jaw_hinge', 'jaw', [-1.0, 10.65, -15.0], [1.0, 11.4, -13.8], cream=True)
    piece('jaw', 'jaw', [-1.35, 10.9, -16.0], [1.35, 11.6, -14.4], cream=True)
    piece('chin', 'jaw', [-1.02, 10.65, -15.8], [1.02, 11.1, -14.85], cream=True)
    doc.update(name='Ocelot v3 Head Anatomy Study', elements=elements,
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
                         classify_from_metadata, project_name='Ocelot v3 Head Anatomy Study')
    print(f'CANDIDATE_ONLY bones={len(rig.bone_names)} triangles={len(rig.triangles)}')


if __name__ == '__main__':
    main()
