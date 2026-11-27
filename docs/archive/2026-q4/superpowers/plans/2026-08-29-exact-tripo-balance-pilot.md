# Exact Tripo Balance Pilot Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Replace the complete Armor of Balance set and one representative Balance weapon with UV-faithful Tripo meshes that animate correctly on the player and render correctly in every item context.

**Architecture:** A strict source contract rejects geometry-only or untextured exports before conversion. A deterministic Python exporter reuses the proven `UMMESH1` triangle format, assigns armor vertices to humanoid regions without changing source UVs, and emits Blockbench QA files. Focused Java loaders render cached armor and item meshes while applying vanilla player-part poses and explicit item display transforms.

**Tech Stack:** Python 3, NumPy, Pillow, GLB 2.0, UMMESH1, Blockbench mesh projects, Java 17, Forge 1.20.1, Mojang rendering API, JUnit/pytest-style project tests, Gradle.

---

## File map

- `tools/armor_graphics/exact_asset_contract.py`: inspect GLB structure, UVs, embedded texture, source hash, and admissibility.
- `tools/armor_graphics/exact_armor_runtime.py`: normalize, segment, validate, and export exact armor meshes.
- `tools/armor_graphics/exact_weapon_runtime.py`: normalize and export one rigid held-item mesh plus display metadata.
- `tools/armor_graphics/tests/test_exact_asset_contract.py`: source rejection and acceptance contracts.
- `tools/armor_graphics/tests/test_exact_armor_runtime.py`: source-fidelity, bone, seam, and deterministic-output contracts.
- `tools/armor_graphics/tests/test_exact_weapon_runtime.py`: rigid mesh and display-context contracts.
- `src/main/java/com/Momik/usless_mobs/client/ExactArmorMesh.java`: cached UMMESH1 loader and per-bone triangle renderer.
- `src/main/java/com/Momik/usless_mobs/client/ExactTripoArmorModel.java`: `HumanoidModel` bridge applying copied vanilla body-part poses.
- `src/main/java/com/Momik/usless_mobs/client/ExactItemMesh.java`: cached rigid item-mesh loader.
- `src/main/java/com/Momik/usless_mobs/client/ExactMeshItemRenderer.java`: GUI, ground, fixed, and first-/third-person rendering.
- `src/main/java/com/Momik/usless_mobs/item/ExactMeshAxeItem.java`: Balance Axe client-renderer binding without changing gameplay values.
- `src/main/java/com/Momik/usless_mobs/item/ArmorOfBalanceItem.java`: replace the cube-model client hook with the exact model.
- `src/main/java/com/Momik/usless_mobs/registry/ModItems.java`: construct the Balance Axe through `ExactMeshAxeItem`.
- `src/main/resources/assets/usless_mobs/meshes/armor/armor_of_balance/`: four runtime meshes.
- `src/main/resources/assets/usless_mobs/textures/models/armor/exact/armor_of_balance/`: four UV-faithful textures.
- `src/main/resources/assets/usless_mobs/meshes/item/balance_axe.mesh`: pilot weapon mesh.
- `src/main/resources/assets/usless_mobs/textures/item/exact/balance_axe.png`: pilot weapon texture.
- `Modelle/Exports/armor_graphics_tripo/models/armor_of_balance/*/source_contract.json`: immutable source hashes and metrics.
- `Modelle/Exports/armor_graphics_tripo/models/armor_of_balance/*/exact_runtime_rig.bbmodel`: Blockbench QA projects.
- `Modelle/Exports/weapon_graphics_tripo/balance_axe/`: reference, source, contract, and QA project.

### Task 1: Enforce the textured-source gate

**Files:**
- Create: `tools/armor_graphics/exact_asset_contract.py`
- Create: `tools/armor_graphics/tests/test_exact_asset_contract.py`

- [ ] **Step 1: Write the failing source-contract tests**

