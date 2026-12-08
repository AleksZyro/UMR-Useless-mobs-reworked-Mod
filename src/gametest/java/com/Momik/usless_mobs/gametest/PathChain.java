package com.Momik.usless_mobs.gametest;

import com.Momik.usless_mobs.item.KingSlimeSpawnerItem;
import com.Momik.usless_mobs.registry.ModBlocks;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.LinkedHashSet;
import java.util.List;
import java.util.Map;
import java.util.Optional;
import java.util.Set;
import java.util.function.Consumer;
import java.util.function.Predicate;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.NonNullList;
import net.minecraft.gametest.framework.GameTestHelper;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.SimpleContainer;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.item.ItemEntity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.inventory.AbstractContainerMenu;
import net.minecraft.world.inventory.CraftingContainer;
import net.minecraft.world.inventory.TransientCraftingContainer;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.item.context.UseOnContext;
import net.minecraft.world.item.crafting.CraftingRecipe;
import net.minecraft.world.item.crafting.Ingredient;
import net.minecraft.world.item.crafting.Recipe;
import net.minecraft.world.item.crafting.RecipeType;
import net.minecraft.world.item.crafting.SmithingRecipe;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.storage.loot.LootParams;
import net.minecraft.world.level.storage.loot.LootTable;
import net.minecraft.world.level.storage.loot.parameters.LootContextParamSets;
import net.minecraft.world.level.storage.loot.parameters.LootContextParams;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.Vec3;
import net.minecraftforge.common.crafting.IShapedRecipe;
import net.minecraftforge.event.ForgeEventFactory;
import net.minecraftforge.registries.ForgeRegistries;

/**
 * A survival progression played inside one GameTest. The player owns a bag; {@link #need(String, int)} obtains an
 * item the way a player would, recursively: vanilla materials are handed out ("Startmaterial": netherite, diamonds,
 * nether stars, ...), everything of the mod comes from its real source: a crafting or smithing recipe resolved by the
 * real RecipeManager (the result must match the recipe the step names), a kill of the real mob or boss with the
 * player as killer (drops are the items that land in the world), a roll of the real chest loot table of a UMR world
 * feature, the void crystal's blood awakening (25 monster kills), the living raid, the summoning items and altars.
 * Every step is logged; a missing source or recipe fails the test with the step that broke.
 */
final class PathChain {
    private static final AbstractContainerMenu NO_MENU = new AbstractContainerMenu(null, -1) {
        @Override
        public ItemStack quickMoveStack(Player player, int index) {
            return ItemStack.EMPTY;
        }

        @Override
        public boolean stillValid(Player player) {
            return true;
        }
    };

    final GameTestHelper helper;
    final ServerLevel level;
    final ServerPlayer player;
    final List<ItemStack> bag = new ArrayList<>();
    final List<String> log = new ArrayList<>();
    private final Map<String, Runnable> sources = new HashMap<>();
    private final Set<String> resolving = new LinkedHashSet<>();
    private final Map<String, Integer> kills = new HashMap<>();

    PathChain(GameTestHelper helper) {
        this.helper = helper;
        this.level = helper.getLevel();
        for (int x = 0; x < 8; x++) for (int z = 0; z < 8; z++) {
            helper.setBlock(x, 0, z, Blocks.STONE);
            for (int y = 1; y < 5; y++) helper.setBlock(x, y, z, Blocks.AIR);
        }
        if (!com.Momik.usless_mobs.repath.RepathPack.isEnabled(level.getServer())) {
            throw new net.minecraft.gametest.framework.GameTestAssertException("UMR Repath is not enabled in the test world");
        }
        // the altar allows every final path once per world and the test world persists: start each run unclaimed
        level.getServer().overworld().getDataStorage().set(com.Momik.usless_mobs.world.TrueCrownTracker.DATA_NAME,
                new com.Momik.usless_mobs.world.TrueCrownTracker());
        // the same for the one reaper scythe a world allows
        level.getServer().overworld().getDataStorage().set(net.mysith.world.ScytheTracker.DATA_NAME,
                new net.mysith.world.ScytheTracker());
        this.player = TestPlayers.survival(helper);
        Vec3 p = helper.absoluteVec(new Vec3(4.5, 1, 2.5));
        player.moveTo(p.x, p.y, p.z, 0.0F, 0.0F);
        registerSources();
    }

