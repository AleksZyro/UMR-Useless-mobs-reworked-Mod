"""v0.4 anatomy candidate, separate from the preserved v0.3 generator."""
import math
from ocelot_reference_study import build as build_base, uid


def build():
    doc = build_base()
    groups = {}
    def visit(g):
        groups[g['name']] = g
        for child in g['children']:
            if isinstance(child,dict):
                visit(child)
    visit(doc['outliner'][0])
    elements = doc['elements']
    # Lengthen only the abdominal span. Hips, hind limbs and tail move as
    # intact components, with their absolute pivots, not stretched vertices.
    for g in groups.values():
        if g['name'] == 'pelvis' or g['name'].startswith(('hind_','tail_')):
            g['origin'][2] += 5
    for e in elements:
        if e['name'].startswith(('haunch','hind_','tail_')):
            for key in ['from','to','origin']:
                e[key][2] += 5

    def remove(prefixes):
        removed = {e['uuid'] for e in elements if e['name'].startswith(prefixes)}
        elements[:] = [e for e in elements if e['uuid'] not in removed]
        for g in groups.values():
            g['children'][:] = [c for c in g['children'] if isinstance(c,dict) or c not in removed]

    def cube(name,owner,lo,hi,rot=None,pivot=None,material='clay'):
        e = dict(name=name,uuid=uid('v04/'+name),type='cube',origin=pivot or [(a+b)/2 for a,b in zip(lo,hi)],
                 rotation=rot or [0,0,0],autouv=0,color=0,umr_material=material,
                 faces={f:dict(uv=[0,0,16,16],texture=False) for f in ['north','south','east','west','up','down']})
        e.update({'from':lo,'to':hi})
        elements.append(e); groups[owner]['children'].append(e['uuid'])

    def rounded(name,owner,x,width,bottom,top,front,back,bevel=.4,material='clay',suffix=''):
        # Chamfered cuboid cross-section: overlapping closed components on one
        # rigid bone. End caps remain deliberate Minecraft-style flat faces.
        cube(name+'_core'+suffix,owner,[x-width/2+bevel,bottom,front],[x+width/2-bevel,top,back],material=material)
        cube(name+'_side'+suffix,owner,[x-width/2,bottom+bevel,front+.012],[x+width/2,top-bevel,back-.012],material=material)
        for sx in [-1,1]:
            for sy in [-1,1]:
                p=[x+sx*(width/2-bevel),(top+bottom)/2+sy*((top-bottom)/2-bevel),(front+back)/2]
                h=bevel/math.sqrt(2)
                cube(f'{name}_chamfer_{sx}_{sy}'+suffix,owner,[p[0]-h,p[1]-h,front+.02],
                     [p[0]+h,p[1]+h,back-.02],[0,0,45],p,material)

    def segment(name,owner,a,b,width,depth):
        dy,dz=b[1]-a[1],b[2]-a[2]
        length=math.hypot(dy,dz); p=[(a[i]+b[i])/2 for i in range(3)]
        cube(name,owner,[p[0]-width/2,p[1]-length/2-.2,p[2]-depth/2],
             [p[0]+width/2,p[1]+length/2+.2,p[2]+depth/2],
             [math.degrees(math.atan2(dz,dy)),0,0],p)

    remove(('flank','ribcage','haunch','neck_mass','cranium','muzzle','nose','lower_jaw'))
    rounded('thorax','chest',0,7.3,9.5,17.35,-7.5,0.9,.75)
    rounded('abdomen','spine',0,6.5,10.35,16.85,-.5,10.2,.75)
    rounded('loin','pelvis',0,6.8,10.2,17.25,8.3,14.9,.65)
    # Low breast and rising belly distinguish ventral contour from dorsal line.
    rounded('brisket','chest',0,4.9,8.75,13.4,-7.25,-2.8,.6,material='cream')
    rounded('belly','spine',0,4.9,9.9,11.9,-2.95,5.8,.45,material='cream')
    rounded('throat','neck',0,4.9,11.55,16.7,-11.25,-6.65,.65,material='cream')
    rounded('neck_back','neck',0,5.2,13.1,17.05,-9.9,-7.0,.5)

    rounded('skull','head',0,7.35,12.45,17.4,-15.05,-10.1,.65)
    rounded('forehead','head',0,6.65,15.2,17.45,-15.35,-12.1,.4)
    rounded('jaw_chin','jaw',0,3.7,11.05,12.7,-16.65,-11.2,.3,material='cream')
    groups['jaw']['origin'] = [0,12.4,-12.1]
    rounded('nasal_bridge','head',0,1.8,13.1,15.7,-16.1,-14.7,.25)
    cube('nose','head',[-.68,12.75,-17.37],[.68,13.45,-16.95],material='dark')
    cube('philtrum','head',[-.12,12.15,-17.2],[.12,12.85,-16.94],material='dark')
    for s,side in [(-1,'left'),(1,'right')]:
        x=s*2.15
        rounded('cheek','head',s*2.45,2.4,12.05,14.35,-16.03,-12.75,.35,material='cream',suffix='_'+side)
        rounded('muzzle_lobe','head',s*.99,2.12,11.85,13.5,-17.13,-14.45,.27,material='cream',suffix='_'+side)
        cube('eye_socket_'+side,'head',[x-1.03,14.02,-15.41],[x+1.03,15.65,-14.98],material='dark')
        cube('eye_'+side,'head',[x-.72,14.18,-15.46],[x+.72,15.41,-15.25],material='eye')
        cube('pupil_'+side,'head',[x-.23,14.23,-15.5],[x+.23,15.38,-15.4],material='dark')
        cube('eye_corner_'+side,'head',[x+s*.84-.13,14.3,-15.5],[x+s*.84+.13,15.31,-15.3],material='cream')
        cube('brow_'+side,'head',[x-1.1,15.52,-15.57],[x+1.1,16.04,-14.75])
        cube('lower_eyelid_'+side,'head',[x-1.02,13.96,-15.55],[x+1.02,14.24,-14.97])
        # Replace broad flat limb slabs with caps plus a smaller arm shaft.
        upper='front_'+side+'_upper'
        remove((upper+'_mass',))
        rounded('shoulder_'+side,upper,s*2.75,3.75,11.1,16.65,-7.25,-3.05,.7)
        segment(upper+'_arm',upper,[s*2.75,12,-5.05],[s*2.75,7.3,-4.15],2.85,3.2)
        upper='hind_'+side+'_upper'
        remove((upper+'_mass',upper+'_bend',))
        rounded('thigh_'+side,upper,s*2.75,3.8,9.55,16.55,9.65,14.6,.7)
        segment(upper+'_bend',upper,[s*2.75,10.2,12.1],[s*2.75,6.4,14.4],3.05,3.1)
        cube(upper+'_cover',upper,[s*2.75-1.525,9.25,10.65],[s*2.75+1.525,11.1,13.75])
        for kind in ['front','hind']:
            paw=kind+'_'+side+'_paw'; ankle=groups[paw]['origin']
            remove((paw+'_',))
            cube(paw+'_pad',paw,[ankle[0]-1.26,0,ankle[2]-1.9],[ankle[0]+1.26,1.35,ankle[2]+.85])
            rounded(paw+'_instep',paw,ankle[0],2.5,.35,1.9,ankle[2]-1.1,ankle[2]+.7,.3)
            for i in [-1,0,1]:
                tx=ankle[0]+i*.86
                rounded(paw+'_toe'+str(i),paw,tx,.82,.03,1.28,ankle[2]-2.45,ankle[2]-1.25,.12)

    # Seven complete rigid tail sections, with closer samples at the curve.
    remove(('tail_',))
    groups['pelvis']['children'][:] = [c for c in groups['pelvis']['children']
        if not (isinstance(c,dict) and c['name']=='tail_0')]
    points=[[0,15.1,14],[0,13.7,17.4],[0,11.8,20.5],[0,9.75,23.5],
            [0,8.05,27],[0,7.0,30.8],[0,6.7,34.8],[0,7.05,38]]
    for i,(a,b) in enumerate(zip(points,points[1:])):
        name=f'tail_{i}'
        g=dict(name=name,uuid=uid('v04/'+name),origin=a,rotation=[0,0,0],children=[])
        groups[name]=g
        groups['pelvis' if i==0 else f'tail_{i-1}']['children'].append(g)
        segment(name+'_mass',name,a,b,2.65-i*.19,2.65-i*.19)
    for e in elements:
        if e['name'].startswith('ear_inner'):
            e['umr_material']='ear_inner'
        elif e['name'].startswith(('ear_rim','ear_back')):
            e['umr_material']='dark'
    doc['name']='Ocelot Reference Anatomy v0.4'
    doc['umr_review'].update(stage='detailed anatomy study; provisional flat colour IDs only',
                             reference_pose_matched=False,production_ready=False)
    return doc
