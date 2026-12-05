"""Freeze inputs and create diagnostic delivery, never edit model/runtime assets."""
import copy
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import uuid

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT/'docs/research/iceandfire-corpus-20261011/renderer-channel-audit-20261013'
PREV = OUT.parent/'animation-channel-audit-20261013'
SKILL = OUT.parent/'skill-revisions/v19-review/icefire-creature-modeling'
V07 = ROOT/'Modelle/Exports/umr-studio/corrupted-silverfish/mc-backplate-v07-20261013'

def save(path, value):
    with path.open('x', encoding='utf8') as f: json.dump(value, f, indent=2)

def main():
    OUT.mkdir(); (OUT/'inputs').mkdir()
    paths = [SKILL/'SKILL.md', SKILL/'references/channel-and-loop-evidence.md',
        SKILL/'references/corpus-patterns.md', ROOT/'docs/UMR_ACTIVE_PROJECT_STATE.md',
        ROOT/'AGENTS.md', ROOT/'gradle.properties', V07/'model/silverfish-backplate.bbmodel',
        V07/'model/silverfish_v07.geo.json', V07/'rig/silverfish.animation.json',
        ROOT/'tools/visual_qa/blockbench_geckolib_export.mjs', ROOT/'tools/visual_qa/blockbench_animation_export.mjs',
        ROOT/'tools/visual_qa/GeckoLibChannelProbe.java',
        Path('C:/Users/Andrin/.codex/skills/icefire-creature-modeling/SKILL.md'),
        Path('C:/Users/Andrin/.codex/skills/.system/skill-creator/SKILL.md')]
    paths += list((ROOT/'src/main/mobs/endermite/java/net/mysith/silverfish').glob('*.java'))
    paths += list((ROOT/'src/main/mobs/endermite/resources/assets/usless_mobs').rglob('silverfish_v0*.*'))
    paths += [ROOT/'src/main/resources/assets/usless_mobs/sounds.json',
              ROOT/'src/main/mobs/endermite/java/net/mysith/client/particle/SilverfishCrystalParticle.java']
    records = []
    for i, p in enumerate(paths):
        dest=OUT/'inputs'/f'{i:02}-{p.name}'; shutil.copyfile(p,dest)
        records.append({'path':str(p),'copy':str(dest.relative_to(OUT)),
                        'sha256':hashlib.sha256(p.read_bytes()).hexdigest()})
    save(OUT/'input-record.json',records)
    # Add real geometry and nonuniform parent scale to the previous authoring fixture.
    doc=json.loads((PREV/'asymmetric-channels.bbmodel').read_bytes())
    doc['resolution']={'width':32,'height':32}; doc['elements']=[]
    parent=doc['outliner'][0];child=parent['children'][0]
    for group,pivot in ((parent,[2,3,1]),(child,[1,4,2])):
        group.update(origin=pivot, rotation=[0,0,0])
    for i,(owner,lo,hi,angles) in enumerate(((parent,[-3,2,-1],[1,5,2],[11,17,-13]),
                                          (child,[1.5,3.4,1.1],[3.5,8.4,8.1],[-17,11,25]))):
        uid=str(uuid.uuid5(uuid.NAMESPACE_URL,f'umr/renderer-channel/cube-{i}'))
        cube={'type':'cube','name':f'asymmetric_{i}','uuid':uid,'from':lo,'to':hi,
              'origin':owner['origin'],'rotation':angles,'box_uv':False,
              'faces':{f:{'uv':[i*8,0,i*8+7,7],'texture':0} for f in ('west','east','north','south','up','down')}}
        doc['elements'].append(cube);owner['children'].insert(0,uid)
    for clip in doc['animations']:
        keys=clip['animators'][parent['uuid']]['keyframes']
        for time,value in zip((0,.5,1),((1,1,1),(.8,1.25,1.1),(1.15,.75,1.3))):
            keys.append({'channel':'scale','time':time,'interpolation':'linear','easing':'linear',
                         'data_points':[dict(zip('xyz',value))]})
    save(OUT/'nested.bbmodel',doc)
    modes={'position':['position'],'scale':['scale'],'rotation':['rotation'],
           'mixed':['position','rotation','scale']}
    schedule=[{'label':'rest','clip':None,'seconds':0,'channels':[]}]
    for mode,channels in modes.items():
        steps=200 if mode=='mixed' else 50
        for i in range(steps+1):
            schedule.append({'label':f'{mode}-{i:03}','clip':doc['animations'][0]['name'],
                             'seconds':i/steps,'channels':channels})
    schedule.append({'label':'explicit-reset','clip':None,'seconds':0,'channels':[]})
    save(OUT/'nested-schedule.json',schedule)
    candidate=json.loads((V07/'model/silverfish-backplate.bbmodel').read_bytes())
    poses=[{'label':'rest','clip':None,'seconds':0,'channels':[]}]
    for clip in candidate['animations']:
        for i in range(5):
            poses.append({'label':clip['name'].rsplit('.',1)[1]+f'-{i}', 'clip':clip['name'],
                          'seconds':clip['length']*i/4,'channels':['position','rotation','scale']})
    poses.append({'label':'explicit-reset','clip':None,'seconds':0,'channels':[]})
    save(OUT/'silverfish-schedule.json',poses)
    asar='C:/Users/Andrin/AppData/Local/Programs/Blockbench/resources/app.asar'
    plugin='C:/Users/Andrin/AppData/Roaming/Blockbench/plugins/geckolib.js'
    for mode,script in (('geo','blockbench_geckolib_export.mjs'),('animation','blockbench_animation_export.mjs')):
        result=subprocess.run(['node',str(ROOT/'tools/visual_qa'/script),str(OUT/'nested.bbmodel'),
            str(OUT/f'nested.{mode}.json'),asar,plugin],cwd=ROOT,capture_output=True,text=True,check=True)
        (OUT/f'{mode}-export.log').write_text(result.stdout+result.stderr,encoding='utf8')
    print('RENDER_CHANNEL_PREPARED',len(schedule),len(poses),len(records))

if __name__=='__main__': main()
