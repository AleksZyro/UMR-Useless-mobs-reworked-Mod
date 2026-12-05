"""Append scoped renderer evidence while preserving old candidate records."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[3]
DATA = ROOT / 'docs/research/iceandfire-corpus-20261011/renderer-channel-audit-20261013'
SKILL = DATA.parent / 'skill-revisions/v20-review/icefire-creature-modeling'
CANDIDATE = ROOT / 'Modelle/Exports/umr-studio/corrupted-silverfish/mc-backplate-v07-20261013'


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def preserve(path, name):
    with (DATA / name).open('xb') as handle:
        handle.write(path.read_bytes())


def execute(name, arguments, expected):
    result = subprocess.run([sys.executable, *arguments], cwd=ROOT, capture_output=True)
    with (DATA / name).open('xb') as handle:
        handle.write(result.stdout + b'\nSTDERR:\n' + result.stderr)
    assert result.returncode == expected, (name, result.returncode)
    return result.returncode


def main():
    assert not (DATA / 'stage-registration.json').exists()
    initial = json.loads((DATA / 'integrity-and-results.json').read_bytes())
    for path, digest in initial['artifacts'].items():
        assert sha(ROOT / path) == digest, path
    for path, digest in initial['skill_files'].items():
        assert sha(SKILL / path) == digest, path
    record = json.loads((DATA / 'input-record.json').read_bytes())
    state = ROOT / 'docs/UMR_ACTIVE_PROJECT_STATE.md'
    original = (DATA / 'inputs/03-UMR_ACTIVE_PROJECT_STATE.md').read_bytes()
    current = state.read_bytes()
    marker = '## Silberfisch: eigene Pixel-Partikel'.encode()
    start = original.index(marker)
    assert current[:start] == original[:start]
    assert current[current.index(marker):] == original[start:]
    for item in record:
        path = Path(item['path'])
        if path == state or ('.system' in path.parts and path.parent.name == 'skill-creator'):
            continue
        assert sha(path) == item['sha256'], str(path)
    delivery = json.loads((DATA / 'delivery-mutation-record.json').read_bytes())
    for name, digest in delivery['files'].items():
        assert sha(DATA / 'delivery' / name) == digest
    agent_skill_hashes = {
        'SKILL.md': 'f9441963d4dba302e4d670d69b4813a601739750b91851c9dca66d2d34821736',
        'scripts/audit_rendered_channels.py': '7c6078d3ad553119a6cac545c84de326cfcf5d4df054ba7d2e6499496c6fa8cf',
        'references/rendered-channel-calibration.md': 'f15202af3b2478340765660793d32ace86e965fa22331217476fc9737a22a0e8',
    }
    for name, digest in agent_skill_hashes.items():
        assert sha(SKILL / name) == digest
    manifest = CANDIDATE / 'manifest.json'
    before = json.loads(manifest.read_bytes())
    assert before['promotion'] == 'blocked'
    preserve(manifest, 'candidate-manifest-before-registration.json')
    old_qa = CANDIDATE / 'qa-report.json'
    if old_qa.exists():
        preserve(old_qa, 'candidate-qa-before-registration.json')
    additions = {
        'rig_animation': ['README.md', 'silverfish-audit.json', 'silverfish-rendered.json', 'helper-tests-final.log'],
        'visual_release_qa': ['README.md', 'render-report.json', 'forward-use.md', 'integrity-and-results.json'],
    }
    for stage, names in additions.items():
        paths = [item['path'] for item in before['stages'][stage]['evidence']]
        paths += [str((DATA / name).relative_to(ROOT)) for name in names]
        arguments = ['plugins/umr-studio/scripts/umr_studio.py', 'stage', '--candidate', str(manifest),
                     '--stage', stage, '--status', 'in_progress', '--note',
                     'Sampled actual renderer channels verified without changing the accepted model or clips. '
                     'Explicit harness reset is not a live controller pass. No client restart; gait, custom FX, '
                     'shading and performance remain unverified. Separate seeded delivery correctly rejected.']
        for path in paths:
            arguments += ['--evidence', path]
        execute(f'register-{stage}.log', arguments, 0)
    after = json.loads(manifest.read_bytes())
    assert after['promotion'] == 'blocked'
    for name, previous in before['stages'].items():
        actual = after['stages'][name]
        if name in additions:
            assert actual['status'] == previous['status'] == 'in_progress'
            assert actual['evidence'][:len(previous['evidence'])] == previous['evidence']
            assert actual['notes'][:-1] == previous['notes']
        else:
            assert actual == previous
    for key in before.keys() - {'stages', 'updated_at'}:
        assert after[key] == before[key]
    execute('candidate-qa-final.log', ['plugins/umr-studio/scripts/umr_studio.py', 'qa',
                                      '--candidate', str(manifest)], 1)
    qa = json.loads(old_qa.read_bytes())
    assert not qa['passed'] and qa['promotion'] == 'blocked' and not qa['runtime_promotion_performed']
    execute('project-truth-final.log', ['tools/verify_umr_project_truth.py'], 0)
    result = {
        'previous_state_bytes_preserved': True,
        'previous_candidate_records_preserved': True,
        'independent_seeded_control_detected': True,
        'independent_agent_full_state_read': False,
        'qa_exit': 1,
        'qa_failed_checks': [item for item in qa['checks'] if not item['passed']],
        'runtime_promotion': False,
        'minecraft_restarted_or_reloaded': False,
        'installed_skill_modified': False,
        'goal_complete': False,
        'state_sha256': sha(state),
        'candidate_manifest_sha256': sha(manifest),
        'candidate_qa_sha256': sha(old_qa),
        'artifacts': {str(path.relative_to(ROOT)): sha(path) for path in DATA.rglob('*')
                      if path.is_file() and '__pycache__' not in path.parts},
        'new_tool_sources': {str(path.relative_to(ROOT)): sha(path) for path in
                            (ROOT / 'tools/skill_lab/renderer_channel_v01').glob('*.py')},
    }
    with (DATA / 'stage-registration.json').open('x', encoding='utf8') as handle:
        json.dump(result, handle, indent=2)
    print('RENDERER_EVIDENCE_REGISTERED', 'old state and evidence preserved;',
          len(result['qa_failed_checks']), 'unapproved gates; promotion blocked')


if __name__ == '__main__':
    main()
