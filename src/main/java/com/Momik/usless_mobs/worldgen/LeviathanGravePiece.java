package com.Momik.usless_mobs.worldgen;

import com.Momik.usless_mobs.Usless_mobs;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.tags.FluidTags;
import net.minecraft.util.Mth;
import net.minecraft.util.RandomSource;
import net.minecraft.world.level.ChunkPos;
import net.minecraft.world.level.StructureManager;
import net.minecraft.world.level.WorldGenLevel;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.entity.BlockEntity;
import net.minecraft.world.level.block.entity.BrushableBlockEntity;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.properties.DripstoneThickness;
import net.minecraft.world.level.chunk.ChunkGenerator;
import net.minecraft.world.level.levelgen.structure.BoundingBox;
import net.minecraft.world.level.levelgen.structure.StructurePiece;
import net.minecraft.world.level.levelgen.structure.pieces.StructurePieceSerializationContext;

/**
 * The Leviathan Grave: an elongated, fully flooded cave chamber with a sediment floor, dripstone
 * and sparse glow lichen, and one gigantic Leviathan skeleton lying in it — a 30-60 block spine
 * raised over arching ribs, a forked tail fluke, flippers, and a hollow skull with eye sockets,
 * an open jaw and dripstone teeth.
 *
 * <p>The chamber floor and roof are deterministic functions of the stored seed, so every chunk
 * agrees on where the bones rest. Chamber interior becomes water; air pockets and lava touching
 * the chamber shell are sealed with deepslate so nothing drains or burns. Writes are clipped to
 * the chunk being decorated ({@code chunkBounds.isInside}).</p>
 */
public final class LeviathanGravePiece extends StructurePiece {
    public static final ResourceLocation ARCHAEOLOGY_LOOT =
            ResourceLocation.tryBuild(Usless_mobs.MODID, "archaeology/leviathan_grave");

    private final long seed;
    private final int rotation;
    private final int originX;
    private final int originZ;
    private final int floorY;
    private final int length;
    private final int halfV;
    private final int roof;

    public LeviathanGravePiece(int originX, int originZ, int floorY, int rotation, int length,
                               int halfV, int roof, long seed) {
        super(ModStructures.LEVIATHAN_GRAVE_PIECE.get(), 0,
                bounds(originX, originZ, floorY, rotation, length, halfV, roof));
        this.seed = seed;
        this.rotation = rotation;
        this.originX = originX;
        this.originZ = originZ;
        this.floorY = floorY;
        this.length = length;
        this.halfV = halfV;
        this.roof = roof;
    }

    public LeviathanGravePiece(CompoundTag tag) {
        super(ModStructures.LEVIATHAN_GRAVE_PIECE.get(), tag);
        this.seed = tag.getLong("Seed");
        this.rotation = tag.getInt("Rot");
        this.originX = tag.getInt("OX");
        this.originZ = tag.getInt("OZ");
        this.floorY = tag.getInt("FloorY");
        this.length = tag.getInt("Length");
        this.halfV = tag.getInt("HalfV");
        this.roof = tag.getInt("Roof");
    }

    static int halfLength(int length) {
        return length / 2 + 12;
    }

    static int ribHeight(int length) {
        return Mth.clamp(length / 7 + 2, 6, 10);
    }

    private static BoundingBox bounds(int ox, int oz, int floorY, int rotation, int length, int halfV, int roof) {
        LocalFrame frame = new LocalFrame(ox, oz, rotation);
        int hu = halfLength(length) + 3;
        int hv = halfV + 3;
        int x0 = frame.x(-hu, -hv);
        int x1 = frame.x(hu, hv);
        int z0 = frame.z(-hu, -hv);
        int z1 = frame.z(hu, hv);
        return new BoundingBox(Math.min(x0, x1), floorY - 6, Math.min(z0, z1),
                Math.max(x0, x1), floorY + roof + 6, Math.max(z0, z1));
    }

    @Override
    protected void addAdditionalSaveData(StructurePieceSerializationContext context, CompoundTag tag) {
        tag.putLong("Seed", seed);
        tag.putInt("Rot", rotation);
        tag.putInt("OX", originX);
        tag.putInt("OZ", originZ);
        tag.putInt("FloorY", floorY);
        tag.putInt("Length", length);
        tag.putInt("HalfV", halfV);
        tag.putInt("Roof", roof);
    }

