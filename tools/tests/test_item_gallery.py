"""The item gallery builder runs and lists every item model of every resource root (no image diff)."""
from __future__ import annotations

import importlib.util
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
BUILDER = ROOT / "tools" / "visual_qa" / "build_item_gallery.py"


def _load_builder():
    spec = importlib.util.spec_from_file_location("build_item_gallery", BUILDER)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_item_gallery_lists_all_item_models(tmp_path: Path) -> None:
    builder = _load_builder()
    out = tmp_path / "gallery"
    assert builder.main(["--out", str(out)]) == 0

    data = json.loads((out / "data" / "items.json").read_text(encoding="utf-8"))
    listed = {item["id"] for item in data["items"]}
    expected = set()
    for root in builder.RES_ROOTS:
        folder = root / "assets" / builder.NS / "models" / "item"
        if folder.exists():
            expected |= {p.stem for p in folder.glob("*.json")}
    assert expected, "no item models found"
    assert listed == expected

    kinds = {"generated", "elements", "geo", "builtin_missing", "missing"}
    for item in data["items"]:
        assert item["kind"] in kinds, item["id"]
        assert isinstance(item["flags"], list)
        for key in item.get("layers", []) + list(item.get("textures", {}).values()):
            assert key in data["textures"], (item["id"], key)
    by_id = {item["id"]: item for item in data["items"]}
    # parent chains through item/template/* and GeckoLib items are resolved
    assert any("template/" in step for step in by_id["true_void_helmet"]["chain"])
    assert by_id["balance_scythe"]["kind"] == "geo"
    # worn true-path armor cubes are read from WornTruePathArmorModel.java
    assert by_id["true_void_chestplate"]["armor"]["model"] == "worn"
    worn = data["worn_models"]["create:VOID:CHESTPLATE"]
    assert worn["tex"] == [256, 128] and len(worn["children"]) > 5


def test_item_gallery_page_exposes_hooks() -> None:
    page = (ROOT / "Modelle" / "Blockbench" / "item_gallery" / "index.html").read_text(encoding="utf-8")
    for hook in ("window.gallery", "select,", "setView,", "render,", "sheet,", "data/items.js"):
        assert hook in page
    assert (ROOT / "tools" / "visual_qa" / "export_item_gallery.mjs").exists()
