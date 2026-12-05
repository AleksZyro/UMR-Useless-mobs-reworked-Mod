package com.Momik.usless_mobs.client;

import net.minecraft.client.model.HumanoidModel;
import net.minecraft.client.model.geom.ModelPart;
import net.minecraft.client.model.geom.PartPose;
import net.minecraft.client.model.geom.builders.CubeListBuilder;
import net.minecraft.client.model.geom.builders.LayerDefinition;
import net.minecraft.client.model.geom.builders.MeshDefinition;
import net.minecraft.client.model.geom.builders.PartDefinition;
import net.minecraft.world.entity.LivingEntity;

/**
 * Worn look of king_slime_krone / netherite_kings_krone in the vanilla helmet slot: a block crown
 * (gold or netherite band, corner posts and points, velvet cap, top orb) instead of a full helmet.
 * Only the head carries cubes, so no helmet shell or glint box is drawn around the head.
 * Texture: 64x64, crown UVs in the lower half (textures/models/armor/king_slime_krone_worn.png,
 * netherite_kings_krone_worn.png).
 */
public class KingCrownWornModel extends HumanoidModel<LivingEntity> {
    private KingCrownWornModel(ModelPart root) {
        super(root);
    }

    public static KingCrownWornModel create() {
        MeshDefinition mesh = new MeshDefinition();
        PartDefinition root = mesh.getRoot();
        root.addOrReplaceChild("head", CubeListBuilder.create(), PartPose.ZERO);
        root.addOrReplaceChild("hat", CubeListBuilder.create(), PartPose.ZERO);
        root.addOrReplaceChild("body", CubeListBuilder.create(), PartPose.ZERO);
        root.addOrReplaceChild("right_arm", CubeListBuilder.create(), PartPose.offset(-5.0F, 2.0F, 0.0F));
        root.addOrReplaceChild("left_arm", CubeListBuilder.create(), PartPose.offset(5.0F, 2.0F, 0.0F));
        root.addOrReplaceChild("right_leg", CubeListBuilder.create(), PartPose.offset(-1.9F, 12.0F, 0.0F));
        root.addOrReplaceChild("left_leg", CubeListBuilder.create(), PartPose.offset(1.9F, 12.0F, 0.0F));
        addCrown(root);
        return new KingCrownWornModel(LayerDefinition.create(mesh, 64, 64).bakeRoot());
    }

    private static void addCrown(PartDefinition root) {
        // band: 3 px high, one pixel outside the head, top edge one pixel above the skull
        root.getChild("head").addOrReplaceChild("band_front", CubeListBuilder.create().texOffs(0, 32).addBox(-5.0F, -9.0F, -5.0F, 10, 3, 1), PartPose.ZERO);
        root.getChild("head").addOrReplaceChild("band_back", CubeListBuilder.create().texOffs(0, 36).addBox(-5.0F, -9.0F, 4.0F, 10, 3, 1), PartPose.ZERO);
        root.getChild("head").addOrReplaceChild("band_left", CubeListBuilder.create().texOffs(24, 32).addBox(4.0F, -9.0F, -4.0F, 1, 3, 8), PartPose.ZERO);
        root.getChild("head").addOrReplaceChild("band_right", CubeListBuilder.create().texOffs(42, 32).addBox(-5.0F, -9.0F, -4.0F, 1, 3, 8), PartPose.ZERO);
        // corner posts
        root.getChild("head").addOrReplaceChild("post_front_right", CubeListBuilder.create().texOffs(0, 44).addBox(-5.0F, -11.0F, -5.0F, 1, 2, 1), PartPose.ZERO);
        root.getChild("head").addOrReplaceChild("post_front_left", CubeListBuilder.create().texOffs(0, 44).addBox(4.0F, -11.0F, -5.0F, 1, 2, 1), PartPose.ZERO);
        root.getChild("head").addOrReplaceChild("post_back_right", CubeListBuilder.create().texOffs(0, 44).addBox(-5.0F, -11.0F, 4.0F, 1, 2, 1), PartPose.ZERO);
        root.getChild("head").addOrReplaceChild("post_back_left", CubeListBuilder.create().texOffs(0, 44).addBox(4.0F, -11.0F, 4.0F, 1, 2, 1), PartPose.ZERO);
        // tall middle points
        root.getChild("head").addOrReplaceChild("point_front", CubeListBuilder.create().texOffs(8, 44).addBox(-1.0F, -12.0F, -5.0F, 2, 3, 1), PartPose.ZERO);
        root.getChild("head").addOrReplaceChild("point_back", CubeListBuilder.create().texOffs(8, 44).addBox(-1.0F, -12.0F, 4.0F, 2, 3, 1), PartPose.ZERO);
        root.getChild("head").addOrReplaceChild("point_left", CubeListBuilder.create().texOffs(14, 44).addBox(4.0F, -12.0F, -1.0F, 1, 3, 2), PartPose.ZERO);
        root.getChild("head").addOrReplaceChild("point_right", CubeListBuilder.create().texOffs(14, 44).addBox(-5.0F, -12.0F, -1.0F, 1, 3, 2), PartPose.ZERO);
        // small points between
        root.getChild("head").addOrReplaceChild("nub_front_right", CubeListBuilder.create().texOffs(20, 44).addBox(-3.0F, -10.0F, -5.0F, 1, 1, 1), PartPose.ZERO);
        root.getChild("head").addOrReplaceChild("nub_front_left", CubeListBuilder.create().texOffs(20, 44).addBox(2.0F, -10.0F, -5.0F, 1, 1, 1), PartPose.ZERO);
        root.getChild("head").addOrReplaceChild("nub_back_right", CubeListBuilder.create().texOffs(20, 44).addBox(-3.0F, -10.0F, 4.0F, 1, 1, 1), PartPose.ZERO);
        root.getChild("head").addOrReplaceChild("nub_back_left", CubeListBuilder.create().texOffs(20, 44).addBox(2.0F, -10.0F, 4.0F, 1, 1, 1), PartPose.ZERO);
        root.getChild("head").addOrReplaceChild("nub_left_front", CubeListBuilder.create().texOffs(20, 44).addBox(4.0F, -10.0F, -3.0F, 1, 1, 1), PartPose.ZERO);
        root.getChild("head").addOrReplaceChild("nub_left_back", CubeListBuilder.create().texOffs(20, 44).addBox(4.0F, -10.0F, 2.0F, 1, 1, 1), PartPose.ZERO);
        root.getChild("head").addOrReplaceChild("nub_right_front", CubeListBuilder.create().texOffs(20, 44).addBox(-5.0F, -10.0F, -3.0F, 1, 1, 1), PartPose.ZERO);
        root.getChild("head").addOrReplaceChild("nub_right_back", CubeListBuilder.create().texOffs(20, 44).addBox(-5.0F, -10.0F, 2.0F, 1, 1, 1), PartPose.ZERO);
        // velvet cap inside the band and the orb on top
        root.getChild("head").addOrReplaceChild("cap", CubeListBuilder.create().texOffs(0, 50).addBox(-4.0F, -10.0F, -4.0F, 8, 2, 8), PartPose.ZERO);
        root.getChild("head").addOrReplaceChild("orb", CubeListBuilder.create().texOffs(32, 50).addBox(-1.0F, -12.0F, -1.0F, 2, 2, 2), PartPose.ZERO);
    }

    /** Only the head (crown) is drawn; HumanoidArmorLayer copies the pose and slot visibility. */
    public static void showCrown(HumanoidModel<?> model) {
        model.setAllVisible(false);
        model.head.visible = true;
    }
}