```python
def test_geometry_only_balance_export_is_rejected():
    report = module.inspect_glb(BALANCE / "helmet" / "tripo_highpoly.glb")
    assert report.has_positions
    assert not report.has_texcoord_0
    assert not report.accepted
    assert "TEXCOORD_0" in report.errors

def test_known_textured_tripo_fixture_is_accepted():
    textured_glb = ROOT / "Modelle/Exports/frost_stray_v1/source/frost_stray_textured_4k.glb"
    report = module.inspect_glb(textured_glb)
    assert report.accepted
    assert report.image_count == 1
    assert report.texture_width >= 1024
    assert len(report.sha256) == 64
```

- [ ] **Step 2: Run the tests and confirm the old export fails the new contract**

Run: `python -m pytest tools/armor_graphics/tests/test_exact_asset_contract.py -q`

Expected: FAIL because `inspect_glb` does not exist.

- [ ] **Step 3: Implement strict GLB inspection**

```python
@dataclass(frozen=True)
class SourceReport:
    sha256: str
    has_positions: bool
    has_normals: bool
    has_texcoord_0: bool
    image_count: int
    texture_width: int
    texture_height: int
    errors: tuple[str, ...]

    @property
    def accepted(self) -> bool:
        return not self.errors

def require_textured_source(path: Path) -> SourceReport:
    report = inspect_glb(path)
    if not report.accepted:
        raise ValueError(f"Rejected exact source {path}: {', '.join(report.errors)}")
    return report
```

`inspect_glb` must require indexed triangles, finite positions, finite normals, `TEXCOORD_0`, an embedded base-colour image, UV bounds within `[0, 1]`, and an image of at least 1024×1024. It writes nothing.

- [ ] **Step 4: Run the focused tests**

Run: `python -m pytest tools/armor_graphics/tests/test_exact_asset_contract.py -q`

Expected: PASS.

- [ ] **Step 5: Commit the source gate**

```bash
git add tools/armor_graphics/exact_asset_contract.py tools/armor_graphics/tests/test_exact_asset_contract.py
git commit -m "test: reject untextured exact equipment sources"
```

### Task 2: Produce admissible Balance source exports

**Files:**
- Preserve: `Modelle/Exports/armor_graphics_tripo/armor_of_balance/*/{front,left,right,back}.png`
- Create: `Modelle/Exports/armor_graphics_tripo/models/armor_of_balance/*/tripo_textured_4k.glb`
- Create: `Modelle/Exports/armor_graphics_tripo/models/armor_of_balance/*/source_contract.json`
- Create: `Modelle/Exports/weapon_graphics_tripo/balance_axe/reference/balance_axe_multiview.png`
- Create: `Modelle/Exports/weapon_graphics_tripo/balance_axe/source/tripo_textured_4k.glb`
- Create: `Modelle/Exports/weapon_graphics_tripo/balance_axe/source_contract.json`

- [ ] **Step 1: Submit the four existing Balance multiview sets to Tripo**

Use Multi-View-to-3D with the existing labelled front, left, right, and back images. Enable PBR and 4K texture. Do not use the old geometry-only downloads as reference geometry.

- [ ] **Step 2: Generate the weapon reference with this exact image prompt**

```text
Minecraft-compatible premium voxel fantasy battle axe called Armor of Balance, the exact same object shown in four orthographic views: front, left, back, right. Long dark-metal handle, symmetrical double axe head split into obsidian-violet void metal and ivory-gold celestial metal, thin cyan and purple energy seams, one central gold balance crystal, crisp connected geometry, no floating pieces, no character, no hands, no text, neutral transparent studio background, consistent proportions and lighting in every view, high-detail blocky voxel material suitable for textured 3D reconstruction.
```

- [ ] **Step 3: Submit the approved Balance Axe multiview to Tripo**

Use Multi-View-to-3D, PBR, 4K texture, connected geometry, and a retopology target that keeps the normal gameplay silhouette while reducing hidden and duplicate faces.

- [ ] **Step 4: Export all five sources as textured GLB and run the gate**

Run:

