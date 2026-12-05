package com.Momik.usless_mobs.worldgen;

import com.mojang.serialization.Codec;
import java.util.Optional;
import net.minecraft.core.BlockPos;
import net.minecraft.world.level.levelgen.Heightmap;
import net.minecraft.world.level.levelgen.structure.Structure;
import net.minecraft.world.level.levelgen.structure.StructureType;

/**
 * Sunken ruin cluster with large fish skeletons on the Deep Ocean floor. Broken stone and
 * prismarine walls, a collapsed arch, an offering altar of gold (disturbing it wakes the Giant
 * Squid, see {@code WhaleRuinEncounterHandler}), a half-buried chest and suspicious sand/gravel.
 */
public final class SunkenBoneRuinStructure extends Structure {
    public static final Codec<SunkenBoneRuinStructure> CODEC = simpleCodec(SunkenBoneRuinStructure::new);

    public SunkenBoneRuinStructure(StructureSettings settings) {
        super(settings);
    }

    @Override
    protected Optional<GenerationStub> findGenerationPoint(GenerationContext context) {
        int centerX = context.chunkPos().getMiddleBlockX();
        int centerZ = context.chunkPos().getMiddleBlockZ();
        int seaLevel = context.chunkGenerator().getSeaLevel();
        int minFloor = Integer.MAX_VALUE;
        int maxFloor = Integer.MIN_VALUE;
        // Centre plus the four corners of the footprint: the whole cluster must lie in deep water
        // on a reasonably even floor so walls and bones rest on it instead of hanging off a cliff.
        int[][] samples = {{0, 0}, {-18, -18}, {18, -18}, {-18, 18}, {18, 18}};
        for (int[] s : samples) {
            int floor = context.chunkGenerator().getFirstOccupiedHeight(
                    centerX + s[0], centerZ + s[1], Heightmap.Types.OCEAN_FLOOR_WG,
                    context.heightAccessor(), context.randomState());
            minFloor = Math.min(minFloor, floor);
            maxFloor = Math.max(maxFloor, floor);
        }
        if (maxFloor > seaLevel - 12
                || minFloor < context.heightAccessor().getMinBuildHeight() + 10
                || maxFloor - minFloor > 9) {
            return Optional.empty();
        }
        int floorY = context.chunkGenerator().getFirstOccupiedHeight(
                centerX, centerZ, Heightmap.Types.OCEAN_FLOOR_WG,
                context.heightAccessor(), context.randomState());
        int rotation = context.random().nextInt(4);
        long seed = context.random().nextLong();
        BlockPos center = new BlockPos(centerX, floorY, centerZ);
        return Optional.of(new GenerationStub(center,
                builder -> builder.addPiece(new SunkenBoneRuinPiece(center, rotation, seed))));
    }

    @Override
    public StructureType<?> type() {
        return ModStructures.SUNKEN_BONE_RUIN.get();
    }
}
