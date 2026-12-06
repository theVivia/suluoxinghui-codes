package com.annihilation.client.ui;

import com.annihilation.Block.ScreenHandler.ReactorEnergyPortScreenHandler;
import net.minecraft.client.gui.DrawContext;
import net.minecraft.client.gui.screen.ingame.HandledScreen;
import net.minecraft.entity.player.PlayerInventory;
import net.minecraft.text.Text;

public class ReactorEnergyPortScreen extends HandledScreen<ReactorEnergyPortScreenHandler> {

    public ReactorEnergyPortScreen(ReactorEnergyPortScreenHandler handler, PlayerInventory inventory, Text title) {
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
        context.drawTextWithShadow(textRenderer, "反应堆能量输出口", left + 8, top + 8, 0xFFB0C8D8);
        long pct = handler.getCapacity() == 0 ? 0 : handler.getEnergy() * 100 / handler.getCapacity();
        context.drawTextWithShadow(textRenderer, "能量: " + handler.getEnergy() + " / " + handler.getCapacity(),
                left + 8, top + 26, 0xFFB0C8D8);
        context.drawTextWithShadow(textRenderer, pct + "%", left + 8, top + 40, 0xFF6FE0C8);
    }
}
