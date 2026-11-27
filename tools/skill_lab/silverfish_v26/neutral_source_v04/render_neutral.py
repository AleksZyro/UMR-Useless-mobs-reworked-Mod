"""One fixed neutral V25/V26 source diagnosis. Run only after Root review/Go.

No source/model/atlas edits. Official editor oracle is executed only for one
asymmetric fixture; the two creatures use their exact frozen source oracles.
"""
from datetime import datetime, timezone
import argparse
import base64
import hashlib
import json
import os
from pathlib import Path
import subprocess
import re
import sys

ROOT = Path(__file__).resolve().parents[4]
TARGET = ROOT / 'Modelle/Exports/umr-studio/corrupted-silverfish/icefire-v26-body-profile-20261013'
EVIDENCE = TARGET / 'evidence/n4'
DELTA_INPUT_EVIDENCE = TARGET / 'evidence/neutral-source-v03'
INPUT_EVIDENCE = TARGET / 'evidence/neutral-source-v02'
OUTPUT = TARGET / 'model/n4'
FREEZE = EVIDENCE / 'freeze.json'
PLAN = EVIDENCE / 'plan.json'
NODE = Path('C:/Program Files/nodejs/node.exe')
VIEWS = ('front', 'left', 'right', 'rear', 'top', 'underside', 'perspective')
SETTINGS = {
    'frame': [768, 768], 'material_rgba': [0.55, 0.55, 0.55, 1.0],
    'roughness': 0.85, 'specular': 0.0, 'metallic': 0.0,
    'world_rgba': [0.12, 0.12, 0.12, 1.0], 'world_strength': 0.5,
    'view_transform': 'Standard', 'look': 'None', 'exposure': 0.0, 'gamma': 1.0,
    'film_transparent': False, 'samples': 64,
    'lights': [
        ['key', [-18, 26, 30], 6000], ['fill', [24, 10, 18], 4500],
        ['rim', [4, -25, 22], 5000], ['underside', [0, 0, -28], 3500],
    ], 'light_size': 20.0,
}


def readonly_path(path):
    """Namespace only read-only data I/O; keep ROOT/__file__ comparisons ordinary."""
    value = os.path.abspath(os.fspath(path))
    if os.name != 'nt' or value.startswith('\\\\?\\'):
        return Path(value)
    if value.startswith('\\\\'):
        return Path('\\\\?\\UNC\\' + value[2:])
    return Path('\\\\?\\' + value)


def logical_path(path):
    value = os.fspath(path)
    if value.startswith('\\\\?\\UNC\\'):
        value = '\\\\' + value[8:]
    elif value.startswith('\\\\?\\'):
        value = value[4:]
    return Path(value)


def canonical_read_path(path):
    return logical_path(readonly_path(path).resolve())


def read_bytes(path):
    return readonly_path(path).read_bytes()


def read_text(path):
    return readonly_path(path).read_text(encoding='utf8')


def write_path(path):
    """Only short exclusive writes inside the two new canonical V04 roots."""
    target = Path(path).absolute()
    assert not str(target).startswith('\\\\?\\'), 'Extended namespace forbidden for writes'
    assert len(str(target)) < 260, 'Native Blender/file write path must stay below 260 characters'
    assert target.resolve() == target, 'Reparse/alias write target forbidden'
    assert target.resolve().is_relative_to(ROOT), 'Resolved write outside canonical workspace'
    assert any(target == root or target.is_relative_to(root) for root in (EVIDENCE, OUTPUT)), 'Write outside V04 roots'
    # Resolve existing ancestors ordinarily, so namespace support does not bypass scope checks.
    assert any(target.resolve().is_relative_to(root.resolve()) for root in (EVIDENCE, OUTPUT)), 'Resolved write outside V04 roots'
    return target


def sha(path):
    return hashlib.sha256(read_bytes(path)).hexdigest()


def load(path):
    return json.loads(read_text(path))