```powershell
python tools/armor_graphics/exact_asset_contract.py --family armor_of_balance --write-contracts
python tools/armor_graphics/exact_asset_contract.py --weapon balance_axe --write-contracts
```

Expected: `EXACT_SOURCE_PASS` for helmet, chestplate, leggings, boots, and Balance Axe. Any export missing `TEXCOORD_0` is re-exported rather than patched from screenshots.

- [ ] **Step 5: Commit only the accepted source files and contracts**

```bash
git add Modelle/Exports/armor_graphics_tripo/models/armor_of_balance Modelle/Exports/weapon_graphics_tripo/balance_axe
git commit -m "asset: add textured balance pilot sources"
```

### Task 3: Export exact rigged Balance armor

**Files:**
- Create: `tools/armor_graphics/exact_armor_runtime.py`
- Create: `tools/armor_graphics/tests/test_exact_armor_runtime.py`
- Create: `src/main/resources/assets/usless_mobs/meshes/armor/armor_of_balance/*.mesh`
- Create: `src/main/resources/assets/usless_mobs/textures/models/armor/exact/armor_of_balance/*.png`

- [ ] **Step 1: Write failing fidelity and rig tests**

```python
EXPECTED = {
    "helmet": {"head"},
    "chestplate": {"body", "right_arm", "left_arm"},
    "leggings": {"body", "right_leg", "left_leg"},
    "boots": {"right_leg", "left_leg"},
}

@pytest.mark.parametrize("piece,bones", EXPECTED.items())
def test_balance_piece_preserves_source_faces_uvs_and_texture(piece, bones):
    source = load_glb(source_path(piece))
    payload, texture, report = build_piece("armor_of_balance", piece, source)
    decoded = decode_mesh(payload)
    assert set(decoded) == bones
    assert report["source_triangles"] == report["runtime_triangles"]
    assert report["source_uv_sha256"] == report["runtime_uv_sha256"]
    assert texture == png_bytes(source.base_colour)
```

Also test deterministic bytes, finite pivots, no empty required bone, no unassigned triangle, and identical classification for coincident seam vertices.

- [ ] **Step 2: Run the tests and confirm failure**

Run: `python -m pytest tools/armor_graphics/tests/test_exact_armor_runtime.py -q`

Expected: FAIL because `exact_armor_runtime.py` does not exist.

- [ ] **Step 3: Implement the armor specification and classifier**

```python
@dataclass(frozen=True)
class ArmorSpec:
    bones: tuple[str, ...]
    fit_height: float

ARMOR_SPECS = {
    "helmet": ArmorSpec(("head",), 8.8),
    "chestplate": ArmorSpec(("body", "right_arm", "left_arm"), 12.8),
    "leggings": ArmorSpec(("body", "right_leg", "left_leg"), 12.4),
    "boots": ArmorSpec(("right_leg", "left_leg"), 4.8),
}

def classify_vertex(piece: str, unit: np.ndarray) -> str:
    x, y, _z = map(float, unit)
    if piece == "chestplate" and x < 0.24:
        return "right_arm"
    if piece == "chestplate" and x > 0.76:
        return "left_arm"
    if piece in {"leggings", "boots"}:
        return "right_leg" if x < 0.5 else "left_leg"
    return "head" if piece == "helmet" else "body"
```

Triangle assignment must use a deterministic majority of welded-position classifications. Border triangles use the nearest region pivot. The exporter reuses `UMMESH1`, retains every source triangle and UV, and copies the embedded PNG without palette conversion.

- [ ] **Step 4: Run the focused exporter tests**

Run: `python -m pytest tools/armor_graphics/tests/test_exact_armor_runtime.py -q`

Expected: PASS.

- [ ] **Step 5: Export the four production assets**

Run: `python tools/armor_graphics/exact_armor_runtime.py --family armor_of_balance --all-pieces`

Expected: four `EXACT_ARMOR_PASS` lines including triangle count, UV hash, bone count, and texture dimensions.

- [ ] **Step 6: Commit the exporter and runtime assets**

