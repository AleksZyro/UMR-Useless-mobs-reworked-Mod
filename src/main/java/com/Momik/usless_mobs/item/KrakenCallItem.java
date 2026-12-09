package com.Momik.usless_mobs.item;

import com.Momik.usless_mobs.entity.GiantSquidEntity;
import com.Momik.usless_mobs.registry.ModEntities;
import net.minecraft.ChatFormatting;
import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.tags.FluidTags;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResultHolder;
import net.minecraft.world.entity.MobSpawnType;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.TooltipFlag;
import net.minecraft.world.level.ClipContext;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.HitResult;
import org.jetbrains.annotations.Nullable;

import java.util.List;

/**
 * Boss summoner for the Giant Squid and the Giant Glow Squid (the two bosses that so far only appeared in
 * whale ruins or by natural spawn). Used while looking at deep water (at least {@link #MIN_DEPTH} water blocks
 * straight down from the surface the player looks at): the kraken rises from below, targets the caller and the
 * call is consumed. Same style as the Void Summoner and the King Slime summoner.
 */
public class KrakenCallItem extends Item {
    /** Contiguous water blocks straight down from the surface the player looks at. */
    public static final int MIN_DEPTH = 8;
    /** Open water around the kraken's hitbox (sides and above). */
    public static final double SWIM_MARGIN = 1.0D;
    /** Highest block or sky light where the glow kraken rises. */
    public static final int GLOW_MAX_LIGHT = 7;
    private final boolean glow;

    public KrakenCallItem(boolean glow, Properties properties) {
        super(properties);
        this.glow = glow;
    }

    @Override
    public boolean isFoil(ItemStack stack) {
        return true;
    }

    @Override
    public InteractionResultHolder<ItemStack> use(Level level, Player player, InteractionHand hand) {
        ItemStack stack = player.getItemInHand(hand);
        if (level.isClientSide) {
            return InteractionResultHolder.consume(stack);
        }
        BlockHitResult hit = getPlayerPOVHitResult(level, player, ClipContext.Fluid.SOURCE_ONLY);
        if (hit.getType() != HitResult.Type.BLOCK || !(level instanceof ServerLevel serverLevel)) {
            player.displayClientMessage(Component.translatable("item.usless_mobs.kraken_call.needs_water"), true);
            return InteractionResultHolder.fail(stack);
        }
        GiantSquidEntity squid = summon(serverLevel, hit.getBlockPos(), player, glow);
        if (squid == null) {
            return InteractionResultHolder.fail(stack);
        }
        if (!player.getAbilities().instabuild) {
            stack.shrink(1);
        }
        player.displayClientMessage(Component.translatable(glow
                ? "item.usless_mobs.glow_kraken_call.used" : "item.usless_mobs.kraken_call.used"), true);
        return InteractionResultHolder.sidedSuccess(stack, false);
    }

    /**
     * Summons the kraken below the water surface at {@code surface}. Refused (null, nothing consumed, the reason told
     * to {@code caller}) unless the water there is at least {@link #MIN_DEPTH} blocks deep in one column, the kraken's
     * real hitbox plus {@link #SWIM_MARGIN} block on every side and above is open water, no other boss fights nearby
     * and, for the glow kraken, the water where it rises is dark ({@link #GLOW_MAX_LIGHT}).
     */
    @Nullable
    public static GiantSquidEntity summon(ServerLevel level, BlockPos surface, @Nullable Player caller, boolean glow) {
        if (!level.getFluidState(surface).is(FluidTags.WATER)) {
            com.Momik.usless_mobs.ritual.BossRitual.tell(caller, com.Momik.usless_mobs.ritual.BossRitual.Failure.TOO_SHALLOW, MIN_DEPTH);
            return null;
        }
        int depth = 1;
        BlockPos bottom = surface;
        while (depth < 64 && level.getFluidState(bottom.below()).is(FluidTags.WATER)) {
            bottom = bottom.below();
            depth++;
        }
        if (depth < MIN_DEPTH) {
            com.Momik.usless_mobs.ritual.BossRitual.tell(caller, com.Momik.usless_mobs.ritual.BossRitual.Failure.TOO_SHALLOW, MIN_DEPTH);
            return null;
        }
        GiantSquidEntity squid = glow
                ? ModEntities.GIANT_GLOW_SQUID.get().create(level)
                : ModEntities.GIANT_SQUID.get().create(level);
        if (squid == null) {
            return null;
        }
        squid.moveTo(bottom.getX() + 0.5D, bottom.getY() + 0.1D, bottom.getZ() + 0.5D, level.random.nextFloat() * 360.0F, 0.0F);
        squid.finalizeSpawn(level, level.getCurrentDifficultyAt(bottom), MobSpawnType.MOB_SUMMONED, null, null);
        if (com.Momik.usless_mobs.ritual.BossRitual.encounterActive(level, squid.position())) {
            com.Momik.usless_mobs.ritual.BossRitual.tell(caller, com.Momik.usless_mobs.ritual.BossRitual.Failure.ENCOUNTER_ACTIVE);
            return null;
        }
        if (!com.Momik.usless_mobs.ritual.BossRitual.fitsInWater(level, squid, SWIM_MARGIN)) {
            com.Momik.usless_mobs.ritual.BossRitual.tell(caller, com.Momik.usless_mobs.ritual.BossRitual.Failure.TOO_NARROW);
            return null;
        }
        // open water under the daytime sky is always too bright; otherwise the measured light where it rises decides
        // (heightmap, not light: nothing above the surface but sky; it updates with every block change)
        boolean daylit = level.isDay() && level.getHeight(net.minecraft.world.level.levelgen.Heightmap.Types.MOTION_BLOCKING,
                surface.getX(), surface.getZ()) <= surface.getY() + 1;
        if (glow && (daylit || !com.Momik.usless_mobs.ritual.BossRitual.isDark(level, BlockPos.containing(squid.getBoundingBox().getCenter()), GLOW_MAX_LIGHT))) {
            com.Momik.usless_mobs.ritual.BossRitual.tell(caller, com.Momik.usless_mobs.ritual.BossRitual.Failure.TOO_BRIGHT);
            return null;
        }
        squid.setPersistenceRequired();
        if (caller != null && !caller.isCreative() && !caller.isSpectator()) {
            squid.setTarget(caller);
        }
        if (!level.addFreshEntity(squid)) {
            return null;
        }
        double x = surface.getX() + 0.5D, y = surface.getY() + 1.0D, z = surface.getZ() + 0.5D;
        level.sendParticles(ParticleTypes.BUBBLE_COLUMN_UP, x, y - 1.0D, z, 60, 1.2D, 0.6D, 1.2D, 0.1D);
        level.sendParticles(glow ? ParticleTypes.GLOW_SQUID_INK : ParticleTypes.SQUID_INK, x, y - 0.5D, z,
                40, 1.0D, 0.4D, 1.0D, 0.05D);
        level.playSound(null, surface, SoundEvents.ELDER_GUARDIAN_CURSE, SoundSource.HOSTILE, 1.0F, glow ? 1.2F : 0.6F);
        return squid;
    }

    @Override
    public void appendHoverText(ItemStack stack, @Nullable Level level, List<Component> tooltip, TooltipFlag flag) {
        tooltip.add(Component.translatable(glow ? "item.usless_mobs.glow_kraken_call.tooltip"
                : "item.usless_mobs.kraken_call.tooltip").withStyle(glow ? ChatFormatting.AQUA : ChatFormatting.DARK_AQUA));
    }
}
