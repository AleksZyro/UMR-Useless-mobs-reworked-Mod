"""Render actual sequential GeckoLib output with unchanged UVs/atlas; no client claim."""
import importlib.util
import json
from pathlib import Path
import bpy
from mathutils import Vector

ROOT=Path(__file__).resolve().parents[2]
OUT=ROOT/'Modelle/Exports/umr-studio/corrupted-silverfish/mc-death-curl-v08-20261013'
spec=importlib.util.spec_from_file_location('render_helpers',ROOT/'tools/skill_lab/renderer_channel_v01/render.py')
h=importlib.util.module_from_spec(spec);spec.loader.exec_module(h)


def main():
    captures=json.loads((OUT/'evidence/controller-actual.json').read_bytes())
    samples=[s for s in captures['runs']['death_roll']['samples'] if 'render' in s]
    old=json.loads((ROOT/'docs/research/iceandfire-corpus-20261011/controller-state-audit-20261013/silverfish-actual.json').read_bytes())
    old_pose=next(s for s in old['runs']['combat']['samples'] if s['tick']==100)
    selections=[('before-death',old_pose)]+[(f'frame-{int(s["tick"]):03}',s) for s in samples]
    dest=OUT/'preview';dest.mkdir(exist_ok=True)
    assert not any(dest.iterdir()), 'Preserve earlier renders'
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene=bpy.context.scene;scene.render.engine='BLENDER_EEVEE'
    scene.render.resolution_x=scene.render.resolution_y=512
    scene.render.resolution_percentage=100;scene.render.image_settings.file_format='PNG'
    scene.view_settings.view_transform='Standard'
    scene.world=bpy.data.worlds.new('Neutral');scene.world.use_nodes=True
    scene.world.node_tree.nodes['Background'].inputs[0].default_value=(.095,.10,.12,1)
    texture=ROOT/'src/main/mobs/endermite/resources/assets/usless_mobs/textures/entity/silverfish_v06.png'
    image=bpy.data.images.load(str(texture))
    raw=samples[0]['render']['vertices_xyz_uv']
    mesh=bpy.data.meshes.new('Actual GeckoLib quads')
    mesh.from_pydata([h.world(v) for v in raw],[],[tuple(range(i,i+4)) for i in range(0,len(raw),4)])
    mesh.materials.append(h.emission('Original pixel atlas',image=image))
    obj=bpy.data.objects.new('Actual controller vertices',mesh);scene.collection.objects.link(obj)
    uv=mesh.uv_layers.new(name='Exported UV')
    for loop in mesh.loops:
        v=raw[loop.vertex_index];uv.data[loop.index].uv=(v[3],1-v[4])
    bpy.ops.mesh.primitive_plane_add(size=100,location=(0,0,-.02))
    bpy.context.object.data.materials.append(h.emission('Floor',(.075,.082,.093,1)))
    camera=bpy.data.objects.new('Fixed three-quarter',bpy.data.cameras.new('Fixed three-quarter'))
    scene.collection.objects.link(camera);scene.camera=camera
    camera.data.type='ORTHO';camera.data.ortho_scale=33
    camera.location=(29,38,31);h.aim(camera,(0,0,7))
    report=[]
    for label,sample in selections:
        rows=sample['render']['vertices_xyz_uv']
        assert len(rows)==len(raw) and all(a[3:]==b[3:] for a,b in zip(rows,raw))
        for vertex,row in zip(mesh.vertices,rows): vertex.co=h.world(row)
        mesh.update();bpy.context.view_layer.update()
        error=max(abs(vertex.co[a]-h.world(row)[a]) for vertex,row in zip(mesh.vertices,rows) for a in range(3))
        assert error<1e-5
        path=dest/f'{label}.png';scene.render.filepath=str(path)
        bpy.ops.render.render(write_still=True)
        report.append({'path':str(path.relative_to(ROOT)),'sha256':h.sha(path),'tick':sample['tick'],
                       'mesh_readback_error':error,'min_author_y':min(row[1]*16 for row in rows),
                       'texture_sha256':h.sha(texture)})
    (OUT/'native').mkdir(exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'native/death-final-actual.blend'),check_existing=False)
    with (OUT/'evidence/render-report.json').open('x') as stream: json.dump(report,stream,indent=2)
    print('ACTUAL_DEATH_RENDER_PASS',len(report),flush=True)


if __name__=='__main__': main()
