"""Rebind only four hip/tibia hurt pairs to new rest pivots; preserve root curve."""
import copy
import math
from pathlib import Path
import sys
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import probe_v2 as adapter
v1 = adapter.v1
v1.OUTPUT = v1.TARGET/'m3'
PREVIOUS_REPORT_SHA = 'a81799fc86817e7828f66e308b0dff36a699770018ea00ff223362f3b02a4210'


def solve_angles(hip, knee, root_z, previous_hip_z):
    """Keep knee Y at rest and lower leg/sole world orientation horizontal.

    Root rotation is around author origin. This does not constrain horizontal
    foot translation and is not world-space foot locking.
    """
    p = math.radians(root_z)
    h_y = math.sin(p)*hip[0]+math.cos(p)*hip[1]
    dx, dy = knee[0]-hip[0], knee[1]-hip[1]
    radius = math.hypot(dx, dy)
    ratio = (knee[1]-h_y)/radius
    if not -1 <= ratio <= 1:
        raise ValueError('Unreachable knee height: do not clamp an invalid solution')
    initial = math.atan2(dy, dx)
    principal = math.asin(ratio)
    options = [(v-initial+math.pi)%(2*math.pi)-math.pi for v in (principal, math.pi-principal)]
    old_alpha = math.radians(root_z+previous_hip_z)
    alpha = min(options, key=lambda a: abs(a-old_alpha))
    return math.degrees(alpha)-root_z, -math.degrees(alpha)


def rebind(clips, bones, rows):
    result = copy.deepcopy(clips)
    old, new = clips['hurt']['tracks'], result['hurt']['tracks']
    assert bones['root']['origin']==[0, 0, 0] and bones['root']['parent_name'] is None
    assert all(abs(v)<1e-12 for _, a in old['root'] for v in a[:2])
    changed = set()
    for row in rows:
        name, tibia = row['name'], row['name'].replace('leg_', 'tibia_')
        assert all(abs(v)<1e-12 for track in (old[name], old[tibia]) for _, a in track for v in a[:2])
        new[name], new[tibia] = [], []
        for i in range(81):
            seconds = i*.005
            root = v1.oracle.sample(old['root'], seconds)[2]
            previous_hip = v1.oracle.sample(old[name], seconds)[2]
            hip_angle, tibia_angle = solve_angles(row['hip'], row['knee'], root, previous_hip)
            if i in (0, 80):
                assert abs(hip_angle)+abs(tibia_angle)<1e-10
                hip_angle = tibia_angle = 0.
            new[name].append([seconds, [0., 0., hip_angle]])
            new[tibia].append([seconds, [0., 0., tibia_angle]])
        changed.update((name, tibia))
    assert len(changed)==8
    assert all(result[name]==clips[name] for name in clips if name!='hurt')
    assert all(new[name]==track for name, track in old.items() if name not in changed)
    return result


