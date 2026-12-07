package com.annihilation.aether.client.render;

import com.annihilation.aether.block.UegChargingDockBlock;
import com.annihilation.aether.block.UegChargingDockBlockEntity;
import net.minecraft.client.render.LightmapTextureManager;
import net.minecraft.client.render.OverlayTexture;
import net.minecraft.client.render.VertexConsumerProvider;
import net.minecraft.client.render.block.entity.BlockEntityRenderer;
import net.minecraft.client.render.block.entity.BlockEntityRendererFactory;
import net.minecraft.client.render.item.ItemRenderer;
import net.minecraft.client.render.model.json.ModelTransformationMode;
import net.minecraft.client.util.math.MatrixStack;
import net.minecraft.item.ItemStack;
import net.minecraft.util.math.RotationAxis;
import net.minecraft.world.World;

/**
 * UEG 通用能量充能底座 3D 悬浮旋转展示渲染器：
 * 将置入或扔入底座的可充能武器/装备悬浮于底座磁力环上方平滑自转并轻微呼吸起伏。
 */
public class UegChargingDockBlockEntityRenderer implements BlockEntityRenderer<UegChargingDockBlockEntity> {

    private final ItemRenderer itemRenderer;

    public UegChargingDockBlockEntityRenderer(BlockEntityRendererFactory.Context ctx) {
        this.itemRenderer = ctx.getItemRenderer();
    }

    @Override
    public void render(UegChargingDockBlockEntity entity, float tickDelta, MatrixStack matrices,
                       VertexConsumerProvider vertexConsumers, int light, int overlay) {
        ItemStack stack = entity.getDockedStack();
        if (stack.isEmpty()) {
            return;
        }
        World world = entity.getWorld();
        boolean charging = entity.getCachedState().contains(UegChargingDockBlock.CHARGING)
                && entity.getCachedState().get(UegChargingDockBlock.CHARGING);

        float time = world != null ? (world.getTime() + tickDelta) : tickDelta;
        float bob = (float) Math.sin(time * 0.12f) * 0.055f;
        float spinSpeed = charging ? 3.8f : 1.8f;
        float angleDeg = (time * spinSpeed) % 360.0f;

        matrices.push();
        matrices.translate(0.5, 0.78 + bob, 0.5);
        matrices.multiply(RotationAxis.POSITIVE_Y.rotationDegrees(angleDeg));
        matrices.scale(0.85f, 0.85f, 0.85f);

        int renderLight = charging ? LightmapTextureManager.MAX_LIGHT_COORDINATE : light;
        itemRenderer.renderItem(stack, ModelTransformationMode.GROUND, renderLight,
                OverlayTexture.DEFAULT_UV, matrices, vertexConsumers, world, 0);
        matrices.pop();
    }
}
