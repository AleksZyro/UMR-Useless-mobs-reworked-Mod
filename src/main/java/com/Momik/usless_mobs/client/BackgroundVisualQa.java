package com.Momik.usless_mobs.client;

import com.Momik.usless_mobs.Usless_mobs;
import com.Momik.usless_mobs.entity.LivingOcelotEntity;
import com.Momik.usless_mobs.entity.LivingAxolotlEntity;
import com.Momik.usless_mobs.entity.RootedHuskEntity;
import com.Momik.usless_mobs.entity.KingSlimeEntity;
import com.Momik.usless_mobs.registry.ModEntities;
import com.mojang.logging.LogUtils;
import net.minecraft.client.Minecraft;
import net.minecraft.client.Screenshot;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.MoverType;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.levelgen.Heightmap;
import net.minecraft.world.phys.Vec3;
import net.minecraftforge.api.distmarker.Dist;
import net.minecraftforge.client.event.ViewportEvent;
import net.minecraftforge.event.TickEvent;
import net.minecraftforge.event.entity.living.LivingDamageEvent;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.common.Mod;
import org.slf4j.Logger;

import java.util.ArrayList;
import java.util.List;
import java.util.Locale;
import java.util.UUID;
import java.util.concurrent.ConcurrentLinkedQueue;
import java.util.concurrent.atomic.AtomicInteger;

/**
 * Opt-in visual QA that never drives the user's keyboard, clipboard, or window focus.
 * Activate only in a development client with {@code -Dumr.qa.scene=ocelot}
 * {@code -Dumr.qa.scene=rooted_husk}, {@code -Dumr.qa.scene=axolotl}, or
 * {@code -Dumr.qa.scene=king_material} (material-only, no attack/death sequence).
 */
@Mod.EventBusSubscriber(modid = Usless_mobs.MODID, value = Dist.CLIENT,
        bus = Mod.EventBusSubscriber.Bus.FORGE)
public final class BackgroundVisualQa {
    private static final Logger LOGGER = LogUtils.getLogger();
    private static final String SCENE = System.getProperty("umr.qa.scene", "");
    private static final boolean EXIT_AFTER_CAPTURE = Boolean.getBoolean("umr.qa.exit");
    private static final boolean COMBAT_QA = Boolean.getBoolean("umr.qa.combat");
    private static final boolean CLEAR_WEATHER_QA = Boolean.getBoolean("umr.qa.clearWeather");
    private static final boolean HEAD_DETAIL_QA = Boolean.getBoolean("umr.qa.headDetail");
    private static final boolean PERFORMANCE_QA = Boolean.getBoolean("umr.qa.performance");
    private static final int[] PERFORMANCE_COUNTS = parsePerformanceCounts(
            System.getProperty("umr.qa.performanceCounts", "1,16,64"));
    private static final int PERFORMANCE_WARMUP_FRAMES = 90;
    private static final int PERFORMANCE_SAMPLE_FRAMES = 240;
    private static final boolean GECKO_IDLE_QA = GeckoIdlePilotRenderer.enabled() || GeckoHuskPilotRenderer.enabled();
    private static final String OCELOT_SCENE = "ocelot";
    private static final String ROOTED_HUSK_SCENE = "rooted_husk";
    private static final String AXOLOTL_SCENE = "axolotl";
    private static final String KING_MATERIAL_SCENE = "king_material";
    private static final double OCELOT_CAMERA_DISTANCE = 1.85D;
    private static final double ROOTED_HUSK_CAMERA_DISTANCE = 2.35D;
    private static final double AXOLOTL_CAMERA_DISTANCE = 1.55D;
    private static final double SIDE_CAMERA_DISTANCE = 3.8D;
    private static final java.util.Set<Integer> GECKO_ATTACK_CAPTURE_TICKS =
            java.util.Set.of(61,63,65,67,111,115,117,123,127,132,145,175);

    private static int readyTicks;
    private static boolean setupRequested;
    private static volatile boolean sceneReady;
    private static volatile boolean cleanupComplete;
    private static boolean originalHideGui;
    private static boolean originalPauseOnLostFocus;
    private static float originalRainLevel;
    private static boolean originalRenderHitBoxes;
    private static boolean hideGuiRestored;
    private static UUID playerId;
    private static Vec3 originalPosition;
    private static float originalYaw;
    private static float originalPitch;
    private static Vec3 subjectSpawnPosition;
    private static Mob qaSubject;
    private static LivingEntity qaTarget;
    private static boolean combatStarted;
    private static int combatTicks;
    private static int combatDamageEvents;
    private static int combatScratchDamageEvents;
    private static int qaMotionTicks;
    private static boolean huskPoseAttackRunning;
    private static boolean headDetailCameraActive;
    private static double qaStepDistance = 0.018D;
    private static com.google.gson.JsonObject lastPoseSnapshot;
    private static long renderFrame;
    private static final ConcurrentLinkedQueue<CaptureRequest> pendingCaptures = new ConcurrentLinkedQueue<>();
    private static final AtomicInteger pendingCaptureCount = new AtomicInteger();
    private static final List<Mob> qaPerformanceSubjects = new ArrayList<>();
    private static int performanceCountIndex;
    private static PerformanceStage performanceStage = PerformanceStage.WAITING;
    private static int performanceWarmupFrames;
    private static int performanceSampleFrames;
    private static long performancePreviousFrameNanos;
    private static final List<Long> performanceFrameNanos = new ArrayList<>(PERFORMANCE_SAMPLE_FRAMES);
    private static double performanceCenterX;
    private static double performanceCenterZ;

    private enum PerformanceStage {
        WAITING,
        WARMUP,
        SAMPLE,
        SWITCH_PENDING,
        DONE
    }

    private record CaptureRequest(String suffix, int requestedTick) {
    }

    static void recordPose(LivingEntity entity, ExactWeightedRigPose pose, float ageInTicks) {
        // No matrices are copied or serialised in ordinary gameplay.
        if (PERFORMANCE_QA || !isSupportedScene() || cleanupComplete || qaSubject == null
                || entity.getId() != qaSubject.getId()) return;
        lastPoseSnapshot = pose.snapshot();
        lastPoseSnapshot.addProperty("scene", SCENE);
        lastPoseSnapshot.addProperty("render_ready_tick", readyTicks);
        lastPoseSnapshot.addProperty("render_frame", renderFrame);
        lastPoseSnapshot.addProperty("age_in_ticks", ageInTicks);
        lastPoseSnapshot.addProperty("head_detail_camera_active", headDetailCameraActive);
        if (entity instanceof RootedHuskEntity husk) {
            lastPoseSnapshot.addProperty("axe_active", husk.isAxeAttacking());
            lastPoseSnapshot.addProperty("axe_progress", husk.getAxeAttackProgress(ageInTicks - entity.tickCount));
        }
        lastPoseSnapshot.addProperty("scope", "bone_deformation_only_excludes_entity_and_layer_transforms");
    }

    private BackgroundVisualQa() {
    }

    static void recordGeckoPose(LivingEntity entity, com.google.gson.JsonObject data, float ageInTicks) {
        if (!GECKO_IDLE_QA || cleanupComplete || qaSubject == null || entity.getId() != qaSubject.getId()) return;
        lastPoseSnapshot = data;
        data.addProperty("scope", "geckolib_bone_angles_not_weighted_matrices");
        data.addProperty("scene", SCENE);
        data.addProperty("render_ready_tick", readyTicks);
        data.addProperty("render_frame", renderFrame);
        data.addProperty("age_in_ticks", ageInTicks);
        if (GeckoIdlePilotRenderer.entityStateReview()
                && ((readyTicks >= 58 && readyTicks <= 74) || (readyTicks >= 108 && readyTicks <= 138)
                || (readyTicks >= 168 && readyTicks <= 184)))
            LOGGER.info("QA_OCELOT_ATTACK_FRAME {}", data);
        if (GeckoHuskPilotRenderer.combinedReview()
                && ((readyTicks >= 85 && readyTicks <= 112) || (readyTicks >= 168 && readyTicks <= 194)))
            LOGGER.info("QA_HUSK_COMBINED_FRAME {}", data);
        if (GeckoHuskPilotRenderer.recoveryReview()
                && ((readyTicks >= 70 && readyTicks <= 82) || (readyTicks >= 160 && readyTicks <= 180)))
            LOGGER.info("QA_HUSK_RECOVERY_FRAME {}", data);
        if (GeckoHuskPilotRenderer.walkPreview() && readyTicks >= 60 && readyTicks <= 82)
            LOGGER.info("QA_HUSK_WALK_FRAME {}", data);
        if (GeckoHuskPilotRenderer.walkPreview()
                && ((readyTicks >= 38 && readyTicks <= 52) || (readyTicks >= 85 && readyTicks <= 101)
                || (readyTicks >= 118 && readyTicks <= 136) || (readyTicks >= 183 && readyTicks <= 198)))
            LOGGER.info("QA_HUSK_LOCOMOTION_FRAME {}", data);
    }

