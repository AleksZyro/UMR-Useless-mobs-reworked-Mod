"""Verify actual export and native frames, then encode local animated previews."""
import importlib.util
from pathlib import Path
import sys
import math
import copy
import subprocess
import tempfile

sys.dont_write_bytecode=True
spec=importlib.util.spec_from_file_location('animation_build',Path(__file__).with_name('build.py'))
b=importlib.util.module_from_spec(spec);spec.loader.exec_module(b)


def verify_export(doc, exported):
    assert set(exported['animations'])=={a['name'] for a in doc['animations']}
    count=0
    for a in doc['animations']:
        out=exported['animations'][a['name']]
        assert out['animation_length']==a['length']
        assert out.get('loop',False)=={'loop':True,'hold':'hold_on_last_frame','once':False}[a['loop']]
        assert set(out['bones'])=={tr['name'] for tr in a['animators'].values()}
        for tr in a['animators'].values():
            for channel in {k['channel'] for k in tr['keyframes']}:
                keys=[k for k in tr['keyframes'] if k['channel']==channel]
                actual=out['bones'][tr['name']][channel]
                assert {float(t) for t in actual}=={k['time'] for k in keys}
                for k in keys:
                    value=next(v for t,v in actual.items() if float(t)==k['time'])
                    source=[k['data_points'][0][axis] for axis in 'xyz']
                    expected=[-source[0],-source[1] if channel=='rotation' else source[1],source[2]]
                    assert value['vector']==expected and value.get('easing','linear')=='linear'
                    count+=1
    return count


def negative_export_tests(doc):
    # The repository pytest module has an unavailable, unused numpy import.
    # Execute real subprocess negative fixtures here; no stub module or install.
    cases=('missing_bone','duplicate_time','expression','bezier','off_grid','existing_output')
    results=[]
    with tempfile.TemporaryDirectory(prefix='silverfish-export-') as temp:
        for index,case in enumerate(cases):
            fixture=copy.deepcopy(doc)
            tr=next(iter(fixture['animations'][0]['animators'].values()))
            if case=='missing_bone':fixture['outliner']=[]
            if case=='duplicate_time':tr['keyframes'].append(copy.deepcopy(tr['keyframes'][0]))
            if case=='expression':tr['keyframes'][0]['data_points'][0]['x']='query.anim_time'
            if case=='bezier':tr['keyframes'][0]['interpolation']='bezier'
            if case=='off_grid':tr['keyframes'][0]['time']=.013
            source=Path(temp)/f'{index}.bbmodel';out=Path(temp)/f'{index}.json'
            b.save(source,fixture)
            if case=='existing_output':b.save(out,{'protected':True})
            run=subprocess.run(['node',str(b.ROOT/'tools/visual_qa/blockbench_animation_export.mjs'),str(source),str(out),b.ASAR,b.PLUGIN],text=True,capture_output=True)
            assert run.returncode!=0
            assert b.load(out)=={'protected':True} if case=='existing_output' else not out.exists()
            results.append({'case':case,'rejected':True})
    return results