```bash
git add tools/armor_graphics/exact_armor_runtime.py tools/armor_graphics/tests/test_exact_armor_runtime.py src/main/resources/assets/usless_mobs/meshes/armor/armor_of_balance src/main/resources/assets/usless_mobs/textures/models/armor/exact/armor_of_balance
git commit -m "feat: export exact balance armor meshes"
```

### Task 4: Generate and validate Blockbench QA projects

**Files:**
- Modify: `tools/mob_tripo/exact_mesh_to_bbmodel.py`
- Create: `tools/armor_graphics/tests/test_exact_armor_blockbench.py`
- Create: `Modelle/Exports/armor_graphics_tripo/models/armor_of_balance/*/exact_runtime_rig.bbmodel`

- [ ] **Step 1: Write the failing armor-layout test**

```python
def test_armor_bbmodel_keeps_runtime_bones_and_mesh():
    document = build_document("armor_of_balance_chestplate", parts, texture)
    assert bone_names(document) == {"body", "right_arm", "left_arm"}
    assert mesh_face_count(document) == runtime_face_count(parts)
    assert document["meta"]["model_format"] == "free"
```

- [ ] **Step 2: Run the test and confirm failure**

Run: `python -m pytest tools/armor_graphics/tests/test_exact_armor_blockbench.py -q`

Expected: FAIL because armor naming and parent layout are unsupported.

- [ ] **Step 3: Add an explicit armor armature layout**

```python
ARMOR_PARENTS = {
    "head": None,
    "body": None,
    "right_arm": None,
    "left_arm": None,
    "right_leg": None,
    "left_leg": None,
}
```

Preserve the combined mesh element, UV coordinates, texture payload, and runtime pivots. Do not convert mesh faces into cubes.

- [ ] **Step 4: Generate all QA projects and run validation**

Run:

```powershell
python tools/armor_graphics/exact_armor_runtime.py --family armor_of_balance --write-bbmodels
python -m pytest tools/armor_graphics/tests/test_exact_armor_blockbench.py -q
```

Expected: four valid mesh-based `.bbmodel` files and PASS.

- [ ] **Step 5: Open the four files in Blockbench and inspect neutral plus walking poses**

Check source silhouette, front direction, texture placement, connected shoulders/hips, independent left/right limbs, and absence of floating components. Record the accepted render in each piece directory as `exact_runtime_rig_review.png`.

- [ ] **Step 6: Commit the QA outputs**

```bash
git add tools/mob_tripo/exact_mesh_to_bbmodel.py tools/armor_graphics/tests/test_exact_armor_blockbench.py Modelle/Exports/armor_graphics_tripo/models/armor_of_balance
git commit -m "test: add blockbench QA for exact balance armor"
```

### Task 5: Render exact armor on the player

**Files:**
- Create: `src/main/java/com/Momik/usless_mobs/client/ExactArmorMesh.java`
- Create: `src/main/java/com/Momik/usless_mobs/client/ExactTripoArmorModel.java`
- Modify: `src/main/java/com/Momik/usless_mobs/item/ArmorOfBalanceItem.java`
- Create: `tools/tests/test_exact_armor_java_contract.py`

- [ ] **Step 1: Write the failing Java integration contract**

```python
def test_balance_item_uses_exact_model():
    source = BALANCE_ITEM.read_text(encoding="utf-8")
    assert "ExactTripoArmorModel.create(\"armor_of_balance\", getType())" in source
    assert "WornTruePathArmorModel.createBalanced" not in source

def test_exact_model_applies_independent_humanoid_parts():
    source = EXACT_MODEL.read_text(encoding="utf-8")
    for part in ("head", "body", "rightArm", "leftArm", "rightLeg", "leftLeg"):
        assert f"applyPartPose(this.{part}" in source
```

- [ ] **Step 2: Run the test and confirm failure**

Run: `python -m pytest tools/tests/test_exact_armor_java_contract.py -q`

