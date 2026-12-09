package com.Momik.usless_mobs.event;

import com.Momik.usless_mobs.Usless_mobs;
import com.Momik.usless_mobs.registry.ModItems;
import com.Momik.usless_mobs.ritual.RitualOfferings;
import net.minecraft.ChatFormatting;
import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.Vec3;
import net.minecraftforge.event.entity.player.PlayerInteractEvent;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.common.Mod;

/**
 * Laying ritual offerings onto an altar and taking them back (UMR Repath).
 * <ul>
 *   <li>Living Warden: right-click moss or rooted dirt with Living Tissue (shown as roots) or a Frost Core (an iced
 *   bud, with snowflakes); a self-built altar works the same as the one in the Living Grove.</li>
 *   <li>Witch Boss: right-click a brewing stand with Shadowtooth, Glow Flare or Axolotl Gills. Only these three
 *   are taken; every other item (and an empty hand) still opens the brewing stand as usual, and brewing never
 *   touches the offerings.</li>
 *   <li>Sneak with an empty hand on the altar: take your newest offering back.</li>
 * </ul>
 * The Nature Crystal on the altar then starts the fight and consumes the offerings only if the boss appears.
 */
@Mod.EventBusSubscriber(modid = Usless_mobs.MODID)
public final class RitualOfferingHandler {
    private RitualOfferingHandler() {}

    static boolean isLivingAltar(BlockState state) {
        return state.is(Blocks.MOSS_BLOCK) || state.is(Blocks.ROOTED_DIRT);
    }

    static boolean isWitchAltar(BlockState state) {
        return state.is(Blocks.BREWING_STAND);
    }

    /** Where an offering floats above the altar block (relative to its bottom centre); null if it is no offering here. */
    static Vec3 slot(BlockState altar, Item item) {
        if (isLivingAltar(altar)) {
            if (item == ModItems.LIVING_TISSUE.get()) return new Vec3(-0.28D, 1.25D, 0.0D);
            if (item == ModItems.FROST_CORE.get()) return new Vec3(0.28D, 1.25D, 0.0D);
        } else if (isWitchAltar(altar)) {
            if (item == ModItems.SHADOWTOOTH.get()) return new Vec3(-0.32D, 1.15D, 0.0D);
            if (item == ModItems.GLOW_FLARE.get()) return new Vec3(0.0D, 1.3D, 0.0D);
            if (item == ModItems.AXOLOTL_GILLS.get()) return new Vec3(0.32D, 1.15D, 0.0D);
        }
        return null;
    }

    @SubscribeEvent
    public static void onRightClickBlock(PlayerInteractEvent.RightClickBlock event) {
        // the Nature Crystal on a brewing stand is the ritual, not "open the brewing stand" (both sides, so the client
        // does not predict the menu either)
        if (event.getItemStack().is(ModItems.NATURE_CRYSTAL.get()) && isWitchAltar(event.getLevel().getBlockState(event.getPos()))) {
            event.setUseBlock(net.minecraftforge.eventbus.api.Event.Result.DENY);
            return;
        }
        if (!(event.getLevel() instanceof ServerLevel level) || !com.Momik.usless_mobs.repath.RepathPack.isEnabled(level.getServer())) {
            return;
        }
        Player player = event.getEntity();
        BlockPos pos = event.getPos();
        BlockState state = level.getBlockState(pos);
        if (!isLivingAltar(state) && !isWitchAltar(state)) {
            return;
        }
        ItemStack held = event.getItemStack();
        if (held.isEmpty() && player.isShiftKeyDown()) {
            if (event.getHand() != net.minecraft.world.InteractionHand.MAIN_HAND) return;
            ItemStack back = RitualOfferings.takeBack(level, pos, player);
            if (back != null) {
                player.displayClientMessage(Component.translatable("ritual.usless_mobs.offering.taken", back.getHoverName())
                        .withStyle(ChatFormatting.GRAY), true);
                level.playSound(null, pos, SoundEvents.ITEM_PICKUP, SoundSource.PLAYERS, 0.6F, 1.0F);
                cancel(event);
            }
            return;
        }
        Vec3 slot = slot(state, held.getItem());
        if (slot == null) {
            return;
        }
        if (!RitualOfferings.lay(level, pos, player, held, slot)) {
            player.displayClientMessage(Component.translatable("ritual.usless_mobs.offering.already", held.getHoverName())
                    .withStyle(ChatFormatting.GRAY), true);
            cancel(event);
            return;
        }
        Vec3 at = Vec3.atBottomCenterOf(pos).add(slot);
        if (held.is(ModItems.FROST_CORE.get())) {
            level.sendParticles(ParticleTypes.SNOWFLAKE, at.x, at.y, at.z, 12, 0.15D, 0.15D, 0.15D, 0.01D);
            level.playSound(null, pos, SoundEvents.GLASS_PLACE, SoundSource.BLOCKS, 0.8F, 1.4F);
        } else if (held.is(ModItems.LIVING_TISSUE.get())) {
            level.sendParticles(ParticleTypes.COMPOSTER, at.x, at.y, at.z, 12, 0.2D, 0.15D, 0.2D, 0.01D);
            level.playSound(null, pos, SoundEvents.ROOTED_DIRT_PLACE, SoundSource.BLOCKS, 0.9F, 0.9F);
        } else {
            level.sendParticles(ParticleTypes.WITCH, at.x, at.y, at.z, 10, 0.15D, 0.15D, 0.15D, 0.01D);
            level.playSound(null, pos, SoundEvents.BREWING_STAND_BREW, SoundSource.BLOCKS, 0.5F, 1.3F);
        }
        player.displayClientMessage(Component.translatable("ritual.usless_mobs.offering.laid").withStyle(ChatFormatting.DARK_GREEN), true);
        cancel(event);
    }

    private static void cancel(PlayerInteractEvent.RightClickBlock event) {
        event.setCancellationResult(InteractionResult.SUCCESS);
        event.setCanceled(true);
    }
}
