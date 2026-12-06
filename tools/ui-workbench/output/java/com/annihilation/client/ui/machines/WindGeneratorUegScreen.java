package com.annihilation.client.ui.machines;

import com.annihilation.client.ui.UegMachineScreen;
import com.annihilation.client.ui.UegMotion;
import com.annihilation.client.ui.UegPrimitives;
import net.minecraft.client.gui.DrawContext;
import net.minecraft.entity.player.PlayerInventory;
import net.minecraft.screen.ScreenHandler;
import net.minecraft.text.Text;

import java.util.List;

/**
 * 自动生成自 tools/ui-workbench/blueprints/wind_generator.json。
 * 风力发电机 (WINDGEN-01) — 流浪地球风格 Screen 实现模板。
 *
 * 接入方式：让目标 ScreenHandler 实现 TelemetrySource，或构造时传入 lambda 适配器。
 */
public class WindGeneratorUegScreen<T extends ScreenHandler> extends UegMachineScreen<T> {

    public interface TelemetrySource extends UegMachineScreen.TelemetrySource {
    }

    private final UegMachineScreen.TelemetrySource data;

    public WindGeneratorUegScreen(T handler, PlayerInventory inventory, Text title, UegMachineScreen.TelemetrySource data) {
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

    @Override
    protected void renderUegTooltips(DrawContext context, int left, int top, int mouseX, int mouseY) {
        if (UegPrimitives.isInside(mouseX, mouseY, left + 20, top + 38, 84, 28)) {
            UegPrimitives.drawUegTooltip(context, this.textRenderer, mouseX, mouseY, this.width, this.height, this.theme, List.of(
                    Text.literal("AERO TURBINE // 风力气动波形"),
                    Text.literal(data.format("ALTITUDE Y={altitude_y} · +{power_rate} E/t"))
            ));
            return;
        }
        if (UegPrimitives.isInside(mouseX, mouseY, left + 20, top + 70, 84, 12)) {
            UegPrimitives.drawUegTooltip(context, this.textRenderer, mouseX, mouseY, this.width, this.height, this.theme, List.of(
                    Text.literal("PROCESS // 工艺进度"),
                    Text.literal(data.format("PROGRESS: {progress_pct}%"))
            ));
            return;
        }
        if (UegPrimitives.isInside(mouseX, mouseY, left + 171, top + 38, 14, 38)) {
            UegPrimitives.drawUegTooltip(context, this.textRenderer, mouseX, mouseY, this.width, this.height, this.theme, List.of(
                    Text.literal("POWER CORE // 储能监控"),
                    Text.literal(data.format("{energy_now} / {energy_max} E ({energy_pct}%)")),
                    Text.literal(data.format("RATE: {power_rate} E/t"))
            ));
            return;
        }
        if (UegPrimitives.isInside(mouseX, mouseY, left + 176, top + 7, 22, 9)) {
            UegPrimitives.drawUegTooltip(context, this.textRenderer, mouseX, mouseY, this.width, this.height, this.theme, List.of(
                    Text.literal("UEG STATUS // 终端状态"),
                    Text.literal("STATE: " + data.status().name())
            ));
            return;
        }
    }
}
