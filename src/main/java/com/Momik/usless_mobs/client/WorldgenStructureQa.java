package com.Momik.usless_mobs.client;

import com.Momik.usless_mobs.Usless_mobs;
import com.Momik.usless_mobs.worldgen.ModStructures;
import com.Momik.usless_mobs.worldgen.StructureResidentSpawner;
import com.mojang.datafixers.util.Pair;
import com.mojang.logging.LogUtils;
import java.util.ArrayList;
import java.util.List;
import java.util.Queue;
import java.util.concurrent.ConcurrentLinkedQueue;
import net.minecraft.client.Minecraft;
import net.minecraft.client.Screenshot;
import net.minecraft.client.gui.screens.TitleScreen;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Holder;
import net.minecraft.core.HolderSet;
import net.minecraft.core.SectionPos;
import net.minecraft.core.registries.Registries;
import net.minecraft.resources.ResourceKey;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.util.Mth;
import net.minecraft.world.Difficulty;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.level.GameRules;
import net.minecraft.world.level.GameType;
import net.minecraft.world.level.LevelSettings;
import net.minecraft.world.level.WorldDataConfiguration;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.chunk.ChunkStatus;
import net.minecraft.world.level.levelgen.WorldOptions;
import net.minecraft.world.level.levelgen.presets.WorldPresets;
import net.minecraft.world.level.levelgen.structure.BoundingBox;
import net.minecraft.world.level.levelgen.structure.Structure;
import net.minecraft.world.level.levelgen.structure.StructureStart;
import net.minecraft.world.phys.AABB;
import net.minecraftforge.api.distmarker.Dist;
import net.minecraftforge.event.TickEvent;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.common.Mod;
import net.minecraftforge.fml.loading.FMLEnvironment;
import org.slf4j.Logger;

/**
 * Development-only worldgen QA. Inactive in production and unless {@code -Dumr.qa.worldgen=<seed>}
 * is set. From the title screen it creates a fresh normal world with that seed (only
 * automatically enabled packs, so UMR Repath stays off), locates the UMR deep-ocean structures,
 * flies a spectator camera to each and captures {@code run/screenshots/umr-wgqa-<seed>-*.png}.
 * It also logs simple placement checks ({@code WGQA_} lines).
 */
@Mod.EventBusSubscriber(modid = Usless_mobs.MODID, value = Dist.CLIENT, bus = Mod.EventBusSubscriber.Bus.FORGE)
public final class WorldgenStructureQa {
    private static final Logger LOGGER = LogUtils.getLogger();
    private static final String SEED = System.getProperty("umr.qa.worldgen", "");
    private static final boolean EXIT = Boolean.getBoolean("umr.qa.exit");
    private static final int PER_STRUCTURE = Integer.getInteger("umr.qa.worldgenCount", 2);

    private record View(String name, double x, double y, double z, float yaw, float pitch, BlockPos focus) {
    }

    private static boolean created;
    private static int ticks;
    private static volatile List<View> plan;
    private static int index;
    private static int viewTick = -1;
    private static boolean teleported;
    private static final Queue<String> captures = new ConcurrentLinkedQueue<>();

    private WorldgenStructureQa() {
    }

    private static boolean enabled() {
        return !FMLEnvironment.production && !SEED.isBlank();
    }

    @SubscribeEvent
    public static void onClientTick(TickEvent.ClientTickEvent event) {
        if (!enabled() || event.phase != TickEvent.Phase.END) {
            return;
        }
        Minecraft mc = Minecraft.getInstance();
        if (!created) {
            if (mc.screen instanceof TitleScreen && mc.level == null) {
                created = true;
                createWorld(mc);
            }
            return;
        }
        MinecraftServer server = mc.getSingleplayerServer();
        if (mc.player == null || server == null) {
            return;
        }
        ticks++;
        if (ticks == 40) {
            mc.options.hideGui = true;
            mc.options.pauseOnLostFocus = false;
            server.execute(() -> plan = locateAll(server));
            return;
        }
        if (plan == null) {
            return;
        }
        if (index >= plan.size()) {
            if (index == plan.size()) {
                index++;
                LOGGER.info("WGQA_DONE seed={} views={}", SEED, plan.size());
                if (EXIT) {
                    mc.stop();
                }
            }
            return;
        }
        View view = plan.get(index);
        if (!teleported) {
            teleported = true;
            viewTick = ticks;
            server.execute(() -> teleport(server, view));
            return;
        }
        int waited = ticks - viewTick;
        BlockPos focus = view.focus();
        boolean loaded = mc.level != null && mc.level.getChunkSource().hasChunk(focus.getX() >> 4, focus.getZ() >> 4);
        boolean vision = mc.player.getWaterVision() >= 0.99F || !mc.player.isEyeInFluid(net.minecraft.tags.FluidTags.WATER);
        if ((loaded && vision && waited >= 140) || waited >= 900) {
            captures.add(view.name());
            if (view.name().endsWith("-end_a") || view.name().endsWith("-diag") || view.name().endsWith("-side")) {
                server.execute(() -> report(server.overworld(), view));
            }
            index++;
            teleported = false;
        }
    }

