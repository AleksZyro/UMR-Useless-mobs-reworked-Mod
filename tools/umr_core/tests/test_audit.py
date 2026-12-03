import subprocess
import sys

from tools.umr_core.audit import ROOT, audit_all, json_bytes, markdown_text


def test_audit_has_one_complete_record_per_catalogue_mob():
    report = audit_all()
    assert len(report["mobs"]) == 26
    for mob in report["mobs"]:
        assert set(mob["checks"]) == {
            "registry",
            "renderer",
            "attributes",
            "localization",
            "spawn_egg",
            "dimensions",
            "model",
            "texture",
            "animation",
            "combat",
            "sounds",
            "drops",
            "performance",
        }


def test_outputs_are_deterministic_and_do_not_contain_absolute_paths():
    first = audit_all()
    second = audit_all()
    assert json_bytes(first) == json_bytes(second)
    assert str(ROOT).encode() not in json_bytes(first)
    assert "## blauer_schleim" in markdown_text(first)


def test_direct_cli_entrypoint_runs_from_project_root():
    result = subprocess.run(
        [sys.executable, "tools/umr_core/audit.py"],
        cwd=ROOT,
        check=False,
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0, result.stderr + result.stdout
    assert "UMR_CORE_AUDIT_PASS mobs=26" in result.stdout
