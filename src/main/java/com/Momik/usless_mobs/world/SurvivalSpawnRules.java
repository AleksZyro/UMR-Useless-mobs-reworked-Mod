package com.Momik.usless_mobs.world;

import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.tags.FluidTags;
import net.minecraft.util.RandomSource;
import net.minecraft.world.level.LevelAccessor;
import net.minecraft.world.level.ServerLevelAccessor;
import net.minecraft.world.level.block.Blocks;

/**
 * Placement conditions of the survival update (see docs/UMR_PFADE_UEBERSICHT.md, «Lebensräume»). All checks read
 * already loaded blocks around the spawn position or the saved {@link FeatureSites}; none loads or generates chunks,
 * and none runs per tick: Minecraft calls them only for a spawn attempt of that mob.
 */
public final class SurvivalSpawnRules {
    /** Golden slime chance for a natural blue slime spawn, and near a known slime cave. */
    public static final float GOLDEN_CHANCE = 0.06F;
    public static final float GOLDEN_CHANCE_SLIME_CAVE = 0.12F;
    public static final int SLIME_CAVE_RADIUS = 48;
    /** Ender slimes away from a known void shrine keep only this share of their spawn attempts. */
    public static final int VOID_SHRINE_RADIUS = 128;
    public static final float ENDER_SLIME_AWAY_FROM_SHRINE = 0.30F;

    private SurvivalSpawnRules() {}

    private static FeatureSites sites(LevelAccessor level) {
        if (level instanceof ServerLevelAccessor accessor) {
            ServerLevel server = accessor.getLevel();
            return server.getServer() == null ? null : FeatureSites.get(server.getServer());
        }
        return null;
    }

    public static boolean nearSite(LevelAccessor level, FeatureSites.Site site, BlockPos pos, int radius) {
        FeatureSites sites = sites(level);
        if (sites == null) {
            return false;
        }
        return sites.nearest(site, pos).map(p -> p.distSqr(pos) <= (double) radius * radius).orElse(false);
    }

    /** 6 % normally, 12 % within {@link #SLIME_CAVE_RADIUS} blocks of a recorded slime cave. */
    public static float goldenChance(LevelAccessor level, BlockPos pos) {
        return nearSite(level, FeatureSites.Site.SLIME_CAVE, pos, SLIME_CAVE_RADIUS) ? GOLDEN_CHANCE_SLIME_CAVE : GOLDEN_CHANCE;
    }

    /** Near a void shrine every attempt counts; elsewhere most are dropped, so the shrine is the place to search. */
    public static boolean enderSlimeLocation(LevelAccessor level, BlockPos pos, RandomSource random) {
        return nearSite(level, FeatureSites.Site.VOID_SHRINE, pos, VOID_SHRINE_RADIUS)
                || random.nextFloat() < ENDER_SLIME_AWAY_FROM_SHRINE;
    }

    /** Water from {@code below} to {@code above} blocks under the sea level: the living squid avoids the bright top layer. */
    public static boolean belowSurfaceLayer(LevelAccessor level, BlockPos pos, int below, int above) {
        int sea = level.getSeaLevel();
        return level.getFluidState(pos).is(FluidTags.WATER) && pos.getY() <= sea - below && pos.getY() >= sea - above;
    }

    /** The octopus hides near the floor: within three blocks below there is ground, seagrass or coral. */
    public static boolean nearSeaFloor(LevelAccessor level, BlockPos pos) {
        if (!level.getFluidState(pos).is(FluidTags.WATER) || pos.getY() >= level.getSeaLevel() - 1) {
            return false;
        }
        for (int dy = 1; dy <= 3; dy++) {
            BlockPos p = pos.below(dy);
            if (!level.getFluidState(p).is(FluidTags.WATER) || level.getBlockState(p).is(Blocks.SEAGRASS)
                    || level.getBlockState(p).is(Blocks.TALL_SEAGRASS)) {
                return true;
            }
        }
        return false;
    }

    /** At least {@code radius} water blocks in every horizontal direction: a lake, not a puddle. */
    public static boolean inLargeWater(LevelAccessor level, BlockPos pos, int radius) {
        return level.getFluidState(pos.east(radius)).is(FluidTags.WATER) && level.getFluidState(pos.west(radius)).is(FluidTags.WATER)
                && level.getFluidState(pos.north(radius)).is(FluidTags.WATER) && level.getFluidState(pos.south(radius)).is(FluidTags.WATER);
    }

    /** A large cave chamber: at least {@code height} air blocks straight above. */
    public static boolean tallChamber(LevelAccessor level, BlockPos pos, int height) {
        for (int dy = 0; dy < height; dy++) {
            if (!level.getBlockState(pos.above(dy)).isAir()) {
                return false;
            }
        }
        return true;
    }

    /** A cobweb within two blocks: a visible web nest (mineshafts, spun-in cave corners). */
    public static boolean nearCobweb(LevelAccessor level, BlockPos pos) {
        for (BlockPos p : BlockPos.betweenClosed(pos.offset(-2, -1, -2), pos.offset(2, 2, 2))) {
            if (level.getBlockState(p).is(Blocks.COBWEB)) {
                return true;
            }
        }
        return false;
    }
}