    private static void runGeckoIdleCaptureSequence(Minecraft minecraft, MinecraftServer server) {
        if (GeckoHuskPilotRenderer.combinedReview()) {
            runGeckoHuskCombinedSequence(minecraft, server);
            return;
        }
        if (GeckoHuskPilotRenderer.walkPreview()) {
            runGeckoHuskLocomotionSequence(minecraft, server);
            return;
        }
        if (GeckoHuskPilotRenderer.entityStateReview()) {
            runGeckoHuskAttackSequence(minecraft, server);
            return;
        }
        if (GeckoIdlePilotRenderer.entityStateReview()) {
            runGeckoEntityAttackSequence(minecraft, server);
            return;
        }
        boolean walking = GeckoIdlePilotRenderer.WALK_QA;
        boolean attacking = GeckoIdlePilotRenderer.attackPreview() || GeckoHuskPilotRenderer.attackPreview();
        String prefix = attacking ? "-gecko_attack-" : walking ? "-gecko_walk-" : "-gecko_idle-";
        int captureStep = attacking ? 7 : 10;
        if (readyTicks == 40) {
            minecraft.getEntityRenderDispatcher().setRenderHitBoxes(true);
            server.execute(() -> {
                moveGeckoIdleCamera(server, 90);
                if (walking) {
                    // Matches authored 2.8/.65 pixel stride over 24 ticks.
                    // Controlled collision-checked gait probe, not autonomous AI.
                    qaStepDistance = 2.8D / .65D / 24D / 16D;
                    if (GeckoHuskPilotRenderer.walkPreview())
                        qaStepDistance = GeckoHuskPilotRenderer.WALK_BLOCKS_PER_TICK;
                    qaMotionTicks = 180;
                }
            });
        }
        if (walking && readyTicks >= 58 && readyTicks <= 138 && readyTicks % 10 == 8)
            server.execute(() -> moveGeckoIdleCamera(server, 90));
        if (readyTicks >= 60 && readyTicks <= 60 + 8 * captureStep && (readyTicks - 60) % captureStep == 0)
            capture(minecraft, prefix + readyTicks + ".png");
        if (readyTicks == 150) server.execute(() -> moveGeckoIdleCamera(server, -90));
        if (readyTicks == 165) capture(minecraft, prefix + "opposite.png");
        if (readyTicks == 175) server.execute(() -> moveGeckoIdleCamera(server, 0));
        if (readyTicks == 190) capture(minecraft, prefix + "rear.png");
        if (readyTicks == 200) {
            // Preserve all side/rear hitbox evidence; clear the final face view.
            if (GeckoHuskPilotRenderer.enabled()) minecraft.getEntityRenderDispatcher().setRenderHitBoxes(false);
            server.execute(() -> moveGeckoIdleCamera(server, 180));
        }
        if (readyTicks == 215) capture(minecraft, prefix + "front.png");
        if (readyTicks == 235) server.execute(() -> cleanupScene(server));
    }

    private static void runGeckoHuskCombinedSequence(Minecraft minecraft, MinecraftServer server) {
        if (readyTicks == 35) {
            minecraft.getEntityRenderDispatcher().setRenderHitBoxes(true);
            server.execute(() -> moveGeckoIdleCamera(server, 90));
        }
        if (readyTicks == 40 || readyTicks == 130) {
            int steps = readyTicks == 40 ? 40 : 35;
            server.execute(() -> {
                qaStepDistance = GeckoHuskPilotRenderer.WALK_BLOCKS_PER_TICK;
                qaMotionTicks = steps;
                LOGGER.info("QA_HUSK_COMBINED_MOVE steps={}", steps);
            });
        }
        if (readyTicks == 86 || readyTicks == 128 || readyTicks == 168)
            server.execute(() -> moveGeckoIdleCamera(server, 90));
        if (readyTicks == 120 || readyTicks == 195) server.execute(() -> {
            // Keep the finished target out of the next walking path and final
            // front view. The next real attack repositions it in contact range.
            if (qaTarget != null && qaSubject != null) {
                qaTarget.moveTo(qaSubject.getX()+4,qaSubject.getY(),qaSubject.getZ()+4,0,0);
                qaTarget.setDeltaMovement(Vec3.ZERO);
            }
        });
        if (readyTicks == 90 || readyTicks == 170) server.execute(() -> {
            if (!(qaSubject instanceof RootedHuskEntity husk) || qaTarget == null)
                throw new IllegalStateException("Missing combined Husk QA entities");
            qaTarget.setDeltaMovement(Vec3.ZERO);
            combatStarted = true;
            startHuskAttackProbe(husk);
        });
        if (readyTicks == 175) server.execute(() -> {
            if (!(qaSubject instanceof RootedHuskEntity husk))
                throw new IllegalStateException("Missing combined Husk subject");
            LOGGER.info("QA_HUSK_COMBINED_CANCEL progress={} health={}", husk.getAxeAttackProgress(0), qaTarget.getHealth());
            husk.setTarget(null);
        });
        if (java.util.Set.of(42,60,92,95,99,105,132,150,175,179,185).contains(readyTicks))
            capture(minecraft, "-gecko_entity-" + readyTicks + ".png");
        if (readyTicks == 200) {
            minecraft.getEntityRenderDispatcher().setRenderHitBoxes(false);
            server.execute(() -> moveGeckoIdleCamera(server, 180));
        }
        if (readyTicks == 215) capture(minecraft, "-gecko_entity-front.png");
        if (readyTicks == 235) server.execute(() -> {
            LOGGER.info("QA_HUSK_COMBINED_END health={} damageEvents={}", qaTarget.getHealth(), combatDamageEvents);
            cleanupScene(server);
        });
    }

    private static void runGeckoHuskLocomotionSequence(Minecraft minecraft, MinecraftServer server) {
        if (readyTicks == 35) {
            minecraft.getEntityRenderDispatcher().setRenderHitBoxes(true);
            server.execute(() -> moveGeckoIdleCamera(server, 90));
        }
        if (readyTicks == 40 || readyTicks == 120) {
            int steps = readyTicks == 40 ? 50 : 65;
            server.execute(() -> {
                qaStepDistance = GeckoHuskPilotRenderer.WALK_BLOCKS_PER_TICK;
                qaMotionTicks = steps;
                LOGGER.info("QA_HUSK_LOCOMOTION_START steps={}", steps);
            });
        }
        if (readyTicks == 86 || readyTicks == 118 || readyTicks == 183)
            server.execute(() -> moveGeckoIdleCamera(server, 90));
        if (java.util.Set.of(42,44,48,88,92,95,99,122,125,130,190).contains(readyTicks))
            capture(minecraft, "-gecko_walk-" + readyTicks + ".png");
        if (readyTicks == 200) {
            minecraft.getEntityRenderDispatcher().setRenderHitBoxes(false);
            server.execute(() -> moveGeckoIdleCamera(server, 180));
        }
        if (readyTicks == 215) capture(minecraft, "-gecko_walk-front.png");
        if (readyTicks == 235) server.execute(() -> cleanupScene(server));
    }

    private static void moveGeckoIdleCamera(MinecraftServer server, double angleDegrees) {
        ServerPlayer player = server.getPlayerList().getPlayer(playerId);
        if (player == null || qaSubject == null) return;
        double angle = Math.toRadians(angleDegrees);
        boolean huskAttack = GeckoHuskPilotRenderer.attackPreview() || GeckoHuskPilotRenderer.entityStateReview();
        double distance = huskAttack ? 5.2D : 3.8D;
        double x = qaSubject.getX() + Math.sin(angle) * distance;
        double z = qaSubject.getZ() + Math.cos(angle) * distance;
        double y = player.serverLevel().getHeight(Heightmap.Types.MOTION_BLOCKING_NO_LEAVES,
                (int)Math.floor(x), (int)Math.floor(z));
        double dx = qaSubject.getX() - x, dz = qaSubject.getZ() - z;
        double aimY = qaSubject.getY() + qaSubject.getBbHeight() * (huskAttack ? .65D : .5D);
        float yaw = (float)(Math.toDegrees(Math.atan2(dz, dx)) - 90);
        float pitch = (float)Math.toDegrees(Math.atan2(y + player.getEyeHeight() - aimY, Math.hypot(dx,dz)));
        player.teleportTo(player.serverLevel(), x, y, z, yaw, pitch);
    }

