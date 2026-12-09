package com.Momik.usless_mobs.item;

import com.Momik.usless_mobs.registry.ModEntities;
import java.util.List;
import net.minecraft.ChatFormatting;
import net.minecraft.core.BlockPos;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.tags.BlockTags;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.MobSpawnType;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.TooltipFlag;
import net.minecraft.world.item.context.UseOnContext;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockState;
import net.mysith.silverfish.CorruptedSilverfishQueenEntity;
import org.jetbrains.annotations.Nullable;

/**
 * Verderbter Lockruf: blown on deep stone (stone, deepslate, tuff, infested stone; below height 40 in the Overworld),
 * it calls the Silberfisch-Königin out of the rock.
 */
public class CorruptedLureItem extends Item {
    public static final int MAX_Y = 40;

    public CorruptedLureItem(Properties properties) {
        super(properties);
    }

    public static boolean isDeepStone(Level level, BlockPos pos) {
        BlockState state = level.getBlockState(pos);
        boolean stone = state.is(BlockTags.BASE_STONE_OVERWORLD) || state.is(Blocks.INFESTED_STONE)
                || state.is(Blocks.INFESTED_DEEPSLATE) || state.is(Blocks.INFESTED_COBBLESTONE);
        return stone && pos.getY() < MAX_Y && level.dimension() == Level.OVERWORLD;
    }

    /** Raises the queen on top of the stone; null if nothing could spawn. */
    @Nullable
    public static CorruptedSilverfishQueenEntity summon(ServerLevel level, BlockPos stone, @Nullable Player caller) {
        CorruptedSilverfishQueenEntity queen = ModEntities.CORRUPTED_SILVERFISH_QUEEN.get().create(level);
        if (queen == null) {
            return null;
        }
        queen.moveTo(stone.getX() + 0.5D, stone.getY() + 1.0D, stone.getZ() + 0.5D, level.random.nextFloat() * 360.0F, 0.0F);
        queen.finalizeSpawn(level, level.getCurrentDifficultyAt(stone), MobSpawnType.MOB_SUMMONED, null, null);
        com.Momik.usless_mobs.ritual.BossRitual.Failure failure = com.Momik.usless_mobs.ritual.BossRitual.check(level, queen);
        if (failure != null) {
            com.Momik.usless_mobs.ritual.BossRitual.tell(caller, failure);
            return null;
        }
        queen.setPersistenceRequired();
        if (caller != null && !caller.isCreative()) {
            queen.setTarget(caller);
        }
        if (!level.addFreshEntity(queen)) {
            return null;
        }
        level.levelEvent(2001, stone, net.minecraft.world.level.block.Block.getId(level.getBlockState(stone)));
        level.playSound(null, stone, SoundEvents.SILVERFISH_AMBIENT, SoundSource.HOSTILE, 2.0F, 0.5F);
        level.playSound(null, stone, SoundEvents.SCULK_SHRIEKER_SHRIEK, SoundSource.HOSTILE, 1.0F, 0.7F);
        return queen;
    }

    @Override
    public InteractionResult useOn(UseOnContext context) {
        Level level = context.getLevel();
        Player player = context.getPlayer();
        BlockPos pos = context.getClickedPos();
        if (!isDeepStone(level, pos)) {
            if (player != null && !level.isClientSide) {
                player.displayClientMessage(Component.translatable("item.usless_mobs.corrupted_lure.needs_stone", MAX_Y)
                        .withStyle(ChatFormatting.GRAY), true);
            }
            return InteractionResult.FAIL;
        }
        if (level.isClientSide) {
            return InteractionResult.SUCCESS;
        }
        if (summon((ServerLevel) level, pos, player) == null) {
            return InteractionResult.FAIL;
        }
        if (player != null) {
            if (!player.getAbilities().instabuild) {
                context.getItemInHand().shrink(1);
            }
            player.displayClientMessage(Component.translatable("item.usless_mobs.corrupted_lure.used")
                    .withStyle(ChatFormatting.DARK_PURPLE), true);
        }
        return InteractionResult.CONSUME;
    }

    @Override
    public void appendHoverText(ItemStack stack, @Nullable Level level, List<Component> tooltip, TooltipFlag flag) {
        tooltip.add(Component.translatable("item.usless_mobs.corrupted_lure.tooltip", MAX_Y).withStyle(ChatFormatting.DARK_PURPLE));
    }
}
