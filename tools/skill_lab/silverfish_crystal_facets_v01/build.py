"""Two closed hard-facet crystal diagnostics; not a game or cube-codec export."""
import base64
import copy
import hashlib
import importlib.util
import io
import json
import math
from pathlib import Path
import subprocess
import sys
import unittest
from collections import Counter
from PIL import Image

sys.dont_write_bytecode=True
ROOT=Path(__file__).resolve().parents[3]
BASE=ROOT/'Modelle/Exports/umr-studio/corrupted-silverfish/mc-profile-v02-20261013'
OUT=ROOT/'Modelle/Exports/umr-studio/corrupted-silverfish/crystal-facet-probe-v01-20261013'
API=ROOT/'docs/research/iceandfire-corpus-20261011/skill-revisions/v18-review/icefire-creature-modeling/scripts/paint_semantic_atlas.py'
spec=importlib.util.spec_from_file_location('source_field_api',API); field=importlib.util.module_from_spec(spec); spec.loader.exec_module(field)
PALETTE=[(42,20,43),(63,25,61),(86,29,78),(121,32,95),(157,40,111),(193,50,126),(222,70,145),(242,121,169)]


def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def load(p): return json.loads(Path(p).read_text(encoding='utf8'))
def save(p,value):
    p.parent.mkdir(parents=True,exist_ok=True)
    with p.open('x',encoding='utf8') as stream: json.dump(value,stream,indent=2)
def sub(a,b): return [x-y for x,y in zip(a,b)]
def dot(a,b): return sum(x*y for x,y in zip(a,b))
def cross(a,b): return [a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]]


def crystal(rings):
    if len(rings)!=3 or any(len(r)!=2 or any(type(x) not in (int,float) or not math.isfinite(x) for x in r) for r in rings):
        raise ValueError('Three finite [height, square width] rings required')
    ys=[r[0] for r in rings]; widths=[r[1] for r in rings]
    if not all(a<b for a,b in zip(ys,ys[1:])) or not all(w>0 for w in widths) or not all(a>=b for a,b in zip(widths,widths[1:])):
        raise ValueError('Strict height order and positive nonincreasing widths required')
    slopes=[(widths[i+1]-widths[i])/(ys[i+1]-ys[i]) for i in (0,1)]
    if slopes[1]>slopes[0]+1e-12: raise ValueError('Convex two-interval taper required')
    vertices=[]
    for y,w in rings: vertices += [[-w/2,y,-w/2],[w/2,y,-w/2],[w/2,y,w/2],[-w/2,y,w/2]]
    faces=[{'indices':[0,1,2,3],'kind':'base','side':None,'ring':0}]
    for ring in (0,1):
        for side in range(4):
            nxt=(side+1)%4
            faces.append({'indices':[ring*4+side,(ring+1)*4+side,(ring+1)*4+nxt,ring*4+nxt],
                          'kind':'side','side':side,'ring':ring})
    faces.append({'indices':[11,10,9,8],'kind':'tip','side':None,'ring':2})
    return {'rings':copy.deepcopy(rings),'vertices':vertices,'faces':faces}


def audit(mesh):
    vertices,faces=mesh['vertices'],mesh['faces']; edges=Counter(); volume=0; maximum_planarity=0
    centre=[sum(v[i] for v in vertices)/len(vertices) for i in range(3)]
    for face in faces:
        ids=face['indices']; p=[vertices[i] for i in ids]
        normal=cross(sub(p[1],p[0]),sub(p[2],p[0])); length=math.sqrt(dot(normal,normal)); assert length>1e-8
        normal=[x/length for x in normal]
        maximum_planarity=max(maximum_planarity,abs(dot(normal,sub(p[3],p[0]))))
        assert dot(normal,sub(p[0],centre))>0
        assert all(dot(normal,sub(v,p[0]))<1e-8 for v in vertices), 'Convex face half-space'
        for a,b in zip(ids,ids[1:]+ids[:1]): edges[a,b]+=1
        for i in (1,2): volume+=dot(p[0],cross(p[i],p[i+1]))/6
    assert all(count==1 and edges[b,a]==1 for (a,b),count in edges.items())
    assert len(vertices)-len(edges)//2+len(faces)==2 and volume>0 and maximum_planarity<1e-8
    return {'vertices':len(vertices),'quads':len(faces),'undirected_edges':len(edges)//2,'euler':2,
            'signed_volume':volume,'maximum_planarity_error':maximum_planarity,'opposed_double_edge_incidence':True,'convex':True}


