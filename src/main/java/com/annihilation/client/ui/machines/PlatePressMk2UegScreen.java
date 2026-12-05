package com.annihilation.client.ui.machines;

import com.annihilation.client.ui.UegMachineScreen;
import com.annihilation.client.ui.UegMotion;
import com.annihilation.client.ui.UegPrimitives;
import net.minecraft.client.gui.DrawContext;
import net.minecraft.entity.player.PlayerInventory;
import net.minecraft.screen.ScreenHandler;
import net.minecraft.text.Text;

/**
 * 自动生成自 tools/ui-workbench/blueprints/plate_press_mk2.json。
 * 板材压制机 Mk.II (PRESS-02) — 流浪地球风格 Screen 实现模板。
 *
 * 接入方式：让目标 ScreenHandler 实现 TelemetrySource，或构造时传入 lambda 适配器。
 */
public class PlatePressMk2UegScreen<T extends ScreenHandler> extends UegMachineScreen<T> {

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

    public PlatePressMk2UegScreen(T handler, PlayerInventory inventory, Text title, TelemetrySource data) {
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
        UegPrimitives.drawProgressIndicator(context, left + 58, top + 39, 56, 14, data.progress(), "press_piston", this.theme, this.motion);
        UegPrimitives.drawProgressIndicator(context, left + 58, top + 63, 56, 14, data.secondaryProgress(), "press_piston", this.theme, this.motion);
        UegPrimitives.drawTelemetryText(context, this.textRenderer, data.format("A"), left + 18, top + 44, 10, "left", this.theme.accentPrimary());
        UegPrimitives.drawTelemetryText(context, this.textRenderer, data.format("B"), left + 18, top + 68, 10, "left", this.theme.accentPrimary());
        UegPrimitives.drawSegmentedEnergyBar(context, left + 171, top + 38, 14, 38, data.energyRatio(), this.theme, this.motion);
        UegPrimitives.drawTelemetryText(context, this.textRenderer, data.format("{energy_pct}%"), left + 165, top + 79, 30, "center", this.theme.accentPrimary());
        UegPrimitives.drawStatusBeacon(context, left + 176, top + 7, 22, 9, data.status(), this.theme, this.motion);
    }
}
