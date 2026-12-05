package com.Momik.usless_mobs.item;

import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResultHolder;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.Level;

public class CoralScaleItem extends Item {
    private static final int COOLDOWN_TICKS = 500;

    public CoralScaleItem(Properties properties) { super(properties); }

    @Override
    public InteractionResultHolder<ItemStack> use(Level level, Player player, InteractionHand hand) {
        ItemStack stack = player.getItemInHand(hand);
        if (player.getCooldowns().isOnCooldown(this) || !player.isInWaterOrBubble()) {
            return InteractionResultHolder.fail(stack);
        }
        if (!level.isClientSide) {
            player.addEffect(new MobEffectInstance(MobEffects.WATER_BREATHING, 600, 0));
            player.addEffect(new MobEffectInstance(MobEffects.DAMAGE_RESISTANCE, 200, 0));
            ((ServerLevel) level).sendParticles(ParticleTypes.BUBBLE, player.getX(), player.getY(0.5D), player.getZ(),
                    30, 0.5D, 0.6D, 0.5D, 0.06D);
            level.playSound(null, player.blockPosition(), SoundEvents.CONDUIT_ACTIVATE,
                    SoundSource.PLAYERS, 0.7F, 1.2F);
            player.getCooldowns().addCooldown(this, COOLDOWN_TICKS);
            if (!player.getAbilities().instabuild) stack.shrink(1);
        }
        return InteractionResultHolder.sidedSuccess(stack, level.isClientSide);
    }
}
