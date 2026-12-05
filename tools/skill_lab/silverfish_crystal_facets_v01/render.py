"""Native primitive gate, then fixed-camera crystal comparison; never game export."""
import hashlib
import json
import math
from pathlib import Path

ROOT=Path(__file__).resolve().parents[3]
BASE=ROOT/'Modelle/Exports/umr-studio/corrupted-silverfish/mc-profile-v02-20261013'
OUT=ROOT/'Modelle/Exports/umr-studio/corrupted-silverfish/crystal-facet-probe-v01-20261013'

def load(p): return json.loads(Path(p).read_text(encoding='utf8'))
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def save(p,value):
    with p.open('x',encoding='utf8') as stream: json.dump(value,stream,indent=2)
def native(p): return (p[0],-p[2],p[1])


def snapshot():
    import bpy
    result={}
    for obj in bpy.data.objects:
        if obj.type!='MESH': continue
        mesh=obj.data; mesh.calc_loop_triangles()
        result[obj.name]={'vertices':[list(v.co) for v in mesh.vertices],
            'faces':[list(p.vertices) for p in mesh.polygons],
            'uv':[list(v.uv) for v in mesh.uv_layers.active.data],
            'loop_vertices':[l.vertex_index for l in mesh.loops],
            'triangles':[{'vertices':list(t.vertices),'loops':list(t.loops),'face':t.polygon_index,'area':t.area} for t in mesh.loop_triangles],
            'flat':all(not p.use_smooth for p in mesh.polygons),
            'world_matrix':[list(row) for row in obj.matrix_world],
            'owner_metadata_only':obj.get('rig_bone_metadata_only')}
    return result


def add_part(part,mat):
    import bpy
    mesh=bpy.data.meshes.new(part['name'])
    mesh.from_pydata([native(p) for p in part['author_vertices']],[],[f['indices'] for f in part['faces']]); mesh.update()
    uv=mesh.uv_layers.new(name='PlanarProjectedCrystalUV')
    for polygon,face in zip(mesh.polygons,part['faces']):
        polygon.use_smooth=False
        assert list(polygon.vertices)==face['indices']
        for loop,coords in zip(polygon.loop_indices,face['uv']): uv.data[loop].uv=(coords[0],1-coords[1])
    mesh.materials.append(mat)
    obj=bpy.data.objects.new(part['name'],mesh); bpy.context.scene.collection.objects.link(obj)
    obj['rig_bone_metadata_only']=part['owner']; obj['source_name']=part['name']
    return obj


def packed_texture():
    import bpy
    expected=sha(OUT/'model/crystal-probe.png')
    assert any(i.packed_file and hashlib.sha256(bytes(i.packed_file.data)).hexdigest()==expected for i in bpy.data.images)
    return expected


def check_native(part,row):
    xyz=max(abs(a-b) for p,q in zip(part['author_vertices'],row['vertices']) for a,b in zip(native(p),q))
    assert xyz<3e-6 and len(row['vertices'])==12 and row['faces']==[f['indices'] for f in part['faces']]
    coords=[(uv[0],1-uv[1]) for face in part['faces'] for uv in face['uv']]
    uv_error=max(abs(a-b) for p,q in zip(coords,row['uv']) for a,b in zip(p,q))
    assert uv_error<1e-7 and row['flat'] and len(row['triangles'])==20
    assert all(t['area']>1e-8 and set(t['vertices'])<=set(row['faces'][t['face']]) for t in row['triangles'])
    # Convex closed volume validated again from the actual read-back float vertices.
    vertices=row['vertices']; edges={}; volume=0; planarity=0
    def sub(a,b): return [x-y for x,y in zip(a,b)]
    def dot(a,b): return sum(x*y for x,y in zip(a,b))
    def cross(a,b): return [a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]]
    for face in row['faces']:
        p=[vertices[i] for i in face]; n=cross(sub(p[1],p[0]),sub(p[2],p[0])); length=math.sqrt(dot(n,n)); assert length>1e-8
        n=[v/length for v in n]; planarity=max(planarity,abs(dot(n,sub(p[3],p[0]))))
        assert all(dot(n,sub(v,p[0]))<3e-6 for v in vertices)
        for a,b in zip(face,face[1:]+face[:1]): edges[a,b]=edges.get((a,b),0)+1
    for triangle in row['triangles']:
        a,b,c=[vertices[i] for i in triangle['vertices']]; volume+=dot(a,cross(b,c))/6
    assert planarity<3e-6 and volume>0 and all(n==1 and edges.get((b,a))==1 for (a,b),n in edges.items())
    assert len(vertices)-len(edges)//2+len(row['faces'])==2
    return {'XYZ_error':xyz,'UV_error':uv_error,'planarity_error':planarity,'signed_volume':volume,
            'actual_triangles':20,'vertices':12,'closed_opposed_edges':True,'outward_convex':True}


