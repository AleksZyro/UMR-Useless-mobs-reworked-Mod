"""Capture before/after in separate Blockbench tabs using identical cameras."""
from datetime import datetime
import argparse
import hashlib
import json

from blockbench_local_call import Blockbench
from ocelot_reference_study import ROOT, SOURCE, REFERENCE, build, save_new, screenshot


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--before', type=str, help='Existing reviewed bbmodel, relative to project root')
    parser.add_argument('--detailed', action='store_true', help='Build the separate v0.4 anatomy candidate')
    parser.add_argument('--material-study', action='store_true', help='Extra provisional flat-colour captures, never final UVs')
    parser.add_argument('--reference-fit',action='store_true',help='v0.5 silhouette and static reference stance')
    args = parser.parse_args()
    baseline = (ROOT / args.before).resolve() if args.before else None
    if baseline is not None:
        baseline.relative_to(ROOT.resolve())
        if not baseline.is_file():
            raise FileNotFoundError(baseline)
    protected = [SOURCE, REFERENCE] + ([baseline] if baseline else [])
    out = ROOT / 'Modelle/Exports' / ('ocelot_reference_refinement_' + datetime.now().strftime('%Y%m%d_%H%M%S_%f'))
    out.mkdir()
    hashes = {str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in protected}
    bb = Blockbench()
    save_new(out/'preflight.json', bb.call('get_project_info', {}))
    save_new(out/'codecs.json', bb.call('list_export_formats', {}))
    cameras = {'three-quarter':[65,22,-32], 'side':[65,10,4],
               'front':[0,10,-65], 'rear':[0,10,65], 'other-side':[-65,10,4]}
    fitted_zooms = {}
    for label, refined in [('before',False),('after',True)]:
        if label == 'before' and baseline:
            doc = json.loads(baseline.read_text(encoding='utf-8'))
        elif label == 'after' and args.detailed:
            if args.reference_fit:
                from ocelot_reference_fit import build as build_detailed
            else:
                from ocelot_detailed_study import build as build_detailed
            doc = build_detailed()
        else:
            doc = build(refined)
        # Both copies use the same flat review material. Saved UVs and source
        # textures remain untouched in the protected original.
        doc['textures'] = []
        for element in doc['elements']:
            element.setdefault('rotation', [0, 0, 0])
            for face in element.get('faces', {}).values():
                face['texture'] = False
        doc['name'] = 'Ocelot shape review '+label+' '+out.name[-13:]
        bb.call('create_project', {'name':doc['name'],'format':'geckolib_model'})
        bb.call('save_checkpoint', {'name':'Empty dedicated '+label+' review'})
        payload = json.dumps(doc).replace('/', '\\u002f')
        bb.call('risky_eval', {'code':'Codecs.project.parse('+payload+'); "Review imported"'})
        bb.call('create_texture', {'name':'clay-review','width':16,'height':16,'fill_color':'#B7B7B7','layer_name':'Flat clay'})
        bb.call('apply_texture', {'id':'root','texture':'clay-review','applyTo':'all'})
        for name, pos in cameras.items():
            bb.call('set_camera_angle', {'position':pos,'target':[0,10,4],'projection':'orthographic'})
            if label == 'before':
                code = '''(()=>{const p=Preview.selected; p.controls.update(); const cam=p.camera;
                cam.updateMatrixWorld(true); let span=0; const v=new THREE.Vector3();
                for(const c of Cube.all){c.mesh.updateWorldMatrix(true,false);
                const attr=c.mesh.geometry.attributes.position;
                for(let i=0;i<attr.count;i++){v.fromBufferAttribute(attr,i).applyMatrix4(c.mesh.matrixWorld).project(cam);
                span=Math.max(span,Math.abs(v.x),Math.abs(v.y));}}
                if(!(span>0&&Number.isFinite(span)))throw Error("Invalid projected bounds");
                cam.zoom*=.82/span; cam.updateProjectionMatrix(); return cam.zoom;})()'''
                if args.detailed:
                    # The longer candidate must fit the identical baseline
                    # camera too. Reserve extra space before either capture.
                    code = code.replace('.82/span','.62/span')
                response = bb.call('risky_eval', {'code':code})
                value = response['content'][0]['text']
                while isinstance(value,str):
                    value = json.loads(value)
                fitted_zooms[name] = value
            else:
                bb.call('risky_eval', {'code':f'Preview.selected.camera.zoom={fitted_zooms[name]}; Preview.selected.camera.updateProjectionMatrix(); "Matched camera"'})
            screenshot(bb, out/(label+'-'+name+'.png'))
        save_new(out/(label+'-editor-info.json'), bb.call('get_project_info',{}))
        result = bb.call('export_model', {'codec_id':'project','max_content_length':2000000})
        envelope = json.loads(result['content'][0]['text'])
        with (out/(label+'.bbmodel')).open('x',encoding='utf-8') as stream:
            stream.write(envelope['content'])
        exported = json.loads(envelope['content'])
        assert len(exported['elements']) == len(doc['elements'])
        expected = {e['uuid']:e for e in doc['elements']}
        for e in exported['elements']:
            for field in ['from','to','origin','rotation']:
                # Blockbench rounds project floats and omits identity rotation.
                actual = e.get(field,[0,0,0]) if field == 'rotation' else e[field]
                error = max(abs(a-b) for a,b in zip(actual,expected[e['uuid']][field]))
                assert error < 1e-4, (e['name'],field,error)
    if args.material_study:
        if not args.detailed:
            raise ValueError('Material study requires the detailed candidate')
        colours = {'clay':'#B17E3D','cream':'#DAC69E','dark':'#362A20',
                   'eye':'#709644','ear_inner':'#C39785'}
        # GeckoLib's single-texture editor mode applies a texture model-wide.
        # Use one UV swatch atlas instead of pretending per-cube materials work.
        colour_doc=json.loads(json.dumps(doc))
        if args.reference_fit:
            from ocelot_reference_fit import reference_stance
            colour_doc=reference_stance(colour_doc)
        colour_doc['name']='Ocelot provisional colour study '+out.name[-13:]
        indices={name:i for i,name in enumerate(colours)}
        for e in colour_doc['elements']:
            slot=indices[e.get('umr_material','clay')]
            for face in e['faces'].values():
                face['uv']=[slot*3+.5,.5,slot*3+2.5,15.5]
                face['texture']=False
        bb.call('create_project',{'name':colour_doc['name'],'format':'geckolib_model'})
        bb.call('save_checkpoint',{'name':'Before separate colour palette study'})
        payload=json.dumps(colour_doc).replace('/', '\\u002f')
        bb.call('risky_eval',{'code':'Codecs.project.parse('+payload+'); "Colour study imported"'})
        bb.call('create_texture',{'name':'provisional-palette','width':16,'height':16,
            'fill_color':colours['clay'],'layer_name':'Provisional flat colours'})
        for name,colour in colours.items():
            if name!='clay':
                i=indices[name]
                bb.call('draw_shape_tool',{'texture_id':'provisional-palette','shape':'rectangle',
                    'start':{'x':i*3,'y':0},'end':{'x':i*3+2,'y':15},'color':colour})
        bb.call('apply_texture',{'id':'root','texture':'provisional-palette','applyTo':'all'})
        for name, pos in cameras.items():
            bb.call('set_camera_angle', {'position':pos,'target':[0,10,4],'projection':'orthographic'})
            bb.call('risky_eval', {'code':f'Preview.selected.camera.zoom={fitted_zooms[name]}; Preview.selected.camera.updateProjectionMatrix(); "Matched colour camera"'})
            screenshot(bb,out/('colour-study-'+name+'.png'))
        result=bb.call('export_model',{'codec_id':'project','max_content_length':2000000})
        palette_export=json.loads(json.loads(result['content'][0]['text'])['content'])
        expected={e['uuid']:e for e in colour_doc['elements']}
        for e in palette_export['elements']:
            for face in e['faces']:
                assert e['faces'][face]['uv']==expected[e['uuid']]['faces'][face]['uv']
        with (out/'colour-study.bbmodel').open('x',encoding='utf-8') as stream:
            stream.write(json.loads(result['content'][0]['text'])['content'])
    for p in protected:
        assert hashlib.sha256(p.read_bytes()).hexdigest() == hashes[str(p)]
    save_new(out/'evidence.json', {'protected_sha256':hashes,'cameras':cameras,
        'before_source':str(baseline) if baseline else 'reconstructed v0.1',
        'target':[0,10,4],'projection':'orthographic','fitted_zooms':fitted_zooms,
        'same_camera_before_after':True,'reference_camera_exactly_matched':False,
        'actual_editor_capture':True,'source_geometry_roundtrip':True,
        'provisional_flat_colours':args.material_study,
        'visual_approval':False,'runtime_tested':False})
    print(out)


if __name__ == '__main__':
    main()
