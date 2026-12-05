"""Lossless explicit-UV atlas compaction; never geometry or style approval.

Pure API: compact(document, sizes=((128,128),(256,128),(256,256)), gutter=2).
Requires Pillow already installed. Keeps every face's pixel dimensions, ordered
RGBA bytes and surrounding gutter. No rotation, mirroring, resampling, painting,
alpha repair, hidden-face removal or implicit material-role inference. Identical
blocks may share only within the same declared role/region/crystal range. All
head/eye faces remain private. Shared islands must be made unique before local
repainting. Targets using mipmaps need separate sampling/bleed validation.
"""
import base64
import copy
import hashlib
import io
import json
import math
from PIL import Image

FACES = {'north', 'south', 'east', 'west', 'up', 'down'}


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def png(image):
    stream = io.BytesIO()
    image.save(stream, format='PNG')
    return stream.getvalue()


def source_image(document):
    if len(document.get('textures', [])) != 1:
        raise ValueError('Exactly one embedded atlas required')
    texture = document['textures'][0]
    prefix = 'data:image/png;base64,'
    if not texture.get('source', '').startswith(prefix):
        raise ValueError('Embedded PNG required; no file/network lookup')
    raw = base64.b64decode(texture['source'][len(prefix):], validate=True)
    image = Image.open(io.BytesIO(raw)).convert('RGBA')
    expected = (document['resolution']['width'], document['resolution']['height'])
    if image.size != expected or image.size != (texture['width'], texture['height']):
        raise ValueError('PNG, document and texture dimensions must agree')
    return image, raw


def rects_overlap(a, b):
    return a[0] < b[0]+b[2] and b[0] < a[0]+a[2] and a[1] < b[1]+b[3] and b[1] < a[1]+a[3]


def fits_inside(a, b):
    return a[0] >= b[0] and a[1] >= b[1] and a[0]+a[2] <= b[0]+b[2] and a[1]+a[3] <= b[1]+b[3]


def pack(blocks, size, order='area'):
    """Deterministic unrotated MaxRects best-short-side heuristic, not optimum."""
    if sum(b['size'][0]*b['size'][1] for b in blocks) > math.prod(size):
        return None
    keys = {
        'area': lambda b: (-math.prod(b['size']), -max(b['size']), b['id']),
        'height': lambda b: (-b['size'][1], -b['size'][0], b['id']),
        'width': lambda b: (-b['size'][0], -b['size'][1], b['id']),
    }
    free, placed = [(0, 0, *size)], {}
    for block in sorted(blocks, key=keys[order]):
        width, height = block['size']
        choices = [(min(f[2]-width, f[3]-height), max(f[2]-width, f[3]-height), f[1], f[0])
                   for f in free if width <= f[2] and height <= f[3]]
        if not choices:
            return None
        _, _, y, x = min(choices)
        used = (x, y, width, height)
        placed[block['id']] = used
        split = []
        for f in free:
            if not rects_overlap(f, used):
                split.append(f)
                continue
            fx, fy, fw, fh = f
            if x > fx:
                split.append((fx, fy, x-fx, fh))
            if x+width < fx+fw:
                split.append((x+width, fy, fx+fw-x-width, fh))
            if y > fy:
                split.append((fx, fy, fw, y-fy))
            if y+height < fy+fh:
                split.append((fx, y+height, fw, fy+fh-y-height))
        unique = sorted(set(split))
        free = [f for i, f in enumerate(unique)
                if not any(i != j and fits_inside(f, other) for j, other in enumerate(unique))]
    values = list(placed.values())
    if any(not fits_inside(r, (0, 0, *size)) for r in values):
        raise AssertionError('Packing escaped image')
    if any(rects_overlap(a, b) for i, a in enumerate(values) for b in values[i+1:]):
        raise AssertionError('Packed blocks overlap')
    return placed


