package com.Momik.usless_mobs.client;

import com.Momik.usless_mobs.Usless_mobs;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.client.renderer.entity.VexRenderer;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.entity.monster.Vex;

/** The Living Warden's root spirit: the vanilla vex model in bark and leaf wings, sap-green eyes and cracks. */
public final class RootSpiritRenderer extends VexRenderer {
    private static final ResourceLocation TEXTURE = tex("root_spirit");
    private static final ResourceLocation CHARGING = tex("root_spirit_charging");
    private static final ResourceLocation EYES = tex("root_spirit_eyes");
    private static final ResourceLocation CHARGING_EYES = tex("root_spirit_charging_eyes");

    public RootSpiritRenderer(EntityRendererProvider.Context context) {
        super(context);
        this.addLayer(new UmrEyesLayer<>(this, vex -> vex.isCharging() ? CHARGING_EYES : EYES));
    }

    private static ResourceLocation tex(String name) {
        return ResourceLocation.tryBuild(Usless_mobs.MODID, "textures/entity/" + name + ".png");
    }

    @Override
    public ResourceLocation getTextureLocation(Vex vex) {
        return vex.isCharging() ? CHARGING : TEXTURE;
    }
}
