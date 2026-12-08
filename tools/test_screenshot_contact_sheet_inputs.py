import sys

import pytest
from PIL import Image

from tools.build_screenshot_contact_sheet import main


@pytest.mark.parametrize("options", [[], ["--columns", "0"], ["--limit", "-1"]])
def test_invalid_inputs_do_not_create_output(tmp_path, monkeypatch, options):
    output = tmp_path / "sheet.png"
    monkeypatch.setattr(sys, "argv", ["contact-sheet", str(tmp_path), str(output), *options])
    with pytest.raises(SystemExit) as error:
        main()
    assert error.value.code == 2
    assert not output.exists()


def test_valid_sheet(tmp_path, monkeypatch):
    Image.new("RGB", (20, 20)).save(tmp_path / "input.png")
    output = tmp_path / "sheet.png"
    monkeypatch.setattr(sys, "argv", ["contact-sheet", str(tmp_path), str(output), "--columns", "1"])
    main()
    with Image.open(output) as sheet:
        assert sheet.size == (256, 168)
