"""Crown material contracts; these do not replace the real client visual gate."""
from pathlib import Path
import json
import subprocess

from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
CLIENT = ROOT / "src/main/java/com/Momik/usless_mobs/client"
JAVA = Path("C:/Program Files/Eclipse Adoptium/jdk-17.0.20.101-hotspot/bin")


def test_crown_uses_bone_specific_texture_and_reload_bounded_uv_cache():
    source = (CLIENT / "KingSlimeRenderer.java").read_text()
    assert "extends DynamicGeoEntityRenderer<KingSlimeEntity>" in source
    assert '"textures/item/crown_band.png"' in source
    assert '"crown".equals(bone.getName()) ? CROWN_TEXTURE : null' in source
    assert "crownQuads.clear()" in source
    assert "crownQuads.computeIfAbsent" in source
    assert "KingSlimeCrownUv.remap" in source


def test_actual_java_uv_mapping_accounts_for_dynamic_renderer_texture_scaling(tmp_path):
    source = CLIENT / "KingSlimeCrownUv.java"
    assert source.exists(), "Missing crown UV mapping implementation"
    # This test executes the production Java class, not a Python reimplementation.
    probe = ROOT / "tools/tests/java/KingSlimeCrownUvProbe.java"
    compiled = subprocess.run([str(JAVA / "javac.exe"), "-d", str(tmp_path), str(source), str(probe)],
                              capture_output=True, text=True)
    assert compiled.returncode == 0, compiled.stderr
    result = subprocess.run([str(JAVA / "java.exe"), "-cp", str(tmp_path), "KingSlimeCrownUvProbe"],
                            capture_output=True, text=True)
    assert result.returncode == 0, result.stderr
    assert "AssertionError" not in result.stdout + result.stderr
    assert "CROWN_UV_PASS" in result.stdout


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


def test_uv_mapping_matches_all_current_crown_faces():
    path = ROOT / "src/main/resources/assets/usless_mobs/geo/king_slime.geo.json"
    geometry = json.loads(path.read_text())["minecraft:geometry"][0]
    # HD atlases (density 2) scale the crown UVs with the atlas; KingSlimeCrownUv works on the
    # normalised corner 60/64..1, so that is what must stay fixed.
    width = geometry["description"]["texture_width"]
    assert width == geometry["description"]["texture_height"]
    assert width % 64 == 0
    k = width / 64
    crown = next(b for b in geometry["bones"] if b["name"] == "crown")
    faces = [uv for cube in crown["cubes"] for uv in cube["uv"].values()]
    assert len(faces) == 36
    assert all(uv == {"uv": [60 * k, 60 * k], "uv_size": [4 * k, 4 * k]} for uv in faces)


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
