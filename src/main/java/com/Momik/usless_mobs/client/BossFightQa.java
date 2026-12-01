package com.Momik.usless_mobs.client;

import com.Momik.usless_mobs.Usless_mobs;
import com.mojang.logging.LogUtils;
import net.minecraft.client.Minecraft;
import net.minecraft.client.Screenshot;
import net.minecraft.core.BlockPos;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.Difficulty;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.MobSpawnType;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.entity.vehicle.Boat;
import net.minecraft.world.level.GameRules;
import net.minecraft.world.level.GameType;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.Vec3;
import net.minecraftforge.api.distmarker.Dist;
import net.minecraftforge.event.TickEvent;
import net.minecraftforge.event.entity.living.LivingDamageEvent;
import net.minecraftforge.event.entity.living.LivingKnockBackEvent;
import net.minecraftforge.event.entity.living.MobEffectEvent;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.common.Mod;
import net.minecraftforge.fml.loading.FMLEnvironment;
import net.minecraftforge.registries.ForgeRegistries;
import org.slf4j.Logger;

import java.lang.reflect.Field;
import java.lang.reflect.Modifier;
import java.util.ArrayList;
import java.util.Collection;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.regex.Pattern;

/**
 * Development-only boss fight QA (-PumrQaBoss=witch_boss|giant_squid|giant_glow_squid): the boss keeps its
 * full AI against the real QA player (survival, takes real hits) for a scripted fight. The player is moved
 * between positions to provoke the boss's movement and position-bound attacks (breach needs prey at the
 * surface, vortex needs prey in the water); the boss loses a fixed share of its health on a timer so the fight
 * walks through every phase. Every boss state change (read by reflection from its own fields), every hit,
 * knockback and effect on the player, and fast player movement (pulls, throws) are logged as BOSSQA lines;
 * screenshots are taken on a timer. Squids first start stranded on the beach (flop back to the water).
 */
@Mod.EventBusSubscriber(modid = Usless_mobs.MODID, value = Dist.CLIENT, bus = Mod.EventBusSubscriber.Bus.FORGE)
public final class BossFightQa {
    private static final Logger LOGGER = LogUtils.getLogger();
    private static final String BOSS = System.getProperty("umr.qa.boss", "");
    private static final boolean EXIT = Boolean.parseBoolean(System.getProperty("umr.qa.exit", "false"));
    private static final int MAX_FIGHT = Integer.parseInt(System.getProperty("umr.qa.bossTicks", "3600"));
    private static final int SHOT_EVERY = 50;
    private static final int DAMAGE_EVERY = 60;
    private static final float DAMAGE_SHARE = 0.04F;
    private static final int STRANDED_TICKS = 240;
    /** Int fields that mark an action (logged when they become active / end); counters and cooldowns are skipped. */
    private static final Pattern ACTIVE_INT = Pattern.compile("(?i).*(telegraph|ticks)$");
    private static final Pattern SKIP = Pattern.compile("(?i).*(cooldown|retarget|repath|drink|sound|search|grace|qa|stuck|swap|mimic|hunt|flip|global|throw|dodge|blink|corner|nolevitate).*");

    private static int ticks;
    private static volatile int serverTicks;
    private static volatile int serverStart = -1;
    private static boolean hovering;
    private static int fightStart = -1;
    private static boolean squid;
    private static Mob boss;
    private static Vec3 centre;
    private static double surfaceY;
    private static Boat boat;
    private static int segment = -1;
    private static boolean done;
    private static Vec3 lastBossPos;
    private static final Map<String, Object> lastState = new HashMap<>();

    private BossFightQa() {
    }

    private static boolean enabled() {
        return !FMLEnvironment.production && !BOSS.isEmpty();
    }

