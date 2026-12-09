package net.mysith.silverfish;

import com.Momik.usless_mobs.registry.ModEntities;
import com.Momik.usless_mobs.registry.ModItems;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerBossEvent;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.world.BossEvent;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.ai.attributes.AttributeSupplier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.monster.Silverfish;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.AABB;

/**
 * Silberfisch-Königin: the mother of the corrupted brood, called with the Verderbter Lockruf. A crowned, much larger
 * Corrupted Silverfish with a boss bar; every few seconds she hatches brood (up to six around her) and her death
 * always leaves 6 to 9 corrupted shards (her bite also weakens): the plannable source next to the 12 % drop of ordinary corrupted silverfish.
 */
public class CorruptedSilverfishQueenEntity extends CorruptedSilverfishEntity {
    public static final float SCALE = 2.4F;
    public static final int BROOD_CAP = 6;
    public static final int MIN_SHARDS = 9;
    public static final int BROOD_INTERVAL_TICKS = 120;

    private final ServerBossEvent bossEvent = new ServerBossEvent(
            Component.translatable("entity.usless_mobs.corrupted_silverfish_queen"),
            BossEvent.BossBarColor.PURPLE, BossEvent.BossBarOverlay.NOTCHED_6);
    private int broodCooldown = 60;

    public CorruptedSilverfishQueenEntity(EntityType<? extends Silverfish> type, Level level) {
        super(type, level);
        this.xpReward = 60;
    }

    public static AttributeSupplier.Builder createQueenAttributes() {
        return CorruptedSilverfishEntity.createAttributes()
                .add(Attributes.MAX_HEALTH, 90.0D)
                .add(Attributes.ATTACK_DAMAGE, 7.0D)
                .add(Attributes.MOVEMENT_SPEED, 0.27D)
                .add(Attributes.ARMOR, 6.0D)
                .add(Attributes.KNOCKBACK_RESISTANCE, 0.6D)
                .add(Attributes.FOLLOW_RANGE, 32.0D);
    }

    @Override
    protected AABB makeBoundingBox() {
        double half = BODY_WIDTH * SCALE / 2.0D;
        return new AABB(getX() - half, getY(), getZ() - half, getX() + half, getY() + BODY_HEIGHT * SCALE, getZ() + half);
    }

    @Override
    public Component getTypeName() {
        return Component.translatable("entity.usless_mobs.corrupted_silverfish_queen");
    }

    @Override
    public void aiStep() {
        super.aiStep();
        if (this.level() instanceof ServerLevel level && this.isAlive()) {
            this.bossEvent.setProgress(this.getHealth() / this.getMaxHealth());
            if (this.getTarget() != null && --this.broodCooldown <= 0) {
                this.broodCooldown = BROOD_INTERVAL_TICKS;
                hatchBrood(level);
            }
        }
    }

    /** Two corrupted silverfish hatch at her side, while fewer than {@link #BROOD_CAP} are around. */
    public int hatchBrood(ServerLevel level) {
        int around = level.getEntitiesOfClass(CorruptedSilverfishEntity.class, this.getBoundingBox().inflate(12.0D),
                e -> e != this && e.isAlive() && !(e instanceof CorruptedSilverfishQueenEntity)).size();
        int hatched = 0;
        for (int i = 0; i < 2 && around + hatched < BROOD_CAP; i++) {
            CorruptedSilverfishEntity brood = ModEntities.CORRUPTED_SILVERFISH.get().create(level);
            if (brood == null) {
                continue;
            }
            double angle = this.random.nextDouble() * Math.PI * 2.0D;
            brood.moveTo(this.getX() + Math.cos(angle) * 1.6D, this.getY(), this.getZ() + Math.sin(angle) * 1.6D,
                    this.random.nextFloat() * 360.0F, 0.0F);
            brood.setTarget(this.getTarget());
            brood.getPersistentData().putBoolean(CorruptedSilverfishEntity.BROOD_TAG, true);
            if (level.addFreshEntity(brood)) {
                hatched++;
                level.sendParticles(ParticleTypes.SCULK_SOUL, brood.getX(), brood.getY() + 0.3D, brood.getZ(), 6, 0.2D, 0.2D, 0.2D, 0.02D);
            }
        }
        if (hatched > 0) {
            this.playSound(SoundEvents.SILVERFISH_AMBIENT, 1.6F, 0.6F);
        }
        return hatched;
    }

    /** The queen's bite: on top of the brood's crystal attack it saps the target's strength (Weakness I, 4 s). */
    @Override
    public boolean doHurtTarget(net.minecraft.world.entity.Entity target) {
        boolean hit = super.doHurtTarget(target);
        if (hit && target instanceof net.minecraft.world.entity.LivingEntity living) {
            living.addEffect(new net.minecraft.world.effect.MobEffectInstance(net.minecraft.world.effect.MobEffects.WEAKNESS, 80, 0));
        }
        return hit;
    }

    @Override
    protected void dropCustomDeathLoot(DamageSource source, int looting, boolean recentlyHit) {
        super.dropCustomDeathLoot(source, looting, recentlyHit);
        int safeLooting = Math.min(5, Math.max(0, looting));
        // at least nine: one victory always pays for one Corrupted Crystal (recipe: 9 shards)
        this.spawnAtLocation(new ItemStack(ModItems.CORRUPTED_SHARD.get(), MIN_SHARDS + this.random.nextInt(3 + safeLooting)));
        this.spawnAtLocation(new ItemStack(ModItems.SILVER_DUST.get(), 4 + this.random.nextInt(4)));
    }

    @Override
    public void startSeenByPlayer(ServerPlayer player) {
        super.startSeenByPlayer(player);
        this.bossEvent.addPlayer(player);
    }

    @Override
    public void stopSeenByPlayer(ServerPlayer player) {
        super.stopSeenByPlayer(player);
        this.bossEvent.removePlayer(player);
    }

    @Override
    public boolean removeWhenFarAway(double distance) {
        return false;
    }
}