    // ---- items and the bag ----------------------------------------------------------------------------------------

    static ResourceLocation rl(String id) {
        return new ResourceLocation(id.contains(":") ? id : "usless_mobs:" + id);
    }

    Item item(String id) {
        Item item = ForgeRegistries.ITEMS.getValue(rl(id));
        if (item == null || item == Items.AIR) {
            throw fail("unknown item " + id);
        }
        return item;
    }

    static String id(Item item) {
        ResourceLocation key = ForgeRegistries.ITEMS.getKey(item);
        return key.getNamespace().equals("usless_mobs") ? key.getPath() : key.toString();
    }

    int count(String id) {
        Item item = item(id);
        return bag.stream().filter(s -> s.is(item)).mapToInt(ItemStack::getCount).sum();
    }

    boolean has(String id) {
        return count(id) > 0;
    }

    void add(ItemStack stack) {
        if (!stack.isEmpty()) {
            bag.add(stack.copy());
        }
    }

    ItemStack take(Predicate<ItemStack> wanted, String what) {
        for (ItemStack s : bag) {
            if (!s.isEmpty() && wanted.test(s)) {
                ItemStack one = s.split(1);
                bag.removeIf(ItemStack::isEmpty);
                return one;
            }
        }
        throw fail("bag has no " + what);
    }

    ItemStack take(String id) {
        need(id, 1);
        Item item = item(id);
        return take(s -> s.is(item), id);
    }

    RuntimeException fail(String message) {
        String trail = log.size() > 6 ? String.join(" > ", log.subList(log.size() - 6, log.size())) : String.join(" > ", log);
        return new net.minecraft.gametest.framework.GameTestAssertException(message + " | last steps: " + trail);
    }

    /** Obtains items until the bag holds n of them. */
    void need(String id, int n) {
        Item item = item(id);
        int guard = 0;
        while (count(id) < n) {
            if (++guard > 800) {
                throw fail("could not obtain " + n + "x " + id + " (have " + count(id) + ")");
            }
            obtain(id, item);
        }
    }

    private void obtain(String id, Item item) {
        if (!id.contains(":") && !ForgeRegistries.ITEMS.getKey(item).getNamespace().equals("usless_mobs")) {
            id = ForgeRegistries.ITEMS.getKey(item).toString();
        }
        if (id.startsWith("minecraft:")) {
            add(new ItemStack(item, item.getMaxStackSize()));   // Startmaterial
            return;
        }
        Runnable source = sources.get(id);
        if (source == null) {
            throw fail("no source for " + id);
        }
        if (!resolving.add(id)) {
            throw fail("cycle while obtaining " + id + " via " + resolving);
        }
        try {
            source.run();
        } finally {
            resolving.remove(id);
        }
    }

    // ---- crafting and smithing ----------------------------------------------------------------------------------

