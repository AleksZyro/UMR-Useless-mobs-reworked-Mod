package net.mysith.endermite;

import com.mojang.authlib.GameProfile;
import io.netty.channel.embedded.EmbeddedChannel;
import java.util.List;
import java.util.UUID;
import net.minecraft.core.BlockPos;
import net.minecraft.gametest.framework.GameTest;
import net.minecraft.gametest.framework.GameTestHelper;
import net.minecraft.network.Connection;
import net.minecraft.network.protocol.PacketFlow;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.projectile.ThrownEnderpearl;
import net.minecraft.world.level.ChunkPos;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.entity.TheEndGatewayBlockEntity;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.AABB;
import net.minecraftforge.gametest.GameTestHolder;
import net.minecraftforge.gametest.PrefixGameTestTemplate;
import net.mysith.entity.SoulEndermite;

/**
 * Real End level, real vanilla gateway code (TheEndGatewayBlockEntity.teleportTick -> teleportEntity,
 * where EndGatewayBlockEntityMixin injects) and the real server-tick queue of SoulEndermiteSpawnHandler.
 * The mock player is a ServerPlayer placed in the real PlayerList without a network channel.
 */
@GameTestHolder("usless_mobs")
@PrefixGameTestTemplate(false)
public final class SoulEndermiteGatewayGameTests {
    private static final String COUNT_KEY = "MysithGatewayPearlCount";

    @GameTest(template = "umr_combat_empty", timeoutTicks = 100)
    public static void gatewayPearlSpawnsExactlyOneSoulEndermite(GameTestHelper helper) {
        ServerLevel end = end(helper);
        BlockPos gatewayPos = new BlockPos(2004, 200, 2004);
        BlockPos exit = new BlockPos(2010, 201, 2010);
        forceChunk(end, gatewayPos, true);
        platform(end, exit.below(), Blocks.OBSIDIAN);
        platform(end, new BlockPos(2000, 200, 2000), Blocks.OBSIDIAN);

        BlockState gatewayState = Blocks.END_GATEWAY.defaultBlockState();
        end.setBlock(gatewayPos, gatewayState, 3);
        TheEndGatewayBlockEntity gateway = (TheEndGatewayBlockEntity) end.getBlockEntity(gatewayPos);
        helper.assertTrue(gateway != null, "End gateway block entity missing");
        gateway.setExitPosition(exit, true);

        ServerPlayer player = mockPlayerInEnd(helper, end);
        player.teleportTo(end, 2000.5, 201, 2000.5, 0F, 0F);
        helper.assertTrue(player.level() == end, "Mock player did not reach the End");

        // A pearl only counts as "in the world" (gateway AABB query, EntityLeaveLevelEvent) once its chunk is entity-ticking.
        whenEntityTicking(helper, end, gatewayPos, 60, () -> {
            // run-gametest reuses its world, so count relative to what is already there.
            int mitesBefore = end.getEntitiesOfClass(SoulEndermite.class, new AABB(exit).inflate(8)).size();
            ThrownEnderpearl pearl = new ThrownEnderpearl(end, player);
            pearl.moveTo(gatewayPos.getX() + 0.5, gatewayPos.getY() + 0.25, gatewayPos.getZ() + 0.5, 0F, 0F);
            pearl.setNoGravity(true);
            pearl.setDeltaMovement(0, 0, 0);
            helper.assertTrue(end.addFreshEntity(pearl), "Pearl was not added to the End");

            // Exactly what the gateway block-entity ticker calls every tick.
            TheEndGatewayBlockEntity.teleportTick(end, gatewayPos, gatewayState, gateway);
            helper.assertTrue(pearl.isRemoved(), "Vanilla gateway did not consume the pearl");
            helper.assertTrue(player.blockPosition().equals(exit),
                    "Vanilla gateway did not move the owner to the exit, was " + player.blockPosition());
            helper.assertTrue(player.getPersistentData().getInt(COUNT_KEY) == 0,
                    "Spawn must be deferred to the server tick, not run inside the gateway");

            helper.runAfterDelay(5, () -> {
                int count = player.getPersistentData().getInt(COUNT_KEY);
                List<SoulEndermite> mites = end.getEntitiesOfClass(SoulEndermite.class, new AABB(exit).inflate(8));
                int newMites = mites.size() - mitesBefore;
                cleanup(end, player, mites, gatewayPos, exit, new BlockPos(2000, 200, 2000));
                helper.assertTrue(count == 1, "Expected exactly one counted gateway pearl, got " + count);
                helper.assertTrue(newMites == 1, "Expected exactly one new Soul Endermite at the exit, got " + newMites);
                helper.succeed();
            });
        });
    }

