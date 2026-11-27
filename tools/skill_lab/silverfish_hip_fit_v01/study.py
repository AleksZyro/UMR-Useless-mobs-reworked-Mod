"""Four whole femurs/new hip pivots; fixed knees, body, spikes and static studio.

--prepare performs pure source checks. --render is one exclusive native run.
The delta is not a complete bbmodel, animated rig or target-game export.
"""
import argparse
import base64
import copy
import hashlib
import json
import math
from pathlib import Path
import sys

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / 'tools/skill_lab/silverfish_s2_proof_v01'))
import study_v2 as previous

prior, ctx, geom = previous.prior, previous.ctx, previous.geom
BASE = previous.OUTPUT
TARGET = ROOT / 'Modelle/Exports/umr-studio/corrupted-silverfish/hip-fit-v01-20261013'
OUTPUT = TARGET / 'm'
DOCUMENT = prior.V26 / 'model/source-v02/silverfish-study.bbmodel'
FACES = [[0, 1, 3, 2], [4, 6, 7, 5], [0, 4, 5, 1],
         [2, 3, 7, 6], [0, 2, 6, 4], [1, 5, 7, 3]]
NEW_X = {1: 4.05, 2: 3.5}
STATE_SHA = '809baa611d493d24d9c6eea5d2a3f591f6327e5f9d7111270655eb2f9d28a5f2'
FIXED = {
    BASE/'report.json': 'ee39ee5a88aea41c21d2051538d9218805598c43e696e4aae5e07fe5bfb46d3b',
    BASE/'whole-context.blend': '8cd116170eed566969fda0c0b74a1f6fd5165014a57686a27b88b9ff9b0bdc41',
    DOCUMENT: 'e0426d8a057c6644faf10565cb1608f2a2dcd085bf061001305e2151222852da',
}


def save(path, value):
    path = Path(path).absolute()
    assert path.resolve() == path and path.is_relative_to(TARGET) and len(str(path)) < 260
    with path.open('x', encoding='utf8') as stream:
        json.dump(value, stream, ensure_ascii=False, indent=2)


def guards():
    for path, digest in FIXED.items():
        assert prior.sha(path) == digest, str(path)
    s2old, s2new = prior.load(previous.E/'binding.json'), prior.load(previous.E/'binding-v2.json')
    for item in s2old['existing']+s2new['existing']+prior.load(previous.E/'pre-authorship.json')['instructions']:
        assert len(prior.read(item['path'])) == item['bytes'] and prior.sha(item['path']) == item['sha256']
    legacy, v3 = prior.load(ctx.E/'binding.json'), prior.load(ctx.E/'binding-v3.json')
    for item in legacy['pins']+v3['preserved_revision_pins']:
        assert prior.sha(item['path']) == item['sha256']
    freeze = copy.deepcopy(prior.load(ctx.PROOF/'e/freeze.json'))
    old = prior.read(freeze['state']['existing_exact_raw']['path'])
    assert hashlib.sha256(old).hexdigest() == freeze['state']['whole']['sha256']
    title = old[:old.index(b'## ')]
    c322 = title+base64.b64decode(legacy['new_state_section_base64'])+old[len(title):]
    assert hashlib.sha256(c322).hexdigest() == legacy['state_sha256']
    ac959 = title+base64.b64decode(v3['new_state_section_base64'])+c322[len(title):]
    assert hashlib.sha256(ac959).hexdigest() == ctx.STATE_SHA
    current = prior.read(ctx.STATE)
    first = current.index(b'## ')
    second = current.index(b'## ', first+3)
    assert current[:first] == title and current[second:] == ac959[len(title):]
    assert hashlib.sha256(current[first:second]).hexdigest() == 'b9729992054df65dc80449c5683cd40cbceb5b1cb5229ac51fef394152235bef'
    assert hashlib.sha256(current).hexdigest() == STATE_SHA
    freeze['state']['whole'].update(bytes=len(current), sha256=STATE_SHA)
    for pair in freeze['base_input_raw_pairs']:
        if Path(pair['original']['path']).resolve() == ctx.STATE.resolve():
            pair['original'].update(bytes=len(current), sha256=STATE_SHA)
    assert (ctx.TARGET/'m2').is_dir() and not any((ctx.TARGET/'m2').iterdir())
    return prior.guard(freeze, STATE_SHA)


def groups(document):
    result = {}
    def visit(nodes, parent=None):
        for node in nodes:
            if isinstance(node, dict):
                assert node['name'] not in result and node['rotation'] == [0, 0, 0]
                result[node['name']] = dict(node, parent_name=parent)
                visit(node['children'], node['name'])
    visit(document['outliner'])
    return result


