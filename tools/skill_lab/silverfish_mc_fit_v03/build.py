"""Coupled narrow cuboid cores and whole femurs; source atlas is diagnostic only."""
import copy
import hashlib
import importlib.util
import itertools
import json
import math
from pathlib import Path
import subprocess
import sys
import unittest

sys.dont_write_bytecode=True
ROOT=Path(__file__).resolve().parents[3]
BASE=ROOT/'Modelle/Exports/umr-studio/corrupted-silverfish/mc-profile-v02-20261013'
OUT=ROOT/'Modelle/Exports/umr-studio/corrupted-silverfish/mc-fit-v03-20261013'
HELPER=ROOT/'tools/skill_lab/silverfish_mc_profile_v02/build.py'
spec=importlib.util.spec_from_file_location('fit_source_helpers',HELPER); helpers=importlib.util.module_from_spec(spec); spec.loader.exec_module(helpers)
reserve,rotate=helpers.reserve,helpers.rotate
SOURCE=BASE/'surface-v2/silverfish-profile.bbmodel'
STATE_SHA='e319f403fa4db311823f39e03c5fec6e8e9fdcdbf3929a5f1f2bc0debbad8a2b'

def load(p): return json.loads(Path(p).read_text(encoding='utf8'))
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def save(p,value):
    p.parent.mkdir(parents=True,exist_ok=True)
    with p.open('x',encoding='utf8') as stream: json.dump(value,stream,ensure_ascii=False,indent=2)


def groups(nodes):
    result={}
    def visit(children,parent=None):
        for node in children:
            if isinstance(node,dict):
                assert node['rotation']==[0,0,0] and node['name'] not in result
                result[node['name']]={'node':node,'parent':parent}; visit(node['children'],node['name'])
    visit(nodes); return result


def bar(old,hip,knee,padding=.45):
    if padding<.1 or hip[2]!=knee[2] or abs(hip[0]-knee[0])<1e-8: raise ValueError('Planar endpoint bar with internal reserve required')
    centre=[(a+b)/2 for a,b in zip(hip,knee)]
    length=math.hypot(knee[0]-hip[0],knee[1]-hip[1])+2*padding
    size=[length,old['to'][1]-old['from'][1],old['to'][2]-old['from'][2]]
    result=copy.deepcopy(old)
    result.update(origin=centre,rotation=[0,0,math.degrees(math.atan((knee[1]-hip[1])/(knee[0]-hip[0])))],
        **{'from':[c-s/2 for c,s in zip(centre,size)],'to':[c+s/2 for c,s in zip(centre,size)]})
    assert min(reserve(result,p) for p in (hip,knee))>=padding-1e-8
    return result


def construct(source):
    result=copy.deepcopy(source); bones=groups(result['outliner']); named={c['name']:c for c in result['elements']}
    changed=[]; hips=[]
    for number in (1,2):
        core=named[f'segment_{number}_whole_chitin']; width,height=7.6,3.6
        centre=core['origin']; core['from'][:2]=[centre[0]-width/2,centre[1]-height/2]; core['to'][:2]=[centre[0]+width/2,centre[1]+height/2]
        changed.append(core['uuid'])
        for side in (-1,1):
            owner=f'leg_{number}_{side}'; bone=bones[owner]['node']; knee=bones[f'tibia_{number}_{side}']['node']['origin']
            previous=list(bone['origin']); hip=[side*3.3,*previous[1:]]; bone['origin']=hip
            old=named[f'femur_{number}_{side}']; new=bar(old,hip,knee); old.update(new); changed.append(old['uuid'])
            hips.append({'owner':owner,'old_hip':previous,'hip':hip,'knee':knee,'femur_uuid':old['uuid'],'core_uuid':core['uuid'],
                         'old_hip_in_new_core_reserve':reserve(core,previous)})
    assert len(changed)==6
    for cube in result['elements']: helpers.field_api.validate_cube(cube)
    helpers.field_api.verify_owners(result)
    return result,changed,hips


