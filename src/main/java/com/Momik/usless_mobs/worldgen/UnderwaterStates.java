package com.Momik.usless_mobs.worldgen;

import net.minecraft.core.Direction;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.MultifaceBlock;
import net.minecraft.world.level.block.PointedDripstoneBlock;
import net.minecraft.world.level.block.RotatedPillarBlock;
import net.minecraft.world.level.block.SeaPickleBlock;
import net.minecraft.world.level.block.SlabBlock;
import net.minecraft.world.level.block.StairBlock;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.properties.BlockStateProperties;
import net.minecraft.world.level.block.state.properties.DripstoneThickness;
import net.minecraft.world.level.block.state.properties.Half;
import net.minecraft.world.level.block.state.properties.SlabType;

/** Block states for structures that are built entirely under water. */
final class UnderwaterStates {
    private UnderwaterStates() {
    }

    static BlockState waterlogged(BlockState state) {
        return state.hasProperty(BlockStateProperties.WATERLOGGED)
                ? state.setValue(BlockStateProperties.WATERLOGGED, true)
                : state;
    }

    static BlockState bone(Direction.Axis axis) {
        return Blocks.BONE_BLOCK.defaultBlockState().setValue(RotatedPillarBlock.AXIS, axis);
    }

    static BlockState dripstone(Direction tip, DripstoneThickness thickness) {
        return Blocks.POINTED_DRIPSTONE.defaultBlockState()
                .setValue(PointedDripstoneBlock.TIP_DIRECTION, tip)
                .setValue(PointedDripstoneBlock.THICKNESS, thickness)
                .setValue(PointedDripstoneBlock.WATERLOGGED, true);
    }

    static BlockState pickles(int count) {
        return Blocks.SEA_PICKLE.defaultBlockState()
                .setValue(SeaPickleBlock.PICKLES, Math.max(1, Math.min(4, count)))
                .setValue(SeaPickleBlock.WATERLOGGED, true);
    }

    static BlockState slab(Block block) {
        return block.defaultBlockState()
                .setValue(SlabBlock.TYPE, SlabType.BOTTOM)
                .setValue(SlabBlock.WATERLOGGED, true);
    }

    static BlockState stairs(Block block, Direction facing, boolean upsideDown) {
        return block.defaultBlockState()
                .setValue(StairBlock.FACING, facing)
                .setValue(StairBlock.HALF, upsideDown ? Half.TOP : Half.BOTTOM)
                .setValue(StairBlock.WATERLOGGED, true);
    }

    /** Glow lichen attached to the face of the block lying in {@code towardSupport}. */
    static BlockState glowLichen(Direction towardSupport) {
        return Blocks.GLOW_LICHEN.defaultBlockState()
                .setValue(MultifaceBlock.getFaceProperty(towardSupport), true)
                .setValue(BlockStateProperties.WATERLOGGED, true);
    }

    static BlockState coralFan(int variant, boolean dead) {
        Block block = switch (Math.floorMod(variant, 5)) {
            case 0 -> dead ? Blocks.DEAD_TUBE_CORAL_FAN : Blocks.TUBE_CORAL_FAN;
            case 1 -> dead ? Blocks.DEAD_BRAIN_CORAL_FAN : Blocks.BRAIN_CORAL_FAN;
            case 2 -> dead ? Blocks.DEAD_BUBBLE_CORAL_FAN : Blocks.BUBBLE_CORAL_FAN;
            case 3 -> dead ? Blocks.DEAD_FIRE_CORAL_FAN : Blocks.FIRE_CORAL_FAN;
            default -> dead ? Blocks.DEAD_HORN_CORAL_FAN : Blocks.HORN_CORAL_FAN;
        };
        return waterlogged(block.defaultBlockState());
    }

    static BlockState coralBlock(int variant) {
        return switch (Math.floorMod(variant, 5)) {
            case 0 -> Blocks.TUBE_CORAL_BLOCK.defaultBlockState();
            case 1 -> Blocks.BRAIN_CORAL_BLOCK.defaultBlockState();
            case 2 -> Blocks.BUBBLE_CORAL_BLOCK.defaultBlockState();
            case 3 -> Blocks.FIRE_CORAL_BLOCK.defaultBlockState();
            default -> Blocks.HORN_CORAL_BLOCK.defaultBlockState();
        };
    }
}