    @Override
    public void postProcess(WorldGenLevel level, StructureManager structureManager,
                            ChunkGenerator chunkGenerator, RandomSource ignoredChunkRandom,
                            BoundingBox chunkBounds, ChunkPos chunkPos, BlockPos pivot) {
        // Post-processed concurrently per chunk: all mutable state lives in the per-call builder.
        new Builder(level, chunkBounds).run();
    }

    private final class Builder {
        private final WorldGenLevel level;
        private final BoundingBox chunkBox;
        private final LocalFrame frame;
        private final int halfU;
        private final double p1;
        private final double p2;
        private final double p3;
        private final double p4;
        private final double spinePhase;
        private final int spineAmp;

        private Builder(WorldGenLevel level, BoundingBox chunkBounds) {
            this.level = level;
            this.chunkBox = chunkBounds;
            this.frame = new LocalFrame(originX, originZ, rotation);
            this.halfU = halfLength(length);
            RandomSource shape = RandomSource.create(seed);
            this.p1 = shape.nextDouble() * Math.PI * 2.0D;
            this.p2 = shape.nextDouble() * Math.PI * 2.0D;
            this.p3 = shape.nextDouble() * Math.PI * 2.0D;
            this.p4 = shape.nextDouble() * Math.PI * 2.0D;
            this.spinePhase = shape.nextDouble() * Math.PI;
            this.spineAmp = 1 + shape.nextInt(3);
        }

        private void run() {
            carveChamber();
            buildSkeleton();
            decorate();
            placeDigSites();
            BlockPos home = new BlockPos(frame.x(-length / 2 - 6, 0), floorY + 6, frame.z(-length / 2 - 6, 0));
            StructureResidentSpawner.spawnOnce(level, chunkBox, StructureResidentSpawner.GIANT_GLOW_SQUID,
                    home, frame.forward().toYRot());
        }

        // ------------------------------------------------------------ chamber shape

        private double d2(int u, int v) {
            double nu = u / (double) halfU;
            double nv = v / (double) halfV;
            return nu * nu + nv * nv;
        }

        private double wobbled(int u, int v) {
            return d2(u, v) * (1.0D + 0.07D * Math.sin(u * 0.37D + p3) * Math.cos(v * 0.29D + p1));
        }

        /** First water block above the chamber floor at (u, v). */
        private int floorAt(int u, int v) {
            double d = d2(u, v);
            return floorY + (int) Math.round(1.2D * Math.sin(u * 0.23D + p1) + 0.8D * Math.cos(v * 0.31D + p2))
                    + (int) Math.round(5.0D * d * d * d);
        }

        /** Highest water block under the chamber roof at (u, v). */
        private int ceilAt(int u, int v) {
            double d = wobbled(u, v);
            return floorY + 2 + (int) Math.round(roof * Math.sqrt(Math.max(0.0D, 1.0D - d)))
                    + (int) Math.round(1.3D * Math.sin(u * 0.17D + p3) * Math.cos(v * 0.21D + p4));
        }

        private boolean inChamber(int u, int v, int y) {
            return wobbled(u, v) <= 1.0D && y >= floorAt(u, v) && y <= ceilAt(u, v);
        }

        private int h(int a, int b, int salt) {
            return LocalFrame.hash(seed, a, b, salt);
        }

        private boolean writable(BlockPos pos) {
            return chunkBox.isInside(pos) && boundingBox.isInside(pos)
                    && !level.getBlockState(pos).is(Blocks.BEDROCK);
        }

        private void set(BlockPos pos, BlockState state) {
            if (writable(pos)) {
                level.setBlock(pos, state, 2);
            }
        }

        private BlockPos put(int u, int v, int y, BlockState state) {
            BlockPos pos = new BlockPos(frame.x(u, v), y, frame.z(u, v));
            if (!writable(pos)) {
                return null;
            }
            level.setBlock(pos, state, 2);
            return pos;
        }

        private BlockPos putInWater(int u, int v, int y, BlockState state) {
            BlockPos pos = new BlockPos(frame.x(u, v), y, frame.z(u, v));
            if (!writable(pos) || !level.getBlockState(pos).is(Blocks.WATER)) {
                return null;
            }
            level.setBlock(pos, state, 2);
            return pos;
        }

        private BlockState sealStone(int u, int v, int y) {
            return h(u, v, y) % 5 == 0 ? Blocks.TUFF.defaultBlockState() : Blocks.DEEPSLATE.defaultBlockState();
        }

