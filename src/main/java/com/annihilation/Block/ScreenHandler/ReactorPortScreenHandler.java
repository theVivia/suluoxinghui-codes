package com.annihilation.Block.ScreenHandler;

import com.annihilation.Block.Machines.Entity.ReactorItemPortBlockEntity;
import com.annihilation.Block.data.ReactorPortData;
import com.annihilation.registry.ModScreenHandlers;
import com.annihilation.registry.ModItems;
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
        addSlot(new Slot(machine, 0, 80, 35) {
            @Override
            public boolean canInsert(ItemStack stack) {
                return !output && stack.isOf(ModItems.FUEL_ROD);
            }
        });

        for (int row = 0; row < 3; row++) {
            for (int col = 0; col < 9; col++) {
                addSlot(new Slot(inventory, col + row * 9 + 9, 8 + col * 18, 84 + row * 18));
            }
        }
        for (int col = 0; col < 9; col++) {
            addSlot(new Slot(inventory, col, 8 + col * 18, 142));
        }
    }

    @Override
    public ItemStack quickMove(PlayerEntity player, int slot) {
        return ItemStack.EMPTY;
    }

    @Override
    public boolean canUse(PlayerEntity player) {
        return player.getWorld().getBlockEntity(blockEntity.getPos()) == blockEntity;
    }

    public ReactorItemPortBlockEntity blockEntity() {
        return blockEntity;
    }
}
