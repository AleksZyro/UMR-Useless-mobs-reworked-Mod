import json
import re
from pathlib import Path

import numpy as np
import pytest
from PIL import Image

from tools.mob_tripo.minecraft_native_ocelot import (
    OCELOT_BONES,
    OCELOT_SOURCE_BONES,
    build_source,
    classify_from_metadata,
)
from tools.mob_tripo.rigid_cuboid_runtime import build_grouped_bbmodel, load_rigid_cuboid_bbmodel
from tools.mob_tripo.render_cuboid_contact_sheet import render_contact_sheet
from tools.mob_tripo.weighted_runtime import decode_umskin1, encode_umskin1


def test_ocelot_is_rigid_separated_and_authored_toward_negative_z(tmp_path: Path):
    source = tmp_path / "ocelot.bbmodel"
    build_source(source)
    rig = load_rigid_cuboid_bbmodel(source, "ocelot", OCELOT_BONES, classify_from_metadata)
    names = rig.bone_names
    assert len(names) == 26
    np.testing.assert_allclose(rig.weights[:, 0], 1.0)
    np.testing.assert_allclose(rig.weights[:, 1:], 0.0)

    head = rig.positions[rig.bone_indices[:, 0] == names.index("head")]
    tail = rig.positions[rig.bone_indices[:, 0] == names.index("tail_tip")]
    assert head[:, 2].mean() < -10.0
    assert tail[:, 2].mean() > 12.0


def test_export_centres_collision_body_not_the_cosmetic_tail(tmp_path):
    source = tmp_path / "ocelot.bbmodel"
    build_source(source)
    rig = load_rigid_cuboid_bbmodel(source, "ocelot", OCELOT_BONES, classify_from_metadata)
    body = rig.positions[[not rig.bone_names[i].startswith("tail_")
                          for i in rig.bone_indices[:, 0]]]
    np.testing.assert_allclose((body.min(axis=0) + body.max(axis=0))[[0, 2]], 0.0, atol=1e-5)
    # Preserve approved anatomy/size, rather than making the whole animal tiny.
    np.testing.assert_allclose((body.max(axis=0) - body.min(axis=0)) / 16,
                              [0.57375, 1.115625, 1.579375], atol=1e-5)
    root = Path(__file__).resolve().parents[3]
    registry = (root / "src/main/java/com/Momik/usless_mobs/registry/ModEntities.java").read_text()
    width, height = map(float, re.search(
        r'ENTITY_TYPES.register\("living_ocelot"[\s\S]*?\.sized\(([0-9.]+)F, ([0-9.]+)F\)', registry).groups())
    # A square collision box must contain the static body at every yaw.
    assert 2 * np.hypot(body[:, 0], body[:, 2]).max() / 16 <= width
    assert (24 - body[:, 1].min()) / 16 <= height


def test_tail_length_cannot_move_body_or_any_joint_pivot(tmp_path):
    source = tmp_path / "ocelot.bbmodel"
    build_source(source)
    before = load_rigid_cuboid_bbmodel(source, "ocelot", OCELOT_BONES, classify_from_metadata)
    document = json.loads(source.read_text())
    for element in document["elements"]:
        if element["rig_bone"] == "tail_tip_end":
            element["to"][2] += 10
    source.write_text(json.dumps(document))
    after = load_rigid_cuboid_bbmodel(source, "ocelot", OCELOT_BONES, classify_from_metadata)
    body = [not before.bone_names[i].startswith("tail_") for i in before.bone_indices[:, 0]]
    np.testing.assert_array_equal(after.positions[body], before.positions[body])
    np.testing.assert_array_equal(after.pivots, before.pivots)


def test_archived_body_frame_candidate_retains_geometry_after_uv_fix(tmp_path):
    root = Path(__file__).resolve().parents[3]
    source = tmp_path / "source.bbmodel"
    build_source(source)
    rig = load_rigid_cuboid_bbmodel(source, "ocelot", OCELOT_BONES, classify_from_metadata)
    candidate = root / "Modelle/Exports/ocelot_v2/body_frame_candidate/ocelot.skinmesh"
    # Historical review evidence retains its original UV bug. Do not overwrite
    # an old screenshot's input just to keep byte-for-byte export tests green.
    before = decode_umskin1(candidate.read_bytes())
    after = decode_umskin1(encode_umskin1(rig))
    assert before.bone_names == after.bone_names
    for field in ('positions', 'pivots', 'parents', 'triangles', 'bone_indices', 'weights'):
        np.testing.assert_array_equal(getattr(before, field), getattr(after, field))
    assert not np.array_equal(before.uvs, after.uvs)


@pytest.mark.parametrize("bad_bones", [[], "head", ["missing"], ["root"]])
def test_invalid_collision_center_metadata_is_rejected(tmp_path, bad_bones):
    source = tmp_path / "ocelot.bbmodel"
    build_source(source)
    document = json.loads(source.read_text())
    document["umr_center_bones"] = bad_bones
    source.write_text(json.dumps(document))
    with pytest.raises(ValueError, match="umr_center_bones"):
        load_rigid_cuboid_bbmodel(source, "ocelot", OCELOT_BONES, classify_from_metadata)


