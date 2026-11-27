# Base UMR Loot and Functions Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Give all 22 Base-UMR mobs reachable, useful and balanced loot without activating Further Endgame progression.

**Architecture:** Keep ordinary quantities in entity drop methods or loot data and isolate conditional rewards in focused item/entity helpers. Existing useful items stay intact; new utility items use server-authoritative cooldowns and bounded effects. The core mob catalogue is the machine-readable source of truth.

**Tech Stack:** Forge 47.4.16, Minecraft 1.20.1, Java 17, JSON recipes/models, Python contract tests, Gradle

---

### Task 1: Lock the Base-UMR loot boundary

**Files:**
- Modify: `tools/umr_core/core_mob_catalog.json`
- Create: `tools/tests/test_base_mob_loot_functions.py`
- Modify: `tools/tests/test_base_umr_content_boundary.py`

- [ ] **Step 1: Write the failing catalogue test**

```python
def test_every_core_mob_has_a_base_reward():
    mobs = json.loads(CATALOG.read_text(encoding="utf-8"))
    assert len(mobs) == 22
    assert all(mob["base_drops"] or mob["base_role"] == "utility" for mob in mobs)

def test_further_endgame_rewards_are_not_base_drops():
    blocked = {"void_vitality_template", "celestial_vitality_template",
               "balance_upgrade_template", "true_void_template",
               "true_celestial_template", "true_living_template"}
    mobs = json.loads(CATALOG.read_text(encoding="utf-8"))
    assert not blocked.intersection({drop for mob in mobs for drop in mob["base_drops"]})
```

- [ ] **Step 2: Run the red test**

Run: `python -m pytest tools/tests/test_base_mob_loot_functions.py tools/tests/test_base_umr_content_boundary.py -q`

Expected: failure listing the currently empty boss/passive entries.

- [ ] **Step 3: Update all 22 `base_drops` arrays**

Use these exact new IDs where required: `web_gland`, `pressurized_ink_sac`, `giant_ink_heart`, `witch_sigil`, `living_boss_trophy`, `giant_squid_trophy`, `void_reaper_trophy`. Keep existing material IDs unchanged.

- [ ] **Step 4: Run the boundary tests**

Run: `python -m pytest tools/tests/test_base_mob_loot_functions.py tools/tests/test_base_umr_content_boundary.py -q`

Expected: all tests pass.

- [ ] **Step 5: Commit**

```powershell
git add tools/umr_core/core_mob_catalog.json tools/tests/test_base_mob_loot_functions.py tools/tests/test_base_umr_content_boundary.py
git commit -m "test: define useful base mob rewards"
```

### Task 2: Add focused utility item classes

**Files:**
- Create: `src/main/java/com/Momik/usless_mobs/item/VoidSlimeballItem.java`
- Create: `src/main/java/com/Momik/usless_mobs/item/CelestialCrystalItem.java`
- Create: `src/main/java/com/Momik/usless_mobs/item/FrostCoreItem.java`
- Create: `src/main/java/com/Momik/usless_mobs/item/CoralScaleItem.java`
- Create: `src/main/java/com/Momik/usless_mobs/item/WebGlandItem.java`
- Create: `src/main/java/com/Momik/usless_mobs/item/PressurizedInkSacItem.java`
- Create: `src/main/java/com/Momik/usless_mobs/item/LivingCoreItem.java`
- Modify: `src/main/java/com/Momik/usless_mobs/registry/ModItems.java`
- Modify: `src/main/mobs/endermite/java/net/mysith/registry/ModItems.java`
- Test: `tools/tests/test_base_mob_loot_functions.py`

- [ ] **Step 1: Write source-contract tests for bounded powers**

```python
def test_active_loot_has_cooldowns_and_server_guards():
    for name in ("VoidSlimeballItem", "CelestialCrystalItem", "FrostCoreItem",
                 "CoralScaleItem", "WebGlandItem", "PressurizedInkSacItem", "LivingCoreItem"):
        source = (ITEM_ROOT / f"{name}.java").read_text(encoding="utf-8")
        assert "level.isClientSide" in source
        assert "addCooldown" in source
        assert "instabuild" in source
```

- [ ] **Step 2: Run the red item test**

