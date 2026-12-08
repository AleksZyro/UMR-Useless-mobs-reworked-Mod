package net.mysith.silverfish;

import com.Momik.usless_mobs.Usless_mobs;
import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.GameType;
import net.minecraftforge.event.level.BlockEvent;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.common.Mod;

@Mod.EventBusSubscriber(modid = Usless_mobs.MODID)
public final class CorruptedSilverfishEvents {
    private CorruptedSilverfishEvents() {}

    @SubscribeEvent
    public static void onBlockBreak(BlockEvent.BreakEvent event) {
        if (!(event.getLevel() instanceof ServerLevel level) || !(event.getPlayer() instanceof ServerPlayer player)) {
            return;
        }
        if (player.gameMode.getGameModeForPlayer() == GameType.CREATIVE) {
            return;
        }

        BlockPos pos = event.getPos();
        BlockState state = event.getState();
        if (!CorruptedSilverfishTracker.isHostBlock(state) || !CorruptedSilverfishTracker.isCorruptedHost(level, pos)) {
            return;
        }

        // an infested block (strongholds, mountain veins) is a nest: 3 to 5 animals; plain deep stone hides one
        int count = CorruptedSilverfishTracker.isInfestedBlock(state) ? NEST_MIN + level.random.nextInt(NEST_MAX - NEST_MIN + 1) : 1;
        for (int i = 0; i < count; i++) {
            CorruptedSilverfishEntity silverfish = CorruptedSilverfishTracker.spawnFromHost(level, pos, player);
            if (silverfish != null && player.getItemBySlot(EquipmentSlot.LEGS).is(com.Momik.usless_mobs.registry.ModItems.CORRUPTED_CRYSTAL_LEGGINGS.get())) {
                silverfish.addEffect(new net.minecraft.world.effect.MobEffectInstance(net.minecraft.world.effect.MobEffects.GLOWING, 120, 0));
            }
        }
    }

    public static final int NEST_MIN = 3;
    public static final int NEST_MAX = 5;

    /**
     * Readable before it bursts: the first hit on a corrupted host chimes and leaks a little violet dust, so a careful
     * player can stop mining (or come back prepared). Event based, no block scanning.
     */
    @SubscribeEvent
    public static void onStartMining(net.minecraftforge.event.entity.player.PlayerInteractEvent.LeftClickBlock event) {
        if (!(event.getLevel() instanceof ServerLevel level) || event.getAction()
                != net.minecraftforge.event.entity.player.PlayerInteractEvent.LeftClickBlock.Action.START) {
            return;
        }
        BlockPos pos = event.getPos();
        if (CorruptedSilverfishTracker.isHostBlock(level.getBlockState(pos)) && CorruptedSilverfishTracker.isCorruptedHost(level, pos)) {
            CorruptedSilverfishTracker.reveal(level, pos, false);
        }
    }

    public static boolean isWearingCorruptedLeggings(net.minecraft.world.entity.LivingEntity entity) {
        ItemStack legs = entity.getItemBySlot(EquipmentSlot.LEGS);
        return legs.is(com.Momik.usless_mobs.registry.ModItems.CORRUPTED_CRYSTAL_LEGGINGS.get());
    }
}