def witnesses(result,hips):
    bones=groups(result['outliner']); rows=[]
    for name in ['segment_1','segment_2','segment_3']+[r['owner'] for r in hips]+[r['owner'].replace('leg_','tibia_') for r in hips]:
        point=bones[name]['node']['origin']; sides=[]
        for owner in (bones[name]['parent'],name):
            value,uid=max((reserve(c,point),c['uuid']) for c in result['elements'] if c['rig_bone']==owner)
            sides.append({'owner':owner,'part':uid,'reserve':value})
        rows.append({'connection':name,'point':point,'sides':sides})
    assert all(min(s['reserve'] for s in r['sides'])>=.1-1e-8 for r in rows)
    # Same-owner core/shell connection: explicit bounded grid, not a motion claim.
    internal=[]; named={c['name']:c for c in result['elements']}
    for number in (1,2):
        core=named[f'segment_{number}_whole_chitin']
        for side,label in ((-1,'left'),(1,'right')):
            shell=named[f'segment_{number}_shell_{label}']; options=[]
            for x,y,z in itertools.product((2.9,3.1,3.3,3.5),(5.6,5.8,6.0),(core['origin'][2]-.4,core['origin'][2],core['origin'][2]+.4)):
                p=[side*x,y,z]; values=[reserve(c,p) for c in (core,shell)]; options.append((min(values),p,values))
            best=max(options); assert best[0]>.1,(number,label,best)
            internal.append({'parts':[core['uuid'],shell['uuid']],'point':best[1],'reserves':best[2],'minimum':best[0]})
    return rows,internal


class FitTests(unittest.TestCase):
    def setUp(self): self.source=load(SOURCE)
    def test_deterministic_and_source_immutable(self):
        before=copy.deepcopy(self.source); self.assertEqual(construct(self.source),construct(self.source)); self.assertEqual(before,self.source)
    def test_six_changed_parts_and_all_crystals_preserved(self):
        now,changed,_=construct(self.source); old={c['uuid']:c for c in self.source['elements']}
        self.assertEqual(len(now['elements']),69); self.assertEqual(len(changed),6)
        for c in now['elements']:
            if c['uuid'] not in changed or c.get('material_role')=='crystal': self.assertEqual(c,old[c['uuid']])
        self.assertEqual(sum(c.get('material_role')=='crystal' for c in now['elements']),29)
    def test_old_hips_would_fail_narrow_body(self):
        _,_,hips=construct(self.source); self.assertTrue(all(h['old_hip_in_new_core_reserve']<0 for h in hips))
    def test_all_affected_sided_connections_and_shell_overlap(self):
        now,_,hips=construct(self.source); rows,internal=witnesses(now,hips); self.assertEqual(len(rows),11); self.assertEqual(len(internal),4)
    def test_zero_padding_is_rejected(self):
        now,_,hips=construct(self.source); h=hips[0]; old=next(c for c in now['elements'] if c['uuid']==h['femur_uuid'])
        with self.assertRaises(ValueError): bar(old,h['hip'],h['knee'],0)
    def test_only_four_bone_origins_change_and_clips_are_not_reauthored(self):
        now,_,hips=construct(self.source); a,b=groups(self.source['outliner']),groups(now['outliner'])
        for name in a:
            original=copy.deepcopy(a[name]['node']); current=copy.deepcopy(b[name]['node']); original.pop('children');current.pop('children')
            if name in {h['owner'] for h in hips}: original['origin']=current['origin']
            self.assertEqual(original,current)
        self.assertEqual(now['animations'],self.source['animations'])


