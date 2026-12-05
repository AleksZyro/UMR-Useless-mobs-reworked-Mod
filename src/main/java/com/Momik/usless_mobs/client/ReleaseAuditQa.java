package com.Momik.usless_mobs.client;

import com.Momik.usless_mobs.Usless_mobs;
import com.Momik.usless_mobs.registry.ModCreativeTabs;
import com.Momik.usless_mobs.repath.RepathContent;
import com.Momik.usless_mobs.repath.RepathPack;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import com.mojang.datafixers.util.Pair;
import com.mojang.logging.LogUtils;
import net.minecraft.client.KeyMapping;
import net.minecraft.client.Minecraft;
import net.minecraft.client.Screenshot;
import net.minecraft.client.gui.screens.TitleScreen;
import net.minecraft.client.gui.screens.inventory.CreativeModeInventoryScreen;
import net.minecraft.client.sounds.WeighedSoundEvents;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Holder;
import net.minecraft.core.registries.Registries;
import net.minecraft.network.chat.Component;
import net.minecraft.network.chat.contents.TranslatableContents;
import net.minecraft.resources.ResourceKey;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.server.packs.resources.Resource;
import net.minecraft.world.Difficulty;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.MobCategory;
import net.minecraft.world.entity.MobSpawnType;
import net.minecraft.world.entity.SpawnPlacements;
import net.minecraft.world.entity.item.ItemEntity;
import net.minecraft.world.entity.projectile.Projectile;
import net.minecraft.world.item.CreativeModeTab;
import net.minecraft.world.item.CreativeModeTabs;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.crafting.Recipe;
import net.minecraft.world.level.GameRules;
import net.minecraft.world.level.GameType;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.LevelSettings;
import net.minecraft.world.level.WorldDataConfiguration;
import net.minecraft.world.level.biome.Biome;
import net.minecraft.world.level.biome.MobSpawnSettings;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.levelgen.Heightmap;
import net.minecraft.world.level.levelgen.WorldOptions;
import net.minecraft.world.level.levelgen.presets.WorldPresets;
import net.minecraft.world.level.storage.loot.LootDataType;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;
import net.minecraft.world.flag.FeatureFlags;
import net.minecraft.world.level.DataPackConfig;
import net.minecraftforge.api.distmarker.Dist;
import net.minecraftforge.event.TickEvent;
import net.minecraftforge.event.entity.EntityJoinLevelEvent;
import net.minecraftforge.event.entity.living.LivingAttackEvent;
import net.minecraftforge.event.entity.living.MobEffectEvent;
import net.minecraftforge.event.entity.living.MobSpawnEvent;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.common.Mod;
import net.minecraftforge.fml.loading.FMLEnvironment;
import net.minecraftforge.registries.ForgeRegistries;
import org.slf4j.Logger;

import java.io.InputStreamReader;
import java.io.Reader;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.HashSet;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.Queue;
import java.util.Set;
import java.util.TreeMap;
import java.util.TreeSet;
import java.util.UUID;
import java.util.concurrent.ConcurrentLinkedQueue;
import java.util.function.Consumer;
import java.util.stream.Collectors;

/**
 * Development-only release audit ({@code -Dumr.qa.release=<seed>}, inactive in production). From the title
 * screen it creates a fresh normal survival world (UMR Repath off, or on with {@code -Dumr.qa.releaseRepath=true})
 * and logs {@code RQA_} lines: packs, recipes, advancements, loot tables, language keys of every registered
 * UMR object in en_us and de_de, sounds, creative tab contents, which biomes carry each mob's spawns, natural
 * spawns observed while the player visits those biomes, live fights of every core mob against the player
 * (attacks, projectiles, effects) and their death drops. Screenshots go to {@code run/screenshots/umr-rqa-*}.
 */
@Mod.EventBusSubscriber(modid = Usless_mobs.MODID, value = Dist.CLIENT, bus = Mod.EventBusSubscriber.Bus.FORGE)
public final class ReleaseAuditQa {
    private static final Logger LOGGER = LogUtils.getLogger();
    private static final String SEED = FMLEnvironment.production ? "" : System.getProperty("umr.qa.release", "");
    private static final boolean REPATH = Boolean.getBoolean("umr.qa.releaseRepath");
    private static final boolean EXIT = Boolean.getBoolean("umr.qa.exit");
    private static final String TAG = REPATH ? "repath" : "core";

    /** Core mobs, how to fight them: target "player", a vanilla id, or "none"; arena "land" or "water". */
    private record Fight(String mob, String target, String arena, double distance, int ticks, boolean provoke) {
        Fight(String mob, String target, String arena) {
            this(mob, target, arena, 6.0D, 160, false);
        }
    }

    private static final List<Fight> CORE_FIGHTS = List.of(
            new Fight("blauer_schleim", "player", "land", 3.0D, 240, false),
            new Fight("ender_schleim", "player", "land", 3.0D, 240, false),
            new Fight("corrupted_silverfish", "player", "land"),
            new Fight("frost_stray", "player", "land"),
            new Fight("web_cave_spider", "player", "land"),
            new Fight("coral_drowned", "player", "land"),
            new Fight("rooted_husk", "player", "land"),
            new Fight("living_bat", "player", "land", 1.5D, 200, false),
            new Fight("living_polar_bear", "player", "land"),
            new Fight("soul_endermite", "player", "land"),
            new Fight("living_ocelot", "minecraft:zombie", "land", 3.0D, 200, true),
            new Fight("helping_allay", "none", "land"),
            new Fight("octopus", "player", "water", 2.0D, 200, false),
            new Fight("living_squid", "player", "water", 2.5D, 160, true),
            new Fight("living_glow_squid", "player", "water", 2.5D, 160, true),
            new Fight("living_axolotl", "minecraft:drowned", "water"),
            new Fight("giant_squid", "player", "water", 7.0D, 400, false),
            new Fight("giant_glow_squid", "player", "water", 7.0D, 400, false));

