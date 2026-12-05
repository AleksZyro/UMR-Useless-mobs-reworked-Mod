package com.Momik.usless_mobs.worldgen;

import com.Momik.usless_mobs.Usless_mobs;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.RandomSource;
import net.minecraft.world.level.ChunkPos;
import net.minecraft.world.level.StructureManager;
import net.minecraft.world.level.WorldGenLevel;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.ChestBlock;
import net.minecraft.world.level.block.GrowingPlantHeadBlock;
import net.minecraft.world.level.block.entity.BlockEntity;
import net.minecraft.world.level.block.entity.BrushableBlockEntity;
import net.minecraft.world.level.block.entity.RandomizableContainerBlockEntity;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.properties.DripstoneThickness;
import net.minecraft.world.level.chunk.ChunkGenerator;
import net.minecraft.world.level.levelgen.Heightmap;
import net.minecraft.world.level.levelgen.structure.BoundingBox;
import net.minecraft.world.level.levelgen.structure.StructurePiece;
import net.minecraft.world.level.levelgen.structure.pieces.StructurePieceSerializationContext;

/**
 * One sunken ruin cluster: a broken walled court of cold-ocean stone and prismarine, a standing
 * and a collapsed arch, an offering altar and one or two large fish skeletons lying on the floor.
 *
 * <p>Every element is placed relative to the real ocean floor of its own column
 * ({@code OCEAN_FLOOR_WG}), so walls and bones rest on the terrain instead of floating. The
 * layout comes only from the stored seed, so all chunks of the cluster agree, and each write is
 * clipped to the chunk being decorated ({@code chunkBounds.isInside}).</p>
 */
public final class SunkenBoneRuinPiece extends StructurePiece {
    public static final int HALF_EXTENT = 27;
    public static final int OFFERING_GOLD_BLOCKS = 3;
    public static final ResourceLocation CHEST_LOOT =
            ResourceLocation.tryBuild(Usless_mobs.MODID, "chests/sunken_bone_ruin");
    public static final ResourceLocation ARCHAEOLOGY_LOOT =
            ResourceLocation.tryBuild(Usless_mobs.MODID, "archaeology/sunken_bone_ruin");

    private final long seed;
    private final int rotation;
    private final int originX;
    private final int originZ;

    public SunkenBoneRuinPiece(BlockPos center, int rotation, long seed) {
        super(ModStructures.SUNKEN_BONE_RUIN_PIECE.get(), 0, new BoundingBox(
                center.getX() - HALF_EXTENT, center.getY() - 12, center.getZ() - HALF_EXTENT,
                center.getX() + HALF_EXTENT, center.getY() + 22, center.getZ() + HALF_EXTENT));
        this.seed = seed;
        this.rotation = rotation;
        this.originX = center.getX();
        this.originZ = center.getZ();
    }

    public SunkenBoneRuinPiece(CompoundTag tag) {
        super(ModStructures.SUNKEN_BONE_RUIN_PIECE.get(), tag);
        this.seed = tag.getLong("Seed");
        this.rotation = tag.getInt("Rot");
        this.originX = tag.getInt("OX");
        this.originZ = tag.getInt("OZ");
    }

    @Override
    protected void addAdditionalSaveData(StructurePieceSerializationContext context, CompoundTag tag) {
        tag.putLong("Seed", seed);
        tag.putInt("Rot", rotation);
        tag.putInt("OX", originX);
        tag.putInt("OZ", originZ);
    }

    @Override
    public void postProcess(WorldGenLevel level, StructureManager structureManager,
                            ChunkGenerator chunkGenerator, RandomSource ignoredChunkRandom,
                            BoundingBox chunkBounds, ChunkPos chunkPos, BlockPos pivot) {
        // Pieces are post-processed concurrently for different chunks: all mutable state lives in
        // a per-call builder, never in the piece itself.
        new Builder(level, chunkBounds).run();
    }

    private static int spineOffset(int i, int length, int amp, double phase) {
        return (int) Math.round(amp * Math.sin(Math.PI * i / (double) length + phase));
    }

    private final class Builder {
        private final WorldGenLevel level;
        private final BoundingBox chunkBox;
        private final LocalFrame frame;
        private final int seaLevel;
        private final int[] floorCache;

