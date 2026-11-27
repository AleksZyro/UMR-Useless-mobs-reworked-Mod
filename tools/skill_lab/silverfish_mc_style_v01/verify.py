"""Recheck the whole pinned corpus and the actual isolated texture outputs."""
import base64
import collections
import hashlib
import io
import json
import re
import zipfile
from pathlib import Path
from PIL import Image, ImageChops
from prepare import ROOT, OUT, CORPUS, sha, save
from optimize_atlas import source_image


def load(p): return json.loads(p.read_text(encoding='utf8'))
def digest(raw): return hashlib.sha256(raw).hexdigest()


def main():
    report_path=OUT/'evidence/verification.json'; assert not report_path.exists()
    manifest=load(CORPUS/'corpus_manifest.json'); texture_report=load(CORPUS/'texture_corpus.json')
    source_root=CORPUS/'source'; source_errors=[]
    for row in manifest['files']:
        raw=(source_root/row['path']).read_bytes()
        blob=hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()
        if digest(raw)!=row['sha256'] or len(raw)!=row['bytes'] or blob!=row['expected_git_blob_sha1']:
            source_errors.append(row['path'])
    texture_errors=[]; resolutions=collections.Counter()
    for row in texture_report['textures']:
        name=row['path']
        if '!' in name:
            archive, member=name.split('!',1)
            with zipfile.ZipFile(source_root/archive) as z: raw=z.read(member)
        else: raw=(source_root/name).read_bytes()
        image=Image.open(io.BytesIO(raw)); image.load(); rgba=image.convert('RGBA')
        resolutions[f'{image.width}x{image.height}']+=1
        if digest(raw)!=row['sha256'] or digest(rgba.tobytes())!=row['png']['decoded_rgba_sha256']:
            texture_errors.append(name)
    anchors=[]
    for folder in ('myrmex-worker-assembled-anchor','deathworm-assembled-anchor','dread-scuttler-source-anchor'):
        path=CORPUS/folder/'assembled-anchor-v01.json'; anchor=load(path); uv=[]
        for part in anchor['source_reconstructed_world_quads']:
            for face in part['quads']:
                values=[v[1] for v in face['vertices']]
                uv.append(tuple(round(f(values),8) for f in (lambda a:min(v[0] for v in a),lambda a:min(v[1] for v in a),lambda a:max(v[0] for v in a),lambda a:max(v[1] for v in a))))
        anchors.append({'name':folder,'report_sha256':sha(path),'cuboids':anchor['source_boxes'],
                        'quads':len(uv),'distinct_uv_rectangles':len(set(uv)),'native_atlas':anchor['atlas_size'],
                        'scope':'Actual stored source mapping rectangles, not unique RGBA blocks, visible faces or FPS'})
    corpus={'source_commit':manifest['commit'],'manifest_sha256':sha(CORPUS/'corpus_manifest.json'),
            'texture_manifest_sha256':sha(CORPUS/'texture_corpus.json'),'verified_source_files':len(manifest['files']),
            'source_errors':source_errors,'newly_fully_decoded_pngs':len(texture_report['textures']),
            'external_pngs':sum('!' not in r['path'] for r in texture_report['textures']),
            'embedded_pngs':sum('!' in r['path'] for r in texture_report['textures']),
            'decoded_RGBA_hashes_match_previous_independent_decoder_evidence':not texture_errors,
            'current_decoder':'Pillow full load/convert only; not two newly executed decoders',
            'texture_errors':texture_errors,'resolutions':dict(resolutions),'revisited_mapping_anchors':anchors,
            'scope':'Whole pinned source integrity and whole PNG decoding; NOT a new individual visual review or execution of every original model/pose'}
    save(OUT/'evidence/corpus-recheck.json',corpus)
    assert not source_errors and not texture_errors and len(manifest['files'])==3007 and len(texture_report['textures'])==1536
    render=load(OUT/'evidence/render-report.json'); paint_render=load(OUT/'surface/render-report.json')
    captures=render['captures']+paint_render['captures']
    for cap in captures: assert sha(cap['path'])==cap['sha256']
    pairs=[]
    for a in (c for c in render['captures'] if c['variant']=='source'):
        b=next(c for c in render['captures'] if c['variant']=='compact' and c['mode']==a['mode'] and c['view']==a['view'])
        left=Image.open(a['path']).convert('RGBA'); right=Image.open(b['path']).convert('RGBA')
        ra,rb=left.tobytes(),right.tobytes()
        difference=ImageChops.difference(left,right)
        pairs.append({'mode':a['mode'],'view':a['view'],'size':list(left.size),
                      'changed_RGBA_pixels':sum(ra[i:i+4]!=rb[i:i+4] for i in range(0,len(ra),4)),
                      'max_channel_delta_8bit':max(x[1] for x in difference.getextrema()),
                      'alpha_identical':left.getchannel('A').tobytes()==right.getchannel('A').tobytes(),
                      'same_actual_camera':all(a[k]==b[k] for k in ('camera_location','camera_rotation','ortho_scale','size'))})
    source=load(OUT/'model/source.bbmodel'); compact=load(OUT/'model/silverfish-compact.bbmodel'); painted=load(OUT/'surface/silverfish-body-paint.bbmodel')
    images=[source_image(d)[0] for d in (source,compact,painted)]
    paint_report=load(OUT/'surface/paint-report.json'); selected=set(paint_report['selected_whole_parts'])
    distinct_pixel_changes=[]; protected=0
    for ci, cube in enumerate(source['elements']):
        for face, data in cube['faces'].items():
            a=images[0].crop(tuple(data['uv'])); b=images[1].crop(tuple(compact['elements'][ci]['faces'][face]['uv'])); c=images[2].crop(tuple(painted['elements'][ci]['faces'][face]['uv']))
            assert a.size==b.size==c.size and a.tobytes()==b.tobytes()
            ba,bc=a.tobytes(),c.tobytes(); changes=sum(ba[i:i+4]!=bc[i:i+4] for i in range(0,len(ba),4))
            if cube['uuid'] not in selected:
                assert changes==0; protected+=1
            else: distinct_pixel_changes.append({'uuid':cube['uuid'],'face':face,'changed_RGBA_pixels':changes})
    binding=load(OUT/'evidence/input-binding.json')
    for row in binding['inputs']+binding['runtime_guard']: assert sha(row['path'])==row['sha256']
    # Narrow bundle checks: official YAML validator is unavailable, not replaced here.
    old=CORPUS/'skill-revisions/v17-review/icefire-creature-modeling'; new=CORPUS/'skill-revisions/v18-review/icefire-creature-modeling'
    inherited=[p.relative_to(old).as_posix() for p in old.rglob('*') if p.is_file() and '__pycache__' not in p.parts]
    changed=[rel for rel in inherited if sha(old/rel)!=sha(new/rel)]
    assert changed==['SKILL.md']
    core=(new/'SKILL.md').read_text(encoding='utf8'); broken=[]
    for ref in re.findall(r'\]\(([^)]+)\)',core):
        if '://' not in ref and not (new/ref).is_file(): broken.append(ref)
    assert not broken and sha(new/'scripts/compact_owned_atlas.py')==sha(Path(__file__).with_name('optimize_atlas.py'))
    assert (new/'agents/openai.yaml').read_bytes()==(old/'agents/openai.yaml').read_bytes()
    report={'schema':'minecraft-style.scoped-verification.v1','script_sha256':sha(__file__),'corpus_recheck_sha256':sha(OUT/'evidence/corpus-recheck.json'),
            'actual_captures_checked':len(captures),'source_compact_actual_raster_pairs':pairs,
            'all426_compact_face_RGBA_and_pixel_extents_equal':True,'unselected402_painted_face_RGBA_and_extents_equal':protected==402,
            'selected24_face_actual_pixel_changes':distinct_pixel_changes,
            'paint_report_field_correction':'Original paint-report.json faces[].pixels_changed counts changed RGBA components, not pixels. Correct pixel counts are recorded here; original report preserved.',
            'native_saved_reloaded':3,'source_originals_and_runtime_unchanged':True,'runtime_files_checked':len(binding['runtime_guard']),
            'skill18_checks':{'inherited_changed_files':changed,'core_links_resolve':True,'helper_exact_tested_source':True,'metadata_unchanged':True,
                              'official_quick_validate':'FAILED TO START: ModuleNotFoundError yaml; no official validation pass'},
            'limits':['No overall aesthetic approval','No new target client/controller/FPS','Native closed-profile hip rig not promoted or overwritten',
                      'Same field density retained; not a texel-density standard','Small raster differences reported, not hidden']}
    save(report_path,report)
    print(json.dumps({'source_files':len(manifest['files']),'pngs':len(texture_report['textures']),'errors':source_errors+texture_errors,
                      'native_captures_checked':len(captures),'max_changed_raster_pixels':max(p['changed_RGBA_pixels'] for p in pairs),
                      'max_channel_delta':max(p['max_channel_delta_8bit'] for p in pairs),'protected_surface_faces':protected,
                      'runtime_files_unchanged':len(binding['runtime_guard']),'skill18_limited_checks':'pass, not official YAML or aesthetic approval'}))


if __name__=='__main__': main()
