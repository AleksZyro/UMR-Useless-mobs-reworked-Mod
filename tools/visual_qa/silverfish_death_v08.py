"""Author a death-only candidate; preserve geometry, atlas, other clips and old assets."""
import copy
import hashlib
import importlib.util
import itertools
import json
import math
from pathlib import Path
import shutil
import subprocess
import sys
import uuid

ROOT = Path(__file__).resolve().parents[2]
BASE = ROOT/'Modelle/Exports/umr-studio/corrupted-silverfish/mc-backplate-v07-20261013'
OUT = BASE.parent/'mc-death-curl-v08-20261013'
SOURCE = BASE/'model/silverfish-backplate.bbmodel'
REFERENCE = Path('C:/Users/Andrin/AppData/Local/Temp/codex-clipboard-0e702b12-154c-4495-8533-90fcb78a5e7e.png')
ASSETS = ROOT/'src/main/mobs/endermite/resources/assets/usless_mobs'
spec = importlib.util.spec_from_file_location('v06_death_helpers', ROOT/'tools/skill_lab/silverfish_animation_v06/build.py')
b = importlib.util.module_from_spec(spec)
spec.loader.exec_module(b)


def save(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('x', encoding='utf8') as stream:
        json.dump(value, stream, indent=2, ensure_ascii=False)


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def posed_points(doc, skeleton, values):
    transforms = {}
    for name, bone in skeleton.items():
        value = values.get(name, {})
        local = b.oracle.pivot_matrix(bone['origin'], value.get('rotation', [0,0,0]), value.get('position', [0,0,0]))
        transforms[name] = b.oracle.multiply(transforms[bone['parent_name']], local) if bone['parent_name'] else local
    for part in doc['elements']:
        matrix = b.oracle.multiply(transforms[part['rig_bone']], b.oracle.pivot_matrix(part['origin'], part.get('rotation',[0,0,0])))
        for corner in itertools.product(*zip(part['from'], part['to'])):
            yield b.oracle.point(matrix, corner)


def death_values(t):
    roll = b.keyed_curve([(0,0),(.10,-10),(.55,105),(.85,183),(1.1,178),(1.35,180),(1.8,180)], t)
    values = {'root': {'rotation': [0,0,roll]}, 'head': {'rotation': [7*b.smooth(min(t/.7,1)),0,0]}}
    for pair in range(3):
        curl = b.smooth(max(0,min((t-.14-pair*.025)/.58,1)))
        # Two short, decaying shivers after the roll; rest is held from 1.45 seconds.
        phase = max(0,min((t-.82)/.63,1))
        twitch = math.sin(phase*4*math.pi)*math.sin(phase*math.pi)**2 * (1-phase) * 7
        for side in (-1,1):
            values[f'leg_{pair}_{side}'] = {'rotation': [0,0,-side*((26+pair*3)*curl+twitch)]}
            values[f'tibia_{pair}_{side}'] = {'rotation': [0,0,-side*((70+pair*3)*curl-twitch*1.5)]}
    for side in (-1,1):
        values[f'mandible_{side}'] = {'rotation': [0,side*5*b.smooth(min(t/.6,1)),0]}
    return values


def construct(doc):
    result = copy.deepcopy(doc)
    skeleton = b.motion.bones(doc)
    previous = next(a for a in result['animations'] if a['name'].endswith('.death'))
    previous.update(length=1.8, loop='hold', snapping=40, animators={},
                    uuid=str(uuid.uuid5(uuid.NAMESPACE_URL,'umr/death-curl-v08')))
    for frame in range(73):
        t = frame/40
        values = death_values(t)
        # Keep even the longest back crystal above the floor during the full roll.
        lowest = min(p[1] for p in posed_points(doc, skeleton, values))
        values['root']['position'] = [0,max(0,.05-lowest),0]
        for name,bone in skeleton.items():
            channels = {'rotation': values.get(name,{}).get('rotation',[0,0,0])}
            if name == 'root': channels['position'] = values['root']['position']
            track = previous['animators'].setdefault(bone['uuid'], {'name':name,'type':'bone','keyframes':[]})
            for channel, vector in channels.items():
                track['keyframes'].append({'channel':channel, 'time':t, 'interpolation':'linear','easing':'linear',
                    'uuid':str(uuid.uuid5(uuid.NAMESPACE_URL,f'umr/death-v08/{name}/{channel}/{frame}')),
                    'data_points':[dict(zip('xyz',vector))]})
    return result


def main():
    assert not OUT.exists(), 'Never overwrite a candidate'
    subprocess.run([sys.executable,'plugins/umr-studio/scripts/umr_studio.py','init-candidate','--mob','corrupted-silverfish',
                    '--name',OUT.name,'--reference',str(REFERENCE),'--generator','manual'], cwd=ROOT, check=True, capture_output=True)
    inspect = subprocess.run([sys.executable,'plugins/umr-studio/scripts/umr_studio.py','inspect','--json'],cwd=ROOT,check=True,capture_output=True,text=True)
    save(OUT/'evidence/inspect-before.json',json.loads(inspect.stdout))
    paths = [SOURCE, ASSETS/'geo/silverfish_v07.geo.json', ASSETS/'textures/entity/silverfish_v06.png',
             ASSETS/'animations/silverfish_v06.animation.json', ROOT/'docs/UMR_ACTIVE_PROJECT_STATE.md',
             ROOT/'src/main/mobs/endermite/java/net/mysith/silverfish/CorruptedSilverfishEntity.java',
             ROOT/'src/main/mobs/endermite/java/net/mysith/client/CorruptedSilverfishCuboidRenderer.java',
             ROOT/'src/gametest/java/net/mysith/silverfish/SilverfishHitboxGameTests.java', ROOT/'tools/verify_umr_project_truth.py']
    records=[]
    for index,path in enumerate(paths):
        backup=OUT/'evidence/before'/f'{index:02}-{path.name}'
        backup.parent.mkdir(parents=True,exist_ok=True)
        shutil.copyfile(path,backup)
        records.append({'path':str(path),'copy':str(backup.relative_to(OUT)),'sha256':sha(path)})
    from PIL import Image
    with Image.open(REFERENCE) as image:
        image.load()
        source_image={'path':str(REFERENCE),'sha256':sha(REFERENCE),'size':list(image.size),
                      'view':'low oblique photo; curled legs visible; exact underside and joint angles unknown',
                      'scope':'pose reference only, no texture or photographic content copied'}
    save(OUT/'evidence/inputs.json', {'files':records,'reference':source_image})
    doc=json.loads(SOURCE.read_text(encoding='utf8'))
    result=construct(doc)
    model=OUT/'model/silverfish-death-curl.bbmodel'
    save(model,result)
    exported=OUT/'rig/silverfish_v08.animation.json'
    exported.parent.mkdir(exist_ok=True)
    run=subprocess.run(['C:/Program Files/nodejs/node.exe','tools/visual_qa/blockbench_animation_export.mjs',str(model),str(exported),b.ASAR,b.PLUGIN],cwd=ROOT,text=True,capture_output=True,check=True)
    save(OUT/'evidence/official-export.json',json.loads(run.stdout))
    print('DEATH_V08_AUTHORED',sha(model),sha(exported))


if __name__ == '__main__': main()
