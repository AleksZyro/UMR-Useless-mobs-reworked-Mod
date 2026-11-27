"""Fixed one-solid Blender/native-GLB proof. Root source review/Go required.

No editor UI import, GeckoLib cube export, runtime change or automatic retry.
The actual backend triangulation is captured, never replaced by a guessed fan.
"""
from collections import Counter
from datetime import datetime, timezone
import argparse
import hashlib
import json
import os
from pathlib import Path
import struct
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from geometry import OWNER, audit, cross, dot, face_normal, length, mean, source, sub

ROOT = Path(__file__).resolve().parents[3]
TARGET = ROOT / 'Modelle/Exports/umr-studio/corrupted-silverfish/body-proof-v01-20261013'
E = TARGET / 'e'
OUTPUT = TARGET / 'm'
V26 = ROOT / 'Modelle/Exports/umr-studio/corrupted-silverfish/icefire-v26-body-profile-20261013'
VIEWS = ('front', 'left', 'right', 'rear', 'top', 'underside', 'perspective')


def read(path):
    path = Path(path).absolute()
    return Path('\\\\?\\' + str(path)).read_bytes() if os.name == 'nt' else path.read_bytes()


def sha(path):
    return hashlib.sha256(read(path)).hexdigest()


def load(path):
    return json.loads(read(path))


def write_path(path):
    path = Path(path).absolute()
    assert path.resolve() == path and path.is_relative_to(OUTPUT) and len(str(path)) < 260
    assert not path.exists(), 'No output overwrite or retry'
    return path


def save(path, value):
    with write_path(path).open('x', encoding='utf8') as stream:
        json.dump(value, stream, ensure_ascii=False, indent=2)


def guard(freeze, root_state_hash):
    assert ROOT.resolve() == ROOT and TARGET.resolve() == TARGET
    assert sha(ROOT / 'docs/UMR_ACTIVE_PROJECT_STATE.md') == root_state_hash == freeze['state']['whole']['sha256']
    records = list(freeze['instructions_read_before_geometry_authorship'])
    records += freeze['existing_raw_chain'] + freeze['protected_existing_v26_files'] + freeze['runtime_inventory']
    for pair in freeze['base_input_raw_pairs']:
        records.extend((pair['original'], pair['existing_raw']))
    for api in freeze['backend_selected_primary']:
        records.append(api['whole_file_pin'])
    for item in records:
        data = read(item['path'])
        assert len(data) == item['bytes'] and hashlib.sha256(data).hexdigest() == item['sha256'], item['path']
    actual_runtime = sorted(str(p.absolute()) for p in (ROOT / 'src/main').rglob('*') if p.is_file())
    assert actual_runtime == sorted(item['path'] for item in freeze['runtime_inventory']), 'Runtime additions/removals'
    assert freeze['actual_owner'] == OWNER
    return {'protected_records_checked': len(records), 'runtime_files': len(actual_runtime),
            'state_sha256': root_state_hash, 'scope': 'Existing frozen files and complete src/main inventory; not whole PC/repo'}


def author_to_blender(point):
    return [point[0], -point[2], point[1]]


def blender_to_author(point):
    return [point[0], point[2], -point[1]]


def triangle_key(ids):
    return min(tuple(ids[i:] + ids[:i]) for i in range(3))