def test_ocelot_source_has_independent_ears_leg_links_jaw_and_tail(tmp_path: Path):
    source = tmp_path / "ocelot.bbmodel"
    build_source(source)
    document = json.loads(source.read_text(encoding="utf-8"))
    owners = {element["rig_bone"] for element in document["elements"]}
    required = {
        "jaw", "ear_left", "ear_right",
        "front_upper_left", "front_lower_left", "front_paw_left",
        "front_upper_right", "front_lower_right", "front_paw_right",
        "hind_thigh_left", "hind_shin_left", "hind_paw_left",
        "hind_thigh_right", "hind_shin_right", "hind_paw_right",
        "tail_base", "tail_mid", "tail_curve", "tail_tip", "tail_tip_end",
    }
    assert required <= owners
    names = {element["name"] for element in document["elements"]}
    assert {f"whisker_{side}_{index}" for side in ("left", "right") for index in range(3)} <= names
    assert {f"ear_{side}_{section}" for side in ("left", "right")
            for section in ("base", "middle", "tip", "inner")} <= names


def test_ocelot_high_quality_contract(tmp_path: Path):
    source = tmp_path / "ocelot.bbmodel"
    build_source(source)
    document = json.loads(source.read_text(encoding="utf-8"))
    elements = {element["name"]: element for element in document["elements"]}

    assert document["resolution"] == {"width": 64, "height": 64}
    assert 220 <= len(elements) <= 300

    head = elements["head"]
    head_width = head["to"][0] - head["from"][0]
    head_height = head["to"][1] - head["from"][1]
    face_width = elements["cheek_right"]["to"][0] - elements["cheek_left"]["from"][0]
    body_length = elements["pelvis_mass"]["to"][2] - elements["chest_mass"]["from"][2]
    assert head_width <= 5.0
    assert head_height <= 4.6
    assert face_width <= 5.4
    assert body_length >= 15.5
    assert head_width / body_length < 0.38

    chest_width = elements["chest_mass"]["to"][0] - elements["chest_mass"]["from"][0]
    waist_width = elements["waist_mass"]["to"][0] - elements["waist_mass"]["from"][0]
    pelvis_width = elements["pelvis_mass"]["to"][0] - elements["pelvis_mass"]["from"][0]
    assert chest_width >= waist_width * 1.18
    assert pelvis_width >= waist_width * 1.12

    front_lower_width = elements["front_left_lower"]["to"][0] - elements["front_left_lower"]["from"][0]
    front_paw_width = elements["front_left_paw"]["to"][0] - elements["front_left_paw"]["from"][0]
    assert front_paw_width >= front_lower_width * 1.28

    required_detail = {
        "brow_left", "brow_right", "nose_bridge", "chin",
        "chest_ruff_left", "chest_ruff_right", "shoulder_blade_left", "shoulder_blade_right",
        "waist_mass", "pelvis_mass", "belly_front", "belly_rear",
        "tail_ring_0", "tail_ring_1", "tail_ring_2", "tail_ring_3", "tail_ring_4",
    }
    assert required_detail <= elements.keys()

    texture_source = document["textures"][0]["source"].split(",", 1)[1]
    texture_path = tmp_path / "ocelot.png"
    import base64
    texture_path.write_bytes(base64.b64decode(texture_source))
    with Image.open(texture_path) as image:
        assert image.size == (64, 64)
        assert len(set(image.convert("RGBA").getdata())) >= 22


def test_ocelot_uses_five_rigid_tail_links_and_anatomical_leg_taper(tmp_path: Path):
    source = tmp_path / "ocelot.bbmodel"
    build_source(source)
    document = json.loads(source.read_text(encoding="utf-8"))
    elements = {element["name"]: element for element in document["elements"]}
    bone_names = [name for name, _parent, _pivot in OCELOT_BONES]
    assert bone_names[-5:] == ["tail_base", "tail_mid", "tail_curve", "tail_tip", "tail_tip_end"]

    for region in ("front", "hind"):
        for side in ("left", "right"):
            upper = elements[f"{region}_{side}_upper"]
            lower = elements[f"{region}_{side}_lower"]
            paw = elements[f"{region}_{side}_paw"]
            upper_depth = upper["to"][2] - upper["from"][2]
            lower_depth = lower["to"][2] - lower["from"][2]
            paw_depth = paw["to"][2] - paw["from"][2]
            assert upper_depth > lower_depth
            assert paw_depth > lower_depth


def test_ocelot_leg_links_overlap_at_pivots_so_motion_never_opens_air_gaps(tmp_path: Path):
    source = tmp_path / "ocelot.bbmodel"
    build_source(source)
    elements = {element["name"]: element for element in json.loads(source.read_text())["elements"]}
    for region in ("front", "hind"):
        for side in ("left", "right"):
            upper = elements[f"{region}_{side}_upper"]
            lower = elements[f"{region}_{side}_lower"]
            paw = elements[f"{region}_{side}_paw"]
            assert lower["to"][1] - upper["from"][1] >= 0.5
            assert paw["to"][1] - lower["from"][1] >= 0.5


