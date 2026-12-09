package com.Momik.usless_mobs.world;

import com.Momik.usless_mobs.Usless_mobs;
import com.Momik.usless_mobs.registry.ModBlocks;
import java.util.ArrayList;
import java.util.EnumMap;
import java.util.List;
import java.util.Locale;
import java.util.Map;
import java.util.Optional;
import java.util.Queue;
import java.util.concurrent.ConcurrentLinkedQueue;
import java.util.function.Predicate;
import net.minecraft.core.BlockPos;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.resources.ResourceKey;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.level.ChunkPos;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.WorldGenLevel;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.chunk.LevelChunk;
import net.minecraft.world.level.chunk.LevelChunkSection;
import net.minecraft.world.level.saveddata.SavedData;
import net.minecraftforge.event.TickEvent;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.common.Mod;

/**
 * Where the UMR world features stand. They are features, not structures, so the game keeps no record and /locate
 * cannot find them: every successful placement reports itself here ({@link #record}, called on a worldgen thread,
 * queued and stored on the server thread), and chunks generated before this index existed are scanned for the
 * feature's signature block when the Ortskompass looks around ({@link #backfill}). Saved with the overworld.
 */
@Mod.EventBusSubscriber(modid = Usless_mobs.MODID, bus = Mod.EventBusSubscriber.Bus.FORGE)
public final class FeatureSites extends SavedData {
    public static final String DATA_NAME = "usless_mobs_feature_sites";
    public static final int MERGE_DISTANCE = 32;
    private static final int MAX_PER_SITE = 4096;

    public enum Site {
        SLIME_CAVE(Level.OVERWORLD, -64, 50),
        LIVING_GROVE(Level.OVERWORLD, 56, 320),
        VOID_SHRINE(Level.END, 0, 256),
        CELESTIAL_SPIRE(Level.END, 0, 256),
        /** Ancient whale ruins (a structure): only for a site compass upgraded with a Giant Ink Heart. */
        WHALE_RUIN(Level.OVERWORLD, -64, 320);

        public final ResourceKey<Level> dimension;
        final int minY;
        final int maxY;

        Site(ResourceKey<Level> dimension, int minY, int maxY) {
            this.dimension = dimension;
            this.minY = minY;
            this.maxY = maxY;
        }

        public String key() {
            return name().toLowerCase(Locale.ROOT);
        }

        public String translationKey() {
            return "site.usless_mobs." + key();
        }

        /** The block only this feature places naturally in its dimension and height band. */
        Predicate<BlockState> marker() {
            return switch (this) {
                case SLIME_CAVE -> s -> s.is(ModBlocks.GOLDENER_SCHLEIMBLOCK.get()) || s.is(ModBlocks.BLAUER_SCHLEIMBLOCK.get());
                case LIVING_GROVE -> s -> s.is(ModBlocks.LIVING_CRYSTAL_BLOCK.get());
                case VOID_SHRINE -> s -> s.is(ModBlocks.VOID_FRAGMENT_BLOCK.get());
                case CELESTIAL_SPIRE -> s -> s.is(ModBlocks.CELESTIAL_AETHER_BLOCK.get());
                case WHALE_RUIN -> s -> false;   // found through the chunks' structure references, see backfill
            };
        }

        public Site next() {
            return next(false);
        }

        /** The next site to point at; whale ruins only with the ink heart upgrade. */
        public Site next(boolean whaleRuins) {
            Site next = values()[(ordinal() + 1) % values().length];
            return next == WHALE_RUIN && !whaleRuins ? values()[0] : next;
        }
    }

    private record Pending(ResourceKey<Level> dimension, Site site, BlockPos pos) {
    }

    private static final Queue<Pending> PENDING = new ConcurrentLinkedQueue<>();

    private final Map<Site, List<BlockPos>> sites = new EnumMap<>(Site.class);

    public FeatureSites() {
        for (Site site : Site.values()) {
            sites.put(site, new ArrayList<>());
        }
    }

    /** From a feature's place(): safe on worldgen threads, stored on the next server tick. */
    public static void record(WorldGenLevel level, Site site, BlockPos pos) {
        PENDING.add(new Pending(level.getLevel().dimension(), site, pos.immutable()));
    }

    public static FeatureSites get(MinecraftServer server) {
        FeatureSites data = server.overworld().getDataStorage().computeIfAbsent(FeatureSites::load, FeatureSites::new, DATA_NAME);
        Pending pending;
        while ((pending = PENDING.poll()) != null) {
            if (pending.dimension() == pending.site().dimension) {
                data.add(pending.site(), pending.pos());
            }
        }
        return data;
    }

    @SubscribeEvent
    public static void onServerTick(TickEvent.ServerTickEvent event) {
        if (event.phase == TickEvent.Phase.END && !PENDING.isEmpty() && event.getServer().getTickCount() % 20 == 0) {
            get(event.getServer());
        }
    }

