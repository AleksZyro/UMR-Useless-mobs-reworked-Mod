"""Real exported XYZUV regression plus explicit unsupported-input fixtures."""
from copy import deepcopy
import hashlib
import json
from pathlib import Path
import sys

sys.dont_write_bytecode = True
from indexed_quad import indexed_quad

ROOT=Path(__file__).resolve().parents[3]
STUDY=ROOT/'docs/research/iceandfire-corpus-20261011/quad-adapter-study-v01-20261013'
BIRD=ROOT/'Modelle/Exports/umr-studio/skill-eval-cavebird/independent-v01-20261012'


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def main():
    output=STUDY/'root-actual-adapter-tests-v01.json'
    if output.exists():
        raise FileExistsError('Preserve first actual test outcome')
    freeze=json.loads((STUDY/'before-adapter-authoring-v01.json').read_text(encoding='utf-8'))
    for rec in freeze['raw_inputs']:
        if sha(Path(rec['path'])) != rec['sha256']:
            raise ValueError('Frozen input changed: '+rec['path'])
    report_path=BIRD/'evidence/surface-v01-render-v01.json'
    proof_path=BIRD/'evidence/official-face-index-proof-v01.json'
    oracle=json.loads(report_path.read_text(encoding='utf-8'))['actual_official_editor_uv_oracle']
    proof=json.loads(proof_path.read_text(encoding='utf-8'))
    real_faces=[]
    for element in oracle['elements']:
        for face_index,(name,rows) in enumerate(element['faces'].items()):
            idx=proof['faces'][face_index]['triangles']
            for reverse in (False,True):
                source=deepcopy(rows)
                if reverse:
                    source=[[r[0]/16,r[2]/16,r[1]/16,*r[3:]] for r in rows]
                before=deepcopy(source)
                result=indexed_quad(source,idx,reverse=reverse)
                expected=proof['faces'][face_index]['official_outward_perimeter']
                if reverse:
                    expected=[expected[0]]+list(reversed(expected[1:]))
                assert result['order']==expected
                assert result['xyzuv']==[source[i] for i in expected]
                assert source==before
                for n,tri in enumerate(result['triangles']):
                    original=idx[n*3:n*3+3]
                    if reverse:
                        original=[original[0],original[2],original[1]]
                    assert [result['xyzuv'][i] for i in tri]==[source[i] for i in original]
                real_faces.append(dict(uuid=element['uuid'],face=name,reverse=reverse,
                    order=result['order'],original_triangles_preserved=True,
                    xyzuv_kept_paired=True,input_not_mutated=True))
    base=deepcopy(oracle['elements'][0]['faces']['east'])
    idx=proof['faces'][0]['triangles']
    rejected=[]
    def reject(name,rows=base,indices=idx,**kwargs):
        try:
            indexed_quad(rows,indices,**kwargs)
        except ValueError as error:
            rejected.append(dict(name=name,error=str(error)))
        else:
            raise AssertionError('Unsupported fixture accepted: '+name)
    reject('crossed-old-array-order',indices=[0,1,2,0,2,3])
    reject('inconsistent-shared-edge-winding',indices=[0,2,1,2,1,3])
    reject('duplicate-triangle',indices=[0,2,1,1,0,2])
    reject('repeated-triangle-corner',indices=[0,0,1,2,3,1])
    reject('missing-index',indices=idx[:5])
    reject('out-of-range-index',indices=[0,4,1,2,3,1])
    reject('boolean-index',indices=[False,2,1,2,3,1])
    reject('missing-corner',rows=base[:3])
    reject('missing-uv',rows=[r[:3] for r in base])
    for value,label in ((float('nan'),'nan'),(float('inf'),'infinity'),(True,'bool'),('3.2','numeric-string')):
        bad=deepcopy(base);bad[0][0]=value
        reject('invalid-coordinate-'+label,rows=bad)
    reject('collapsed-face',rows=[[0,0,0,0,0] for _ in range(4)])
    bad=deepcopy(base);bad[3][0]+=0.25
    reject('nonplanar',rows=bad)
    bad=deepcopy(base);bad[3][1]+=0.25
    reject('planar-non-affine-geometry',rows=bad)
    bad=deepcopy(base);bad[3][3]+=0.25
    reject('non-affine-uv',rows=bad)
    bad=deepcopy(base);bad[0][0]=1e308;bad[1][0]=-1e308
    reject('finite-input-arithmetic-overflow',rows=bad)
    reject('implicit-numeric-reverse',reverse=1)
    for value,label in ((0,'zero'),(float('nan'),'nan'),(float('inf'),'infinity'),(True,'boolean')):
        reject('invalid-epsilon-'+label,epsilon=value)
    for rec in freeze['raw_inputs']:
        assert sha(Path(rec['path']))==rec['sha256']
    result=dict(scope='Actual exported cuboid-face XYZUV and unsupported fixtures only; no new render/runtime/style pass',
        source_oracle_sha256=sha(report_path),index_proof_sha256=sha(proof_path),
        adapter_sha256=sha(Path(__file__).parent/'indexed_quad.py'),
        checker_sha256=sha(Path(__file__)),actual_face_conversions=len(real_faces),
        distinct_actual_faces=len(real_faces)//2,rejected_fixtures=rejected,
        face_results=real_faces,frozen_inputs_unchanged=True,
        independent_real_use=False,skill_changed=False,runtime_written=False)
    with output.open('x',encoding='utf-8') as stream:
        json.dump(result,stream,ensure_ascii=False,indent=2);stream.write('\n')
    print(json.dumps(dict(status='ROOT_ACTUAL_QUAD_ADAPTER_TEST_PASS',
        faces=result['distinct_actual_faces'],conversions=len(real_faces),
        rejected=len(rejected),report_sha256=sha(output))))


if __name__=='__main__':
    main()
