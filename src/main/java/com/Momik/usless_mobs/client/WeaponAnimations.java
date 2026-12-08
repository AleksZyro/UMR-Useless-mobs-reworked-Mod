package com.Momik.usless_mobs.client;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.math.Axis;
import net.minecraft.client.model.HumanoidModel;
import net.minecraft.client.model.geom.ModelPart;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.HumanoidArm;
import org.joml.Matrix3f;
import org.joml.Vector3f;

/**
 * Own swing motions and arm poses for the heavy UMR weapons (client only). Swords keep the vanilla swing (a quick
 * diagonal cut that fits a blade); the scythes reap in a wide horizontal arc and the battle axe chops from above.
 * Used from the items' IClientItemExtensions (applyForgeHandTransform for first person, getArmPose for third person).
 */
public final class WeaponAnimations {
    private WeaponAnimations() {}

    /** Loads this class (and with it the two arm poses) during client setup, before the first render. */
    public static void init() {
        if (SCYTHE_POSE == null || AXE_POSE == null) {
            throw new IllegalStateException("weapon arm poses missing");
        }
    }

    /**
     * Both hands on the staff. The weapon hand holds the grip low in front of the hip; the scythe's third-person item
     * transform (tools/item_art/build_scythes.py HANDS) is solved so the grip sits exactly in that fist and the staff
     * runs diagonally across the body. The other arm is then aimed at the staff every frame (see {@link #graspStaff}),
     * so it stays on the shaft at rest, while charging and through the whole reaping swing.
     */
    public static final HumanoidModel.ArmPose SCYTHE_POSE = HumanoidModel.ArmPose.create("USLESS_MOBS_SCYTHE", true,
            (model, entity, arm) -> {
                boolean right = arm == HumanoidArm.RIGHT;
                ModelPart lead = right ? model.rightArm : model.leftArm;
                ModelPart support = right ? model.leftArm : model.rightArm;
                float side = right ? 1.0F : -1.0F;
                lead.xRot = -0.35F + model.head.xRot * 0.2F;
                lead.yRot = -0.18F * side;
                lead.zRot = 0.0F;
                if (entity.isUsingItem()) {
                    charge(model, entity, lead, side);
                } else {
                    reap(model, lead, side);
                }
                graspStaff(model, lead, support, side);
            });

    /** Ticks until a scythe charge is full. */
    public static final float SCYTHE_FULL_CHARGE = net.mysith.item.ScytheItem.TIER_3_TICKS;

    /** Staff direction (grip towards the head) in the right arm's space, from the scythe's third-person transform. */
    private static final Vector3f STAFF_DIR = new Vector3f(0.42337F, -0.77329F, -0.47199F).normalize();
    /** Where a right hand holds an item, in arm space (px): ItemInHandLayer's offset. Left hand: x mirrored. */
    private static final Vector3f GRIP = new Vector3f(-1.0F, 10.0F, -2.0F);

