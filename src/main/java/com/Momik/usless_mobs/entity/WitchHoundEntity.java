package com.Momik.usless_mobs.entity;

import com.Momik.usless_mobs.registry.ModSounds;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.animal.Wolf;
import net.minecraft.world.level.Level;

/** Hexenhund: the witch's hunting hound. Vanilla wolf behaviour and model, its own fur, eyes and voice. */
public final class WitchHoundEntity extends Wolf {
    public WitchHoundEntity(EntityType<? extends Wolf> type, Level level) {
        super(type, level);
    }

    @Override
    protected SoundEvent getAmbientSound() {
        return ModSounds.WITCH_HOUND_AMBIENT.get(); // a low growl, never the pet wolf's whine or pant
    }

    @Override
    protected SoundEvent getHurtSound(DamageSource source) {
        return ModSounds.WITCH_HOUND_HURT.get();
    }

    @Override
    protected SoundEvent getDeathSound() {
        return ModSounds.WITCH_HOUND_DEATH.get();
    }
}
