"""Actual mapped source/compact comparison; fixed cameras, no texture painting."""
import hashlib
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT/'Modelle/Exports/umr-studio/corrupted-silverfish/mc-style-v01-20261013'
BASE = ROOT/'Modelle/Exports/umr-studio/corrupted-silverfish/icefire-v26-body-profile-20261013'


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def load(p):
    return json.loads(p.read_text(encoding='utf8'))


def save(p, value):
    with p.open('x', encoding='utf8') as stream:
        json.dump(value, stream, indent=2)


def main():
    import bpy
    from bpy_extras.object_utils import world_to_camera_view
    output = OUT/'renders'
    assert not output.exists(), 'Never overwrite renders'
    binding = load(OUT/'evidence/input-binding.json')
    for row in binding['inputs']+binding['runtime_guard']:
        assert sha(row['path']) == row['sha256'], 'Changed protected input/runtime'
    old = load(BASE/'evidence/v26-official-source-oracle-v02.json')
    new = load(OUT/'evidence/compact-editor-oracle.json')
    assert old['source_sha256'] == sha(OUT/'model/source.bbmodel')
    assert new['source_sha256'] == sha(OUT/'model/silverfish-compact.bbmodel')
    rows = load(OUT/'evidence/atlas-report.json')['faces']
    face_rows = {(r['cube_uuid'], r['face']): r for r in rows}
    max_fraction_error = 0
    for a, b in zip(old['elements'], new['elements']):
        assert a['uuid'] == b['uuid'] and a['rig_bone'] == b['rig_bone']
        for face in a['faces']:
            r = face_rows[a['uuid'], face]
            for x, y in zip(a['faces'][face], b['faces'][face]):
                assert x[:3] == y[:3], 'Actual editor geometry changed'
                for axis, index in ((0, 3), (1, 4)):
                    old_size, new_size = (256, 256)[axis], (256, 128)[axis]
                    old_pixel = x[index]*old_size-r['old_uv'][axis]
                    new_pixel = y[index]*new_size-r['new_uv'][axis]
                    max_fraction_error = max(max_fraction_error, abs(old_pixel-new_pixel))
    assert max_fraction_error < 1e-6
    frame = load(BASE/'model/n4/render-report.json')
    cameras = {c['view']: c for c in frame['captures'] if c['source'] == 'v26-source-v02'}
    assert set(cameras) == {'front', 'left', 'right', 'rear', 'top', 'underside', 'perspective'}
    output.mkdir()
    captures, readbacks = [], []
    for label, oracle, atlas_path in [('source', old, OUT/'model/source-atlas.png'), ('compact', new, OUT/'model/compact-atlas.png')]:
        bpy.ops.wm.read_factory_settings(use_empty=True)
        scene = bpy.context.scene
        scene.render.engine = 'BLENDER_EEVEE'
        scene.render.resolution_x = scene.render.resolution_y = 768
        scene.render.resolution_percentage = 100
        scene.render.film_transparent = False
        scene.view_settings.view_transform = 'Standard'
        scene.view_settings.look = 'None'
        scene.view_settings.exposure = 0
        scene.view_settings.gamma = 1
        scene.eevee.taa_render_samples = 64
        scene.eevee.use_fast_gi = False
        scene.eevee.use_raytracing = False
        world = bpy.data.worlds.new('Fixed neutral world'); world.use_nodes = True
        scene.world = world
        world.node_tree.nodes['Background'].inputs['Color'].default_value = (.12, .12, .12, 1)
        world.node_tree.nodes['Background'].inputs['Strength'].default_value = .5
        atlas = bpy.data.images.load(str(atlas_path)); atlas.colorspace_settings.name = 'sRGB'; atlas.pack()
        mat = bpy.data.materials.new('Owned atlas nearest unlit'); mat.use_nodes = True
        nodes, links = mat.node_tree.nodes, mat.node_tree.links; nodes.clear()
        tex = nodes.new('ShaderNodeTexImage'); tex.image = atlas; tex.interpolation = 'Closest'; tex.extension = 'EXTEND'
        unlit = nodes.new('ShaderNodeEmission'); unlit.inputs['Strength'].default_value = 1
        lit = nodes.new('ShaderNodeBsdfPrincipled'); lit.inputs['Roughness'].default_value = .85
        lit.inputs['Metallic'].default_value = 0; lit.inputs['Specular IOR Level'].default_value = 0
        output_node = nodes.new('ShaderNodeOutputMaterial')
        links.new(tex.outputs['Color'], unlit.inputs['Color']); links.new(tex.outputs['Color'], lit.inputs['Base Color'])
        links.new(unlit.outputs['Emission'], output_node.inputs['Surface'])
        objects = []
        for part in oracle['elements']:
            source_rows = [row for face in part['faces'].values() for row in face]
            vertices = [(r[0], -r[2], r[1]) for r in source_rows]
            mesh = bpy.data.meshes.new(part['uuid']); mesh.from_pydata(vertices, [], [tuple(range(i, i+4)) for i in range(0, len(vertices), 4)]); mesh.update()
            layer = mesh.uv_layers.new(name='ActualEditorUV')
            for polygon in mesh.polygons:
                polygon.use_smooth = False
                for loop in polygon.loop_indices:
                    row = source_rows[mesh.loops[loop].vertex_index]
                    layer.data[loop].uv = (row[3], 1-row[4])
            obj = bpy.data.objects.new('part_'+part['uuid'], mesh); scene.collection.objects.link(obj)
            obj['rig_bone_metadata_only'] = part['rig_bone']; obj['source_name'] = part['name']
            mesh.materials.append(mat); objects.append(obj)
        assert len(objects) == 71 and sum(len(o.data.polygons) for o in objects) == 426
        camera_data = bpy.data.cameras.new('Fixed V26 camera'); camera_data.type = 'ORTHO'
        camera = bpy.data.objects.new('Fixed V26 camera', camera_data); scene.collection.objects.link(camera); scene.camera = camera
        for value in frame['actual_common_studio']['lights']:
            light = bpy.data.lights.new(value['name'], 'AREA'); light.energy = value['energy']; light.size = value['size']; light.shape = value['shape']
            obj = bpy.data.objects.new(value['name'], light); scene.collection.objects.link(obj)
            obj.location = value['location']; obj.rotation_euler = value['rotation']
        modes = [('unlit', view, 768) for view in cameras]+[('lit', 'perspective', 768), ('unlit-distance', 'perspective', 256)]
        for mode, view, size in modes:
            fixed = cameras[view]
            camera.location = fixed['camera_location']; camera.rotation_euler = fixed['camera_rotation']; camera_data.ortho_scale = fixed['ortho_scale']
            scene.render.resolution_x = scene.render.resolution_y = size
            for link in list(output_node.inputs['Surface'].links):
                links.remove(link)
            links.new(lit.outputs['BSDF'] if mode == 'lit' else unlit.outputs['Emission'], output_node.inputs['Surface'])
            bpy.context.view_layer.update()
            projected = [world_to_camera_view(scene, camera, obj.matrix_world@v.co) for obj in objects for v in obj.data.vertices]
            assert all(.01 <= p.x <= .99 and .01 <= p.y <= .99 and p.z > 0 for p in projected), 'Clipped model'
            path = output/f'{label}-{mode}-{view}.png'
            scene.render.filepath = str(path); bpy.ops.render.render(write_still=True)
            captures.append({'path': str(path), 'sha256': sha(path), 'variant': label, 'mode': mode, 'view': view,
                             'camera_location': list(camera.location), 'camera_rotation': list(camera.rotation_euler),
                             'ortho_scale': camera_data.ortho_scale, 'size': size, 'all_vertices_in_frame': True})
        def actual_geometry():
            return {o.name: {'vertices': [list(v.co) for v in o.data.vertices],
                             'polygons': [list(p.vertices) for p in o.data.polygons],
                             'uv': [list(v.uv) for v in o.data.uv_layers.active.data]}
                    for o in bpy.data.objects if o.type == 'MESH'}
        before = actual_geometry()
        scene.render.resolution_x = scene.render.resolution_y = 768
        blend = output/f'{label}.blend'
        bpy.ops.wm.save_as_mainfile(filepath=str(blend), check_existing=False)
        bpy.ops.wm.open_mainfile(filepath=str(blend))
        after = actual_geometry()
        assert before == after, 'Saved native XYZUV/faces changed'
        images = [i for i in bpy.data.images if i.name.endswith('atlas.png')]
        assert len(images) == 1 and images[0].packed_file
        assert hashlib.sha256(bytes(images[0].packed_file.data)).hexdigest() == sha(atlas_path), 'Packed atlas changed'
        readbacks.append({'variant': label, 'path': str(blend), 'sha256': sha(blend), 'native_XYZUV_faces': after,
                          'save_reload_exact': True, 'packed_atlas_sha256': sha(atlas_path)})
    for row in binding['inputs']+binding['runtime_guard']:
        assert sha(row['path']) == row['sha256'], 'Changed protected input/runtime'
    save(OUT/'evidence/render-report.json', {'schema': 'minecraft-style.atlas-source-render.v1', 'script_sha256': sha(__file__),
         'source_oracle_sha256': sha(BASE/'evidence/v26-official-source-oracle-v02.json'),
         'compact_oracle_sha256': sha(OUT/'evidence/compact-editor-oracle.json'),
         'camera_report_sha256': sha(BASE/'model/n4/render-report.json'), 'actual_editor_source_XYZ_exact': True,
         'actual_editor_texel_coordinate_max_error': max_fraction_error, 'captures': captures, 'native_readbacks': readbacks,
         'blender_version': bpy.app.version_string, 'unlit_sampling': 'sRGB Closest, opaque assigned surfaces, no mipmap guarantee',
         'distance_scope': 'Actual 256px native render, not resized image and not a calibrated gameplay distance',
         'rig_animation': 'Source keyframes retained in bbmodel; these native scenes are static, owner metadata only',
         'source_parts': 71, 'quads': 426, 'triangles': 852, 'runtime_files_unchanged': len(binding['runtime_guard']),
         'form_surface_runtime_quality_approved': False})
    print('ACTUAL_ATLAS_COMPARISON_COMPLETE captures=18 native_saved_reloaded=2 runtime_unchanged')


if __name__ == '__main__':
    main()
