"""Actual Blender rigid-owner animation: unchanged source curves, two hip layouts."""
import importlib.util
import json
import math
from pathlib import Path
import sys

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT/'tools/skill_lab/silverfish_hip_fit_v01'))
import study as hip
prior, ctx, geom, previous = hip.prior, hip.ctx, hip.geom, hip.previous
TARGET = ROOT/'Modelle/Exports/umr-studio/corrupted-silverfish/rig-probe-v01-20261013'
OUTPUT = TARGET/'m'
ORACLE = prior.V26.parent/'icefire-v01-20261011/evidence/geckolib-parity-v01.py'
spec = importlib.util.spec_from_file_location('hip_motion_oracle', ORACLE)
oracle = importlib.util.module_from_spec(spec)
spec.loader.exec_module(oracle)
FPS, EPS = 120, .00004
PINS = {
    ORACLE: 'ce6f113241e03e098b0919e60443840b7156ce6e39c9899a5a9db0ae70018d36',
    hip.TARGET/'source.json': '3c271c5c402c5859d0948f263675f36a927d828e8b22d9abb45e97cd61a30e30',
    hip.OUTPUT/'native.json': '151a9a6c305bc648bdbd2f0a1331d85ed5512440d18c39e6e44bb6a5d8af500d',
    hip.OUTPUT/'report.json': '4c350ad14cec82f755ba4e15529b32b880f8bba5f97a9c857d9a26ac72b808e4',
    hip.OUTPUT/'whole-context.blend': 'e84453e5b0b22035d6896febdb59982833f9ae5f2651d79b4fa25b58b0d56aaf',
    Path(hip.__file__): 'a3d0337897e0968f948cde02cf11088c51930dd04798a2947ace99324b9964cd',
    Path('C:/Program Files/Blender Foundation/Blender 5.2/5.2/scripts/modules/bpy_extras/anim_utils.py'):
        'ec7b23c5ab0c4d0b5e58cd02909c1a533e0ffdbda679dfeeaf3871f7b27a1995',
}


def save(path, value):
    path = Path(path).absolute()
    assert path.resolve() == path and path.is_relative_to(TARGET) and len(str(path)) < 260
    with path.open('x', encoding='utf8') as handle:
        json.dump(value, handle, ensure_ascii=False, indent=2)


def check():
    for path, digest in PINS.items():
        assert prior.sha(path) == digest, str(path)
    return hip.guards()


def clip_source(doc):
    clips = {}
    for index, animation in enumerate(doc['animations']):
        name = animation['name'].rsplit('.', 1)[1]
        tracks = {}
        for track in animation['animators'].values():
            assert track['type'] == 'bone'
            points = []
            for key in track['keyframes']:
                assert key['channel'] == 'rotation' and key['interpolation'] == 'linear'
                assert key.get('easing', 'linear') == 'linear' and len(key['data_points']) == 1
                value = [float(key['data_points'][0][a]) for a in 'xyz']
                assert all(math.isfinite(v) for v in value)
                points.append([key['time'], value])
            tracks[track['name']] = sorted(points)
        clips[name] = {'start_frame': 1+index*240, 'duration': animation['length'],
                       'loop': animation['loop'], 'tracks': tracks}
    assert set(clips) == {'idle', 'walk', 'attack', 'hurt', 'death'}
    return clips


def source_matrices(bones, tracks, seconds):
    world = {}
    for name, bone in bones.items():
        pose = oracle.sample(tracks[name], seconds) if name in tracks else [0, 0, 0]
        local = oracle.pivot_matrix(bone['origin'], pose)
        world[name] = oracle.multiply(world[bone['parent_name']], local) if bone['parent_name'] else local
    return world


def native_euler(degrees):
    x, y, z = (math.radians(v) for v in degrees)
    return [x, -z, y]


def make_owners(bones):
    import bpy
    from mathutils import Matrix
    result = {}
    for name, bone in bones.items():
        obj = bpy.data.objects.new('owner_'+name, None)
        bpy.context.scene.collection.objects.link(obj)
        parent = bone['parent_name']
        obj.parent = result[parent] if parent else None
        obj.matrix_parent_inverse = Matrix.Identity(4)
        offset = prior.sub(bone['origin'], bones[parent]['origin']) if parent else bone['origin']
        obj.location = prior.author_to_blender(offset)
        obj.rotation_mode = 'XZY'
        obj.rotation_euler = (0, 0, 0)
        obj['source_uuid'], obj['author_pivot'] = bone['uuid'], bone['origin']
        obj['rig_scope'] = 'Actual native rigid-owner hierarchy, not armature/game codec'
        result[name] = obj
    bpy.context.view_layer.update()
    return result