    private static final List<Fight> REPATH_FIGHTS = List.of(
            new Fight("king_schleim", "player", "land"),
            new Fight("celestial_slime", "player", "land"),
            new Fight("void_reaper", "player", "land"),
            new Fight("living_boss", "player", "land"),
            new Fight("witch_boss", "player", "land"));

    /** Vanilla reworked mobs: killed repeatedly to check that their code drops never leak Repath items. */
    private static final List<String> VANILLA_DROP_CHECK = List.of(
            "minecraft:squid", "minecraft:glow_squid", "minecraft:polar_bear", "minecraft:axolotl", "minecraft:bat",
            "minecraft:drowned", "minecraft:husk", "minecraft:stray", "minecraft:cave_spider", "minecraft:spider");

    private record Visit(String name, ResourceKey<Level> dimension, ResourceLocation biome, boolean cave, int ticks) {}

    private static final List<Visit> VISITS = List.of(
            new Visit("desert", Level.OVERWORLD, rl("minecraft:desert"), false, 1000),
            new Visit("snowy_plains", Level.OVERWORLD, rl("minecraft:snowy_plains"), false, 500),
            new Visit("ice_spikes", Level.OVERWORLD, rl("minecraft:ice_spikes"), false, 400),
            new Visit("swamp", Level.OVERWORLD, rl("minecraft:swamp"), false, 1000),
            new Visit("jungle", Level.OVERWORLD, rl("minecraft:jungle"), false, 400),
            new Visit("warm_ocean", Level.OVERWORLD, rl("minecraft:warm_ocean"), false, 500),
            new Visit("lukewarm_ocean", Level.OVERWORLD, rl("minecraft:lukewarm_ocean"), false, 500),
            new Visit("umr_deep_ocean", Level.OVERWORLD, rl("usless_mobs:deep_ocean"), false, 600),
            new Visit("big_underwater_cave", Level.OVERWORLD, rl("usless_mobs:big_underwater_cave"), true, 600),
            new Visit("lush_caves", Level.OVERWORLD, rl("minecraft:lush_caves"), true, 800),
            new Visit("dripstone_caves", Level.OVERWORLD, rl("minecraft:dripstone_caves"), true, 500),
            new Visit("end_highlands", Level.END, rl("minecraft:end_highlands"), false, 600));

    private static boolean created;
    private static int clientTicks;
    private static volatile boolean started;
    private static final Queue<String> captures = new ConcurrentLinkedQueue<>();

    // ---- server-side script
    private interface Step { int run(MinecraftServer server); }   // returns ticks to wait after it
    private static final List<Step> script = new ArrayList<>();
    private static int stepIndex;
    private static int waitTicks;
    private static volatile boolean clientChecksDone;

    // fight bookkeeping (server thread)
    private static Mob subject;
    private static LivingEntity dummy;
    private static String fightMob = "";
    private static final Map<String, Integer> attackSources = new TreeMap<>();
    private static float damageToTarget;
    private static final List<String> projectileTypes = new ArrayList<>();
    private static final Set<String> effectsOnTarget = new TreeSet<>();
    private static final Set<UUID> scripted = new HashSet<>();
    private static final Map<String, Integer> naturalSpawns = new TreeMap<>();
    private static BlockPos landArena;
    private static BlockPos waterArena;
    private static final List<String> leaks = new ArrayList<>();
    private static final List<String> failures = new ArrayList<>();

    private ReleaseAuditQa() {}

    private static ResourceLocation rl(String id) {
        return ResourceLocation.tryParse(id);
    }

    private static boolean enabled() {
        return !SEED.isBlank();
    }

    // ------------------------------------------------------------------ client side

    @SubscribeEvent
    public static void onClientTick(TickEvent.ClientTickEvent event) {
        if (!enabled() || event.phase != TickEvent.Phase.END) return;
        Minecraft mc = Minecraft.getInstance();
        if (!created) {
            if (mc.screen instanceof TitleScreen && mc.level == null) {
                created = true;
                createWorld(mc);
            }
            return;
        }
        MinecraftServer server = mc.getSingleplayerServer();
        if (mc.player == null || server == null) return;
        clientTicks++;
        if (clientTicks == 1) {
            mc.options.pauseOnLostFocus = false;
            mc.options.particles().set(net.minecraft.client.ParticleStatus.ALL);
        }
        if (clientTicks == 60) {
            clientChecks(mc);
            started = true;
        }
        if (clientTicks >= 80 && clientTicks < 80 + 3 * 30) {
            creativeTabCaptures(mc, clientTicks - 80);
        }
        if (clientTicks == 80 + 3 * 30 + 5) {
            mc.setScreen(null);
            mc.options.hideGui = true;
            clientChecksDone = true;
        }
    }

