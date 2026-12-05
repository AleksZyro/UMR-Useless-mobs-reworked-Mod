"""Source-grounded preview overlay, not a second gameplay damage effect."""
import hashlib
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import unittest
import zipfile

sys.dont_write_bytecode=True
spec=importlib.util.spec_from_file_location('animation_build',Path(__file__).with_name('build.py'))
b=importlib.util.module_from_spec(spec);spec.loader.exec_module(b)
OUT=b.OUT/'damage-overlay-v1'
BASE=b.OUT/'native/silverfish-animated.blend'
GRADLE=Path('C:/Users/Andrin/.gradle/caches')
MINECRAFT=GRADLE/'forge_gradle/minecraft_repo/versions/1.20.1/client.jar'
RENAMED=GRADLE/'forge_gradle/mcp_repo/de/oceanlabs/mcp/mcp_config/1.20.1-20230612.114412/joined/rename/output.jar'
GECKO=GRADLE/'forge_gradle/deobf_dependencies/software/bernie/geckolib/geckolib-forge-1.20.1/4.8.4_mapped_official_1.20.1/geckolib-forge-1.20.1-4.8.4_mapped_official_1.20.1.jar'
ALPHA=178/255
MIX=1-ALPHA


def active(hurt_ticks,death_ticks):
    return hurt_ticks>0 or death_ticks>0


def rgb(color,hurt_ticks,death_ticks):
    return [x*ALPHA+y*MIX for x,y in zip(color,[1.,0.,0.])] if active(hurt_ticks,death_ticks) else list(color)


class OverlayTests(unittest.TestCase):
    def test_state_condition(self):
        self.assertFalse(active(0,0));self.assertFalse(active(-1,-1))
        for h,d in [(1,0),(10,0),(0,1),(0,20),(2,5)]:self.assertTrue(active(h,d))
    def test_red_mix_and_reset(self):
        self.assertEqual(rgb([.2,.4,.6],0,0),[.2,.4,.6])
        self.assertEqual(rgb([0,0,0],1,0),[MIX,0,0])
        self.assertEqual(rgb([1,1,1],0,1),[1,ALPHA,ALPHA])
    def test_vanilla_abgr_constant(self):
        value=-1308622593 & 0xffffffff
        self.assertEqual(value,0xb20000ff)
        self.assertEqual((value&255,(value>>8)&255,(value>>16)&255,(value>>24)&255),(255,0,0,178))


def prepare():
    tests=unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(OverlayTests))
    assert tests.wasSuccessful() and not OUT.exists()
    assert b.sha(BASE)=='06ec1c7b2473fc0e3516045a2bd2df4571fbaab7d5370085e6348db17a246b63'
    renderer=b.ROOT/'src/main/mobs/endermite/java/net/mysith/client/CorruptedSilverfishRenderer.java'
    mesh=renderer.with_name('CorruptedSilverfishMesh.java')
    shader_name='assets/minecraft/shaders/core/rendertype_entity_cutout_no_cull.fsh'
    with zipfile.ZipFile(MINECRAFT) as z:shader=z.read(shader_name).decode()
    assert 'mix(overlayColor.rgb, color.rgb, overlayColor.a)' in shader
    evidence={}
    for name,jar,cl in [('overlay',RENAMED,'net.minecraft.client.renderer.texture.OverlayTexture'),
                        ('living',RENAMED,'net.minecraft.world.entity.LivingEntity'),
                        ('gecko',GECKO,'software.bernie.geckolib.renderer.GeoEntityRenderer')]:
        run=subprocess.run(['javap','-c','-p','-classpath',str(jar),cl],check=True,capture_output=True,text=True)
        evidence[name]=run.stdout
    assert 'int -1308622593' in evidence['overlay']
    gecko=evidence['gecko'].split('public int getPackedOverlay(T, float);')[1].split('public int getPackedOverlay(T, float, float);')[0]
    assert 'LivingEntity.hurtTime:I' in gecko and 'LivingEntity.deathTime:I' in gecko and 'OverlayTexture.pack' in gecko
    text=renderer.read_text();assert 'extends GeoEntityRenderer' in text and 'packedOverlay, red, green, blue, alpha' in text
    assert 'data[offset + 3], data[offset + 4], packedOverlay, packedLight' in mesh.read_text()
    paths=[Path(__file__),Path(b.__file__),b.MODEL,BASE,b.OUT/'rig/silverfish.animation.json',renderer,mesh,MINECRAFT,RENAMED,GECKO]
    b.save(OUT/'evidence/source.json',{'inputs':[{'path':str(p),'sha256':b.sha(p)} for p in paths],
        'shader_path':shader_name,'shader':shader,'javap':evidence,'tests':tests.testsRun,
        'trigger':'hurtTime > 0 || deathTime > 0','rgba':[255,0,0,178],
        'preview_assumption':'Normal hit starts with 10 hurt ticks, 20 ticks/second. Death overlay stays active for the shown custom death clip; no despawn simulation.',
        'runtime_guard':b.load(b.OUT/'evidence/input-binding.json')['runtime_guard']})
    print('OVERLAY_SOURCE_PREPARED',MIX)


