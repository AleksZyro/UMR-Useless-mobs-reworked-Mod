package com.Momik.usless_mobs.world;

import com.Momik.usless_mobs.Usless_mobs;
import com.Momik.usless_mobs.registry.ModBlocks;
import com.Momik.usless_mobs.repath.RepathPack;
import com.mojang.datafixers.util.Pair;
import com.mojang.logging.LogUtils;
import java.util.ArrayList;
import java.util.List;
import java.util.function.Predicate;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Holder;
import net.minecraft.resources.ResourceKey;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.tags.BiomeTags;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.biome.Biome;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.chunk.LevelChunk;
import net.minecraft.world.level.chunk.LevelChunkSection;
import net.minecraft.world.level.levelgen.Heightmap;
import net.minecraftforge.event.TickEvent;
import net.minecraftforge.event.server.ServerStartedEvent;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.common.Mod;
import net.minecraftforge.fml.loading.FMLEnvironment;
import org.slf4j.Logger;

/**
 * Development-only feature QA on a dedicated server ({@code ./gradlew runServer -PumrQaFeatures=<tag>}, which starts
 * a fresh world). The UMR world features are features, not structures, so /locate cannot find them: this generates
 * chunks in a spiral (a few per tick, the watchdog stays calm), looks for each feature's signature block and logs
 * {@code FQA_} lines (Repath state, every find, chunks scanned, finds per 1000 chunks), then stops the server.
 */
@Mod.EventBusSubscriber(modid = Usless_mobs.MODID, bus = Mod.EventBusSubscriber.Bus.FORGE)
public final class FeatureQa {
    private static final Logger LOGGER = LogUtils.getLogger();
    private static final String TAG = System.getProperty("umr.qa.features", "");
    private static final int CHUNKS_PER_TICK = Integer.getInteger("umr.qa.featuresPerTick", 4);

    private record Target(String name, ResourceKey<Level> dimension, Predicate<Holder<Biome>> biome, int startX,
                          Predicate<BlockState> marker, int minY, int maxY, int budget, int wanted) {
    }

    private static final class Scan {
        final Target target;
        BlockPos centre;
        int index;
        int scanned;
        int land;
        int inBiome;
        final List<BlockPos> finds = new ArrayList<>();

        Scan(Target target) {
            this.target = target;
        }
    }

    private static List<Scan> scans;
    private static int current;
    private static MinecraftServer server;

    private FeatureQa() {
    }

    private static boolean enabled() {
        return !FMLEnvironment.production && !TAG.isBlank();
    }

    private static List<Target> targets() {
        return List.of(
                new Target("slime_cave", Level.OVERWORLD, b -> true, 0,
                        s -> s.is(ModBlocks.GOLDENER_SCHLEIMBLOCK.get()) || s.is(ModBlocks.BLAUER_SCHLEIMBLOCK.get()),
                        -64, 50, 3000, 6),
                new Target("living_grove", Level.OVERWORLD, b -> b.is(BiomeTags.IS_JUNGLE), 0,
                        s -> s.is(ModBlocks.LIVING_CRYSTAL_BLOCK.get()), 56, 320, 3000, 6),
                new Target("void_shrine", Level.END, b -> true, 1400,
                        s -> s.is(ModBlocks.VOID_FRAGMENT_BLOCK.get()), 0, 256, 6000, 6),
                new Target("celestial_spire", Level.END, b -> true, 1400,
                        s -> s.is(ModBlocks.CELESTIAL_AETHER_BLOCK.get()), 0, 256, 12000, 4));
    }

    @SubscribeEvent
    public static void onServerStarted(ServerStartedEvent event) {
        if (!enabled()) {
            return;
        }
        server = event.getServer();
        LOGGER.info("FQA_REPATH tag={} seed={} enabled={} selected={}", TAG, server.overworld().getSeed(),
                RepathPack.isEnabled(server), server.getPackRepository().getSelectedIds());
        scans = new ArrayList<>();
        for (Target t : targets()) {
            scans.add(new Scan(t));
        }
        current = 0;
    }

