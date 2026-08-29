package com.Momik.usless_mobs.entity;

import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.ai.attributes.AttributeSupplier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.GlowSquid;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.Level;

/** Dedicated UMR glow squid; vanilla glow squids retain their vanilla model. */
public final class LivingGlowSquidEntity extends GlowSquid {
    public LivingGlowSquidEntity(EntityType<? extends GlowSquid> type, Level level) {
        super(type, level);
    }

    public static AttributeSupplier.Builder createAttributes() {
        return GlowSquid.createAttributes()
                .add(Attributes.MAX_HEALTH, 16.0D);
    }

    @Override
    protected void dropCustomDeathLoot(DamageSource damageSource, int looting, boolean recentlyHit) {
        super.dropCustomDeathLoot(damageSource, looting, recentlyHit);
        int safeLooting = Math.max(0, looting);
        if (recentlyHit && this.random.nextFloat() < Math.min(0.80F, 0.40F + safeLooting * 0.10F)) {
            this.spawnAtLocation(new ItemStack(com.Momik.usless_mobs.registry.ModItems.GLOW_FLARE.get()));
        }
    }
}
