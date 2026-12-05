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
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.MobSpawnType;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.GameType;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.phys.Vec3;
import net.minecraftforge.api.distmarker.Dist;
import net.minecraftforge.event.TickEvent;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.common.Mod;
import net.minecraftforge.fml.loading.FMLEnvironment;
import net.minecraftforge.registries.ForgeRegistries;
import org.slf4j.Logger;
import software.bernie.geckolib.animatable.GeoEntity;

import java.util.ArrayDeque;
import java.util.Queue;

/**
 * Development-only client QA for Blockbench (GeckoLib) mobs. Inactive in production and
 * unless {@code -Dumr.qa.bbmob=<entity id>} is set. In a disposable QA world it builds a
 * small stage, spawns the mob without AI and captures idle (three angles), walk, the
 * triggerable actions and death to {@code run/screenshots/umr-bbqa-<mob>-*.png}.
 */
@Mod.EventBusSubscriber(modid = Usless_mobs.MODID, value = Dist.CLIENT, bus = Mod.EventBusSubscriber.Bus.FORGE)
public final class BlockbenchMobQa {
    private static final Logger LOGGER = LogUtils.getLogger();
    private static final String MOB = System.getProperty("umr.qa.bbmob", "");
    private static final String[] ACTIONS = System.getProperty("umr.qa.bbactions", "attack").split(",");
    private static final boolean EXIT = Boolean.getBoolean("umr.qa.exit");
    private static final double DISTANCE = Double.parseDouble(System.getProperty("umr.qa.bbdistance", "2.0"));
    private static final double HEIGHT = Double.parseDouble(System.getProperty("umr.qa.bbheight", "0.9"));

    private static int ticks;
    private static int setupTick = -1;
    private static Mob subject;
    private static Vec3 stage;
    private static volatile float subjectYaw = 180F;
    private static volatile boolean posing;
    private static volatile boolean walking;
    /** Optional gait runs after the walk, e.g. {@code sneak:0.6,run:1.33} (vanilla speed modifiers). */
    private static final String[] GAITS = System.getProperty("umr.qa.bbgaits", "").isBlank()
            ? new String[0] : System.getProperty("umr.qa.bbgaits").split(",");
    private static volatile double walkSpeed = 0.8D;
    /** Optional live target, e.g. {@code minecraft:villager}: the mob gets 80 ticks of free AI to use its abilities. */
    private static final String TARGET = System.getProperty("umr.qa.bbtarget", "");
    private static volatile int projectiles;
    /** Optional health fraction set at setup (e.g. 0.3 makes the octopus camouflage). */
    private static final float HEALTH = Float.parseFloat(System.getProperty("umr.qa.bbhealth", "1"));
    /** Optional floor block for the stage, e.g. {@code minecraft:sand} (camouflage colour). */
    private static final String FLOOR = System.getProperty("umr.qa.bbfloor", "minecraft:smooth_stone");
    /**
     * Stage around the subject: {@code open} (floor only), {@code water} (a pool the subject floats
     * in without gravity, for swim clips) or {@code ceiling} (a roof one block above, the subject
     * hangs under it, for a bat's roost).
     */
    private static final String STAGE = System.getProperty("umr.qa.bbstage", "open");
    private static volatile double walkTargetX = -3D;
    private static final Queue<String> captures = new ArrayDeque<>();

    private BlockbenchMobQa() {
    }

    private static boolean enabled() {
        return !FMLEnvironment.production && !MOB.isEmpty() && !BlockbenchItemQa.handles(MOB); // armor_stand/player: item QA
    }