    /** Crafts with the named recipe: ingredients from the bag (obtained if missing), matched by the RecipeManager. */
    ItemStack craft(String recipeId) {
        ResourceLocation key = rl(recipeId);
        Recipe<?> recipe = level.getRecipeManager().byKey(key).orElseThrow(() -> fail("recipe missing: " + key));
        if (!(recipe instanceof CraftingRecipe)) {
            throw fail(key + " is not a crafting recipe");
        }
        ServerLevel at = recipe instanceof com.Momik.usless_mobs.recipe.NetherOnlyShapedRecipe
                ? level.getServer().getLevel(Level.NETHER) : level;
        CraftingContainer grid = new TransientCraftingContainer(NO_MENU, 3, 3);
        NonNullList<Ingredient> ingredients = recipe.getIngredients();
        int width = recipe instanceof IShapedRecipe<?> shaped ? shaped.getRecipeWidth() : 3;
        for (int i = 0; i < ingredients.size(); i++) {
            Ingredient ingredient = ingredients.get(i);
            if (ingredient.isEmpty()) {
                continue;
            }
            int slot = recipe instanceof IShapedRecipe<?> ? (i / width) * 3 + (i % width) : i;
            grid.setItem(slot, takeFor(ingredient));
        }
        Optional<CraftingRecipe> match = level.getRecipeManager().getRecipeFor(RecipeType.CRAFTING, grid, at);
        if (match.isEmpty()) {
            throw fail("the crafting grid for " + key + " matches no recipe");
        }
        ItemStack out = match.get().assemble(grid, level.registryAccess());
        if (!out.is(recipe.getResultItem(level.registryAccess()).getItem())) {
            throw fail(key + " grid crafted " + out + " instead");
        }
        for (ItemStack rest : match.get().getRemainingItems(grid)) {
            add(rest);
        }
        out.onCraftedBy(level, player, out.getCount());
        ForgeEventFactory.firePlayerCraftingEvent(player, out, grid);   // as ResultSlot#onTake does
        log.add("craft " + id(out.getItem()));
        add(out);
        sweepInventory();
        return out;
    }

    private ItemStack takeFor(Ingredient ingredient) {
        for (ItemStack s : bag) {
            if (!s.isEmpty() && ingredient.test(s)) {
                return take(ingredient::test, "ingredient");
            }
        }
        ItemStack[] options = ingredient.getItems();
        if (options.length == 0) {
            throw fail("empty ingredient");
        }
        need(id(options[0].getItem()), 1);
        return take(ingredient::test, id(options[0].getItem()));
    }

    /** Smithing table: template, base and addition from the bag, matched by the RecipeManager. */
    ItemStack smith(String recipeId, String template, String base, String addition) {
        ResourceLocation key = rl(recipeId);
        SimpleContainer table = new SimpleContainer(3);
        table.setItem(0, take(template));
        table.setItem(1, take(base));
        table.setItem(2, take(addition));
        Optional<SmithingRecipe> match = level.getRecipeManager().getRecipeFor(RecipeType.SMITHING, table, level);
        if (match.isEmpty()) {
            throw fail("the smithing table (" + template + ", " + base + ", " + addition + ") matches no recipe");
        }
        if (!match.get().getId().equals(key)) {
            Recipe<?> named = level.getRecipeManager().byKey(key).orElseThrow(() -> fail("recipe missing: " + key));
            if (!match.get().getResultItem(level.registryAccess()).is(named.getResultItem(level.registryAccess()).getItem())) {
                throw fail("smithing matched " + match.get().getId() + " instead of " + key);
            }
        }
        ItemStack out = match.get().assemble(table, level.registryAccess());
        out.onCraftedBy(level, player, out.getCount());
        log.add("smith " + id(out.getItem()));
        add(out);
        return out;
    }

    // ---- kills, loot, mechanisms --------------------------------------------------------------------------------

    private Vec3 arena() {
        return helper.absoluteVec(new Vec3(4.5, 1, 6.5));
    }

    /** Spawns the mob and kills it as the player; its drops go into the bag. */
    LivingEntity kill(String entityId, Consumer<LivingEntity> prepare) {
        EntityType<?> type = ForgeRegistries.ENTITY_TYPES.getValue(rl(entityId));
        if (type == null) {
            throw fail("unknown entity " + entityId);
        }
        Entity entity = type.create(level);
        if (!(entity instanceof LivingEntity living)) {
            throw fail(entityId + " is not a living entity");
        }
        Vec3 at = arena();
        living.moveTo(at.x, at.y, at.z, 0.0F, 0.0F);
        if (prepare != null) {
            prepare.accept(living);
        }
        level.addFreshEntity(living);
        killEntity(living);
        return living;
    }