    private static void runGeckoHuskAttackSequence(Minecraft minecraft, MinecraftServer server) {
        if (GeckoHuskPilotRenderer.recoveryReview()) {
            runGeckoHuskRecoverySequence(minecraft, server);
            return;
        }
        if (readyTicks == 40) {
            minecraft.getEntityRenderDispatcher().setRenderHitBoxes(true);
            server.execute(() -> moveGeckoIdleCamera(server, 90));
        }
        if (readyTicks == 140) server.execute(() -> moveGeckoIdleCamera(server, -90));
        if (readyTicks == 60 || readyTicks == 110 || readyTicks == 170) {
            server.execute(() -> {
                resetSideSubject();
                if (!(qaSubject instanceof RootedHuskEntity husk) || qaTarget == null)
                    throw new IllegalStateException("Missing Husk combat QA entities");
                qaTarget.setDeltaMovement(Vec3.ZERO);
                combatStarted = true;
                startHuskAttackProbe(husk);
            });
        }
        // Sample around contact as well as windup/recovery. Packet/tick timing
        // varies: use the saved controller_tick, not the filename, as phase proof.
        if (java.util.Set.of(62,65,69,72,112,115,119,122,172,175,179,182).contains(readyTicks))
            capture(minecraft, "-gecko_entity-" + readyTicks + ".png");
        if (readyTicks == 235) server.execute(() -> {
            LOGGER.info("QA_GECKO_HUSK_ATTACK_END health={} damageEvents={}", qaTarget.getHealth(), combatDamageEvents);
            cleanupScene(server);
        });
    }

    private static void runGeckoHuskRecoverySequence(Minecraft minecraft, MinecraftServer server) {
        if (readyTicks == 40) {
            minecraft.getEntityRenderDispatcher().setRenderHitBoxes(true);
            server.execute(() -> moveGeckoIdleCamera(server, 90));
        }
        if (readyTicks == 60 || readyTicks == 160) server.execute(() -> {
            resetSideSubject();
            if (!(qaSubject instanceof RootedHuskEntity husk) || qaTarget == null)
                throw new IllegalStateException("Missing Husk recovery QA entities");
            qaTarget.setDeltaMovement(Vec3.ZERO);
            combatStarted = true;
            startHuskAttackProbe(husk);
        });
        if (readyTicks == 166) server.execute(() -> {
            if (!(qaSubject instanceof RootedHuskEntity husk))
                throw new IllegalStateException("Missing recovery subject");
            LOGGER.info("QA_HUSK_RECOVERY_CANCEL progress={} health={}", husk.getAxeAttackProgress(0), qaTarget.getHealth());
            // Exercise real target-loss cancellation, never write synced attack data.
            husk.setTarget(null);
        });
        if (java.util.Set.of(72,74,76,80,164,165,166,167,168,169,171,175).contains(readyTicks))
            capture(minecraft, "-gecko_entity-" + readyTicks + ".png");
        if (readyTicks == 235) server.execute(() -> {
            LOGGER.info("QA_HUSK_RECOVERY_END health={} damageEvents={}", qaTarget.getHealth(), combatDamageEvents);
            cleanupScene(server);
        });
    }

    private static void runGeckoEntityAttackSequence(Minecraft minecraft, MinecraftServer server) {
        if (readyTicks == 40) {
            minecraft.getEntityRenderDispatcher().setRenderHitBoxes(true);
            server.execute(() -> moveGeckoIdleCamera(server, 90));
        }
        if (readyTicks == 60 || readyTicks == 110 || readyTicks == 170) {
            boolean scratch = readyTicks == 110;
            server.execute(() -> {
                resetSideSubject();
                if (!(qaSubject instanceof LivingOcelotEntity entity) || qaTarget == null)
                    throw new IllegalStateException("Missing combat QA entities");
                qaTarget.moveTo(entity.getX(), entity.getY(), entity.getZ() - 1.1D, 0, 0);
                qaTarget.setDeltaMovement(Vec3.ZERO);
                combatStarted = true;
                boolean started = scratch ? entity.startRearScratch(qaTarget) : entity.startPounceBite(qaTarget);
                LOGGER.info("QA_GECKO_ATTACK_START action={} started={} health={}",
                        entity.getActionState(), started, qaTarget.getHealth());
                if (!started) throw new IllegalStateException("Attack did not start");
            });
        }
        if (GECKO_ATTACK_CAPTURE_TICKS.contains(readyTicks))
            capture(minecraft, "-gecko_entity-" + readyTicks + ".png");
        if (readyTicks == 235) server.execute(() -> {
            LOGGER.info("QA_GECKO_ATTACK_END health={} damageEvents={}", qaTarget.getHealth(), combatDamageEvents);
            cleanupScene(server);
        });
    }

    @SubscribeEvent
    public static void onClientTick(TickEvent.ClientTickEvent event) {
        if (event.phase != TickEvent.Phase.END || !isSupportedScene()) {
            return;
        }
        Minecraft minecraft = Minecraft.getInstance();
        MinecraftServer server = minecraft.getSingleplayerServer();
        if (minecraft.player == null || minecraft.level == null || server == null) {
            return;
        }

        if (!setupRequested) {
            if (HEAD_DETAIL_QA && (!OCELOT_SCENE.equals(SCENE) || COMBAT_QA)) {
                throw new IllegalArgumentException("Head detail requires ocelot without combat QA");
            }
            setupRequested = true;
            originalHideGui = minecraft.options.hideGui;
            originalRainLevel = minecraft.level.getRainLevel(1.0F);
            originalPauseOnLostFocus = minecraft.options.pauseOnLostFocus;
            if (Boolean.getBoolean("umr.qa.hidden") || PERFORMANCE_QA)
                minecraft.options.pauseOnLostFocus = false;
            originalRenderHitBoxes = minecraft.getEntityRenderDispatcher().shouldRenderHitBoxes();
            minecraft.options.hideGui = true;
            playerId = minecraft.player.getUUID();
            server.execute(() -> createScene(server));
            return;
        }
        if (!sceneReady) {
            return;
        }

        readyTicks++;
        if (CLEAR_WEATHER_QA && !cleanupComplete) {
            // Presentation-only override in the client copy of the level.
            // Do not modify server weather, world data or saved gamerules.
            minecraft.level.setRainLevel(0.0F);
            if (readyTicks == 1) LOGGER.info("QA_RENDER_WEATHER_CLEAR scene={}", SCENE);
        }
        if (PERFORMANCE_QA) {
            if (cleanupComplete && !hideGuiRestored) {
                minecraft.options.hideGui = originalHideGui;
                minecraft.options.pauseOnLostFocus = originalPauseOnLostFocus;
                if (CLEAR_WEATHER_QA) minecraft.level.setRainLevel(originalRainLevel);
                minecraft.getEntityRenderDispatcher().setRenderHitBoxes(originalRenderHitBoxes);
                LOGGER.info("QA_HITBOX_STATE_RESTORED value={}", originalRenderHitBoxes);
                hideGuiRestored = true;
            }
            if (cleanupComplete && EXIT_AFTER_CAPTURE) minecraft.stop();
            return;
        }
        if (GECKO_IDLE_QA) {
            runGeckoIdleCaptureSequence(minecraft, server);
        } else if (KING_MATERIAL_SCENE.equals(SCENE)) {
            runKingMaterialCaptureSequence(minecraft, server);
        } else if (COMBAT_QA) {
            runCombatCaptureSequence(minecraft, server);
        } else {
            if (readyTicks == 60) {
                capture(minecraft, "-idle.png");
            } else if (OCELOT_SCENE.equals(SCENE)) {
                runOcelotCaptureSequence(minecraft, server);
            } else if (ROOTED_HUSK_SCENE.equals(SCENE)) {
                runRootedHuskCaptureSequence(minecraft, server);
            } else {
                runAxolotlCaptureSequence(minecraft, server);
            }
            runSideCaptureSequence(minecraft, server);
            runCounterviewCaptureSequence(minecraft, server);
            if (HEAD_DETAIL_QA) runHeadDetailCaptureSequence(minecraft, server);
            runHurtAndDeathCaptureSequence(minecraft, server);
        }
        int exitTick = GECKO_IDLE_QA ? 250 : KING_MATERIAL_SCENE.equals(SCENE) ? 195 : COMBAT_QA ? 495 : HEAD_DETAIL_QA ? 501 : 411;
        if (readyTicks >= exitTick && cleanupComplete) {
            if (!hideGuiRestored) {
                minecraft.options.hideGui = originalHideGui;
                minecraft.options.pauseOnLostFocus = originalPauseOnLostFocus;
                if (CLEAR_WEATHER_QA) minecraft.level.setRainLevel(originalRainLevel);
                minecraft.getEntityRenderDispatcher().setRenderHitBoxes(originalRenderHitBoxes);
                LOGGER.info("QA_HITBOX_STATE_RESTORED value={}", originalRenderHitBoxes);
                hideGuiRestored = true;
            }
            if (EXIT_AFTER_CAPTURE) {
                minecraft.stop();
            }
        }
    }

    private static boolean isSupportedScene() {
        return OCELOT_SCENE.equals(SCENE)
                || ROOTED_HUSK_SCENE.equals(SCENE)
                || AXOLOTL_SCENE.equals(SCENE)
                || KING_MATERIAL_SCENE.equals(SCENE);
    }

