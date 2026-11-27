"""Matched native comparison from installed editor's actual cube/UV output."""
import hashlib
import importlib.util
import json
from pathlib import Path

ROOT=Path(__file__).resolve().parents[3]
BASE=ROOT/'Modelle/Exports/umr-studio/corrupted-silverfish/mc-profile-v02-20261013'
OUT=ROOT/'Modelle/Exports/umr-studio/corrupted-silverfish/mc-fit-v03-20261013'
HELPER=ROOT/'tools/skill_lab/silverfish_crystal_facets_v01/render.py'
spec=importlib.util.spec_from_file_location('native_readback_helpers',HELPER); helpers=importlib.util.module_from_spec(spec); spec.loader.exec_module(helpers)
snapshot,reserve=helpers.snapshot,helpers.reserve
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
    oracle=load(OUT/'evidence/editor-oracle.json'); old_oracle=load(BASE/'surface-v2/editor-oracle.json')
    assert oracle['source_sha256']==sha(OUT/'model/silverfish-fit.bbmodel')
    changed=set(load(OUT/'evidence/construction.json')['changed_uuids']); assert len(changed)==6
    controls=load(BASE/'surface-v2/render-report.json'); assert sha(controls['native_path'])==controls['native_sha256']
    source_actual={p['uuid']:p for p in old_oracle['elements']}
    for p in oracle['elements']:
        if p['uuid'] not in changed: assert p==source_actual[p['uuid']]
    output.mkdir(); captures=[]; saved=[]; original=None
    for variant in ('baseline','fit'):
        bpy.ops.wm.open_mainfile(filepath=controls['native_path']); scene=bpy.context.scene; camera=scene.camera
        mat=next(o for o in bpy.data.objects if o.type=='MESH').data.materials[0]
        if variant=='baseline': original=snapshot()
        else:
            for part in oracle['elements']:
                if part['uuid'] not in changed: continue
                rows=[r for face in part['faces'].values() for r in face]
                mesh=bpy.data.meshes.new('fit_'+part['uuid']); mesh.from_pydata([(r[0],-r[2],r[1]) for r in rows],[],[tuple(range(i,i+4)) for i in range(0,len(rows),4)]); mesh.update()
                uv=mesh.uv_layers.new(name='ActualInstalledEditorUV')
                for poly in mesh.polygons:
                    poly.use_smooth=False
                    for loop in poly.loop_indices:
                        row=rows[mesh.loops[loop].vertex_index]; uv.data[loop].uv=(row[3],1-row[4])
                obj=bpy.data.objects['part_'+part['uuid']]; obj.data=mesh; mesh.materials.append(mat)
            current=snapshot()
            assert all(current[n]==r for n,r in original.items() if n.removeprefix('part_') not in changed)
        meshes=[o for o in bpy.data.objects if o.type=='MESH']; assert len(meshes)==69
        clay=bpy.data.materials.new('Matched cuboid fit control'); clay.use_nodes=True
        bsdf=clay.node_tree.nodes.get('Principled BSDF'); bsdf.inputs['Base Color'].default_value=(.45,.45,.45,1)
        bsdf.inputs['Roughness'].default_value=.85; bsdf.inputs['Metallic'].default_value=0; bsdf.inputs['Specular IOR Level'].default_value=0
        nodes,links=mat.node_tree.nodes,mat.node_tree.links
        out=next(n for n in nodes if n.bl_idname=='ShaderNodeOutputMaterial')
        lit=next(n for n in nodes if n.bl_idname=='ShaderNodeBsdfPrincipled'); unlit=next(n for n in nodes if n.bl_idname=='ShaderNodeEmission')
        scheduled=[('clay',c) for c in controls['captures'] if c['mode']=='unlit']
        if variant=='fit': scheduled += [(c['mode'],c) for c in controls['captures']]
        for mode,control in scheduled:
            scene.view_layers[0].material_override=clay if mode=='clay' else None
            for link in list(out.inputs['Surface'].links): links.remove(link)
            links.new(lit.outputs['BSDF'] if mode=='lit' else unlit.outputs['Emission'],out.inputs['Surface'])
            camera.location=control['camera_location']; camera.rotation_euler=control['camera_rotation']; camera.data.ortho_scale=control['ortho_scale']
            scene.render.resolution_x=scene.render.resolution_y=control['size']; bpy.context.view_layer.update()
            points=[world_to_camera_view(scene,camera,o.matrix_world@v.co) for o in meshes for v in o.data.vertices]
            assert all(.01<=p.x<=.99 and .01<=p.y<=.99 and p.z>0 for p in points)
            path=output/f'{variant}-{mode}-{control["view"]}.png'; scene.render.filepath=str(path); bpy.ops.render.render(write_still=True)
            captures.append({**control,'variant':variant,'mode':mode,'path':str(path),'sha256':sha(path),'all_vertices_in_frame':True})
        before=snapshot(); path=output/(variant+'.blend'); bpy.ops.wm.save_as_mainfile(filepath=str(path),check_existing=False); bpy.ops.wm.open_mainfile(filepath=str(path)); assert before==snapshot()
        assert any(i.packed_file and hashlib.sha256(bytes(i.packed_file.data)).hexdigest()==sha(BASE/'surface-v2/silverfish-profile.png') for i in bpy.data.images)
        saved.append({'variant':variant,'path':str(path),'sha256':sha(path),'save_reload_exact':True,'actual_readback':snapshot()})
    actual=saved[-1]['actual_readback']; construction=load(OUT/'evidence/construction.json'); joints=[]; internal=[]
    for witness in construction['joint_witnesses']:
        values=[reserve(actual['part_'+s['part']],witness['point']) for s in witness['sides']]
        assert min(values)>=.1-3e-6
        assert max(abs(a-b['reserve']) for a,b in zip(values,witness['sides']))<3e-6
        joints.append({**witness,'actual_reserves':values})
    for witness in construction['internal_witnesses']:
        values=[reserve(actual['part_'+uid],witness['point']) for uid in witness['parts']]; assert min(values)>.1
        internal.append({**witness,'actual_reserves':values})
    assert sum(len(r['faces']) for r in actual.values())==414 and sum(len(r['triangles']) for r in actual.values())==828
    for row in binding['inputs']+binding['runtime_guard']: assert sha(row['path'])==row['sha256']
    save(OUT/'evidence/render-report.json',{'script_sha256':sha(__file__),'helper_sha256':sha(HELPER),'captures':captures,'native_saved':saved,
        'actual_joint_witnesses':joints,'actual_internal_witnesses':internal,'protected_native_objects':63,
        'quads':414,'actual_triangles':828,'blender':bpy.app.version_string,'runtime_files_unchanged':len(binding['runtime_guard']),
        'static_owner_metadata_only':True,'source_texture_diagnostic_not_rebound':True,'animation_client_FPS_human_pass':False})
    print('CUBOID_FIT_NATIVE_DONE captures=23 readbacks=2 protected=63 joint_points=11 internal_points=4',flush=True)


if __name__=='__main__': main()
