from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
JAVA_ROOT = ROOT / "src/main/java/com/Momik/usless_mobs/client"
ENTITY_ROOT = ROOT / "src/main/java/com/Momik/usless_mobs/entity"


def _source(name: str) -> str:
    return (JAVA_ROOT / name).read_text(encoding="utf-8")


def test_weighted_loader_validates_format_and_has_no_inner_loop_allocations():
    source = _source("ExactWeightedMobMesh.java")

    assert "new byte[]{'U', 'M', 'S', 'K', 'I', 'N', '1', 0}" in source
    assert "MAX_INFLUENCES = 4" in source
    assert "Math.abs(weightSum - 1.0F) > 0.0001F" in source
    assert "static ExactWeightedMobMesh load(" in source
    assert "void render(" in source
    render_loop = source[source.index("for (int triangle = 0;") :]
    assert "new Vector" not in render_loop
    assert "new Matrix" not in render_loop