    private static int[] parsePerformanceCounts(String raw) {
        if (raw == null || raw.isBlank()) {
            throw new IllegalArgumentException("umr.qa.performanceCounts must not be empty");
        }
        String[] tokens = raw.split(",");
        int[] counts = new int[tokens.length];
        for (int index = 0; index < tokens.length; index++) {
            try {
                counts[index] = Integer.parseInt(tokens[index].trim());
            } catch (NumberFormatException exception) {
                throw new IllegalArgumentException(
                        "Invalid umr.qa.performanceCounts value: " + raw, exception);
            }
            if (counts[index] <= 0 || counts[index] > 256) {
                throw new IllegalArgumentException(
                        "Performance count must be between 1 and 256: " + counts[index]);
            }
        }
        return counts;
    }

    private static void runKingMaterialCaptureSequence(Minecraft minecraft, MinecraftServer server) {
        if (readyTicks == 60) capture(minecraft, "-crown-front.png");
        if (readyTicks == 80 || readyTicks == 120) {
            float yaw = readyTicks == 80 ? 225.0F : 0.0F;
            server.execute(() -> {
                if (qaSubject != null) {
                    qaSubject.setYRot(yaw);
                    qaSubject.setYBodyRot(yaw);
                    qaSubject.setYHeadRot(yaw);
                }
            });
        }
        if (readyTicks == 100) capture(minecraft, "-crown-quarter.png");
        if (readyTicks == 150) capture(minecraft, "-crown-rear.png");
        if (readyTicks == 175) server.execute(() -> cleanupScene(server));
    }

    @SubscribeEvent
    public static void onComputeFov(ViewportEvent.ComputeFov event) {
        // A fixed review lens makes joints readable without touching saved FOV.
        if (isSupportedScene() && (GECKO_IDLE_QA || KING_MATERIAL_SCENE.equals(SCENE) || readyTicks >= 112) && !cleanupComplete
                && event.usedConfiguredFov()) {
            event.setFOV(headDetailCameraActive ? 22.0D : 50.0D);
        }
    }

    /** Controlled render probe, not a substitute for the animal's autonomous AI test. */
    @SubscribeEvent
    public static void onServerTick(TickEvent.ServerTickEvent event) {
        if (!COMBAT_QA && event.phase == TickEvent.Phase.END && huskPoseAttackRunning
                && qaSubject instanceof RootedHuskEntity husk && !husk.isAxeAttacking()) {
            husk.setNoAi(true);
            husk.setTarget(null);
            huskPoseAttackRunning = false;
            LOGGER.info("QA_HUSK_POSE_ATTACK_END");
        }
        if ((COMBAT_QA || GeckoIdlePilotRenderer.entityStateReview() || GeckoHuskPilotRenderer.entityStateReview()) && !KING_MATERIAL_SCENE.equals(SCENE)
                && event.phase == TickEvent.Phase.END && isSupportedScene()) {
            observeCombat();
            if (!GeckoHuskPilotRenderer.combinedReview()) return;
        }
        if (event.phase != TickEvent.Phase.END || !isSupportedScene()
                || qaMotionTicks <= 0 || qaSubject == null || qaSubject.isRemoved()) {
            return;
        }
        Vec3 before = qaSubject.position();
        Vec3 step = Vec3.directionFromRotation(0.0F, qaSubject.getYRot()).scale(qaStepDistance);
        // Entity.move resets onGround for dy=0, even on a flat floor. Apply a
        // small downward probe so collision, not a forced flag, supplies support.
        qaSubject.move(MoverType.SELF, step.add(0.0D, -0.08D, 0.0D));
        Vec3 displacement = qaSubject.position().subtract(before);
        LOGGER.info("QA_MOTION_SAMPLE scene={} remaining={} before={} after={} forwardDistance={} onGround={}",
                SCENE, qaMotionTicks, before, qaSubject.position(),
                displacement.dot(step.normalize()), qaSubject.onGround());
        qaMotionTicks--;
    }

    @SubscribeEvent
    public static void onCombatDamage(LivingDamageEvent event) {
        if ((!COMBAT_QA && !GeckoIdlePilotRenderer.entityStateReview() && !GeckoHuskPilotRenderer.entityStateReview()) || !combatStarted || event.getEntity() != qaTarget
                || event.getSource().getEntity() != qaSubject) return;
        combatDamageEvents++;
        if (qaSubject instanceof LivingOcelotEntity ocelot
                && ocelot.getActionState() == LivingOcelotEntity.ACTION_REAR_SCRATCH) {
            combatScratchDamageEvents++;
        }
        LOGGER.info("QA_COMBAT_DAMAGE scene={} tick={} amount={} healthBefore={} action={} progress={} distance={}",
                SCENE, combatTicks, event.getAmount(), qaTarget.getHealth(),
                qaSubject instanceof LivingOcelotEntity o ? o.getActionState() : -1,
                qaSubject instanceof LivingOcelotEntity o ? o.getAttackProgress(0)
                        : qaSubject instanceof RootedHuskEntity husk ? husk.getAxeAttackProgress(0) : qaSubject.getAttackAnim(0),
                qaSubject.distanceTo(qaTarget));
    }

    private static void observeCombat() {
        if (!combatStarted || cleanupComplete || qaSubject == null || qaTarget == null) return;
        combatTicks++;
        LOGGER.info("QA_COMBAT_SAMPLE scene={} tick={} subject={} target={} health={} onGround={} action={} progress={} damageEvents={}",
                SCENE, combatTicks, qaSubject.position(), qaTarget.position(), qaTarget.getHealth(),
                qaSubject.onGround(), qaSubject instanceof LivingOcelotEntity o ? o.getActionState() : -1,
                qaSubject instanceof LivingOcelotEntity o ? o.getAttackProgress(0)
                        : qaSubject instanceof RootedHuskEntity husk ? husk.getAxeAttackProgress(0) : qaSubject.getAttackAnim(0),
                combatDamageEvents);
    }

    private static boolean combatCaptureCanCleanup() {
        if (!(qaSubject instanceof LivingOcelotEntity ocelot)) return combatTicks >= 380;
        return combatScratchDamageEvents >= 2
                && combatScratchDamageEvents % 2 == 0
                && ocelot.getActionState() == LivingOcelotEntity.ACTION_IDLE;
    }

    private static void runCombatCaptureSequence(Minecraft minecraft, MinecraftServer server) {
        if (readyTicks == 40) {
            minecraft.getEntityRenderDispatcher().setRenderHitBoxes(true);
            server.execute(() -> moveToSideReviewCamera(server));
        } else if (readyTicks == 60) {
            server.execute(() -> {
                if (qaSubject == null || qaTarget == null) return;
                qaSubject.setNoAi(false);
                qaSubject.setTarget(qaTarget);
                combatStarted = true;
                LOGGER.info("QA_COMBAT_START scene={} targetAssignedOnce=true health={} distance={}",
                        SCENE, qaTarget.getHealth(), qaSubject.distanceTo(qaTarget));
            });
        } else if ((readyTicks >= 80 && readyTicks <= 240 && readyTicks % 2 == 0)
                || (readyTicks > 240 && readyTicks <= 400 && readyTicks % 20 == 0)) {
            if (qaSubject != null && qaTarget != null) {
                var subject = minecraft.level.getEntity(qaSubject.getId());
                var target = minecraft.level.getEntity(qaTarget.getId());
                LOGGER.info("QA_COMBAT_CLIENT_SAMPLE scene={} frame={} action={} progress={} targetHealth={}",
                        SCENE, readyTicks, subject instanceof LivingOcelotEntity o ? o.getActionState() : -1,
                        subject instanceof LivingOcelotEntity o ? o.getAttackProgress(0)
                                : subject instanceof RootedHuskEntity husk ? husk.getAxeAttackProgress(0) : -1,
                        target instanceof LivingEntity living ? living.getHealth() : -1);
            }
            capture(minecraft, "-combat-" + readyTicks + ".png");
        } else if (!cleanupComplete && readyTicks >= 480 && readyTicks <= 560 && combatCaptureCanCleanup()) {
            server.execute(() -> {
                LOGGER.info("QA_COMBAT_END scene={} health={} damageEvents={}", SCENE,
                        qaTarget == null ? -1 : qaTarget.getHealth(), combatDamageEvents);
                cleanupScene(server);
            });
        }
    }

    private static void runHurtAndDeathCaptureSequence(Minecraft minecraft, MinecraftServer server) {
        int sequenceTick = readyTicks - (HEAD_DETAIL_QA ? 90 : 0);
        if (sequenceTick == 350) {
            server.execute(() -> {
                if (qaSubject != null && qaSubject.isAlive()) {
                    qaSubject.hurt(qaSubject.damageSources().generic(), 1.0F);
                }
            });
        } else if (sequenceTick == 354) {
            capture(minecraft, "-hurt.png");
        } else if (sequenceTick == 368) {
            server.execute(() -> {
                if (qaSubject != null && qaSubject.isAlive()) {
                    qaSubject.kill();
                }
            });
        } else if (sequenceTick == 375) {
            capture(minecraft, "-death.png");
        } else if (sequenceTick == 380) {
            capture(minecraft, "-death-late.png");
        } else if (sequenceTick == 396) {
            server.execute(() -> cleanupScene(server));
        }
    }

