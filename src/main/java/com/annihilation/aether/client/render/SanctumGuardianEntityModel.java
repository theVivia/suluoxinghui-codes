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

/**
 * 上古圣所机甲守卫（Sanctum Guardian）独立精雕重装机甲模型：
 * 传感器战术头冠 + 重装甲胸核 + 背部旋转涡轮反应堆 + 双肩等离子舱 + 关节双臂双腿。
 */
public class SanctumGuardianEntityModel extends SinglePartEntityModel<SanctumGuardianEntity> {

    public static final EntityModelLayer LAYER = new EntityModelLayer(Annihilation.id("sanctum_guardian"), "main");

    private final ModelPart root;
    private final ModelPart head;
    private final ModelPart torso;
    private final ModelPart turbine;
    private final ModelPart leftArm;
    private final ModelPart rightArm;
    private final ModelPart leftLeg;
    private final ModelPart rightLeg;

    public SanctumGuardianEntityModel(ModelPart root) {
        this.root = root;
        this.head = root.getChild("head");
        this.torso = root.getChild("torso");
        this.turbine = this.torso.getChild("turbine");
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
                        .uv(0, 0).cuboid(-4.0f, -7.0f, -4.0f, 8.0f, 7.0f, 8.0f)
                        .uv(32, 0).cuboid(-5.0f, -5.5f, -4.6f, 10.0f, 2.5f, 2.0f),
                ModelTransform.pivot(0.0f, -6.0f, 0.0f));

        ModelPartData torso = root.addChild("torso",
                ModelPartBuilder.create()
                        .uv(0, 16).cuboid(-7.5f, 0.0f, -4.5f, 15.0f, 13.0f, 9.0f)
                        .uv(0, 38).cuboid(-5.0f, 13.0f, -3.5f, 10.0f, 5.0f, 7.0f)
                        .uv(36, 40).cuboid(-10.5f, -2.0f, -3.5f, 4.0f, 6.0f, 7.0f)
                        .uv(36, 40).cuboid(6.5f, -2.0f, -3.5f, 4.0f, 6.0f, 7.0f),
                ModelTransform.pivot(0.0f, -6.0f, 0.0f));

        torso.addChild("turbine",
                ModelPartBuilder.create()
                        .uv(48, 0).cuboid(-1.5f, -7.0f, -1.0f, 3.0f, 14.0f, 2.0f)
                        .uv(48, 16).cuboid(-7.0f, -1.5f, -1.0f, 14.0f, 3.0f, 2.0f),
                ModelTransform.pivot(0.0f, 5.5f, 5.5f));

        root.addChild("left_arm",
                ModelPartBuilder.create()
                        .uv(48, 22).cuboid(0.0f, -1.0f, -2.5f, 4.5f, 17.0f, 5.0f),
                ModelTransform.pivot(8.5f, -4.0f, 0.0f));

        root.addChild("right_arm",
                ModelPartBuilder.create()
                        .uv(48, 22).cuboid(-4.5f, -1.0f, -2.5f, 4.5f, 17.0f, 5.0f),
                ModelTransform.pivot(-8.5f, -4.0f, 0.0f));

        root.addChild("left_leg",
                ModelPartBuilder.create()
                        .uv(0, 50).cuboid(-2.5f, 0.0f, -2.5f, 5.0f, 12.0f, 5.0f),
                ModelTransform.pivot(3.5f, 12.0f, 0.0f));

        root.addChild("right_leg",
                ModelPartBuilder.create()
                        .uv(20, 50).cuboid(-2.5f, 0.0f, -2.5f, 5.0f, 12.0f, 5.0f),
                ModelTransform.pivot(-3.5f, 12.0f, 0.0f));

        return TexturedModelData.of(data, 64, 64);
    }

    @Override
    public void setAngles(SanctumGuardianEntity entity, float limbAngle, float limbDistance,
                          float animationProgress, float headYaw, float headPitch) {
        this.head.yaw = headYaw * ((float) Math.PI / 180.0f);
        this.head.pitch = headPitch * ((float) Math.PI / 180.0f);
        this.turbine.roll = animationProgress * 0.16f;
        this.leftArm.pitch = MathHelper.cos(limbAngle * 0.66f) * 0.85f * limbDistance;
        this.rightArm.pitch = -this.leftArm.pitch;
        this.leftLeg.pitch = MathHelper.cos(limbAngle * 0.66f + 3.14f) * 0.75f * limbDistance;
        this.rightLeg.pitch = -this.leftLeg.pitch;
    }

    @Override
    public ModelPart getPart() {
        return root;
    }
}