        private BlockState floorMaterial(int u, int v) {
            int r = h(u, v, 3) % 100;
            if (r < 30) {
                return Blocks.GRAVEL.defaultBlockState();
            } else if (r < 44) {
                return Blocks.TUFF.defaultBlockState();
            } else if (r < 54) {
                return Blocks.CLAY.defaultBlockState();
            } else if (r < 64) {
                return Blocks.COBBLED_DEEPSLATE.defaultBlockState();
            } else if (r < 69) {
                return Blocks.DRIPSTONE_BLOCK.defaultBlockState();
            }
            return Blocks.DEEPSLATE.defaultBlockState();
        }

        private boolean needsSeal(BlockState state) {
            return state.isAir() || state.getFluidState().is(FluidTags.LAVA)
                    || (!state.getFluidState().isEmpty() && !state.getFluidState().is(FluidTags.WATER));
        }

        private void carveChamber() {
            int minX = Math.max(chunkBox.minX(), boundingBox.minX());
            int maxX = Math.min(chunkBox.maxX(), boundingBox.maxX());
            int minZ = Math.max(chunkBox.minZ(), boundingBox.minZ());
            int maxZ = Math.min(chunkBox.maxZ(), boundingBox.maxZ());
            BlockState water = Blocks.WATER.defaultBlockState();
            for (int x = minX; x <= maxX; x++) {
                for (int z = minZ; z <= maxZ; z++) {
                    int u = frame.u(x, z);
                    int v = frame.v(x, z);
                    double d = wobbled(u, v);
                    if (d > 1.35D) {
                        continue;
                    }
                    if (d <= 1.0D) {
                        int floor = floorAt(u, v);
                        int ceil = ceilAt(u, v);
                        for (int y = floor - 3; y <= Math.max(ceil, floor) + 3; y++) {
                            BlockPos pos = new BlockPos(x, y, z);
                            if (!writable(pos)) {
                                continue;
                            }
                            BlockState state = level.getBlockState(pos);
                            if (y >= floor && y <= ceil) {
                                if (!state.is(Blocks.WATER)) {
                                    level.setBlock(pos, water, 2);
                                }
                            } else if (y == floor - 1 && floor <= ceil) {
                                level.setBlock(pos, floorMaterial(u, v), 2);
                            } else if (needsSeal(state)) {
                                level.setBlock(pos, sealStone(u, v, y), 2);
                            }
                        }
                    } else {
                        for (int y = floorY - 3; y <= floorY + roof + 4; y++) {
                            BlockPos pos = new BlockPos(x, y, z);
                            if (writable(pos) && needsSeal(level.getBlockState(pos))) {
                                level.setBlock(pos, sealStone(u, v, y), 2);
                            }
                        }
                    }
                }
            }
        }

        // ------------------------------------------------------------ skeleton

        private int spineV(int u) {
            return (int) Math.round(spineAmp * Math.sin(Math.PI * 1.3D * (u + length / 2.0D) / length + spinePhase));
        }

