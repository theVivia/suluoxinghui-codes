package com.annihilation.aether.client.render;

import com.annihilation.Annihilation;
import com.annihilation.aether.entity.AetherDevourerEntity;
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
 * 终局机械巨构《以太吞噬者》四环异速陀螺万向节 + 中心八向罗盘星核原生 1.21.1 模型：
 * - ring_1 (外巨环 r=22) / ring_2 (次外环 r=17) / ring_3 (中环 r=12) / ring_4 (内超导环 r=8)
 * - 四环各自沿不同欧拉轴反相高速旋转；当相位护盾被击破停摆（isShieldBroken）时，四环急停高频震颤！
 */
public class AetherDevourerEntityModel extends SinglePartEntityModel<AetherDevourerEntity> {

    public static final EntityModelLayer LAYER = new EntityModelLayer(Annihilation.id("aether_devourer"), "main");

    private final ModelPart root;
    private final ModelPart core;
    private final ModelPart ring1;
    private final ModelPart ring2;
    private final ModelPart ring3;
    private final ModelPart ring4;

    public AetherDevourerEntityModel(ModelPart root) {
        this.root = root;
        this.core = root.getChild("core");
        this.ring1 = root.getChild("ring_1");
        this.ring2 = root.getChild("ring_2");
        this.ring3 = root.getChild("ring_3");
        this.ring4 = root.getChild("ring_4");
    }

    public static TexturedModelData getTexturedModelData() {
        ModelData data = new ModelData();
        ModelPartData root = data.getRoot();

        // 中心相位引擎星核 + 上下尖碑指针
        root.addChild("core",
                ModelPartBuilder.create()
                        .uv(0, 0).cuboid(-4.0f, -4.0f, -4.0f, 8.0f, 8.0f, 8.0f)
                        .uv(32, 0).cuboid(-1.5f, -9.0f, -1.5f, 3.0f, 18.0f, 3.0f)
                        .uv(44, 0).cuboid(-9.0f, -1.5f, -1.5f, 18.0f, 3.0f, 3.0f),
                ModelTransform.pivot(0.0f, 4.0f, 0.0f));

        addHollowGimbalRing(root, "ring_1", 22.0f, 2.5f, 0, 22);
        addHollowGimbalRing(root, "ring_2", 17.0f, 2.2f, 0, 32);
        addHollowGimbalRing(root, "ring_3", 12.5f, 2.0f, 0, 42);
        addHollowGimbalRing(root, "ring_4", 8.5f, 1.8f, 0, 52);

        return TexturedModelData.of(data, 64, 64);
    }

    private static void addHollowGimbalRing(ModelPartData root, String name, float radius, float thick, int u, int v) {
        float halfSpan = radius;
        float barLen = radius * 2.0f;
        float halfT = thick * 0.5f;
        root.addChild(name,
                ModelPartBuilder.create()
                        // 上下横梁
                        .uv(u, v).cuboid(-halfSpan, -halfSpan, -halfT, barLen, thick, thick)
                        .uv(u, v).cuboid(-halfSpan, halfSpan - thick, -halfT, barLen, thick, thick)
                        // 左右立梁
                        .uv(u, v).cuboid(-halfSpan, -halfSpan + thick, -halfT, thick, barLen - thick * 2.0f, thick)
                        .uv(u, v).cuboid(halfSpan - thick, -halfSpan + thick, -halfT, thick, barLen - thick * 2.0f, thick),
                ModelTransform.pivot(0.0f, 4.0f, 0.0f));
    }

    @Override
    public void setAngles(AetherDevourerEntity entity, float limbAngle, float limbDistance,
                          float animationProgress, float headYaw, float headPitch) {
        if (entity.isShieldBroken()) {
            // 护盾击碎：四环锁死并剧烈高频电磁震颤！
            float jitter = MathHelper.sin(animationProgress * 1.9f) * 0.09f;
            this.core.yaw = jitter;
            this.ring1.pitch = 0.4f + jitter;
            this.ring2.yaw = -0.5f - jitter;
            this.ring3.roll = 0.6f + jitter;
            this.ring4.pitch = -0.3f + jitter;
            return;
        }

        this.core.yaw = animationProgress * 0.14f;
        this.core.pitch = animationProgress * 0.09f;

        this.ring1.yaw = animationProgress * 0.055f;
        this.ring1.pitch = MathHelper.sin(animationProgress * 0.03f) * 0.65f;
        this.ring1.roll = animationProgress * 0.025f;

        this.ring2.yaw = -animationProgress * 0.085f;
        this.ring2.pitch = animationProgress * 0.065f;

        this.ring3.roll = -animationProgress * 0.115f;
        this.ring3.yaw = MathHelper.cos(animationProgress * 0.05f) * 0.8f;

        this.ring4.pitch = -animationProgress * 0.16f;
        this.ring4.roll = animationProgress * 0.13f;
    }

    @Override
    public ModelPart getPart() {
        return root;
    }
}
