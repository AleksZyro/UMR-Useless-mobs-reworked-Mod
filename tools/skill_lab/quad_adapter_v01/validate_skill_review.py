"""Narrow packaged API/preservation checks, not the official skill validator."""
import ast
import base64
from datetime import datetime, timezone
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import sys

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / 'docs/research/iceandfire-corpus-20261011/skill-revisions/v15-review'
TARGET = OUT / 'icefire-creature-modeling'


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def main():
    freeze = json.loads((OUT / 'before-skill-review-edit-v01.json').read_text(encoding='utf8'))
    for row in freeze['inputs']:
        raw = base64.b64decode(row['raw_base64'])
        assert hashlib.sha256(raw).hexdigest() == row['sha256']
        assert sha(row['path']) == row['sha256'], 'Pre-edit input changed: ' + row['path']
    for name, expected in freeze['runtime_sha256'].items():
        assert sha(name) == expected
    old = freeze['original_bundle_sha256']
    expected_files = set(old) | {'references/forward-test-evidence.md',
        'references/indexed-quad-transfer.md', 'scripts/indexed_quad.py'}
    files = {p.relative_to(TARGET).as_posix() for p in TARGET.rglob('*') if p.is_file()}
    assert files == expected_files
    unchanged = set(old) - {'SKILL.md', 'references/corpus-patterns.md'}
    for relative in unchanged:
        assert sha(TARGET / relative) == old[relative]
    original_corpus = next(base64.b64decode(row['raw_base64']).decode('utf8') for row in freeze['inputs']
        if row['path'].replace('\\', '/').endswith('/skills/icefire-creature-modeling/references/corpus-patterns.md'))
    history = original_corpus.replace('\r\n', '\n').split('## Forward-test record\n', 1)[1]
    assert (TARGET / 'references/forward-test-evidence.md').read_text(encoding='utf8') == '# Historical forward-test evidence\n\n' + history
    links = []
    for path in TARGET.rglob('*.md'):
        for match in re.finditer(r'\[[^\]]+\]\(([^)]+)\)', path.read_text(encoding='utf8')):
            destination = match.group(1)
            if '://' in destination or destination.startswith('#'):
                continue
            assert (path.parent / destination).is_file(), 'Broken packaged reference: ' + destination
            links.append({'from': path.relative_to(TARGET).as_posix(), 'to': destination})
    for path in TARGET.glob('scripts/*.py'):
        ast.parse(path.read_text(encoding='utf8'))
    adapter = TARGET / 'scripts/indexed_quad.py'
    assert sha(adapter) == '1051ea81d754eb510b443650249b4837f20b3200a7798b5e326760ae1edbf463'
    spec = importlib.util.spec_from_file_location('staged_indexed_quad', adapter)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    raw_input = ROOT / 'docs/research/iceandfire-corpus-20261011/quad-adapter-study-v01-20261013/forward-v26-raw-buffers-v01/actual-raw-face-v01.json'
    data = json.loads(raw_input.read_text(encoding='utf8'))
    rows = [[x / 16, -z / 16, y / 16, u, v] for x, y, z, u, v in data['raw_xyzuv_rows']]
    original = json.loads(json.dumps(rows))
    indices = data['local_triangle_indices']
    result = module.indexed_quad(rows, indices, reverse=False)
    assert rows == original
    assert [[result['xyzuv'][i] for i in tri] for tri in result['triangles']] == [
        [rows[i] for i in indices[:3]], [rows[i] for i in indices[3:]]]
    boundary_edges = {}
    for tri in (indices[:3], indices[3:]):
        for a, b in zip(tri, tri[1:] + tri[:1]):
            key = tuple(sorted((a, b)))
            boundary_edges[key] = boundary_edges.get(key, 0) + 1
    actual_boundary = {tuple(sorted((a, b))) for a, b in zip(result['order'], result['order'][1:] + result['order'][:1])}
    assert actual_boundary == {key for key, count in boundary_edges.items() if count == 1}
    report = {'at': datetime.now(timezone.utc).isoformat(),
        'status': 'PASS_NARROW_REVIEW_PACKAGE_AND_PACKAGED_API_ONLY',
        'scope': 'One staged packaged helper on an already independently captured real face; no independent v15 creature generation',
        'files_sha256': {name: sha(TARGET / name) for name in sorted(files)},
        'existing_bundle_files_unchanged': sorted(unchanged),
        'historical_forward_test_text_preserved': True, 'packaged_links_checked': links,
        'packaged_adapter_actual_input_sha256': sha(raw_input), 'packaged_adapter_result': result,
        'input_rows_unchanged': True, 'original_triangle_attributes_and_boundary_preserved': True,
        'all_24_original_skill_files_unchanged': True, 'runtime_unchanged': True,
        'official_validator': 'separate command required; this is not official validation',
        'installed': False, 'quality_approved': False, 'model_weights_trained': False,
        'independent_v15_creature_generation': False, 'editor_client_fps_verified': False}
    with (OUT / 'root-review-package-validation-v01.json').open('x', encoding='utf8') as stream:
        json.dump(report, stream, ensure_ascii=False, indent=2)
    print('STAGED_REVIEW_PACKAGE_API_PASS files=11 originals=24_unchanged style_quality=unverified installed=false')


if __name__ == '__main__':
    main()
