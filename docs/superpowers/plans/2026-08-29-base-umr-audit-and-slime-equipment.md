# Base UMR Audit and Slime Equipment Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Establish a registry-complete, repeatable quality audit for every Base-UMR mob and correct the first shared gameplay system: size-, variant-, difficulty-, material- and enchantability-aware slime equipment.

**Architecture:** A checked-in mob catalogue is compared mechanically with both entity registries and drives a read-only audit report for resources, renderers, dimensions, animation support, combat, sounds, drops and performance. Slime equipment selection moves out of `BlueSlimeEntity` into a small deterministic rules class, while the renderer receives stable attachment transforms instead of orbiting item positions. This is the first independently releasable package; subsequent plans consume its audit output for Slimes, land mobs, water mobs, utility mobs and dormant endgame bosses.

**Tech Stack:** Java 17, Forge 1.20.1, Mojang entity/item APIs, Python 3.11, pytest, Pillow, Gradle, existing UMMESH1/ExactRig rendering tools.

---

## File map

- `tools/umr_core/__init__.py`: package marker for Base-UMR inspection tools.
- `tools/umr_core/core_mob_catalog.json`: canonical list and review classification for all gameplay mobs in both registries.
- `tools/umr_core/catalog.py`: load, validate and compare catalogue entries against Java registries.
- `tools/umr_core/audit.py`: create deterministic machine-readable and Markdown quality reports without changing assets.
- `tools/umr_core/tests/test_catalog.py`: registry completeness and schema tests.
- `tools/umr_core/tests/test_audit.py`: audit-resource and deterministic-output tests.
- `Modelle/Exports/model_qa/umr_core_audit.json`: generated evidence with one section per mob.
- `Modelle/Exports/model_qa/umr_core_audit.md`: human-readable blocker list generated from the same data.
- `src/main/java/com/Momik/usless_mobs/entity/SlimeEquipmentRules.java`: deterministic material, weapon, enchantment and drop rules.
- `src/main/java/com/Momik/usless_mobs/entity/BlueSlimeEntity.java`: delegate equipment rolls to the rules class and persist normal entity equipment.
- `src/main/java/com/Momik/usless_mobs/client/SlimeEquipmentLayer.java`: stable equipment attachment positions tied to slime size.
- `tools/tests/test_base_slime_equipment.py`: source and probability-contract tests.
- `tools/tests/test_slime_equipment_layer.py`: rendering-transform and non-orbiting contracts.
- `tools/tests/test_base_umr_content_boundary.py`: ensure the audit and ordinary drops do not require future-endgame systems.
- `docs/UMR_ACTIVE_PROJECT_STATE.md`: record the Base-UMR focus and point to the generated audit.

### Task 1: Create the canonical Base-UMR mob catalogue

**Files:**
- Create: `tools/umr_core/__init__.py`
- Create: `tools/umr_core/core_mob_catalog.json`
- Create: `tools/umr_core/catalog.py`
- Create: `tools/umr_core/tests/test_catalog.py`

- [ ] **Step 1: Write the failing registry-completeness test**

```python
from tools.umr_core.catalog import load_catalog, parse_registered_mobs


def test_catalog_matches_both_gameplay_registries():
    catalog = load_catalog()
    registered = parse_registered_mobs()
    assert {entry["id"] for entry in catalog} == registered
    assert len(registered) == 22
    assert "slime_spike" not in registered
    assert "scythe_item" not in registered


def test_every_entry_has_an_explicit_review_track():
    allowed = {"slime", "land", "water", "utility", "endermite", "boss_candidate"}
    for entry in load_catalog():
        assert entry["track"] in allowed
        assert entry["base_role"] in {"hostile", "passive", "utility", "boss_candidate"}
        assert entry["source_set"] in {"main", "embedded_endermite"}
```

- [ ] **Step 2: Run the test and verify the missing-package failure**

Run: `python -m pytest tools/umr_core/tests/test_catalog.py -q`

