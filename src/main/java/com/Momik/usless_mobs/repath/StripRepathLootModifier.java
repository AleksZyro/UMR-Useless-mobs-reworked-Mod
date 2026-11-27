package com.Momik.usless_mobs.repath;

import com.mojang.serialization.Codec;
import com.mojang.serialization.codecs.RecordCodecBuilder;
import it.unimi.dsi.fastutil.objects.ObjectArrayList;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.storage.loot.LootContext;
import net.minecraft.world.level.storage.loot.predicates.LootItemCondition;
import net.minecraftforge.common.loot.IGlobalLootModifier;
import net.minecraftforge.common.loot.LootModifier;
import net.minecraftforge.registries.ForgeRegistries;
import org.jetbrains.annotations.NotNull;

import java.util.function.Supplier;

/**
 * Without UMR Repath no loot table (chests, mob loot, fishing, blocks) hands out Repath items.
 * Lives in the always-on mod data; the Repath pack itself does not need to touch shared tables.
 */
public class StripRepathLootModifier extends LootModifier {
    public static final Supplier<Codec<StripRepathLootModifier>> CODEC = () ->
            RecordCodecBuilder.create(inst -> codecStart(inst).apply(inst, StripRepathLootModifier::new));

    public StripRepathLootModifier(LootItemCondition[] conditionsIn) {
        super(conditionsIn);
    }

    @NotNull
    @Override
    protected ObjectArrayList<ItemStack> doApply(ObjectArrayList<ItemStack> generatedLoot, LootContext context) {
        if (RepathPack.isEnabled(context.getLevel().getServer())) {
            return generatedLoot;
        }
        generatedLoot.removeIf(StripRepathLootModifier::isRepathStack);
        return generatedLoot;
    }

    public static boolean isRepathStack(ItemStack stack) {
        var key = ForgeRegistries.ITEMS.getKey(stack.getItem());
        return key != null && RepathContent.isRepath(key);
    }

    @Override
    public Codec<? extends IGlobalLootModifier> codec() {
        return CODEC.get();
    }
}
