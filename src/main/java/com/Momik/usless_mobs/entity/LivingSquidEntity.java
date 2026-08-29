package com.Momik.usless_mobs.entity;

import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.ai.attributes.AttributeSupplier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.animal.Squid;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.Level;

/** Dedicated UMR squid; vanilla squids keep their vanilla model and behaviour. */
public final class LivingSquidEntity extends Squid {
    public LivingSquidEntity(EntityType<? extends Squid> type, Level level) {
        super(type, level);
    }

    public static AttributeSupplier.Builder createAttributes() {
        return Squid.createAttributes()
                .add(Attributes.MAX_HEALTH, 14.0D);
    }

    @Override
    protected void dropCustomDeathLoot(DamageSource damageSource, int looting, boolean recentlyHit) {
        super.dropCustomDeathLoot(damageSource, looting, recentlyHit);
        int safeLooting = Math.max(0, looting);
        if (recentlyHit) {
            this.spawnAtLocation(new ItemStack(
                    com.Momik.usless_mobs.registry.ModItems.PRESSURIZED_INK_SAC.get(),
                    1 + this.random.nextInt(2 + safeLooting)));
        }
    }
}
