from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
LAYER = ROOT / "src/main/java/com/Momik/usless_mobs/client/SlimeEquipmentLayer.java"


def test_equipment_does_not_orbit_or_use_time_based_rotation():
    source = LAYER.read_text(encoding="utf-8")
    assert "ageInTicks + partialTicks" not in source
    assert "yaw +" not in source
    assert "rotationDegrees(yawDegrees)" not in source


def test_armor_and_weapon_use_separate_body_anchors():
    source = LAYER.read_text(encoding="utf-8")
    assert "renderArmorBadge(" in source
    assert "renderHeldWeapon(" in source
    assert "ItemDisplayContext.FIXED" in source
    assert "ItemDisplayContext.THIRD_PERSON_RIGHT_HAND" in source


def test_visual_scale_accounts_for_slime_size_without_growing_unbounded():
    source = LAYER.read_text(encoding="utf-8")
    assert "equipmentScale(Slime slime)" in source
    assert "Mth.clamp" in source
    assert "slime.getSize()" in source


def test_vertical_anchors_follow_the_inverted_entity_render_axis():
    source = LAYER.read_text(encoding="utf-8")
    assert "helmet, 0.0F, 0.92F, -0.25F" in source
    assert "chest, 0.0F, 1.08F, -0.25F" in source
    assert "legs, 0.0F, 1.24F, -0.25F" in source
    assert "feet, 0.0F, 1.40F, -0.25F" in source
    assert "mainhand, 0.54F, 1.12F, -0.20F" in source
    assert "0.32F, 0.38F" in source
