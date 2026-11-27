"""Separate Blockbench silhouette study from the approved three-view concept.

Not a runtime replacement, texture reconstruction, or animation approval.
All images come from the live editor, never from a generated substitute render.
"""
import base64
from datetime import datetime
import hashlib
import json
import math
from pathlib import Path
import uuid

from blockbench_local_call import Blockbench

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / 'Modelle/Exports' / ('ocelot_reference_study_' + datetime.now().strftime('%Y%m%d_%H%M%S_%f'))
SOURCE = ROOT / 'Modelle/Exports/geckolib_attack_candidate/ocelot/ocelot.bbmodel'
REFERENCE = ROOT / 'Modelle/References/ocelot-native-v3/ocelot-anatomy-concept-v1.png'


def uid(name):
    return str(uuid.uuid5(uuid.NAMESPACE_URL, 'umr-reference-study-v1/' + name))


def build(refined=True):
    elements, groups = [], {}

    def bone(name, pivot, parent=None):
        group = dict(name=name, uuid=uid(name), origin=pivot, rotation=[0,0,0], children=[])
        groups[name] = group
        if parent:
            groups[parent]['children'].append(group)

    def cube(name, owner, low, high, rotation=None, origin=None):
        elements.append(dict(name=name, uuid=uid(name), type='cube', **{'from':low,'to':high},
                             origin=origin or [(a+b)/2 for a,b in zip(low,high)],
                             rotation=rotation or [0,0,0], autouv=0, color=0,
                             faces={f:dict(uv=[0,0,16,16],texture=False) for f in ['north','south','east','west','up','down']}))
        groups[owner]['children'].append(uid(name))

    def mass(name, owner, xwidth, bottom, top, front, back, bevel=.45):
        # Overlapping rigid cuboids with non-coplanar end caps. Never skin or
        # slice a cube between two bones. Bevels shape the outer silhouette.
        mid=(top+bottom)/2
        cube(name+'_core',owner,[-xwidth/2+bevel,bottom,front],[xwidth/2-bevel,top,back])
        cube(name+'_side',owner,[-xwidth/2,bottom+bevel,front+.015],[xwidth/2,top-bevel,back-.015])
        for sx in [-1,1]:
            for sy in [-1,1]:
                center=[sx*(xwidth/2-bevel),mid+sy*((top-bottom)/2-bevel),(front+back)/2]
                half=bevel/math.sqrt(2)
                cube(f'{name}_bevel_{sx}_{sy}',owner,[center[0]-half,center[1]-half,front+.025],
                     [center[0]+half,center[1]+half,back-.025],[0,0,45],center)

    def segment(name, owner, a, b, width, depth):
        # Cuboid long axis Y connects the intended anatomical endpoints in YZ.
        dy,dz=b[1]-a[1],b[2]-a[2]
        length=math.hypot(dy,dz)
        center=[(a[i]+b[i])/2 for i in range(3)]
        angle=math.degrees(math.atan2(dz,dy))
        cube(name,owner,[center[0]-width/2,center[1]-length/2-.18,center[2]-depth/2],
             [center[0]+width/2,center[1]+length/2+.18,center[2]+depth/2],[angle,0,0],center)

    def tapered_segment(name, owner, a, b, widths, depths):
        # Broad, gently stepped volumes stay on one bone. No vertex skinning.
        for i, (width, depth) in enumerate(zip(widths, depths)):
            p = [a[j] + (b[j]-a[j]) * i/len(widths) for j in range(3)]
            q = [a[j] + (b[j]-a[j]) * (i+1)/len(widths) for j in range(3)]
            segment(name+'_'+str(i), owner, p, q, width, depth)

    bone('root',[0,0,0])
    bone('pelvis',[0,13.5,6.8],'root')
    bone('spine',[0,14.5,2.8],'pelvis')
    bone('chest',[0,14,-4],'spine')
    bone('neck',[0,15,-7.6],'chest')
    bone('head',[0,16.4,-10.6],'neck')
    bone('jaw',[0,14.7,-12.1],'head')
    mass('haunch','pelvis',7.1,9.9,17,4.3,9.8,.65)
    mass('flank','spine',6.35,10.5,16.7,-3,5.5,.65)
    mass('ribcage','chest',7,9.4,17.1,-7.3,-1.5,.65)
    mass('neck_mass','neck',4.8,12.1,18,-11,-6.8,.6)
    mass('cranium','head',7.5 if refined else 6.2,14.3,19.4,-15.3,-10.1,.42)
    mass('muzzle','head',4.2 if refined else 3.7,13.65,15.85,-17,-14.6,.25)
    cube('nose','head',[-.65,15,-17.28],[.65,15.6,-16.9])
    mass('lower_jaw','jaw',3.9 if refined else 3.4,13.05,14.5 if refined else 14.05,-16.9,-10.5 if refined else -12.2,.22)
    for s,label in [(-1,'left'),(1,'right')]:
        x=s*(2.7 if refined else 2.18)
        bone('ear_'+label,[x,19,-12.0 if refined else -11.3],'head')
        if refined:
            owner = 'ear_'+label
            # Broad shallow ear cup, with a closed back and an inset front.
            cube('ear_back_'+label,owner,[x-1.05,18.9,-12.0],[x+1.05,20.65,-11.45])
            cube('ear_rim_left_'+label,owner,[x-1.05,18.9,-12.8],[x-.76,20.65,-11.8])
            cube('ear_rim_right_'+label,owner,[x+.76,18.9,-12.8],[x+1.05,20.65,-11.8])
            cube('ear_rim_top_'+label,owner,[x-.9,20.45,-12.8],[x+.9,20.8,-11.45])
            cube('ear_inner_'+label,owner,[x-.79,19.12,-12.4],[x+.79,20.47,-11.85])
        else:
            cube('ear_base_'+label,'ear_'+label,[x-.78,18.9,-11.95],[x+.78,21.05,-10.75])
            cube('ear_tip_'+label,'ear_'+label,[x-.55,20.8,-11.9],[x+.55,21.35,-10.8])
        for kind,z in [('front',-5.65),('hind',7)]:
            upper=f'{kind}_{label}_upper'; lower=f'{kind}_{label}_lower'; paw=f'{kind}_{label}_paw'
            hip=[s*2.75,14.5,z]
            knee=[s*2.75,6.4 if refined and kind=='hind' else 7.3,z+(1.5 if kind=='front' else (2.4 if refined else -3.0))]
            ankle=[s*2.75,1.55,knee[2] if refined else z+(.0 if kind=='front' else -2.2)]
            bone(upper,hip,'chest' if kind=='front' else 'pelvis')
            bone(lower,knee,upper); bone(paw,ankle,lower)
            if refined:
                if kind == 'hind':
                    # The visible reference haunch descends nearly vertically,
                    # then bends backwards above the upright lower leg. These
                    # two closed forms share a bone, not a sliced vertex seam.
                    bend = [hip[0],8.9,z+.7]
                    segment(upper+'_mass',upper,hip,bend,3.65,4.3)
                    segment(upper+'_bend',upper,bend,knee,3.3,3.1)
                    cube(upper+'_bend_cover',upper,[bend[0]-1.825,bend[1]-.8,bend[2]-2.15],
                         [bend[0]+1.825,bend[1]+.8,bend[2]+2.15])
                else:
                    segment(upper+'_mass',upper,hip,knee,3.15,3.9)
                segment(lower+'_shaft',lower,knee,ankle,2.45,2.8)
                cube(lower+'_joint_cover',lower,[knee[0]-1.28,knee[1]-.7,knee[2]-1.5],
                     [knee[0]+1.28,knee[1]+.7,knee[2]+1.5])
            else:
                segment(upper+'_mass',upper,hip,knee,2.85 if kind=='front' else 3.35,3.65 if kind=='front' else 4.2)
                segment(lower+'_shaft',lower,knee,ankle,1.85,2.05)
            half_paw = 1.4 if refined else 1.15
            cube(paw+'_pad',paw,[ankle[0]-half_paw,0,ankle[2]-2],[ankle[0]+half_paw,1.8,ankle[2]+.8])
            for toe in [-1,0,1]:
                tx=ankle[0]+toe*(.92 if refined else .76)
                half_toe = .45 if refined else .36
                cube(paw+'_toe_'+str(toe),paw,[tx-half_toe,.05,ankle[2]-2.3],[tx+half_toe,1.35,ankle[2]-1.3])
    points=[[0,15.1,9],[0,13.4,12.5],[0,10.5,16],[0,7.9,19.8],[0,6.5,24],[0,6.5,28]]
    for i,(a,b) in enumerate(zip(points,points[1:])):
        name=f'tail_{i}'
        bone(name,a,'pelvis' if i==0 else f'tail_{i-1}')
        segment(name+'_mass',name,a,b,2.5-i*.25,2.5-i*.25)
    if refined:
        # Translate complete head components and their absolute pivots together.
        # The chest remains untouched; head rotation never owns shoulder cubes.
        offsets = {'head':-2.0, 'jaw':-2.0, 'ear_left':-2.0, 'ear_right':-2.0, 'neck':-1.0}
        by_id = {e['uuid']:e for e in elements}
        for owner, dy in offsets.items():
            groups[owner]['origin'][1] += dy
            for child in groups[owner]['children']:
                if isinstance(child, str):
                    for key in ['from','to','origin']:
                        by_id[child][key][1] += dy
        for label in ['left','right']:
            groups['ear_'+label]['origin'][1] = 17.0
    return dict(meta=dict(format_version='4.10',model_format='geckolib_model',box_uv=False),
                name='Ocelot Reference Silhouette '+('v0.3' if refined else 'v0.1'),resolution=dict(width=16,height=16),
                elements=elements,outliner=[groups['root']],textures=[],animations=[],
                umr_review=dict(stage='untextured silhouette study',forward='-Z',up='+Y',floor=0,
                                reference_sha256=hashlib.sha256(REFERENCE.read_bytes()).hexdigest(),
                                visual_approval=False,production_ready=False))


