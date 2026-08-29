from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
CLIENT = ROOT / "src/main/java/com/Momik/usless_mobs/client"


def _source(name: str) -> str:
    return (CLIENT / name).read_text(encoding="utf-8")


def test_exact_hurt_pose_is_bounded_family_specific_and_skips_death():
    source = _source("ExactHurtPose.java")

    assert "entity.isDeadOrDying()" in source
    assert "Mth.clamp((entity.hurtTime - partialTicks) /" in source
    assert "case LIVING_BOSS, POLAR_BEAR, OCELOT" in source
    assert "case WEB_CAVE_SPIDER" in source
    assert "case OCTOPUS, SQUID, GLOW_SQUID, AXOLOTL" in source
    assert "case FROST_STRAY, CORAL_DROWNED, WITCH_BOSS, ROOTED_HUSK" in source
    assert "case LIVING_BAT" in source


def test_exact_mesh_held_items_and_allay_share_the_hurt_pose():
    mesh_layer = _source("ExactMobMeshLayer.java")
    held_layer = _source("ExactHeldItemLayer.java")
    allay_layer = _source("HelpingAllayExactLayer.java")

    assert mesh_layer.count("ExactHurtPose.apply(") == 1
    assert held_layer.count("ExactHurtPose.apply(") == 1
    assert held_layer.count("ExactHurtPose.applyHelpingAllay(") == 1
    assert allay_layer.count("ExactHurtPose.applyHelpingAllay(") == 1


def test_hurt_pose_stays_outside_mesh_vertex_loops_and_allocates_no_vectors():
    mesh_layer = _source("ExactMobMeshLayer.java")
    hurt_pose = _source("ExactHurtPose.java")
    loop_start = mesh_layer.index("for (String bone :")
    loop_end = mesh_layer.index("poseStack.popPose();", loop_start)

    assert "ExactHurtPose" not in mesh_layer[loop_start:loop_end]
    assert "new Vector" not in hurt_pose
    assert "Minecraft.getInstance" not in hurt_pose