    private static void createWorld(Minecraft mc) {
        long seed = Long.parseLong(SEED);
        String name = "umr-rqa-" + TAG + "-" + SEED + "-" + (System.currentTimeMillis() / 1000L);
        DataPackConfig packs = REPATH
                ? new DataPackConfig(List.of("vanilla", RepathPack.PACK_ID), List.of())
                : new DataPackConfig(List.of("vanilla"), List.of(RepathPack.PACK_ID));   // Repath is on by default: switch it off
        GameRules rules = new GameRules();
        LevelSettings settings = new LevelSettings(name, GameType.SURVIVAL, false, Difficulty.NORMAL, true,
                rules, new WorldDataConfiguration(packs, FeatureFlags.DEFAULT_FLAGS));
        LOGGER.info("RQA_CREATE world={} seed={} repathRequested={}", name, seed, REPATH);
        mc.createWorldOpenFlows().createFreshLevel(name, settings, new WorldOptions(seed, true, false),
                WorldPresets::createNormalWorldDimensions);
    }

    /** Language, sounds, key mappings and creative tab contents: everything the client owns. */
    private static void clientChecks(Minecraft mc) {
        try {
            Map<String, Set<String>> lang = new LinkedHashMap<>();
            for (String code : List.of("en_us", "de_de")) {
                Set<String> keys = new HashSet<>();
                for (Resource resource : mc.getResourceManager().getResourceStack(
                        ResourceLocation.tryBuild(Usless_mobs.MODID, "lang/" + code + ".json"))) {
                    try (Reader reader = new InputStreamReader(resource.open(), StandardCharsets.UTF_8)) {
                        JsonObject json = JsonParser.parseReader(reader).getAsJsonObject();
                        keys.addAll(json.keySet());
                        json.entrySet().forEach(e -> {
                            if (e.getValue().getAsString().indexOf('ß') >= 0) {
                                LOGGER.warn("RQA_LANG_SHARP_S lang={} key={}", code, e.getKey());
                            }
                        });
                    }
                }
                lang.put(code, keys);
            }
            Map<String, String> required = new TreeMap<>();
            ForgeRegistries.ITEMS.getEntries().stream().filter(e -> mine(e.getKey().location()))
                    .forEach(e -> required.put(e.getValue().getDescriptionId(), "item " + e.getKey().location()));
            ForgeRegistries.BLOCKS.getEntries().stream().filter(e -> mine(e.getKey().location()))
                    .forEach(e -> required.put(e.getValue().getDescriptionId(), "block " + e.getKey().location()));
            ForgeRegistries.ENTITY_TYPES.getEntries().stream().filter(e -> mine(e.getKey().location()))
                    .forEach(e -> required.put(e.getValue().getDescriptionId(), "entity " + e.getKey().location()));
            ForgeRegistries.MOB_EFFECTS.getEntries().stream().filter(e -> mine(e.getKey().location()))
                    .forEach(e -> required.put(e.getValue().getDescriptionId(), "effect " + e.getKey().location()));
            ForgeRegistries.ENCHANTMENTS.getEntries().stream().filter(e -> mine(e.getKey().location()))
                    .forEach(e -> required.put(e.getValue().getDescriptionId(), "enchantment " + e.getKey().location()));
            ForgeRegistries.POTIONS.getEntries().stream().filter(e -> mine(e.getKey().location())).forEach(e -> {
                for (String kind : List.of("potion", "splash_potion", "lingering_potion", "tipped_arrow")) {
                    required.put("item.minecraft." + kind + ".effect." + e.getKey().location().getPath(), "potion " + e.getKey().location());
                }
            });
            mc.level.registryAccess().registryOrThrow(Registries.BIOME).keySet().stream().filter(ReleaseAuditQa::mine)
                    .forEach(id -> required.put("biome." + id.getNamespace() + "." + id.getPath(), "biome " + id));
            mc.level.registryAccess().registryOrThrow(Registries.DAMAGE_TYPE).entrySet().stream()
                    .filter(e -> mine(e.getKey().location()))
                    .forEach(e -> required.put("death.attack." + e.getValue().msgId(), "damage_type " + e.getKey().location()));
            for (KeyMapping key : mc.options.keyMappings) {
                if (key.getName().contains(Usless_mobs.MODID) || key.getCategory().contains(Usless_mobs.MODID)) {
                    required.put(key.getName(), "key");
                    required.put(key.getCategory(), "key category");
                }
            }
            for (CreativeModeTab tab : CreativeModeTabs.allTabs()) {
                ResourceLocation id = net.minecraft.core.registries.BuiltInRegistries.CREATIVE_MODE_TAB.getKey(tab);
                if (id != null && mine(id) && tab.getDisplayName().getContents() instanceof TranslatableContents t) {
                    required.put(t.getKey(), "creative tab " + id);
                }
            }
            int sounds = 0;
            for (var e : ForgeRegistries.SOUND_EVENTS.getEntries()) {
                ResourceLocation id = e.getKey().location();
                if (!mine(id)) continue;
                sounds++;
                WeighedSoundEvents events = mc.getSoundManager().getSoundEvent(id);
                if (events == null) {
                    LOGGER.warn("RQA_SOUND_MISSING event={} (no sounds.json entry)", id);
                } else if (events.getSubtitle() != null && events.getSubtitle().getContents() instanceof TranslatableContents t) {
                    required.put(t.getKey(), "subtitle " + id);
                }
            }
            int missing = 0;
            for (var e : required.entrySet()) {
                for (var l : lang.entrySet()) {
                    if (l.getValue().contains(e.getKey())) continue;
                    if (e.getKey().startsWith("key.categories.") && net.minecraft.locale.Language.getInstance().has(e.getKey())) continue;
                    missing++;
                    LOGGER.warn("RQA_LANG_MISSING lang={} key={} for={}", l.getKey(), e.getKey(), e.getValue());
                }
            }
            LOGGER.info("RQA_LANG required={} en_us={} de_de={} missing={} soundEvents={}", required.size(),
                    lang.get("en_us").size(), lang.get("de_de").size(), missing, sounds);

            // creative tabs exactly as the player sees them in this world
            CreativeModeTabs.tryRebuildTabContents(mc.player.connection.enabledFeatures(), true, mc.level.registryAccess());
            int repathShown = 0;
            for (CreativeModeTab tab : CreativeModeTabs.allTabs()) {
                List<String> ids = new ArrayList<>();
                List<String> repath = new ArrayList<>();
                for (ItemStack stack : tab.getDisplayItems()) {
                    ResourceLocation id = ForgeRegistries.ITEMS.getKey(stack.getItem());
                    if (id == null || !mine(id)) continue;
                    ids.add(id.getPath());
                    if (RepathContent.isRepath(id)) repath.add(id.getPath());
                }
                if (ids.isEmpty()) continue;
                repathShown += repath.size();
                LOGGER.info("RQA_TAB tab={} umrItems={} repathItems={} repath=[{}]",
                        net.minecraft.core.registries.BuiltInRegistries.CREATIVE_MODE_TAB.getKey(tab), ids.size(),
                        repath.size(), String.join(",", repath));
            }
            LOGGER.info("RQA_TABS repathVisible={} repathItemsShown={}", ModCreativeTabs.repathVisible.getAsBoolean(), repathShown);
            if (!REPATH && repathShown > 0) failures.add("creative tabs show " + repathShown + " Repath items");
        } catch (Exception exception) {
            LOGGER.error("RQA_FAILED stage=client_checks", exception);
            failures.add("client checks crashed: " + exception);
        }
    }