def glb_readback(path, native):
    data = read(path)
    magic, version, total = struct.unpack_from('<4sII', data)
    assert magic == b'glTF' and version == 2 and total == len(data)
    offset, chunks = 12, {}
    while offset < len(data):
        size, kind = struct.unpack_from('<II', data, offset)
        offset += 8
        assert offset + size <= len(data) and kind not in chunks
        chunks[kind] = data[offset:offset + size]
        offset += size
    assert offset == len(data) and set(chunks) == {0x4e4f534a, 0x004e4942}
    document, binary = json.loads(chunks[0x4e4f534a]), chunks[0x004e4942]
    assert len(document['meshes']) == len(document['nodes']) == 1
    node = document['nodes'][0]
    assert node['mesh'] == 0 and 'matrix' not in node and 'children' not in node
    assert node.get('rotation', [0, 0, 0, 1]) == [0, 0, 0, 1]
    assert node.get('scale', [1, 1, 1]) == [1, 1, 1]
    translation = node.get('translation', [0, 0, 0])
    assert max(abs(a - b) for a, b in zip(translation, OWNER['origin'])) < 2e-6
    extras = node['extras']
    assert extras['owner_name'] == OWNER['name'] and extras['owner_uuid'] == OWNER['uuid']
    assert extras['source_sha256'] == sha(V26 / 'model/source-v02/silverfish-study.bbmodel')
    assert 'skins' not in document and 'animations' not in document
    primitives = document['meshes'][0]['primitives']
    assert len(primitives) == 1
    primitive = primitives[0]
    assert primitive.get('mode', 4) == 4 and not primitive.get('extensions')
    assert set(primitive['attributes']) == {'POSITION', 'NORMAL'}, 'No UV mapping claimed'
    def accessor(index):
        a = document['accessors'][index]
        assert 'sparse' not in a and not a.get('normalized', False)
        view = document['bufferViews'][a['bufferView']]
        assert view['buffer'] == 0
        component = {5126: ('f', 4), 5121: ('B', 1), 5123: ('H', 2), 5125: ('I', 4)}[a['componentType']]
        width = {'SCALAR': 1, 'VEC3': 3}[a['type']]
        size = component[1] * width
        stride = view.get('byteStride', size)
        start = view.get('byteOffset', 0) + a.get('byteOffset', 0)
        assert stride >= size and a.get('byteOffset', 0) + (a['count'] - 1) * stride + size <= view['byteLength']
        return [list(struct.unpack_from('<' + component[0] * width, binary, start + i * stride))
                for i in range(a['count'])]
    positions = accessor(primitive['attributes']['POSITION'])
    normals = accessor(primitive['attributes']['NORMAL'])
    indices = [row[0] for row in accessor(primitive['indices'])]
    assert len(normals) == len(positions) and len(indices) == 84 and all(0 <= i < len(positions) for i in indices)
    world = [[row[axis] + translation[axis] for axis in range(3)] for row in positions]
    mapping, errors = [], []
    for point in world:
        residuals = [length(sub(point, reference)) for reference in native['world_author_xyz']]
        index = min(range(len(residuals)), key=residuals.__getitem__)
        assert residuals[index] < 2e-6
        assert sum(value < 2e-6 for value in residuals) == 1
        mapping.append(index)
        errors.append(residuals[index])
    tri_ids = [[mapping[i] for i in indices[j:j + 3]] for j in range(0, len(indices), 3)]
    assert Counter(triangle_key(t) for t in tri_ids) == Counter(triangle_key(t) for t in native['loop_triangles'])
    normal_dots = []
    for j in range(0, len(indices), 3):
        ids = indices[j:j + 3]
        geometric = face_normal([world[i] for i in ids])
        for i in ids:
            agreement = dot(normals[i], geometric)
            assert agreement > 0.99999 and abs(length(normals[i]) - 1) < 2e-6
            normal_dots.append(agreement)
    return {'actual_glb_bytes': len(data), 'sha256': sha(path), 'vertex_rows': len(positions),
            'unique_author_vertices': len(set(mapping)), 'triangles': len(tri_ids),
            'actual_position_rows': positions, 'actual_normal_rows': normals, 'actual_index_buffer': indices,
            'actual_world_author_xyz': world, 'actual_triangle_source_ids': tri_ids,
            'actual_node': node, 'source_xyz_residual_max': max(errors), 'normal_agreement_min': min(normal_dots),
            'actual_backend_oriented_triangulation_preserved': True,
            'UV': 'Absent; not mapped/packed/texture approved', 'skin': 'Absent; metadata owner only, no skinning/rig pass'}


