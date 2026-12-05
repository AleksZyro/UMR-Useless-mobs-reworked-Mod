"""Fixed neutral whole-context probe; --prepare is source-only, producer needs Root-Go."""
import argparse
import base64
import copy
import difflib
import hashlib
import json
from pathlib import Path
import sys
ROOT = Path(__file__).resolve().parents[3]
sys.dont_write_bytecode = True  # No new caches in unchanged imported helper folders.
sys.path.insert(0, str(ROOT / 'tools/skill_lab/silverfish_body_proof_v01'))
import render_export as prior
TARGET = ROOT / 'Modelle/Exports/umr-studio/corrupted-silverfish/s1-context-v01-20261013'
E, OUTPUT = TARGET / 'e', TARGET / 'm3'
PROOF = prior.TARGET
STATE = ROOT / 'docs/UMR_ACTIVE_PROJECT_STATE.md'
STATE_SHA = 'ac95910e8e0da3188d668db0afde5b62fe28d5d7b3d9fc4dc55cc484b9fbe194'
VIEWS = ('front', 'left', 'right', 'rear', 'top', 'underside', 'perspective')

def save(path, value):
    path = Path(path).absolute()
    assert path.resolve() == path and path.is_relative_to(TARGET) and len(str(path)) < 260
    with path.open('x', encoding='utf8') as stream:
        json.dump(value, stream, ensure_ascii=False, indent=2)

def guards(binding):
    legacy = prior.load(E / 'binding.json')
    for item in legacy['pins'] + binding['preserved_revision_pins']:
        assert prior.sha(item['path']) == item['sha256'], item['path']
    freeze = copy.deepcopy(prior.load(PROOF / 'e/freeze.json'))
    current, old = prior.read(STATE), prior.read(freeze['state']['existing_exact_raw']['path'])
    assert hashlib.sha256(old).hexdigest() == freeze['state']['whole']['sha256']
    title = old[:old.index(b'## ')]
    c322 = title + base64.b64decode(legacy['new_state_section_base64']) + old[len(title):]
    assert hashlib.sha256(c322).hexdigest() == legacy['state_sha256']
    extra = base64.b64decode(binding['new_state_section_base64'])
    assert current == title + extra + c322[len(title):], 'Only proven V299 prefix may differ'
    assert hashlib.sha256(current).hexdigest() == binding['state_sha256'] == STATE_SHA
    freeze['state']['whole'].update(bytes=len(current), sha256=STATE_SHA)
    for pair in freeze['base_input_raw_pairs']:
        if Path(pair['original']['path']).resolve() == STATE.resolve():
            pair['original'].update(bytes=len(current), sha256=STATE_SHA)
    assert (TARGET / 'm2').is_dir() and not any((TARGET / 'm2').iterdir()), 'Preserve terminal empty V02 output'
    return prior.guard(freeze, STATE_SHA)  # Existing raw/runtime inventory unchanged; no duplicate freeze.