def whole_bar(hip, knee, thickness=1.5, depth=1.6, padding=.45):
    """One oriented cuboid between anatomical endpoints, including both hinges."""
    assert hip[2] == knee[2] and hip[0] != knee[0]
    centre = [(a+b)/2 for a, b in zip(hip, knee)]
    distance = math.hypot(knee[0]-hip[0], knee[1]-hip[1])
    # Undirected X axis avoids a 180-degree flip on the mirrored side.
    angle = math.atan((knee[1]-hip[1])/(knee[0]-hip[0]))
    c, s = math.cos(angle), math.sin(angle)
    half = [(distance+2*padding)/2, thickness/2, depth/2]
    vertices = [[centre[0]+c*x-s*y, centre[1]+s*x+c*y, centre[2]+z]
                for x in (-half[0], half[0]) for y in (-half[1], half[1])
                for z in (-half[2], half[2])]
    return {'xyz': vertices, 'faces': FACES,
            'cube': {'from': [a-b for a, b in zip(centre, half)],
                     'to': [a+b for a, b in zip(centre, half)], 'origin': centre,
                     'rotation': [0, 0, math.degrees(angle)]},
            'thickness': thickness, 'depth': depth, 'endpoint_padding': padding}


def reserve(record, point, name):
    return geom.point_reserve(record['xyz'], record.get('triangles', record['faces']),
                              point, name, 'Existing actual native triangles or explicitly labelled source cuboid')


def proposals():
    document = prior.load(DOCUMENT)
    bones = groups(document)
    result = []
    for index in (1, 2):
        for side in (-1, 1):
            name = f'leg_{index}_{side}'
            owner, lower = bones[name], bones[f'tibia_{index}_{side}']
            assert owner['parent_name'] == f'segment_{index}' and lower['parent_name'] == name
            matching = [p for p in document['elements'] if p.get('rig_bone') == name]
            assert len(matching) == 1
            old = matching[0]
            hip = [side*NEW_X[index], *owner['origin'][1:]]
            bar = whole_bar(hip, lower['origin'])
            old_thickness = old['to'][1]-old['from'][1]
            old_depth = old['to'][2]-old['from'][2]
            assert abs(old_thickness-bar['thickness']) < 1e-12 and abs(old_depth-bar['depth']) < 1e-12
            result.append({'name': name, 'body_mesh': f's{index}_closed_profile_proof',
                'old_mesh': 'context_'+old['uuid'], 'new_mesh': 'hipfit_'+name,
                'old_cube_uuid': old['uuid'], 'owner_uuid': owner['uuid'],
                'parent_name': owner['parent_name'], 'old_hip': owner['origin'], 'hip': hip,
                'knee': lower['origin'], 'knee_owner_uuid': lower['uuid'],
                'lower_mesh': 'context_'+next(p['uuid'] for p in document['elements'] if p['name']==lower['name']),
                'source': bar})
    return result


def audit_connections(rows, native, use_new):
    witnesses = []
    for row in rows:
        pivot = row['hip'] if use_new else row['old_hip']
        thigh = native[row['new_mesh'] if use_new else row['old_mesh']]
        for label, volume, point in (
            ('hip_parent', native[row['body_mesh']], pivot),
            ('hip_child', thigh, pivot),
            ('knee_parent', thigh, row['knee']),
            ('knee_child', native[row['lower_mesh']], row['knee'])):
            witness = reserve(volume, point, row['name']+'/'+label)
            witnesses.append(witness)
    return witnesses


def source_checks():
    rows = proposals()
    native = prior.load(BASE/'report.json')['actual_mesh_readbacks']
    combined = dict(native)
    for row in rows:
        shape = row['source']
        result = geom.audit(shape['xyz'], shape['faces'], row['hip'])
        assert result['closed_oriented_convex'] and result['triangle_equivalents'] == 12
        assert abs(reserve(shape, row['hip'], 'source_hip')['minimum']-.45) < 1e-12
        assert abs(reserve(shape, row['knee'], 'source_knee')['minimum']-.45) < 1e-12
        combined[row['new_mesh']] = shape
    old = audit_connections(rows, native, False)
    new = audit_connections(rows, combined, True)
    assert sum(not r['passed_static_point_only'] for r in old) == 4
    assert all(r['passed_static_point_only'] for r in new)
    # Endpoint omission is rejected, not concealed by the positive parent test.
    negative = whole_bar(rows[2]['hip'], rows[2]['knee'], padding=0)
    assert not reserve(negative, rows[2]['hip'], 'zero_padding')['passed_static_point_only']
    return {'scope': 'Source construction and actual existing parent/lower-leg geometry only; native new meshes unrun',
            'rows': rows, 'before': old, 'source_after': new,
            'negative_zero_padding_rejected': True, 'required_reserve': .1,
            'motion': 'Not inherited: four changed hip pivots require new support/trajectory tests'}