    private static void runHeadDetailCaptureSequence(Minecraft minecraft, MinecraftServer server) {
        if (readyTicks == 346) {
            headDetailCameraActive = true;
            minecraft.getEntityRenderDispatcher().setRenderHitBoxes(false);
            server.execute(() -> moveToHeadDetailCamera(server, 0.0D));
        } else if (readyTicks == 356) {
            capture(minecraft, "-head-detail-front.png");
        } else if (readyTicks == 368) {
            server.execute(() -> moveToHeadDetailCamera(server, 45.0D));
        } else if (readyTicks == 376) {
            capture(minecraft, "-head-detail-quarter.png");
        } else if (readyTicks == 388) {
            server.execute(() -> moveToHeadDetailCamera(server, -60.0D));
        } else if (readyTicks == 396) {
            capture(minecraft, "-head-detail-opposite.png");
        } else if (readyTicks == 404) {
            server.execute(() -> triggerSideAttack(false));
        } else if (readyTicks == 408 || readyTicks == 411 || readyTicks == 414) {
            capture(minecraft, "-head-detail-bite-" + readyTicks + ".png");
        } else if (readyTicks == 420) {
            headDetailCameraActive = false;
            minecraft.getEntityRenderDispatcher().setRenderHitBoxes(originalRenderHitBoxes);
            server.execute(() -> moveToSideReviewCamera(server));
        }
    }

    private static void moveToHeadDetailCamera(MinecraftServer server, double angleDegrees) {
        resetSideSubject();
        ServerPlayer player = server.getPlayerList().getPlayer(playerId);
        if (player == null || qaSubject == null) return;
        // Ocelot-specific review framing, not a universal model pivot estimate.
        double aimX = qaSubject.getX();
        double aimY = qaSubject.getY() + 0.85D;
        double aimZ = qaSubject.getZ() - 0.55D;
        double angle = Math.toRadians(angleDegrees);
        double x = aimX + Math.sin(angle) * 2.5D;
        double z = aimZ - Math.cos(angle) * 2.5D;
        double y = player.serverLevel().getHeight(Heightmap.Types.MOTION_BLOCKING_NO_LEAVES,
                (int) Math.floor(x), (int) Math.floor(z));
        double dx = aimX - x, dz = aimZ - z;
        float yaw = (float) (Math.toDegrees(Math.atan2(dz, dx)) - 90.0D);
        float pitch = (float) Math.toDegrees(Math.atan2(y + player.getEyeHeight() - aimY,
                Math.hypot(dx, dz)));
        player.teleportTo(player.serverLevel(), x, y, z, yaw, pitch);
        LOGGER.info("QA_HEAD_DETAIL_CAMERA angle={} position=({}, {}, {}) aim=({}, {}, {})",
                angleDegrees, x, y, z, aimX, aimY, aimZ);
    }

    private static void runSideCaptureSequence(Minecraft minecraft, MinecraftServer server) {
        if (readyTicks == 112) {
            server.execute(() -> moveToSideReviewCamera(server));
        } else if (readyTicks == 120) {
            capture(minecraft, "-side-idle.png");
        } else if (readyTicks == 124) {
            server.execute(() -> {
                qaStepDistance = AXOLOTL_SCENE.equals(SCENE) ? 0.04D : 0.08D;
                qaMotionTicks = 40;
            });
        } else if (readyTicks >= 128 && readyTicks <= 164 && readyTicks % 4 == 0) {
            capture(minecraft, "-side-walk-" + readyTicks + ".png");
        } else if (readyTicks == 168) {
            server.execute(BackgroundVisualQa::resetSideSubject);
        } else if (readyTicks == 174 && ROOTED_HUSK_SCENE.equals(SCENE)) {
            server.execute(BackgroundVisualQa::turnHuskHead);
        } else if (readyTicks == 180) {
            capture(minecraft, "-side-head.png");
        } else if (readyTicks == 186) {
            server.execute(() -> triggerSideAttack(false));
        } else if (readyTicks == 190 || readyTicks == 193 || readyTicks == 196) {
            capture(minecraft, "-side-attack-" + readyTicks + ".png");
        } else if (readyTicks == 212 && OCELOT_SCENE.equals(SCENE)) {
            server.execute(() -> triggerSideAttack(true));
        } else if (OCELOT_SCENE.equals(SCENE)
                && (readyTicks == 217 || readyTicks == 221 || readyTicks == 225)) {
            capture(minecraft, "-side-scratch-" + readyTicks + ".png");
        }
    }

    private static void resetSideSubject() {
        qaMotionTicks = 0;
        if (qaSubject == null || subjectSpawnPosition == null) return;
        qaSubject.setDeltaMovement(Vec3.ZERO);
        qaSubject.moveTo(subjectSpawnPosition.x, subjectSpawnPosition.y, subjectSpawnPosition.z,
                180.0F, 0.0F);
        qaSubject.setYBodyRot(180.0F);
        qaSubject.setYHeadRot(180.0F);
        settleOnGround(qaSubject);
    }

    private static void runCounterviewCaptureSequence(Minecraft minecraft, MinecraftServer server) {
        if (readyTicks == 230) {
            minecraft.getEntityRenderDispatcher().setRenderHitBoxes(true);
            server.execute(() -> moveToCounterviewCamera(server, false));
        } else if (readyTicks == 238) {
            capture(minecraft, "-opposite-hitbox-idle.png");
        } else if (readyTicks == 242) {
            server.execute(() -> qaMotionTicks = 40);
        } else if (readyTicks >= 246 && readyTicks <= 282 && (readyTicks - 246) % 4 == 0) {
            capture(minecraft, "-opposite-hitbox-walk-" + readyTicks + ".png");
        } else if (readyTicks == 286) {
            server.execute(BackgroundVisualQa::resetSideSubject);
        } else if (readyTicks == 294) {
            server.execute(() -> triggerSideAttack(false));
        } else if (readyTicks == 298 || readyTicks == 301 || readyTicks == 304) {
            capture(minecraft, "-opposite-hitbox-attack-" + readyTicks + ".png");
        } else if (readyTicks == 310) {
            server.execute(() -> moveToCounterviewCamera(server, true));
        } else if (readyTicks == 318) {
            capture(minecraft, "-rear-hitbox-idle.png");
        } else if (readyTicks == 326 && ROOTED_HUSK_SCENE.equals(SCENE)) {
            server.execute(BackgroundVisualQa::turnHuskHead);
        } else if (readyTicks == 334) {
            capture(minecraft, "-rear-hitbox-head.png");
        } else if (readyTicks == 340) {
            // Keep the death comparison on the established full-body side camera.
            minecraft.getEntityRenderDispatcher().setRenderHitBoxes(originalRenderHitBoxes);
            server.execute(() -> moveToSideReviewCamera(server));
        }
    }

    private static void moveToCounterviewCamera(MinecraftServer server, boolean rear) {
        resetSideSubject();
        ServerPlayer player = server.getPlayerList().getPlayer(playerId);
        if (player == null || qaSubject == null) return;
        double x = qaSubject.getX() + (rear ? 0.0D : -SIDE_CAMERA_DISTANCE);
        double z = qaSubject.getZ() + (rear ? SIDE_CAMERA_DISTANCE : -1.6D);
        double aimY = qaSubject.getY() + qaSubject.getBbHeight() * 0.5D;
        // Keep the camera carrier above the terrain. A low entity-centred lens
        // can put the player in solid blocks and trigger the suffocation overlay.
        double y = player.serverLevel().getHeight(Heightmap.Types.MOTION_BLOCKING_NO_LEAVES,
                (int) Math.floor(x), (int) Math.floor(z));
        float pitch = (float) Math.toDegrees(Math.atan2(y + player.getEyeHeight() - aimY,
                SIDE_CAMERA_DISTANCE));
        player.teleportTo(player.serverLevel(), x, y, z, rear ? 180.0F : -90.0F, pitch);
        LOGGER.info("QA_COUNTERVIEW_CAMERA scene={} rear={} bounds={} eyeHeight={}",
                SCENE, rear, qaSubject.getBoundingBox(), qaSubject.getEyeHeight());
    }

