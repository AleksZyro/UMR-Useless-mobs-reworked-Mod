package com.Momik.usless_mobs.client;

import com.Momik.usless_mobs.Usless_mobs;
import com.mojang.logging.LogUtils;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import net.minecraft.client.Minecraft;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Holder;
import net.minecraft.resources.ResourceKey;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.Difficulty;
import net.minecraft.world.entity.MobSpawnType;
import net.minecraft.world.level.GameRules;
import net.minecraft.world.level.GameType;
import net.minecraft.world.level.biome.Biome;
import net.minecraft.world.level.biome.Biomes;
import net.minecraft.world.level.levelgen.Heightmap;
import net.minecraftforge.api.distmarker.Dist;
import net.minecraftforge.event.TickEvent;
import net.minecraftforge.event.entity.living.MobSpawnEvent;
import net.minecraftforge.eventbus.api.EventPriority;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.common.Mod;
import net.minecraftforge.fml.loading.FMLEnvironment;
import net.minecraftforge.registries.ForgeRegistries;
import org.slf4j.Logger;

/**
 * Development-only spawn measurement ({@code -Dumr.qa.spawnmeasure=true}, never in production). In a disposable copy of
 * a world it visits four habitats one after another (swamp at night, ocean, desert at night, dripstone caves), stands
 * there for {@link #WINDOW} ticks as a creative player and counts every natural spawn (MobSpawnEvent.FinalizeSpawn with
 * reason NATURAL, not cancelled) within 128 blocks: number per type, group sizes and the tick of the first one. Lines:
 * {@code SPAWNQA seed=.. site=.. type=.. spawns=.. first=..}. This measures real spawning of the running game, but a
 * standing player, not a searching one.
 */
@Mod.EventBusSubscriber(modid = Usless_mobs.MODID, value = Dist.CLIENT, bus = Mod.EventBusSubscriber.Bus.FORGE)
public final class SpawnMeasureQa {
    private static final Logger LOGGER = LogUtils.getLogger();
    private static final boolean ENABLED = !FMLEnvironment.production && Boolean.getBoolean("umr.qa.spawnmeasure");
    private static final boolean EXIT = Boolean.getBoolean("umr.qa.exit");
    public static final int SETTLE = 200;
    public static final int WINDOW = 3000;

    record Site(String name, ResourceKey<Biome> biome, boolean night, boolean underground) {}

    /** Optional: only the sites whose name contains this text ({@code -Dumr.qa.spawnmeasure.only=dripstone}). */
    private static final String ONLY = System.getProperty("umr.qa.spawnmeasure.only", "");
    private static final List<Site> ALL_SITES = List.of(
            new Site("swamp_night", Biomes.SWAMP, true, false),
            new Site("ocean", Biomes.WARM_OCEAN, false, false),
            new Site("desert_night", Biomes.DESERT, true, false),
            new Site("dripstone_caves", Biomes.DRIPSTONE_CAVES, false, true));
    private static final List<Site> SITES = ALL_SITES.stream().filter(s -> ONLY.isEmpty() || s.name().contains(ONLY)).toList();
    private static final Map<String, int[]> placement = new LinkedHashMap<>();   // type -> {checks, passed}

    private static int ticks;
    private static int siteIndex = -1;
    private static int siteStart;
    private static volatile boolean measuring;
    private static BlockPos origin;
    private static long measureStartTick;
    private static final Map<String, int[]> counts = new LinkedHashMap<>();   // type -> {spawns, first tick}

    private SpawnMeasureQa() {}

    @SubscribeEvent
    public static void onClientTick(TickEvent.ClientTickEvent event) {
        if (!ENABLED || event.phase != TickEvent.Phase.END) return;
        Minecraft mc = Minecraft.getInstance();
        MinecraftServer server = mc.getSingleplayerServer();
        if (mc.player == null || server == null) return;
        ticks++;
        if (ticks < 60) return;
        if (siteIndex < 0 || ticks - siteStart >= SETTLE + WINDOW) {
            if (siteIndex >= 0) {
                int finished = siteIndex;
                server.execute(() -> report(server, SITES.get(finished)));
            }
            siteIndex++;
            siteStart = ticks;
            if (siteIndex >= SITES.size()) {
                LOGGER.info("SPAWNQA_DONE");
                if (EXIT) mc.stop();
                siteIndex = Integer.MAX_VALUE / 2;
                return;
            }
            Site site = SITES.get(siteIndex);
            server.execute(() -> visit(server, site));
        } else if (ticks - siteStart == SETTLE) {
            server.execute(() -> {
                counts.clear();
                measuring = true;
                measureStartTick = server.overworld().getGameTime();
            });
        }
    }

