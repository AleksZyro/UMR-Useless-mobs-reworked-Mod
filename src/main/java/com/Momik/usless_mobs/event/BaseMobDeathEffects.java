package com.Momik.usless_mobs.event;

import com.Momik.usless_mobs.Usless_mobs;
import com.Momik.usless_mobs.entity.BlueSlimeEntity;
import com.Momik.usless_mobs.entity.CelestialSlimeEntity;
import com.Momik.usless_mobs.entity.CoralDrownedEntity;
import com.Momik.usless_mobs.entity.EnderSlimeEntity;
import com.Momik.usless_mobs.entity.FrostStrayEntity;
import com.Momik.usless_mobs.entity.GiantSquidEntity;
import com.Momik.usless_mobs.entity.HelpingAllayEntity;
import com.Momik.usless_mobs.entity.LivingAxolotlEntity;
import com.Momik.usless_mobs.entity.LivingBatEntity;
import com.Momik.usless_mobs.entity.LivingBossEntity;
import com.Momik.usless_mobs.entity.LivingGlowSquidEntity;
import com.Momik.usless_mobs.entity.LivingOcelotEntity;
import com.Momik.usless_mobs.entity.LivingPolarBearEntity;
import com.Momik.usless_mobs.entity.LivingSquidEntity;
import com.Momik.usless_mobs.entity.KingSlimeEntity;
import com.Momik.usless_mobs.entity.OctopusEntity;
import com.Momik.usless_mobs.entity.RootedHuskEntity;
import com.Momik.usless_mobs.entity.WebCaveSpiderEntity;
import com.Momik.usless_mobs.entity.WitchBossEntity;
import net.minecraft.core.particles.ParticleOptions;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.MobCategory;
import net.minecraftforge.event.entity.living.LivingDeathEvent;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.common.Mod;
import net.mysith.silverfish.CorruptedSilverfishEntity;
import net.mysith.entity.SoulEndermite;
import net.mysith.entity.VoidReaperEntity;

/** One bounded, family-specific audiovisual burst when a base UMR mob dies. */
@Mod.EventBusSubscriber(modid = Usless_mobs.MODID)
public final class BaseMobDeathEffects {
    private BaseMobDeathEffects() {
    }

