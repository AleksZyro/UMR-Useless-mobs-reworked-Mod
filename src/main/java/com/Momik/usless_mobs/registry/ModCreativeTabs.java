package com.Momik.usless_mobs.registry;

import com.Momik.usless_mobs.Usless_mobs;
import com.Momik.usless_mobs.repath.RepathContent;
import net.minecraft.core.registries.Registries;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.item.ArmorItem;
import net.minecraft.world.item.ArrowItem;
import net.minecraft.world.item.CreativeModeTab;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.ProjectileWeaponItem;
import net.minecraft.world.item.ShieldItem;
import net.minecraft.world.item.SpawnEggItem;
import net.minecraft.world.item.SwordItem;
import net.minecraft.world.item.TridentItem;
import net.minecraftforge.registries.DeferredRegister;
import net.minecraftforge.registries.ForgeRegistries;
import net.minecraftforge.registries.RegistryObject;

import java.util.Comparator;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.function.BooleanSupplier;

/**
 * Three content-sorted tabs (like larger mods) instead of one tab per allegiance path.
 * Every item registered under the mod id lands in exactly one tab, so nothing can be forgotten;
 * UMR content comes first, UMR Repath content follows at the end of each tab.
 */
public final class ModCreativeTabs {
    private ModCreativeTabs() {}

    public enum Section { ITEMS, COMBAT, MOBS }

    public static final DeferredRegister<CreativeModeTab> CREATIVE_TABS = DeferredRegister.create(Registries.CREATIVE_MODE_TAB, Usless_mobs.MODID);

    public static final RegistryObject<CreativeModeTab> ITEMS_TAB = CREATIVE_TABS.register("usless_mobs_tab",
            () -> CreativeModeTab.builder()
                    .title(Component.translatable("itemGroup.usless_mobs.items"))
                    .icon(() -> new ItemStack(ModItems.BLAUER_SCHLEIMBLOCK_ITEM.get()))
                    .displayItems((params, output) -> visibleItemsFor(Section.ITEMS).forEach(output::accept))
                    .build());

    public static final RegistryObject<CreativeModeTab> COMBAT_TAB = CREATIVE_TABS.register("combat_tab",
            () -> CreativeModeTab.builder()
                    .title(Component.translatable("itemGroup.usless_mobs.combat"))
                    .icon(() -> new ItemStack(ModItems.SCHLEIMKERN_SCHWERT.get()))
                    .withTabsBefore(ITEMS_TAB.getKey())
                    .displayItems((params, output) -> visibleItemsFor(Section.COMBAT).forEach(output::accept))
                    .build());

    public static final RegistryObject<CreativeModeTab> MOBS_TAB = CREATIVE_TABS.register("mobs_tab",
            () -> CreativeModeTab.builder()
                    .title(Component.translatable("itemGroup.usless_mobs.mobs"))
                    .icon(() -> new ItemStack(ModItems.BLAUER_SCHLEIM_SPAWN_EGG.get()))
                    .withTabsBefore(COMBAT_TAB.getKey())
                    .displayItems((params, output) -> visibleItemsFor(Section.MOBS).forEach(output::accept))
                    .build());

    /** Raw mob drops belong with the mobs. */
    private static final Set<String> MOB_DROPS = Set.of(
            "blauer_schleimball", "goldener_schleimball", "void_schleimball", "axolotl_gills", "bat_wing",
            "shadowtooth", "tentacle", "coral_scale", "bear_claw", "web_gland", "pressurized_ink_sac",
            "giant_ink_heart", "corrupted_chitin", "infested_stone_fragment", "silver_dust", "frost_core",
            "living_tissue", "soul_fragment", "helping_soul");

    /** Items whose id reveals them as mob-related: summons, trophies, baits, mob trackers. */
    private static final List<String> MOB_MARKERS = List.of(
            "spawn_egg", "spawner", "summoner", "trophy", "infested_bait", "soul_container", "soul_codex", "soul_compass",
            "slime_kompass");

    /** Equipment worn or wielded but not a vanilla weapon/armour class. */
    private static final List<String> EQUIPMENT_MARKERS = List.of(
            "scythe", "talisman", "krone", "crown", "necklace", "_king", "god_king", "bomb", "potion_of_life");

    /** Families keep related items together inside a tab (lower first). */
    private static final List<String> FAMILY_ORDER = List.of(
            "schleim|slime", "living", "frost", "coral", "corrupt|silver", "void", "celestial", "balance", "true_");

    public static Section sectionOf(Item item, String id) {
        if (item instanceof SpawnEggItem || MOB_DROPS.contains(id) || MOB_MARKERS.stream().anyMatch(id::contains)) {
            return Section.MOBS;
        }
        if (item instanceof ArmorItem || item instanceof SwordItem || item instanceof ShieldItem
                || item instanceof ProjectileWeaponItem || item instanceof ArrowItem || item instanceof TridentItem
                || EQUIPMENT_MARKERS.stream().anyMatch(id::contains)) {
            return Section.COMBAT;
        }
        return Section.ITEMS;
    }

    private static int family(String id) {
        for (int i = 0; i < FAMILY_ORDER.size(); i++) {
            for (String key : FAMILY_ORDER.get(i).split("[|]")) {
                if (id.contains(key)) {
                    return i;
                }
            }
        }
        return FAMILY_ORDER.size();
    }

    public static List<ItemStack> itemsFor(Section section) {
        return ForgeRegistries.ITEMS.getEntries().stream()
                .filter(e -> e.getKey().location().getNamespace().equals(Usless_mobs.MODID))
                .filter(e -> sectionOf(e.getValue(), e.getKey().location().getPath()) == section)
                .sorted(Comparator.<Map.Entry<net.minecraft.resources.ResourceKey<Item>, Item>>comparingInt(
                                e -> RepathContent.isRepath(e.getKey().location()) ? 1 : 0)
                        .thenComparingInt(e -> family(e.getKey().location().getPath()))
                        .thenComparing(e -> e.getKey().location().getPath()))
                .map(e -> e.getValue().getDefaultInstance())
                .toList();
    }

    /**
     * Whether the current world has UMR Repath. Tabs are built on the client only; the client sets a real
     * check at setup (integrated server state, or the synced Repath recipes on a remote server).
     */
    public static volatile BooleanSupplier repathVisible = () -> true;

    /** Tab contents without Repath items when the world does not have the UMR Repath pack. */
    public static List<ItemStack> visibleItemsFor(Section section) {
        boolean repath = repathVisible.getAsBoolean();
        return itemsFor(section).stream()
                .filter(stack -> repath || !isRepath(ForgeRegistries.ITEMS.getKey(stack.getItem())))
                .toList();
    }

    /** Exposed for tests and the JEI plugin. */
    public static boolean isRepath(ResourceLocation id) {
        return RepathContent.isRepath(id);
    }
}