    private static void creativeTabCaptures(Minecraft mc, int t) {
        List<CreativeModeTab> tabs = List.of(ModCreativeTabs.ITEMS_TAB.get(), ModCreativeTabs.COMBAT_TAB.get(), ModCreativeTabs.MOBS_TAB.get());
        int i = t / 30;
        int local = t % 30;
        if (local == 0) {
            if (!(mc.screen instanceof CreativeModeInventoryScreen)) {
                mc.getSingleplayerServer().execute(() -> mc.getSingleplayerServer().getPlayerList().getPlayers().get(0).setGameMode(GameType.CREATIVE));
            }
        } else if (local == 8) {
            if (!(mc.screen instanceof CreativeModeInventoryScreen)) {
                mc.setScreen(new CreativeModeInventoryScreen(mc.player, mc.player.connection.enabledFeatures(), true));
            }
            try {
                var method = CreativeModeInventoryScreen.class.getDeclaredMethod("selectTab", CreativeModeTab.class);
                method.setAccessible(true);
                method.invoke(mc.screen, tabs.get(i));
            } catch (ReflectiveOperationException exception) {
                LOGGER.error("RQA_FAILED selectTab", exception);
            }
        } else if (local == 20) {
            captures.add("tab-" + ModCreativeTabs.Section.values()[i].name().toLowerCase());
        }
    }

    @SubscribeEvent
    public static void onRenderTick(TickEvent.RenderTickEvent event) {
        if (!enabled() || event.phase != TickEvent.Phase.END) return;
        String name = captures.poll();
        if (name == null) return;
        Minecraft mc = Minecraft.getInstance();
        String file = "umr-rqa-" + TAG + "-" + name + ".png";
        Screenshot.grab(mc.gameDirectory, file, mc.getMainRenderTarget(),
                message -> LOGGER.info("RQA_CAPTURE file=screenshots/{}", file));
    }

    // ------------------------------------------------------------------ server side

    @SubscribeEvent
    public static void onServerTick(TickEvent.ServerTickEvent event) {
        if (!enabled() || event.phase != TickEvent.Phase.END || !started) return;
        MinecraftServer server = event.getServer();
        if (script.isEmpty()) buildScript();
        if (!clientChecksDone && stepIndex > 0) return; // the creative captures run first on the client
        ServerPlayer player = player(server);
        if (player != null && fightMob.isEmpty()) {
            player.setHealth(player.getMaxHealth());
            player.getFoodData().setFoodLevel(20);
        }
        if (subject != null && player != null && !"none".equals(currentTarget)) {
            keepFightGoing(player);
        }
        if (waitTicks > 0) {
            waitTicks--;
            return;
        }
        if (stepIndex >= script.size()) return;
        try {
            waitTicks = script.get(stepIndex++).run(server);
        } catch (Exception exception) {
            LOGGER.error("RQA_FAILED step={}", stepIndex - 1, exception);
            failures.add("step " + (stepIndex - 1) + " crashed: " + exception);
            waitTicks = 1;
        }
    }

    private static ServerPlayer player(MinecraftServer server) {
        List<ServerPlayer> players = server.getPlayerList().getPlayers();
        return players.isEmpty() ? null : players.get(0);
    }