    void killEntity(LivingEntity living) {
        DamageSource source = level.damageSources().playerAttack(player);
        living.setLastHurtByPlayer(player);
        living.invulnerableTime = 0;
        living.hurt(source, living.getMaxHealth() * 4.0F + 100.0F);
        if (!living.isDeadOrDying() && !living.isRemoved()) {
            // bosses guard against one-shots (phases, shields): the death itself is the real one with the player as killer
            living.die(source);
        }
        String type = ForgeRegistries.ENTITY_TYPES.getKey(living.getType()).getPath();
        kills.merge(type, 1, Integer::sum);
        collectDrops(living.position());
        living.discard();
        clearMobs();
    }

    private void collectDrops(Vec3 around) {
        AABB box = new AABB(around, around).inflate(24.0D);
        for (ItemEntity drop : level.getEntitiesOfClass(ItemEntity.class, box)) {
            add(drop.getItem());
            drop.discard();
        }
        sweepInventory();
    }

    /** Split slimes, minions and summons left in this test's own batch area. */
    private void clearMobs() {
        Vec3 c = arena();
        for (Entity e : level.getEntities((Entity) null, new AABB(c, c).inflate(48.0D),
                e -> e instanceof LivingEntity && !(e instanceof Player) && e.isAlive())) {
            e.discard();
        }
        for (ItemEntity drop : level.getEntitiesOfClass(ItemEntity.class, new AABB(c, c).inflate(48.0D))) {
            add(drop.getItem());
            drop.discard();
        }
    }

    /** Items the game put into the player's inventory (rewards) go into the bag. */
    void sweepInventory() {
        for (int i = 0; i < player.getInventory().getContainerSize(); i++) {
            ItemStack s = player.getInventory().getItem(i);
            if (!s.isEmpty()) {
                add(s);
                player.getInventory().setItem(i, ItemStack.EMPTY);
            }
        }
    }

    void rollChest(String table) {
        LootTable loot = level.getServer().getLootData().getLootTable(rl("chests/" + table));
        if (loot == LootTable.EMPTY) {
            throw fail("loot table missing: chests/" + table);
        }
        LootParams params = new LootParams.Builder(level).withParameter(LootContextParams.ORIGIN, arena())
                .create(LootContextParamSets.CHEST);
        for (ItemStack s : loot.getRandomItems(params)) {
            add(s);
        }
        kills.merge("chest:" + table, 1, Integer::sum);
    }

    private BlockPos altarSpot() {
        return new BlockPos(4, 1, 6);
    }

    void useOn(BlockPos rel) {
        BlockPos abs = helper.absolutePos(rel);
        ItemStack stack = player.getMainHandItem();
        stack.getItem().useOn(new UseOnContext(player, InteractionHand.MAIN_HAND,
                new BlockHitResult(Vec3.atCenterOf(abs).add(0, 0.5, 0), Direction.UP, abs, false)));
    }

    private void hold(String id) {
        player.setItemInHand(InteractionHand.MAIN_HAND, take(id));
    }

    private void carry(String id) {
        player.getInventory().add(take(id));
    }

    /** Summons with the item in hand on the altar block, kills the boss that appears. */
    private void summonAndKill(Block altar, String summoner, String[] carried, EntityType<?> boss, String what) {
        for (String c : carried) {
            need(c, 1);
        }
        need(summoner, 1);
        helper.setBlock(altarSpot(), altar);
        hold(summoner);
        for (String c : carried) {
            carry(c);
        }
        useOn(altarSpot());
        // the Void Reaper arrives after a two-second warning; a path run does not wait for it
        com.Momik.usless_mobs.ritual.VoidReaperWarning.tick(level.getServer(), true);
        LivingEntity found = findAlive(boss);
        if (found == null) {
            throw fail(what + " summoned nothing");
        }
        log.add("summon " + what);
        killEntity(found);
        helper.setBlock(altarSpot(), Blocks.AIR);
        sweepInventory();
    }

    private LivingEntity findAlive(EntityType<?> type) {
        Vec3 c = arena();
        for (Entity e : level.getEntities(type, new AABB(c, c).inflate(24.0D), Entity::isAlive)) {
            if (e instanceof LivingEntity living) {
                return living;
            }
        }
        return null;
    }

