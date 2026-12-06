package com.annihilation.aether.client.render;

import com.annihilation.Annihilation;
import com.annihilation.aether.entity.IsotopeWraithEntity;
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
 * 衰变辐射畸变体（Isotope Wraith）独立模型：
 * 悬浮防化兜帽骸骨核心 + 4 片环绕约束肋甲 + 旋转切伦科夫辐射光环。
 */
public class IsotopeWraithEntityModel extends SinglePartEntityModel<IsotopeWraithEntity> {

    public static final EntityModelLayer LAYER = new EntityModelLayer(Annihilation.id("isotope_wraith"), "main");

    private final ModelPart root;
    private final ModelPart hood;
    private final ModelPart core;
    private final ModelPart ribRing;
    private final ModelPart halo;

    public IsotopeWraithEntityModel(ModelPart root) {
        this.root = root;
        this.hood = root.getChild("hood");
        this.core = root.getChild("core");
        this.ribRing = root.getChild("rib_ring");
        this.halo = root.getChild("halo");
    }

    public static TexturedModelData getTexturedModelData() {
        ModelData data = new ModelData();
        ModelPartData root = data.getRoot();

        root.addChild("hood",
                ModelPartBuilder.create()
                        .uv(0, 0).cuboid(-4.5f, -8.0f, -4.5f, 9.0f, 8.0f, 9.0f)
                        .uv(0, 18).cuboid(-3.5f, 0.0f, -2.0f, 7.0f, 11.0f, 4.0f),
                ModelTransform.pivot(0.0f, 4.0f, 0.0f));

        root.addChild("core",
                ModelPartBuilder.create()
                        .uv(36, 0).cuboid(-2.5f, -3.5f, -2.5f, 5.0f, 7.0f, 5.0f),
                ModelTransform.pivot(0.0f, 10.0f, 0.0f));

        root.addChild("rib_ring",
                ModelPartBuilder.create()
                        .uv(24, 18).cuboid(-8.5f, -3.5f, -1.5f, 2.5f, 9.0f, 3.0f)
                        .uv(24, 18).cuboid(6.0f, -3.5f, -1.5f, 2.5f, 9.0f, 3.0f)
                        .uv(36, 18).cuboid(-1.5f, -3.5f, -8.5f, 3.0f, 9.0f, 2.5f)
                        .uv(36, 18).cuboid(-1.5f, -3.5f, 6.0f, 3.0f, 9.0f, 2.5f),
                ModelTransform.pivot(0.0f, 11.0f, 0.0f));

        root.addChild("halo",
                ModelPartBuilder.create()
                        .uv(0, 36).cuboid(-9.0f, -1.0f, -9.0f, 18.0f, 2.0f, 2.0f)
                        .uv(0, 36).cuboid(-9.0f, -1.0f, 7.0f, 18.0f, 2.0f, 2.0f)
                        .uv(0, 42).cuboid(-9.0f, -1.0f, -7.0f, 2.0f, 2.0f, 14.0f)
                        .uv(0, 42).cuboid(7.0f, -1.0f, -7.0f, 2.0f, 2.0f, 14.0f),
                ModelTransform.pivot(0.0f, 0.0f, 0.0f));

        return TexturedModelData.of(data, 64, 64);
    }

    @Override
    public void setAngles(IsotopeWraithEntity entity, float limbAngle, float limbDistance,
                          float animationProgress, float headYaw, float headPitch) {
        float hover = MathHelper.sin(animationProgress * 0.11f) * 1.5f;
        this.hood.pivotY = 4.0f + hover;
        this.hood.yaw = headYaw * ((float) Math.PI / 180.0f);
        this.core.pivotY = 10.0f + hover;
        this.core.yaw = -animationProgress * 0.12f;

        this.ribRing.pivotY = 11.0f + hover * 0.8f;
        this.ribRing.yaw = animationProgress * 0.09f;

        this.halo.pivotY = -2.0f + hover * 1.2f;
        this.halo.yaw = -animationProgress * 0.15f;
        this.halo.roll = MathHelper.sin(animationProgress * 0.08f) * 0.25f;
    }

    @Override
    public ModelPart getPart() {
        return root;
    }
}