def save_new(path, value):
    with write_path(path).open('x', encoding='utf8') as stream:
        json.dump(value, stream, ensure_ascii=False, indent=2)


def snapshot(freeze, number):
    return INPUT_EVIDENCE / freeze['files'][number - 1]['snapshot']


def sha_bytes(raw):
    return hashlib.sha256(raw).hexdigest()


def verify_record_bytes(record, raw):
    assert len(raw) == record['bytes'] and sha_bytes(raw) == record['sha256'], 'Changed exact input: ' + record['path']


def verify_runtime_inventory(expected, actual):
    def key(path):
        return str(path).replace('\\', '/').casefold()
    assert {key(p) for p in expected} == {key(p) for p in actual}, 'Changed runtime inventory: added or removed files'


def bind_state_bytes(bound, current, title):
    """Only complete prepended Markdown sections; title and ENTIRE bound body exact."""
    assert title and bound.startswith(title), 'Invalid frozen title/bound state'
    body = bound[len(title):]
    assert body and current.startswith(title), 'Changed exact state title'
    assert len(current) >= len(bound) and current.endswith(body), 'Changed entire bound state body/suffix'
    extra = current[len(title):len(current) - len(body)]
    heading_count = 0
    if extra:
        extra.decode('utf8', errors='strict')
        assert extra.startswith(b'## ') and extra.endswith((b'\n\n', b'\r\n\r\n')), 'Incomplete/nonsection prefix'
        assert not re.search(rb'(?m)^#(?!#)', extra), 'Additional level-one title forbidden'
        assert not re.search(rb'[\x00-\x08\x0b\x0c\x0e-\x1f]', extra), 'Nontext prefix forbidden'
        sections = re.split(rb'(?m)^## [^\r\n]+\r?\n', extra)
        assert sections[0] == b'' and len(sections) > 1 and all(part.strip() for part in sections[1:]), 'Incomplete prefix section'
        heading_count = len(sections) - 1
    assert title + body == bound, 'Whole frozen state reconstruction failed'
    assert title + extra + body == current, 'Current state reconstruction failed'
    return {'bound_sha256': sha_bytes(bound), 'current_sha256': sha_bytes(current),
            'exact_title_sha256': sha_bytes(title), 'bound_entire_body_sha256': sha_bytes(body),
            'bound_entire_body_bytes': len(body), 'whole_bound_state_retained_exact': True,
            'additional_prefix_bytes': len(extra), 'additional_prefix_base64': base64.b64encode(extra).decode(),
            'additional_prefix_sha256': sha_bytes(extra), 'additional_prefix_sections': heading_count,
            'changed_prefix_only': bool(extra)}


def parse_root_state_read_hash():
    args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
    parser = argparse.ArgumentParser(description='A literal current State hash personally read by Root is required.')
    parser.add_argument('--root-state-read-sha256', required=True)
    digest = parser.parse_args(args).root_state_read_sha256.lower()
    assert re.fullmatch('[0-9a-f]{64}', digest), 'Invalid explicit Root read hash'
    return digest


