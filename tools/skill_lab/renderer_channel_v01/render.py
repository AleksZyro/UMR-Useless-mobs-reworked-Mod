"""Render actual CPU vertex captures, not a live Minecraft/animation-controller view."""
import hashlib
import json
from pathlib import Path
import sys
import bpy
from mathutils import Vector

ROOT=Path(__file__).resolve().parents[3]
OUT=ROOT/'docs/research/iceandfire-corpus-20261011/renderer-channel-audit-20261013'

def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def world(v):return (v[0]*16,-v[2]*16,v[1]*16)
def aim(o,p):o.rotation_euler=(Vector(p)-o.location).to_track_quat('-Z','Y').to_euler()
def emission(name,color=None,image=None):
    m=bpy.data.materials.new(name);m.use_nodes=True;n=m.node_tree.nodes;n.clear()
    e=n.new('ShaderNodeEmission');o=n.new('ShaderNodeOutputMaterial');m.node_tree.links.new(e.outputs[0],o.inputs['Surface'])
    if image:
        t=n.new('ShaderNodeTexImage');t.image=image;t.interpolation='Closest';m.node_tree.links.new(t.outputs['Color'],e.inputs['Color'])
    else:e.inputs['Color'].default_value=color
    return m

def main():
    dest=OUT/'renders';dest.mkdir()
    captures=[]
    for name,labels in [('nested',['rest','mixed-100','mixed-200']),
                        ('silverfish',['rest','walk-1','hurt-2','death-2','death-4'])]:
        source=OUT/f'{name}-rendered.json';data=json.loads(source.read_bytes())
        points=[world(v) for label in labels for v in data['diagnostic_poses'][label]['render']['vertices_xyz_uv']]
        lo=[min(p[i] for p in points) for i in range(3)];hi=[max(p[i] for p in points) for i in range(3)]
        centre=[(a+b)/2 for a,b in zip(lo,hi)];size=max(b-a for a,b in zip(lo,hi))
        for label in labels:
            bpy.ops.wm.read_factory_settings(use_empty=True);scene=bpy.context.scene
            scene.render.engine='BLENDER_EEVEE';scene.render.resolution_x=scene.render.resolution_y=512;scene.render.resolution_percentage=100
            scene.view_settings.view_transform='Standard';scene.render.film_transparent=False
            scene.world=bpy.data.worlds.new('Neutral');scene.world.use_nodes=True
            scene.world.node_tree.nodes['Background'].inputs[0].default_value=(.075,.085,.10,1)
            image=None
            if name=='silverfish':image=bpy.data.images.load(str(ROOT/'src/main/mobs/endermite/resources/assets/usless_mobs/textures/entity/silverfish_v06.png'))
            mats=[emission('Owned atlas',image=image)] if image else [emission('Parent',(.8,.34,.08,1)),emission('Child',(.05,.65,.75,1))]
            capture=data['diagnostic_poses'][label]['render'];raw=capture['vertices_xyz_uv']
            verts=[world(v) for v in raw];faces=[tuple(range(i,i+4)) for i in range(0,len(verts),4)]
            mesh=bpy.data.meshes.new('Actual GeckoLib emitted quads');mesh.from_pydata(verts,[],faces);mesh.update()
            obj=bpy.data.objects.new('Actual captured XYZUV',mesh);scene.collection.objects.link(obj)
            for m in mats:mesh.materials.append(m)
            uv=mesh.uv_layers.new(name='Actual normalized UV')
            for poly in mesh.polygons:
                for li in poly.loop_indices:
                    v=raw[mesh.loops[li].vertex_index];uv.data[li].uv=(v[3],1-v[4])
                if not image:poly.material_index=0 if poly.index<6 else 1
            # Exact readback of positions/UV; not a source of expected values.
            error=max(abs(mesh.vertices[i].co[a]-verts[i][a]) for i in range(len(verts)) for a in range(3))
            assert error<1e-5
            camera=bpy.data.objects.new('Fixed diagnostic camera',bpy.data.cameras.new('Fixed diagnostic camera'))
            scene.collection.objects.link(camera);scene.camera=camera;camera.data.type='ORTHO';camera.data.ortho_scale=size*1.65
            camera.location=Vector(centre)+Vector((1.5,-2,1.25))*size;aim(camera,centre)
            path=dest/f'{name}-{label}.png';assert not path.exists();scene.render.filepath=str(path)
            bpy.ops.render.render(write_still=True)
            captures.append({'path':str(path.relative_to(ROOT)),'sha256':sha(path),'capture_sha256':sha(source),
                             'pose':label,'mesh_readback_max_error':error,'camera_location':list(camera.location),
                             'camera_rotation':list(camera.rotation_euler),'ortho_scale':camera.data.ortho_scale,
                             'scope':'actual emitted quad geometry, emission material, no client/controller or GPU-normal parity'})
    with (OUT/'render-report.json').open('x',encoding='utf8') as f:json.dump(captures,f,indent=2)
    print('RENDERED_CHANNEL_IMAGES_COMPLETE',len(captures))

if __name__=='__main__':main()