    @SubscribeEvent
    public static void onClientTick(TickEvent.ClientTickEvent event) {
        if (!enabled() || event.phase != TickEvent.Phase.END) return;
        Minecraft minecraft = Minecraft.getInstance();
        MinecraftServer server = minecraft.getSingleplayerServer();
        if (minecraft.player == null || server == null) return;
        ticks++;
        if (ticks == 40) {
            minecraft.options.hideGui = true;
            server.execute(() -> setup(server));
            setupTick = ticks;
            return;
        }
        if (setupTick < 0) return;
        int t = ticks - setupTick;
        int gaitStart = 90;
        for (int g = 0; g < GAITS.length; g++) {
            String[] gait = GAITS[g].split(":");
            int start = gaitStart + g * 40;
            double speed = Double.parseDouble(gait[1]);
            double target = g % 2 == 0 ? 3D : -3D;
            if (t == start) server.execute(() -> { walkSpeed = speed; walkTargetX = target; startWalk(server); });
            else if (t == start + 8) capture(gait[0] + "_a");
            else if (t == start + 12) capture(gait[0] + "_b");
            else if (t == start + 32) server.execute(() -> { stopWalk(server); walkSpeed = 0.8D; walkTargetX = -3D; });
        }
        int targetStart = 90 + GAITS.length * 40;
        int targetTicks = TARGET.isBlank() ? 0 : 100;
        if (targetTicks > 0) {
            if (t == targetStart) server.execute(() -> spawnTarget(server));
            else if (t == targetStart + 45) capture("target_a");
            else if (t == targetStart + 70) capture("target_b");
            else if (t == targetStart + 95) server.execute(() -> {
                LOGGER.info("BBQA_TARGET mob={} target={} projectiles={}", MOB, TARGET, projectiles);
                if (subject != null) { subject.setTarget(null); subject.setNoAi(true); face(server, 30); }
            });
        }
        int actionStart = 110 + GAITS.length * 40 + targetTicks;
        if (t == 1 && minecraft.options.particles().get() != net.minecraft.client.ParticleStatus.ALL) {
            // the dev profile runs with "minimal" particles, which drops server particles; QA must see them
            // (runtime only, the options file is not saved)
            minecraft.options.particles().set(net.minecraft.client.ParticleStatus.ALL);
        }
        if (t == 1) {
            // a QA run must not stop on the pause menu when the window loses focus (runtime only)
            minecraft.options.pauseOnLostFocus = false;
        }
        if (t == 30) capture("idle_front");
        else if (t == 32) server.execute(() -> face(server, 90));
        else if (t == 40) capture("idle_side");
        else if (t == 42) server.execute(() -> face(server, 150));
        else if (t == 50) capture("idle_back");
        else if (t == 52) server.execute(() -> startWalk(server));
        else if (t == 68) capture("walk_a");
        else if (t == 74) capture("walk_b");
        else if (t == 80) server.execute(() -> stopWalk(server));
        for (int i = 0; i < ACTIONS.length; i++) {
            // "name" captures 4 and 8 ticks in; "name@20" captures at 20 and 26 (slow abilities)
            String[] spec = ACTIONS[i].trim().split("@");
            String action = spec[0];
            int at = spec.length > 1 ? Integer.parseInt(spec[1]) : 4;
            int start = actionStart + i * 30;
            if (t == start) server.execute(() -> trigger(action));
            else if (t == start + at) capture(action + "_a");
            else if (t == start + at + (spec.length > 1 ? 6 : 4)) capture(action + "_b");
        }
        int deathStart = actionStart + ACTIONS.length * 30 + 10;
        if (t == deathStart) server.execute(() -> subject.kill());
        else if (t == deathStart + 8) capture("death_mid");
        else if (t == deathStart + 18) capture("death_end");
        else if (t == deathStart + 40) {
            LOGGER.info("BBQA_DONE mob={} captures_requested", MOB);
            if (EXIT) minecraft.stop();
        }
    }

    @SubscribeEvent
    public static void onRenderTick(TickEvent.RenderTickEvent event) {
        if (!enabled() || event.phase != TickEvent.Phase.END) return;
        String name = captures.poll();
        if (name == null) return;
        Minecraft minecraft = Minecraft.getInstance();
        String file = "umr-bbqa-" + MOB.replace(':', '_') + "-" + name + ".png";
        Screenshot.grab(minecraft.gameDirectory, file, minecraft.getMainRenderTarget(),
                message -> LOGGER.info("BBQA_CAPTURE mob={} file=screenshots/{}", MOB, file));
    }

    private static void capture(String name) {
        captures.add(name);
        Minecraft minecraft = Minecraft.getInstance();
        Entity client = subject == null || minecraft.level == null ? null : minecraft.level.getEntity(subject.getId());
        LOGGER.info("BBQA_POSE mob={} name={} camera={} cameraYaw={} subject={} bodyYaw={}", MOB, name,
                minecraft.gameRenderer.getMainCamera().getPosition(), minecraft.gameRenderer.getMainCamera().getYRot(),
                client == null ? null : client.position(),
                client instanceof net.minecraft.world.entity.LivingEntity living ? living.yBodyRot : null);
    }

