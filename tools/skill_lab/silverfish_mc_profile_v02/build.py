"""Isolated sparse-cuboid body replacement and original region-owned atlas."""
import base64
import copy
import hashlib
import importlib.util
import itertools
import json
import math
from pathlib import Path
import subprocess
import sys
import uuid
from collections import Counter
from PIL import Image

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[3]
BASE = ROOT/'Modelle/Exports/umr-studio/corrupted-silverfish/mc-style-v01-20261013'
OUT = ROOT/'Modelle/Exports/umr-studio/corrupted-silverfish/mc-profile-v02-20261013'
SKILL = ROOT/'docs/research/iceandfire-corpus-20261011/skill-revisions/v18-review/icefire-creature-modeling'


def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def load(p): return json.loads(Path(p).read_text(encoding='utf8'))
def save(p, value):
    p.parent.mkdir(parents=True, exist_ok=True)
    with p.open('x', encoding='utf8') as stream: json.dump(value, stream, indent=2, ensure_ascii=False)


def module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    api = importlib.util.module_from_spec(spec); spec.loader.exec_module(api)
    return api


atlas_api = module('profile_atlas', SKILL/'scripts/compact_owned_atlas.py')
field_api = module('profile_field', SKILL/'scripts/paint_semantic_atlas.py')
sys.path.insert(0, str(ROOT/'tools/skill_lab/silverfish_v26'))
from build_model import rotate, reserve, composed, prune

TARGETS = {
    '7547a512-7959-583c-8091-02bbed876311', '1da16fec-d7de-52e8-b0d5-2ac380e7990a',
    'ed9c3462-352d-5b9d-b3e8-d41077a5f657', '4ada6346-924c-5339-9b36-bc0afdafe36a',
    '7c4dca54-3c37-5089-9096-571357906b78', 'eb1c801d-163f-5388-8a9f-afa9d9fb9dff',
    'afc0bdcf-3ee2-5e1b-97b8-27d9380b7a8c', '577afe4d-45c6-5916-9604-d354d04ff4f8'}
PALETTES = {
    'armor': [(63,68,73),(84,91,97),(109,118,122),(130,139,142),(154,163,163),(179,186,184),(205,211,206)],
    'chitin': [(25,17,34),(38,25,48),(53,33,64),(70,43,82),(91,54,102),(118,68,127)],
    'corruption': [(65,22,59),(94,27,77),(125,33,97),(158,42,116),(188,59,138)]}
UNITS = {
    'segment_1': {'centre':[0,4.35,-2.45], 'pitch':-6, 'core':[9.4,4.5,5.6],
                  'shell_y':7.35,'shell_z':-2.65,'shell_depth':3.95,'shell_angle':28},
    'segment_2': {'centre':[0,4.35,1.6], 'pitch':9, 'core':[9.5,4.5,5.8],
                  'shell_y':7.15,'shell_z':1.75,'shell_depth':3.8,'shell_angle':27}}


def new_cube(template, name, owner, centre, size, rotation, role):
    cube = copy.deepcopy(template)
    for key in list(cube):
        if key.startswith(('v26_', 'surface_crystal', 'surface_eye')): cube.pop(key)
    cube.update(uuid=str(uuid.uuid5(uuid.NAMESPACE_URL, 'umr-mc-profile-v02:'+name)), name=name,
                rig_bone=owner, material_role=role, surface_region='body' if role=='chitin' else role,
                origin=list(centre), rotation=list(rotation),
                **{'from':[c-s/2 for c,s in zip(centre,size)], 'to':[c+s/2 for c,s in zip(centre,size)]})
    cube['profile_study'] = {'anatomy_unit':owner,'nominal_new_face_texels_per_unit':2,
                              'representation':'closed rigid cuboid; no smooth mesh', 'approved':False}
    return cube


