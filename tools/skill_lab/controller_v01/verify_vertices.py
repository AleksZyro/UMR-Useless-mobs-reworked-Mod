"""Check real emitted XYZUV against authoring hierarchy and recorded core bone transforms."""
import importlib.util
import json
import math
from pathlib import Path
from audit import ROOT, DATA, PRIOR, CANDIDATE, need

spec = importlib.util.spec_from_file_location('channel_math', ROOT/'tools/skill_lab/renderer_channel_v01/audit_rendered_channels.py')
maths = importlib.util.module_from_spec(spec)
spec.loader.exec_module(maths)


def verify(actual, source):
    doc = json.loads(source.read_bytes())
    elements = {item['uuid']: item for item in doc['elements']}
    bones = {}
    def walk(nodes, parent=None):
        for node in nodes:
            if isinstance(node, str):
                bones[parent]['cubes'].append(elements[node])
            else:
                need(node.get('rotation', [0, 0, 0]) == [0, 0, 0], 'Unsupported rest rotation')
                bones[node['name']] = {'pivot': node['origin'], 'parent': parent, 'cubes': []}
                walk(node['children'], node['name'])
    walk(doc['outliner'])
    rows, captures, worst, uvmax = 0, 0, 0., 0.
    for run in actual['runs'].values():
        for sample in run['samples']:
            if 'render' not in sample:
                continue
            captures += 1
            world = {}
            for name, bone in bones.items():
                values = sample['bones'][name]
                local = maths.transform(bone['pivot'], [math.degrees(v) for v in values[:3]],
                                        [-values[3], values[4], values[5]], values[6:9])
                world[name] = maths.mul(world[bone['parent']], local) if bone['parent'] else local
            raw = sample['render']['vertices_xyz_uv']
            used, seen = set(), set()
            for span in sample['render']['cube_spans']:
                owner = span['bone'], span['cube_index']
                need(owner not in seen, 'Repeated cube')
                seen.add(owner)
                cube = bones[owner[0]]['cubes'][owner[1]]
                matrix = maths.mul(world[owner[0]], maths.transform(cube['origin'], cube['rotation']))
                directions = span['quad_directions']
                need(len(directions) == 6 and set(directions) == set(maths.DIRECTIONS), 'Missing face')
                need(span['end']-span['start'] == 24, 'Bad span')
                for f, face in enumerate(directions):
                    u0, v0, u1, v1 = cube['faces'][face]['uv']
                    if face in ('up', 'down'):
                        u0, v0, u1, v1 = u1, v1, u0, v0
                    uv = [(u1,v0), (u0,v0), (u0,v1), (u1,v1)]
                    for corner, point in enumerate(maths.corners(cube)[face]):
                        row = span['start']+f*4+corner
                        need(row not in used, 'Repeated row')
                        used.add(row)
                        expected = maths.point(matrix, point)
                        values = raw[row]
                        need(len(values) == 5 and all(math.isfinite(v) for v in values), 'Bad vertex')
                        difference = max(abs(values[i]*16-expected[i]) for i in range(3))
                        uv_error = max(abs(values[3]-uv[corner][0]/doc['resolution']['width']),
                                       abs(values[4]-uv[corner][1]/doc['resolution']['height']))
                        need(difference <= 2e-5, 'Rendered position mismatch')
                        need(uv_error <= 1e-6, 'Rendered UV mismatch')
                        worst, uvmax = max(worst, difference), max(uvmax, uv_error)
                        rows += 1
            need(len(seen) == len(elements) and used == set(range(len(raw))), 'Incomplete geometry')
    return {'captures': captures, 'vertex_rows': rows, 'xyz_max_author_units': worst, 'uv_max': uvmax,
            'scope': 'Independent hierarchy from recorded bone transforms; not an independent transition-time oracle'}


if __name__ == '__main__':
    result = {kind: verify(json.loads((DATA/f'{kind}-actual.json').read_bytes()), source)
              for kind, source in [('fixture', PRIOR/'nested.bbmodel'), ('silverfish', CANDIDATE/'model/silverfish-backplate.bbmodel')]}
    with (DATA/'geometry-verification.json').open('x', encoding='utf8') as handle:
        json.dump(result, handle, indent=2)
    print(json.dumps(result, indent=2))
