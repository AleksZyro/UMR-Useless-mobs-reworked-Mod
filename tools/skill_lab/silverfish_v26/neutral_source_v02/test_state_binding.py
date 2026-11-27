"""Pure byte/AST fixtures only; does not import bpy or start any producer."""
import argparse
import ast
import base64
import contextlib
import hashlib
import io
import json
from pathlib import Path
import re
import types

ROOT = Path(__file__).resolve().parents[4]
HERE = Path(__file__).resolve().parent
EVIDENCE = ROOT / 'Modelle/Exports/umr-studio/corrupted-silverfish/icefire-v26-body-profile-20261013/evidence/neutral-source-v02'


def main():
    source = (HERE / 'render_neutral.py').read_text(encoding='utf8')
    old_source = (EVIDENCE / 'prior-v01/helper/render_neutral.py').read_text(encoding='utf8')
    tree, old_tree = ast.parse(source), ast.parse(old_source)
    names = ('sha_bytes', 'verify_record_bytes', 'verify_runtime_inventory', 'bind_state_bytes', 'parse_root_state_read_hash')
    selected = [n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name in names]
    assert len(selected) == len(names)
    namespace = {'hashlib': hashlib, 'base64': base64, 're': re, 'argparse': argparse,
                 'sys': types.SimpleNamespace(argv=[])}
    exec(compile(ast.Module(body=selected, type_ignores=[]), '<actual-v02-pure-guard-functions>', 'exec'), namespace)
    bind, verify = namespace['bind_state_bytes'], namespace['verify_record_bytes']
    freeze = json.loads((EVIDENCE / 'readtime-freeze.json').read_text(encoding='utf8'))
    binding = freeze['state_binding']
    bound = (EVIDENCE / binding['bound_snapshot']).read_bytes()
    old_state = (EVIDENCE / binding['historical_a972_snapshot']).read_bytes()
    title = base64.b64decode(binding['exact_title_base64'], validate=True)
    body = bound[len(title):]
    fixtures = []

    def case(name, operation, expected_block=False):
        blocked, error = False, None
        try:
            operation()
        except (AssertionError, UnicodeDecodeError, SystemExit) as failure:
            blocked, error = True, type(failure).__name__ + ': ' + str(failure)
        assert blocked == expected_block, 'Unexpected fixture outcome: ' + name
        fixtures.append({'name': name, 'expected_block': expected_block,
                         'actual_block': blocked, 'passed': True, 'error': error})

    case('actual_frozen_whole_d1ad_identity', lambda: bind(bound, bound, title))
    def actual_rebind():
        proof = bind(old_state, bound, title)
        assert proof['additional_prefix_base64'] == binding['new_read_v297_prefix_base64']
        assert proof['bound_sha256'] == binding['historical_a972_sha256']
        assert proof['current_sha256'] == binding['bound_sha256']
    case('actual_whole_A972_title_body_to_d1ad_reconstruction', actual_rebind)
    prefix = b'## Guardfixture: documentary status only\n\nNo model/runtime change.\n\n'
    case('one_complete_added_prefix_exact_whole_bound', lambda: bind(bound, title + prefix + body, title))
    two = prefix + b'## Guardfixture: second status\n\nIndependent evidence remains pending.\n\n'
    case('two_complete_added_prefix_sections', lambda: bind(bound, title + two + body, title))
    changed = bytearray(bound)
    changed[-100] ^= 1
    case('one_old_suffix_byte_mutation_blocked', lambda: bind(bound, bytes(changed), title), True)
    case('old_suffix_truncated_blocked', lambda: bind(bound, bound[:-1], title), True)
    case('old_suffix_with_appended_data_blocked', lambda: bind(bound, bound + b'changed', title), True)
    case('changed_exact_title_blocked', lambda: bind(bound, b'!' + bound[1:], title), True)
    case('nonsection_prefix_blocked', lambda: bind(bound, title + b'arbitrary text\n\n' + body, title), True)
    case('incomplete_section_prefix_blocked', lambda: bind(bound, title + b'## Fixture\n\n' + body, title), True)
    case('additional_level_one_title_blocked', lambda: bind(bound, title + prefix + b'# Other title\n\n' + body, title), True)
    case('non_UTF8_prefix_blocked', lambda: bind(bound, title + b'## Fixture\n\n\xff\n\n' + body, title), True)
    case('binary_control_in_prefix_blocked', lambda: bind(bound, title + b'## Fixture\n\n\x00\n\n' + body, title), True)

    source_record = freeze['files'][13]
    source_raw = (EVIDENCE / source_record['snapshot']).read_bytes()
    case('actual_nonstate_source_bytes_identity', lambda: verify(source_record, source_raw))
    case('actual_nonstate_source_byte_mutation_blocked', lambda: verify(source_record, source_raw[:-1] + b'!'), True)
    original = json.loads((EVIDENCE / 'preauthor-inputs/input-19.json').read_text(encoding='utf8'))
    runtime_record = next(r for r in original['original_file_guards'] if r['path'].endswith('.java'))
    runtime_raw = Path(runtime_record['path']).read_bytes()
    case('actual_runtime_original_bytes_identity', lambda: verify(runtime_record, runtime_raw))
    case('actual_runtime_byte_mutation_blocked', lambda: verify(runtime_record, runtime_raw + b'!'), True)
    runtime_prefix = (ROOT / 'src/main').as_posix().casefold() + '/'
    expected_runtime = [str(Path(r['path']).absolute()) for r in original['original_file_guards']
                        if Path(r['path']).as_posix().casefold().startswith(runtime_prefix)]
    actual_runtime = [str(p.absolute()) for p in (ROOT / 'src/main').rglob('*') if p.is_file()]
    inventory = namespace['verify_runtime_inventory']
    case('actual_full_runtime_inventory_identity', lambda: inventory(expected_runtime, actual_runtime))
    case('runtime_inventory_new_file_blocked', lambda: inventory(expected_runtime, actual_runtime + [str(ROOT / 'src/main/new-unreviewed-fixture.java')]), True)
    case('runtime_inventory_removed_file_blocked', lambda: inventory(expected_runtime, actual_runtime[1:]), True)
    state_record = freeze['files'][2]
    case('frozen_State_snapshot_mutation_still_blocked', lambda: verify(state_record, bound[:-1] + b'!'), True)

    guard = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == 'check_guards')
    root_gate = next(n for n in guard.body if isinstance(n, ast.If) and ast.unparse(n.test) == "phase == 'before'")
    gate_code = compile(ast.Module(body=[root_gate], type_ignores=[]), '<actual-root-start-gate>', 'exec')
    case('actual_start_gate_current_Root_read_hash', lambda: exec(gate_code, {'phase': 'before', 'observed': {'root_read_hash_matches_current': True}}))
    case('actual_start_gate_stale_Root_read_hash_blocked', lambda: exec(gate_code, {'phase': 'before', 'observed': {'root_read_hash_matches_current': False}}), True)
    namespace['sys'].argv = ['blender', '--', '--root-state-read-sha256', binding['bound_sha256']]
    case('explicit_read_hash_parser_valid', namespace['parse_root_state_read_hash'])
    namespace['sys'].argv = ['blender']
    with contextlib.redirect_stderr(io.StringIO()):
        case('missing_explicit_Root_read_hash_blocked', namespace['parse_root_state_read_hash'], True)

    def value(tree_value, name):
        return next(ast.literal_eval(n.value) for n in tree_value.body if isinstance(n, ast.Assign)
                    and any(isinstance(t, ast.Name) and t.id == name for t in n.targets))
    assert value(tree, 'SETTINGS') == value(old_tree, 'SETTINGS')
    assert value(tree, 'VIEWS') == value(old_tree, 'VIEWS')
    for name in ('fixture_document', 'check_oracle', 'check_rest_groups'):
        actual = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == name)
        previous = next(n for n in old_tree.body if isinstance(n, ast.FunctionDef) and n.name == name)
        assert ast.dump(actual) == ast.dump(previous)
    def render_core(text):
        return text[text.index('    bpy.ops.wm.read_factory_settings'):text.index('    after = check_guards')]
    assert render_core(source) == render_core(old_source)
    print(json.dumps({'schema': 'silverfish.v26.neutral-source.pure-guard-fixtures.v1',
        'fixture_count': len(fixtures), 'fixtures': fixtures, 'all_passed': True,
        'actual_runtime_inventory_files_checked': len(actual_runtime),
        'helper_sha256': hashlib.sha256((HERE / 'render_neutral.py').read_bytes()).hexdigest(),
        'fixture_script_sha256': hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        'actual_A972_to_d1ad_rebind_verified': True, 'studio_views_fixture_and_normal_criteria_exact_v01': True,
        'render_core_text_exact_v01': True, 'only_in_memory_mutations': True,
        'Node_Blender_JVM_started': False, 'new_actual_render_or_control_pass': False,
        'human': 'pending', 'promotion': 'blocked'}))


if __name__ == '__main__':
    main()
