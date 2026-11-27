"""Animation-only copy of the accepted sparse silverfish. Never promotes assets."""
import copy
import importlib.util
import json
import math
from pathlib import Path
import subprocess
import sys
import unittest
import uuid

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[3]
BASE = ROOT/'Modelle/Exports/umr-studio/corrupted-silverfish/mc-fit-hurt-v04-20261013'
OUT = BASE.parent/'mc-animation-v06-20261013'
SOURCE = BASE/'model/silverfish-fit-hurt.bbmodel'
MODEL = OUT/'model/silverfish-animated.bbmodel'
spec = importlib.util.spec_from_file_location('existing_motion', ROOT/'tools/skill_lab/silverfish_mc_fit_v03/motion.py')
motion = importlib.util.module_from_spec(spec); spec.loader.exec_module(motion)
load, sha, probe = motion.load, motion.sha, motion.probe
oracle = probe.oracle
ASAR = 'C:/Users/Andrin/AppData/Local/Programs/Blockbench/resources/app.asar'
PLUGIN = 'C:/Users/Andrin/AppData/Roaming/Blockbench/plugins/geckolib.js'
SOURCE_SHA = '44478d9beb163d0d7da84e823885fc35dc0f6dd12fe49ecaebd2687a5b61738f'


def save(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('x', encoding='utf8') as stream:
        json.dump(data, stream, indent=2, ensure_ascii=False)


def wrap(a):
    return (a+math.pi) % (2*math.pi)-math.pi


def nearest_sine_angle(x, y, target):
    radius = math.hypot(x, y)
    if abs(target) > radius:
        raise ValueError('Unreachable leg target')
    phase = math.atan2(y, x)
    a = math.asin(target/radius)
    return min((wrap(a-phase), wrap(math.pi-a-phase)), key=abs)


def euler(matrix):
    return [math.degrees(math.atan2(matrix[2][1], matrix[2][2])),
            math.degrees(math.asin(-matrix[2][0])),
            math.degrees(math.atan2(matrix[1][0], matrix[0][0]))]


def walking_leg(hip, knee, foot, phase):
    """Yaw + coupled lift, level sole; stance has constant longitudinal speed.

    Transverse stance drift remains measurable: this is not full world IK.
    """
    q = phase % 1
    if q < .5:
        z, lift_y = -.7+2.8*q, 0.
    else:
        r = (q-.5)*2
        z = .7+1.4*r-8.4*r*r+5.6*r*r*r
        lift_y = 1.15*math.sin(math.pi*r)**2
    dx, dy = knee[0]-hip[0], knee[1]-hip[1]
    lift = nearest_sine_angle(dx, dy, dy+lift_y)
    radial = math.cos(lift)*dx-math.sin(lift)*dy+foot[0]-knee[0]
    dz = foot[2]-hip[2]
    # -radial*sin(yaw) + dz*cos(yaw) = dz + stride offset.
    yaw = nearest_sine_angle(-radial, dz, dz+z)
    rotation = oracle.multiply(oracle.rotation([0, math.degrees(yaw), 0]),
                               oracle.rotation([0, 0, math.degrees(lift)]))
    return euler(rotation), [0., 0., -math.degrees(lift)], lift_y, z


def support_leg(hip, knee, roll, drop):
    p = math.radians(roll)
    hip_y = math.sin(p)*hip[0]+math.cos(p)*hip[1]+drop
    alpha = nearest_sine_angle(knee[0]-hip[0], knee[1]-hip[1], knee[1]-hip_y)
    return [0., 0., math.degrees(alpha)-roll], [0., 0., -math.degrees(alpha)]


def smooth(t):
    return t*t*(3-2*t)


def keyed_curve(keys, t):
    for (a, x), (b, y) in zip(keys, keys[1:]):
        if t <= b:
            return x+(y-x)*smooth(max(0., (t-a)/(b-a)))
    return keys[-1][1]


def construct(doc):
    result = copy.deepcopy(doc)
    skeleton = motion.bones(doc)
    foot = {p['rig_bone']: p['origin'] for p in doc['elements'] if p['name'].startswith('foot_')}
    template = doc['animations'][0]
    clips = []
    def clip(name, duration, loop):
        a = copy.deepcopy(template)
        a.update(name='animation.corrupted_silverfish.'+name, length=duration, loop=loop,
                 snapping=40, animators={}, uuid=str(uuid.uuid5(uuid.NAMESPACE_URL, 'umr/animation-v06/'+name)))
        clips.append(a)
        return a
    def key(a, bone, t, vector, channel='rotation'):
        uid = skeleton[bone]['uuid']
        tr = a['animators'].setdefault(uid, {'name': bone, 'type': 'bone', 'keyframes': []})
        tr['keyframes'].append({'channel': channel, 'time': round(t, 6), 'interpolation': 'linear',
            'easing': 'linear', 'uuid': str(uuid.uuid5(uuid.NAMESPACE_URL, f"{a['name']}/{bone}/{channel}/{t:.6f}")),
            'data_points': [dict(zip('xyz', [0. if abs(v)<1e-12 else v for v in vector]))]})
    a = clip('idle', 2., 'loop')
    for i in range(17):
        t, s = i/8, math.sin(2*math.pi*i/16)
        key(a, 'head', t, [-.8*(1-math.cos(2*math.pi*i/16)), 1.2*s, 0])
        for n, amount in [('segment_3', .7), ('segment_4', -.9), ('segment_5', 1.2), ('tail_tip', 1.6)]:
            key(a, n, t, [0, amount*s, 0])
        for side in (-1, 1):
            key(a, f'mandible_{side}', t, [0, side*1.5*(1-math.cos(4*math.pi*i/16)), 0])
    a = clip('walk', .8, 'loop')
    for i in range(33):
        t = i/40
        for pair in range(3):
            for side in (-1, 1):
                n, lower = f'leg_{pair}_{side}', f'tibia_{pair}_{side}'
                offset = .5 if (pair%2 == (side == 1)) else 0
                upper, lower_rot, _, _ = walking_leg(skeleton[n]['origin'], skeleton[lower]['origin'], foot[lower], i/32+offset)
                key(a, n, t, upper); key(a, lower, t, lower_rot)
        for n, amount, delay in [('head', .9, 0), ('segment_3', 1.6, 0), ('segment_4', 2.1, .4), ('segment_5', 2.4, .8), ('tail_tip', 2.8, 1.2)]:
            key(a, n, t, [0, amount*math.sin(2*math.pi*i/32-delay), 0])
    a = clip('attack', .6, 'once')
    for i in range(25):
        t = i/40
        pitch = keyed_curve([(0,0),(.175,-8),(.275,10),(.35,7),(.6,0)], t)
        jaw = keyed_curve([(0,0),(.175,22),(.275,-3),(.35,1),(.6,0)], t)
        key(a, 'head', t, [pitch,0,0])
        for side in (-1, 1): key(a, f'mandible_{side}', t, [0,side*jaw,0])
        key(a, 'tail_tip', t, [0, keyed_curve([(0,0),(.175,5),(.275,-4),(.6,0)], t), 0])
    a = clip('hurt', .4, 'once')
    old = probe.clip_source(doc)['hurt']['tracks']['root']
    for i in range(17):
        t = i/40; roll = oracle.sample(old,t)[2]
        key(a, 'root', t, [0,0,roll])
        for pair in range(3):
            for side in (-1,1):
                n, lower = f'leg_{pair}_{side}', f'tibia_{pair}_{side}'
                up, low = support_leg(skeleton[n]['origin'], skeleton[lower]['origin'], roll, 0)
                key(a,n,t,up); key(a,lower,t,low)
    a = clip('death', 1.2, 'hold')
    for i in range(49):
        t = i/40
        drop = keyed_curve([(0,0),(.175,.12),(.65,-.95),(1.,-1.05),(1.2,-1.05)], t)
        key(a,'root',t,[0,drop,0],'position')
        key(a,'head',t,[keyed_curve([(0,0),(.175,-4),(.65,7),(1.2,7)],t),0,0])
        for pair in range(3):
            for side in (-1,1):
                n, lower = f'leg_{pair}_{side}', f'tibia_{pair}_{side}'
                up, low = support_leg(skeleton[n]['origin'], skeleton[lower]['origin'],0,drop)
                key(a,n,t,up); key(a,lower,t,low)
        for n, amount in [('segment_3',3),('segment_4',4),('segment_5',5),('tail_tip',6)]:
            key(a,n,t,[0,amount*smooth(min(t/.8,1)),0])
        for side in (-1,1):key(a,f'mandible_{side}',t,[0,side*7*smooth(min(t/.6,1)),0])
    result['animations'] = clips
    return result


def parse(doc):
    clips = {}
    for index, a in enumerate(doc['animations']):
        tracks = {}
        for tr in a['animators'].values():
            channels = {}
            for k in tr['keyframes']:
                assert k['interpolation'] == 'linear' and k['channel'] in ('rotation','position')
                channels.setdefault(k['channel'], []).append([k['time'], [float(k['data_points'][0][axis]) for axis in 'xyz']])
            tracks[tr['name']] = {c:sorted(v) for c,v in channels.items()}
        clips[a['name'].rsplit('.',1)[1]] = dict(start_frame=1+index*360, duration=a['length'],loop=a['loop'],tracks=tracks)
    return clips


def matrices(bones, tracks, t):
    world = {}
    for n,b in bones.items():
        tr = tracks.get(n,{})
        values = {c:oracle.sample(points,t) for c,points in tr.items()}
        local = oracle.pivot_matrix(b['origin'],values.get('rotation',[0,0,0]),values.get('position',[0,0,0]))
        world[n] = oracle.multiply(world[b['parent_name']],local) if b['parent_name'] else local
    return world


class AnimationTests(unittest.TestCase):
    def test_scope_determinism_and_loops(self):
        d = load(SOURCE); before=copy.deepcopy(d); result=construct(d)
        self.assertEqual(d,before); self.assertEqual(result,construct(d))
        self.assertEqual({k:v for k,v in result.items() if k!='animations'}, {k:v for k,v in d.items() if k!='animations'})
        for a in parse(result).values():
            for tr in a['tracks'].values():
                for points in tr.values():
                    self.assertEqual(points[0][0],0); self.assertEqual(points[-1][0],a['duration'])
                    if a['loop']=='loop':
                        self.assertLess(max(abs(x-y) for x,y in zip(points[0][1],points[-1][1])),1e-10)
    def test_walk_target_and_level_sole(self):
        d=load(SOURCE); b=motion.bones(d)
        feet={p['rig_bone']:p['origin'] for p in d['elements'] if p['name'].startswith('foot_')}
        for n,f in feet.items():
            hip=b[n.replace('tibia_','leg_')]['origin']; knee=b[n]['origin']
            for i in range(101):
                up,lo,h,z=walking_leg(hip,knee,f,i/100)
                mat=oracle.multiply(oracle.pivot_matrix(hip,up),oracle.pivot_matrix(knee,lo))
                p=oracle.point(mat,f); q=oracle.point(mat,[f[0],f[1]+1,f[2]])
                self.assertAlmostEqual(p[1],f[1]+h,places=9); self.assertAlmostEqual(p[2],f[2]+z,places=9)
                self.assertAlmostEqual(q[1]-p[1],1,places=9)
    def test_unreachable_target_rejected(self):
        with self.assertRaises(ValueError): nearest_sine_angle(1,1,3)


def main():
    assert sha(SOURCE)==SOURCE_SHA
    tests=unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(AnimationTests))
    assert tests.wasSuccessful()
    doc=construct(load(SOURCE))
    if '--test' in sys.argv:return
    assert not OUT.exists()
    subprocess.run([sys.executable,'plugins/umr-studio/scripts/umr_studio.py','init-candidate','--mob','corrupted-silverfish','--name',OUT.name,'--reference',str(SOURCE),'--generator','manual'],cwd=ROOT,check=True,capture_output=True)
    inputs=[SOURCE,Path(__file__),Path(motion.__file__),Path(probe.__file__),probe.ORACLE,ROOT/'docs/UMR_ACTIVE_PROJECT_STATE.md',ROOT/'gradle.properties',Path(ASAR),Path(PLUGIN),BASE/'motion-v2/fit-hurt-rig.blend']
    save(OUT/'evidence/input-binding.json',{'inputs':[{'path':str(p),'sha256':sha(p)} for p in inputs],
        'runtime_guard':load(BASE/'evidence/input-binding.json')['runtime_guard'], 'tests':tests.testsRun,
        'request':'Nur animieren; Form, Textur, Stacheln und Pivots unverändert lassen.',
        'scope':'Separate animation copy of V04; no runtime integration or visual redesign.'})
    save(MODEL,doc)
    exported=OUT/'rig/silverfish.animation.json';exported.parent.mkdir()
    run=subprocess.run(['node','tools/visual_qa/blockbench_animation_export.mjs',str(MODEL),str(exported),ASAR,PLUGIN],cwd=ROOT,text=True,capture_output=True,check=True)
    save(OUT/'evidence/editor-animation-export.json',json.loads(run.stdout))
    for a in doc['animations']:
        print(a['name'],a['length'],a['loop'],sum(len(tr['keyframes']) for tr in a['animators'].values()))
    print('ANIMATION_SOURCE_READY',sha(MODEL))


if __name__=='__main__':main()
