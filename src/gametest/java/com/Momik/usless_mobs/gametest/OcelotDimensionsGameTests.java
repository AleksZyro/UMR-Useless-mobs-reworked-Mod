package com.Momik.usless_mobs.gametest;

import com.Momik.usless_mobs.entity.LivingOcelotEntity;
import com.Momik.usless_mobs.registry.ModEntities;
import net.minecraft.gametest.framework.GameTest;
import net.minecraft.gametest.framework.GameTestHelper;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.SlabBlock;
import net.minecraft.world.level.block.state.properties.SlabType;
import net.minecraft.world.phys.Vec3;
import net.minecraftforge.gametest.GameTestHolder;
import net.minecraftforge.gametest.PrefixGameTestTemplate;

@GameTestHolder("usless_mobs")
@PrefixGameTestTemplate(false)
public final class OcelotDimensionsGameTests {
    @GameTest(template="umr_combat_empty",timeoutTicks=45)
    public static void scratchDimensionsRestore(GameTestHelper helper) { run(helper,false); }

    @GameTest(template="umr_combat_empty",timeoutTicks=45)
    public static void lowCeilingKeepsBite(GameTestHelper helper) { run(helper,true); }

    @GameTest(template="umr_combat_empty",timeoutTicks=35)
    public static void biteDimensionsRestore(GameTestHelper helper) { bite(helper,false); }

    @GameTest(template="umr_combat_empty",timeoutTicks=35)
    public static void tightWallRejectsBiteGrowth(GameTestHelper helper) { bite(helper,true); }

    private static void bite(GameTestHelper helper,boolean tightWall) {
        for (int x=0;x<8;x++) for (int z=0;z<8;z++) helper.setBlock(x,0,z,Blocks.STONE);
        double x=tightWall?4.14:3.5;
        LivingOcelotEntity cat=helper.spawn(ModEntities.LIVING_OCELOT.get(),new Vec3(x,1,3.5));
        cat.setNoAi(true);
        var target=helper.spawn(EntityType.CHICKEN,new Vec3(x,1,2.4));
        target.setNoAi(true);
        target.getAttribute(Attributes.MAX_HEALTH).setBaseValue(100);
        target.getAttribute(Attributes.KNOCKBACK_RESISTANCE).setBaseValue(1);
        target.setHealth(100);
        boolean nativeMode="entity_state".equals(System.getProperty("umr.qa.geckoAttack"));
        boolean blocked=nativeMode&&tightWall;
        if (tightWall) helper.setBlock(5,1,3,Blocks.STONE);
        helper.runAtTickTime(5,()->{
            helper.assertTrue(!cat.level().getBlockCollisions(cat,cat.getBoundingBox()).iterator().hasNext(),"Resting cat already intersects wall");
            Vec3 before=cat.position();
            helper.assertTrue(cat.startPounceBite(target)!=blocked,"Wrong bite growth decision");
            float width=nativeMode&&!blocked?1.75F:1.70F;
            helper.assertTrue(Math.abs(cat.getBbWidth()-width)<.001,"Wrong bite width");
            helper.assertTrue(Math.abs(cat.getBbHeight()-1.15F)<.001,"Bite changed standing height");
            helper.assertTrue(cat.position().distanceTo(before)<.001,"Growth displaced cat");
            helper.assertTrue(!cat.level().getBlockCollisions(cat,cat.getBoundingBox()).iterator().hasNext(),"Bite box clips wall");
            helper.assertTrue(cat.getActionState()==(blocked?LivingOcelotEntity.ACTION_IDLE:LivingOcelotEntity.ACTION_POUNCE_BITE),"Wrong bite state");
        });
        helper.runAtTickTime(25,()->{
            helper.assertTrue(cat.getActionState()==LivingOcelotEntity.ACTION_IDLE,"Bite did not finish");
            helper.assertTrue(Math.abs(cat.getBbWidth()-1.70F)<.001,"Bite width not restored");
            helper.assertTrue(Math.abs(target.getHealth()-(blocked?100:95))<.001,"Wrong bite damage");
            helper.assertTrue(cat.getAttackEffectEvents()==(blocked?0:1),"Wrong bite effect count");
            helper.succeed();
        });
    }

    private static void run(GameTestHelper helper, boolean ceiling) {
        for (int x=0;x<8;x++) for (int z=0;z<8;z++) helper.setBlock(x,0,z,Blocks.STONE);
        LivingOcelotEntity cat=helper.spawn(ModEntities.LIVING_OCELOT.get(),new Vec3(3.5,1,3.5));
        cat.setNoAi(true);
        var target=helper.spawn(EntityType.CHICKEN,new Vec3(3.5,1,2.4));
        target.setNoAi(true);
        target.getAttribute(Attributes.MAX_HEALTH).setBaseValue(100);
        target.getAttribute(Attributes.KNOCKBACK_RESISTANCE).setBaseValue(1);
        target.setHealth(100);
        boolean nativeMode="entity_state".equals(System.getProperty("umr.qa.geckoAttack"));
        if (ceiling) for (int x=2;x<=4;x++) for(int z=2;z<=4;z++)
            helper.setBlock(x,2,z,Blocks.STONE_SLAB.defaultBlockState().setValue(SlabBlock.TYPE,SlabType.TOP));
        helper.runAtTickTime(5,()->{
            helper.assertTrue(Math.abs(cat.getBbHeight()-1.15F)<.001,"Wrong resting height");
            Vec3 before=cat.position();
            helper.assertTrue(cat.startRearScratch(target),"Attack must start or use low-ceiling bite");
            boolean raised=nativeMode&&!ceiling;
            helper.assertTrue(Math.abs(cat.getBbHeight()-(raised?1.60F:1.15F))<.001,"Wrong attack height");
            helper.assertTrue(Math.abs(cat.getBbWidth()-(raised?1.85F:nativeMode?1.75F:1.70F))<.001,"Wrong attack width");
            helper.assertTrue(cat.position().distanceTo(before)<.01,"Dimensions displaced grounded cat");
            helper.assertTrue(cat.getActionState()==(nativeMode&&ceiling?LivingOcelotEntity.ACTION_POUNCE_BITE:LivingOcelotEntity.ACTION_REAR_SCRATCH),"Wrong attack choice");
        });
        helper.runAtTickTime(35,()->{
            helper.assertTrue(cat.getActionState()==LivingOcelotEntity.ACTION_IDLE,"Attack did not finish");
            helper.assertTrue(Math.abs(cat.getBbHeight()-1.15F)<.001,"Resting height not restored");
            helper.assertTrue(Math.abs(cat.getBbWidth()-1.70F)<.001,"Resting width not restored");
            helper.assertTrue(!cat.isInWall(),"Cat intersects ceiling");
            int expectedEffects=nativeMode&&ceiling?1:2;
            helper.assertTrue(cat.getAttackEffectEvents()==expectedEffects,"Wrong scratch effect count");
            helper.succeed();
        });
    }
}
