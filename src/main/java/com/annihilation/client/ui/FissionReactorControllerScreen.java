package com.annihilation.client.ui;

import com.annihilation.Block.Machines.Entity.FissionReactorControllerBlockEntity;
import com.annihilation.Block.ScreenHandler.FissionReactorControllerScreenHandler;
import com.annihilation.client.ui.machines.FissionReactorControllerUiSpec;
import com.annihilation.network.FissionScramPayload;
import net.fabricmc.fabric.api.client.networking.v1.ClientPlayNetworking;
import net.minecraft.client.gui.DrawContext;
import net.minecraft.entity.player.PlayerInventory;
import net.minecraft.text.Text;

import java.util.List;

/**
 * 裂变反应堆控制器 UEG 风格主控界面（210×184 扩展终端）：
 * - 使用 UegButtonWidget 战术开关按钮严丝合缝嵌入警示槽 (28, 68, 118, 16)，彻底替代突兀的原版石灰色按钮
 * - 实时渲染结构状态、发电速率（E/t）、中子通量 CRT 示波器、燃料燃耗与右侧分段热量柱
 */
public class FissionReactorControllerScreen extends UegMachineScreen<FissionReactorControllerScreenHandler> {

    private UegButtonWidget scramButton;

    public FissionReactorControllerScreen(
            FissionReactorControllerScreenHandler handler,
            PlayerInventory inventory,
            Text title
    ) {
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
    }

    @Override
    protected void init() {
        super.init();
        boolean stopped = handler.isEmergencyStopped();
        this.scramButton = new UegButtonWidget(
                this.x + 28,
                this.y + 68,
                118,
                16,
                Text.literal(stopped ? "解除停堆 // RESET" : "紧急停堆 // SCRAM"),
                this.theme,
                stopped ? UegButtonWidget.Style.SAFE : UegButtonWidget.Style.DANGER,
                () -> ClientPlayNetworking.send(new FissionScramPayload(handler.blockEntity().getPos()))
        );
        addDrawableChild(this.scramButton);
    }

    private float heatRatio() {
        return Math.max(0.0f, Math.min(1.0f,
                handler.getHeat() / (float) FissionReactorControllerBlockEntity.MAX_HEAT));
    }

    private float fuelRatio() {
        return Math.max(0.0f, Math.min(1.0f,
                handler.getBurnTicks() / (float) handler.getBurnTotalTicks()));
    }

    private boolean isRunning() {
        return handler.isFormed() && !handler.isEmergencyStopped() && handler.getBurnTicks() > 0;
    }

    private int energyRate() {
        double factor = 0.5 + heatRatio();
        return (int) Math.round(handler.getEnergyPerTick() * factor);
    }

    private UegMotion.MachineStatus reactorStatus() {
        float h = heatRatio();
        if (handler.isEmergencyStopped() || h >= 0.72f) {
            return UegMotion.MachineStatus.ALERT;
        }
        if (!handler.isFormed() || h >= 0.45f) {
            return UegMotion.MachineStatus.WARNING;
        }
        return isRunning() ? UegMotion.MachineStatus.ACTIVE : UegMotion.MachineStatus.IDLE;
    }