def construct(source):
    by_id = {c['uuid']:c for c in source['elements']}
    assert TARGETS <= set(by_id)
    protected = [copy.deepcopy(c) for c in source['elements'] if c['uuid'] not in TARGETS]
    template = by_id['4ada6346-924c-5339-9b36-bc0afdafe36a']; added=[]
    for owner, unit in UNITS.items():
        added.append(new_cube(template, owner+'_whole_chitin', owner, unit['centre'], unit['core'], [unit['pitch'],0,0], 'chitin'))
        for sign in (-1,1):
            # A half-width plate, not a full-width slab crossing the entire body.
            centre = [sign*2.05, unit['shell_y'], unit['shell_z']]
            added.append(new_cube(template, owner+('_shell_left' if sign<0 else '_shell_right'),owner,
                         centre,[5.45,1.8,unit['shell_depth']],composed(unit['pitch'],-sign*unit['shell_angle']),'armor'))
    result=copy.deepcopy(source); result['elements']=protected+added
    groups={owner:[c['uuid'] for c in added if c['rig_bone']==owner] for owner in UNITS}
    result['outliner']=prune(source['outliner'],TARGETS,groups)
    assert result['animations']==source['animations']
    field_api.verify_owners(result)
    for cube in result['elements']: field_api.validate_cube(cube)
    assert len(protected)==63 and len(added)==6
    return result,protected,added


def paint(cube, point):
    unit=UNITS[cube['rig_bone']]
    x,y,z=rotate([v-o for v,o in zip(point,unit['centre'])],[-unit['pitch'],0,0])
    # Common physical half-unit grid, shared by both shell halves; not UV frames.
    x,y,z=[math.floor(v*2+1e-8)/2 for v in (x,y,z)]
    if cube['material_role']=='armor':
        edge=z-.18*abs(x)
        index,category=3,'plate_mid'
        if -.8<edge<-.5: index,category=1,'transverse_plate_seam'
        elif -.5<=edge<-.2: index,category=5,'seam_light_edge'
        elif edge < -1.35: index,category=4,'leading_plane'
        elif edge > 1.2: index,category=2,'trailing_plane'
        elif abs(x)<1 and -.2<z<1.3: index,category=4,'dorsal_ridge'
        elif 2<abs(x)<3.4 and -.1<edge<1.1: index,category=2,'flank_cluster'
        if 1.2<abs(x)<2.3 and -.4<z<.1: index,category=6,'limited_wear'
        return PALETTES['armor'][index],category
    t=z/(unit['core'][2]/2)
    index,category=2,'body_base'
    if y < -1.25: index,category=1,'ventral_field'
    if abs(t)>.80: index,category=0,'segment_joint'
    elif -.8<t<-.55: index,category=3,'segment_counteredge'
    elif -1.7<y<-.9 and abs(t)<.5: index,category=2,'ventral_medium_plate'
    elif -.3<y<.6 and abs(t)<.5: index,category=3,'flank_medium_plate'
    if abs(x)>2.6 and -1.0<y<1.4 and abs(t+.30)<(.37-.10*abs(y)):
        return PALETTES['corruption'][2 if y<.4 else 3],'bounded_corruption'
    return PALETTES['chitin'][index],category


def surface(source, result, added):
    old_image,_=atlas_api.source_image(source)
    original={c['uuid']:c for c in source['elements']}; new_ids={c['uuid'] for c in added}
    blocks=[]; ledger=[]
    for ci,cube in enumerate(result['elements']):
        dims=[b-a for a,b in zip(cube['from'],cube['to'])]
        for face in field_api.FACES:
            counts=Counter()
            if cube['uuid'] in new_ids:
                axes=field_api.AXES[face]; w,h=[max(2,math.ceil(dims[a]*2)) for a in axes]
                block=Image.new('RGBA',(w+4,h+4))
                for py in range(h):
                    for px in range(w):
                        point=field_api.author_point(cube,field_api.face_local(cube,face,(px+.5)/w,(py+.5)/h))
                        rgb,category=paint(cube,point); counts[category]+=1
                        block.putpixel((px+2,py+2),(*rgb,255))
                for py in range(h+4):
                    for px in range(w+4):
                        if px<2 or py<2 or px>=w+2 or py>=h+2:
                            block.putpixel((px,py),block.getpixel((max(2,min(w+1,px)),max(2,min(h+1,py)))))
            else:
                a,b,c,d=original[cube['uuid']]['faces'][face]['uv']; w,h=c-a,d-b
                block=old_image.crop((a-2,b-2,c+2,d+2))
            bid=len(blocks); blocks.append({'id':bid,'size':block.size,'image':block})
            ledger.append({'uuid':cube['uuid'],'cube_index':ci,'face':face,'pixel_size':[w,h],
                           'new_surface':cube['uuid'] in new_ids,'category_texels':dict(counts)})
    places=atlas_api.pack(blocks,(256,256),'area'); assert places is not None
    image=Image.new('RGBA',(256,256)); document=copy.deepcopy(result)
    for block,row in zip(blocks,ledger):
        x,y,w,h=places[block['id']]; image.paste(block['image'],(x,y))
        document['elements'][row['cube_index']]['faces'][row['face']]['uv']=[x+2,y+2,x+w-2,y+h-2]
    document['resolution']={'width':256,'height':256}
    document['textures'][0].update(width=256,height=256,source='data:image/png;base64,'+base64.b64encode(atlas_api.png(image)).decode())
    final,atlas,packing=atlas_api.compact(document)
    for row in ledger:
        cube=final['elements'][row['cube_index']]; uv=cube['faces'][row['face']]['uv']; row['uv']=uv
        if not row['new_surface']:
            a,b,c,d=original[row['uuid']]['faces'][row['face']]['uv']
            before=old_image.crop((a-2,b-2,c+2,d+2)); after=atlas.crop((uv[0]-2,uv[1]-2,uv[2]+2,uv[3]+2))
            assert before.size==after.size and before.tobytes()==after.tobytes()
        else:
            dimensions=[b-a for a,b in zip(cube['from'],cube['to'])]
            axes=field_api.AXES[row['face']]
            row['physical_size']=[dimensions[a] for a in axes]
            row['texels_per_model_unit']=[row['pixel_size'][i]/row['physical_size'][i] for i in (0,1)]
    return final,atlas,ledger,packing


