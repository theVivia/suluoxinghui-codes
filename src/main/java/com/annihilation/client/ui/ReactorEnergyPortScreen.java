package com.annihilation.client.ui;

import com.annihilation.Block.ScreenHandler.ReactorEnergyPortScreenHandler;
import com.annihilation.client.ui.machines.ReactorEnergyPortUiSpec;
import net.minecraft.client.gui.DrawContext;
import net.minecraft.entity.player.PlayerInventory;
import net.minecraft.text.Text;

import java.util.List;

/**
 * 反应堆能量输出口 UEG 风格界面（210×184 扩展终端）：
 * - 左侧高压输出母线 CRT 示波器 + 1M E 实时缓冲读数
 * - 右侧分段式 LED 能量柱 + 悬停 UEG 遥测卡片
 */
public class ReactorEnergyPortScreen extends UegMachineScreen<ReactorEnergyPortScreenHandler> {

    public ReactorEnergyPortScreen(ReactorEnergyPortScreenHandler handler, PlayerInventory inventory, Text title) {
        super(
                handler,
                inventory,
                title,
                ReactorEnergyPortUiSpec.TEXTURE,
                ReactorEnergyPortUiSpec.WIDTH,
                ReactorEnergyPortUiSpec.HEIGHT,
                ReactorEnergyPortUiSpec.THEME,
                ReactorEnergyPortUiSpec.MOTION
        );
    }

    private UegMotion.MachineStatus busStatus() {
        float r = handler.energyRatio();
        if (r >= 0.99f) {
            return UegMotion.MachineStatus.FULL;
        }
        return r > 0.005f ? UegMotion.MachineStatus.ACTIVE : UegMotion.MachineStatus.IDLE;
    }

    private static String formatCompact(long value) {
        if (value >= 1_000_000L) {
            String s = String.format(java.util.Locale.ROOT, "%.2f", value / 1_000_000.0);
            while (s.contains(".") && (s.endsWith("0") || s.endsWith("."))) {
                s = s.substring(0, s.length() - 1);
            }
            return s + "M";
        }
        if (value >= 10_000L) {
            String s = String.format(java.util.Locale.ROOT, "%.1f", value / 1_000.0);
            return (s.endsWith(".0") ? s.substring(0, s.length() - 2) : s) + "K";
        }
        return String.valueOf(value);
    }

    @Override
    protected void renderUegWidgets(DrawContext context, int left, int top, int mouseX, int mouseY, float delta) {
        float ratio = handler.energyRatio();
        int pct = Math.round(ratio * 100);

        UegPrimitives.drawWaveform(context, left + 20, top + 38, 134, 22,
                ratio > 0.005f ? Math.max(0.30f, ratio) : 0.08f, "electric", this.theme);

        UegPrimitives.drawTelemetryText(context, this.textRenderer, "HV OUTPUT BUFFER // 反应堆能量输出口",
                left + 20, top + 65, 134, "left", this.theme.textSecondary());
        UegPrimitives.drawTelemetryText(context, this.textRenderer,
                formatCompact(handler.getEnergy()) + " / " + formatCompact(handler.getCapacity()) + " E",
                left + 20, top + 75, 134, "left", this.theme.accentPrimary());

        UegPrimitives.drawSegmentedEnergyBar(context, left + 171, top + 38, 14, 38, ratio, this.theme, this.motion);
        UegPrimitives.drawTelemetryText(context, this.textRenderer, pct + "%",
                left + 165, top + 79, 30, "center", this.theme.accentPrimary());

        UegPrimitives.drawStatusBeacon(context, left + 176, top + 7, 22, 9, busStatus(), this.theme, this.motion);
    }

    @Override
    protected void renderUegTooltips(DrawContext context, int left, int top, int mouseX, int mouseY) {
        if (UegPrimitives.isInside(mouseX, mouseY, left + 171, top + 38, 14, 38)) {
            int pct = Math.round(handler.energyRatio() * 100);
            UegPrimitives.drawUegTooltip(context, this.textRenderer, mouseX, mouseY, this.width, this.height, this.theme, List.of(
                    Text.literal("HV POWER BUS // 高压输出缓冲"),
                    Text.literal(handler.getEnergy() + " / " + handler.getCapacity() + " E (" + pct + "%)")
            ));
            return;
        }
        if (UegPrimitives.isInside(mouseX, mouseY, left + 176, top + 7, 22, 9)) {
            UegPrimitives.drawUegTooltip(context, this.textRenderer, mouseX, mouseY, this.width, this.height, this.theme, List.of(
                    Text.literal("POWER PORT // 能量输出口"),
                    Text.literal("STATE: " + busStatus().name())
            ));
        }
    }
}