        private void buildSkeleton() {
            int ribH = ribHeight(length);
            int skull = Mth.clamp(length / 5, 7, 12);
            int tailU = -length / 2;
            int neckU = length / 2 - skull;
            int ribStart = tailU + Math.round(length * 0.38F);
            int ribEnd = neckU - 2;
            int ribStep = length < 40 ? 2 : 3;
            int ribWidth = Mth.clamp(length / 7, 5, 8);
            boolean thick = length >= 44;
            int skullH = Mth.clamp(length / 9 + 2, 5, 8);
            Direction.Axis alongU = frame.axis(true);
            Direction.Axis alongV = frame.axis(false);
            BlockState boneU = UnderwaterStates.bone(alongU);
            BlockState boneY = UnderwaterStates.bone(Direction.Axis.Y);

            // Spine: raised over the rib cage, sagging to the floor toward the tail.
            for (int u = tailU; u <= neckU; u++) {
                int v = spineV(u);
                int y = spineY(u, tailU, ribStart, ribEnd, neckU, ribH, skullH, v);
                int fromTail = u - tailU;
                boolean ribSection = u >= ribStart && u <= ribEnd;
                if (!ribSection && u < ribStart && fromTail % 7 == 6) {
                    continue; // disarticulated tail vertebra
                }
                put(u, v, y, boneU);
                if (thick && ribSection) {
                    put(u, v, y - 1, boneU);
                }
                if (fromTail % 3 == 0) {
                    if (ribSection) {
                        put(u, v, y + 1, boneY);
                        put(u, v, y + 2, Blocks.CALCITE.defaultBlockState());
                    } else {
                        put(u, v, y + 1, Blocks.CALCITE.defaultBlockState());
                    }
                }
            }

            // Ribs arching from the spine down to the floor, bulging outward.
            for (int u = ribStart; u <= ribEnd; u += ribStep) {
                double t = (u - ribStart) / (double) Math.max(1, ribEnd - ribStart);
                int width = (int) Math.round(ribWidth * (0.55D + 0.45D * Math.sin(Math.PI * t)));
                int v0 = spineV(u);
                int y0 = spineY(u, tailU, ribStart, ribEnd, neckU, ribH, skullH, v0);
                for (int side = -1; side <= 1; side += 2) {
                    int roll = h(u, side, 20) % 10;
                    if (roll == 0) {
                        continue;
                    }
                    double stop = roll == 1 ? 0.55D : 1.0D;
                    traceRib(u, v0, y0, side, width, stop, alongV);
                    if (roll == 1) {
                        // the broken lower half lies on the floor beside the cage
                        int fu = u - 1;
                        int fv = v0 + side * (width + 2);
                        for (int k = 0; k < 4; k++) {
                            put(fu - k, fv, floorAt(fu - k, fv), k == 3
                                    ? Blocks.CALCITE.defaultBlockState() : boneU);
                        }
                    }
                }
            }

            buildTail(tailU, alongU);
            buildFlippers(ribStart + 2, ribWidth, alongU);
            buildSkull(neckU, skull, skullH, alongU);
        }

        private int spineY(int u, int tailU, int ribStart, int ribEnd, int neckU, int ribH, int skullH, int v) {
            int floor = floorAt(u, v);
            double rel;
            if (u < ribStart) {
                double t = (u - tailU) / (double) Math.max(1, ribStart - tailU);
                double s = t * t * (3.0D - 2.0D * t);
                rel = ribH * s;
            } else if (u <= ribEnd) {
                rel = ribH;
            } else {
                double t = (u - ribEnd) / (double) Math.max(1, neckU - ribEnd);
                rel = ribH + (skullH - 1.0D - ribH) * t;
            }
            return floor + (int) Math.round(rel);
        }

        private void traceRib(int u, int v0, int y0, int side, int width, double stop, Direction.Axis alongV) {
            int steps = 3 * (width + y0 - floorY) + 6;
            int lastV = Integer.MIN_VALUE;
            int lastY = Integer.MIN_VALUE;
            int lastU = Integer.MIN_VALUE;
            double bulge = Math.sin(Math.PI * 0.7D);
            for (int i = 1; i <= steps; i++) {
                double t = i / (double) steps;
                if (t > stop) {
                    break;
                }
                int du = -(int) Math.round(1.5D * t);
                int v = v0 + side * (int) Math.round(width * Math.sin(Math.PI * 0.7D * t) / bulge);
                int ru = u + du;
                int floor = floorAt(ru, v);
                int y = (int) Math.round(y0 - (y0 - floor) * (1.0D - Math.cos(Math.PI * t / 2.0D)));
                if (v == lastV && y == lastY && ru == lastU) {
                    continue;
                }
                boolean vertical = lastY != Integer.MIN_VALUE && Math.abs(y - lastY) >= Math.abs(v - lastV);
                boolean tip = t > stop - 0.12D;
                put(ru, v, y, tip ? Blocks.CALCITE.defaultBlockState()
                        : UnderwaterStates.bone(vertical ? Direction.Axis.Y : alongV));
                lastV = v;
                lastY = y;
                lastU = ru;
            }
        }

        private void buildTail(int tailU, Direction.Axis alongU) {
            int fluke = 3 + length / 12;
            int v0 = spineV(tailU);
            for (int ray = -3; ray <= 3; ray++) {
                if (ray == 0) {
                    continue;
                }
                for (int k = 1; k <= fluke; k++) {
                    int u = tailU - k;
                    int v = v0 + (int) Math.round(ray * k * 0.5D);
                    put(u, v, floorAt(u, v), k == fluke
                            ? Blocks.CALCITE.defaultBlockState() : UnderwaterStates.bone(alongU));
                }
            }
        }

