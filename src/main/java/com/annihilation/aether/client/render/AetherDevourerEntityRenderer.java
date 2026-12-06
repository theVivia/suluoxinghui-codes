package com.annihilation.aether.client.render;

import com.annihilation.Annihilation;
import com.annihilation.aether.entity.AetherDevourerEntity;
import net.minecraft.client.render.OverlayTexture;
import net.minecraft.client.render.RenderLayer;
import net.minecraft.client.render.VertexConsumer;
import net.minecraft.client.render.VertexConsumerProvider;
import net.minecraft.client.render.entity.EntityRendererFactory;
import net.minecraft.client.render.entity.MobEntityRenderer;
import net.minecraft.client.render.entity.feature.FeatureRenderer;
import net.minecraft.client.util.math.MatrixStack;
import net.minecraft.util.Identifier;

public class AetherDevourerEntityRenderer extends MobEntityRenderer<AetherDevourerEntity, AetherDevourerEntityModel> {

    public static final Identifier TEXTURE = Annihilation.id("textures/entity/aether_devourer.png");
    public static final Identifier GLOW_TEX = Annihilation.id("textures/entity/aether_devourer_glow.png");

    public AetherDevourerEntityRenderer(EntityRendererFactory.Context context) {
        super(context, new AetherDevourerEntityModel(context.getPart(AetherDevourerEntityModel.LAYER)), 1.3f);
        // 青紫能量电路纹理 + 随当前《相位防护协议》元素实时变色的自发光电路脉络层！
        this.addFeature(new FeatureRenderer<>(this) {
            @Override
            public void render(MatrixStack matrices, VertexConsumerProvider vertexConsumers, int light,
                               AetherDevourerEntity entity, float limbAngle, float limbDistance,
                               float tickDelta, float animationProgress, float headYaw, float headPitch) {
                VertexConsumer vc = vertexConsumers.getBuffer(RenderLayer.getEntityTranslucentEmissive(GLOW_TEX));
                int color = entity.isShieldBroken() ? 0xFFFF2E43 : entity.getShieldElement().primaryColor();
                this.getContextModel().render(matrices, vc, 0xF000F0, OverlayTexture.DEFAULT_UV, color);
            }
        });
    }

    @Override
    public Identifier getTexture(AetherDevourerEntity entity) {
        return TEXTURE;
    }
}
