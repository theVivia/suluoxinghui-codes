package com.annihilation.client.ui;

import com.mojang.blaze3d.systems.RenderSystem;
import net.minecraft.client.gui.DrawContext;
import net.minecraft.client.gui.screen.ingame.HandledScreen;
import net.minecraft.entity.player.PlayerInventory;
import net.minecraft.screen.ScreenHandler;
import net.minecraft.text.Text;
import net.minecraft.util.Identifier;

/**
 * 流浪地球 / UEG 风格机器界面通用基类（Minecraft 1.21.1 Fabric）。
 *
 * 自动处理：
 * - 256×256 程序化底图绘制
 * - UEG 开机自检展开动效（SCAN_REVEAL / CENTER_EXPAND / TELEMETRY_LOCK）
 * - 环境低透明扫描线与角标锁定高光
 * - 子类只需覆写 renderUegWidgets() 即可接入所有动态仪表与工艺动画
 */
public abstract class UegMachineScreen<T extends ScreenHandler> extends HandledScreen<T> {

    protected final Identifier backgroundTexture;
    protected final UegTheme theme;
    protected final UegMotion motion;

    protected UegMachineScreen(
            T handler,
            PlayerInventory inventory,
            Text title,
            Identifier backgroundTexture,
            int width,
            int height,
            UegTheme theme,
            UegMotion.Spec motionSpec
    ) {
        super(handler, inventory, title);
        this.backgroundTexture = backgroundTexture;
        this.backgroundWidth = width;
        this.backgroundHeight = height;
        this.theme = theme;
        this.motion = new UegMotion(motionSpec);
    }

    @Override
    protected void init() {
        super.init();
        this.motion.triggerBoot();
        // UEG 顶栏由程序化底图与遥测组件绘制，隐藏原版左上/背包灰字避免重叠
        this.titleX = -10000;
        this.playerInventoryTitleX = -10000;
    }

    @Override
    public void removed() {
        // 开机动画使用 scissor；界面在动画中途关闭时必须恢复，否则世界渲染会被裁剪残留
        RenderSystem.disableScissor();
        super.removed();
    }

    @Override
    protected void drawBackground(DrawContext context, float delta, int mouseX, int mouseY) {
        int left = this.x;
        int top = this.y;
        float boot = this.motion.bootProgress();

        if (this.motion.isBooting()) {
            applyBootScissor(context, left, top, boot);
        }

        context.drawTexture(this.backgroundTexture, left, top, 0, 0, this.backgroundWidth, this.backgroundHeight);
        renderUegWidgets(context, left, top, mouseX, mouseY, delta);
        renderAmbientScanline(context, left, top);

        if (this.motion.isBooting()) {
            context.disableScissor();
            renderBootScanBeam(context, left, top, boot);
        }

        float flash = this.motion.lockFlashAlpha();
        if (flash > 0.01f) {
            UegPrimitives.drawCornerBrackets(
                    context, left, top, this.backgroundWidth, this.backgroundHeight,
                    8, UegTheme.withAlpha(this.theme.accentSecondary(), flash)
            );
        }
    }

    private void applyBootScissor(DrawContext context, int left, int top, float boot) {
        switch (this.motion.spec().bootMode()) {
            case SCAN_REVEAL -> {
                int revealH = Math.max(4, Math.round(this.backgroundHeight * boot));
                context.enableScissor(left, top, left + this.backgroundWidth, top + revealH);
            }
            case CENTER_EXPAND -> {
                int halfH = Math.max(2, Math.round((this.backgroundHeight / 2.0f) * boot));
                int midY = top + this.backgroundHeight / 2;
                context.enableScissor(left, midY - halfH, left + this.backgroundWidth, midY + halfH);
            }
            case TELEMETRY_LOCK -> {
                int pad = Math.round((1.0f - boot) * 14.0f);
                context.enableScissor(left, top, left + this.backgroundWidth, top + this.backgroundHeight);
                UegPrimitives.drawCornerBrackets(
                        context, left - pad, top - pad,
                        this.backgroundWidth + pad * 2, this.backgroundHeight + pad * 2,
                        10, this.theme.accentPrimary()
                );
            }
            case NONE -> {
            }
        }
    }

    private void renderBootScanBeam(DrawContext context, int left, int top, float boot) {
        if (this.motion.spec().bootMode() == UegMotion.BootMode.SCAN_REVEAL) {
            int beamY = top + Math.round(this.backgroundHeight * boot);
            context.fill(left + 4, beamY - 1, left + this.backgroundWidth - 4, beamY + 1, this.theme.accentSecondary());
        }
    }

    private void renderAmbientScanline(DrawContext context, int left, int top) {
        int scanY = this.motion.scanlineOffsetY(this.backgroundHeight - 6);
        if (scanY >= 0) {
            int col = UegTheme.withAlpha(this.theme.accentPrimary(), this.motion.spec().scanlineAlpha());
            context.fill(left + 4, top + 3 + scanY, left + this.backgroundWidth - 4, top + 4 + scanY, col);
        }
    }

    /** 子类覆写此方法绘制本机器的能量柱、工艺进度、波形与动态遥测读数 */
    protected abstract void renderUegWidgets(
            DrawContext context, int left, int top, int mouseX, int mouseY, float delta
    );

    @Override
    public void render(DrawContext context, int mouseX, int mouseY, float delta) {
        super.render(context, mouseX, mouseY, delta);
        drawMouseoverTooltip(context, mouseX, mouseY);
    }
}