def linear_keys(obj):
    from bpy_extras.anim_utils import action_get_channelbag_for_slot
    action = obj.animation_data.action
    bag = action_get_channelbag_for_slot(action, obj.animation_data.action_slot)
    assert bag is not None and len(bag.fcurves) == 3
    for curve in bag.fcurves:
        assert curve.data_path == 'rotation_euler'
        for point in curve.keyframe_points:
            point.interpolation = 'LINEAR'
    action.name = obj.name+'_source_clips'


def install_clips(owners, clips):
    for name, obj in owners.items():
        for clip in clips.values():
            start, duration = clip['start_frame'], clip['duration']
            points = clip['tracks'].get(name, [[0, [0, 0, 0]], [duration, [0, 0, 0]]])
            obj.rotation_euler = (0, 0, 0)
            assert obj.keyframe_insert(data_path='rotation_euler', frame=start-1)
            for seconds, value in points:
                obj.rotation_euler = native_euler(value)
                assert obj.keyframe_insert(data_path='rotation_euler', frame=start+seconds*FPS)
            obj.rotation_euler = (0, 0, 0)
            assert obj.keyframe_insert(data_path='rotation_euler', frame=start+duration*FPS+1)
        linear_keys(obj)


def frame(scene, clip, seconds):
    value = clip['start_frame']+seconds*FPS
    integer = math.floor(value)
    scene.frame_set(integer, subframe=value-integer)


def actual_fixture():
    import bpy
    from mathutils import Matrix, Vector
    bones = {'probe_parent': {'origin': [2., 3., 4.], 'parent_name': None, 'uuid': 'fixture_parent'},
             'probe_child': {'origin': [-1., 5., 6.], 'parent_name': 'probe_parent', 'uuid': 'fixture_child'}}
    owners = make_owners(bones)
    points = {'probe_parent': [[0, [0, 0, 0]], [1, [17, -29, 41]]],
              'probe_child': [[0, [-5, 13, 7]], [1, [37, 11, -19]]]}
    clip = {'start_frame': 1, 'duration': 1, 'tracks': points}
    install_clips(owners, {'probe': clip})
    mesh = bpy.data.meshes.new('asymmetric_fixture')
    xyz = [[3.1, 7.2, -2.4], [-4., 1., 8.], [0., 2., 3.]]
    mesh.from_pydata([prior.author_to_blender(prior.sub(p, bones['probe_child']['origin'])) for p in xyz], [], [[0, 1, 2]])
    obj = bpy.data.objects.new(mesh.name, mesh)
    bpy.context.scene.collection.objects.link(obj)
    obj.parent = owners['probe_child']
    obj.matrix_parent_inverse, obj.matrix_basis = Matrix.Identity(4), Matrix.Identity(4)
    errors = []
    for seconds in (0, .125, .5, 1):
        frame(bpy.context.scene, clip, seconds)
        bpy.context.view_layer.update()
        expected = source_matrices(bones, points, seconds)['probe_child']
        for vertex, raw in zip(mesh.vertices, xyz):
            errors.append(prior.length(prior.sub(prior.blender_to_author(obj.matrix_world@vertex.co), oracle.point(expected, raw))))
    assert max(errors) < EPS
    frame(bpy.context.scene, clip, .5)
    owners['probe_child'].rotation_mode = 'XYZ'
    bpy.context.view_layer.update()
    wrong = prior.length(prior.sub(prior.blender_to_author(obj.matrix_world@mesh.vertices[0].co),
             oracle.point(source_matrices(bones, points, .5)['probe_child'], xyz[0])))
    assert wrong > .01
    return {'actual_keyed_parent_child_asymmetric_fixture_max_xyz_error': max(errors),
            'wrong_rotation_order_detected_error': wrong, 'absolute_xyz_tolerance': EPS,
            'scope': 'Actual Blender keyframes/hierarchy against independent source math; not live-game calibration'}


