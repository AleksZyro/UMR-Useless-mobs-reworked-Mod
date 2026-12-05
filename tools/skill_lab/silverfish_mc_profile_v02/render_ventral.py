"""Actual nine-view mapped check of the saved second surface, geometry fixed."""
import hashlib
import json
from pathlib import Path

ROOT=Path(__file__).resolve().parents[3]
OUT=ROOT/'Modelle/Exports/umr-studio/corrupted-silverfish/mc-profile-v02-20261013'
def load(p): return json.loads(Path(p).read_text(encoding='utf8'))
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def main():
    import bpy
    folder=OUT/'surface-v2/renders'; assert not folder.exists()
    baseline=load(OUT/'evidence/render-report.json'); saved=next(r for r in baseline['native_saved'] if r['variant']=='profile')
    assert sha(saved['path'])==saved['sha256']
    oracle=load(OUT/'surface-v2/editor-oracle.json'); assert oracle['source_sha256']==sha(OUT/'surface-v2/silverfish-profile.bbmodel')
    bpy.ops.wm.open_mainfile(filepath=saved['path']); scene=bpy.context.scene; camera=scene.camera
    before={o.name:[list(v.co) for v in o.data.vertices] for o in bpy.data.objects if o.type=='MESH'}
    for part in oracle['elements']:
        obj=bpy.data.objects['part_'+part['uuid']]; rows=[r for face in part['faces'].values() for r in face]
        assert max(abs(obj.data.vertices[i].co[a]-[r[0],-r[2],r[1]][a]) for i,r in enumerate(rows) for a in range(3))<3e-6
        for poly in obj.data.polygons:
            for loop in poly.loop_indices:
                row=rows[obj.data.loops[loop].vertex_index]; obj.data.uv_layers.active.data[loop].uv=(row[3],1-row[4])
    mat=next(o for o in bpy.data.objects if o.type=='MESH').data.materials[0]
    nodes,links=mat.node_tree.nodes,mat.node_tree.links
    atlas_path=OUT/'surface-v2/silverfish-profile.png'; atlas=bpy.data.images.load(str(atlas_path)); atlas.colorspace_settings.name='sRGB'; atlas.pack()
    next(n for n in nodes if n.bl_idname=='ShaderNodeTexImage').image=atlas
    output=next(n for n in nodes if n.bl_idname=='ShaderNodeOutputMaterial')
    unlit=next(n for n in nodes if n.bl_idname=='ShaderNodeEmission'); lit=next(n for n in nodes if n.bl_idname=='ShaderNodeBsdfPrincipled')
    folder.mkdir(); captures=[]; scene.view_layers[0].material_override=None
    for control in [c for c in baseline['captures'] if c['variant']=='profile' and c['mode']!='clay']:
        for link in list(output.inputs['Surface'].links): links.remove(link)
        links.new(lit.outputs['BSDF'] if control['mode']=='lit' else unlit.outputs['Emission'],output.inputs['Surface'])
        camera.location=control['camera_location']; camera.rotation_euler=control['camera_rotation']; camera.data.ortho_scale=control['ortho_scale']
        scene.render.resolution_x=scene.render.resolution_y=control['size']
        path=folder/f"surface-{control['mode']}-{control['view']}.png"; scene.render.filepath=str(path)
        bpy.ops.render.render(write_still=True)
        captures.append({**control,'path':str(path),'sha256':sha(path),'baseline_path':control['path'],'baseline_sha256':control['sha256']})
    def geometry():
        return {o.name:{'vertices':[list(v.co) for v in o.data.vertices],'faces':[list(p.vertices) for p in o.data.polygons],
                        'uv':[list(uv.uv) for uv in o.data.uv_layers.active.data]} for o in bpy.data.objects if o.type=='MESH'}
    snap=geometry(); assert all(v['vertices']==before[n] for n,v in snap.items())
    path=folder/'surface.blend'; bpy.ops.wm.save_as_mainfile(filepath=str(path),check_existing=False); bpy.ops.wm.open_mainfile(filepath=str(path))
    assert snap==geometry()
    packed=bpy.data.images.get(atlas_path.name+'.001') or bpy.data.images.get(atlas_path.name)
    assert any(i.packed_file and hashlib.sha256(bytes(i.packed_file.data)).hexdigest()==sha(atlas_path) for i in bpy.data.images)
    binding=load(OUT/'evidence/input-binding.json')
    for row in binding['inputs']+binding['runtime_guard']: assert sha(row['path'])==row['sha256']
    with (OUT/'surface-v2/render-report.json').open('x',encoding='utf8') as stream:
        json.dump({'script_sha256':sha(__file__),'captures':captures,'native_path':str(path),'native_sha256':sha(path),
                   'native_XYZ_faces_UV_save_reload_exact':True,'native_XYZ_unchanged':True,'native_readback':snap,
                   'packed_texture_sha256':sha(atlas_path),'runtime_files_unchanged':len(binding['runtime_guard']),
                   'form_surface_runtime_approved':False},stream,indent=2)
    print('VENTRAL_ACTUAL_RENDER_COMPLETE captures=9 native_saved_reloaded=1')


if __name__=='__main__': main()
