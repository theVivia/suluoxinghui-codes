package com.annihilation.client.ui.machines;

import com.annihilation.Block.Machines.Entity.CoolantProcessorBlockEntity;
import com.annihilation.Block.ScreenHandler.CoolantProcessorScreenHandler;
import com.annihilation.client.ui.UegMachineScreen;
import com.annihilation.client.ui.UegMotion;
import com.annihilation.client.ui.UegPrimitives;
import net.minecraft.client.gui.DrawContext;
import net.minecraft.entity.player.PlayerInventory;
import net.minecraft.text.Text;

import java.util.List;

/**
 * 冷却液加工器 UEG 界面，布局来自 coolant_processor.json。
 */
public class CoolantProcessorUegScreen extends UegMachineScreen<CoolantProcessorScreenHandler> {

    private final UegMachineScreen.TelemetrySource data;

    public CoolantProcessorUegScreen(CoolantProcessorScreenHandler handler,
                                     PlayerInventory inventory, Text title,
                                     UegMachineScreen.TelemetrySource data) {
        super(handler, inventory, title,
                CoolantProcessorUiSpec.TEXTURE,
                CoolantProcessorUiSpec.WIDTH,
                CoolantProcessorUiSpec.HEIGHT,
                CoolantProcessorUiSpec.THEME,
                CoolantProcessorUiSpec.MOTION);
        this.data = data;
    }

    private float waterRatio() {
        return handler.getWaterAmount() / (float) CoolantProcessorBlockEntity.FLUID_CAPACITY;
    }

    private float coolantRatio() {
        return handler.getCoolantAmount() / (float) CoolantProcessorBlockEntity.FLUID_CAPACITY;
    }

    @Override
    protected void renderUegWidgets(DrawContext context, int left, int top, int mouseX, int mouseY, float delta) {
        int waterPct = Math.round(waterRatio() * 100);
        int coolantPct = Math.round(coolantRatio() * 100);
        int progressPct = Math.round(data.progress() * 100);
        int energyPct = Math.round(data.energyRatio() * 100);

        UegPrimitives.drawFluidTank(context, left + 21, top + 38, 20, 38, waterRatio(), this.theme, this.motion);
        UegPrimitives.drawTelemetryText(context, this.textRenderer, waterPct + "%",
                left + 15, top + 79, 32, "center", this.theme.accentPrimary());

        UegPrimitives.drawProgressIndicator(context, left + 80, top + 43, 36, 16,
                data.progress(), "electric_arc", this.theme, this.motion);
        UegPrimitives.drawTelemetryText(context, this.textRenderer, "SYNTH " + progressPct + "%",
                left + 56, top + 66, 62, "center", this.theme.accentPrimary());
        UegPrimitives.drawTelemetryText(context, this.textRenderer, data.format("{power_rate} E/t"),
                left + 56, top + 76, 62, "center", this.theme.textSecondary());

        UegPrimitives.drawFluidTank(context, left + 133, top + 38, 20, 38, coolantRatio(), this.theme, this.motion);
        UegPrimitives.drawTelemetryText(context, this.textRenderer, coolantPct + "%",
                left + 127, top + 79, 32, "center", this.theme.accentPrimary());

        UegPrimitives.drawSegmentedEnergyBar(context, left + 171, top + 38, 14, 38,
                data.energyRatio(), this.theme, this.motion);
        UegPrimitives.drawTelemetryText(context, this.textRenderer, energyPct + "%",
                left + 165, top + 79, 30, "center", this.theme.accentPrimary());
        UegPrimitives.drawStatusBeacon(context, left + 176, top + 7, 22, 9,
                data.status(), this.theme, this.motion);
    }

    @Override
    protected void renderUegTooltips(DrawContext context, int left, int top, int mouseX, int mouseY) {
        if (UegPrimitives.isInside(mouseX, mouseY, left + 21, top + 38, 20, 38)) {
            UegPrimitives.drawUegTooltip(context, this.textRenderer, mouseX, mouseY, this.width, this.height, this.theme, List.of(
                    Text.literal("WATER TANK // 水储罐"),
                    Text.literal(handler.getWaterAmount() + " / " + CoolantProcessorBlockEntity.FLUID_CAPACITY + " mB")
            ));
            return;
        }
        if (UegPrimitives.isInside(mouseX, mouseY, left + 133, top + 38, 20, 38)) {
            UegPrimitives.drawUegTooltip(context, this.textRenderer, mouseX, mouseY, this.width, this.height, this.theme, List.of(
                    Text.literal("COOLANT TANK // 冷却液储罐"),
                    Text.literal(handler.getCoolantAmount() + " / " + CoolantProcessorBlockEntity.FLUID_CAPACITY + " mB")
            ));
            return;
        }
        if (UegPrimitives.isInside(mouseX, mouseY, left + 171, top + 38, 14, 38)) {
            UegPrimitives.drawUegTooltip(context, this.textRenderer, mouseX, mouseY, this.width, this.height, this.theme, List.of(
                    Text.literal("POWER CORE // 储能监控"),
                    Text.literal(data.format("{energy_now} / {energy_max} E ({energy_pct}%)"))
            ));
        }
    }
}
