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
 * 自动生成自 tools/ui-workbench/blueprints/fission_reactor_controller.json。
 * 裂变反应堆控制器 (REACTOR-01) — 流浪地球风格 Screen 实现模板。
 *
 * 接入方式：让目标 ScreenHandler 实现 TelemetrySource，或构造时传入 lambda 适配器。
 */
public class FissionReactorControllerUegScreen<T extends ScreenHandler> extends UegMachineScreen<T> {

    public interface TelemetrySource extends UegMachineScreen.TelemetrySource {
    }

    private final UegMachineScreen.TelemetrySource data;

    public FissionReactorControllerUegScreen(T handler, PlayerInventory inventory, Text title, UegMachineScreen.TelemetrySource data) {
        super(
                handler,
                inventory,
                title,
                FissionReactorControllerUiSpec.TEXTURE,
                FissionReactorControllerUiSpec.WIDTH,
                FissionReactorControllerUiSpec.HEIGHT,
                FissionReactorControllerUiSpec.THEME,
                FissionReactorControllerUiSpec.MOTION
        );
        this.data = data;
    }

    @Override
    protected void renderUegWidgets(DrawContext context, int left, int top, int mouseX, int mouseY, float delta) {
        UegPrimitives.drawTelemetryText(context, this.textRenderer, data.format("CORE: ONLINE"), left + 20, top + 36, 74, "left", this.theme.accentPrimary());
        UegPrimitives.drawTelemetryText(context, this.textRenderer, data.format("+{power_rate} E/t"), left + 96, top + 36, 58, "right", this.theme.accentPrimary());
        UegPrimitives.drawWaveform(context, left + 20, top + 46, 58, 18, data.burnRatio(), "electric", this.theme);
        UegPrimitives.drawProgressIndicator(context, left + 82, top + 46, 72, 11, data.burnRatio(), "furnace_heat", this.theme, this.motion);
        UegPrimitives.drawTelemetryText(context, this.textRenderer, data.format("FUEL {burn_pct}%"), left + 82, top + 58, 72, "right", this.theme.textSecondary());
        UegPrimitives.drawSegmentedEnergyBar(context, left + 171, top + 38, 14, 38, data.energyRatio(), this.theme, this.motion);
        UegPrimitives.drawTelemetryText(context, this.textRenderer, data.format("{energy_pct}%"), left + 165, top + 79, 30, "center", this.theme.statusWarn());
        UegPrimitives.drawStatusBeacon(context, left + 176, top + 7, 22, 9, data.status(), this.theme, this.motion);
    }

    @Override
    protected void renderUegTooltips(DrawContext context, int left, int top, int mouseX, int mouseY) {
        if (UegPrimitives.isInside(mouseX, mouseY, left + 82, top + 46, 72, 11)) {
            UegPrimitives.drawUegTooltip(context, this.textRenderer, mouseX, mouseY, this.width, this.height, this.theme, List.of(
                    Text.literal("COMBUSTION // 燃烧进度"),
                    Text.literal(data.format("PROGRESS: {burn_pct}%"))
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