    public boolean add(Site site, BlockPos pos) {
        List<BlockPos> list = sites.get(site);
        long merge = (long) MERGE_DISTANCE * MERGE_DISTANCE;
        for (BlockPos known : list) {
            if (known.distSqr(pos) < merge) {
                return false;
            }
        }
        if (list.size() >= MAX_PER_SITE) {
            return false;
        }
        list.add(pos.immutable());
        setDirty();
        return true;
    }

    public int count(Site site) {
        return sites.get(site).size();
    }

    public Optional<BlockPos> nearest(Site site, BlockPos from) {
        BlockPos best = null;
        double bestDistance = Double.MAX_VALUE;
        for (BlockPos pos : sites.get(site)) {
            double dx = pos.getX() - from.getX();
            double dz = pos.getZ() - from.getZ();
            double d = dx * dx + dz * dz;
            if (d < bestDistance) {
                bestDistance = d;
                best = pos;
            }
        }
        return Optional.ofNullable(best);
    }

    /** Looks for the site's signature block in the chunks already loaded around the centre (older chunks). */
    public int backfill(ServerLevel level, Site site, ChunkPos centre, int radius) {
        if (level.dimension() != site.dimension) {
            return 0;
        }
        int found = 0;
        if (site == Site.WHALE_RUIN) {
            return backfillWhaleRuins(level, centre, radius);
        }
        Predicate<BlockState> marker = site.marker();
        for (int cx = centre.x - radius; cx <= centre.x + radius; cx++) {
            for (int cz = centre.z - radius; cz <= centre.z + radius; cz++) {
                LevelChunk chunk = level.getChunkSource().getChunkNow(cx, cz);
                if (chunk == null) {
                    continue;
                }
                BlockPos hit = find(chunk, site, marker);
                if (hit != null && add(site, hit)) {
                    found++;
                }
            }
        }
        return found;
    }

    /** Whale ruins in loaded chunks, from the structure references every chunk keeps (no generation, no loading). */
    private int backfillWhaleRuins(ServerLevel level, ChunkPos centre, int radius) {
        var registry = level.registryAccess().registryOrThrow(net.minecraft.core.registries.Registries.STRUCTURE);
        net.minecraft.world.level.levelgen.structure.Structure ruin = registry.get(com.Momik.usless_mobs.worldgen.ModStructures.ANCIENT_WHALE_RUIN_KEY);
        if (ruin == null) {
            return 0;
        }
        int found = 0;
        for (int cx = centre.x - radius; cx <= centre.x + radius; cx++) {
            for (int cz = centre.z - radius; cz <= centre.z + radius; cz++) {
                LevelChunk chunk = level.getChunkSource().getChunkNow(cx, cz);
                if (chunk == null) {
                    continue;
                }
                var starts = chunk.getReferencesForStructure(ruin);
                if (starts == null) {
                    continue;
                }
                for (long start : starts) {
                    ChunkPos startChunk = new ChunkPos(start);
                    if (add(Site.WHALE_RUIN, new BlockPos(startChunk.getMiddleBlockX(), level.getSeaLevel() - 20, startChunk.getMiddleBlockZ()))) {
                        found++;
                    }
                }
            }
        }
        return found;
    }

    private static BlockPos find(LevelChunk chunk, Site site, Predicate<BlockState> marker) {
        LevelChunkSection[] sections = chunk.getSections();
        for (int s = 0; s < sections.length; s++) {
            LevelChunkSection section = sections[s];
            if (section.hasOnlyAir() || !section.getStates().maybeHas(marker)) {
                continue;
            }
            int baseY = chunk.getSectionYFromSectionIndex(s) << 4;
            for (int y = 0; y < 16; y++) {
                int wy = baseY + y;
                if (wy < site.minY || wy > site.maxY) {
                    continue;
                }
                for (int x = 0; x < 16; x++) {
                    for (int z = 0; z < 16; z++) {
                        if (marker.test(section.getBlockState(x, y, z))) {
                            return new BlockPos(chunk.getPos().getMinBlockX() + x, wy, chunk.getPos().getMinBlockZ() + z);
                        }
                    }
                }
            }
        }
        return null;
    }

    public static FeatureSites load(CompoundTag tag) {
        FeatureSites data = new FeatureSites();
        for (Site site : Site.values()) {
            for (long packed : tag.getLongArray(site.key())) {
                data.sites.get(site).add(BlockPos.of(packed));
            }
        }
        return data;
    }

    @Override
    public CompoundTag save(CompoundTag tag) {
        for (Site site : Site.values()) {
            tag.putLongArray(site.key(), sites.get(site).stream().mapToLong(BlockPos::asLong).toArray());
        }
        return tag;
    }
}
