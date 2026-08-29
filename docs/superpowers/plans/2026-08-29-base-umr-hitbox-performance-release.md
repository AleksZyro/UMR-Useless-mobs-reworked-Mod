# Base UMR Hitbox, Performance and Release QA Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Mechanically align all mob hitboxes and ground positions with their runtime meshes, enforce performance budgets and produce a verified release candidate.

**Architecture:** Store expected dimensions and silhouette roles in one audit manifest, compare it with registry builders and runtime-mesh bounds, then calibrate renderer translation/scale and entity dimensions together. Existing Exact-Mesh LOD remains the performance mechanism; tests prevent accidental UV, resource or client/server regressions.

**Tech Stack:** Forge 1.20.1, Java 17, Python mesh/test tools, Gradle, real Minecraft dev client

---

### Task 1: Create the entity dimension truth manifest

**Files:**
- Create: `tools/umr_core/entity_dimension_contract.json`
- Create: `tools/tests/test_entity_dimension_contract.py`
- Modify: `tools/verify_umr_project_truth.py`

- [ ] **Step 1: Write the failing manifest test**

```python
def test_dimension_manifest_covers_exactly_the_core_catalogue():
    contract = json.loads(CONTRACT.read_text(encoding="utf-8"))
    assert set(contract) == {mob["id"] for mob in catalog()}
    for mob_id, entry in contract.items():
        assert 0.2 <= entry["width"] <= 6.5, mob_id
        assert 0.2 <= entry["height"] <= 4.0, mob_id
        assert entry["shape"] in {"upright", "horizontal", "radial", "flying"}
```

- [ ] **Step 2: Run the red contract**

Run: `python -m pytest tools/tests/test_entity_dimension_contract.py -q`

Expected: failure because the manifest is missing.

- [ ] **Step 3: Populate all 22 current registry dimensions**

Record `width`, `height`, `eye_height`, `shape`, `renderer_scale`, `ground_offset` and `forward_axis`. Start with values parsed from `ModEntities.java` and the embedded endermite registry; do not guess replacements before mesh comparison.

- [ ] **Step 4: Integrate the contract into project truth**

The truth verifier must fail on missing entities, duplicate IDs, invalid ranges or a registry/manifest mismatch and print `dimensions=22` on success.

- [ ] **Step 5: Run and commit**

Run: `python tools/verify_umr_project_truth.py`

Expected: `UMR_PROJECT_TRUTH_PASS` and `dimensions=22`.

```powershell
git add tools/umr_core/entity_dimension_contract.json tools/tests/test_entity_dimension_contract.py tools/verify_umr_project_truth.py
git commit -m "test: define core mob dimension truth"
```

### Task 2: Compare runtime meshes with hitboxes

**Files:**
- Create: `tools/audit_runtime_mesh_hitboxes.py`
- Create: `tools/tests/test_runtime_mesh_hitbox_audit.py`
- Modify: `tools/umr_core/entity_dimension_contract.json`

- [ ] **Step 1: Write audit math tests**

```python
def test_horizontal_mesh_uses_xz_body_extent():
    result = compare(mesh_bounds=(-1.0, 1.0, 0.0, 1.0, -2.0, 2.0),
                     width=2.0, height=1.0, shape="horizontal")
    assert result.body_coverage >= 0.80
    assert result.ground_error <= 0.08
```

- [ ] **Step 2: Run the red audit test**

Run: `python -m pytest tools/tests/test_runtime_mesh_hitbox_audit.py -q`

Expected: failure because the audit module is missing.

- [ ] **Step 3: Implement OBJ/mesh-bound comparison**

Parse only vertex positions, apply renderer scale/rotation/translation from the manifest and report body coverage, ground error, centre offset and forward-axis mismatch. Thin horns, wings and tentacle tips use the documented shape mask and do not force oversized boxes.

- [ ] **Step 4: Generate the audit report**

Run: `python tools/audit_runtime_mesh_hitboxes.py --write-report docs/qa/base_umr_hitbox_audit.md`

Expected: 22 rows with numeric measurements and explicit pass/fail reasons.

- [ ] **Step 5: Commit the tool and measured baseline**

