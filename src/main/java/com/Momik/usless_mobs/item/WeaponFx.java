package com.Momik.usless_mobs.item;

import com.Momik.usless_mobs.Usless_mobs;
import com.Momik.usless_mobs.registry.ModSounds;
import java.util.Map;
import net.minecraft.core.particles.DustParticleOptions;
import net.minecraft.core.particles.ParticleOptions;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraftforge.event.entity.living.LivingHurtEvent;
import net.minecraftforge.eventbus.api.EventPriority;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.common.Mod;
import net.minecraftforge.registries.ForgeRegistries;
import org.joml.Vector3f;

/**
 * Swing and hit feedback of the UMR blades and the battle axe (own sounds, set particles). Scythes keep their own
 * reaping sounds and soul slashes (ScytheItem). Swing sounds come from Item#onEntitySwing, which also runs on the
 * server for every swing (hit or miss); hit accents from the hurt event of a melee hit with the weapon in hand.
 */
@Mod.EventBusSubscriber(modid = Usless_mobs.MODID)
public final class WeaponFx {
    public enum Set { VOID, CELESTIAL, LIVING, SLIME, BALANCE }

    private record Weapon(Set set, boolean heavy) {}

    private static final Map<String, Weapon> WEAPONS = Map.ofEntries(
            Map.entry("schleimkern_schwert", new Weapon(Set.SLIME, false)),
            Map.entry("netherite_slime_core_sword", new Weapon(Set.SLIME, false)),
            Map.entry("void_slime_core_sword", new Weapon(Set.VOID, false)),
            Map.entry("true_void_sword", new Weapon(Set.VOID, false)),
            Map.entry("celestial_slime_core_sword", new Weapon(Set.CELESTIAL, false)),
            Map.entry("true_celestial_sword", new Weapon(Set.CELESTIAL, false)),
            Map.entry("balance_slime_core_sword", new Weapon(Set.BALANCE, false)),
            Map.entry("true_living_axe", new Weapon(Set.LIVING, true)),
            // the four path axes (tools that are also weapons)
            Map.entry("voidbound_axe", new Weapon(Set.VOID, true)),
            Map.entry("celestial_axe", new Weapon(Set.CELESTIAL, true)),
            Map.entry("living_axe", new Weapon(Set.LIVING, true)),
            Map.entry("balance_axe", new Weapon(Set.BALANCE, true)));

    /** The weapons with own swing and hit feedback (item ids). */
    public static java.util.Set<String> weaponIds() {
        return WEAPONS.keySet();
    }

    private WeaponFx() {}

    private static Weapon weapon(ItemStack stack) {
        ResourceLocation id = ForgeRegistries.ITEMS.getKey(stack.getItem());
        return id != null && Usless_mobs.MODID.equals(id.getNamespace()) ? WEAPONS.get(id.getPath()) : null;
    }

    /** From Item#onEntitySwing: a whoosh for every swing; returns false so the swing itself goes on. */
    public static boolean swing(ItemStack stack, LivingEntity entity) {
        Weapon weapon = weapon(stack);
        if (weapon != null && entity.level() instanceof ServerLevel level) {
            level.playSound(null, entity.getX(), entity.getY(1.0D), entity.getZ(),
                    weapon.heavy() ? ModSounds.WEAPON_HEAVY_SWING.get() : ModSounds.WEAPON_SWORD_SWING.get(),
                    SoundSource.PLAYERS, weapon.heavy() ? 0.8F : 0.6F, 0.92F + level.random.nextFloat() * 0.16F);
        }
        return false;
    }

    public static SoundEvent hitSound(Set set) {
        return switch (set) {
            case VOID -> ModSounds.WEAPON_VOID_HIT.get();
            case CELESTIAL -> ModSounds.WEAPON_CELESTIAL_HIT.get();
            case LIVING -> ModSounds.WEAPON_LIVING_HIT.get();
            case SLIME -> ModSounds.WEAPON_SLIME_HIT.get();
            case BALANCE -> ModSounds.WEAPON_BALANCE_HIT.get();
        };
    }

    private static ParticleOptions hitParticle(Set set) {
        return switch (set) {
            case VOID -> ParticleTypes.REVERSE_PORTAL;
            case CELESTIAL -> new DustParticleOptions(new Vector3f(1.0F, 0.9F, 0.45F), 1.1F);
            case LIVING -> ParticleTypes.COMPOSTER;
            case SLIME -> ParticleTypes.ITEM_SLIME;
            case BALANCE -> ParticleTypes.END_ROD;
        };
    }

    /** A melee hit with one of the weapons in the main hand: the set's hit accent and a small burst on the target. */
    @SubscribeEvent(priority = EventPriority.LOWEST)
    public static void onHurt(LivingHurtEvent event) {
        if (event.isCanceled() || !(event.getSource().getDirectEntity() instanceof Player player)
                || !(event.getEntity().level() instanceof ServerLevel level)) {
            return;
        }
        Weapon weapon = weapon(player.getMainHandItem());
        if (weapon == null) {
            return;
        }
        LivingEntity target = event.getEntity();
        level.playSound(null, target.getX(), target.getY(0.6D), target.getZ(), hitSound(weapon.set()), SoundSource.PLAYERS,
                0.8F, 0.92F + level.random.nextFloat() * 0.16F);
        level.sendParticles(hitParticle(weapon.set()), target.getX(), target.getY(0.6D), target.getZ(), 8, 0.25D, 0.3D, 0.25D, 0.03D);
    }
}