def analyse(label, scene_path, bones, mesh_records, active_names, ownership, clips, cameras, rows, fixture):
    import bpy
    from mathutils import Matrix, Vector
    from bpy_extras.anim_utils import action_get_channelbag_for_slot
    from bpy_extras.object_utils import world_to_camera_view
    bpy.ops.wm.open_mainfile(filepath=str(scene_path))
    scene = bpy.context.scene
    objects = {name: bpy.data.objects[name] for name in mesh_records}
    for obj in objects.values():
        obj.hide_viewport = False
    bpy.context.view_layer.update()
    ctx.ensure_equal('loaded_native_'+label, {n: previous.mesh_state(o) for n, o in objects.items()}, mesh_records)
    assert {n for n, o in objects.items() if not o.hide_render} == set(active_names)
    original_local = {n: previous.mesh_state(o, True) for n, o in objects.items()}
    original_world = {n: o.matrix_world.copy() for n, o in objects.items()}
    owners = make_owners(bones)
    for name, obj in objects.items():
        owner = ownership[name]
        obj.parent = owners[owner]
        obj.matrix_parent_inverse = Matrix.Identity(4)
        obj.matrix_basis = Matrix.Translation(Vector(prior.author_to_blender([-v for v in bones[owner]['origin']])))@original_world[name]
    install_clips(owners, clips)
    scene.render.fps = FPS
    scene.frame_start, scene.frame_end = 0, 1082
    for name, clip in clips.items():
        scene.timeline_markers.new(name, frame=clip['start_frame'])
    scene.use_preview_range = True
    scene.frame_preview_start = clips['walk']['start_frame']
    scene.frame_preview_end = round(clips['walk']['start_frame']+FPS)
    feet = {p['name']: 'context_'+p['uuid'] for p in prior.load(hip.DOCUMENT)['elements'] if p['name'].startswith('foot_')}
    assert len(feet) == 6 and len(owners) == 23
    active = {n: objects[n] for n in active_names}
    material = objects['s2_closed_profile_proof'].data.materials[0]
    studio = previous.studio(scene, material)
    local_bound = {n: previous.mesh_state(o, True) for n, o in objects.items()}
    ctx.ensure_equal('unchanged_mesh_local_'+label, local_bound, original_local)
    maximum_error = 0.0

    def sample(clip_name, seconds, full=False):
        nonlocal maximum_error
        clip = clips[clip_name] if clip_name else {'start_frame': 0, 'tracks': {}}
        frame(scene, clip, seconds)
        bpy.context.view_layer.update()
        expected = source_matrices(bones, clip['tracks'], seconds)
        actual = {}
        for name, obj in active.items():
            xyz = [prior.blender_to_author(obj.matrix_world@v.co) for v in obj.data.vertices]
            actual[name] = {'xyz': xyz, 'faces': mesh_records[name]['faces'], 'triangles': mesh_records[name]['triangles']}
            mat = expected[ownership[name]]
            error = max(prior.length(prior.sub(a, oracle.point(mat, b))) for a, b in zip(xyz, mesh_records[name]['xyz']))
            maximum_error = max(maximum_error, error)
            assert error < EPS, (label, clip_name, seconds, name, error)
        joint_rows = []
        for row in rows:
            hip_point = prior.blender_to_author(owners[row['name']].matrix_world.translation)
            knee_point = prior.blender_to_author(owners[row['name'].replace('leg_', 'tibia_')].matrix_world.translation)
            thigh = row['old_mesh'] if label=='baseline' else row['new_mesh']
            for key, volume, point in [('hip_parent', row['body_mesh'], hip_point), ('hip_child', thigh, hip_point),
                                       ('knee_parent', thigh, knee_point), ('knee_child', row['lower_mesh'], knee_point)]:
                witness = hip.reserve(actual[volume], point, row['name']+'/'+key)
                joint_rows.append({k: witness[k] for k in ('volume', 'point_author', 'minimum', 'required', 'passed_static_point_only')})
        foot_rows = {name: {'minimum_y': min(v[1] for v in actual[obj]['xyz']),
                            'centre': geom.mean(actual[obj]['xyz']), 'xyz': actual[obj]['xyz']}
                     for name, obj in feet.items()}
        result = {'clip': clip_name, 'seconds': seconds, 'frame': scene.frame_current+scene.frame_subframe,
                  'whole_model_minimum_y': min(v[1] for m in actual.values() for v in m['xyz']),
                  'feet': foot_rows, 'affected_joint_witnesses': joint_rows}
        if full:
            result['native_active_meshes'] = actual
        return result

    rest = sample(None, 0, True)
    dense = {name: [sample(name, i*.005) for i in range(round(clip['duration']/.005)+1)]
             for name, clip in clips.items() if name in ('walk', 'hurt')}
    named_times = [('rest', None, 0), ('idle-mid', 'idle', .75), ('walk-contact', 'walk', 0),
                   ('walk-lift', 'walk', .25), ('walk-other-lift', 'walk', .75),
                   ('attack-contact', 'attack', .3), ('hurt-peak', 'hurt', .1), ('death-end', 'death', 1)]
    named = {}
    captures = []
    for name, clip_name, seconds in named_times:
        named[name] = sample(clip_name, seconds, True)
        camera = cameras['perspective']
        scene.camera.location, scene.camera.rotation_euler, scene.camera.data.ortho_scale = camera['camera_location'], camera['camera_rotation'], camera['ortho_scale']
        bpy.context.view_layer.update()
        ctx.ensure_equal('unchanged_studio', previous.studio(scene, material), studio)
        projected = [world_to_camera_view(scene, scene.camera, o.matrix_world@v.co)
                     for o in active.values() for v in o.data.vertices]
        bounds = [[min(p[i] for p in projected), max(p[i] for p in projected)] for i in range(3)]
        in_frame = all(.015 <= p.x <= .985 and .015 <= p.y <= .985 and p.z > 0 for p in projected)
        path = OUTPUT/(label+'-'+name+'.png')
        scene.render.filepath = str(path)
        bpy.ops.render.render(write_still=True)
        captures.append({'label': label, 'pose': name, 'path': str(path), 'sha256': prior.sha(path),
                         'camera': camera, 'projected_bounds': bounds, 'all_vertices_in_frame': in_frame})
    resets = []
    for name, clip in clips.items():
        scene.frame_set(round(clip['start_frame']+clip['duration']*FPS+1))
        bpy.context.view_layer.update()
        residual = max(prior.length(prior.sub(prior.blender_to_author(obj.matrix_world@v.co), base))
                       for n, obj in active.items() for v, base in zip(obj.data.vertices, rest['native_active_meshes'][n]['xyz']))
        assert residual < EPS
        resets.append({'after_clip': name, 'actual_reset_max_xyz_error': residual})
    # All five clips are present in the actual saved native action data.
    actions = {}
    for name, obj in owners.items():
        bag = action_get_channelbag_for_slot(obj.animation_data.action, obj.animation_data.action_slot)
        actions[name] = {'action': obj.animation_data.action.name, 'parent': obj.parent.name if obj.parent else None,
                         'rotation_mode': obj.rotation_mode, 'curves': [
            {'axis': curve.array_index, 'keys': [[*key.co, key.interpolation] for key in curve.keyframe_points]} for curve in bag.fcurves]}
    saved_pose = sample('walk', .25, True)
    path = OUTPUT/(label+'-rig.blend')
    bpy.ops.wm.save_as_mainfile(filepath=str(path), check_existing=False)
    scene_sha = prior.sha(path)
    bpy.ops.wm.open_mainfile(filepath=str(path))
    scene = bpy.context.scene
    objects = {n: bpy.data.objects[n] for n in objects}
    active = {n: objects[n] for n in active_names}
    owners = {n: bpy.data.objects['owner_'+n] for n in bones}
    bpy.context.view_layer.update()
    for n, obj in owners.items():
        bag = action_get_channelbag_for_slot(obj.animation_data.action, obj.animation_data.action_slot)
        record = {'action': obj.animation_data.action.name, 'parent': obj.parent.name if obj.parent else None,
                  'rotation_mode': obj.rotation_mode, 'curves': [
            {'axis': curve.array_index, 'keys': [[*key.co, key.interpolation] for key in curve.keyframe_points]} for curve in bag.fcurves]}
        ctx.ensure_equal('saved_action_'+n, record, actions[n])
    reload_pose = sample('walk', .25, True)
    ctx.ensure_equal('saved_actual_pose', reload_pose, saved_pose)
    ctx.ensure_equal('saved_local_geometry', {n: previous.mesh_state(o, True) for n, o in objects.items()}, original_local)
    assert prior.sha(path) == scene_sha
    doc = prior.load(hip.DOCUMENT)
    crystals = ['context_'+p['uuid'] for p in doc['elements'] if p['material_role']=='crystal']
    assert len(crystals)==29 and all(n in active and not active[n].hide_render for n in crystals)
    summary = {name: {'samples': len(samples), 'minimum_model_y': min(s['whole_model_minimum_y'] for s in samples),
        'minimum_foot_y': min(f['minimum_y'] for s in samples for f in s['feet'].values()),
        'failed_joint_sides': sorted({w['volume'] for s in samples for w in s['affected_joint_witnesses'] if not w['passed_static_point_only']}),
        'floor_pass_at_samples': all(f['minimum_y'] >= -EPS for s in samples for f in s['feet'].values())}
        for name, samples in dense.items()}
    report = {'variant': label, 'source_scene_sha256': prior.sha(scene_path), 'saved_scene_sha256': scene_sha,
        'bones': bones, 'actions': actions, 'clips': clips, 'fixture': fixture,
        'actual_maximum_native_source_xyz_error': maximum_error, 'absolute_xyz_tolerance': EPS,
        'dense': dense, 'named': named, 'resets': resets, 'captures': captures, 'summary': summary,
        'all29_crystals_preserved_and_active': True, 'all_original_mesh_local_vertices_preserved': True,
        'scope': 'Actual Blender rigid-empty hierarchy/keyframe evaluation and save/reload. Finite point reserves/floor; not full union seam/collision/world foot-lock/client/controller/game-codec/FPS approval.'}
    save(OUTPUT/(label+'-report.json'), report)
    print('VARIANT_DONE', label, json.dumps(summary), 'native_source_xyz_max', maximum_error)
    return report


