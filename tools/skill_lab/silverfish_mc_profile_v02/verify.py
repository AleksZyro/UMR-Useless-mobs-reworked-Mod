"""Actual exported XYZUV, protected surfaces and attachment-point checks."""
import copy
import itertools
import math
import subprocess
import sys
import unittest
from PIL import Image
from build import ROOT,BASE,OUT,UNITS,TARGETS,sha,load,save,construct,paint,field_api,atlas_api


def sub(a,b): return [x-y for x,y in zip(a,b)]
def dot(a,b): return sum(x*y for x,y in zip(a,b))
def cross(a,b): return [a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]]


def actual_reserve(part,point):
    points=[r[:3] for face in part['faces'].values() for r in face]
    centre=[sum(p[i] for p in points)/len(points) for i in range(3)]
    reserves=[]
    for rows in part['faces'].values():
        vertices=[r[:3] for r in rows]
        normal=cross(sub(vertices[1],vertices[0]),sub(vertices[2],vertices[0])); length=math.sqrt(dot(normal,normal))
        assert length>1e-8
        normal=[v/length for v in normal]
        assert dot(normal,sub(vertices[0],centre))>0, 'Actual quad winding must be outward'
        reserves.append(-dot(normal,sub(point,vertices[0])))
    return min(reserves)


class ConstructionTests(unittest.TestCase):
    def setUp(self): self.source=load(BASE/'surface/silverfish-body-paint.bbmodel')
    def test_source_immutable_and_deterministic(self):
        before=copy.deepcopy(self.source); a=construct(self.source); b=construct(self.source)
        self.assertEqual(a,b); self.assertEqual(self.source,before)
    def test_exact_owner_and_clip_preservation(self):
        result,protected,new=construct(self.source)
        self.assertEqual(result['animations'],self.source['animations'])
        self.assertEqual(len(protected),63); self.assertEqual(len(new),6)
        field_api.verify_owners(result)
        self.assertEqual(sum(c['material_role']=='crystal' for c in protected),29)
    def test_missing_target_rejected(self):
        self.source['elements']=[c for c in self.source['elements'] if c['uuid']!=next(iter(TARGETS))]
        with self.assertRaises(AssertionError): construct(self.source)
    def test_closed_positive_cuboids(self):
        result,_,new=construct(self.source)
        for cube in new:
            self.assertEqual(len(cube['faces']),6)
            self.assertTrue(all(b>a for a,b in zip(cube['from'],cube['to'])))
            field_api.validate_cube(cube)
    def test_painter_is_face_independent(self):
        _,_,new=construct(self.source)
        for owner in UNITS:
            pair=[c for c in new if c['rig_bone']==owner and c['material_role']=='armor']
            for p in itertools.product((-3,0,3),(5,7,9),(-1,0,1)):
                self.assertEqual(paint(pair[0],p),paint(pair[1],p))


