package com.annihilation.aether.client.render;

import com.annihilation.Annihilation;
import com.annihilation.aether.entity.SanctumGuardianEntity;
import net.minecraft.client.model.ModelData;
import net.minecraft.client.model.ModelPart;
import net.minecraft.client.model.ModelPartBuilder;
import net.minecraft.client.model.ModelPartData;
import net.minecraft.client.model.ModelTransform;
import net.minecraft.client.model.TexturedModelData;
import net.minecraft.client.render.entity.model.EntityModelLayer;
import net.minecraft.client.render.entity.model.SinglePartEntityModel;
import net.minecraft.util.math.MathHelper;

public class SanctumGuardianEntityModel extends SinglePartEntityModel<SanctumGuardianEntity> {

    public static final EntityModelLayer LAYER = new EntityModelLayer(Annihilation.id("sanctum_guardian"), "main");

    private final ModelPart root;
    private final ModelPart head;
    private final ModelPart torso;
    private final ModelPart leftArm;
    private final ModelPart rightArm;
    private final ModelPart haloPylons;

    public SanctumGuardianEntityModel(ModelPart root) {
        this.root = root;
        this.head = root.getChild("head");
        this.torso = root.getChild("torso");
        this.leftArm = root.getChild("left_arm");
        this.rightArm = root.getChild("right_arm");
        this.haloPylons = root.getChild("halo_pylons");
    }

    public static TexturedModelData getTexturedModelData() {
        ModelData data = new ModelData();
        ModelPartData root = data.getRoot();

        root.addChild("head",
                ModelPartBuilder.create()
                        .uv(0, 0).cuboid(-4.5f, -8.0f, -4.5f, 9.0f, 8.0f, 9.0f),
                ModelTransform.pivot(0.0f, -2.0f, 0.0f));

        root.addChild("torso",
                ModelPartBuilder.create()
                        .uv(0, 18).cuboid(-7.0f, 0.0f, -4.5f, 14.0f, 14.0f, 9.0f)
                        .uv(0, 42).cuboid(-4.5f, 14.0f, -3.0f, 9.0f, 9.0f, 6.0f),
                ModelTransform.pivot(0.0f, -2.0f, 0.0f));

        root.addChild("left_arm",
                ModelPartBuilder.create()
                        .uv(46, 0).cuboid(0.0f, -2.0f, -2.5f, 4.0f, 20.0f, 5.0f),
                ModelTransform.pivot(7.5f, 0.0f, 0.0f));

        root.addChild("right_arm",
                ModelPartBuilder.create()
                        .uv(46, 26).cuboid(-4.0f, -2.0f, -2.5f, 4.0f, 20.0f, 5.0f),
                ModelTransform.pivot(-7.5f, 0.0f, 0.0f));

        root.addChild("halo_pylons",
                ModelPartBuilder.create()
                        .uv(34, 44).cuboid(-11.0f, -6.0f, -1.5f, 3.0f, 12.0f, 3.0f)
                        .uv(34, 44).cuboid(8.0f, -6.0f, -1.5f, 3.0f, 12.0f, 3.0f),
                ModelTransform.pivot(0.0f, 2.0f, 4.0f));

        return TexturedModelData.of(data, 64, 64);
    }

    @Override
    public void setAngles(SanctumGuardianEntity entity, float limbAngle, float limbDistance,
                          float animationProgress, float headYaw, float headPitch) {
        this.head.yaw = headYaw * ((float) Math.PI / 180.0f);
        this.head.pitch = headPitch * ((float) Math.PI / 180.0f);
        float hover = MathHelper.sin(animationProgress * 0.09f) * 1.1f;
        this.torso.pivotY = -2.0f + hover;
        this.leftArm.pitch = MathHelper.cos(limbAngle * 0.66f) * 0.9f * limbDistance;
        this.rightArm.pitch = -this.leftArm.pitch;
        this.haloPylons.roll = MathHelper.sin(animationProgress * 0.07f) * 0.18f;
        this.haloPylons.pivotY = 2.0f - hover * 0.6f;
    }

    @Override
    public ModelPart getPart() {
        return root;
    }
}