    private static void buildScript() {
        script.add(server -> {
            serverChecks(server);
            return 5;
        });
        script.add(server -> 0); // gate: waits for the client checks
        if (!REPATH) {
            for (Visit visit : VISITS) {
                script.add(server -> startVisit(server, visit));
                script.add(server -> endVisit(server, visit));
            }
        }
        script.add(server -> buildArenas(server));
        for (Fight fight : REPATH ? REPATH_FIGHTS : CORE_FIGHTS) {
            script.add(server -> startFight(server, fight));
            script.add(server -> {
                captures.add("fight-" + fight.mob());
                return 60;
            });
            script.add(server -> endFight(server, fight));
            for (int kill = 0; kill < 4; kill++) {
                script.add(server -> killForDrops(server, fight.mob(), fight.arena()));
                script.add(server -> collectDrops(server, fight.mob()));
            }
        }
        if (!REPATH) {
            for (String vanilla : VANILLA_DROP_CHECK) {
                for (int kill = 0; kill < 25; kill++) {
                    script.add(server -> killForDrops(server, vanilla, vanilla.contains("squid") || vanilla.contains("axolotl")
                            || vanilla.contains("drowned") ? "water" : "land"));
                    script.add(server -> collectDrops(server, vanilla));
                }
            }
        }
        script.add(server -> {
            LOGGER.info("RQA_NATURAL_TOTAL {}", naturalSpawns);
            LOGGER.info("RQA_LEAKS count={} {}", leaks.size(), leaks);
            LOGGER.info("RQA_FAILURES count={} {}", failures.size(), failures);
            LOGGER.info("RQA_DONE mode={} seed={}", TAG, SEED);
            if (EXIT) Minecraft.getInstance().execute(() -> Minecraft.getInstance().stop());
            return 100000;
        });
    }

    private static boolean mine(ResourceLocation id) {
        return id != null && Usless_mobs.MODID.equals(id.getNamespace());
    }

    private static void serverChecks(MinecraftServer server) {
        var repo = server.getPackRepository();
        LOGGER.info("RQA_PACKS available={} selected={} repath_enabled={}", repo.getAvailableIds().contains(RepathPack.PACK_ID),
                repo.getSelectedIds(), RepathPack.isEnabled(server));
        if (RepathPack.isEnabled(server) != REPATH) failures.add("Repath state " + RepathPack.isEnabled(server) + " != requested " + REPATH);
        ServerPlayer player = player(server);
        ServerLevel level = server.overworld();
        level.getGameRules().getRule(GameRules.RULE_DAYLIGHT).set(false, server);
        level.getGameRules().getRule(GameRules.RULE_WEATHER_CYCLE).set(false, server);
        level.setWeatherParameters(100000, 0, false, false);
        level.setDayTime(18000);

        // recipes
        List<Recipe<?>> recipes = server.getRecipeManager().getRecipes().stream().filter(r -> mine(r.getId())).toList();
        List<String> repathResults = new ArrayList<>();
        for (Recipe<?> recipe : recipes) {
            ItemStack result = recipe.getResultItem(server.registryAccess());
            ResourceLocation id = ForgeRegistries.ITEMS.getKey(result.getItem());
            if (!result.isEmpty() && RepathContent.isRepath(id)) repathResults.add(recipe.getId() + "->" + id.getPath());
            if (result.isEmpty()) LOGGER.warn("RQA_RECIPE_EMPTY_RESULT recipe={}", recipe.getId());
        }
        LOGGER.info("RQA_RECIPES umr={} repathResults={} [{}]", recipes.size(), repathResults.size(), String.join(",", repathResults));
        if (!REPATH && !repathResults.isEmpty()) failures.add("recipes craft Repath items: " + repathResults);
        // core recipes whose ingredients only exist as Repath items
        for (Recipe<?> recipe : recipes) {
            for (var ingredient : recipe.getIngredients()) {
                ItemStack[] options = ingredient.getItems();
                if (options.length > 0 && java.util.Arrays.stream(options).allMatch(s -> RepathContent.isRepath(ForgeRegistries.ITEMS.getKey(s.getItem())))) {
                    LOGGER.warn("RQA_RECIPE_NEEDS_REPATH recipe={} ingredient={}", recipe.getId(), options[0].getItem());
                    if (!REPATH) failures.add("recipe " + recipe.getId() + " needs Repath item " + options[0].getItem());
                }
            }
        }

        // advancements
        List<String> advancements = server.getAdvancements().getAllAdvancements().stream().map(a -> a.getId())
                .filter(ReleaseAuditQa::mine).map(ResourceLocation::getPath).sorted().toList();
        LOGGER.info("RQA_ADVANCEMENTS count={} [{}]", advancements.size(), String.join(",", advancements));

        // loot tables
        var lootData = server.getLootData();
        List<String> lootTables = lootData.getKeys(LootDataType.TABLE).stream().filter(ReleaseAuditQa::mine)
                .map(ResourceLocation::getPath).sorted().toList();
        LOGGER.info("RQA_LOOT_TABLES count={} [{}]", lootTables.size(), String.join(",", lootTables));

        // spawn configuration per mob type, after the biome modifiers
        var biomes = server.registryAccess().registryOrThrow(Registries.BIOME);
        for (var entry : ForgeRegistries.ENTITY_TYPES.getEntries()) {
            ResourceLocation id = entry.getKey().location();
            EntityType<?> type = entry.getValue();
            if (!mine(id) || type.getCategory() == MobCategory.MISC) continue;
            List<String> where = new ArrayList<>();
            for (var biome : biomes.entrySet()) {
                MobSpawnSettings settings = biome.getValue().getMobSettings();
                for (MobCategory category : MobCategory.values()) {
                    if (settings.getMobs(category).unwrap().stream().anyMatch(d -> d.type == type)) {
                        where.add(biome.getKey().location().getPath() + "/" + category.getName());
                    }
                }
            }
            LOGGER.info("RQA_SPAWN_CONFIG mob={} category={} placement={} biomes={} [{}]", id.getPath(), type.getCategory(),
                    SpawnPlacements.getPlacementType(type), where.size(), String.join(",", where));
        }
        if (player != null) {
            player.setGameMode(GameType.CREATIVE);
            player.getAbilities().flying = true;
            player.onUpdateAbilities();
        }
    }

