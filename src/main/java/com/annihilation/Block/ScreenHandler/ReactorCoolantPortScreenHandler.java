package com.annihilation.Block.ScreenHandler;

import com.annihilation.Block.Machines.Entity.CoolantPortBlockEntity;
import com.annihilation.Block.data.ReactorPortData;
import com.annihilation.registry.ModScreenHandlers;
import net.minecraft.entity.player.PlayerEntity;
import net.minecraft.entity.player.PlayerInventory;
import net.minecraft.item.ItemStack;
import net.minecraft.screen.PropertyDelegate;
import net.minecraft.screen.ScreenHandler;
import net.minecraft.screen.slot.Slot;

public class ReactorCoolantPortScreenHandler extends ScreenHandler {

    private final CoolantPortBlockEntity blockEntity;
    private final PropertyDelegate properties;

    public ReactorCoolantPortScreenHandler(int syncId, PlayerInventory inventory, ReactorPortData data) {
        this(syncId, inventory, (CoolantPortBlockEntity) data.getBlockEntity(inventory.player));
    }

    public ReactorCoolantPortScreenHandler(int syncId, PlayerInventory inventory,
                                           CoolantPortBlockEntity blockEntity) {
        super(ModScreenHandlers.REACTOR_COOLANT_PORT_SCREEN_HANDLER, syncId);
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
                        ? (int) (blockEntity.storage.amount & 0xFFL)
                        : (int) ((blockEntity.storage.amount >>> 8) & 0xFFL);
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

    public long getAmount() {
        long low = Integer.toUnsignedLong(properties.get(0));
        long high = Integer.toUnsignedLong(properties.get(1));
        return low | (high << 8);
    }

    public long getCapacity() {
        return CoolantPortBlockEntity.CAPACITY;
    }

    public String getFluidName() {
        return blockEntity.storage.isResourceBlank()
                ? "空"
                : blockEntity.storage.getResource().getFluid().getDefaultState().getBlockState().getBlock().getName().getString();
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