    private void summonKing() {
        need("goldener_schleimblock", 1);
        need("king_slime_spawner", 1);
        take("king_slime_spawner");   // the summoner is used up by the ritual
        take("goldener_schleimblock");
        helper.setBlock(altarSpot(), ModBlocks.GOLDENER_SCHLEIMBLOCK.get());
        LivingEntity king = KingSlimeSpawnerItem.summonOn(level, helper.absolutePos(altarSpot()));
        if (king == null) {
            throw fail("King Slime ritual raised nothing");
        }
        log.add("summon King Slime");
        killEntity(king);
        helper.setBlock(altarSpot(), Blocks.AIR);
    }

    /** The void crystal awakens after 25 monster kills while it is held (AwakenedCrystalHandler). */
    private void awakenVoidCrystal() {
        need("void_crystal", 1);
        hold("void_crystal");
        for (int i = 0; i < 25; i++) {
            Vec3 at = arena();
            net.minecraft.world.entity.monster.Zombie zombie = EntityType.ZOMBIE.create(level);
            zombie.moveTo(at.x, at.y, at.z, 0.0F, 0.0F);
            level.addFreshEntity(zombie);
            DamageSource source = level.damageSources().playerAttack(player);
            zombie.setLastHurtByPlayer(player);
            boolean hit = zombie.hurt(source, 1000.0F);
            if (i == 0 && !zombie.isDeadOrDying()) {
                throw fail("blood awakening: the zombie did not die (hurt=" + hit + ", health=" + zombie.getHealth()
                        + ", difficulty=" + level.getDifficulty() + ", added=" + zombie.isAddedToWorld() + ")");
            }
            zombie.discard();
        }
        if (!player.getMainHandItem().isEmpty() && player.getMainHandItem().hasTag()) {
            log.add("crystal tag " + player.getMainHandItem().getTag());
        }
        kills.merge("zombie (blood awakening)", 25, Integer::sum);
        clearMobs();
        sweepInventory();   // the awakened crystal (it may sit in the hand slot the used-up crystal left) and leftovers
        log.add("awaken void crystal");
    }

    /** The living crystal on moss calls the living raid; the last raider's death gives the awakened crystal. */
    private void livingRaid() {
        need("living_crystal", 1);
        helper.setBlock(altarSpot(), Blocks.MOSS_BLOCK);
        hold("living_crystal");
        useOn(altarSpot());
        Vec3 c = arena();
        // raiders stand on the terrain around the crystal (heightmap), which may be far above or below the test floor
        List<Entity> raiders = level.getEntities((Entity) null, new AABB(c.x - 24, level.getMinBuildHeight(), c.z - 24,
                        c.x + 24, level.getMaxBuildHeight(), c.z + 24),
                e -> e.isAlive() && e.getPersistentData().hasUUID("UslessMobsLivingRaidOwner"));
        if (raiders.isEmpty()) {
            throw fail("the living crystal started no raid (hand " + player.getMainHandItem() + ", block "
                    + level.getBlockState(helper.absolutePos(altarSpot())) + ", difficulty " + level.getDifficulty() + ")");
        }
        for (Entity raider : raiders) {
            killEntity((LivingEntity) raider);
        }
        helper.setBlock(altarSpot(), Blocks.AIR);
        sweepInventory();
        log.add("living raid x" + raiders.size());
    }

    private void farmBlueSlime(boolean golden) {
        kill("blauer_schleim", e -> {
            CompoundTag tag = new CompoundTag();
            e.saveWithoutId(tag);
            tag.putBoolean("Golden", golden);
            tag.putInt("Size", 0);
            e.load(tag);
        });
    }

    // ---- where each mod item comes from ---------------------------------------------------------------------------

    private void craftSource(String item, String recipe) {
        sources.put(item, () -> craft(recipe));
    }

    private void smithSource(String item, String recipe, String template, String base, String addition) {
        sources.put(item, () -> smith(recipe, template, base, addition));
    }

