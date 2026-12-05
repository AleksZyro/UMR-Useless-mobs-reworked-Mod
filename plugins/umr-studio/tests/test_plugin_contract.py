from __future__ import annotations

import json
import re
import xml.etree.ElementTree as ET
from pathlib import Path


PLUGIN_ROOT = Path(__file__).resolve().parents[1]
SKILL_NAME = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")


def frontmatter(path: Path) -> dict[str, str]:
    content = path.read_text(encoding="utf-8")
    assert content.startswith("---\n")
    end = content.find("\n---", 4)
    assert end > 0
    values: dict[str, str] = {}
    for line in content[4:end].splitlines():
        key, separator, value = line.partition(":")
        assert separator
        values[key.strip()] = value.strip()
    return values


def test_plugin_manifest_and_companion_are_local_and_complete() -> None:
    manifest = json.loads((PLUGIN_ROOT / ".codex-plugin" / "plugin.json").read_text(encoding="utf-8"))
    assert manifest["name"] == "umr-studio"
    assert manifest["version"] == "0.1.1"
    assert manifest["skills"] == "./skills/"
    assert manifest["mcpServers"] == "./.mcp.json"
    assert len(manifest["interface"]["defaultPrompt"]) <= 3
    companion = json.loads((PLUGIN_ROOT / ".mcp.json").read_text(encoding="utf-8"))
    assert set(companion) == {"mcpServers"}
    assert set(companion["mcpServers"]) == {"umr-studio-local"}
    server = companion["mcpServers"]["umr-studio-local"]
    assert server["command"] == "python"
    assert server["cwd"] == "."
    assert server["args"][-1] == "scripts/umr_mcp_server.py"
    assert (PLUGIN_ROOT / "scripts" / "verify_workflow.ps1").is_file()

    portable = json.loads((PLUGIN_ROOT / "plugin.json").read_text(encoding="utf-8"))
    assert portable["$schema"].endswith("/plugin.schema.json")
    assert portable["name"] == "umr-studio"
    assert portable["version"] == manifest["version"]
    assert portable["extensions"]["com.openai"]["interface"]["displayName"] == "UMR Studio"
    portable_mcp = json.loads((PLUGIN_ROOT / "mcp.json").read_text(encoding="utf-8"))
    assert portable_mcp["$schema"].endswith("/mcp.schema.json")
    portable_server = portable_mcp["mcpServers"]["umr-studio-local"]
    assert portable_server["type"] == "stdio"
    assert portable_server["command"] == "python"
    assert portable_server["args"][-1] == "${PLUGIN_ROOT}/scripts/umr_mcp_server.py"

    marketplace = json.loads((PLUGIN_ROOT.parent.parent / ".agents" / "plugins" / "marketplace.json").read_text(encoding="utf-8"))
    assert marketplace["name"] == "umr-local"
    assert marketplace["plugins"][0]["name"] == "umr-studio"
    assert marketplace["plugins"][0]["source"]["path"] == "./plugins/umr-studio"


def test_every_skill_has_valid_frontmatter_and_no_todo_placeholder() -> None:
    skills = sorted(path for path in (PLUGIN_ROOT / "skills").iterdir() if path.is_dir())
    assert {path.name for path in skills} == {
        "umr-reference-review",
        "umr-model-build",
        "umr-texture-surface",
        "umr-rig-animation",
        "umr-gameplay-effects",
        "umr-visual-release-qa",
    }
    for skill in skills:
        metadata = frontmatter(skill / "SKILL.md")
        assert metadata["name"] == skill.name
        assert SKILL_NAME.fullmatch(metadata["name"])
        assert len(metadata["description"]) <= 1024
        assert "[TODO:" not in (skill / "SKILL.md").read_text(encoding="utf-8")
        interface = (skill / "agents" / "openai.yaml").read_text(encoding="utf-8")
        assert "short_description:" in interface


def test_mcp_evaluations_have_ten_complete_pairs() -> None:
    evaluation = ET.parse(PLUGIN_ROOT / "tests" / "mcp-evaluations.xml").getroot()
    pairs = evaluation.findall("qa_pair")
    assert evaluation.tag == "evaluation"
    assert len(pairs) == 10
    assert all(pair.findtext("question", "").strip() and pair.findtext("answer", "").strip() for pair in pairs)
