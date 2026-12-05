"""Record actual isolated study and negative gates, verify originals; no promotion."""
import importlib.util
import json
from pathlib import Path
from datetime import datetime,timezone
from PIL import Image,ImageDraw
from freeze_inputs import ROOT,CANDIDATE,ANCHOR
from render_common import save_new,sha


def record(path):
    path=Path(path)
    return {'path':str(path.relative_to(ROOT)).replace('\\','/'),'sha256':sha(path),'bytes':path.stat().st_size}


def main():
    frozen=json.loads((CANDIDATE/'evidence/readtime-freeze-v01.json').read_text(encoding='utf8'))
    guard_errors=[]
    for item in frozen['runtime_guard']:
        p=Path(item['path'])
        if not p.is_file() or p.stat().st_size!=item['bytes'] or sha(p)!=item['sha256']:
            guard_errors.append(item['path'])
    input_errors=[item['path'] for item in frozen['files'] if sha(item['path'])!=item['sha256']]
    audit_path=Path('C:/Users/Andrin/.codex/skills/icefire-creature-modeling/scripts/audit_bbmodel.py')
    spec=importlib.util.spec_from_file_location('frozen_audit',audit_path)
    audit=importlib.util.module_from_spec(spec);spec.loader.exec_module(audit)
    doc=json.loads((CANDIDATE/'source/cavebird.bbmodel').read_text(encoding='utf8'))
    inventory=audit.audit(doc)
    export=CANDIDATE/'exports'
    geos=[json.loads((export/name).read_text(encoding='utf8')) for name in ['cavebird.geo.json','cavebird-checker.geo.json']]
    animations=[json.loads((export/name).read_text(encoding='utf8')) for name in ['cavebird.animation.json','cavebird-checker.animation.json']]
    assert geos[0]['minecraft:geometry'][0]['bones']==geos[1]['minecraft:geometry'][0]['bones']
    assert animations[0]==animations[1]
    image_records=[]
    for directory in [CANDIDATE/'renders/clay-v01',CANDIDATE/'renders/clay-v02',CANDIDATE/'renders/surface-v01',ANCHOR/'renders-v01']:
        for path in sorted(directory.glob('*.png')):
            with Image.open(path) as im:
                im.load()
                assert im.size==(640,640) and im.mode=='RGBA'
                image_records.append({**record(path),'dimensions':list(im.size),'decode_passed':True,'adapter_failed':directory.name=='clay-v01'})
    reports=[ANCHOR/'assembled-anchor-v01.json',CANDIDATE/'evidence/clay-v01-render-v01.json',CANDIDATE/'evidence/clay-v02-render-v01.json',CANDIDATE/'evidence/surface-v01-render-v01.json']
    report_errors=[]
    for path in reports:
        report=json.loads(path.read_text(encoding='utf8'))
        for capture in report['captures']:
            if sha(capture['path'])!=capture['sha256']:report_errors.append(capture['path'])
    assert not guard_errors and not input_errors and not report_errors
    review_paths=[]
    review_paths += sorted((ANCHOR/'renders-v01').glob('*.png'))
    review_paths += sorted((CANDIDATE/'renders/clay-v01').glob('*.png'))
    review_paths += sorted((CANDIDATE/'renders/clay-v02').glob('*.png'))
    for mode in ['unlit','checker']:
        review_paths += sorted((CANDIDATE/'renders/surface-v01').glob('cavebird-source-rest-'+mode+'-*.png'))
    for pose in ['walk-0.25','walk-0.75','wing_fold-0.4','peck-0.3','peck-0.6']:
        review_paths.append(CANDIDATE/'renders/surface-v01'/('cavebird-source-'+pose+'-unlit-perspective.png'))
    review_paths += [CANDIDATE/'textures/cavebird-owned.png']
    native=ANCHOR.parent/'source/src/main/resources/assets/iceandfire/textures/models/cockatrice'
    review_paths += [native/'cockatrice_0.png',native/'cockatrice_1.png']
    saved_review=[record(p) for p in review_paths]
    # Board contains only labelled exact actual render resizes; never a model replacement.
    board=Image.new('RGB',(960,720),(28,31,35));draw=ImageDraw.Draw(board)
    panels=[('clay-v02','rest-clay-right','source clay'),('surface-v01','rest-unlit-front','owned colour front'),('surface-v01','rest-unlit-perspective','owned colour oblique'),('surface-v01','rest-checker-perspective','checker'),('surface-v01','wing_fold-0.4-unlit-perspective','wing midpoint: needs-change'),('surface-v01','peck-0.3-unlit-perspective','peck contact study')]
    board_sources=[]
    for i,(tag,name,label) in enumerate(panels):
        p=CANDIDATE/'renders'/tag/('cavebird-source-'+name+'.png')
        with Image.open(p) as im:
            im.load();tile=im.resize((320,320),Image.Resampling.NEAREST)
            board.paste(tile,(i%3*320,i//3*360),tile)
        draw.text((i%3*320+8,i//3*360+330),label,fill=(222,225,229))
        board_sources.append(record(p))
    boardpath=CANDIDATE/'evidence/cavebird-diagnostic-board-v01.png'
    assert not boardpath.exists();board.save(boardpath)
    final={'schema':'cavebird.final-originals-and-artifacts.v1','technical_inventory':inventory,'original_files_guarded':len(frozen['runtime_guard']),'originals_changed':guard_errors,'frozen_input_changes':input_errors,'capture_hash_errors':report_errors,'decoded_render_images':image_records,'all_render_images_decoded_count':len(image_records),'personally_viewed_original_images':saved_review,'personal_view_count':len(saved_review),'source_based_poses_only':True,'official_geo_bones_and_cubes_colour_checker_equal':True,'official_animation_colour_checker_equal':True,'model_pixels_and_complete_volumes_are_original':True,'No_Java_Gradle_or_client_executed':True,'runtime_assets_written':False,'skill_validation_status':'experimental; this is an independent real-use first-generation result, not an absolutely held-out corpus or quality pass','board':record(boardpath),'board_raw_sources':board_sources,'helper_hashes':[record(p) for p in sorted(Path(__file__).parent.glob('*')) if p.is_file()]}
    save_new(CANDIDATE/'evidence/final-evidence-and-originals-guard-v01.json',final)
    evidence=lambda rel:[record(CANDIDATE/rel)]
    stages={
      'reference_review':{'status':'in_progress','evidence':[record(ANCHOR/'assembled-anchor-v01.json'),record(ANCHOR/'personal-source-review-v01.md')],'notes':['Source reconstruction bounds declared; no Java/Minecraft parity or human form approval']},
      'model_build':{'status':'failed','evidence':evidence('evidence/personal-form-review-v01.md'),'notes':['First independent original form is readable but rectangular head, flat wings and stepped tail remain needs-change']},
      'texture_surface':{'status':'failed','evidence':evidence('evidence/personal-surface-rig-review-v01.md'),'notes':['Owned diagnostic atlas; smooth coverts, nearly constant breast and unreadable amber eye intention']},
      'rig_animation':{'status':'failed','evidence':evidence('evidence/rig-source-diagnostics-v01.json'),'notes':['Head parent hinge reserve below .10; floor penetration and foot drift; WingFold sign moves inward; no runtime/parser evidence']},
      'gameplay_effects':{'status':'pending','evidence':[],'notes':['No new entity, Java gameplay, runtime assets or effect request; out of this independent modelling scope']},
      'visual_release_qa':{'status':'failed','evidence':evidence('evidence/final-evidence-and-originals-guard-v01.json'),'notes':['No human/editor/client/FPS approval; diagnostic study only']}}
    artifacts=[record(p) for p in sorted(CANDIDATE.rglob('*')) if p.is_file() and p.suffix in ['.bbmodel','.png'] and 'renders' not in p.parts]
    artifacts += [record(p) for p in sorted(export.glob('*.json'))]
    manifest={'schema':1,'candidate_id':'skill-eval-cavebird/independent-v01-20261012','mob':'skill-eval-cavebird','name':'independent-v01-20261012','created_at':datetime.now(timezone.utc).isoformat(),'project_root':str(ROOT),'references':[record(native/'cockatrice_0.png'),record(native/'cockatrice_1.png'),record(ANCHOR/'assembled-anchor-v01.json')],'generator':{'mode':'manual','paid':False,'network':False,'max_attempts':1,'executed':True},'stages':stages,'form_review':{'status':'pending','decision':None,'reviewer':None,'rationale':None,'evidence':[],'reviewed_at':None,'history':[]},'artifacts':artifacts,'promotion':'blocked','guardrails':{'runtime_assets_untouched':True,'references_copied':True,'reference_copy_scope':'Exact raw bytes retained only in read-time evidence freeze; no foreign pixels/geometry in owned model','paid_calls_allowed':False,'automatic_uploads_allowed':False},'bookkeeping':'Manifest manually created after actual manual authoring/export/render processes; init-candidate was not executed. No human approval is inferred.'}
    save_new(CANDIDATE/'manifest.json',manifest)
    print(json.dumps({'decoded_render_images':len(image_records),'personally_viewed_images':len(saved_review),'protected_original_files':len(frozen['runtime_guard']),'originals_changed':0,'manifest_created_manually':True,'promotion':'blocked'}))


if __name__=='__main__':main()
