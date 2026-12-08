from pathlib import Path
import pytest


def compare(left, right):
    from tools.directory_comparison import compare_trees
    return compare_trees(left, right)


def test_hashes_content_even_with_identical_sizes_and_timestamps(tmp_path):
    import os
    left, right = tmp_path / 'left', tmp_path / 'right'
    left.mkdir(); right.mkdir()
    for root in (left, right):
        (root / 'same').write_bytes(b'same')
        (root / 'changed').write_bytes(b'left' if root == left else b'rght')
        os.utime(root / 'changed', ns=(1000000000, 1000000000))
    result = compare(left, right)
    assert result['equal_files'] == 1
    assert result['compared_files'] == 2
    assert result['different_files'] == 1
    assert result['differences'][0]['path'] == 'changed'
    assert result['complete'] is True
    assert result['bit_identical'] is False


def test_reports_unpaired_files_without_deleting(tmp_path):
    left, right = tmp_path / 'left', tmp_path / 'right'
    left.mkdir(); right.mkdir()
    (left / 'only').write_bytes(b'keep')
    result = compare(left, right)
    assert result['left_only'] == ['only']
    assert result['right_only'] == []
    assert (left / 'only').read_bytes() == b'keep'


def test_equal_trees_and_distinct_root_requirement(tmp_path):
    left, right = tmp_path / 'left', tmp_path / 'right'
    left.mkdir(); right.mkdir()
    assert compare(left, right)['bit_identical'] is True
    with pytest.raises(ValueError):
        compare(left, left)


def test_no_symlink_traversal(tmp_path):
    left, right = tmp_path / 'left', tmp_path / 'right'
    left.mkdir(); right.mkdir()
    try:
        (left / 'external').symlink_to(right, target_is_directory=True)
    except OSError:
        pytest.skip('Symlink creation unavailable on this Windows installation')
    result = compare(left, right)
    assert result['complete'] is False
    assert result['bit_identical'] is False
    assert result['errors']


def test_missing_tree_is_not_reported_as_identical(tmp_path):
    present = tmp_path / 'present'
    present.mkdir()
    result = compare(present, tmp_path / 'missing')
    assert result['complete'] is False
    assert result['bit_identical'] is False


def test_cli_never_writes_into_source_tree_or_overwrites_report(tmp_path):
    import subprocess
    import sys
    script = Path(__file__).resolve().parents[2] / 'tools/directory_comparison.py'
    left, right = tmp_path / 'left', tmp_path / 'right'
    left.mkdir(); right.mkdir()
    existing = tmp_path / 'existing.json'
    existing.write_text('keep')
    for output in (left / 'report.json', existing):
        result = subprocess.run([sys.executable, str(script), str(left), str(right), str(output)],
                                capture_output=True, text=True)
        assert result.returncode != 0
    assert not (left / 'report.json').exists()
    assert existing.read_text() == 'keep'


def test_symlink_root_is_rejected(tmp_path):
    left, right = tmp_path / 'left', tmp_path / 'right'
    left.mkdir()
    right.mkdir()
    alias = tmp_path / 'alias'
    try:
        alias.symlink_to(left, target_is_directory=True)
    except OSError:
        pytest.skip('Symlink creation unavailable')
    with pytest.raises(ValueError, match='symlinks or reparse points'):
        compare(alias, right)


def test_nested_roots_are_rejected(tmp_path):
    nested = tmp_path / 'nested'
    nested.mkdir()
    with pytest.raises(ValueError, match='non-nested'):
        compare(tmp_path, nested)
