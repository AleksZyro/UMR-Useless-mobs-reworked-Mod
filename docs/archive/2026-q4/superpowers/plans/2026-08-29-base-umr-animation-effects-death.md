# Base UMR Animation, Effects and Death Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Make every Base-UMR mob move naturally, communicate attacks clearly and finish with a reliable mob-specific death sequence.

**Architecture:** Extend the existing `ExactRigPose`, `ExactAnimationLod` and renderer-specific layers instead of replacing approved Tripo meshes. Server entities own action timing and damage; client renderers derive bounded poses from synced state. A small shared death-state helper prevents duplicate loot and stuck corpses.

**Tech Stack:** Forge 1.20.1, GeckoLib 4.8.3, Java 17, Tripo Exact Mesh, Blockbench QA rigs, Python source/asset contracts

---

### Task 1: Define shared pose and death contracts

**Files:**
- Create: `src/main/java/com/Momik/usless_mobs/entity/CustomDeathState.java`
- Modify: `src/main/java/com/Momik/usless_mobs/client/ExactRigPose.java`
- Create: `tools/tests/test_base_mob_animation_death.py`

- [ ] **Step 1: Write failing state-contract tests**

```python
def test_death_state_is_bounded_and_single_shot():
    source = (ENTITY_ROOT / "CustomDeathState.java").read_text(encoding="utf-8")
    assert "beginOnce" in source
    assert "Math.min" in source
    assert "isComplete" in source

def test_exact_pose_caches_trigonometry():
    source = (CLIENT_ROOT / "ExactRigPose.java").read_text(encoding="utf-8")
    assert "record PoseFrame" in source
    assert source.count("Mth.sin") < 24
```

- [ ] **Step 2: Run the red test**

Run: `python -m pytest tools/tests/test_base_mob_animation_death.py -q`

Expected: failure because `CustomDeathState` is absent.

- [ ] **Step 3: Implement the state object**

```java
public final class CustomDeathState {
    private int ticks;
    private boolean started;
    public boolean beginOnce() { if (started) return false; started = true; return true; }
    public int tick(int duration) { ticks = Math.min(duration, ticks + 1); return ticks; }
    public boolean isComplete(int duration) { return started && ticks >= duration; }
    public float progress(int duration, float partialTick) {
        return Mth.clamp((ticks + partialTick) / (float) duration, 0.0F, 1.0F);
    }
}
```

Add a `PoseFrame` record that computes walk sine/cosine, speed, attack progress and death progress once per rendered entity.

- [ ] **Step 4: Run tests and compile**

Run: `python -m pytest tools/tests/test_base_mob_animation_death.py tools/tests/test_hybrid_rig_contract.py -q`

Run: `.\gradlew.bat compileJava`

Expected: pass.

- [ ] **Step 5: Commit**

```powershell
git add src/main/java/com/Momik/usless_mobs/entity/CustomDeathState.java src/main/java/com/Momik/usless_mobs/client/ExactRigPose.java tools/tests/test_base_mob_animation_death.py
git commit -m "feat: define shared mob pose and death state"
```

### Task 2: Polish slime and GeckoLib animation states

**Files:**
- Modify: `src/main/resources/assets/usless_mobs/animations/king_slime.animation.json`
- Modify: `src/main/resources/assets/usless_mobs/animations/celestial_slime.animation.json`
- Modify: `src/main/resources/assets/usless_mobs/animations/soul_endermite.animation.json`
- Modify: `src/main/resources/assets/usless_mobs/animations/void_reaper.animation.json`
- Modify: `src/main/java/com/Momik/usless_mobs/client/KingSlimeModel.java`
- Modify: `src/main/java/com/Momik/usless_mobs/client/CelestialSlimeModel.java`
- Modify: `src/main/mobs/endermite/java/net/mysith/client/SoulEndermiteModel.java`
- Modify: `src/main/mobs/endermite/java/net/mysith/client/VoidReaperModel.java`
- Test: `tools/tests/test_base_mob_animation_death.py`

- [ ] **Step 1: Require named clips**

```python
REQUIRED = {"idle", "move", "attack", "special", "hurt", "death"}
def test_geckolib_mobs_expose_complete_clip_sets():
    for path in GECKO_ANIMATIONS:
        names = json.loads(path.read_text(encoding="utf-8"))["animations"].keys()
        assert all(any(part in name for name in names) for part in REQUIRED), path.name
```

- [ ] **Step 2: Run the red animation test**

Run: `python -m pytest tools/tests/test_base_mob_animation_death.py::test_geckolib_mobs_expose_complete_clip_sets -q`

Expected: missing clips are reported.

- [ ] **Step 3: Add clips with fixed timing**

Slime move clips use compress/launch/land phases; Soul Endermite uses segmented body wave; Void Reaper uses opposite arm/leg walk and weapon-leading attack. Death clips are non-looping and remain between 20 and 60 ticks. Controllers select death first, then special/attack, then movement, then idle.

