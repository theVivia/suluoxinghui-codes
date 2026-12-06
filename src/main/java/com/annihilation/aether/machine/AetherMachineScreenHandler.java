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
 * 15 台现代化工与奇点设备通用 UEG 容器 ScreenHandler（支持 64-bit 能量拆包同步与 11 柱光谱实时遥测）。
 * 画布尺寸：210 × 204（上方工艺与光谱遥测区，下方标准玩家背包 9×3 + 快捷栏 9）。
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

        // 3 个输入槽（左侧纵列或横向工艺输入）
        this.addSlot(new Slot(inventory, AetherMachineBlockEntity.SLOT_IN_0, 42, 34));
        this.addSlot(new Slot(inventory, AetherMachineBlockEntity.SLOT_IN_1, 42, 54));
        this.addSlot(new Slot(inventory, AetherMachineBlockEntity.SLOT_IN_2, 42, 74));

        // 2 个输出槽（右侧主产物 + 副产物）
        this.addSlot(new OutputOnlySlot(inventory, AetherMachineBlockEntity.SLOT_OUT_0, 126, 44));
        this.addSlot(new OutputOnlySlot(inventory, AetherMachineBlockEntity.SLOT_OUT_1, 126, 66));

        // 1 个流体桶/钢瓶充排槽
        this.addSlot(new Slot(inventory, AetherMachineBlockEntity.SLOT_FLUID_IO, 16, 84));

        // 玩家背包 (居中于 210px 面板 -> x = 25, y = 122)
        int invLeft = 25;
        int invTop = 122;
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
