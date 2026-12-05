package com.Momik.usless_mobs.worldgen;

import com.mojang.serialization.Codec;
import java.util.Optional;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Holder;
import net.minecraft.core.QuartPos;
import net.minecraft.util.Mth;
import net.minecraft.util.RandomSource;
import net.minecraft.world.level.biome.Biome;
import net.minecraft.world.level.levelgen.Heightmap;
import net.minecraft.world.level.levelgen.structure.Structure;
import net.minecraft.world.level.levelgen.structure.StructureType;

/**
 * A flooded grave chamber deep below the Deep Ocean floor, inside the Big Underwater Cave biome,
 * holding one gigantic Leviathan skeleton (30-60 blocks). Home of the Giant Glow Squid.
 *
 * <p>The structure start is placed at the chamber centre, so the biome filter tests the
 * underground biome there and not the ocean above. The chamber must stay well below the sea
 * floor, so it never opens into the ocean or into the air.</p>
 */
public final class LeviathanGraveStructure extends Structure {
    public static final Codec<LeviathanGraveStructure> CODEC = simpleCodec(LeviathanGraveStructure::new);
    public static final int MIN_LENGTH = 32;
    public static final int MAX_LENGTH = 60;

    public LeviathanGraveStructure(StructureSettings settings) {
        super(settings);
    }

    @Override
    protected Optional<GenerationStub> findGenerationPoint(GenerationContext context) {
        int centerX = context.chunkPos().getMiddleBlockX();
        int centerZ = context.chunkPos().getMiddleBlockZ();
        RandomSource random = context.random();
        int rotation = random.nextInt(4);
        int length = MIN_LENGTH + random.nextInt(MAX_LENGTH - MIN_LENGTH + 1);
        int halfV = 16 + random.nextInt(4);
        int roof = LeviathanGravePiece.ribHeight(length) + 6 + random.nextInt(3);
        long seed = random.nextLong();
        int halfU = LeviathanGravePiece.halfLength(length);

        LocalFrame frame = new LocalFrame(centerX, centerZ, rotation);
        int[][] samples = {{0, 0}, {halfU, 0}, {-halfU, 0}, {0, halfV}, {0, -halfV}};
        int oceanFloor = Integer.MAX_VALUE;
        for (int[] s : samples) {
            oceanFloor = Math.min(oceanFloor, context.chunkGenerator().getFirstOccupiedHeight(
                    frame.x(s[0], s[1]), frame.z(s[0], s[1]), Heightmap.Types.OCEAN_FLOOR_WG,
                    context.heightAccessor(), context.randomState()));
        }
        int lowest = context.heightAccessor().getMinBuildHeight() + 12;
        // At least 12 blocks of rock between the chamber roof and the sea floor.
        int floorY = Math.min(oceanFloor - roof - 14, 4);
        for (int attempt = 0; attempt < 6 && floorY >= lowest; attempt++, floorY -= 9) {
            int probeY = floorY + 4;
            Holder<Biome> biome = context.biomeSource().getNoiseBiome(
                    QuartPos.fromBlock(centerX), QuartPos.fromBlock(probeY), QuartPos.fromBlock(centerZ),
                    context.randomState().sampler());
            if (!context.validBiome().test(biome)) {
                continue;
            }
            BlockPos probe = new BlockPos(centerX, probeY, centerZ);
            int chosenFloor = floorY;
            return Optional.of(new GenerationStub(probe, builder -> builder.addPiece(
                    new LeviathanGravePiece(centerX, centerZ, chosenFloor, rotation, length,
                            Mth.clamp(halfV, 16, 19), roof, seed))));
        }
        return Optional.empty();
    }

    @Override
    public StructureType<?> type() {
        return ModStructures.LEVIATHAN_GRAVE.get();
    }
}