- [ ] **Step 4: Verify animation JSON and compilation**

Run: `python -m pytest tools/tests/test_base_mob_animation_death.py tools/tests/test_dedicated_tripo_entities.py -q`

Run: `.\gradlew.bat compileJava`

Expected: pass.

- [ ] **Step 5: Commit**

```powershell
git add src/main/resources/assets/usless_mobs/animations src/main/java/com/Momik/usless_mobs/client src/main/mobs/endermite/java/net/mysith/client tools/tests/test_base_mob_animation_death.py
git commit -m "feat: complete geckolib mob animation states"
```

### Task 3: Correct land Exact-Mesh locomotion and held items

**Files:**
- Modify: `src/main/java/com/Momik/usless_mobs/client/ExactRigPose.java`
- Modify: `src/main/java/com/Momik/usless_mobs/client/ExactHeldItemLayer.java`
- Modify: `src/main/java/com/Momik/usless_mobs/client/FrostStrayRenderer.java`
- Modify: `src/main/java/com/Momik/usless_mobs/client/WebCaveSpiderRenderer.java`
- Modify: `src/main/java/com/Momik/usless_mobs/client/LivingPolarBearRenderer.java`
- Modify: `src/main/java/com/Momik/usless_mobs/client/LivingOcelotRenderer.java`
- Modify: `src/main/java/com/Momik/usless_mobs/client/RootedHuskRenderer.java`
- Test: `tools/tests/test_hybrid_rig_contract.py`

- [ ] **Step 1: Add phase and forward-axis contracts**

```python
def test_land_rigs_have_independent_limb_phases_and_forward_axis():
    pose = (CLIENT_ROOT / "ExactRigPose.java").read_text(encoding="utf-8")
    for token in ("leftLeg", "rightLeg", "leftArm", "rightArm", "spiderLegPhase"):
        assert token in pose
    spider = (CLIENT_ROOT / "WebCaveSpiderRenderer.java").read_text(encoding="utf-8")
    assert "FORWARD_YAW_DEGREES" in spider
```

- [ ] **Step 2: Run the red rig contract**

Run: `python -m pytest tools/tests/test_hybrid_rig_contract.py -q`

Expected: failure for missing independent pose fields or explicit axis constant.

- [ ] **Step 3: Implement gait-specific poses**

Use opposite phases for bipeds, diagonal phase pairs for spider legs, walk/trot phases for bear and ocelot, and delayed spine/head/tail response. Add `ExactHeldItemLayer.BowPose` with bow hand, draw hand, shoulder and aim pitch/yaw so the Frost Stray bow remains between both hands and points at its target.

- [ ] **Step 4: Verify contracts and compile**

Run: `python -m pytest tools/tests/test_hybrid_rig_contract.py tools/tests/test_remaining_mob_renderers.py -q`

Run: `.\gradlew.bat compileJava`

Expected: pass.

- [ ] **Step 5: Commit**

```powershell
git add src/main/java/com/Momik/usless_mobs/client tools/tests/test_hybrid_rig_contract.py
git commit -m "fix: naturalize land mob movement and bow pose"
```

### Task 4: Correct swimming and flying Exact-Mesh motion

**Files:**
- Modify: `src/main/java/com/Momik/usless_mobs/client/ExactRigPose.java`
- Modify: `src/main/java/com/Momik/usless_mobs/client/HelpingAllayExactLayer.java`
- Modify: `src/main/java/com/Momik/usless_mobs/client/LivingSquidRenderer.java`
- Modify: `src/main/java/com/Momik/usless_mobs/client/GiantSquidRenderer.java`
- Modify: `src/main/java/com/Momik/usless_mobs/client/LivingGlowSquidRenderer.java`
- Modify: `src/main/java/com/Momik/usless_mobs/client/LivingAxolotlRenderer.java`
- Modify: `src/main/java/com/Momik/usless_mobs/client/LivingBatRenderer.java`
- Modify: `src/main/java/com/Momik/usless_mobs/client/OctopusRenderer.java`
- Test: `tools/tests/test_hybrid_rig_contract.py`

- [ ] **Step 1: Require speed-scaled appendage motion**

```python
def test_water_and_flight_pose_amplitudes_follow_speed():
    pose = (CLIENT_ROOT / "ExactRigPose.java").read_text(encoding="utf-8")
    for token in ("tentacleWave", "tailWave", "gillPulse", "wingBeat", "bodyPitch"):
        assert token in pose
    assert "movementSpeed" in pose
```

- [ ] **Step 2: Run the red pose test**

Run: `python -m pytest tools/tests/test_hybrid_rig_contract.py -q`

Expected: missing pose channels are reported.

- [ ] **Step 3: Implement continuous waves and lift**

Drive squid/octopus tentacles with phase offsets along the body axis, axolotl tail and gills with speed-scaled waves, and Allay/Bat wings with lift-aware beats plus body pitch. Clamp every rotation and retain existing LOD short-circuiting.