Expected: FAIL with `ModuleNotFoundError: No module named 'tools.umr_core'`.

- [ ] **Step 3: Add the explicit catalogue**

The JSON contains exactly these gameplay IDs and tracks:

```json
[
  {"id":"blauer_schleim","source_set":"main","track":"slime","base_role":"hostile"},
  {"id":"king_schleim","source_set":"main","track":"slime","base_role":"boss_candidate"},
  {"id":"ender_schleim","source_set":"main","track":"slime","base_role":"hostile"},
  {"id":"celestial_slime","source_set":"main","track":"slime","base_role":"hostile"},
  {"id":"corrupted_silverfish","source_set":"main","track":"endermite","base_role":"hostile"},
  {"id":"living_boss","source_set":"main","track":"boss_candidate","base_role":"boss_candidate"},
  {"id":"frost_stray","source_set":"main","track":"land","base_role":"hostile"},
  {"id":"web_cave_spider","source_set":"main","track":"land","base_role":"hostile"},
  {"id":"coral_drowned","source_set":"main","track":"water","base_role":"hostile"},
  {"id":"octopus","source_set":"main","track":"water","base_role":"hostile"},
  {"id":"witch_boss","source_set":"main","track":"boss_candidate","base_role":"boss_candidate"},
  {"id":"helping_allay","source_set":"main","track":"utility","base_role":"utility"},
  {"id":"living_squid","source_set":"main","track":"water","base_role":"passive"},
  {"id":"giant_squid","source_set":"main","track":"boss_candidate","base_role":"boss_candidate"},
  {"id":"living_glow_squid","source_set":"main","track":"water","base_role":"passive"},
  {"id":"living_polar_bear","source_set":"main","track":"land","base_role":"passive"},
  {"id":"living_axolotl","source_set":"main","track":"water","base_role":"passive"},
  {"id":"living_ocelot","source_set":"main","track":"land","base_role":"passive"},
  {"id":"living_bat","source_set":"main","track":"land","base_role":"passive"},
  {"id":"rooted_husk","source_set":"main","track":"land","base_role":"hostile"},
  {"id":"soul_endermite","source_set":"embedded_endermite","track":"endermite","base_role":"hostile"},
  {"id":"void_reaper","source_set":"embedded_endermite","track":"boss_candidate","base_role":"boss_candidate"}
]
```

- [ ] **Step 4: Implement strict registry parsing**

```python
MAIN_PATTERN = re.compile(
    r'RegistryObject<EntityType<[^>]+>>\s+\w+\s*=\s*ENTITY_TYPES\.register\("([^"]+)"'
)
EMBEDDED_PATTERN = re.compile(
    r'ENTITIES\.register\("([^"]+)"'
)
NON_GAMEPLAY = {"slime_spike", "scythe_item"}


def parse_registered_mobs(root: Path = ROOT) -> set[str]:
    main = MAIN_PATTERN.findall((root / MAIN_REGISTRY).read_text(encoding="utf-8"))
    embedded = EMBEDDED_PATTERN.findall((root / EMBEDDED_REGISTRY).read_text(encoding="utf-8"))
    return (set(main) | set(embedded)) - NON_GAMEPLAY
```

`load_catalog` rejects duplicate IDs, missing keys, unknown enum values and catalogue/registry differences with sorted error messages.

- [ ] **Step 5: Run the focused test**

Run: `python -m pytest tools/umr_core/tests/test_catalog.py -q`

Expected: all tests PASS.

- [ ] **Step 6: Commit the catalogue**

```powershell
git add tools/umr_core/__init__.py tools/umr_core/core_mob_catalog.json tools/umr_core/catalog.py tools/umr_core/tests/test_catalog.py
git commit -m "test: catalogue every base UMR mob"
```

### Task 2: Generate a deterministic mob-quality audit

**Files:**
- Create: `tools/umr_core/audit.py`
- Create: `tools/umr_core/tests/test_audit.py`
- Create: `Modelle/Exports/model_qa/umr_core_audit.json`
- Create: `Modelle/Exports/model_qa/umr_core_audit.md`

