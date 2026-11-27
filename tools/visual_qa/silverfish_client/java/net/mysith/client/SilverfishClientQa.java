package net.mysith.client;

import com.Momik.usless_mobs.registry.ModEntities;
import com.mojang.logging.LogUtils;
import java.nio.file.Path;
import java.util.concurrent.ConcurrentLinkedQueue;
import net.minecraft.client.Minecraft;
import net.minecraft.client.Screenshot;
import net.minecraft.core.BlockPos;
import net.minecraft.network.chat.Component;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.Difficulty;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.animal.Cow;
import net.minecraft.world.level.GameRules;
import net.minecraft.world.level.GameType;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.storage.LevelResource;
import net.mysith.silverfish.CorruptedSilverfishEntity;
import net.minecraftforge.api.distmarker.Dist;
import net.minecraftforge.event.TickEvent;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.common.Mod;
import org.slf4j.Logger;

/** Opt-in scratch-world driver. Separate development source set; absent from production JARs. */
@Mod.EventBusSubscriber(modid = "usless_mobs", value = Dist.CLIENT)
public final class SilverfishClientQa {
    private static final Logger LOG = LogUtils.getLogger();
    private static final ConcurrentLinkedQueue<String> captures = new ConcurrentLinkedQueue<>();
    private static int tick;
    private static volatile int subjectId;
    private static CorruptedSilverfishEntity subject;
    private static Cow target;
    private static boolean oldHideGui;
    private static boolean oldHitboxes;
    private static boolean oldPause;
    private static boolean finished;
    private static final boolean WIDTH_GAIT = Boolean.getBoolean("umr.silverfish.qa.widthGait");
    private static volatile boolean reloadComplete;

    @SubscribeEvent
    public static void clientTick(TickEvent.ClientTickEvent event) {
        if (event.phase != TickEvent.Phase.END || !Boolean.getBoolean("umr.silverfish.qa") || finished) return;
        Minecraft mc = Minecraft.getInstance();
        var server = mc.getSingleplayerServer();
        if (server == null || mc.player == null || mc.level == null) return;
        Path allowed = mc.gameDirectory.toPath().resolve(WIDTH_GAIT
                ? "saves/silverfish-width-gait-test" : "saves/silverfish-hitbox-test-v2").toAbsolutePath().normalize();
        if (!server.getWorldPath(LevelResource.ROOT).toAbsolutePath().normalize().equals(allowed)
                || !mc.gameDirectory.toPath().toAbsolutePath().normalize().endsWith(WIDTH_GAIT
                ? "silverfish-width-gait-20261013/client" : "silverfish-integration-20261013/client")) {
            throw new IllegalStateException("Silverfish QA refuses any non-scratch world");
        }
        if (mc.screen != null && tick == 0) return;
        ++tick;
        if (tick == 1) {
            oldHideGui = mc.options.hideGui;
            oldHitboxes = mc.getEntityRenderDispatcher().shouldRenderHitBoxes();
            oldPause = mc.options.pauseOnLostFocus;
            mc.options.pauseOnLostFocus = false;
            mc.options.hideGui = true;
            mc.getEntityRenderDispatcher().setRenderHitBoxes(true);
            var id = mc.player.getUUID();
            server.execute(() -> setup(server, server.getPlayerList().getPlayer(id)));
        }
        if (WIDTH_GAIT) {
            widthGaitTick(mc, server);
            return;
        }
        if (tick == 60) captures.add("01-front-hitboxes.png");
        if (tick == 80) server.execute(() -> camera(server.getPlayerList().getPlayer(mc.player.getUUID()), -3.2, 81.5, 0));
        if (tick == 110) captures.add("02-side-hitboxes.png");
        if (tick == 130) server.execute(() -> {
            subject.yBodyRot = subject.yBodyRotO = 135;
            subject.setYRot(135); subject.setYHeadRot(135); subject.setPos(subject.position());
            camera(server.getPlayerList().getPlayer(mc.player.getUUID()), 2.4, 81.8, -3.2);
        });
        if (tick == 155) captures.add("03-diagonal-hitboxes.png");
        if (tick == 180) {
            mc.getEntityRenderDispatcher().setRenderHitBoxes(false);
            server.execute(() -> { subject.yBodyRot = subject.yBodyRotO = 180;
                subject.setYRot(180); subject.setYHeadRot(180); subject.setPos(subject.position()); });
        }
        if (tick == 200) captures.add("04-idle.png");
        if (tick == 210) {
            var clientSubject = mc.level.getEntity(subjectId);
            if (!(clientSubject instanceof CorruptedSilverfishEntity silverfish)) throw new IllegalStateException("Missing client entity");
            // Send a real vanilla interaction packet for the head's network ID.
            mc.gameMode.attack(mc.player, silverfish.getParts()[0]);
            LOG.info("SILVERFISH_QA_HEAD_PACKET parent={} part={}", subjectId, silverfish.getParts()[0].getId());
        }
        if (tick == 213) captures.add("05-hurt.png");
        if (tick == 230) server.execute(() -> {
            LOG.info("SILVERFISH_QA_HEAD_DAMAGE health={} expected=13.0", subject.getHealth());
            if (subject.getHealth() != 13) throw new IllegalStateException("Real client head interaction did not deal expected damage");
        });
        if (tick == 250) server.execute(() -> combat(server, 4));
        if (tick == 260) captures.add("06-lunge-warning.png");
        if (tick == 267) captures.add("07-lunge.png");
        if (tick == 295) captures.add("08-walk-combat.png");
        if (tick == 320) server.execute(() -> combat(server, 2));
        if (tick == 330) captures.add("09-nova-warning.png");
        if (tick == 340) captures.add("10-nova.png");
        if (tick == 390) server.execute(() -> {
            LOG.info("SILVERFISH_QA_NOVA_TARGET_HEALTH {}", target.getHealth());
            target.discard();
            subject.setNoAi(true); subject.setPos(0, 81, 0);
            subject.yBodyRot = subject.yBodyRotO = 180; subject.setYRot(180); subject.setYHeadRot(180);
        });
        if (tick == 420) server.execute(() -> subject.hurt(subject.damageSources().genericKill(), 100));
        if (tick == 425) captures.add("11-death-start.png");
        if (tick == 440) captures.add("12-death-settle.png");
        if (tick == 470) server.execute(() -> {
            subject = spawn(server); subjectId = subject.getId();
            server.saveEverything(false, true, true);
            LOG.info("SILVERFISH_QA_WORLD_SAVED");
        });
        if (tick == 500) {
            mc.reloadResourcePacks().thenRun(() -> LOG.info("SILVERFISH_QA_RESOURCE_RELOAD_COMPLETE"));
        }
        if (tick == 570) captures.add("13-after-resource-reload.png");
        if (tick == 600) {
            server.execute(() -> subject.setNoAi(false));
            mc.options.hideGui = oldHideGui;
            mc.options.pauseOnLostFocus = oldPause;
            mc.getEntityRenderDispatcher().setRenderHitBoxes(oldHitboxes);
            mc.player.displayClientMessage(Component.literal("V06-Silberfisch bereit. F3+B: Hitboxen. Testwelt separat gespeichert."), false);
            LOG.info("SILVERFISH_QA_FINISHED client left open for user; manual hearing and multiplayer review outstanding");
            finished = true;
        }
    }

