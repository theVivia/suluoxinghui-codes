package com.annihilation.aether.client.render;

import com.annihilation.Annihilation;
import com.annihilation.aether.entity.SanctumGuardianEntity;
import net.minecraft.client.render.RenderLayer;
import net.minecraft.client.render.VertexConsumer;
import net.minecraft.client.render.VertexConsumerProvider;
import net.minecraft.client.render.entity.EntityRendererFactory;
import net.minecraft.client.render.entity.MobEntityRenderer;
import net.minecraft.client.render.entity.feature.FeatureRenderer;
import net.minecraft.client.util.math.MatrixStack;
import net.minecraft.util.Identifier;

public class SanctumGuardianEntityRenderer extends MobEntityRenderer<SanctumGuardianEntity, SanctumGuardianEntityModel> {

    public static final Identifier TEXTURE = Annihilation.id("textures/entity/sanctum_guardian.png");
    public static final Identifier GLOW_TEX = Annihilation.id("textures/entity/sanctum_guardian_glow.png");

    public SanctumGuardianEntityRenderer(EntityRendererFactory.Context context) {
        super(context, new SanctumGuardianEntityModel(context.getPart(SanctumGuardianEntityModel.LAYER)), 1.25f);
        // 叠加随对应本征元素动态变色的自发光符文能量核心层！
        this.addFeature(new FeatureRenderer<>(this) {
            @Override
            public void render(MatrixStack matrices, VertexConsumerProvider vertexConsumers, int light,
                               SanctumGuardianEntity entity, float limbAngle, float limbDistance,
                               float tickDelta, float animationProgress, float headYaw, float headPitch) {
                VertexConsumer vc = vertexConsumers.getBuffer(RenderLayer.getEntityTranslucentEmissive(GLOW_TEX));
                int argb = entity.isPhase2() ? 0xFFFF4C66 : entity.getElement().primaryColor();
                this.getContextModel().render(matrices, vc, 0xF000F0, net.minecraft.client.render.OverlayTexture.DEFAULT_UV, argb);
            }
        });
    }

    @Override
    protected void scale(SanctumGuardianEntity entity, MatrixStack matrices, float amount) {
        float s = entity.isPhase2() ? 1.72f : 1.55f;
        matrices.scale(s, s, s);
    }

    @Override
    public Identifier getTexture(SanctumGuardianEntity entity) {
        return TEXTURE;
    }
}
