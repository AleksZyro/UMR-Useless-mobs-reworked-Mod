"""Repair the observed quiet-but-constant new belly; keep failed first paint."""
import base64
import copy
from collections import Counter
from PIL import Image
from build import ROOT,OUT,UNITS,load,save,sha,atlas_api,field_api,paint,rotate,PALETTES


def corrected(cube,point):
    rgb,category=paint(cube,point)
    unit=UNITS[cube['rig_bone']]
    x,y,z=rotate([v-o for v,o in zip(point,unit['centre'])],[-unit['pitch'],0,0])
    t=z/(unit['core'][2]/2)
    if y>=-1.9 or abs(t)>=.8: return rgb,category
    if abs(x)<.55: return PALETTES['chitin'][0],'ventral_central_groove'
    if .7<abs(x)<3.5 and -.65<t<.6:
        if -.3<abs(x)-(3.2-.3*t)<0:
            return PALETTES['chitin'][3],'ventral_counteredge'
        return PALETTES['chitin'][2],'ventral_paired_plate'
    return rgb,category


def main():
    folder=OUT/'surface-v2'; assert not folder.exists()
    document=load(OUT/'model/silverfish-profile.bbmodel'); image,_=atlas_api.source_image(document)
    targets={c['uuid'] for c in document['elements'] if c['name'] in ('segment_1_whole_chitin','segment_2_whole_chitin')}
    blocks=[]; rows=[]
    for ci,cube in enumerate(document['elements']):
        for face,record in cube['faces'].items():
            a,b,c,d=record['uv']; w,h=c-a,d-b
            block=image.crop((a-2,b-2,c+2,d+2)); categories=Counter()
            if cube['uuid'] in targets:
                for py in range(h):
                    for px in range(w):
                        point=field_api.author_point(cube,field_api.face_local(cube,face,(px+.5)/w,(py+.5)/h))
                        rgb,category=corrected(cube,point); block.putpixel((px+2,py+2),(*rgb,255)); categories[category]+=1
                for py in range(h+4):
                    for px in range(w+4):
                        if px<2 or py<2 or px>=w+2 or py>=h+2:
                            block.putpixel((px,py),block.getpixel((max(2,min(w+1,px)),max(2,min(h+1,py)))))
            blocks.append({'id':len(blocks),'size':block.size,'image':block})
            rows.append({'uuid':cube['uuid'],'cube_index':ci,'face':face,'old_uv':record['uv'],'category_texels':dict(categories)})
    unique=Image.new('RGBA',(256,256)); draft=copy.deepcopy(document)
    positions=atlas_api.pack(blocks,(256,256),'area'); assert positions is not None
    for block,row in zip(blocks,rows):
        x,y,w,h=positions[block['id']]; unique.paste(block['image'],(x,y))
        draft['elements'][row['cube_index']]['faces'][row['face']]['uv']=[x+2,y+2,x+w-2,y+h-2]
    draft['resolution']={'width':256,'height':256}
    draft['textures'][0].update(width=256,height=256,source='data:image/png;base64,'+base64.b64encode(atlas_api.png(unique)).decode())
    result,atlas,packing=atlas_api.compact(draft); unchanged=0; changed=[]
    for row in rows:
        before=image.crop(tuple(row['old_uv'])); uv=result['elements'][row['cube_index']]['faces'][row['face']]['uv']; row['new_uv']=uv
        after=atlas.crop(tuple(uv)); a,b=before.tobytes(),after.tobytes()
        row['changed_RGBA_pixels']=sum(a[i:i+4]!=b[i:i+4] for i in range(0,len(a),4))
        assert before.size==after.size
        if row['changed_RGBA_pixels']:
            assert row['uuid'] in targets and row['face']=='down'; changed.append(row)
        else: unchanged+=1
    assert len(changed)==2 and unchanged==412 and atlas.size==(256,128)
    for row in changed:
        assert all(row['category_texels'].get(category,0)>0 for category in ('ventral_central_groove','ventral_counteredge','ventral_paired_plate'))
    restored=copy.deepcopy(result); restored['resolution']=document['resolution']; restored['textures']=document['textures']
    for old,new in zip(document['elements'],restored['elements']): new['faces']=old['faces']
    assert restored==document
    folder.mkdir()
    save(folder/'silverfish-profile.bbmodel',result)
    with (folder/'silverfish-profile.png').open('xb') as stream: stream.write(atlas_api.png(atlas))
    save(folder/'surface-report.json',{'script_sha256':sha(__file__),'source_sha256':sha(OUT/'model/silverfish-profile.bbmodel'),
        'model_sha256':sha(folder/'silverfish-profile.bbmodel'),'texture_sha256':sha(folder/'silverfish-profile.png'),
        'changed_faces':changed,'unchanged_faces':unchanged,'geometry_bones_clips_metadata_exact':True,
        'packing':packing,'scope':'Two actual belly faces; medium contours originally missed by the earlier Y interval. Assigned pixels are not exterior visibility or a quality pass.'})
    print('VENTRAL_REPAIR created=1 changed_belly_faces=2 unchanged_faces=412 geometry_exact=true atlas=256x128')


if __name__=='__main__': main()