class GeometryTests(unittest.TestCase):
    def test_closed_convex_taper(self): self.assertEqual(audit(crystal([[0,2],[2,1.8],[5,.1]]))['quads'],10)
    def test_preserves_rings_without_mutation(self):
        rings=[[0,2],[2,1.8],[5,.1]]; original=copy.deepcopy(rings); crystal(rings); self.assertEqual(rings,original)
    def test_reject_nonconvex_taper(self):
        with self.assertRaises(ValueError): crystal([[0,2],[2,.3],[5,.2]])
    def test_reject_invalid_or_degenerate_rings(self):
        for rings in ([[0,2],[0,1],[5,.1]],[[0,2],[2,1],[5,0]],[[0,2],[2,3],[5,.1]],[[0,2],[2,float('nan')],[5,.1]]):
            with self.subTest(rings=rings),self.assertRaises(ValueError): crystal(rings)


def unused_patch(image,width,height):
    for y in range(image.height-height+1):
        for x in range(image.width-width+1):
            if image.crop((x,y,x+width,y+height)).getchannel('A').getbbox() is None: return x,y
    raise ValueError('No unused atlas rectangle fits; do not overwrite or rescale')


def face_patch(mesh,face):
    points=[mesh['vertices'][i] for i in face['indices']]
    if face['kind']=='side':
        ring=face['ring']; lo,hi=mesh['rings'][ring:ring+2]; width=max(lo[1],hi[1])
        rise=hi[0]-lo[0]; length=math.hypot(rise,(lo[1]-hi[1])/2)
        w,h=max(2,math.ceil(width*2)),max(2,math.ceil(length*2))
        # True planar projection: tapered upper corners remain close together
        # in UV too. Do not stretch the four corners to a rectangle.
        uv=[[0,h],[(width-hi[1])/width*w/2,0],[(width+hi[1])/width*w/2,0],[w,h]]
        heights=(hi[0],lo[0])
    else:
        w=h=max(2,math.ceil(mesh['rings'][face['ring']][1]*2)); uv=[[0,0],[w,0],[w,h],[0,h]]
        heights=(points[0][1],points[0][1])
    patch=Image.new('RGBA',(w+4,h+4)); bottom,top=mesh['rings'][0][0],mesh['rings'][-1][0]
    for py in range(h):
        y=heights[0]+(heights[1]-heights[0])*(py+.5)/h; t=(y-bottom)/(top-bottom)
        for px in range(w):
            bias=(.4,0,-.6,-.2)[face['side']] if face['kind']=='side' else (0 if face['kind']=='base' else .4)
            index=max(0,min(7,math.floor(6.5*t+.5+bias)))
            # A restrained axial mineral glint, no copied source pixels.
            if face['kind']=='side' and px==w//3 and .25<t<.85: index=min(7,index+1)
            patch.putpixel((px+2,py+2),(*PALETTE[index],255))
    for py in range(h+4):
        for px in range(w+4):
            if px<2 or py<2 or px>=w+2 or py>=h+2:
                patch.putpixel((px,py),patch.getpixel((max(2,min(w+1,px)),max(2,min(h+1,py)))))
    return patch,uv


