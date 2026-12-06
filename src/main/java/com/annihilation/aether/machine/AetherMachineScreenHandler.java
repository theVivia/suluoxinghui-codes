package com.annihilation.aether.machine;

import com.annihilation.aether.registry.AetherBlocks;
import net.minecraft.entity.player.PlayerEntity;
import net.minecraft.entity.player.PlayerInventory;
import net.minecraft.inventory.Inventory;
import net.minecraft.inventory.SimpleInventory;
import net.minecraft.item.ItemStack;
import net.minecraft.screen.ArrayPropertyDelegate;
import net.minecraft.screen.PropertyDelegate;
import net.minecraft.screen.ScreenHandler;
import net.minecraft.screen.slot.Slot;

/**
 * 15 台现代化工与奇点设备通用 UEG 容器 ScreenHandler（严格对齐 tools/ui-workbench 210×184 官方规范）。
 * 槽位像素坐标与 blueprints/*.json 一一对应（+1px 物品居中偏移，零错位）。
 */
public class AetherMachineScreenHandler extends ScreenHandler {

    private final Inventory inventory;
    private final PropertyDelegate props;
    private final AetherMachineKind kind;

    public AetherMachineScreenHandler(int syncId, PlayerInventory playerInventory, AetherMachineData data) {
        this(syncId, playerInventory,
                new SimpleInventory(AetherMachineBlockEntity.INVENTORY_SIZE),
                new ArrayPropertyDelegate(AetherMachineBlockEntity.PROP_COUNT),
                AetherMachineKind.byOrdinalSafe(data.kindOrdinal()));
    }

    public AetherMachineScreenHandler(int syncId, PlayerInventory playerInventory,
                                      Inventory inventory, PropertyDelegate props, AetherMachineKind kind) {
        super(AetherBlocks.AETHER_MACHINE_SCREEN_HANDLER, syncId);
        checkSize(inventory, AetherMachineBlockEntity.INVENTORY_SIZE);
        this.inventory = inventory;
        this.props = props;
        this.kind = kind;
        inventory.onOpen(playerInventory.player);

        // 3 个输入槽（I1, I2 原料 + CAT 催化剂/定标芯片槽）
        this.addSlot(new Slot(inventory, AetherMachineBlockEntity.SLOT_IN_0, 46, 39));
        this.addSlot(new Slot(inventory, AetherMachineBlockEntity.SLOT_IN_1, 46, 59));
        this.addSlot(new Slot(inventory, AetherMachineBlockEntity.SLOT_IN_2, 66, 69));

        // 2 个输出槽（主产物 O1 + 副产物 O2）
        this.addSlot(new OutputOnlySlot(inventory, AetherMachineBlockEntity.SLOT_OUT_0, 119, 39));
        this.addSlot(new OutputOnlySlot(inventory, AetherMachineBlockEntity.SLOT_OUT_1, 119, 59));

        // 1 个流体桶/钢瓶充排槽（位于左侧 IN-L 进料储罐正下方）
        this.addSlot(new Slot(inventory, AetherMachineBlockEntity.SLOT_FLUID_IO, 16, 71));

        // 官方标准 36 格玩家背包（对齐 LOGISTICS BAY // 36-SLOT：x=25, y=105, hotbarY=163）
        int invLeft = 25;
        int invTop = 105;
        for (int row = 0; row < 3; row++) {
            for (int col = 0; col < 9; col++) {
                this.addSlot(new Slot(playerInventory, col + row * 9 + 9, invLeft + col * 18, invTop + row * 18));
            }
        }
        for (int col = 0; col < 9; col++) {
            this.addSlot(new Slot(playerInventory, col, invLeft + col * 18, invTop + 58));
        }

        this.addProperties(props);
    }

    public AetherMachineKind kind() {
        return AetherMachineKind.byOrdinalSafe(props.get(16) != 0 ? props.get(16) : kind.ordinal());
    }

    public long getEnergy() {
        long p0 = props.get(0) & 0xFFFFL;
        long p1 = props.get(1) & 0xFFFFL;
        long p2 = props.get(2) & 0xFFFFL;
        long p3 = props.get(3) & 0xFFFFL;
        return p0 | (p1 << 16) | (p2 << 32) | (p3 << 48);
    }

    public long getCapacity() {
        long p0 = props.get(4) & 0xFFFFL;
        long p1 = props.get(5) & 0xFFFFL;
        long p2 = props.get(6) & 0xFFFFL;
        long p3 = props.get(7) & 0xFFFFL;
        long c = p0 | (p1 << 16) | (p2 << 32) | (p3 << 48);
        return c > 0 ? c : kind.energyCapacity();
    }

    public int getProgress() {
        return props.get(8);
    }

    public int getMaxProgress() {
        return Math.max(1, props.get(9));
    }

    public int getInputTankMb() {
        return props.get(10);
    }

    public int getOutputTankMb() {
        return props.get(11);
    }

    public int getInputFluidCode() {
        return props.get(12);
    }

    public int getOutputFluidCode() {
        return props.get(13);
    }

    public int getStatusCode() {
        return props.get(14);
    }

    public int getAltitudeY() {
        return props.get(15);
    }

    public int getSpectrumPermille(int elementOrd) {
        if (elementOrd < 0 || elementOrd >= 11) return 0;
        return props.get(17 + elementOrd);
    }

    @Override
    public ItemStack quickMove(PlayerEntity player, int slotIndex) {
        ItemStack newStack = ItemStack.EMPTY;
        Slot slot = this.slots.get(slotIndex);
        if (slot != null && slot.hasStack()) {
            ItemStack original = slot.getStack();
            newStack = original.copy();
            int machineSlots = AetherMachineBlockEntity.INVENTORY_SIZE;
            if (slotIndex < machineSlots) {
                if (!this.insertItem(original, machineSlots, this.slots.size(), true)) {
                    return ItemStack.EMPTY;
                }
            } else {
                if (!this.insertItem(original, 0, 3, false)
                        && !this.insertItem(original, AetherMachineBlockEntity.SLOT_FLUID_IO,
                        AetherMachineBlockEntity.SLOT_FLUID_IO + 1, false)) {
                    return ItemStack.EMPTY;
                }
            }
            if (original.isEmpty()) {
                slot.setStack(ItemStack.EMPTY);
            } else {
                slot.markDirty();
            }
        }
        return newStack;
    }

    @Override
    public boolean canUse(PlayerEntity player) {
        return this.inventory.canPlayerUse(player);
    }

    private static final class OutputOnlySlot extends Slot {
        OutputOnlySlot(Inventory inventory, int index, int x, int y) {
            super(inventory, index, x, y);
        }

        @Override
        public boolean canInsert(ItemStack stack) {
            return false;
        }
    }
}
