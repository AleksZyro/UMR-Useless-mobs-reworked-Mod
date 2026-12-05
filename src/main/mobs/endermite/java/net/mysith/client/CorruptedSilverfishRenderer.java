package net.mysith.client;

import net.minecraft.client.renderer.entity.EntityRenderer;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.mysith.silverfish.CorruptedSilverfishEntity;

/** Renderer factory for the Corrupted Silverfish: the Blockbench cuboid model (V07 geometry, V08 animation). */
public final class CorruptedSilverfishRenderer {
    private CorruptedSilverfishRenderer() {
    }

    public static EntityRenderer<CorruptedSilverfishEntity> createRenderer(EntityRendererProvider.Context context) {
        return new CorruptedSilverfishCuboidRenderer(context);
    }
}
