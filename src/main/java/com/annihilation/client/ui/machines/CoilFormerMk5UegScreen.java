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
 * 自动生成自 tools/ui-workbench/blueprints/coil_former_mk5.json。
 * 线圈成型器 Mk.V (COILFRM-MK5) — 流浪地球风格 Screen 实现模板。
 *
 * 接入方式：让目标 ScreenHandler 实现 TelemetrySource，或构造时传入 lambda 适配器。
 */
public class CoilFormerMk5UegScreen<T extends ScreenHandler> extends UegMachineScreen<T> {

    public interface TelemetrySource extends UegMachineScreen.TelemetrySource {
    }

    private final UegMachineScreen.TelemetrySource data;

    public CoilFormerMk5UegScreen(T handler, PlayerInventory inventory, Text title, UegMachineScreen.TelemetrySource data) {
        super(
                handler,
                inventory,
                title,
                CoilFormerMk5UiSpec.TEXTURE,
                CoilFormerMk5UiSpec.WIDTH,
                CoilFormerMk5UiSpec.HEIGHT,
                CoilFormerMk5UiSpec.THEME,
                CoilFormerMk5UiSpec.MOTION
        );
        this.data = data;
    }

    @Override
    protected void renderUegWidgets(DrawContext context, int left, int top, int mouseX, int mouseY, float delta) {
        UegPrimitives.drawProgressIndicator(context, left + 18, top + 56, 18, 10, data.laneProgress(0), "vertical_flow", this.theme, this.motion);
        UegPrimitives.drawProgressIndicator(context, left + 38, top + 56, 18, 10, data.laneProgress(1), "vertical_flow", this.theme, this.motion);
        UegPrimitives.drawProgressIndicator(context, left + 58, top + 56, 18, 10, data.laneProgress(2), "vertical_flow", this.theme, this.motion);
        UegPrimitives.drawProgressIndicator(context, left + 78, top + 56, 18, 10, data.laneProgress(3), "vertical_flow", this.theme, this.motion);
        UegPrimitives.drawProgressIndicator(context, left + 98, top + 56, 18, 10, data.laneProgress(4), "vertical_flow", this.theme, this.motion);
        UegPrimitives.drawProgressIndicator(context, left + 118, top + 56, 18, 10, data.laneProgress(5), "vertical_flow", this.theme, this.motion);
        UegPrimitives.drawProgressIndicator(context, left + 138, top + 56, 18, 10, data.laneProgress(6), "vertical_flow", this.theme, this.motion);
        UegPrimitives.drawSegmentedEnergyBar(context, left + 171, top + 38, 14, 38, data.energyRatio(), this.theme, this.motion);
        UegPrimitives.drawTelemetryText(context, this.textRenderer, data.format("{energy_pct}%"), left + 165, top + 79, 30, "center", this.theme.accentPrimary());
        UegPrimitives.drawStatusBeacon(context, left + 176, top + 7, 22, 9, data.status(), this.theme, this.motion);
    }

    @Override
    protected void renderUegTooltips(DrawContext context, int left, int top, int mouseX, int mouseY) {
        if (UegPrimitives.isInside(mouseX, mouseY, left + 18, top + 56, 18, 10)) {
            UegPrimitives.drawUegTooltip(context, this.textRenderer, mouseX, mouseY, this.width, this.height, this.theme, List.of(
                    Text.literal("LANE #1 // 通道 1"),
                    Text.literal("PROGRESS: " + Math.round(data.laneProgress(0) * 100) + "%")
            ));
            return;
        }
        if (UegPrimitives.isInside(mouseX, mouseY, left + 38, top + 56, 18, 10)) {
            UegPrimitives.drawUegTooltip(context, this.textRenderer, mouseX, mouseY, this.width, this.height, this.theme, List.of(
                    Text.literal("LANE #2 // 通道 2"),
                    Text.literal("PROGRESS: " + Math.round(data.laneProgress(1) * 100) + "%")
            ));
            return;
        }
        if (UegPrimitives.isInside(mouseX, mouseY, left + 58, top + 56, 18, 10)) {
            UegPrimitives.drawUegTooltip(context, this.textRenderer, mouseX, mouseY, this.width, this.height, this.theme, List.of(
                    Text.literal("LANE #3 // 通道 3"),
                    Text.literal("PROGRESS: " + Math.round(data.laneProgress(2) * 100) + "%")
            ));
            return;
        }
        if (UegPrimitives.isInside(mouseX, mouseY, left + 78, top + 56, 18, 10)) {
            UegPrimitives.drawUegTooltip(context, this.textRenderer, mouseX, mouseY, this.width, this.height, this.theme, List.of(
                    Text.literal("LANE #4 // 通道 4"),
                    Text.literal("PROGRESS: " + Math.round(data.laneProgress(3) * 100) + "%")
            ));
            return;
        }
        if (UegPrimitives.isInside(mouseX, mouseY, left + 98, top + 56, 18, 10)) {
            UegPrimitives.drawUegTooltip(context, this.textRenderer, mouseX, mouseY, this.width, this.height, this.theme, List.of(
                    Text.literal("LANE #5 // 通道 5"),
                    Text.literal("PROGRESS: " + Math.round(data.laneProgress(4) * 100) + "%")
            ));
            return;
        }
        if (UegPrimitives.isInside(mouseX, mouseY, left + 118, top + 56, 18, 10)) {
            UegPrimitives.drawUegTooltip(context, this.textRenderer, mouseX, mouseY, this.width, this.height, this.theme, List.of(
                    Text.literal("LANE #6 // 通道 6"),
                    Text.literal("PROGRESS: " + Math.round(data.laneProgress(5) * 100) + "%")
            ));
            return;
        }
        if (UegPrimitives.isInside(mouseX, mouseY, left + 138, top + 56, 18, 10)) {
            UegPrimitives.drawUegTooltip(context, this.textRenderer, mouseX, mouseY, this.width, this.height, this.theme, List.of(
                    Text.literal("LANE #7 // 通道 7"),
                    Text.literal("PROGRESS: " + Math.round(data.laneProgress(6) * 100) + "%")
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
