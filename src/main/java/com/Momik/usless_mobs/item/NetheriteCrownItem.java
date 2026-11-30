package com.Momik.usless_mobs.item;

import com.Momik.usless_mobs.effect.KingSlimeCrownEffects;
import com.Momik.usless_mobs.Usless_mobs;
import com.Momik.usless_mobs.client.KingCrownWornModel;
import java.util.List;
import java.util.function.Consumer;
import net.minecraft.client.model.HumanoidModel;
import net.minecraft.ChatFormatting;
import net.minecraft.network.chat.Component;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ArmorItem;
import net.minecraft.world.item.ArmorMaterials;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.TooltipFlag;
import net.minecraft.world.level.Level;
import net.minecraftforge.client.extensions.common.IClientItemExtensions;
import net.minecraftforge.fml.ModList;
import org.jetbrains.annotations.Nullable;

public class NetheriteCrownItem extends ArmorItem {

    public NetheriteCrownItem(Properties properties) {
        // Netherite material → fire-resistant + better armor than gold base crown.
        super(ArmorMaterials.NETHERITE, Type.HELMET, properties);
    }

    @Override
    public boolean isFoil(ItemStack stack) {
        return true;
    }

    @Override
    public void inventoryTick(ItemStack stack, Level level, Entity entity, int slot, boolean selected) {
        super.inventoryTick(stack, level, entity, slot, selected);
        if (!(entity instanceof Player player) || player.getItemBySlot(getType().getSlot()) != stack) {
            return;
        }
        KingSlimeCrownEffects.apply(player, KingSlimeCrownEffects.NETHERITE);
    }

    @Override
    public @Nullable String getArmorTexture(ItemStack stack, Entity entity, EquipmentSlot slot, String type) {
        return Usless_mobs.MODID + ":textures/models/armor/netherite_kings_krone_worn.png";
    }

    // Worn in the helmet slot it is drawn as the crown itself (KingCrownWornModel), not as a vanilla helmet.
    @Override
    public void initializeClient(Consumer<IClientItemExtensions> consumer) {
        consumer.accept(new IClientItemExtensions() {
            private HumanoidModel<?> model;

            @Override
            @SuppressWarnings({"rawtypes", "unchecked"})
            public HumanoidModel<?> getHumanoidArmorModel(LivingEntity entity, ItemStack stack, EquipmentSlot slot, HumanoidModel<?> original) {
                if (slot != EquipmentSlot.HEAD) {
                    return original;
                }
                if (model == null) {
                    model = KingCrownWornModel.create();
                }
                ((HumanoidModel) original).copyPropertiesTo((HumanoidModel) model);
                KingCrownWornModel.showCrown(model);
                return model;
            }
        });
    }

    @Override
    public void appendHoverText(ItemStack stack, @Nullable Level level, List<Component> tooltip, TooltipFlag flag) {
        super.appendHoverText(stack, level, tooltip, flag);
        tooltip.add(Component.translatable("item.usless_mobs.netherite_kings_krone.tooltip.helmet").withStyle(ChatFormatting.DARK_RED));
        tooltip.add(Component.translatable("item.usless_mobs.netherite_kings_krone.tooltip.power").withStyle(ChatFormatting.RED));
        tooltip.add(Component.translatable("item.usless_mobs.netherite_kings_krone.tooltip.guard").withStyle(ChatFormatting.LIGHT_PURPLE));
        tooltip.add(Component.translatable("item.usless_mobs.netherite_kings_krone.tooltip.immunity").withStyle(ChatFormatting.GOLD));
        if (ModList.get().isLoaded("curios")) {
            tooltip.add(Component.translatable("item.usless_mobs.king_slime_krone.tooltip.curio").withStyle(ChatFormatting.AQUA));
        }
    }
}
