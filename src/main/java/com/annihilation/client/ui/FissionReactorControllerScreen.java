package com.annihilation.client.ui;

import com.annihilation.Block.ScreenHandler.FissionReactorControllerScreenHandler;
import com.annihilation.client.ui.machines.FissionReactorControllerUegScreen;
import com.annihilation.network.FissionScramPayload;
import net.fabricmc.fabric.api.client.networking.v1.ClientPlayNetworking;
import net.minecraft.client.gui.DrawContext;
import net.minecraft.client.gui.widget.ButtonWidget;
import net.minecraft.entity.player.PlayerInventory;
import net.minecraft.text.Text;

public class FissionReactorControllerScreen
        extends FissionReactorControllerUegScreen<FissionReactorControllerScreenHandler> {

    private ButtonWidget scramButton;

    public FissionReactorControllerScreen(FissionReactorControllerScreenHandler handler,
                                          PlayerInventory inventory, Text title) {
        super(handler, inventory, title, new UegMachineScreen.TelemetrySource() {
            @Override
            public float progress() {
                return handler.getBurnTicks() / 30_000.0f;
            }

            @Override
            public float burnRatio() {
                return progress();
            }

            @Override
            public UegMotion.MachineStatus status() {
                if (handler.isEmergencyStopped()) {
                    return UegMotion.MachineStatus.IDLE;
                }
                return handler.getBurnTicks() > 0 ? UegMotion.MachineStatus.ACTIVE : UegMotion.MachineStatus.IDLE;
            }

            @Override
            public int powerRate() {
                return 2_000;
            }

            @Override
            public String format(String template) {
                int burnPct = Math.round(burnRatio() * 100);
                return template
                        .replace("{burn_pct}", String.valueOf(burnPct))
                        .replace("{power_rate}", "2,000")
                        .replace("{energy_pct}", "0")
                        .replace("{energy_now}", "0")
                        .replace("{energy_max}", "0");
            }
        });
    }

    @Override
    protected void init() {
        super.init();
        scramButton = ButtonWidget.builder(Text.literal("紧急停堆"), button ->
                        ClientPlayNetworking.send(new FissionScramPayload(handler.blockEntity().getPos())))
                .dimensions(this.x + 45, this.y + 84, 120, 16)
                .build();
        addDrawableChild(scramButton);
    }

    @Override
    public void render(DrawContext context, int mouseX, int mouseY, float delta) {
        scramButton.setMessage(Text.literal(handler.isEmergencyStopped() ? "解除停堆" : "紧急停堆"));
        super.render(context, mouseX, mouseY, delta);
    }
}