- [ ] **Step 1: Write failing audit tests**

```python
from tools.umr_core.audit import audit_all, json_bytes, markdown_text


def test_audit_has_one_complete_record_per_catalogue_mob():
    report = audit_all()
    assert len(report["mobs"]) == 22
    for mob in report["mobs"]:
        assert set(mob["checks"]) == {
            "registry", "renderer", "attributes", "localization", "spawn_egg",
            "dimensions", "model", "texture", "animation", "combat",
            "sounds", "drops", "performance"
        }


def test_outputs_are_deterministic_and_do_not_contain_absolute_paths():
    first = audit_all()
    second = audit_all()
    assert json_bytes(first) == json_bytes(second)
    assert str(ROOT).encode() not in json_bytes(first)
    assert "## blauer_schleim" in markdown_text(first)
```

- [ ] **Step 2: Run the test and verify the missing-module failure**

Run: `python -m pytest tools/umr_core/tests/test_audit.py -q`

Expected: FAIL because `tools.umr_core.audit` does not exist.

- [ ] **Step 3: Implement read-only checks by reusing existing contracts**

```python
CHECK_NAMES = (
    "registry", "renderer", "attributes", "localization", "spawn_egg",
    "dimensions", "model", "texture", "animation", "combat",
    "sounds", "drops", "performance",
)


def result(status: str, evidence: list[str], blockers: list[str]) -> dict:
    if status not in {"pass", "review", "fail"}:
        raise ValueError(f"invalid status {status}")
    return {
        "status": status,
        "evidence": sorted(evidence),
        "blockers": sorted(blockers),
    }
```

The audit reads but never rewrites Java, JSON, mesh or texture files. `fail` means a mechanically broken contract; `review` means the asset exists but needs real-client visual or gameplay evidence; `pass` requires mechanical evidence. Generated records are ordered exactly like the catalogue.

- [ ] **Step 4: Produce both reports atomically**

Run: `python tools/umr_core/audit.py --write`

Expected: `UMR_CORE_AUDIT_PASS mobs=22` followed by report paths. The command exits nonzero only for structural `fail` results, not for honest `review` results.

- [ ] **Step 5: Run focused and existing quality tests**

Run:

```powershell
python -m pytest tools/umr_core/tests tools/tests/test_entity_quality_matrix.py tools/tests/test_exact_mesh_alignment.py tools/tests/test_hybrid_rig_contract.py tools/tests/test_remaining_mob_renderers.py -q
```

Expected: all tests PASS.

- [ ] **Step 6: Commit the audit and evidence**

```powershell
git add tools/umr_core/audit.py tools/umr_core/tests/test_audit.py Modelle/Exports/model_qa/umr_core_audit.json Modelle/Exports/model_qa/umr_core_audit.md
git commit -m "test: audit every base UMR mob"
```

### Task 3: Enforce the Base-UMR/endgame content boundary

**Files:**
- Create: `tools/tests/test_base_umr_content_boundary.py`
- Modify: `tools/umr_core/core_mob_catalog.json`

- [ ] **Step 1: Write the failing boundary tests**

```python
ENDGAME_ONLY = {
    "true_void_helmet", "true_celestial_helmet", "true_living_helmet",
    "armor_of_balance_helmet", "royal_void_crown", "royal_celestial_crown",
    "royal_living_crown", "royal_balance_crown",
}


def test_base_catalogue_declares_no_endgame_item_dependency():
    for mob in load_catalog():
        assert set(mob.get("base_drops", ())).isdisjoint(ENDGAME_ONLY), mob["id"]


def test_audit_has_no_runtime_further_endgame_switch_yet():
    sources = "\n".join(path.read_text(encoding="utf-8") for path in ENTITY_SOURCES)
    assert "FurtherEndgameSavedData" not in sources
    assert "FurtherEndgameMode" not in sources
```

