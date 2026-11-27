"""Mapped local native source, before/after geometry and Action preservation."""
import hashlib
import importlib.util
import json
from pathlib import Path
import sys

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT/'Modelle/Exports/umr-studio/corrupted-silverfish/mc-surface-v05-20261013'
BASE = OUT.parent/'mc-fit-hurt-v04-20261013'
spec = importlib.util.spec_from_file_location('preserved_motion_helpers', ROOT/'tools/skill_lab/silverfish_mc_fit_v03/motion.py')
motion = importlib.util.module_from_spec(spec); spec.loader.exec_module(motion)
load, sha, save, probe = motion.load, motion.sha, motion.save, motion.probe


def check_bound(row):
    path = Path(row['path'])
    if path.resolve() != (ROOT/'docs/UMR_ACTIVE_PROJECT_STATE.md').resolve():
        assert sha(path) == row['sha256'], str(path)
        return
    # Separately inspected concurrent Ozelot v304 prefix. Keep the original
    # read binding: reconstruct its complete older bytes, never silently rehash.
    raw = path.read_bytes()
    assert sha(path) == '50c0caced7507f08cf1d3292b80fbe1673d4fcd6dc145270126081e2377daddb'
    start, end = raw.index(b'## Ozelot: v304'), raw.index(b'## Ozelot: v303')
    assert hashlib.sha256(raw[:start]+raw[end:]).hexdigest() == row['sha256']


