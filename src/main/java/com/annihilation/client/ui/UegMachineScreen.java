package com.annihilation.client.ui;

import net.minecraft.client.gui.DrawContext;
import net.minecraft.client.gui.screen.ingame.HandledScreen;
import net.minecraft.entity.player.PlayerInventory;
import net.minecraft.screen.ScreenHandler;
import net.minecraft.text.Text;
import net.minecraft.util.Identifier;
import net.minecraft.util.Util;

/**
 * 流浪地球 / UEG 风格机器界面通用基类（Minecraft 1.21.1 Fabric）。
 *
 * 自动处理：
 * - 256×256 程序化底图绘制
 * - UEG 全息扫描遮罩开机自检动效（绝不使用 GL Scissor，避免污染世界渲染视口且同步覆盖槽位物品）
 * - 环境低透明扫描线、角标锁定高光与悬停槽位准星
 * - 子类只需覆写 renderUegWidgets() 即可接入所有动态仪表与工艺动画
 */
public abstract class UegMachineScreen<T extends ScreenHandler> extends HandledScreen<T> {

    /** 统一 UEG 遥测数据源接口（所有机器 Screen 共享，支持单路、7 路并行、能量、流体与燃烧遥测） */
    public interface TelemetrySource {
        float progress();
        default float secondaryProgress() { return 0.0f; }
        default float laneProgress(int lane) {
            if (lane == 0) return progress();
            if (lane == 1) return secondaryProgress();
            return 0.0f;
        }
        default float energyRatio() { return 0.0f; }
        default float fluidRatio() { return 0.0f; }
        default float burnRatio() { return 0.0f; }
        default long energyNow() { return 0L; }
        default long energyMax() { return 0L; }
        default int fluidMb() { return 0; }
        default int powerRate() { return 0; }
        default int altitudeY() { return 64; }
        default UegMotion.MachineStatus status() {
            if (progress() > 0.0f || secondaryProgress() > 0.0f || burnRatio() > 0.0f || powerRate() > 0) {
                return UegMotion.MachineStatus.ACTIVE;
            }
            for (int i = 2; i < 7; i++) {
                if (laneProgress(i) > 0.0f) {
                    return UegMotion.MachineStatus.ACTIVE;
                }
            }
            return UegMotion.MachineStatus.IDLE;
        }
        default String format(String template) {
            if (template == null) {
                return "";
            }
            return template
                    .replace("{progress_pct}", String.valueOf(Math.round(progress() * 100)))
                    .replace("{progress_2_pct}", String.valueOf(Math.round(secondaryProgress() * 100)))
                    .replace("{energy_pct}", String.valueOf(Math.round(energyRatio() * 100)))
                    .replace("{energy_now}", String.valueOf(energyNow()))
                    .replace("{energy_max}", String.valueOf(energyMax()))
                    .replace("{fluid_mb}", String.valueOf(fluidMb()))
                    .replace("{burn_pct}", String.valueOf(Math.round(burnRatio() * 100)))
                    .replace("{power_rate}", String.valueOf(powerRate()))
                    .replace("{altitude_y}", String.valueOf(altitudeY()));
        }
    }