```powershell
git add tools/audit_runtime_mesh_hitboxes.py tools/tests/test_runtime_mesh_hitbox_audit.py tools/umr_core/entity_dimension_contract.json docs/qa/base_umr_hitbox_audit.md
git commit -m "test: audit runtime meshes against hitboxes"
```

### Task 3: Calibrate registry dimensions and renderer transforms

**Files:**
- Modify: `src/main/java/com/Momik/usless_mobs/registry/ModEntities.java`
- Modify: `src/main/mobs/endermite/java/net/mysith/registry/ModEntities.java`
- Modify: affected files under `src/main/java/com/Momik/usless_mobs/client/`
- Modify: affected embedded renderers under `src/main/mobs/endermite/java/net/mysith/client/`
- Modify: `tools/umr_core/entity_dimension_contract.json`
- Test: `tools/tests/test_entity_dimension_contract.py`
- Test: `tools/tests/test_exact_mesh_alignment.py`

- [ ] **Step 1: Make audit failures enforceable**

```python
def test_all_runtime_mesh_hitboxes_pass_measured_thresholds():
    for result in audit_all():
        assert result.ground_error <= 0.08, result.mob_id
        assert result.centre_error <= 0.15, result.mob_id
        assert result.body_coverage >= 0.80, result.mob_id
```

- [ ] **Step 2: Run and record exact failing mobs**

Run: `python -m pytest tools/tests/test_entity_dimension_contract.py tools/tests/test_exact_mesh_alignment.py tools/tests/test_runtime_mesh_hitbox_audit.py -q`

Expected: only mechanically measured mismatches fail.

- [ ] **Step 3: Correct each failed pair together**

Change `.sized(width, height)` and the corresponding manifest entry when collision is wrong; change renderer scale/rotation/translation when only visual placement is wrong. Horizontal mobs keep horizontal dimensions. The Living Boss remains boss-sized and cannot fit through a one-block opening.

- [ ] **Step 4: Re-run the full alignment suite**

Run: `python -m pytest tools/tests/test_entity_dimension_contract.py tools/tests/test_exact_mesh_alignment.py tools/tests/test_runtime_mesh_hitbox_audit.py tools/tests/test_boss_size_balance.py -q`

Expected: pass.

- [ ] **Step 5: Commit measured corrections**

```powershell
git add src/main/java/com/Momik/usless_mobs/registry src/main/mobs/endermite/java/net/mysith/registry src/main/java/com/Momik/usless_mobs/client src/main/mobs/endermite/java/net/mysith/client tools/umr_core/entity_dimension_contract.json tools/tests
git commit -m "fix: align all mob hitboxes with runtime meshes"
```

### Task 4: Enforce Exact-Mesh and effect performance budgets

**Files:**
- Modify: `src/main/java/com/Momik/usless_mobs/client/ExactAnimationLod.java`
- Modify: `src/main/java/com/Momik/usless_mobs/client/ExactMobMeshLayer.java`
- Modify: `src/main/java/com/Momik/usless_mobs/client/ExactRigPose.java`
- Modify: `tools/tests/test_exact_mesh_performance_budget.py`
- Create: `tools/tests/test_effect_performance_budget.py`

- [ ] **Step 1: Add failing static budgets**

```python
def test_effects_are_bounded():
    for source in effect_sources():
        assert "getEntitiesOfClass" not in loops_without_interval(source)
        assert max_particle_count(source) <= 64

def test_vertex_deformation_has_no_per_vertex_trigonometry():
    for method in deformation_methods():
        assert "Mth.sin" not in method.body
        assert "Mth.cos" not in method.body
```

- [ ] **Step 2: Run the red performance tests**

Run: `python -m pytest tools/tests/test_exact_mesh_performance_budget.py tools/tests/test_effect_performance_budget.py -q`

Expected: any unbounded search or per-vertex trigonometry is listed.

- [ ] **Step 3: Cache poses and throttle searches**

Use one `PoseFrame` per entity render, preserve quantised LOD, skip invisible/far animation work, and gate AI area scans behind explicit tick intervals. Keep textures and UV coordinates unchanged.

- [ ] **Step 4: Verify performance and resource integrity**