    // ------------------------------------------------------------------ client: schedule, camera, captures
    @SubscribeEvent
    public static void onClientTick(TickEvent.ClientTickEvent event) {
        if (!enabled() || event.phase != TickEvent.Phase.END || done) return;
        Minecraft mc = Minecraft.getInstance();
        MinecraftServer server = mc.getSingleplayerServer();
        if (mc.player == null || server == null) return;
        ticks++;
        if (ticks == 1) {
            mc.options.pauseOnLostFocus = false;
            mc.options.particles().set(net.minecraft.client.ParticleStatus.ALL);
        }
        if (ticks == 40) server.execute(() -> setup(server));
        if (boss == null) return;
        Entity clientBoss = mc.level == null ? null : mc.level.getEntity(boss.getId());
        if (clientBoss != null && mc.player.getVehicle() == null) {
            // keep the camera (the player) on the boss
            Vec3 look = clientBoss.position().add(0, clientBoss.getBbHeight() * 0.5D, 0).subtract(mc.player.getEyePosition());
            float yaw = (float) Math.toDegrees(Math.atan2(-look.x, look.z));
            float pitch = (float) Math.toDegrees(-Math.atan2(look.y, Math.hypot(look.x, look.z)));
            mc.player.setYRot(yaw);
            mc.player.setYHeadRot(yaw);
            mc.player.setXRot(pitch);
        }
        double speed = mc.player.getDeltaMovement().length();
        if (speed > 0.6D) LOGGER.info("BOSSQA_PLAYER_FAST t={} speed={} vel={}", fightTick(), fmt(speed), mc.player.getDeltaMovement());
        if (ticks % SHOT_EVERY == 0) shot(mc, "t" + String.format("%05d", Math.max(0, fightTick())));
    }

    /** Fight time in server ticks (the client tick counter stalls while the arena is built). */
    private static int fightTick() {
        return serverStart < 0 ? -1 : serverTicks - serverStart;
    }

    private static void shot(Minecraft mc, String name) {
        String file = "umr-bossqa-" + BOSS + "-" + name + ".png";
        Screenshot.grab(mc.gameDirectory, file, mc.getMainRenderTarget(), message -> { });
        LOGGER.info("BOSSQA_SHOT file={}", file);
    }

    // ------------------------------------------------------------------ server: arena, fight script, state log
    private static void setup(MinecraftServer server) {
        try {
            ServerPlayer player = server.getPlayerList().getPlayers().get(0);
            ServerLevel level = player.serverLevel();
            server.setDifficulty(Difficulty.NORMAL, true);
            level.getGameRules().getRule(GameRules.RULE_DAYLIGHT).set(false, server);
            level.getGameRules().getRule(GameRules.RULE_DOMOBSPAWNING).set(false, server);
            level.getGameRules().getRule(GameRules.RULE_WEATHER_CYCLE).set(false, server);
            level.setDayTime(6000);
            level.setWeatherParameters(6000, 0, false, false);
            ResourceLocation id = ResourceLocation.tryBuild(Usless_mobs.MODID, BOSS);
            if (id == null || !ForgeRegistries.ENTITY_TYPES.containsKey(id)) throw new IllegalStateException("unknown boss " + BOSS);
            EntityType<?> type = ForgeRegistries.ENTITY_TYPES.getValue(id);
            squid = BOSS.contains("squid");
            BlockPos base = BlockPos.containing(player.getX(), 150, player.getZ());
            if (squid) buildPool(level, base); else buildArena(level, base);
            centre = Vec3.atBottomCenterOf(base);
            player.setGameMode(GameType.SURVIVAL);
            player.getAbilities().mayfly = false;
            player.getAbilities().flying = false;
            player.getAbilities().invulnerable = false;
            player.onUpdateAbilities();
            player.addEffect(new MobEffectInstance(MobEffects.NIGHT_VISION, -1, 0, false, false));
            if (squid) {
                player.addEffect(new MobEffectInstance(MobEffects.WATER_BREATHING, -1, 0, false, false));
                player.addEffect(new MobEffectInstance(MobEffects.CONDUIT_POWER, -1, 0, false, false));
            }
            BlockPos spawn = squid ? BlockPos.containing(centre.x + 41, surfaceY, centre.z) : BlockPos.containing(centre.x, centre.y, centre.z + 10);
            Entity entity = type.spawn(level, spawn, MobSpawnType.COMMAND);
            if (!(entity instanceof Mob mob)) throw new IllegalStateException(BOSS + " is not a mob");
            boss = mob;
            boss.setPersistenceRequired();
            lastBossPos = boss.position();
            if (squid) {
                // stranded test: the squid lies on the beach, the player waits in the water beside it
                placePlayer(server, new Vec3(centre.x + 27, surfaceY - 0.4D, centre.z - 4), true, false);
            } else {
                placePlayer(server, new Vec3(centre.x, centre.y, centre.z - 8), false, false);
            }
            fightStart = ticks;
            serverStart = serverTicks;
            LOGGER.info("BOSSQA_SETUP boss={} at={} hp={} squid={}", BOSS, spawn, boss.getMaxHealth(), squid);
        } catch (RuntimeException exception) {
            LOGGER.error("BOSSQA_FAILED stage=setup", exception);
            if (EXIT) Minecraft.getInstance().stop();
        }
    }