    @SubscribeEvent
    public static void onServerTick(TickEvent.ServerTickEvent event) {
        if (!enabled() || event.phase != TickEvent.Phase.END || subject == null || !subject.isAlive()) return;
        if (walking) {
            // Drive the move control every tick; idle goals would otherwise cancel a one-shot path.
            subject.getMoveControl().setWantedPosition(stage.x + walkTargetX, stage.y, stage.z, walkSpeed);
            if (subject instanceof net.minecraft.world.entity.animal.Squid squid) {
                // squids swim by their own movement vector, not the move control: jet towards the walk target
                squid.setMovementVector((float) Math.signum(walkTargetX) * 0.18F, 0.0F, 0.0F);
            }
            return;
        }
        if (!posing) return;
        // Without AI the body would drift back to the head direction; hold the authored yaw.
        subject.setYRot(subjectYaw);
        subject.setYBodyRot(subjectYaw);
        subject.setYHeadRot(subjectYaw);
    }

    private static void setup(MinecraftServer server) {
        try {
            ServerPlayer player = server.getPlayerList().getPlayers().get(0);
            ServerLevel level = player.serverLevel();
            level.setDayTime(6000);
            level.setWeatherParameters(6000, 0, false, false);
            player.setGameMode(GameType.SPECTATOR);
            BlockPos base = BlockPos.containing(player.getX(), 200, player.getZ());
            // "ocean": a 29 x 29 x 10 glass tank for the giant squid, filmed from outside at depth
            boolean ocean = "ocean".equals(STAGE);
            boolean pool = ocean || "water".equals(STAGE);
            int r = ocean ? 15 : 6;
            int depth = ocean ? 10 : 4;
            for (int x = -r; x <= r; x++) {
                for (int z = -r; z <= r; z++) {
                    level.setBlockAndUpdate(base.offset(x, -1, z), ForgeRegistries.BLOCKS.getValue(
                            ResourceLocation.tryParse(FLOOR)).defaultBlockState());
                    for (int y = 0; y < depth + 1; y++) {
                        boolean water = pool && y < depth && Math.abs(x) < r && Math.abs(z) < r;
                        level.setBlockAndUpdate(base.offset(x, y, z), water
                                ? Blocks.WATER.defaultBlockState() : Blocks.AIR.defaultBlockState());
                    }
                    if (pool && (Math.abs(x) == r || Math.abs(z) == r)) {
                        for (int y = 0; y < depth; y++) level.setBlockAndUpdate(base.offset(x, y, z), Blocks.GLASS.defaultBlockState());
                    }
                    if ("ceiling".equals(STAGE) && Math.abs(x) <= 2 && Math.abs(z) <= 2) {
                        level.setBlockAndUpdate(base.offset(x, 2, z), Blocks.STONE.defaultBlockState());
                    }
                }
            }
            stage = Vec3.atBottomCenterOf(base);
            if ("water".equals(STAGE)) stage = stage.add(0, 1.5, 0);
            if ("ocean".equals(STAGE)) stage = stage.add(0, 4.0, 0);
            if ("ceiling".equals(STAGE)) stage = stage.add(0, 2.0 - 0.65, 0); // hitbox top touches the roof
            ResourceLocation id = MOB.contains(":") ? ResourceLocation.tryParse(MOB) : ResourceLocation.tryBuild(Usless_mobs.MODID, MOB);
            // getValue falls back to the default entry (a pig) for unknown ids, so check membership.
            if (id == null || !ForgeRegistries.ENTITY_TYPES.containsKey(id)) throw new IllegalStateException("unknown entity " + MOB);
            EntityType<?> type = ForgeRegistries.ENTITY_TYPES.getValue(id);
            Entity entity = type.spawn(level, base, MobSpawnType.COMMAND);
            if (!(entity instanceof Mob mob)) {
                throw new IllegalStateException(MOB + " is not a mob: " + entity);
            }
            subject = mob;
            mob.setNoAi(true);
            if (!"open".equals(STAGE)) mob.setNoGravity(true); // floats in the pool / stays under the roof
            mob.setPersistenceRequired();
            if (HEALTH < 1.0F) mob.setHealth(mob.getMaxHealth() * HEALTH);
            // Vanilla undead do not sun-burn with a filled head slot; GeckoLib renderers draw no armour.
            if (mob.getMobType() == net.minecraft.world.entity.MobType.UNDEAD) { // only undead burn; other renderers may draw the item
                mob.setItemSlot(EquipmentSlot.HEAD, new ItemStack(Items.STRUCTURE_VOID));
                mob.setDropChance(EquipmentSlot.HEAD, 0F);
            }
            // a leading hold_ action equips the item from the start, so idle, walk and gaits show it too
            if (ACTIONS.length > 0 && ACTIONS[0].trim().startsWith("hold_")) trigger(ACTIONS[0].trim());
            face(server, 0);
            LOGGER.info("BBQA_SETUP mob={} at={}", MOB, base);
        } catch (RuntimeException exception) {
            LOGGER.error("BBQA_FAILED mob={} stage=setup", MOB, exception);
            if (EXIT) Minecraft.getInstance().stop();
        }
    }

