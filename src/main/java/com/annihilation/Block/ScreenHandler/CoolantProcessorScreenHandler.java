package com.annihilation.Block.ScreenHandler;

import com.annihilation.Block.Machines.Entity.CoolantProcessorBlockEntity;
import com.annihilation.Block.data.CoolantProcessorData;
import com.annihilation.registry.ModItems;
import com.annihilation.registry.ModScreenHandlers;
import net.minecraft.entity.player.PlayerEntity;
import net.minecraft.entity.player.PlayerInventory;
import net.minecraft.inventory.Inventory;
import net.minecraft.item.ItemStack;
import net.minecraft.screen.PropertyDelegate;
import net.minecraft.screen.ScreenHandler;
import net.minecraft.screen.slot.Slot;

public class CoolantProcessorScreenHandler extends ScreenHandler {

    private final CoolantProcessorBlockEntity blockEntity;
    private final PropertyDelegate properties;

    public CoolantProcessorScreenHandler(int syncId, PlayerInventory inventory, CoolantProcessorData data) {
        this(syncId, inventory, (CoolantProcessorBlockEntity) data.getBlockEntity(inventory.player));
    }

    public CoolantProcessorScreenHandler(int syncId, PlayerInventory inventory,
                                         CoolantProcessorBlockEntity blockEntity) {
        super(ModScreenHandlers.COOLANT_PROCESSOR_SCREEN_HANDLER, syncId);
        this.blockEntity = blockEntity;
        Inventory machine = blockEntity;
        addSlot(new Slot(machine, 0, 56, 35) {
            @Override
            public boolean canInsert(ItemStack stack) {
                return stack.isOf(ModItems.FLUORITE_DUST);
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

        final int[] synced = new int[7];
        this.properties = new PropertyDelegate() {
            @Override
            public int get(int index) {
                if (inventory.player.getWorld().isClient()) {
                    return synced[index];
                }
                return switch (index) {
                    case 0 -> (int) (blockEntity.getEnergy() & 0xFFL);
                    case 1 -> (int) ((blockEntity.getEnergy() >>> 8) & 0xFFL);
                    case 2 -> (int) (blockEntity.getWaterAmount() & 0xFFL);
                    case 3 -> (int) ((blockEntity.getWaterAmount() >>> 8) & 0xFFL);
                    case 4 -> (int) (blockEntity.getCoolantAmount() & 0xFFL);
                    case 5 -> (int) ((blockEntity.getCoolantAmount() >>> 8) & 0xFFL);
                    default -> blockEntity.getProgress();
                };
            }

            @Override
            public void set(int index, int value) {
                if (index >= 0 && index < synced.length) {
                    synced[index] = value;
                }
            }

            @Override
            public int size() {
                return 7;
            }
        };
        addProperties(properties);
    }

    public long getEnergy() {
        return Integer.toUnsignedLong(properties.get(0)) | (Integer.toUnsignedLong(properties.get(1)) << 8);
    }

    public long getWaterAmount() {
        return Integer.toUnsignedLong(properties.get(2)) | (Integer.toUnsignedLong(properties.get(3)) << 8);
    }

    public long getCoolantAmount() {
        return Integer.toUnsignedLong(properties.get(4)) | (Integer.toUnsignedLong(properties.get(5)) << 8);
    }

    public int getProgress() {
        return properties.get(6);
    }

    public CoolantProcessorBlockEntity blockEntity() {
        return blockEntity;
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
