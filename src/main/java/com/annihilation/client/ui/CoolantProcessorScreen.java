package com.annihilation.client.ui;

import com.annihilation.Block.Machines.Entity.CoolantProcessorBlockEntity;
import com.annihilation.Block.ScreenHandler.CoolantProcessorScreenHandler;
import com.annihilation.client.ui.machines.CoolantProcessorUiSpec;
import net.minecraft.client.gui.DrawContext;
import net.minecraft.entity.player.PlayerInventory;
import net.minecraft.text.Text;
import net.minecraft.util.Util;

import java.util.List;

/**
 * 冷却液加工器 UEG 风格主控界面（210×184 扩展终端）：
 * - 左侧 H2O 进水储罐（深海蓝波纹液位）
 * - 中央萤石粉输入槽 + 电弧合成导流进度 + 实时能耗遥测（2,000 E/t）
 * - 右侧 COOL 冷却液成品储罐（荧光冰青波纹液位）+ 最右侧分段式 LED 能量柱
 */
public class CoolantProcessorScreen extends UegMachineScreen<CoolantProcessorScreenHandler> {

    private static final int WATER_COLOR = 0xFF2B95FF;
    private static final int WATER_CREST = 0xFF9AD4FF;
    private static final int COOLANT_COLOR = 0xFF2CEAD4;
    private static final int COOLANT_CREST = 0xFFB8FFF6;

    public CoolantProcessorScreen(CoolantProcessorScreenHandler handler, PlayerInventory inventory, Text title) {
        super(
                handler,
                inventory,
                title,
                CoolantProcessorUiSpec.TEXTURE,
                CoolantProcessorUiSpec.WIDTH,
                CoolantProcessorUiSpec.HEIGHT,
                CoolantProcessorUiSpec.THEME,
                CoolantProcessorUiSpec.MOTION
        );
    }

    private UegMotion.MachineStatus machineStatus() {
        if (handler.getCoolantAmount() >= CoolantProcessorBlockEntity.FLUID_CAPACITY) {
            return UegMotion.MachineStatus.FULL;
        }
        if (handler.getProgress() > 0) {
            return handler.getEnergy() < CoolantProcessorBlockEntity.ENERGY_PER_TICK
                    ? UegMotion.MachineStatus.WARNING
                    : UegMotion.MachineStatus.ACTIVE;
        }
        return UegMotion.MachineStatus.IDLE;
    }

    private void drawColoredFluidTank(DrawContext ctx, int x, int y, int w, int h, float ratio01, int fillColor, int crestColor) {
        float clamped = Math.max(0.0f, Math.min(1.0f, ratio01));
        if (clamped <= 0.005f) {
            return;
        }
        int innerW = Math.max(1, w - 4);
        int innerH = Math.max(1, h - 4);
        int fillH = Math.max(2, Math.round(innerH * clamped));
        int baseBottom = y + h - 2;
        int surfaceY = baseBottom - fillH;

        ctx.fill(x + 2, surfaceY, x + w - 2, baseBottom, UegTheme.withAlpha(fillColor, 0.80f));

        float t = (Util.getMeasuringTimeMs() / 1000.0f) * this.motion.spec().fluidWaveSpeedHz() * 4.0f;
        for (int dx = 0; dx < innerW; dx++) {
            int dy = Math.round((float) Math.sin(t + dx * 0.65f));
            int wy = Math.max(y + 2, Math.min(baseBottom - 1, surfaceY + dy));
            ctx.fill(x + 2 + dx, wy, x + 3 + dx, wy + 1, crestColor);
        }
        for (int b = 0; b < 3; b++) {
            float bPhase = ((Util.getMeasuringTimeMs() / 1200.0f) + b * 0.37f) % 1.0f;
            int bx = x + 3 + ((b * 5 + 2) % Math.max(1, innerW - 2));
            int by = baseBottom - 1 - Math.round(bPhase * Math.max(1, fillH - 2));
            if (by > surfaceY && by < baseBottom) {
                ctx.fill(bx, by, bx + 1, by + 1, UegTheme.withAlpha(0xFFFFFFFF, 0.55f));
            }
        }
    }

