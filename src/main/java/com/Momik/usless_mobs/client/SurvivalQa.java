package com.Momik.usless_mobs.client;

import com.Momik.usless_mobs.Usless_mobs;
import com.Momik.usless_mobs.entity.HelpingAllayEntity;
import com.Momik.usless_mobs.registry.ModEntities;
import com.Momik.usless_mobs.registry.ModItems;
import com.mojang.logging.LogUtils;
import java.util.ArrayDeque;
import java.util.ArrayList;
import java.util.List;
import java.util.Queue;
import net.minecraft.client.Minecraft;
import net.minecraft.client.Screenshot;
import net.minecraft.core.BlockPos;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.MobSpawnType;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.GameType;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.phys.Vec3;
import net.minecraftforge.api.distmarker.Dist;
import net.minecraftforge.event.TickEvent;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.common.Mod;
import net.minecraftforge.fml.loading.FMLEnvironment;
import org.slf4j.Logger;

/**
 * Development-only client QA for the survival update ({@code -Dumr.qa.survival=true}, never in production). In a
 * disposable QA world it stages: the helping allay's three time stages, a thrown web net (flight, hit, held), a ritual
 * refusal in the action bar, the root spirit's healing patch, a corrupted host's warning and the compass upgrade
 * message, and saves {@code run/screenshots/umr-svqa-<scene>.png}.
 */
@Mod.EventBusSubscriber(modid = Usless_mobs.MODID, value = Dist.CLIENT, bus = Mod.EventBusSubscriber.Bus.FORGE)
public final class SurvivalQa {
    private static final Logger LOGGER = LogUtils.getLogger();
    private static final boolean ENABLED = !FMLEnvironment.production && Boolean.getBoolean("umr.qa.survival");
    private static final boolean EXIT = Boolean.getBoolean("umr.qa.exit");
    private static final Queue<String> captures = new ArrayDeque<>();
    private static final List<Entity> props = new ArrayList<>();
    private static int ticks;
    private static BlockPos base;
    private static LivingEntity netTarget;

    private SurvivalQa() {}

    @SubscribeEvent
    public static void onClientTick(TickEvent.ClientTickEvent event) {
        if (!ENABLED || event.phase != TickEvent.Phase.END) return;
        Minecraft mc = Minecraft.getInstance();
        MinecraftServer server = mc.getSingleplayerServer();
        if (mc.player == null || server == null) return;
        ticks++;
        try {
            switch (ticks) {
                case 60 -> server.execute(() -> setup(server));
                case 80 -> { mc.options.hideGui = true; server.execute(() -> allays(server)); }
                case 130 -> {
                    capture("allay_stages");
                    for (Entity e : mc.level.entitiesForRendering()) {
                        if (e instanceof HelpingAllayEntity allay) {
                            LOGGER.info("SVQA_ALLAY_CLIENT x={} until={} now={} stage={}", Math.round(allay.getX()), allay.supportUntil(),
                                    mc.level.getGameTime(), HelpingAllayEntity.supportStage(allay.supportUntil() - mc.level.getGameTime()));
                        }
                    }
                }
                case 137 -> capture("allay_stages_b");
                case 150 -> server.execute(() -> { clear(); webNet(server); });
                case 154 -> capture("web_net_flight");
                case 166 -> {
                    capture("web_net_hit");
                    server.execute(() -> LOGGER.info("SVQA_WEB_NET zombieSlowness={}", netTarget == null ? null
                            : netTarget.getEffect(net.minecraft.world.effect.MobEffects.MOVEMENT_SLOWDOWN)));
                }
                case 180 -> { mc.options.hideGui = false; server.execute(() -> { clear(); holdNet(server); }); }
                case 200 -> capture("web_net_hand");
                case 210 -> server.execute(() -> ritualRefusal(server));
                case 216 -> capture("ritual_refusal");
                case 240 -> { mc.options.hideGui = true; server.execute(() -> healPatch(server)); }
                case 262 -> capture("heal_patch");
                case 280 -> server.execute(() -> hostWarning(server));
                case 284 -> capture("host_warning");
                case 300 -> { mc.options.hideGui = false; server.execute(() -> compassUpgrade(server)); }
                case 306 -> capture("compass_upgrade");
                case 316 -> server.execute(() -> lordStep(server, 0));
                case 324 -> server.execute(() -> lordStep(server, 1));
                case 332 -> server.execute(() -> lordStep(server, 2));
                case 340 -> {
                    LOGGER.info("SVQA_DONE");
                    if (EXIT) mc.stop();
                }
                default -> { }
            }
        } catch (RuntimeException exception) {
            LOGGER.error("SVQA_FAILED tick={}", ticks, exception);
            if (EXIT) mc.stop();
        }
    }

