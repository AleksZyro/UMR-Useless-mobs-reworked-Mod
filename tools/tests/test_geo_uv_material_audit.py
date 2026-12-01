import copy
import json
from pathlib import Path

from PIL import Image
import pytest

from tools.texture_qa import geo_uv_material_audit as audit


def geometry():
    return {"description": {"texture_width": 8, "texture_height": 8}, "bones": [
        {"name": "body", "cubes": [{"uv": {
            "down": {"uv": [4, 4], "uv_size": [-4, -4]}}}]},
        {"name": "crown", "cubes": [{"uv": {
            "north": {"uv": [2, 2], "uv_size": [2, 2]}}}]},
    ]}


def test_reports_cross_bone_sharing_without_calling_it_visual_approval():
    source = geometry()
    original = copy.deepcopy(source)
    report = audit.inspect(source, Image.new("RGBA", (8, 8), (10, 20, 90, 255)))
    assert report["shared_pixels"] == [{"bones": ["body", "crown"], "count": 4}]
    assert report["bones"]["body"]["sampled_pixels"] == 16
    assert report["bones"]["crown"]["blue_dominant_pixels"] == 4
    assert report["bones"]["crown"]["gold_like_pixels"] == 0
    assert report["visual_approval"] is False
    assert source == original


def test_touching_edges_are_not_shared_pixels():
    source = geometry()
    source["bones"][1]["cubes"][0]["uv"]["north"]["uv"] = [4, 0]
    assert audit.inspect(source, Image.new("RGBA", (8, 8)))["shared_pixels"] == []


def test_repeated_faces_are_counted_once_and_transparency_is_reported():
    source = geometry()
    source["bones"][1]["cubes"] *= 3
    report = audit.inspect(source, Image.new("RGBA", (8, 8)))
    assert report["bones"]["crown"]["sampled_pixels"] == 4
    assert report["bones"]["crown"]["transparent_pixels"] == 4
    assert report["bones"]["crown"]["blue_dominant_pixels"] == 0


@pytest.mark.parametrize("start", [[float("nan"), 0], [7, 0], [-1, 0]])
def test_rejects_nonfinite_or_out_of_bounds_uvs(start):
    source = geometry()
    source["bones"][1]["cubes"][0]["uv"]["north"]["uv"] = start
    with pytest.raises(ValueError, match="UV"):
        audit.inspect(source, Image.new("RGBA", (8, 8)))


def test_rejects_wrong_atlas_dimensions():
    with pytest.raises(ValueError, match="dimensions"):
        audit.inspect(geometry(), Image.new("RGBA", (16, 8)))


def test_box_uvs_are_not_silently_skipped():
    source = geometry()
    source["bones"][0]["cubes"][0]["uv"] = [0, 0]
    with pytest.raises(ValueError, match="per-face"):
        audit.inspect(source, Image.new("RGBA", (8, 8)))


def test_current_king_slime_is_auditable_without_changing_files():
    root = Path(__file__).resolve().parents[2]
    assets = root / "src/main/resources/assets/usless_mobs"
    geo = assets / "geo/king_slime.geo.json"
    texture = assets / "textures/entity/king_slime_geo.png"
    crown_texture = assets / "textures/entity/king_slime_crown.png"
    before = (geo.read_bytes(), texture.read_bytes(), crown_texture.read_bytes())
    geometry = json.loads(before[0])["minecraft:geometry"][0]
    # KingSlimeRenderer draws the crown bone with its own texture, so each part is audited against
    # the texture it is really rendered with
    body = {**geometry, "bones": [b for b in geometry["bones"] if b["name"] != "crown"]}
    crown = {**geometry, "bones": [b for b in geometry["bones"] if b["name"] == "crown"]}
    with Image.open(texture) as image:
        body_report = audit.inspect(body, image)
    with Image.open(crown_texture) as image:
        crown_report = audit.inspect({**crown, "description": {**crown["description"],
                                      "texture_width": image.width, "texture_height": image.height}}, image)
    assert set(body_report["bones"]) | set(crown_report["bones"]) == {"body", "eyes", "mouth", "crown"}
    assert body_report["visual_approval"] is False and crown_report["visual_approval"] is False
    assert before == (geo.read_bytes(), texture.read_bytes(), crown_texture.read_bytes())