def main():
    before = check()
    assert not OUTPUT.exists()
    document = prior.load(hip.DOCUMENT)
    bones = hip.groups(document)
    clips = clip_source(document)
    rows = prior.load(hip.TARGET/'source.json')['rows']
    new_bones = {n: dict(b) for n, b in bones.items()}
    for row in rows:
        new_bones[row['name']]['origin'] = row['hip']
    ownership = {'context_'+p['uuid']: p['rig_bone'] for p in document['elements']}
    ownership.update(s1_closed_profile_proof='segment_1', s2_closed_profile_proof='segment_2')
    ownership.update({row['new_mesh']: row['name'] for row in rows})
    base_report = prior.load(hip.BASE/'report.json')
    hip_report = prior.load(hip.OUTPUT/'report.json')
    hip_native = prior.load(hip.OUTPUT/'native.json')['actual_mesh_readbacks']
    cameras = {r['view']: r['fixed_camera'] for r in base_report['captures'] if r['label']=='new_s2'}
    OUTPUT.mkdir(exist_ok=False)
    save(TARGET/'binding.json', {'before': before, 'helper_sha256': prior.sha(__file__),
        'intent_sha256': prior.sha(TARGET/'INTENT.md'), 'pins': {str(p): h for p, h in PINS.items()},
        'clip_source_sha256': prior.sha(hip.DOCUMENT), 'same_source_clips': clips})
    import bpy
    assert bpy.app.version_string=='5.2.1 LTS' and bpy.app.build_hash.decode()=='9e2066aef7ef'
    fixture = actual_fixture()
    save(OUTPUT/'fixture.json', fixture)
    old = analyse('baseline', hip.BASE/'whole-context.blend', bones, base_report['actual_mesh_readbacks'],
                  [n for n, visibility in base_report['saved_visibility_readback'].items() if not visibility[0]],
                  ownership, clips, cameras, rows, fixture)
    new = analyse('hipfit', hip.OUTPUT/'whole-context.blend', new_bones, hip_native,
                  [n for n, visibility in hip_report['saved_visibility'].items() if not visibility[0]],
                  ownership, clips, cameras, rows, fixture)
    differences = {}
    for clip in ('walk', 'hurt'):
        rows_out = []
        for a, b in zip(old['dense'][clip], new['dense'][clip]):
            assert a['seconds']==b['seconds']
            rows_out.append({'seconds': a['seconds'], 'feet': {name: {
                'old_minimum_y': a['feet'][name]['minimum_y'], 'new_minimum_y': b['feet'][name]['minimum_y'],
                'centre_delta_xyz': prior.sub(b['feet'][name]['centre'], a['feet'][name]['centre'])} for name in a['feet']}})
        differences[clip] = rows_out
    after = check()
    save(OUTPUT/'comparison.json', {'before': before, 'after': after, 'helper_sha256': prior.sha(__file__),
        'baseline_report_sha256': prior.sha(OUTPUT/'baseline-report.json'),
        'hipfit_report_sha256': prior.sha(OUTPUT/'hipfit-report.json'), 'differences': differences,
        'summary': {'baseline': old['summary'], 'hipfit': new['summary']},
        'source_curves_unchanged': True, 'runtime_unchanged': True,
        'scope': 'Two actual native rigs. Motion acceptance determined from measurements, never from process Exit0.'})
    print('NATIVE_RIG_COMPARISON_DONE; inspect measured failures and original images before any motion claim')


if __name__ == '__main__':
    main()
