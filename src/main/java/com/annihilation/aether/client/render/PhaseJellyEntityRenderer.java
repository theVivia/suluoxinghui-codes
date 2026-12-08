package com.annihilation.aether.client.render;

import com.annihilation.Annihilation;
import com.annihilation.aether.entity.PhaseJellyEntity;
import net.minecraft.client.render.RenderLayer;
import net.minecraft.client.render.entity.EntityRendererFactory;
import net.minecraft.client.render.entity.MobEntityRenderer;
import net.minecraft.client.render.entity.feature.EyesFeatureRenderer;
import net.minecraft.util.Identifier;

public class PhaseJellyEntityRenderer extends MobEntityRenderer<PhaseJellyEntity, PhaseJellyEntityModel> {

    public static final Identifier TEXTURE = Annihilation.id("textures/entity/phase_jelly.png");
    public static final RenderLayer GLOW_LAYER = RenderLayer.getEyes(Annihilation.id("textures/entity/phase_jelly_glow.png"));

    public PhaseJellyEntityRenderer(EntityRendererFactory.Context context) {
        super(context, new PhaseJellyEntityModel(context.getPart(PhaseJellyEntityModel.LAYER)), 0.55f);
        this.addFeature(new EyesFeatureRenderer<>(this) {
            @Override
            public RenderLayer getEyesTexture() {
                return GLOW_LAYER;
            }
        });
    }

    @Override
    public Identifier getTexture(PhaseJellyEntity entity) {
        return TEXTURE;
    }
}
