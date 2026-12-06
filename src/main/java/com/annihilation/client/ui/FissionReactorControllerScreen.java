package com.annihilation.client.ui;

import com.annihilation.Block.ScreenHandler.FissionReactorControllerScreenHandler;
import com.annihilation.network.FissionScramPayload;
import net.fabricmc.fabric.api.client.networking.v1.ClientPlayNetworking;
import net.minecraft.client.gui.DrawContext;
import net.minecraft.client.gui.screen.ingame.HandledScreen;
import net.minecraft.client.gui.widget.ButtonWidget;
import net.minecraft.entity.player.PlayerInventory;
import net.minecraft.text.Text;

public class FissionReactorControllerScreen extends HandledScreen<FissionReactorControllerScreenHandler> {

    private ButtonWidget scramButton;

    public FissionReactorControllerScreen(FissionReactorControllerScreenHandler handler,
                                          PlayerInventory inventory, Text title) {
        super(handler, inventory, title);
        this.backgroundWidth = 176;
        this.backgroundHeight = 166;
    }

    @Override
    protected void init() {
        super.init();
        int left = (width - backgroundWidth) / 2;
        int top = (height - backgroundHeight) / 2;
        scramButton = ButtonWidget.builder(Text.literal("紧急停堆"), button -> {
                    ClientPlayNetworking.send(new FissionScramPayload(handler.blockEntity().getPos()));
                })
                .dimensions(left + 28, top + 58, 120, 20)
                .build();
        addDrawableChild(scramButton);
    }

    @Override
    public void render(DrawContext context, int mouseX, int mouseY, float delta) {
        renderBackground(context, mouseX, mouseY, delta);
        int left = (width - backgroundWidth) / 2;
        int top = (height - backgroundHeight) / 2;
        context.fill(left, top, left + backgroundWidth, top + backgroundHeight, 0xE0101820);
        context.drawBorder(left, top, backgroundWidth, backgroundHeight, 0xFF4FD8C0);
        context.drawCenteredTextWithShadow(textRenderer, title, left + backgroundWidth / 2, top + 8, 0xFFFFFFFF);
        context.drawTextWithShadow(textRenderer, "结构: " + (handler.isFormed() ? "已成形" : "未成形"),
                left + 16, top + 24, 0xFFB0C8D8);
        context.drawTextWithShadow(textRenderer, "热量: " + handler.getHeat(),
                left + 16, top + 36, 0xFFB0C8D8);
        context.drawTextWithShadow(textRenderer, "燃料: " + handler.getBurnTicks(),
                left + 16, top + 46, 0xFFB0C8D8);
        scramButton.setMessage(Text.literal(handler.isEmergencyStopped() ? "解除停堆" : "紧急停堆"));
        super.render(context, mouseX, mouseY, delta);
    }

    @Override
    protected void drawBackground(DrawContext context, float delta, int mouseX, int mouseY) {
    }
}
