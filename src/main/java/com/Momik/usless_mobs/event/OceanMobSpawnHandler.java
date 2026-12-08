package com.Momik.usless_mobs.event;

import com.Momik.usless_mobs.entity.CoralDrownedEntity;
import com.Momik.usless_mobs.Usless_mobs;
import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.tags.BlockTags;
import net.minecraft.tags.StructureTags;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.MobSpawnType;
import net.minecraft.world.entity.monster.Drowned;
import net.minecraft.world.level.LevelAccessor;
import net.minecraft.world.level.ServerLevelAccessor;
import net.minecraft.world.level.biome.Biomes;
import net.minecraftforge.event.entity.living.MobSpawnEvent;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.common.Mod;

/**
 * Coral Drowned: decided once, when a vanilla drowned spawns naturally (or with its chunk or structure). In a warm or
 * lukewarm ocean with living coral close by, 20 % of those spawns become a Coral Drowned; at an ocean ruin 8 %.
 * Anywhere else (rivers, cold seas, reefless warm water) the drowned stays vanilla. Loading a chunk again, re-joining
 * or naming a drowned never rolls again: the old roll on every EntityJoinLevelEvent (12 %, any water) is gone.
 */
@Mod.EventBusSubscriber(modid = Usless_mobs.MODID)
public final class OceanMobSpawnHandler {
    public static final float REEF_CHANCE = 0.20F;
    public static final float RUIN_CHANCE = 0.08F;
    /** Coral search box around the spawn: 6 blocks sideways, 4 up and down. */
    public static final int CORAL_RADIUS = 6;

    private OceanMobSpawnHandler() {
    }

    @SubscribeEvent
    public static void onFinalizeSpawn(MobSpawnEvent.FinalizeSpawn event) {
        if (!(event.getEntity() instanceof Drowned drowned) || drowned.getType() != EntityType.DROWNED || event.isSpawnCancelled()) {
            return;
        }
        MobSpawnType reason = event.getSpawnType();
        if (reason != MobSpawnType.NATURAL && reason != MobSpawnType.CHUNK_GENERATION && reason != MobSpawnType.STRUCTURE) {
            return;
        }
        ServerLevelAccessor level = event.getLevel();
        BlockPos pos = BlockPos.containing(event.getX(), event.getY(), event.getZ());
        float chance = coralChance(level, pos);
        if (chance <= 0.0F || level.getRandom().nextFloat() >= chance) {
            return;
        }
        CoralDrownedEntity coral = com.Momik.usless_mobs.registry.ModEntities.CORAL_DROWNED.get().create(level.getLevel());
        if (coral == null) {
            return;
        }
        coral.moveTo(event.getX(), event.getY(), event.getZ(), drowned.getYRot(), drowned.getXRot());
        coral.finalizeSpawn(level, event.getDifficulty(), reason, null, null);
        event.setSpawnCancelled(true);
        level.addFreshEntity(coral);
    }

    /** The share of drowned spawns at {@code pos} that become Coral Drowned (0 where the variant does not live). */
    public static float coralChance(ServerLevelAccessor level, BlockPos pos) {
        boolean warm = level.getBiome(pos).is(Biomes.WARM_OCEAN) || level.getBiome(pos).is(Biomes.LUKEWARM_OCEAN)
                || level.getBiome(pos).is(Biomes.DEEP_LUKEWARM_OCEAN);
        if (warm && coralNearby(level, pos)) {
            return REEF_CHANCE;
        }
        if (level instanceof ServerLevel server && server.structureManager().getStructureWithPieceAt(pos, StructureTags.OCEAN_RUIN).isValid()) {
            return RUIN_CHANCE;
        }
        return 0.0F;
    }

    public static boolean coralNearby(LevelAccessor level, BlockPos pos) {
        for (BlockPos p : BlockPos.betweenClosed(pos.offset(-CORAL_RADIUS, -4, -CORAL_RADIUS), pos.offset(CORAL_RADIUS, 4, CORAL_RADIUS))) {
            var state = level.getBlockState(p);
            if (state.is(BlockTags.CORAL_BLOCKS) || state.is(BlockTags.CORAL_PLANTS) || state.is(BlockTags.WALL_CORALS)) {
                return true;
            }
        }
        return false;
    }
}
