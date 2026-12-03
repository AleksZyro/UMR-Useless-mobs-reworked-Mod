package com.Momik.usless_mobs.gametest;

import com.Momik.usless_mobs.item.UpgradedSlimeCoreSwordItem;
import com.Momik.usless_mobs.registry.ModItems;
import net.minecraft.gametest.framework.GameTest;
import net.minecraft.gametest.framework.GameTestHelper;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.monster.Zombie;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.phys.Vec3;
import net.minecraftforge.gametest.GameTestHolder;
import net.minecraftforge.gametest.PrefixGameTestTemplate;

/**
 * The Balanced Excalibur (jian) alternates yin and yang: the first hit is light and heals the wielder
 * (LIGHT_HEAL), the next is shadow and deals SHADOW_DAMAGE on top plus Weakness II, then light again.
 */
@GameTestHolder("usless_mobs")
@PrefixGameTestTemplate(false)
public final class BalanceJianGameTests {
    @GameTest(template = "umr_combat_empty", timeoutTicks = 40)
    public static void jianHitsAlternateLightAndShadow(GameTestHelper helper) {
        for (int x = 0; x < 8; x++) for (int z = 0; z < 8; z++) helper.setBlock(x, 0, z, Blocks.STONE);
        ServerPlayer player = TestPlayers.survival(helper);
        Zombie zombie = helper.spawn(EntityType.ZOMBIE, new Vec3(4.5, 1, 4.5));
        zombie.setNoAi(true);
        ItemStack sword = new ItemStack(ModItems.BALANCE_SLIME_CORE_SWORD.get());
        UpgradedSlimeCoreSwordItem item = (UpgradedSlimeCoreSwordItem) sword.getItem();
        helper.assertFalse(UpgradedSlimeCoreSwordItem.nextIsShadow(sword), "a new jian starts with light");

        player.setHealth(10.0F);
        float zombieBefore = zombie.getHealth();
        item.hurtEnemy(sword, zombie, player);
        helper.assertTrue(Math.abs(player.getHealth() - (10.0F + UpgradedSlimeCoreSwordItem.LIGHT_HEAL)) < 0.01F,
                "light hit must heal the wielder, health " + player.getHealth());
        helper.assertTrue(zombie.getHealth() == zombieBefore, "light hit must not add damage");
        helper.assertTrue(UpgradedSlimeCoreSwordItem.nextIsShadow(sword), "after light comes shadow");

        float healthBefore = player.getHealth();
        item.hurtEnemy(sword, zombie, player);
        helper.assertTrue(Math.abs(zombie.getHealth() - (zombieBefore - UpgradedSlimeCoreSwordItem.SHADOW_DAMAGE)) < 0.01F,
                "shadow hit must deal its bonus, zombie health " + zombie.getHealth());
        helper.assertTrue(zombie.hasEffect(MobEffects.WEAKNESS) && zombie.getEffect(MobEffects.WEAKNESS).getAmplifier() == 1,
                "shadow hit must give Weakness II");
        helper.assertTrue(player.getHealth() == healthBefore, "shadow hit must not heal");
        helper.assertFalse(UpgradedSlimeCoreSwordItem.nextIsShadow(sword), "after shadow comes light again");
        helper.succeed();
    }
}