    /**
     * Aims the support arm so that its hand lies on the staff held by the lead arm (two-handed grip). Works in the
     * right-handed frame; a left-handed pose is mirrored in and out. The hand goes to the point of the staff at arm's
     * length from the shoulder, the one nearer the weapon hand; if the staff is out of reach the arm points at it.
     */
    private static void graspStaff(HumanoidModel<?> model, ModelPart lead, ModelPart support, float side) {
        float armY = model.crouching ? 5.2F : 2.0F;
        Matrix3f leadRot = new Matrix3f().rotationZYX(lead.zRot * side, lead.yRot * side, lead.xRot);
        Vector3f hand = leadRot.transform(new Vector3f(GRIP)).add(lead.x * side, armY, lead.z);
        Vector3f dir = leadRot.transform(new Vector3f(STAFF_DIR)).normalize();
        Vector3f shoulder = new Vector3f(support.x * side, armY, support.z);
        Vector3f g = new Vector3f(-GRIP.x, GRIP.y, GRIP.z);   // the support hand is the other (mirrored) hand
        float reach = g.length();
        Vector3f w = new Vector3f(hand).sub(shoulder);
        float b = w.dot(dir);
        float disc = b * b - (w.dot(w) - reach * reach);
        float s;
        if (disc >= 0.0F) {
            float root = Mth.sqrt(disc);
            s = -b - root > 2.0F ? -b - root : -b + root;
        } else {
            s = -b;
        }
        Vector3f d = new Vector3f(dir).mul(s).add(hand).sub(shoulder).normalize(reach);
        // Solve Ry(yRot) * Rx(xRot) * g = d.
        float r = Mth.sqrt(g.y * g.y + g.z * g.z);
        float phi = (float) Math.atan2(g.z, g.y);
        float base = (float) Math.acos(Mth.clamp(d.y / r, -1.0F, 1.0F));
        float bestX = 0.0F;
        float bestY = 0.0F;
        float bestCost = Float.MAX_VALUE;
        for (int sign = -1; sign <= 1; sign += 2) {
            float x = Mth.wrapDegrees((sign * base - phi) * Mth.RAD_TO_DEG) * Mth.DEG_TO_RAD;
            float z = g.y * Mth.sin(x) + g.z * Mth.cos(x);
            float y = (float) (Math.atan2(d.x, d.z) - Math.atan2(g.x, z));
            y = Mth.wrapDegrees(y * Mth.RAD_TO_DEG) * Mth.DEG_TO_RAD;
            float cost = Math.abs(x) + Math.abs(y);
            if (cost < bestCost) {
                bestCost = cost;
                bestX = x;
                bestY = y;
            }
        }
        support.xRot = bestX;
        support.yRot = bestY * side;
        support.zRot = 0.0F;
    }

    /** Turns the torso by twist (radians, signed) and moves the shoulders with it, as vanilla's swing does. */
    private static void turnTorso(HumanoidModel<?> model, float twist) {
        model.body.yRot = twist;
        model.rightArm.z = Mth.sin(twist) * 5.0F;
        model.rightArm.x = -Mth.cos(twist) * 5.0F;
        model.leftArm.z = -Mth.sin(twist) * 5.0F;
        model.leftArm.x = Mth.cos(twist) * 5.0F;
    }

    /**
     * Third-person charge: the reaper winds up to the weapon side while the charge grows (torso turned, staff drawn
     * back and raised), and at full charge holds it with a slight tremble. Releasing plays the reap from there.
     */
    private static void charge(HumanoidModel<?> model, net.minecraft.world.entity.LivingEntity entity, ModelPart lead,
                               float side) {
        float p = ease(Math.min(1.0F, entity.getTicksUsingItem() / SCYTHE_FULL_CHARGE));
        float tremble = p >= 1.0F ? Mth.sin(entity.tickCount * 1.7F) * 0.04F : 0.0F;
        float twist = side * (0.7F * p + tremble);
        turnTorso(model, twist * 0.6F);
        lead.yRot += twist;
        lead.xRot -= 0.45F * p;
        model.attackTime = 0.0F;
    }

    /**
     * Third-person reaping swing: the torso winds up to the weapon side, then turns through to the other side while
     * the staff sweeps flat across in front of the body (the support hand follows on the shaft). Afterwards attackTime
     * is cleared for this frame, so vanilla's overhead sword swing (setupAttackAnimation runs after the arm pose) does
     * not flip the scythe over the head. The renderer sets attackTime again every frame.
     */
    private static void reap(HumanoidModel<?> model, ModelPart lead, float side) {
        float t = model.attackTime;
        if (t <= 0.0F) return;
        float twist;
        if (t < 0.25F) twist = ease(t / 0.25F) * 0.6F;                               // wind-up to the weapon side
        else if (t < 0.7F) twist = 0.6F - ease((t - 0.25F) / 0.45F) * 1.5F;          // the cut, through to the other side
        else twist = -0.9F * (1.0F - ease((t - 0.7F) / 0.3F));                        // settle back
        twist *= side;
        float lift = Mth.sin(t * Mth.PI);
        turnTorso(model, twist * 0.55F);
        lead.yRot += twist;
        lead.xRot -= 0.5F * lift;
        model.attackTime = 0.0F;
    }