    @SubscribeEvent
    public static void onRenderTick(TickEvent.RenderTickEvent event) {
        if (!ENABLED || event.phase != TickEvent.Phase.END) return;
        String name = captures.poll();
        if (name == null) return;
        Minecraft mc = Minecraft.getInstance();
        String file = "umr-svqa-" + name + ".png";
        Screenshot.grab(mc.gameDirectory, file, mc.getMainRenderTarget(), message -> LOGGER.info("SVQA_CAPTURE file=screenshots/{}", file));
    }

    private static void capture(String name) {
        captures.add(name);
    }

    private static ServerPlayer player(MinecraftServer server) {
        return server.getPlayerList().getPlayers().get(0);
    }

    /** Camera: stand at {@code eye} and look at {@code target}. */
    private static void look(ServerPlayer player, Vec3 eye, Vec3 target) {
        Vec3 d = target.subtract(eye);
        float yaw = (float) Math.toDegrees(Math.atan2(-d.x, d.z));
        float pitch = (float) Math.toDegrees(-Math.atan2(d.y, Math.hypot(d.x, d.z)));
        player.connection.teleport(eye.x, eye.y - player.getEyeHeight(), eye.z, yaw, pitch);
    }

    private static Vec3 at(double x, double y, double z) {
        return Vec3.atBottomCenterOf(base).add(x, y, z);
    }

    private static void clear() {
        props.forEach(Entity::discard);
        props.clear();
    }

    private static void setup(MinecraftServer server) {
        ServerPlayer player = player(server);
        ServerLevel level = player.serverLevel();
        level.setDayTime(6000);
        level.setWeatherParameters(6000, 0, false, false);
        player.setGameMode(GameType.CREATIVE);
        base = BlockPos.containing(player.getX(), 200, player.getZ());
        for (int x = -8; x <= 8; x++) for (int z = -8; z <= 12; z++) {
            level.setBlockAndUpdate(base.offset(x, -1, z), Blocks.SMOOTH_STONE.defaultBlockState());
            for (int y = 0; y < 6; y++) level.setBlockAndUpdate(base.offset(x, y, z), Blocks.AIR.defaultBlockState());
        }
        look(player, at(0, 1.6, -2), at(0, 1.0, 4));
        LOGGER.info("SVQA_SETUP base={}", base);
    }

    private static <T extends Mob> T spawn(ServerLevel level, EntityType<T> type, Vec3 pos) {
        T mob = type.create(level);
        mob.moveTo(pos.x, pos.y, pos.z, 180.0F, 0.0F);
        mob.finalizeSpawn(level, level.getCurrentDifficultyAt(BlockPos.containing(pos)), MobSpawnType.COMMAND, null, null);
        mob.setNoAi(true);
        mob.setPersistenceRequired();
        level.addFreshEntity(mob);
        props.add(mob);
        return mob;
    }

    /** Three helping allays: 8 minutes (strong), 2 minutes (fading), 30 seconds (ending). */
    private static void allays(MinecraftServer server) {
        ServerPlayer player = player(server);
        ServerLevel level = player.serverLevel();
        long now = level.getGameTime();
        long[] left = {8 * 60 * 20, 2 * 60 * 20, 30 * 20};
        for (int i = 0; i < 3; i++) {
            HelpingAllayEntity allay = spawn(level, ModEntities.HELPING_ALLAY.get(), at(-2.5 + i * 2.5, 1.2, 3));
            allay.setNoGravity(true);
            allay.bind(player.getUUID(), now + left[i]);
        }
        look(player, at(0, 1.7, 0.6), at(0, 1.5, 3));
        LOGGER.info("SVQA_ALLAYS stages={}", java.util.Arrays.stream(left).mapToObj(t -> HelpingAllayEntity.supportStage(t).name()).toList());
    }

    private static void webNet(MinecraftServer server) {
        ServerPlayer player = player(server);
        ServerLevel level = player.serverLevel();
        LivingEntity zombie = spawn(level, EntityType.ZOMBIE, at(0, 0, 7));
        look(player, at(0, 1.62, 0), at(0, 1.3, 7));
        player.setItemInHand(InteractionHand.MAIN_HAND, new ItemStack(ModItems.WEB_NET.get(), 4));
        ModItems.WEB_NET.get().use(level, player, InteractionHand.MAIN_HAND);
        netTarget = zombie;
    }