Expected: FAIL because the exact armor classes do not exist.

- [ ] **Step 3: Implement cached mesh loading**

```java
static ExactArmorMesh load(ResourceManager resources, String family, ArmorItem.Type type,
                           Set<String> expectedBones) throws IOException {
    String piece = switch (type) {
        case HELMET -> "helmet";
        case CHESTPLATE -> "chestplate";
        case LEGGINGS -> "leggings";
        case BOOTS -> "boots";
    };
    ResourceLocation location = ResourceLocation.tryBuild(
            Usless_mobs.MODID, "meshes/armor/" + family + "/" + piece + ".mesh");
    return read(resources, location, expectedBones);
}
```

Use the same bounded UMMESH1 validation as `ExactMobMesh`: finite floats, bounded bone/face counts, exact expected bone set, no trailing bytes, and one cached immutable mesh per family/piece.

- [ ] **Step 4: Implement the `HumanoidModel` bridge**

```java
private void renderPart(String bone, ModelPart part, PoseStack poseStack,
                        VertexConsumer consumer, int light, int overlay,
                        float red, float green, float blue, float alpha) {
    if (!this.visibleBones.contains(bone)) return;
    poseStack.pushPose();
    part.translateAndRotate(poseStack);
    this.mesh.renderBone(bone, poseStack, consumer, light, overlay, red, green, blue, alpha);
    poseStack.popPose();
}
```

Override `renderToBuffer` and render only the regions belonging to the equipped armor type. Reuse the copied vanilla `head`, `body`, `rightArm`, `leftArm`, `rightLeg`, and `leftLeg` poses. The dummy vanilla cubes remain invisible.

- [ ] **Step 5: Bind `ArmorOfBalanceItem` to the exact model and exact texture**

Replace `WornTruePathArmorModel.createBalanced(getType())` with `ExactTripoArmorModel.create("armor_of_balance", getType())`. Return `textures/models/armor/exact/armor_of_balance/<piece>.png` through the model's render binding rather than the old shared 128×64 atlas.

- [ ] **Step 6: Run Java contracts and compilation**

Run:

```powershell
python -m pytest tools/tests/test_exact_armor_java_contract.py -q
.\gradlew.bat compileJava
```

Expected: PASS and `BUILD SUCCESSFUL`.

- [ ] **Step 7: Commit the player renderer**

```bash
git add src/main/java/com/Momik/usless_mobs/client/ExactArmorMesh.java src/main/java/com/Momik/usless_mobs/client/ExactTripoArmorModel.java src/main/java/com/Momik/usless_mobs/item/ArmorOfBalanceItem.java tools/tests/test_exact_armor_java_contract.py
git commit -m "feat: render exact balance armor on players"
```

### Task 6: Export and render the Balance Axe pilot

**Files:**
- Create: `tools/armor_graphics/exact_weapon_runtime.py`
- Create: `tools/armor_graphics/tests/test_exact_weapon_runtime.py`
- Create: `src/main/java/com/Momik/usless_mobs/client/ExactItemMesh.java`
- Create: `src/main/java/com/Momik/usless_mobs/client/ExactMeshItemRenderer.java`
- Create: `src/main/java/com/Momik/usless_mobs/item/ExactMeshAxeItem.java`
- Modify: `src/main/java/com/Momik/usless_mobs/registry/ModItems.java`
- Modify: `src/main/resources/assets/usless_mobs/models/item/balance_axe.json`
- Create: `src/main/resources/assets/usless_mobs/meshes/item/balance_axe.mesh`
- Create: `src/main/resources/assets/usless_mobs/textures/item/exact/balance_axe.png`

- [ ] **Step 1: Write failing rigid-mesh and display tests**

```python
REQUIRED_CONTEXTS = {
    "thirdperson_righthand", "thirdperson_lefthand",
    "firstperson_righthand", "firstperson_lefthand",
    "gui", "ground", "fixed",
}

def test_balance_axe_preserves_source():
    payload, texture, report = build_weapon("balance_axe", source())
    assert report["source_triangles"] == report["runtime_triangles"]
    assert report["source_uv_sha256"] == report["runtime_uv_sha256"]
    assert texture == png_bytes(source().base_colour)
    assert set(report["display"]) == REQUIRED_CONTEXTS
```

