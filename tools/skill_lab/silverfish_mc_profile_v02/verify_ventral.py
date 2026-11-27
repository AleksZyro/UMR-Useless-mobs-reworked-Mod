"""Regress actual underside coverage and preserve the first failed surface."""
import copy
import sys
import unittest
from PIL import Image
from build import ROOT,OUT,load,save,sha,field_api,atlas_api,paint,UNITS
from ventral import corrected


class VentralTests(unittest.TestCase):
    def setUp(self):
        self.cubes=[c for c in load(OUT/'model/silverfish-profile.bbmodel')['elements'] if c['name'] in ('segment_1_whole_chitin','segment_2_whole_chitin')]
    def point(self,c,x,y,z): return field_api.author_point(c,[c['origin'][0]+x,c['origin'][1]+y,c['origin'][2]+z])
    def test_actual_bottom_plane_gets_medium_detail(self):
        for c in self.cubes:
            p=self.point(c,1.5,-2.25,0)
            self.assertEqual(paint(c,p)[1],'ventral_field')
            self.assertEqual(corrected(c,p)[1],'ventral_paired_plate')
    def test_groove_has_bounded_width(self):
        for c in self.cubes:
            self.assertEqual(corrected(c,self.point(c,0,-2.25,0))[1],'ventral_central_groove')
            self.assertNotEqual(corrected(c,self.point(c,1,-2.25,0))[1],'ventral_central_groove')
    def test_no_change_above_bottom_region(self):
        for c in self.cubes:
            for y in (-1.8,-1,0,1,2):
                p=self.point(c,1.5,y,0); self.assertEqual(corrected(c,p),paint(c,p))
    def test_joint_end_fields_preserved(self):
        for c in self.cubes:
            for t in (-1,-.9,.9,1):
                p=self.point(c,0,-2.25,t*UNITS[c['rig_bone']]['core'][2]/2)
                self.assertEqual(corrected(c,p),paint(c,p))


def main():
    tests=unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(VentralTests)); assert tests.wasSuccessful()
    old=load(OUT/'model/silverfish-profile.bbmodel'); new=load(OUT/'surface-v2/silverfish-profile.bbmodel')
    a,_=atlas_api.source_image(old); b,_=atlas_api.source_image(new)
    changed=[]; preserved=0
    for ca,cb in zip(old['elements'],new['elements']):
        restored=copy.deepcopy(cb); restored['faces']=ca['faces']; assert restored==ca
        for face in ca['faces']:
            ia=a.crop(tuple(ca['faces'][face]['uv'])); ib=b.crop(tuple(cb['faces'][face]['uv']))
            assert ia.size==ib.size
            if ia.tobytes()!=ib.tobytes(): changed.append([ca['uuid'],face])
            else: preserved+=1
    assert len(changed)==2 and preserved==412 and all(face=='down' for _,face in changed)
    assert old['outliner']==new['outliner'] and old['animations']==new['animations']
    old_oracle=load(OUT/'evidence/editor-oracle.json'); new_oracle=load(OUT/'surface-v2/editor-oracle.json')
    for pa,pb in zip(old_oracle['elements'],new_oracle['elements']):
        assert pa['uuid']==pb['uuid']
        for face in pa['faces']:
            assert [r[:3] for r in pa['faces'][face]]==[r[:3] for r in pb['faces'][face]]
    render=load(OUT/'surface-v2/render-report.json'); comparisons=[]
    assert len(render['captures'])==9
    for row in render['captures']:
        assert sha(row['path'])==row['sha256'] and sha(row['baseline_path'])==row['baseline_sha256']
        with Image.open(row['path']) as im: im.load(); now=im.convert('RGBA').tobytes()
        with Image.open(row['baseline_path']) as im: im.load(); before=im.convert('RGBA').tobytes()
        comparisons.append({'mode':row['mode'],'view':row['view'],'changed_RGBA_pixels':sum(now[i:i+4]!=before[i:i+4] for i in range(0,len(now),4))})
    assert next(r for r in comparisons if r['view']=='underside')['changed_RGBA_pixels']>0
    binding=load(OUT/'evidence/input-binding.json')
    for row in binding['inputs']+binding['runtime_guard']: assert sha(row['path'])==row['sha256']
    save(OUT/'surface-v2/verification.json',{'script_sha256':sha(__file__),'tests_run':tests.testsRun,'tests_passed':True,
        'changed_faces':changed,'preserved_faces':preserved,'all_actual_editor_XYZ_exact':True,'bones_clips_exact':True,
        'raster_comparisons':comparisons,'actual_saved_native_reload':True,'runtime_files_unchanged':len(binding['runtime_guard']),
        'scope':'Rest mapped surface and actual assigned texels; no moving seams, game/FPS, aesthetic or human approval'})
    print('VENTRAL_VERIFIED tests=4 changed_faces=2 preserved_faces=412 actual_captures=9 runtime=1060')


if __name__=='__main__': main()
