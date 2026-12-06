package com.annihilation.client.ui;

import com.annihilation.Block.Machines.Entity.CoolantProcessorBlockEntity;
import com.annihilation.Block.ScreenHandler.CoolantProcessorScreenHandler;
import net.minecraft.client.gui.DrawContext;
import net.minecraft.client.gui.screen.ingame.HandledScreen;
import net.minecraft.entity.player.PlayerInventory;
import net.minecraft.text.Text;

public class CoolantProcessorScreen extends HandledScreen<CoolantProcessorScreenHandler> {

    public CoolantProcessorScreen(CoolantProcessorScreenHandler handler, PlayerInventory inventory, Text title) {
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
        context.drawTextWithShadow(textRenderer, "冷却液加工器", left + 8, top + 6, 0xFFB0C8D8);

        context.drawTextWithShadow(textRenderer, "水: " + handler.getWaterAmount() + " / "
                + CoolantProcessorBlockEntity.FLUID_CAPACITY, left + 8, top + 22, 0xFF6FA8D8);
        context.drawTextWithShadow(textRenderer, "冷却液: " + handler.getCoolantAmount() + " / "
                + CoolantProcessorBlockEntity.FLUID_CAPACITY, left + 8, top + 34, 0xFF6FE0C8);
        context.drawTextWithShadow(textRenderer, "能量: " + handler.getEnergy() + " / "
                + CoolantProcessorBlockEntity.ENERGY_CAPACITY, left + 8, top + 46, 0xFFD8C86F);
        int pct = handler.getProgress() * 100 / CoolantProcessorBlockEntity.PROCESS_TICKS;
        context.drawTextWithShadow(textRenderer, "进度: " + pct + "%", left + 8, top + 58, 0xFFB0C8D8);
        context.drawTextWithShadow(textRenderer, "玩家背包", left + 8, top + 72, 0xFF8098A8);
    }
}
