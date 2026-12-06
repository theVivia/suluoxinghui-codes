package com.annihilation.client.ui;

import com.annihilation.Block.ScreenHandler.ReactorCoolantPortScreenHandler;
import com.annihilation.client.ui.machines.ReactorCoolantPortUiSpec;
import net.minecraft.client.gui.DrawContext;
import net.minecraft.entity.player.PlayerInventory;
import net.minecraft.text.Text;

import java.util.List;

/**
 * 反应堆冷却液端口 UEG 风格界面（210×184 扩展终端）：
 * - 左侧 100B 分段式波动流体柱 + 液位百分比
 * - 右侧冷却液流量 CRT 示波器 + 液体种类与 mB 容量遥测
 */
public class ReactorCoolantPortScreen extends UegMachineScreen<ReactorCoolantPortScreenHandler> {

    public ReactorCoolantPortScreen(ReactorCoolantPortScreenHandler handler, PlayerInventory inventory, Text title) {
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
    }

    private UegMotion.MachineStatus coolantStatus() {
        float r = handler.fluidRatio();
        if (r <= 0.005f) {
            return UegMotion.MachineStatus.WARNING;
        }
        if (r >= 0.99f) {
            return UegMotion.MachineStatus.FULL;
        }
        return UegMotion.MachineStatus.ACTIVE;
    }

    @Override
    protected void renderUegWidgets(DrawContext context, int left, int top, int mouseX, int mouseY, float delta) {
        float ratio = handler.fluidRatio();
        int pct = Math.round(ratio * 100);

        UegPrimitives.drawFluidTank(context, left + 27, top + 38, 20, 38, ratio, this.theme, this.motion);
        UegPrimitives.drawTelemetryText(context, this.textRenderer, pct + "%",
                left + 18, top + 79, 38, "center",
                pct < 15 ? this.theme.statusWarn() : this.theme.accentPrimary());

        UegPrimitives.drawWaveform(context, left + 70, top + 38, 120, 20,
                ratio > 0.005f ? Math.max(0.25f, ratio) : 0.08f, "wind", this.theme);

        UegPrimitives.drawTelemetryText(context, this.textRenderer, "液体: " + handler.getFluidName(),
                left + 70, top + 63, 120, "left", this.theme.accentPrimary());
        UegPrimitives.drawTelemetryText(context, this.textRenderer,
                handler.getAmountMb() + " / " + handler.getCapacityMb() + " mB",
                left + 70, top + 74, 120, "left", this.theme.textSecondary());

        UegPrimitives.drawStatusBeacon(context, left + 176, top + 7, 22, 9, coolantStatus(), this.theme, this.motion);
    }

    @Override
    protected void renderUegTooltips(DrawContext context, int left, int top, int mouseX, int mouseY) {
        if (UegPrimitives.isInside(mouseX, mouseY, left + 27, top + 38, 20, 38)) {
            int pct = Math.round(handler.fluidRatio() * 100);
            UegPrimitives.drawUegTooltip(context, this.textRenderer, mouseX, mouseY, this.width, this.height, this.theme, List.of(
                    Text.literal("COOLANT TANK // 冷却液储罐"),
                    Text.literal("介质: " + handler.getFluidName()),
                    Text.literal(handler.getAmountMb() + " / " + handler.getCapacityMb() + " mB (" + pct + "%)")
            ));
            return;
        }
        if (UegPrimitives.isInside(mouseX, mouseY, left + 176, top + 7, 22, 9)) {
            UegPrimitives.drawUegTooltip(context, this.textRenderer, mouseX, mouseY, this.width, this.height, this.theme, List.of(
                    Text.literal("COOLANT PORT // 冷却液端口"),
                    Text.literal("STATE: " + coolantStatus().name())
            ));
        }
    }
}
