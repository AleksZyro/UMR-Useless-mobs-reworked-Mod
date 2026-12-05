package net.mysith.client;

import net.minecraft.client.renderer.entity.EntityRenderers;
import net.minecraftforge.api.distmarker.Dist;
import net.minecraftforge.client.event.RegisterParticleProvidersEvent;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.common.Mod;
import net.minecraftforge.fml.event.lifecycle.FMLClientSetupEvent;
import net.mysith.client.particle.SoulSlashParticle;
import net.mysith.client.particle.SilverfishCrystalParticle;
import net.mysith.registry.ModEntities;
import net.mysith.registry.ModParticles;

@Mod.EventBusSubscriber(modid = com.Momik.usless_mobs.Usless_mobs.MODID, value = Dist.CLIENT, bus = Mod.EventBusSubscriber.Bus.MOD)
public class ClientSetup {

    @SubscribeEvent
    public static void onClientSetup(FMLClientSetupEvent event) {
        EntityRenderers.register(ModEntities.SOUL_ENDERMITE.get(), SoulEndermiteRenderer::new);
        EntityRenderers.register(ModEntities.VOID_REAPER.get(), VoidReaperRenderer::createRenderer);
        // Custom ScytheItemEntity nutzt den Vanilla-ItemEntityRenderer.
        EntityRenderers.register(ModEntities.SCYTHE_ITEM.get(),
                net.minecraft.client.renderer.entity.ItemEntityRenderer::new);
        event.enqueueWork(SoulCompassPropertyRegistry::register);
    }

    @SubscribeEvent
    public static void registerParticles(RegisterParticleProvidersEvent event) {
        event.registerSpriteSet(ModParticles.SOUL_SLASH.get(), SoulSlashParticle.Provider::new);
        event.registerSpriteSet(ModParticles.SILVERFISH_SHARD.get(), sprites -> new SilverfishCrystalParticle.Provider(sprites, SilverfishCrystalParticle.Kind.SHARD));
        event.registerSpriteSet(ModParticles.SILVERFISH_SPARK.get(), sprites -> new SilverfishCrystalParticle.Provider(sprites, SilverfishCrystalParticle.Kind.SPARK));
        event.registerSpriteSet(ModParticles.SILVERFISH_RUNE.get(), sprites -> new SilverfishCrystalParticle.Provider(sprites, SilverfishCrystalParticle.Kind.RUNE));
        event.registerSpriteSet(ModParticles.SILVERFISH_PULSE.get(), sprites -> new SilverfishCrystalParticle.Provider(sprites, SilverfishCrystalParticle.Kind.PULSE));
        event.registerSpriteSet(ModParticles.ROOT_SPLINTER.get(), sprites -> new net.mysith.client.particle.UmrMaterialParticle.Provider(sprites, net.mysith.client.particle.UmrMaterialParticle.Kind.ROOT_SPLINTER));
        event.registerSpriteSet(ModParticles.MOSS_SPORE.get(), sprites -> new net.mysith.client.particle.UmrMaterialParticle.Provider(sprites, net.mysith.client.particle.UmrMaterialParticle.Kind.MOSS_SPORE));
        event.registerSpriteSet(ModParticles.FROST_SHARD.get(), sprites -> new net.mysith.client.particle.UmrMaterialParticle.Provider(sprites, net.mysith.client.particle.UmrMaterialParticle.Kind.FROST_SHARD));
        event.registerSpriteSet(ModParticles.FROST_MIST.get(), sprites -> new net.mysith.client.particle.UmrMaterialParticle.Provider(sprites, net.mysith.client.particle.UmrMaterialParticle.Kind.FROST_MIST));
        event.registerSpriteSet(ModParticles.CRIMSON_MOTE.get(), sprites -> new net.mysith.client.particle.UmrMaterialParticle.Provider(sprites, net.mysith.client.particle.UmrMaterialParticle.Kind.CRIMSON_MOTE));
        event.registerSpriteSet(ModParticles.VOID_WISP.get(), sprites -> new net.mysith.client.particle.UmrMaterialParticle.Provider(sprites, net.mysith.client.particle.UmrMaterialParticle.Kind.VOID_WISP));
        event.registerSpriteSet(ModParticles.CORAL_FLECK.get(), sprites -> new net.mysith.client.particle.UmrMaterialParticle.Provider(sprites, net.mysith.client.particle.UmrMaterialParticle.Kind.CORAL_FLECK));
        event.registerSpriteSet(ModParticles.ALLAY_MOTE.get(), sprites -> new net.mysith.client.particle.UmrMaterialParticle.Provider(sprites, net.mysith.client.particle.UmrMaterialParticle.Kind.ALLAY_MOTE));
        event.registerSpriteSet(ModParticles.ECHO_RING.get(), sprites -> new net.mysith.client.particle.UmrMaterialParticle.Provider(sprites, net.mysith.client.particle.UmrMaterialParticle.Kind.ECHO_RING));
        event.registerSpriteSet(ModParticles.SILK_STRAND.get(), sprites -> new net.mysith.client.particle.UmrMaterialParticle.Provider(sprites, net.mysith.client.particle.UmrMaterialParticle.Kind.SILK_STRAND));
        event.registerSpriteSet(ModParticles.FUR_TUFT.get(), sprites -> new net.mysith.client.particle.UmrMaterialParticle.Provider(sprites, net.mysith.client.particle.UmrMaterialParticle.Kind.FUR_TUFT));
    }
}
