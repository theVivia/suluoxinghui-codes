package com.annihilation.aether.client.render;

import com.annihilation.Annihilation;
import com.annihilation.aether.entity.PyroclastAutomatonEntity;
import net.minecraft.client.render.RenderLayer;
import net.minecraft.client.render.entity.EntityRendererFactory;
import net.minecraft.client.render.entity.MobEntityRenderer;
import net.minecraft.client.render.entity.feature.EyesFeatureRenderer;
import net.minecraft.util.Identifier;

public class PyroclastAutomatonEntityRenderer extends MobEntityRenderer<PyroclastAutomatonEntity, PyroclastAutomatonEntityModel> {

    public static final Identifier TEXTURE = Annihilation.id("textures/entity/pyroclast_automaton.png");
    public static final RenderLayer GLOW_LAYER = RenderLayer.getEyes(Annihilation.id("textures/entity/pyroclast_automaton_glow.png"));

    public PyroclastAutomatonEntityRenderer(EntityRendererFactory.Context context) {
        super(context, new PyroclastAutomatonEntityModel(context.getPart(PyroclastAutomatonEntityModel.LAYER)), 0.85f);
        this.addFeature(new EyesFeatureRenderer<>(this) {
            @Override
            public RenderLayer getEyesTexture() {
                return GLOW_LAYER;
            }
        });
    }

    @Override
    public Identifier getTexture(PyroclastAutomatonEntity entity) {
        return TEXTURE;
    }
}
