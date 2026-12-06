package com.Momik.usless_mobs.client;

import com.Momik.usless_mobs.Usless_mobs;
import java.util.List;
import net.minecraft.ChatFormatting;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.locale.Language;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.item.ItemStack;
import net.minecraftforge.api.distmarker.Dist;
import net.minecraftforge.event.entity.player.ItemTooltipEvent;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.common.Mod;
import net.minecraftforge.registries.ForgeRegistries;

/**
 * Where an item comes from and what it is for: the lang key {@code <description id>.hint} (lines split by \n).
 * Hidden behind Shift so normal tooltips stay short; JEI shows the same text as an info page.
 */
@Mod.EventBusSubscriber(modid = Usless_mobs.MODID, value = Dist.CLIENT)
public final class ItemHintTooltips {
    private ItemHintTooltips() {}

    public static String hintKey(ItemStack stack) {
        return stack.getDescriptionId() + ".hint";
    }

    public static boolean hasHint(ItemStack stack) {
        ResourceLocation id = ForgeRegistries.ITEMS.getKey(stack.getItem());
        return id != null && Usless_mobs.MODID.equals(id.getNamespace()) && Language.getInstance().has(hintKey(stack));
    }

    @SubscribeEvent
    public static void onTooltip(ItemTooltipEvent event) {
        ItemStack stack = event.getItemStack();
        if (stack.isEmpty() || !hasHint(stack)) {
            return;
        }
        List<Component> tooltip = event.getToolTip();
        if (!Screen.hasShiftDown()) {
            tooltip.add(Component.translatable("hint.usless_mobs.shift").withStyle(ChatFormatting.DARK_GRAY));
            return;
        }
        for (String line : Language.getInstance().getOrDefault(hintKey(stack)).split("\n")) {
            tooltip.add(Component.literal(line).withStyle(ChatFormatting.GRAY));
        }
    }
}
