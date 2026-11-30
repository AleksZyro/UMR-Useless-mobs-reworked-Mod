from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / "src/main/java/com/Momik/usless_mobs/client/BackgroundVisualQa.java"


def test_head_detail_is_opt_in_and_keeps_full_body_death_sequence():
    source = SOURCE.read_text(encoding='utf-8')
    assert 'Boolean.getBoolean("umr.qa.headDetail")' in source
    assert 'runHeadDetailCaptureSequence(minecraft, server)' in source
    assert 'readyTicks - (HEAD_DETAIL_QA ? 90 : 0)' in source
    assert 'headDetailCameraActive ? 22.0D : 50.0D' in source
    assert 'headDetailCameraActive = false' in source
    assert '"head_detail_camera_active"' in source
    for name in ('front', 'quarter', 'opposite'):
        assert f'"-head-detail-{name}.png"' in source
    build = (ROOT / 'build.gradle').read_text()
    assert "property 'umr.qa.headDetail', project.property('umrQaHeadDetail')" in build
    runner = (ROOT / 'tools/visual_qa/run-pilot-review.ps1').read_text()
    assert '-PumrQaHeadDetail=' in runner
    assert 'if ($HeadDetail) { $qaExpected += 6 }' in runner


def test_capture_is_deferred_until_same_frame_render_end():
    source = SOURCE.read_text(encoding="utf-8")
    request = source.split("private static void capture(", 1)[1].split("private static", 1)[0]
    assert "Screenshot.grab(" not in request
    assert "pendingCaptures.add(new CaptureRequest(suffix, readyTicks))" in request
    assert "pendingCaptureCount.incrementAndGet()" in request
    render = source.split("public static void onRenderTick", 1)[1].split("private static", 1)[0]
    assert "TickEvent.Phase.START" in render
    assert "lastPoseSnapshot = null" in render
    assert "renderFrame++" in render
    assert "writeRenderedCapture(" in render
    assert "pendingCaptures.poll()" in render
    assert "pendingCaptureCount.decrementAndGet()" in render
    assert '"render_frame"' in source and '"capture_frame"' in source
    assert '"render_tick_end"' in source


def test_husk_pose_probe_starts_real_synced_attack_not_vanilla_swing():
    source = SOURCE.read_text(encoding="utf-8")
    side = source.split("private static void triggerSideAttack", 1)[1].split("private static", 1)[0]
    front = source.split("private static void triggerAttackPose", 1)[1].split("private static", 1)[0]
    assert "startHuskAttackProbe(rootedHusk)" in side
    assert "startHuskAttackProbe(rootedHusk)" in front
    assert "rootedHusk.swing(" not in front
    probe = source.split("private static void startHuskAttackProbe", 1)[1].split("private static", 1)[0]
    assert "COMBAT_QA" in probe
    assert "rootedHusk.setNoAi(false)" in probe
    assert "rootedHusk.setTarget(qaTarget)" in probe
    assert "rootedHusk.doHurtTarget(qaTarget)" in probe
    assert '"QA_HUSK_POSE_ATTACK_START' in probe
    assert '"axe_active"' in source and '"axe_progress"' in source


def test_clear_weather_is_client_only_opt_in_and_restored():
    source = SOURCE.read_text(encoding="utf-8")
    assert 'Boolean.getBoolean("umr.qa.clearWeather")' in source
    assert 'minecraft.level.getRainLevel(1.0F)' in source
    assert 'minecraft.level.setRainLevel(0.0F)' in source
    assert 'minecraft.level.setRainLevel(originalRainLevel)' in source
    assert 'setWeatherParameters(' not in source
    runner = (ROOT / 'tools/visual_qa/run-pilot-review.ps1').read_text()
    assert "'-PumrQaClearWeather=true'" in runner


def test_background_visual_qa_is_explicit_and_does_not_drive_user_input():
    source = SOURCE.read_text(encoding="utf-8")
    assert 'System.getProperty("umr.qa.scene", "")' in source
    assert "Screenshot.grab(" in source
    assert "SetForegroundWindow" not in source
    assert "SendKeys" not in source
    assert "Clipboard" not in source


def test_background_visual_qa_restores_world_and_removes_test_entity():
    source = SOURCE.read_text(encoding="utf-8")
    assert "originalPosition" in source
    assert "originalYaw" in source
    assert "originalPitch" in source
    assert ".discard()" in source
    assert "QA_CAPTURE_COMPLETE" in source
    assert "originalHideGui" in source
    assert "minecraft.options.hideGui = true" in source
    assert "minecraft.options.hideGui = originalHideGui" in source


