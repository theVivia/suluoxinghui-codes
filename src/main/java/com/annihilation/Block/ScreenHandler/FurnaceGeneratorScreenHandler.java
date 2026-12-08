package com.annihilation.Block.ScreenHandler;

import com.annihilation.Block.Machines.Entity.FurnaceGeneratorBlockEntity;
import com.annihilation.Block.data.FurnaceGeneratorData;
import com.annihilation.client.ui.machines.ThermalGeneratorUiSpec;
import com.annihilation.registry.ModBlockEntities;
import com.annihilation.registry.ModScreenHandlers;
import net.fabricmc.fabric.api.registry.FuelRegistry;
import net.minecraft.entity.player.PlayerEntity;
import net.minecraft.entity.player.PlayerInventory;
import net.minecraft.inventory.Inventory;
import net.minecraft.item.ItemStack;
import net.minecraft.screen.ScreenHandler;
import net.minecraft.screen.slot.Slot;
import net.minecraft.screen.PropertyDelegate;

public class FurnaceGeneratorScreenHandler extends ScreenHandler {
    public FurnaceGeneratorScreenHandler(int syncId, PlayerInventory playerInventory, FurnaceGeneratorData data) {
        this(syncId, playerInventory,
                data.getBlockEntity(ModBlockEntities.FURNACE_GENERATOR_BLOCK_ENTITY, playerInventory.player));
    }

    private final Inventory inventory;
    private final PropertyDelegate propertyDelegate;
    public final FurnaceGeneratorBlockEntity blockEntity;

    public FurnaceGeneratorScreenHandler(int syncId, PlayerInventory playerInventory, FurnaceGeneratorBlockEntity blockEntity) {
        super(ModScreenHandlers.FURNACE_GENERATOR_SCREEN_HANDLER, syncId);
        checkSize(blockEntity, 1);
        this.inventory = blockEntity;
        inventory.onOpen(playerInventory.player);

        this.blockEntity = blockEntity;

        // 6 个同步字段（3 组 16 位高低无符号拆包，彻底杜绝 MC PropertyDelegate 有符号 short 超过 32767 变负数的溢出 bug）：
        // 0/1: 电量低/高 16 位（支持到 42.9 亿 E）；2/3: 剩余燃烧低/高 16 位；4/5: 总燃烧低/高 16 位
        final int[] synced = new int[6];
        final boolean clientSide = playerInventory.player.getWorld().isClient();
        this.propertyDelegate = new PropertyDelegate() {
            @Override
            public int get(int index) {
                // 客户端读同步值，服务端读方块实体
                if (clientSide) {
                    return (index >= 0 && index < synced.length) ? synced[index] : 0;
                }
                long energy = Math.max(0L, blockEntity.getEnergy());
                int burn = Math.max(0, blockEntity.getBurnTime());
                int total = Math.max(0, blockEntity.getBurnTimeTotal());
                return switch (index) {
                    case 0 -> (int) (energy & 0xFFFFL);
                    case 1 -> (int) ((energy >>> 16) & 0xFFFFL);
                    case 2 -> burn & 0xFFFF;
                    case 3 -> (burn >>> 16) & 0xFFFF;
                    case 4 -> total & 0xFFFF;
                    case 5 -> (total >>> 16) & 0xFFFF;
                    default -> 0;
                };
            }

            @Override
            public void set(int index, int value) {
                // 客户端收到服务端同步值
                if (index >= 0 && index < synced.length) {
                    synced[index] = value;
                }
            }

            @Override
            public int size() {
                return 6;
            }
        };

        // 注册同步字段，客户端才收得到
        addProperties(propertyDelegate);

        // 燃料槽：使用 UEG 蓝图生成的槽位坐标
        this.addSlot(new Slot(inventory, 0, ThermalGeneratorUiSpec.SLOT_FUEL_X, ThermalGeneratorUiSpec.SLOT_FUEL_Y) {
            @Override
            public boolean canInsert(ItemStack stack) {
                return FuelRegistry.INSTANCE.get(stack.getItem()) != null;
            }
        });

        addPlayerInventory(playerInventory);
        addPlayerHotbar(playerInventory);
    }