    private static void holdNet(MinecraftServer server) {
        ServerPlayer player = player(server);
        player.setItemInHand(InteractionHand.MAIN_HAND, new ItemStack(ModItems.WEB_NET.get(), 4));
        player.getInventory().selected = 0;
        player.getInventory().setItem(0, new ItemStack(ModItems.WEB_NET.get(), 4));
        look(player, at(0, 1.62, 0), at(0, 0.0, 6));
    }

    private static void ritualRefusal(MinecraftServer server) {
        ServerPlayer player = player(server);
        ServerLevel level = player.serverLevel();
        BlockPos pool = base.offset(0, -1, 4);
        level.setBlockAndUpdate(pool, Blocks.WATER.defaultBlockState());
        com.Momik.usless_mobs.item.KrakenCallItem.summon(level, pool, player, false);
        LOGGER.info("SVQA_RITUAL refusal={}", com.Momik.usless_mobs.ritual.BossRitual.lastFailure);
    }

    private static void healPatch(MinecraftServer server) {
        ServerPlayer player = player(server);
        ServerLevel level = player.serverLevel();
        level.setBlockAndUpdate(base.offset(0, -1, 4), Blocks.SMOOTH_STONE.defaultBlockState());
        LivingEntity spirit = spawn(level, ModEntities.ROOT_SPIRIT.get(), at(0, 0.2, 4));
        spirit.hurt(level.damageSources().playerAttack(player), 1000.0F);
        look(player, at(0, 2.6, 0.5), at(0, 0.2, 4));
        LOGGER.info("SVQA_HEAL clouds={}", level.getEntitiesOfClass(net.minecraft.world.entity.AreaEffectCloud.class,
                new net.minecraft.world.phys.AABB(at(0, 0, 4), at(0, 0, 4)).inflate(3)).size());
    }

    private static void hostWarning(MinecraftServer server) {
        ServerPlayer player = player(server);
        ServerLevel level = player.serverLevel();
        BlockPos host = base.offset(0, 0, 3);
        level.setBlockAndUpdate(host, Blocks.INFESTED_STONE.defaultBlockState());
        net.mysith.silverfish.CorruptedSilverfishTracker.reveal(level, host, false);
        look(player, at(0, 1.4, 0.5), at(0, 0.5, 3));
    }

    private static void compassUpgrade(MinecraftServer server) {
        ServerPlayer player = player(server);
        look(player, at(0, 1.62, 0), at(0, 1.0, 6));
        player.setGameMode(GameType.SURVIVAL);
        player.setItemInHand(InteractionHand.OFF_HAND, new ItemStack(ModItems.SITE_COMPASS.get()));
        player.setItemInHand(InteractionHand.MAIN_HAND, new ItemStack(ModItems.GIANT_INK_HEART.get()));
        ModItems.GIANT_INK_HEART.get().use(player.serverLevel(), player, InteractionHand.MAIN_HAND);
        LOGGER.info("SVQA_COMPASS upgraded={}", com.Momik.usless_mobs.item.SiteCompassItem.findsWhaleRuins(player.getOffhandItem()));
    }

    /**
     * "Lord of the Deep" with the real player: one trophy is not enough, the second grants it. The inventory trigger
     * runs when the server syncs the inventory (next tick), so each check comes a few ticks after the item.
     */
    private static void lordStep(MinecraftServer server, int step) {
        ServerPlayer player = player(server);
        var advancement = server.getAdvancements().getAdvancement(new net.minecraft.resources.ResourceLocation(Usless_mobs.MODID, "wilds/lord_of_the_deep"));
        boolean done = player.getAdvancements().getOrStartProgress(advancement).isDone();
        switch (step) {
            case 0 -> {
                player.getInventory().clearContent();
                player.getInventory().add(new ItemStack(ModItems.GIANT_GLOW_SQUID_TROPHY.get()));
            }
            case 1 -> {
                LOGGER.info("SVQA_LORD glow_trophy_only done={}", done);
                player.getInventory().add(new ItemStack(ModItems.GIANT_SQUID_TROPHY.get()));
            }
            default -> LOGGER.info("SVQA_LORD both_trophies done={}", done);
        }
    }
}