def test_background_visual_qa_supports_both_minecraft_native_pilots():
    source = SOURCE.read_text(encoding="utf-8")
    assert 'OCELOT_SCENE = "ocelot"' in source
    assert 'ROOTED_HUSK_SCENE = "rooted_husk"' in source
    assert "ModEntities.LIVING_OCELOT" in source
    assert "ModEntities.ROOTED_HUSK" in source


def test_background_visual_qa_captures_idle_walk_and_both_attack_frames():
    source = SOURCE.read_text(encoding="utf-8")
    assert '"-idle.png"' in source
    assert '"-walk.png"' in source
    assert '"-pounce.png"' in source
    assert '"-scratch.png"' in source
    assert "startPounceBite(" in source
    assert "startRearScratch(" in source
    assert "orientOcelot(ocelot, 150.0F)" in source
    assert "orientOcelot(ocelot, 210.0F)" in source
    assert "InteractionHand.MAIN_HAND" in source


def test_combat_cleanup_leaves_time_for_final_scratch_pair():
    source = SOURCE.read_text(encoding="utf-8")
    combat = source.split("private static void runCombatCaptureSequence", 1)[1].split(
        "private static void runHurtAndDeathCaptureSequence", 1
    )[0]
    assert "readyTicks >= 480" in combat
    assert "combatCaptureCanCleanup()" in combat
    assert "COMBAT_QA ? 495" in source


def test_ocelot_visual_qa_uses_close_model_review_distance():
    source = SOURCE.read_text(encoding="utf-8")
    assert "OCELOT_CAMERA_DISTANCE = 1.85D" in source
    assert "ROOTED_HUSK_CAMERA_DISTANCE = 2.35D" in source
    assert "AXOLOTL_CAMERA_DISTANCE = 1.55D" in source


def test_rooted_husk_visual_qa_captures_walk_head_turn_and_three_quarter_axe_attack():
    source = SOURCE.read_text(encoding="utf-8")
    assert '"-husk-walk.png"' in source
    assert '"-head-turn.png"' in source
    assert '"-attack.png"' in source
    assert "startHuskWalkCycle" in source
    assert "turnHuskHead" in source
    assert "orientRootedHusk(rootedHusk, 210.0F)" in source
    assert "Items.IRON_AXE" in source


def test_axolotl_visual_qa_captures_land_crawl_head_turn_and_tail_motion():
    source = SOURCE.read_text(encoding="utf-8")
    assert 'AXOLOTL_SCENE = "axolotl"' in source
    assert "ModEntities.LIVING_AXOLOTL" in source
    assert '"-axolotl-crawl.png"' in source
    assert '"-axolotl-head-turn.png"' in source
    assert '"-axolotl-tail-motion.png"' in source
    assert "startAxolotlCrawlCycle" in source
    assert "turnAxolotlHead" in source
    assert "startAxolotlTailMotion" in source
    assert "orientAxolotl((LivingAxolotlEntity) subject, 180.0F)" in source


def test_gradle_exposes_qa_as_opt_in_project_properties():
    build = (ROOT / "build.gradle").read_text(encoding="utf-8")
    assert "umrQaScene" in build
    assert "umrQaExit" in build
    assert "property 'umr.qa.scene'" in build
    assert "property 'umr.qa.exit'" in build


def test_axolotl_crawl_has_measured_server_tick_displacement_not_a_velocity_hint():
    source = SOURCE.read_text(encoding="utf-8")
    assert "onServerTick(TickEvent.ServerTickEvent event)" in source
    assert "qaSubject.move(MoverType.SELF, step.add(0.0D, -0.08D, 0.0D))" in source
    assert "QA_MOTION_SAMPLE" in source
    assert "displacement.dot(step.normalize())" in source
    assert '"-axolotl-crawl-opposite.png"' in source


def test_pilot_probe_measures_walk_and_captures_hurt_and_death():
    source = SOURCE.read_text(encoding="utf-8")
    server_tick = source.split("public static void onServerTick", 1)[1].split("private static", 1)[0]
    assert "!isSupportedScene()" in server_tick
    assert "qaMotionTicks" in server_tick
    assert '"-walk-second.png"' in source
    assert '"-hurt.png"' in source
    assert '"-death.png"' in source
    assert "qaSubject.hurt(" in source
    assert "qaSubject.kill()" in source


