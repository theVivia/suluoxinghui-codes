package com.annihilation.aether.client.render;

import com.annihilation.Annihilation;
import com.annihilation.aether.entity.PhaseJellyEntity;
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
 * 高空相位织网水母（Phase Jelly）独立模型：
 * 半透明脉动伞盖 + 内置旋转棱晶核心 + 8 根相位正弦律动触须。
 */
public class PhaseJellyEntityModel extends SinglePartEntityModel<PhaseJellyEntity> {

    public static final EntityModelLayer LAYER = new EntityModelLayer(Annihilation.id("phase_jelly"), "main");

    private final ModelPart root;
    private final ModelPart bell;
    private final ModelPart nucleus;
    private final ModelPart[] tentacles = new ModelPart[8];

    public PhaseJellyEntityModel(ModelPart root) {
        this.root = root;
        this.bell = root.getChild("bell");
        this.nucleus = this.bell.getChild("nucleus");
        for (int i = 0; i < 8; i++) {
            this.tentacles[i] = this.bell.getChild("tentacle_" + i);
        }
    }

    public static TexturedModelData getTexturedModelData() {
        ModelData data = new ModelData();
        ModelPartData root = data.getRoot();

        ModelPartData bell = root.addChild("bell",
                ModelPartBuilder.create()
                        .uv(0, 0).cuboid(-7.0f, -6.0f, -7.0f, 14.0f, 7.0f, 14.0f)
                        .uv(0, 22).cuboid(-5.0f, -9.0f, -5.0f, 10.0f, 3.0f, 10.0f),
                ModelTransform.pivot(0.0f, 11.0f, 0.0f));

        bell.addChild("nucleus",
                ModelPartBuilder.create()
                        .uv(40, 22).cuboid(-2.5f, -2.5f, -2.5f, 5.0f, 5.0f, 5.0f),
                ModelTransform.pivot(0.0f, -2.0f, 0.0f));

        for (int i = 0; i < 8; i++) {
            double ang = i * (Math.PI * 2.0 / 8.0);
            float tx = (float) Math.cos(ang) * 4.8f;
            float tz = (float) Math.sin(ang) * 4.8f;
            float len = (i % 2 == 0) ? 13.0f : 9.5f;
            bell.addChild("tentacle_" + i,
                    ModelPartBuilder.create()
                            .uv(0, 38).cuboid(-0.8f, 0.0f, -0.8f, 1.6f, len, 1.6f),
                    ModelTransform.pivot(tx, 1.0f, tz));
        }

        return TexturedModelData.of(data, 64, 64);
    }

    @Override
    public void setAngles(PhaseJellyEntity entity, float limbAngle, float limbDistance,
                          float animationProgress, float headYaw, float headPitch) {
        float pulse = MathHelper.sin(animationProgress * 0.12f);
        this.bell.pivotY = 11.0f + pulse * 1.6f;
        this.bell.yaw = animationProgress * 0.03f;
        this.nucleus.yaw = -animationProgress * 0.14f;
        this.nucleus.pitch = animationProgress * 0.11f;

        for (int i = 0; i < 8; i++) {
            float ph = animationProgress * 0.15f + i * 0.78f;
            this.tentacles[i].pitch = 0.25f + MathHelper.sin(ph) * 0.35f;
            this.tentacles[i].roll = MathHelper.cos(ph) * 0.28f;
        }
    }

    @Override
    public ModelPart getPart() {
        return root;
    }
}