    private static void moveToSideReviewCamera(MinecraftServer server) {
        resetSideSubject();
        ServerPlayer player = server.getPlayerList().getPlayer(playerId);
        if (player == null || qaSubject == null) return;
        ServerLevel level = player.serverLevel();
        double x = qaSubject.getX() + SIDE_CAMERA_DISTANCE;
        // Centre the camera on the whole 3.2-block movement corridor.
        double z = qaSubject.getZ() - 1.6D;
        double y = level.getHeight(Heightmap.Types.MOTION_BLOCKING_NO_LEAVES,
                (int) Math.floor(x), (int) Math.floor(z));
        double aimY = qaSubject.getY() + qaSubject.getBbHeight() * 0.5D;
        float pitch = (float) Math.toDegrees(Math.atan2(y + player.getEyeHeight() - aimY,
                SIDE_CAMERA_DISTANCE));
        player.teleportTo(level, x, y, z, 90.0F, pitch);
        LOGGER.info("QA_SIDE_CAMERA scene={} position=({}, {}, {}) yaw=90 pitch={}", SCENE, x, y, z, pitch);
    }

    private static void triggerSideAttack(boolean scratch) {
        resetSideSubject();
        if (qaSubject instanceof LivingOcelotEntity ocelot && qaTarget != null) {
            if (scratch) ocelot.startRearScratch(qaTarget);
            else ocelot.startPounceBite(qaTarget);
        } else if (qaSubject instanceof RootedHuskEntity rootedHusk) {
            startHuskAttackProbe(rootedHusk);
        } else if (qaSubject != null) {
            qaSubject.swing(InteractionHand.MAIN_HAND, true);
        }
    }

    private static void runOcelotCaptureSequence(Minecraft minecraft, MinecraftServer server) {
        if (readyTicks == 64) {
            server.execute(BackgroundVisualQa::startWalkCycle);
        } else if (readyTicks == 72) {
            capture(minecraft, "-walk.png");
        } else if (readyTicks == 76) {
            capture(minecraft, "-walk-second.png");
        } else if (readyTicks == 78) {
            server.execute(BackgroundVisualQa::stopWalkCycle);
        } else if (readyTicks == 84) {
            server.execute(BackgroundVisualQa::triggerPouncePose);
        } else if (readyTicks == 89) {
            capture(minecraft, "-pounce.png");
        } else if (readyTicks == 96) {
            server.execute(BackgroundVisualQa::triggerScratchPose);
        } else if (readyTicks == 103) {
            capture(minecraft, "-scratch.png");
        }
    }

    private static void runRootedHuskCaptureSequence(Minecraft minecraft, MinecraftServer server) {
        if (readyTicks == 64) {
            server.execute(BackgroundVisualQa::startHuskWalkCycle);
        } else if (readyTicks == 72) {
            capture(minecraft, "-husk-walk.png");
        } else if (readyTicks == 76) {
            capture(minecraft, "-walk-second.png");
        } else if (readyTicks == 78) {
            server.execute(BackgroundVisualQa::stopHuskWalkCycle);
        } else if (readyTicks == 84) {
            server.execute(BackgroundVisualQa::turnHuskHead);
        } else if (readyTicks == 90) {
            capture(minecraft, "-head-turn.png");
        } else if (readyTicks == 96) {
            server.execute(BackgroundVisualQa::triggerAttackPose);
        } else if (readyTicks == 101) {
            capture(minecraft, "-attack.png");
        }
    }

    private static void runAxolotlCaptureSequence(Minecraft minecraft, MinecraftServer server) {
        if (readyTicks == 64) {
            server.execute(BackgroundVisualQa::startAxolotlCrawlCycle);
        } else if (readyTicks == 72) {
            capture(minecraft, "-axolotl-crawl.png");
        } else if (readyTicks == 76) {
            capture(minecraft, "-axolotl-crawl-opposite.png");
        } else if (readyTicks == 78) {
            server.execute(BackgroundVisualQa::stopAxolotlMotion);
        } else if (readyTicks == 84) {
            server.execute(BackgroundVisualQa::turnAxolotlHead);
        } else if (readyTicks == 90) {
            capture(minecraft, "-axolotl-head-turn.png");
        } else if (readyTicks == 96) {
            server.execute(BackgroundVisualQa::startAxolotlTailMotion);
        } else if (readyTicks == 104) {
            capture(minecraft, "-axolotl-tail-motion.png");
        }
    }

    private static void capture(Minecraft minecraft, String suffix) {
        // Client ticks can outpace the render thread on a loaded development
        // client. Queue requests instead of crashing or silently dropping a
        // capture; each request is still written only at a rendered frame.
        pendingCaptureCount.incrementAndGet();
        pendingCaptures.add(new CaptureRequest(suffix, readyTicks));
    }

    @SubscribeEvent
    public static void onRenderTick(TickEvent.RenderTickEvent event) {
        if (!isSupportedScene()) return;
        if (event.phase == TickEvent.Phase.START) {
            renderFrame++;
            lastPoseSnapshot = null;
            if (PERFORMANCE_QA && sceneReady && !cleanupComplete) {
                recordPerformanceFrame();
            }
        } else {
            CaptureRequest request = pendingCaptures.poll();
            if (request == null) return;
            // Forge posts END after GameRenderer.render. Screenshot.grab reads
            // the framebuffer synchronously on this render thread before async IO.
            try {
                writeRenderedCapture(Minecraft.getInstance(), request);
            } finally {
                pendingCaptureCount.decrementAndGet();
            }
        }
    }

    private static void recordPerformanceFrame() {
        long now = System.nanoTime();
        long previous = performancePreviousFrameNanos;
        performancePreviousFrameNanos = now;
        if (previous == 0L) {
            performanceStage = PerformanceStage.WARMUP;
            return;
        }
        long delta = Math.max(0L, now - previous);
        if (performanceStage == PerformanceStage.WARMUP) {
            performanceWarmupFrames++;
            if (performanceWarmupFrames >= PERFORMANCE_WARMUP_FRAMES) {
                performanceStage = PerformanceStage.SAMPLE;
                performanceSampleFrames = 0;
                performanceFrameNanos.clear();
            }
            return;
        }
        if (performanceStage != PerformanceStage.SAMPLE) return;
        performanceFrameNanos.add(delta);
        performanceSampleFrames++;
        if (performanceSampleFrames >= PERFORMANCE_SAMPLE_FRAMES) {
            finishPerformanceMeasurement();
        }
    }

    private static void finishPerformanceMeasurement() {
        List<Long> sorted = new ArrayList<>(performanceFrameNanos);
        sorted.sort(Long::compareTo);
        long sum = 0L;
        for (long frameNanos : sorted) sum += frameNanos;
        double meanMilliseconds = sum / (double) sorted.size() / 1_000_000.0D;
        double p50Milliseconds = percentileMilliseconds(sorted, 0.50D);
        double p95Milliseconds = percentileMilliseconds(sorted, 0.95D);
        double minMilliseconds = sorted.get(0) / 1_000_000.0D;
        double maxMilliseconds = sorted.get(sorted.size() - 1) / 1_000_000.0D;
        double averageFps = meanMilliseconds <= 0.0D ? 0.0D : 1_000.0D / meanMilliseconds;
        LOGGER.info(
                "QA_PERF_MEASUREMENT scene={} count={} samples={} average_fps={} "
                        + "mean_frame_ms={} p50_frame_ms={} p95_frame_ms={} "
                        + "min_frame_ms={} max_frame_ms={}",
                SCENE, PERFORMANCE_COUNTS[performanceCountIndex], sorted.size(),
                formatPerformanceNumber(averageFps), formatPerformanceNumber(meanMilliseconds),
                formatPerformanceNumber(p50Milliseconds), formatPerformanceNumber(p95Milliseconds),
                formatPerformanceNumber(minMilliseconds), formatPerformanceNumber(maxMilliseconds));
        if (performanceCountIndex + 1 < PERFORMANCE_COUNTS.length) {
            performanceCountIndex++;
            performanceStage = PerformanceStage.SWITCH_PENDING;
            Minecraft minecraft = Minecraft.getInstance();
            MinecraftServer server = minecraft.getSingleplayerServer();
            if (server == null) throw new IllegalStateException("Performance QA lost integrated server");
            server.execute(() -> switchPerformanceSubjects(server));
        } else {
            performanceStage = PerformanceStage.DONE;
            MinecraftServer server = Minecraft.getInstance().getSingleplayerServer();
            if (server == null) throw new IllegalStateException("Performance QA lost integrated server");
            server.execute(() -> cleanupScene(server));
        }
    }

    private static double percentileMilliseconds(List<Long> sorted, double percentile) {
        int index = (int) Math.ceil(percentile * sorted.size()) - 1;
        index = Math.max(0, Math.min(sorted.size() - 1, index));
        return sorted.get(index) / 1_000_000.0D;
    }

    private static String formatPerformanceNumber(double value) {
        return String.format(Locale.ROOT, "%.3f", value);
    }