Run: `python -m pytest tools/tests/test_base_mob_loot_functions.py::test_active_loot_has_cooldowns_and_server_guards -q`

Expected: failure because the seven classes do not exist.

- [ ] **Step 3: Implement the common use pattern**

Each class must use this complete server-authoritative shape, with its own effect body and cooldown:

```java
ItemStack stack = player.getItemInHand(hand);
if (player.getCooldowns().isOnCooldown(this)) return InteractionResultHolder.fail(stack);
if (!level.isClientSide) {
    applyPower((ServerLevel) level, player);
    player.getCooldowns().addCooldown(this, cooldownTicks);
    if (!player.getAbilities().instabuild) stack.shrink(1);
}
return InteractionResultHolder.sidedSuccess(stack, level.isClientSide);
```

Use these limits: Void teleport 8 blocks/240 ticks with collision-safe destination; Celestial heal 4 health plus Darkness removal/400 ticks; Frost radius 5/500 ticks and no permanent block conversion; Coral water-only Resistance 10 seconds plus Water Breathing 30 seconds/500 ticks; Web radius 3/240 ticks with at most 8 affected mobs; Ink radius 5/300 ticks with Darkness 6 seconds; Living shield Absorption II for 20 seconds/1200 ticks.

- [ ] **Step 4: Register the classes without changing registry IDs**

Replace the main-registry plain `Item` factories for `VOID_SCHLEIMBALL`, `FROST_CORE`, `CORAL_SCALE`, and `LIVING_CORE`; replace `CELESTIAL_CRYSTAL` in `net.mysith.registry.ModItems`. Register new `WEB_GLAND` and `PRESSURIZED_INK_SAC` constants in the main registry.

- [ ] **Step 5: Compile and run the focused tests**

Run: `python -m pytest tools/tests/test_base_mob_loot_functions.py -q`

Run: `.\gradlew.bat compileJava`

Expected: tests pass and Gradle ends with `BUILD SUCCESSFUL`.

- [ ] **Step 6: Commit**

```powershell
git add src/main/java/com/Momik/usless_mobs/item src/main/java/com/Momik/usless_mobs/registry/ModItems.java src/main/mobs/endermite/java/net/mysith/registry/ModItems.java tools/tests/test_base_mob_loot_functions.py
git commit -m "feat: add active base mob loot powers"
```

### Task 3: Complete land and water mob drops

**Files:**
- Modify: `src/main/java/com/Momik/usless_mobs/entity/WebCaveSpiderEntity.java`
- Modify: `src/main/java/com/Momik/usless_mobs/entity/LivingSquidEntity.java`
- Modify: `src/main/java/com/Momik/usless_mobs/entity/GiantSquidEntity.java`
- Modify: `src/main/java/com/Momik/usless_mobs/entity/OctopusEntity.java`
- Modify: `src/main/java/com/Momik/usless_mobs/entity/RootedHuskEntity.java`
- Modify: `src/main/java/com/Momik/usless_mobs/entity/LivingGlowSquidEntity.java`
- Modify: `src/main/java/com/Momik/usless_mobs/entity/LivingBatEntity.java`
- Test: `tools/tests/test_base_mob_loot_functions.py`

- [ ] **Step 1: Add failing player-kill and Looting contracts**

```python
def test_combat_drops_require_player_credit_and_clamp_looting():
    for path in COMBAT_DROP_ENTITIES:
        source = path.read_text(encoding="utf-8")
        assert "recentlyHit" in source
        assert "Math.max(0, looting)" in source
        assert "spawnAtLocation" in source
```

- [ ] **Step 2: Run the red contract**

Run: `python -m pytest tools/tests/test_base_mob_loot_functions.py::test_combat_drops_require_player_credit_and_clamp_looting -q`

Expected: failure naming entities without custom drops.

- [ ] **Step 3: Add exact drops**

Use `safeLooting = Math.max(0, looting)`. Spider: 1 web gland at 35% + 8% per Looting. Squid: 1–2 pressurised ink sacs. Giant Squid: guaranteed heart and trophy plus 4–7 ink sacs. Octopus: 1–2 tentacles plus vanilla ink. Rooted Husk: 1–2 tissue and 12% + 4% per Looting Nature Crystal. Glow Squid: 1 flare at 40% + 10% per Looting. Bat: wing at 12% + 4% per Looting when player-credited.