    private static void buildArena(ServerLevel level, BlockPos base) {
        int r = 20;
        BlockState floor = Blocks.SMOOTH_STONE.defaultBlockState();
        for (int x = -r; x <= r; x++) {
            for (int z = -r; z <= r; z++) {
                level.setBlock(base.offset(x, -1, z), floor, 2);
                boolean wall = Math.abs(x) == r || Math.abs(z) == r;
                boolean pillar = (Math.abs(x) == 9 && Math.abs(z) == 9) || (Math.abs(x) <= 1 && z == 5 && x != 0);
                for (int y = 0; y < 14; y++) {
                    BlockState state = wall && y < 5 ? Blocks.GLASS.defaultBlockState()
                            : pillar && y < 4 ? Blocks.STONE_BRICKS.defaultBlockState() : Blocks.AIR.defaultBlockState();
                    level.setBlock(base.offset(x, y, z), state, 2);
                }
            }
        }
    }

    private static void buildPool(ServerLevel level, BlockPos base) {
        int r = 30;
        int beach = 16;
        int depth = 16;
        surfaceY = base.getY() + depth - 1;
        for (int x = -r - beach; x <= r + beach; x++) {
            for (int z = -r - beach; z <= r + beach; z++) {
                boolean pool = Math.abs(x) < r && Math.abs(z) < r;
                boolean rim = Math.abs(x) == r + beach || Math.abs(z) == r + beach;
                level.setBlock(base.offset(x, -1, z), Blocks.SANDSTONE.defaultBlockState(), 2);
                for (int y = 0; y < depth + 8; y++) {
                    BlockState state;
                    if (pool) state = y < depth ? Blocks.WATER.defaultBlockState() : Blocks.AIR.defaultBlockState();
                    else if (y < depth - 1) state = Blocks.SANDSTONE.defaultBlockState();
                    else if (rim && y < depth + 2) state = Blocks.GLASS.defaultBlockState();
                    else state = Blocks.AIR.defaultBlockState();
                    level.setBlock(base.offset(x, y, z), state, 2);
                }
            }
        }
    }

    /** Move the player; {@code hover} pins it in place (no gravity), {@code inBoat} seats it in a boat. */
    private static void placePlayer(MinecraftServer server, Vec3 at, boolean hover, boolean inBoat) {
        ServerPlayer player = server.getPlayerList().getPlayers().get(0);
        ServerLevel level = player.serverLevel();
        if (player.getVehicle() != null) player.stopRiding();
        if (boat != null) {
            boat.discard();
            boat = null;
        }
        player.setNoGravity(hover);
        hovering = hover;
        player.connection.teleport(at.x, at.y, at.z, player.getYRot(), player.getXRot());
        player.setDeltaMovement(Vec3.ZERO);
        if (inBoat) {
            boat = new Boat(level, at.x, surfaceY + 0.9D, at.z);
            level.addFreshEntity(boat);
            player.startRiding(boat, true);
        }
        LOGGER.info("BOSSQA_PLACE t={} at={} hover={} boat={}", fightTick(), at, hover, inBoat);
    }

    @SubscribeEvent
    public static void onServerTick(TickEvent.ServerTickEvent event) {
        if (!enabled() || event.phase != TickEvent.Phase.END || boss == null || done) return;
        MinecraftServer server = event.getServer();
        ServerPlayer player = server.getPlayerList().getPlayers().isEmpty() ? null : server.getPlayerList().getPlayers().get(0);
        if (player == null) return;
        serverTicks++;
        int t = fightTick();
        if (hovering && player.isNoGravity() && !player.isInWater()) player.setNoGravity(false); // thrown out: fall back
        if (player.getHealth() < player.getMaxHealth()) player.setHealth(player.getMaxHealth());
        player.getFoodData().setFoodLevel(20);
        logState(t);
        if (!boss.isAlive()) {
            if (finishAt < 0) LOGGER.info("BOSSQA_DEAD t={}", t);
            finish(server, t + 60);
            return;
        }
        if (t % 20 == 0) {
            LOGGER.info("BOSSQA_STATUS t={} hp={}/{} phase={} boss={} player={} dist={} inWater={} onGround={}", t,
                    fmt(boss.getHealth()), fmt(boss.getMaxHealth()), phase(), fmtVec(boss.position()), fmtVec(player.position()),
                    fmt(boss.distanceTo(player)), boss.isInWater(), boss.onGround());
        }
        if (squid && t % 200 == 0) logPool(player);
        int fight = squid ? t - STRANDED_TICKS : t;
        if (squid && t == STRANDED_TICKS) {
            LOGGER.info("BOSSQA_STRANDED_RESULT inWater={} pos={}", boss.isInWater(), fmtVec(boss.position()));
            if (!boss.isInWater()) boss.moveTo(centre.x + 10, surfaceY - 8, centre.z, 0F, 0F);
        }
        if (fight >= 0) {
            int seg = fight / 400;
            if (seg != segment) {
                segment = seg;
                scriptSegment(server, seg);
            }
            if (fight > 0 && fight % DAMAGE_EVERY == 0) {
                float before = boss.getHealth();
                boss.invulnerableTime = 0;
                boss.hurt(boss.damageSources().playerAttack(player), boss.getMaxHealth() * DAMAGE_SHARE);
                LOGGER.info("BOSSQA_HIT_BOSS t={} hp {} -> {}", t, fmt(before), fmt(boss.getHealth()));
            }
            if (fight >= MAX_FIGHT) {
                LOGGER.info("BOSSQA_TIMEOUT t={} hp={}", t, fmt(boss.getHealth()));
                boss.kill();
            }
        }
    }

