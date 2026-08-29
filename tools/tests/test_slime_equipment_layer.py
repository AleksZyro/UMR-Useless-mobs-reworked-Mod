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
