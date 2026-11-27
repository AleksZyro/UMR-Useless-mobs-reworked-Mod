"""Reference-stance preview using an existing atlas unchanged, not final UVs."""
import argparse
import base64
import hashlib
import json
import io
import sys
from datetime import datetime
from pathlib import Path
from blockbench_local_call import Blockbench
from ocelot_reference_study import ROOT, screenshot, save_new
from ocelot_reference_fit import build, reference_stance
sys.path.insert(0,str(ROOT/'.codex-tmp/pydeps'))
from PIL import Image


def mapped_model():
    doc=reference_stance(build())
    doc['resolution']={'width':256,'height':256}
    for e in doc['elements']:
        material=e.get('umr_material','clay');n=e['name']
        if n.startswith('tail_'):
            material='dark' if int(n.split('_')[1])%2 or n.startswith('tail_6') else 'plain'
        for face,f in e['faces'].items():
            if material in ['dark','eye','ear_inner']:
                x,y={'dark':(28,4),'eye':(44,4),'ear_inner':(52,4)}[material]
                f['uv']=[x-1,y-1,x+1,y+1]
            else:
                lo,hi=e['from'],e['to']
                if face in ['east','west']:
                    uv=[(lo[2]+18)*2,(18-hi[1])*2,(hi[2]+18)*2,(18-lo[1])*2]
                elif face in ['north','south']:
                    uv=[(lo[0]+5)*2,(18-hi[1])*2,(hi[0]+5)*2,(18-lo[1])*2]
                else:
                    uv=[(lo[2]+18)*2,(lo[0]+5)*2,(hi[2]+18)*2,(hi[0]+5)*2]
                width=max(.1,min(30,abs(uv[2]-uv[0])));height=max(.1,min(30,abs(uv[3]-uv[1])))
                # Adjacent body surfaces share coordinates; keep each projected
                # rectangle in one source swatch. This is provisional, not a
                # proof of seam-free final unwrapping around rotated chamfers.
                if material=='cream':tile=21
                elif material=='plain':tile=18
                elif any(t in n for t in ['lower','paw']):tile=9
                elif any(t in n for t in ['skull','forehead','nasal','brow','eyelid']):tile=12
                else:tile=0
                u=(tile%8)*32+.5+(uv[0]%max(1,31-width))
                v=64+(tile//8)*32+.5+(uv[1]%max(1,31-height))
                f['uv']=[u,v,u+width,v+height]
            f['texture']=False
    return doc


def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('directory',type=Path)
    args=parser.parse_args();out=args.directory/('reference-fur-preview-'+datetime.now().strftime('%H%M%S_%f'));out.mkdir()
    atlas=ROOT/'Modelle/Exports/ocelot_v3/generated_fur_v2_candidate/ocelot.png'
    raw=atlas.read_bytes();sha=hashlib.sha256(raw).hexdigest()
    doc=mapped_model();doc['name']='Ocelot reference stance and existing fur '+args.directory.name[-13:]
    bb=Blockbench();save_new(out/'preflight.json',bb.call('get_project_info',{}))
    bb.call('create_project',{'name':doc['name'],'format':'geckolib_model'})
    bb.call('save_checkpoint',{'name':'Empty independent existing-fur preview'})
    bb.call('risky_eval',{'code':'Codecs.project.parse('+json.dumps(doc).replace('/','\\u002f')+'); "Reference fit imported"'})
    bb.call('create_texture',{'name':'existing-fur-unchanged','width':256,'height':256,
        'data':'data:image/png;base64,'+base64.b64encode(raw).decode()})
    bb.call('apply_texture',{'id':'root','texture':'existing-fur-unchanged','applyTo':'all'})
    views={'three-quarter':([70,23,-24],[0,10,6]),'front':([0,10,-65],[0,10,6]),
           'side':([70,10,6],[0,10,6]),'rear':([0,10,70],[0,10,6]),
           'head':([12,22,-32],[0,14.5,-12])}
    for name,(position,target) in views.items():
        bb.call('set_camera_angle',{'position':position,'target':target,'projection':'orthographic'})
        code='''(()=>{const p=Preview.selected;p.controls.update();const cam=p.camera;
        cam.updateMatrixWorld(true);let span=0;const v=new THREE.Vector3();
        for(const c of Cube.all){FILTER c.mesh.updateWorldMatrix(true,false);const attr=c.mesh.geometry.attributes.position;
        for(let i=0;i<attr.count;i++){v.fromBufferAttribute(attr,i).applyMatrix4(c.mesh.matrixWorld).project(cam);
        span=Math.max(span,Math.abs(v.x),Math.abs(v.y));}}
        if(!(span>0&&Number.isFinite(span)))throw Error("Invalid bounds");
        cam.zoom*=.86/span;cam.updateProjectionMatrix();return cam.zoom;})()'''
        filt='if(!["ear_","skull","forehead","cheek","muzzle_lobe","jaw_chin"].some(n=>c.name.startsWith(n)))continue;' if name=='head' else ''
        bb.call('risky_eval',{'code':code.replace('FILTER',filt)})
        screenshot(bb,out/(name+'.png'))
    result=bb.call('export_model',{'codec_id':'project','max_content_length':2000000})
    content=json.loads(result['content'][0]['text'])['content'];exported=json.loads(content)
    with (out/'ocelot.bbmodel').open('x',encoding='utf-8') as f:f.write(content)
    expected={e['uuid']:e for e in doc['elements']}
    for e in exported['elements']:
        for k in ['from','to','origin','rotation']:
            assert max(abs(a-b) for a,b in zip(e.get(k,[0,0,0]),expected[e['uuid']][k]))<1e-4
    assert hashlib.sha256(atlas.read_bytes()).hexdigest()==sha
    embedded=base64.b64decode(exported['textures'][0]['source'].split(',')[1])
    source_pixels=Image.open(io.BytesIO(raw)).convert('RGBA')
    export_pixels=Image.open(io.BytesIO(embedded)).convert('RGBA')
    assert source_pixels.size==export_pixels.size and source_pixels.tobytes()==export_pixels.tobytes()
    save_new(out/'evidence.json',{'atlas':str(atlas),'atlas_sha256':sha,'atlas_source_unchanged':True,
        'exported_pixels_identical':True,'png_reencoded_by_editor':embedded!=raw,
        'geometry_roundtrip':True,'cameras':views,'reference_camera_exact_match':False,
        'static_stance_only':True,'uvs_final':False,'runtime_tested':False})
    print(out)


if __name__=='__main__':main()