def compact(document, sizes=((128, 128), (256, 128), (256, 256)), gutter=2):
    if type(gutter) is not int or gutter < 1:
        raise ValueError('Explicit positive gutter required')
    original, source_png = source_image(document)
    rows, blocks, by_key = [], [], {}
    uuids = set()
    for ci, cube in enumerate(document['elements']):
        uid = cube['uuid']
        if uid in uuids:
            raise ValueError('Duplicate element UUID')
        uuids.add(uid)
        if cube.get('type') != 'cube' or set(cube.get('faces', {})) != FACES:
            raise ValueError('Only six explicit cuboid faces supported')
        if cube.get('box_uv', False) or cube.get('mirror_uv', False):
            raise ValueError('Box UV/mirror unsupported')
        role, region = cube.get('material_role'), cube.get('surface_region')
        if role not in ('head', 'chitin', 'armor', 'crystal') or not region:
            raise ValueError('Explicit material role/region required')
        for face, data in cube['faces'].items():
            uv = data.get('uv', [])
            if len(uv) != 4 or any(type(v) not in (int, float) or not math.isfinite(v) or v != int(v) for v in uv):
                raise ValueError('Integer finite UV rectangle required')
            x0, y0, x1, y1 = map(int, uv)
            if data.get('texture') != 0 or data.get('rotation', 0) != 0 or x1 <= x0 or y1 <= y0:
                raise ValueError('Unrotated positive UVs on texture 0 required')
            if x0 < gutter or y0 < gutter or x1+gutter > original.width or y1+gutter > original.height:
                raise ValueError('Source lacks declared complete gutter')
            padded = original.crop((x0-gutter, y0-gutter, x1+gutter, y1+gutter))
            private = (uid, face) if role == 'head' or cube.get('surface_eye_face') == face else None
            domain = (role, region, tuple(cube.get('surface_crystal_range', [])), private)
            key = (domain, padded.size, padded.tobytes())
            if key not in by_key:
                bid = len(blocks)
                by_key[key] = bid
                blocks.append({'id': bid, 'size': padded.size, 'image': padded, 'members': [],
                               'rgba_sha256': sha(padded.tobytes()), 'domain': domain})
            block = blocks[by_key[key]]
            member = {'cube_index': ci, 'cube_uuid': uid, 'face': face, 'old_uv': uv,
                      'material_role': role, 'region': region, 'private': private is not None,
                      'pixel_size': [x1-x0, y1-y0], 'block_id': block['id']}
            rows.append(member)
            block['members'].append([uid, face])
    attempts, chosen, placement = [], None, None
    for size in sizes:
        if len(size) != 2 or any(type(v) is not int or v < 1 for v in size):
            raise ValueError('Positive integer atlas dimensions required')
        for order in ('area', 'height', 'width'):
            placement = pack(blocks, size, order)
            attempts.append({'size': list(size), 'order': order, 'fit': placement is not None})
            if placement is not None:
                chosen = size
                break
        if chosen:
            break
    if not chosen:
        raise ValueError('No declared bin fits; no implicit resampling or gutter reduction')
    atlas = Image.new('RGBA', chosen, (0, 0, 0, 0))
    result = copy.deepcopy(document)
    for block in blocks:
        x, y, width, height = placement[block['id']]
        atlas.paste(block['image'], (x, y))
        block['new_uv'] = [x+gutter, y+gutter, x+width-gutter, y+height-gutter]
    for row in rows:
        row['new_uv'] = blocks[row['block_id']]['new_uv']
        result['elements'][row['cube_index']]['faces'][row['face']]['uv'] = list(row['new_uv'])
        uv = row['old_uv']
        new = row['new_uv']
        # Every assigned texel AND surrounding gutter, not a palette histogram.
        before = original.crop((uv[0]-gutter, uv[1]-gutter, uv[2]+gutter, uv[3]+gutter))
        after = atlas.crop((new[0]-gutter, new[1]-gutter, new[2]+gutter, new[3]+gutter))
        if before.size != after.size or before.tobytes() != after.tobytes():
            raise AssertionError('Per-face ordered pixel/gutter equality failed')
    result['resolution'] = {'width': chosen[0], 'height': chosen[1]}
    packed_png = png(atlas)
    result['textures'][0].update(name='silverfish-owned-compact-atlas.png', width=chosen[0], height=chosen[1],
                                source='data:image/png;base64,'+base64.b64encode(packed_png).decode('ascii'))
    # Reconstruct the exact input by undoing only approved UV/texture changes.
    inverse = copy.deepcopy(result)
    inverse['resolution'] = copy.deepcopy(document['resolution'])
    inverse['textures'] = copy.deepcopy(document['textures'])
    for old, new in zip(document['elements'], inverse['elements']):
        for face in FACES:
            new['faces'][face]['uv'] = copy.deepcopy(old['faces'][face]['uv'])
    if inverse != document:
        raise AssertionError('An unapproved source field changed')
    report = {'schema': 'lossless-atlas-compaction.v1', 'input_atlas_size': list(original.size),
              'output_atlas_size': list(chosen), 'input_png_sha256': sha(source_png), 'output_png_sha256': sha(packed_png),
              'source_rgba_bytes': original.width*original.height*4, 'output_rgba_bytes': math.prod(chosen)*4,
              'faces': rows, 'face_count': len(rows), 'unique_blocks': len(blocks), 'gutter': gutter,
              'allocated_gutter_area': sum(math.prod(b['size']) for b in blocks), 'attempts': attempts,
              'blocks': [{k: v for k, v in b.items() if k != 'image'} for b in blocks],
              'ordered_face_and_gutter_pixels_exact': True, 'geometry_rig_clips_and_metadata_exact': True,
              'uv_pixel_extents_and_orientation_exact': True, 'private_head_and_eye_islands': True,
              'intentional_sharing_requires_make_unique_before_local_repainting': True,
              'mipmap_bilinear_anisotropic_and_runtime_sampling': 'not proven',
              'style_form_material_animation_approval': False, 'fps_measured': False}
    return result, atlas, report
