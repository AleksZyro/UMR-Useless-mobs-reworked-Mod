package com.Momik.usless_mobs.ritual;

import com.Momik.usless_mobs.registry.ModEntities;
import java.util.List;
import net.minecraft.ChatFormatting;
import net.minecraft.core.BlockPos;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.tags.FluidTags;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.LightLayer;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;
import org.jetbrains.annotations.Nullable;

/**
 * Shared server-side checks for the seven boss summonings (King Slime, Silverfish Queen, Living Warden, Witch Boss,
 * Void Reaper, Giant Squid, Giant Glow Squid). Every summoner runs its checks first and only consumes offerings after
 * the boss was really added to the world, so a refused ritual never costs anything.
 *
 * <p>Concurrency: the server handles item uses one after another on the server thread, and a summoned boss is in the
 * level as soon as {@code addFreshEntity} returns. The local encounter check therefore also stops a second player who
 * activates the same altar in the same tick: the second use sees the first boss and is refused.
 */
public final class BossRitual {
    /** A boss fight within this distance blocks a new ritual; groups farther away fight independently. */
    public static final double ENCOUNTER_RADIUS = 48.0D;

    public enum Failure {
        TOO_NARROW("too_narrow"),
        TOO_BRIGHT("too_bright"),
        WRONG_GROUND("wrong_ground"),
        ENCOUNTER_ACTIVE("encounter_active"),
        TOO_SHALLOW("too_shallow"),
        LOCKED("locked"),
        MISSING_OFFERINGS("missing_offerings");

        private final String key;

        Failure(String key) {
            this.key = key;
        }

        public String translationKey() {
            return "ritual.usless_mobs.fail." + key;
        }
    }

    private BossRitual() {}

    /** All ritual bosses; one of them fighting near {@code center} blocks another ritual there. */
    public static List<EntityType<?>> bossTypes() {
        return List.of(ModEntities.KING_SCHLEIM.get(), ModEntities.CORRUPTED_SILVERFISH_QUEEN.get(),
                ModEntities.LIVING_BOSS.get(), ModEntities.WITCH_BOSS.get(), net.mysith.registry.ModEntities.VOID_REAPER.get(),
                ModEntities.GIANT_SQUID.get(), ModEntities.GIANT_GLOW_SQUID.get());
    }

    public static boolean encounterActive(ServerLevel level, Vec3 center) {
        if (VoidReaperWarning.pendingNear(level, center, ENCOUNTER_RADIUS)) {
            return true;   // a Void Reaper is about to arrive here
        }
        AABB area = new AABB(center, center).inflate(ENCOUNTER_RADIUS);
        for (EntityType<?> type : bossTypes()) {
            if (!level.getEntities(type, area, Entity::isAlive).isEmpty()) {
                return true;
            }
        }
        return false;
    }

    /** The boss's real hitbox at {@code feet} collides with no block. */
    public static boolean fits(ServerLevel level, EntityType<?> type, Vec3 feet) {
        return level.noCollision(type.getAABB(feet.x, feet.y, feet.z));
    }

    /** The boss's hitbox (grown by {@code margin} for room to move) is free of blocks and completely under water. */
    public static boolean fitsInWater(ServerLevel level, EntityType<?> type, Vec3 feet, double margin) {
        AABB box = type.getAABB(feet.x, feet.y, feet.z).inflate(margin);
        if (!level.noCollision(box)) {
            return false;
        }
        for (BlockPos pos : BlockPos.betweenClosed(BlockPos.containing(box.minX, box.minY, box.minZ),
                BlockPos.containing(box.maxX - 1.0E-4, box.maxY - 1.0E-4, box.maxZ - 1.0E-4))) {
            if (!level.getFluidState(pos).is(FluidTags.WATER)) {
                return false;
            }
        }
        return true;
    }

    /** The prepared (positioned, finalized) boss collides with no block where it stands. */
    public static boolean fits(ServerLevel level, Entity boss) {
        return level.noCollision(boss, boss.getBoundingBox());
    }

    /**
     * The prepared boss has room to swim: its hitbox, widened by {@code margin} on every side and above (not below,
     * it may rest on the floor), holds no block and is water everywhere.
     */
    public static boolean fitsInWater(ServerLevel level, Entity boss, double margin) {
        AABB box = boss.getBoundingBox().inflate(margin, 0.0D, margin).expandTowards(0.0D, margin, 0.0D);
        if (!level.noCollision(boss, box)) {
            return false;
        }
        for (BlockPos pos : BlockPos.betweenClosed(BlockPos.containing(box.minX, box.minY, box.minZ),
                BlockPos.containing(box.maxX - 1.0E-4, box.maxY - 1.0E-4, box.maxZ - 1.0E-4))) {
            if (!level.getFluidState(pos).is(FluidTags.WATER)) {
                return false;
            }
        }
        return true;
    }

    /** Encounter and room checks for a prepared land boss; null when it may appear. */
    @Nullable
    public static Failure check(ServerLevel level, Entity boss) {
        if (encounterActive(level, boss.position())) {
            return Failure.ENCOUNTER_ACTIVE;
        }
        return fits(level, boss) ? null : Failure.TOO_NARROW;
    }

    /** Block light and sky light at {@code pos} both at most {@code maxLight}. */
    public static boolean isDark(ServerLevel level, BlockPos pos, int maxLight) {
        int sky = level.getBrightness(LightLayer.SKY, pos) - level.getSkyDarken();
        return level.getBrightness(LightLayer.BLOCK, pos) <= maxLight && Math.max(0, sky) <= maxLight;
    }

    /** The first failing check, or null when the boss may appear at {@code feet}. */
    @Nullable
    public static Failure checkGround(ServerLevel level, EntityType<?> type, Vec3 feet) {
        if (encounterActive(level, feet)) {
            return Failure.ENCOUNTER_ACTIVE;
        }
        if (!fits(level, type, feet)) {
            return Failure.TOO_NARROW;
        }
        return null;
    }

    /** The last refusal (QA and GameTests read it; players see the action bar message). */
    @Nullable
    public static volatile Failure lastFailure;

    public static void tell(@Nullable Player player, Failure failure, Object... args) {
        lastFailure = failure;
        if (player != null) {
            player.displayClientMessage(Component.translatable(failure.translationKey(), args).withStyle(ChatFormatting.GRAY), true);
        }
    }
}
