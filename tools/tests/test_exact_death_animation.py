from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
CLIENT = ROOT / "src/main/java/com/Momik/usless_mobs/client"


def _source(name: str) -> str:
    return (CLIENT / name).read_text(encoding="utf-8")


def test_exact_death_pose_is_bounded_and_family_specific():
    source = _source("ExactDeathPose.java")

    assert "Mth.clamp((entity.deathTime + partialTicks) / 20.0F" in source
    assert "progress * progress * (3.0F - 2.0F * progress)" in source
    assert "case LIVING_BOSS, POLAR_BEAR, OCELOT" in source
    assert "case WEB_CAVE_SPIDER" in source
    assert "case OCTOPUS, SQUID, GLOW_SQUID, AXOLOTL" in source
    assert "case FROST_STRAY, CORAL_DROWNED, WITCH_BOSS, ROOTED_HUSK" in source
    assert "case LIVING_BAT" in source
    assert "dropAllDeathLoot" not in source
    assert "dropCustomDeathLoot" not in source


def test_exact_mesh_and_held_items_share_the_same_death_pose():
    mesh_layer = _source("ExactMobMeshLayer.java")
    held_layer = _source("ExactHeldItemLayer.java")
    allay_layer = _source("HelpingAllayExactLayer.java")

    assert mesh_layer.count("ExactDeathPose.apply(") == 1
    assert held_layer.count("ExactDeathPose.apply(") == 1
    assert held_layer.count("ExactDeathPose.applyHelpingAllay(") == 1
    assert allay_layer.count("ExactDeathPose.applyHelpingAllay(") == 1

    for source in (mesh_layer, held_layer, allay_layer):
        assert "partialTicks" in source


def test_death_pose_does_not_add_per_vertex_or_far_distance_work():
    mesh_layer = _source("ExactMobMeshLayer.java")
    death_pose = _source("ExactDeathPose.java")

    loop_start = mesh_layer.index("for (String bone :")
    loop_end = mesh_layer.index("poseStack.popPose();", loop_start)
    assert "ExactDeathPose" not in mesh_layer[loop_start:loop_end]
    assert "new Vector" not in death_pose
    assert "Minecraft.getInstance" not in death_pose