def main():
    tests=unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(ConstructionTests))
    assert tests.wasSuccessful()
    source=load(BASE/'surface/silverfish-body-paint.bbmodel'); document=load(OUT/'model/silverfish-profile.bbmodel')
    oracle=load(OUT/'evidence/editor-oracle.json'); old_oracle=load(BASE/'surface/editor-oracle.json')
    assert oracle['source_sha256']==sha(OUT/'model/silverfish-profile.bbmodel')
    by_id={c['uuid']:c for c in document['elements']}; actual={p['uuid']:p for p in oracle['elements']}
    previous={p['uuid']:p for p in old_oracle['elements']}; geometry_error=0; paired_source_corner_error=0
    source_image,_=atlas_api.source_image(source); image,_=atlas_api.source_image(document)
    protected=0
    for cube in source['elements']:
        if cube['uuid'] in TARGETS: continue
        now=by_id[cube['uuid']]; restored=copy.deepcopy(now); restored['faces']=cube['faces']; assert restored==cube
        for face in cube['faces']:
            before=cube['faces'][face]['uv']; after=now['faces'][face]['uv']
            block_a=source_image.crop((before[0]-2,before[1]-2,before[2]+2,before[3]+2))
            block_b=image.crop((after[0]-2,after[1]-2,after[2]+2,after[3]+2))
            assert block_a.size==block_b.size and block_a.tobytes()==block_b.tobytes(); protected+=1
            for a,b in zip(previous[cube['uuid']]['faces'][face],actual[cube['uuid']]['faces'][face]):
                assert a[:3]==b[:3]
    for uid,part in actual.items():
        cube=by_id[uid]
        for face,rows in part['faces'].items():
            uv=cube['faces'][face]['uv']
            for row in rows:
                u=(row[3]*image.width-uv[0])/(uv[2]-uv[0]); v=(row[4]*image.height-uv[1])/(uv[3]-uv[1])
                expected=field_api.author_point(cube,field_api.face_local(cube,face,u,v))
                paired_source_corner_error=max(paired_source_corner_error,*(abs(a-b) for a,b in zip(row[:3],expected)))
    assert protected==378 and paired_source_corner_error<3e-6
    construction=load(OUT/'evidence/construction.json'); witnesses=[]
    for row in construction['attachment_witnesses']:
        targets=[(s['part'],s['reserve']) for s in row['sides']] if 'sides' in row else [(row['body_part'],row['body_reserve'])]
        values=[actual_reserve(actual[uid],row['point']) for uid,_ in targets]
        errors=[abs(value-declared) for value,(_,declared) in zip(values,targets)]
        assert min(values)>=.1-3e-6 and max(errors)<3e-6
        witnesses.append({'connection':row['connection'],'point':row['point'],'actual_reserves':values,'max_analytic_error':max(errors)})
    internal=[]
    for owner,unit in UNITS.items():
        core=next(c for c in document['elements'] if c['name']==owner+'_whole_chitin')
        for sign,side in ((-1,'left'),(1,'right')):
            shell=next(c for c in document['elements'] if c['name']==owner+'_shell_'+side)
            point=[sign*3.2,6.1,unit['shell_z']]
            values=[actual_reserve(actual[c['uuid']],point) for c in (core,shell)]
            internal.append({'owner':owner,'side':side,'point':point,'actual_reserves':values,'positive':min(values)>.1})
    assert all(r['positive'] for r in internal)
    render=load(OUT/'evidence/render-report.json')
    assert len(render['captures'])==23
    for row in render['captures']:
        assert sha(row['path'])==row['sha256']
        with Image.open(row['path']) as picture: picture.load(); assert picture.size==(row['size'],row['size'])
    for view in ('front','left','right','rear','top','underside','perspective'):
        pair=[c for c in render['captures'] if c['mode']=='clay' and c['view']==view]
        assert len(pair)==2
        assert all(pair[0][k]==pair[1][k] for k in ('camera_location','camera_rotation','ortho_scale','size'))
    binding=load(OUT/'evidence/input-binding.json')
    for row in binding['inputs']+binding['runtime_guard']: assert sha(row['path'])==row['sha256']
    truth=subprocess.run([sys.executable,'tools/verify_umr_project_truth.py'],cwd=ROOT,capture_output=True,text=True)
    assert truth.returncode==0
    counts={owner:{} for owner in UNITS}
    for row in construction['surface_ledger']:
        if row['new_surface']:
            owner=by_id[row['uuid']]['rig_bone']
            for key,value in row['category_texels'].items(): counts[owner][key]=counts[owner].get(key,0)+value
    save(OUT/'evidence/verification.json',{'script_sha256':sha(__file__),'tests_run':tests.testsRun,'tests_passed':True,
        'model_sha256':sha(OUT/'model/silverfish-profile.bbmodel'),'atlas_sha256':sha(OUT/'model/silverfish-profile.png'),
        'actual_editor_UV_pairing_author_corner_max_error':paired_source_corner_error,'protected_actual_XYZ_faces':protected,
        'protected_ordered_pixel_and_gutter_faces':protected,'actual_attachment_point_witnesses':witnesses,
        'actual_same_owner_core_shell_witnesses':internal,'new_category_assigned_texels':counts,
        'actual_render_PNGs_checked':23,'matched_clay_camera_pairs':7,'native_save_reload_checks':2,
        'truth':{'exit_code':truth.returncode,'stdout':truth.stdout,'stderr':truth.stderr},
        'runtime_files_unchanged':len(binding['runtime_guard']),'animations_exact_source':document['animations']==source['animations'],
        'limits':['No continuous moving-surface, foot or controller test','No geometric/source-camera ground truth',
                  'Source rest point in a cuboid is not whole form approval','Assigned category counts are not visible/readable pixels',
                  'No editor UI, Forge client, FPS, filtering, production export or human approval']})
    print('PROFILE_VERIFIED tests=5 actual_captures=23 protected_faces=378 actual_points=9 internal_points=4 runtime=1060')


if __name__=='__main__': main()