- [ ] **Step 4: Verify and compile**

Run: `python -m pytest tools/tests/test_hybrid_rig_contract.py tools/tests/test_exact_mesh_performance_budget.py -q`

Run: `.\gradlew.bat compileJava`

Expected: pass.

- [ ] **Step 5: Commit**

```powershell
git add src/main/java/com/Momik/usless_mobs/client tools/tests
git commit -m "fix: naturalize swimming and flight animation"
```

### Task 5: Add telegraphed special effects

**Files:**
- Modify: `src/main/java/com/Momik/usless_mobs/entity/FrostStrayEntity.java`
- Modify: `src/main/java/com/Momik/usless_mobs/entity/WebCaveSpiderEntity.java`
- Modify: `src/main/java/com/Momik/usless_mobs/entity/LivingGlowSquidEntity.java`
- Modify: `src/main/java/com/Momik/usless_mobs/entity/LivingBossEntity.java`
- Modify: `src/main/java/com/Momik/usless_mobs/entity/WitchBossEntity.java`
- Modify: `src/main/java/com/Momik/usless_mobs/entity/GiantSquidEntity.java`
- Test: `tools/tests/test_base_mob_animation_death.py`

- [ ] **Step 1: Write warning/action/recovery tests**

```python
def test_special_attacks_have_three_bounded_phases():
    for path in SPECIAL_ENTITY_FILES:
        source = path.read_text(encoding="utf-8")
        assert "TELEGRAPH_TICKS" in source
        assert "RECOVERY_TICKS" in source
        assert "COOLDOWN_TICKS" in source
        assert "inflate(" in source or "distanceToSqr" in source
```

- [ ] **Step 2: Run the red special-attack test**

Run: `python -m pytest tools/tests/test_base_mob_animation_death.py::test_special_attacks_have_three_bounded_phases -q`

Expected: entities without explicit phase constants fail.

- [ ] **Step 3: Implement phase machines**

Frost wave, web trap, glow flash, root cage, witch transformation/hounds and squid ink attacks each use one telegraph timer, one damage/effect application, one recovery timer and one cooldown. Cap affected targets at 16 and emitted server particle batches at 64 per activation.

- [ ] **Step 4: Run focused boss/ability suites**

Run: `python -m pytest tools/tests/test_base_mob_animation_death.py tools/tests/test_living_boss_expansion.py tools/tests/test_rabbit_transformation.py tools/tests/test_giant_squid_boss.py -q`

Expected: pass.

- [ ] **Step 5: Commit**

```powershell
git add src/main/java/com/Momik/usless_mobs/entity tools/tests
git commit -m "feat: telegraph base mob special attacks"
```

### Task 6: Add reliable mob-specific death sequences

**Files:**
- Modify: all 19 entity classes under `src/main/java/com/Momik/usless_mobs/entity/`
- Modify: `src/main/mobs/endermite/java/net/mysith/entity/SoulEndermite.java`
- Modify: `src/main/mobs/endermite/java/net/mysith/entity/VoidReaperEntity.java`
- Modify: `src/main/mobs/endermite/java/net/mysith/silverfish/CorruptedSilverfishEntity.java`
- Modify: corresponding renderers and models listed in Tasks 2–4
- Test: `tools/tests/test_base_mob_animation_death.py`

- [ ] **Step 1: Require single-shot death, frozen combat and a timeout**

```python
def test_every_core_entity_has_safe_custom_death():
    for path in CORE_ENTITY_FILES:
        source = path.read_text(encoding="utf-8")
        assert "CustomDeathState" in source
        assert "setTarget(null)" in source
        assert "deathTime" in source
        assert "remove(RemovalReason.KILLED)" in source
```

- [ ] **Step 2: Run the red death suite**

Run: `python -m pytest tools/tests/test_base_mob_animation_death.py -q`

Expected: every not-yet-migrated entity is listed.

- [ ] **Step 3: Implement family-specific progress curves**

Use 24 ticks for small mobs, 32 for normal mobs and 60 for bosses. Stop navigation and targeting on entry, block attacks while dying, and emit the one-shot sound/particle marker only when `beginOnce()` succeeds. Vanilla's death flow remains the sole loot caller before `tickDeath`; the custom sequence only delays final removal and must never call `dropAllDeathLoot` or `dropCustomDeathLoot`. Renderers map progress to collapse: slime compression, spider leg fold, swimmer drift/sink, flier loss of lift, biped weapon release/kneel.

- [ ] **Step 4: Verify full animation suite and build**

Run: `python -m pytest tools/tests/test_base_mob_animation_death.py tools/tests/test_hybrid_rig_contract.py tools/tests/test_remaining_mob_renderers.py -q`

Run: `.\gradlew.bat clean build`

Expected: tests pass and `BUILD SUCCESSFUL`.

- [ ] **Step 5: Commit**

```powershell
git add src/main/java src/main/mobs/endermite/java tools/tests
git commit -m "feat: add safe custom mob death animations"
```