def check_guards(freeze, phase, root_read_sha):
    binding = freeze['state_binding']
    state_path = canonical_read_path(binding['path'])
    assert state_path == (ROOT / 'docs/UMR_ACTIVE_PROJECT_STATE.md').resolve()
    bound = read_bytes(INPUT_EVIDENCE / binding['bound_snapshot'])
    historical = read_bytes(INPUT_EVIDENCE / binding['historical_a972_snapshot'])
    title = base64.b64decode(binding['exact_title_base64'], validate=True)
    assert sha_bytes(bound) == binding['bound_sha256']
    assert sha_bytes(historical) == binding['historical_a972_sha256']
    # Explicit d1ad rebind still reconstructs the exact whole A972 title/body.
    historical_proof = bind_state_bytes(historical, bound, title)
    assert historical_proof['additional_prefix_base64'] == binding['new_read_v297_prefix_base64']
    current = read_bytes(state_path)
    raw_path = EVIDENCE / ('actual-state-' + phase + '.raw.bin')
    with write_path(raw_path).open('xb') as stream:
        stream.write(current)
    assert sha(raw_path) == sha_bytes(current)
    observed = bind_state_bytes(bound, current, title)
    prefix = base64.b64decode(observed['additional_prefix_base64'], validate=True)
    prefix_path = EVIDENCE / ('actual-state-' + phase + '.extra-prefix.raw.bin')
    with write_path(prefix_path).open('xb') as stream:
        stream.write(prefix)
    observed.update({'phase': phase, 'at': datetime.now(timezone.utc).isoformat(),
                     'full_actual_raw_path': str(raw_path), 'full_actual_raw_bytes': len(current),
                     'extra_prefix_raw_path': str(prefix_path), 'explicit_Root_read_sha256': root_read_sha,
                     'root_read_hash_matches_current': root_read_sha == observed['current_sha256'],
                     'context_approval': 'pending_Root_personal_prefix_review',
                     'form_approval': False, 'history_or_runtime_changes_accepted': False})
    save_new(EVIDENCE / ('actual-state-' + phase + '.binding.json'), observed)
    if phase == 'before':
        assert observed['root_read_hash_matches_current'], 'Root must personally read current whole prefix/hash before execution'
    state_record_count = 0
    for record in freeze['files']:
        verify_record_bytes(record, read_bytes(INPUT_EVIDENCE / record['snapshot']))
        if canonical_read_path(record['path']) == state_path:
            assert record['sha256'] == binding['bound_sha256']
            state_record_count += 1
        else:
            verify_record_bytes(record, read_bytes(record['path']))
    assert state_record_count == 1, 'State exception must be exactly the one canonical path'
    previous = load(snapshot(freeze, 19))
    originals = previous['original_file_guards']
    assert len(originals) == 1336
    runtime_root = ROOT / 'src/main'
    runtime_prefix = runtime_root.as_posix().casefold() + '/'
    expected_runtime = [str(Path(r['path']).absolute()) for r in originals
                        if Path(r['path']).as_posix().casefold().startswith(runtime_prefix)]
    actual_runtime = [str(logical_path(p.absolute())) for p in readonly_path(runtime_root).rglob('*') if p.is_file()]
    verify_runtime_inventory(expected_runtime, actual_runtime)
    for record in originals + freeze['prior_v26_guards'] + freeze['prior_helpers_guards']:
        verify_record_bytes(record, read_bytes(record['path']))
    for record in freeze['prior_v01_raw_records']:
        verify_record_bytes(record, read_bytes(record['path']))
        verify_record_bytes(record, read_bytes(INPUT_EVIDENCE / record['snapshot']))
    assert sha(freeze['installed_asar']['path']) == freeze['installed_asar']['sha256']
    return {'original_1336_checked': 1336, 'prior_v26_checked': len(freeze['prior_v26_guards']),
            'runtime_inventory_files_checked': len(actual_runtime),
            'prior_helpers_checked': len(freeze['prior_helpers_guards']),
            'prior_v01_raw_pairs_checked': len(freeze['prior_v01_raw_records']),
            'raw_inputs_checked': len(freeze['files']), 'other_inputs_changed': 0,
            'state_observation': observed}


def check_delta_guards(delta):
    # Reuse the unchanged V02/V03 raw chain; no new raw/core copies.
    assert sha(delta['base_freeze']['path']) == delta['base_freeze']['sha256']
    assert Path(delta['base_freeze']['input_evidence_path']).resolve() == INPUT_EVIDENCE.resolve()
    for record in delta['protected_v02_records']:
        verify_record_bytes(record, read_bytes(record['path']))
    for record in delta['retained_partial_raw_records'] + delta['new_read_input_records']:
        verify_record_bytes(record, read_bytes(record['path']))
        verify_record_bytes(record, read_bytes(DELTA_INPUT_EVIDENCE / record['snapshot']))
    inventory = delta['previous_partial_inventory']
    actual = {str(canonical_read_path(p)) for p in readonly_path(inventory['path']).rglob('*') if p.is_file()}
    assert actual == {str(canonical_read_path(p)) for p in inventory['files']}, 'V02 partial outputs changed'
    assert sha(delta['blender_executable']['path']) == delta['blender_executable']['sha256']


