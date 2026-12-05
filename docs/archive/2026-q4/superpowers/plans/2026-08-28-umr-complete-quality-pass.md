# UMR Complete Quality Pass Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Make UMR survival progression complete, give important reused item art a unique readable identity, preserve verified mob quality, and ship a mechanically verified Forge release.

**Architecture:** Work in independent vertical slices. Each slice starts with a failing Python contract, changes the smallest production surface, and runs focused verification before the full suite. Existing exact-mesh and quality-pack contracts remain authoritative.

**Tech Stack:** Java 17, Minecraft Forge 1.20.1, GeckoLib, Curios, JSON recipes/resource models, PNG RGBA assets, pytest, Gradle 8.8.

---

### Task 1: Complete Living-tool survival progression

**Files:**
- Create: `tools/tests/test_living_tool_progression.py`
- Create: `src/main/resources/data/usless_mobs/recipes/living_axe_smithing.json`
- Create: `src/main/resources/data/usless_mobs/recipes/living_pickaxe_smithing.json`
- Create: `src/main/resources/data/usless_mobs/recipes/living_shovel_smithing.json`
- Create: `src/main/resources/data/usless_mobs/recipes/living_hoe_smithing.json`
- Create: `src/main/resources/data/usless_mobs/recipes/living_shield_smithing.json`

- [ ] Write a test that requires each recipe to use `true_living_template`, the matching Netherite/vanilla base, `awakened_living_crystal`, and the matching Living result.
- [ ] Run `python -m pytest tools/tests/test_living_tool_progression.py -q` and confirm that all five missing recipe assertions fail.
- [ ] Add the five minimal `minecraft:smithing_transform` recipes.
- [ ] Re-run the focused test and confirm it passes.

### Task 2: Detect visually reused progression assets

**Files:**
- Create: `tools/tests/test_unique_progression_item_art.py`
- Modify: affected files under `src/main/resources/assets/usless_mobs/models/item/`
- Create: versioned concept sources under `Modelle/Exports/item_quality_review/`
- Create: final RGBA textures under `src/main/resources/assets/usless_mobs/textures/item/`

- [ ] Add a contract listing important progression items that must not resolve to another item's final texture.
- [ ] Run the focused test and confirm it fails on the currently shared paths.
- [ ] Generate one coherent concept sheet per Void, Celestial, Living and Balance family with transparent backgrounds and no text.
- [ ] Derive unique final icons with bold silhouettes, limited palettes and transparent RGBA output.
- [ ] Wire each model to its unique texture and verify visible alpha plus 16/32/64-pixel readability.
- [ ] Re-run item-art and item-integrity tests.

### Task 3: Audit recipes, drops and item behaviours

**Files:**
- Create: `tools/tests/test_survival_item_reachability.py`
- Modify only the concrete registry, recipe, loot or entity files identified by the failing test.

- [ ] Build the registered-item set from both `ModItems.java` files.
- [ ] Build acquisition edges from recipe results, loot tables and explicit Java drops/conversions.
- [ ] Exclude spawn eggs, block items and documented creative/debug entries.
- [ ] Fail with exact unreachable item IDs.
- [ ] Add the smallest missing acquisition paths and re-run the test.

### Task 4: Gameplay and animation quality audit

**Files:**
- Extend focused tests under `tools/tests/`.
- Modify only entities/renderers with reproduced failures.

- [ ] Check all hostile entities for a reachable attack path, bounded cooldown, server-side damage/effects and synchronized visual state.
- [ ] Check passive entities for intended interaction paths without inventing combat AI.
- [ ] Check held-item anchors, forward axis, ground plane, hitbox, animation LOD and action-state lifetime.
- [ ] Write one failing regression test per discovered defect, implement the minimal fix, then re-run the focused group.

### Task 5: Performance verification

**Files:**
- Extend `tools/tests/test_exact_mesh_performance_budget.py` only if a measurable regression is found.
- Modify renderer hotpaths only when profiling identifies them.

- [ ] Record mesh counts, runtime texture sizes, JAR size and current allocation/LOD contracts.
- [ ] Inspect the latest client log for UMR render/resource failures.
- [ ] Keep the current static far LOD and reusable-vector paths unless measurements justify a smaller change.
- [ ] Verify that visual source quality and UV fidelity remain unchanged.

### Task 6: Release verification

**Files:**
- Modify `docs/UMR_ACTIVE_PROJECT_STATE.md` with verified final numbers.

- [ ] Run `python tools/verify_umr_project_truth.py`.
- [ ] Run `python -m pytest -q` and require zero failures.
- [ ] Run `.\gradlew.bat clean build --console=plain` and require `BUILD SUCCESSFUL`.
- [ ] Run `python tools/verify_release_jar.py build/libs/usless_mobs-1.0.0-alpha.3.jar`.
- [ ] Record the final JAR size and SHA-256 without claiming publication unless it is actually pushed/released.

