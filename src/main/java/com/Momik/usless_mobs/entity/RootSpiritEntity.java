package com.Momik.usless_mobs.entity;

import com.Momik.usless_mobs.registry.ModSounds;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.monster.Vex;
import net.minecraft.world.level.Level;

/**
 * Wurzelgeist: the spirit the Living Warden and the Witch of Life call up. Vanilla vex behaviour and
 * model (it flies through walls and charges), dressed as a root spirit with its own creaking voice and
 * a trail of moss spores.
 */
public final class RootSpiritEntity extends Vex {
    public RootSpiritEntity(EntityType<? extends Vex> type, Level level) {
        super(type, level);
    }

    @Override
    public void aiStep() {
        super.aiStep();
        if (this.level().isClientSide && this.random.nextFloat() < (this.isCharging() ? 0.6F : 0.12F)) {
            this.level().addParticle(net.mysith.registry.ModParticles.MOSS_SPORE.get(),
                    this.getRandomX(0.4D), this.getRandomY(), this.getRandomZ(0.4D), 0.0D, -0.01D, 0.0D);
        }
    }

    @Override
    public void playSound(SoundEvent sound, float volume, float pitch) {
        // the vanilla charge goal plays the vex charge sound directly; a root spirit creaks instead
        super.playSound(sound == SoundEvents.VEX_CHARGE ? ModSounds.ROOT_SPIRIT_CHARGE.get() : sound, volume, pitch);
    }

    @Override
    protected SoundEvent getAmbientSound() {
        return ModSounds.ROOT_SPIRIT_AMBIENT.get();
    }

    @Override
    protected SoundEvent getHurtSound(DamageSource source) {
        return ModSounds.ROOT_SPIRIT_HURT.get();
    }

    @Override
    protected SoundEvent getDeathSound() {
        return ModSounds.ROOT_SPIRIT_DEATH.get();
    }
}
