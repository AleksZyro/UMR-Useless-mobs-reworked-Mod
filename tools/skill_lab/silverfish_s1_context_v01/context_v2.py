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
E, OUTPUT = TARGET / 'e', TARGET / 'm2'
PROOF = prior.TARGET
STATE = ROOT / 'docs/UMR_ACTIVE_PROJECT_STATE.md'
STATE_SHA = 'c322d1205ab17702c47d8d332d4859e25457705a5b492314a0e3f38541a36481'
VIEWS = ('front', 'left', 'right', 'rear', 'top', 'underside', 'perspective')

def save(path, value):
    path = Path(path).absolute()
    assert path.resolve() == path and path.is_relative_to(TARGET) and len(str(path)) < 260
    with path.open('x', encoding='utf8') as stream:
        json.dump(value, stream, ensure_ascii=False, indent=2)

def guards(binding):
    for item in binding['pins']:
        assert prior.sha(item['path']) == item['sha256'], item['path']
    freeze = copy.deepcopy(prior.load(PROOF / 'e/freeze.json'))
    current, old = prior.read(STATE), prior.read(freeze['state']['existing_exact_raw']['path'])
    assert hashlib.sha256(current).hexdigest() == binding['state_sha256'] == STATE_SHA
    assert hashlib.sha256(old).hexdigest() == freeze['state']['whole']['sha256']
    title = old[:old.index(b'## ')]
    extra = base64.b64decode(binding['new_state_section_base64'])
    assert current == title + extra + old[len(title):], 'Only proven V298 prefix may differ'
    freeze['state']['whole'].update(bytes=len(current), sha256=STATE_SHA)
    for pair in freeze['base_input_raw_pairs']:
        if Path(pair['original']['path']).resolve() == STATE.resolve():
            pair['original'].update(bytes=len(current), sha256=STATE_SHA)
    return prior.guard(freeze, STATE_SHA)  # all other existing file/runtime gates unchanged

def prepare():
    assert TARGET.exists() and not OUTPUT.exists()
    original = Path(__file__).parent / 'context.py'
    assert prior.sha(original) == 'e849195be52987e1de3568b7a6b726a4132888e274dcf9d7510e24312904b347'
    assert prior.sha(E / 'plan.json') == '977ec4d3e155dcea8ccb248b59af67757b4b0eb693b487d2dd1aa6b65de97d8d'
    assert prior.sha(E / 'binding.json') == 'd335d305610da00f4cf3460cc4967e905685dce09e5d59c1aa26701de32860f0'
    binding = prior.load(E / 'binding.json')
    check = guards(binding)
    script = prior.read(__file__).decode()
    with (E / 'helper-v1-v2.patch').open('x', encoding='utf8', newline='') as stream:
        stream.write(''.join(difflib.unified_diff(prior.read(original).decode().splitlines(True), script.splitlines(True), fromfile=str(original.relative_to(ROOT)),
                                               tofile=str(Path(__file__).relative_to(ROOT)))))
    command = ['C:/Program Files/Blender Foundation/Blender 5.2/blender.exe', '--background', '--factory-startup',
               '--threads', '2', '--python-exit-code', '10', '--python', str(Path(__file__).absolute()),
               '--', '--root-state-read-sha256', STATE_SHA, '--root-go-file', str(E / 'root-go-v2.json')]
    save(E / 'plan-v2.json', {'status': 'PREPARED_NOT_EXECUTED_ROOT_GO_REQUIRED', 'command': command,
         'source_sha256': prior.sha(__file__), 'binding_sha256': prior.sha(E / 'binding.json'),
         'patch_sha256': prior.sha(E / 'helper-v1-v2.patch'), 'before_source_only_check': check,
         'preserved_v1': {'source_sha256': prior.sha(original), 'plan_sha256': prior.sha(E / 'plan.json')},
         'operation': 'Read exact existing s1.blend; add 67 unchanged cuboids from exact official oracle; no GLB export',
         'expected': {'old': '71 cuboids/426 quads/852 triangles',
                      'new': '67 cuboids + unchanged S1 mesh/410 quads+2 caps/832 triangles',
                      'all_crystal_records_active': 29, 'PNG': 14, 'new_scene': 1},
         'studio_cameras': 'Loaded proof native scene + exact proof-report seven paired n4 cameras; no model reframing',
         'go_keys': ['scope=one_fixed_s1_whole_context', 'source_sha256', 'binding_sha256', 'plan_sha256'],
         'scope': 'Neutral static native context only; no UV/rig/pose/source/spike/runtime/skill edits or quality pass',
         'output': str(OUTPUT), 'processes': {'Blender': 1, 'threads': 2, 'Node_JVM_Java_Gradle_MC': 0, 'retry': 0}})
    print('CONTEXT_SOURCE_ONLY_PREPARED: output absent; no Blender/Node/JVM/Minecraft started')

