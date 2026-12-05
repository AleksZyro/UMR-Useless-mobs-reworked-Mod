package com.Momik.usless_mobs.worldgen;

import net.minecraft.core.Direction;

/**
 * Local (u, v) frame for procedural structure pieces. {@code u} runs along the length of a
 * skeleton or ruin, {@code v} across it. One of four yaw rotations maps the frame to world X/Z,
 * so pieces can be built once in local space and still vary by orientation. Pure integer maths:
 * every chunk that post-processes a piece computes exactly the same world positions.
 */
final class LocalFrame {
    final int originX;
    final int originZ;
    final int rotation;

    LocalFrame(int originX, int originZ, int rotation) {
        this.originX = originX;
        this.originZ = originZ;
        this.rotation = Math.floorMod(rotation, 4);
    }

    int x(int u, int v) {
        return switch (rotation) {
            case 0 -> originX + u;
            case 1 -> originX - v;
            case 2 -> originX - u;
            default -> originX + v;
        };
    }

    int z(int u, int v) {
        return switch (rotation) {
            case 0 -> originZ + v;
            case 1 -> originZ + u;
            case 2 -> originZ - v;
            default -> originZ - u;
        };
    }

    int u(int x, int z) {
        int dx = x - originX;
        int dz = z - originZ;
        return switch (rotation) {
            case 0 -> dx;
            case 1 -> dz;
            case 2 -> -dx;
            default -> -dz;
        };
    }

    int v(int x, int z) {
        int dx = x - originX;
        int dz = z - originZ;
        return switch (rotation) {
            case 0 -> dz;
            case 1 -> -dx;
            case 2 -> -dz;
            default -> dx;
        };
    }

    /** World axis of a bone that runs along local u (true) or local v (false). */
    Direction.Axis axis(boolean alongU) {
        boolean even = (rotation & 1) == 0;
        return alongU == even ? Direction.Axis.X : Direction.Axis.Z;
    }

    /** World direction of local +u. */
    Direction forward() {
        return switch (rotation) {
            case 0 -> Direction.EAST;
            case 1 -> Direction.SOUTH;
            case 2 -> Direction.WEST;
            default -> Direction.NORTH;
        };
    }

    /** World direction of local +v. */
    Direction right() {
        return forward().getClockWise();
    }

    /** Deterministic per-position hash in [0, 2^31). */
    static int hash(long seed, int a, int b, int c) {
        long h = seed ^ (a * 0x9E3779B97F4A7C15L) ^ (b * 0xC2B2AE3D27D4EB4FL) ^ (c * 0x165667B19E3779F9L);
        h ^= (h >>> 31);
        h *= 0xBF58476D1CE4E5B9L;
        h ^= (h >>> 29);
        return (int) (h & 0x7FFFFFFF);
    }
}
