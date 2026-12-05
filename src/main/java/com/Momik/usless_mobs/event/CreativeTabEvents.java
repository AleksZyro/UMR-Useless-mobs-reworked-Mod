package com.Momik.usless_mobs.event;

import com.Momik.usless_mobs.Usless_mobs;
import com.Momik.usless_mobs.registry.ModCreativeTabs;
import com.Momik.usless_mobs.registry.ModItems;
import java.util.function.Supplier;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.ItemLike;
import net.minecraftforge.registries.ForgeRegistries;
import net.minecraft.world.item.CreativeModeTabs;
import net.minecraftforge.event.BuildCreativeModeTabContentsEvent;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.common.Mod;

@Mod.EventBusSubscriber(modid = Usless_mobs.MODID, bus = Mod.EventBusSubscriber.Bus.MOD)
public final class CreativeTabEvents {
    private CreativeTabEvents() {
    }

    /** Repath items only appear in the vanilla tabs when the world has UMR Repath (see ModCreativeTabs). */
    private static void add(BuildCreativeModeTabContentsEvent event, ItemStack stack) {
        if (stack.isEmpty()) {
            return;
        }
        ResourceLocation id = ForgeRegistries.ITEMS.getKey(stack.getItem());
        if (id != null && ModCreativeTabs.isRepath(id) && !ModCreativeTabs.repathVisible.getAsBoolean()) {
            return;
        }
        event.accept(stack);
    }

    private static void add(BuildCreativeModeTabContentsEvent event, ItemLike item) {
        add(event, new ItemStack(item));
    }

    private static void add(BuildCreativeModeTabContentsEvent event, Supplier<? extends ItemLike> item) {
        add(event, new ItemStack(item.get()));
    }

