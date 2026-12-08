package com.Momik.usless_mobs.event;

import com.Momik.usless_mobs.Usless_mobs;
import com.Momik.usless_mobs.entity.LivingOcelotEntity;
import com.Momik.usless_mobs.world.FeatureSites;
import java.util.Optional;
import java.util.UUID;
import net.minecraft.ChatFormatting;
import net.minecraft.core.BlockPos;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.entity.animal.axolotl.Axolotl;
import net.minecraft.world.entity.item.ItemEntity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraftforge.event.entity.living.BabyEntitySpawnEvent;
import net.minecraftforge.event.entity.living.LivingEvent;
import net.minecraftforge.eventbus.api.EventPriority;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.common.Mod;

/** Peaceful rewards of the survival update that are not tied to one entity class. */
@Mod.EventBusSubscriber(modid = Usless_mobs.MODID)
public final class SurvivalRewardsHandler {
    public static final String NEXT_GROVE_HINT_KEY = "usless_mobs.NextGroveHint";
    /** A bound ocelot points to a known Living Grove at most every five minutes, within this distance. */
    public static final long GROVE_HINT_INTERVAL = 20L * 60L * 5L;
    public static final int GROVE_HINT_RANGE = 320;

    private SurvivalRewardsHandler() {}

    /**
     * Axolotl breeding: one pair of gills per successful breeding. BabyEntitySpawnEvent fires once per breeding (not
     * once per parent), so it does not matter which parent is processed first; a cancelled breeding gives nothing.
     */
    @SubscribeEvent(priority = EventPriority.LOWEST)
    public static void onBabySpawn(BabyEntitySpawnEvent event) {
        if (event.isCanceled() || !(event.getParentA() instanceof Axolotl parent) || !(event.getParentB() instanceof Axolotl)
                || !(parent.level() instanceof ServerLevel level) || event.getChild() == null) {
            return;
        }
        ItemEntity gills = new ItemEntity(level, parent.getX(), parent.getY() + 0.5D, parent.getZ(),
                new ItemStack(com.Momik.usless_mobs.registry.ModItems.AXOLOTL_GILLS.get()));
        gills.setDefaultPickUpDelay();
        level.addFreshEntity(gills);
    }

    /** A bound Living Ocelot sniffs toward the nearest known Living Grove now and then (saved data only, no chunk loads). */
    @SubscribeEvent
    public static void onLivingTick(LivingEvent.LivingTickEvent event) {
        if (!(event.getEntity() instanceof LivingOcelotEntity ocelot) || !(ocelot.level() instanceof ServerLevel level)
                || ocelot.tickCount % 100 != 0 || !ocelot.getPersistentData().hasUUID(LivingMobReworkHandler.OCELOT_OWNER_KEY)) {
            return;
        }
        long now = level.getGameTime();
        if (ocelot.getPersistentData().getLong(NEXT_GROVE_HINT_KEY) > now) {
            return;
        }
        UUID ownerId = ocelot.getPersistentData().getUUID(LivingMobReworkHandler.OCELOT_OWNER_KEY);
        Player owner = level.getPlayerByUUID(ownerId);
        if (owner == null || owner.distanceToSqr(ocelot) > 16.0D * 16.0D) {
            return;
        }
        ocelot.getPersistentData().putLong(NEXT_GROVE_HINT_KEY, now + GROVE_HINT_INTERVAL);
        groveHint(level, owner.blockPosition()).ifPresent(hint -> owner.displayClientMessage(hint, true));
    }

    public static Optional<Component> groveHint(ServerLevel level, BlockPos from) {
        if (level.dimension() != FeatureSites.Site.LIVING_GROVE.dimension) {
            return Optional.empty();
        }
        return FeatureSites.get(level.getServer()).nearest(FeatureSites.Site.LIVING_GROVE, from)
                .filter(p -> p.distSqr(from) <= (double) GROVE_HINT_RANGE * GROVE_HINT_RANGE)
                .map(p -> Component.translatable("entity.usless_mobs.raid_ocelot.grove_hint",
                        Component.translatable("direction.usless_mobs." + direction(from, p)),
                        (int) Math.sqrt(p.distSqr(from))).withStyle(ChatFormatting.GREEN));
    }

    static String direction(BlockPos from, BlockPos to) {
        double angle = Math.toDegrees(Math.atan2(to.getZ() - from.getZ(), to.getX() - from.getX()));
        String[] names = {"east", "southeast", "south", "southwest", "west", "northwest", "north", "northeast"};
        int index = (int) Math.floorMod(Math.round(angle / 45.0D), 8);
        return names[index];
    }

    /** The boss helpers (root spirit, witch hound, witch decoy) are summons: no items, no experience. */
    public static boolean isBossHelper(net.minecraft.world.entity.LivingEntity entity) {
        net.minecraft.world.entity.EntityType<?> type = entity.getType();
        return type == com.Momik.usless_mobs.registry.ModEntities.ROOT_SPIRIT.get()
                || type == com.Momik.usless_mobs.registry.ModEntities.WITCH_HOUND.get()
                || type == com.Momik.usless_mobs.registry.ModEntities.WITCH_DECOY.get();
    }

    @SubscribeEvent(priority = EventPriority.LOWEST)
    public static void onHelperDrops(net.minecraftforge.event.entity.living.LivingDropsEvent event) {
        if (isBossHelper(event.getEntity())) {
            event.getDrops().clear();
        }
    }

    @SubscribeEvent(priority = EventPriority.LOWEST)
    public static void onHelperExperience(net.minecraftforge.event.entity.living.LivingExperienceDropEvent event) {
        if (isBossHelper(event.getEntity())) {
            event.setDroppedExperience(0);
        }
    }

    /**
     * A root spirit defeated in the Living Warden's arena leaves a small healing patch for six seconds (Regeneration,
     * for whoever stands in it, the warden included if it walks in): a short reward for clearing the summons.
     */
    @SubscribeEvent
    public static void onHelperDeath(net.minecraftforge.event.entity.living.LivingDeathEvent event) {
        net.minecraft.world.entity.LivingEntity entity = event.getEntity();
        if (entity.getType() != com.Momik.usless_mobs.registry.ModEntities.ROOT_SPIRIT.get()
                || !(entity.level() instanceof ServerLevel level)
                || !(event.getSource().getEntity() instanceof Player)) {
            return;
        }
        net.minecraft.world.entity.AreaEffectCloud cloud = new net.minecraft.world.entity.AreaEffectCloud(level, entity.getX(),
                Math.floor(entity.getY()), entity.getZ());
        cloud.setRadius(1.6F);
        cloud.setDuration(120);
        cloud.setRadiusPerTick(0.0F);
        cloud.setWaitTime(10);
        cloud.addEffect(new net.minecraft.world.effect.MobEffectInstance(net.minecraft.world.effect.MobEffects.REGENERATION, 60, 1));
        cloud.setFixedColor(0x7FCC4C);
        level.addFreshEntity(cloud);
    }
}
