package com.Momik.usless_mobs.event;

import com.Momik.usless_mobs.Usless_mobs;
import com.Momik.usless_mobs.entity.BlueSlimeEntity;
import com.Momik.usless_mobs.entity.CelestialSlimeEntity;
import com.Momik.usless_mobs.entity.CoralDrownedEntity;
import com.Momik.usless_mobs.entity.EnderSlimeEntity;
import com.Momik.usless_mobs.entity.FrostStrayEntity;
import com.Momik.usless_mobs.entity.GiantGlowSquidEntity;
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
            emit(level, entity, ParticleTypes.END_ROD, net.mysith.registry.ModParticles.ALLAY_MOTE.get());
        } else if (entity instanceof EnderSlimeEntity) {
            emit(level, entity, ParticleTypes.PORTAL, ParticleTypes.REVERSE_PORTAL);
        } else if (entity instanceof BlueSlimeEntity) {
            emit(level, entity, ParticleTypes.ITEM_SLIME, ParticleTypes.SPLASH);
        } else if (entity instanceof KingSlimeEntity) {
            emit(level, entity, ParticleTypes.ITEM_SLIME, ParticleTypes.POOF);
        } else if (entity instanceof CorruptedSilverfishEntity) {
            emit(level, entity, net.mysith.registry.ModParticles.SILVERFISH_SHARD.get(), ParticleTypes.ASH);
        } else if (entity instanceof SoulEndermite) {
            emit(level, entity, net.mysith.registry.ModParticles.CRIMSON_MOTE.get(), net.mysith.registry.ModParticles.VOID_WISP.get());
        } else if (entity instanceof VoidReaperEntity) {
            emit(level, entity, net.mysith.registry.ModParticles.VOID_WISP.get(), net.mysith.registry.ModParticles.CRIMSON_MOTE.get());
        } else if (entity instanceof GiantGlowSquidEntity) {
            emit(level, entity, ParticleTypes.GLOW_SQUID_INK, ParticleTypes.GLOW);
        } else if (entity instanceof GiantSquidEntity) {
            emit(level, entity, ParticleTypes.SQUID_INK, ParticleTypes.BUBBLE_COLUMN_UP);
        } else if (entity instanceof LivingBossEntity) {
            emit(level, entity, net.mysith.registry.ModParticles.ROOT_SPLINTER.get(), net.mysith.registry.ModParticles.MOSS_SPORE.get());
        } else if (entity instanceof FrostStrayEntity) {
            emit(level, entity, net.mysith.registry.ModParticles.FROST_SHARD.get(), net.mysith.registry.ModParticles.FROST_MIST.get());
        } else if (entity instanceof WebCaveSpiderEntity) {
            emit(level, entity, net.mysith.registry.ModParticles.SILK_STRAND.get(), ParticleTypes.POOF);
        } else if (entity instanceof CoralDrownedEntity) {
            emit(level, entity, net.mysith.registry.ModParticles.CORAL_FLECK.get(), ParticleTypes.BUBBLE);
        } else if (entity instanceof OctopusEntity) {
            emit(level, entity, ParticleTypes.SQUID_INK, ParticleTypes.BUBBLE);
        } else if (entity instanceof WitchBossEntity) {
            emit(level, entity, ParticleTypes.WITCH, ParticleTypes.POOF);
        } else if (entity instanceof HelpingAllayEntity) {
            emit(level, entity, net.mysith.registry.ModParticles.ALLAY_MOTE.get(), ParticleTypes.GLOW);
        } else if (entity instanceof LivingGlowSquidEntity) {
            emit(level, entity, ParticleTypes.GLOW, ParticleTypes.BUBBLE);
        } else if (entity instanceof LivingSquidEntity) {
            emit(level, entity, ParticleTypes.SQUID_INK, ParticleTypes.BUBBLE);
        } else if (entity instanceof LivingPolarBearEntity) {
            emit(level, entity, ParticleTypes.POOF, ParticleTypes.SNOWFLAKE);
        } else if (entity instanceof LivingAxolotlEntity) {
            emit(level, entity, ParticleTypes.BUBBLE, ParticleTypes.SPLASH);
        } else if (entity instanceof LivingOcelotEntity) {
            emit(level, entity, net.mysith.registry.ModParticles.FUR_TUFT.get(), ParticleTypes.POOF);
        } else if (entity instanceof LivingBatEntity) {
            emit(level, entity, ParticleTypes.POOF, net.mysith.registry.ModParticles.ECHO_RING.get());
        } else if (entity instanceof RootedHuskEntity) {
            emit(level, entity, net.mysith.registry.ModParticles.ROOT_SPLINTER.get(), ParticleTypes.ASH);
        }
    }

    private static void emit(ServerLevel level, LivingEntity entity, ParticleOptions primary, ParticleOptions secondary) {
        int count = Math.min(48, 10 + (int) Math.ceil(entity.getBbWidth() * 6.0F));
        double spreadXz = Math.max(0.22D, entity.getBbWidth() * 0.34D);
        double spreadY = Math.max(0.18D, entity.getBbHeight() * 0.22D);
        level.sendParticles(primary, entity.getX(), entity.getY(0.48D), entity.getZ(),
                count, spreadXz, spreadY, spreadXz, 0.035D);
        level.sendParticles(secondary, entity.getX(), entity.getY(0.42D), entity.getZ(),
                Math.max(4, count / 3), spreadXz * 0.72D, spreadY * 0.72D,
                spreadXz * 0.72D, 0.025D);
    }
}