    @SubscribeEvent
    public static void addContents(BuildCreativeModeTabContentsEvent event) {
        if (event.getTabKey() == CreativeModeTabs.INGREDIENTS) {
            add(event, ModItems.BLAUER_SCHLEIMBALL);
            add(event, ModItems.GOLDENER_SCHLEIMBALL);
            add(event, ModItems.VOID_SCHLEIMBALL);
            add(event, ModItems.NATURE_CRYSTAL);
            add(event, ModItems.LIVING_TISSUE);
            add(event, ModItems.FROST_CORE);
            add(event, ModItems.LIVING_CORE);
            add(event, ModItems.LIVING_CRYSTAL);
            add(event, ModItems.AWAKENED_LIVING_CRYSTAL);
            add(event, ModItems.AXOLOTL_GILLS);
            add(event, ModItems.BAT_WING);
            add(event, ModItems.SHADOWTOOTH);
            add(event, ModItems.TENTACLE);
            add(event, ModItems.GLOW_FLARE);
            add(event, ModItems.POTION_OF_LIFE);
            add(event, ModItems.CORAL_SCALE);
            add(event, ModItems.HELPING_AMETHYST);
            add(event, ModItems.HELPING_SOUL);
            add(event, ModItems.VOID_VITALITY_TEMPLATE);
            add(event, ModItems.CELESTIAL_VITALITY_TEMPLATE);
            add(event, ModItems.BALANCE_UPGRADE_TEMPLATE);
            add(event, ModItems.TRUE_VOID_TEMPLATE);
            add(event, ModItems.TRUE_CELESTIAL_TEMPLATE);
            add(event, ModItems.TRUE_LIVING_TEMPLATE);
            add(event, ModItems.BALANCE_CATALYST);
            add(event, ModItems.CORRUPTED_CHITIN);
            add(event, ModItems.SILVER_DUST);
            add(event, ModItems.INFESTED_STONE_FRAGMENT);
            add(event, ModItems.CORRUPTED_SHARD);
            add(event, ModItems.CORRUPTED_CRYSTAL);
            add(event, ModItems.CORRUPTED_LURE);
            add(event, net.mysith.registry.ModItems.DARK_CRYSTAL.get());
            add(event, net.mysith.registry.ModItems.CELESTIAL_CRYSTAL.get());
            add(event, net.mysith.registry.ModItems.AWAKENED_CELESTIAL_CRYSTAL.get());
            add(event, net.mysith.registry.ModItems.VOID_CRYSTAL.get());
            add(event, net.mysith.registry.ModItems.AWAKENED_VOID_CRYSTAL.get());
            add(event, net.mysith.registry.ModItems.VOID_CORE.get());
            add(event, ModItems.SCHLEIMREAKTOR_SCHMIEDEVORLAGE);
        }

        if (event.getTabKey() == CreativeModeTabs.FUNCTIONAL_BLOCKS) {
            add(event, ModItems.BLAUER_SCHLEIMBLOCK_ITEM);
            add(event, ModItems.GOLDENER_SCHLEIMBLOCK_ITEM);
            add(event, ModItems.KING_SLIME_TROPHY);
            add(event, ModItems.VOID_ALTAR_ITEM);
            add(event, ModItems.CELESTIAL_ALTAR_ITEM);
            add(event, ModItems.LIVING_ALTAR_ITEM);
        }

        if (event.getTabKey() == CreativeModeTabs.TOOLS_AND_UTILITIES) {
            add(event, ModItems.SCHLEIMKERN);
            add(event, ModItems.NETHERITE_SCHLEIMKERN);
            add(event, ModItems.SLIME_KOMPASS);
            add(event, ModItems.SITE_COMPASS);
            add(event, ModItems.GLOWBAIT_FISHING_ROD);
            add(event, ModItems.AXOLOTL_GILLS);
            add(event, ModItems.BAT_WING);
            add(event, ModItems.SHADOWTOOTH);
            add(event, ModItems.GLOW_FLARE);
            add(event, ModItems.CORRUPTION_RESONATOR);
            add(event, ModItems.SILVER_FLARE);
            add(event, ModItems.SILVER_DUST_BOMB);
            add(event, ModItems.INFESTED_BAIT);
            add(event, net.mysith.registry.ModItems.VOID_SUMMONER.get());
            add(event, net.mysith.registry.ModItems.VOIDBOUND_SCYTHE.get());
            add(event, net.mysith.registry.ModItems.CELESTIAL_SCYTHE.get());
            add(event, net.mysith.registry.ModItems.BALANCE_SCYTHE.get());
            add(event, ModItems.VOIDBOUND_AXE);
            add(event, ModItems.VOIDBOUND_PICKAXE);
            add(event, ModItems.VOIDBOUND_SHOVEL);
            add(event, ModItems.VOIDBOUND_HOE);
            add(event, ModItems.CELESTIAL_AXE);
            add(event, ModItems.CELESTIAL_PICKAXE);
            add(event, ModItems.CELESTIAL_SHOVEL);
            add(event, ModItems.CELESTIAL_HOE);
            add(event, ModItems.BALANCE_AXE);
            add(event, ModItems.BALANCE_PICKAXE);
            add(event, ModItems.BALANCE_SHOVEL);
            add(event, ModItems.BALANCE_HOE);
        }

        if (event.getTabKey() == CreativeModeTabs.COMBAT) {
            add(event, ModItems.SCHLEIMREAKTOR_BRUSTPANZER);
            add(event, ModItems.CORRUPTED_CRYSTAL_LEGGINGS);
            add(event, ModItems.VOID_CRYSTAL_HELMET);
            add(event, ModItems.ARMOR_OF_BALANCE_HELMET);
            add(event, ModItems.ARMOR_OF_BALANCE_CHESTPLATE);
            add(event, ModItems.ARMOR_OF_BALANCE_LEGGINGS);
            add(event, ModItems.ARMOR_OF_BALANCE_BOOTS);
            add(event, ModItems.KING_SLIME_KRONE);
            add(event, ModItems.NETHERITE_KINGS_KRONE);
            add(event, net.mysith.registry.ModItems.VOIDBOUND_SCYTHE.get());
            add(event, net.mysith.registry.ModItems.CELESTIAL_SCYTHE.get());
            add(event, net.mysith.registry.ModItems.BALANCE_SCYTHE.get());
            add(event, ModItems.SCHLEIMKERN_SCHWERT);
            add(event, ModItems.NETHERITE_SLIME_CORE_SWORD);
            add(event, ModItems.VOID_SLIME_CORE_SWORD);
            add(event, ModItems.CELESTIAL_SLIME_CORE_SWORD);
            add(event, ModItems.BALANCE_SLIME_CORE_SWORD);
            add(event, ModItems.VOIDBOUND_SHIELD);
            add(event, ModItems.CELESTIAL_SHIELD);
            add(event, ModItems.BALANCE_SHIELD);
            add(event, ModItems.BEAR_CLAW);
            add(event, ModItems.BEARCLAW_NECKLACE);
            add(event, ModItems.AWAKENED_BEARCLAW_NECKLACE);
            add(event, ModItems.ICE_ARROW);
            add(event, ModItems.LIVING_CRYSTAL_HELMET);
            add(event, ModItems.LIVING_ROOT_BOOTS);
            add(event, ModItems.TRUE_CROWN);
            add(event, ModItems.TRUE_VOID_SWORD);
            add(event, ModItems.TRUE_CELESTIAL_SWORD);
            add(event, ModItems.TRUE_LIVING_AXE);
            add(event, ModItems.VOID_TALISMAN);
            add(event, ModItems.CELESTIAL_TALISMAN);
            add(event, ModItems.LIVING_TALISMAN);
            add(event, ModItems.KING_SLIME_TROPHY);
        }

        if (event.getTabKey() == CreativeModeTabs.SPAWN_EGGS) {
            add(event, ModItems.BLAUER_SCHLEIM_SPAWN_EGG);
            add(event, ModItems.GOLDENER_SCHLEIM_SPAWN_EGG.get().getDefaultInstance());
            add(event, ModItems.KING_SCHLEIM_SPAWN_EGG);
            add(event, ModItems.ENDER_SCHLEIM_SPAWN_EGG);
            add(event, ModItems.CELESTIAL_SLIME_SPAWN_EGG);
            add(event, ModItems.CORRUPTED_SILVERFISH_SPAWN_EGG);
            add(event, ModItems.CORRUPTED_SILVERFISH_QUEEN_SPAWN_EGG);
            add(event, ModItems.LIVING_BOSS_SPAWN_EGG);
            add(event, ModItems.FROST_STRAY_SPAWN_EGG);
            add(event, ModItems.WEB_CAVE_SPIDER_SPAWN_EGG);
            add(event, ModItems.CORAL_DROWNED_SPAWN_EGG);
            add(event, ModItems.OCTOPUS_SPAWN_EGG);
            add(event, ModItems.WITCH_BOSS_SPAWN_EGG);
            add(event, ModItems.HELPING_ALLAY_SPAWN_EGG);
            add(event, ModItems.LIVING_SQUID_SPAWN_EGG);
            add(event, ModItems.GIANT_GLOW_SQUID_SPAWN_EGG);
            add(event, ModItems.LIVING_GLOW_SQUID_SPAWN_EGG);
            add(event, ModItems.LIVING_POLAR_BEAR_SPAWN_EGG);
            add(event, ModItems.LIVING_AXOLOTL_SPAWN_EGG);
            add(event, ModItems.LIVING_OCELOT_SPAWN_EGG);
            add(event, ModItems.LIVING_BAT_SPAWN_EGG);
            add(event, ModItems.ROOTED_HUSK_SPAWN_EGG);
            add(event, ModItems.KING_SLIME_SPAWNER);
        }
    }
}
