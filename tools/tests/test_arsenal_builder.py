"""The Arsenal viewer rebuilds worn armour from the Java model classes; keep that parser in step with them."""
import importlib.util
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location("build_arsenal", ROOT / "tools/visual_qa/build_arsenal.py")
arsenal = importlib.util.module_from_spec(spec)
spec.loader.exec_module(arsenal)


def test_every_worn_armour_method_parses_into_cubes():
    worn = (arsenal.JAVA / "client/WornTruePathArmorModel.java").read_text(encoding="utf-8")
    crown = (arsenal.JAVA / "client/KingCrownWornModel.java").read_text(encoding="utf-8")
    methods = [(worn, m) for slots in arsenal.TRUE_METHODS.values() for m in slots.values()]
    methods += [(worn, "addBalancedCrown"), (crown, "addCrown")]
    for src, name in methods:
        groups = arsenal.parse_parts(src, name)
        assert groups, name
        for g in groups:
            assert g["part"] in arsenal.VISIBLE["head"] + arsenal.VISIBLE["chest"] + arsenal.VISIBLE["legs"], (name, g["part"])
            assert len(g["pose"]) == 6 and g["cubes"], (name, g["name"])
            for c in g["cubes"]:
                assert len(c["box"]) == 6 and all(v > 0 for v in c["box"][3:]), (name, g["name"], c)


def test_every_true_path_method_name_exists():
    worn = (arsenal.JAVA / "client/WornTruePathArmorModel.java").read_text(encoding="utf-8")
    for slots in arsenal.TRUE_METHODS.values():
        for name in slots.values():
            assert f"void {name}(PartDefinition root)" in worn, name
