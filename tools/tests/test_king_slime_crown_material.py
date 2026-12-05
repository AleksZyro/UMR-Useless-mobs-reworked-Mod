"""Crown material contracts; these do not replace the real client visual gate."""
from pathlib import Path
import json
import subprocess

from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
CLIENT = ROOT / "src/main/java/com/Momik/usless_mobs/client"
JAVA = Path("C:/Program Files/Eclipse Adoptium/jdk-17.0.20.101-hotspot/bin")


def test_crown_uses_its_own_texture_with_real_per_face_uvs():
    source = (CLIENT / "KingSlimeRenderer.java").read_text()
    assert "extends DynamicGeoEntityRenderer<KingSlimeEntity>" in source
    assert '"textures/entity/king_slime_crown.png"' in source
    assert '"crown".equals(bone.getName()) ? CROWN_TEXTURE : null' in source
    assert "KingSlimeCrownUv" not in source  # the old stretch-one-image-over-every-face remap is gone


def test_crown_uvs_stay_inside_the_crown_texture():
    geometry = json.loads((ROOT / "src/main/resources/assets/usless_mobs/geo/king_slime.geo.json")
                          .read_text())["minecraft:geometry"][0]
    crown = next(b for b in geometry["bones"] if b["name"] == "crown")
    with Image.open(ROOT / "src/main/resources/assets/usless_mobs/textures/entity/king_slime_crown.png") as image:
        w, h = image.size
        rgba = image.convert("RGBA")
        for cube in crown["cubes"]:
            for face in cube["uv"].values():
                (u, v), (fw, fh) = face["uv"], face["uv_size"]
                assert 0 <= u and u + fw <= w and 0 <= v and v + fh <= h
                assert rgba.getpixel((int(u + fw / 2), int(v + fh / 2)))[3] == 255  # every face is painted
    assert len(crown["cubes"]) >= 15


def test_existing_crown_band_is_an_opaque_gold_material():
    path = ROOT / "src/main/resources/assets/usless_mobs/textures/item/crown_band.png"
    with Image.open(path) as image:
        assert image.size == (16, 16)
        rgba = image.convert("RGBA")
        colours = [rgba.getpixel((x, y)) for y in range(16) for x in range(16)]
    assert all(a == 255 for _, _, _, a in colours)
    assert sum(r >= 120 and g >= 70 and r > g > b for r, g, b, _ in colours) > 128


def test_king_material_scene_is_opt_in_and_skips_combat_and_death():
    source = (CLIENT / "BackgroundVisualQa.java").read_text()
    assert 'KING_MATERIAL_SCENE = "king_material"' in source
    assert "runKingMaterialCaptureSequence(minecraft, server)" in source
    assert '"-crown-front.png"' in source
    assert '"-crown-quarter.png"' in source
    assert '"-crown-rear.png"' in source
    assert "king.setSize(8, true)" in source
    assert "KING_MATERIAL_SCENE.equals(SCENE) ? 195" in source


def test_hidden_launch_is_explicit_and_refuses_a_missing_guard():
    source = (ROOT / "build.gradle").read_text()
    assert "project.hasProperty('umrQaHidden')" in source
    assert "property 'umr.qa.hidden', 'true'" in source
    assert "hidden-window-agent.jar" in source
    assert "hiddenAgent.isFile()" in source
    assert 'jvmArgs "-javaagent:${hiddenAgent.absolutePath}"' in source


def test_pilot_runner_also_requires_the_hidden_window_guard():
    source = (ROOT / "tools/visual_qa/run-pilot-review.ps1").read_text()
    assert "'-PumrQaHidden=true'" in source
    assert "Hidden-window agent missing" in source
