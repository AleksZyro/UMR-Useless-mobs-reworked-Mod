package com.Momik.usless_mobs.event;

import com.Momik.usless_mobs.Usless_mobs;
import com.Momik.usless_mobs.item.NetheriteSlimeCoreSwordItem;
import com.Momik.usless_mobs.item.UpgradedSlimeCoreSwordItem;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.item.Item;
import net.minecraftforge.event.entity.living.LivingKnockBackEvent;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.common.Mod;

/**
 * "Kein Rückstoss": the Netherite Slime Core Sword and the three upgraded slime core swords (void, celestial,
 * balance) keep their target close for combos. The knockback of a hit with one of them is cancelled. The
 * attacker is the target's last attacker of this tick (set in LivingEntity#hurt right before the knockback).
 */
@Mod.EventBusSubscriber(modid = Usless_mobs.MODID, bus = Mod.EventBusSubscriber.Bus.FORGE)
public final class SlimeCoreKnockbackHandler {
    private SlimeCoreKnockbackHandler() {
    }

    public static boolean keepsTargetClose(Item item) {
        return item instanceof NetheriteSlimeCoreSwordItem || item instanceof UpgradedSlimeCoreSwordItem;
    }

    @SubscribeEvent
    public static void onKnockback(LivingKnockBackEvent event) {
        LivingEntity target = event.getEntity();
        LivingEntity attacker = target.getLastHurtByMob();
        if (attacker == null || target.getLastHurtByMobTimestamp() != target.tickCount) {
            return;
        }
        if (keepsTargetClose(attacker.getMainHandItem().getItem())) {
            event.setCanceled(true);
        }
    }
}