    @Override
    protected void renderUegWidgets(DrawContext context, int left, int top, int mouseX, int mouseY, float delta) {
        boolean formed = handler.isFormed();
        boolean stopped = handler.isEmergencyStopped();
        boolean running = isRunning();
        float heat = heatRatio();
        float fuel = fuelRatio();

        if (this.scramButton != null) {
            this.scramButton.setX(left + 28);
            this.scramButton.setY(top + 68);
            this.scramButton.setMessage(Text.literal(stopped ? "解除停堆 // RESET" : "紧急停堆 // SCRAM"));
            this.scramButton.setStyle(stopped ? UegButtonWidget.Style.SAFE : UegButtonWidget.Style.DANGER);
        }

        String stateText;
        int stateColor;
        if (!formed) {
            stateText = "未成形 // UNFORMED";
            stateColor = this.theme.statusAlert();
        } else if (stopped) {
            stateText = "已急停 // SCRAM";
            stateColor = this.theme.statusAlert();
        } else if (running) {
            stateText = "运行中 // ONLINE";
            stateColor = this.theme.statusOk();
        } else {
            stateText = "待机 // STANDBY";
            stateColor = this.theme.textSecondary();
        }

        UegPrimitives.drawTelemetryText(
                context, this.textRenderer, stateText,
                left + 20, top + 36, 74, "left", stateColor
        );

        String rateText = running
                ? "+" + energyRate() + " E/t"
                : "0 E/t";
        UegPrimitives.drawTelemetryText(
                context, this.textRenderer, rateText,
                left + 96, top + 36, 58, "right",
                running ? this.theme.accentPrimary() : this.theme.textSecondary()
        );

        // 真实输出功率速率示波器（待机归零，运行反映实时 E/t 负载）
        float powerLoad = running ? Math.max(0.05f, Math.min(1.0f, energyRate() / 20_000.0f)) : 0.0f;
        UegPrimitives.drawWaveform(
                context, left + 20, top + 46, 58, 18, powerLoad, "electric", this.theme
        );

        // 核燃料燃耗进度条与读数
        UegPrimitives.drawProgressIndicator(
                context, left + 82, top + 46, 72, 11, fuel, "furnace_heat", this.theme, this.motion
        );
        UegPrimitives.drawTelemetryText(
                context, this.textRenderer, "FUEL " + Math.round(fuel * 100) + "% (" + handler.getBurnTicks() + "t)",
                left + 82, top + 58, 72, "right", this.theme.textSecondary()
        );

        // 右侧分段式堆芯热量柱（青绿 -> 琥珀 -> 红警）
        UegPrimitives.drawSegmentedHeatBar(
                context, left + 171, top + 38, 14, 38, heat, this.theme, this.motion
        );
        int heatColor = heat >= 0.72f ? this.theme.statusAlert()
                : (heat >= 0.45f ? this.theme.statusWarn() : this.theme.statusOk());
        UegPrimitives.drawTelemetryText(
                context, this.textRenderer, Math.round(heat * 100) + "%",
                left + 165, top + 79, 30, "center", heatColor
        );

        // 顶栏状态心跳灯
        UegPrimitives.drawStatusBeacon(
                context, left + 176, top + 7, 22, 9, reactorStatus(), this.theme, this.motion
        );
    }

    @Override
    protected void renderUegTooltips(DrawContext context, int left, int top, int mouseX, int mouseY) {
        if (UegPrimitives.isInside(mouseX, mouseY, left + 171, top + 38, 14, 38)) {
            int heatPct = Math.round(heatRatio() * 100);
            String warn = heatPct >= 72 ? "ALERT: 请及时通入冷却液！" : "冷却状态正常";
            UegPrimitives.drawUegTooltip(context, this.textRenderer, mouseX, mouseY, this.width, this.height, this.theme, List.of(
                    Text.literal("CORE THERMAL // 堆芯热量"),
                    Text.literal(handler.getHeat() + " / " + FissionReactorControllerBlockEntity.MAX_HEAT + " (" + heatPct + "%)"),
                    Text.literal(warn)
            ));
            return;
        }
        if (UegPrimitives.isInside(mouseX, mouseY, left + 82, top + 46, 72, 11)) {
            int fuelPct = Math.round(fuelRatio() * 100);
            UegPrimitives.drawUegTooltip(context, this.textRenderer, mouseX, mouseY, this.width, this.height, this.theme, List.of(
                    Text.literal("NUCLEAR FUEL // 燃料棒燃耗"),
                    Text.literal(handler.getBurnTicks() + " / " + handler.getBurnTotalTicks()
                            + " t (" + fuelPct + "%)")
            ));
            return;
        }
        if (UegPrimitives.isInside(mouseX, mouseY, left + 20, top + 46, 58, 18)) {
            UegPrimitives.drawUegTooltip(context, this.textRenderer, mouseX, mouseY, this.width, this.height, this.theme, List.of(
                    Text.literal("NEUTRON FLUX // 中子通量"),
                    Text.literal("结构: " + (handler.isFormed() ? "已成形" : "未成形")),
                    Text.literal("输出: " + (isRunning() ? energyRate() : 0) + " E/t")
            ));
            return;
        }
        if (UegPrimitives.isInside(mouseX, mouseY, left + 176, top + 7, 22, 9)) {
            UegPrimitives.drawUegTooltip(context, this.textRenderer, mouseX, mouseY, this.width, this.height, this.theme, List.of(
                    Text.literal("REACTOR STATUS // 反应堆状态"),
                    Text.literal("STATE: " + reactorStatus().name())
            ));
        }
    }
}
