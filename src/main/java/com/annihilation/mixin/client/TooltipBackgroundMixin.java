package com.annihilation.mixin.client;

import net.minecraft.client.gui.DrawContext;
import net.minecraft.client.gui.tooltip.TooltipBackgroundRenderer;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

/**
 * 将原版 Minecraft 默认暗紫色悬浮说明框全局重制为 UEG 深空暗钛 + 霓虹青工业框，
 * 与全套 UEG 机器界面、随身终端及全景科技树保持 100% 视觉统一且文字高对比清晰可读。
 */
@Mixin(TooltipBackgroundRenderer.class)
public final class TooltipBackgroundMixin {

    private static final int OUTER_SHADOW = 0xE8040910;
    private static final int INNER_BG = 0xF20A1320;
    private static final int BORDER_TOP = 0xE622D3EE;
    private static final int BORDER_BOTTOM = 0xCC0E7490;
    private static final int CORNER_ACCENT = 0xFF7DD3FC;

    @Inject(method = "render", at = @At("HEAD"), cancellable = true)
    private static void annihilation$renderUegTooltip(DrawContext context, int x, int y, int width, int height, int z, CallbackInfo ci) {
        int left = x - 3;
        int top = y - 3;
        int right = x + width + 3;
        int bottom = y + height + 3;

        // 外层深空暗钛切角阴影底（上下左右缩进 1px 形成工业微切角）
        context.fill(left - 1, top, right + 1, bottom, z, OUTER_SHADOW);
        context.fill(left, top - 1, right, bottom + 1, z, OUTER_SHADOW);

        // 主体深蓝暗钛半透明玻璃底板
        context.fill(left, top, right, bottom, z, INNER_BG);

        // 1px 霓虹青 -> 深青渐变边框
        context.fill(left, top, right, top + 1, z, BORDER_TOP);
        context.fill(left, bottom - 1, right, bottom, z, BORDER_BOTTOM);
        context.fillGradient(left, top + 1, left + 1, bottom - 1, z, BORDER_TOP, BORDER_BOTTOM);
        context.fillGradient(right - 1, top + 1, right, bottom - 1, z, BORDER_TOP, BORDER_BOTTOM);

        // 四角 2px 战术锁定高光像素
        context.fill(left, top, left + 2, top + 1, z, CORNER_ACCENT);
        context.fill(right - 2, top, right, top + 1, z, CORNER_ACCENT);
        context.fill(left, bottom - 1, left + 2, bottom, z, CORNER_ACCENT);
        context.fill(right - 2, bottom - 1, right, bottom, z, CORNER_ACCENT);

        ci.cancel();
    }
}