@pytest.mark.parametrize("region", ["front", "hind"])
@pytest.mark.parametrize("side", ["left", "right"])
@pytest.mark.parametrize("link,parent_link", [("lower", "upper"), ("paw", "lower")])
def test_exported_leg_pivot_lies_inside_both_joining_cuboids(tmp_path, region, side, link, parent_link):
    source = tmp_path / "ocelot.bbmodel"
    build_source(source)
    rig = load_rigid_cuboid_bbmodel(source, "ocelot", OCELOT_BONES, classify_from_metadata)
    elements = {e["name"]: e for e in json.loads(source.read_text())["elements"]}
    child = elements[f"{region}_{side}_{link}"]
    parent = elements[f"{region}_{side}_{parent_link}"]
    # Reconstruct the same source -> runtime frame from geometry, not bone data.
    body_parts = [e for e in elements.values() if not e["rig_bone"].startswith("tail_")]
    center_z = (min(e["from"][2] for e in body_parts)
                + max(e["to"][2] for e in body_parts)) / 2
    pivot = rig.pivots[rig.bone_names.index(child["rig_bone"])]
    for part in (child, parent):
        low = np.array([part["from"][0], 24 - part["to"][1], part["from"][2] - center_z])
        high = np.array([part["to"][0], 24 - part["from"][1], part["to"][2] - center_z])
        assert np.all(pivot >= low - 1e-5) and np.all(pivot <= high + 1e-5), (part["name"], pivot, low, high)


def test_ocelot_renderer_uses_native_palette_and_corrected_runtime_yaw():
    root = Path(__file__).resolve().parents[3]
    renderer = (root / "src/main/java/com/Momik/usless_mobs/client/LivingOcelotRenderer.java").read_text()
    layers = (root / "src/main/java/com/Momik/usless_mobs/client/CustomMobModelLayers.java").read_text()
    mesh_layer = (root / "src/main/java/com/Momik/usless_mobs/client/ExactMobMeshLayer.java").read_text()
    assert "OCELOT_MINECRAFT_NATIVE_TEXTURE" in renderer
    assert 'texture("textures/entity/custom3d/minecraft_native/ocelot.png")' in layers
    assert "case OCELOT, ROOTED_HUSK -> 0F" in mesh_layer


def test_ocelot_anatomical_front_tracks_entity_forward_at_all_headings(tmp_path):
    source = tmp_path / "ocelot.bbmodel"
    build_source(source)
    rig = load_rigid_cuboid_bbmodel(source, "ocelot", OCELOT_BONES, classify_from_metadata)
    head = rig.positions[rig.bone_indices[:, 0] == rig.bone_names.index("head")].mean(axis=0)
    tail = rig.positions[rig.bone_indices[:, 0] == rig.bone_names.index("tail_tip_end")].mean(axis=0)
    front = np.array([0., 0., np.sign(head[2] - tail[2])])
    root = Path(__file__).resolve().parents[3]
    layer = (root / "src/main/java/com/Momik/usless_mobs/client/ExactMobMeshLayer.java").read_text()
    switch = layer.split("float modelYaw = switch", 1)[1].split("};", 1)[0]
    model_yaw = 0.
    for cases, angle in re.findall(r"case ([A-Z_, ]+) -> ([0-9.]+)F", switch):
        if "OCELOT" in cases.split(", "):
            model_yaw = float(angle)
    def rotation(degrees):
        c, s = np.cos(np.deg2rad(degrees)), np.sin(np.deg2rad(degrees))
        return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])
    for yaw in (0, 90, 180, 210, 270):
        actual = rotation(180 - yaw) @ np.diag([-1., -1., 1.]) @ rotation(model_yaw) @ front
        expected = np.array([-np.sin(np.deg2rad(yaw)), 0, np.cos(np.deg2rad(yaw))])
        assert actual @ expected > 0.999, (yaw, actual, expected)


def test_blockbench_review_retains_authored_joint_heights(tmp_path):
    source, review = tmp_path / "source.bbmodel", tmp_path / "review.bbmodel"
    build_source(source)
    build_grouped_bbmodel(source, review, OCELOT_BONES, classify_from_metadata)
    document = json.loads(review.read_text())
    def groups(children):
        for child in children:
            if isinstance(child, dict):
                yield child
                yield from groups(child["children"])
    origins = {group["name"]: group["origin"] for group in groups(document["outliner"])}
    for name, _, pivot in OCELOT_SOURCE_BONES:
        np.testing.assert_allclose(origins[name], pivot, atol=1e-6)


def test_ocelot_headless_contact_sheet_is_visible(tmp_path: Path):
    source = tmp_path / "ocelot.bbmodel"
    output = tmp_path / "ocelot_contact.png"
    build_source(source)
    render_contact_sheet(source, output)
    with Image.open(output) as image:
        assert image.size == (1600, 560)
        assert len(set(image.convert("RGBA").getdata())) >= 20
