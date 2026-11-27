"""Live Blockbench before/after; new files/tabs only, no focus or runtime writes."""
import copy
from datetime import datetime
import json
from blockbench_local_call import Blockbench
from ocelot_profile_trial import ROOT, SOURCE, build, sha
from ocelot_reference_study import save_new, screenshot


def decoded(result):
    value=result['content'][0]['text']
    while isinstance(value,str):
        try:value=json.loads(value)
        except json.JSONDecodeError:break
    return value


def main():
    reference=ROOT/'Modelle/References/ocelot-native-v3/ocelot-anatomy-concept-v1.png'
    out=ROOT/'Modelle/Exports'/('ocelot_profile_trial_'+datetime.now().strftime('%Y%m%d_%H%M%S_%f'))
    out.mkdir()
    protected={str(p):sha(p) for p in [SOURCE,reference]}
    before=json.loads(SOURCE.read_text(encoding='utf-8')); after=build(before)
    bb=Blockbench()
    original=decoded(bb.call('risky_eval',{'code':'Project.uuid'}))
    save_new(out/'preflight.json',bb.call('get_project_info',{}))
    codecs=bb.call('list_export_formats',{})
    save_new(out/'codecs.json',codecs)
    views={'three-quarter':([90,26,-16],[0,10,6]),
           'side':([90,10,6],[0,10,6]),'front':([0,10,-90],[0,10,6]),
           'rear':([0,10,90],[0,10,6])}
    zooms={}; captures=[]; rounds=[]
    try:
        for label,source_doc in [('before',before),('after',after)]:
            doc=copy.deepcopy(source_doc)
            doc['name']='Ocelot profile trial '+label+' '+out.name[-13:]
            bb.call('create_project',{'name':doc['name'],'format':'geckolib_model'})
            bb.call('save_checkpoint',{'name':'Empty independent profile trial '+label})
            bb.call('risky_eval',{'code':'Codecs.project.parse('+json.dumps(doc).replace('/','\\u002f')+'); "Imported separate copy"'})
            info=decoded(bb.call('get_project_info',{}));save_new(out/(label+'-editor.json'),info)
            exported=decoded(bb.call('export_model',{'codec_id':'project','max_content_length':2000000}))['content']
            with (out/(label+'.bbmodel')).open('x',encoding='utf-8') as f:f.write(exported)
            check=json.loads(exported); expected={e['uuid']:e for e in doc['elements']}
            assert len(check['elements'])==len(expected)
            for e in check['elements']:
                for field in ['from','to','origin','rotation']:
                    assert max(abs(a-b) for a,b in zip(e.get(field,[0,0,0]),expected[e['uuid']].get(field,[0,0,0])))<1e-4
            rounds.append(label)
            # Compile through the installed original GeckoLib codec, not a custom renderer.
            geo=decoded(bb.call('export_model',{'codec_id':'bedrock','max_content_length':2000000}))
            with (out/(label+'.geo.json')).open('x',encoding='utf-8') as f:f.write(geo['content'])
            for view,(position,target) in views.items():
                bb.call('set_camera_angle',{'position':position,'target':target,'projection':'orthographic'})
                if label=='before':
                    code='''(()=>{const p=Preview.selected;p.controls.update();const cam=p.camera;
                    cam.updateMatrixWorld(true);let span=0;const v=new THREE.Vector3();
                    for(const c of Cube.all){c.mesh.updateWorldMatrix(true,false);const a=c.mesh.geometry.attributes.position;
                    for(let i=0;i<a.count;i++){v.fromBufferAttribute(a,i).applyMatrix4(c.mesh.matrixWorld).project(cam);
                    span=Math.max(span,Math.abs(v.x),Math.abs(v.y));}}
                    if(!(span>0&&Number.isFinite(span)))throw Error('Invalid bounds');
                    cam.zoom*=.83/span;cam.updateProjectionMatrix();return cam.zoom;})()'''
                    zooms[view]=decoded(bb.call('risky_eval',{'code':code}))
                else:
                    bb.call('risky_eval',{'code':f'Preview.selected.camera.zoom={zooms[view]}; Preview.selected.camera.updateProjectionMatrix(); "Identical zoom"'})
                screenshot(bb,out/(label+'-'+view+'.png'));captures.append(label+'-'+view+'.png')
            # Neutral material only in disposable view; actual exported texture untouched.
            bb.call('create_texture',{'name':'diagnostic-clay','width':16,'height':16,'fill_color':'#B7B7B7','layer_name':'Diagnostic form'})
            bb.call('apply_texture',{'id':'root','texture':'diagnostic-clay','applyTo':'all'})
            for view in ['three-quarter','side']:
                position,target=views[view]
                bb.call('set_camera_angle',{'position':position,'target':target,'projection':'orthographic'})
                bb.call('risky_eval',{'code':f'Preview.selected.camera.zoom={zooms[view]}; Preview.selected.camera.updateProjectionMatrix(); "Identical clay view"'})
                screenshot(bb,out/(label+'-clay-'+view+'.png'));captures.append(label+'-clay-'+view+'.png')
    finally:
        bb.call('risky_eval',{'code':'ModelProject.all.find(p=>p.uuid==='+json.dumps(original)+').select(); "Original editor tab restored"'})
        for path,digest in protected.items():
            assert sha(type(SOURCE)(path))==digest
    save_new(out/'evidence.json',{'source_hashes':protected,'cameras':views,'zooms':zooms,
        'same_camera_pose_before_after':True,'reference_camera_exactly_matched':False,
        'projection':'orthographic diagnostic approximation','geometry_roundtrips':rounds,
        'captures':captures,'quality_approved':False,'runtime_tested':False,
        'new_surface_uvs_final':False,'unchanged_source_texture':True})
    print(out)


if __name__=='__main__':main()
