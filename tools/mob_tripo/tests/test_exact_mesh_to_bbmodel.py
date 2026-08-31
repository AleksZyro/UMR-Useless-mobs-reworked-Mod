from __future__ import annotations

from pathlib import Path
import tempfile

from PIL import Image

from tools.mob_tripo import exact_mesh_to_bbmodel as exporter


build_document = exporter.build_document


def _part(pivot=(0.0, 8.0, 0.0)):
    return {
        "pivot": pivot,
        "faces": [(
            ((0.0, 0.0, 0.0), (0.0, 0.0)),
            ((1.0, 0.0, 0.0), (1.0, 0.0)),
            ((0.0, 1.0, 0.0), (0.0, 1.0)),
        )],
    }


def _elements_by_type(document, element_type):
    return [element for element in document["elements"] if element["type"] == element_type]


def test_exact_preview_preserves_faces_uvs_and_has_no_cubes():
    parts = {
        "body": _part(), "head": _part(), "right_arm": _part(),
        "left_arm": _part(), "right_leg": _part(), "left_leg": _part(),
    }
    with tempfile.TemporaryDirectory() as temp:
        texture = Path(temp) / "texture.png"
        Image.new("RGBA", (16, 8), (255, 255, 255, 255)).save(texture)
        document = build_document("frost_stray", parts, texture)

    meshes = _elements_by_type(document, "mesh")
    bones = _elements_by_type(document, "armature_bone")
    armatures = _elements_by_type(document, "armature")
    assert len(meshes) == 1
    assert len(armatures) == 1
    assert sum(len(element["faces"]) for element in meshes) == 6
    first_uvs = next(iter(meshes[0]["faces"].values()))["uv"].values()
    assert [0.0, 0.0] in first_uvs
    assert [16.0, 0.0] in first_uvs
    assert [0.0, 8.0] in first_uvs
    first_vertices = list(meshes[0]["vertices"].values())
    assert [0.0, 24.0, 0.0] in first_vertices
    assert [0.0, 23.0, 0.0] in first_vertices
    names = [bone["name"] for bone in bones]
    assert names == [
        "root", "body", "head",
        "upper_arm_right", "lower_arm_right", "hand_right", "bow_anchor_right",
        "upper_arm_left", "lower_arm_left", "hand_left", "bow_anchor_left",
        "thigh_right", "shin_right", "foot_right",
        "thigh_left", "shin_left", "foot_left",
    ]
    assert document["outliner"][0]["uuid"] == armatures[0]["uuid"]
    assert document["outliner"][0]["children"][0] == meshes[0]["uuid"]
    assert meshes[0]["uuid"] in armatures[0]["children"]
    by_name = {bone["name"]: bone for bone in bones}
    assert by_name["body"]["vertex_weights"]
    assert by_name["head"]["vertex_weights"]
    assert by_name["upper_arm_right"]["vertex_weights"]
    assert by_name["lower_arm_right"]["uuid"] in by_name["upper_arm_right"]["children"]
    assert by_name["hand_right"]["uuid"] in by_name["lower_arm_right"]["children"]
    assert by_name["bow_anchor_right"]["uuid"] in by_name["hand_right"]["children"]
    assert by_name["bow_anchor_left"]["uuid"] in by_name["hand_left"]["children"]
    assert by_name["bow_anchor_right"]["origin"] != by_name["upper_arm_right"]["origin"]
    assert document["animations"] == []


def test_spider_and_allay_have_anatomical_hierarchy_before_animation():
    with tempfile.TemporaryDirectory() as temp:
        texture = Path(temp) / "texture.png"
        Image.new("RGBA", (8, 8), (255, 255, 255, 255)).save(texture)

        spider = {"body": _part(), **{f"web_leg_{index}": _part() for index in range(8)}}
        spider_doc = build_document("web_cave_spider", spider, texture)
        spider_names = [bone["name"] for bone in _elements_by_type(spider_doc, "armature_bone")]
        assert spider_names == ["root", "body", *[f"web_leg_{index}" for index in range(8)]]

        allay = {
            name: _part() for name in (
                "body", "head", "right_arm", "left_arm", "right_wing", "right_wing_tip",
                "left_wing", "left_wing_tip", "soul_core",
            )
        }
        allay_doc = build_document("helping_allay", allay, texture)
        bones = _elements_by_type(allay_doc, "armature_bone")
        by_name = {bone["name"]: bone for bone in bones}
        assert by_name["right_wing_tip"]["uuid"] in by_name["right_wing"]["children"]
        assert by_name["left_wing_tip"]["uuid"] in by_name["left_wing"]["children"]
        assert "item_anchor" in by_name
        assert by_name["item_anchor"]["origin"] == [0.5, 23.13, 0.0]
        assert by_name["item_anchor"]["origin"] != by_name["right_arm"]["origin"]
        assert allay_doc["animations"] == []


