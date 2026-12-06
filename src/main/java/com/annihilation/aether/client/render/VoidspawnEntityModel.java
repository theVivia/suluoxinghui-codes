package com.annihilation.aether.client.render;

import com.annihilation.Annihilation;
import com.annihilation.aether.entity.VoidspawnEntity;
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
 * 亚空间噬元水蛭（Voidspawn）独立精雕模型：
 * 节肢六足步足 + 咬合口器大颚 + 分节背甲 + 脉动储电腹囊。
 */
public class VoidspawnEntityModel extends SinglePartEntityModel<VoidspawnEntity> {

    public static final EntityModelLayer LAYER = new EntityModelLayer(Annihilation.id("voidspawn"), "main");

    private final ModelPart root;
    private final ModelPart body;
    private final ModelPart abdomen;
    private final ModelPart leftMandible;
    private final ModelPart rightMandible;
    private final ModelPart[] legs = new ModelPart[6];

    public VoidspawnEntityModel(ModelPart root) {
        this.root = root;
        this.body = root.getChild("body");
        this.abdomen = this.body.getChild("abdomen");
        this.leftMandible = this.body.getChild("left_mandible");
        this.rightMandible = this.body.getChild("right_mandible");
        for (int i = 0; i < 6; i++) {
            this.legs[i] = this.body.getChild("leg_" + i);
        }
    }

    public static TexturedModelData getTexturedModelData() {
        ModelData data = new ModelData();
        ModelPartData root = data.getRoot();

        ModelPartData body = root.addChild("body",
                ModelPartBuilder.create()
                        .uv(0, 0).cuboid(-4.0f, -3.0f, -5.0f, 8.0f, 5.0f, 9.0f)
                        .uv(0, 14).cuboid(-2.5f, -4.5f, -3.5f, 5.0f, 2.0f, 6.0f),
                ModelTransform.pivot(0.0f, 18.0f, 0.0f));

        body.addChild("abdomen",
                ModelPartBuilder.create()
                        .uv(0, 24).cuboid(-5.0f, -4.0f, 0.0f, 10.0f, 7.0f, 10.0f)
                        .uv(34, 0).cuboid(-3.0f, -5.5f, 2.0f, 6.0f, 2.0f, 6.0f),
                ModelTransform.pivot(0.0f, -0.5f, 3.5f));

        body.addChild("left_mandible",
                ModelPartBuilder.create()
                        .uv(34, 12).cuboid(-1.0f, -1.0f, -5.0f, 2.0f, 2.0f, 5.0f),
                ModelTransform.pivot(2.5f, 0.5f, -4.5f));

        body.addChild("right_mandible",
                ModelPartBuilder.create()
                        .uv(34, 12).cuboid(-1.0f, -1.0f, -5.0f, 2.0f, 2.0f, 5.0f),
                ModelTransform.pivot(-2.5f, 0.5f, -4.5f));

        float[] zOff = {-2.5f, 0.5f, 3.5f};
        for (int i = 0; i < 3; i++) {
            body.addChild("leg_" + (i * 2),
                    ModelPartBuilder.create()
                            .uv(40, 24).cuboid(0.0f, -1.0f, -1.0f, 7.0f, 2.0f, 2.0f)
                            .uv(40, 30).cuboid(5.5f, 0.5f, -0.8f, 1.8f, 5.0f, 1.6f),
                    ModelTransform.pivot(3.5f, 0.5f, zOff[i]));
            body.addChild("leg_" + (i * 2 + 1),
                    ModelPartBuilder.create()
                            .uv(40, 24).cuboid(-7.0f, -1.0f, -1.0f, 7.0f, 2.0f, 2.0f)
                            .uv(40, 30).cuboid(-7.3f, 0.5f, -0.8f, 1.8f, 5.0f, 1.6f),
                    ModelTransform.pivot(-3.5f, 0.5f, zOff[i]));
        }

        return TexturedModelData.of(data, 64, 64);
    }

    @Override
    public void setAngles(VoidspawnEntity entity, float limbAngle, float limbDistance,
                          float animationProgress, float headYaw, float headPitch) {
        this.body.pivotY = 18.0f + MathHelper.sin(animationProgress * 0.25f) * 0.6f;
        this.abdomen.pitch = -0.08f + MathHelper.sin(animationProgress * 0.2f) * 0.14f;
        float snap = MathHelper.sin(animationProgress * 0.35f) * 0.25f;
        this.leftMandible.yaw = 0.22f + snap;
        this.rightMandible.yaw = -0.22f - snap;

        for (int i = 0; i < 6; i++) {
            float sign = (i % 2 == 0) ? 1.0f : -1.0f;
            float phase = (i / 2) * 1.4f + (i % 2) * 3.14f;
            this.legs[i].yaw = MathHelper.cos(limbAngle * 0.9f + phase) * 0.45f * limbDistance + ((i / 2) - 1) * 0.22f * sign;
            this.legs[i].roll = sign * (0.28f + MathHelper.sin(limbAngle * 0.9f + phase) * 0.22f * limbDistance);
        }
    }

    @Override
    public ModelPart getPart() {
        return root;
    }
}
