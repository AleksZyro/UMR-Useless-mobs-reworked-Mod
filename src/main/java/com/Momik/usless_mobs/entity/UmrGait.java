package com.Momik.usless_mobs.entity;

import net.minecraft.util.Mth;
import net.minecraft.world.entity.Entity;

import java.util.Map;
import java.util.WeakHashMap;

/**
 * Playback rate of a walk/run clip from the entity's real horizontal ground speed, so planted feet
 * sweep back exactly as fast as the ground passes under the mob (no foot sliding).
 *
 * <p>Vanilla's limb swing amount ({@code min(4 * blocks per tick, 1)}) saturates at 5 blocks/s, so
 * fast mobs (a charging bear, a scuttling endermite) cannot be matched with it. This measures the
 * rendered motion instead: the distance moved per tick, smoothed like vanilla's limb swing
 * (factor 0.4 per tick) and interpolated with the partial tick. Client side only (animation
 * predicates); one entry per entity, dropped with the entity.
 *
 * <p>Clip ground speed (blocks/s at rate 1.0) = stance stride (model px) / stance time (s) *
 * render scale / 16. A mob with speed attribute s moves at about 43.17 * s^2 blocks/s on flat
 * ground (MoveControl feeds the speed into both the input vector and the acceleration).
 */
public final class UmrGait {
    private static final Map<Entity, double[]> SPEED = new WeakHashMap<>();

    private UmrGait() {
    }

    /** Smoothed horizontal speed in blocks per second (render thread). */
    public static double groundSpeed(Entity entity, float partialTick) {
        double[] s = SPEED.computeIfAbsent(entity, e -> new double[] {Double.NaN, 0.0D, 0.0D});
        if (s[0] != entity.tickCount) {
            double moved = Math.min(2.0D, Math.hypot(entity.getX() - entity.xo, entity.getZ() - entity.zo));
            boolean first = Double.isNaN(s[0]) || Math.abs(entity.tickCount - s[0]) > 2.0D;
            s[1] = first ? moved : s[2];
            s[2] = first ? moved : s[2] + (moved - s[2]) * 0.4D;
            s[0] = entity.tickCount;
        }
        return Mth.lerp(partialTick, s[1], s[2]) * 20.0D;
    }

    /** Rate that makes a clip covering {@code clipBlocksPerSecond} at 1.0 match the ground speed. */
    public static double rate(Entity entity, float partialTick, double clipBlocksPerSecond, double min, double max) {
        return Mth.clamp(groundSpeed(entity, partialTick) / clipBlocksPerSecond, min, max);
    }
}
