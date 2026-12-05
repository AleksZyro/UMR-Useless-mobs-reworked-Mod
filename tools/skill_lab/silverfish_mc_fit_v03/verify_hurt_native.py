"""Actual saved/reopened rigid-owner evaluation, not a Minecraft controller test."""
import importlib.util
import math
from pathlib import Path
import sys

sys.dont_write_bytecode = True
spec = importlib.util.spec_from_file_location('hurt_repair_source', Path(__file__).with_name('repair_hurt.py'))
repair = importlib.util.module_from_spec(spec)
spec.loader.exec_module(repair)
BASE, OUT, ROOT = repair.BASE, repair.OUT, repair.ROOT
load, sha, save, probe, motion = repair.load, repair.sha, repair.save, repair.probe, repair.motion
author, native = motion.author, motion.native


def main():
    import bpy
    from mathutils import Matrix, Vector
    from bpy_extras.anim_utils import action_get_channelbag_for_slot
    binding = load(OUT/'evidence/input-binding.json')
    for row in binding['sources']+binding['runtime_guard']:
        assert sha(row['path']) == row['sha256'], row['path']
    repair.check_inputs()
    folder = OUT/'motion-v2'
    assert not folder.exists()
    folder.mkdir()
    bpy.ops.wm.read_factory_settings(use_empty=True)
    fixture = probe.actual_fixture()
    save(folder/'fixture.json', fixture)
    doc = load(OUT/'model/silverfish-fit-hurt.bbmodel')
    assert doc == repair.repair(load(repair.SOURCE))[0]
    skeleton, clips = motion.bones(doc), probe.clip_source(doc)
    static = next(r for r in load(BASE/'evidence/render-report.json')['native_saved'] if r['variant'] == 'fit')
    assert sha(static['path']) == static['sha256']
    bpy.ops.wm.open_mainfile(filepath=static['path'])
    scene = bpy.context.scene
    objects = {p['uuid']: bpy.data.objects['part_'+p['uuid']] for p in doc['elements']}
    ownership = {p['uuid']: p['rig_bone'] for p in doc['elements']}
    raw = {uid: [author(o.matrix_world@v.co) for v in o.data.vertices] for uid, o in objects.items()}

    def surface_snapshot():
        return {uid: {'vertices': [list(v.co) for v in o.data.vertices],
            'faces': [list(p.vertices) for p in o.data.polygons],
            'uv': [[list(item.uv) for item in layer.data] for layer in o.data.uv_layers],
            'materials': [m.name if m else None for m in o.data.materials]} for uid, o in objects.items()}

    surface = surface_snapshot()
    assert len(objects) == 69 and sum(len(o.data.polygons) for o in objects.values()) == 414
    owners = probe.make_owners(skeleton)
    for uid, obj in objects.items():
        old_world = obj.matrix_world.copy()
        obj.parent = owners[ownership[uid]]
        obj.matrix_parent_inverse = Matrix.Identity(4)
        obj.matrix_basis = Matrix.Translation(Vector(native([-v for v in skeleton[ownership[uid]]['origin']])))@old_world
    probe.install_clips(owners, clips)
    scene.render.fps = probe.FPS
    for name, clip in clips.items():
        scene.timeline_markers.new(name, frame=clip['start_frame'])
    scene.use_preview_range = True
    scene.frame_preview_start = clips['hurt']['start_frame']
    scene.frame_preview_end = math.ceil(clips['hurt']['start_frame']+clips['hurt']['duration']*probe.FPS)
    feet = {p['name']: p['uuid'] for p in doc['elements'] if p['name'].startswith('foot_')}
    soles = {name: [i for i, p in enumerate(raw[uid]) if abs(p[1]-min(v[1] for v in raw[uid]))<1e-5] for name, uid in feet.items()}
    # The editor exports face-split cuboids: 24 entries, three per corner.
    # Validate four distinct bottom corners, not four vertex-buffer entries.
    assert len(feet) == 6
    assert all(len(ids) == 12 and len({tuple(raw[feet[n]][i]) for i in ids}) == 4
               for n, ids in soles.items())
    joints = load(BASE/'evidence/construction.json')['joint_witnesses']
    max_error = 0.

    def sample(name, t, full=False):
        nonlocal max_error
        clip = clips[name] if name else {'start_frame': 0, 'tracks': {}}
        probe.frame(scene, clip, t)
        bpy.context.view_layer.update()
        transforms = probe.source_matrices(skeleton, clip['tracks'], t)
        actual = {uid: [author(o.matrix_world@v.co) for v in o.data.vertices] for uid, o in objects.items()}
        error = max(abs(a-b) for uid, points in actual.items() for p, q in zip(points, raw[uid])
                    for a, b in zip(p, probe.oracle.point(transforms[ownership[uid]], q)))
        max_error = max(max_error, error)
        assert error < probe.EPS, (name, t, error)
        sides = []
        for joint in joints:
            point = Vector(author(owners[joint['connection']].matrix_world.translation))
            for side in joint['sides']:
                distances = []
                for face in objects[side['part']].data.polygons:
                    a, b, c = [Vector(actual[side['part']][i]) for i in list(face.vertices)[:3]]
                    normal = (b-a).cross(c-a).normalized()
                    distances.append(-normal.dot(point-a))
                sides.append({'connection': joint['connection'], 'owner': side['owner'], 'reserve': min(distances)})
        row = {'clip': name, 'seconds': t, 'minimum_model_y': min(p[1] for pts in actual.values() for p in pts),
            'joint_sides': sides, 'feet': {n: {'minimum_y': min(p[1] for p in actual[uid]),
                'centre': [sum(p[i] for p in actual[uid])/len(actual[uid]) for i in range(3)],
                'sole_y_range': max(actual[uid][i][1] for i in soles[n])-min(actual[uid][i][1] for i in soles[n])}
                for n, uid in feet.items()}}
        if full:
            row['actual_XYZ'] = actual
        return row

    def actions():
        return {n: {'parent': o.parent.name if o.parent else None, 'location': list(o.location), 'mode': o.rotation_mode,
            'curves': [{'axis': c.array_index, 'keys': [[*k.co, k.interpolation] for k in c.keyframe_points]}
                for c in action_get_channelbag_for_slot(o.animation_data.action, o.animation_data.action_slot).fcurves]}
            for n, o in owners.items()}

    rest = sample(None, 0, True)
    before_actions = actions()
    before_pose = sample('hurt', .1, True)
    native_path = folder/'fit-hurt-rig.blend'
    bpy.ops.wm.save_as_mainfile(filepath=str(native_path), check_existing=False)
    bpy.ops.wm.open_mainfile(filepath=str(native_path))
    scene = bpy.context.scene
    objects = {uid: bpy.data.objects['part_'+uid] for uid in objects}
    owners = {n: bpy.data.objects['owner_'+n] for n in skeleton}
    assert actions() == before_actions
    assert surface_snapshot() == surface
    assert sample('hurt', .1, True) == before_pose
    dense = {'hurt': [sample('hurt', i*.001) for i in range(401)],
             'walk': [sample('walk', i*.005) for i in range(201)]}
    summary = {}
    for name, rows in dense.items():
        summary[name] = {'samples': len(rows), 'minimum_model_y': min(r['minimum_model_y'] for r in rows),
            'minimum_foot_y': min(f['minimum_y'] for r in rows for f in r['feet'].values()),
            'minimum_joint_side_reserve': min(j['reserve'] for r in rows for j in r['joint_sides']),
            'max_sole_y_range': max(f['sole_y_range'] for r in rows for f in r['feet'].values()),
            'max_horizontal_foot_travel_from_rest': max(math.hypot(f['centre'][0]-rest['feet'][n]['centre'][0],
                f['centre'][2]-rest['feet'][n]['centre'][2]) for r in rows for n, f in r['feet'].items())}
    previous = load(BASE/'motion/fit-report.json')
    walk_error = max(abs(a-b) for old, new in zip(previous['dense']['walk'], dense['walk'])
                     for n in feet for a, b in zip(old['feet'][n]['centre'], new['feet'][n]['centre']))
    assert walk_error < probe.EPS
    resets = []
    for name, clip in clips.items():
        scene.frame_set(round(clip['start_frame']+clip['duration']*probe.FPS+1))
        bpy.context.view_layer.update()
        err = max(abs(a-b) for uid, o in objects.items() for v, p in zip(o.data.vertices, raw[uid])
                  for a, b in zip(author(o.matrix_world@v.co), p))
        assert err < probe.EPS
        resets.append({'clip': name, 'maximum_XYZ_error': err})
    death = sample('death', 1)
    camera = previous['captures'][0]['camera']
    captures = []
    for label, t in [('rest', 0), ('peak', .1), ('recoil', .2), ('recovery', .3), ('end', .4)]:
        row = sample('hurt', t)
        scene.camera.location = camera['camera_location']
        scene.camera.rotation_euler = camera['camera_rotation']
        scene.camera.data.ortho_scale = camera['ortho_scale']
        scene.render.resolution_x = scene.render.resolution_y = 768
        scene.view_layers[0].material_override = None
        path = folder/f'hurt-{label}.png'
        scene.render.filepath = str(path)
        bpy.ops.render.render(write_still=True)
        captures.append({'path': str(path), 'sha256': sha(path), 'seconds': t, 'camera': camera, 'sample': row})
    for row in binding['sources']+binding['runtime_guard']:
        assert sha(row['path']) == row['sha256']
    modules = sorted({Path(m.__file__).resolve() for m in sys.modules.values() if getattr(m, '__file__', None)
        and Path(m.__file__).is_file() and Path(m.__file__).resolve().is_relative_to(ROOT)})
    passed = all(s['minimum_model_y'] >= -probe.EPS and s['minimum_foot_y'] >= -probe.EPS
                 and s['minimum_joint_side_reserve'] > 0 for s in summary.values())
    save(folder/'report.json', {'script_sha256': sha(__file__), 'source_sha256': sha(OUT/'model/silverfish-fit-hurt.bbmodel'),
        'native_path': str(native_path), 'native_sha256': sha(native_path), 'fixture': fixture, 'summary': summary,
        'previous_hurt': previous['summary']['hurt'], 'dense': dense, 'rest': rest, 'death_end': death,
        'captures': captures, 'resets': resets, 'actions_save_reload_exact': True, 'surface_save_reload_exact': True,
        'actual_source_XYZ_max_error': max_error, 'unchanged_walk_foot_max_error': walk_error,
        'actual_loaded_modules': [{'path': str(p), 'sha256': sha(p)} for p in modules],
        'runtime_guard_count': len(binding['runtime_guard']), 'finite_floor_joint_check_passed': passed,
        'limits': '401 Hurt and 201 Walk finite native FK samples after reload, not continuous collision, world foot locking, client/controller/export compatibility, FPS or aesthetic approval'})
    print('HURT_NATIVE_DONE', repair.json.dumps(summary), 'floor_joint_passed', passed, flush=True)
    assert passed


if __name__ == '__main__':
    main()
