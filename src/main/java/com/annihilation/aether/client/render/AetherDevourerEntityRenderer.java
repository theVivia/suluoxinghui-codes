package com.annihilation.aether.client.render;

import com.annihilation.Annihilation;
import com.annihilation.aether.entity.AetherDevourerEntity;
import net.minecraft.client.render.OverlayTexture;
import net.minecraft.client.render.RenderLayer;
import net.minecraft.client.render.VertexConsumer;
import net.minecraft.client.render.VertexConsumerProvider;
import net.minecraft.client.render.entity.EntityRendererFactory;
import net.minecraft.client.render.entity.MobEntityRenderer;
import net.minecraft.client.util.math.MatrixStack;
import net.minecraft.util.Identifier;
import net.minecraft.util.math.MathHelper;
import net.minecraft.util.math.RotationAxis;

/**
 * 1:1 渲染作者原版《以太吞噬者》373 立方体基岩几何模型 (aether_devourer.geo.json + 592×592 原版贴图)：
 * - 中心以太核 + 三重星轨环各自独立异速陀螺旋转；
 * - 相位护盾被击碎进入 8s 停摆期时，四环刹停并伴随赤红过载震颤！
 */
public class AetherDevourerEntityRenderer extends MobEntityRenderer<AetherDevourerEntity, AetherDevourerEntityModel> {

    public static final Identifier TEXTURE = Annihilation.id("textures/entity/aether_devourer.png");

    public AetherDevourerEntityRenderer(EntityRendererFactory.Context context) {
        super(context, new AetherDevourerEntityModel(context.getPart(AetherDevourerEntityModel.LAYER)), 5.5f);
    }

    @Override
    public void render(AetherDevourerEntity entity, float yaw, float tickDelta,
                       MatrixStack matrices, VertexConsumerProvider vertexConsumers, int light) {
        AetherDevourerGeoMesh mesh = AetherDevourerGeoMesh.getOrLoad();
        if (mesh == null) {
            super.render(entity, yaw, tickDelta, matrices, vertexConsumers, light);
            return;
        }

        float time = entity.age + tickDelta;
        boolean broken = entity.isShieldBroken();
        int phase = entity.getPhase();
        float phaseBoost = (phase >= 3) ? 1.95f : (phase == 2 ? 1.45f : 1.0f);
        float speed = broken ? 0.08f : phaseBoost;
        float bob = MathHelper.sin(time * 0.055f) * 0.34f;
        int overlay = getOverlay(entity, getAnimationCounter(entity, tickDelta));

        // 平时忠实呈现作者 592×592 原图色泽，护盾破碎时叠加过载赤红警示染色，三阶段核心高亮狂暴紫红
        int baseTint = broken ? 0xFFFF8894 : (phase >= 3 ? 0xFFFFD8EC : 0xFFFFFFFF);
        int coreTint = broken ? 0xFFFF3A4E : blendWhite(entity.getShieldElement().primaryColor(), phase >= 3 ? 0.55f : 0.35f);

        matrices.push();
        matrices.translate(0.0, 7.4 + bob * 1.8f, 0.0);
        matrices.scale(4.5f, 4.5f, 4.5f);
        if (broken) {
            matrices.translate(MathHelper.sin(time * 1.9f) * 0.06f, 0.0, MathHelper.cos(time * 2.1f) * 0.06f);
        }

        VertexConsumer vc = vertexConsumers.getBuffer(RenderLayer.getEntityCutoutNoCull(TEXTURE));
        int fullBright = 0xF000F0;

        // 1. 中心以太星核 (aether)
        matrices.push();
        matrices.multiply(RotationAxis.POSITIVE_Y.rotationDegrees(time * 2.1f * speed));
        matrices.multiply(RotationAxis.POSITIVE_X.rotationDegrees(MathHelper.sin(time * 0.05f) * 14.0f));
        AetherDevourerGeoMesh.renderQuads(mesh.coreQuads, matrices.peek(), vc, fullBright, overlay, coreTint);
        matrices.pop();

        // 2. 内环 (circle0) — 高速陀螺旋转
        matrices.push();
        matrices.multiply(RotationAxis.POSITIVE_Y.rotationDegrees(-time * 3.4f * speed));
        matrices.multiply(RotationAxis.POSITIVE_Z.rotationDegrees(time * 1.6f * speed));
        AetherDevourerGeoMesh.renderQuads(mesh.circle0Quads, matrices.peek(), vc, light, overlay, baseTint);
        matrices.pop();

        // 3. 中环 (circle1) — 反向倾角进动
        matrices.push();
        matrices.multiply(RotationAxis.POSITIVE_X.rotationDegrees(time * 2.2f * speed));
        matrices.multiply(RotationAxis.POSITIVE_Y.rotationDegrees(time * 1.4f * speed));
        AetherDevourerGeoMesh.renderQuads(mesh.circle1Quads, matrices.peek(), vc, light, overlay, baseTint);
        matrices.pop();

        // 4. 外环 (circle2) — 宏伟低速轨道公转
        matrices.push();
        matrices.multiply(RotationAxis.POSITIVE_Y.rotationDegrees(-time * 1.1f * speed));
        matrices.multiply(RotationAxis.POSITIVE_Z.rotationDegrees(-time * 0.85f * speed));
        AetherDevourerGeoMesh.renderQuads(mesh.circle2Quads, matrices.peek(), vc, light, overlay, baseTint);
        matrices.pop();

        matrices.pop();
    }

    private static int blendWhite(int argb, float factor) {
        int r = Math.min(255, Math.round(255 * (1.0f - factor) + ((argb >>> 16) & 0xFF) * factor));
        int g = Math.min(255, Math.round(255 * (1.0f - factor) + ((argb >>> 8) & 0xFF) * factor));
        int b = Math.min(255, Math.round(255 * (1.0f - factor) + (argb & 0xFF) * factor));
        return 0xFF000000 | (r << 16) | (g << 8) | b;
    }

    @Override
    public Identifier getTexture(AetherDevourerEntity entity) {
        return TEXTURE;
    }
}