    /** The battle axe rests on the shoulder with both hands on the haft. */
    public static final HumanoidModel.ArmPose AXE_POSE = HumanoidModel.ArmPose.create("USLESS_MOBS_BATTLE_AXE", true,
            (model, entity, arm) -> {
                boolean right = arm == HumanoidArm.RIGHT;
                var lead = right ? model.rightArm : model.leftArm;
                var support = right ? model.leftArm : model.rightArm;
                float side = right ? 1.0F : -1.0F;
                lead.xRot = -0.75F;
                lead.yRot = -0.1F * side;
                support.xRot = -0.95F;
                support.yRot = 0.45F * side;
            });

    private static float ease(float t) {
        return t * t * (3.0F - 2.0F * t);
    }

    /** Vanilla's resting hand position (ItemInHandRenderer#applyItemArmTransform). */
    private static void base(PoseStack pose, HumanoidArm arm, float equip) {
        float side = arm == HumanoidArm.RIGHT ? 1.0F : -1.0F;
        pose.translate(side * 0.56F, -0.52F + equip * -0.6F, -0.72F);
    }

    /**
     * Scythe, first person: a wide reaping arc. The blade is drawn back to the outside, then sweeps across in front of
     * the player to the other side, the body leaning into it; it settles back at the end.
     */
    public static boolean scythe(PoseStack pose, HumanoidArm arm, float equip, float swing) {
        base(pose, arm, equip);
        if (swing > 0.0F) {
            float side = arm == HumanoidArm.RIGHT ? 1.0F : -1.0F;
            float arc = Mth.sin(swing * Mth.PI);
            // Continuous from the rest pose (0 at swing 0 and 1): short wind-up outwards, the cut across, settle back.
            float yaw;
            float dx;
            if (swing < 0.2F) {
                float p = ease(swing / 0.2F);
                yaw = 25.0F * p;
                dx = 0.1F * p;
            } else if (swing < 0.65F) {
                float p = ease((swing - 0.2F) / 0.45F);
                yaw = 25.0F - 105.0F * p;
                dx = 0.1F - 0.55F * p;
            } else {
                float p = ease((swing - 0.65F) / 0.35F);
                yaw = -80.0F * (1.0F - p);
                dx = -0.45F * (1.0F - p);
            }
            pose.translate(side * dx, -0.1F * arc, -0.15F * arc);
            pose.mulPose(Axis.YP.rotationDegrees(side * yaw));
            pose.mulPose(Axis.ZP.rotationDegrees(side * -20.0F * arc));
        }
        return true;
    }

    /**
     * Scythe charge, first person: the blade is drawn back to the outside and raised a little as the charge grows
     * (the same direction as the swing's wind-up), and trembles slightly once fully charged.
     */
    public static boolean scytheCharge(PoseStack pose, HumanoidArm arm, float equip, float charge, float time) {
        base(pose, arm, equip);
        float side = arm == HumanoidArm.RIGHT ? 1.0F : -1.0F;
        float p = ease(Math.min(1.0F, charge));
        float tremble = charge >= 1.0F ? Mth.sin(time * 1.7F) * 1.2F : 0.0F;
        pose.translate(side * 0.12F * p, 0.06F * p, 0.08F * p);
        pose.mulPose(Axis.YP.rotationDegrees(side * (30.0F * p + tremble)));
        pose.mulPose(Axis.ZP.rotationDegrees(side * -12.0F * p));
        return true;
    }

    /** Battle axe, first person: lifted over the shoulder, then chopped down in front. */
    public static boolean battleAxe(PoseStack pose, HumanoidArm arm, float equip, float swing) {
        base(pose, arm, equip);
        if (swing > 0.0F) {
            float side = arm == HumanoidArm.RIGHT ? 1.0F : -1.0F;
            float lift = swing < 0.3F ? ease(swing / 0.3F) : 1.0F - ease((swing - 0.3F) / 0.7F) * 1.6F;   // up, then past
            pose.translate(side * -0.1F * Mth.sin(swing * Mth.PI), 0.25F * lift, 0.0F);
            pose.mulPose(Axis.XP.rotationDegrees(45.0F * lift));
            pose.mulPose(Axis.ZP.rotationDegrees(side * 10.0F * Mth.sin(swing * Mth.PI)));
        }
        return true;
    }
}