        private Builder(WorldGenLevel level, BoundingBox chunkBounds) {
            this.level = level;
            this.chunkBox = chunkBounds;
            this.frame = new LocalFrame(originX, originZ, rotation);
            this.seaLevel = level.getSeaLevel();
            this.floorCache = new int[chunkBounds.getXSpan() * chunkBounds.getZSpan()];
        }

        private void run() {
            cacheFloor();
            RandomSource layout = RandomSource.create(seed);
            int halfU = 15 + layout.nextInt(4);
            int halfV = 11 + layout.nextInt(4);
            int dir = layout.nextBoolean() ? 1 : -1;
            int lengthA = 16 + layout.nextInt(9);
            int fishAV = layout.nextInt(5) - 2;
            int ampA = layout.nextInt(3);
            double phaseA = layout.nextDouble() * Math.PI;
            boolean secondFish = layout.nextInt(10) < 7;
            int sideB = layout.nextBoolean() ? 1 : -1;
            int lengthB = 10 + layout.nextInt(5);
            int fishBU = layout.nextInt(13) - 6;
            int gateU = layout.nextInt(11) - 5;
            int collapsedU = layout.nextInt(13) - 6;
            int chestSide = layout.nextBoolean() ? 1 : -1;
            int digSites = 5 + layout.nextInt(3);

            buildFloorTiles(halfU, halfV);
            buildWalls(halfU, halfV, gateU, collapsedU);
            buildArch(gateU, halfV, false);
            buildArch(collapsedU, -halfV, true);
            buildColumns(halfU, halfV);
            buildAltar(dir * (lengthA / 2 + 1), fishAV);
            buildFish(-dir * 2, fishAV, lengthA, dir, ampA, phaseA, 11);
            if (secondFish) {
                buildFish(fishBU, sideB * (halfV + 6), lengthB, -dir, 1, phaseA + 1.0D, 23);
            }
            placeChest(-dir * (halfU - 3), chestSide * (halfV - 3), dir);
            placeDigSites(layout, digSites, halfU, halfV);
            decorate(halfU, halfV);
        }

        // ------------------------------------------------------------ floor & placement helpers

        private void cacheFloor() {
            int d = chunkBox.getZSpan();
            for (int x = 0; x < chunkBox.getXSpan(); x++) {
                for (int z = 0; z < d; z++) {
                    floorCache[x * d + z] = level.getHeight(Heightmap.Types.OCEAN_FLOOR_WG,
                            chunkBox.minX() + x, chunkBox.minZ() + z);
                }
            }
        }

        /** First free (water) block above the ocean floor in this column, read before any write. */
        private int floorTop(int x, int z) {
            return floorCache[(x - chunkBox.minX()) * chunkBox.getZSpan() + (z - chunkBox.minZ())];
        }

        private boolean columnInside(int x, int z) {
            return chunkBox.isInside(x, chunkBox.minY(), z)
                    && x >= boundingBox.minX() && x <= boundingBox.maxX()
                    && z >= boundingBox.minZ() && z <= boundingBox.maxZ();
        }

        /** Places {@code state} at {@code yRel} above the local floor (0 = first water block). */
        private BlockPos put(int u, int v, int yRel, BlockState state) {
            int x = frame.x(u, v);
            int z = frame.z(u, v);
            if (!columnInside(x, z)) {
                return null;
            }
            int y = floorTop(x, z) + yRel;
            if (y >= seaLevel - 2 || y <= level.getMinBuildHeight() + 1) {
                return null;
            }
            BlockPos pos = new BlockPos(x, y, z);
            if (level.getBlockState(pos).is(Blocks.BEDROCK)) {
                return null;
            }
            level.setBlock(pos, state, 2);
            return pos;
        }

        /** Places {@code state} only into open water, never over walls or bones already placed. */
        private BlockPos putInWater(int u, int v, int yRel, BlockState state) {
            int x = frame.x(u, v);
            int z = frame.z(u, v);
            if (!columnInside(x, z)) {
                return null;
            }
            BlockPos pos = new BlockPos(x, floorTop(x, z) + yRel, z);
            if (pos.getY() >= seaLevel - 2 || !level.getBlockState(pos).is(Blocks.WATER)) {
                return null;
            }
            level.setBlock(pos, state, 2);
            return pos;
        }

