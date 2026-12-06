package com.annihilation.Block.ScreenHandler;

import com.annihilation.Block.Machines.Entity.CoolantProcessorBlockEntity;
import com.annihilation.Block.data.CoolantProcessorData;
import com.annihilation.registry.ModItems;
import com.annihilation.registry.ModScreenHandlers;
import net.fabricmc.fabric.api.transfer.v1.fluid.FluidConstants;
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

        // 210×184 UEG 终端布局：萤石粉输入槽位于 (58, 42) 槽框内 -> 槽位坐标 (59, 43)
        addSlot(new Slot(machine, 0, 59, 43) {
            @Override
            public boolean canInsert(ItemStack stack) {
                return stack.isOf(ModItems.FLUORITE_DUST);
            }
        });

        for (int row = 0; row < 3; row++) {
            for (int col = 0; col < 9; col++) {
                addSlot(new Slot(inventory, col + row * 9 + 9, 25 + col * 18, 105 + row * 18));
            }
        }
        for (int col = 0; col < 9; col++) {
            addSlot(new Slot(inventory, col, 25 + col * 18, 163));
        }

        final int[] synced = new int[7];
        final boolean client = inventory.player.getWorld().isClient();
        this.properties = new PropertyDelegate() {
            @Override
            public int get(int index) {
                if (client) {
                    return synced[index];
                }
                // 使用 16 位高低拆包（支持完整 32 位正整数，避免能量 100,000 / 流体 810,000 超过 65,535 截断）
                return switch (index) {
                    case 0 -> (int) (blockEntity.getEnergy() & 0xFFFFL);
                    case 1 -> (int) ((blockEntity.getEnergy() >>> 16) & 0xFFFFL);
                    case 2 -> (int) (blockEntity.getWaterAmount() & 0xFFFFL);
                    case 3 -> (int) ((blockEntity.getWaterAmount() >>> 16) & 0xFFFFL);
                    case 4 -> (int) (blockEntity.getCoolantAmount() & 0xFFFFL);
                    case 5 -> (int) ((blockEntity.getCoolantAmount() >>> 16) & 0xFFFFL);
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
        return (properties.get(0) & 0xFFFFL) | ((properties.get(1) & 0xFFFFL) << 16);
    }

    public long getWaterAmount() {
        return (properties.get(2) & 0xFFFFL) | ((properties.get(3) & 0xFFFFL) << 16);
    }

    public long getCoolantAmount() {
        return (properties.get(4) & 0xFFFFL) | ((properties.get(5) & 0xFFFFL) << 16);
    }

    public long getWaterMb() {
        return getWaterAmount() * 1000L / FluidConstants.BUCKET;
    }

    public long getCoolantMb() {
        return getCoolantAmount() * 1000L / FluidConstants.BUCKET;
    }

    public long getCapacityMb() {
        return CoolantProcessorBlockEntity.FLUID_CAPACITY * 1000L / FluidConstants.BUCKET;
    }

    public int getProgress() {
        return properties.get(6);
    }

    public float energyRatio() {
        return Math.max(0.0f, Math.min(1.0f,
                getEnergy() / (float) CoolantProcessorBlockEntity.ENERGY_CAPACITY));
    }

    public float waterRatio() {
        return Math.max(0.0f, Math.min(1.0f,
                getWaterAmount() / (float) CoolantProcessorBlockEntity.FLUID_CAPACITY));
    }

    public float coolantRatio() {
        return Math.max(0.0f, Math.min(1.0f,
                getCoolantAmount() / (float) CoolantProcessorBlockEntity.FLUID_CAPACITY));
    }

    public float progressRatio() {
        return Math.max(0.0f, Math.min(1.0f,
                getProgress() / (float) CoolantProcessorBlockEntity.PROCESS_TICKS));
    }

    public CoolantProcessorBlockEntity blockEntity() {
        return blockEntity;
    }

    @Override
    public ItemStack quickMove(PlayerEntity player, int slotIndex) {
        ItemStack result = ItemStack.EMPTY;
        Slot slot = this.slots.get(slotIndex);
        if (slot != null && slot.hasStack()) {
            ItemStack stack = slot.getStack();
            result = stack.copy();
            if (slotIndex == 0) {
                if (!this.insertItem(stack, 1, this.slots.size(), true)) {
                    return ItemStack.EMPTY;
                }
            } else if (stack.isOf(ModItems.FLUORITE_DUST)) {
                if (!this.insertItem(stack, 0, 1, false)) {
                    return ItemStack.EMPTY;
                }
            } else {
                return ItemStack.EMPTY;
            }
            if (stack.isEmpty()) {
                slot.setStack(ItemStack.EMPTY);
            } else {
                slot.markDirty();
            }
        }
        return result;
    }

    @Override
    public boolean canUse(PlayerEntity player) {
        return player.getWorld().getBlockEntity(blockEntity.getPos()) == blockEntity;
    }
}