def main():
    from PIL import Image,ImageDraw,ImageFont
    doc=b.load(b.MODEL);original=b.load(b.SOURCE)
    assert doc==b.construct(original)
    assert {k:v for k,v in doc.items() if k!='animations'}=={k:v for k,v in original.items() if k!='animations'}
    count=verify_export(doc,b.load(b.OUT/'rig/silverfish.animation.json'))
    negative=negative_export_tests(doc)
    report=b.load(b.OUT/'evidence/render-report.json');audit=b.load(b.OUT/'native/audit.json')
    assert b.sha(report['native_path'])==report['native_sha256']==audit['native_sha256']
    assert audit['model_sha256']==b.sha(b.MODEL) and audit['finite_floor_joint_pass']
    assert audit['max_source_XYZ_error']<.00004
    for c in report['captures']:
        assert b.sha(c['path'])==c['sha256']
        with Image.open(c['path']) as im:im.load();assert im.size==(512,512)
    clips=b.parse(doc);encoded=[]
    font=ImageFont.truetype('C:/Windows/Fonts/segoeui.ttf',20)
    small=ImageFont.truetype('C:/Windows/Fonts/segoeui.ttf',14)
    labels={'idle':'Ruhe','walk':'Laufen','attack':'Angriff','hurt':'Treffer','death':'Tod'}
    groups={n:[c for c in report['captures'] if c['clip']==n] for n in clips}
    # One shared palette avoids per-frame palette changes. RGB render files stay intact.
    swatch=Image.new('RGB',(512*5,512))
    for i,rows in enumerate(groups.values()):
        with Image.open(rows[len(rows)//2]['path']) as im:swatch.paste(im.convert('RGB'),(512*i,0))
    palette=swatch.quantize(colors=256,method=Image.Quantize.MEDIANCUT)
    combined=[];combined_durations=[]
    contact=Image.new('RGB',(256*5,256*3+34),(22,25,31))
    draw=ImageDraw.Draw(contact)
    for column,(name,rows) in enumerate(groups.items()):
        images=[]
        for c in rows:
            with Image.open(c['path']) as im:frame=im.convert('RGB')
            painter=ImageDraw.Draw(frame)
            painter.rounded_rectangle((14,14,170,46),radius=5,fill=(22,25,31))
            painter.text((24,18),labels[name],font=font,fill=(238,240,244))
            images.append(frame.quantize(palette=palette,dither=Image.Dither.NONE))
        seq=images[:-1] if clips[name]['loop']=='loop' else images
        durations=[50]*len(seq)
        if clips[name]['loop']!='loop':durations[-1]=800
        path=b.OUT/f'preview/{name}.gif';assert not path.exists()
        seq[0].save(path,save_all=True,append_images=seq[1:],duration=durations,loop=0,disposal=2,optimize=False)
        repeat=3 if name=='walk' else 1
        combined.extend(seq*repeat);combined_durations.extend(durations*repeat)
        encoded.append({'clip':name,'path':str(path),'sha256':b.sha(path),'frame_count':len(seq),'duration_ms':sum(durations)})
        indices=[0,len(rows)//2,len(rows)-1] if name!='walk' else [0,4,12]
        draw.text((column*256+12,8),labels[name],font=small,fill=(238,240,244))
        for r,index in enumerate(indices):
            with Image.open(rows[index]['path']) as im:contact.paste(im.convert('RGB').resize((256,256)),(column*256,34+r*256))
    contact_path=b.OUT/'preview/pose-contact.png';assert not contact_path.exists();contact.save(contact_path)
    path=b.OUT/'preview/silverfish-animations.gif';assert not path.exists()
    combined[0].save(path,save_all=True,append_images=combined[1:],duration=combined_durations,loop=0,disposal=2,optimize=False)
    # Decode every encoded frame, not just the first preview image.
    for row in encoded+[{'path':str(path)}]:
        with Image.open(row['path']) as im:
            for frame in range(im.n_frames):im.seek(frame);im.load()
    stance={}
    for name in audit['samples']['walk'][0]['feet']:
        _,pair,side=name.split('_');offset=.5 if (int(pair)%2==(int(side)==1)) else 0
        rows=[r for r in audit['samples']['walk'] if (r['time']/.8+offset)%1<.5 and r['time']!=.8]
        xs=[r['feet'][name]['centre'][0] for r in rows];zs=[r['feet'][name]['centre'][2]-3.5*r['time'] for r in rows]
        stance[name]={'transverse_drift_model_units':max(xs)-min(xs),'longitudinal_drift_at_3_5_units_per_second':max(zs)-min(zs)}
    binding=b.load(b.OUT/'evidence/input-binding.json')
    for row in binding['inputs']+binding['runtime_guard']:assert b.sha(row['path'])==row['sha256'],row['path']
    b.save(b.OUT/'evidence/verification.json',{'model_sha256':b.sha(b.MODEL),'geometry_uv_texture_pivots_exact':True,
        'exported_numeric_key_vectors_exact':count,'negative_export_fixtures':negative,'actual_native_samples':sum(x['samples'] for x in audit['summaries'].values()),
        'actual_render_frames':len(report['captures']),'previews':encoded,'combined_preview_sha256':b.sha(path),
        'stance_measurements':stance,'runtime_guard_count':len(binding['runtime_guard']),
        'skipped':'No Blockbench UI import, Minecraft client, controllers, runtime promotion, FPS or full collision audit. Repository pytest collection missing numpy; independent real exporter tests executed instead.'})
    print('ANIMATION_DELIVERY_VERIFIED',count,'exported keys',len(report['captures']),'real frames',len(negative),'negative export tests')


if __name__=='__main__':main()