        private void buildFlippers(int u0, int ribWidth, Direction.Axis alongU) {
            int v0 = spineV(u0);
            for (int side = -1; side <= 1; side += 2) {
                int baseV = v0 + side * (ribWidth + 1);
                for (int k = 0; k < 3; k++) {
                    int u = u0 + k;
                    int v = baseV + side * k;
                    put(u, v, floorAt(u, v), UnderwaterStates.bone(alongU));
                }
                int handU = u0 + 3;
                int handV = baseV + side * 3;
                for (int digit = -1; digit <= 2; digit++) {
                    for (int k = 1; k <= 3; k++) {
                        int u = handU + k;
                        int v = handV + side * (digit + (k * digit) / 2);
                        put(u, v, floorAt(u, v), k == 3
                                ? Blocks.CALCITE.defaultBlockState() : UnderwaterStates.bone(alongU));
                    }
                }
            }
        }

        // ------------------------------------------------------------ skull

        private double skullHalfWidth(int s, int skull, int maxW) {
            double cranium = skull * 0.55D;
            if (s <= cranium) {
                return maxW;
            }
            double k = (s - cranium) / (skull - cranium);
            return maxW * (1.0D - 0.55D * k);
        }

        private double skullTop(int s, int skull, int skullH) {
            double cranium = skull * 0.55D;
            if (s <= cranium) {
                return skullH;
            }
            double k = (s - cranium) / (skull - cranium);
            return skullH * (1.0D - 0.45D * k);
        }

        private int skullBottom(int s, int skull) {
            return s > skull * 0.55D ? 2 : 1;
        }

        private boolean skullSolid(int s, int dv, int y, int skull, int maxW, int skullH) {
            if (s < 0 || s > skull) {
                return false;
            }
            double hw = skullHalfWidth(s, skull, maxW) + 0.5D;
            int bottom = skullBottom(s, skull);
            double top = skullTop(s, skull, skullH);
            double yc = (bottom + top) / 2.0D;
            double ry = (top - bottom) / 2.0D + 0.5D;
            double ny = (y - yc) / ry;
            double nv = dv / hw;
            return y >= bottom && nv * nv + ny * ny <= 1.0D;
        }

