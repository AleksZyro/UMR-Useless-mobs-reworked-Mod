package com.Momik.usless_mobs.entity;

import net.minecraft.util.Mth;
import net.minecraft.world.entity.animal.Squid;
import net.minecraft.world.phys.Vec3;

/**
 * Body heading for the UMR squids. A real squid jets mantle first with the arms trailing, like the
 * vanilla squid; only a hunting squid swims arm crown first towards its prey. The UMR squid models
 * face -Z with head and arms (mantle behind), so a cruising or fleeing squid turns its body 180
 * degrees away from the swimming direction. Runs on both sides from synced state (motion and the
 * aggressive flag), so client and server agree.
 */
final class SquidHeading {
    private static final float TURN = 0.12F;

    private SquidHeading() {
    }

    /** Call right after {@code super.aiStep()}; {@code bodyBefore} is yBodyRot from before it. */
    static void apply(Squid squid, float bodyBefore, boolean hunting) {
        if (!squid.isInWaterOrBubble()) {
            return; // stranded: vanilla handling
        }
        Vec3 v = squid.getDeltaMovement();
        float desired = bodyBefore; // hovering: keep the heading
        if (v.horizontalDistanceSqr() > 1.0E-5D) {
            float along = (float) (-Mth.atan2(v.x, v.z) * Mth.RAD_TO_DEG);
            desired = hunting ? along : along + 180.0F; // arms to the prey, otherwise mantle first
        }
        float body = bodyBefore + Mth.wrapDegrees(desired - bodyBefore) * TURN;
        squid.yBodyRot = body;
        squid.yHeadRot = body;
        squid.setYRot(body);
    }
}
