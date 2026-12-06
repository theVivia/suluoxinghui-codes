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

public class VoidspawnEntityModel extends SinglePartEntityModel<VoidspawnEntity> {

    public static final EntityModelLayer LAYER = new EntityModelLayer(Annihilation.id("voidspawn"), "main");

    private final ModelPart root;
    private final ModelPart core;
    private final ModelPart orbitA;
    private final ModelPart orbitB;

    public VoidspawnEntityModel(ModelPart root) {
        this.root = root;
        this.core = root.getChild("core");
        this.orbitA = root.getChild("orbit_a");
        this.orbitB = root.getChild("orbit_b");
    }

    public static TexturedModelData getTexturedModelData() {
        ModelData data = new ModelData();
        ModelPartData root = data.getRoot();

        root.addChild("core",
                ModelPartBuilder.create()
                        .uv(0, 0).cuboid(-4.0f, -4.0f, -4.0f, 8.0f, 8.0f, 8.0f)
                        .uv(0, 16).cuboid(-2.0f, -7.0f, -2.0f, 4.0f, 14.0f, 4.0f),
                ModelTransform.pivot(0.0f, 16.0f, 0.0f));

        root.addChild("orbit_a",
                ModelPartBuilder.create()
                        .uv(24, 16).cuboid(-8.0f, -1.5f, -1.5f, 3.0f, 3.0f, 3.0f)
                        .uv(24, 16).cuboid(5.0f, -1.5f, -1.5f, 3.0f, 3.0f, 3.0f),
                ModelTransform.pivot(0.0f, 16.0f, 0.0f));

        root.addChild("orbit_b",
                ModelPartBuilder.create()
                        .uv(24, 24).cuboid(-1.5f, -1.5f, -8.0f, 3.0f, 3.0f, 3.0f)
                        .uv(24, 24).cuboid(-1.5f, -1.5f, 5.0f, 3.0f, 3.0f, 3.0f),
                ModelTransform.pivot(0.0f, 16.0f, 0.0f));

        return TexturedModelData.of(data, 64, 64);
    }

    @Override
    public void setAngles(VoidspawnEntity entity, float limbAngle, float limbDistance,
                          float animationProgress, float headYaw, float headPitch) {
        float bob = MathHelper.sin(animationProgress * 0.16f) * 1.4f;
        this.core.pivotY = 16.0f + bob;
        this.core.yaw = animationProgress * 0.09f;
        this.core.pitch = MathHelper.sin(animationProgress * 0.07f) * 0.25f;

        this.orbitA.pivotY = 16.0f + bob;
        this.orbitA.yaw = -animationProgress * 0.18f;
        this.orbitA.roll = 0.45f;

        this.orbitB.pivotY = 16.0f + bob;
        this.orbitB.yaw = animationProgress * 0.22f;
        this.orbitB.pitch = -0.45f;
    }

    @Override
    public ModelPart getPart() {
        return root;
    }
}