def prepare():
    assert not OUTPUT.exists() and not (TARGET/'source.json').exists()
    before = guards()
    source = source_checks()
    save(TARGET/'source.json', source)
    save(TARGET/'binding.json', {
        'helper_sha256': prior.sha(__file__), 'intent_sha256': prior.sha(TARGET/'INTENT.md'),
        'source_sha256': prior.sha(TARGET/'source.json'),
        'fixed_inputs': {str(p): digest for p, digest in FIXED.items()},
        'guards': before, 'backend': 'Unrun',
        'previous_read_binding': str(previous.E/'pre-authorship.json')})
    print('HIP_FIT_SOURCE_PASS four failed old parent witnesses; all16 new static source witnesses pass; no Blender run')


def render():
    binding = prior.load(TARGET/'binding.json')
    for key, path in [('helper_sha256', __file__), ('intent_sha256', TARGET/'INTENT.md'), ('source_sha256', TARGET/'source.json')]:
        assert binding[key] == prior.sha(path), key
    before = guards()
    source = prior.load(TARGET/'source.json')
    # Use the pinned prepared source; native XYZ is compared below at declared
    # float32 precision, not via host-vs-Blender libm last-bit dictionary equality.
    assert not OUTPUT.exists()
    import bpy
    from mathutils import Vector
    from bpy_extras.object_utils import world_to_camera_view
    assert bpy.app.version_string == '5.2.1 LTS' and bpy.app.build_hash.decode() == '9e2066aef7ef'
    bpy.ops.wm.open_mainfile(filepath=str(BASE/'whole-context.blend'))
    whole = prior.load(BASE/'report.json')
    objects = [bpy.data.objects[name] for name in whole['actual_mesh_readbacks']]
    ctx.ensure_equal('mesh_identity', sorted(o.name for o in objects), sorted(o.name for o in bpy.data.objects if o.type=='MESH'))
    active_before = [o for o in objects if not o.hide_render]
    assert len(active_before) == 65
    for obj in objects:
        obj.hide_viewport = False
    bpy.context.view_layer.update()
    baseline = {o.name: previous.mesh_state(o) for o in objects}
    ctx.ensure_equal('loaded_actual_baseline', baseline, whole['actual_mesh_readbacks'])
    local_baseline = {o.name: previous.mesh_state(o, True) for o in objects}
    scene = bpy.context.scene
    material = bpy.data.objects['s2_closed_profile_proof'].data.materials[0]
    ctx.ensure_equal('fixed_studio', previous.studio(scene, material), whole['studio_unchanged'])
    created = []
    for row in source['rows']:
        pivot = Vector(prior.author_to_blender(row['hip']))
        mesh = bpy.data.meshes.new(row['new_mesh'])
        mesh.from_pydata([Vector(prior.author_to_blender(v))-pivot for v in row['source']['xyz']], [], FACES, shade_flat=True)
        assert not mesh.validate()
        mesh.update()
        mesh.materials.append(material)
        obj = bpy.data.objects.new(mesh.name, mesh)
        scene.collection.objects.link(obj)
        obj.location = pivot
        obj['owner_name'], obj['owner_uuid'], obj['owner_origin'] = row['name'], row['owner_uuid'], row['hip']
        obj['parent_name'] = row['parent_name']
        obj['knee_origin'] = row['knee']
        obj['scope'] = 'Static source owner metadata; not actual parented bones or animation'
        created.append(obj)
    bpy.context.view_layer.update()
    all_objects = objects+created
    native = {o.name: previous.mesh_state(o) for o in all_objects}
    ctx.ensure_equal('all_old_geometry_preserved', {o.name: native[o.name] for o in objects}, baseline)
    residuals = {}
    for row in source['rows']:
        actual = native[row['new_mesh']]
        ctx.ensure_equal('new_faces', actual['faces'], FACES)
        assert len(actual['xyz']) == 8 and len(actual['triangles']) == 12
        geom.audit(actual['xyz'], actual['triangles'], row['hip'], epsilon=2e-6)
        residuals[row['name']] = max(prior.length(prior.sub(a, b)) for a, b in zip(actual['xyz'], row['source']['xyz']))
        assert residuals[row['name']] < 2e-6
    witnesses = audit_connections(source['rows'], native, True)
    assert all(r['passed_static_point_only'] for r in witnesses)
    axial = geom.static_joints(native, native['s2_closed_profile_proof'])
    replaced = {r['old_mesh'] for r in source['rows']}
    active = [o for o in active_before if o.name not in replaced]+created
    for obj in all_objects:
        obj.hide_render = obj not in active
    assert len(active) == 65
    polygons = [p for o in active for p in o.data.polygons]
    counts = {'active_meshes': len(active), 'quads': sum(len(p.vertices)==4 for p in polygons),
              'octagonal_caps': sum(len(p.vertices)==8 for p in polygons),
              'hexagonal_caps': sum(len(p.vertices)==6 for p in polygons),
              'triangles': sum(len(o.data.loop_triangles) for o in active)}
    ctx.ensure_equal('unchanged_budget', counts, whole['observed_active_counts']['new_s2'])
    crystal_names = ['context_'+p['uuid'] for p in prior.load(DOCUMENT)['elements'] if p['material_role']=='crystal']
    assert len(crystal_names) == 29 and all(bpy.data.objects[n] in active for n in crystal_names)
    OUTPUT.mkdir(exist_ok=False)
    save(OUTPUT/'native.json', {'actual_mesh_readbacks': native, 'actual_static_witnesses': witnesses,
                             'actual_axial_witnesses': axial, 'source_residuals': residuals})
    captures = []
    cameras = {r['view']: r for r in whole['captures'] if r['label']=='new_s2'}
    for view in previous.VIEWS:
        baseline_image = cameras[view]
        assert prior.sha(baseline_image['path']) == baseline_image['sha256']
        camera = baseline_image['fixed_camera']
        scene.camera.location, scene.camera.rotation_euler, scene.camera.data.ortho_scale = camera['camera_location'], camera['camera_rotation'], camera['ortho_scale']
        bpy.context.view_layer.update()
        ctx.ensure_equal('same_studio', previous.studio(scene, material), whole['studio_unchanged'])
        ctx.ensure_equal('same_all_vertices', {o.name: previous.mesh_state(o) for o in all_objects}, native)
        points = [world_to_camera_view(scene, scene.camera, o.matrix_world@v.co) for o in active for v in o.data.vertices]
        assert all(.015 <= p.x <= .985 and .015 <= p.y <= .985 and p.z > 0 for p in points)
        path = OUTPUT/('hipfit-'+view+'.png')
        scene.render.filepath = str(path)
        bpy.ops.render.render(write_still=True)
        pic = bpy.data.images.load(str(path), check_existing=False)
        assert list(pic.size) == [768, 768] and pic.channels == 4
        bpy.data.images.remove(pic)
        captures.append({'view': view, 'path': str(path), 'sha256': prior.sha(path),
                         'fixed_camera': camera, 'baseline': baseline_image})
    local = {o.name: previous.mesh_state(o, True) for o in all_objects}
    ctx.ensure_equal('all_old_local_geometry', {o.name: local[o.name] for o in objects}, local_baseline)
    for obj in all_objects:
        obj.hide_viewport = obj.hide_render
    visibility = {o.name: [o.hide_render, o.hide_viewport] for o in all_objects}
    scene_path = OUTPUT/'whole-context.blend'
    bpy.ops.wm.save_as_mainfile(filepath=str(scene_path), check_existing=False)
    scene_sha = prior.sha(scene_path)
    bpy.ops.wm.open_mainfile(filepath=str(scene_path))
    bpy.context.view_layer.update()
    reloaded = [bpy.data.objects[name] for name in native]
    ctx.ensure_equal('saved_visibility', {o.name: [o.hide_render, o.hide_viewport] for o in reloaded}, visibility)
    ctx.ensure_equal('saved_local', {o.name: previous.mesh_state(o, True) for o in reloaded}, local)
    for obj in reloaded:
        obj.hide_viewport = False
    bpy.context.view_layer.update()
    ctx.ensure_equal('saved_actual_world', {o.name: previous.mesh_state(o) for o in reloaded}, native)
    assert prior.sha(scene_path) == scene_sha
    assert all(not bpy.data.objects[n].hide_render for n in crystal_names)
    for row in source['rows']:
        assert list(bpy.data.objects[row['new_mesh']]['owner_origin']) == row['hip']
    after = guards()
    save(OUTPUT/'report.json', {'before': before, 'after': after, 'source_sha256': prior.sha(TARGET/'source.json'),
        'helper_sha256': prior.sha(__file__), 'binding_sha256': prior.sha(TARGET/'binding.json'),
        'native_sha256': prior.sha(OUTPUT/'native.json'), 'scene_sha256': scene_sha,
        'counts': counts, 'captures': captures, 'actual_static_witnesses': witnesses,
        'saved_visibility': visibility, 'all29_crystals_active_exact': True,
        'other_old_meshes_exact': True, 'old_knees_tibias_feet_unchanged_at_rest': True,
        'scope': 'Static native fit only; source owner metadata, no real skeleton/UV/animation/game codec/client/FPS/quality approval',
        'invalidated_motion': 'Original angular clips cannot inherit foot-support results after changing four hip pivots'})
    print('HIP_FIT_NATIVE_DONE: all16 actual point-side witnesses pass;65 meshes/804 triangles;29 crystal meshes exact; visuals pending')


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument('--prepare', action='store_true')
    mode.add_argument('--render', action='store_true')
    args = parser.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else sys.argv[1:])
    prepare() if args.prepare else render()