    private void registerSources() {
        // slimes and the slime core line
        sources.put("blauer_schleimball", () -> farmBlueSlime(false));
        sources.put("goldener_schleimball", () -> farmBlueSlime(true));
        sources.put("schleimkern", () -> rollChest("slime_cave"));
        craftSource("blauer_schleimblock", "blauer_schleimblock");
        craftSource("goldener_schleimblock", "goldener_schleimblock");
        craftSource("schleimkern_schwert", "schleimkern_schwert");
        craftSource("netherite_schleimkern", "netherite_schleimkern");
        craftSource("netherite_slime_core_sword", "netherite_slime_core_sword");
        craftSource("king_slime_spawner", "king_slime_spawner");
        for (String drop : new String[]{"king_slime_krone", "schleimreaktor_schmiedevorlage", "balance_upgrade_template"}) {
            sources.put(drop, this::summonKing);
        }
        smithSource("schleimreaktor_brustpanzer", "schleimreaktor_brustpanzer",
                "schleimreaktor_schmiedevorlage", "minecraft:netherite_chestplate", "netherite_schleimkern");
        smithSource("netherite_kings_krone", "netherite_kings_krone_smithing",
                "schleimreaktor_schmiedevorlage", "king_slime_krone", "netherite_schleimkern");

        // void
        sources.put("void_schleimball", () -> kill("ender_schleim", null));
        for (String drop : new String[]{"celestial_crystal", "celestial_vitality_template", "soul_fragment"}) {
            sources.put(drop, () -> kill("celestial_slime", null));
        }
        craftSource("void_summoner", "void_summoner");
        for (String drop : new String[]{"void_crystal", "void_core", "void_vitality_template"}) {
            sources.put(drop, () -> summonAndKill(Blocks.CRYING_OBSIDIAN, "void_summoner", new String[0],
                    net.mysith.registry.ModEntities.VOID_REAPER.get(), "Void Reaper"));
        }
        sources.put("awakened_void_crystal", this::awakenVoidCrystal);
        craftSource("soul_crystal", "soul_crystal");
        smithSource("void_slime_core_sword", "void_slime_core_sword_smithing",
                "void_vitality_template", "netherite_slime_core_sword", "awakened_void_crystal");
        sources.put("true_void_template", () -> rollChest("void_shrine"));

        // celestial
        sources.put("helping_soul", () -> rollChest("slime_cave"));
        craftSource("awakened_celestial_crystal", "awakened_celestial_crystal");
        smithSource("celestial_slime_core_sword", "celestial_slime_core_sword_smithing",
                "celestial_vitality_template", "netherite_slime_core_sword", "awakened_celestial_crystal");
        sources.put("true_celestial_template", () -> rollChest("celestial_spire"));

        // living
        sources.put("living_tissue", () -> kill("minecraft:cave_spider", null));
        sources.put("nature_crystal", () -> kill("minecraft:bat", null));
        sources.put("shadowtooth", () -> kill("minecraft:bat", null));
        sources.put("glow_flare", () -> kill("minecraft:glow_squid", null));
        sources.put("axolotl_gills", () -> kill("minecraft:axolotl", null));
        sources.put("frost_core", () -> kill("frost_stray", null));
        sources.put("bear_claw", () -> kill("minecraft:polar_bear", null));
        sources.put("living_core", () -> summonAndKill(Blocks.MOSS_BLOCK, "nature_crystal",
                new String[]{"living_tissue", "frost_core"}, com.Momik.usless_mobs.registry.ModEntities.LIVING_BOSS.get(), "Living Boss"));
        sources.put("potion_of_life", () -> summonAndKill(Blocks.BREWING_STAND, "nature_crystal",
                new String[]{"shadowtooth", "glow_flare", "axolotl_gills"}, com.Momik.usless_mobs.registry.ModEntities.WITCH_BOSS.get(), "Witch Boss"));
        craftSource("living_crystal", "living_crystal");
        sources.put("awakened_living_crystal", this::livingRaid);
        craftSource("living_crystal_helmet", "living_crystal_helmet");
        craftSource("living_root_boots", "living_root_boots");
        sources.put("true_living_template", () -> rollChest("living_grove"));

        // corruption and the balance line
        sources.put("corrupted_shard", () -> kill("corrupted_silverfish", null));
        craftSource("corrupted_crystal", "corrupted_crystal");
        craftSource("corrupted_lure", "corrupted_lure");
        sources.put("silver_dust", () -> kill("corrupted_silverfish", null));
        sources.put("infested_stone_fragment", () -> kill("corrupted_silverfish", null));
        craftSource("dark_crystal", "dark_crystal");
        smithSource("corrupted_crystal_leggings", "corrupted_crystal_leggings",
                "schleimreaktor_schmiedevorlage", "minecraft:netherite_leggings", "corrupted_crystal");
        smithSource("void_crystal_helmet", "void_crystal_helmet_smithing",
                "void_vitality_template", "living_crystal_helmet", "awakened_void_crystal");
        craftSource("bearclaw_necklace", "bearclaw_necklace");
        craftSource("awakened_bearclaw_necklace", "awakened_bearclaw_necklace");
        craftSource("balance_catalyst", "balance_catalyst");
        smithSource("armor_of_balance_helmet", "armor_of_balance_helmet_smithing", "balance_upgrade_template", "void_crystal_helmet", "balance_catalyst");
        smithSource("armor_of_balance_chestplate", "armor_of_balance_chestplate_smithing", "balance_upgrade_template", "schleimreaktor_brustpanzer", "balance_catalyst");
        smithSource("armor_of_balance_leggings", "armor_of_balance_leggings_smithing", "balance_upgrade_template", "corrupted_crystal_leggings", "balance_catalyst");
        smithSource("armor_of_balance_boots", "armor_of_balance_boots_smithing", "balance_upgrade_template", "living_root_boots", "balance_catalyst");
        craftSource("true_crown", "true_crown");
    }