    @SubscribeEvent
    public static void onServerTick(TickEvent.ServerTickEvent event) {
        if (!enabled() || scans == null || event.phase != TickEvent.Phase.END) {
            return;
        }
        if (current >= scans.size()) {
            scans = null;
            LOGGER.info("FQA_DONE tag={}", TAG);
            server.halt(false);
            return;
        }
        Scan scan = scans.get(current);
        ServerLevel level = server.getLevel(scan.target.dimension());
        if (scan.centre == null) {
            scan.centre = centre(level, scan.target);
            LOGGER.info("FQA_START feature={} centre={}", scan.target.name(), scan.centre.toShortString());
        }
        for (int i = 0; i < CHUNKS_PER_TICK && !finished(scan); i++) {
            int[] offset = spiral(scan.index++);
            int cx = (scan.centre.getX() >> 4) + offset[0];
            int cz = (scan.centre.getZ() >> 4) + offset[1];
            LevelChunk chunk = level.getChunk(cx, cz);
            scan.scanned++;
            if (chunk.getHeight(Heightmap.Types.WORLD_SURFACE, 8, 8) > level.getMinBuildHeight() + 1) {
                scan.land++;
            }
            int sx = (cx << 4) + 8, sz = (cz << 4) + 8;
            if (scan.target.biome().test(level.getBiome(new BlockPos(sx, chunk.getHeight(Heightmap.Types.WORLD_SURFACE, 8, 8), sz)))) {
                scan.inBiome++;
            }
            BlockPos hit = find(chunk, scan.target);
            if (hit != null && scan.finds.stream().noneMatch(f -> f.distSqr(hit) < 32 * 32)) {
                scan.finds.add(hit);
                LOGGER.info("FQA_FIND feature={} pos={} biome={} after_chunks={}", scan.target.name(), hit.toShortString(),
                        level.getBiome(hit).unwrapKey().map(k -> k.location().toString()).orElse("?"), scan.scanned);
            }
        }
        if (finished(scan)) {
            double per1000 = scan.finds.size() * 1000.0D / Math.max(1, scan.scanned);
            BlockPos nearest = scan.finds.stream().min((a, b) -> Double.compare(a.distSqr(BlockPos.ZERO), b.distSqr(BlockPos.ZERO))).orElse(null);
            LOGGER.info("FQA_RESULT feature={} finds={} chunks={} land_chunks={} biome_chunks={} per_1000_chunks={} nearest_to_origin={}",
                    scan.target.name(), scan.finds.size(), scan.scanned, scan.land, scan.inBiome, String.format("%.2f", per1000),
                    nearest == null ? "none" : nearest.toShortString() + " (" + (int) Math.sqrt(nearest.distSqr(BlockPos.ZERO)) + " blocks)");
            current++;
        }
    }

    private static boolean finished(Scan scan) {
        return scan.finds.size() >= scan.target.wanted() || scan.scanned >= scan.target.budget();
    }

    private static BlockPos centre(ServerLevel level, Target target) {
        BlockPos start = new BlockPos(target.startX(), 64, 0);
        if (target.dimension() == Level.OVERWORLD && target.startX() == 0) {
            Pair<BlockPos, Holder<Biome>> biome = level.findClosestBiome3d(target.biome(), start, 6400, 32, 64);
            if (biome != null) {
                return biome.getFirst();
            }
            LOGGER.warn("FQA_NO_BIOME feature={}", target.name());
        }
        return start;
    }

    private static BlockPos find(LevelChunk chunk, Target target) {
        LevelChunkSection[] sections = chunk.getSections();
        for (int s = 0; s < sections.length; s++) {
            LevelChunkSection section = sections[s];
            if (section.hasOnlyAir() || !section.getStates().maybeHas(target.marker())) {
                continue;
            }
            int baseY = chunk.getSectionYFromSectionIndex(s) << 4;
            for (int y = 0; y < 16; y++) {
                int wy = baseY + y;
                if (wy < target.minY() || wy > target.maxY()) {
                    continue;
                }
                for (int x = 0; x < 16; x++) {
                    for (int z = 0; z < 16; z++) {
                        if (target.marker().test(section.getBlockState(x, y, z))) {
                            return new BlockPos(chunk.getPos().getMinBlockX() + x, wy, chunk.getPos().getMinBlockZ() + z);
                        }
                    }
                }
            }
        }
        return null;
    }

    /** Square spiral: 0 -> (0,0), then rings outwards. */
    private static int[] spiral(int n) {
        if (n == 0) {
            return new int[]{0, 0};
        }
        int ring = (int) Math.ceil((Math.sqrt(n + 1) - 1) / 2);
        int side = ring * 2;
        int max = (side + 1) * (side + 1) - 1;
        int d = max - n;
        if (d < side) return new int[]{ring - d, ring};
        d -= side;
        if (d < side) return new int[]{-ring, ring - d};
        d -= side;
        if (d < side) return new int[]{-ring + d, -ring};
        d -= side;
        return new int[]{ring, -ring + d};
    }
}