def main():
    args = argparse.ArgumentParser()
    args.add_argument('--root-state-read-sha256', required=True)
    args.add_argument('--root-go-file', required=True)
    options = args.parse_args(sys.argv[sys.argv.index('--') + 1:])
    freeze, plan, go = load(E / 'freeze.json'), load(E / 'plan.json'), load(options.root_go_file)
    assert Path(options.root_go_file).absolute().resolve().is_relative_to(E)
    assert go['scope'] == 'one_fixed_s1_native_glb_proof' and go['producer_sha256'] == sha(__file__)
    assert go['geometry_sha256'] == sha(Path(__file__).parent / 'geometry.py')
    assert go['freeze_sha256'] == sha(E / 'freeze.json') and go['plan_sha256'] == sha(E / 'plan.json')
    assert plan['producer_sha256'] == sha(__file__) and plan['geometry_sha256'] == go['geometry_sha256']
    before = guard(freeze, options.root_state_read_sha256)
    assert not OUTPUT.exists(), 'Never reuse a failed or successful output directory'
    import bpy
    from bpy_extras.object_utils import world_to_camera_view
    from mathutils import Vector
    assert bpy.app.version_string == '5.2.1 LTS' and bpy.app.build_hash.decode('ascii') == '9e2066aef7ef'
    OUTPUT.mkdir(parents=False, exist_ok=False)
    geometry = source()
    source_audit = audit(geometry['vertices_author_xyz'], geometry['faces'], OWNER['origin'])
    save(OUTPUT / 'source.json', geometry)
    save(OUTPUT / 'source-topology.json', source_audit)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    prior = load(V26 / 'model/n4/render-report.json')
    studio = prior['actual_common_studio']
    cameras = {c['view']: c for c in prior['captures'] if c['source'] == 'v26-source-v02'}
    assert set(cameras) == set(VIEWS)
    scene.render.engine = studio['engine']
    scene.render.resolution_x = scene.render.resolution_y = 768
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = 'PNG'
    scene.render.image_settings.color_mode = 'RGBA'
    scene.render.image_settings.color_depth = '8'
    scene.render.film_transparent = studio['transparent']
    scene.display_settings.display_device = 'sRGB'
    scene.view_settings.view_transform, scene.view_settings.look = studio['view'], studio['look']
    scene.view_settings.exposure, scene.view_settings.gamma = studio['exposure'], studio['gamma']
    for key, value in studio['eevee'].items():
        setattr(scene.eevee, key, value)
    scene.world = bpy.data.worlds.new('Frozen n4 world')
    scene.world.use_nodes = True
    background = scene.world.node_tree.nodes['Background']
    background.inputs['Color'].default_value = studio['world_rgba']
    background.inputs['Strength'].default_value = studio['world_strength']
    clay = bpy.data.materials.new('Frozen n4 clay')
    clay.use_nodes = True
    bsdf = clay.node_tree.nodes['Principled BSDF']
    for socket, value in [('Base Color', studio['material_rgba']), ('Roughness', studio['roughness']),
                          ('Metallic', studio['metallic']), (studio['specular_socket'], studio['specular']),
                          (studio['emission_socket'], studio['emission_rgba']), ('Emission Strength', 0.0), ('Alpha', 1.0)]:
        bsdf.inputs[socket].default_value = value
    lights = []
    for item in studio['lights']:
        data = bpy.data.lights.new(item['name'], item['type'])
        data.energy, data.size, data.shape = item['energy'], item['size'], item['shape']
        data.color = item['colour']
        obj = bpy.data.objects.new(item['name'], data)
        scene.collection.objects.link(obj)
        obj.location, obj.rotation_euler = item['location'], item['rotation']
        lights.append(obj)
    def studio_readback():
        return {'engine': scene.render.engine, 'view': scene.view_settings.view_transform,
                'look': scene.view_settings.look, 'exposure': scene.view_settings.exposure, 'gamma': scene.view_settings.gamma,
                'transparent': scene.render.film_transparent, 'eevee': {key: getattr(scene.eevee, key) for key in studio['eevee']},
                'world_rgba': list(background.inputs['Color'].default_value), 'world_strength': background.inputs['Strength'].default_value,
                'material_rgba': list(bsdf.inputs['Base Color'].default_value), 'roughness': bsdf.inputs['Roughness'].default_value,
                'metallic': bsdf.inputs['Metallic'].default_value, 'specular_socket': studio['specular_socket'],
                'specular': bsdf.inputs[studio['specular_socket']].default_value, 'emission_socket': studio['emission_socket'],
                'emission_rgba': list(bsdf.inputs[studio['emission_socket']].default_value),
                'material_nodes': sorted(node.bl_idname for node in clay.node_tree.nodes),
                'lights': [{'name': obj.name, 'type': obj.data.type, 'energy': obj.data.energy, 'size': obj.data.size,
                            'shape': obj.data.shape, 'colour': list(obj.data.color), 'location': list(obj.location),
                            'rotation': list(obj.rotation_euler)} for obj in lights]}
    assert studio_readback() == studio, 'Not the frozen actual n4 studio'
    def mesh_object(name, vertices, faces):
        pivot = Vector(author_to_blender(OWNER['origin']))
        mesh = bpy.data.meshes.new(name)
        mesh.from_pydata([Vector(author_to_blender(v)) - pivot for v in vertices], [], faces, shade_flat=True)
        assert not mesh.validate(), 'Backend repaired invalid mesh'
        mesh.update()
        mesh.calc_loop_triangles()
        assert [list(p.vertices) for p in mesh.polygons] == faces
        assert not mesh.uv_layers and not any(p.use_smooth for p in mesh.polygons)
        mesh.materials.append(clay)
        obj = bpy.data.objects.new(name, mesh)
        scene.collection.objects.link(obj)
        obj.location = pivot
        obj['owner_name'], obj['owner_uuid'] = OWNER['name'], OWNER['uuid']
        obj['source_sha256'] = sha(V26 / 'model/source-v02/silverfish-study.bbmodel')
        obj['ownership_scope'] = 'Inherited static owner/pivot metadata; no bones/skinning/moving-joint approval'
        return obj
    new = mesh_object('s1_closed_profile_proof', geometry['vertices_author_xyz'], geometry['faces'])
    bpy.context.view_layer.update()
    def native_readback(obj):
        mesh = obj.data
        mesh.calc_loop_triangles()
        world = [blender_to_author(obj.matrix_world @ v.co) for v in mesh.vertices]
        assert max(length(sub(a, b)) for a, b in zip(world, geometry['vertices_author_xyz'])) < 2e-6
        normals = [blender_to_author(p.normal) for p in mesh.polygons]
        assert min(dot(a, b['normal_author']) for a, b in zip(normals, source_audit['faces'])) > 0.99999
        return {'world_author_xyz': world, 'faces': [list(p.vertices) for p in mesh.polygons],
                'loop_triangles': [list(t.vertices) for t in mesh.loop_triangles],
                'loop_triangle_polygon_owners': [t.polygon_index for t in mesh.loop_triangles],
                'polygon_normals_author': normals, 'object_location': list(obj.location),
                'owner_name': obj['owner_name'], 'owner_uuid': obj['owner_uuid'], 'UV_layers': len(mesh.uv_layers)}
    native = native_readback(new)
    assert len(native['loop_triangles']) == 28
    save(OUTPUT / 'native-before-export.json', native)
    bpy.context.view_layer.objects.active = new
    new.select_set(True)
    bpy.ops.preferences.addon_enable(module='io_scene_gltf2')
    try:
        glb_path = write_path(OUTPUT / 's1.glb')
        result = bpy.ops.export_scene.gltf(filepath=str(glb_path), export_format='GLB', use_selection=True,
                    export_yup=True, export_normals=True, export_texcoords=False,
                    export_animations=False, export_extras=True)
        assert result == {'FINISHED'} and glb_path.is_file()
        glb = glb_readback(glb_path, native)
        save(OUTPUT / 'actual-glb-readback.json', glb)
    except Exception as error:
        save(OUTPUT / 'backend-failure.json', {'phase': 'GLB export/readback', 'type': type(error).__name__,
             'message': str(error), 'retry': False, 'GLB_native_approved': False})
        raise
    # Original four S1 cuboids are a frozen geometry control, not a new creature.
    oracle = load(V26 / 'evidence/v26-official-source-oracle-v02.json')
    old_objects = []
    for part in oracle['elements']:
        if part['uuid'] in freeze['s1_control_direct_owned_uuids']:
            vertices, faces = [], []
            for rows in part['faces'].values():
                face = []
                for row in rows:
                    point = row[:3]
                    if point not in vertices:
                        vertices.append(point)
                    face.append(vertices.index(point))
                faces.append(face)
            assert len(vertices) == 8 and len(faces) == 6
            audit(vertices, faces)
            old_objects.append(mesh_object('old_' + part['uuid'], vertices, faces))
    assert len(old_objects) == 4
    camera_data = bpy.data.cameras.new('Frozen seven n4 cameras')
    camera_data.type = 'ORTHO'
    camera = bpy.data.objects.new(camera_data.name, camera_data)
    scene.collection.objects.link(camera)
    scene.camera = camera
    captures = []
    for label, active in [('old_s1_four_volumes', old_objects), ('new_s1_closed_profile', [new])]:
        for obj in old_objects + [new]:
            obj.hide_render = obj not in active
        for view in VIEWS:
            fixed = cameras[view]
            camera.location, camera.rotation_euler = fixed['camera_location'], fixed['camera_rotation']
            camera_data.ortho_scale = fixed['ortho_scale']
            bpy.context.view_layer.update()
            assert list(camera.location) == fixed['camera_location'] and list(camera.rotation_euler) == fixed['camera_rotation']
            assert camera_data.ortho_scale == fixed['ortho_scale'] and studio_readback() == studio
            projected = [world_to_camera_view(scene, camera, obj.matrix_world @ v.co) for obj in active for v in obj.data.vertices]
            assert all(0.015 <= p.x <= 0.985 and 0.015 <= p.y <= 0.985 and p.z > 0 for p in projected)
            path = write_path(OUTPUT / (label + '-' + view + '.png'))
            scene.render.filepath = str(path)
            bpy.ops.render.render(write_still=True)
            assert path.is_file()
            image = bpy.data.images.load(str(path), check_existing=False)
            image_readback = {'size': list(image.size), 'channels': image.channels}
            assert image_readback == {'size': [768, 768], 'channels': 4}
            bpy.data.images.remove(image)
            captures.append({'source': label, 'view': view, 'path': str(path), 'sha256': sha(path),
                             'camera_location': list(camera.location), 'camera_rotation': list(camera.rotation_euler),
                             'ortho_scale': camera_data.ortho_scale, 'whole_creature': False,
                             'actual_image_readback': image_readback})
    for obj in old_objects:
        obj.hide_render = obj.hide_viewport = True
    new.hide_render = False
    scene['scope'] = 'One S1 form/backend proof, not whole creature/GeckoLib/runtime/rig/UV/fps approval'
    blend_path = write_path(OUTPUT / 's1.blend')
    bpy.ops.wm.save_as_mainfile(filepath=str(blend_path), check_existing=False)
    assert blend_path.is_file()
    bpy.ops.wm.open_mainfile(filepath=str(blend_path))
    bpy.context.view_layer.update()
    saved_new = bpy.data.objects['s1_closed_profile_proof']
    saved_native = native_readback(saved_new)
    assert saved_native == native, 'Actual saved native source/triangles/owner changed'
    after = guard(freeze, options.root_state_read_sha256)
    save(OUTPUT / 'report.json', {'schema': 'umr.single-closed-s1.actual-backend-form-proof.v1',
         'at': datetime.now(timezone.utc).isoformat(), 'producer_sha256': sha(__file__),
         'geometry_sha256': sha(Path(__file__).parent / 'geometry.py'), 'freeze_sha256': sha(E / 'freeze.json'),
         'plan_sha256': sha(E / 'plan.json'), 'root_go_sha256': sha(options.root_go_file),
         'backend': {'version': bpy.app.version_string, 'build': bpy.app.build_hash.decode('ascii')},
         'source_audit': source_audit, 'actual_native_save_reload': saved_native, 'actual_glb': glb,
         'blend_sha256': sha(blend_path), 'captures': captures, 'studio': studio,
         'before_guard': before, 'after_guard': after, 'existing_V26_and_spikes_unchanged': True,
         'representation_scope': 'Native mesh/GLB only; not BBmodel/GeckoLib cube codec/CSMESH1 runtime',
         'UVs': 'Absent intentionally; no surface/packing/density pass',
         'rig': 'Static inherited owner/origin only; no parent-child/moving-joint pass',
         'quality': 'Pending actual personal images; native validity alone is not form/style approval',
         'human': 'pending', 'runtime_promotion': 'blocked', 'Node_JVM_Java_Gradle_MC': False,
         'processes': {'Blender': 1, 'threads_requested': 2, 'parameter_sweep': False, 'retries': 0}})
    print('ONE_FIXED_S1_NATIVE_GLB_PROOF_DONE: actual images require separate review; no runtime promotion')


if __name__ == '__main__':
    main()
