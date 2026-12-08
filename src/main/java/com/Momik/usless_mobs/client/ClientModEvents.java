package com.Momik.usless_mobs.client;

import com.Momik.usless_mobs.Usless_mobs;
import com.Momik.usless_mobs.registry.ModEntities;
import com.Momik.usless_mobs.registry.ModItems;
import net.minecraft.client.model.HumanoidModel;
import net.minecraft.client.renderer.entity.LivingEntityRenderer;
import net.minecraft.client.renderer.entity.ThrownItemRenderer;
import net.minecraft.client.renderer.item.ItemProperties;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.packs.resources.ResourceManagerReloadListener;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.EntityType;
import net.minecraftforge.api.distmarker.Dist;
import net.minecraftforge.client.event.EntityRenderersEvent;
import net.minecraftforge.client.event.RegisterClientReloadListenersEvent;
import net.minecraftforge.client.event.RegisterKeyMappingsEvent;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.common.Mod;
import net.minecraftforge.fml.event.lifecycle.FMLClientSetupEvent;
import net.minecraftforge.registries.ForgeRegistries;
import net.mysith.client.CorruptedSilverfishRenderer;

@Mod.EventBusSubscriber(
        modid = Usless_mobs.MODID,
        bus = Mod.EventBusSubscriber.Bus.MOD,
        value = Dist.CLIENT)
public final class ClientModEvents {
    private ClientModEvents() {
    }

    @SubscribeEvent
    public static void registerRenderers(EntityRenderersEvent.RegisterRenderers event) {
        event.registerEntityRenderer(ModEntities.BLAUER_SCHLEIM.get(), BlueSlimeRenderer::createRenderer);
        event.registerEntityRenderer(ModEntities.KING_SCHLEIM.get(), KingSlimeRenderer::createRenderer);
        event.registerEntityRenderer(ModEntities.ENDER_SCHLEIM.get(), EnderSlimeRenderer::createRenderer);
        event.registerEntityRenderer(ModEntities.CELESTIAL_SLIME.get(), CelestialSlimeRenderer::createRenderer);
        event.registerEntityRenderer(ModEntities.CORRUPTED_SILVERFISH.get(), CorruptedSilverfishRenderer::createRenderer);
        event.registerEntityRenderer(ModEntities.CORRUPTED_SILVERFISH_QUEEN.get(), net.mysith.client.CorruptedSilverfishQueenRenderer::new);
        event.registerEntityRenderer(ModEntities.LIVING_BOSS.get(),
                context -> new BlockbenchMobRenderer<>(context, "living_boss", 2.0F, 2.2F));
        event.registerEntityRenderer(ModEntities.FROST_STRAY.get(),
                context -> new BlockbenchMobRenderer<>(context, "frost_stray", 1.0F, 0.5F));
        event.registerEntityRenderer(ModEntities.WEB_CAVE_SPIDER.get(), WebCaveSpiderRenderer::new);
        event.registerEntityRenderer(ModEntities.CORAL_DROWNED.get(),
                context -> new BlockbenchMobRenderer<>(context, "coral_drowned", 1.0F, 0.5F));
        event.registerEntityRenderer(ModEntities.OCTOPUS.get(),
                context -> new BlockbenchMobRenderer<>(context, "octopus", 1.0F, 0.8F));
        event.registerEntityRenderer(ModEntities.WITCH_BOSS.get(),
                context -> new BlockbenchMobRenderer<>(context, "witch_boss", 1.0F, 0.6F));
        event.registerEntityRenderer(ModEntities.HELPING_ALLAY.get(),
                context -> new BlockbenchMobRenderer<>(context, "helping_allay", 1.0F, 0.3F));
        event.registerEntityRenderer(ModEntities.LIVING_SQUID.get(),
                context -> new BlockbenchMobRenderer<>(context, "living_squid", 0.7F, 0.8F));
        event.registerEntityRenderer(ModEntities.GIANT_SQUID.get(),
                context -> new BlockbenchMobRenderer<>(context, "giant_squid", 1.6F, 2.6F));
        event.registerEntityRenderer(ModEntities.GIANT_GLOW_SQUID.get(),
                context -> new BlockbenchMobRenderer<>(context, "giant_glow_squid", 1.6F, 2.6F));
        event.registerEntityRenderer(ModEntities.LIVING_GLOW_SQUID.get(),
                context -> new BlockbenchMobRenderer<>(context, "living_glow_squid", 0.55F, 0.6F));
        event.registerEntityRenderer(ModEntities.LIVING_POLAR_BEAR.get(),
                context -> new BlockbenchMobRenderer<>(context, "living_polar_bear", 1.0F, 1.0F));
        event.registerEntityRenderer(ModEntities.LIVING_AXOLOTL.get(),
                context -> new BlockbenchMobRenderer<>(context, "living_axolotl", 1.0F, 0.5F));
        event.registerEntityRenderer(ModEntities.LIVING_OCELOT.get(),
                context -> new BlockbenchMobRenderer<>(context, "living_ocelot", 1.2F, 0.5F));
        event.registerEntityRenderer(ModEntities.ROOT_SPIRIT.get(), RootSpiritRenderer::new);
        event.registerEntityRenderer(ModEntities.WITCH_HOUND.get(), WitchHoundRenderer::new);
        event.registerEntityRenderer(ModEntities.WITCH_DECOY.get(), WitchDecoyRenderer::new);
        event.registerEntityRenderer(ModEntities.LIVING_BAT.get(),
                context -> new BlockbenchMobRenderer<>(context, "living_bat", 1.0F, 0.3F));
        event.registerEntityRenderer(ModEntities.ROOTED_HUSK.get(),
                context -> new BlockbenchMobRenderer<>(context, "rooted_husk", 1.0F, 0.5F));
        event.registerEntityRenderer(ModEntities.SLIME_SPIKE.get(), ThrownItemRenderer::new);
        event.registerEntityRenderer(ModEntities.WEB_NET.get(), ThrownItemRenderer::new);
        event.registerEntityRenderer(ModEntities.WATER_SHOT.get(), net.minecraft.client.renderer.entity.NoopRenderer::new);
    }