    private static void widthGaitTick(Minecraft mc, MinecraftServer server) {
        if (tick == 60) captures.add("01-front-hitboxes.png");
        if (tick == 80) {
            mc.getEntityRenderDispatcher().setRenderHitBoxes(false);
            server.execute(() -> camera(server.getPlayerList().getPlayer(mc.player.getUUID()), 0, 83.5, .01));
        }
        if (tick == 110) captures.add("02-top-closed-plates.png");
        if (tick == 130) server.execute(() -> camera(server.getPlayerList().getPlayer(mc.player.getUUID()), -2.6, 81.4, 0));
        if (tick == 160) captures.add("03-side.png");
        if (tick == 180) server.execute(() -> {
            subject.setPos(0, 81, 5);
            subject.goalSelector.removeAllGoals(goal -> true);
            subject.targetSelector.removeAllGoals(goal -> true);
            subject.setNoAi(false);
            subject.getNavigation().moveTo(0, 81, -7, 1.0);
            LOG.info("SILVERFISH_WIDTH_GAIT_WALK_BEGIN");
        });
        if (tick >= 181 && tick <= 250) {
            server.execute(() -> {
                var player = server.getPlayerList().getPlayer(mc.player.getUUID());
                double z = subject.getZ();
                double dx = -2.4, dz = 2.6, dy = 81.4 - (81.5 + player.getEyeHeight());
                player.teleportTo(player.serverLevel(), 2.4, 81.5, z-2.6,
                        (float)Math.toDegrees(Math.atan2(-dx, dz)),
                        (float)-Math.toDegrees(Math.atan2(dy, Math.hypot(dx, dz))));
                LOG.info("SILVERFISH_WIDTH_GAIT_POSITION tick={} pos={} delta={}",
                        subject.tickCount, subject.position(), subject.getDeltaMovement());
            });
            if (tick >= 195 && tick <= 225) {
                captures.add(String.format("walk-%03d.png", tick-195));
                var clientMob = (CorruptedSilverfishEntity)mc.level.getEntity(subjectId);
                if (clientMob != null) {
                    var movement = clientMob.getAnimatableInstanceCache().getManagerForId(clientMob.getId())
                            .getAnimationControllers().get("movement");
                    LOG.info("SILVERFISH_WIDTH_GAIT_CONTROLLER tick={} speed={} clip={}", tick,
                            movement.getAnimationSpeed(), movement.getCurrentRawAnimation());
                }
            }
        }
        if (tick == 260) server.execute(() -> {
            subject.discard(); subject = spawn(server); subjectId = subject.getId();
            camera(server.getPlayerList().getPlayer(mc.player.getUUID()), 2.4, 81.8, -3.2);
        });
        if (tick == 300) {
            mc.reloadResourcePacks().thenRun(() -> reloadComplete = true);
        }
        // The resource future alone is not proof the Mojang overlay has disappeared.
        if (tick >= 350 && reloadComplete && mc.getOverlay() == null && mc.screen == null) {
            captures.add("04-after-resource-reload.png");
            server.execute(() -> {
                subject.setNoAi(false);
                server.saveEverything(false, true, true);
            });
            mc.options.hideGui = oldHideGui;
            mc.options.pauseOnLostFocus = oldPause;
            mc.getEntityRenderDispatcher().setRenderHitBoxes(oldHitboxes);
            mc.player.displayClientMessage(Component.literal("Silberfisch: schmaler, Rücken geschlossen, schnellerer Beingang. F3+B: Hitboxen."), false);
            LOG.info("SILVERFISH_WIDTH_GAIT_QA_FINISHED");
            finished = true;
        }
    }