    // ---- natural spawns

    @SubscribeEvent
    public static void onFinalizeSpawn(MobSpawnEvent.FinalizeSpawn event) {
        if (!enabled() || event.getLevel().isClientSide()) return;
        MobSpawnType reason = event.getSpawnType();
        if (reason != MobSpawnType.NATURAL && reason != MobSpawnType.CHUNK_GENERATION) return;
        ResourceLocation id = ForgeRegistries.ENTITY_TYPES.getKey(event.getEntity().getType());
        if (mine(id)) {
            naturalSpawns.merge(id.getPath(), 1, Integer::sum);
            LOGGER.info("RQA_NATURAL_SPAWN mob={} reason={} at={} biome={}", id.getPath(), reason,
                    BlockPos.containing(event.getX(), event.getY(), event.getZ()),
                    event.getLevel().getBiome(BlockPos.containing(event.getX(), event.getY(), event.getZ())).unwrapKey()
                            .map(k -> k.location().getPath()).orElse("?"));
        }
    }

    @SubscribeEvent
    public static void onJoin(EntityJoinLevelEvent event) {
        if (!enabled() || event.getLevel().isClientSide()) return;
        Entity entity = event.getEntity();
        if (fightMob.isEmpty() && subject == null && !scripted.contains(entity.getUUID())
                && entity.getType() == com.Momik.usless_mobs.registry.ModEntities.CORAL_DROWNED.get()) {
            naturalSpawns.merge("coral_drowned(conversion)", 1, Integer::sum);
        }
        if (subject != null && entity instanceof Projectile projectile && projectile.getOwner() == subject) {
            ResourceLocation id = ForgeRegistries.ENTITY_TYPES.getKey(entity.getType());
            projectileTypes.add(id == null ? "?" : id.toString());
        }
    }

    private static int startVisit(MinecraftServer server, Visit visit) {
        ServerLevel level = server.getLevel(visit.dimension());
        ServerPlayer player = player(server);
        if (level == null || player == null) return 1;
        BlockPos origin = visit.dimension() == Level.END ? new BlockPos(1200, 64, 0) : player.blockPosition();
        long began = System.currentTimeMillis();
        Pair<BlockPos, Holder<Biome>> found = level.findClosestBiome3d(h -> h.is(visit.biome()), origin, 6400,
                32, visit.cave() ? 8 : 64);
        if (found == null) {
            LOGGER.warn("RQA_VISIT_NOT_FOUND biome={}", visit.biome());
            failures.add("biome not found: " + visit.biome());
            return 1;
        }
        BlockPos pos = found.getFirst();
        level.getChunk(pos.getX() >> 4, pos.getZ() >> 4);
        if (!visit.cave()) {
            int y = level.getHeight(Heightmap.Types.MOTION_BLOCKING, pos.getX(), pos.getZ());
            pos = new BlockPos(pos.getX(), Math.max(y, level.getSeaLevel()) + 6, pos.getZ());
        }
        player.setGameMode(GameType.CREATIVE);
        player.teleportTo(level, pos.getX() + 0.5, pos.getY(), pos.getZ() + 0.5, 0F, 30F);
        player.getAbilities().flying = true;
        player.onUpdateAbilities();
        player.addEffect(new MobEffectInstance(MobEffects.NIGHT_VISION, 20 * 120, 0, false, false));
        naturalSpawns.put("_visit_" + visit.name(), 0);
        LOGGER.info("RQA_VISIT_START biome={} at={} dim={} locateMs={}", visit.biome(), pos, visit.dimension().location(),
                System.currentTimeMillis() - began);
        return visit.ticks();
    }

    private static int endVisit(MinecraftServer server, Visit visit) {
        ServerPlayer player = player(server);
        if (player == null) return 1;
        captures.add("biome-" + visit.name());
        Map<String, Integer> nearby = new TreeMap<>();
        for (Entity entity : player.serverLevel().getEntities((Entity) null, player.getBoundingBox().inflate(128),
                e -> mine(ForgeRegistries.ENTITY_TYPES.getKey(e.getType())))) {
            nearby.merge(ForgeRegistries.ENTITY_TYPES.getKey(entity.getType()).getPath(), 1, Integer::sum);
        }
        LOGGER.info("RQA_VISIT_END biome={} umrMobsWithin128={}", visit.biome(), nearby);
        return 10;
    }

    // ---- fights

    private static String currentTarget = "none";

