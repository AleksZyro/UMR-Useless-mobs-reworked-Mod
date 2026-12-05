"""Own limited whole-body surface study; no geometry or foreign-pixel edits."""
import base64
import copy
import importlib.util
import itertools
import json
import math
from collections import Counter
from pathlib import Path
from PIL import Image
from prepare import ROOT, OUT, SKILL, sha, save
from optimize_atlas import compact, pack, png, source_image

TARGETS = {
    '1da16fec-d7de-52e8-b0d5-2ac380e7990a': 'segment_1',
    'ed9c3462-352d-5b9d-b3e8-d41077a5f657': 'segment_1',
    'eb1c801d-163f-5388-8a9f-afa9d9fb9dff': 'segment_2',
    'afc0bdcf-3ee2-5e1b-97b8-27d9380b7a8c': 'segment_2',
}
FRAMES = {'segment_1': {'origin': [0, 5.4, -2.3577062261420365], 'pitch': -8},
          'segment_2': {'origin': [0, 5.2, 1.6], 'pitch': 12}}
PALETTES = {
    'armor': [(63,68,73), (84,91,97), (109,118,122), (130,139,142), (154,163,163), (179,186,184), (205,211,206)],
    'chitin': [(25,17,34), (38,25,48), (53,33,64), (70,43,82), (91,54,102), (118,68,127)],
    'corruption': [(65,22,59), (94,27,77), (125,33,97), (158,42,116), (188,59,138)],
}


def local(point, unit):
    x,y,z = [point[i]-unit['origin'][i] for i in range(3)]
    a = math.radians(unit['pitch'])
    return x, math.cos(a)*y+math.sin(a)*z, -math.sin(a)*y+math.cos(a)*z


def inside(point, polygon):
    x,y = point; result = False; old = polygon[-1]
    for new in polygon:
        if (new[1] > y) != (old[1] > y) and x < (old[0]-new[0])*(y-new[1])/(old[1]-new[1])+new[0]:
            result = not result
        old = new
    return result


def paint(point, unit):
    raw = local(point, unit)
    # One common half-unit field per anatomical mass, not per UV face.
    x,y,z = [math.floor(v*2+1e-8)/2 for v in raw]
    lo,hi = unit['lower'],unit['upper']
    r = abs(x)/max(abs(lo[0]),abs(hi[0]))
    t = (z-(lo[2]+hi[2])/2)/((hi[2]-lo[2])/2)
    ny = (raw[1]-lo[1])/(hi[1]-lo[1])
    boundary = .47 + (.055 if -.2 < t < .35 else 0) - .055*(1-min(1,r))
    if ny < boundary:
        index, category = (1, 'quiet_ventral_chitin') if ny < .20 else (2, 'chitin_field')
        if .25 < ny < .39 and -.65 < t < .65:
            index, category = 3, 'chitin_medium_plate'
        if .68 < abs(t) < .83 and ny > .19:
            index, category = 0, 'anatomical_end_band'
        # Original bounded corrupt plates directly below shell edge; no noise or copied pixels.
        if r > .55 and inside((t,ny), ((-.92,.31),(-.64,.43),(-.20,.40),(.03,.25),(-.35,.23))):
            return PALETTES['corruption'][2 if t < -.45 else 1], 'bounded_corruption'
        if r > .6 and inside((t,ny), ((.30,.36),(.61,.44),(.89,.37),(.74,.24),(.43,.26))):
            return PALETTES['corruption'][1 if ny < .34 else 3], 'bounded_corruption'
        return PALETTES['chitin'][index], category
    index,category = 3,'armor_plate'
    # Three authored regional clusters in (transverse, longitudinal) space.
    if inside((r,t), ((0,-.95),(.30,-.84),(.47,-.57),(.29,-.28),(0,-.21))):
        index,category = 4,'armor_dorsal_cluster'
    if inside((r,t), ((.30,-.5),(.72,-.7),(.98,-.32),(.90,.10),(.54,.19),(.31,-.10))):
        index,category = 2,'armor_side_cluster'
    if inside((r,t), ((.09,.15),(.43,.07),(.75,.30),(.81,.64),(.44,.76),(.12,.53))):
        index,category = 4,'armor_rear_cluster'
    # Transverse angled plate contour, not repeated rectangular face borders.
    half_depth = (hi[2]-lo[2])/2
    seam = (t-(.22-.35*min(1,r)))*half_depth
    if r < .96 and -.20 <= seam <= .06:
        index,category = 1,'armor_transverse_seam'
    elif r < .96 and .06 < seam <= .34:
        index,category = 5,'armor_seam_counteredge'
    if ny-boundary < .045:
        index,category = 1,'armor_lower_joint_edge'
    elif ny-boundary < .09:
        index,category = 4,'armor_lower_counteredge'
    if .14 < r < .30 and -.70 < t < -.47:
        index,category = 6,'limited_wear_cluster'
    return PALETTES['armor'][index],category