def main():
    suite=unittest.defaultTestLoader.loadTestsFromTestCase(FitTests); tests=unittest.TextTestRunner(verbosity=2).run(suite); assert tests.wasSuccessful()
    source=load(SOURCE); result,changed,hips=construct(source); joints,internal=witnesses(result,hips)
    print(json.dumps({'geometry':'69 cuboids / 414 quads; only two cores and four whole femurs changed','hips':hips,'internal':internal}))
    if '--dry-run' in sys.argv: return
    assert not OUT.exists() and sha(SOURCE)=='3d47ecaa6a35a8891fc2a812f277224690626f3842461d86f910ade0625a3ece'
    assert sha(ROOT/'docs/UMR_ACTIVE_PROJECT_STATE.md')==STATE_SHA
    runtime=load(BASE/'evidence/input-binding.json')['runtime_guard']
    for row in runtime: assert sha(row['path'])==row['sha256']
    inspected=subprocess.run([sys.executable,'plugins/umr-studio/scripts/umr_studio.py','inspect','--json'],cwd=ROOT,capture_output=True,text=True,check=True)
    initialized=subprocess.run([sys.executable,'plugins/umr-studio/scripts/umr_studio.py','init-candidate','--mob','corrupted-silverfish','--name',OUT.name,
        '--reference','Modelle/Exports/corrupted_silverfish_v2/concept/corrupted_silverfish_concept_v2.png','--generator','manual'],cwd=ROOT,capture_output=True,text=True,check=True)
    files=[SOURCE,BASE/'surface-v2/editor-oracle.json',BASE/'surface-v2/render-report.json',BASE/'surface-v2/renders/surface.blend',HELPER,Path(__file__),
        ROOT/'AGENTS.md',ROOT/'.agents/skills/umr-project-truth/SKILL.md',ROOT/'docs/UMR_ACTIVE_PROJECT_STATE.md',ROOT/'gradle.properties',
        ROOT/'tools/skill_lab/silverfish_v26/build_model.py',ROOT/'tools/skill_lab/silverfish_v26/editor_source_oracle.mjs',
        ROOT/'docs/research/iceandfire-corpus-20261011/source/src/main/java/com/github/alexthe666/iceandfire/client/model/ModelMyrmexWorker.java']
    skills=Path('C:/Users/Andrin/.codex/skills'); umr=Path('C:/Users/Andrin/.codex/plugins/cache/umr-local/umr-studio/0.1.0/skills')
    files += [skills/n/'SKILL.md' for n in ('tool-aware-workflow','tool-router','german-umlauts','icefire-creature-modeling')]
    files += [skills/'icefire-creature-modeling/references'/n for n in ('corpus-patterns.md','articulated-feature-clearance.md')]
    files += [umr/n/'SKILL.md' for n in ('umr-reference-review','umr-model-build','umr-texture-surface','umr-rig-animation')]
    files += [helpers.SKILL/'references/minecraft-style-and-atlas-budget.md',helpers.SKILL/'scripts/paint_semantic_atlas.py']
    save(OUT/'evidence/project-inspection.json',json.loads(inspected.stdout)); save(OUT/'evidence/init-result.json',json.loads(initialized.stdout))
    save(OUT/'evidence/input-binding.json',{'inputs':[{'path':str(p),'sha256':sha(p)} for p in files],'runtime_guard':runtime,
        'previous_turn':'progress: actual crystal comparison and bounded texture/geometry evidence',
        'state_delta':'Full v303 prefix read; its removal exactly reconstructs prior fully read a1843e71...9c3a71 state',
        'rig_skill_version_note':'Actual gradle GeckoLib4.8.4, not stale skill4.8.3'})
    save(OUT/'model/silverfish-fit.bbmodel',result)
    density=[]
    for c in result['elements']:
        if c['uuid'] not in changed: continue
        for face,r in c['faces'].items():
            dimensions=[c['to'][a]-c['from'][a] for a in helpers.field_api.AXES[face]]; u=r['uv']
            density.append({'uuid':c['uuid'],'face':face,'physical_dimensions':dimensions,'pixels':[u[2]-u[0],u[3]-u[1]],
                'density':[(u[2]-u[0])/dimensions[0],(u[3]-u[1])/dimensions[1]]})
    save(OUT/'evidence/construction.json',{'script_sha256':sha(__file__),'tests':tests.testsRun,'passed':True,'changed_uuids':changed,'hips':hips,
        'joint_witnesses':joints,'internal_witnesses':internal,'new_physical_density':density,'protected_parts':63,'crystal_parts':29,
        'atlas_pixels_UV_exact':True,'surface_approval':False,'clips_exact_but_new_hip_trajectories_unverified':True,
        'scope':'Coupled core-size/hip/femur hypothesis; preserved feet/knees in rest only. No facet crystals adopted.'})
    print('CUBOID_FIT_SOURCE_READY cubes=69 changed=6 hip_origins=4 texture=unchanged_diagnostic')


if __name__=='__main__': main()