- [ ] **Step 2: Run the test and confirm failure**

Run: `python -m pytest tools/armor_graphics/tests/test_exact_weapon_runtime.py -q`

Expected: FAIL because the weapon exporter does not exist.

- [ ] **Step 3: Implement rigid export and explicit transforms**

```python
DISPLAY = {
    "thirdperson_righthand": {"rotation": [0, 90, -35], "translation": [0, 2.5, 0], "scale": [0.62]*3},
    "thirdperson_lefthand": {"rotation": [0, -90, 35], "translation": [0, 2.5, 0], "scale": [0.62, 0.62, -0.62]},
    "firstperson_righthand": {"rotation": [0, 90, -25], "translation": [1.2, 2.0, 0], "scale": [0.72]*3},
    "firstperson_lefthand": {"rotation": [0, -90, 25], "translation": [-1.2, 2.0, 0], "scale": [0.72, 0.72, -0.72]},
    "gui": {"rotation": [20, -35, -45], "translation": [0, 0, 0], "scale": [0.82]*3},
    "ground": {"rotation": [0, 0, 90], "translation": [0, 2, 0], "scale": [0.42]*3},
    "fixed": {"rotation": [0, 0, -45], "translation": [0, 0, 0], "scale": [0.72]*3},
}
```

Normalize the grip centre to the local origin and align the handle with the held-item axis. Preserve every source triangle, UV, and embedded texture.

- [ ] **Step 4: Implement the custom item renderer and item binding**

`ExactMeshAxeItem` extends `AxeItem` and overrides `initializeClient` to return one lazily created `ExactMeshItemRenderer("balance_axe")`. The renderer selects the corresponding explicit transform from `ItemDisplayContext`, uses `RenderType.entityCutoutNoCull`, and loads the mesh only once per resource reload.

- [ ] **Step 5: Preserve the existing Balance Axe gameplay values**

Construct it as:

```java
() -> new ExactMeshAxeItem(
        "balance_axe", CrystalToolTier.BALANCE, 6.0F, -3.0F,
        crystalToolProperties(), "item.usless_mobs.balance_tool.tooltip", ChatFormatting.GOLD)
```

- [ ] **Step 6: Run tests and compilation**

Run:

```powershell
python -m pytest tools/armor_graphics/tests/test_exact_weapon_runtime.py -q
.\gradlew.bat compileJava
```

Expected: PASS and `BUILD SUCCESSFUL`.

- [ ] **Step 7: Commit the pilot weapon**

```bash
git add tools/armor_graphics/exact_weapon_runtime.py tools/armor_graphics/tests/test_exact_weapon_runtime.py src/main/java/com/Momik/usless_mobs/client/ExactItemMesh.java src/main/java/com/Momik/usless_mobs/client/ExactMeshItemRenderer.java src/main/java/com/Momik/usless_mobs/item/ExactMeshAxeItem.java src/main/java/com/Momik/usless_mobs/registry/ModItems.java src/main/resources/assets/usless_mobs/models/item/balance_axe.json src/main/resources/assets/usless_mobs/meshes/item/balance_axe.mesh src/main/resources/assets/usless_mobs/textures/item/exact/balance_axe.png
git commit -m "feat: add exact balance axe pilot"
```

### Task 7: Add performance and release contracts

**Files:**
- Create: `tools/tests/test_exact_equipment_performance.py`
- Modify: `tools/verify_release_jar.py`
- Modify: `requirements-ci.txt`

- [ ] **Step 1: Write the failing performance tests**

