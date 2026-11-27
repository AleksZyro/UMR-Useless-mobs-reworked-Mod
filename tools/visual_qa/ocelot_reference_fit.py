"""Reference-facing v0.5 study: whole-part shape and a separate stance preview."""
import math
from ocelot_detailed_study import build as build_previous


def rotate_part_x(e, degrees, pivot):
    """Compose world X rotation with a cube's existing Z-only chamfer."""
    assert abs(e['rotation'][0])<1e-8 and abs(e['rotation'][1])<1e-8
    a=math.radians(degrees); c,s=math.cos(a),math.sin(a)
    def point(p):
        y,z=p[1]-pivot[1],p[2]-pivot[2]
        return [p[0],pivot[1]+c*y-s*z,pivot[2]+s*y+c*z]
    centre=[(l+h)/2 for l,h in zip(e['from'],e['to'])]
    new=point(centre)
    delta=[new[i]-centre[i] for i in range(3)]
    for key in ['from','to']:
        e[key]=[v+delta[i] for i,v in enumerate(e[key])]
    e['origin']=new
    z=math.radians(e['rotation'][2]); cz,sz=math.cos(z),math.sin(z)
    # R = Rx(a) Rz(z); Blockbench cube angles use ZYX Euler composition.
    e['rotation']=[math.degrees(math.atan2(s*cz,c)),
                   math.degrees(math.asin(-s*sz)),math.degrees(math.atan2(c*sz,cz))]


def build():
    d=build_previous(); groups={}
    def visit(g):
        groups[g['name']]=g
        for child in g['children']:
            if isinstance(child,dict):visit(child)
    visit(d['outliner'][0])
    for e in d['elements']:
        n=e['name']
        if n.startswith('shoulder_'):
            side='left' if '_left_' in n else 'right'
            rotate_part_x(e,-19,groups['front_'+side+'_upper']['origin'])
        elif n.startswith('thigh_'):
            side='left' if '_left_' in n else 'right'
            rotate_part_x(e,-7,groups['hind_'+side+'_upper']['origin'])
        elif n.startswith('nasal_bridge'):
            for key in ['from','to','origin']:
                e[key][1]=14.2+(e[key][1]-14.2)*.58
        elif n.startswith(('muzzle_lobe','nose','philtrum')):
            for key in ['from','to','origin']:e[key][1]+=.24
        if n.startswith(('thorax','abdomen')):
            bottom,top,new_bottom=(9.5,17.35,11.4) if n.startswith('thorax') else (10.35,16.85,11.3)
            for key in ['from','to','origin']:
                e[key][1]=top+(e[key][1]-top)*(top-new_bottom)/(top-bottom)
        elif n.startswith('belly'):
            for key in ['from','to','origin']:e[key][0]*=6.45/4.9
        elif n.startswith('brisket'):
            for key in ['from','to','origin']:
                e[key][0]*=7.2/4.9
                e[key][1]=8.75+(e[key][1]-8.75)*(11.65-8.75)/(13.4-8.75)
        if n.startswith('tail_'):
            # Rebuild each section, keeping its transverse dimensions intact.
            i=int(n.split('_')[1]); a=groups[f'tail_{i}']['origin'][:]
            b=groups[f'tail_{i+1}']['origin'][:] if i<6 else [0,7.05,38]
            a[2]=14+(a[2]-14)*.78;b[2]=14+(b[2]-14)*.78
            p=[(x+y)/2 for x,y in zip(a,b)]; length=math.hypot(b[1]-a[1],b[2]-a[2])
            width=e['to'][0]-e['from'][0];depth=e['to'][2]-e['from'][2]
            e['from']=[p[0]-width/2,p[1]-length/2-.2,p[2]-depth/2]
            e['to']=[p[0]+width/2,p[1]+length/2+.2,p[2]+depth/2]
            e['origin']=p;e['rotation']=[math.degrees(math.atan2(b[2]-a[2],b[1]-a[1])),0,0]
    for name,g in groups.items():
        if name.startswith('tail_'):g['origin'][2]=14+(g['origin'][2]-14)*.78
    d['name']='Ocelot Reference Fit v0.5'
    d['umr_review']['stage']='reference silhouette fit, not approved'
    return d


def reference_stance(d):
    """Rigid far-leg stance for concept comparison, not a walk animation."""
    groups={};owners={}
    def visit(g):
        groups[g['name']]=g
        for child in g['children']:
            if isinstance(child,dict):visit(child)
            else:owners[child]=g['name']
    visit(d['outliner'][0])
    for kind,angle in [('front',14),('hind',22)]:
        upper=groups[kind+'_left_upper']; paw=groups[kind+'_left_paw']
        upper['rotation'][0]=angle;paw['rotation'][0]=-angle
        a=math.radians(angle);h=upper['origin'];p=paw['origin']
        sole_y=h[1]+(p[1]-h[1])*math.cos(a)-(p[2]-h[2])*math.sin(a)-p[1]
        # Move this entire rigid chain by the tiny measured rest-sole offset.
        prefix=kind+'_left_'
        for g in groups.values():
            if g['name'].startswith(prefix):g['origin'][1]-=sole_y
        for e in d['elements']:
            if owners[e['uuid']].startswith(prefix):
                for key in ['from','to','origin']:e[key][1]-=sole_y
    d['umr_review']['stage']='static reference stance, not an animation'
    return d