    @Override
    protected void renderUegWidgets(DrawContext context, int left, int top, int mouseX, int mouseY, float delta) {
        float water = handler.waterRatio();
        float coolant = handler.coolantRatio();
        float prog = handler.progressRatio();
        float energy = handler.energyRatio();

        // 左侧进水罐（深海蓝）
        drawColoredFluidTank(context, left + 21, top + 38, 20, 38, water, WATER_COLOR, WATER_CREST);
        UegPrimitives.drawTelemetryText(
                context, this.textRenderer, Math.round(water * 100) + "%",
                left + 15, top + 79, 32, "center", WATER_CREST
        );

        // 中央合成进度条与能耗遥测
        UegPrimitives.drawProgressIndicator(
                context, left + 80, top + 43, 36, 16, prog, "chevron_arrow", this.theme, this.motion
        );
        UegPrimitives.drawTelemetryText(
                context, this.textRenderer, "SYNTH " + Math.round(prog * 100) + "%",
                left + 56, top + 66, 62, "center", this.theme.accentPrimary()
        );
        UegPrimitives.drawTelemetryText(
                context, this.textRenderer,
                (handler.getProgress() > 0 ? CoolantProcessorBlockEntity.ENERGY_PER_TICK : 0) + " E/t",
                left + 56, top + 76, 62, "center", this.theme.textSecondary()
        );

        // 右侧成品冷却液罐（荧光冰青）
        drawColoredFluidTank(context, left + 133, top + 38, 20, 38, coolant, COOLANT_COLOR, COOLANT_CREST);
        UegPrimitives.drawTelemetryText(
                context, this.textRenderer, Math.round(coolant * 100) + "%",
                left + 127, top + 79, 32, "center", COOLANT_CREST
        );

        // 最右侧分段式 LED 能量柱
        UegPrimitives.drawSegmentedEnergyBar(
                context, left + 171, top + 38, 14, 38, energy, this.theme, this.motion
        );
        UegPrimitives.drawTelemetryText(
                context, this.textRenderer, Math.round(energy * 100) + "%",
                left + 165, top + 79, 30, "center", this.theme.accentPrimary()
        );

        // 顶栏状态灯
        UegPrimitives.drawStatusBeacon(
                context, left + 176, top + 7, 22, 9, machineStatus(), this.theme, this.motion
        );
    }

    @Override
    protected void renderUegTooltips(DrawContext context, int left, int top, int mouseX, int mouseY) {
        if (UegPrimitives.isInside(mouseX, mouseY, left + 21, top + 38, 20, 38)) {
            UegPrimitives.drawUegTooltip(context, this.textRenderer, mouseX, mouseY, this.width, this.height, this.theme, List.of(
                    Text.literal("WATER INPUT // 原料水储罐"),
                    Text.literal(handler.getWaterMb() + " / " + handler.getCapacityMb() + " mB (" + Math.round(handler.waterRatio() * 100) + "%)")
            ));
            return;
        }
        if (UegPrimitives.isInside(mouseX, mouseY, left + 133, top + 38, 20, 38)) {
            UegPrimitives.drawUegTooltip(context, this.textRenderer, mouseX, mouseY, this.width, this.height, this.theme, List.of(
                    Text.literal("CRYO COOLANT // 成品冷却液储罐"),
                    Text.literal(handler.getCoolantMb() + " / " + handler.getCapacityMb() + " mB (" + Math.round(handler.coolantRatio() * 100) + "%)")
            ));
            return;
        }
        if (UegPrimitives.isInside(mouseX, mouseY, left + 80, top + 43, 36, 16)) {
            UegPrimitives.drawUegTooltip(context, this.textRenderer, mouseX, mouseY, this.width, this.height, this.theme, List.of(
                    Text.literal("CRYO SYNTHESIS // 冷却液合成"),
                    Text.literal("进度: " + Math.round(handler.progressRatio() * 100) + "% (" + handler.getProgress() + " / " + CoolantProcessorBlockEntity.PROCESS_TICKS + " t)"),
                    Text.literal("配方: 1 萤石粉 + 1000 mB 水 -> 1000 mB 冷却液")
            ));
            return;
        }
        if (UegPrimitives.isInside(mouseX, mouseY, left + 171, top + 38, 14, 38)) {
            UegPrimitives.drawUegTooltip(context, this.textRenderer, mouseX, mouseY, this.width, this.height, this.theme, List.of(
                    Text.literal("POWER BUFFER // 能量缓存"),
                    Text.literal(handler.getEnergy() + " / " + CoolantProcessorBlockEntity.ENERGY_CAPACITY + " E (" + Math.round(handler.energyRatio() * 100) + "%)"),
                    Text.literal("能耗: " + CoolantProcessorBlockEntity.ENERGY_PER_TICK + " E/t")
            ));
            return;
        }
        if (UegPrimitives.isInside(mouseX, mouseY, left + 176, top + 7, 22, 9)) {
            UegPrimitives.drawUegTooltip(context, this.textRenderer, mouseX, mouseY, this.width, this.height, this.theme, List.of(
                    Text.literal("UEG STATUS // 终端状态"),
                    Text.literal("STATE: " + machineStatus().name())
            ));
        }
    }
}