def main():
    import bpy
    from bpy_extras.anim_utils import action_get_channelbag_for_slot
    from bpy_extras.object_utils import world_to_camera_view
    folder = OUT/'renders'; assert not folder.exists()
    binding = load(OUT/'evidence/read-binding.json')
    surface = load(OUT/'evidence/surface.json')
    for row in binding['inputs']+surface['runtime_guard']:
        check_bound(row)
    prior = load(BASE/'motion-v2/report.json')
    assert sha(prior['native_path']) == prior['native_sha256']
    oracle = load(OUT/'evidence/editor-oracle.json')
    assert oracle['source_sha256'] == sha(OUT/'model/silverfish-surface.bbmodel')
    doc = load(OUT/'model/silverfish-surface.bbmodel'); clips = probe.clip_source(doc)
    old_oracle = load(OUT.parent/'mc-fit-v03-20261013/evidence/editor-oracle.json')
    old_parts = {p['uuid']: p for p in old_oracle['elements']}
    assert all([r[:3] for rows in p['faces'].values() for r in rows] ==
               [r[:3] for rows in old_parts[p['uuid']]['faces'].values() for r in rows] for p in oracle['elements'])
    bpy.ops.wm.open_mainfile(filepath=prior['native_path']); scene = bpy.context.scene
    meshes = {p['uuid']: bpy.data.objects['part_'+p['uuid']] for p in doc['elements']}
    owners = {n: bpy.data.objects['owner_'+n] for n in motion.bones(doc)}

    def actions():
        return {n: {'parent': o.parent.name if o.parent else None, 'location': list(o.location),
            'mode': o.rotation_mode, 'curves': [{'axis': c.array_index, 'keys': [[*k.co, k.interpolation] for k in c.keyframe_points]}
                for c in action_get_channelbag_for_slot(o.animation_data.action, o.animation_data.action_slot).fcurves]}
            for n, o in owners.items()}

    def snapshot(uv=True):
        return {uid: {'vertices': [list(v.co) for v in o.data.vertices], 'faces': [list(p.vertices) for p in o.data.polygons],
            'world': [list(row) for row in o.matrix_world],
            **({'uv': [list(item.uv) for item in o.data.uv_layers.active.data]} if uv else {})} for uid, o in meshes.items()}

    def pose(name, seconds):
        if name:
            probe.frame(scene, clips[name], seconds)
        else:
            scene.frame_set(0)
        bpy.context.view_layer.update()
        return {uid: [motion.author(o.matrix_world@v.co) for v in o.data.vertices] for uid, o in meshes.items()}

    schedule = [(None, 0), ('walk', .25), ('walk', .75), ('hurt', .1), ('hurt', .175), ('hurt', .3), ('death', 1)]
    previous_poses = [pose(*p) for p in schedule]
    pose(None, 0); before = snapshot(False); previous_actions = actions()
    maximum_uv_error = 0.
    for part in oracle['elements']:
        obj = meshes[part['uuid']]; rows = [r for face in part['faces'].values() for r in face]
        assert max(abs(obj.data.vertices[i].co[a]-[r[0], -r[2], r[1]][a]) for i, r in enumerate(rows) for a in range(3)) < 3e-6
        for polygon in obj.data.polygons:
            for loop in polygon.loop_indices:
                row = rows[obj.data.loops[loop].vertex_index]
                obj.data.uv_layers.active.data[loop].uv = row[3], 1-row[4]
                actual = obj.data.uv_layers.active.data[loop].uv
                maximum_uv_error = max(maximum_uv_error, abs(actual.x-row[3]), abs(actual.y-(1-row[4])))
    assert maximum_uv_error < 1e-7 and before == snapshot(False)
    mat = next(iter(meshes.values())).data.materials[0]
    nodes, links = mat.node_tree.nodes, mat.node_tree.links
    atlas_path = OUT/'texture/silverfish-surface.png'
    atlas = bpy.data.images.load(str(atlas_path)); atlas.colorspace_settings.name = 'sRGB'; atlas.pack()
    tex = next(n for n in nodes if n.bl_idname == 'ShaderNodeTexImage')
    tex.image = atlas
    assert tex.interpolation == 'Closest'
    output = next(n for n in nodes if n.bl_idname == 'ShaderNodeOutputMaterial')
    unlit = next(n for n in nodes if n.bl_idname == 'ShaderNodeEmission')
    lit = next(n for n in nodes if n.bl_idname == 'ShaderNodeBsdfPrincipled')
    assert [pose(*p) for p in schedule] == previous_poses and actions() == previous_actions
    pose(None, 0)
    controls = [c for c in load(OUT.parent/'mc-fit-v03-20261013/evidence/render-report.json')['captures']
                if c['variant'] == 'fit' and c['mode'] != 'clay']
    assert len(controls) == 9
    folder.mkdir(); captures = []; scene.view_layers[0].material_override = None
    for control in controls:
        assert sha(control['path']) == control['sha256']
        for link in list(output.inputs['Surface'].links): links.remove(link)
        links.new(lit.outputs['BSDF'] if control['mode'] == 'lit' else unlit.outputs['Emission'], output.inputs['Surface'])
        scene.camera.location = control['camera_location']; scene.camera.rotation_euler = control['camera_rotation']
        scene.camera.data.ortho_scale = control['ortho_scale']
        scene.render.resolution_x = scene.render.resolution_y = control['size']
        bpy.context.view_layer.update()
        frame = [world_to_camera_view(scene, scene.camera, o.matrix_world@v.co) for o in meshes.values() for v in o.data.vertices]
        assert all(.01 < p.x < .99 and .01 < p.y < .99 and p.z > 0 for p in frame)
        path = folder/f'surface-{control["mode"]}-{control["view"]}.png'
        scene.render.filepath = str(path); bpy.ops.render.render(write_still=True)
        captures.append({**control, 'path': str(path), 'sha256': sha(path), 'baseline_path': control['path'], 'baseline_sha256': control['sha256']})
    snap = snapshot(); path = folder/'surface-rig.blend'
    scene.frame_start, scene.frame_end = 0, 1082
    bpy.ops.wm.save_as_mainfile(filepath=str(path), check_existing=False); bpy.ops.wm.open_mainfile(filepath=str(path))
    scene = bpy.context.scene
    meshes = {uid: bpy.data.objects['part_'+uid] for uid in meshes}
    owners = {n: bpy.data.objects['owner_'+n] for n in owners}
    assert snap == snapshot() and previous_actions == actions()
    assert [pose(*p) for p in schedule] == previous_poses
    assert any(i.packed_file and hashlib.sha256(bytes(i.packed_file.data)).hexdigest() == sha(atlas_path) for i in bpy.data.images)
    for row in binding['inputs']+surface['runtime_guard']:
        check_bound(row)
    save(OUT/'evidence/render-report.json', {'script_sha256': sha(__file__), 'captures': captures,
        'native_path': str(path), 'native_sha256': sha(path), 'atlas_sha256': sha(atlas_path),
        'actual_editor_XYZ_exact_to_v03': True, 'native_geometry_and_actions_preserved': True,
        'save_reload_geometry_UV_actions_exact': True, 'exact_pose_checks': [{'clip': n, 'seconds': t} for n, t in schedule],
        'native_uv_max_error_to_editor': maximum_uv_error, 'native_readback': snap,
        'runtime_guard_count': len(surface['runtime_guard']), 'blender': bpy.app.version_string,
        'state_sha256_at_render': sha(ROOT/'docs/UMR_ACTIVE_PROJECT_STATE.md'),
        'scope': 'Native mapped texture test and seven preserved sampled poses; not new dense rig/client/FPS or visual approval'})
    print('SURFACE_V05_NATIVE_DONE views=9 preserved_poses=7 all_actions_exact=true', flush=True)


if __name__ == '__main__': main()
