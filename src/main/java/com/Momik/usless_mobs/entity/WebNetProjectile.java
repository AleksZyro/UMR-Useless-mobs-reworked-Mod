package com.Momik.usless_mobs.entity;

import com.Momik.usless_mobs.ritual.BossRitual;
import net.minecraft.core.particles.BlockParticleOption;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.projectile.ThrowableItemProjectile;
import net.minecraft.world.item.Item;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.phys.EntityHitResult;
import net.minecraft.world.phys.HitResult;

/**
 * Thrown web net (Wurfnetz): the first creature hit is bound for three seconds (Slowness IV, Weakness), a boss only
 * for one and a half seconds (Slowness II). Afterwards the target shakes nets off for five seconds: a net in that time
 * only shows the web, so several players cannot keep anything bound for good. A miss is a used net.
 */
public class WebNetProjectile extends ThrowableItemProjectile {
    public static final int BIND_TICKS = 60;
    public static final int BOSS_BIND_TICKS = 30;
    public static final int SHAKE_OFF_TICKS = 100;
    public static final String NET_FREE_UNTIL_KEY = "usless_mobs.NetFreeUntil";

    public WebNetProjectile(EntityType<? extends WebNetProjectile> type, Level level) {
        super(type, level);
    }

    public WebNetProjectile(Level level, LivingEntity owner) {
        super(com.Momik.usless_mobs.registry.ModEntities.WEB_NET.get(), owner, level);
    }

    @Override
    protected Item getDefaultItem() {
        return com.Momik.usless_mobs.registry.ModItems.WEB_NET.get();
    }

    /** Binds {@code target} unless it is still shaking off the last net; returns whether it was bound. */
    public static boolean bind(LivingEntity target, long now) {
        if (target.getPersistentData().getLong(NET_FREE_UNTIL_KEY) > now) {
            return false;
        }
        boolean boss = BossRitual.bossTypes().contains(target.getType());
        int ticks = boss ? BOSS_BIND_TICKS : BIND_TICKS;
        target.addEffect(new MobEffectInstance(MobEffects.MOVEMENT_SLOWDOWN, ticks, boss ? 1 : 3));
        if (!boss) {
            target.addEffect(new MobEffectInstance(MobEffects.WEAKNESS, ticks, 0));
        }
        target.getPersistentData().putLong(NET_FREE_UNTIL_KEY, now + ticks + SHAKE_OFF_TICKS);
        return true;
    }

    @Override
    protected void onHitEntity(EntityHitResult result) {
        super.onHitEntity(result);
        if (result.getEntity() instanceof LivingEntity target && this.level() instanceof ServerLevel level) {
            bind(target, level.getGameTime());
            level.sendParticles(new BlockParticleOption(ParticleTypes.BLOCK, Blocks.COBWEB.defaultBlockState()),
                    target.getX(), target.getY(0.5D), target.getZ(), 24, 0.4D, 0.4D, 0.4D, 0.05D);
        }
    }

    @Override
    protected void onHit(HitResult result) {
        super.onHit(result);
        if (!this.level().isClientSide) {
            this.level().playSound(null, this.blockPosition(), SoundEvents.WOOL_PLACE, SoundSource.PLAYERS, 0.8F, 0.7F);
            this.discard();
        }
    }
}
