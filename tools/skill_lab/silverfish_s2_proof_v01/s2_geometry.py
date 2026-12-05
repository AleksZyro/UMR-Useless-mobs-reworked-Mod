"""One fixed S2 hexagonal closed mass; pure source maths, not a game codec."""
from geometry import audit, face_normal, dot, sub, mean

OWNER = {'name': 'segment_2', 'uuid': '2ca8fe7b-0387-5e94-95c2-bcdff432b7fc',
         'origin': [0.0, 4.4, -0.3999999999999998], 'rotation': [0, 0, 0],
         'parent_name': 'segment_1', 'parent_uuid': 'b1cd2869-3551-5d35-9dc5-013ad2c408fd'}
REPLACE = ('7c4dca54-3c37-5089-9096-571357906b78', 'eb1c801d-163f-5388-8a9f-afa9d9fb9dff',
           'afc0bdcf-3ee2-5e1b-97b8-27d9380b7a8c', '577afe4d-45c6-5916-9604-d354d04ff4f8')
S3_CORE = 'ba02e300-e4ba-50d9-a3e1-eda4c2c0bbee'
S3_PIVOT = [0.0, 4.4, 3.85]
RESERVE = 0.1
PARAMETERS = {'front_z': -0.8, 'rear_z': 4.35, 'rear_scale': 0.9, 'rear_y_shift': -0.65,
              'scale_centre_xy': [0.0, 5.5],
              'front_section_xy_clockwise': [[-1.6, 8.9], [1.6, 8.9], [4.3, 4.7],
                                            [3.5, 2.3], [-3.5, 2.3], [-4.3, 4.7]],
              'units': 'Author model units, +Y up/-Z front',
              'uncertainty': 'Own fixed longitudinal/cross-section hypothesis from actual m3 and two generated uncalibrated references; not recovered depth',
              'reason': 'S2 has a broad roof, one long shoulder/flank slope and a whole belly; six points differ from S1 eight-point shoulder. Front overlaps S1 internally, rear descends toward unchanged S3. Distinct second mass retained, no global extrusion.',
              'limits': 'Small exposed height/end transition remains for actual matched-camera review; no form/UV/rig/quality approval'}

def source():
    front = [[x, y, PARAMETERS['front_z']] for x, y in PARAMETERS['front_section_xy_clockwise']]
    cx, cy = PARAMETERS['scale_centre_xy']
    scale = PARAMETERS['rear_scale']
    rear = [[cx + (x-cx)*scale, cy+(y-cy)*scale+PARAMETERS['rear_y_shift'], PARAMETERS['rear_z']]
            for x, y in PARAMETERS['front_section_xy_clockwise']]
    n = len(front)
    faces = [list(range(n)), list(range(2*n-1, n-1, -1))]
    for i in range(n):
        j = (i+1) % n
        faces.append([j, i, i+n, j+n])
    return {'schema': 'umr.fixed-s2.source-study.v1', 'owner': OWNER, 'parameters': PARAMETERS,
            'vertices_author_xyz': front+rear, 'faces': faces,
            'source_budget': {'vertices': 12, 'quads': 6, 'hexagonal_caps': 2, 'triangle_equivalents': 20},
            'actual_native_triangles': 'UNRUN; never substitute a guessed fan', 'UV_skin_game_codec': 'Absent/unproven'}

def point_reserve(vertices, faces, point, volume, evidence):
    values = []
    for index, face in enumerate(faces):
        normal = face_normal([vertices[i] for i in face])
        assert dot(normal, sub(mean([vertices[i] for i in face]), mean(vertices))) > 0
        values.append({'face': index, 'reserve': -dot(normal, sub(point, vertices[face[0]]))})
    minimum = min(item['reserve'] for item in values)
    return {'volume': volume, 'point_author': point, 'minimum': minimum, 'required': RESERVE,
            'passed_static_point_only': minimum >= RESERVE, 'evidence': evidence, 'faces': values}

def static_joints(whole, new_record=None):
    document = source()
    new_record = new_record or {'xyz': document['vertices_author_xyz'], 'faces': document['faces']}
    s1, s3 = whole['s1_closed_profile_proof'], whole['context_'+S3_CORE]
    rows = [point_reserve(s1['xyz'], s1['triangles'], OWNER['origin'], 'actual_S1_parent', 'Existing m3 actual native vertices/loop triangles'),
            point_reserve(new_record['xyz'], new_record.get('triangles', new_record['faces']), OWNER['origin'], 'new_S2_child', 'Actual native when triangles present, otherwise source maths UNRUN backend'),
            point_reserve(new_record['xyz'], new_record.get('triangles', new_record['faces']), S3_PIVOT, 'new_S2_parent', 'Actual native when triangles present, otherwise source maths UNRUN backend'),
            point_reserve(s3['xyz'], s3['triangles'], S3_PIVOT, 'actual_S3_core_child', 'Existing m3 actual native vertices/loop triangles')]
    assert all(row['passed_static_point_only'] for row in rows), rows
    return {'witnesses': rows, 'scope': 'Both sides of S1/S2 and S2/S3 at rest; finite point reserve only. No gap/collision/extreme motion/skin/controller/whole-body rig pass'}

def maths(whole):
    document = source()
    positive = audit(document['vertices_author_xyz'], document['faces'], OWNER['origin'])
    assert positive['closed_oriented_convex'] and positive['triangle_equivalents'] == 20
    negatives = []
    for name, faces in [('missing_cap', document['faces'][1:]),
                        ('reversed_cap', [document['faces'][0][::-1]] + document['faces'][1:])]:
        try:
            audit(document['vertices_author_xyz'], faces, OWNER['origin'])
        except ValueError as error:
            negatives.append({'case': name, 'rejected': True, 'reason': str(error)})
        else:
            raise AssertionError(name)
    return {'source_topology': positive, 'source_static_joints': static_joints(whole),
            'negative_source_cases': negatives, 'native_backend': 'UNRUN', 'quality': 'Pending actual images'}