def witnesses(document):
    bones={}
    def walk(nodes,parent=None):
        for node in nodes:
            if isinstance(node,dict): bones[node['name']]={**node,'parent':parent}; walk(node['children'],node['name'])
    walk(document['outliner']); rows=[]
    for name in ['segment_1','segment_2','segment_3','leg_1_-1','leg_1_1','leg_2_-1','leg_2_1']:
        point=bones[name]['origin']; parent=bones[name]['parent']
        sides=[]
        for owner in (parent,name):
            choices=[(reserve(c,point),c['uuid']) for c in document['elements'] if c['rig_bone']==owner]
            best=max(choices); sides.append({'owner':owner,'reserve':best[0],'part':best[1]})
        rows.append({'connection':name,'point':point,'sides':sides,'passes_0_1':all(s['reserve']>=.1-1e-7 for s in sides)})
    for owner in UNITS:
        cube=next(c for c in document['elements'] if c['name']=='main_crystal_'+owner[-1]+'_0'); point=cube['origin']
        choices=[(reserve(c,point),c['uuid']) for c in document['elements'] if c['rig_bone']==owner and c['material_role']!='crystal']
        best=max(choices); rows.append({'connection':cube['name'],'point':point,'body_reserve':best[0],
                                     'body_part':best[1],'crystal_reserve':reserve(cube,point),
                                     'passes_0_1':min(best[0],reserve(cube,point))>=.1-1e-7})
    return rows


