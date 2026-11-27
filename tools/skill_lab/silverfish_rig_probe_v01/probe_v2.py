"""V02: source-bound ownership of retained old_S1 controls; same native evaluator."""
from pathlib import Path
import sys
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import probe as v1

v1.OUTPUT = v1.TARGET/'m2'
V1_SHA = 'a8a2e41bb8b245fb5d77da987670b7f22d05d82370dc942eabcafe94fdc3b991'
FIXTURE_SHA = '3205fd7709b38de4125caa1f5f03fbf238fe548f41a513fd3693ded1c8be529e'


def ownership_for(document, rows, records):
    ownership = {prefix+p['uuid']: p['rig_bone'] for p in document['elements'] for prefix in ('context_', 'old_')}
    ownership.update(s1_closed_profile_proof='segment_1', s2_closed_profile_proof='segment_2')
    ownership.update({row['new_mesh']: row['name'] for row in rows})
    assert set(records) <= set(ownership), sorted(set(records)-set(ownership))
    return {name: ownership[name] for name in records}


def main():
    before = v1.check()
    assert v1.prior.sha(v1.__file__)==V1_SHA
    fixture_path = v1.TARGET/'m/fixture.json'
    assert v1.prior.sha(fixture_path)==FIXTURE_SHA
    fixture = v1.prior.load(fixture_path)
    assert not v1.OUTPUT.exists()
    doc = v1.prior.load(v1.hip.DOCUMENT)
    bones, clips = v1.hip.groups(doc), v1.clip_source(doc)
    rows = v1.prior.load(v1.hip.TARGET/'source.json')['rows']
    new_bones = {n: dict(b) for n, b in bones.items()}
    for row in rows:
        new_bones[row['name']]['origin'] = row['hip']
    base_report = v1.prior.load(v1.hip.BASE/'report.json')
    hip_report = v1.prior.load(v1.hip.OUTPUT/'report.json')
    hip_native = v1.prior.load(v1.hip.OUTPUT/'native.json')['actual_mesh_readbacks']
    ownership = ownership_for(doc, rows, {**base_report['actual_mesh_readbacks'], **hip_native})
    cameras = {r['view']: r['fixed_camera'] for r in base_report['captures'] if r['label']=='new_s2'}
    v1.OUTPUT.mkdir(exist_ok=False)
    v1.save(v1.TARGET/'binding-v2.json', {'before': before, 'wrapper_sha256': v1.prior.sha(__file__),
        'native_evaluator_sha256': V1_SHA, 'reuse_actual_fixture_sha256': FIXTURE_SHA,
        'intent_sha256': v1.prior.sha(v1.TARGET/'INTENT.md'), 'ownership': ownership,
        'pins': {str(p): h for p, h in v1.PINS.items()}, 'same_source_clips': clips})
    import bpy
    assert bpy.app.version_string=='5.2.1 LTS' and bpy.app.build_hash.decode()=='9e2066aef7ef'
    old = v1.analyse('baseline', v1.hip.BASE/'whole-context.blend', bones, base_report['actual_mesh_readbacks'],
        [n for n, vis in base_report['saved_visibility_readback'].items() if not vis[0]], ownership, clips, cameras, rows, fixture)
    new = v1.analyse('hipfit', v1.hip.OUTPUT/'whole-context.blend', new_bones, hip_native,
        [n for n, vis in hip_report['saved_visibility'].items() if not vis[0]], ownership, clips, cameras, rows, fixture)
    differences = {}
    for clip in ('walk', 'hurt'):
        difference = []
        for a, b in zip(old['dense'][clip], new['dense'][clip]):
            assert a['seconds']==b['seconds']
            difference.append({'seconds': a['seconds'], 'feet': {name: {
                'old_minimum_y': a['feet'][name]['minimum_y'], 'new_minimum_y': b['feet'][name]['minimum_y'],
                'centre_delta_xyz': v1.prior.sub(b['feet'][name]['centre'], a['feet'][name]['centre'])} for name in a['feet']}})
        differences[clip] = difference
    after = v1.check()
    assert v1.prior.sha(v1.__file__)==V1_SHA and v1.prior.sha(fixture_path)==FIXTURE_SHA
    v1.save(v1.OUTPUT/'comparison.json', {'before': before, 'after': after,
        'wrapper_sha256': v1.prior.sha(__file__), 'native_evaluator_sha256': V1_SHA,
        'baseline_report_sha256': v1.prior.sha(v1.OUTPUT/'baseline-report.json'),
        'hipfit_report_sha256': v1.prior.sha(v1.OUTPUT/'hipfit-report.json'), 'differences': differences,
        'summary': {'baseline': old['summary'], 'hipfit': new['summary']},
        'source_curves_unchanged': True, 'runtime_unchanged': True,
        'scope': 'Actual native rigs and sampled source curves; inspect motion findings separately from process Exit0.'})
    print('NATIVE_RIG_V02_DONE; inspect measured support and original images')


if __name__=='__main__':
    main()