    /**
     * Emissive pass of the worn True Path / Balance armour (see {@link WornArmorGlowLayer}) on every renderer that
     * draws humanoid armour: both player skins, armour stands and humanoid mobs (zombies, skeletons, piglins ...).
     */
    @SubscribeEvent
    @SuppressWarnings({"rawtypes", "unchecked"})
    public static void addArmorGlowLayers(EntityRenderersEvent.AddLayers event) {
        for (String skin : event.getSkins()) {
            if (event.getPlayerSkin(skin) instanceof LivingEntityRenderer renderer
                    && renderer.getModel() instanceof HumanoidModel) {
                renderer.addLayer(new WornArmorGlowLayer(renderer));
            }
        }
        for (EntityType<?> type : ForgeRegistries.ENTITY_TYPES.getValues()) {
            // endermen use a humanoid model but never draw armour
            if (event.getEntityRenderer(type) instanceof LivingEntityRenderer renderer
                    && renderer.getModel() instanceof HumanoidModel && type != EntityType.ENDERMAN) {
                renderer.addLayer(new WornArmorGlowLayer(renderer));
            }
        }
    }

    @SubscribeEvent
    public static void registerReloadListeners(RegisterClientReloadListenersEvent event) {
        event.registerReloadListener((ResourceManagerReloadListener) manager -> WornArmorGlowLayer.clearCache());
    }

    // No named "end_portal" render type for item models: Forge requires the NEW_ENTITY vertex format for the
    // entity slot of a named render type and RenderType.endPortal() is POSITION only (client crashed at start,
    // found by the Alpha 1 client QA). The void swords paint a starfield instead; the Voidbound scythe draws the
    // real end portal shader in ScythePortalLayer (GeckoLib layer, no item-model render type involved).