        private void buildSkull(int neckU, int skull, int skullH, Direction.Axis alongU) {
            int maxW = Mth.clamp(length / 12 + 2, 4, 6);
            int headV = spineV(neckU);
            int base = floorAt(neckU + skull / 2, headV);
            int eyeS = (int) Math.round(skull * 0.5D);
            int eyeY = (int) Math.round((1 + skullH) / 2.0D + (skullH - 1) * 0.15D);
            BlockState bone = UnderwaterStates.bone(alongU);
            BlockState water = Blocks.WATER.defaultBlockState();

            for (int s = 0; s <= skull; s++) {
                int u = neckU + s;
                for (int dv = -maxW - 1; dv <= maxW + 1; dv++) {
                    int v = headV + dv;
                    // Bed the skull in sediment where the floor dips under it.
                    if (skullSolid(s, dv, skullBottom(s, skull), skull, maxW, skullH)) {
                        for (int y = floorAt(u, v); y < base + skullBottom(s, skull); y++) {
                            put(u, v, y, h(u, v, y) % 3 == 0
                                    ? Blocks.COBBLED_DEEPSLATE.defaultBlockState() : Blocks.GRAVEL.defaultBlockState());
                        }
                    }
                    for (int y = 0; y <= skullH + 1; y++) {
                        if (!skullSolid(s, dv, y, skull, maxW, skullH)) {
                            continue;
                        }
                        boolean shell = !skullSolid(s + 1, dv, y, skull, maxW, skullH)
                                || !skullSolid(s - 1, dv, y, skull, maxW, skullH)
                                || !skullSolid(s, dv + 1, y, skull, maxW, skullH)
                                || !skullSolid(s, dv - 1, y, skull, maxW, skullH)
                                || !skullSolid(s, dv, y + 1, skull, maxW, skullH)
                                || !skullSolid(s, dv, y - 1, skull, maxW, skullH);
                        boolean socket = (s == eyeS || s == eyeS + 1)
                                && (y == eyeY || y == eyeY + 1)
                                && Math.abs(dv) >= (int) Math.floor(skullHalfWidth(s, skull, maxW)) - 1;
                        boolean foramen = s == 0 && dv == 0 && y == (int) Math.round((1 + skullH) / 2.0D);
                        if (!shell || socket || foramen) {
                            put(u, v, base + y, water);
                        } else {
                            boolean brow = (s >= eyeS - 1 && s <= eyeS + 2) && y >= eyeY + 2
                                    && Math.abs(dv) >= maxW - 2;
                            boolean patch = y >= skullH - 1 && h(u, v, 30) % 4 == 0;
                            put(u, v, base + y, brow || patch ? Blocks.CALCITE.defaultBlockState() : bone);
                        }
                    }
                }
            }
            // A faint glow deep inside each eye socket.
            for (int side = -1; side <= 1; side += 2) {
                int inner = (int) Math.floor(skullHalfWidth(eyeS, skull, maxW)) - 2;
                put(neckU + eyeS, headV + side * inner, base + eyeY, Blocks.SEA_LANTERN.defaultBlockState());
            }

            // Upper teeth hang from the snout; the dropped lower jaw lies on the floor with its own.
            int snoutStart = (int) Math.ceil(skull * 0.55D);
            for (int s = snoutStart; s <= skull; s++) {
                int hw = (int) Math.floor(skullHalfWidth(s, skull, maxW));
                for (int side = -1; side <= 1; side += 2) {
                    int v = headV + side * Math.max(1, hw - 1);
                    int u = neckU + s;
                    if (s % 2 == 0) {
                        put(u, v, base + 1, UnderwaterStates.dripstone(Direction.DOWN, DripstoneThickness.TIP));
                    }
                }
            }
            int jawStart = (int) Math.round(skull * 0.3D);
            for (int s = jawStart; s <= skull + 1; s++) {
                int hw = Math.max(1, (int) Math.floor(skullHalfWidth(Math.min(s, skull), skull, maxW)) - 1);
                int u = neckU + s + 1;
                for (int side = -1; side <= 1; side += 2) {
                    int v = headV + side * hw;
                    int y = floorAt(u, v);
                    put(u, v, y, bone);
                    if (s >= snoutStart && s % 2 == 0) {
                        put(u, v, y + 1, UnderwaterStates.dripstone(Direction.UP, DripstoneThickness.TIP));
                    }
                }
                if (s == skull + 1) {
                    for (int dv = -hw; dv <= hw; dv++) {
                        put(u, headV + dv, floorAt(u, headV + dv), Blocks.CALCITE.defaultBlockState());
                    }
                }
            }

            // Deepslate and dripstone rubble heaped around the skull.
            for (int s = -2; s <= skull + 4; s++) {
                for (int dv = -maxW - 3; dv <= maxW + 3; dv++) {
                    int u = neckU + s;
                    int v = headV + dv;
                    int r = h(u, v, 31) % 100;
                    if (r >= 9 || Math.abs(dv) < maxW) {
                        continue;
                    }
                    int y = floorAt(u, v);
                    if (r < 4) {
                        putInWater(u, v, y, Blocks.COBBLED_DEEPSLATE.defaultBlockState());
                    } else if (r < 7) {
                        if (putInWater(u, v, y, Blocks.DRIPSTONE_BLOCK.defaultBlockState()) != null) {
                            putInWater(u, v, y + 1, UnderwaterStates.dripstone(Direction.UP, DripstoneThickness.FRUSTUM));
                            putInWater(u, v, y + 2, UnderwaterStates.dripstone(Direction.UP, DripstoneThickness.TIP));
                        }
                    } else {
                        putInWater(u, v, y, UnderwaterStates.pickles(1 + r % 3));
                    }
                }
            }
        }

        // ------------------------------------------------------------ cave life & loot

