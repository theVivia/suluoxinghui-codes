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
 * 自动生成自 tools/ui-workbench/blueprints/reactor_coolant_port.json。
 * 反应堆冷却液端口 (PORT-COOL) — 流浪地球风格 Screen 实现模板。
 *
 * 接入方式：让目标 ScreenHandler 实现 TelemetrySource，或构造时传入 lambda 适配器。
 */
public class ReactorCoolantPortUegScreen<T extends ScreenHandler> extends UegMachineScreen<T> {

    public interface TelemetrySource extends UegMachineScreen.TelemetrySource {
    }

    private final UegMachineScreen.TelemetrySource data;

    public ReactorCoolantPortUegScreen(T handler, PlayerInventory inventory, Text title, UegMachineScreen.TelemetrySource data) {
        super(
                handler,
                inventory,
                title,
                ReactorCoolantPortUiSpec.TEXTURE,
                ReactorCoolantPortUiSpec.WIDTH,
                ReactorCoolantPortUiSpec.HEIGHT,
                ReactorCoolantPortUiSpec.THEME,
                ReactorCoolantPortUiSpec.MOTION
        );
        this.data = data;
    }

    @Override
    protected void renderUegWidgets(DrawContext context, int left, int top, int mouseX, int mouseY, float delta) {
        UegPrimitives.drawFluidTank(context, left + 27, top + 38, 20, 38, data.fluidRatio(), this.theme, this.motion);
        UegPrimitives.drawTelemetryText(context, this.textRenderer, data.format("{fluid_pct}%"), left + 18, top + 79, 38, "center", this.theme.accentPrimary());
        UegPrimitives.drawWaveform(context, left + 70, top + 38, 120, 20, data.fluidRatio(), "wind", this.theme);
        UegPrimitives.drawTelemetryText(context, this.textRenderer, data.format("COOLANT // 冷却液"), left + 70, top + 63, 120, "left", this.theme.accentPrimary());
        UegPrimitives.drawTelemetryText(context, this.textRenderer, data.format("{fluid_mb} / {fluid_max} MB"), left + 70, top + 74, 120, "left", this.theme.textSecondary());
        UegPrimitives.drawStatusBeacon(context, left + 176, top + 7, 22, 9, data.status(), this.theme, this.motion);
    }

    @Override
    protected void renderUegTooltips(DrawContext context, int left, int top, int mouseX, int mouseY) {
        if (UegPrimitives.isInside(mouseX, mouseY, left + 27, top + 38, 20, 38)) {
            UegPrimitives.drawUegTooltip(context, this.textRenderer, mouseX, mouseY, this.width, this.height, this.theme, List.of(
                    Text.literal("FLUID TANK // 流体储罐"),
                    Text.literal(data.format("{fluid_mb} mB"))
            ));
            return;
        }
        if (UegPrimitives.isInside(mouseX, mouseY, left + 70, top + 38, 120, 20)) {
            UegPrimitives.drawUegTooltip(context, this.textRenderer, mouseX, mouseY, this.width, this.height, this.theme, List.of(
                    Text.literal("COOLANT FLOW // 冷却液流量"),
                    Text.literal(data.format("{fluid_mb} / {fluid_max} mB · {fluid_pct}%"))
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