    private void addPlayerHotbar(PlayerInventory playerInventory) {
        for (int i = 0; i < 9; ++i) {
            this.addSlot(new Slot(playerInventory, i, ThermalGeneratorUiSpec.PLAYER_INV_X + i * 18, ThermalGeneratorUiSpec.PLAYER_HOTBAR_Y));
        }
    }

    private void addPlayerInventory(PlayerInventory playerInventory) {
        for (int i = 0; i < 3; ++i) {
            for (int j = 0; j < 9; ++j) {
                this.addSlot(new Slot(playerInventory, j + i * 9 + 9,
                        ThermalGeneratorUiSpec.PLAYER_INV_X + j * 18,
                        ThermalGeneratorUiSpec.PLAYER_INV_Y + i * 18));
            }
        }
    }

    @Override
    public ItemStack quickMove(PlayerEntity player, int slot) {
        ItemStack newStack = ItemStack.EMPTY;
        Slot invSlot = this.slots.get(slot);
        if (invSlot != null && invSlot.hasStack()) {
            ItemStack originalStack = invSlot.getStack();
            newStack = originalStack.copy();
            if (slot < this.inventory.size()) {
                if (!this.insertItem(originalStack, this.inventory.size(), this.slots.size(), true)) {
                    return ItemStack.EMPTY;
                }
            } else if (!this.insertItem(originalStack, 0, this.inventory.size(), false)) {
                return ItemStack.EMPTY;
            }

            if (originalStack.isEmpty()) {
                invSlot.setStack(ItemStack.EMPTY);
            } else {
                invSlot.markDirty();
            }
        }
        return newStack;
    }

    @Override
    public boolean canUse(PlayerEntity player) {
        return this.inventory.canPlayerUse(player);
    }

    // 当前电量（32 位无符号拼接，绝不溢出成负数）
    public long getEnergyLong() {
        return (propertyDelegate.get(0) & 0xFFFFL) | ((propertyDelegate.get(1) & 0xFFFFL) << 16);
    }

    // 兼容旧调用
    public int getEnergy() {
        return (int) Math.min(Integer.MAX_VALUE, getEnergyLong());
    }

    // 容量上限
    public long getCapacityLong() {
        return blockEntity.getCapacity();
    }

    public int getCapacity() {
        return (int) Math.min(Integer.MAX_VALUE, blockEntity.getCapacity());
    }

    // 把电量映射到 0~scale，画能量条用
    public int getEnergyScaled(int scale) {
        long amount = getEnergyLong();
        long capacity = blockEntity.getCapacity();
        if (capacity <= 0) {
            return 0;
        }
        return (int) Math.max(0L, Math.min(scale, (amount * scale) / capacity));
    }

    // 把燃烧进度映射到 0~scale，箭头从左到右填充
    public int getBurnProgress(int scale) {
        int total = getBurnTimeTotal();
        int burn = getBurnTime();
        if (total <= 0) {
            return 0;
        }
        // 已燃烧时间 = 总时长 - 剩余时长
        int elapsed = Math.max(0, total - burn);
        return (int) Math.max(0L, Math.min(scale, ((long) elapsed * scale) / total));
    }

    // 界面读剩余燃烧（32 位无符号拼接）
    public int getBurnTime() {
        return (propertyDelegate.get(2) & 0xFFFF) | ((propertyDelegate.get(3) & 0xFFFF) << 16);
    }

    // 界面读总燃烧（32 位无符号拼接）
    public int getBurnTimeTotal() {
        return (propertyDelegate.get(4) & 0xFFFF) | ((propertyDelegate.get(5) & 0xFFFF) << 16);
    }
}