    private static int buildArenas(MinecraftServer server) {
        ServerLevel level = server.overworld();
        ServerPlayer player = player(server);
        BlockPos spawn = level.getSharedSpawnPos();
        landArena = new BlockPos(spawn.getX(), 230, spawn.getZ());
        waterArena = landArena.offset(60, 0, 0);
        level.getChunk(landArena);
        level.getChunk(waterArena);
        for (int x = -12; x <= 12; x++) {
            for (int z = -12; z <= 12; z++) {
                level.setBlockAndUpdate(landArena.offset(x, -1, z), Blocks.SMOOTH_STONE.defaultBlockState());
                for (int y = 0; y < 6; y++) level.setBlockAndUpdate(landArena.offset(x, y, z), Blocks.AIR.defaultBlockState());
                if (Math.abs(x) == 12 || Math.abs(z) == 12) {
                    for (int y = 0; y < 4; y++) level.setBlockAndUpdate(landArena.offset(x, y, z), Blocks.GLASS.defaultBlockState());
                }
            }
        }
        for (int x = -13; x <= 13; x++) {
            for (int z = -13; z <= 13; z++) {
                level.setBlockAndUpdate(waterArena.offset(x, -1, z), Blocks.SAND.defaultBlockState());
                boolean wall = Math.abs(x) == 13 || Math.abs(z) == 13;
                for (int y = 0; y < 12; y++) {
                    level.setBlockAndUpdate(waterArena.offset(x, y, z), wall ? Blocks.GLASS.defaultBlockState()
                            : y < 11 ? Blocks.WATER.defaultBlockState() : Blocks.AIR.defaultBlockState());
                }
            }
        }
        if (player != null) {
            player.teleportTo(level, landArena.getX() + 0.5, landArena.getY(), landArena.getZ() + 0.5, 0F, 0F);
        }
        LOGGER.info("RQA_ARENAS land={} water={}", landArena, waterArena);
        return 40;
    }

    private static EntityType<?> typeOf(String id) {
        ResourceLocation key = id.contains(":") ? ResourceLocation.tryParse(id) : ResourceLocation.tryBuild(Usless_mobs.MODID, id);
        if (key == null || !ForgeRegistries.ENTITY_TYPES.containsKey(key)) throw new IllegalStateException("unknown entity " + id);
        return ForgeRegistries.ENTITY_TYPES.getValue(key);
    }

    private static int startFight(MinecraftServer server, Fight fight) {
        ServerLevel level = server.overworld();
        ServerPlayer player = player(server);
        boolean water = "water".equals(fight.arena());
        BlockPos center = water ? waterArena.above(4) : landArena;
        clearArena(level);
        player.setGameMode(GameType.SURVIVAL);
        player.getAbilities().flying = false;
        player.getAbilities().mayfly = false;
        player.onUpdateAbilities();
        player.removeAllEffects();
        player.addEffect(new MobEffectInstance(MobEffects.DAMAGE_RESISTANCE, 20 * 60, 4, false, false));
        player.addEffect(new MobEffectInstance(MobEffects.WATER_BREATHING, 20 * 60, 0, false, false));
        player.addEffect(new MobEffectInstance(MobEffects.NIGHT_VISION, 20 * 60, 0, false, false));
        player.setHealth(player.getMaxHealth());
        Vec3 playerPos = Vec3.atBottomCenterOf(center).add(0, 0, -4);
        Vec3 subjectPos = playerPos.add(0, 0, fight.distance());
        player.teleportTo(level, playerPos.x, playerPos.y, playerPos.z, 0F, water ? 10F : 15F);
        Entity created = typeOf(fight.mob()).create(level);
        if (!(created instanceof Mob mob)) {
            failures.add(fight.mob() + " could not be created");
            LOGGER.error("RQA_FIGHT_FAILED mob={} created={}", fight.mob(), created);
            return 1;
        }
        mob.moveTo(subjectPos.x, subjectPos.y, subjectPos.z, 180F, 0F);
        mob.finalizeSpawn(level, level.getCurrentDifficultyAt(mob.blockPosition()), MobSpawnType.SPAWN_EGG, null, null);
        mob.setPersistenceRequired();
        scripted.add(mob.getUUID());
        level.addFreshEntity(mob);
        subject = mob;
        fightMob = fight.mob();
        currentTarget = fight.target();
        attackSources.clear();
        projectileTypes.clear();
        effectsOnTarget.clear();
        damageToTarget = 0F;
        dummy = null;
        if (!"player".equals(fight.target()) && !"none".equals(fight.target())) {
            Entity victim = typeOf(fight.target()).create(level);
            if (victim instanceof Mob v) {
                v.moveTo(subjectPos.x, subjectPos.y, subjectPos.z - 4.0, 0F, 0F);
                v.setNoAi(true);
                v.setPersistenceRequired();
                v.setItemSlot(net.minecraft.world.entity.EquipmentSlot.HEAD, new ItemStack(net.minecraft.world.item.Items.LEATHER_HELMET));
                scripted.add(v.getUUID());
                level.addFreshEntity(v);
                dummy = v;
            }
        }
        if (fight.provoke()) {
            // neutral and defensive mobs act when hurt (squid ink, glow flash) or when the owner marks a target
            if (dummy != null) {
                mob.getPersistentData().putUUID("UmrOcelotOwner", player.getUUID());
                dummy.hurt(player.damageSources().playerAttack(player), 1.0F);
            } else {
                mob.hurt(player.damageSources().playerAttack(player), 1.0F);
            }
        }
        LOGGER.info("RQA_FIGHT_START mob={} target={} arena={}", fight.mob(), fight.target(), fight.arena());
        return Math.max(20, fight.ticks() - 60);
    }