- [ ] **Step 2: Run the tests and confirm the catalogue-schema failure**

Run: `python -m pytest tools/tests/test_base_umr_content_boundary.py -q`

Expected: FAIL because `base_drops` is not defined for catalogue entries.

- [ ] **Step 3: Add explicit empty-or-base-only drop declarations**

Each catalogue entry receives a `base_drops` array containing only currently reachable ordinary materials. Unknown drop intent is represented by an empty array plus audit status `review`; no True item, royal crown, altar token or quest key is invented.

```json
{"id":"living_axolotl","source_set":"main","track":"water","base_role":"passive","base_drops":["axolotl_gills"]}
```

- [ ] **Step 4: Run boundary and catalogue tests**

Run: `python -m pytest tools/umr_core/tests/test_catalog.py tools/tests/test_base_umr_content_boundary.py -q`

Expected: PASS.

- [ ] **Step 5: Commit the boundary contract**

```powershell
git add tools/umr_core/core_mob_catalog.json tools/tests/test_base_umr_content_boundary.py
git commit -m "test: separate base mob drops from future endgame"
```

### Task 4: Extract deterministic slime-equipment rules

**Files:**
- Create: `src/main/java/com/Momik/usless_mobs/entity/SlimeEquipmentRules.java`
- Modify: `src/main/java/com/Momik/usless_mobs/entity/BlueSlimeEntity.java`
- Create: `tools/tests/test_base_slime_equipment.py`

- [ ] **Step 1: Write failing source-contract tests**

```python
def test_ordinary_and_golden_material_pools_are_exact():
    source = RULES.read_text(encoding="utf-8")
    ordinary = method_body(source, "private static ItemStack ordinaryArmor")
    golden = method_body(source, "private static ItemStack goldenArmor")
    assert all(name in ordinary for name in ("LEATHER_", "CHAINMAIL_", "IRON_"))
    assert "GOLDEN_" not in ordinary and "DIAMOND_" not in ordinary
    assert "GOLDEN_" in golden and "DIAMOND_" in golden
    assert "NETHERITE_" not in source


def test_weapon_pool_contains_only_sword_axe_and_hoe():
    source = RULES.read_text(encoding="utf-8")
    body = method_body(source, "static ItemStack pickWeapon")
    assert "_SWORD" in body and "_AXE" in body and "_HOE" in body
    assert "_PICKAXE" not in body and "_SHOVEL" not in body


def test_enchantment_strength_reads_real_item_enchantability():
    source = RULES.read_text(encoding="utf-8")
    assert "stack.getEnchantmentValue()" in source
    assert "difficulty.getSpecialMultiplier()" in source
```

- [ ] **Step 2: Run tests and confirm failure because the rules class is absent**

Run: `python -m pytest tools/tests/test_base_slime_equipment.py -q`

Expected: FAIL on the missing `SlimeEquipmentRules.java`.

- [ ] **Step 3: Implement pools and probabilities in one focused class**

