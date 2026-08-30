import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
REPORT_ROOT = ROOT / "src/main/resources/assets/usless_mobs/meshes/entity/custom3d"


def _active_reports() -> list[dict]:
    return [
        json.loads(path.read_text(encoding="utf-8"))
        for path in sorted(REPORT_ROOT.glob("*.report.json"))
    ]


def test_exact_runtime_meshes_stay_within_the_per_mob_triangle_budget():
    reports = _active_reports()

    offenders = {
        report["mob"]: report["output_triangles"]
        for report in reports
        if report["output_triangles"] > 110_000
    }
    assert offenders == {}


def test_exact_runtime_mesh_collection_stays_within_the_frame_budget():
    reports = _active_reports()

    assert sum(report["output_triangles"] for report in reports) <= 1_500_000


def test_performance_meshes_keep_4k_sources_but_ship_2k_runtime_textures():
    reports = _active_reports()

    assert reports
    assert all(report["texture_width"] == 4096 for report in reports)
    assert all(report["texture_height"] == 4096 for report in reports)
    assert all(report["source_texture_width"] == 4096 for report in reports)
    assert all(report["source_texture_height"] == 4096 for report in reports)
    assert all(report["runtime_texture_width"] == 2048 for report in reports)
    assert all(report["runtime_texture_height"] == 2048 for report in reports)


def test_exact_mesh_render_hot_path_reuses_vector_scratch_space():
    source = (ROOT / "src/main/java/com/Momik/usless_mobs/client/ExactMobMesh.java").read_text(
        encoding="utf-8"
    )
    render_hot_path = source[
        source.index("void renderBone(") : source.index("private static void deformBatVertex(")
    ]

    assert "private final RenderScratch renderScratch = new RenderScratch();" in source
    assert "new Vector3f" not in render_hot_path


def test_exact_mesh_bone_pivot_lookup_does_not_copy_per_frame():
    source = (ROOT / "src/main/java/com/Momik/usless_mobs/client/ExactMobMesh.java").read_text(
        encoding="utf-8"
    )
    pivot_lookup = source[source.index("Vector3f pivot(") : source.index("void renderBone(")]

    assert "return part.pivot();" in pivot_lookup
    assert "new Vector3f" not in pivot_lookup


def test_weighted_far_lod_reuses_the_rest_pose_without_cpu_skinning():
    mesh = (ROOT / "src/main/java/com/Momik/usless_mobs/client/ExactWeightedMobMesh.java").read_text(
        encoding="utf-8"
    )
    rig = (ROOT / "src/main/java/com/Momik/usless_mobs/client/ExactWeightedRig.java").read_text(
        encoding="utf-8"
    )
    layer = (ROOT / "src/main/java/com/Momik/usless_mobs/client/ExactMobMeshLayer.java").read_text(
        encoding="utf-8"
    )

    assert "private final float[] restVertices;" in mesh
    assert "void renderRestPose(" in mesh
    rest_render = mesh[
        mesh.index("void renderRestPose(") : mesh.index("private void renderPositions(")
    ]
    assert "skinAllVertices" not in rest_render
    assert "this.restVertices" in rest_render
    assert "void renderRestPose(" in rig
    assert "this.mesh.renderRestPose(" in rig
    assert "this.weightedRig.renderRestPose(" in layer
    far_branch = layer[
        layer.index("if (this.weightedRig != null)") : layer.index("if (usesRigidRootAnimation())")
    ]
    assert "this.weightedRig.reset();" not in far_branch
    assert "this.weightedRig.renderRestPose(" in far_branch
    assert "this.weightedRig.render(" in far_branch