def check_path_binding(binding):
    assert canonical_read_path(binding['delta_freeze']['path']) == (DELTA_INPUT_EVIDENCE / 'readtime-freeze.json').resolve()
    assert canonical_read_path(binding['delta_freeze']['input_evidence_path']) == DELTA_INPUT_EVIDENCE.resolve()
    assert sha(binding['delta_freeze']['path']) == binding['delta_freeze']['sha256']
    for record in binding['protected_v03_records']:
        verify_record_bytes(record, read_bytes(record['path']))
    assert binding['new_write_targets']['evidence'] == EVIDENCE.as_posix()
    assert binding['new_write_targets']['output'] == OUTPUT.as_posix()
    write_path(EVIDENCE)
    write_path(OUTPUT)


def fixture_document():
    # A diagnostic box only: unequal dimensions, noncentral origin, all Euler axes.
    faces = {name: {'uv': [i * 12 + 1, 2, i * 12 + 9, 13], 'texture': 0}
             for i, name in enumerate(('north', 'east', 'south', 'west', 'up', 'down'))}
    cube = {'uuid': 'asymmetric-normal-control-v01', 'name': 'asymmetric_control',
            'type': 'cube', 'rig_bone': 'control', 'from': [-3.2, 1.1, -4.7],
            'to': [1.4, 6.8, 2.3], 'origin': [0.7, 2.2, -1.6],
            'rotation': [17, -23, 31], 'box_uv': False, 'inflate': 0,
            'export': True, 'faces': faces}
    return {'resolution': {'width': 128, 'height': 64}, 'elements': [cube],
            'outliner': [cube['uuid']]}


def check_oracle(oracle):
    proof = oracle['indexProof']
    assert len(proof) == 6
    assert all(p['triangles'] == [0, 2, 1, 2, 3, 1] and
               p['boundary'] == [0, 2, 3, 1] for p in proof)
    assert oracle['blockbench'] == '5.1.6'
    for element in oracle['elements']:
        assert len(element['faces']) == 6 and all(len(rows) == 4 for rows in element['faces'].values())


def check_rest_groups(document):
    def walk(nodes):
        for node in nodes:
            if isinstance(node, dict):
                assert node.get('rotation', [0, 0, 0]) == [0, 0, 0], 'Unsupported nonzero rest group rotation'
                assert node.get('export', True) and node.get('visibility', True)
                walk(node['children'])
    walk(document['outliner'])