        private void decorate() {
            int minX = Math.max(chunkBox.minX(), boundingBox.minX());
            int maxX = Math.min(chunkBox.maxX(), boundingBox.maxX());
            int minZ = Math.max(chunkBox.minZ(), boundingBox.minZ());
            int maxZ = Math.min(chunkBox.maxZ(), boundingBox.maxZ());
            for (int x = minX; x <= maxX; x++) {
                for (int z = minZ; z <= maxZ; z++) {
                    int u = frame.u(x, z);
                    int v = frame.v(x, z);
                    if (wobbled(u, v) > 1.0D) {
                        continue;
                    }
                    int floor = floorAt(u, v);
                    int ceil = ceilAt(u, v);
                    if (ceil - floor < 4) {
                        continue;
                    }
                    int r = h(u, v, 40) % 1000;
                    if (r < 22) {
                        hangStalactite(x, z, ceil, 1 + h(u, v, 41) % 3);
                    } else if (r < 34) {
                        BlockPos lichen = new BlockPos(x, ceil, z);
                        BlockPos support = lichen.above();
                        if (writable(lichen) && level.getBlockState(lichen).is(Blocks.WATER)
                                && level.getBlockState(support).isFaceSturdy(level, support, Direction.DOWN)) {
                            level.setBlock(lichen, UnderwaterStates.glowLichen(Direction.UP), 2);
                        }
                    } else if (r < 44) {
                        raiseStalagmite(x, z, floor, 1 + h(u, v, 42) % 3);
                    } else if (r < 47) {
                        set(new BlockPos(x, floor - 1, z), Blocks.SEA_LANTERN.defaultBlockState());
                    } else if (r < 60) {
                        BlockPos lichen = new BlockPos(x, floor, z);
                        if (writable(lichen) && level.getBlockState(lichen).is(Blocks.WATER)
                                && level.getBlockState(lichen.below()).isFaceSturdy(level, lichen.below(), Direction.UP)) {
                            level.setBlock(lichen, UnderwaterStates.glowLichen(Direction.DOWN), 2);
                        }
                    }
                }
            }
        }

        private void hangStalactite(int x, int z, int ceil, int len) {
            BlockPos anchor = new BlockPos(x, ceil + 1, z);
            if (!writable(anchor)) {
                return;
            }
            for (int i = 0; i < len; i++) {
                BlockPos pos = new BlockPos(x, ceil - i, z);
                if (!writable(pos) || !level.getBlockState(pos).is(Blocks.WATER)) {
                    return;
                }
            }
            level.setBlock(anchor, Blocks.DRIPSTONE_BLOCK.defaultBlockState(), 2);
            for (int i = 0; i < len; i++) {
                level.setBlock(new BlockPos(x, ceil - i, z),
                        UnderwaterStates.dripstone(Direction.DOWN, thickness(i, len)), 2);
            }
        }

        private void raiseStalagmite(int x, int z, int floor, int len) {
            for (int i = 0; i < len; i++) {
                BlockPos pos = new BlockPos(x, floor + i, z);
                if (!writable(pos) || !level.getBlockState(pos).is(Blocks.WATER)) {
                    return;
                }
            }
            set(new BlockPos(x, floor - 1, z), Blocks.DRIPSTONE_BLOCK.defaultBlockState());
            for (int i = 0; i < len; i++) {
                level.setBlock(new BlockPos(x, floor + i, z),
                        UnderwaterStates.dripstone(Direction.UP, thickness(i, len)), 2);
            }
        }

        /** Thickness of segment {@code i} counted from the anchored end. */
        private DripstoneThickness thickness(int i, int len) {
            if (i == len - 1) {
                return DripstoneThickness.TIP;
            }
            if (i == len - 2) {
                return DripstoneThickness.FRUSTUM;
            }
            return i == 0 ? DripstoneThickness.BASE : DripstoneThickness.MIDDLE;
        }

        private void placeDigSites() {
            RandomSource sites = RandomSource.create(seed ^ 0x6C65766961L);
            int count = 3 + sites.nextInt(2);
            for (int i = 0; i < count; i++) {
                int u = sites.nextInt(length) - length / 2;
                int v = (sites.nextBoolean() ? 1 : -1) * (Mth.clamp(length / 7, 5, 8) + 2 + sites.nextInt(4));
                long lootSeed = sites.nextLong();
                BlockPos pos = new BlockPos(frame.x(u, v), floorAt(u, v) - 1, frame.z(u, v));
                if (!writable(pos)) {
                    continue;
                }
                level.setBlock(pos, Blocks.SUSPICIOUS_GRAVEL.defaultBlockState(), 2);
                BlockEntity be = level.getBlockEntity(pos);
                if (be instanceof BrushableBlockEntity brushable) {
                    brushable.setLootTable(ARCHAEOLOGY_LOOT, lootSeed);
                }
                BlockPos below = pos.below();
                if (writable(below) && !level.getBlockState(below).isFaceSturdy(level, below, Direction.UP)) {
                    level.setBlock(below, Blocks.DEEPSLATE.defaultBlockState(), 2);
                }
            }
        }
    }
}
