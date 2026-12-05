package net.mysith.registry;

import net.minecraft.core.particles.ParticleType;
import net.minecraft.core.particles.SimpleParticleType;
import net.minecraftforge.registries.DeferredRegister;
import net.minecraftforge.registries.ForgeRegistries;
import net.minecraftforge.registries.RegistryObject;
import net.mysith.MySithMod;

public class ModParticles {
    public static final DeferredRegister<ParticleType<?>> PARTICLES =
            DeferredRegister.create(ForgeRegistries.PARTICLE_TYPES, MySithMod.MODID);

    public static final RegistryObject<SimpleParticleType> SOUL_SLASH =
            PARTICLES.register("soul_slash", () -> new SimpleParticleType(false));
    public static final RegistryObject<SimpleParticleType> SILVERFISH_SHARD =
            PARTICLES.register("silverfish_shard", () -> new SimpleParticleType(false));
    public static final RegistryObject<SimpleParticleType> SILVERFISH_SPARK =
            PARTICLES.register("silverfish_spark", () -> new SimpleParticleType(false));
    public static final RegistryObject<SimpleParticleType> SILVERFISH_RUNE =
            PARTICLES.register("silverfish_rune", () -> new SimpleParticleType(false));
    public static final RegistryObject<SimpleParticleType> SILVERFISH_PULSE =
            PARTICLES.register("silverfish_pulse", () -> new SimpleParticleType(false));
    // material particles of the reworked mobs (UmrMaterialParticle)
    public static final RegistryObject<SimpleParticleType> ROOT_SPLINTER =
            PARTICLES.register("root_splinter", () -> new SimpleParticleType(false));
    public static final RegistryObject<SimpleParticleType> MOSS_SPORE =
            PARTICLES.register("moss_spore", () -> new SimpleParticleType(false));
    public static final RegistryObject<SimpleParticleType> FROST_SHARD =
            PARTICLES.register("frost_shard", () -> new SimpleParticleType(false));
    public static final RegistryObject<SimpleParticleType> FROST_MIST =
            PARTICLES.register("frost_mist", () -> new SimpleParticleType(false));
    public static final RegistryObject<SimpleParticleType> CRIMSON_MOTE =
            PARTICLES.register("crimson_mote", () -> new SimpleParticleType(false));
    public static final RegistryObject<SimpleParticleType> VOID_WISP =
            PARTICLES.register("void_wisp", () -> new SimpleParticleType(false));
    public static final RegistryObject<SimpleParticleType> CORAL_FLECK =
            PARTICLES.register("coral_fleck", () -> new SimpleParticleType(false));
    public static final RegistryObject<SimpleParticleType> ALLAY_MOTE =
            PARTICLES.register("allay_mote", () -> new SimpleParticleType(false));
    public static final RegistryObject<SimpleParticleType> ECHO_RING =
            PARTICLES.register("echo_ring", () -> new SimpleParticleType(false));
    public static final RegistryObject<SimpleParticleType> SILK_STRAND =
            PARTICLES.register("silk_strand", () -> new SimpleParticleType(false));
    public static final RegistryObject<SimpleParticleType> FUR_TUFT =
            PARTICLES.register("fur_tuft", () -> new SimpleParticleType(false));
}
