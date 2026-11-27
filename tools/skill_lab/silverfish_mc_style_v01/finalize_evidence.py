"""Post-review checks; retains original producer/helper and failed caller evidence."""
import importlib.util
import json
from pathlib import Path
import subprocess
import sys

sys.dont_write_bytecode = True
from prepare import ROOT, OUT, CORPUS, sha, save


def load(path):
    return json.loads(Path(path).read_text(encoding='utf8'))


def run(args):
    result = subprocess.run([sys.executable, *args], cwd=ROOT, capture_output=True, text=True)
    return {'argv': [sys.executable, *args], 'exit_code': result.returncode,
            'stdout': result.stdout, 'stderr': result.stderr}


def main():
    destination = OUT/'evidence/post-review-verification.json'
    assert not destination.exists(), 'Preserve existing evidence'
    skill = CORPUS/'skill-revisions/v18-review/icefire-creature-modeling'
    api_path = skill/'scripts/compact_owned_atlas.py'
    spec = importlib.util.spec_from_file_location('post_review_atlas', api_path)
    api = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(api)
    source = load(OUT/'model/source.bbmodel')
    result, atlas, _ = api.compact(source)
    assert result == load(OUT/'model/silverfish-compact.bbmodel')
    assert api.png(atlas) == (OUT/'model/compact-atlas.png').read_bytes()
    tests = [run(['tools/skill_lab/silverfish_mc_style_v01/test_optimize_atlas.py', '-v']),
             run(['tools/skill_lab/silverfish_mc_style_v01/test_staged_atlas.py', '-v'])]
    assert all(row['exit_code'] == 0 for row in tests)
    truth = run(['tools/verify_umr_project_truth.py'])
    assert truth['exit_code'] == 0
    binding = load(OUT/'evidence/input-binding.json')
    protected = binding['inputs'] + binding['runtime_guard']
    assert all(sha(row['path']) == row['sha256'] for row in protected)
    assert sha(ROOT/'docs/UMR_ACTIVE_PROJECT_STATE.md') == binding['project_state_sha256']
    captures = load(OUT/'evidence/render-report.json')['captures'] + load(OUT/'surface/render-report.json')['captures']
    assert len(captures) == 27 and all(sha(row['path']) == row['sha256'] for row in captures)
    before = load(OUT/'evidence/independent-v18/apng-test-report.json')
    assert before['contract_gate_passed'] is False
    old_api = Path(__file__).with_name('optimize_atlas.py')
    assert before['api_sha256'] == sha(old_api)
    # The original producer used the frozen original API. Only the staged skill
    # helper changes; source artifacts and historical successful checks stay put.
    checks = {'schema': 'minecraft-style.post-review-verification.v1',
              'script_sha256': sha(__file__), 'staged_api_sha256': sha(api_path),
              'original_producer_api_sha256': sha(old_api),
              'new_style_reference_sha256': sha(skill/'references/minecraft-style-and-atlas-budget.md'),
              'historical_verification_sha256': sha(OUT/'evidence/verification.json'),
              'preserved_failed_caller_report_sha256': sha(OUT/'evidence/independent-v18/apng-test-report.json'),
              'static_candidate_exact_document_and_png_reproduction': True,
              'tests': tests, 'truth': truth, 'protected_input_files': len(binding['inputs']),
              'runtime_files_unchanged': len(binding['runtime_guard']), 'actual_capture_hashes_unchanged': len(captures),
              'scope': 'APNG/non-PNG fail-closed regression and unchanged static output; not artistic, animation, editor-UI, game or performance approval',
              'skill_installation': 'not installed',
              'official_skill_validator': 'Unavailable: ModuleNotFoundError yaml; previous launch failed before validation'}
    save(destination, checks)
    print(json.dumps({key: checks[key] for key in ('staged_api_sha256', 'static_candidate_exact_document_and_png_reproduction',
                                                'runtime_files_unchanged', 'actual_capture_hashes_unchanged')}))


if __name__ == '__main__':
    main()
