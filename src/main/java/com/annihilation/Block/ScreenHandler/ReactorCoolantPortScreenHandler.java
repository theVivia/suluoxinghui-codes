package com.annihilation.Block.ScreenHandler;

import com.annihilation.Block.Machines.Entity.CoolantPortBlockEntity;
import com.annihilation.Block.data.ReactorPortData;
import com.annihilation.client.ui.machines.ReactorCoolantPortUiSpec;
import com.annihilation.registry.ModScreenHandlers;
import net.fabricmc.fabric.api.transfer.v1.fluid.FluidConstants;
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

        // 4 字节 32-bit 无符号同步，支持完整 100 桶（8,100,000 droplets）不溢出
        final int[] synced = new int[4];
        final boolean client = inventory.player.getWorld().isClient();
        this.properties = new PropertyDelegate() {
            @Override
            public int get(int index) {
                if (client) {
                    return synced[index];
                }
                if (index >= 0 && index < 4) {
                    return (int) ((blockEntity.storage.amount >>> (index * 8)) & 0xFFL);
                }
                return 0;
            }

            @Override
            public void set(int index, int value) {
                if (index >= 0 && index < synced.length) {
                    synced[index] = value;
                }
            }

            @Override
            public int size() {
                return 4;
            }
        };
        addProperties(properties);

        for (int row = 0; row < 3; row++) {
            for (int col = 0; col < 9; col++) {
                addSlot(new Slot(inventory, col + row * 9 + 9,
                        ReactorCoolantPortUiSpec.PLAYER_INV_X + col * 18,
                        ReactorCoolantPortUiSpec.PLAYER_INV_Y + row * 18));
            }
        }
        for (int col = 0; col < 9; col++) {
            addSlot(new Slot(inventory, col,
                    ReactorCoolantPortUiSpec.PLAYER_INV_X + col * 18,
                    ReactorCoolantPortUiSpec.PLAYER_HOTBAR_Y));
        }
    }

    public long getAmount() {
        long amount = 0;
        for (int i = 0; i < 4; i++) {
            amount |= Integer.toUnsignedLong(properties.get(i)) << (i * 8);
        }
        return amount;
    }

    public long getCapacity() {
        return CoolantPortBlockEntity.CAPACITY;
    }

    public long getAmountMb() {
        return (getAmount() * 1000L) / FluidConstants.BUCKET;
    }

    public long getCapacityMb() {
        return (getCapacity() * 1000L) / FluidConstants.BUCKET;
    }

    public float fluidRatio() {
        long cap = getCapacity();
        if (cap <= 0) {
            return 0.0f;
        }
        return Math.max(0.0f, Math.min(1.0f, (float) ((double) getAmount() / cap)));
    }

    public String getFluidName() {
        return blockEntity.storage.isResourceBlank()
                ? "空 // EMPTY"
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