    @GameTest(template = "umr_combat_empty", timeoutTicks = 100)
    public static void endPearlDiscardedWithoutGatewaySpawnsNothing(GameTestHelper helper) {
        ServerLevel end = end(helper);
        BlockPos stand = new BlockPos(3000, 201, 3000);
        forceChunk(end, stand, true);
        platform(end, stand.below(), Blocks.OBSIDIAN);

        ServerPlayer player = mockPlayerInEnd(helper, end);
        player.teleportTo(end, stand.getX() + 0.5, stand.getY(), stand.getZ() + 0.5, 0F, 0F);
        helper.assertTrue(player.level() == end, "Mock player did not reach the End");

        whenEntityTicking(helper, end, stand, 60, () -> {
            int mitesBefore = end.getEntitiesOfClass(SoulEndermite.class, new AABB(stand).inflate(40)).size();
            ThrownEnderpearl pearl = new ThrownEnderpearl(end, player);
            pearl.moveTo(stand.getX() + 0.5, stand.getY() + 4, stand.getZ() + 0.5, 0F, 0F);
            pearl.setNoGravity(true);
            helper.assertTrue(end.addFreshEntity(pearl), "Pearl was not added to the End");
            // Same removal as falling into the void (Entity.onBelowWorld -> discard): no gateway, no EnderPearl event.
            pearl.discard();

            helper.runAfterDelay(5, () -> {
                int count = player.getPersistentData().getInt(COUNT_KEY);
                List<SoulEndermite> mites = end.getEntitiesOfClass(SoulEndermite.class, new AABB(stand).inflate(40));
                int miteCount = mites.size() - mitesBefore;
                cleanup(end, player, mites, null, stand, null);
                helper.assertTrue(count == 0, "A non-gateway End pearl was counted as gateway pearl: " + count);
                helper.assertTrue(miteCount == 0, "A non-gateway End pearl spawned " + miteCount + " Soul Endermite(s)");
                helper.succeed();
            });
        });
    }

    private static void whenEntityTicking(GameTestHelper helper, ServerLevel level, BlockPos pos, int ticksLeft, Runnable action) {
        if (level.isPositionEntityTicking(pos)) {
            action.run();
        } else {
            helper.assertTrue(ticksLeft > 0, "End chunk at " + pos + " never became entity-ticking");
            helper.runAfterDelay(1, () -> whenEntityTicking(helper, level, pos, ticksLeft - 1, action));
        }
    }

    /** Like GameTestHelper.makeMockServerPlayerInLevel, but with an EmbeddedChannel so dimension changes can send packets. */
    private static ServerPlayer mockPlayerInEnd(GameTestHelper helper, ServerLevel end) {
        ServerPlayer player = new ServerPlayer(end.getServer(), helper.getLevel(),
                new GameProfile(UUID.randomUUID(), "umr-gateway-mock")) {
            @Override public boolean isSpectator() { return false; }
            @Override public boolean isCreative() { return true; }
        };
        Connection connection = new Connection(PacketFlow.SERVERBOUND);
        new EmbeddedChannel(connection);
        end.getServer().getPlayerList().placeNewPlayer(connection, player);
        player.getAbilities().invulnerable = true;
        return player;
    }

    private static ServerLevel end(GameTestHelper helper) {
        ServerLevel end = helper.getLevel().getServer().getLevel(Level.END);
        helper.assertTrue(end != null, "GameTest server has no End level");
        return end;
    }

    private static void forceChunk(ServerLevel level, BlockPos pos, boolean forced) {
        ChunkPos chunk = new ChunkPos(pos);
        level.setChunkForced(chunk.x, chunk.z, forced);
    }

    private static void platform(ServerLevel level, BlockPos center, net.minecraft.world.level.block.Block block) {
        for (int dx = -2; dx <= 2; dx++) for (int dz = -2; dz <= 2; dz++) {
            level.setBlock(center.offset(dx, 0, dz), block.defaultBlockState(), 3);
        }
    }

    private static void cleanup(ServerLevel end, ServerPlayer player, List<SoulEndermite> mites,
                                BlockPos gateway, BlockPos exit, BlockPos start) {
        mites.forEach(SoulEndermite::discard);
        end.getServer().getPlayerList().remove(player);
        if (gateway != null) end.setBlock(gateway, Blocks.AIR.defaultBlockState(), 3);
        platform(end, exit.below(), Blocks.AIR);
        if (start != null) platform(end, start, Blocks.AIR);
        forceChunk(end, exit, false);
    }
}