        private boolean solidBelow(int u, int v, int yRel) {
            int x = frame.x(u, v);
            int z = frame.z(u, v);
            if (!columnInside(x, z)) {
                return false;
            }
            BlockPos below = new BlockPos(x, floorTop(x, z) + yRel - 1, z);
            return level.getBlockState(below).isFaceSturdy(level, below, Direction.UP);
        }

        private int h(int u, int v, int salt) {
            return LocalFrame.hash(seed, u, v, salt);
        }

        private BlockState ruinStone(int u, int v, int y) {
            int r = h(u, v, 100 + y) % 100;
            if (r < 34) {
                return Blocks.STONE_BRICKS.defaultBlockState();
            } else if (r < 58) {
                return Blocks.MOSSY_STONE_BRICKS.defaultBlockState();
            } else if (r < 72) {
                return Blocks.CRACKED_STONE_BRICKS.defaultBlockState();
            } else if (r < 86) {
                return Blocks.PRISMARINE_BRICKS.defaultBlockState();
            } else if (r < 95) {
                return Blocks.PRISMARINE.defaultBlockState();
            }
            return Blocks.DARK_PRISMARINE.defaultBlockState();
        }

        // ------------------------------------------------------------ ruin

        private void buildFloorTiles(int halfU, int halfV) {
            for (int u = -halfU + 1; u < halfU; u++) {
                for (int v = -halfV + 1; v < halfV; v++) {
                    int r = h(u, v, 1) % 100;
                    // Dense tiles in the middle of the court, thinning out to bare sea floor.
                    double edge = Math.max(Math.abs(u) / (double) halfU, Math.abs(v) / (double) halfV);
                    if (r > 70 - edge * 45) {
                        continue;
                    }
                    BlockState tile = switch (h(u, v, 2) % 6) {
                        case 0 -> Blocks.CRACKED_STONE_BRICKS.defaultBlockState();
                        case 1, 2 -> Blocks.MOSSY_STONE_BRICKS.defaultBlockState();
                        case 3 -> Blocks.GRAVEL.defaultBlockState();
                        default -> Blocks.STONE_BRICKS.defaultBlockState();
                    };
                    put(u, v, -1, tile);
                }
            }
        }

        private int wallHeight(int u, int v, int halfU, int halfV, int gateU, int collapsedU) {
            boolean onLong = Math.abs(v) == halfV && Math.abs(u) <= halfU;
            boolean onShort = Math.abs(u) == halfU && Math.abs(v) <= halfV;
            if (!onLong && !onShort) {
                return 0;
            }
            if (v == halfV && u >= gateU - 1 && u <= gateU + 5) {
                return 0; // gateway and its pillars come from buildArch
            }
            if (v == -halfV && u >= collapsedU - 1 && u <= collapsedU + 5) {
                return 0;
            }
            int along = onLong ? u : v;
            int segment = Math.floorDiv(along + 64, 4);
            int side = onLong ? (v > 0 ? 1 : 2) : (u > 0 ? 3 : 4);
            int seg = h(segment, side, 7) % 10;
            if (seg < 3) {
                return h(u, v, 8) % 3 == 0 ? 1 : 0; // collapsed stretch, a few stones remain
            }
            int height = 2 + seg % 3 - h(u, v, 9) % 2;
            if (onLong && onShort) {
                height += 2; // corners survive best
            }
            return Math.max(1, height);
        }

        private void buildWalls(int halfU, int halfV, int gateU, int collapsedU) {
            for (int u = -halfU; u <= halfU; u++) {
                for (int v = -halfV; v <= halfV; v++) {
                    if (Math.abs(v) != halfV && Math.abs(u) != halfU) {
                        continue;
                    }
                    int height = wallHeight(u, v, halfU, halfV, gateU, collapsedU);
                    put(u, v, -1, Blocks.STONE_BRICKS.defaultBlockState());
                    for (int y = 0; y < height; y++) {
                        BlockState state = ruinStone(u, v, y);
                        if (y == height - 1 && height > 1 && h(u, v, 10) % 4 == 0) {
                            state = UnderwaterStates.slab(h(u, v, 11) % 2 == 0
                                    ? Blocks.STONE_BRICK_SLAB : Blocks.PRISMARINE_BRICK_SLAB);
                        }
                        put(u, v, y, state);
                    }
                    if (height == 0 && h(u, v, 12) % 3 == 0) {
                        // rubble tumbled off the wall
                        int out = h(u, v, 13) % 2 == 0 ? 1 : -1;
                        int du = Math.abs(u) == halfU ? out * (1 + h(u, v, 14) % 2) : 0;
                        int dv = Math.abs(v) == halfV ? out * (1 + h(u, v, 14) % 2) : 0;
                        put(u + du, v + dv, 0, h(u, v, 15) % 2 == 0
                                ? UnderwaterStates.slab(Blocks.MOSSY_STONE_BRICK_SLAB)
                                : Blocks.COBBLESTONE.defaultBlockState());
                    }
                }
            }
        }

