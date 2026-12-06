package com.annihilation.client.ui;

import com.annihilation.Block.ScreenHandler.ReactorCoolantPortScreenHandler;
import net.minecraft.client.gui.DrawContext;
import net.minecraft.client.gui.screen.ingame.HandledScreen;
import net.minecraft.entity.player.PlayerInventory;
import net.minecraft.text.Text;

public class ReactorCoolantPortScreen extends HandledScreen<ReactorCoolantPortScreenHandler> {

    public ReactorCoolantPortScreen(ReactorCoolantPortScreenHandler handler, PlayerInventory inventory, Text title) {
        super(handler, inventory, title);
        this.backgroundWidth = 176;
        this.backgroundHeight = 166;
    }

    @Override
    protected void drawBackground(DrawContext context, float delta, int mouseX, int mouseY) {
        int left = (width - backgroundWidth) / 2;
        int top = (height - backgroundHeight) / 2;
        context.fill(left, top, left + backgroundWidth, top + backgroundHeight, 0xE0101820);
        context.drawBorder(left, top, backgroundWidth, backgroundHeight, 0xFF4FD8C0);
        context.drawTextWithShadow(textRenderer, "冷却液端口", left + 8, top + 8, 0xFFB0C8D8);
        context.drawTextWithShadow(textRenderer, "液体: " + handler.getFluidName(),
                left + 8, top + 26, 0xFFB0C8D8);
        context.drawTextWithShadow(textRenderer, "容量: " + handler.getAmount() + " / " + handler.getCapacity(),
                left + 8, top + 40, 0xFFB0C8D8);
    }
}
