package com.Momik.usless_mobs.entity;

import com.Momik.usless_mobs.registry.ModSounds;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.animal.Rabbit;
import net.minecraft.world.level.Level;

/** Hexenhasen-Köder: the rabbit illusion the Witch of Life leaves behind when she slips away. */
public final class WitchDecoyEntity extends Rabbit {
    public WitchDecoyEntity(EntityType<? extends Rabbit> type, Level level) {
        super(type, level);
    }

    @Override
    protected SoundEvent getAmbientSound() {
        return ModSounds.WITCH_DECOY_AMBIENT.get();
    }

    @Override
    protected SoundEvent getHurtSound(DamageSource source) {
        return ModSounds.WITCH_DECOY_DEATH.get(); // an illusion has no pain: any hit pops it
    }

    @Override
    protected SoundEvent getDeathSound() {
        return ModSounds.WITCH_DECOY_DEATH.get();
    }

    @Override
    protected SoundEvent getJumpSound() {
        return ModSounds.WITCH_DECOY_AMBIENT.get();
    }
}