def main():
    import bpy
    from mathutils import Matrix, Vector
    from bpy_extras.object_utils import world_to_camera_view

    assert ROOT.as_posix().lower() == 'c:/users/andrin/desktop/projekte/umr/slime/.worktrees/corrupted-silverfish-v3'
    binding, plan = load(FREEZE), load(PLAN)
    check_path_binding(binding)
    delta = load(binding['delta_freeze']['path'])
    check_delta_guards(delta)
    freeze = load(delta['base_freeze']['path'])
    assert plan['helper_sha256'] == sha(__file__), 'Helper differs from reviewed plan'
    assert plan['freeze_sha256'] == sha(FREEZE), 'Preauthor freeze differs from reviewed plan'
    assert plan['settings'] == SETTINGS, 'Do not silently tune lighting/exposure'
    assert not OUTPUT.exists(), 'Never overwrite/retry the same producer directory'
    root_state_read_sha256 = parse_root_state_read_hash()
    before = check_guards(freeze, 'before', root_state_read_sha256)
    frame = load(snapshot(freeze, 13))
    prior = load(snapshot(freeze, 16))
    old, new = load(snapshot(freeze, 17)), load(snapshot(freeze, 18))
    assert old['source_sha256'] == sha(snapshot(freeze, 11))
    assert new['source_sha256'] == sha(snapshot(freeze, 14))
    assert prior['v25_source_sha256'] == old['source_sha256']
    assert prior['v26_source_sha256'] == new['source_sha256']
    check_rest_groups(load(snapshot(freeze, 11)))
    check_rest_groups(load(snapshot(freeze, 14)))
    for oracle in (old, new):
        check_oracle(oracle)
    cameras = {c['view']: c for c in frame['captures'] if c['pose'] == 'rest' and c['material'] == 'clay'}
    assert set(cameras) == set(VIEWS)
    display = Matrix(((1, 0, 0), (0, 0, -1), (0, 1, 0)))
    assert display.determinant() == 1.0, 'Unexpected handedness reflection'

    write_path(OUTPUT).mkdir(parents=True, exist_ok=False)
    fixture_path, control_path = OUTPUT / 'control-source-fixture.json', OUTPUT / 'control-official-source-oracle.json'
    save_new(fixture_path, fixture_document())
    command = [str(NODE), freeze['files'][20]['path'], str(fixture_path),
               freeze['installed_asar']['path'], freeze['files'][21]['path'], str(control_path)]
    process_scope = {'direct_Node': 1, 'nested_UV_Node': 1, 'direct_Node_timeout_seconds': 120,
                     'nested_UV_Node_timeout': None, 'subtree_cleanup_verified': False}
    try:
        process = subprocess.run(command, cwd=ROOT, capture_output=True, text=True, timeout=120)
    except subprocess.TimeoutExpired as failure:
        def text_output(value):
            return value.decode('utf8', errors='replace') if isinstance(value, bytes) else value
        save_new(OUTPUT / 'control-node-process.json', {'command': command, 'returncode': None,
                 'exception': 'TimeoutExpired', 'timeout_seconds': failure.timeout,
                 'stdout': text_output(failure.stdout), 'stderr': text_output(failure.stderr),
                 'process_structure': process_scope,
                 'scope': 'Direct Node timeout only; nested UV process state/cleanup unverified; no retry'})
        raise
    save_new(OUTPUT / 'control-node-process.json', {'command': command, 'returncode': process.returncode,
             'stdout': process.stdout, 'stderr': process.stderr, 'process_structure': process_scope,
             'scope': 'One direct Node oracle plus its synchronous nested UV-Node; no creature export or subtree-cleanup pass'})
    assert process.returncode == 0, 'Actual official control operator failed; retain terminal evidence'
    control = load(control_path)
    assert control['source_sha256'] == sha(fixture_path)
    check_oracle(control)

    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    try:
        scene.render.engine = 'BLENDER_EEVEE_NEXT'
    except TypeError:
        scene.render.engine = 'BLENDER_EEVEE'
    scene.render.resolution_x = scene.render.resolution_y = 768
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = 'PNG'
    scene.render.image_settings.color_mode = 'RGBA'
    scene.render.image_settings.color_depth = '8'
    scene.render.film_transparent = False
    scene.render.use_file_extension = True
    scene.display_settings.display_device = 'sRGB'
    scene.view_settings.view_transform = SETTINGS['view_transform']
    scene.view_settings.look = SETTINGS['look']
    scene.view_settings.exposure = 0.0
    scene.view_settings.gamma = 1.0
    if hasattr(scene, 'eevee'):
        scene.eevee.taa_render_samples = 64
        scene.eevee.use_fast_gi = False
        scene.eevee.use_raytracing = False
    scene.world = bpy.data.worlds.new('One common neutral studio')
    scene.world.use_nodes = True
    background = scene.world.node_tree.nodes['Background']
    background.inputs['Color'].default_value = SETTINGS['world_rgba']
    background.inputs['Strength'].default_value = SETTINGS['world_strength']
    clay = bpy.data.materials.new('One common neutral opaque source clay')
    clay.use_nodes = True
    bsdf = clay.node_tree.nodes['Principled BSDF']
    bsdf.inputs['Base Color'].default_value = SETTINGS['material_rgba']
    bsdf.inputs['Roughness'].default_value = SETTINGS['roughness']
    bsdf.inputs['Metallic'].default_value = 0.0
    bsdf.inputs['Alpha'].default_value = 1.0
    specular = 'Specular IOR Level' if 'Specular IOR Level' in bsdf.inputs else 'Specular'
    bsdf.inputs[specular].default_value = 0.0
    emission = 'Emission Color' if 'Emission Color' in bsdf.inputs else 'Emission'
    bsdf.inputs[emission].default_value = (0, 0, 0, 1)
    if 'Emission Strength' in bsdf.inputs:
        bsdf.inputs['Emission Strength'].default_value = 0.0
    camera_data = bpy.data.cameras.new('Exact previous seven cameras')
    camera_data.type = 'ORTHO'
    camera = bpy.data.objects.new(camera_data.name, camera_data)
    scene.collection.objects.link(camera)
    scene.camera = camera
    centre = Vector(frame['bounds_centre'])
    lights = []
    for name, offset, energy in SETTINGS['lights']:
        light = bpy.data.lights.new(name, 'AREA')
        light.energy, light.shape, light.size = energy, 'DISK', SETTINGS['light_size']
        light.color = (1, 1, 1)
        obj = bpy.data.objects.new(name, light)
        scene.collection.objects.link(obj)
        obj.location = centre + Vector(offset)
        obj.rotation_euler = (centre - obj.location).to_track_quat('-Z', 'Y').to_euler()
        lights.append(obj)

    def studio_readback():
        return {'engine': scene.render.engine, 'view': scene.view_settings.view_transform,
                'eevee': {'use_fast_gi': scene.eevee.use_fast_gi,
                          'use_raytracing': scene.eevee.use_raytracing,
                          'taa_render_samples': scene.eevee.taa_render_samples},
                'look': scene.view_settings.look, 'exposure': scene.view_settings.exposure,
                'gamma': scene.view_settings.gamma, 'transparent': scene.render.film_transparent,
                'world_rgba': list(background.inputs['Color'].default_value),
                'world_strength': background.inputs['Strength'].default_value,
                'material_rgba': list(bsdf.inputs['Base Color'].default_value),
                'roughness': bsdf.inputs['Roughness'].default_value,
                'metallic': bsdf.inputs['Metallic'].default_value,
                'specular_socket': specular, 'specular': bsdf.inputs[specular].default_value,
                'emission_socket': emission, 'emission_rgba': list(bsdf.inputs[emission].default_value),
                'material_nodes': sorted(node.bl_idname for node in clay.node_tree.nodes),
                'lights': [{'name': obj.name, 'type': obj.data.type, 'energy': obj.data.energy,
                            'size': obj.data.size, 'shape': obj.data.shape,
                            'colour': list(obj.data.color), 'location': list(obj.location),
                            'rotation': list(obj.rotation_euler)} for obj in lights]}

    fixed_studio = studio_readback()
    assert fixed_studio['eevee'] == {'use_fast_gi': False, 'use_raytracing': False,
                                     'taa_render_samples': 64}, 'Unexpected current EEVEE readback'
    objects, captures, normal_reports = [], [], {}
    geometry_errors = {'xyz': 0.0, 'uv': 0.0}

    def build(label, oracle):
        for obj in objects:
            obj.hide_render = True
        objects.clear()
        normals = []
        for part in oracle['elements']:
            face_names = list(part['faces'])
            rows = [row for face in part['faces'].values() for row in face]
            points = [(row[0], -row[2], row[1]) for row in rows]
            solid_centre = sum((Vector(p) for p in points), Vector()) / len(points)
            expected = []
            for i, face_name in enumerate(face_names):
                quad = [Vector(p) for p in points[i * 4:i * 4 + 4]]
                edges = [quad[(k + 1) % 4] - quad[k] for k in range(4)]
                assert all(abs(edges[k].dot(edges[(k + 1) % 4])) < 2e-4 for k in range(4)), 'Crossed/nonrectangular quad'
                cross = edges[0].cross(edges[1])
                assert cross.length > 1e-9
                normal = cross.normalized()
                face_centre = sum(quad, Vector()) / 4
                outward = normal.dot(face_centre - solid_centre)
                assert outward > 1e-7, 'Inward official face: ' + part['name'] + '/' + face_name
                expected.append((normal, face_centre, outward))
            mesh = bpy.data.meshes.new(label + '-' + part['name'])
            mesh.from_pydata(points, [], [tuple(range(i, i + 4)) for i in range(0, len(rows), 4)])
            mesh.update()
            uv = mesh.uv_layers.new(name='FrozenOfficialXYZUV')
            for poly in mesh.polygons:
                normal, face_centre, outward = expected[poly.index]
                agreement = poly.normal.dot(normal)
                assert agreement > 0.99999, 'Blender normal/perimeter mismatch'
                assert poly.normal.dot(face_centre - solid_centre) > 1e-7
                normals.append({'uuid': part['uuid'], 'face': face_names[poly.index],
                                'actual_blender_normal': list(poly.normal),
                                'face_centre': list(face_centre), 'solid_centre': list(solid_centre),
                                'outward_dot': outward, 'normal_agreement': agreement})
                for loop in poly.loop_indices:
                    index = mesh.loops[loop].vertex_index
                    uv.data[loop].uv = (rows[index][3], 1 - rows[index][4])
                    geometry_errors['uv'] = max(geometry_errors['uv'], abs(uv.data[loop].uv.x - rows[index][3]),
                                                abs(uv.data[loop].uv.y - (1 - rows[index][4])))
            for i, vertex in enumerate(mesh.vertices):
                geometry_errors['xyz'] = max(geometry_errors['xyz'], *(abs(vertex.co[a] - points[i][a]) for a in range(3)))
            obj = bpy.data.objects.new(mesh.name, mesh)
            scene.collection.objects.link(obj)
            mesh.materials.append(clay)
            assert not any(poly.use_smooth for poly in mesh.polygons)
            assert obj.matrix_world.determinant() == 1.0
            objects.append(obj)
        normal_reports[label] = normals

    def render(label, view, control_only=False):
        fixed = cameras[view]
        camera.location, camera.rotation_euler = fixed['camera_location'], fixed['camera_rotation']
        camera_data.ortho_scale = fixed['ortho_scale']
        bpy.context.view_layer.update()
        assert list(camera.location) == fixed['camera_location']
        assert list(camera.rotation_euler) == fixed['camera_rotation']
        assert camera_data.ortho_scale == fixed['ortho_scale']
        assert studio_readback() == fixed_studio, 'Per-model/camera studio adjustment forbidden'
        projected = [world_to_camera_view(scene, camera, obj.matrix_world @ vertex.co)
                     for obj in objects for vertex in obj.data.vertices]
        assert all(0.015 <= p.x <= 0.985 and 0.015 <= p.y <= 0.985 and p.z > 0 for p in projected), 'Clipped complete source'
        path = write_path(OUTPUT / (label + '-neutral-' + view + '.png'))
        assert not path.exists()
        scene.render.filepath = str(path)
        bpy.ops.render.render(write_still=True)
        pixels = bpy.data.images.load(str(path), check_existing=False)
        assert list(pixels.size) == [768, 768]
        rgba = list(pixels.pixels)
        image_readback = {'size': list(pixels.size), 'channels': pixels.channels,
                          'rgb_min': min(rgba[i] for i in range(len(rgba)) if i % 4 != 3),
                          'rgb_max': max(rgba[i] for i in range(len(rgba)) if i % 4 != 3),
                          'alpha_min': min(rgba[3::4]), 'alpha_max': max(rgba[3::4]),
                          'scope': 'Whole encoded image including background; not form/readability score'}
        bpy.data.images.remove(pixels)
        captures.append({'path': str(path), 'sha256': sha(path), 'source': label, 'view': view,
                         'pose': 'unchanged source rest', 'control_only': control_only,
                         'camera_location': list(camera.location), 'camera_rotation': list(camera.rotation_euler),
                         'ortho_scale': camera_data.ortho_scale, 'image_readback': image_readback})

    build('asymmetric-control', control)
    # Actual Blender normals are checked before any creature image is produced.
    save_new(OUTPUT / 'control-preflight.json', {'display_determinant': display.determinant(),
             'official_index_proof': control['indexProof'], 'actual_normal_readbacks': normal_reports['asymmetric-control'],
             'fixture_sha256': sha(fixture_path), 'oracle_sha256': sha(control_path), 'studio': fixed_studio})
    render('asymmetric-control', 'perspective', True)
    for label, oracle in [('v25-source-control', old), ('v26-source-v02', new)]:
        build(label, oracle)
        for view in VIEWS:
            render(label, view)
    assert len(captures) == 15
    assert geometry_errors['xyz'] < 2e-6 and geometry_errors['uv'] < 2e-7
    old_parts = {part['uuid']: part for part in old['elements']}
    protected = [part for part in new['elements'] if part['uuid'] in old_parts]
    assert len(protected) == 63 and all(part == old_parts[part['uuid']] for part in protected)
    after = check_guards(freeze, 'after', root_state_read_sha256)
    check_delta_guards(delta)
    check_path_binding(binding)
    bpy.ops.wm.save_as_mainfile(filepath=str(write_path(OUTPUT / 'actual-neutral-source-scene.blend')))
    save_new(OUTPUT / 'render-report.json', {
        'schema': 'silverfish.v26.neutral-source.actual-render.v4', 'at': datetime.now(timezone.utc).isoformat(),
        'helper_sha256': sha(__file__), 'freeze_sha256': sha(FREEZE), 'plan_sha256': sha(PLAN),
        'source_sha256': {'v25': old['source_sha256'], 'v26': new['source_sha256']},
        'blender_version': bpy.app.version_string, 'blender_build_hash': bpy.app.build_hash.decode('ascii'),
        'api_delta': 'Current use_fast_gi/use_raytracing explicitly off; no GTAO equivalence claimed',
        'read_io_delta': 'Windows extended absolute paths for readonly data; ordinary canonical ROOT and short V04 writes only',
        'settings': SETTINGS, 'actual_common_studio': fixed_studio,
        'actual_normals': normal_reports, 'display_determinant': display.determinant(),
        'actual_xyz_uv_readback_max': geometry_errors, 'protected_source_parts_exact': 63,
        'captures': captures, 'before_guards': before, 'after_guards': after,
        'explicit_Root_state_read_sha256': root_state_read_sha256,
        'context_approval': 'pending_Root_personal_prefix_review',
        'process_structure': {'Blender': 1, 'direct_Node': 1, 'nested_UV_Node': 1,
                              'direct_Node_timeout_seconds': 120, 'nested_UV_Node_timeout': None,
                              'subtree_cleanup_verified': False},
        'camera_or_pose_fit': False, 'new_texture_or_source_edits': False,
        'PNG_postprocessing': False, 'exposure_parameter_series': False,
        'Java_Gradle_client': False, 'form_or_quality_approved': False,
        'human': 'pending', 'promotion': 'blocked',
        'scope': 'One neutral source-rest light/material diagnosis, not fresh GeckoLib/runtime/motion parity',
    })
    print('NEUTRAL_SOURCE_DIAG_COMPLETE images=15 matched_creature_views=14 control=1 no_source_edits no_quality_pass')


if __name__ == '__main__':
    main()