    /**
     * Orbit the camera to see the subject from {@code degrees} (0 = its front). The subject
     * keeps facing -Z: turning a NoAI mob instead is smoothed over many client ticks.
     */
    private static void face(MinecraftServer server, float degrees) {
        if (subject == null) return;
        subjectYaw = 180F;
        posing = true;
        subject.moveTo(stage.x, stage.y, stage.z, subjectYaw, 0F);
        subject.setYBodyRot(subjectYaw);
        subject.setYHeadRot(subjectYaw);
        double a = Math.toRadians(degrees);
        Vec3 eye = stage.add(-DISTANCE * Math.sin(a), HEIGHT, -DISTANCE * Math.cos(a));
        Vec3 look = stage.add(0, 0.3, 0).subtract(eye);
        float yaw = (float) Math.toDegrees(Math.atan2(-look.x, look.z));
        float pitch = (float) Math.toDegrees(-Math.atan2(look.y, Math.hypot(look.x, look.z)));
        ServerPlayer player = server.getPlayerList().getPlayers().get(0);
        player.connection.teleport(eye.x, eye.y - player.getEyeHeight(), eye.z, yaw, pitch);
    }

    private static void startWalk(MinecraftServer server) {
        posing = false;
        subject.setNoAi(false);
        walking = true;
    }

    private static void stopWalk(MinecraftServer server) {
        walking = false;
        subject.getNavigation().stop();
        subject.setNoAi(true);
        face(server, 30);
    }

    private static void spawnTarget(MinecraftServer server) {
        ServerLevel level = server.getPlayerList().getPlayers().get(0).serverLevel();
        EntityType<?> type = ForgeRegistries.ENTITY_TYPES.getValue(ResourceLocation.tryParse(TARGET));
        if (type == null || !(type.create(level) instanceof net.minecraft.world.entity.LivingEntity victim)) {
            LOGGER.error("BBQA_FAILED target={}", TARGET);
            return;
        }
        victim.moveTo(stage.x, stage.y, stage.z - 6.0D, 0F, 0F);
        if (victim instanceof Mob mob) {
            mob.setNoAi(true);
            mob.setPersistenceRequired();
        }
        victim.setInvulnerable(true);
        level.addFreshEntity(victim);
        posing = false;
        subject.setNoAi(false);
        subject.setTarget(victim);
        subject.getBrain().setMemory(net.minecraft.world.entity.ai.memory.MemoryModuleType.ATTACK_TARGET, victim);
    }

    @SubscribeEvent
    public static void onEntityJoin(net.minecraftforge.event.entity.EntityJoinLevelEvent event) {
        if (!enabled() || event.getLevel().isClientSide()) return;
        ResourceLocation id = ForgeRegistries.ENTITY_TYPES.getKey(event.getEntity().getType());
        if (id != null && id.getPath().contains("shot")) {
            projectiles++;
            LOGGER.info("BBQA_PROJECTILE mob={} type={}", MOB, id);
        }
    }