        /** Two pillars and a round-topped arch spanning u..u+4 on the wall at v. */
        private void buildArch(int u0, int v, boolean collapsed) {
            int[] pillars = {u0, u0 + 4};
            for (int p = 0; p < 2; p++) {
                int pu = pillars[p];
                int height = collapsed && p == 1 ? 2 : 6;
                put(pu, v, -1, Blocks.STONE_BRICKS.defaultBlockState());
                for (int y = 0; y < height; y++) {
                    BlockState state = y == 0 || y == height - 1
                            ? Blocks.CHISELED_STONE_BRICKS.defaultBlockState()
                            : (h(pu, v, 30 + y) % 3 == 0 ? Blocks.MOSSY_STONE_BRICKS.defaultBlockState()
                            : Blocks.PRISMARINE_BRICKS.defaultBlockState());
                    put(pu, v, y, state);
                }
            }
            Direction toU = frame.forward();
            if (!collapsed) {
                for (int u = u0 + 1; u <= u0 + 3; u++) {
                    put(u, v, 6, Blocks.PRISMARINE_BRICKS.defaultBlockState());
                }
                put(u0 + 1, v, 5, UnderwaterStates.stairs(Blocks.STONE_BRICK_STAIRS, toU.getOpposite(), true));
                put(u0 + 3, v, 5, UnderwaterStates.stairs(Blocks.STONE_BRICK_STAIRS, toU, true));
                put(u0 + 2, v, 7, Blocks.CHISELED_STONE_BRICKS.defaultBlockState());
                put(u0 + 4, v, 6, Blocks.SEA_LANTERN.defaultBlockState());
            } else {
                // Surviving half of the arch; the rest lies on the sea floor beside the wall.
                put(u0 + 1, v, 5, UnderwaterStates.stairs(Blocks.STONE_BRICK_STAIRS, toU.getOpposite(), true));
                put(u0 + 1, v, 6, Blocks.PRISMARINE_BRICKS.defaultBlockState());
                put(u0, v, 6, Blocks.PRISMARINE_BRICKS.defaultBlockState());
                int out = v > 0 ? 1 : -1;
                put(u0 + 2, v + out * 2, 0, Blocks.PRISMARINE_BRICKS.defaultBlockState());
                put(u0 + 3, v + out * 2, 0, Blocks.CHISELED_STONE_BRICKS.defaultBlockState());
                put(u0 + 4, v + out * 3, 0, UnderwaterStates.stairs(Blocks.STONE_BRICK_STAIRS, toU, false));
                put(u0 + 5, v + out * 3, 0, UnderwaterStates.slab(Blocks.PRISMARINE_BRICK_SLAB));
                put(u0 + 3, v + out, 0, Blocks.CRACKED_STONE_BRICKS.defaultBlockState());
                put(u0 + 2, v + out * 3, 0, UnderwaterStates.pickles(3));
            }
        }

        private void buildColumns(int halfU, int halfV) {
            int[][] spots = {{-halfU + 4, -halfV + 4}, {halfU - 4, -halfV + 4},
                    {-halfU + 4, halfV - 4}, {halfU - 4, halfV - 4}};
            for (int[] spot : spots) {
                int u = spot[0];
                int v = spot[1];
                int r = h(u, v, 40) % 10;
                if (r < 4) {
                    continue;
                }
                int height = 2 + r % 4;
                put(u, v, -1, Blocks.STONE_BRICKS.defaultBlockState());
                for (int y = 0; y < height; y++) {
                    put(u, v, y, y == height - 1 && r >= 8
                            ? Blocks.CHISELED_STONE_BRICKS.defaultBlockState()
                            : Blocks.PRISMARINE_BRICKS.defaultBlockState());
                }
                if (r < 7) {
                    // the top drums of the column lie toppled beside it
                    int dv = v > 0 ? -1 : 1;
                    put(u, v + dv, 0, Blocks.PRISMARINE_BRICKS.defaultBlockState());
                    put(u, v + dv * 2, 0, Blocks.PRISMARINE_BRICKS.defaultBlockState());
                    put(u + 1, v + dv * 3, 0, UnderwaterStates.slab(Blocks.PRISMARINE_BRICK_SLAB));
                } else {
                    put(u, v, height, UnderwaterStates.pickles(2 + r % 3));
                }
            }
        }