def main(options):
    binding, plan, go = prior.load(E / 'binding.json'), prior.load(E / 'plan-v2.json'), prior.load(options.root_go_file)
    assert Path(options.root_go_file).resolve().is_relative_to(E.resolve())
    assert go['scope'] == 'one_fixed_s1_whole_context' and options.root_state_read_sha256 == STATE_SHA
    assert go['source_sha256'] == plan['source_sha256'] == prior.sha(__file__)
    assert go['binding_sha256'] == prior.sha(E / 'binding.json') and go['plan_sha256'] == prior.sha(E / 'plan-v2.json')
    before = guards(binding)
    assert not OUTPUT.exists() and OUTPUT.resolve() == OUTPUT
    import bpy
    from bpy_extras.object_utils import world_to_camera_view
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
    cameras = {c['view']: c for c in report['captures'] if c['source'] == 'new_s1_closed_profile'}
    assert set(cameras) == set(VIEWS)
    OUTPUT.mkdir(exist_ok=False)
    captures, observed_counts = [], {}
    for label, active in [('old_v26_whole', old + others), ('new_s1_whole_context', others + [new])]:
        for obj in all_objects:
            obj.hide_render = obj.hide_viewport = obj not in active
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
            assert studio() == fixed_studio and all(mesh_state(o) == baseline[o.name] for o in all_objects)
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
    path = OUTPUT / 'whole-context.blend'
    assert not path.exists()
    bpy.ops.wm.save_as_mainfile(filepath=str(path), check_existing=False)
    bpy.ops.wm.open_mainfile(filepath=str(path))
    bpy.context.view_layer.update()
    assert all(mesh_state(bpy.data.objects[name]) == state for name, state in baseline.items())
    assert all(not bpy.data.objects[name].hide_render and not bpy.data.objects[name].hide_viewport for name in crystal_names)
    after = guards(binding)
    save(OUTPUT / 'report.json', {'before': before, 'after': after, 'helper_sha256': prior.sha(__file__),
         'binding_sha256': prior.sha(E / 'binding.json'), 'plan_sha256': prior.sha(E / 'plan-v2.json'),
         'scene_sha256': prior.sha(path), 'captures': captures, 'actual_mesh_readbacks': baseline,
         'all_29_crystal_objects_active_each_capture': True, 'source_residual_max': max(residuals),
         'all_29_crystal_objects_active_saved_readback': True, 'observed_active_counts': observed_counts,
         'imported_helper_bytecode_writes_disabled': sys.dont_write_bytecode,
         'native_s1_triangulation_exact': True, 'studio_unchanged': fixed_studio,
         'scope': 'Static neutral whole context only; no new geometry parameters/UV/native rig/GLB/BB/Geo/runtime/quality pass'})
    print('ONE_FIXED_WHOLE_CONTEXT_DONE: images need Root review; runtime untouched')

if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--prepare', action='store_true')
    parser.add_argument('--root-state-read-sha256')
    parser.add_argument('--root-go-file')
    args = parser.parse_args(sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:])
    prepare() if args.prepare else main(args)