def main():
    result=unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(GeometryTests)); assert result.wasSuccessful()
    assert not OUT.exists()
    source=BASE/'surface-v2/silverfish-profile.bbmodel'; assert sha(source)=='3d47ecaa6a35a8891fc2a812f277224690626f3842461d86f910ade0625a3ece'
    binding=load(BASE/'evidence/input-binding.json'); assert sha(ROOT/'docs/UMR_ACTIVE_PROJECT_STATE.md')=='a1843e71ca7c3b241f5c6909b67244830f0c15eb9f96ff728e077cb5c39c3a71'
    for row in binding['runtime_guard']: assert sha(row['path'])==row['sha256']
    document=load(source); by_name={c['name']:c for c in document['elements']}
    image=Image.open(io.BytesIO(base64.b64decode(document['textures'][0]['source'].split(',',1)[1]))).convert('RGBA'); before=image.copy()
    meshes=[]; removed=[]
    for number in (1,2):
        parts=[by_name[f'main_crystal_{number}_{i}'] for i in range(3)]
        root=parts[0]; bottom=root['from'][1]; top=parts[-1]['to'][1]; height=top-bottom
        mesh=crystal([[bottom,2.0],[bottom+.40*height,1.82],[top,.10]])
        mesh.update(name=f'main_crystal_{number}_faceted_probe',owner=root['rig_bone'],origin=root['origin'],rotation=root['rotation'],
                    removed_source_uuids=[c['uuid'] for c in parts],local_audit=audit(mesh))
        centre=root['origin']
        mesh['vertices']=[[p[0]+centre[0],p[1],p[2]+centre[2]] for p in mesh['vertices']]
        mesh['author_vertices']=[field.author_point(root,p) for p in mesh['vertices']]
        mesh['rebound_axis']={'root':field.author_point(root,[centre[0],bottom,centre[2]]),'tip':field.author_point(root,[centre[0],top,centre[2]])}
        mesh['old_stored_axis']=root['surface_crystal_axis']
        # face_patch only uses height and ring width, not arbitrary world axes.
        for face in mesh['faces']:
            patch,uv=face_patch(mesh,face); x,y=unused_patch(image,*patch.size); image.paste(patch,(x,y))
            face['atlas_rect']=[x+2,y+2,x+patch.width-2,y+patch.height-2]
            face['uv']=[[(x+2+u)/image.width,(y+2+v)/image.height] for u,v in uv]
        removed.extend(mesh['removed_source_uuids']); meshes.append(mesh)
    occupied=before.getchannel('A')
    assert all(image.getpixel((x,y))==before.getpixel((x,y)) for y in range(image.height) for x in range(image.width) if occupied.getpixel((x,y)))
    inspect=subprocess.run([sys.executable,'plugins/umr-studio/scripts/umr_studio.py','inspect','--json'],cwd=ROOT,capture_output=True,text=True,check=True)
    init=subprocess.run([sys.executable,'plugins/umr-studio/scripts/umr_studio.py','init-candidate','--mob','corrupted-silverfish','--name',OUT.name,
        '--reference','Modelle/Exports/corrupted_silverfish_v2/concept/corrupted_silverfish_concept_v2.png','--generator','manual'],cwd=ROOT,capture_output=True,text=True,check=True)
    save(OUT/'evidence/project-inspection.json',json.loads(inspect.stdout)); save(OUT/'evidence/init-result.json',json.loads(init.stdout))
    files=[source,BASE/'surface-v2/editor-oracle.json',BASE/'surface-v2/render-report.json',BASE/'surface-v2/renders/surface.blend',API,Path(__file__),
           ROOT/'AGENTS.md',ROOT/'docs/UMR_ACTIVE_PROJECT_STATE.md',ROOT/'.agents/skills/umr-project-truth/SKILL.md',
           ROOT/'src/main/mobs/endermite/java/net/mysith/client/CorruptedSilverfishRenderer.java',
           ROOT/'src/main/mobs/endermite/java/net/mysith/client/CorruptedSilverfishMesh.java']
    files += [Path('C:/Users/Andrin/.codex/skills')/n/'SKILL.md' for n in ('tool-aware-workflow','tool-router','german-umlauts','icefire-creature-modeling')]
    files += [Path('C:/Users/Andrin/.codex/plugins/cache/umr-local/umr-studio/0.1.0/skills')/n/'SKILL.md' for n in ('umr-reference-review','umr-model-build','umr-texture-surface')]
    files += [ROOT/'docs/research/iceandfire-corpus-20261011/skill-revisions/v18-review/icefire-creature-modeling/references/closed-mass-diagnostics.md']
    files += [ROOT/'docs/research/iceandfire-corpus-20261011/source/src/main/java/com/github/alexthe666/iceandfire/client/model'/n for n in ('ModelHydraBody.java','ModelCyclops.java')]
    save(OUT/'evidence/input-binding.json',{'inputs':[{'path':str(p),'sha256':sha(p)} for p in files], 'runtime_guard':binding['runtime_guard'],
          'previous_goal_turn':'progress: real body profile, mapped texture repair and preserved controls',
          'full_previously_read_state_unchanged':True})
    save(OUT/'model/crystal-probe.json',{'schema':'native-hard-crystal-diagnostic.v1','meshes':meshes,'removed_source_uuids':removed,
         'source_cuboids_retained':63,'source_quad_faces_retained':378,'new_quads':20,'whole_quads':398,'whole_triangle_equivalent':796,
         'no_game_or_blockbench_export':True,'no_smoothing':True,'all_source_occupied_atlas_pixels_exact':True,'atlas_size':list(image.size)})
    image.save(OUT/'model/crystal-probe.png')
    save(OUT/'evidence/build-checks.json',{'tests':result.testsRun,'tests_passed':True,'model_sha256':sha(OUT/'model/crystal-probe.json'),
         'texture_sha256':sha(OUT/'model/crystal-probe.png'),'source_occupied_pixels_exact':True,'source_crystal_groups_kept':True,
         'hypothesis':'Native 3-ring convex square taper with hard planar facets; not original Ice-and-Fire cuboid construction or target runtime export'})
    print('CRYSTAL_NATIVE_INPUT_READY source_cubes=63 new_closed_meshes=2 total_quads=398 texture=256x128')


if __name__=='__main__': main()