def main():
    target = OUT/'surface'
    assert not target.exists(), 'Preserve earlier paint experiments'
    api_path = SKILL/'scripts/paint_semantic_atlas.py'
    spec = importlib.util.spec_from_file_location('owned_atlas_api', api_path)
    api = importlib.util.module_from_spec(spec); spec.loader.exec_module(api)
    source = json.loads((OUT/'model/source.bbmodel').read_text(encoding='utf8'))
    assert sha(OUT/'model/source.bbmodel') == 'e0426d8a057c6644faf10565cb1608f2a2dcd085bf061001305e2151222852da'
    image,_ = source_image(source)
    by_id = {c['uuid']: c for c in source['elements']}
    assert all(by_id[uid]['rig_bone'] == owner and by_id[uid]['material_role'] == 'armor' for uid,owner in TARGETS.items())
    units = copy.deepcopy(FRAMES)
    for name,unit in units.items():
        pieces = [by_id[uid] for uid,owner in TARGETS.items() if owner == name]
        points = [local(api.author_point(c,list(p)),unit) for c in pieces for p in itertools.product(*zip(c['from'],c['to']))]
        unit['lower'] = [min(p[i] for p in points) for i in range(3)]
        unit['upper'] = [max(p[i] for p in points) for i in range(3)]
    blocks, records, counts = [], [], Counter()
    for ci,cube in enumerate(source['elements']):
        for face,fdata in cube['faces'].items():
            x0,y0,x1,y1 = map(int,fdata['uv']); w,h = x1-x0,y1-y0
            block = image.crop((x0-2,y0-2,x1+2,y1+2))
            categories = Counter()
            if cube['uuid'] in TARGETS:
                unit = units[TARGETS[cube['uuid']]]
                for py in range(h):
                    for px in range(w):
                        p = api.author_point(cube,api.face_local(cube,face,(px+.5)/w,(py+.5)/h))
                        rgb,category = paint(p,unit)
                        block.putpixel((px+2,py+2),(*rgb,255)); categories[category]+=1; counts[category]+=1
                for py in range(h+4):
                    for px in range(w+4):
                        if px<2 or py<2 or px>=w+2 or py>=h+2:
                            block.putpixel((px,py),block.getpixel((max(2,min(w+1,px)),max(2,min(h+1,py)))))
            bid = len(blocks); blocks.append({'id':bid,'size':block.size,'image':block})
            records.append({'cube_index':ci,'uuid':cube['uuid'],'face':face,'old_uv':fdata['uv'],
                            'block_id':bid,'repainted':cube['uuid'] in TARGETS,'category_texels':dict(categories)})
    placements = pack(blocks,(256,256),'area')
    assert placements is not None
    unique_atlas = Image.new('RGBA',(256,256),(0,0,0,0)); document = copy.deepcopy(source)
    for record in records:
        block = blocks[record['block_id']]; x,y,w,h = placements[block['id']]
        unique_atlas.paste(block['image'],(x,y)); uv=[x+2,y+2,x+w-2,y+h-2]
        document['elements'][record['cube_index']]['faces'][record['face']]['uv'] = uv
    document['textures'][0].update(source='data:image/png;base64,'+base64.b64encode(png(unique_atlas)).decode(),name='owned-body-paint-unique.png')
    result,atlas,packing = compact(document)
    assert packing['output_atlas_size'] == [256,128], 'Do not silently expand atlas'
    finalrows={(r['cube_uuid'],r['face']):r for r in packing['faces']}
    protected=0; changed=0
    for record in records:
        row=finalrows[record['uuid'],record['face']]
        old=image.crop(tuple(record['old_uv'])); new=atlas.crop(tuple(row['new_uv']))
        record['new_uv']=row['new_uv']; record['pixels_changed']=sum(a!=b for a,b in zip(old.tobytes(),new.tobytes()))
        if not record['repainted']:
            assert old.size==new.size and old.tobytes()==new.tobytes(), 'Unselected material changed'
            protected+=1
        elif old.tobytes()!=new.tobytes():
            changed+=1
    # Exact full source reconstruction after approved texture/UV fields only.
    reconstructed=copy.deepcopy(result); reconstructed['resolution']=source['resolution']; reconstructed['textures']=source['textures']
    for old,new in zip(source['elements'],reconstructed['elements']): new['faces']=old['faces']
    assert reconstructed==source and protected==402 and changed>0
    target.mkdir()
    for name,raw in [('silverfish-body-paint.png',png(atlas))]:
        with (target/name).open('xb') as stream: stream.write(raw)
    save(target/'silverfish-body-paint.bbmodel',result)
    save(target/'paint-report.json',{'schema':'silverfish.two-whole-masses.original-surface.v1','script_sha256':sha(__file__),
         'source_bbmodel_sha256':sha(OUT/'model/source.bbmodel'),'atlas_api_sha256':sha(api_path),
         'output_bbmodel_sha256':sha(target/'silverfish-body-paint.bbmodel'),'texture_sha256':sha(target/'silverfish-body-paint.png'),
         'selected_whole_parts':TARGETS,'anatomical_frames':units,'original_palettes':PALETTES,'category_texels':dict(counts),'faces':records,
         'unchanged_other_faces':protected,'changed_selected_faces':changed,'geometry_bones_clips_metadata_exact':True,
         'all_29_crystal_parts_and_pixels_exact':True,'head_eyes_and_all_limb_pixels_exact':True,'packing':packing,
         'foreign_pixels_used':False,'field_grid_units':.5,'form_and_material_approved':False,
         'limitations':['Author-selected regional boundary, not recovered reference depth','Actual mapped visibility/seams pending','Inherited form and motion defects untouched']})
    print(json.dumps({'selected_parts':len(TARGETS),'changed_selected_faces':changed,'protected_faces':protected,'atlas':packing['output_atlas_size'],
                      'categories':dict(counts),'all_crystals_eyes_limbs_exact':True}))


if __name__=='__main__': main()