    private static void visit(MinecraftServer server, Site site) {
        measuring = false;
        ServerPlayer player = server.getPlayerList().getPlayers().get(0);
        ServerLevel level = server.overworld();
        level.getGameRules().getRule(GameRules.RULE_DOMOBSPAWNING).set(true, server);
        level.getGameRules().getRule(GameRules.RULE_DAYLIGHT).set(false, server);
        server.setDifficulty(Difficulty.NORMAL, true);
        player.setGameMode(GameType.CREATIVE);
        level.setDayTime(site.night() ? 18000 : 6000);
        var found = level.findClosestBiome3d(b -> b.is(site.biome()), player.blockPosition(), 6400, 32, 64);
        if (found == null) {
            LOGGER.info("SPAWNQA seed={} site={} not_found", level.getSeed(), site.name());
            origin = null;
            return;
        }
        BlockPos at = found.getFirst();
        int y = site.underground() ? at.getY() : level.getChunk(at).getHeight(Heightmap.Types.MOTION_BLOCKING, at.getX() & 15, at.getZ() & 15) + 2;
        origin = new BlockPos(at.getX(), y, at.getZ());
        player.teleportTo(level, origin.getX() + 0.5D, origin.getY(), origin.getZ() + 0.5D, 0.0F, 30.0F);
        player.getAbilities().flying = true;
        player.onUpdateAbilities();
        LOGGER.info("SPAWNQA seed={} site={} at={}", level.getSeed(), site.name(), origin.toShortString());
    }

    @SubscribeEvent(priority = EventPriority.LOWEST)
    public static void onFinalizeSpawn(MobSpawnEvent.FinalizeSpawn event) {
        if (!ENABLED || !measuring || origin == null || event.isSpawnCancelled() || event.getSpawnType() != MobSpawnType.NATURAL) return;
        if (origin.distSqr(BlockPos.containing(event.getX(), event.getY(), event.getZ())) > 128 * 128) return;
        String type = String.valueOf(ForgeRegistries.ENTITY_TYPES.getKey(event.getEntity().getType()));
        int[] c = counts.computeIfAbsent(type, k -> new int[]{0, -1});
        c[0]++;
        if (c[1] < 0) c[1] = (int) (event.getLevel().getLevel().getGameTime() - measureStartTick);
    }

    /** Placement checks of UMR mobs during the window: did the spawner even try them, and how often did the rule pass? */
    @SubscribeEvent
    public static void onPlacementCheck(MobSpawnEvent.SpawnPlacementCheck event) {
        if (!ENABLED || !measuring || event.getSpawnType() != MobSpawnType.NATURAL) return;
        var id = ForgeRegistries.ENTITY_TYPES.getKey(event.getEntityType());
        if (id == null || !Usless_mobs.MODID.equals(id.getNamespace())) return;
        int[] c = placement.computeIfAbsent(id.toString(), k -> new int[2]);
        c[0]++;
        if (event.getDefaultResult()) c[1]++;
    }

    private static void report(MinecraftServer server, Site site) {
        placement.forEach((type, c) -> LOGGER.info("SPAWNQA_PLACEMENT site={} type={} checks={} passed={}", site.name(), type, c[0], c[1]));
        placement.clear();
        measuring = false;
        long seed = server.overworld().getSeed();
        if (origin == null) return;
        if (counts.isEmpty()) {
            LOGGER.info("SPAWNQA seed={} site={} window={} spawns=0", seed, site.name(), WINDOW);
        }
        counts.forEach((type, c) -> LOGGER.info("SPAWNQA seed={} site={} window={} type={} spawns={} first={}",
                seed, site.name(), WINDOW, type, c[0], c[1]));
    }
}