def test_coincident_seam_vertices_receive_identical_blended_weights():
    def translated(dx):
        part = _part()
        part["faces"][0] = tuple(((position[0] + dx, position[1], position[2]), uv) for position, uv in part["faces"][0])
        return part

    body = _part()
    arm = _part()
    arm["faces"][0] = (
        ((0.0, 0.0, 0.0), (0.5, 0.5)),
        ((-1.0, 0.0, 0.0), (0.0, 0.5)),
        ((0.0, 1.0, 0.0), (0.5, 0.0)),
    )
    parts = {
        "body": body, "head": translated(10), "right_arm": arm,
        "left_arm": translated(20), "right_leg": translated(30), "left_leg": translated(40),
    }
    with tempfile.TemporaryDirectory() as temp:
        texture = Path(temp) / "texture.png"
        Image.new("RGBA", (16, 16), (255, 255, 255, 255)).save(texture)
        document = build_document("frost_stray", parts, texture)

    mesh = _elements_by_type(document, "mesh")[0]
    bones = _elements_by_type(document, "armature_bone")
    seam_vertices = [key for key, value in mesh["vertices"].items() if value == [0.0, 24.0, 0.0]]
    assert len(seam_vertices) == 2  # same position, different UVs
    weight_vectors = []
    for vertex in seam_vertices:
        suffix = f":{vertex}"
        vector = {bone["name"]: weight for bone in bones for key, weight in bone["vertex_weights"].items() if key.endswith(suffix)}
        weight_vectors.append(vector)
    assert weight_vectors == [{"body": 0.5, "upper_arm_right": 0.5}] * 2


def test_frost_stray_limb_weights_flow_across_independent_joint_chains():
    def vertical_part(x):
        return {
            "pivot": (x, 2.0, 0.0),
            "faces": [
                (((x, 0.0, 0.0), (0.0, 0.0)), ((x + 1.0, 0.0, 0.0), (1.0, 0.0)), ((x, 1.0, 0.0), (0.0, 1.0))),
                (((x, 5.0, 0.0), (0.0, 0.0)), ((x + 1.0, 5.0, 0.0), (1.0, 0.0)), ((x, 6.0, 0.0), (0.0, 1.0))),
                (((x, 10.0, 0.0), (0.0, 0.0)), ((x + 1.0, 10.0, 0.0), (1.0, 0.0)), ((x, 11.0, 0.0), (0.0, 1.0))),
            ],
        }

    parts = {
        "body": _part(), "head": _part(),
        "right_arm": vertical_part(10.0), "left_arm": vertical_part(-10.0),
        "right_leg": vertical_part(20.0), "left_leg": vertical_part(-20.0),
    }
    with tempfile.TemporaryDirectory() as temp:
        texture = Path(temp) / "texture.png"
        Image.new("RGBA", (16, 16), (255, 255, 255, 255)).save(texture)
        document = build_document("frost_stray", parts, texture)

    bones = _elements_by_type(document, "armature_bone")
    by_name = {bone["name"]: bone for bone in bones}
    assert by_name["upper_arm_right"]["vertex_weights"]
    assert by_name["lower_arm_right"]["vertex_weights"]
    assert by_name["hand_right"]["vertex_weights"]
    assert by_name["thigh_left"]["vertex_weights"]
    assert by_name["shin_left"]["vertex_weights"]
    assert by_name["foot_left"]["vertex_weights"]