    private static void trigger(String action) {
        if ("hunt".equals(action) && subject != null) {
            // a real hunt: the QA player becomes a (flying, invulnerable) survival target and the mob
            // gets its AI back; the camera stays where it is
            MinecraftServer server = Minecraft.getInstance().getSingleplayerServer();
            if (server != null) server.execute(() -> {
                ServerPlayer player = server.getPlayerList().getPlayers().get(0);
                player.setGameMode(GameType.SURVIVAL);
                player.getAbilities().mayfly = true;
                player.getAbilities().flying = true;
                player.getAbilities().invulnerable = true;
                player.onUpdateAbilities();
                player.setNoGravity(true);
                posing = false;
                subject.setNoAi(false);
                LOGGER.info("BBQA_HUNT mob={}", MOB);
            });
            return;
        }
        if (action.startsWith("view_")) {
            // QA camera: orbit to look at the subject from <degrees> (0 = its front, 90 = its side)
            float degrees = Float.parseFloat(action.substring(5));
            MinecraftServer server = Minecraft.getInstance().getSingleplayerServer();
            if (server != null) server.execute(() -> face(server, degrees));
            return;
        }
        if (action.startsWith("hold_") && subject != null) {
            // QA for held items (action hold_<namespace>.<item>, e.g. hold_minecraft.trident)
            ResourceLocation item = ResourceLocation.tryParse(action.substring(5).replaceFirst("[.]", ":"));
            subject.setItemSlot(EquipmentSlot.MAINHAND, new ItemStack(ForgeRegistries.ITEMS.getValue(item)));
            LOGGER.info("BBQA_HOLD mob={} item={}", MOB, item);
            return;
        }
        if ("charge".equals(action) && subject instanceof net.minecraft.world.entity.monster.Vex vex) {
            vex.setIsCharging(true); // the vex family's charge look (root spirit sap cracks)
            return;
        }
        if ("recruit".equals(action) && subject instanceof net.minecraft.world.entity.animal.Ocelot ocelot) {
            // the real recruit conversion (LivingMobReworkHandler), then keep filming the converted cat
            net.minecraft.world.entity.animal.Ocelot living = com.Momik.usless_mobs.event.LivingMobReworkHandler.becomeLivingOcelot(ocelot);
            living.setNoAi(true);
            subject = living;
            LOGGER.info("BBQA_RECRUIT from={} to={}", ForgeRegistries.ENTITY_TYPES.getKey(ocelot.getType()),
                    ForgeRegistries.ENTITY_TYPES.getKey(living.getType()));
            return;
        }
        if (action.startsWith("nbt_") && subject != null) {
            // QA for rare variants (action nbt_<Tag>, e.g. nbt_Golden): set a boolean NBT flag on the subject
            net.minecraft.nbt.CompoundTag tag = subject.saveWithoutId(new net.minecraft.nbt.CompoundTag());
            tag.putBoolean(action.substring(4), true);
            subject.load(tag);
            LOGGER.info("BBQA_NBT mob={} flag={}", MOB, action.substring(4));
            return;
        }
        if (action.startsWith("fx_") && subject != null && subject.level() instanceof net.minecraft.server.level.ServerLevel level) {
            // QA for the material particles (action fx_<name>): a burst of usless_mobs:<name> around the subject's body
            net.minecraft.core.particles.ParticleType<?> type = ForgeRegistries.PARTICLE_TYPES.getValue(
                    ResourceLocation.tryBuild(Usless_mobs.MODID, action.substring(3)));
            if (type instanceof net.minecraft.core.particles.SimpleParticleType simple) {
                level.sendParticles(simple, subject.getX(), subject.getY(0.6D), subject.getZ(), 24, 0.5D, 0.4D, 0.5D, 0.03D);
                LOGGER.info("BBQA_FX mob={} particle={}", MOB, action.substring(3));
            } else {
                LOGGER.error("BBQA_FAILED particle={}", action.substring(3));
            }
            return;
        }
        if (subject instanceof com.Momik.usless_mobs.entity.UmrBlockbenchMob mob && mob.umrQaAction(action)) return;
        if (subject instanceof net.mysith.entity.VoidReaperEntity reaper && reaper.qaPlayAction(action)) return;
        if (subject instanceof GeoEntity geo) geo.triggerAnim("action", action);
    }
}
