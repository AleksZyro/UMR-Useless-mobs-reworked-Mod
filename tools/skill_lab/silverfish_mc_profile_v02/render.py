"""Render both actual whole cuboid geometries, fixed prior studio/cameras."""
import hashlib
import json
from pathlib import Path

ROOT=Path(__file__).resolve().parents[3]
BASE=ROOT/'Modelle/Exports/umr-studio/corrupted-silverfish/mc-style-v01-20261013'
OUT=ROOT/'Modelle/Exports/umr-studio/corrupted-silverfish/mc-profile-v02-20261013'
def load(p): return json.loads(Path(p).read_text(encoding='utf8'))
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def save(p,value):
    with p.open('x',encoding='utf8') as stream: json.dump(value,stream,indent=2)


def main():
    import bpy
    from bpy_extras.object_utils import world_to_camera_view
    output=OUT/'renders'; assert not output.exists()
    binding=load(OUT/'evidence/input-binding.json')
    for row in binding['inputs']+binding['runtime_guard']: assert sha(row['path'])==row['sha256']
    old_report=load(BASE/'surface/render-report.json')
    assert sha(old_report['saved_native'])==old_report['saved_native_sha256']
    oracle=load(OUT/'evidence/editor-oracle.json')
    assert oracle['source_sha256']==sha(OUT/'model/silverfish-profile.bbmodel')
    controls=old_report['captures']; output.mkdir()
    captures=[]; saved=[]
    for variant in ('baseline','profile'):
        bpy.ops.wm.open_mainfile(filepath=old_report['saved_native'])
        scene=bpy.context.scene; camera=scene.camera
        mat=next(o for o in bpy.data.objects if o.type=='MESH').data.materials[0]
        if variant=='profile':
            for obj in list(bpy.data.objects):
                if obj.type=='MESH': bpy.data.objects.remove(obj,do_unlink=True)
            for part in oracle['elements']:
                rows=[r for face in part['faces'].values() for r in face]
                mesh=bpy.data.meshes.new(part['uuid']); mesh.from_pydata([(r[0],-r[2],r[1]) for r in rows],[],[tuple(range(i,i+4)) for i in range(0,len(rows),4)]); mesh.update()
                uv=mesh.uv_layers.new(name='ActualEditorUV')
                for poly in mesh.polygons:
                    poly.use_smooth=False
                    for loop in poly.loop_indices:
                        row=rows[mesh.loops[loop].vertex_index]; uv.data[loop].uv=(row[3],1-row[4])
                obj=bpy.data.objects.new('part_'+part['uuid'],mesh); scene.collection.objects.link(obj); mesh.materials.append(mat)
                obj['rig_bone_metadata_only']=part['rig_bone']; obj['source_name']=part['name']
            atlas=bpy.data.images.load(str(OUT/'model/silverfish-profile.png')); atlas.colorspace_settings.name='sRGB'; atlas.pack()
            next(n for n in mat.node_tree.nodes if n.bl_idname=='ShaderNodeTexImage').image=atlas
        meshes=[o for o in bpy.data.objects if o.type=='MESH']
        assert len(meshes)==(71 if variant=='baseline' else 69)
        clay=bpy.data.materials.new('Common neutral profile control'); clay.use_nodes=True
        bsdf=clay.node_tree.nodes.get('Principled BSDF'); bsdf.inputs['Base Color'].default_value=(.45,.45,.45,1)
        bsdf.inputs['Roughness'].default_value=.85; bsdf.inputs['Metallic'].default_value=0; bsdf.inputs['Specular IOR Level'].default_value=0
        nodes,links=mat.node_tree.nodes,mat.node_tree.links
        out=next(n for n in nodes if n.bl_idname=='ShaderNodeOutputMaterial')
        lit=next(n for n in nodes if n.bl_idname=='ShaderNodeBsdfPrincipled')
        unlit=next(n for n in nodes if n.bl_idname=='ShaderNodeEmission')
        scheduled=[('clay',c) for c in controls if c['mode']=='unlit']
        if variant=='profile': scheduled += [(c['mode'],c) for c in controls]
        for mode,control in scheduled:
            scene.view_layers[0].material_override=clay if mode=='clay' else None
            for link in list(out.inputs['Surface'].links): links.remove(link)
            links.new(lit.outputs['BSDF'] if mode=='lit' else unlit.outputs['Emission'],out.inputs['Surface'])
            camera.location=control['camera_location']; camera.rotation_euler=control['camera_rotation']; camera.data.ortho_scale=control['ortho_scale']
            scene.render.resolution_x=scene.render.resolution_y=control['size']
            bpy.context.view_layer.update()
            points=[world_to_camera_view(scene,camera,o.matrix_world@v.co) for o in meshes for v in o.data.vertices]
            assert all(.01<=p.x<=.99 and .01<=p.y<=.99 and p.z>0 for p in points)
            path=output/f"{variant}-{mode}-{control['view']}.png"
            scene.render.filepath=str(path); bpy.ops.render.render(write_still=True)
            captures.append({'variant':variant,'mode':mode,'view':control['view'],'size':control['size'],
                'path':str(path),'sha256':sha(path),'camera_location':list(camera.location),'camera_rotation':list(camera.rotation_euler),
                'ortho_scale':camera.data.ortho_scale,'all_vertices_in_frame':True})
        def geometry():
            return {o.name:{'vertices':[list(v.co) for v in o.data.vertices], 'faces':[list(p.vertices) for p in o.data.polygons],
                            'uv':[list(uv.uv) for uv in o.data.uv_layers.active.data]}
                    for o in bpy.data.objects if o.type=='MESH'}
        before=geometry(); path=output/(variant+'.blend')
        bpy.ops.wm.save_as_mainfile(filepath=str(path),check_existing=False); bpy.ops.wm.open_mainfile(filepath=str(path))
        assert before==geometry()
        atlas_path=BASE/'surface/silverfish-body-paint.png' if variant=='baseline' else OUT/'model/silverfish-profile.png'
        image=bpy.data.images[atlas_path.name]; assert image.packed_file
        assert hashlib.sha256(bytes(image.packed_file.data)).hexdigest()==sha(atlas_path)
        saved.append({'variant':variant,'path':str(path),'sha256':sha(path),'native_geometry_uv_readback':geometry(),
                       'save_reload_exact':True,'packed_texture_sha256':sha(atlas_path)})
    for row in binding['inputs']+binding['runtime_guard']: assert sha(row['path'])==row['sha256']
    save(OUT/'evidence/render-report.json',{'script_sha256':sha(__file__),'oracle_sha256':sha(OUT/'evidence/editor-oracle.json'),
        'source_native_sha256':old_report['saved_native_sha256'],'captures':captures,'native_saved':saved,
        'blender_version':bpy.app.version_string,'unchanged_runtime_files':len(binding['runtime_guard']),
        'static_owner_metadata_only':True,'actual_continuous_motion_client_fps':False,'form_surface_approved':False})
    print('PROFILE_ACTUAL_RENDER_COMPLETE captures='+str(len(captures))+' native_saved_reloaded=2')


if __name__=='__main__': main()