    private static void writeRenderedCapture(Minecraft minecraft, CaptureRequest request) {
        String output = "umr-qa-" + SCENE + request.suffix();
        if (!KING_MATERIAL_SCENE.equals(SCENE) && (lastPoseSnapshot == null
                || lastPoseSnapshot.get("render_frame").getAsLong() != renderFrame)) {
            throw new IllegalStateException("QA subject was not rendered in capture frame: " + output);
        }
        if (lastPoseSnapshot != null) {
            var snapshot = lastPoseSnapshot.deepCopy();
            snapshot.addProperty("capture_ready_tick", readyTicks);
            snapshot.addProperty("request_ready_tick", request.requestedTick());
            snapshot.addProperty("capture_frame", renderFrame);
            snapshot.addProperty("capture_stage", "render_tick_end");
            snapshot.addProperty("screenshot", output);
            try {
                var directory = minecraft.gameDirectory.toPath().resolve("screenshots");
                java.nio.file.Files.createDirectories(directory);
                java.nio.file.Files.writeString(directory.resolve(output.replace(".png", ".pose.json")),
                        snapshot.toString(), java.nio.charset.StandardCharsets.UTF_8);
            } catch (java.io.IOException exception) {
                throw new IllegalStateException("QA pose export failed for " + output, exception);
            }
        }
        Screenshot.grab(minecraft.gameDirectory, output,
                minecraft.getMainRenderTarget(), message ->
                        LOGGER.info("QA_CAPTURE_COMPLETE scene={} file={} message={}",
                                SCENE, "screenshots/" + output, message.getString()));
    }

    private static void createScene(MinecraftServer server) {
        ServerPlayer player = server.getPlayerList().getPlayer(playerId);
        if (player == null) {
            LOGGER.error("QA scene could not find the integrated-server player");
            return;
        }
        combatStarted = false;
        combatTicks = 0;
        combatDamageEvents = 0;
        combatScratchDamageEvents = 0;
        ServerLevel level = player.serverLevel();
        originalPosition = player.position();
        originalYaw = player.getYRot();
        originalPitch = player.getXRot();

        double cameraX = originalPosition.x;
        double cameraZ = originalPosition.z;
        double cameraY = level.getHeight(Heightmap.Types.MOTION_BLOCKING_NO_LEAVES,
                (int) Math.floor(cameraX), (int) Math.floor(cameraZ));
        double subjectZ = cameraZ + cameraDistance();
        double subjectY = level.getHeight(Heightmap.Types.MOTION_BLOCKING_NO_LEAVES,
                (int) Math.floor(cameraX), (int) Math.floor(subjectZ));

        float cameraPitch = KING_MATERIAL_SCENE.equals(SCENE) ? -8.0F
                : OCELOT_SCENE.equals(SCENE) ? 11.0F
                : AXOLOTL_SCENE.equals(SCENE) ? 14.0F : 2.0F;
        if (PERFORMANCE_QA) {
            createPerformanceScene(player, level, cameraX, cameraY, cameraZ);
            return;
        }
        player.teleportTo(level, cameraX, cameraY, cameraZ, 0.0F, cameraPitch);
        Mob subject;
        if (KING_MATERIAL_SCENE.equals(SCENE)) {
            subject = ModEntities.KING_SCHLEIM.get().create(level);
            if (subject instanceof KingSlimeEntity king) king.setSize(8, true);
        } else if (OCELOT_SCENE.equals(SCENE)) {
            subject = ModEntities.LIVING_OCELOT.get().create(level);
        } else if (ROOTED_HUSK_SCENE.equals(SCENE)) {
            subject = ModEntities.ROOTED_HUSK.get().create(level);
        } else {
            subject = ModEntities.LIVING_AXOLOTL.get().create(level);
        }
        if (subject == null) {
            LOGGER.error("QA scene could not create subject for scene={}", SCENE);
            return;
        }
        subject.moveTo(cameraX, subjectY, subjectZ, 180.0F, 0.0F);
        settleOnGround(subject);
        subjectSpawnPosition = subject.position();
        subject.setNoAi(true);
        subject.setPersistenceRequired();
        if (KING_MATERIAL_SCENE.equals(SCENE)) {
            subject.setInvulnerable(true);
            subject.setYBodyRot(180.0F);
            subject.setYHeadRot(180.0F);
        }
        if (subject instanceof RootedHuskEntity) {
            subject.setItemSlot(EquipmentSlot.MAINHAND, new ItemStack(Items.IRON_AXE));
            if (!COMBAT_QA) {
                // Only the newly created pose subject: retain real attack ticking,
                // but do not let navigation/target selection disturb the camera.
                subject.goalSelector.removeAllGoals(goal -> true);
                subject.targetSelector.removeAllGoals(goal -> true);
            }
        }
        if (!level.addFreshEntity(subject)) {
            LOGGER.error("QA scene could not add subject for scene={}", SCENE);
            return;
        }
        if (subject instanceof LivingAxolotlEntity) {
            orientAxolotl((LivingAxolotlEntity) subject, 180.0F);
        } else if (subject instanceof RootedHuskEntity rootedHusk) {
            orientRootedHusk(rootedHusk, 180.0F);
        } else if (subject instanceof LivingOcelotEntity ocelot) {
            orientOcelot(ocelot, 180.0F);
        }

        boolean damageableTarget = COMBAT_QA || GeckoIdlePilotRenderer.entityStateReview() || GeckoHuskPilotRenderer.entityStateReview();
        // A sun-safe, full-height target makes axe contact visible. No target AI.
        LivingEntity target = GeckoHuskPilotRenderer.entityStateReview() ? EntityType.HUSK.create(level)
                : damageableTarget ? EntityType.CHICKEN.create(level) : EntityType.ARMOR_STAND.create(level);
        if (target == null) {
            subject.discard();
            LOGGER.error("QA scene could not create invisible attack target");
            return;
        }
        target.moveTo(cameraX, subject.getY(), subjectZ - (COMBAT_QA ? 3.0D : 1.0D), 0.0F, 0.0F);
        if (damageableTarget) {
            ((Mob) target).setNoAi(true);
            target.getAttribute(Attributes.MAX_HEALTH).setBaseValue(1000.0D);
            target.setHealth(1000.0F);
            target.getAttribute(Attributes.KNOCKBACK_RESISTANCE).setBaseValue(1.0D);
        } else {
            target.setInvisible(true);
            target.setNoGravity(true);
            target.setInvulnerable(true);
        }
        if (!level.addFreshEntity(target)) {
            subject.discard();
            LOGGER.error("QA scene could not add invisible attack target");
            return;
        }
        qaSubject = subject;
        qaTarget = target;
        sceneReady = true;
        LOGGER.info("QA_SCENE_READY scene={} camera=({}, {}, {}) subject=({}, {}, {})",
                SCENE, cameraX, cameraY, cameraZ, cameraX, subject.getY(), subjectZ);
    }

    private static void createPerformanceScene(ServerPlayer player, ServerLevel level,
                                                double cameraX, double cameraY, double cameraZ) {
        double subjectCenterZ = cameraZ + 18.0D;
        player.teleportTo(level, cameraX, cameraY, cameraZ, 0.0F, 4.0F);
        performanceCenterX = cameraX;
        performanceCenterZ = subjectCenterZ;
        performanceCountIndex = 0;
        performanceStage = PerformanceStage.WAITING;
        performanceWarmupFrames = 0;
        performanceSampleFrames = 0;
        performancePreviousFrameNanos = 0L;
        spawnPerformanceSubjects(level, PERFORMANCE_COUNTS[performanceCountIndex]);
        qaSubject = qaPerformanceSubjects.isEmpty() ? null : qaPerformanceSubjects.get(0);
        if (qaSubject == null) {
            LOGGER.error("QA performance scene could not create an ocelot");
            return;
        }
        sceneReady = true;
        LOGGER.info("QA_PERF_SCENE_READY scene={} count={} camera=({}, {}, {}) center=({}, {})",
                SCENE, PERFORMANCE_COUNTS[performanceCountIndex], cameraX, cameraY, cameraZ,
                performanceCenterX, performanceCenterZ);
    }

    private static void spawnPerformanceSubjects(ServerLevel level, int count) {
        int side = (int) Math.ceil(Math.sqrt(count));
        double spacing = 1.65D;
        double offset = (side - 1) * 0.5D;
        for (int index = 0; index < count; index++) {
            int row = index / side;
            int column = index % side;
            double x = performanceCenterX + (column - offset) * spacing;
            double z = performanceCenterZ + (row - offset) * spacing;
            double y = level.getHeight(Heightmap.Types.MOTION_BLOCKING_NO_LEAVES,
                    (int) Math.floor(x), (int) Math.floor(z));
            LivingOcelotEntity ocelot = ModEntities.LIVING_OCELOT.get().create(level);
            if (ocelot == null) {
                throw new IllegalStateException("Performance QA could not create ocelot " + index);
            }
            ocelot.moveTo(x, y, z, 180.0F, 0.0F);
            ocelot.move(MoverType.SELF, new Vec3(0.0D, -1.0D, 0.0D));
            ocelot.setNoAi(true);
            ocelot.setPersistenceRequired();
            ocelot.setInvulnerable(true);
            orientOcelot(ocelot, 180.0F);
            if (!level.addFreshEntity(ocelot)) {
                throw new IllegalStateException("Performance QA could not add ocelot " + index);
            }
            qaPerformanceSubjects.add(ocelot);
        }
    }

