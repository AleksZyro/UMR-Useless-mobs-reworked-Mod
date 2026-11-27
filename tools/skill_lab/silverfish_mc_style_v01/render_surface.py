"""Read existing exact compact native scene; change only owned atlas and UVs."""
import hashlib
import json
from pathlib import Path

ROOT=Path(__file__).resolve().parents[3]
OUT=ROOT/'Modelle/Exports/umr-studio/corrupted-silverfish/mc-style-v01-20261013'


def sha(path): return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def load(path): return json.loads(path.read_text(encoding='utf8'))


def main():
    import bpy
    from bpy_extras.object_utils import world_to_camera_view
    folder=OUT/'surface/renders'; assert not folder.exists()
    baseline=load(OUT/'evidence/render-report.json')
    native=next(r for r in baseline['native_readbacks'] if r['variant']=='compact')
    assert sha(native['path'])==native['sha256']
    oracle=load(OUT/'surface/editor-oracle.json')
    assert oracle['source_sha256']==sha(OUT/'surface/silverfish-body-paint.bbmodel')
    binding=load(OUT/'evidence/input-binding.json')
    for row in binding['inputs']+binding['runtime_guard']: assert sha(row['path'])==row['sha256']
    bpy.ops.wm.open_mainfile(filepath=native['path'])
    scene=bpy.context.scene; camera=scene.camera
    old_positions={o.name:[list(v.co) for v in o.data.vertices] for o in bpy.data.objects if o.type=='MESH'}
    assert len(old_positions)==71
    max_xyz_error=max_uv_error=0
    for part in oracle['elements']:
        obj=bpy.data.objects['part_'+part['uuid']]
        rows=[row for face in part['faces'].values() for row in face]
        for i,v in enumerate(obj.data.vertices):
            point=[rows[i][0],-rows[i][2],rows[i][1]]
            max_xyz_error=max(max_xyz_error,*(abs(v.co[a]-point[a]) for a in range(3)))
        layer=obj.data.uv_layers.active
        for poly in obj.data.polygons:
            for loop in poly.loop_indices:
                row=rows[obj.data.loops[loop].vertex_index]
                expected=(row[3],1-row[4]); layer.data[loop].uv=expected
                max_uv_error=max(max_uv_error,*(abs(layer.data[loop].uv[a]-expected[a]) for a in range(2)))
    assert max_xyz_error<2e-6 and max_uv_error<2e-7
    material=bpy.data.objects['part_'+oracle['elements'][0]['uuid']].data.materials[0]
    nodes,links=material.node_tree.nodes,material.node_tree.links
    tex=next(n for n in nodes if n.bl_idname=='ShaderNodeTexImage')
    output=next(n for n in nodes if n.bl_idname=='ShaderNodeOutputMaterial')
    unlit=next(n for n in nodes if n.bl_idname=='ShaderNodeEmission')
    lit=next(n for n in nodes if n.bl_idname=='ShaderNodeBsdfPrincipled')
    atlas_path=OUT/'surface/silverfish-body-paint.png'
    atlas=bpy.data.images.load(str(atlas_path)); atlas.colorspace_settings.name='sRGB'; atlas.pack()
    tex.image=atlas
    assert tex.interpolation=='Closest'
    folder.mkdir(); captures=[]
    for control in [c for c in baseline['captures'] if c['variant']=='compact']:
        camera.location=control['camera_location']; camera.rotation_euler=control['camera_rotation']; camera.data.ortho_scale=control['ortho_scale']
        scene.render.resolution_x=scene.render.resolution_y=control['size']
        for link in list(output.inputs['Surface'].links): links.remove(link)
        links.new(lit.outputs['BSDF'] if control['mode']=='lit' else unlit.outputs['Emission'],output.inputs['Surface'])
        bpy.context.view_layer.update()
        projection=[world_to_camera_view(scene,camera,obj.matrix_world@v.co) for obj in bpy.data.objects if obj.type=='MESH' for v in obj.data.vertices]
        assert all(.01<=p.x<=.99 and .01<=p.y<=.99 and p.z>0 for p in projection)
        path=folder/f"paint-{control['mode']}-{control['view']}.png"
        scene.render.filepath=str(path); bpy.ops.render.render(write_still=True)
        captures.append({**control,'variant':'paint','path':str(path),'sha256':sha(path),'baseline_path':control['path'],
                         'baseline_sha256':control['sha256']})
    def geometry():
        return {o.name:{'vertices':[list(v.co) for v in o.data.vertices], 'faces':[list(p.vertices) for p in o.data.polygons],
                        'uv':[list(v.uv) for v in o.data.uv_layers.active.data]}
                for o in bpy.data.objects if o.type=='MESH'}
    before=geometry(); assert all(before[n]['vertices']==v for n,v in old_positions.items())
    scene.render.resolution_x=scene.render.resolution_y=768
    saved=folder/'paint.blend'; bpy.ops.wm.save_as_mainfile(filepath=str(saved),check_existing=False)
    bpy.ops.wm.open_mainfile(filepath=str(saved)); after=geometry(); assert after==before
    loaded=bpy.data.images.get(atlas_path.name); assert loaded and loaded.packed_file
    assert hashlib.sha256(bytes(loaded.packed_file.data)).hexdigest()==sha(atlas_path)
    for row in binding['inputs']+binding['runtime_guard']: assert sha(row['path'])==row['sha256']
    report={'schema':'silverfish.body-paint.actual-render.v1','script_sha256':sha(__file__), 'source_native_sha256':native['sha256'],
            'input_oracle_sha256':sha(OUT/'surface/editor-oracle.json'),'paint_report_sha256':sha(OUT/'surface/paint-report.json'),
            'saved_native':str(saved),'saved_native_sha256':sha(saved),'native_xyz_faces_uv_exact_save_reload':True,
            'native_geometry_unchanged_from_compact':True,'actual_editor_xyz_error':max_xyz_error,'actual_uv_error':max_uv_error,
            'packed_texture_sha256':sha(atlas_path),'native_readback':after,'captures':captures,'blender_version':bpy.app.version_string,
            'runtime_files_unchanged':len(binding['runtime_guard']),'form_surface_runtime_approved':False}
    with (OUT/'surface/render-report.json').open('x',encoding='utf8') as f: json.dump(report,f,indent=2)
    print('BODY_SURFACE_ACTUAL_COMPLETE captures=9 saved_native_reload_exact geometry_crystals_unchanged')


if __name__=='__main__': main()
