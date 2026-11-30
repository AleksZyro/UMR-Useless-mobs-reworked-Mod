package com.Momik.usless_mobs.client;

import com.Momik.usless_mobs.item.ArmorOfBalanceItem;
import com.Momik.usless_mobs.item.TruePathArmorItem;
import com.mojang.blaze3d.vertex.PoseStack;
import java.util.Map;
import java.util.concurrent.ConcurrentHashMap;
import net.minecraft.client.Minecraft;
import net.minecraft.client.model.HumanoidModel;
import net.minecraft.client.model.Model;
import net.minecraft.client.renderer.LightTexture;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.entity.RenderLayerParent;
import net.minecraft.client.renderer.entity.layers.RenderLayer;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.item.ArmorItem;
import net.minecraft.world.item.ItemStack;
import net.minecraftforge.client.ForgeHooksClient;

/**
 * Emissive pass for the worn True Path armour (and any other {@link WornTruePathArmorModel} piece).
 *
 * <p>Runs after the vanilla {@code HumanoidArmorLayer}: for every armour slot whose item uses the worn model it
 * asks the item for that same model (so pose, part visibility and cubes are identical) and draws it once more
 * with {@link ArmorGlowRenderType} (eyes shader, additive, armour layering) and the glow mask
 * {@code <armor texture>_glow.png} next to the armour atlas.
 * The mask holds only the glowing texels (seraph fire, void eyes and cracks, the living heart and eyes), so they
 * stay lit in the dark while the rest of the armour keeps normal lighting. Items without a mask are skipped.
 */
public final class WornArmorGlowLayer<T extends LivingEntity, M extends HumanoidModel<T>> extends RenderLayer<T, M> {
    private static final EquipmentSlot[] SLOTS = {
            EquipmentSlot.HEAD, EquipmentSlot.CHEST, EquipmentSlot.LEGS, EquipmentSlot.FEET};
    /** armour texture -> glow mask, or {@code null} when that texture has no mask (resolved once). */
    private static final Map<String, ResourceLocation> GLOW = new ConcurrentHashMap<>();
    private static final ResourceLocation NONE = ResourceLocation.withDefaultNamespace("missingno");

    public WornArmorGlowLayer(RenderLayerParent<T, M> parent) {
        super(parent);
    }

    @Override
    public void render(PoseStack poseStack, MultiBufferSource buffer, int packedLight, T entity, float limbSwing,
                       float limbSwingAmount, float partialTick, float ageInTicks, float netHeadYaw, float headPitch) {
        if (entity.isInvisible()) {
            return;
        }
        for (EquipmentSlot slot : SLOTS) {
            ItemStack stack = entity.getItemBySlot(slot);
            if (!(stack.getItem() instanceof ArmorItem armor) || armor.getEquipmentSlot() != slot
                    || !(armor instanceof TruePathArmorItem || armor instanceof ArmorOfBalanceItem)) {
                continue;
            }
            ResourceLocation glow = glowMask(entity, stack, slot);
            if (glow == null) {
                continue;
            }
            // Same call HumanoidArmorLayer makes: the item copies the parent's pose into its worn model and
            // shows only the parts of this slot.
            Model model = ForgeHooksClient.getArmorModel(entity, stack, slot, getParentModel());
            model.renderToBuffer(poseStack, buffer.getBuffer(ArmorGlowRenderType.armorGlow(glow)), LightTexture.FULL_BRIGHT,
                    OverlayTexture.NO_OVERLAY, 1.0F, 1.0F, 1.0F, 1.0F);
        }
    }

    private static ResourceLocation glowMask(LivingEntity entity, ItemStack stack, EquipmentSlot slot) {
        String texture = ForgeHooksClient.getArmorTexture(entity, stack, "", slot, null);
        if (texture == null || !texture.endsWith(".png")) {
            return null;
        }
        ResourceLocation glow = GLOW.computeIfAbsent(texture, key -> {
            ResourceLocation candidate = ResourceLocation.tryParse(key.substring(0, key.length() - 4) + "_glow.png");
            return candidate != null && Minecraft.getInstance().getResourceManager().getResource(candidate).isPresent()
                    ? candidate : NONE;
        });
        return glow == NONE ? null : glow;
    }

    /** Resource packs can add or remove masks: forget the lookups on every resource reload. */
    public static void clearCache() {
        GLOW.clear();
    }
}