```java
final class SlimeEquipmentRules {
    private static final float BASE_WEAPON_CHANCE = 0.08F;
    private static final float BASE_ARMOR_CHANCE = 0.12F;
    private static final float EQUIPMENT_DROP_CHANCE = 0.085F;

    static void equip(BlueSlimeEntity slime, RandomSource random, DifficultyInstance difficulty) {
        int size = slime.getSize();
        if (size < 3) return;
        boolean golden = slime.isGoldenVariant();
        float local = Mth.clamp(difficulty.getSpecialMultiplier(), 0.0F, 1.0F);
        float sizeFactor = 1.0F + (size - 3) * 0.12F;
        if (random.nextFloat() < BASE_WEAPON_CHANCE * sizeFactor * (0.65F + local)) {
            equipSlot(slime, EquipmentSlot.MAINHAND, pickWeapon(random, golden), random, difficulty);
        }
        rollArmor(slime, EquipmentSlot.HEAD, 1.00F, golden, sizeFactor, local, random, difficulty);
        rollArmor(slime, EquipmentSlot.CHEST, 0.65F, golden, sizeFactor, local, random, difficulty);
        rollArmor(slime, EquipmentSlot.LEGS, 0.45F, golden, sizeFactor, local, random, difficulty);
        rollArmor(slime, EquipmentSlot.FEET, 0.30F, golden, sizeFactor, local, random, difficulty);
    }

    private static void enchantMaybe(ItemStack stack, RandomSource random, DifficultyInstance difficulty) {
        int enchantability = stack.getEnchantmentValue();
        float chance = Mth.clamp(0.03F + enchantability / 100.0F
                + difficulty.getSpecialMultiplier() * 0.08F, 0.0F, 0.34F);
        if (enchantability > 0 && random.nextFloat() < chance) {
            int level = 3 + Math.round(enchantability * 0.55F
                    + difficulty.getSpecialMultiplier() * 8.0F);
            EnchantmentHelper.enchantItem(random, stack, level, false);
        }
    }
}
```

`ordinaryArmor` weights leather, chain and iron; increasing size shifts weight towards iron. `goldenArmor` uses only gold and diamond; diamond remains the minority even at maximum size. `pickWeapon` uses material-matching swords, axes and hoes. Every equipped slot receives the vanilla-like `0.085F` drop chance.

- [ ] **Step 4: Delegate from `BlueSlimeEntity.finalizeSpawn`**

Replace the current private equipment methods with:

```java
SlimeEquipmentRules.equip(this, level.getRandom(), difficulty);
```

Expose a package-private query without changing synced data:

```java
boolean isGoldenVariant() {
    return this.isGolden();
}
```

- [ ] **Step 5: Run tests and compilation**

Run:

```powershell
python -m pytest tools/tests/test_base_slime_equipment.py -q
.\gradlew.bat compileJava
```

Expected: PASS and `BUILD SUCCESSFUL`.

- [ ] **Step 6: Commit the gameplay correction**

```powershell
git add src/main/java/com/Momik/usless_mobs/entity/SlimeEquipmentRules.java src/main/java/com/Momik/usless_mobs/entity/BlueSlimeEntity.java tools/tests/test_base_slime_equipment.py
git commit -m "feat: balance material-aware slime equipment"
```

### Task 5: Attach slime equipment without orbiting or floating

**Files:**
- Modify: `src/main/java/com/Momik/usless_mobs/client/SlimeEquipmentLayer.java`
- Modify: `src/main/java/com/Momik/usless_mobs/client/BlueSlimeRenderer.java`
- Create: `tools/tests/test_slime_equipment_layer.py`

- [ ] **Step 1: Write the failing render contract**

```python
def test_equipment_uses_fixed_named_attachments_not_age_rotation():
    source = LAYER.read_text(encoding="utf-8")
    assert "ageInTicks *" not in source
    assert "yaw + 60.0F" not in source
    assert "yaw + 120.0F" not in source
    for name in ("renderHelmet", "renderChest", "renderLegs", "renderBoots", "renderWeapon"):
        assert f"void {name}" in source


def test_attachment_scale_tracks_slime_size_once():
    source = LAYER.read_text(encoding="utf-8")
    assert source.count("float slimeScale = 0.5F * slime.getSize();") == 1
    assert "ItemDisplayContext.HEAD" in source
    assert "ItemDisplayContext.THIRD_PERSON_RIGHT_HAND" in source
```

- [ ] **Step 2: Run tests and confirm failure on the current orbiting implementation**

Run: `python -m pytest tools/tests/test_slime_equipment_layer.py -q`

Expected: FAIL because the layer rotates five ground-item renders around the slime.

- [ ] **Step 3: Implement stable body-relative transforms**

