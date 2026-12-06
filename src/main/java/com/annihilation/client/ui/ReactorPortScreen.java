package com.annihilation.client.ui;

import com.annihilation.Block.ScreenHandler.ReactorPortScreenHandler;
import com.annihilation.client.ui.machines.ReactorItemPortUiSpec;
import net.minecraft.client.gui.DrawContext;
import net.minecraft.entity.player.PlayerInventory;
import net.minecraft.item.ItemStack;
import net.minecraft.text.Text;

import java.util.List;

/**
 * 反应堆燃料输入口 / 乏燃料排出口 UEG 风格界面（210×184 扩展终端）。
 */
public class ReactorPortScreen extends UegMachineScreen<ReactorPortScreenHandler> {

    public ReactorPortScreen(ReactorPortScreenHandler handler, PlayerInventory inventory, Text title) {
        super(
                handler,
                inventory,
                title,
                ReactorItemPortUiSpec.TEXTURE,
                ReactorItemPortUiSpec.WIDTH,
                ReactorItemPortUiSpec.HEIGHT,
                ReactorItemPortUiSpec.THEME,
                ReactorItemPortUiSpec.MOTION
        );
    }

    private UegMotion.MachineStatus portStatus() {
        ItemStack stack = handler.slots.isEmpty() ? ItemStack.EMPTY : handler.slots.get(0).getStack();
        if (stack.isEmpty()) {
            return UegMotion.MachineStatus.IDLE;
        }
        if (handler.blockEntity().isOutput() && stack.getCount() >= stack.getMaxCount()) {
            return UegMotion.MachineStatus.WARNING;
        }
        return UegMotion.MachineStatus.ACTIVE;
    }

    @Override
    protected void renderUegWidgets(DrawContext context, int left, int top, int mouseX, int mouseY, float delta) {
        boolean output = handler.blockEntity().isOutput();
        ItemStack stack = handler.slots.isEmpty() ? ItemStack.EMPTY : handler.slots.get(0).getStack();

        String modeLabel = output ? "WASTE OUT // 乏燃料口" : "FUEL IN // 燃料输入口";
        int modeColor = output ? this.theme.statusWarn() : this.theme.accentPrimary();
        String slotState = stack.isEmpty()
                ? "SLOT: EMPTY"
                : "LOADED ×" + stack.getCount();
        String rightTag = output ? "EXTRACT ONLY" : "FUEL ROD ONLY";
        String feedTag = output ? "AUTO EJECT" : "AUTO FEED";

        UegPrimitives.drawTelemetryText(context, this.textRenderer, modeLabel,
                left + 20, top + 40, 72, "left", modeColor);
        UegPrimitives.drawTelemetryText(context, this.textRenderer, slotState,
                left + 20, top + 64, 72, "left",
                stack.isEmpty() ? this.theme.textSecondary() : this.theme.statusOk());
        UegPrimitives.drawTelemetryText(context, this.textRenderer, rightTag,
                left + 118, top + 40, 72, "right", this.theme.accentPrimary());
        UegPrimitives.drawTelemetryText(context, this.textRenderer, feedTag,
                left + 118, top + 64, 72, "right", this.theme.textSecondary());

        UegPrimitives.drawStatusBeacon(context, left + 176, top + 7, 22, 9, portStatus(), this.theme, this.motion);
    }

    @Override
    protected void renderUegTooltips(DrawContext context, int left, int top, int mouseX, int mouseY) {
        if (UegPrimitives.isInside(mouseX, mouseY, left + 176, top + 7, 22, 9)) {
            boolean output = handler.blockEntity().isOutput();
            UegPrimitives.drawUegTooltip(context, this.textRenderer, mouseX, mouseY, this.width, this.height, this.theme, List.of(
                    Text.literal(output ? "WASTE PORT // 乏燃料排出口" : "FUEL PORT // 燃料输入口"),
                    Text.literal("STATE: " + portStatus().name())
            ));
        }
    }
}