def reserve(row,point):
    import mathutils
    p=mathutils.Vector(native(point)); values=[]
    for face in row['faces']:
        a,b,c=[mathutils.Vector(row['vertices'][i]) for i in face[:3]]
        n=(b-a).cross(c-a).normalized(); values.append(-(p-a).dot(n))
    return min(values)


def main():
    import bpy
    from bpy_extras.object_utils import world_to_camera_view
    folder=OUT/'renders'; assert not folder.exists()
    binding=load(OUT/'evidence/input-binding.json')
    for row in binding['inputs']+binding['runtime_guard']: assert sha(row['path'])==row['sha256']
    diagnostic=load(OUT/'model/crystal-probe.json'); source=load(BASE/'surface-v2/render-report.json')
    assert sha(source['native_path'])==source['native_sha256']
    folder.mkdir()
    # First actual supported native artifact. No whole-model extension before reload passes.
    bpy.ops.wm.read_factory_settings(use_empty=True)
    mat=bpy.data.materials.new('Native crystal first artifact'); mat.use_nodes=True
    tex=mat.node_tree.nodes.new('ShaderNodeTexImage'); tex.interpolation='Closest'
    tex.image=bpy.data.images.load(str(OUT/'model/crystal-probe.png')); tex.image.colorspace_settings.name='sRGB'; tex.image.pack()
    add_part(diagnostic['meshes'][0],mat); before=snapshot()
    path=folder/'primitive.blend'; bpy.ops.wm.save_as_mainfile(filepath=str(path),check_existing=False); bpy.ops.wm.open_mainfile(filepath=str(path))
    assert snapshot()==before; primitive_audit=check_native(diagnostic['meshes'][0],snapshot()[diagnostic['meshes'][0]['name']]); packed_texture()
    save(OUT/'evidence/primitive-readback.json',{'script_sha256':sha(__file__),'path':str(path),'sha256':sha(path),
        'save_reload_exact':True,'native_readback':snapshot(),'audit':primitive_audit,'target':'Blender native only'})
    print('FIRST_NATIVE_CRYSTAL_GATE_PASS',flush=True)
    captures=[]; saves=[]; controls=source['captures']; baseline_readback=None
    for variant in ('baseline','faceted'):
        bpy.ops.wm.open_mainfile(filepath=source['native_path']); scene=bpy.context.scene; camera=scene.camera
        mat=next(o for o in bpy.data.objects if o.type=='MESH').data.materials[0]
        if variant=='baseline': baseline_readback=snapshot()
        else:
            for uid in diagnostic['removed_source_uuids']: bpy.data.objects.remove(bpy.data.objects['part_'+uid],do_unlink=True)
            for part in diagnostic['meshes']: add_part(part,mat)
            tex=next(n for n in mat.node_tree.nodes if n.bl_idname=='ShaderNodeTexImage')
            tex.image=bpy.data.images.load(str(OUT/'model/crystal-probe.png')); tex.image.colorspace_settings.name='sRGB'; tex.image.pack()
            assert tex.interpolation=='Closest'
            protected={n:r for n,r in baseline_readback.items() if n not in {'part_'+uid for uid in diagnostic['removed_source_uuids']}}
            assert len(protected)==63 and all(snapshot()[n]==r for n,r in protected.items())
        meshes=[o for o in bpy.data.objects if o.type=='MESH']; assert len(meshes)==(69 if variant=='baseline' else 65)
        clay=bpy.data.materials.new('Matched neutral crystal control'); clay.use_nodes=True
        bsdf=clay.node_tree.nodes.get('Principled BSDF'); bsdf.inputs['Base Color'].default_value=(.45,.45,.45,1)
        bsdf.inputs['Roughness'].default_value=.85; bsdf.inputs['Metallic'].default_value=0; bsdf.inputs['Specular IOR Level'].default_value=0
        nodes,links=mat.node_tree.nodes,mat.node_tree.links
        output=next(n for n in nodes if n.bl_idname=='ShaderNodeOutputMaterial')
        lit=next(n for n in nodes if n.bl_idname=='ShaderNodeBsdfPrincipled'); unlit=next(n for n in nodes if n.bl_idname=='ShaderNodeEmission')
        scheduled=[('clay',c) for c in controls if c['mode']=='unlit']
        if variant=='faceted': scheduled += [(c['mode'],c) for c in controls]
        for mode,control in scheduled:
            scene.view_layers[0].material_override=clay if mode=='clay' else None
            for link in list(output.inputs['Surface'].links): links.remove(link)
            links.new(lit.outputs['BSDF'] if mode=='lit' else unlit.outputs['Emission'],output.inputs['Surface'])
            camera.location=control['camera_location']; camera.rotation_euler=control['camera_rotation']; camera.data.ortho_scale=control['ortho_scale']
            scene.render.resolution_x=scene.render.resolution_y=control['size']; bpy.context.view_layer.update()
            points=[world_to_camera_view(scene,camera,o.matrix_world@v.co) for o in meshes for v in o.data.vertices]
            assert all(.01<=p.x<=.99 and .01<=p.y<=.99 and p.z>0 for p in points)
            path=folder/f'{variant}-{mode}-{control["view"]}.png'; scene.render.filepath=str(path); bpy.ops.render.render(write_still=True)
            captures.append({**control,'variant':variant,'mode':mode,'path':str(path),'sha256':sha(path),'all_vertices_in_frame':True})
        before=snapshot(); path=folder/(variant+'.blend')
        bpy.ops.wm.save_as_mainfile(filepath=str(path),check_existing=False); bpy.ops.wm.open_mainfile(filepath=str(path))
        assert before==snapshot()
        saves.append({'variant':variant,'path':str(path),'sha256':sha(path),'save_reload_exact':True,'native_readback':snapshot()})
        if variant=='faceted': packed_texture()
    actual=saves[-1]['native_readback']; audits=[check_native(p,actual[p['name']]) for p in diagnostic['meshes']]
    witnesses=[]
    for w,p in zip([w for w in load(BASE/'evidence/construction.json')['attachment_witnesses'] if 'crystal' in w['connection']],diagnostic['meshes']):
        reserves=[reserve(actual['part_'+w['body_part']],w['point']),reserve(actual[p['name']],w['point'])]
        assert min(reserves)>.1
        witnesses.append({'connection':w['connection'],'point':w['point'],'native_body_crystal_reserves':reserves})
    assert sum(len(r['faces']) for r in actual.values())==398
    assert sum(len(r['triangles']) for r in actual.values())==796
    for row in binding['inputs']+binding['runtime_guard']: assert sha(row['path'])==row['sha256']
    save(OUT/'evidence/render-report.json',{'script_sha256':sha(__file__),'captures':captures,'native_saved':saves,
        'primitive_gate':primitive_audit,'new_native_audits':audits,'actual_attachment_witnesses':witnesses,
        'protected_native_objects_exact':63,'actual_quad_faces':398,'actual_triangles':796,'new_crystal_geometric_vertices':24,
        'blender_version':bpy.app.version_string,'runtime_files_unchanged':len(binding['runtime_guard']),
        'static_owner_metadata_only':True,'game_export':False,'continuous_motion_FPS':False,'human_form_approval':False})
    print('CRYSTAL_NATIVE_COMPARISON_COMPLETE captures=23 save_reload=3 protected=63 quads=398 actual_triangles=796',flush=True)


if __name__=='__main__': main()
