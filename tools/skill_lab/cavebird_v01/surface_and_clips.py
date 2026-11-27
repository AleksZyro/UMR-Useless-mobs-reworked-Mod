"""Owned cavebird anatomical painted atlas and small diagnostic rigid clips."""
import base64
import copy
import io
import json
import math
from pathlib import Path
import subprocess
from collections import Counter
from PIL import Image
from build_bird import ident
from freeze_inputs import ROOT,CANDIDATE
from render_common import save_new,sha


def clamp(v,a=0,b=1):
    return max(a,min(b,v))


def mix(a,b,t):
    return tuple(round(x*(1-t)+y*t) for x,y in zip(a,b))


def point_rotated(point,cube):
    x,y,z=[p-o for p,o in zip(point,cube['origin'])]
    for axis,degrees in zip('XYZ',cube['rotation']):
        s,c=math.sin(math.radians(degrees)),math.cos(math.radians(degrees))
        if axis=='X': y,z=c*y-s*z,s*y+c*z
        elif axis=='Y': x,z=c*x+s*z,-s*x+c*z
        else: x,y=c*x-s*y,s*x+c*y
    return [p+o for p,o in zip([x,y,z],cube['origin'])]


def painter(cube,face,p):
    # Explicit role and anatomy-unit frame, never inferred from incidental names.
    role=cube['material_role'];x,y,z=point_rotated(p,cube)
    unit=cube['anatomy_unit']
    noise=((int(x*7)*31+int(y*9)*17+int(z*11)*13)%11-5)*.003
    dark=(38,48,61);mid=(73,91,104);light=(116,132,139);cream=(174,164,136)
    if role in ['beak','leg','claw']:
        if role=='beak':
            color=mix((81,75,61),(171,156,114),clamp((y-16.3)/1.8))
            ridge=abs(x)<.32 and face=='up'
            return mix(color,(205,189,141),.25 if ridge else 0)+(255,), 'beak_ridge' if ridge else 'beak'
        if role=='claw': return mix((62,60,52),(133,124,99),clamp((y-.1)/.8))+(255,), 'claw'
        scale=(int(y*2)+int(z*2)%2)%3==0
        return mix((114,104,84),(171,157,127),.45 if scale else .1)+(255,), 'leg_scale' if scale else 'leg'
    if role=='head':
        # Unique explicit cranium UUID owns both eyes; nape owns no eye signal.
        if cube['uuid']==ident('cube:cranium') and face in ['east','west']:
            ey=abs(p[1]-18.1);ez=abs(p[2]+6.8)
            if ey<.95 and ez<.95:
                if ey<.50 and ez<.50:
                    return ((224,161,68) if ez>.20 else (26,29,30))+(255,), 'eye'
                return (22,31,39,255),'eye_border'
        cap=clamp((y-17.7)/1.6)
        return mix(mid,dark,cap)+(255,), 'head'
    if role=='tuft': return mix(dark,light,clamp((y-18.6)/2)*.6)+(255,), 'tuft'
    if role=='breast':
        # Calm pale throat/belly with bounded asymmetric small feather clusters.
        chevron=((int(z*1.1)+int(abs(x)*1.1))%4==0 and int(y*1.3)%3==0)
        return mix(cream,(137,131,113),.18 if chevron else clamp(.06+noise))+(255,), 'breast_feather' if chevron else 'quiet_breast'
    if role in ['wing','flight_feather']:
        local_z=z-(0 if role=='wing' else .3)
        # Covert lobes and longitudinal shafts differ by actual wing anatomy.
        if role=='wing':
            row=math.floor((14-y)/1.35)
            lobe=((local_z+.55*(row%2))/1.9)%1
            edge=abs(lobe-.5)<.10 and ((14-y)/1.35)%1>.55
            base=mix(dark,mid,.45+noise)
            return mix(base,light,.28 if edge else 0)+(255,), 'covert_contour' if edge else 'covert'
        shaft=abs(((y-9.65)/.95)%1-.5)<.10
        vane=((z+abs(y-11)*.7)/1.5)%1
        tip=z>5.15
        color=mix(dark,mid,.25+noise)
        color=mix(color,light,.35 if shaft else .08 if vane<.14 else 0)
        if tip: color=mix(color,(139,150,146),.48)
        return color+(255,), 'primary_tip' if tip else 'primary_shaft' if shaft else 'primary_vane'
    if role=='tail':
        axial=clamp((z-3)/15)
        field=mix(mid,dark,clamp((y-10)/4))
        # Three longitudinal feather ridges taper with the anatomical tail.
        ridge=abs(((x/(max(.6,2-axial*1.4))+1)*1.5)%1-.5)<.12
        color=mix(field,light,.21 if ridge else .03)
        return color+(255,), 'tail_ridge' if ridge else 'tail_field'
    # Body feathers sit on a broad dark dorsal and warmer ventral field.
    belly=clamp((11.4-y)/2)
    field=mix(mix(mid,dark,clamp((y-12.8)/2.6)),cream,belly*.62)
    row=math.floor((y-9)/1.5)
    contour=((z+.7*(row%2))%2.2)>.0 and ((z+.7*(row%2))%2.2)<.24 and abs(x)>.7
    color=mix(field,light,.14 if contour else clamp(.04+noise))
    return color+(255,), 'body_feather_contour' if contour else 'body_field'