    private static int finishAt = -1;

    private static void finish(MinecraftServer server, int at) {
        if (finishAt < 0) finishAt = at;
        if (fightTick() >= finishAt) {
            done = true;
            LOGGER.info("BOSSQA_DONE boss={}", BOSS);
            if (EXIT) Minecraft.getInstance().execute(() -> Minecraft.getInstance().stop());
        }
    }

    private static void scriptSegment(MinecraftServer server, int seg) {
        if (squid) {
            double s = surfaceY;
            Vec3[] spots = {
                    new Vec3(centre.x, s - 7, centre.z),            // deep: orbit, grab, dash, slam
                    new Vec3(centre.x - 8, s - 0.6D, centre.z + 6),  // swimming at the surface: breach, vortex
                    new Vec3(centre.x + 6, s, centre.z - 8),         // in a boat: breach
                    new Vec3(centre.x + 12, s - 10, centre.z + 12),  // deep near a wall: stuck checks
            };
            int i = seg % spots.length;
            placePlayer(server, spots[i], i != 2, i == 2);
        } else {
            Vec3[] spots = {
                    new Vec3(centre.x, centre.y, centre.z - 8),
                    new Vec3(centre.x + 15, centre.y, centre.z + 15),  // corner: she must not get cornered
                    new Vec3(centre.x - 4, centre.y, centre.z + 3),    // close: she should retreat / strafe
                    new Vec3(centre.x - 16, centre.y, centre.z - 2),
            };
            placePlayer(server, spots[seg % spots.length], false, false);
        }
    }

    /** Squids: which attacks are in the pool right now and which of them pass inRange (reflection, QA only). */
    @SuppressWarnings({"unchecked", "rawtypes"})
    private static void logPool(LivingEntity target) {
        try {
            Class<?> base = Class.forName("com.Momik.usless_mobs.entity.GiantSquidEntity");
            Class<? extends Enum> attack = (Class<? extends Enum>) Class.forName("com.Momik.usless_mobs.entity.GiantSquidEntity$Attack");
            Class<?> phaseType = Class.forName("com.Momik.usless_mobs.entity.GiantSquidEntity$Phase");
            java.lang.reflect.Method fill = base.getDeclaredMethod("fillAttackPool", phaseType, Map.class);
            java.lang.reflect.Method range = base.getDeclaredMethod("inRange", attack, LivingEntity.class);
            fill.setAccessible(true);
            range.setAccessible(true);
            Map pool = new java.util.EnumMap(attack);
            fill.invoke(boss, phase(), pool);
            List<String> parts = new ArrayList<>();
            for (Object key : pool.keySet()) parts.add(key + ":" + pool.get(key) + (Boolean.TRUE.equals(range.invoke(boss, key, target)) ? "+" : "-"));
            LOGGER.info("BOSSQA_POOL t={} phase={} {}", fightTick(), phase(), String.join(" ", parts));
        } catch (ReflectiveOperationException | RuntimeException e) {
            LOGGER.info("BOSSQA_POOL failed {}", e.toString());
        }
    }

    private static Object phase() {
        try {
            return boss.getClass().getMethod("phase").invoke(boss);
        } catch (ReflectiveOperationException e) {
            return "?";
        }
    }

