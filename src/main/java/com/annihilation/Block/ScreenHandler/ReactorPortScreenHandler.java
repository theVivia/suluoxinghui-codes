package com.annihilation.Block.ScreenHandler;

import com.annihilation.Block.Machines.Entity.ReactorItemPortBlockEntity;
import com.annihilation.Block.data.ReactorPortData;
import com.annihilation.client.ui.machines.ReactorItemPortUiSpec;
import com.annihilation.registry.ModItems;
import com.annihilation.registry.ModScreenHandlers;
import net.minecraft.entity.player.PlayerEntity;
import net.minecraft.entity.player.PlayerInventory;
import net.minecraft.inventory.Inventory;
import net.minecraft.item.ItemStack;
import net.minecraft.screen.ScreenHandler;
import net.minecraft.screen.slot.Slot;

public class ReactorPortScreenHandler extends ScreenHandler {

    private final ReactorItemPortBlockEntity blockEntity;

    public ReactorPortScreenHandler(int syncId, PlayerInventory inventory, ReactorPortData data) {
        this(syncId, inventory, (ReactorItemPortBlockEntity) data.getBlockEntity(inventory.player));
    }

    public ReactorPortScreenHandler(int syncId, PlayerInventory inventory, ReactorItemPortBlockEntity blockEntity) {
        super(ModScreenHandlers.REACTOR_ITEM_PORT_SCREEN_HANDLER, syncId);
        this.blockEntity = blockEntity;
        Inventory machine = blockEntity;
        boolean output = blockEntity.isOutput();
        addSlot(new Slot(machine, ReactorItemPortUiSpec.SLOT_PORT_0_INDEX,
                ReactorItemPortUiSpec.SLOT_PORT_0_X, ReactorItemPortUiSpec.SLOT_PORT_0_Y) {
            @Override
            public boolean canInsert(ItemStack stack) {
                return !output && (stack.isOf(ModItems.FUEL_ROD) || stack.isOf(ModItems.SIX_FUEL_ROD));
            }
        });

        for (int row = 0; row < 3; row++) {
            for (int col = 0; col < 9; col++) {
                addSlot(new Slot(inventory, col + row * 9 + 9,
                        ReactorItemPortUiSpec.PLAYER_INV_X + col * 18,
                        ReactorItemPortUiSpec.PLAYER_INV_Y + row * 18));
            }
        }
        for (int col = 0; col < 9; col++) {
            addSlot(new Slot(inventory, col,
                    ReactorItemPortUiSpec.PLAYER_INV_X + col * 18,
                    ReactorItemPortUiSpec.PLAYER_HOTBAR_Y));
        }
    }

    @Override
    public ItemStack quickMove(PlayerEntity player, int slot) {
        ItemStack result = ItemStack.EMPTY;
        Slot source = slots.get(slot);
        if (source != null && source.hasStack()) {
            ItemStack stack = source.getStack();
            result = stack.copy();
            if (slot == 0) {
                if (!insertItem(stack, 1, slots.size(), true)) {
                    return ItemStack.EMPTY;
                }
            } else {
                if (blockEntity.isOutput() || !stack.isOf(ModItems.FUEL_ROD)) {
                    return ItemStack.EMPTY;
                }
                if (!insertItem(stack, 0, 1, false)) {
                    return ItemStack.EMPTY;
                }
            }
            if (stack.isEmpty()) {
                source.setStack(ItemStack.EMPTY);
            } else {
                source.markDirty();
            }
        }
        return result;
    }

    @Override
    public boolean canUse(PlayerEntity player) {
        return player.getWorld().getBlockEntity(blockEntity.getPos()) == blockEntity;
    }

    public ReactorItemPortBlockEntity blockEntity() {
        return blockEntity;
    }
}
