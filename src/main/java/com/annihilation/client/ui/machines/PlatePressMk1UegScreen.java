package com.annihilation.client.ui.machines;

import com.annihilation.client.ui.UegMachineScreen;
import com.annihilation.client.ui.UegMotion;
import com.annihilation.client.ui.UegPrimitives;
import net.minecraft.client.gui.DrawContext;
import net.minecraft.entity.player.PlayerInventory;
import net.minecraft.screen.ScreenHandler;
import net.minecraft.text.Text;

/**
 * 自动生成自 tools/ui-workbench/blueprints/plate_press_mk1.json。
 * 板材压制机 Mk.I (PRESS-01) — 流浪地球风格 Screen 实现模板。
 *
 * 接入方式：让目标 ScreenHandler 实现 TelemetrySource，或构造时传入 lambda 适配器。
 */
public class PlatePressMk1UegScreen<T extends ScreenHandler> extends UegMachineScreen<T> {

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

    public PlatePressMk1UegScreen(T handler, PlayerInventory inventory, Text title, TelemetrySource data) {
        super(
                handler,
                inventory,
                title,
                PlatePressMk1UiSpec.TEXTURE,
                PlatePressMk1UiSpec.WIDTH,
                PlatePressMk1UiSpec.HEIGHT,
                PlatePressMk1UiSpec.THEME,
                PlatePressMk1UiSpec.MOTION
        );
        this.data = data;
    }

    @Override
    protected void renderUegWidgets(DrawContext context, int left, int top, int mouseX, int mouseY, float delta) {
        UegPrimitives.drawProgressIndicator(context, left + 54, top + 47, 46, 16, data.progress(), "press_piston", this.theme, this.motion);
        UegPrimitives.drawTelemetryText(context, this.textRenderer, data.format("PROG {progress_pct}%"), left + 54, top + 67, 46, "center", this.theme.textPrimary());
        UegPrimitives.drawWaveform(context, left + 148, top + 38, 44, 22, data.progress(), "mechanical", this.theme);
        UegPrimitives.drawTelemetryText(context, this.textRenderer, data.format("FORCE"), left + 148, top + 64, 44, "left", this.theme.textSecondary());
        UegPrimitives.drawTelemetryText(context, this.textRenderer, data.format("{power_rate} E/t"), left + 148, top + 73, 44, "left", this.theme.accentPrimary());
        UegPrimitives.drawStatusBeacon(context, left + 176, top + 7, 22, 9, data.status(), this.theme, this.motion);
    }
}