def prepare():
    assert TARGET.exists() and not OUTPUT.exists()
    original = Path(__file__).parent / 'context_v2.py'
    assert prior.sha(original) == '1f309de46b5227a6aee614e92f11d9670431cf018f7809b37ff6076e726c71ba'
    assert prior.sha(E / 'binding.json') == 'd335d305610da00f4cf3460cc4967e905685dce09e5d59c1aa26701de32860f0'
    assert prior.sha(E / 'plan-v2.json') == '3decbb7ebd5c3fad7ea92002099b2aeda465fe9eabede560587f7c5493607bb2'
    current = prior.read(STATE)
    assert hashlib.sha256(current).hexdigest() == STATE_SHA
    first = current.index(b'## ')
    next_section = current.index(b'## ', first + 3)
    legacy = prior.load(E / 'binding.json')
    old = prior.read(prior.load(PROOF / 'e/freeze.json')['state']['existing_exact_raw']['path'])
    title = old[:old.index(b'## ')]
    c322 = title + base64.b64decode(legacy['new_state_section_base64']) + old[len(title):]
    assert hashlib.sha256(c322).hexdigest() == legacy['state_sha256']
    assert current[:first] == title and current[next_section:] == c322[len(title):]
    paths = [original, Path(__file__).parent / 'context.py',
             Path(__file__).parent / 'probe_activation_v01.py']
    paths += sorted(p for p in E.rglob('*') if p.is_file())
    binding = {'state_sha256': STATE_SHA, 'new_state_section_base64': base64.b64encode(current[first:next_section]).decode(),
               'legacy_binding': str(E / 'binding.json'),
               'preserved_revision_pins': [{'path': str(p), 'sha256': prior.sha(p)} for p in paths],
               'state_scope': 'V299 personally read; C322/D1AD inherited warm, exact reconstruction checked; no fresh 500KB-read claim',
               'native_diagnosis': 'Root a4626c/session90469/final6e5202 Exit0: hidden old controls had identity matrix_world until activation; no render/save',
               'instruction_raw': 'Existing proof/e/freeze.json ten raw instruction pairs, referenced not copied',
               'scope': 'New source/plan only; fixed S1, controls, 67 others, spikes, cameras/studio/runtime unchanged'}
    check = guards(binding)
    save(E / 'binding-v3.json', binding)
    with (E / 'helper-v2-v3.patch').open('x', encoding='utf8', newline='') as stream:
        stream.write(''.join(difflib.unified_diff(prior.read(original).decode().splitlines(True),
                    prior.read(__file__).decode().splitlines(True), fromfile=str(original.relative_to(ROOT)),
                    tofile=str(Path(__file__).relative_to(ROOT)))))
    command = ['C:/Program Files/Blender Foundation/Blender 5.2/blender.exe', '--background', '--factory-startup',
               '--threads', '2', '--python-exit-code', '10', '--python', str(Path(__file__).absolute()),
               '--', '--root-state-read-sha256', STATE_SHA, '--root-go-file', str(E / 'root-go-v3.json')]
    save(E / 'plan-v3.json', {'status': 'PREPARED_NOT_EXECUTED_ROOT_GO_REQUIRED', 'command': command,
         'source_sha256': prior.sha(__file__), 'binding_sha256': prior.sha(E / 'binding-v3.json'),
         'patch_sha256': prior.sha(E / 'helper-v2-v3.patch'), 'before_source_only_check': check,
         'operation': 'Read exact existing s1.blend; native hidden/active regression, then same fixed 67 cuboids; no GLB export',
         'regression': 'Actual load hidden baseline vs actual activated baseline; all 4 old controls change world XYZ only, new stays exact. Controls checked against original oracle through original float32 pivot construction. No mock/backend claim before execution.',
         'capture_guard': 'All meshes viewport-evaluable; only hide_render selects label. Separate strict studio/local/world checks with fielddiff.',
         'saved_readback': 'Save original old-control viewport-hidden visibility; reload and check local/visibility separately, then activate/update and strictly compare world baseline, without second save.',
         'expected': {'old': '71 cuboids/426 quads/852 triangles',
                      'new': '67 cuboids + unchanged S1 mesh/410 quads+2 caps/832 triangles',
                      'all_crystal_records_active': 29, 'PNG': 14, 'new_scene': 1},
         'studio_cameras': 'Same proof native scene + same seven paired n4 cameras; no geometry/studio/reframing change',
         'go_keys': ['scope=one_fixed_s1_whole_context', 'source_sha256', 'binding_sha256', 'plan_sha256'],
         'scope': 'Neutral static native context only; no UV/rig/pose/source/spike/runtime/skill edits or quality pass',
         'output': str(OUTPUT), 'processes': {'Blender': 1, 'threads': 2, 'Node_JVM_Java_Gradle_MC': 0, 'retry': 0}})
    print('CONTEXT_V03_SOURCE_ONLY_PREPARED: m3 absent; no Blender/Node/JVM/Minecraft started')

