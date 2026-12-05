from tools.item_art import build_item_quality_contact_sheets as sheets


def test_inventory_includes_main_and_embedded_endermite_items():
    entries = dict(sheets.inventory())
    assert "bat_wing" in entries
    assert "corrupted_chitin" in entries
    assert "silver_flare" in entries
    assert entries["corrupted_chitin"].is_file()


def test_inventory_has_unique_sorted_item_ids():
    ids = [item_id for item_id, _ in sheets.inventory()]
    assert ids == sorted(set(ids))
