from tools.umr_core.catalog import load_catalog, parse_registered_mobs


def test_catalog_matches_both_gameplay_registries():
    catalog = load_catalog()
    registered = parse_registered_mobs()
    assert {entry["id"] for entry in catalog} == registered
    assert len(registered) == 27   # 22 in Aug. 2026; + root_spirit, witch_decoy, witch_hound, giant_glow_squid, corrupted_silverfish_queen
    assert "slime_spike" not in registered
    assert "scythe_item" not in registered
    assert "water_shot" not in registered   # octopus projectile, not a mob


def test_every_entry_has_an_explicit_review_track():
    allowed = {"slime", "land", "water", "utility", "endermite", "boss_candidate"}
    for entry in load_catalog():
        assert entry["track"] in allowed
        assert entry["base_role"] in {"hostile", "passive", "utility", "boss_candidate"}
        assert entry["source_set"] in {"main", "embedded_endermite"}
