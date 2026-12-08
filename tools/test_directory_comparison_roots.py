import pytest

from tools.directory_comparison import compare_trees


def test_missing_root_reports_incomplete_comparison(tmp_path):
    existing = tmp_path / "existing"
    existing.mkdir()
    result = compare_trees(existing, tmp_path / "missing")
    assert not result["complete"]
    assert not result["bit_identical"]
    assert result["errors"]


def test_file_root_is_rejected(tmp_path):
    existing = tmp_path / "existing"
    existing.mkdir()
    file = tmp_path / "file"
    file.write_text("data")
    with pytest.raises(ValueError, match="real directory"):
        compare_trees(existing, file)


def test_symlink_root_is_rejected(tmp_path):
    left = tmp_path / "left"
    right = tmp_path / "right"
    left.mkdir()
    right.mkdir()
    alias = tmp_path / "alias"
    try:
        alias.symlink_to(left, target_is_directory=True)
    except (OSError, NotImplementedError):
        pytest.skip("Directory symlinks unavailable")
    with pytest.raises(ValueError, match="real directory"):
        compare_trees(alias, right)


def test_distinct_equal_directories(tmp_path):
    left = tmp_path / "left"
    right = tmp_path / "right"
    for root in (left, right):
        root.mkdir()
        (root / "sample.txt").write_text("same content")
    assert compare_trees(left, right)["bit_identical"]