    /** Log every change of the boss's own enum/boolean/entity fields and every action int becoming active. */
    private static void logState(int t) {
        Vec3 pos = boss.position();
        if (lastBossPos != null && pos.distanceTo(lastBossPos) > 3.0D) {
            LOGGER.info("BOSSQA_JUMP t={} from={} to={} d={}", t, fmtVec(lastBossPos), fmtVec(pos), fmt(pos.distanceTo(lastBossPos)));
        }
        lastBossPos = pos;
        List<String> changes = new ArrayList<>();
        for (Class<?> c = boss.getClass(); c != null && c.getName().startsWith("com.Momik"); c = c.getSuperclass()) {
            for (Field f : c.getDeclaredFields()) {
                if (Modifier.isStatic(f.getModifiers())) continue;
                String name = c.getSimpleName() + "." + f.getName();
                Object value;
                try {
                    f.setAccessible(true);
                    value = f.get(boss);
                } catch (ReflectiveOperationException | RuntimeException e) {
                    continue;
                }
                Object key;
                Class<?> type = f.getType();
                if (type.isEnum() || type == boolean.class) key = value;
                else if (type == int.class && ACTIVE_INT.matcher(f.getName()).matches() && !SKIP.matcher(f.getName()).matches()) key = ((Integer) value) > 0;
                else if (Entity.class.isAssignableFrom(type)) key = value == null ? "none" : ((Entity) value).getType().toShortString();
                else if (Collection.class.isAssignableFrom(type)) key = value == null ? 0 : Math.min(1, ((Collection<?>) value).size());
                else if (Map.class.isAssignableFrom(type) && !f.getName().equals("threat") && !f.getName().equals("cooldowns")) key = value == null ? 0 : Math.min(1, ((Map<?, ?>) value).size());
                else continue;
                Object old = lastState.put(name, key);
                if (old != null && !old.equals(key)) {
                    changes.add(f.getName() + "=" + (type == int.class ? (key.equals(true) ? "ON(" + value + ")" : "off") : key));
                }
            }
        }
        if (!changes.isEmpty()) LOGGER.info("BOSSQA_STATE t={} phase={} {}", t, phase(), String.join(" ", changes));
    }

    // ------------------------------------------------------------------ player-side evidence
    @SubscribeEvent
    public static void onDamage(LivingDamageEvent event) {
        if (!enabled() || boss == null || !(event.getEntity() instanceof Player player) || player.level().isClientSide) return;
        float amount = event.getAmount();
        Entity src = event.getSource().getEntity();
        Entity direct = event.getSource().getDirectEntity();
        boolean lethal = amount >= player.getHealth();
        LOGGER.info("BOSSQA_PLAYER_DAMAGE t={} amount={} type={} by={} direct={}{}", fightTick(), fmt(amount),
                event.getSource().getMsgId(), src == null ? "-" : src.getType().toShortString(),
                direct == null ? "-" : direct.getType().toShortString(), lethal ? " LETHAL" : "");
        if (lethal) event.setAmount(Math.max(0F, player.getHealth() - 1F));
    }

    @SubscribeEvent
    public static void onKnockback(LivingKnockBackEvent event) {
        if (!enabled() || boss == null || !(event.getEntity() instanceof Player) || event.getEntity().level().isClientSide) return;
        LOGGER.info("BOSSQA_PLAYER_KNOCKBACK t={} strength={}", fightTick(), fmt(event.getStrength()));
    }

    @SubscribeEvent
    public static void onEffect(MobEffectEvent.Added event) {
        if (!enabled() || boss == null || !(event.getEntity() instanceof Player) || event.getEntity().level().isClientSide) return;
        MobEffectInstance e = event.getEffectInstance();
        if (e.getDuration() < 0) return; // the QA's own infinite effects
        LOGGER.info("BOSSQA_PLAYER_EFFECT t={} effect={} amp={} ticks={}", fightTick(),
                ForgeRegistries.MOB_EFFECTS.getKey(e.getEffect()), e.getAmplifier(), e.getDuration());
    }

    private static String fmt(double v) {
        return String.format(java.util.Locale.ROOT, "%.2f", v);
    }

    private static String fmtVec(Vec3 v) {
        return String.format(java.util.Locale.ROOT, "(%.1f,%.1f,%.1f)", v.x - (centre == null ? 0 : centre.x),
                v.y - (centre == null ? 0 : centre.y), v.z - (centre == null ? 0 : centre.z));
    }
}
