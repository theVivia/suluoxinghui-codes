package com.annihilation.aether.client.render;

import com.annihilation.Annihilation;
import com.annihilation.aether.entity.IsotopeWraithEntity;
import net.minecraft.client.render.RenderLayer;
import net.minecraft.client.render.entity.EntityRendererFactory;
import net.minecraft.client.render.entity.MobEntityRenderer;
import net.minecraft.client.render.entity.feature.EyesFeatureRenderer;
import net.minecraft.util.Identifier;

public class IsotopeWraithEntityRenderer extends MobEntityRenderer<IsotopeWraithEntity, IsotopeWraithEntityModel> {

    public static final Identifier TEXTURE = Annihilation.id("textures/entity/isotope_wraith.png");
    public static final RenderLayer GLOW_LAYER = RenderLayer.getEyes(Annihilation.id("textures/entity/isotope_wraith_glow.png"));

    public IsotopeWraithEntityRenderer(EntityRendererFactory.Context context) {
        super(context, new IsotopeWraithEntityModel(context.getPart(IsotopeWraithEntityModel.LAYER)), 0.55f);
        this.addFeature(new EyesFeatureRenderer<>(this) {
            @Override
            public RenderLayer getEyesTexture() {
                return GLOW_LAYER;
            }
        });
    }

    @Override
    public Identifier getTexture(IsotopeWraithEntity entity) {
        return TEXTURE;
    }
}