def test_side_review_captures_extended_stride_and_uncropped_attack_death():
    source = SOURCE.read_text(encoding="utf-8")
    assert "runSideCaptureSequence(minecraft, server)" in source
    assert "moveToSideReviewCamera(server)" in source
    assert '"-side-walk-"' in source
    assert '"-side-attack-"' in source
    assert '"-side-scratch-"' in source
    assert '"-death-late.png"' in source
    assert "qaMotionTicks = 40" in source
    assert "SIDE_CAMERA_DISTANCE = 3.8D" in source
    assert "Math.atan2" in source
    assert "qaStepDistance" in source


def test_side_camera_fov_is_render_only_and_never_changes_user_options():
    source = SOURCE.read_text(encoding="utf-8")
    assert "onComputeFov(ViewportEvent.ComputeFov event)" in source
    assert "(GECKO_IDLE_QA || KING_MATERIAL_SCENE.equals(SCENE) || readyTicks >= 112) && !cleanupComplete" in source
    assert "event.usedConfiguredFov()" in source
    assert "event.setFOV(headDetailCameraActive ? 22.0D : 50.0D)" in source
    assert "options.fov()" not in source


def test_probe_uses_real_downward_collision_instead_of_forcing_ground_flag():
    source = SOURCE.read_text(encoding="utf-8")
    assert "settleOnGround(subject)" in source
    assert "subject.move(MoverType.SELF, new Vec3(0.0D, -1.0D, 0.0D))" in source
    assert "QA_GROUND_SETTLE" in source
    assert "qaSubject.onGround()" in source
    assert "setOnGround(true)" not in source
    assert source.index("settleOnGround(subject)") < source.index("subjectSpawnPosition = subject.position()")


def test_counterviews_use_real_hitboxes_and_restore_previous_debug_state():
    source = SOURCE.read_text(encoding="utf-8")
    assert "originalRenderHitBoxes = minecraft.getEntityRenderDispatcher().shouldRenderHitBoxes()" in source
    assert "minecraft.getEntityRenderDispatcher().setRenderHitBoxes(true)" in source
    assert "minecraft.getEntityRenderDispatcher().setRenderHitBoxes(originalRenderHitBoxes)" in source
    assert '"-opposite-hitbox-idle.png"' in source
    assert '"-opposite-hitbox-walk-"' in source
    assert '"-opposite-hitbox-attack-"' in source
    assert '"-rear-hitbox-idle.png"' in source
    assert "-SIDE_CAMERA_DISTANCE" in source
    assert "-90.0F" in source
    assert '"QA_HITBOX_STATE_RESTORED' in source


def test_counterview_camera_keeps_player_above_the_terrain():
    source = SOURCE.read_text(encoding="utf-8")
    method = source.split("private static void moveToCounterviewCamera", 1)[1].split("private static", 1)[0]
    assert "Heightmap.Types.MOTION_BLOCKING_NO_LEAVES" in method
    assert "Math.atan2" in method
    assert "aimY - player.getEyeHeight()" not in method


def test_combat_probe_observes_real_ai_and_damage_without_triggering_attacks():
    source = SOURCE.read_text(encoding="utf-8")
    assert 'Boolean.getBoolean("umr.qa.combat")' in source
    assert "onCombatDamage(LivingDamageEvent event)" in source
    assert '"QA_COMBAT_DAMAGE' in source
    assert "qaSubject.setNoAi(false)" in source
    assert "qaSubject.setTarget(qaTarget)" in source
    method = source.split("private static void runCombatCaptureSequence", 1)[1].split("private static", 1)[0]
    for forbidden in ("startPounceBite", "startRearScratch", ".swing(", ".hurt(", ".move("):
        assert forbidden not in method
    assert '"-combat-"' in method


def test_confirmed_ocelot_contacts_emit_distinct_attack_effects():
    source = (ROOT / "src/main/java/com/Momik/usless_mobs/entity/LivingOcelotEntity.java").read_text(encoding="utf-8")
    for literal in (
        "ModParticles.FUR_TUFT.get()",
        "ModSounds.LIVING_OCELOT_POUNCE.get()",
        "attackEffectEvents++",
    ):
        assert literal in source
    # bite and scratch share the snarl but stay distinct by volume / pitch; a 1.2 s purr is no bite sound
    hit = source.split("private void hurtAttackTarget", 1)[1].split("private boolean canContact", 1)[0]
    assert "LIVING_OCELOT_PURR" not in hit
    assert "scratch ? 0.6F : 0.9F" in hit
    assert "if (!target.hurt(" in source
