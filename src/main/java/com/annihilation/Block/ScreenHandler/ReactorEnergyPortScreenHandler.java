package com.annihilation.Block.ScreenHandler;

import com.annihilation.Block.Machines.Entity.ReactorEnergyPortBlockEntity;
import com.annihilation.Block.data.ReactorPortData;
import com.annihilation.registry.ModScreenHandlers;
import net.minecraft.entity.player.PlayerEntity;
import net.minecraft.entity.player.PlayerInventory;
import net.minecraft.item.ItemStack;
import net.minecraft.screen.PropertyDelegate;
import net.minecraft.screen.ScreenHandler;
import net.minecraft.screen.slot.Slot;

public class ReactorEnergyPortScreenHandler extends ScreenHandler {

    private final ReactorEnergyPortBlockEntity blockEntity;
    private final PropertyDelegate properties;

    public ReactorEnergyPortScreenHandler(int syncId, PlayerInventory inventory, ReactorPortData data) {
        this(syncId, inventory, (ReactorEnergyPortBlockEntity) data.getBlockEntity(inventory.player));
    }

    public ReactorEnergyPortScreenHandler(int syncId, PlayerInventory inventory,
                                          ReactorEnergyPortBlockEntity blockEntity) {
        super(ModScreenHandlers.REACTOR_ENERGY_PORT_SCREEN_HANDLER, syncId);
        this.blockEntity = blockEntity;
        final int[] synced = new int[2];
        final boolean client = inventory.player.getWorld().isClient();
        this.properties = new PropertyDelegate() {
            @Override
            public int get(int index) {
                if (client) {
                    return synced[index];
                }
                return index == 0
                        ? (int) (blockEntity.getAmount() & 0xFFL)
                        : (int) ((blockEntity.getAmount() >>> 8) & 0xFFL);
            }

            @Override
            public void set(int index, int value) {
                synced[index] = value;
            }

            @Override
            public int size() {
                return 2;
            }
        };
        addProperties(properties);
        for (int row = 0; row < 3; row++) {
            for (int col = 0; col < 9; col++) {
                addSlot(new Slot(inventory, col + row * 9 + 9, 8 + col * 18, 84 + row * 18));
            }
        }
        for (int col = 0; col < 9; col++) {
            addSlot(new Slot(inventory, col, 8 + col * 18, 142));
        }
    }

    public long getEnergy() {
        long low = Integer.toUnsignedLong(properties.get(0));
        long high = Integer.toUnsignedLong(properties.get(1));
        return low | (high << 8);
    }

    public long getCapacity() {
        return ReactorEnergyPortBlockEntity.CAPACITY;
    }

    @Override
    public ItemStack quickMove(PlayerEntity player, int slot) {
        return ItemStack.EMPTY;
    }

    @Override
    public boolean canUse(PlayerEntity player) {
        return player.getWorld().getBlockEntity(blockEntity.getPos()) == blockEntity;
    }
}