        private void buildAltar(int u0, int v0) {
            for (int du = -1; du <= 1; du++) {
                for (int dv = -1; dv <= 1; dv++) {
                    put(u0 + du, v0 + dv, -1, Blocks.DARK_PRISMARINE.defaultBlockState());
                    boolean corner = du != 0 && dv != 0;
                    put(u0 + du, v0 + dv, 0, corner
                            ? Blocks.CHISELED_STONE_BRICKS.defaultBlockState()
                            : Blocks.DARK_PRISMARINE.defaultBlockState());
                }
            }
            put(u0, v0, 0, Blocks.SEA_LANTERN.defaultBlockState());
            // Offering: disturbing this gold wakes the Giant Squid (WhaleRuinEncounterHandler).
            put(u0, v0 - 1, 1, Blocks.GOLD_BLOCK.defaultBlockState());
            put(u0, v0, 1, Blocks.GOLD_BLOCK.defaultBlockState());
            put(u0, v0 + 1, 1, Blocks.GOLD_BLOCK.defaultBlockState());
            put(u0 - 1, v0 - 1, 1, UnderwaterStates.pickles(4));
            put(u0 + 1, v0 + 1, 1, UnderwaterStates.pickles(3));
        }

        private void placeChest(int u, int v, int dir) {
            Direction facing = dir > 0 ? frame.forward() : frame.forward().getOpposite();
            BlockState chest = Blocks.CHEST.defaultBlockState()
                    .setValue(ChestBlock.FACING, facing)
                    .setValue(ChestBlock.WATERLOGGED, true);
            // Sunk one block into the floor: lid flush with the sand, still openable.
            BlockPos pos = put(u, v, -1, chest);
            if (pos != null) {
                RandomizableContainerBlockEntity.setLootTable(level, RandomSource.create(seed ^ 0x51L), pos, CHEST_LOOT);
                put(u + 1, v, 0, UnderwaterStates.slab(Blocks.MOSSY_STONE_BRICK_SLAB));
                put(u, v + 1, 0, UnderwaterStates.pickles(2));
            }
        }

        private void placeDigSites(RandomSource layout, int count, int halfU, int halfV) {
            for (int i = 0; i < count; i++) {
                int u = layout.nextInt(halfU * 2 - 3) - halfU + 2;
                int v = layout.nextInt(halfV * 2 - 3) - halfV + 2;
                long lootSeed = layout.nextLong();
                int x = frame.x(u, v);
                int z = frame.z(u, v);
                if (!columnInside(x, z)) {
                    continue;
                }
                BlockPos floor = new BlockPos(x, floorTop(x, z) - 1, z);
                boolean sandy = level.getBlockState(floor).is(Blocks.SAND);
                BlockPos pos = put(u, v, -1, sandy
                        ? Blocks.SUSPICIOUS_SAND.defaultBlockState()
                        : Blocks.SUSPICIOUS_GRAVEL.defaultBlockState());
                if (pos != null) {
                    BlockEntity be = level.getBlockEntity(pos);
                    if (be instanceof BrushableBlockEntity brushable) {
                        brushable.setLootTable(ARCHAEOLOGY_LOOT, lootSeed);
                    }
                    BlockPos below = pos.below();
                    if (!level.getBlockState(below).isFaceSturdy(level, below, Direction.UP)) {
                        level.setBlock(below, Blocks.STONE_BRICKS.defaultBlockState(), 2);
                    }
                }
            }
        }

        // ------------------------------------------------------------ fish skeleton