- [ ] **Step 4: Verify tests and compilation**

Run: `python -m pytest tools/tests/test_base_mob_loot_functions.py -q`

Run: `.\gradlew.bat compileJava`

Expected: both pass.

- [ ] **Step 5: Commit**

```powershell
git add src/main/java/com/Momik/usless_mobs/entity tools/tests/test_base_mob_loot_functions.py
git commit -m "feat: complete land and water mob drops"
```

### Task 4: Add renewable passive rewards

**Files:**
- Create: `src/main/java/com/Momik/usless_mobs/entity/BaseMobGiftCooldown.java`
- Modify: `src/main/java/com/Momik/usless_mobs/entity/HelpingAllayEntity.java`
- Modify: `src/main/java/com/Momik/usless_mobs/entity/LivingAxolotlEntity.java`
- Modify: `src/main/java/com/Momik/usless_mobs/entity/LivingPolarBearEntity.java`
- Modify: `src/main/java/com/Momik/usless_mobs/entity/LivingOcelotEntity.java`
- Modify: `src/main/java/com/Momik/usless_mobs/entity/LivingBatEntity.java`
- Test: `tools/tests/test_base_mob_loot_functions.py`

- [ ] **Step 1: Write persistence and cooldown tests**

```python
def test_passive_rewards_use_per_entity_persistent_cooldowns():
    helper = (ENTITY_ROOT / "BaseMobGiftCooldown.java").read_text(encoding="utf-8")
    assert 'getPersistentData()' in helper
    assert 'level().getGameTime()' in helper
    for name in PASSIVE_REWARD_ENTITIES:
        assert "BaseMobGiftCooldown.tryReward" in (ENTITY_ROOT / name).read_text(encoding="utf-8")
```

- [ ] **Step 2: Run the red passive test**

Run: `python -m pytest tools/tests/test_base_mob_loot_functions.py::test_passive_rewards_use_per_entity_persistent_cooldowns -q`

Expected: failure because the helper does not exist.

- [ ] **Step 3: Implement the helper**

```java
public static boolean tryReward(Mob mob, String key, long cooldownTicks) {
    long now = mob.level().getGameTime();
    CompoundTag data = mob.getPersistentData();
    long next = data.getLong(key);
    if (now < next) return false;
    data.putLong(key, now + cooldownTicks);
    return true;
}
```

Call it only after successful entity-specific interactions: Allay completed help, Axolotl accepted tropical fish, Polar Bear accepted fish while calm, Ocelot completed hunt/bond action, Bat changed natural roost. Use at least one Minecraft day between rewards from the same entity.

- [ ] **Step 4: Run tests and compile**

Run: `python -m pytest tools/tests/test_base_mob_loot_functions.py -q`

Run: `.\gradlew.bat compileJava`

Expected: pass.

- [ ] **Step 5: Commit**

```powershell
git add src/main/java/com/Momik/usless_mobs/entity tools/tests/test_base_mob_loot_functions.py
git commit -m "feat: reward nonlethal mob interactions"
```

### Task 5: Separate boss rewards from Further Endgame

**Files:**
- Modify: `src/main/java/com/Momik/usless_mobs/entity/KingSlimeEntity.java`
- Modify: `src/main/java/com/Momik/usless_mobs/entity/CelestialSlimeEntity.java`
- Modify: `src/main/java/com/Momik/usless_mobs/entity/EnderSlimeEntity.java`
- Modify: `src/main/java/com/Momik/usless_mobs/entity/LivingBossEntity.java`
- Modify: `src/main/java/com/Momik/usless_mobs/entity/WitchBossEntity.java`
- Modify: `src/main/mobs/endermite/java/net/mysith/entity/VoidReaperEntity.java`
- Modify: `src/main/java/com/Momik/usless_mobs/registry/ModItems.java`
- Modify: `src/main/mobs/endermite/java/net/mysith/registry/ModItems.java`
- Test: `tools/tests/test_base_mob_loot_functions.py`

- [ ] **Step 1: Write the failing runtime boundary test**

