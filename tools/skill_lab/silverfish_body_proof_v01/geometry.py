"""One fixed convex S1 profile solid; pure math, no file or backend I/O.

This is not a Blockbench/GeckoLib model codec. The fan used for signed-volume
analysis is never substituted for the real Blender/exporter triangulation.
"""
from collections import Counter
import math

OWNER = {'name': 'segment_1', 'uuid': 'b1cd2869-3551-5d35-9dc5-013ad2c408fd',
         'origin': [0.0, 4.4, -4.699999999999999], 'rotation': [0, 0, 0]}
PARAMETERS = {
    'front_z': -5.0, 'rear_z': 0.0, 'rear_xy_scale': 0.94,
    'scale_centre_xy': [0.0, 5.6], 'rear_y_shift': -0.55,
    'front_section_xy_clockwise': [
        [-1.4, 9.25], [1.4, 9.25], [3.2, 8.2], [4.8, 4.65],
        [4.0, 2.55], [-4.0, 2.55], [-4.8, 4.65], [-3.2, 8.2],
    ],
    'units': 'Candidate author model units; +Y up, -Z front',
    'depth_status': 'Design hypothesis, not recovered/calibrated reference depth',
    'uv_status': 'No authored UVs/texture; explicit untextured form-only proof',
}


def sub(a, b):
    return [x - y for x, y in zip(a, b)]


def dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def cross(a, b):
    return [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2],
            a[0] * b[1] - a[1] * b[0]]


def length(a):
    return math.sqrt(dot(a, a))


def mean(points):
    return [sum(point[axis] for point in points) / len(points) for axis in range(3)]


def face_normal(points):
    normal = [0.0, 0.0, 0.0]
    for a, b in zip(points, points[1:] + points[:1]):
        edge = cross(a, b)
        normal = [normal[i] + edge[i] for i in range(3)]
    size = length(normal)
    if size <= 1e-10:
        raise ValueError('Degenerate polygon')
    return [x / size for x in normal]


def source():
    front = [[x, y, PARAMETERS['front_z']] for x, y in PARAMETERS['front_section_xy_clockwise']]
    cx, cy = PARAMETERS['scale_centre_xy']
    scale = PARAMETERS['rear_xy_scale']
    rear = [[cx + (x - cx) * scale, cy + (y - cy) * scale + PARAMETERS['rear_y_shift'],
             PARAMETERS['rear_z']] for x, y in PARAMETERS['front_section_xy_clockwise']]
    faces = [list(range(8)), list(range(15, 7, -1))]
    for i in range(8):
        j = (i + 1) % 8
        faces.append([j, i, i + 8, j + 8])
    return {'schema': 'umr.diagnostic.profile-mesh-source.v1', 'owner': OWNER,
            'parameters': PARAMETERS, 'vertices_author_xyz': front + rear, 'faces': faces,
            'normals_status': 'Calculated from actual ordered polygons, not guessed face names',
            'not_a_bbmodel_or_geckolib_format': True}


def audit(vertices, faces, pivot=None, epsilon=1e-9):
    if not vertices or any(len(v) != 3 or any(isinstance(x, bool) or not isinstance(x, (int, float))
                                            or not math.isfinite(x) for x in v) for v in vertices):
        raise ValueError('Invalid finite XYZ rows')
    centre = mean(vertices)
    edges, oriented_edges, face_reports, volume = Counter(), Counter(), [], 0.0
    for face in faces:
        if len(face) < 3 or len(set(face)) != len(face) or any(type(i) is not int or not 0 <= i < len(vertices) for i in face):
            raise ValueError('Invalid face indices')
        points = [vertices[i] for i in face]
        normal = face_normal(points)
        distances = [dot(normal, sub(point, points[0])) for point in points]
        if max(abs(value) for value in distances) > epsilon:
            raise ValueError('Nonplanar face')
        if dot(normal, sub(mean(points), centre)) <= epsilon:
            raise ValueError('Inward face')
        if any(dot(normal, sub(point, points[0])) > epsilon for point in vertices):
            raise ValueError('Nonconvex solid')
        for a, b in zip(face, face[1:] + face[:1]):
            edges[tuple(sorted((a, b)))] += 1
            oriented_edges[(a, b)] += 1
        for i in range(1, len(points) - 1):
            area_normal = cross(sub(points[i], points[0]), sub(points[i + 1], points[0]))
            if length(area_normal) <= epsilon or dot(area_normal, normal) <= epsilon:
                raise ValueError('Nonconvex/degenerate face fan')
            volume += dot(points[0], cross(points[i], points[i + 1])) / 6
        face_reports.append({'indices': list(face), 'normal_author': normal,
                             'max_planarity_error': max(abs(value) for value in distances)})
    if any(count != 2 or oriented_edges[(a, b)] != 1 or oriented_edges[(b, a)] != 1
           for (a, b), count in edges.items()):
        raise ValueError('Open/nonmanifold or incorrectly oriented edges')
    if len(vertices) - len(edges) + len(faces) != 2 or volume <= epsilon:
        raise ValueError('Not a positive genus-zero closed solid')
    result = {'vertices': len(vertices), 'edges': len(edges), 'polygons': len(faces),
              'quads': sum(len(f) == 4 for f in faces), 'ngons': sum(len(f) > 4 for f in faces),
              'triangle_equivalents': sum(len(f) - 2 for f in faces),
              'actual_backend_triangles': 'UNRUN', 'signed_volume_model_units_cubed': volume,
              'closed_oriented_convex': True, 'faces': face_reports}
    if pivot is not None:
        reserves = [-dot(item['normal_author'], sub(pivot, vertices[item['indices'][0]])) for item in face_reports]
        result['static_owner_pivot_reserve'] = {'point_author': pivot, 'minimum': min(reserves),
                                              'inside': min(reserves) > 0,
                                              'scope': 'This one owner solid at rest only; no parent/child or moving-joint pass'}
    return result


def fixtures():
    document = source()
    vertices, faces = document['vertices_author_xyz'], document['faces']
    result = audit(vertices, faces, OWNER['origin'])
    assert result['static_owner_pivot_reserve']['inside'] and result['triangle_equivalents'] == 28
    negatives = []
    for label, v, f in [
        ('open_cap', vertices, faces[1:]),
        ('reversed_cap', vertices, [faces[0][::-1]] + faces[1:]),
        ('invalid_index', vertices, [[99] + faces[0][1:]] + faces[1:]),
        ('duplicate_index', vertices, [[0, 0] + faces[0][2:]] + faces[1:]),
        ('nonplanar', [[v[0] + (0.05 if i == 8 else 0), v[1], v[2]] for i, v in enumerate(vertices)], faces),
        ('nonfinite', [[float('nan'), v[1], v[2]] if i == 0 else v for i, v in enumerate(vertices)], faces),
    ]:
        try:
            audit(v, f)
        except ValueError as error:
            negatives.append({'case': label, 'rejected': True, 'reason': str(error)})
        else:
            raise AssertionError('Unsupported fixture accepted: ' + label)
    outside = audit(vertices, faces, [0, 40, -2.5])
    assert not outside['static_owner_pivot_reserve']['inside']
    return {'positive_candidate_math': result, 'negative_fixtures': negatives,
            'outside_pivot_reported_not_inside': True,
            'scope': 'Pure source topology only, not a Blender/GLB/style/rig test'}
