"""Original manual cavebird: whole mass study first; own surface/clips only after review."""
import argparse
import base64
import copy
import io
import json
import math
from pathlib import Path
import uuid
from PIL import Image
from freeze_inputs import ROOT,CANDIDATE
from render_common import save_new,sha


def ident(name):
    return str(uuid.uuid5(uuid.NAMESPACE_URL,'umr-independent-cavebird-v01:'+name))


def initial():
    bones={}
    def bone(name,pivot,parent=None):
        b={'name':name,'uuid':ident('bone:'+name),'origin':pivot,'rotation':[0,0,0],'children':[],'export':True}
        bones[name]=b
        if parent:
            bones[parent]['children'].append(b)
        return b
    bone('root',[0,0,0])
    bone('body',[0,11.5,1],'root')
    bone('neck',[0,14,-3.4],'body')
    bone('head',[0,17,-5.5],'neck')
    bone('jaw',[0,17,-7.3],'head')
    bone('tail_base',[0,12.5,3.1],'body')
    bone('tail_mid',[0,12,7.2],'tail_base')
    bone('tail_tip',[0,10.7,11.5],'tail_mid')
    cubes=[]
    def cube(name,owner,lo,hi,role,rotation=(0,0,0),origin=None):
        p={'type':'cube','uuid':ident('cube:'+name),'name':name,'from':lo,'to':hi,'origin':origin or bones[owner]['origin'],'rotation':list(rotation),'inflate':0,'rescale':False,'box_uv':False,'export':True,'rig_bone':owner,'anatomy_unit':ident('unit:'+owner),'material_role':role,'faces':{face:{'uv':[0,0,1,1],'texture':0,'rotation':0} for face in ['north','east','south','west','up','down']}}
        cubes.append(p)
        bones[owner]['children'].append(p['uuid'])
    cube('thorax','body',[-3.2,9.2,-2.8],[3.2,15.1,3.5],'body',(-8,0,0))
    cube('breast','body',[-2.75,10.0,-5.0],[2.75,14.9,-.9],'breast',(17,0,0),[0,12.5,-2.8])
    cube('rump','body',[-2.75,10.2,1.8],[2.75,14.8,5.0],'body',(14,0,0),[0,12.3,2.8])
    cube('cervical_mass','neck',[-1.5,13.4,-4.8],[1.5,17.6,-2.0],'neck',(-23,0,0))
    cube('throat','neck',[-1.2,13.6,-5.0],[1.2,16.1,-3.7],'breast',(-23,0,0))
    cube('cranium','head',[-2.05,16.2,-7.8],[2.05,19.6,-4.05],'head',(-7,0,0))
    cube('nape','head',[-1.75,17.0,-4.9],[1.75,19.4,-3.6],'head',(16,0,0),[0,17.5,-4.6])
    cube('upper_beak','head',[-1.25,16.9,-10.1],[1.25,18.2,-7.2],'beak',(4,0,0),[0,17.3,-7.4])
    cube('beak_hook','head',[-.7,16.4,-10.65],[.7,17.75,-9.45],'beak',(15,0,0),[0,17.3,-9.8])
    cube('lower_beak','jaw',[-1.05,16.45,-9.8],[1.05,17.1,-7.0],'beak')
    cube('occipital_tuft','head',[-.65,18.5,-4.9],[.65,20.1,-2.9],'tuft',(-25,0,0),[0,18.8,-4.1])
    cube('tail_root_mass','tail_base',[-1.9,11.2,2.6],[1.9,14.2,8.5],'tail',(7,0,0))
    cube('tail_middle_mass','tail_mid',[-1.35,10.3,6.8],[1.35,12.8,12.3],'tail',(7,0,0))
    cube('tail_distal_mass','tail_tip',[-.8,9.7,11.0],[.8,11.1,16.8],'tail',(5,0,0))
    cube('tail_feather_left','tail_tip',[-1.2,9.9,15.0],[-.15,10.8,18.0],'flight_feather',(3,-9,0),[0,10.4,15])
    cube('tail_feather_right','tail_tip',[.15,9.9,15.0],[1.2,10.8,18.0],'flight_feather',(3,9,0),[0,10.4,15])
    for side,s in [('left',1),('right',-1)]:
        x=2*s
        bone(side+'_thigh',[x,10.3,2.4],'body')
        bone(side+'_shin',[x,6.1,2.1],side+'_thigh')
        bone(side+'_foot',[x,1.2,.9],side+'_shin')
        cube(side+'_thigh_mass',side+'_thigh',[x-1,5.7,1],[x+1,11.0,4.2],'body',(-12,0,0))
        cube(side+'_tarsus',side+'_shin',[x-.6,.8,1.3],[x+.6,6.5,2.7],'leg',(17,0,0))
        cube(side+'_footpad',side+'_foot',[x-.85,.2,-.5],[x+.85,1.7,2.05],'leg')
        for i,off in enumerate([-.48,.48]):
            cube(side+'_toe_'+str(i+1),side+'_foot',[x+off-.3,0,-2.45],[x+off+.3,.65,.75],'claw',(0,(-8 if i==0 else 8),0),[x+off,.3,.5])
        cube(side+'_hallux',side+'_foot',[x-.28,.2,1.1],[x+.28,.8,3.0],'claw')
        bone(side+'_wing',[2.7*s,13.7,-2],'body')
        bone(side+'_wing_tip',[3.1*s,11.6,.3],side+'_wing')
        lo,hi=sorted([2.35*s,3.9*s])
        cube(side+'_wing_coverts',side+'_wing',[lo,10.4,-2.8],[hi,14.5,2.2],'wing',(0,0,10*s))
        lo,hi=sorted([3.0*s,4.1*s])
        cube(side+'_folded_primaries',side+'_wing_tip',[lo,9.8,-.3],[hi,12.5,5.3],'flight_feather',(-8,0,4*s))
        lo,hi=sorted([3.05*s,3.85*s])
        cube(side+'_long_primary',side+'_wing_tip',[lo,9.65,3.5],[hi,11.4,6.8],'flight_feather',(-8,0,4*s))
    pixel=Image.new('RGBA',(1,1),(128,128,128,255))
    buf=io.BytesIO();pixel.save(buf,format='PNG')
    doc={'meta':{'format_version':'4.10','model_format':'geckolib_model','box_uv':False},'name':'Original cavebird independent v01','resolution':{'width':128,'height':128},'elements':cubes,'outliner':[bones['root']],'textures':[{'name':'clay.png','uuid':ident('texture'),'source':'data:image/png;base64,'+base64.b64encode(buf.getvalue()).decode(),'mode':'bitmap','width':1,'height':1,'uv_width':128,'uv_height':128}],'animations':[],'umr_study':{'generator':'manual','runtime_integration':False,'forward':'-Z','up':'+Y','floor':0,'human_approval':'pending','surface':'clay only, not painted approval'}}
    assert len(cubes)==34 and len(bones)==18
    return doc


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--clay',action='store_true')
    args=parser.parse_args()
    frozen=json.loads((CANDIDATE/'evidence/readtime-freeze-v01.json').read_text(encoding='utf8'))
    for e in frozen['files']:
        assert sha(e['path'])==e['sha256']
    assert args.clay
    doc=initial()
    save_new(CANDIDATE/'source/cavebird-clay.bbmodel',doc)
    save_new(CANDIDATE/'evidence/mass-profile-plan-v01.json',{'source_sha256':sha(CANDIDATE/'source/cavebird-clay.bbmodel'),'hypothesis_budget_not_quality_gate':{'closed_cuboids':34,'bones':18,'quads':204,'triangles':408},'whole_mass_intent':{'body':'Three overlapping oblique thorax/breast/rump masses, short stout 6.4 width and 8 depth','head':'Broad low cranium and short hooked beak; one quiet occipital tuft, no rooster comb','tail':'Three narrow tapered balancing masses with two terminal feather volumes; original proportions, no Cockatrice box copies','wings':'Compact folded coverts plus two primaries per side; two hinges per wing','legs':'Two digitigrade thigh/tarsus/foot chains with two front toes and one hallux per foot'},'longitudinal_profile_z_y':[[-10.65,17],[-7.8,19.6],[-4.1,19.6],[-3,15.1],[3.5,14.8],[8.5,13],[12.3,11.6],[18,10.4]],'thorax_cross_section_x_y':[[-3.2,9.2],[-3.2,15.1],[3.2,15.1],[3.2,9.2]],'geometry_provenance':'All new authored dimensions, pivots, hierarchy and cubic volumes; source adapter is separate and never input to initial()','largest_expected_risk':'Short folded wings may occlude bulky thighs; three whole torso masses may still read boxy','human_approved':False})
    print('CAVEBIRD_CLAY_SOURCE_CREATED cuboids=34 bones=18 no_surface_or_quality_pass')


if __name__=='__main__':
    main()
