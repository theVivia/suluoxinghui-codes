package com.annihilation.aether.client.render;

import com.annihilation.Annihilation;
import com.annihilation.aether.entity.PyroclastAutomatonEntity;
import net.minecraft.client.model.ModelData;
import net.minecraft.client.model.ModelPart;
import net.minecraft.client.model.ModelPartBuilder;
import net.minecraft.client.model.ModelPartData;
import net.minecraft.client.model.ModelTransform;
import net.minecraft.client.model.TexturedModelData;
import net.minecraft.client.render.entity.model.EntityModelLayer;
import net.minecraft.client.render.entity.model.SinglePartEntityModel;
import net.minecraft.util.math.MathHelper;

/**
 * 熔核锻造傀儡（Pyroclast Automaton）独立模型：
 * 宽肩高炉重甲躯干 + 燃烧熔池胸栅 + 烟囱排气肩塔 + 双重型锻锤活塞臂 + 厚重步履腿。
 */
public class PyroclastAutomatonEntityModel extends SinglePartEntityModel<PyroclastAutomatonEntity> {

    public static final EntityModelLayer LAYER = new EntityModelLayer(Annihilation.id("pyroclast_automaton"), "main");

    private final ModelPart root;
    private final ModelPart head;
    private final ModelPart torso;
    private final ModelPart leftArm;
    private final ModelPart rightArm;
    private final ModelPart leftLeg;
    private final ModelPart rightLeg;

    public PyroclastAutomatonEntityModel(ModelPart root) {
        this.root = root;
        this.head = root.getChild("head");
        this.torso = root.getChild("torso");
        this.leftArm = root.getChild("left_arm");
        this.rightArm = root.getChild("right_arm");
        this.leftLeg = root.getChild("left_leg");
        this.rightLeg = root.getChild("right_leg");
    }

    public static TexturedModelData getTexturedModelData() {
        ModelData data = new ModelData();
        ModelPartData root = data.getRoot();

        root.addChild("head",
                ModelPartBuilder.create()
                        .uv(0, 0).cuboid(-4.0f, -6.0f, -4.0f, 8.0f, 6.0f, 8.0f),
                ModelTransform.pivot(0.0f, -6.0f, -1.0f));

        root.addChild("torso",
                ModelPartBuilder.create()
                        .uv(0, 14).cuboid(-9.0f, 0.0f, -6.0f, 18.0f, 14.0f, 12.0f)
                        .uv(0, 40).cuboid(-6.0f, 14.0f, -4.0f, 12.0f, 4.0f, 8.0f)
                        // 左右背部高炉排气烟囱
                        .uv(34, 0).cuboid(-8.0f, -6.0f, 2.5f, 4.0f, 7.0f, 4.0f)
                        .uv(34, 0).cuboid(4.0f, -6.0f, 2.5f, 4.0f, 7.0f, 4.0f),
                ModelTransform.pivot(0.0f, -6.0f, 0.0f));

        root.addChild("left_arm",
                ModelPartBuilder.create()
                        .uv(44, 40).cuboid(0.0f, -2.0f, -3.0f, 5.0f, 14.0f, 6.0f)
                        .uv(36, 48).cuboid(-0.5f, 12.0f, -4.0f, 6.0f, 8.0f, 8.0f),
                ModelTransform.pivot(9.5f, -4.0f, 0.0f));

        root.addChild("right_arm",
                ModelPartBuilder.create()
                        .uv(44, 40).cuboid(-5.0f, -2.0f, -3.0f, 5.0f, 14.0f, 6.0f)
                        .uv(36, 48).cuboid(-5.5f, 12.0f, -4.0f, 6.0f, 8.0f, 8.0f),
                ModelTransform.pivot(-9.5f, -4.0f, 0.0f));

        root.addChild("left_leg",
                ModelPartBuilder.create()
                        .uv(0, 52).cuboid(-3.0f, 0.0f, -3.0f, 6.0f, 12.0f, 6.0f),
                ModelTransform.pivot(4.5f, 12.0f, 0.0f));

        root.addChild("right_leg",
                ModelPartBuilder.create()
                        .uv(0, 52).cuboid(-3.0f, 0.0f, -3.0f, 6.0f, 12.0f, 6.0f),
                ModelTransform.pivot(-4.5f, 12.0f, 0.0f));

        return TexturedModelData.of(data, 64, 64);
    }

    @Override
    public void setAngles(PyroclastAutomatonEntity entity, float limbAngle, float limbDistance,
                          float animationProgress, float headYaw, float headPitch) {
        this.head.yaw = headYaw * ((float) Math.PI / 180.0f) * 0.7f;
        this.head.pitch = headPitch * ((float) Math.PI / 180.0f) * 0.5f;
        this.torso.roll = MathHelper.sin(limbAngle * 0.55f) * 0.06f * limbDistance;
        this.leftArm.pitch = MathHelper.cos(limbAngle * 0.55f) * 0.8f * limbDistance;
        this.rightArm.pitch = -this.leftArm.pitch;
        this.leftLeg.pitch = MathHelper.cos(limbAngle * 0.55f + 3.14f) * 0.65f * limbDistance;
        this.rightLeg.pitch = -this.leftLeg.pitch;
    }

    @Override
    public ModelPart getPart() {
        return root;
    }
}
