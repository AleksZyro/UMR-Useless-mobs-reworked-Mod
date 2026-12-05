"""V25/V26 actual editor-source quads under frozen V25 diagnostic cameras."""
import json
import math
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from freeze_inputs import BASE,TARGET,sha,save


def main():
    import bpy
    from mathutils import Vector
    from bpy_extras.object_utils import world_to_camera_view
    frame=json.loads((BASE/'evidence/renders-geckolib-cpu-v02-report.json').read_text(encoding='utf8'))
    olddoc=json.loads((BASE/'model/silverfish-study.bbmodel').read_text(encoding='utf8'))
    cpu=json.loads((BASE/'evidence/geckolib-render-math-v03.json').read_text(encoding='utf8'))
    oldoracle=json.loads((TARGET/'evidence/v25-official-source-oracle-v01.json').read_text(encoding='utf8'))
    neworacle=json.loads((TARGET/'evidence/v26-official-source-oracle-v02.json').read_text(encoding='utf8'))
    assert oldoracle['source_sha256']==sha(BASE/'model/silverfish-study.bbmodel')==cpu['input_sha256']['bbmodel']
    assert neworacle['source_sha256']==sha(TARGET/'model/source-v02/silverfish-study.bbmodel')
    ownerlists={}
    def walk(nodes,parent=None):
        for n in nodes:
            if isinstance(n,str):ownerlists.setdefault(parent,[]).append(n)
            else:walk(n['children'],n['name'])
    walk(olddoc['outliner'])
    actual=cpu['diagnostic_poses']['rest']['render'];byid={c['uuid']:c for c in oldoracle['elements']}
    max_xyz=max_uv=0
    for span in actual['cube_spans']:
        uid=ownerlists[span['bone']][span['cube_index']]
        official=byid[uid]
        rows=actual['vertices_xyz_uv'][span['start']:span['end']]
        for i,face in enumerate(span['quad_directions']):
            expected=official['faces'][face]
            for row in rows[i*4:i*4+4]:
                nearest=min(expected,key=lambda p:sum((row[a]*16-p[a])**2 for a in range(3)))
                max_xyz=max(max_xyz,*(abs(row[a]*16-nearest[a]) for a in range(3)))
                max_uv=max(max_uv,*(abs(row[a+3]-nearest[a+3]) for a in range(2)))
    assert max_xyz<2e-5 and max_uv<2e-7, 'Historical V25 XYZUV/source mapping mismatch'
    cams={c['view']:c for c in frame['captures'] if c['pose']=='rest' and c['material']=='clay'}
    assert set(cams)=={'front','left','right','rear','top','underside','perspective'}
    output=TARGET/'model/renders-source-v02';assert not output.exists()
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene=bpy.context.scene
    try:scene.render.engine='BLENDER_EEVEE_NEXT'
    except TypeError:scene.render.engine='BLENDER_EEVEE'
    scene.render.resolution_x=scene.render.resolution_y=768
    scene.render.resolution_percentage=100;scene.render.film_transparent=True
    scene.view_settings.view_transform='Standard'
    scene.world=bpy.data.worlds.new('Frozen V25 controlled diagnostic world');scene.world.use_nodes=True
    scene.world.node_tree.nodes['Background'].inputs['Color'].default_value=(.35,.35,.35,1)
    scene.world.node_tree.nodes['Background'].inputs['Strength'].default_value=.65
    clay=bpy.data.materials.new('Neutral matched V25 whole form study');clay.use_nodes=True
    bsdf=clay.node_tree.nodes.get('Principled BSDF');bsdf.inputs['Base Color'].default_value=tuple(frame['clay_rgba']);bsdf.inputs['Roughness'].default_value=.9
    camera_data=bpy.data.cameras.new('Exact frozen V25 orthographic camera');camera_data.type='ORTHO'
    camera=bpy.data.objects.new(camera_data.name,camera_data);scene.collection.objects.link(camera);scene.camera=camera
    centre=Vector(frame['bounds_centre'])
    for name,offset,power in frame['lighting']:
        light=bpy.data.lights.new(name,'AREA');light.energy=power;light.shape='DISK';light.size=24
        obj=bpy.data.objects.new(name,light);scene.collection.objects.link(obj);obj.location=centre+Vector(offset)
        obj.rotation_euler=(centre-obj.location).to_track_quat('-Z','Y').to_euler()
    objects=[];captures=[];mesh_error=uv_error=0;all_geometry={}
    output.mkdir(parents=True,exist_ok=False)
    for label,oracle in [('v25-source-control',oldoracle),('v26-source-v02',neworacle)]:
        for obj in objects:obj.hide_render=True
        objects=[];geometry=[]
        for part in oracle['elements']:
            rows=[r for face in part['faces'].values() for r in face]
            points=[(r[0],-r[2],r[1]) for r in rows]
            for i in range(0,len(rows),4):
                p=[Vector(v) for v in points[i:i+4]]
                edges=[p[(k+1)%4]-p[k] for k in range(4)]
                assert all(abs(edges[k].dot(edges[(k+1)%4]))<2e-4 for k in range(4)), 'Crossed face'
                assert edges[0].cross(edges[1]).length>1e-9
            mesh=bpy.data.meshes.new(label+'-'+part['name']);mesh.from_pydata(points,[],[tuple(range(i,i+4)) for i in range(0,len(rows),4)]);mesh.update()
            layer=mesh.uv_layers.new(name='ActualOfficialEditorXYZUV')
            for poly in mesh.polygons:
                for loop in poly.loop_indices:
                    i=mesh.loops[loop].vertex_index;layer.data[loop].uv=(rows[i][3],1-rows[i][4])
                    uv_error=max(uv_error,abs(layer.data[loop].uv.x-rows[i][3]),abs(layer.data[loop].uv.y-(1-rows[i][4])))
            for i,v in enumerate(mesh.vertices):mesh_error=max(mesh_error,*(abs(v.co[a]-points[i][a]) for a in range(3)))
            obj=bpy.data.objects.new(mesh.name,mesh);scene.collection.objects.link(obj);mesh.materials.append(clay);objects.append(obj)
            geometry.append({'uuid':part['uuid'],'name':part['name'],'rig_bone':part['rig_bone'],'blender_XYZUV':[list(p)+[r[3],1-r[4]] for p,r in zip(points,rows)]})
        all_geometry[label]=geometry
        for view,fixed in cams.items():
            camera.location=fixed['camera_location'];camera.rotation_euler=fixed['camera_rotation'];camera_data.ortho_scale=fixed['ortho_scale']
            bpy.context.view_layer.update()
            projection=[world_to_camera_view(scene,camera,obj.matrix_world@v.co) for obj in objects for v in obj.data.vertices]
            assert all(.015<=p.x<=.985 and .015<=p.y<=.985 and p.z>0 for p in projection),'Clipped complete source'
            path=output/f'{label}-clay-{view}.png';scene.render.filepath=str(path);bpy.ops.render.render(write_still=True)
            captures.append({'path':str(path),'sha256':sha(path),'source':label,'material':'clay','pose':'source rest, no Java pose producer','view':view,'camera_location':list(camera.location),'camera_rotation':list(camera.rotation_euler),'ortho_scale':camera_data.ortho_scale,'frame':[768,768]})
    assert mesh_error<2e-6 and uv_error<2e-7
    # Protected part corners are exactly identical in source-oracle output.
    oldparts={p['uuid']:p for p in oldoracle['elements']};protected=[p for p in neworacle['elements'] if p['uuid'] in oldparts]
    assert len(protected)==63 and all(p==oldparts[p['uuid']] for p in protected)
    report={'schema':'silverfish.v26.source-render.v1','script_sha256':sha(__file__),'v25_source_sha256':oldoracle['source_sha256'],'v26_source_sha256':neworacle['source_sha256'],'old_frozen_camera_report_sha256':sha(BASE/'evidence/renders-geckolib-cpu-v02-report.json'),'source_oracle_hashes':{'v25':sha(TARGET/'evidence/v25-official-source-oracle-v01.json'),'v26':sha(TARGET/'evidence/v26-official-source-oracle-v02.json')},'historical_actual_V25_rest_XYZUV_control':{'capture_sha256':sha(BASE/'evidence/geckolib-render-math-v03.json'),'max_xyz_author_error':max_xyz,'max_uv_error':max_uv,'scope':'Existing historical V25 capture compared to actually executed official editor source transform/UV; no newly executed V26 Java/GeckoLib pose parity'},'actual_mesh_xyz_readback_max_error':mesh_error,'actual_uv_readback_max_error':uv_error,'protected_whole_source_parts_exact':63,'source_rest_geometry':all_geometry,'captures':captures,'lighting':frame['lighting'],'bounds_centre':frame['bounds_centre'],'blender_version':bpy.app.version_string,'form_approved':False,'reference_camera_fit':False,'Java_Gradle_client_executed':False,'runtime_written':False,'surface_status':'No mapped V26 surface approval; old UV/pixels diagnostic only'}
    save(TARGET/'evidence/source-render-v02.json',report)
    print('V26_SOURCE_CLAY_COMPLETE captures=14 seven_matched_views_each actual_editor_XYZUV no_fresh_Java')


if __name__=='__main__':main()
