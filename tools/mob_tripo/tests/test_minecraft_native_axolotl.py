import base64
import json
import re
from pathlib import Path

import numpy as np
from PIL import Image

from tools.mob_tripo.minecraft_native_axolotl import AXOLOTL_BONES, build_source
from tools.mob_tripo.rigid_cuboid_runtime import load_rigid_cuboid_bbmodel
from tools.mob_tripo.weighted_pose_audit import decode_umskin1


def _document(tmp_path: Path) -> dict:
    source = tmp_path / "axolotl.bbmodel"
    build_source(source)
    return json.loads(source.read_text(encoding="utf-8"))


def test_axolotl_v2_is_rigid_detailed_and_faces_positive_z(tmp_path: Path):
    source = tmp_path / "axolotl.bbmodel"
    build_source(source)
    rig = load_rigid_cuboid_bbmodel(source, "axolotl", AXOLOTL_BONES,
                                    lambda _center: (_ for _ in ()).throw(ValueError()))
    assert len(rig.bone_names) == 24
    assert 150 <= len(json.loads(source.read_text())["elements"]) <= 240
    np.testing.assert_allclose(rig.weights[:, 0], 1.0)
    np.testing.assert_allclose(rig.weights[:, 1:], 0.0)
    head = rig.positions[rig.bone_indices[:, 0] == rig.bone_names.index("head")]
    tail = rig.positions[rig.bone_indices[:, 0] == rig.bone_names.index("tail_tip")]
    assert head[:, 2].mean() > 5.0
    assert tail[:, 2].mean() < -10.0


def test_axolotl_v2_head_is_not_flattened_and_all_appendages_are_independent(tmp_path: Path):
    document = _document(tmp_path)
    elements = {element["name"]: element for element in document["elements"]}
    head = elements["head_core"]
    width = head["to"][0] - head["from"][0]
    height = head["to"][1] - head["from"][1]
    depth = head["to"][2] - head["from"][2]
    assert height >= 5.5
    assert depth >= 4.5
    assert width / height <= 1.65
    owners = {element["rig_bone"] for element in document["elements"]}
    assert {name for name, _parent, _pivot in AXOLOTL_BONES} <= owners | {"root"}


def test_axolotl_v2_uses_padded_64px_palette_and_joint_overlap(tmp_path: Path):
    document = _document(tmp_path)
    assert document["resolution"] == {"width": 64, "height": 64}
    texture = base64.b64decode(document["textures"][0]["source"].split(",", 1)[1])
    path = tmp_path / "axolotl.png"
    path.write_bytes(texture)
    with Image.open(path) as image:
        assert image.size == (64, 64)
        assert len(set(image.convert("RGBA").getdata())) >= 20
    elements = {element["name"]: element for element in document["elements"]}
    for region in ("front", "rear"):
        for side in ("left", "right"):
            upper = elements[f"{region}_{side}_upper"]
            lower = elements[f"{region}_{side}_lower"]
            paw = elements[f"{region}_{side}_paw"]
            assert lower["to"][1] - upper["from"][1] >= 0.35
            assert paw["to"][1] - lower["from"][1] >= 0.35


def test_axolotl_renderer_uses_minecraft_native_v2_texture():
    root = Path(__file__).resolve().parents[3]
    renderer = (root / "src/main/java/com/Momik/usless_mobs/client/LivingAxolotlRenderer.java").read_text()
    layers = (root / "src/main/java/com/Momik/usless_mobs/client/CustomMobModelLayers.java").read_text()
    assert "AXOLOTL_MINECRAFT_NATIVE_TEXTURE, weightedRig" in renderer
    assert 'texture("textures/entity/custom3d/minecraft_native/axolotl.png")' in layers


def test_active_axolotl_v2_skinmesh_fits_registered_hitbox():
    root = Path(__file__).resolve().parents[3]
    rig = decode_umskin1((root / "src/main/resources/assets/usless_mobs/meshes/entity/custom3d/weighted/axolotl.skinmesh").read_bytes())
    registry = (root / "src/main/java/com/Momik/usless_mobs/registry/ModEntities.java").read_text()
    match = re.search(r'ENTITY_TYPES\.register\("living_axolotl"[\s\S]*?\.sized\(([0-9.]+)F, ([0-9.]+)F\)', registry)
    assert match is not None
    width, height = map(float, match.groups())
    minimum, maximum = rig.positions.min(axis=0), rig.positions.max(axis=0)
    assert max(abs(minimum[0]), abs(maximum[0]), abs(minimum[2]), abs(maximum[2])) / 16 <= width / 2
    assert (24 - minimum[1]) / 16 <= height
    assert maximum[1] <= 24.01
