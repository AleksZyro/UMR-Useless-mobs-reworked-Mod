"""Separate anatomy/look-dev candidate; never promotes assets into runtime paths."""
from __future__ import annotations

import argparse
import base64
import copy
import io
import json
from pathlib import Path
import random
import tempfile
import uuid

from PIL import Image

from tools.mob_tripo import minecraft_native_ocelot as v2
from tools.mob_tripo.rigid_cuboid_runtime import (
    build_grouped_bbmodel, embedded_texture, load_rigid_cuboid_bbmodel,
)
from tools.mob_tripo.weighted_runtime import encode_umskin1


# Whole body masses, authored Y-up and facing -Z. Distinct heights/widths make
# the waist tuck visible without plates attached outside the actual shoulders.
MASSES = (
    ('chest', 'chest', (-3.45, 9.0, -7.6), (3.45, 14.95, -3.1)),
    ('chest_crest', 'chest', (-2.85, 14.65, -6.9), (2.85, 15.8, -3.0)),
    ('ribs', 'spine_mid', (-3.15, 9.65, -3.35), (3.15, 15.15, 1.25)),
    ('rib_top', 'spine_mid', (-2.75, 14.8, -3.2), (2.75, 15.55, 1.0)),
    ('waist', 'spine_mid', (-2.45, 10.6, 1.0), (2.45, 14.6, 4.7)),
    ('waist_blend', 'spine_mid', (-2.8, 10.15, 0.65), (2.8, 14.95, 2.4)),
    ('pelvis', 'pelvis', (-3.3, 9.25, 4.35), (3.3, 15.1, 8.25)),
    ('pelvis_crest', 'pelvis', (-2.85, 14.8, 4.8), (2.85, 15.65, 7.8)),
    ('breast', 'chest', (-2.5, 8.85, -7.5), (2.5, 10.4, -5.3)),
)