    @SubscribeEvent
    public static void onRenderTick(TickEvent.RenderTickEvent event) {
        if (!enabled() || event.phase != TickEvent.Phase.END) {
            return;
        }
        String name = captures.poll();
        if (name == null) {
            return;
        }
        Minecraft mc = Minecraft.getInstance();
        String file = "umr-wgqa-" + SEED + "-" + name + ".png";
        Screenshot.grab(mc.gameDirectory, file, mc.getMainRenderTarget(),
                message -> LOGGER.info("WGQA_CAPTURE file=screenshots/{}", file));
    }

    private static void createWorld(Minecraft mc) {
        long seed = Long.parseLong(SEED);
        String name = "umr-wgqa-" + SEED + "-" + (System.currentTimeMillis() / 1000L);
        LevelSettings settings = new LevelSettings(name, GameType.SPECTATOR, false, Difficulty.NORMAL, true,
                new GameRules(), WorldDataConfiguration.DEFAULT);
        LOGGER.info("WGQA_CREATE world={} seed={}", name, seed);
        mc.createWorldOpenFlows().createFreshLevel(name, settings, new WorldOptions(seed, true, false),
                WorldPresets::createNormalWorldDimensions);
    }

    // ---------------------------------------------------------------- server side

    private static List<View> locateAll(MinecraftServer server) {
        List<View> views = new ArrayList<>();
        ServerLevel level = server.overworld();
        LOGGER.info("WGQA_GLOW_SQUID registered={}",
                StructureResidentSpawner.lookup(StructureResidentSpawner.GIANT_GLOW_SQUID).isPresent());
        locate(level, ModStructures.SUNKEN_BONE_RUIN_KEY, views);
        locate(level, ModStructures.LEVIATHAN_GRAVE_KEY, views);
        locate(level, ModStructures.ANCIENT_WHALE_RUIN_KEY, views);
        LOGGER.info("WGQA_PLAN seed={} views={}", SEED, views.size());
        return views;
    }

    private static void locate(ServerLevel level, ResourceKey<Structure> key, List<View> views) {
        Holder<Structure> holder = level.registryAccess().registryOrThrow(Registries.STRUCTURE).getHolderOrThrow(key);
        List<BlockPos> found = new ArrayList<>();
        int[][] origins = {{0, 0}, {5000, 0}, {0, 5000}, {-5000, -2500}, {2500, -5000}};
        for (int[] o : origins) {
            if (found.size() >= PER_STRUCTURE) {
                break;
            }
            long began = System.nanoTime();
            Pair<BlockPos, Holder<Structure>> result = level.getChunkSource().getGenerator()
                    .findNearestMapStructure(level, HolderSet.direct(holder), new BlockPos(o[0], 0, o[1]), 160, false);
            long ms = (System.nanoTime() - began) / 1_000_000L;
            if (result == null) {
                LOGGER.info("WGQA_LOCATE structure={} origin={},{} result=none ms={}", key.location(), o[0], o[1], ms);
                continue;
            }
            BlockPos pos = result.getFirst();
            if (found.stream().anyMatch(p -> p.distManhattan(pos) < 64)) {
                continue;
            }
            found.add(pos);
            LOGGER.info("WGQA_LOCATE structure={} origin={},{} pos={} ms={}", key.location(), o[0], o[1], pos, ms);
            StructureStart start = level.structureManager().getStartForStructure(SectionPos.of(pos), holder.value(),
                    level.getChunk(pos.getX() >> 4, pos.getZ() >> 4, ChunkStatus.STRUCTURE_STARTS));
            if (start == null || !start.isValid()) {
                LOGGER.info("WGQA_START structure={} pos={} start=invalid", key.location(), pos);
                continue;
            }
            addViews(key, found.size(), start.getBoundingBox(), views);
        }
    }

