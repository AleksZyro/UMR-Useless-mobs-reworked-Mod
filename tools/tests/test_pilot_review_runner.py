"""Exercise the rollback runner in an isolated fake worktree, without Minecraft."""
from pathlib import Path
import shutil
import subprocess
import sys

import pytest


ROOT = Path(__file__).resolve().parents[2]
SHELL = shutil.which("pwsh") or shutil.which("powershell")
pytestmark = pytest.mark.skipif(sys.platform != "win32" or not SHELL, reason="Windows runner")


@pytest.mark.parametrize('extra', [['-Combat', '-Mobs', 'ocelot'], ['-Mobs', 'rooted_husk']])
def test_head_detail_rejects_incompatible_modes_before_any_world_write(tmp_path, extra):
    runner = tmp_path / 'tools/visual_qa/run-pilot-review.ps1'
    runner.parent.mkdir(parents=True)
    shutil.copyfile(ROOT / 'tools/visual_qa/run-pilot-review.ps1', runner)
    result = subprocess.run([SHELL, '-NoProfile', '-File', str(runner), '-ReviewName', 'bad-detail',
                             '-HeadDetail', *extra], capture_output=True, text=True, timeout=30)
    assert result.returncode != 0
    assert 'HeadDetail requires only ocelot without Combat' in result.stdout + result.stderr
    assert not (tmp_path / 'Modelle').exists()
    assert not (tmp_path / 'run').exists()


@pytest.mark.parametrize('with_texture', [False, True])
@pytest.mark.parametrize('head_detail', [False, True])
def test_failed_client_restores_source_and_build_independently(tmp_path, with_texture, head_detail):
    runner = tmp_path / "tools/visual_qa/run-pilot-review.ps1"
    runner.parent.mkdir(parents=True)
    shutil.copyfile(ROOT / "tools/visual_qa/run-pilot-review.ps1", runner)
    paths = {
        "src/main/resources/assets/usless_mobs/meshes/entity/custom3d/weighted/ocelot.skinmesh": b"source-original",
        "build/resources/main/assets/usless_mobs/meshes/entity/custom3d/weighted/ocelot.skinmesh": b"build-original",
        "Modelle/Exports/ocelot_v2/body_frame_candidate/ocelot.skinmesh": b"candidate",
        "run/saves/Original/level.dat": b"original-world",
        "fake-jdk/bin/java.exe": b"not-executed",
        "build/hidden-window-agent/hidden-window-agent.jar": b"not-executed-by-fake-gradle",
    }
    if with_texture:
        paths.update({
            'src/main/resources/assets/usless_mobs/textures/entity/custom3d/minecraft_native/ocelot.png': b'source-texture',
            'build/resources/main/assets/usless_mobs/textures/entity/custom3d/minecraft_native/ocelot.png': b'built-texture',
            'candidate/ocelot.png': b'candidate-texture',
        })
    for relative, content in paths.items():
        path = tmp_path / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(content)
    # Simulate Gradle processing the candidate, then crashing before captures.
    (tmp_path / "gradlew.bat").write_text(
        '@echo off\ncopy /Y "src\\main\\resources\\assets\\usless_mobs\\meshes\\entity\\custom3d\\weighted\\ocelot.skinmesh" '
        '"build\\resources\\main\\assets\\usless_mobs\\meshes\\entity\\custom3d\\weighted\\ocelot.skinmesh" > nul\n'
        + ('copy /Y "src\\main\\resources\\assets\\usless_mobs\\textures\\entity\\custom3d\\minecraft_native\\ocelot.png" '
           '"build\\resources\\main\\assets\\usless_mobs\\textures\\entity\\custom3d\\minecraft_native\\ocelot.png" > nul\n'
           if with_texture else '') + 'exit /b 9\n'
    )
    result = subprocess.run(
        [SHELL, "-NoProfile", "-File", str(runner), "-ReviewName", "failure-probe",
         "-Mobs", "ocelot", "-SourceWorld", "Original", "-JavaHome", str(tmp_path / "fake-jdk")]
        + (["-OcelotTexture", "candidate/ocelot.png"] if with_texture else [])
        + (["-HeadDetail"] if head_detail else []),
        capture_output=True, text=True, timeout=30,
    )
    assert result.returncode != 0
    assert "QA_ORIGINALS_RESTORED mob=ocelot" in result.stdout
    for relative, content in paths.items():
        assert (tmp_path / relative).read_bytes() == content
    assert (tmp_path / "run/saves/failure-probe-ocelot/level.dat").read_bytes() == b"original-world"
    assert (tmp_path / "Modelle/Exports/model_qa/failure-probe/ocelot.source.before.skinmesh").read_bytes() == b"source-original"
    assert (tmp_path / "Modelle/Exports/model_qa/failure-probe/ocelot.built.before.skinmesh").read_bytes() == b"build-original"