def ensure_equal(label, actual, expected):
    differences = []
    def walk(a, b, path):
        if a == b:
            return
        if isinstance(a, dict) and isinstance(b, dict) and set(a) == set(b):
            for key in a:
                walk(a[key], b[key], path + '.' + str(key))
        elif isinstance(a, (list, tuple)) and isinstance(b, (list, tuple)) and len(a) == len(b):
            for index, (x, y) in enumerate(zip(a, b)):
                walk(x, y, path + '[' + str(index) + ']')
        elif len(differences) < 16:
            differences.append({'field': path, 'actual': a, 'expected': b})
    walk(actual, expected, label)
    if differences:
        raise AssertionError(json.dumps({'strict_check': label, 'differences': differences}))

def main(options):
    binding, plan, go = prior.load(E / 'binding-v3.json'), prior.load(E / 'plan-v3.json'), prior.load(options.root_go_file)
    assert Path(options.root_go_file).resolve().is_relative_to(E.resolve())
    assert go['scope'] == 'one_fixed_s1_whole_context' and options.root_state_read_sha256 == STATE_SHA
    assert go['source_sha256'] == plan['source_sha256'] == prior.sha(__file__)
    assert go['binding_sha256'] == prior.sha(E / 'binding-v3.json') and go['plan_sha256'] == prior.sha(E / 'plan-v3.json')
    before = guards(binding)
    assert not OUTPUT.exists() and OUTPUT.resolve() == OUTPUT
    import bpy
    from bpy_extras.object_utils import world_to_camera_view
    from mathutils import Matrix, Vector
    bpy.ops.wm.open_mainfile(filepath=str(PROOF / 'm/s1.blend'))
    bpy.context.view_layer.update()
    report = prior.load(PROOF / 'm/report.json')
    assert bpy.app.version_string == report['backend']['version'] and bpy.app.build_hash.decode() == report['backend']['build']
    scene, new = bpy.context.scene, bpy.data.objects['s1_closed_profile_proof']
    freeze = prior.load(PROOF / 'e/freeze.json')
    old = [bpy.data.objects['old_' + uuid] for uuid in freeze['s1_control_direct_owned_uuids']]
    assert {o.name for o in bpy.data.objects if o.type == 'MESH'} == {o.name for o in old + [new]}
    material = new.data.materials[0]
    def mesh_state(obj):
        obj.data.calc_loop_triangles()
        return {'xyz': [prior.blender_to_author(obj.matrix_world @ v.co) for v in obj.data.vertices],
                'faces': [list(p.vertices) for p in obj.data.polygons], 'triangles': [list(t.vertices) for t in obj.data.loop_triangles]}
    def local_state(obj):
        obj.data.calc_loop_triangles()
        return {'xyz': [list(v.co) for v in obj.data.vertices],
                'faces': [list(p.vertices) for p in obj.data.polygons],
                'triangles': [list(t.vertices) for t in obj.data.loop_triangles]}
    hidden_world = {o.name: mesh_state(o) for o in old + [new]}
    hidden_local = {o.name: local_state(o) for o in old + [new]}
    ensure_equal('loaded_control_visibility', {o.name: [o.hide_render, o.hide_viewport] for o in old},
                 {o.name: [True, True] for o in old})
    for obj in old + [new]:
        obj.hide_viewport = False
    bpy.context.view_layer.update()
    activated_world = {o.name: mesh_state(o) for o in old + [new]}
    ensure_equal('activation_local_mesh', {o.name: local_state(o) for o in old + [new]}, hidden_local)
    changed = sorted(name for name in hidden_world if hidden_world[name] != activated_world[name])
    ensure_equal('actual_native_hidden_baseline_regression', changed, sorted(o.name for o in old))
    ensure_equal('new_S1_unchanged_on_activation', activated_world[new.name], hidden_world[new.name])
    activation_regression = {'hidden_actual_world': hidden_world, 'activated_actual_world': activated_world,
                             'changed_world_names': changed, 'local_mesh_exact': True,
                             'scope': 'Actual native load/activate/update, not pure mock; transforms only, no geometry change'}
    saved = report['actual_native_save_reload']
    assert mesh_state(new) == {'xyz': saved['world_author_xyz'], 'faces': saved['faces'], 'triangles': saved['loop_triangles']}
    def studio():
        bsdf, bg = material.node_tree.nodes['Principled BSDF'], scene.world.node_tree.nodes['Background']
        return [scene.render.engine, scene.render.resolution_x, scene.render.resolution_y, scene.render.resolution_percentage,
                scene.view_settings.view_transform, scene.view_settings.look, scene.view_settings.exposure, scene.view_settings.gamma,
                scene.render.film_transparent, [getattr(scene.eevee, k) for k in report['studio']['eevee']],
                [list(bg.inputs['Color'].default_value), bg.inputs['Strength'].default_value],
                [list(bsdf.inputs[s].default_value) if s in ('Base Color', 'Emission Color') else bsdf.inputs[s].default_value
                 for s in ('Base Color', 'Roughness', 'Metallic', 'Alpha', 'Specular IOR Level', 'Emission Color', 'Emission Strength')],
                [[o.name, list(o.location), list(o.rotation_euler), o.data.energy, o.data.size, o.data.shape, list(o.data.color)]
                 for o in bpy.data.objects if o.type == 'LIGHT']]
    fixed_studio = studio()
    document = prior.load(prior.V26 / 'model/source-v02/silverfish-study.bbmodel')
    oracle = prior.load(prior.V26 / 'evidence/v26-official-source-oracle-v02.json')
    elements = {e['uuid']: e for e in document['elements']}
    assert len(elements) == len(oracle['elements']) == 71 and oracle['source_sha256'] == prior.sha(prior.V26 / 'model/source-v02/silverfish-study.bbmodel')
    groups = {}
    def walk(nodes):
        for g in nodes:
            if isinstance(g, dict):
                assert g['rotation'] == [0, 0, 0] and g.get('export', True) and g.get('visibility', True)
                groups[g['name']] = g
                walk(g['children'])
    walk(document['outliner'])
    # Recreate no geometry: verify loaded controls using the original proof constructor's float32 pivot arithmetic.
    control_oracle_checks = []
    pivot = Vector(prior.author_to_blender(prior.OWNER['origin']))
    for part in oracle['elements']:
        if part['uuid'] not in freeze['s1_control_direct_owned_uuids']:
            continue
        obj = bpy.data.objects['old_' + part['uuid']]
        vertices, faces = [], []
        for rows in part['faces'].values():
            face = []
            for row in rows:
                if row[:3] not in vertices:
                    vertices.append(row[:3])
                face.append(vertices.index(row[:3]))
            faces.append(face)
        expected_local = [list(Vector(prior.author_to_blender(v)) - pivot) for v in vertices]
        ensure_equal(obj.name + '.oracle_local_xyz', local_state(obj)['xyz'], expected_local)
        ensure_equal(obj.name + '.oracle_faces', local_state(obj)['faces'], faces)
        ensure_equal(obj.name + '.owner_location', list(obj.location), list(pivot))
        ensure_equal(obj.name + '.evaluated_owner_matrix', [list(row) for row in obj.matrix_world],
                     [list(row) for row in Matrix.Translation(pivot)])
        expected_world = [prior.blender_to_author(Matrix.Translation(pivot) @ Vector(v)) for v in expected_local]
        ensure_equal(obj.name + '.oracle_evaluated_world', mesh_state(obj)['xyz'], expected_world)
        ensure_equal(obj.name + '.triangles_unchanged_on_activation', mesh_state(obj)['triangles'], hidden_world[obj.name]['triangles'])
        control_oracle_checks.append({'name': obj.name, 'uuid': part['uuid'], 'local_xyz_faces_exact': True,
                                      'world_xyz_exact_original_float32_constructor': True,
                                      'owner_matrix_exact': True, 'native_triangles_exact': True})
    ensure_equal('all_four_controls_oracle_checked', len(control_oracle_checks), 4)
    others, residuals = [], []
    for part in oracle['elements']:
        if part['uuid'] in freeze['s1_control_direct_owned_uuids']:
            continue
        record = elements[part['uuid']]
        assert record['export'] and record.get('visibility', True) and record['rig_bone'] == part['rig_bone']
        vertices, faces = [], []
        for rows in part['faces'].values():
            face = []
            for row in rows:
                if row[:3] not in vertices:
                    vertices.append(row[:3])
                face.append(vertices.index(row[:3]))
            faces.append(face)
        assert len(vertices) == 8 and len(faces) == 6
        prior.audit(vertices, faces)
        mesh = bpy.data.meshes.new('context_' + part['uuid'])
        mesh.from_pydata([prior.author_to_blender(v) for v in vertices], [], faces, shade_flat=True)
        assert not mesh.validate()
        mesh.materials.append(material)
        obj = bpy.data.objects.new(mesh.name, mesh)
        scene.collection.objects.link(obj)
        group = groups[record['rig_bone']]
        obj['source_uuid'], obj['source_owner_uuid'], obj['source_owner_name'] = part['uuid'], group['uuid'], group['name']
        obj['source_owner_pivot'] = group['origin']  # provenance only: static flattened rest, no new native rig
        bpy.context.view_layer.update()
        state = mesh_state(obj)
        residual = max(prior.length(prior.sub(a, b)) for a, b in zip(state['xyz'], vertices))
        assert residual < 2e-6 and state['faces'] == faces and len(state['triangles']) == 12
        residuals.append(residual)
        others.append(obj)
    crystals = [o for o in others if elements[o['source_uuid']]['material_role'] == 'crystal']
    assert len(others) == 67 and len(crystals) == 29
    crystal_names = [o.name for o in crystals]  # Stable IDs survive actual saved-scene reload.
    all_objects = old + others + [new]
    baseline = {o.name: mesh_state(o) for o in all_objects}
    local_baseline = {o.name: local_state(o) for o in all_objects}
    cameras = {c['view']: c for c in report['captures'] if c['source'] == 'new_s1_closed_profile'}
    assert set(cameras) == set(VIEWS)
    OUTPUT.mkdir(exist_ok=False)
    captures, observed_counts = [], {}
    for label, active in [('old_v26_whole', old + others), ('new_s1_whole_context', others + [new])]:
        for obj in all_objects:
            obj.hide_render = obj not in active
            obj.hide_viewport = False
        assert all(not o.hide_render and not o.hide_viewport for o in crystals)
        actual_active = [o for o in all_objects if not o.hide_render and not o.hide_viewport]
        assert {o.name for o in actual_active} == {o.name for o in active}
        polygons = [p for o in actual_active for p in o.data.polygons]
        counts = {'active_meshes': len(actual_active), 'quads': sum(len(p.vertices) == 4 for p in polygons),
                  'octagonal_caps': sum(len(p.vertices) == 8 for p in polygons),
                  'triangles': sum(len(o.data.loop_triangles) for o in actual_active)}
        assert counts == ({'active_meshes': 71, 'quads': 426, 'octagonal_caps': 0, 'triangles': 852}
                          if label == 'old_v26_whole' else {'active_meshes': 68, 'quads': 410, 'octagonal_caps': 2, 'triangles': 832})
        observed_counts[label] = counts
        for view in VIEWS:
            c = cameras[view]
            scene.camera.location, scene.camera.rotation_euler, scene.camera.data.ortho_scale = c['camera_location'], c['camera_rotation'], c['ortho_scale']
            bpy.context.view_layer.update()
            ensure_equal('studio.' + label + '.' + view, studio(), fixed_studio)
            ensure_equal('local_mesh.' + label + '.' + view, {o.name: local_state(o) for o in all_objects}, local_baseline)
            ensure_equal('world_mesh.' + label + '.' + view, {o.name: mesh_state(o) for o in all_objects}, baseline)
            points = [world_to_camera_view(scene, scene.camera, o.matrix_world @ v.co) for o in active for v in o.data.vertices]
            assert all(.015 <= p.x <= .985 and .015 <= p.y <= .985 and p.z > 0 for p in points)
            path = OUTPUT / (label + '-' + view + '.png')
            assert len(str(path)) < 260 and not path.exists()
            scene.render.filepath = str(path)
            bpy.ops.render.render(write_still=True)
            image = bpy.data.images.load(str(path), check_existing=False)
            assert list(image.size) == [768, 768] and image.channels == 4
            bpy.data.images.remove(image)
            captures.append({'label': label, 'view': view, 'path': str(path), 'sha256': prior.sha(path), 'fixed_camera': c})
    # Only persistence visibility changes here. Hidden-object world transforms are not a valid reload baseline.
    for obj in old:
        obj.hide_viewport = True
    expected_visibility = {o.name: [o.hide_render, o.hide_viewport] for o in all_objects}
    path = OUTPUT / 'whole-context.blend'
    assert not path.exists()
    bpy.ops.wm.save_as_mainfile(filepath=str(path), check_existing=False)
    bpy.ops.wm.open_mainfile(filepath=str(path))
    bpy.context.view_layer.update()
    saved_file_sha = prior.sha(path)
    reloaded = [bpy.data.objects[name] for name in baseline]
    saved_visibility = {o.name: [o.hide_render, o.hide_viewport] for o in reloaded}
    ensure_equal('saved_visibility', saved_visibility, expected_visibility)
    ensure_equal('saved_local_mesh', {o.name: local_state(o) for o in reloaded}, local_baseline)
    saved_hidden_world = {o.name: mesh_state(o) for o in reloaded}
    for obj in reloaded:
        obj.hide_viewport = False
    bpy.context.view_layer.update()
    ensure_equal('saved_activated_world_mesh', {o.name: mesh_state(o) for o in reloaded}, baseline)
    ensure_equal('saved_readback_did_not_resave_file', prior.sha(path), saved_file_sha)
    assert all(not bpy.data.objects[name].hide_render and not bpy.data.objects[name].hide_viewport for name in crystal_names)
    after = guards(binding)
    save(OUTPUT / 'report.json', {'before': before, 'after': after, 'helper_sha256': prior.sha(__file__),
         'binding_sha256': prior.sha(E / 'binding-v3.json'), 'plan_sha256': prior.sha(E / 'plan-v3.json'),
         'scene_sha256': prior.sha(path), 'captures': captures, 'actual_mesh_readbacks': baseline,
         'activation_regression': activation_regression, 'control_oracle_checks': control_oracle_checks,
         'local_mesh_readbacks': local_baseline, 'saved_visibility_readback': saved_visibility,
         'saved_hidden_world_readback': saved_hidden_world, 'saved_world_checked_after_activation': True,
         'all_29_crystal_objects_active_each_capture': True, 'source_residual_max': max(residuals),
         'all_29_crystal_objects_active_saved_readback': True, 'observed_active_counts': observed_counts,
         'imported_helper_bytecode_writes_disabled': sys.dont_write_bytecode,
         'native_s1_triangulation_exact': True, 'studio_unchanged': fixed_studio,
         'scope': 'Static neutral whole context only; no new geometry parameters/UV/native rig/GLB/BB/Geo/runtime/quality pass'})
    print('ONE_FIXED_WHOLE_CONTEXT_V03_DONE: actual native regression and images need Root review; runtime untouched')

if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--prepare', action='store_true')
    parser.add_argument('--root-state-read-sha256')
    parser.add_argument('--root-go-file')
    args = parser.parse_args(sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:])
    prepare() if args.prepare else main(args)