def main():
    before = v1.check()
    assert v1.prior.sha(v1.__file__)==adapter.V1_SHA
    old_path = v1.TARGET/'m2/hipfit-report.json'
    assert v1.prior.sha(old_path)==PREVIOUS_REPORT_SHA
    assert not v1.OUTPUT.exists()
    doc = v1.prior.load(v1.hip.DOCUMENT)
    bones = v1.hip.groups(doc)
    rows = v1.prior.load(v1.hip.TARGET/'source.json')['rows']
    for row in rows:
        bones[row['name']]['origin'] = row['hip']
    old_clips = v1.clip_source(doc)
    clips = rebind(old_clips, bones, rows)
    native = v1.prior.load(v1.hip.OUTPUT/'native.json')['actual_mesh_readbacks']
    previous = v1.prior.load(v1.hip.OUTPUT/'report.json')
    ownership = adapter.ownership_for(doc, rows, native)
    cameras = {r['view']: r['fixed_camera'] for r in previous['captures']}
    fixture_path = v1.TARGET/'m/fixture.json'
    assert v1.prior.sha(fixture_path)==adapter.FIXTURE_SHA
    fixture = v1.prior.load(fixture_path)
    v1.OUTPUT.mkdir(exist_ok=False)
    v1.save(v1.TARGET/'rebound-clips-v3.json', {'clips': clips, 'bones': bones,
        'original_document_sha256': v1.prior.sha(v1.hip.DOCUMENT), 'changed_tracks': [r['name'] for r in rows]+[r['name'].replace('leg_', 'tibia_') for r in rows],
        'constraint': 'Unchanged root roll; knee Y and sole world orientation restored, horizontal foot placement unconstrained. Not a game animation codec.'})
    v1.save(v1.TARGET/'binding-v3.json', {'before': before, 'helper_sha256': v1.prior.sha(__file__),
        'native_evaluator_sha256': adapter.V1_SHA, 'adapter_sha256': v1.prior.sha(adapter.__file__),
        'previous_actual_report_sha256': PREVIOUS_REPORT_SHA, 'clips_sha256': v1.prior.sha(v1.TARGET/'rebound-clips-v3.json')})
    report = v1.analyse('rebound', v1.hip.OUTPUT/'whole-context.blend', bones, native,
        [n for n, vis in previous['saved_visibility'].items() if not vis[0]], ownership, clips, cameras, rows, fixture)
    import bpy
    scene = bpy.context.scene
    active = [bpy.data.objects[n] for n, vis in previous['saved_visibility'].items() if not vis[0]]
    feet = {p['name']: bpy.data.objects['context_'+p['uuid']] for p in doc['elements'] if p['name'].startswith('foot_')}
    sole_indices = {name: [i for i, p in enumerate(native[obj.name]['xyz']) if abs(p[1]-min(v[1] for v in native[obj.name]['xyz']))<1e-5] for name, obj in feet.items()}
    dense = []
    for i in range(401):
        seconds = i*.001
        v1.frame(scene, clips['hurt'], seconds)
        bpy.context.view_layer.update()
        xyz = {name: [v1.prior.blender_to_author(obj.matrix_world@v.co) for v in obj.data.vertices] for name, obj in feet.items()}
        dense.append({'seconds': seconds,
            'whole_model_minimum_y': min((obj.matrix_world@v.co).z for obj in active for v in obj.data.vertices),
            'feet': {name: {'minimum_y': min(p[1] for p in points), 'centre': v1.geom.mean(points),
                'sole_y_range': max(points[i][1] for i in sole_indices[name])-min(points[i][1] for i in sole_indices[name])} for name, points in xyz.items()}})
    stats = {'samples': len(dense), 'minimum_foot_y': min(f['minimum_y'] for s in dense for f in s['feet'].values()),
        'minimum_whole_y': min(s['whole_model_minimum_y'] for s in dense),
        'max_sole_y_range': max(f['sole_y_range'] for s in dense for f in s['feet'].values()),
        'max_horizontal_foot_travel_from_rest': max(math.hypot(f['centre'][0]-dense[0]['feet'][n]['centre'][0], f['centre'][2]-dense[0]['feet'][n]['centre'][2]) for s in dense for n, f in s['feet'].items())}
    assert stats['minimum_foot_y']>=-v1.EPS and stats['minimum_whole_y']>=-v1.EPS
    assert all(not item['failed_joint_sides'] for item in report['summary'].values())
    after = v1.check()
    v1.save(v1.OUTPUT/'dense-hurt.json', {'before': before, 'after': after, 'source_clips_sha256': v1.prior.sha(v1.TARGET/'rebound-clips-v3.json'),
        'native_report_sha256': v1.prior.sha(v1.OUTPUT/'rebound-report.json'), 'samples': dense, 'summary': stats,
        'scope': 'Actual native1ms samples after save/reload; not continuous contact or horizontal foot locking; no client/controller or whole-rig approval'})
    print('HURT_REBOUND_DONE', v1.json.dumps(stats))


if __name__=='__main__':
    main()