    protected final Identifier backgroundTexture;
    protected final UegTheme theme;
    protected final UegMotion motion;
    private boolean bootedOnce = false;
    private long frameNowMs;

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
        if (!this.bootedOnce) {
            this.motion.triggerBoot();
            this.bootedOnce = true;
        }
        // UEG 顶栏由程序化底图与遥测组件绘制，隐藏原版左上/背包灰字避免重叠
        this.titleX = -10000;
        this.playerInventoryTitleX = -10000;
    }

    @Override
    protected void drawBackground(DrawContext context, float delta, int mouseX, int mouseY) {
        int left = this.x;
        int top = this.y;

        context.drawTexture(this.backgroundTexture, left, top, 0, 0, this.backgroundWidth, this.backgroundHeight);
        renderChineseTitlePlaque(context, left, top);
        renderUegWidgets(context, left, top, mouseX, mouseY, delta);
        renderAmbientScanline(context, left, top, this.frameNowMs);
    }

    /**
     * 在 UEG 面板顶部正上方绘制实体汉字铭牌框（非手画像素字，直接渲染高清中文字体），
     * 边框、指示条与时代徽章严格对应当前机器的 UegTheme 配色，解决同时代工业机脸盲问题。
     */
    protected void renderChineseTitlePlaque(DrawContext context, int left, int top) {
        if (this.title == null || this.textRenderer == null) {
            return;
        }
        int textW = this.textRenderer.getWidth(this.title);
        int boxW = Math.min(this.backgroundWidth - 4, Math.max(84, textW + 22));
        int boxH = 14;
        int bx = left + (this.backgroundWidth - boxW) / 2;
        int by = Math.max(2, top - boxH - 2);

        // 外框与深色内舱（严格匹配当前 UegTheme 时代色板）
        context.fill(bx, by, bx + boxW, by + boxH, this.theme.borderDim());
        context.fill(bx + 1, by + 1, bx + boxW - 1, by + boxH - 1, this.theme.bgOuter());
        // 顶部 1px 时代主强调条与左右装饰切角块
        context.fill(bx + 2, by, bx + boxW - 2, by + 1, this.theme.accentPrimary());
        context.fill(bx + 2, by + 3, bx + 4, by + boxH - 3, this.theme.accentPrimary());
        context.fill(bx + boxW - 4, by + 3, bx + boxW - 2, by + boxH - 3, this.theme.accentSecondary());
        // 底部与主机框的 2px 连接桥接柱
        int bridgeX = left + this.backgroundWidth / 2;
        context.fill(bridgeX - 10, by + boxH, bridgeX + 10, top, this.theme.borderMid());
        context.fill(bridgeX - 8, by + boxH, bridgeX + 8, top, this.theme.bgPanel());

        // 高清居中实字汉字标题（带微阴影确保清晰可读）
        int tx = bx + (boxW - textW) / 2;
        int ty = by + 3;
        context.drawText(this.textRenderer, this.title, tx, ty, this.theme.textPrimary(), true);
    }

    private void renderBootOverlay(DrawContext context, int left, int top, long nowMs) {
        boolean booting = this.motion.isBooting(nowMs);
        float boot = this.motion.bootProgress(nowMs);
        float flash = this.motion.lockFlashAlpha(nowMs);

        if (!booting && flash <= 0.01f) {
            return;
        }

        context.getMatrices().push();
        try {
            // z = 320f：覆盖 3D 槽位物品与数量文字，但位于原版 Tooltip（z = 400）之下
            context.getMatrices().translate(0.0f, 0.0f, 320.0f);

            if (booting) {
                switch (this.motion.spec().bootMode()) {
                    case SCAN_REVEAL -> {
                        int beamY = top + Math.round(this.backgroundHeight * boot);
                        int shutterTop = Math.max(top + 2, Math.min(top + this.backgroundHeight - 2, beamY));
                        if (shutterTop < top + this.backgroundHeight - 2) {
                            context.fill(
                                    left + 2, shutterTop,
                                    left + this.backgroundWidth - 2, top + this.backgroundHeight - 2,
                                    UegTheme.withAlpha(this.theme.bgOuter(), 0.92f)
                            );
                        }
                        int glowTop = Math.max(top + 2, beamY - 5);
                        if (beamY > glowTop) {
                            context.fill(
                                    left + 4, glowTop,
                                    left + this.backgroundWidth - 4, beamY,
                                    UegTheme.withAlpha(this.theme.accentPrimary(), 0.25f)
                            );
                        }
                        context.fill(
                                left + 4, Math.max(top + 2, beamY - 1),
                                left + this.backgroundWidth - 4, Math.min(top + this.backgroundHeight - 2, beamY + 1),
                                this.theme.accentSecondary()
                        );
                    }
                    case CENTER_EXPAND -> {
                        int midY = top + this.backgroundHeight / 2;
                        int halfH = Math.max(2, Math.round((this.backgroundHeight / 2.0f) * boot));
                        int topEdge = Math.max(top + 2, midY - halfH);
                        int botEdge = Math.min(top + this.backgroundHeight - 2, midY + halfH);
                        int shutterCol = UegTheme.withAlpha(this.theme.bgOuter(), 0.92f);

                        if (topEdge > top + 2) {
                            context.fill(left + 2, top + 2, left + this.backgroundWidth - 2, topEdge, shutterCol);
                            context.fill(left + 4, topEdge, left + this.backgroundWidth - 4, Math.min(botEdge, topEdge + 1), this.theme.accentSecondary());
                        }
                        if (botEdge < top + this.backgroundHeight - 2) {
                            context.fill(left + 2, botEdge, left + this.backgroundWidth - 2, top + this.backgroundHeight - 2, shutterCol);
                            context.fill(left + 4, Math.max(topEdge, botEdge - 1), left + this.backgroundWidth - 4, botEdge, this.theme.accentSecondary());
                        }
                    }
                    case TELEMETRY_LOCK -> {
                        float veilAlpha = Math.max(0.0f, (1.0f - boot) * 0.55f);
                        if (veilAlpha > 0.01f) {
                            context.fill(
                                    left + 2, top + 2,
                                    left + this.backgroundWidth - 2, top + this.backgroundHeight - 2,
                                    UegTheme.withAlpha(this.theme.bgOuter(), veilAlpha)
                            );
                        }
                        int pad = Math.round((1.0f - boot) * 12.0f);
                        UegPrimitives.drawCornerBrackets(
                                context, left - pad, top - pad,
                                this.backgroundWidth + pad * 2, this.backgroundHeight + pad * 2,
                                10, this.theme.accentSecondary()
                        );
                    }
                    case NONE -> {
                    }
                }
            }

            if (flash > 0.01f) {
                UegPrimitives.drawCornerBrackets(
                        context, left, top, this.backgroundWidth, this.backgroundHeight,
                        8, UegTheme.withAlpha(this.theme.accentSecondary(), flash)
                );
            }
        } finally {
            context.getMatrices().pop();
        }
    }

    private void renderAmbientScanline(DrawContext context, int left, int top, long nowMs) {
        int bandTop = top + 22;
        int bandHeight = Math.max(1, this.backgroundHeight - 30);
        int scanY = this.motion.scanlineOffsetY(bandHeight, nowMs);
        if (scanY >= 0) {
            int col = UegTheme.withAlpha(this.theme.accentPrimary(), this.motion.spec().scanlineAlpha());
            int py = bandTop + scanY;
            context.fill(left + 6, py, left + this.backgroundWidth - 6, py + 1, col);
        }
    }

    /** 子类覆写此方法绘制本机器的能量柱、工艺进度、波形与动态遥测读数 */
    protected abstract void renderUegWidgets(
            DrawContext context, int left, int top, int mouseX, int mouseY, float delta
    );

    /** 子类可覆写此方法绘制仪表悬停时的 UEG 科技遥测卡片（默认空实现，不与物品 Tooltip 冲突） */
    protected void renderUegTooltips(DrawContext context, int left, int top, int mouseX, int mouseY) {
    }

    @Override
    public void render(DrawContext context, int mouseX, int mouseY, float delta) {
        long nowMs = Util.getMeasuringTimeMs();
        this.frameNowMs = nowMs;
        super.render(context, mouseX, mouseY, delta);

        boolean booting = this.motion.isBooting(nowMs);
        if (!booting && this.motion.spec().hoverReticleEnabled() && this.focusedSlot != null) {
            context.getMatrices().push();
            try {
                context.getMatrices().translate(0.0f, 0.0f, 300.0f);
                UegPrimitives.drawSlotBrackets(
                        context,
                        this.x + this.focusedSlot.x - 1,
                        this.y + this.focusedSlot.y - 1,
                        18,
                        18,
                        this.theme
                );
            } finally {
                context.getMatrices().pop();
            }
        }

        renderBootOverlay(context, this.x, this.y, nowMs);

        if (!booting) {
            drawMouseoverTooltip(context, mouseX, mouseY);
            if (this.focusedSlot == null && this.handler.getCursorStack().isEmpty()) {
                renderUegTooltips(context, this.x, this.y, mouseX, mouseY);
            }
        }
    }
}
