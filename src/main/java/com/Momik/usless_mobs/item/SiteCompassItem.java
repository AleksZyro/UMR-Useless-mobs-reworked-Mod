package com.Momik.usless_mobs.item;

import com.Momik.usless_mobs.world.FeatureSites;
import com.Momik.usless_mobs.world.FeatureSites.Site;
import com.mojang.datafixers.util.Pair;
import java.util.List;
import java.util.Optional;
import net.minecraft.ChatFormatting;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Holder;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.tags.BiomeTags;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResultHolder;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.TooltipFlag;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.biome.Biome;
import org.jetbrains.annotations.Nullable;

/**
 * Ortskompass: points to the nearest Slime Cave, Living Grove, Void Shrine or Celestial Spire. Sneak + use picks the
 * site, use searches ({@link FeatureSites}: every generated site, plus a scan of the loaded chunks around). Without a
 * known site it gives a hint: the nearest jungle for the grove, the outer End islands for shrine and spire.
 */
public class SiteCompassItem extends Item {
    public static final String SITE_TAG = "Site";
    /** Set by using a Giant Ink Heart with the compass in the other hand: whale ruins become a choice. */
    public static final String WHALE_RUINS_TAG = "WhaleRuins";

    public static boolean findsWhaleRuins(ItemStack stack) {
        return stack.getTag() != null && stack.getTag().getBoolean(WHALE_RUINS_TAG);
    }
    private static final int COOLDOWN_TICKS = 40;
    private static final int BACKFILL_RADIUS_CHUNKS = 8;

    public SiteCompassItem(Properties properties) {
        super(properties);
    }

    public static Site site(ItemStack stack) {
        CompoundTag tag = stack.getTag();
        if (tag != null && tag.contains(SITE_TAG)) {
            for (Site site : Site.values()) {
                if (site.key().equals(tag.getString(SITE_TAG))) {
                    return site;
                }
            }
        }
        return Site.SLIME_CAVE;
    }

    private static void clearTarget(ItemStack stack) {
        if (stack.getTag() != null) {
            stack.getTag().remove("TargetX");
            stack.getTag().remove("TargetZ");
        }
    }

    @Override
    public InteractionResultHolder<ItemStack> use(Level level, Player player, InteractionHand hand) {
        ItemStack stack = player.getItemInHand(hand);
        if (level.isClientSide || !(level instanceof ServerLevel serverLevel)) {
            return InteractionResultHolder.sidedSuccess(stack, level.isClientSide);
        }
        Site site = site(stack);
        if (player.isShiftKeyDown()) {
            Site next = site.next(findsWhaleRuins(stack));
            stack.getOrCreateTag().putString(SITE_TAG, next.key());
            clearTarget(stack);
            player.displayClientMessage(Component.translatable("item.usless_mobs.site_compass.selected",
                    Component.translatable(next.translationKey())).withStyle(ChatFormatting.LIGHT_PURPLE), true);
            return InteractionResultHolder.sidedSuccess(stack, false);
        }
        Component name = Component.translatable(site.translationKey());
        if (level.dimension() != site.dimension) {
            clearTarget(stack);
            player.displayClientMessage(Component.translatable(site.dimension == Level.END
                    ? "item.usless_mobs.site_compass.in_the_end" : "item.usless_mobs.site_compass.in_the_overworld", name)
                    .withStyle(ChatFormatting.GRAY), false);
            return InteractionResultHolder.sidedSuccess(stack, false);
        }
        FeatureSites sites = FeatureSites.get(serverLevel.getServer());
        sites.backfill(serverLevel, site, player.chunkPosition(), BACKFILL_RADIUS_CHUNKS);
        Optional<BlockPos> nearest = sites.nearest(site, player.blockPosition());
        if (nearest.isPresent()) {
            BlockPos target = nearest.get();
            int dx = target.getX() - player.getBlockX();
            int dz = target.getZ() - player.getBlockZ();
            int distance = (int) Math.sqrt((double) dx * dx + (double) dz * dz);
            stack.getOrCreateTag().putInt("TargetX", target.getX());
            stack.getOrCreateTag().putInt("TargetZ", target.getZ());
            player.displayClientMessage(Component.translatable("item.usless_mobs.site_compass.found", name,
                    target.getX(), target.getZ(), distance, direction(dx, dz)).withStyle(ChatFormatting.AQUA), false);
            level.playSound(null, player.blockPosition(), SoundEvents.AMETHYST_BLOCK_CHIME, SoundSource.PLAYERS, 0.8F, 1.2F);
        } else {
            clearTarget(stack);
            player.displayClientMessage(hint(serverLevel, player, site, name), false);
        }
        player.getCooldowns().addCooldown(this, COOLDOWN_TICKS);
        return InteractionResultHolder.sidedSuccess(stack, false);
    }