```java
float slimeScale = 0.5F * slime.getSize();
renderHelmet(poseStack, bufferSource, packedLight, slime, helmet, slimeScale);
renderChest(poseStack, bufferSource, packedLight, slime, chest, slimeScale);
renderLegs(poseStack, bufferSource, packedLight, slime, legs, slimeScale);
renderBoots(poseStack, bufferSource, packedLight, slime, feet, slimeScale);
renderWeapon(poseStack, bufferSource, packedLight, slime, mainhand, slimeScale);
```

Helmet uses `HEAD` at the top centre. Chest, legs and boots use fixed front-facing `FIXED` transforms at descending body heights. The weapon uses `THIRD_PERSON_RIGHT_HAND` on the slime's right side with one restrained bounce derived from `slime.oSquish`/`slime.squish`; no item rotates around the body and no transform reads world time.

- [ ] **Step 4: Run tests and compilation**

Run:

```powershell
python -m pytest tools/tests/test_slime_equipment_layer.py -q
.\gradlew.bat compileJava
```

Expected: PASS and `BUILD SUCCESSFUL`.

- [ ] **Step 5: Perform a focused client checkpoint**

Spawn size-3 and maximum-size ordinary and golden slimes with each permitted equipment type. Capture front and side views. Required result: every item remains attached while jumping, no item orbits, helmet is above the body, chest/legs/boots descend in order, weapon follows the right side and all items remain inside a visually plausible distance from the hitbox.

- [ ] **Step 6: Commit the visual correction**

```powershell
git add src/main/java/com/Momik/usless_mobs/client/SlimeEquipmentLayer.java src/main/java/com/Momik/usless_mobs/client/BlueSlimeRenderer.java tools/tests/test_slime_equipment_layer.py
git commit -m "fix: attach equipped items to slime bodies"
```

### Task 6: Add deterministic distribution simulation

**Files:**
- Create: `tools/umr_core/slime_equipment_sim.py`
- Create: `tools/umr_core/tests/test_slime_equipment_sim.py`
- Create: `Modelle/Exports/model_qa/slime_equipment_distribution.json`

- [ ] **Step 1: Write failing distribution tests**

```python
def test_golden_enchant_rate_exceeds_diamond_because_of_enchantability():
    report = simulate(seed=90641, spawns_per_case=100_000)
    assert report["gold_weapon"]["enchanted_rate"] > report["diamond_weapon"]["enchanted_rate"]


def test_no_forbidden_material_or_weapon_is_generated():
    report = simulate(seed=90641, spawns_per_case=100_000)
    assert not ({"netherite", "wood"} & set(report["materials"]))
    assert set(report["weapon_types"]) == {"sword", "axe", "hoe"}


def test_equipment_is_special_not_common():
    report = simulate(seed=90641, spawns_per_case=100_000)
    assert report["ordinary_size_3"]["any_equipment_rate"] < 0.30
    assert report["golden_max"]["full_set_rate"] < 0.01
```

- [ ] **Step 2: Run the test and confirm failure**

Run: `python -m pytest tools/umr_core/tests/test_slime_equipment_sim.py -q`

Expected: FAIL because the simulator does not exist.

- [ ] **Step 3: Implement a seeded mirror of the Java constants**

The simulator declares the same named constants and emits counts plus rates for every size, difficulty, golden state, material, weapon type, equipped slot and enchantment state. A test compares the numeric Java literals with the Python constants so the mirror cannot silently drift.

```python
def simulate(seed: int, spawns_per_case: int) -> dict:
    rng = random.Random(seed)
    report = new_report(seed, spawns_per_case)
    for golden in (False, True):
        for size in range(3, 7):
            for difficulty, local in DIFFICULTIES.items():
                for _ in range(spawns_per_case):
                    record(report, roll_case(rng, golden, size, difficulty, local))
    return finalize(report)
```

- [ ] **Step 4: Generate and verify the evidence**

Run:

```powershell
python tools/umr_core/slime_equipment_sim.py --seed 90641 --spawns-per-case 100000 --write
python -m pytest tools/umr_core/tests/test_slime_equipment_sim.py -q
```