def atlas(doc):
    axes={'north':(0,1),'south':(0,1),'east':(2,1),'west':(2,1),'up':(0,2),'down':(0,2)}
    entries=[]
    for cube in doc['elements']:
        dims=[b-a for a,b in zip(cube['from'],cube['to'])]
        for face,(a,b) in axes.items():
            entries.append((cube,face,math.ceil(dims[a]*1.5),math.ceil(dims[b]*1.5),dims[a],dims[b]))
    # Deterministic height-sorted shelf pack, independent unique rectangles and gutters.
    entries.sort(key=lambda e:(-e[3],-e[2],e[0]['uuid'],e[1]))
    x=y=height=0;ledger=[]
    for cube,face,w,h,physical_u,physical_v in entries:
        if x+w+2>128:x=0;y+=height;height=0
        assert y+h+2<=128,'Original atlas budget does not fit'
        uv=[x+1,y+1,x+1+w,y+1+h]
        cube['faces'][face]['uv']=uv
        ledger.append({'cube_uuid':cube['uuid'],'anatomy_unit_uuid':cube['anatomy_unit'],'rig_bone':cube['rig_bone'],'material_role':cube['material_role'],'face':face,'uv':uv,'physical_face_axes':[physical_u,physical_v],'density':[w/physical_u,h/physical_v],'sharing':'none; both eyes have independent patches','gutter':1})
        x+=w+2;height=max(height,h+2)
    proc=subprocess.run(['C:/Program Files/nodejs/node.exe',str(ROOT/'tools/visual_qa/blockbench_cube_uv_oracle.mjs'),'C:/Users/Andrin/AppData/Local/Programs/Blockbench/resources/app.asar'],input=json.dumps({'width':128,'height':128,'elements':doc['elements']}),text=True,capture_output=True,check=True)
    oracle=json.loads(proc.stdout)
    rows={e['uuid']:e for e in oracle['elements']}
    cubes={e['uuid']:e for e in doc['elements']}
    image=Image.new('RGBA',(128,128),(0,0,0,0));checker=Image.new('RGBA',(128,128),(0,0,0,0))
    features=Counter()
    for entry in ledger:
        cube=cubes[entry['cube_uuid']];face=entry['face'];q=rows[cube['uuid']]['faces'][face]
        a,b,c=q[:3]
        du1,dv1=b[3]-a[3],b[4]-a[4];du2,dv2=c[3]-a[3],c[4]-a[4]
        determinant=du1*dv2-du2*dv1
        assert abs(determinant)>1e-10
        x0,y0,x1,y1=entry['uv']
        for yy in range(y0,y1):
            for xx in range(x0,x1):
                du,dv=(xx+.5)/128-a[3],(yy+.5)/128-a[4]
                t1=(du*dv2-du2*dv)/determinant;t2=(du1*dv-du*dv1)/determinant
                p=[a[i]+t1*(b[i]-a[i])+t2*(c[i]-a[i]) for i in range(3)]
                color,feature=painter(cube,face,p)
                features[feature]+=1
                image.putpixel((xx,yy),color)
                checker.putpixel((xx,yy),((209,176,65) if ((xx-x0)//2+(yy-y0)//2)%2 else (45,107,147))+(255,))
        for yy in range(y0-1,y1+1):
            for xx in range(x0-1,x1+1):
                if x0<=xx<x1 and y0<=yy<y1:continue
                near=(int(clamp(xx,x0,x1-1)),int(clamp(yy,y0,y1-1)))
                image.putpixel((xx,yy),image.getpixel(near));checker.putpixel((xx,yy),checker.getpixel(near))
    assert features['eye']>0 and features['covert_contour']>0 and features['primary_shaft']>0
    return image,checker,ledger,features,oracle


def clips(doc):
    bones={}
    def walk(nodes):
        for node in nodes:
            if isinstance(node,dict):bones[node['name']]=node;walk(node['children'])
    walk(doc['outliner'])
    animations=[]
    def animation(name,length,tracks,loop='once'):
        anim={'name':'animation.cavebird.'+name,'uuid':ident('anim:'+name),'loop':loop,'length':length,'snapping':40,'override':False,'animators':{}}
        for bone,keyvalues in tracks.items():
            keyframes=[]
            for channel,values in keyvalues.items():
                for time,vector in values:
                    keyframes.append({'uuid':ident(f'key:{name}:{bone}:{channel}:{time}'),'channel':channel,'time':time,'interpolation':'linear','easing':'linear','data_points':[dict(zip('xyz',vector))]})
            anim['animators'][bones[bone]['uuid']]={'name':bone,'type':'bone','rotation_global':False,'keyframes':keyframes}
        animations.append(anim)
    def rotation(values):return {'rotation':values}
    animation('idle',2,{'head':rotation([(0,[0,0,0]),(.5,[1,-3,0]),(1,[0,0,0]),(1.5,[-1,3,0]),(2,[0,0,0])]),'tail_mid':rotation([(0,[0,0,0]),(.5,[0,2,0]),(1,[0,0,0]),(1.5,[0,-2,0]),(2,[0,0,0])])},'loop')
    tracks={}
    times=[0,.25,.5,.75,1]
    for side,sign in [('left',1),('right',-1)]:
        tracks[side+'_thigh']=rotation(list(zip(times,[[a*sign,0,0] for a in [0,13,0,-13,0]])))
        tracks[side+'_shin']=rotation(list(zip(times,[[a*sign,0,0] for a in [0,-10,0,10,0]])))
        tracks[side+'_foot']=rotation(list(zip(times,[[a*sign,0,0] for a in [0,-3,0,3,0]])))
    tracks['tail_base']=rotation(list(zip(times,[[0,a,0] for a in [0,-2,0,2,0]])))
    animation('walk',1,tracks,'loop')
    tracks={}
    for side,sign in [('left',1),('right',-1)]:
        tracks[side+'_wing']=rotation([(0,[0,0,0]),(.2,[-8,-12*sign,-25*sign]),(.4,[-12,-24*sign,-48*sign]),(.6,[-8,-12*sign,-25*sign]),(.8,[0,0,0])])
        tracks[side+'_wing_tip']=rotation([(0,[0,0,0]),(.2,[4,-12*sign,0]),(.4,[8,-27*sign,0]),(.6,[4,-12*sign,0]),(.8,[0,0,0])])
    animation('wing_fold',.8,tracks)
    animation('peck',.8,{'neck':rotation([(0,[0,0,0]),(.15,[6,0,0]),(.3,[-18,0,0]),(.45,[-12,0,0]),(.6,[2,0,0]),(.8,[0,0,0])]),'head':rotation([(0,[0,0,0]),(.15,[10,0,0]),(.3,[-24,0,0]),(.45,[-12,0,0]),(.6,[3,0,0]),(.8,[0,0,0])]),'jaw':rotation([(0,[0,0,0]),(.15,[-12,0,0]),(.3,[0,0,0]),(.45,[-5,0,0]),(.6,[0,0,0]),(.8,[0,0,0])])})
    return animations


def main():
    assert (CANDIDATE/'evidence/personal-form-review-v01.md').is_file()
    clay=CANDIDATE/'source/cavebird-clay.bbmodel'
    doc=json.loads(clay.read_text(encoding='utf8'))
    image,checker,ledger,features,oracle=atlas(doc)
    textures=CANDIDATE/'textures';textures.mkdir(exist_ok=False)
    image.save(textures/'cavebird-owned.png');checker.save(textures/'cavebird-checker.png')
    buf=io.BytesIO();image.save(buf,format='PNG')
    doc['textures']=[{'name':'cavebird-owned.png','uuid':ident('texture'),'source':'data:image/png;base64,'+base64.b64encode(buf.getvalue()).decode(),'mode':'bitmap','width':128,'height':128,'uv_width':128,'uv_height':128}]
    doc['animations']=clips(doc)
    doc['umr_study']['surface']='Owned anatomy-specific diagnostic atlas; human/form/material pending'
    save_new(CANDIDATE/'source/cavebird.bbmodel',doc)
    checked=copy.deepcopy(doc)
    buf=io.BytesIO();checker.save(buf,format='PNG')
    checked['textures'][0].update(name='cavebird-checker.png',source='data:image/png;base64,'+base64.b64encode(buf.getvalue()).decode())
    save_new(CANDIDATE/'source/cavebird-checker.bbmodel',checked)
    save_new(CANDIDATE/'evidence/surface-clips-v01.json',{'source_clay_sha256':sha(clay),'source_sha256':sha(CANDIDATE/'source/cavebird.bbmodel'),'owned_texture_sha256':sha(textures/'cavebird-owned.png'),'checker_sha256':sha(textures/'cavebird-checker.png'),'atlas':[128,128],'nominal_density':1.5,'unique_face_ledger':ledger,'feature_assigned_texels':dict(features),'feature_assigned_texels_are_not_visible_pixels':True,'atlas_face_sampler':'Actual installed Blockbench 5.1.6 UV oracle; affine inverse at texel centres; explicit anatomy-unit UUID and rig owner; cube ZYX into author-space anatomy fields','source_oracle_sha256':oracle['source_sha256'],'foreign_png_pixels_read_by_painter':False,'alpha_policy':'All mapped face interiors and gutters opaque; unused atlas transparent; no alpha-shape cutout','clip_units':'degrees; numeric linear additive local rotations; reset to rest before each isolated study; no scale/translation layering','support_contract':{'walk':'One distinct full 1-second alternating biped cycle, left/right opposite quarter strides','floor_author_y':0,'entity_velocity':'Not implemented or measured; zero entity translation in source renders','left_support_interval':[0,.5],'right_support_interval':[.5,1],'world_foot_lock':'Unverified and expected sliding; diagnostic FK clip only','actions':'WingFold and Peck return to zero; no gameplay contact target implemented','start_stop_blend':'Not implemented'},'human_approved':False,'material_quality_approved':False,'runtime_compatible':False,'generator':'manual'})
    print('CAVEBIRD_OWNED_SURFACE_CLIPS_CREATED atlas=128x128 clips=4 diagnostic_only')


if __name__=='__main__':
    main()