```python
def test_base_drop_methods_do_not_spawn_endgame_items():
    blocked = ("VITALITY_TEMPLATE", "TRUE_VOID_TEMPLATE", "TRUE_CELESTIAL_TEMPLATE",
               "TRUE_LIVING_TEMPLATE", "BALANCE_UPGRADE_TEMPLATE", "_TALISMAN")
    for path in BOSS_ENTITY_FILES:
        body = drop_method(path.read_text(encoding="utf-8"))
        assert not any(token in body for token in blocked), path.name
```

- [ ] **Step 2: Run it and confirm existing violations**

Run: `python -m pytest tools/tests/test_base_mob_loot_functions.py::test_base_drop_methods_do_not_spawn_endgame_items -q`

Expected: failure for current template/talisman drops.

- [ ] **Step 3: Replace endgame drops with Base-UMR rewards**

Keep guaranteed identity materials, trophies and `BossDifficultyProfile` quantity scaling. Register `WITCH_SIGIL` and `LIVING_BOSS_TROPHY` in the main registry and `VOID_REAPER_TROPHY` in `net.mysith.registry.ModItems`, all as stack-size-one items. Do not remove any reserved endgame registry entry or asset.

- [ ] **Step 4: Verify boss contracts**

Run: `python -m pytest tools/tests/test_base_mob_loot_functions.py tools/tests/test_boss_difficulty_profiles.py tools/tests/test_base_umr_content_boundary.py -q`

Expected: pass.

- [ ] **Step 5: Commit**

```powershell
git add src/main/java/com/Momik/usless_mobs/entity src/main/mobs/endermite/java/net/mysith/entity/VoidReaperEntity.java src/main/java/com/Momik/usless_mobs/registry/ModItems.java src/main/mobs/endermite/java/net/mysith/registry/ModItems.java tools/tests/test_base_mob_loot_functions.py
git commit -m "fix: keep boss loot inside base UMR"
```

### Task 6: Add recipes, models, localisation and reachability

**Files:**
- Create: `src/main/resources/data/usless_mobs/recipes/web_gland_to_string.json`
- Create: `src/main/resources/data/usless_mobs/recipes/web_gland_to_cobweb.json`
- Create: `src/main/resources/data/usless_mobs/recipes/cooked_tentacle.json`
- Create: `src/main/resources/data/usless_mobs/recipes/root_salve.json`
- Create: `src/main/resources/data/usless_mobs/recipes/coral_elixir.json`
- Modify: `src/main/resources/assets/usless_mobs/lang/en_us.json`
- Modify: `src/main/resources/assets/usless_mobs/lang/de_de.json`
- Create/Modify: matching files under `src/main/resources/assets/usless_mobs/models/item/`
- Modify: `tools/tests/test_survival_item_reachability.py`
- Modify: `tools/tests/test_item_model_texture_audit.py`

- [ ] **Step 1: Add recipe and asset reachability assertions**

```python
def test_every_catalogued_drop_is_registered_and_useful():
    drops = {drop for mob in catalog() for drop in mob["base_drops"]}
    assert drops <= registry_item_ids()
    assert drops <= direct_use_items() | recipe_ingredients() | direct_crafting_outputs()
```

- [ ] **Step 2: Run the red reachability suite**

Run: `python -m pytest tools/tests/test_survival_item_reachability.py tools/tests/test_item_model_texture_audit.py -q`

Expected: failures for new item recipes/models/language.

- [ ] **Step 3: Add exact JSON recipes and generated-item models**

Use `minecraft:item/generated` for flat utility drops and existing 64×64 textures until a separately approved texture replaces them. `cooked_tentacle` is a smelting recipe with 0.35 experience and 200 ticks. Root salve uses Living Tissue, honey bottle and brown mushroom. Coral elixir uses Coral Scale, water bottle and kelp.

- [ ] **Step 4: Verify all data and the clean build**

Run: `python -m pytest tools/tests/test_base_mob_loot_functions.py tools/tests/test_survival_item_reachability.py tools/tests/test_item_model_texture_audit.py tools/tests/test_localization_contract.py -q`

Run: `.\gradlew.bat clean build`

Expected: all tests pass and `BUILD SUCCESSFUL`.

- [ ] **Step 5: Commit**

```powershell
git add src/main/resources tools/tests
git commit -m "feat: complete base mob loot recipes"
```
