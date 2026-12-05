package com.Momik.usless_mobs.gametest;

import com.mojang.authlib.GameProfile;
import net.minecraft.gametest.framework.GameTestHelper;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.level.GameType;
import net.minecraft.world.phys.Vec3;
import net.minecraftforge.common.util.FakePlayer;
import net.minecraftforge.common.util.FakePlayerFactory;

import java.util.UUID;

/**
 * Server players for GameTests. GameTestHelper#makeMockServerPlayerInLevel cannot be used under Forge (its mock
 * connection has no netty channel); Forge's FakePlayer is a real ServerPlayer with a no-op connection. Every call
 * gets a fresh profile, so inventories and effects never leak between tests.
 */
final class TestPlayers {
    private TestPlayers() {
    }

    static ServerPlayer survival(GameTestHelper helper) {
        return setUp(helper, FakePlayerFactory.get(helper.getLevel(), new GameProfile(UUID.randomUUID(), "umr_test")));
    }

    /**
     * A player that really takes damage: Forge's FakePlayer is invulnerable to every source and a fresh ServerPlayer
     * has 60 ticks of spawn protection (ServerPlayer#spawnInvulnerableTime, SRG f_8921_); both are switched off.
     */
    static ServerPlayer vulnerable(GameTestHelper helper) {
        FakePlayer player = new FakePlayer(helper.getLevel(), new GameProfile(UUID.randomUUID(), "umr_test_vulnerable")) {
            @Override
            public boolean isInvulnerableTo(net.minecraft.world.damagesource.DamageSource source) {
                return false;
            }
        };
        net.minecraftforge.fml.util.ObfuscationReflectionHelper.setPrivateValue(ServerPlayer.class, player, 0, "f_8921_");
        return setUp(helper, player);
    }

    private static ServerPlayer setUp(GameTestHelper helper, FakePlayer player) {
        player.setGameMode(GameType.SURVIVAL);
        player.setHealth(player.getMaxHealth());
        player.removeAllEffects();
        Vec3 p = helper.absoluteVec(new Vec3(1.5, 1, 1.5));
        player.moveTo(p.x, p.y, p.z, 0.0F, 0.0F);
        return player;
    }
}
