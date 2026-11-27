"""Mechanical read-time binding before geometry/backend-helper authorship.

No Blender/Node/JVM, model generation or changes outside this new proof folder.
"""
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parents[3]
TARGET = ROOT / 'Modelle/Exports/umr-studio/corrupted-silverfish/body-proof-v01-20261013'
EVIDENCE = TARGET / 'e'
V26 = ROOT / 'Modelle/Exports/umr-studio/corrupted-silverfish/icefire-v26-body-profile-20261013'
EXPECTED_STATE = 'd1adf2bdf3b222bee46a9438cd0e96d354a8faaa9191d5b57d72bf8856595528'


def read(path):
    path = Path(path).absolute()
    return Path('\\\\?\\' + str(path)).read_bytes() if os.name == 'nt' else path.read_bytes()


def record(path):
    data = read(path)
    return {'path': str(Path(path).absolute()), 'bytes': len(data),
            'sha256': hashlib.sha256(data).hexdigest()}


def save(path, value):
    path = Path(path).absolute()
    assert path.resolve() == path and path.is_relative_to(TARGET)
    assert len(str(path)) < 260
    with path.open('x', encoding='utf8') as stream:
        json.dump(value, stream, ensure_ascii=False, indent=2)


def main():
    assert not TARGET.exists(), 'Existing proof must not be reused'
    assert not (Path(__file__).parent / 'geometry.py').exists(), 'Freeze must precede geometry authoring'
    assert not (Path(__file__).parent / 'render_export.py').exists(), 'Freeze must precede backend authoring'
    assert ROOT.resolve() == ROOT and TARGET.resolve() == TARGET
    state = read(ROOT / 'docs/UMR_ACTIVE_PROJECT_STATE.md')
    assert hashlib.sha256(state).hexdigest() == EXPECTED_STATE
    assert state == read(V26 / 'evidence/n4/actual-state-before.raw.bin')
    paths = [
        ROOT / 'AGENTS.md', ROOT / '.agents/skills/umr-project-truth/SKILL.md',
        Path('C:/Users/Andrin/.codex/skills/tool-aware-workflow/SKILL.md'),
        Path('C:/Users/Andrin/.codex/skills/tool-router/SKILL.md'),
        Path('C:/Users/Andrin/.codex/skills/german-umlauts/SKILL.md'),
        Path('C:/Users/Andrin/.codex/skills/icefire-creature-modeling/SKILL.md'),
        Path('C:/Users/Andrin/.codex/skills/icefire-creature-modeling/references/corpus-patterns.md'),
        Path('C:/Users/Andrin/.codex/skills/source-driven-development/SKILL.md'),
        Path('C:/Users/Andrin/.codex/plugins/cache/umr-local/umr-studio/0.1.0/skills/umr-reference-review/SKILL.md'),
        Path('C:/Users/Andrin/.codex/plugins/cache/umr-local/umr-studio/0.1.0/skills/umr-model-build/SKILL.md'),
    ]
    EVIDENCE.mkdir(parents=True, exist_ok=False)
    inputs = []
    for index, path in enumerate(paths, 1):
        snapshot = EVIDENCE / ('read-%02d.raw.bin' % index)
        with snapshot.open('xb') as stream:
            stream.write(read(path))
        inputs.append({**record(path), 'snapshot': str(snapshot)})
    prefix = state[:state.index('## Ozelot: v296'.encode('utf8'))]
    prefix_path = EVIDENCE / 'state-v297.raw.bin'
    with prefix_path.open('xb') as stream:
        stream.write(prefix)
    inspect = subprocess.run(['python', 'plugins/umr-studio/scripts/umr_studio.py', 'inspect', '--json'],
                             cwd=ROOT, capture_output=True, text=True, timeout=60)
    assert inspect.returncode == 0
    inspect_data = json.loads(inspect.stdout)
    save(EVIDENCE / 'inspect-extract.json', {key: inspect_data[key] for key in
         ('schema', 'project_root', 'mod', 'runtime', 'truth', 'toolchain', 'promotion')})
    base_path = V26 / 'evidence/neutral-source-v02/readtime-freeze.json'
    base = json.loads(read(base_path))
    # Verify/reference the existing exact raw inputs; do not recopy large images/sources.
    base_pairs = []
    for item in base['files']:
        assert record(item['path'])['sha256'] == item['sha256']
        snapshot = base_path.parent / item['snapshot']
        assert record(snapshot)['sha256'] == item['sha256']
        base_pairs.append({'original': record(item['path']), 'existing_raw': record(snapshot)})
    source = json.loads(read(V26 / 'model/source-v02/silverfish-study.bbmodel'))
    assert record(V26 / 'model/source-v02/silverfish-study.bbmodel')['sha256'] == \
        'e0426d8a057c6644faf10565cb1608f2a2dcd085bf061001305e2151222852da'
    def owners(nodes, parent=None):
        for node in nodes:
            if isinstance(node, dict):
                yield node, parent
                yield from owners(node.get('children', []), node)
    owner, parent = next((node, parent) for node, parent in owners(source['outliner'])
                         if node['name'] == 'segment_1')
    direct_ids = [child for child in owner['children'] if isinstance(child, str)]
    s1_ids = ['7547a512-7959-583c-8091-02bbed876311', '1da16fec-d7de-52e8-b0d5-2ac380e7990a',
              'ed9c3462-352d-5b9d-b3e8-d41077a5f657', '4ada6346-924c-5339-9b36-bc0afdafe36a']
    assert all(uuid in direct_ids for uuid in s1_ids)
    guard_paths = list(V26.rglob('*'))
    guard_paths = [path for path in guard_paths if path.is_file()]
    primary = Path('C:/Program Files/Blender Foundation/Blender 5.2/5.2/scripts')
    api_selections = [
        (primary / 'modules/_bpy_types.py', [(731, 803)]),
        (primary / 'addons_core/io_scene_gltf2/__init__.py',
         [(327, 343), (424, 440), (618, 623), (673, 702), (1888, 1900)]),
        (primary / 'addons_core/io_scene_gltf2/blender/exp/primitive_extract.py',
         [(86, 92), (390, 409), (1119, 1162), (1485, 1499)]),
    ]
    api = []
    for index, (path, ranges) in enumerate(api_selections, 1):
        lines = read(path).splitlines(keepends=True)
        chunks = []
        for start, end in ranges:
            chunk = b''.join(lines[start - 1:end])
            target = EVIDENCE / ('api-%02d-%04d-%04d.raw.bin' % (index, start, end))
            with target.open('xb') as stream:
                stream.write(chunk)
            chunks.append({'one_based_inclusive_lines': [start, end], **record(target)})
        api.append({'whole_file_pin': record(path), 'actual_selected_fragments': chunks,
                    'whole_file_personally_read': False})
    save(EVIDENCE / 'freeze.json', {
        'schema': 'silverfish.single-closed-s1.preauthor.v1',
        'at': datetime.now(timezone.utc).isoformat(), 'instructions_read_before_geometry_authorship': inputs,
        'preparation_bootstrap_preceded_this_snapshot': True, 'bootstrap': record(__file__),
        'state': {'whole': record(ROOT / 'docs/UMR_ACTIVE_PROJECT_STATE.md'),
                  'existing_exact_raw': record(V26 / 'evidence/n4/actual-state-before.raw.bin'),
                  'personally_read_new_section': record(prefix_path),
                  'full_historical_read': 'Inherited warm Root lineage; not new child personal whole-history reading'},
        'existing_raw_chain': [record(V26 / 'evidence/n4/freeze.json'),
                               record(V26 / 'evidence/neutral-source-v03/readtime-freeze.json'), record(base_path)],
        'base_input_raw_pairs': base_pairs, 'protected_existing_v26_files': [record(p) for p in guard_paths],
        'runtime_inventory': [record(p) for p in (ROOT / 'src/main').rglob('*') if p.is_file()],
        'actual_owner': {key: owner[key] for key in ('name', 'uuid', 'origin', 'rotation')},
        'actual_parent': {key: parent[key] for key in ('name', 'uuid', 'origin', 'rotation')},
        's1_control_direct_owned_uuids': s1_ids, 'backend_selected_primary': api,
        'prior_backend': 'Existing n4 actual report: Blender5.2.1 LTS/9e2066aef7ef; no own producer yet',
        'unavailable_documentation': 'Context7 tool absent; attempted official Blender API/manual reads returned 402',
        'geometry_backend_producer_started': False, 'human': 'pending', 'promotion': 'blocked',
    })
    print('PREAUTHOR_BINDING_PASS: no Blender/Node/JVM; no old input or runtime changes')


if __name__ == '__main__':
    main()
