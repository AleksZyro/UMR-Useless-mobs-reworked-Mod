"""File-level source regressions, not approval of visual or runtime quality."""
import copy
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FAMILY = ROOT / 'Modelle/Exports/umr-studio/corrupted-silverfish'
OLD = FAMILY / 'icefire-v24-local-surface-20261012'
NEW = FAMILY / 'icefire-v25-two-facet-flanks-20261012'


def source(folder, checker=False):
    suffix = '-checker' if checker else ''
    return json.loads((folder / ('model/silverfish-study' + suffix + '.bbmodel')).read_text(encoding='utf-8'))


def test_requested_front_and_rear_spikes_are_complete_and_exact():
    old, new = source(OLD), source(NEW)
    actual = {e['uuid']: e for e in new['elements']}
    spikes = [e for e in old['elements'] if e['name'].startswith(('front_center_crystal_', 'rear_center_crystal_', 'rear_cluster_'))]
    assert len(spikes) == 14
    assert len([e for e in spikes if e['rig_bone'] == 'segment_0']) == 3
    assert len([e for e in spikes if e['rig_bone'] == 'segment_3']) == 11
    assert all(actual[e['uuid']] == e for e in spikes)
    assert all(set(e['faces']) == {'north', 'south', 'east', 'west', 'up', 'down'} for e in spikes)


def test_only_four_existing_geometry_records_change():
    old, new = source(OLD), source(NEW)
    records = {e['uuid']: e for e in new['elements']}
    declared = new['umr_two_facet_flanks_v25']
    edited = set(declared['edited_existing_uuids'])
    assert len(edited) == 4 and len(declared['new_uuids']) == 4
    assert len(records) == 77 and len(old['elements']) == 73
    for e in old['elements']:
        current = records[e['uuid']]
        if e['uuid'] in edited:
            assert current != e
            assert {k: v for k, v in e.items() if k not in {'from', 'to', 'origin', 'rotation'}} == {
                k: v for k, v in current.items() if k not in {'from', 'to', 'origin', 'rotation'}}
        else:
            assert current == e


def test_existing_bones_pivots_hierarchy_and_clips_survive():
    old, new = source(OLD), source(NEW)
    new_ids = set(new['umr_two_facet_flanks_v25']['new_uuids'])
    tree = copy.deepcopy(new['outliner'])
    def remove_new(nodes):
        for node in nodes:
            if isinstance(node, dict):
                node['children'] = [child for child in node['children'] if not isinstance(child, str) or child not in new_ids]
                remove_new(node['children'])
    remove_new(tree)
    assert tree == old['outliner']
    assert new['animations'] == old['animations']
    assert (NEW / 'rig/silverfish-study.animation.json').read_bytes() == (OLD / 'rig/silverfish-study.animation.json').read_bytes()


def test_colour_checker_geometry_equal_and_native_atlases_unchanged():
    old, new, checker = source(OLD), source(NEW), source(NEW, True)
    assert new['elements'] == checker['elements']
    assert new['outliner'] == checker['outliner']
    assert new['animations'] == checker['animations']
    assert new['textures'] == old['textures']
    for filename in ('silverfish-study.png', 'silverfish-study-checker.png'):
        assert (NEW / 'surface' / filename).read_bytes() == (OLD / 'surface' / filename).read_bytes()
    freeze = json.loads((NEW / 'evidence/before-model-construction-v01.json').read_text(encoding='utf-8'))
    for filename, pin in freeze['baseline_candidate_sha256'].items():
        assert hashlib.sha256(Path(filename).read_bytes()).hexdigest() == pin
