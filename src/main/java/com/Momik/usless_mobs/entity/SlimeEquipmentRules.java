package com.Momik.usless_mobs.entity;

import net.minecraft.util.Mth;
import net.minecraft.util.RandomSource;
import net.minecraft.world.DifficultyInstance;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.item.enchantment.EnchantmentHelper;

/**
 * Base-UMR equipment distribution for naturally spawned blue and golden slimes.
 * The pools deliberately stop at iron for ordinary slimes and diamond for the
 * rare golden variant; stronger progression gear belongs to the optional
 * Further Endgame layer.
 */
final class SlimeEquipmentRules {
    static final float BASE_WEAPON_CHANCE = 0.08F;
    static final float BASE_ARMOR_CHANCE = 0.12F;
    static final float EQUIPMENT_DROP_CHANCE = 0.085F;

    private SlimeEquipmentRules() {
    }

    static void equip(BlueSlimeEntity slime, RandomSource random, DifficultyInstance difficulty) {
        int size = slime.getSize();
        if (size < 3) {
            return;
        }

        boolean golden = slime.isGoldenVariant();
        float localDifficulty = Mth.clamp(difficulty.getSpecialMultiplier(), 0.0F, 1.0F);
        float sizeFactor = 1.0F + (size - 3) * 0.12F;
        float difficultyFactor = 0.65F + localDifficulty;

        if (random.nextFloat() < BASE_WEAPON_CHANCE * sizeFactor * difficultyFactor) {
            equipSlot(slime, EquipmentSlot.MAINHAND, pickWeapon(random, golden), random, difficulty);
        }

        rollArmor(slime, random, difficulty, golden, size, localDifficulty, sizeFactor,
                EquipmentSlot.HEAD, 1.00F);
        rollArmor(slime, random, difficulty, golden, size, localDifficulty, sizeFactor,
                EquipmentSlot.CHEST, 0.65F);
        rollArmor(slime, random, difficulty, golden, size, localDifficulty, sizeFactor,
                EquipmentSlot.LEGS, 0.45F);
        rollArmor(slime, random, difficulty, golden, size, localDifficulty, sizeFactor,
                EquipmentSlot.FEET, 0.30F);
    }

    private static void rollArmor(BlueSlimeEntity slime, RandomSource random, DifficultyInstance difficulty,
                                  boolean golden, int size, float localDifficulty, float sizeFactor,
                                  EquipmentSlot slot, float slotFactor) {
        float variantFactor = golden ? 1.20F : 1.0F;
        float armorDifficulty = 0.35F + localDifficulty * 0.75F;
        float chance = BASE_ARMOR_CHANCE * sizeFactor * armorDifficulty
                * slotFactor * variantFactor;
        if (random.nextFloat() >= chance) {
            return;
        }

        ItemStack armor = golden
                ? goldenArmor(random, size, slot)
                : ordinaryArmor(random, size, slot);
        equipSlot(slime, slot, armor, random, difficulty);
    }

    private static void equipSlot(BlueSlimeEntity slime, EquipmentSlot slot, ItemStack stack,
                                  RandomSource random, DifficultyInstance difficulty) {
        if (stack.isEmpty()) {
            return;
        }
        slime.setItemSlot(slot, enchantMaybe(stack, random, difficulty));
        slime.setDropChance(slot, EQUIPMENT_DROP_CHANCE);
    }

    private static ItemStack enchantMaybe(ItemStack stack, RandomSource random, DifficultyInstance difficulty) {
        int enchantability = stack.getEnchantmentValue();
        float chance = Mth.clamp(0.03F + enchantability / 100.0F
                + difficulty.getSpecialMultiplier() * 0.08F, 0.0F, 0.34F);
        if (enchantability <= 0 || random.nextFloat() >= chance) {
            return stack;
        }

        int level = 3 + Math.round(enchantability * 0.55F
                + difficulty.getSpecialMultiplier() * 8.0F);
        return EnchantmentHelper.enchantItem(random, stack, level, false);
    }

    private static ItemStack pickWeapon(RandomSource random, boolean golden) {
        int weaponType = random.nextInt(3);
        if (golden) {
            boolean diamond = random.nextFloat() < 0.22F;
            if (weaponType == 0) return new ItemStack(diamond ? Items.DIAMOND_SWORD : Items.GOLDEN_SWORD);
            if (weaponType == 1) return new ItemStack(diamond ? Items.DIAMOND_AXE : Items.GOLDEN_AXE);
            return new ItemStack(diamond ? Items.DIAMOND_HOE : Items.GOLDEN_HOE);
        }

        if (weaponType == 0) return new ItemStack(Items.IRON_SWORD);
        if (weaponType == 1) return new ItemStack(Items.IRON_AXE);
        return new ItemStack(Items.IRON_HOE);
    }

    private static ItemStack ordinaryArmor(RandomSource random, int size, EquipmentSlot slot) {
        float roll = random.nextFloat();
        if (size <= 3 && roll < 0.34F) {
            return armorPiece(slot, Items.LEATHER_HELMET, Items.LEATHER_CHESTPLATE,
                    Items.LEATHER_LEGGINGS, Items.LEATHER_BOOTS);
        }
        if (roll < (size <= 3 ? 0.76F : 0.48F)) {
            return armorPiece(slot, Items.CHAINMAIL_HELMET, Items.CHAINMAIL_CHESTPLATE,
                    Items.CHAINMAIL_LEGGINGS, Items.CHAINMAIL_BOOTS);
        }
        return armorPiece(slot, Items.IRON_HELMET, Items.IRON_CHESTPLATE,
                Items.IRON_LEGGINGS, Items.IRON_BOOTS);
    }

    private static ItemStack goldenArmor(RandomSource random, int size, EquipmentSlot slot) {
        float diamondChance = size >= 5 ? 0.32F : size == 4 ? 0.22F : 0.12F;
        if (random.nextFloat() < diamondChance) {
            return armorPiece(slot, Items.DIAMOND_HELMET, Items.DIAMOND_CHESTPLATE,
                    Items.DIAMOND_LEGGINGS, Items.DIAMOND_BOOTS);
        }
        return armorPiece(slot, Items.GOLDEN_HELMET, Items.GOLDEN_CHESTPLATE,
                Items.GOLDEN_LEGGINGS, Items.GOLDEN_BOOTS);
    }

    private static ItemStack armorPiece(EquipmentSlot slot, net.minecraft.world.item.Item head,
                                        net.minecraft.world.item.Item chest, net.minecraft.world.item.Item legs,
                                        net.minecraft.world.item.Item feet) {
        return switch (slot) {
            case HEAD -> new ItemStack(head);
            case CHEST -> new ItemStack(chest);
            case LEGS -> new ItemStack(legs);
            case FEET -> new ItemStack(feet);
            default -> ItemStack.EMPTY;
        };
    }
}
