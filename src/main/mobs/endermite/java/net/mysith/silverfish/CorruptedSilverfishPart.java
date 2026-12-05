package net.mysith.silverfish;

import net.minecraft.nbt.CompoundTag;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityDimensions;
import net.minecraft.world.entity.Pose;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.phys.AABB;
import net.minecraftforge.entity.PartEntity;

import javax.annotation.Nullable;

final class CorruptedSilverfishPart extends PartEntity<CorruptedSilverfishEntity> {
    private final String name;
    private final EntityDimensions dimensions;

    CorruptedSilverfishPart(CorruptedSilverfishEntity parent, String name, float width, float height) {
        super(parent);
        this.name = name;
        this.dimensions = EntityDimensions.scalable(width, height);
        this.refreshDimensions();
    }

    @Override
    protected void defineSynchedData() {
    }

    @Override
    protected void readAdditionalSaveData(CompoundTag tag) {
    }

    @Override
    protected void addAdditionalSaveData(CompoundTag tag) {
    }

    @Override
    public boolean isPickable() {
        return this.getParent().isAlive() && !this.getParent().isRemoved();
    }

    @Override
    protected AABB makeBoundingBox() {
        if (this.dimensions == null) return super.makeBoundingBox();
        double yaw = Math.toRadians(this.getParent().yBodyRot);
        double half = this.dimensions.width * (Math.abs(Math.cos(yaw)) + Math.abs(Math.sin(yaw))) / 2;
        return new AABB(getX() - half, getY(), getZ() - half,
                getX() + half, getY() + this.dimensions.height, getZ() + half);
    }

    @Override
    public boolean is(Entity entity) {
        return this == entity || this.getParent() == entity;
    }

    @Override
    public boolean hurt(DamageSource source, float amount) {
        if (this.isInvulnerableTo(source)) {
            return false;
        }
        return this.getParent().hurtFromPart(this, source, amount);
    }

    @Override
    public EntityDimensions getDimensions(Pose pose) {
        return this.dimensions;
    }

    @Override
    public boolean shouldBeSaved() {
        return false;
    }

    @Nullable
    @Override
    public ItemStack getPickResult() {
        return this.getParent().getPickResult();
    }

    @Override
    public String toString() {
        return "CorruptedSilverfishPart[" + this.name + "]";
    }
}