    private static void keepFightGoing(ServerPlayer player) {
        if (subject == null || !subject.isAlive()) return;
        LivingEntity target = "player".equals(currentTarget) ? player : dummy;
        if (target == null || !target.isAlive()) return;
        if (subject.getTarget() != target) {
            subject.setTarget(target);
            subject.getBrain().setMemory(net.minecraft.world.entity.ai.memory.MemoryModuleType.ATTACK_TARGET, target);
            if (target instanceof ServerPlayer) subject.setLastHurtByPlayer(player);
            subject.setLastHurtByMob(target);
        }
        player.setHealth(player.getMaxHealth());
        if (dummy != null) dummy.setHealth(dummy.getMaxHealth());
        // keep the camera on the fight
        Vec3 look = subject.getEyePosition().subtract(player.getEyePosition());
        float yaw = (float) Math.toDegrees(Math.atan2(-look.x, look.z));
        float pitch = (float) Math.toDegrees(-Math.atan2(look.y, Math.hypot(look.x, look.z)));
        player.setYRot(yaw);
        player.setYHeadRot(yaw);
        player.setXRot(pitch);
        player.connection.teleport(player.getX(), player.getY(), player.getZ(), yaw, pitch);
    }

    @SubscribeEvent
    public static void onAttack(LivingAttackEvent event) {
        if (!enabled() || subject == null || event.getEntity().level().isClientSide()) return;
        Entity source = event.getSource().getEntity();
        Entity direct = event.getSource().getDirectEntity();
        boolean fromSubject = source == subject || direct == subject
                || direct instanceof Projectile p && p.getOwner() == subject;
        if (!fromSubject || event.getEntity() == subject) return;
        attackSources.merge(event.getSource().getMsgId() + (direct != null && direct != subject
                ? "<" + ForgeRegistries.ENTITY_TYPES.getKey(direct.getType()).getPath() : ""), 1, Integer::sum);
        damageToTarget += event.getAmount();
    }

    @SubscribeEvent
    public static void onEffect(MobEffectEvent.Added event) {
        if (!enabled() || subject == null || event.getEntity().level().isClientSide()) return;
        if (event.getEntity() == subject) return;
        if (event.getEffectSource() == subject || event.getEntity() == dummy
                || event.getEntity() instanceof ServerPlayer && event.getEffectInstance().getEffect() != MobEffects.DAMAGE_RESISTANCE
                && event.getEffectInstance().getEffect() != MobEffects.WATER_BREATHING
                && event.getEffectInstance().getEffect() != MobEffects.NIGHT_VISION) {
            ResourceLocation id = ForgeRegistries.MOB_EFFECTS.getKey(event.getEffectInstance().getEffect());
            effectsOnTarget.add(String.valueOf(id));
        }
    }

    private static int endFight(MinecraftServer server, Fight fight) {
        boolean alive = subject != null && subject.isAlive();
        LOGGER.info("RQA_FIGHT mob={} target={} subjectAlive={} aggressive={} distance={} attacks={} damage={} sources={} projectiles={} effectsOnTarget={}",
                fight.mob(), fight.target(), alive, subject != null && subject.isAggressive(), subject == null ? -1 : String.format("%.1f", Math.sqrt(subject.distanceToSqr(player(server)))), attackSources.values().stream().mapToInt(Integer::intValue).sum(),
                damageToTarget, attackSources, projectileTypes.stream().collect(Collectors.groupingBy(s -> s, TreeMap::new, Collectors.counting())),
                effectsOnTarget);
        if (!"none".equals(fight.target()) && attackSources.isEmpty() && projectileTypes.isEmpty()) {
            failures.add(fight.mob() + " never attacked " + fight.target());
        }
        clearArena(server.overworld());
        subject = null;
        dummy = null;
        fightMob = "";
        currentTarget = "none";
        return 5;
    }

    private static void clearArena(ServerLevel level) {
        for (BlockPos arena : List.of(landArena, waterArena)) {
            AABB box = new AABB(arena).inflate(20, 14, 20);
            for (Entity entity : level.getEntities((Entity) null, box, e -> !(e instanceof ServerPlayer))) {
                entity.discard();
            }
        }
    }

    private static int killForDrops(MinecraftServer server, String id, String arena) {
        ServerLevel level = server.overworld();
        ServerPlayer player = player(server);
        clearArena(level);
        BlockPos at = "water".equals(arena) ? waterArena.above(3) : landArena.offset(0, 0, 3);
        Entity created = typeOf(id).create(level);
        if (!(created instanceof LivingEntity living)) return 1;
        created.moveTo(at.getX() + 0.5, at.getY(), at.getZ() + 0.5, 0F, 0F);
        if (created instanceof Mob mob) {
            mob.finalizeSpawn(level, level.getCurrentDifficultyAt(at), MobSpawnType.SPAWN_EGG, null, null);
        }
        scripted.add(created.getUUID());
        level.addFreshEntity(created);
        // a player kill, so player-only drops roll too
        living.setLastHurtByPlayer(player);
        living.hurt(player.damageSources().playerAttack(player), 100000F);
        if (living.isAlive()) living.kill();
        return 3;
    }

    private static int collectDrops(MinecraftServer server, String id) {
        ServerLevel level = server.overworld();
        List<String> drops = new ArrayList<>();
        for (BlockPos arena : List.of(landArena, waterArena)) {
            for (ItemEntity item : level.getEntitiesOfClass(ItemEntity.class, new AABB(arena).inflate(20, 14, 20))) {
                ResourceLocation key = ForgeRegistries.ITEMS.getKey(item.getItem().getItem());
                drops.add(key.toString() + "x" + item.getItem().getCount());
                if (!REPATH && RepathContent.isRepath(key)) {
                    leaks.add(id + "->" + key.getPath());
                    LOGGER.warn("RQA_LEAK mob={} item={}", id, key);
                }
                item.discard();
            }
        }
        LOGGER.info("RQA_DROPS mob={} items={}", id, drops);
        return 1;
    }
}
