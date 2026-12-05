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
 * 自动生成自 tools/ui-workbench/blueprints/plate_press_mk2.json。
 * 板材压制机 Mk.II (PRESS-MK2) — 流浪地球风格 Screen 实现模板。
 *
 * 接入方式：让目标 ScreenHandler 实现 TelemetrySource，或构造时传入 lambda 适配器。
 */
public class PlatePressMk2UegScreen<T extends ScreenHandler> extends UegMachineScreen<T> {

    public interface TelemetrySource extends UegMachineScreen.TelemetrySource {
    }

    private final UegMachineScreen.TelemetrySource data;

    public PlatePressMk2UegScreen(T handler, PlayerInventory inventory, Text title, UegMachineScreen.TelemetrySource data) {
        super(
                handler,
                inventory,
                title,
                PlatePressMk2UiSpec.TEXTURE,
                PlatePressMk2UiSpec.WIDTH,
                PlatePressMk2UiSpec.HEIGHT,
                PlatePressMk2UiSpec.THEME,
                PlatePressMk2UiSpec.MOTION
        );
        this.data = data;
    }

    @Override
    protected void renderUegWidgets(DrawContext context, int left, int top, int mouseX, int mouseY, float delta) {
        UegPrimitives.drawProgressIndicator(context, left + 48, top + 39, 66, 14, data.laneProgress(0), "press_piston", this.theme, this.motion);
        UegPrimitives.drawProgressIndicator(context, left + 48, top + 61, 66, 14, data.laneProgress(1), "press_piston", this.theme, this.motion);
        UegPrimitives.drawTelemetryText(context, this.textRenderer, data.format("2-LANE // {power_rate} J/T"), left + 20, top + 79, 134, "center", this.theme.textSecondary());
        UegPrimitives.drawSegmentedEnergyBar(context, left + 171, top + 38, 14, 38, data.energyRatio(), this.theme, this.motion);
        UegPrimitives.drawTelemetryText(context, this.textRenderer, data.format("{energy_pct}%"), left + 165, top + 79, 30, "center", this.theme.accentPrimary());
        UegPrimitives.drawStatusBeacon(context, left + 176, top + 7, 22, 9, data.status(), this.theme, this.motion);
    }

    @Override
    protected void renderUegTooltips(DrawContext context, int left, int top, int mouseX, int mouseY) {
        if (UegPrimitives.isInside(mouseX, mouseY, left + 48, top + 39, 66, 14)) {
            UegPrimitives.drawUegTooltip(context, this.textRenderer, mouseX, mouseY, this.width, this.height, this.theme, List.of(
                    Text.literal("LANE #1 // 通道 1"),
                    Text.literal("PROGRESS: " + Math.round(data.laneProgress(0) * 100) + "%")
            ));
            return;
        }
        if (UegPrimitives.isInside(mouseX, mouseY, left + 48, top + 61, 66, 14)) {
            UegPrimitives.drawUegTooltip(context, this.textRenderer, mouseX, mouseY, this.width, this.height, this.theme, List.of(
                    Text.literal("LANE #2 // 通道 2"),
                    Text.literal("PROGRESS: " + Math.round(data.laneProgress(1) * 100) + "%")
            ));
            return;
        }
        if (UegPrimitives.isInside(mouseX, mouseY, left + 171, top + 38, 14, 38)) {
            UegPrimitives.drawUegTooltip(context, this.textRenderer, mouseX, mouseY, this.width, this.height, this.theme, List.of(
                    Text.literal("POWER CORE // 储能监控"),
                    Text.literal(data.format("{energy_now} / {energy_max} E ({energy_pct}%)")),
                    Text.literal(data.format("RATE: {power_rate} J/t"))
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