def save_new(path, data):
    with path.open('x',encoding='utf-8') as stream:
        json.dump(data,stream,indent=2)


def screenshot(bb, path):
    result=bb.call('capture_screenshot',{})
    images=[c for c in result['content'] if c['type']=='image']
    if not images:
        raise RuntimeError(result)
    with path.open('xb') as stream:
        stream.write(base64.b64decode(images[0]['data']))


def main():
    if OUT.exists():
        raise FileExistsError(OUT)
    OUT.mkdir()
    bb=Blockbench()
    before=hashlib.sha256(SOURCE.read_bytes()).hexdigest()
    bb.call('create_project',{'name':'Ocelot Baseline Copy','format':'geckolib_model'})
    bb.call('save_checkpoint',{'name':'Before reference study'})
    source=json.loads(SOURCE.read_text())
    # This study owns a fresh empty editor project. parse takes provided data;
    # no filesystem permissions, existing tabs, or source save paths changed.
    source_payload=json.dumps(source).replace('/', '\\u002f')
    bb.call('risky_eval',{'code':'Codecs.project.parse('+source_payload+'); "Loaded baseline copy"'})
    bb.call('set_camera_angle',{'position':[65,22,-32],'target':[0,10,4],'projection':'orthographic'})
    bb.call('risky_eval',{'code':'Preview.selected.camera.zoom=.6; Preview.selected.camera.updateProjectionMatrix(); "Camera framed"'})
    screenshot(bb,OUT/'baseline-editor.png')
    bb.call('create_project',{'name':'Ocelot Reference Silhouette v0.1','format':'geckolib_model'})
    bb.call('risky_eval',{'code':'Codecs.project.parse('+json.dumps(build())+'); "Loaded new silhouette"'})
    bb.call('create_texture',{'name':'clay-review-only','width':16,'height':16,'fill_color':'#B7B7B7','layer_name':'Flat clay'})
    bb.call('apply_texture',{'id':'root','texture':'clay-review-only','applyTo':'all'})
    bb.call('save_checkpoint',{'name':'Reference silhouette v0.1'})
    for name,pos in [('three-quarter',[65,22,-32]),('side',[65,10,4]),('front',[0,10,-65]),('rear',[0,10,65])]:
        bb.call('set_camera_angle',{'position':pos,'target':[0,10,4],'projection':'orthographic'})
        bb.call('risky_eval',{'code':'Preview.selected.camera.zoom=.6; Preview.selected.camera.updateProjectionMatrix(); "Camera framed"'})
        screenshot(bb,OUT/(name+'-editor.png'))
    save_new(OUT/'editor-info.json',bb.call('get_project_info',{}))
    result=bb.call('export_model',{'codec_id':'project','max_content_length':2000000})
    save_new(OUT/'editor-export-response.json',result)
    envelope=json.loads(result['content'][0]['text'])
    content=envelope.get('content')
    if not isinstance(content,str):
        raise RuntimeError('Unexpected export response; inspect saved response')
    with (OUT/'ocelot-reference-silhouette.bbmodel').open('x',encoding='utf-8') as stream:
        stream.write(content)
    assert hashlib.sha256(SOURCE.read_bytes()).hexdigest()==before
    save_new(OUT/'evidence.json',dict(source_sha256=before,source_unchanged=True,visual_approval=False,
        reference=str(REFERENCE),reference_sha256=hashlib.sha256(REFERENCE.read_bytes()).hexdigest(),
        captures='actual Blockbench capture_screenshot responses',stage='untextured silhouette, not final model'))
    print(OUT)


if __name__=='__main__':
    main()
