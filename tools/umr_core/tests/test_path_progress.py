from tools.umr_core.path_progress import report


def test_every_path_item_has_a_way_into_the_game():
    """Void, Celestial, Living and Balance: every item (and every mod ingredient of its recipes) has a source."""
    rows, missing = report()
    assert len(rows) >= 90
    assert missing == []
    paths = {path for path, _, _ in rows}
    assert paths == {"Void", "Celestial", "Living", "Balance"}
