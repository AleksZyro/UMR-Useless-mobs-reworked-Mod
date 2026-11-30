package com.Momik.usless_mobs.worldgen;

import com.Momik.usless_mobs.Usless_mobs;
import java.util.Optional;
import net.minecraft.core.BlockPos;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.MobSpawnType;
import net.minecraft.world.level.WorldGenLevel;
import net.minecraft.world.level.levelgen.structure.BoundingBox;

/**
 * Places a structure's resident creature once, while the chunk that holds the spawn point is
 * decorated (the same way vanilla ocean monuments place their elder guardians).
 *
 * <p>The creature is looked up lazily by registry id. That keeps the structures compiling and
 * generating while {@code usless_mobs:giant_glow_squid} is still being built elsewhere: if the id
 * is not registered, nothing spawns and the structure is otherwise complete.</p>
 */
public final class StructureResidentSpawner {
    /** Home of the Giant Glow Squid: the Leviathan Grave in the Big Underwater Cave. */
    public static final ResourceLocation GIANT_GLOW_SQUID =
            ResourceLocation.tryBuild(Usless_mobs.MODID, "giant_glow_squid");

    private StructureResidentSpawner() {
    }

    /** Returns the registered entity type for {@code id}, or empty while it does not exist yet. */
    public static Optional<EntityType<?>> lookup(ResourceLocation id) {
        return EntityType.byString(id.toString());
    }

    /**
     * Spawns one persistent resident at {@code pos} if {@code pos} lies in the chunk being
     * post-processed. Returns true if an entity was added.
     */
    public static boolean spawnOnce(WorldGenLevel level, BoundingBox chunkBounds, ResourceLocation id,
                                    BlockPos pos, float yaw) {
        if (!chunkBounds.isInside(pos) || !level.getFluidState(pos).isSource()) {
            return false;
        }
        Optional<EntityType<?>> type = lookup(id);
        if (type.isEmpty()) {
            return false;
        }
        Entity entity = type.get().create(level.getLevel());
        if (entity == null) {
            return false;
        }
        entity.moveTo(pos.getX() + 0.5D, pos.getY() + 0.2D, pos.getZ() + 0.5D, yaw, 0.0F);
        if (entity instanceof Mob mob) {
            mob.setPersistenceRequired();
            mob.finalizeSpawn(level, level.getCurrentDifficultyAt(pos), MobSpawnType.STRUCTURE, null, null);
        }
        level.addFreshEntityWithPassengers(entity);
        return true;
    }
}