    @SubscribeEvent
    public static void registerKeyMappings(RegisterKeyMappingsEvent event) {
        event.register(ModKeyMappings.TOGGLE_SLIME_EFFECTS);
    }

    /** Needle angle of the slime compass and the Ortskompass towards TargetX/TargetZ. */
    private static float targetAngle(net.minecraft.world.item.ItemStack stack, @org.jetbrains.annotations.Nullable net.minecraft.client.multiplayer.ClientLevel level,
                                     @org.jetbrains.annotations.Nullable net.minecraft.world.entity.LivingEntity livingEntity, int seed) {
        if (livingEntity == null || stack.getTag() == null
                || !stack.getTag().contains("TargetX") || !stack.getTag().contains("TargetZ")) {
            return 0.0F;
        }
        double dx = stack.getTag().getInt("TargetX") + 0.5D - livingEntity.getX();
        double dz = stack.getTag().getInt("TargetZ") + 0.5D - livingEntity.getZ();
        if (dx * dx + dz * dz < 0.0001D) {
            return 0.0F;
        }
        double targetYaw = Math.toDegrees(Math.atan2(dz, dx)) - 90.0D;
        double relativeAngle = Mth.wrapDegrees(targetYaw - livingEntity.getYRot()) / 360.0D;
        return (float) (relativeAngle < 0.0D ? relativeAngle + 1.0D : relativeAngle);
    }

    @SubscribeEvent
    public static void onClientSetup(FMLClientSetupEvent event) {
        // the weapon arm poses extend HumanoidModel.ArmPose: they must exist before any player model is drawn
        event.enqueueWork(WeaponAnimations::init);
        com.Momik.usless_mobs.registry.ModCreativeTabs.repathVisible = ClientRepathState::isEnabled;
        event.enqueueWork(() -> {
            ItemProperties.register(ModItems.SLIME_KOMPASS.get(),
                    ResourceLocation.tryBuild(Usless_mobs.MODID, "slime_kompass_angle"), ClientModEvents::targetAngle);
            ItemProperties.register(ModItems.SITE_COMPASS.get(),
                    ResourceLocation.tryBuild(Usless_mobs.MODID, "site_compass_angle"), ClientModEvents::targetAngle);
        });
        // Glowbait fishing rod: vanilla "cast" property, so the glowbait_fishing_rod_cast model shows while fishing.
        event.enqueueWork(() -> ItemProperties.register(ModItems.GLOWBAIT_FISHING_ROD.get(),
                ResourceLocation.withDefaultNamespace("cast"), (stack, level, entity, seed) -> {
                    if (!(entity instanceof net.minecraft.world.entity.player.Player player)
                            || player.fishing == null) {
                        return 0.0F;
                    }
                    boolean main = entity.getMainHandItem() == stack;
                    boolean off = entity.getOffhandItem() == stack;
                    if (entity.getMainHandItem().getItem() instanceof net.minecraft.world.item.FishingRodItem) {
                        off = false;
                    }
                    return (main || off) ? 1.0F : 0.0F;
                }));
        // UMR shields (living, voidbound, balance, celestial): same "blocking" property as the vanilla shield, so the
        // *_blocking item model override raises the shield while blocking.
        event.enqueueWork(() -> {
            for (var shield : java.util.List.of(ModItems.LIVING_SHIELD.get(), ModItems.VOIDBOUND_SHIELD.get(),
                    ModItems.BALANCE_SHIELD.get(), ModItems.CELESTIAL_SHIELD.get())) {
                ItemProperties.register(shield, ResourceLocation.withDefaultNamespace("blocking"),
                        (stack, level, entity, seed) ->
                                entity != null && entity.isUsingItem() && entity.getUseItem() == stack ? 1.0F : 0.0F);
            }
        });
    }
}
