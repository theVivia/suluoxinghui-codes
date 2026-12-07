package com.annihilation.mixin.client;

import com.annihilation.Annihilation;
import net.fabricmc.fabric.impl.client.itemgroup.FabricCreativeGuiComponents;
import net.minecraft.util.Identifier;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Unique;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.ModifyArg;

/**
 * 绕过 fabric-item-group-api-v1 内置资源包优先级覆盖，
 * 将创造模式物品栏翻页箭头 (< | >) 强制定向至 UEG 电弧青暗钛贴图。
 */
@Mixin(FabricCreativeGuiComponents.ItemGroupButtonWidget.class)
public abstract class FabricCreativeButtonMixin {

    @Unique
    private static final Identifier ANNIHILATION_UEG_CREATIVE_BUTTONS =
            Annihilation.id("textures/gui/ueg_creative_buttons.png");

    @ModifyArg(
            method = "renderWidget",
            at = @At(
                    value = "INVOKE",
                    target = "Lnet/minecraft/client/gui/DrawContext;drawTexture(Lnet/minecraft/util/Identifier;IIFFIIII)V"
            ),
            index = 0
    )
    private Identifier annihilation$replaceCreativeArrowTexture(Identifier original) {
        return ANNIHILATION_UEG_CREATIVE_BUTTONS;
    }
}