Run: `python -m pytest tools/tests/test_exact_mesh_performance_budget.py tools/tests/test_effect_performance_budget.py tools/tests/test_exact_quality_textures.py tools/tests/test_item_texture_integrity.py -q`

Expected: pass.

- [ ] **Step 5: Commit**

```powershell
git add src/main/java/com/Momik/usless_mobs/client src/main/java/com/Momik/usless_mobs/entity tools/tests
git commit -m "perf: bound exact mesh and mob effect work"
```

### Task 5: Build an in-client QA gallery

**Files:**
- Create: `src/main/java/com/Momik/usless_mobs/command/MobQaCommand.java`
- Modify: `src/main/java/com/Momik/usless_mobs/Usless_mobs.java`
- Create: `docs/qa/base_umr_client_qa.md`
- Test: `tools/tests/test_entity_quality_matrix.py`

- [ ] **Step 1: Require all catalogue IDs in the QA command**

```python
def test_qa_gallery_covers_every_core_mob():
    source = (JAVA_ROOT / "command/MobQaCommand.java").read_text(encoding="utf-8")
    for mob in catalog():
        assert f'"{mob["id"]}"' in source
```

- [ ] **Step 2: Run the red gallery test**

Run: `python -m pytest tools/tests/test_entity_quality_matrix.py -q`

Expected: failure because the command is missing.

- [ ] **Step 3: Implement `/umrqa gallery` and `/umrqa clear`**

Restrict the command to permission level 2. Spawn labelled, persistent QA entities on a spaced grid, disable wandering only for the gallery, and track their UUIDs in command-source persistent data so `clear` removes only entities created by that command.

- [ ] **Step 4: Compile and open the dev client**

Run: `.\gradlew.bat compileJava`

Run: `.\gradlew.bat runClient`

Expected: client reaches the title screen without registry, renderer, GeckoLib or missing-resource errors.

- [ ] **Step 5: Perform and record visual checks**

For each mob record front, side, movement, one special action, death, hitbox (`F3+B`), ground/water contact and forward direction. Record pass/fail evidence in `docs/qa/base_umr_client_qa.md`; fix failures in the owning entity/renderer before marking the row passed.

- [ ] **Step 6: Commit**

```powershell
git add src/main/java/com/Momik/usless_mobs/command/MobQaCommand.java src/main/java/com/Momik/usless_mobs/Usless_mobs.java docs/qa/base_umr_client_qa.md tools/tests/test_entity_quality_matrix.py
git commit -m "test: add complete in-client mob QA gallery"
```

### Task 6: Final verification and release candidate

**Files:**
- Modify: `docs/UMR_ACTIVE_PROJECT_STATE.md`
- Modify: `docs/qa/base_umr_client_qa.md`
- Verify: `build/libs/usless_mobs-1.0.0-alpha.3.jar`

- [ ] **Step 1: Run project truth and every Python contract**

Run: `python tools/verify_umr_project_truth.py`

Run: `python -m pytest tools/tests -q`

Expected: project truth passes; all tests pass except explicitly documented environment-only skips.

- [ ] **Step 2: Run a clean production build**

Run: `.\gradlew.bat clean build`

Expected: `BUILD SUCCESSFUL`.

- [ ] **Step 3: Verify the final JAR**

Run: `python tools/verify_release_jar.py build/libs/usless_mobs-1.0.0-alpha.3.jar`

Expected: all entities, item registrations, models, textures, animations, sounds, recipes and metadata are present.

- [ ] **Step 4: Re-run client smoke tests**

Check Easy, Normal and Hard boss rewards; land, water and flight galleries; every special action; every death sequence; and `F3+B` hitboxes. Search `run/logs/latest.log` for `GeckoLibException`, missing resources, registry errors and client/server classloading failures.

- [ ] **Step 5: Record exact results and checksum**

Update `docs/UMR_ACTIVE_PROJECT_STATE.md` with commands, pass counts, client observations, JAR path and SHA-256. Do not claim success for any check that was not run.

- [ ] **Step 6: Commit the verified state**

```powershell
git add docs/UMR_ACTIVE_PROJECT_STATE.md docs/qa/base_umr_client_qa.md
git commit -m "docs: record verified base UMR creature release"
```
