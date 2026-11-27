"""Author-space cuboid FK bounds. Not a renderer-matrix or pixel proof."""
import argparse
import itertools
import json
import math
from pathlib import Path

import numpy as np


def transform(origin,angles,position=(0,0,0)):
    x,y,z=np.deg2rad(angles)
    cx,cy,cz=np.cos([x,y,z]); sx,sy,sz=np.sin([x,y,z])
    rx=np.array([[1,0,0],[0,cx,-sx],[0,sx,cx]])
    ry=np.array([[cy,0,sy],[0,1,0],[-sy,0,cy]])
    rz=np.array([[cz,-sz,0],[sz,cz,0],[0,0,1]])
    matrix=np.eye(4); matrix[:3,:3]=rz@ry@rx
    matrix[:3,3]=np.asarray(origin)+position-matrix[:3,:3]@origin
    return matrix


def bounds(doc,clip_name,time,*,centre_z=4.105,include_tail=False):
    if doc['meta']['model_format']!='geckolib_model': raise ValueError('Requires native GeckoLib author model')
    clip,=[c for c in doc['animations'] if c['name']==clip_name]
    if not math.isfinite(time) or not 0<=time<=clip['length']: raise ValueError('Time outside clip')
    tracks={a['name']:a for a in clip['animators'].values()}
    matrices={}
    def visit(nodes,parent):
        for node in nodes:
            if not isinstance(node,dict): continue
            if node['name'] in matrices or any(node.get('rotation',[0,0,0])):
                raise ValueError('Requires unique unrotated bones')
            values={'rotation':np.zeros(3),'position':np.zeros(3)}
            keys=tracks.get(node['name'],{}).get('keyframes',[])
            if any(k['channel'] not in values or k.get('interpolation')!='linear' for k in keys):
                raise ValueError('Unsupported animation channel/interpolation')
            for channel in values:
                selected=sorted((k for k in keys if k['channel']==channel),key=lambda k:k['time'])
                if selected:
                    values[channel]=np.array([np.interp(time,[k['time'] for k in selected],
                        [float(k['data_points'][0][axis]) for k in selected]) for axis in 'xyz'])
            local=transform(node['origin'],values['rotation'],values['position'])
            matrices[node['name']]=parent@local
            visit(node['children'],matrices[node['name']])
    visit(doc['outliner'],np.eye(4))
    vertices=[]
    for cube in doc['elements']:
        if cube['type']!='cube' or cube.get('inflate',0) or cube.get('rescale'):
            raise ValueError('Requires ordinary cuboids')
        if cube.get('stretch',[1,1,1])!=[1,1,1]: raise ValueError('Unsupported stretch')
        owner=cube['rig_bone']
        if not include_tail and owner.startswith('tail_'): continue
        matrix=matrices[owner]@transform(cube.get('origin',[0,0,0]),cube.get('rotation',[0,0,0]))
        for corner in itertools.product(*zip(cube['from'],cube['to'])):
            vertices.append((matrix@np.array([*corner,1]))[:3]+[0,0,centre_z])
    points=np.array(vertices)
    if not len(points) or not np.isfinite(points).all(): raise ValueError('Empty/nonfinite geometry')
    return {'minimum':points.min(axis=0).tolist(),'maximum':points.max(axis=0).tolist(),
        'horizontal_radius':float(np.hypot(points[:,0],points[:,2]).max()),
        'scope':'author_space_fk_not_render_matrices','tail_included':include_tail}


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('model',type=Path)
    parser.add_argument('--clip',default='animation.ocelot.rear_scratch')
    parser.add_argument('--include-tail',action='store_true')
    args=parser.parse_args(); doc=json.loads(args.model.read_text())
    clip,=[c for c in doc['animations'] if c['name']==args.clip]
    samples=[bounds(doc,args.clip,t,include_tail=args.include_tail) for t in np.linspace(0,clip['length'],241)]
    print(json.dumps({'scope':'241_author_pose_samples_not_continuous_proof',
        'maximum_height_blocks':max(s['maximum'][1] for s in samples)/16,
        'minimum_y_blocks':min(s['minimum'][1] for s in samples)/16,
        'yaw_independent_width_blocks':max(s['horizontal_radius'] for s in samples)/8}))
