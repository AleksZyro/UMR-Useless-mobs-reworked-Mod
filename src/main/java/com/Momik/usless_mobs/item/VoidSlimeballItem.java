package com.Momik.usless_mobs.item;

import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResultHolder;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.Vec3;

public class VoidSlimeballItem extends Item {
    private static final int COOLDOWN_TICKS = 240;

    public VoidSlimeballItem(Properties properties) {
        super(properties);
    }

    @Override
    public InteractionResultHolder<ItemStack> use(Level level, Player player, InteractionHand hand) {
        ItemStack stack = player.getItemInHand(hand);
        if (player.getCooldowns().isOnCooldown(this)) return InteractionResultHolder.fail(stack);
        if (!level.isClientSide) {
            Vec3 look = player.getLookAngle().normalize();
            boolean moved = false;
            for (int distance = 8; distance >= 2 && !moved; distance--) {
                moved = player.randomTeleport(player.getX() + look.x * distance,
                        player.getY() + look.y * distance,
                        player.getZ() + look.z * distance, true);
            }
            if (!moved) return InteractionResultHolder.fail(stack);
            ServerLevel server = (ServerLevel) level;
            server.sendParticles(ParticleTypes.PORTAL, player.getX(), player.getY(0.5D), player.getZ(),
                    28, 0.35D, 0.5D, 0.35D, 0.1D);
            level.playSound(null, player.blockPosition(), SoundEvents.ENDERMAN_TELEPORT,
                    SoundSource.PLAYERS, 0.8F, 1.2F);
            player.getCooldowns().addCooldown(this, COOLDOWN_TICKS);
            if (!player.getAbilities().instabuild) stack.shrink(1);
        }
        return InteractionResultHolder.sidedSuccess(stack, level.isClientSide);
    }
}