Expected: `SLIME_EQUIPMENT_SIM_PASS` and all tests PASS.

- [ ] **Step 5: Commit the simulator**

```powershell
git add tools/umr_core/slime_equipment_sim.py tools/umr_core/tests/test_slime_equipment_sim.py Modelle/Exports/model_qa/slime_equipment_distribution.json
git commit -m "test: simulate slime equipment distribution"
```

### Task 7: Record the current Base-UMR state without activating endgame

**Files:**
- Modify: `docs/UMR_ACTIVE_PROJECT_STATE.md`
- Modify: `Modelle/Exports/model_qa/umr_core_audit.md`

- [ ] **Step 1: Add the verified baseline**

Record the exact commands and results:

```text
UMR_PROJECT_TRUTH_PASS
89 focused mob-quality tests passed
UMR_CORE_AUDIT_PASS mobs=22
SLIME_EQUIPMENT_SIM_PASS
```

The document links the separation specification and states that Tripo equipment, True armour, crowns, altar quests, arena dimensions and the Further-Endgame world selector are paused.

- [ ] **Step 2: Add the follow-up plan order**

```text
1. Slime family behaviour, drops, animation and sound plan
2. Land-mob rework completion plan
3. Water-mob rework completion plan
4. Helping Allay and utility-mob completion plan
5. Corrupted Silverfish, Soul Endermite and Void content plan
6. Boss-candidate Base-UMR versus Further-Endgame classification plan
7. Base advancements, loot and release acceptance plan
```

Each follow-up plan starts from explicit `review` or `fail` records in `umr_core_audit.json`; it may not regenerate a model merely because an old screenshot looked wrong.

- [ ] **Step 3: Check documentation and commit**

Run: `git diff --check`

Expected: no whitespace errors.

```powershell
git add docs/UMR_ACTIVE_PROJECT_STATE.md Modelle/Exports/model_qa/umr_core_audit.md
git commit -m "docs: record base UMR mob audit baseline"
```

### Task 8: Verify the first Base-UMR package

**Files:**
- Modify: `tools/verify_release_jar.py`
- Test: `tools/tests/test_verify_release_jar.py`

- [ ] **Step 1: Require the new production class in the release JAR**

```python
required_entries.add(
    "com/Momik/usless_mobs/entity/SlimeEquipmentRules.class"
)
```

Do not add audit reports or planning documents to the JAR.

- [ ] **Step 2: Run all focused checks**

Run:

```powershell
python tools/verify_umr_project_truth.py
python -m pytest tools/umr_core/tests tools/tests/test_base_slime_equipment.py tools/tests/test_slime_equipment_layer.py tools/tests/test_base_umr_content_boundary.py tools/tests/test_entity_quality_matrix.py tools/tests/test_exact_mesh_alignment.py tools/tests/test_hybrid_rig_contract.py tools/tests/test_remaining_mob_renderers.py -q
.\gradlew.bat clean build
python tools/verify_release_jar.py
git diff --check
```

Expected: project truth PASS, pytest PASS, `BUILD SUCCESSFUL`, `RELEASE_JAR_PASS`, and no whitespace errors.

- [ ] **Step 3: Run the real client acceptance**

Start `runClient` and verify an ordinary and golden slime at sizes 3 and maximum size on Easy, Normal and Hard. Confirm material pools, attached visuals, enchantment glint, jump animation, hitbox, drops and absence of log errors. Repeat with two connected local players to verify equipment state synchronization.

- [ ] **Step 4: Commit release verification**

```powershell
git add tools/verify_release_jar.py tools/tests/test_verify_release_jar.py
git commit -m "test: verify base UMR slime equipment release"
```

## Follow-up boundary

This plan deliberately stops after the shared audit and corrected slime-equipment slice. It does not implement the Further-Endgame selector, True equipment, crowns, Tripo generation, altars, NPC questlines, arena dimensions or endgame advancements. The generated audit provides the concrete evidence required to write the next mob-family plan without guessing.