def test_coral_drowned_uses_segmented_humanoid_chains_and_hand_anchor():
    parts = {
        "body": _part(), "head": _part(), "right_arm": _part(),
        "left_arm": _part(), "right_leg": _part(), "left_leg": _part(),
    }
    with tempfile.TemporaryDirectory() as temp:
        texture = Path(temp) / "texture.png"
        Image.new("RGBA", (16, 16), (255, 255, 255, 255)).save(texture)
        document = build_document("coral_drowned", parts, texture)

    bones = _elements_by_type(document, "armature_bone")
    by_name = {bone["name"]: bone for bone in bones}
    for name in (
        "upper_arm_right", "lower_arm_right", "hand_right",
        "upper_arm_left", "lower_arm_left", "hand_left",
        "thigh_right", "shin_right", "foot_right",
        "thigh_left", "shin_left", "foot_left",
    ):
        assert name in by_name
    assert by_name["item_anchor_right"]["uuid"] in by_name["hand_right"]["children"]
    assert by_name["item_anchor_left"]["uuid"] in by_name["hand_left"]["children"]
    assert by_name["item_anchor_right"]["origin"] != by_name["upper_arm_right"]["origin"]


def test_axolotl_layout_matches_its_positive_z_head_and_independent_appendages():
    assert hasattr(exporter, "_axolotl_bone_layout")
    _axolotl_bone_layout = exporter._axolotl_bone_layout
    bounds = ((-8.0, 15.0, -10.0), (8.0, 24.0, 10.0))
    layout = _axolotl_bone_layout(bounds)
    names = [name for name, _parent, _pivot in layout]

    assert names == [
        "root", "body", "head",
        "tail_base", "tail_mid", "tail_tip",
        "front_upper_left", "front_lower_left", "front_paw_left",
        "front_upper_right", "front_lower_right", "front_paw_right",
        "rear_upper_left", "rear_lower_left", "rear_paw_left",
        "rear_upper_right", "rear_lower_right", "rear_paw_right",
        "gill_upper_left", "gill_middle_left", "gill_lower_left",
        "gill_upper_right", "gill_middle_right", "gill_lower_right",
    ]
    by_name = {name: (parent, pivot) for name, parent, pivot in layout}
    assert by_name["head"][1][2] > by_name["body"][1][2]
    assert by_name["tail_base"][1][2] < by_name["body"][1][2]
    assert by_name["tail_tip"][1][2] < by_name["tail_mid"][1][2]
    assert by_name["front_upper_left"][0] == "body"
    assert by_name["front_lower_left"][0] == "front_upper_left"
    assert by_name["front_paw_left"][0] == "front_lower_left"
    assert by_name["gill_upper_left"][0] == "head"


def test_axolotl_weights_keep_head_tail_legs_and_gills_anatomically_separate():
    assert hasattr(exporter, "_axolotl_influences")
    _axolotl_influences = exporter._axolotl_influences
    bounds = ((-8.0, 15.0, -10.0), (8.0, 24.0, 10.0))

    head = _axolotl_influences((0.0, 19.0, 9.0), bounds)
    tail_tip = _axolotl_influences((0.0, 20.0, -9.8), bounds)
    front_left_paw = _axolotl_influences((-4.0, 23.8, 3.0), bounds)
    rear_right_paw = _axolotl_influences((4.0, 23.8, -2.0), bounds)
    upper_left_gill = _axolotl_influences((-7.0, 16.5, 4.5), bounds)
    lower_right_gill = _axolotl_influences((7.0, 20.5, 4.5), bounds)

    assert head == {"head": 1.0}
    assert tail_tip == {"tail_tip": 1.0}
    assert max(front_left_paw, key=front_left_paw.get) == "front_paw_left"
    assert max(rear_right_paw, key=rear_right_paw.get) == "rear_paw_right"
    assert max(upper_left_gill, key=upper_left_gill.get) == "gill_upper_left"
    assert max(lower_right_gill, key=lower_right_gill.get) == "gill_lower_right"
    for weights in (head, tail_tip, front_left_paw, rear_right_paw,
                    upper_left_gill, lower_right_gill):
        assert abs(sum(weights.values()) - 1.0) < 1.0e-7
