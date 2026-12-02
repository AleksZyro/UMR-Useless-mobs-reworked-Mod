package com.Momik.usless_mobs.gametest;

import com.Momik.usless_mobs.Usless_mobs;
import com.google.gson.GsonBuilder;
import com.google.gson.JsonArray;
import com.google.gson.JsonObject;
import net.minecraft.gametest.framework.GameTest;
import net.minecraft.gametest.framework.GameTestHelper;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.entity.ai.attributes.Attribute;
import net.minecraft.world.entity.ai.attributes.AttributeModifier;
import net.minecraft.world.item.ArmorItem;
import net.minecraft.world.item.BlockItem;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraftforge.gametest.GameTestHolder;
import net.minecraftforge.gametest.PrefixGameTestTemplate;
import net.minecraftforge.registries.ForgeRegistries;

import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.Map;

/**
 * Writes the real in-game numbers of every UMR item (attribute modifiers per slot, durability, rarity, stack size)
 * to run-gametest/umr_item_stats.json. tools/visual_qa/build_arsenal.py reads it for the Arsenal viewer, so the
 * page shows what the game computes instead of numbers guessed from source. Asserts only that items were found.
 */
@GameTestHolder("usless_mobs")
@PrefixGameTestTemplate(false)
public final class ItemStatsGameTests {
    @GameTest(template = "umr_combat_empty", timeoutTicks = 20)
    public static void dumpItemStatsForTheArsenal(GameTestHelper helper) {
        JsonObject out = new JsonObject();
        for (Map.Entry<net.minecraft.resources.ResourceKey<Item>, Item> e : ForgeRegistries.ITEMS.getEntries()) {
            ResourceLocation id = e.getKey().location();
            if (!id.getNamespace().equals(Usless_mobs.MODID)) continue;
            Item item = e.getValue();
            ItemStack stack = new ItemStack(item);
            JsonObject o = new JsonObject();
            o.addProperty("class", item.getClass().getSimpleName().isEmpty() ? item.getClass().getSuperclass().getSimpleName() : item.getClass().getSimpleName());
            o.addProperty("durability", stack.getMaxDamage());
            o.addProperty("stack", stack.getMaxStackSize());
            o.addProperty("rarity", stack.getRarity().name());
            o.addProperty("fireResistant", item.isFireResistant());
            o.addProperty("block", item instanceof BlockItem);
            if (item instanceof ArmorItem armor) o.addProperty("armorSlot", armor.getType().getSlot().getName());
            JsonObject slots = new JsonObject();
            for (EquipmentSlot slot : EquipmentSlot.values()) {
                var mods = stack.getAttributeModifiers(slot);
                if (mods.isEmpty()) continue;
                JsonArray arr = new JsonArray();
                for (Map.Entry<Attribute, AttributeModifier> m : mods.entries()) {
                    JsonObject a = new JsonObject();
                    ResourceLocation attr = ForgeRegistries.ATTRIBUTES.getKey(m.getKey());
                    a.addProperty("attribute", attr == null ? m.getKey().getDescriptionId() : attr.toString());
                    a.addProperty("amount", m.getValue().getAmount());
                    a.addProperty("operation", m.getValue().getOperation().name());
                    arr.add(a);
                }
                slots.add(slot.getName(), arr);
            }
            o.add("modifiers", slots);
            out.add(id.getPath(), o);
        }
        try {
            Files.writeString(Path.of("umr_item_stats.json"), new GsonBuilder().setPrettyPrinting().create().toJson(out), StandardCharsets.UTF_8);
        } catch (IOException ex) {
            helper.fail("Could not write umr_item_stats.json: " + ex);
            return;
        }
        helper.assertTrue(out.size() > 100, "Expected the UMR item registry, found " + out.size());
        helper.succeed();
    }
}