    // ---- the Balanced Crown and the altar -------------------------------------------------------------------------

    /** Crafts the Balanced Crown (the craft raises the three altars), visits its royal form and comes back. */
    void balancedCrown() {
        need("true_crown", 1);
        assertAltar(ModBlocks.VOID_ALTAR.get(), "void");
        assertAltar(ModBlocks.CELESTIAL_ALTAR.get(), "celestial");
        assertAltar(ModBlocks.LIVING_ALTAR.get(), "living");
        craft("royal_balance_crown");
        craft("royal_balance_crown_combat");
        if (!has("true_crown")) {
            throw fail("the royal Balanced Crown did not turn back");
        }
    }

    private BlockPos findBlock(Block block) {
        for (BlockPos pos : BlockPos.betweenClosed(helper.absolutePos(new BlockPos(-4, 0, -4)), helper.absolutePos(new BlockPos(11, 5, 11)))) {
            if (level.getBlockState(pos).is(block)) {
                return pos.immutable();
            }
        }
        return null;
    }

    private void assertAltar(Block altar, String what) {
        if (findBlock(altar) == null) {
            throw fail("crafting the Balanced Crown raised no " + what + " altar");
        }
    }

    /** Offers the Balanced Crown at the path's altar: path chosen, combat crown and four True templates. */
    void chooseAtAltar(Block altar) {
        BlockPos pos = findBlock(altar);
        if (pos == null) {
            throw fail("altar missing");
        }
        carry("true_crown");
        BlockState state = level.getBlockState(pos);
        state.use(level, player, InteractionHand.MAIN_HAND, new BlockHitResult(Vec3.atCenterOf(pos), Direction.UP, pos, false));
        if (player.getInventory().contains(new ItemStack(item("true_crown")))) {
            throw fail("the altar did not take the Balanced Crown");
        }
        sweepInventory();
        log.add("altar " + ForgeRegistries.BLOCKS.getKey(altar).getPath());
    }

    String summary() {
        return "steps=" + log.size() + " kills/rolls=" + kills;
    }
}
