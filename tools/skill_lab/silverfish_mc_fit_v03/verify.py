"""Preservation, actual artifact hashes and explicit negative motion regression."""
import copy
import json
import math
import subprocess
import sys
import unittest
from PIL import Image
from build import ROOT,BASE,OUT,SOURCE,load,save,sha,FitTests


def main():
    result=unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(FitTests)); assert result.wasSuccessful()
    old,new=load(SOURCE),load(OUT/'model/silverfish-fit.bbmodel')
    assert old['textures']==new['textures'] and old['resolution']==new['resolution'] and old['animations']==new['animations']
    assert all(a['faces']==b['faces'] for a,b in zip(old['elements'],new['elements']))
    render=load(OUT/'evidence/render-report.json'); motion=load(OUT/'motion/comparison.json')
    before,after=[load(OUT/'motion'/f'{v}-report.json') for v in ('baseline','fit')]
    captures=render['captures']+before['captures']+after['captures']; assert len(captures)==33
    for c in captures:
        assert sha(c['path'])==c['sha256']
        with Image.open(c['path']) as im: im.load(); assert im.size==(c.get('size',768),c.get('size',768))
    for view in ('front','left','right','rear','top','underside','perspective'):
        pair=[c for c in render['captures'] if c['mode']=='clay' and c['view']==view]; assert len(pair)==2
        assert all(pair[0][key]==pair[1][key] for key in ('camera_location','camera_rotation','ortho_scale','size'))
    for a,b in zip(before['captures'],after['captures']): assert a['pose']==b['pose'] and a['camera']==b['camera']
    for saved in render['native_saved']: assert sha(saved['path'])==saved['sha256']
    for report in (before,after):
        assert sha(report['saved_rig_path'])==report['saved_rig_sha256']
        assert len(report['actual_saved_reopened_actions'])==23 and len(report['clips'])==5
        assert all(r['maximum_XYZ_error']<.00004 for r in report['resets'])
        assert report['actual_XYZ_source_max_error']<.00004
    assert before['clips']==after['clips'] and motion['source_clips_exact']
    # Keep the observed failure as a regression fixture, never call it a passed rig.
    assert before['summary']['hurt']['floor_at_samples'] is True
    assert after['summary']['hurt']['floor_at_samples'] is False
    assert after['summary']['hurt']['minimum_foot_y']<-.4
    assert after['summary']['walk']['floor_at_samples'] is True
    assert all(v['joint_side_reserve_minimum']>.1 for report in (before,after) for v in report['summary'].values())
    foot_travel={}
    for name,rows in after['dense'].items():
        first=rows[0]['feet']
        foot_travel[name]=max(math.hypot(f['centre'][0]-first[n]['centre'][0],f['centre'][2]-first[n]['centre'][2]) for row in rows for n,f in row['feet'].items())
    binding=load(OUT/'evidence/input-binding.json')
    for row in binding['inputs']+binding['runtime_guard']: assert sha(row['path'])==row['sha256']
    loaded=load(OUT/'motion/input-binding.json')
    for row in loaded['sources']+loaded['local_loaded_modules']: assert sha(row['path'])==row['sha256']
    truth=subprocess.run([sys.executable,'tools/verify_umr_project_truth.py'],cwd=ROOT,capture_output=True,text=True); assert truth.returncode==0
    report={'script_sha256':sha(__file__),'tests':result.testsRun,'construction_tests_passed':True,'rig_approval':False,
        'actual_captures_verified':33,'native_files_saved_reopened_verified':4,'protected_native_parts':63,'all_crystal_parts_preserved':29,
        'atlas_RGBA_and_all414_UVs_exact':True,'changed_face_physical_density_not_approved':True,
        'motion_summary':motion['summary'],'actual_native_XYZ_source_max_error':{r['variant']:r['actual_XYZ_source_max_error'] for r in (before,after)},
        'fit_horizontal_foot_travel_from_rest':foot_travel,'death_end_minimum_model_y':{r['variant']:r['named']['death-end']['minimum_model_y'] for r in (before,after)},
        'runtime_files_unchanged':len(binding['runtime_guard']),'truth':{'exit_code':truth.returncode,'stdout':truth.stdout,'stderr':truth.stderr},
        'failure':'Hurt floor regression after coupled core/hip edit despite positive joint reserves; unchanged curves cannot carry forward old motion approval',
        'next':'Rebind only affected hip/tibia Hurt support to actual new pivots with root-roll unchanged; keep this failed artifact and validate between authored keys',
        'not_run':['Blockbench UI','new GeckoLib/client integration','continuous contact and whole collision','controller blending/world foot lock','FPS','human form approval']}
    save(OUT/'evidence/verification-after-output-fix.json',report)
    print(json.dumps({k:report[k] for k in ('tests','actual_captures_verified','native_files_saved_reopened_verified','motion_summary','actual_native_XYZ_source_max_error','fit_horizontal_foot_travel_from_rest','death_end_minimum_model_y','runtime_files_unchanged','rig_approval')}))


if __name__=='__main__': main()
