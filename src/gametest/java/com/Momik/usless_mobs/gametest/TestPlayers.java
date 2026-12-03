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
        FakePlayer player = FakePlayerFactory.get(helper.getLevel(), new GameProfile(UUID.randomUUID(), "umr_test"));
        player.setGameMode(GameType.SURVIVAL);
        player.setHealth(player.getMaxHealth());
        player.removeAllEffects();
        Vec3 p = helper.absoluteVec(new Vec3(1.5, 1, 1.5));
        player.moveTo(p.x, p.y, p.z, 0.0F, 0.0F);
        return player;
    }
}
