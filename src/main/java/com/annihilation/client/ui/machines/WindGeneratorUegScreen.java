package com.annihilation.client.ui.machines;

import com.annihilation.client.ui.UegMachineScreen;
import com.annihilation.client.ui.UegMotion;
import com.annihilation.client.ui.UegPrimitives;
import net.minecraft.client.gui.DrawContext;
import net.minecraft.entity.player.PlayerInventory;
import net.minecraft.screen.ScreenHandler;
import net.minecraft.text.Text;

/**
 * 自动生成自 tools/ui-workbench/blueprints/wind_generator.json。
 * 风力发电机 (WINDGEN-01) — 流浪地球风格 Screen 实现模板。
 *
 * 接入方式：让目标 ScreenHandler 实现 TelemetrySource，或构造时传入 lambda 适配器。
 */
public class WindGeneratorUegScreen<T extends ScreenHandler> extends UegMachineScreen<T> {

    public interface TelemetrySource {
        float progress();
        default float secondaryProgress() { return 0.0f; }
        default float energyRatio() { return 0.0f; }
        default float fluidRatio() { return 0.0f; }
        default float burnRatio() { return 0.0f; }
        default UegMotion.MachineStatus status() {
            return progress() > 0.0f ? UegMotion.MachineStatus.ACTIVE : UegMotion.MachineStatus.IDLE;
        }
        default String format(String template) {
            return template
                    .replace("{progress_pct}", String.valueOf(Math.round(progress() * 100)))
                    .replace("{energy_pct}", String.valueOf(Math.round(energyRatio() * 100)))
                    .replace("{burn_pct}", String.valueOf(Math.round(burnRatio() * 100)));
        }
    }

    private final TelemetrySource data;

    public WindGeneratorUegScreen(T handler, PlayerInventory inventory, Text title, TelemetrySource data) {
        super(
                handler,
                inventory,
                title,
                WindGeneratorUiSpec.TEXTURE,
                WindGeneratorUiSpec.WIDTH,
                WindGeneratorUiSpec.HEIGHT,
                WindGeneratorUiSpec.THEME,
                WindGeneratorUiSpec.MOTION
        );
        this.data = data;
    }

    @Override
    protected void renderUegWidgets(DrawContext context, int left, int top, int mouseX, int mouseY, float delta) {
        UegPrimitives.drawWaveform(context, left + 20, top + 38, 84, 28, data.progress(), "wind", this.theme);
        UegPrimitives.drawProgressIndicator(context, left + 20, top + 70, 84, 12, data.progress(), "chevron_arrow", this.theme, this.motion);
        UegPrimitives.drawTelemetryText(context, this.textRenderer, data.format("ALTITUDE"), left + 110, top + 39, 46, "left", this.theme.textSecondary());
        UegPrimitives.drawTelemetryText(context, this.textRenderer, data.format("Y = {altitude_y}"), left + 110, top + 48, 46, "left", this.theme.accentPrimary());
        UegPrimitives.drawTelemetryText(context, this.textRenderer, data.format("OUTPUT"), left + 110, top + 60, 46, "left", this.theme.textSecondary());
        UegPrimitives.drawTelemetryText(context, this.textRenderer, data.format("+{power_rate} E/t"), left + 110, top + 69, 46, "left", this.theme.accentPrimary());
        UegPrimitives.drawSegmentedEnergyBar(context, left + 171, top + 38, 14, 38, data.energyRatio(), this.theme, this.motion);
        UegPrimitives.drawTelemetryText(context, this.textRenderer, data.format("{energy_pct}%"), left + 165, top + 79, 30, "center", this.theme.accentPrimary());
        UegPrimitives.drawStatusBeacon(context, left + 176, top + 7, 22, 9, data.status(), this.theme, this.motion);
    }
}
