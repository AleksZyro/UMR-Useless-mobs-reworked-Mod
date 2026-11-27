"""Exclusive mechanical v14 review clone; no installed/project skill mutation."""
import base64
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import sys

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[3]
RESEARCH = ROOT / 'docs/research/iceandfire-corpus-20261011'
OUT = RESEARCH / 'skill-revisions/v15-review'
TARGET = OUT / 'icefire-creature-modeling'


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def main():
    old_validation = json.loads((RESEARCH / 'skill-v14-validation-v01.json').read_text(encoding='utf8'))
    bundle = old_validation['bundle_sha256']
    roots = [Path(p) for p in old_validation['copies']]
    assert len(bundle) == 8 and len(roots) == 3
    assert not OUT.exists(), 'Never reuse a review package or pre-edit freeze'
    inputs = []
    for source_root in roots:
        for relative, expected in bundle.items():
            path = source_root / relative
            raw = path.read_bytes()
            assert digest(raw) == expected, 'An original v14 file differs: ' + str(path)
            inputs.append({'path': str(path), 'sha256': expected, 'raw_base64': base64.b64encode(raw).decode('ascii')})
    for path in [
        Path(__file__), ROOT / 'tools/skill_lab/quad_adapter_v01/indexed_quad.py',
        ROOT / 'tools/skill_lab/quad_adapter_v01/check_adapter.py',
        RESEARCH / 'quad-adapter-study-v01-20261013/root-actual-adapter-tests-v01.json',
        RESEARCH / 'quad-adapter-study-v01-20261013/forward-v26-raw-buffers-v01/forward-use-review-v01.md',
        RESEARCH / 'quad-adapter-study-v01-20261013/forward-v26-raw-buffers-v01/forward-use-result-v01.json',
        RESEARCH / 'quad-adapter-study-v01-20261013/forward-v26-raw-buffers-v01/label-sensitivity-result-v01.json',
        ROOT / 'docs/UMR_ACTIVE_PROJECT_STATE.md',
        ROOT / 'AGENTS.md',
        Path('C:/Users/Andrin/.codex/skills/.system/skill-creator/SKILL.md'),
    ]:
        raw = path.read_bytes()
        inputs.append({'path': str(path), 'sha256': digest(raw), 'raw_base64': base64.b64encode(raw).decode('ascii')})
    runtime = {}
    for relative in [
        'geo/corrupted_silverfish.geo.json', 'meshes/entity/corrupted_silverfish.mesh',
        'animations/corrupted_silverfish.animation.json', 'textures/entity/corrupted_silverfish.png',
    ]:
        path = ROOT / 'src/main/mobs/endermite/resources/assets/usless_mobs' / relative
        runtime[str(path)] = digest(path.read_bytes())
    OUT.mkdir()
    TARGET.mkdir()
    with (OUT / 'before-skill-review-edit-v01.json').open('x', encoding='utf8') as stream:
        json.dump({'at': datetime.now(timezone.utc).isoformat(),
            'scope': 'Exact original v14 copies and inspected inputs before v15 review edits; not before prior adapter authorship',
            'inputs': inputs, 'runtime_sha256': runtime, 'original_bundle_sha256': bundle,
            'installed_or_project_skill_changed': False, 'quality_approved': False}, stream, ensure_ascii=False, indent=2)
    for relative in bundle:
        destination = TARGET / relative
        destination.parent.mkdir(parents=True, exist_ok=True)
        with destination.open('xb') as stream:
            stream.write((roots[0] / relative).read_bytes())
    history_source = TARGET / 'references/corpus-patterns.md'
    text = history_source.read_text(encoding='utf8')
    marker = '## Forward-test record\n'
    assert text.count(marker) == 1
    # Keep the existing case history exactly, while routing it only when needed.
    before, history = text.split(marker, 1)
    with (TARGET / 'references/forward-test-evidence.md').open('x', encoding='utf8') as stream:
        stream.write('# Historical forward-test evidence\n\n' + history)
    for record in inputs:
        assert digest(Path(record['path']).read_bytes()) == record['sha256'], 'Input changed during mechanical clone'
    for name, expected in runtime.items():
        assert digest(Path(name).read_bytes()) == expected
    print('EXCLUSIVE_V14_REVIEW_CLONE_PASS original_files=24 unchanged=true installed_changed=false history_retained_exact=true')


if __name__ == '__main__':
    main()