def render():
    import bpy
    from bpy_extras.anim_utils import action_get_channelbag_for_slot
    binding=b.load(OUT/'evidence/source.json')
    for row in binding['inputs']+binding['runtime_guard']:assert b.sha(row['path'])==row['sha256'],row['path']
    folder=OUT/'frames';assert not folder.exists();folder.mkdir()
    bpy.ops.wm.open_mainfile(filepath=str(BASE));scene=bpy.context.scene
    doc=b.load(b.MODEL);clips=b.parse(doc)
    objects=[bpy.data.objects['part_'+p['uuid']] for p in doc['elements']]
    owners=[bpy.data.objects['owner_'+n] for n in b.motion.bones(doc)]
    def snapshot():
        return {'meshes':{o.name:{'vertices':[list(v.co) for v in o.data.vertices], 'polygons':[list(p.vertices) for p in o.data.polygons],
            'uv':[list(x.uv) for x in o.data.uv_layers.active.data], 'parent':o.parent.name,'basis':[list(r) for r in o.matrix_basis]} for o in objects},
            'actions':{o.name:[{'path':c.data_path,'axis':c.array_index,'keys':[[*k.co,k.interpolation] for k in c.keyframe_points]}
                for c in action_get_channelbag_for_slot(o.animation_data.action,o.animation_data.action_slot).fcurves] for o in owners}}
    original=snapshot()
    materials={m for o in objects for m in o.data.materials};assert len(materials)==1
    mat=next(iter(materials));nodes,links=mat.node_tree.nodes,mat.node_tree.links
    tex=next(n for n in nodes if n.bl_idname=='ShaderNodeTexImage')
    packed_hash=hashlib.sha256(bytes(tex.image.packed_file.data)).hexdigest()
    targets=[link.to_socket for link in tex.outputs['Color'].links]
    assert targets
    mix=nodes.new('ShaderNodeMixRGB');mix.name='VanillaDamageOverlay';mix.blend_type='MIX'
    mix.inputs[2].default_value=(1,0,0,1);links.new(tex.outputs['Color'],mix.inputs[1])
    for target in targets:links.new(mix.outputs[0],target)
    h,d=clips['hurt']['start_frame'],clips['death']['start_frame']
    keys=[(0,0),(h-1,0),(h,MIX),(h+60,0),(d-1,0),(d,MIX),(d+clips['death']['duration']*b.probe.FPS+1,0)]
    for frame,value in keys:
        mix.inputs[0].default_value=value;mix.inputs[0].keyframe_insert(data_path='default_value',frame=frame)
    bag=action_get_channelbag_for_slot(mat.node_tree.animation_data.action,mat.node_tree.animation_data.action_slot)
    for curve in bag.fcurves:
        for key in curve.keyframe_points:key.interpolation='CONSTANT'
    assert snapshot()==original
    # Same diagnostic floor, camera and resolution as the prior preview.
    floor=bpy.data.materials.new('preview_floor');floor.diffuse_color=(.13,.15,.19,1)
    bpy.ops.mesh.primitive_plane_add(size=160,location=(0,0,0));bpy.context.object.name='preview_floor';bpy.context.object.data.materials.append(floor)
    cam=b.load(b.BASE/'motion-v2/report.json')['captures'][0]['camera']
    scene.camera.location=cam['camera_location'];scene.camera.rotation_euler=cam['camera_rotation'];scene.camera.data.ortho_scale=cam['ortho_scale']*1.12
    scene.render.resolution_x=scene.render.resolution_y=512;scene.render.resolution_percentage=100;scene.view_layers[0].material_override=None
    native=OUT/'silverfish-damage-preview.blend'
    b.probe.frame(scene,clips['hurt'],.1)
    bpy.ops.wm.save_as_mainfile(filepath=str(native),check_existing=False)
    bpy.ops.wm.open_mainfile(filepath=str(native));scene=bpy.context.scene
    objects=[bpy.data.objects['part_'+p['uuid']] for p in doc['elements']];owners=[bpy.data.objects['owner_'+n] for n in b.motion.bones(doc)]
    mat=objects[0].data.materials[0];mix=mat.node_tree.nodes['VanillaDamageOverlay']
    assert snapshot()==original
    tex=next(n for n in mat.node_tree.nodes if n.bl_idname=='ShaderNodeTexImage')
    assert hashlib.sha256(bytes(tex.image.packed_file.data)).hexdigest()==packed_hash
    captures=[]
    for name,end in [('hurt',.65),('death',1.2)]:
        for i in range(round(end*20)+1):
            t=i/20;b.probe.frame(scene,clips[name],t);bpy.context.view_layer.update()
            expected=MIX if name=='death' or t<.5 else 0.
            assert abs(mix.inputs[0].default_value-expected)<1e-7,(name,t,mix.inputs[0].default_value)
            path=folder/f'{name}-{i:03}.png';scene.render.filepath=str(path);bpy.ops.render.render(write_still=True)
            captures.append({'clip':name,'time':t,'overlay_factor':mix.inputs[0].default_value,'path':str(path),'sha256':b.sha(path)})
    for name in ['idle','walk','attack']:
        for t in [0,clips[name]['duration']/2,clips[name]['duration']]:
            b.probe.frame(scene,clips[name],t);assert mix.inputs[0].default_value==0.
    for row in binding['inputs']+binding['runtime_guard']:assert b.sha(row['path'])==row['sha256'],row['path']
    b.save(OUT/'evidence/render.json',{'captures':captures,'native_path':str(native),'native_sha256':b.sha(native),
        'model_geometry_UV_actions_preserved':True,'packed_texture_sha256_unchanged':packed_hash,
        'factor_keys':keys,'all_non_damage_clips_overlay_zero':True,'runtime_guard_count':len(binding['runtime_guard']),
        'limits':'Blender visualisation of Vanilla condition and mix strength; different colour management/lighting, not a Minecraft-client pixel match or runtime test.'})
    print('DAMAGE_OVERLAY_RENDERED',len(captures))


if __name__=='__main__':
    render() if '--render' in sys.argv else prepare()
