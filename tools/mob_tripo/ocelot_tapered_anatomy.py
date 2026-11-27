"""Authored closed low-poly anatomy, rigid per part; no production promotion."""
import argparse
import json
from pathlib import Path
import uuid

import numpy as np

from tools.mob_tripo.minecraft_native_ocelot import OCELOT_BONES, classify_from_metadata
from tools.mob_tripo.rigid_cuboid_runtime import build_grouped_bbmodel, embedded_texture, load_rigid_cuboid_bbmodel
from tools.mob_tripo.weighted_runtime import encode_umskin1

REPLACED_NAMES = {
    'anatomy_chest', 'anatomy_chest_crest', 'anatomy_ribs', 'anatomy_rib_top',
    'anatomy_waist', 'anatomy_waist_blend', 'anatomy_pelvis', 'anatomy_pelvis_crest',
    'anatomy_breast', 'neck', 'neck_top', 'skull', 'forehead',
    'cheek_left', 'cheek_right', 'temple_left', 'temple_right',
}

# Cross sections: z, half width, belly height, back height, corner bevel.
# All coordinates are authored Y-up, with the muzzle toward -Z.
SECTIONS = {
    'chest': [(-8.85,1.95,10.8,14.8,.65), (-6,3.5,9.0,15.1,.75), (-3.8,3.15,9.8,15.1,.65)],
    'spine_mid': [(-5.05,3.1,9.8,15.1,.65), (-1.5,3,10,15.15,.65),
                  (.8,2.7,10.45,15.35,.6), (4.65,2.5,10.6,14.9,.6)],
    'pelvis': [(.4,2.5,10.5,15.35,.6), (5.6,3.5,9.1,15.3,.75), (8.45,2.35,10.1,14.9,.7)],
    'neck': [(-11.55,1.6,11.8,14.8,.5), (-9.8,1.8,11,15,.5), (-7.95,2.05,10.4,14.95,.55)],
    'head': [(-15.08,2.3,11.7,15.75,.25), (-12.3,2.35,11.5,16.4,.25), (-10.35,2.05,11.8,16.35,.25)],
}


def shell(bone, sections):
    vertices = {}
    for i, (z, w, lo, hi, bevel) in enumerate(sections):
        ring = [(-w+bevel,lo), (w-bevel,lo), (w,lo+bevel), (w,hi-bevel),
                (w-bevel,hi), (-w+bevel,hi), (-w,hi-bevel), (-w,lo+bevel)]
        for j, (x,y) in enumerate(ring): vertices[f'r{i}v{j}'] = [x,y,z]
    faces = {}
    points = np.array(list(vertices.values()))
    lower, upper = points.min(axis=0), points.max(axis=0)
    profile = {'chest':0, 'spine_mid':1, 'pelvis':2, 'neck':3, 'head':4}[bone]

    def polygon(keys, cap=False):
        p = np.array([vertices[k] for k in keys])
        normal = np.cross(p[1]-p[0], p[2]-p[0]); normal /= np.linalg.norm(normal)
        axis = int(np.argmax(np.abs(normal)))
        axes = ((2,1), (0,2), (0,1))[axis]
        variant = 2 if cap else (1 if axis==1 and normal[1]>0 else 0)
        tile = 21 if normal[1] < -.7 else profile*3+variant
        extent = upper[list(axes)]-lower[list(axes)]
        scale = min(4, 30/max(extent))
        margin = (30-extent*scale)/2
        u0, v0 = tile%8*32+1+margin[0], 64+tile//8*32+1+margin[1]
        uv = {}
        for k in keys:
            v = vertices[k]
            uv[k] = [float(u0+(v[axes[0]]-lower[axes[0]])*scale),
                     float(v0+(upper[axes[1]]-v[axes[1]])*scale)]
        for i in range(1,len(keys)-1):
            triangle = [keys[0],keys[i],keys[i+1]]
            faces[f'f{len(faces)}'] = {'vertices':triangle, 'uv':{k:uv[k] for k in triangle}, 'texture':0}

    polygon([f'r0v{i}' for i in reversed(range(8))], cap=True)
    last = len(sections)-1
    polygon([f'r{last}v{i}' for i in range(8)], cap=True)
    for i in range(last):
        for j in range(8):
            k = (j+1)%8
            polygon([f'r{i}v{j}',f'r{i}v{k}',f'r{i+1}v{k}',f'r{i+1}v{j}'])
    return {'type':'mesh', 'name':'shaped_'+bone, 'rig_bone':bone,
            'uuid':str(uuid.uuid5(uuid.NAMESPACE_URL,'umr-ocelot-shaped-'+bone)),
            'origin':[0,0,0], 'rotation':[0,0,0], 'vertices':vertices, 'faces':faces,
            'visibility':True, 'export':True}


def build_source(base: Path, output: Path):
    doc = json.loads(base.read_text(encoding='utf-8'))
    names = {e['name'] for e in doc['elements']}
    if not REPLACED_NAMES <= names:
        raise ValueError('Expected head-cranium anatomy source; recheck base candidate')
    doc['elements'] = [e for e in doc['elements'] if e['name'] not in REPLACED_NAMES]
    doc['elements'].extend(shell(bone, sections) for bone, sections in SECTIONS.items())
    doc['name'] = 'Ocelot Tapered Native Anatomy Candidate'
    doc['outliner'] = [e['uuid'] for e in doc['elements']]
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(doc, separators=(',',':')), encoding='utf-8')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('base', type=Path)
    parser.add_argument('output_dir', type=Path)
    args = parser.parse_args()
    if args.output_dir.exists(): raise SystemExit('Choose a new candidate directory')
    source = args.output_dir/'ocelot-source.bbmodel'
    build_source(args.base, source)
    rig = load_rigid_cuboid_bbmodel(source, 'ocelot', OCELOT_BONES, classify_from_metadata)
    (args.output_dir/'ocelot.skinmesh').write_bytes(encode_umskin1(rig))
    (args.output_dir/'ocelot.png').write_bytes(embedded_texture(source))
    build_grouped_bbmodel(source, args.output_dir/'ocelot-rig-review.bbmodel', OCELOT_BONES,
                         classify_from_metadata, project_name='Ocelot Tapered Native Anatomy Candidate')
    print(f'CANDIDATE_ONLY bones={len(rig.bone_names)} triangles={len(rig.triangles)}')


if __name__ == '__main__': main()
