package com.Momik.usless_mobs.gametest;

import com.Momik.usless_mobs.item.WeaponFx;
import net.minecraft.gametest.framework.GameTest;
import net.minecraft.gametest.framework.GameTestHelper;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.monster.Zombie;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.phys.Vec3;
import net.minecraftforge.gametest.GameTestHolder;
import net.minecraftforge.gametest.PrefixGameTestTemplate;
import net.minecraftforge.registries.ForgeRegistries;

/**
 * Every UMR weapon (blades, battle axe, path axes, scythes) really hits: a melee attack by a player holding it
 * hurts a zombie, its swing hook never cancels the swing (the feedback must not swallow the attack), and it has its
 * own swing and hit sound.
 */
@GameTestHolder("usless_mobs")
@PrefixGameTestTemplate(false)
public final class WeaponCheckGameTests {
    private static final String[] SCYTHES = {"sith_scythe", "voidbound_scythe", "celestial_scythe", "living_scythe", "balance_scythe"};

    @GameTest(template = "umr_combat_empty", timeoutTicks = 60)
    public static void everyWeaponHitsAndKeepsItsSwing(GameTestHelper helper) {
        java.util.List<String> ids = new java.util.ArrayList<>(WeaponFx.weaponIds());
        java.util.List<String> failures = new java.util.ArrayList<>();
        for (String scythe : SCYTHES) {
            if (!ids.contains(scythe)) {
                failures.add(scythe + ": no own weapon sounds");
            }
        }
        for (String id : ids) {
            if (com.Momik.usless_mobs.registry.ModSounds.weaponSwing(id) == null || com.Momik.usless_mobs.registry.ModSounds.weaponHit(id) == null) {
                failures.add(id + ": swing or hit sound missing");
            }
            Item item = ForgeRegistries.ITEMS.getValue(new ResourceLocation("usless_mobs", id));
            if (item == null || item == net.minecraft.world.item.Items.AIR) {
                failures.add(id + ": not registered");
                continue;
            }
            ServerPlayer player = TestPlayers.survival(helper);
            ItemStack stack = new ItemStack(item);
            player.setItemInHand(InteractionHand.MAIN_HAND, stack);
            player.getAttributes().addTransientAttributeModifiers(stack.getAttributeModifiers(net.minecraft.world.entity.EquipmentSlot.MAINHAND));
            if (stack.onEntitySwing(player)) {
                failures.add(id + ": the swing hook cancels the swing");
            }
            Zombie zombie = helper.spawn(EntityType.ZOMBIE, new Vec3(2.5, 1, 1.5));
            zombie.setNoAi(true);
            float before = zombie.getHealth();
            // a fresh test player has a full attack charge
            player.attack(zombie);
            if (!(zombie.getHealth() < before || zombie.isDeadOrDying())) {
                failures.add(id + ": no damage (" + before + " -> " + zombie.getHealth() + ")");
            }
            zombie.discard();
        }
        helper.assertTrue(failures.isEmpty(), "weapons: " + failures);
        helper.succeed();
    }
}