```python
def test_balance_assets_fit_runtime_budgets():
    reports = load_balance_reports()
    assert sum(r["runtime_triangles"] for r in reports.armors) <= 200_000
    assert reports.weapon["runtime_triangles"] <= 50_000
    assert all(r["material_count"] == 1 for r in reports.all)
    assert all(r["texture_width"] <= 4096 for r in reports.all)

def test_java_meshes_are_cached_and_allocation_bounded():
    armor = EXACT_ARMOR.read_text(encoding="utf-8")
    item = EXACT_ITEM.read_text(encoding="utf-8")
    assert "ConcurrentHashMap" in armor
    assert "ConcurrentHashMap" in item
    assert "new Vector3f" not in render_loop(armor)
```

- [ ] **Step 2: Run the test and confirm failure**

Run: `python -m pytest tools/tests/test_exact_equipment_performance.py -q`

Expected: FAIL until reports, caches, and JAR requirements are connected.

- [ ] **Step 3: Enforce resource caching and release entries**

Add the four Balance armor meshes, four exact textures, Balance Axe mesh, and exact weapon texture to `verify_release_jar.py`. Ensure runtime loaders reuse immutable mesh data and preallocated render scratch vectors.

- [ ] **Step 4: Run all focused tests and a clean build**

Run:

```powershell
python -m pytest tools/armor_graphics/tests tools/tests/test_exact_armor_java_contract.py tools/tests/test_exact_equipment_performance.py -q
.\gradlew.bat clean build
python tools/verify_release_jar.py
```

Expected: all tests PASS, Gradle reports `BUILD SUCCESSFUL`, and the verifier reports `RELEASE_JAR_PASS`.

- [ ] **Step 5: Commit verification**

```bash
git add tools/tests/test_exact_equipment_performance.py tools/verify_release_jar.py requirements-ci.txt
git commit -m "test: verify exact balance equipment release assets"
```

### Task 8: Perform real visual acceptance

**Files:**
- Create: `Modelle/Exports/armor_graphics_tripo/review/balance_pilot_client_contact.png`
- Create: `Modelle/Exports/armor_graphics_tripo/review/balance_pilot_acceptance.json`

- [ ] **Step 1: Start the real Forge client**

Run: `.\gradlew.bat runClient`

Expected: the development client reaches the main menu without missing-resource errors.

- [ ] **Step 2: Capture the complete armor acceptance set**

Equip the full Balance set and capture front, back, left, and right views in idle, walking, sprinting, crouching, swimming, attacking, item-use, and bow poses. Confirm each arm and leg follows independently and no shoulder, hip, or boot region detaches.

- [ ] **Step 3: Capture the complete weapon acceptance set**

Capture Balance Axe in GUI, ground, fixed, first-person right/left, third-person right/left, and attack swing. Confirm the hand is centred on the grip and the axe head faces forward.

- [ ] **Step 4: Compare against Tripo sources**

Create a contact sheet containing source render, Blockbench render, and client render for each asset. Record hashes, triangle counts, texture dimensions, pass/fail fields, and the tested client build hash in `balance_pilot_acceptance.json`.

- [ ] **Step 5: Run the final full suite**

Run:

```powershell
python -m pytest -q
.\gradlew.bat clean build
python tools/verify_release_jar.py
git diff --check
```

Expected: all tests PASS, `BUILD SUCCESSFUL`, `RELEASE_JAR_PASS`, and no whitespace errors.

- [ ] **Step 6: Commit the accepted pilot evidence**

```bash
git add Modelle/Exports/armor_graphics_tripo/review/balance_pilot_client_contact.png Modelle/Exports/armor_graphics_tripo/review/balance_pilot_acceptance.json
git commit -m "test: accept exact balance equipment pilot"
```

## Follow-up plans after pilot acceptance

The pilot deliberately stops after one complete family and one weapon. Separate plans will apply the proven interfaces without redesigning them:

1. True Void, True Celestial, and True Living armor rollout;
2. Corrupted Crystal and Slime Reactor standalone armor;
3. exact combat and royal Curio crowns;
4. remaining swords, tools, shields, and scythes;
5. final cross-family performance and release acceptance.
