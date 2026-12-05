package com.Momik.usless_mobs.entity;

import com.Momik.usless_mobs.Usless_mobs;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.LivingEntity;
import net.minecraftforge.event.entity.living.LivingDeathEvent;
import net.minecraftforge.event.entity.living.LivingHurtEvent;
import net.minecraftforge.eventbus.api.EventPriority;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.common.Mod;

/** Server-side triggers for the shared Blockbench clips (hurt, death, melee attack). */
@Mod.EventBusSubscriber(modid = Usless_mobs.MODID, bus = Mod.EventBusSubscriber.Bus.FORGE)
public final class UmrMobAnimationEvents {
    private UmrMobAnimationEvents() {
    }

    @SubscribeEvent(priority = EventPriority.LOWEST)
    public static void onHurt(LivingHurtEvent event) {
        LivingEntity target = event.getEntity();
        if (event.isCanceled() || target.level().isClientSide) return;
        if (target instanceof UmrBlockbenchMob mob && target.getHealth() - event.getAmount() > 0) {
            mob.triggerAnim(UmrBlockbenchMob.ACTION, "hurt");
        }
        Entity attacker = event.getSource().getEntity();
        // Melee only: the attacker itself dealt the damage (no arrow, potion or summon).
        if (attacker instanceof UmrBlockbenchMob mob && mob.umrAutoAttackAnimation()
                && event.getSource().getDirectEntity() == attacker) {
            mob.triggerAnim(UmrBlockbenchMob.ACTION, "attack");
        }
    }

    @SubscribeEvent(priority = EventPriority.LOWEST)
    public static void onDeath(LivingDeathEvent event) {
        if (!event.isCanceled() && !event.getEntity().level().isClientSide
                && event.getEntity() instanceof UmrBlockbenchMob mob) {
            mob.triggerAnim(UmrBlockbenchMob.ACTION, "death");
        }
    }
}
