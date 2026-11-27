package com.Momik.usless_mobs.client;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import com.Momik.usless_mobs.entity.KingSlimeEntity;
import net.minecraft.client.renderer.entity.EntityRenderer;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.client.renderer.MultiBufferSource;
import software.bernie.geckolib.cache.object.BakedGeoModel;
import software.bernie.geckolib.cache.object.GeoBone;
import software.bernie.geckolib.cache.object.GeoQuad;
import software.bernie.geckolib.cache.object.GeoVertex;
import software.bernie.geckolib.renderer.DynamicGeoEntityRenderer;
import net.minecraft.resources.ResourceLocation;
import com.Momik.usless_mobs.Usless_mobs;
import org.joml.Matrix4f;
import org.joml.Vector3f;
import java.util.IdentityHashMap;
import java.util.Map;

public class KingSlimeRenderer extends DynamicGeoEntityRenderer<KingSlimeEntity> {
    private static final ResourceLocation CROWN_TEXTURE = ResourceLocation.tryBuild(
            Usless_mobs.MODID, "textures/item/crown_band.png");
    private final Map<GeoQuad, GeoQuad> crownQuads = new IdentityHashMap<>();
    private BakedGeoModel crownQuadModel;

    public KingSlimeRenderer(EntityRendererProvider.Context context) {
        super(context, new KingSlimeModel());
        this.shadowRadius = 1.8F;
    }

    public static EntityRenderer<KingSlimeEntity> createRenderer(EntityRendererProvider.Context context) {
        return new KingSlimeRenderer(context);
    }

    @Override
    protected ResourceLocation getTextureOverrideForBone(GeoBone bone, KingSlimeEntity entity, float partialTick) {
        return "crown".equals(bone.getName()) ? CROWN_TEXTURE : null;
    }

    @Override
    public void createVerticesOfQuad(GeoQuad quad, Matrix4f pose, Vector3f normal, VertexConsumer buffer,
                                     int packedLight, int packedOverlay, float red, float green, float blue, float alpha) {
        if (CROWN_TEXTURE.equals(textureOverride)) {
            quad = crownQuads.computeIfAbsent(quad, source -> {
                GeoVertex[] vertices = source.vertices().clone();
                for (int i = 0; i < vertices.length; i++) {
                    GeoVertex vertex = vertices[i];
                    vertices[i] = vertex.withUVs(KingSlimeCrownUv.remap(vertex.texU()),
                            KingSlimeCrownUv.remap(vertex.texV()));
                }
                return new GeoQuad(vertices, source.normal(), source.direction());
            });
        }
        super.createVerticesOfQuad(quad, pose, normal, buffer, packedLight, packedOverlay, red, green, blue, alpha);
    }

    @Override
    public void preRender(PoseStack poseStack, KingSlimeEntity entity, BakedGeoModel model, MultiBufferSource bufferSource,
                          VertexConsumer buffer, boolean isReRender, float partialTick, int packedLight, int packedOverlay,
                          float red, float green, float blue, float alpha) {
        // Keep only the current baked model: no per-frame mesh allocations,
        // and resource reloads cannot retain old crown geometry indefinitely.
        if (crownQuadModel != model) {
            crownQuads.clear();
            crownQuadModel = model;
        }
        // Vanilla Slime hitbox = base 2.04 * 0.255 * size = ~4.16 blocks at size 8.
        // Our bbmodel cube is 16 model-units = 1 block at unit scale, so scale up by ~4.
        // entity.getSize() ranges 5-8 -> 2.5 to 4.0 scale matches the hitbox.
        float scale = entity.getSize() * 0.5F;
        poseStack.scale(scale, scale, scale);
        super.preRender(poseStack, entity, model, bufferSource, buffer, isReRender, partialTick, packedLight, packedOverlay, red, green, blue, alpha);
    }

    @Override
    protected float getDeathMaxRotation(KingSlimeEntity entity) {
        return 0; // The Blockbench death clip animates the fall; no vanilla side flop.
    }
}