def _atlas() -> Image.Image:
    """Author a new pixel atlas, not a recoloured or edited gameplay screenshot."""
    image = Image.new('RGBA', (256, 256), (0, 0, 0, 0))
    for index, colour in enumerate(v2.PALETTE):
        for y in range((index // 8) * 8, (index // 8) * 8 + 8):
            for x in range((index % 8) * 8, (index % 8) * 8 + 8):
                image.putpixel((x, y), colour)
    for tile in range(24):
        rng = random.Random(83173 + tile * 997)
        cream = tile >= 21
        profile, variant = tile // 3, tile % 3
        anchors = [(5 + rng.randrange(4), 4 + rng.randrange(4), 2 + rng.randrange(2), 3 + rng.randrange(3)),
                   (20 + rng.randrange(4), 9 + rng.randrange(3), 3, 4),
                   (10 + rng.randrange(4), 22 + rng.randrange(3), 3, 4),
                   (28, 27, 2, 3)]
        for y in range(32):
            for x in range(32):
                noise = rng.choice((-7, -4, -2, 0, 0, 2, 4, 6))
                base = (226, 203, 154) if cream else (213, 151, 63)
                if not cream and variant == 0 and profile < 3 and y > 25:
                    base = (221, 193, 134)
                colour = tuple(max(0, min(255, c + noise)) for c in base)
                if not cream and profile != 6:
                    for cx, cy, rx, ry in anchors:
                        if profile == 4:
                            rx, ry = 1.2, 1.8
                        elif profile in (3, 5):
                            rx, ry = 1.5, 3.6
                        radius = ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2
                        # Irregular broken rings, never a rectangular repeat grid.
                        if profile >= 3 and radius < 1:
                            colour = (76 + noise, 48 + noise, 25 + noise)
                        elif profile < 3 and 0.38 < radius < 1.1 and not (x > cx and y == cy + 1):
                            colour = (65 + noise, 43 + noise, 25 + noise)
                        elif profile < 3 and radius <= 0.38:
                            colour = (164 + noise, 106 + noise, 46 + noise)
                image.putpixel(((tile % 8) * 32 + x, 64 + (tile // 8) * 32 + y), (*colour, 255))
    return image


def build_source(path: Path) -> None:
    with tempfile.TemporaryDirectory(prefix='umr-ocelot-v3-') as temporary:
        original = Path(temporary) / 'v2.bbmodel'
        v2.build_source(original)
        document = json.loads(original.read_text(encoding='utf-8'))
    removed = ('shoulder_', 'haunch_', 'hip_cap_', 'back_', 'belly_', 'chest_ruff_',
               'rosette_', 'dorsal_stripe_')
    old_masses = {'body', 'chest_mass', 'ribcage_mass', 'waist_mass', 'pelvis_mass'}
    elements = [e for e in document['elements'] if e['name'] not in old_masses
                and not e['name'].startswith(removed)]
    template = copy.deepcopy(document['elements'][0])
    for name, bone, lower, upper in MASSES:
        element = copy.deepcopy(template)
        element.update(name='anatomy_' + name, uuid=str(uuid.uuid5(uuid.NAMESPACE_URL, 'umr-ocelot-v3-' + name)),
                       rig_bone=bone, **{'from': list(lower), 'to': list(upper)})
        elements.append(element)
    # Convert fur shading/markings to surface pixels. Small facial details retain
    # their original palette UVs; all geometry retains exactly one owner bone.
    gold = {0, 1, 2, 10, 17, 18, 20}
    creams = {4, 8, 9, 15, 22}
    for element in elements:
        bone = element['rig_bone']
        profile = {'chest': 0, 'spine_mid': 1, 'pelvis': 2, 'neck': 3, 'head': 4}.get(bone, 5)
        if bone.startswith('tail_'): profile = 6
        for face_name, face in element['faces'].items():
            u, v = face['uv'][:2]
            colour_index = (int(v) // 8) * 8 + int(u) // 8
            if colour_index in gold:
                variant = 0 if face_name in ('west', 'east') else (1 if face_name == 'up' else 2)
                tile = profile * 3 + variant
            elif colour_index in creams and element['name'] not in ('nose',) and not element['name'].startswith(('eye_', 'whisker_', 'ear_')):
                tile = 21 + (0 if face_name in ('east', 'west') else 1)
            else:
                continue
            x, y = (tile % 8) * 32, 64 + (tile // 8) * 32
            face['uv'] = [x + 1, y + 1, x + 31, y + 31]
    buffer = io.BytesIO()
    _atlas().save(buffer, format='PNG')
    document.update(name='Ocelot v3 Anatomy Candidate', elements=elements,
                    outliner=[e['uuid'] for e in elements], resolution={'width': 256, 'height': 256})
    document['textures'][0]['source'] = 'data:image/png;base64,' + base64.b64encode(buffer.getvalue()).decode()
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(document, separators=(',', ':')), encoding='utf-8')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output_dir', type=Path)
    args = parser.parse_args()
    if args.output_dir.exists():
        raise SystemExit('Choose a new output directory; existing candidates are never overwritten')
    source = args.output_dir / 'ocelot-source.bbmodel'
    build_source(source)
    rig = load_rigid_cuboid_bbmodel(source, 'ocelot', v2.OCELOT_BONES, v2.classify_from_metadata)
    (args.output_dir / 'ocelot.skinmesh').write_bytes(encode_umskin1(rig))
    (args.output_dir / 'ocelot.png').write_bytes(embedded_texture(source))
    build_grouped_bbmodel(source, args.output_dir / 'ocelot-rig-review.bbmodel',
                         v2.OCELOT_BONES, v2.classify_from_metadata,
                         project_name='Ocelot v3 Anatomy Candidate')
    print(f'CANDIDATE_ONLY bones={len(rig.bone_names)} triangles={len(rig.triangles)}')


if __name__ == '__main__':
    main()
