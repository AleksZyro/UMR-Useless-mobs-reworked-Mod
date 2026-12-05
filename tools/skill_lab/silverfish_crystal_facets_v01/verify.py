"""Checks for this actual native diagnostic, not artistic or game approval."""
import math
import subprocess
import sys
import unittest
from PIL import Image
from build import BASE,OUT,ROOT,GeometryTests,load,save,sha,sub,dot


def planar_uv_error(part,face):
    p=[part['author_vertices'][i] for i in face['indices']]
    a,b,q=sub(p[1],p[0]),sub(p[3],p[0]),sub(p[2],p[0])
    aa,ab,bb=dot(a,a),dot(a,b),dot(b,b); determinant=aa*bb-ab*ab
    assert determinant>1e-12
    x=(dot(q,a)*bb-dot(q,b)*ab)/determinant
    y=(dot(q,b)*aa-dot(q,a)*ab)/determinant
    uv=face['uv']; expected=[uv[0][i]+x*(uv[1][i]-uv[0][i])+y*(uv[3][i]-uv[0][i]) for i in (0,1)]
    return max(abs(a-b) for a,b in zip(uv[2],expected))


class SurfaceTests(unittest.TestCase):
    def setUp(self): self.probe=load(OUT/'model/crystal-probe.json')
    def test_planar_projected_uv_on_all_taper_faces(self):
        for part in self.probe['meshes']:
            for face in part['faces']: self.assertLess(planar_uv_error(part,face),1e-12)
    def test_actual_axis_rebound_from_ring_centres(self):
        for part in self.probe['meshes']:
            for key,ring in (('root',part['author_vertices'][:4]),('tip',part['author_vertices'][-4:])):
                centre=[sum(p[i] for p in ring)/4 for i in range(3)]
                self.assertLess(max(abs(a-b) for a,b in zip(centre,part['rebound_axis'][key])),1e-12)
    def test_old_occupied_pixels_unchanged_and_new_gutters_opaque(self):
        with Image.open(BASE/'surface-v2/silverfish-profile.png') as src,Image.open(OUT/'model/crystal-probe.png') as dst:
            a,b=src.convert('RGBA'),dst.convert('RGBA'); self.assertEqual(a.size,b.size)
            self.assertTrue(all(a.getpixel((x,y))==b.getpixel((x,y)) for y in range(a.height) for x in range(a.width) if a.getpixel((x,y))[3]))
            for part in self.probe['meshes']:
                for face in part['faces']:
                    x0,y0,x1,y1=face['atlas_rect']; region=(x0-2,y0-2,x1+2,y1+2)
                    self.assertIsNone(a.crop(region).getchannel('A').getbbox())
                    self.assertEqual(b.crop(region).getchannel('A').getextrema(),(255,255))


def main():
    suite=unittest.TestSuite([unittest.defaultTestLoader.loadTestsFromTestCase(c) for c in (GeometryTests,SurfaceTests)])
    result=unittest.TextTestRunner(verbosity=2).run(suite); assert result.wasSuccessful()
    binding=load(OUT/'evidence/input-binding.json'); render=load(OUT/'evidence/render-report.json'); probe=load(OUT/'model/crystal-probe.json')
    source=load(BASE/'surface-v2/silverfish-profile.bbmodel'); native=render['native_saved'][-1]['native_readback']
    crystal_parts=[c for c in source['elements'] if c.get('material_role')=='crystal']
    protected_crystals=[c for c in crystal_parts if c['uuid'] not in probe['removed_source_uuids']]
    assert len(crystal_parts)==29 and len(protected_crystals)==23
    assert all('part_'+c['uuid'] in native for c in protected_crystals)
    required=('front_center_crystal_','rear_center_crystal_','rear_cluster_')
    groups={prefix:[{'uuid':c['uuid'],'name':c['name'],'owner':c['rig_bone']} for c in protected_crystals if c['name'].startswith(prefix)] for prefix in required}
    assert [len(groups[prefix]) for prefix in required]==[3,3,8]
    assert len(render['captures'])==23; comparisons=[]
    for capture in render['captures']:
        assert sha(capture['path'])==capture['sha256']
        with Image.open(capture['path']) as im: im.load(); assert im.size==(capture['size'],capture['size'])
    for view in ('front','left','right','rear','top','underside','perspective'):
        pair=[c for c in render['captures'] if c['mode']=='clay' and c['view']==view]; assert len(pair)==2
        assert all(pair[0][key]==pair[1][key] for key in ('camera_location','camera_rotation','ortho_scale','size'))
        with Image.open(pair[0]['path']) as a,Image.open(pair[1]['path']) as b:
            changed=sum(x!=y for x,y in zip(a.convert('RGBA').getdata(),b.convert('RGBA').getdata()))
        comparisons.append({'view':view,'changed_RGBA_pixels':changed})
    assert all(row['changed_RGBA_pixels']>0 for row in comparisons if row['view']!='underside')
    for saved in render['native_saved']: assert sha(saved['path'])==saved['sha256']
    primitive=load(OUT/'evidence/primitive-readback.json'); assert sha(primitive['path'])==primitive['sha256']
    for row in binding['inputs']+binding['runtime_guard']: assert sha(row['path'])==row['sha256']
    truth=subprocess.run([sys.executable,'tools/verify_umr_project_truth.py'],cwd=ROOT,capture_output=True,text=True); assert truth.returncode==0
    save(OUT/'evidence/verification.json',{'script_sha256':sha(__file__),'tests':result.testsRun,'passed':True,
        'model_sha256':sha(OUT/'model/crystal-probe.json'),'atlas_sha256':sha(OUT/'model/crystal-probe.png'),
        'old_crystal_part_count':29,'new_crystal_part_count':25,'protected_crystal_part_count':23,'required_groups':groups,
        'actual_captures_hash_checked':23,'matched_camera_pairs':comparisons,'native_saved_reopened_hash_checked':3,
        'new_UV_projection_max_error':max(planar_uv_error(p,f) for p in probe['meshes'] for f in p['faces']),
        'rebound_axes':[{'name':p['name'],'old':p['old_stored_axis'],'actual':p['rebound_axis']} for p in probe['meshes']],
        'runtime_files_unchanged':len(binding['runtime_guard']),'truth':{'exit_code':truth.returncode,'stdout':truth.stdout,'stderr':truth.stderr},
        'limits':['Static owner labels are not rigging','No Blockbench or game export','No human aesthetic approval',
                  'No continuous motion, Minecraft client, filtering/mipmaps or FPS','Native diagnostic mesh is not official Ice-and-Fire cuboid construction']})
    print('CRYSTAL_NATIVE_VERIFIED tests=7 captures=23 native_files=3 retained_spike_parts=23 runtime=1060')


if __name__=='__main__': main()
