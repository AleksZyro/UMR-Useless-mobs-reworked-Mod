import json
from pathlib import Path

from PIL import Image

from tools.umr_studio.build_form_comparison import build_comparison


def test_form_comparison_records_sources_without_mutating_them(tmp_path: Path):
    root = tmp_path / "project"
    inputs = {
        "Modelle/References/ocelot-native-v3/ocelot-anatomy-concept-v1.png": (10, 8),
        "Modelle/Exports/umr-studio/ocelot/native-v2-e2e-20260920/model/ocelot_v2_contact_sheet.png": (12, 6),
        "Modelle/Exports/umr-studio/ocelot/model-build-v2-throat-chest-20260920/after-whole.png": (9, 7),
    }
    before = {}
    for relative, size in inputs.items():
        path = root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        Image.new("RGBA", size, (120, 80, 40, 255)).save(path)
        before[relative] = path.read_bytes()

    output = root / "evidence" / "form-comparison.png"
    metadata = build_comparison(root, output)

    assert output.exists()
    with Image.open(output) as image:
        assert image.size == (2160, 500)
    assert json.loads(output.with_suffix(".json").read_text()) == metadata
    assert metadata["form_approved"] is False
    for relative, original in before.items():
        assert (root / relative).read_bytes() == original