        /**
         * A large fish skeleton lying on its side: spine with a forked tail, ribs swept back
         * toward the tail and arching up off the floor, and a hollow skull with eye sockets,
         * a dropped lower jaw and teeth.
         */
        private void buildFish(int uc, int vc, int length, int dir, int amp, double phase, int salt) {
            int skull = Math.max(4, length / 5);
            int tailU = uc - dir * (length / 2);
            int ribStart = Math.round(length * 0.28F);
            int ribEnd = length - skull - 1;
            int ribMax = Math.max(3, length / 4);
            Direction.Axis alongU = frame.axis(true);
            Direction.Axis alongV = frame.axis(false);

            for (int i = 0; i <= length - skull; i++) {
                int u = tailU + dir * i;
                int v = vc + spineOffset(i, length, amp, phase);
                boolean buried = i < length / 3 && h(i, salt, 50) % 3 == 0;
                put(u, v, buried ? -1 : 0, UnderwaterStates.bone(alongU));
                if (!buried && i > 2 && i % 4 == 0) {
                    put(u, v, 1, Blocks.CALCITE.defaultBlockState());
                }
                if (i < ribStart || i > ribEnd || (i - ribStart) % 2 != 0) {
                    continue;
                }
                double t = (i - ribStart) / (double) Math.max(1, ribEnd - ribStart);
                double profile = Math.sqrt(Math.sin(Math.PI * Math.min(0.9D, Math.max(0.14D, t))));
                int ribLength = Math.max(2, (int) Math.round(ribMax * profile));
                int arch = 1 + ribLength / 3;
                for (int side = -1; side <= 1; side += 2) {
                    int roll = h(i, side, salt) % 12;
                    if (roll == 0) {
                        continue; // rib lost
                    }
                    int reach = roll == 1 ? Math.max(1, ribLength / 2) : ribLength;
                    for (int k = 1; k <= reach; k++) {
                        int du = -dir * (k / 2);
                        int y = (int) Math.round(arch * Math.sin(Math.PI * k / (ribLength + 1.0D)));
                        put(u + du, v + side * k, y, k == reach
                                ? Blocks.CALCITE.defaultBlockState()
                                : UnderwaterStates.bone(alongV));
                        if (y > 1) {
                            put(u + du, v + side * k, y - 1, UnderwaterStates.bone(alongV));
                        }
                    }
                    if (roll == 1) {
                        // the broken-off end lies on the floor further out
                        put(u - dir, v + side * (ribLength + 1), 0, UnderwaterStates.bone(alongU));
                        put(u - dir * 2, v + side * (ribLength + 1), 0, Blocks.CALCITE.defaultBlockState());
                    }
                }
            }

            // Forked tail fin.
            int fin = 3 + length / 10;
            int tailV = vc + spineOffset(0, length, amp, phase);
            for (int ray = -2; ray <= 2; ray++) {
                if (ray == 0) {
                    continue;
                }
                for (int k = 1; k <= fin; k++) {
                    int dv = (int) Math.round(ray * k * 0.55D);
                    put(tailU - dir * k, tailV + dv, 0,
                            k == fin ? Blocks.CALCITE.defaultBlockState() : UnderwaterStates.bone(alongU));
                }
            }

            // Skull: hollow wedge, widest at the neck, eye sockets open to the water.
            int neckU = tailU + dir * (length - skull + 1);
            int headV = vc + spineOffset(length - skull, length, amp, phase);
            for (int j = 0; j < skull; j++) {
                int u = neckU + dir * j;
                int halfW = Math.max(1, Math.min(3, (int) Math.round((skull - j) * 0.65D)));
                int top = Math.max(1, (int) Math.round(3.0D - j * 0.45D));
                for (int dv = -halfW; dv <= halfW; dv++) {
                    for (int y = 0; y <= top; y++) {
                        boolean shell = Math.abs(dv) == halfW || y == top || j == 0 || j == skull - 1;
                        boolean eye = j == 1 && Math.abs(dv) == halfW && y == Math.max(1, top - 1);
                        BlockState state;
                        if (eye || !shell) {
                            state = Blocks.WATER.defaultBlockState();
                        } else if (y == top && Math.floorMod(j + dv, 2) == 0) {
                            state = Blocks.CALCITE.defaultBlockState();
                        } else {
                            state = UnderwaterStates.bone(alongU);
                        }
                        put(u, headV + dv, y, state);
                    }
                }
            }
            // Lower jaw pushed forward on the floor, lined with teeth.
            int jawU = neckU + dir * skull;
            for (int k = 0; k <= 2; k++) {
                for (int side = -1; side <= 1; side += 2) {
                    put(jawU + dir * k, headV + side, 0, UnderwaterStates.bone(alongU));
                    put(jawU + dir * k, headV + side, 1, UnderwaterStates.dripstone(Direction.UP,
                            DripstoneThickness.TIP));
                }
            }
            put(jawU + dir * 3, headV, 0, Blocks.CALCITE.defaultBlockState());
            put(jawU + dir * 2, headV + 2, 0, UnderwaterStates.pickles(2));
        }