    private static Component hint(ServerLevel level, Player player, Site site, Component name) {
        if (site == Site.LIVING_GROVE) {
            Pair<BlockPos, Holder<Biome>> jungle = level.findClosestBiome3d(b -> b.is(BiomeTags.IS_JUNGLE),
                    player.blockPosition(), 3200, 32, 64);
            if (jungle != null) {
                BlockPos pos = jungle.getFirst();
                return Component.translatable("item.usless_mobs.site_compass.none_jungle", name, pos.getX(), pos.getZ())
                        .withStyle(ChatFormatting.GREEN);
            }
        }
        String key = switch (site) {
            case SLIME_CAVE -> "item.usless_mobs.site_compass.none_slime_cave";
            case LIVING_GROVE -> "item.usless_mobs.site_compass.none_living_grove";
            case VOID_SHRINE -> "item.usless_mobs.site_compass.none_void_shrine";
            case CELESTIAL_SPIRE -> "item.usless_mobs.site_compass.none_celestial_spire";
            case WHALE_RUIN -> "item.usless_mobs.site_compass.none_whale_ruin";
        };
        return Component.translatable(key, name).withStyle(ChatFormatting.GRAY);
    }

    /** One of n, ne, e, se, s, sw, w, nw (north is -z), as a translated word. */
    private static Component direction(int dx, int dz) {
        String ns = Math.abs(dz) > Math.abs(dx) / 2 ? (dz > 0 ? "s" : "n") : "";
        String ew = Math.abs(dx) > Math.abs(dz) / 2 ? (dx > 0 ? "e" : "w") : "";
        String key = ns + ew;
        return Component.translatable(switch (key) {
            case "n" -> "item.usless_mobs.site_compass.dir.n";
            case "ne" -> "item.usless_mobs.site_compass.dir.ne";
            case "e" -> "item.usless_mobs.site_compass.dir.e";
            case "se" -> "item.usless_mobs.site_compass.dir.se";
            case "s" -> "item.usless_mobs.site_compass.dir.s";
            case "sw" -> "item.usless_mobs.site_compass.dir.sw";
            case "w" -> "item.usless_mobs.site_compass.dir.w";
            case "nw" -> "item.usless_mobs.site_compass.dir.nw";
            default -> "item.usless_mobs.site_compass.dir.here";
        });
    }

    @Override
    public boolean isFoil(ItemStack stack) {
        return stack.getTag() != null && stack.getTag().contains("TargetX");
    }

    @Override
    public void appendHoverText(ItemStack stack, @Nullable Level level, List<Component> tooltip, TooltipFlag flag) {
        tooltip.add(Component.translatable("item.usless_mobs.site_compass.tooltip.site",
                Component.translatable(site(stack).translationKey())).withStyle(ChatFormatting.LIGHT_PURPLE));
        tooltip.add(Component.translatable("item.usless_mobs.site_compass.tooltip.use").withStyle(ChatFormatting.GRAY));
        if (findsWhaleRuins(stack)) {
            tooltip.add(Component.translatable("item.usless_mobs.site_compass.tooltip.whale_ruins").withStyle(ChatFormatting.DARK_AQUA));
        }
    }
}