    @SubscribeEvent
    public static void onDeath(LivingDeathEvent event) {
        LivingEntity entity = event.getEntity();
        if (!(entity.level() instanceof ServerLevel level)) {
            return;
        }

        if (entity instanceof CelestialSlimeEntity) {
            emit(level, entity, ParticleTypes.END_ROD, ParticleTypes.GLOW,
                    SoundEvents.BEACON_DEACTIVATE, 1.35F);
        } else if (entity instanceof EnderSlimeEntity) {
            emit(level, entity, ParticleTypes.PORTAL, ParticleTypes.REVERSE_PORTAL,
                    SoundEvents.ENDERMAN_TELEPORT, 0.72F);
        } else if (entity instanceof BlueSlimeEntity) {
            emit(level, entity, ParticleTypes.ITEM_SLIME, ParticleTypes.SPLASH,
                    SoundEvents.SLIME_SQUISH, 0.68F);
        } else if (entity instanceof KingSlimeEntity) {
            emit(level, entity, ParticleTypes.ITEM_SLIME, ParticleTypes.EXPLOSION,
                    SoundEvents.SLIME_DEATH, 0.48F);
        } else if (entity instanceof CorruptedSilverfishEntity) {
            emit(level, entity, ParticleTypes.SCULK_SOUL, ParticleTypes.ASH,
                    SoundEvents.SCULK_SHRIEKER_SHRIEK, 1.28F);
        } else if (entity instanceof SoulEndermite) {
            emit(level, entity, ParticleTypes.SOUL_FIRE_FLAME, ParticleTypes.SCULK_SOUL,
                    SoundEvents.SOUL_ESCAPE, 1.34F);
        } else if (entity instanceof VoidReaperEntity) {
            emit(level, entity, ParticleTypes.REVERSE_PORTAL, ParticleTypes.SCULK_SOUL,
                    SoundEvents.WITHER_DEATH, 0.52F);
        } else if (entity instanceof GiantSquidEntity) {
            emit(level, entity, ParticleTypes.SQUID_INK, ParticleTypes.BUBBLE_COLUMN_UP,
                    SoundEvents.ELDER_GUARDIAN_DEATH, 0.58F);
        } else if (entity instanceof LivingBossEntity) {
            emit(level, entity, ParticleTypes.SPORE_BLOSSOM_AIR, ParticleTypes.COMPOSTER,
                    SoundEvents.ROOTED_DIRT_BREAK, 0.58F);
        } else if (entity instanceof FrostStrayEntity) {
            emit(level, entity, ParticleTypes.SNOWFLAKE, ParticleTypes.ITEM_SNOWBALL,
                    SoundEvents.GLASS_BREAK, 1.25F);
        } else if (entity instanceof WebCaveSpiderEntity) {
            emit(level, entity, ParticleTypes.POOF, ParticleTypes.ITEM_SLIME,
                    SoundEvents.SPIDER_DEATH, 0.72F);
        } else if (entity instanceof CoralDrownedEntity) {
            emit(level, entity, ParticleTypes.NAUTILUS, ParticleTypes.BUBBLE,
                    SoundEvents.TRIDENT_RETURN, 0.72F);
        } else if (entity instanceof OctopusEntity) {
            emit(level, entity, ParticleTypes.SQUID_INK, ParticleTypes.BUBBLE,
                    SoundEvents.SQUID_SQUIRT, 0.78F);
        } else if (entity instanceof WitchBossEntity) {
            emit(level, entity, ParticleTypes.WITCH, ParticleTypes.REVERSE_PORTAL,
                    SoundEvents.WITCH_DEATH, 0.68F);
        } else if (entity instanceof HelpingAllayEntity) {
            emit(level, entity, ParticleTypes.GLOW, ParticleTypes.END_ROD,
                    SoundEvents.ALLAY_DEATH, 1.30F);
        } else if (entity instanceof LivingGlowSquidEntity) {
            emit(level, entity, ParticleTypes.GLOW, ParticleTypes.BUBBLE,
                    SoundEvents.GLOW_SQUID_DEATH, 0.82F);
        } else if (entity instanceof LivingSquidEntity) {
            emit(level, entity, ParticleTypes.SQUID_INK, ParticleTypes.BUBBLE,
                    SoundEvents.SQUID_DEATH, 0.74F);
        } else if (entity instanceof LivingPolarBearEntity) {
            emit(level, entity, ParticleTypes.SNOWFLAKE, ParticleTypes.CLOUD,
                    SoundEvents.POLAR_BEAR_DEATH, 0.76F);
        } else if (entity instanceof LivingAxolotlEntity) {
            emit(level, entity, ParticleTypes.BUBBLE, ParticleTypes.HEART,
                    SoundEvents.AXOLOTL_DEATH, 1.18F);
        } else if (entity instanceof LivingOcelotEntity) {
            emit(level, entity, ParticleTypes.CLOUD, ParticleTypes.CRIT,
                    SoundEvents.CAT_DEATH, 1.08F);
        } else if (entity instanceof LivingBatEntity) {
            emit(level, entity, ParticleTypes.SCULK_SOUL, ParticleTypes.POOF,
                    SoundEvents.BAT_DEATH, 0.82F);
        } else if (entity instanceof RootedHuskEntity) {
            emit(level, entity, ParticleTypes.SPORE_BLOSSOM_AIR, ParticleTypes.ASH,
                    SoundEvents.HUSK_DEATH, 0.72F);
        }
    }

    private static void emit(ServerLevel level, LivingEntity entity,
                             ParticleOptions primary, ParticleOptions secondary,
                             SoundEvent sound, float pitch) {
        int count = Math.min(48, 10 + (int) Math.ceil(entity.getBbWidth() * 6.0F));
        double spreadXz = Math.max(0.22D, entity.getBbWidth() * 0.34D);
        double spreadY = Math.max(0.18D, entity.getBbHeight() * 0.22D);
        level.sendParticles(primary, entity.getX(), entity.getY(0.48D), entity.getZ(),
                count, spreadXz, spreadY, spreadXz, 0.035D);
        level.sendParticles(secondary, entity.getX(), entity.getY(0.42D), entity.getZ(),
                Math.max(4, count / 3), spreadXz * 0.72D, spreadY * 0.72D,
                spreadXz * 0.72D, 0.025D);
        SoundSource source = entity.getType().getCategory() == MobCategory.MONSTER
                ? SoundSource.HOSTILE : SoundSource.NEUTRAL;
        level.playSound(null, entity.blockPosition(), sound, source,
                Math.min(1.6F, 0.65F + entity.getBbWidth() * 0.12F), pitch);
    }
}
