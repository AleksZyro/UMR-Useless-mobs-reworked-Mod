package com.Momik.usless_mobs.item;

import java.util.List;
import net.minecraft.ChatFormatting;
import net.minecraft.core.particles.ParticleOptions;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.SwordItem;
import net.minecraft.world.item.Tier;
import net.minecraft.world.item.TooltipFlag;
import net.minecraft.world.level.Level;
import org.jetbrains.annotations.Nullable;

public class UpgradedSlimeCoreSwordItem extends SwordItem {
    public enum Path {
        VOID("item.usless_mobs.void_slime_core_sword.tooltip", ChatFormatting.DARK_PURPLE, ParticleTypes.SCULK_SOUL),
        CELESTIAL("item.usless_mobs.celestial_slime_core_sword.tooltip", ChatFormatting.AQUA, ParticleTypes.END_ROD),
        BALANCE("item.usless_mobs.balance_slime_core_sword.tooltip", ChatFormatting.GOLD, ParticleTypes.WAX_ON);

        private final String tooltipKey;
        private final ChatFormatting color;
        private final ParticleOptions particle;

        Path(String tooltipKey, ChatFormatting color, ParticleOptions particle) {
            this.tooltipKey = tooltipKey;
            this.color = color;
            this.particle = particle;
        }
    }

    private final Path path;

    /** Balance (yin and yang): hits alternate between light (heals the wielder) and shadow (bonus damage). */
    public static final String YIN_YANG_TAG = "umr_yin_yang_shadow";
    public static final float LIGHT_HEAL = 3.0F;
    public static final float SHADOW_DAMAGE = 4.0F;

    /** True when the next hit of this stack is a shadow hit. */
    public static boolean nextIsShadow(ItemStack stack) {
        return stack.hasTag() && stack.getTag().getBoolean(YIN_YANG_TAG);
    }

    public UpgradedSlimeCoreSwordItem(Tier tier, int attackDamage, float attackSpeed, Path path, Properties properties) {
        super(tier, attackDamage, attackSpeed, properties);
        this.path = path;
    }

    @Override
    public boolean hurtEnemy(ItemStack stack, LivingEntity target, LivingEntity attacker) {
        boolean result = super.hurtEnemy(stack, target, attacker);
        if (!result) {
            return false;
        }

        if (path == Path.BALANCE) {
            yinYang(stack, target, attacker);
            return true;
        }
        target.addEffect(new MobEffectInstance(MobEffects.MOVEMENT_SLOWDOWN, 80, 1));
        target.addEffect(new MobEffectInstance(MobEffects.WEAKNESS, 90, path == Path.VOID ? 1 : 0));
        if (path == Path.VOID) {
            target.addEffect(new MobEffectInstance(MobEffects.WITHER, 70, 0));
        } else {
            target.addEffect(new MobEffectInstance(MobEffects.GLOWING, 120, 0));
            attacker.addEffect(new MobEffectInstance(MobEffects.ABSORPTION, 100, 0));
        }

        if (attacker.level() instanceof ServerLevel serverLevel) {
            serverLevel.sendParticles(path.particle, target.getX(), target.getY(0.7D), target.getZ(),
                    16, 0.35D, 0.35D, 0.35D, 0.04D);
            serverLevel.sendParticles(ParticleTypes.ITEM_SLIME, target.getX(), target.getY(0.55D), target.getZ(),
                    12, 0.3D, 0.25D, 0.3D, 0.03D);
        }
        return true;
    }

    /** One balance hit: light heals the wielder, shadow deals bonus damage and weakens; then the side flips. */
    private static void yinYang(ItemStack stack, LivingEntity target, LivingEntity attacker) {
        boolean shadow = nextIsShadow(stack);
        stack.getOrCreateTag().putBoolean(YIN_YANG_TAG, !shadow);
        ServerLevel serverLevel = attacker.level() instanceof ServerLevel s ? s : null;
        if (shadow) {
            int invulnerable = target.invulnerableTime;
            target.invulnerableTime = 0;   // the sword hit just set it; the shadow strike lands on top
            target.hurt(attacker.damageSources().indirectMagic(attacker, attacker), SHADOW_DAMAGE);
            target.invulnerableTime = Math.max(target.invulnerableTime, invulnerable);
            target.addEffect(new MobEffectInstance(MobEffects.WEAKNESS, 60, 1));
            if (serverLevel != null) {
                serverLevel.sendParticles(ParticleTypes.SQUID_INK, target.getX(), target.getY(0.6D), target.getZ(),
                        18, 0.3D, 0.35D, 0.3D, 0.04D);
                serverLevel.sendParticles(ParticleTypes.SCULK_SOUL, target.getX(), target.getY(0.8D), target.getZ(),
                        6, 0.25D, 0.25D, 0.25D, 0.02D);
                serverLevel.playSound(null, target.blockPosition(), net.minecraft.sounds.SoundEvents.SCULK_SHRIEKER_SHRIEK,
                        net.minecraft.sounds.SoundSource.PLAYERS, 0.35F, 1.6F);
            }
        } else {
            attacker.heal(LIGHT_HEAL);
            if (serverLevel != null) {
                serverLevel.sendParticles(ParticleTypes.END_ROD, attacker.getX(), attacker.getY(0.7D), attacker.getZ(),
                        14, 0.3D, 0.45D, 0.3D, 0.03D);
                serverLevel.sendParticles(ParticleTypes.WAX_ON, target.getX(), target.getY(0.7D), target.getZ(),
                        10, 0.3D, 0.3D, 0.3D, 0.04D);
                serverLevel.playSound(null, attacker.blockPosition(), net.minecraft.sounds.SoundEvents.AMETHYST_BLOCK_CHIME,
                        net.minecraft.sounds.SoundSource.PLAYERS, 0.9F, 1.3F);
            }
        }
    }

    @Override
    public boolean isFoil(ItemStack stack) {
        return true;
    }

    @Override
    public void appendHoverText(ItemStack stack, @Nullable Level level, List<Component> tooltip, TooltipFlag flag) {
        tooltip.add(Component.translatable(path.tooltipKey).withStyle(path.color));
        if (path == Path.BALANCE) {
            tooltip.add(Component.translatable(nextIsShadow(stack)
                    ? "item.usless_mobs.balance_slime_core_sword.next_shadow"
                    : "item.usless_mobs.balance_slime_core_sword.next_light").withStyle(ChatFormatting.GRAY));
        }
        tooltip.add(Component.translatable("item.usless_mobs.upgraded_slime_core_sword.tooltip.no_knockback").withStyle(ChatFormatting.GRAY));
    }

    @Override
    public boolean onEntitySwing(ItemStack stack, LivingEntity entity) {
        return WeaponFx.swing(stack, entity);
    }
}