def main():
    assert not OUT.exists(), 'Never overwrite a candidate'
    source_path=BASE/'surface/silverfish-body-paint.bbmodel'
    assert sha(source_path)=='c9e01853f4f81b118f1152e8568088bfe66a16ca75b6841e9a34458c87a65b42'
    old_binding=load(BASE/'evidence/input-binding.json')
    # Concurrent Ocelot v302 prepended a fully read section; removing only that
    # section reproduces the previously fully read 9afc78... state exactly.
    assert sha(ROOT/'docs/UMR_ACTIVE_PROJECT_STATE.md')=='a1843e71ca7c3b241f5c6909b67244830f0c15eb9f96ff728e077cb5c39c3a71'
    for row in old_binding['runtime_guard']: assert sha(row['path'])==row['sha256']
    source=load(source_path); result,protected,added=construct(source)
    if '--dry-run' in sys.argv:
        print(json.dumps({'new_parts':added,'witnesses':witnesses(result)})); return
    inspect=subprocess.run([sys.executable,'plugins/umr-studio/scripts/umr_studio.py','inspect','--json'],cwd=ROOT,capture_output=True,text=True,check=True)
    init=subprocess.run([sys.executable,'plugins/umr-studio/scripts/umr_studio.py','init-candidate','--mob','corrupted-silverfish','--name',OUT.name,
                         '--reference','Modelle/Exports/corrupted_silverfish_v2/concept/corrupted_silverfish_concept_v2.png','--generator','manual'],cwd=ROOT,capture_output=True,text=True,check=True)
    save(OUT/'evidence/project-inspection.json',json.loads(inspect.stdout)); save(OUT/'evidence/init-result.json',json.loads(init.stdout))
    inputs=[source_path,BASE/'surface/editor-oracle.json',BASE/'surface/render-report.json',BASE/'surface/renders/paint.blend',Path(__file__),
            ROOT/'AGENTS.md',ROOT/'docs/UMR_ACTIVE_PROJECT_STATE.md',ROOT/'.agents/skills/umr-project-truth/SKILL.md',
            ROOT/'tools/skill_lab/silverfish_v26/build_model.py',ROOT/'tools/skill_lab/silverfish_v26/editor_source_oracle.mjs',ROOT/'tools/visual_qa/blockbench_cube_uv_oracle.mjs',
            SKILL/'scripts/compact_owned_atlas.py',SKILL/'scripts/paint_semantic_atlas.py']
    inputs += [Path('C:/Users/Andrin/.codex/skills')/name/'SKILL.md' for name in ('tool-aware-workflow','tool-router','german-umlauts','icefire-creature-modeling')]
    inputs += [Path('C:/Users/Andrin/.codex/skills/icefire-creature-modeling/references/corpus-patterns.md')]
    inputs += [SKILL/'references'/name for name in ('attachment-motion-regression.md','surface-role-and-regression.md','indexed-quad-transfer.md','minecraft-style-and-atlas-budget.md')]
    inputs += [Path('C:/Users/Andrin/.codex/plugins/cache/umr-local/umr-studio/0.1.0/skills')/name/'SKILL.md' for name in ('umr-reference-review','umr-model-build','umr-texture-surface')]
    inputs += [ROOT/'Modelle/Exports'/name for name in ('corrupted_silverfish_v2/concept/corrupted_silverfish_concept_v2.png','corrupted_silverfish_v5/tripo_input/right.png')]
    save(OUT/'evidence/input-binding.json',{'inputs':[{'path':str(p),'sha256':sha(p)} for p in inputs], 'runtime_guard':old_binding['runtime_guard'],
        'unchanged_full_state_read_reused_sha256':sha(ROOT/'docs/UMR_ACTIVE_PROJECT_STATE.md'),
        'previous_goal_turn':'progress: actual atlas/material change, native captures and independent caller defect repaired'})
    final,atlas,ledger,packing=surface(source,result,added)
    model=OUT/'model'; model.mkdir()
    save(model/'silverfish-profile.bbmodel',final)
    with (model/'silverfish-profile.png').open('xb') as stream: stream.write(atlas_api.png(atlas))
    final_by_id={c['uuid']:c for c in final['elements']}
    for old in protected:
        restored=copy.deepcopy(final_by_id[old['uuid']]); restored['faces']=old['faces']; assert restored==old
    assert final['animations']==source['animations']
    rows=witnesses(final)
    save(OUT/'evidence/construction.json',{'source_sha256':sha(source_path),'model_sha256':sha(model/'silverfish-profile.bbmodel'),
        'removed_whole_body_parts':[c for c in source['elements'] if c['uuid'] in TARGETS], 'new_whole_body_parts':added,
        'protected_geometry_records':63,'protected_face_and_gutter_pixels':378,'protected_crystal_parts':29,
        'bones':23,'stored_clips':5,'cubes':len(final['elements']),'quads':len(final['elements'])*6,
        'longitudinal_plan':'Two separate upper masses, S1 -6 degrees and S2 +9; shorter roof depth leaves anatomical joints visible.',
        'cross_section_plan':'One connected chitin mass supports unchanged hips; two short half-width inclined plates overlap at ridge and body, replacing crossed full-width bodies and narrow keystones.',
        'parameters':UNITS,'attachment_witnesses':rows,'all_rest_attachment_points_pass':all(r['passes_0_1'] for r in rows),
        'surface_ledger':ledger,'packing':packing,'new_surface_density':'ceil(physical face axis length * 2); no inherited narrow-keystone UV stretching',
        'foreign_pixels_used':False,'form_material_motion_runtime_approved':False,
        'limits':['Point reserves only, not moving-joint/collision proof','Unchanged crystal/leg form defects remain','No exact generated-reference camera or recovered hidden anatomy']})
    for row in load(OUT/'evidence/input-binding.json')['inputs']+old_binding['runtime_guard']: assert sha(row['path'])==row['sha256']
    print(json.dumps({'candidate':str(OUT),'cubes':len(final['elements']),'quads':len(final['elements'])*6,'atlas':list(atlas.size),
                      'protected_pixels_faces':378,'crystals':29,'rest_attachment_points_pass':all(r['passes_0_1'] for r in rows)}))


if __name__=='__main__': main()