    private static void addViews(ResourceKey<Structure> key, int n, BoundingBox bb, List<View> views) {
        String id = key.location().getPath() + "-" + n;
        int cx = (bb.minX() + bb.maxX()) / 2;
        int cz = (bb.minZ() + bb.maxZ()) / 2;
        if (key == ModStructures.SUNKEN_BONE_RUIN_KEY) {
            int floor = bb.minY() + 12;
            BlockPos focus = new BlockPos(cx, floor + 1, cz);
            views.add(look(id + "-diag", cx - 13, floor + 9, cz - 13, focus));
            views.add(look(id + "-low", cx + 15, floor + 4, cz + 7, focus));
            views.add(look(id + "-top", cx + 0.5D, Math.min(floor + 24, 58), cz + 1.5D, focus));
        } else if (key == ModStructures.LEVIATHAN_GRAVE_KEY) {
            int floor = bb.minY() + 6;
            boolean alongX = bb.getXSpan() >= bb.getZSpan();
            int hu = (alongX ? bb.getXSpan() : bb.getZSpan()) / 2 - 3;
            int hv = (alongX ? bb.getZSpan() : bb.getXSpan()) / 2 - 3;
            BlockPos focus = new BlockPos(cx, floor + 4, cz);
            int ea = (int) (hu * 0.86D);
            int sv = (int) (hv * 0.78D);
            views.add(look(id + "-end_a", cx + (alongX ? ea : 0), floor + 10, cz + (alongX ? 0 : ea), focus));
            views.add(look(id + "-end_b", cx - (alongX ? ea : 0), floor + 10, cz - (alongX ? 0 : ea), focus));
            views.add(look(id + "-side", cx + (alongX ? 0 : sv), floor + 9, cz + (alongX ? sv : 0), focus));
        } else {
            int floor = bb.minY() + 1;
            BlockPos focus = new BlockPos(cx, floor + 3, cz);
            views.add(look(id + "-diag", cx - 18, floor + 10, cz - 18, focus));
        }
        LOGGER.info("WGQA_BOUNDS id={} bb={}", id, bb);
    }

    private static View look(String name, double x, double y, double z, BlockPos focus) {
        double dx = focus.getX() + 0.5D - x;
        double dy = focus.getY() + 0.5D - (y + 1.62D);
        double dz = focus.getZ() + 0.5D - z;
        double horizontal = Math.sqrt(dx * dx + dz * dz);
        float yaw = (float) (Mth.atan2(dz, dx) * (180.0D / Math.PI)) - 90.0F;
        float pitch = horizontal < 0.5D ? 89.9F : (float) (-(Mth.atan2(dy, horizontal) * (180.0D / Math.PI)));
        return new View(name, x, y, z, yaw, pitch, focus);
    }

    private static void teleport(MinecraftServer server, View view) {
        ServerPlayer player = server.getPlayerList().getPlayers().get(0);
        ServerLevel level = server.overworld();
        player.setGameMode(GameType.SPECTATOR);
        player.addEffect(new MobEffectInstance(MobEffects.NIGHT_VISION, 20 * 60 * 30, 0, false, false));
        level.setDayTime(6000L);
        player.teleportTo(level, view.x(), view.y(), view.z(), view.yaw(), view.pitch());
    }

    private static void report(ServerLevel level, View view) {
        BlockPos f = view.focus();
        int air = 0;
        int water = 0;
        int bone = 0;
        int floating = 0;
        for (BlockPos pos : BlockPos.betweenClosed(f.offset(-14, -6, -10), f.offset(14, 10, 10))) {
            BlockState state = level.getBlockState(pos);
            if (state.isAir()) {
                air++;
            } else if (state.is(Blocks.WATER)) {
                water++;
            } else if (state.is(Blocks.BONE_BLOCK) || state.is(Blocks.CALCITE)) {
                bone++;
                int gap = 0;
                BlockPos below = pos.below();
                while (gap < 16 && level.getBlockState(below).is(Blocks.WATER)) {
                    gap++;
                    below = below.below();
                }
                if (gap >= 12) {
                    floating++;
                }
            }
        }
        int residents = 0;
        var type = StructureResidentSpawner.lookup(StructureResidentSpawner.GIANT_GLOW_SQUID);
        if (type.isPresent()) {
            for (Entity entity : level.getEntities((Entity) null, new AABB(f).inflate(48.0D), e -> e.getType() == type.get())) {
                residents++;
            }
        }
        LOGGER.info("WGQA_CHECK view={} focus={} air={} water={} boneOrCalcite={} floatingBone={} giantGlowSquid={}",
                view.name(), f, air, water, bone, floating, residents);
    }
}