        // ------------------------------------------------------------ life & light

        private void decorate(int halfU, int halfV) {
            for (int u = -HALF_EXTENT + 1; u < HALF_EXTENT; u++) {
                for (int v = -HALF_EXTENT + 1; v < HALF_EXTENT; v++) {
                    int x = frame.x(u, v);
                    int z = frame.z(u, v);
                    if (!columnInside(x, z)) {
                        continue;
                    }
                    if (u * u + v * v > HALF_EXTENT * HALF_EXTENT) {
                        continue;
                    }
                    int r = h(u, v, 60) % 1000;
                    boolean nearWall = Math.abs(Math.abs(u) - halfU) <= 2 || Math.abs(Math.abs(v) - halfV) <= 2;
                    if (solidBelow(u, v, 0)) {
                        if (r < (nearWall ? 26 : 9)) {
                            growKelp(u, v, 4 + h(u, v, 61) % 9);
                        } else if (r < (nearWall ? 40 : 18)) {
                            putInWater(u, v, 0, UnderwaterStates.pickles(1 + h(u, v, 62) % 4));
                        } else if (r < 30) {
                            putInWater(u, v, 0, UnderwaterStates.coralFan(h(u, v, 63), h(u, v, 64) % 3 != 0));
                        } else if (r < 34) {
                            if (putInWater(u, v, 0, UnderwaterStates.coralBlock(h(u, v, 65))) != null) {
                                putInWater(u, v, 1, UnderwaterStates.coralFan(h(u, v, 65), false));
                            }
                        }
                    }
                    // Pickles and the odd coral fan on top of standing walls.
                    if ((Math.abs(v) == halfV || Math.abs(u) == halfU) && h(u, v, 66) % 5 == 0) {
                        int top = topOfStructure(x, z);
                        if (top > 0 && top < seaLevel - 2) {
                            level.setBlock(new BlockPos(x, top, z), h(u, v, 67) % 4 == 0
                                    ? UnderwaterStates.coralFan(h(u, v, 68), false)
                                    : UnderwaterStates.pickles(1 + h(u, v, 69) % 3), 2);
                        }
                    }
                }
            }
        }

        /** First water block above a built wall in this column, or -1 when nothing stands there. */
        private int topOfStructure(int x, int z) {
            int floor = floorTop(x, z);
            int y = floor;
            while (y < floor + 10 && !level.getBlockState(new BlockPos(x, y, z)).is(Blocks.WATER)) {
                y++;
            }
            if (y == floor || !level.getBlockState(new BlockPos(x, y, z)).is(Blocks.WATER)) {
                return -1;
            }
            BlockPos below = new BlockPos(x, y - 1, z);
            return level.getBlockState(below).isFaceSturdy(level, below, Direction.UP) ? y : -1;
        }

        private void growKelp(int u, int v, int height) {
            int x = frame.x(u, v);
            int z = frame.z(u, v);
            int base = floorTop(x, z);
            int top = Math.min(base + height, seaLevel - 3);
            int placed = 0;
            for (int y = base; y < top; y++) {
                BlockPos pos = new BlockPos(x, y, z);
                if (!level.getBlockState(pos).is(Blocks.WATER) || !level.getBlockState(pos.above()).is(Blocks.WATER)) {
                    break;
                }
                level.setBlock(pos, Blocks.KELP_PLANT.defaultBlockState(), 2);
                placed++;
            }
            if (placed > 0) {
                level.setBlock(new BlockPos(x, base + placed - 1, z), Blocks.KELP.defaultBlockState()
                        .setValue(GrowingPlantHeadBlock.AGE, 20 + h(u, v, 70) % 5), 2);
            }
        }
    }
}