    private static void setup(MinecraftServer server, ServerPlayer player) {
        if (player == null) throw new IllegalStateException("QA player missing");
        var level = server.overworld();
        server.setDifficulty(Difficulty.NORMAL, true);
        level.getGameRules().getRule(GameRules.RULE_DOMOBSPAWNING).set(false, server);
        level.getGameRules().getRule(GameRules.RULE_DAYLIGHT).set(false, server);
        level.getGameRules().getRule(GameRules.RULE_WEATHER_CYCLE).set(false, server);
        level.setDayTime(6000); level.setWeatherParameters(0, 6000, false, false);
        // Only the exclusive copied GameTest world, in a small purpose-built platform.
        for (int x = -10; x <= 10; x++) for (int z = -10; z <= 10; z++) {
            level.setBlockAndUpdate(new BlockPos(x, 80, z), ((x + z) & 1) == 0
                    ? Blocks.SMOOTH_STONE.defaultBlockState() : Blocks.ANDESITE.defaultBlockState());
            for (int y = 81; y <= 86; y++) level.setBlockAndUpdate(new BlockPos(x, y, z), Blocks.AIR.defaultBlockState());
        }
        player.setGameMode(GameType.CREATIVE);
        subject = spawn(server); subjectId = subject.getId();
        camera(player, 2.4, 81.8, -3.2);
        LOG.info("SILVERFISH_QA_READY entity={} parts={},{}", subjectId, subject.getParts()[0].getId(), subject.getParts()[1].getId());
    }

    private static CorruptedSilverfishEntity spawn(MinecraftServer server) {
        var mob = ModEntities.CORRUPTED_SILVERFISH.get().create(server.overworld());
        mob.moveTo(0, 81, 0, 180, 0);
        mob.yBodyRot = mob.yBodyRotO = 180; mob.setYHeadRot(180);
        mob.setNoAi(true); mob.setPersistenceRequired();
        server.overworld().addFreshEntity(mob);
        return mob;
    }

    private static void combat(MinecraftServer server, double distance) {
        if (target != null) target.discard();
        subject.discard();
        subject = spawn(server); subjectId = subject.getId();
        target = EntityType.COW.create(server.overworld());
        target.setPos(0, 81, -distance); target.setNoAi(true);
        target.getAttribute(Attributes.MAX_HEALTH).setBaseValue(100);
        target.getAttribute(Attributes.KNOCKBACK_RESISTANCE).setBaseValue(1);
        target.setHealth(100); server.overworld().addFreshEntity(target);
        subject.setNoAi(false); subject.setTarget(target);
        LOG.info("SILVERFISH_QA_COMBAT distance={}", distance);
    }

    private static void camera(ServerPlayer player, double x, double y, double z) {
        double dx = -x, dz = -z, dy = 81.4 - (y + player.getEyeHeight());
        float yaw = (float) Math.toDegrees(Math.atan2(-dx, dz));
        float pitch = (float) -Math.toDegrees(Math.atan2(dy, Math.sqrt(dx * dx + dz * dz)));
        player.teleportTo(player.serverLevel(), x, y, z, yaw, pitch);
        player.getAbilities().flying = true; player.onUpdateAbilities();
    }

    @SubscribeEvent
    public static void renderTick(TickEvent.RenderTickEvent event) {
        if (event.phase != TickEvent.Phase.END) return;
        Minecraft mc = Minecraft.getInstance();
        String name;
        while ((name = captures.poll()) != null) {
            String file = (WIDTH_GAIT ? "silverfish-v07-" : "silverfish-v06-r2-") + name;
            Screenshot.grab(mc.gameDirectory, file, mc.getMainRenderTarget(),
                    message -> LOG.info("SILVERFISH_QA_CAPTURE {} {}", file, message.getString()));
        }
    }
}