    private static void switchPerformanceSubjects(MinecraftServer server) {
        if (performanceStage != PerformanceStage.SWITCH_PENDING) return;
        ServerPlayer player = server.getPlayerList().getPlayer(playerId);
        if (player == null) throw new IllegalStateException("Performance QA lost player during switch");
        discardPerformanceSubjects();
        spawnPerformanceSubjects(player.serverLevel(), PERFORMANCE_COUNTS[performanceCountIndex]);
        qaSubject = qaPerformanceSubjects.isEmpty() ? null : qaPerformanceSubjects.get(0);
        if (qaSubject == null) throw new IllegalStateException("Performance QA switch created no ocelot");
        performanceStage = PerformanceStage.WAITING;
        performanceWarmupFrames = 0;
        performanceSampleFrames = 0;
        performancePreviousFrameNanos = 0L;
        LOGGER.info("QA_PERF_SCENE_SWITCH scene={} count={}",
                SCENE, PERFORMANCE_COUNTS[performanceCountIndex]);
    }

    private static void settleOnGround(Mob subject) {
        // Heightmaps return the block column top, not a snow layer's collision
        // surface. Resolve the small spawn gap through Minecraft collision.
        subject.move(MoverType.SELF, new Vec3(0.0D, -1.0D, 0.0D));
        LOGGER.info("QA_GROUND_SETTLE scene={} position={} onGround={}",
                SCENE, subject.position(), subject.onGround());
    }

    private static double cameraDistance() {
        if (KING_MATERIAL_SCENE.equals(SCENE)) return 9.0D;
        if (OCELOT_SCENE.equals(SCENE)) {
            return OCELOT_CAMERA_DISTANCE;
        }
        if (AXOLOTL_SCENE.equals(SCENE)) {
            return AXOLOTL_CAMERA_DISTANCE;
        }
        return ROOTED_HUSK_CAMERA_DISTANCE;
    }

    private static void startAxolotlCrawlCycle() {
        if (qaSubject instanceof LivingAxolotlEntity axolotl) {
            orientAxolotl(axolotl, 210.0F);
            qaMotionTicks = 12;
        }
    }

    private static void stopAxolotlMotion() {
        qaMotionTicks = 0;
        if (qaSubject instanceof LivingAxolotlEntity axolotl && subjectSpawnPosition != null) {
            axolotl.setDeltaMovement(Vec3.ZERO);
            axolotl.moveTo(subjectSpawnPosition.x, subjectSpawnPosition.y, subjectSpawnPosition.z,
                    180.0F, 0.0F);
            orientAxolotl(axolotl, 180.0F);
        }
    }

    private static void turnAxolotlHead() {
        if (qaSubject instanceof LivingAxolotlEntity axolotl) {
            axolotl.setYRot(180.0F);
            axolotl.setYBodyRot(180.0F);
            axolotl.setYHeadRot(145.0F);
            axolotl.setXRot(-8.0F);
        }
    }

    private static void startAxolotlTailMotion() {
        if (qaSubject instanceof LivingAxolotlEntity axolotl) {
            orientAxolotl(axolotl, 205.0F);
            qaMotionTicks = 12;
        }
    }

    private static void orientAxolotl(LivingAxolotlEntity axolotl, float yaw) {
        axolotl.setYRot(yaw);
        axolotl.setYBodyRot(yaw);
        axolotl.setYHeadRot(yaw);
        axolotl.setXRot(0.0F);
    }

    private static void triggerAttackPose() {
        if (qaSubject instanceof RootedHuskEntity rootedHusk) {
            orientRootedHusk(rootedHusk, 210.0F);
            startHuskAttackProbe(rootedHusk);
        }
    }

    private static void startHuskAttackProbe(RootedHuskEntity rootedHusk) {
        if (COMBAT_QA || !ROOTED_HUSK_SCENE.equals(SCENE) || qaTarget == null) return;
        // Controlled QA target in legitimate contact range. The entity-state
        // review uses a damageable humanoid; other pose studies use a stand.
        // Production attack state/timing is never overwritten.
        Vec3 targetPosition = rootedHusk.position().add(
                Vec3.directionFromRotation(0.0F, rootedHusk.getYRot()).scale(0.9D));
        qaTarget.moveTo(targetPosition.x, targetPosition.y, targetPosition.z, 0.0F, 0.0F);
        rootedHusk.setNoAi(false);
        rootedHusk.setTarget(qaTarget);
        boolean started = rootedHusk.doHurtTarget(qaTarget);
        huskPoseAttackRunning = started && rootedHusk.isAxeAttacking();
        LOGGER.info("QA_HUSK_POSE_ATTACK_START started={} active={}", started, huskPoseAttackRunning);
        if (!huskPoseAttackRunning) {
            rootedHusk.setNoAi(true);
            rootedHusk.setTarget(null);
            throw new IllegalStateException("Husk pose probe did not start a synced axe attack");
        }
    }

    private static void startHuskWalkCycle() {
        if (qaSubject instanceof RootedHuskEntity rootedHusk) {
            orientRootedHusk(rootedHusk, 210.0F);
            qaMotionTicks = 12;
        }
    }

    private static void stopHuskWalkCycle() {
        qaMotionTicks = 0;
        if (qaSubject instanceof RootedHuskEntity rootedHusk && subjectSpawnPosition != null) {
            rootedHusk.setDeltaMovement(Vec3.ZERO);
            rootedHusk.moveTo(subjectSpawnPosition.x, subjectSpawnPosition.y, subjectSpawnPosition.z,
                    180.0F, 0.0F);
            orientRootedHusk(rootedHusk, 180.0F);
        }
    }

    private static void turnHuskHead() {
        if (qaSubject instanceof RootedHuskEntity rootedHusk) {
            rootedHusk.setYRot(180.0F);
            rootedHusk.setYBodyRot(180.0F);
            rootedHusk.setYHeadRot(145.0F);
            rootedHusk.setXRot(-12.0F);
        }
    }

    private static void orientRootedHusk(RootedHuskEntity rootedHusk, float yaw) {
        rootedHusk.setYRot(yaw);
        rootedHusk.setYBodyRot(yaw);
        rootedHusk.setYHeadRot(yaw);
        rootedHusk.setXRot(0.0F);
    }

    private static void startWalkCycle() {
        if (qaSubject instanceof LivingOcelotEntity ocelot) {
            orientOcelot(ocelot, 210.0F);
            qaMotionTicks = 12;
        }
    }

    private static void stopWalkCycle() {
        qaMotionTicks = 0;
        if (qaSubject instanceof LivingOcelotEntity ocelot && subjectSpawnPosition != null) {
            ocelot.setDeltaMovement(Vec3.ZERO);
            ocelot.moveTo(subjectSpawnPosition.x, subjectSpawnPosition.y, subjectSpawnPosition.z,
                    180.0F, 0.0F);
            orientOcelot(ocelot, 180.0F);
        }
    }

    private static void triggerPouncePose() {
        if (qaSubject instanceof LivingOcelotEntity ocelot && qaTarget != null) {
            orientOcelot(ocelot, 150.0F);
            ocelot.startPounceBite(qaTarget);
        }
    }

    private static void triggerScratchPose() {
        if (qaSubject instanceof LivingOcelotEntity ocelot && qaTarget != null) {
            orientOcelot(ocelot, 210.0F);
            ocelot.startRearScratch(qaTarget);
        }
    }

    private static void orientOcelot(LivingOcelotEntity ocelot, float yaw) {
        ocelot.setYRot(yaw);
        ocelot.setYBodyRot(yaw);
        ocelot.setYHeadRot(yaw);
    }

    private static void cleanupScene(MinecraftServer server) {
        if (pendingCaptureCount.get() != 0) {
            // Do not discard the subject before queued screenshots have each
            // received a rendered frame and a matching pose snapshot.
            server.execute(() -> cleanupScene(server));
            return;
        }
        qaMotionTicks = 0;
        discardPerformanceSubjects();
        if (qaSubject != null) {
            qaSubject.discard();
            qaSubject = null;
        }
        if (qaTarget != null) {
            qaTarget.discard();
            qaTarget = null;
        }
        ServerPlayer player = server.getPlayerList().getPlayer(playerId);
        if (player != null && originalPosition != null) {
            player.teleportTo(player.serverLevel(), originalPosition.x, originalPosition.y,
                    originalPosition.z, originalYaw, originalPitch);
        }
        cleanupComplete = true;
        LOGGER.info("QA_SCENE_CLEANUP_COMPLETE scene={}", SCENE);
    }

    private static void discardPerformanceSubjects() {
        for (Mob subject : qaPerformanceSubjects) {
            subject.discard();
        }
        qaPerformanceSubjects.clear();
        if (PERFORMANCE_QA) qaSubject = null;
    }
}
