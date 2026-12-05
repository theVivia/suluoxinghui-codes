package com.annihilation.Block.ScreenHandler;

import com.annihilation.Block.Machines.Entity.SimpleMachineBlockEntity;
import com.annihilation.Block.Machines.MachineKind;
import com.annihilation.Block.data.SimpleMachineData;
import com.annihilation.client.ui.UegMotion;
import com.annihilation.client.ui.machines.AlloySmelterMk1UiSpec;
import com.annihilation.client.ui.machines.CoilFormerMk1UiSpec;
import com.annihilation.client.ui.machines.CrusherMk1UiSpec;
import com.annihilation.client.ui.machines.CrusherMk2UiSpec;
import com.annihilation.client.ui.machines.ElectricFurnaceMk1UiSpec;
import com.annihilation.client.ui.machines.GearCutterMk1UiSpec;
import com.annihilation.client.ui.machines.PlatePressMk1UiSpec;
import com.annihilation.client.ui.machines.PlatePressMk2UiSpec;
import net.minecraft.entity.player.PlayerEntity;
import net.minecraft.entity.player.PlayerInventory;
import net.minecraft.inventory.Inventory;
import net.minecraft.item.ItemStack;
import net.minecraft.screen.PropertyDelegate;
import net.minecraft.screen.ScreenHandler;
import net.minecraft.screen.slot.Slot;

public class SimpleMachineScreenHandler extends ScreenHandler {

    private final SimpleMachineBlockEntity blockEntity;
    private final PropertyDelegate propertyDelegate;

    public SimpleMachineScreenHandler(int syncId, PlayerInventory playerInventory, SimpleMachineData data) {
        this(syncId, playerInventory, (SimpleMachineBlockEntity) data.getBlockEntity(playerInventory.player));
    }

    public SimpleMachineScreenHandler(int syncId, PlayerInventory playerInventory,
                                      SimpleMachineBlockEntity blockEntity) {
        super(com.annihilation.registry.ModScreenHandlers.typeFor(blockEntity.kind()), syncId);
        this.blockEntity = blockEntity;

        final int[] synced = new int[7];
        final boolean clientSide = playerInventory.player.getWorld().isClient();
        this.propertyDelegate = new PropertyDelegate() {
            @Override
            public int get(int index) {
                if (clientSide) {
                    return synced[index];
                }
                return switch (index) {
                    case 0 -> (int) (blockEntity.getEnergy() & 0xFFL);
                    case 1 -> (int) ((blockEntity.getEnergy() >>> 8) & 0xFFL);
                    case 2 -> (int) ((blockEntity.getEnergy() >>> 16) & 0xFFL);
                    case 3 -> (int) ((blockEntity.getEnergy() >>> 24) & 0xFFL);
                    case 4 -> blockEntity.getProgress(0);
                    case 5 -> blockEntity.getProgress(1);
                    case 6 -> blockEntity.getMaxProgress();
                    default -> 0;
                };
            }

            @Override
            public void set(int index, int value) {
                synced[index] = value;
            }

            @Override
            public int size() {
                return 7;
            }
        };
        addProperties(propertyDelegate);

        MachineKind kind = blockEntity.kind();
        Inventory inventory = blockEntity;

        switch (kind) {
            case CRUSHER_MK1 -> addCrusherSlots(inventory, kind);
            case CRUSHER_MK2 -> addCrusherSlots(inventory, kind);
            case CRUSHER_MK3 -> addCrusherSlots(inventory, kind);
            case CRUSHER_MK4 -> addCrusherSlots(inventory, kind);
            case CRUSHER_MK5 -> addCrusherSlots(inventory, kind);
            case PLATE_PRESS_MK1 -> addPlatePressSlots(inventory, kind);
            case PLATE_PRESS_MK2 -> addPlatePressSlots(inventory, kind);
            case PLATE_PRESS_MK3 -> addPlatePressSlots(inventory, kind);
            case PLATE_PRESS_MK4 -> addPlatePressSlots(inventory, kind);
            case PLATE_PRESS_MK5 -> addPlatePressSlots(inventory, kind);
            case GEAR_CUTTER_MK1 -> addGearCutterSlots(inventory, kind);
            case GEAR_CUTTER_MK2 -> addGearCutterSlots(inventory, kind);
            case GEAR_CUTTER_MK3 -> addGearCutterSlots(inventory, kind);
            case GEAR_CUTTER_MK4 -> addGearCutterSlots(inventory, kind);
            case GEAR_CUTTER_MK5 -> addGearCutterSlots(inventory, kind);
            case COIL_FORMER_MK1 -> addCoilFormerSlots(inventory, kind);
            case COIL_FORMER_MK2 -> addCoilFormerSlots(inventory, kind);
            case COIL_FORMER_MK3 -> addCoilFormerSlots(inventory, kind);
            case COIL_FORMER_MK4 -> addCoilFormerSlots(inventory, kind);
            case COIL_FORMER_MK5 -> addCoilFormerSlots(inventory, kind);
            case ELECTRIC_FURNACE_MK1 -> addElectricFurnaceSlots(inventory, kind);
            case ELECTRIC_FURNACE_MK2 -> addElectricFurnaceSlots(inventory, kind);
            case ELECTRIC_FURNACE_MK3 -> addElectricFurnaceSlots(inventory, kind);
            case ELECTRIC_FURNACE_MK4 -> addElectricFurnaceSlots(inventory, kind);
            case ELECTRIC_FURNACE_MK5 -> addElectricFurnaceSlots(inventory, kind);
            case ALLOY_SMELTER_MK1 -> addAlloySmelterSlots(inventory, kind);
            case ALLOY_SMELTER_MK2 -> addAlloySmelterSlots(inventory, kind);
            case ALLOY_SMELTER_MK3 -> addAlloySmelterSlots(inventory, kind);
            case ALLOY_SMELTER_MK4 -> addAlloySmelterSlots(inventory, kind);
            case ALLOY_SMELTER_MK5 -> addAlloySmelterSlots(inventory, kind);
        }

        for (int i = 0; i < 3; ++i) {
            for (int j = 0; j < 9; ++j) {
                addSlot(new Slot(playerInventory, j + i * 9 + 9, 25 + j * 18, 105 + i * 18));
            }
        }
        for (int i = 0; i < 9; ++i) {
            addSlot(new Slot(playerInventory, i, 25 + i * 18, 163));
        }
    }

    private void addCrusherSlots(Inventory inventory, MachineKind kind) {
        if (kind == MachineKind.CRUSHER_MK1) {
            addSlot(new Slot(inventory, 0, CrusherMk1UiSpec.SLOT_IN_0_X, CrusherMk1UiSpec.SLOT_IN_0_Y));
            addSlot(new Slot(inventory, 1, CrusherMk1UiSpec.SLOT_OUT_0_X, CrusherMk1UiSpec.SLOT_OUT_0_Y));
        } else if (kind == MachineKind.CRUSHER_MK2) {
            addSlot(new Slot(inventory, CrusherMk2UiSpec.SLOT_IN_0_INDEX, CrusherMk2UiSpec.SLOT_IN_0_X, CrusherMk2UiSpec.SLOT_IN_0_Y));
            addSlot(new Slot(inventory, CrusherMk2UiSpec.SLOT_IN_1_INDEX, CrusherMk2UiSpec.SLOT_IN_1_X, CrusherMk2UiSpec.SLOT_IN_1_Y));
            addSlot(new Slot(inventory, CrusherMk2UiSpec.SLOT_OUT_0_INDEX, CrusherMk2UiSpec.SLOT_OUT_0_X, CrusherMk2UiSpec.SLOT_OUT_0_Y));
            addSlot(new Slot(inventory, CrusherMk2UiSpec.SLOT_OUT_1_INDEX, CrusherMk2UiSpec.SLOT_OUT_1_X, CrusherMk2UiSpec.SLOT_OUT_1_Y));
        } else {
            addLaneMachineSlots(inventory, kind);
        }
    }

    private void addPlatePressSlots(Inventory inventory, MachineKind kind) {
        if (kind == MachineKind.PLATE_PRESS_MK1) {
            addSlot(new Slot(inventory, 0, PlatePressMk1UiSpec.SLOT_IN_0_X, PlatePressMk1UiSpec.SLOT_IN_0_Y));
            addSlot(new Slot(inventory, 1, PlatePressMk1UiSpec.SLOT_OUT_0_X, PlatePressMk1UiSpec.SLOT_OUT_0_Y));
        } else if (kind == MachineKind.PLATE_PRESS_MK2) {
            addSlot(new Slot(inventory, PlatePressMk2UiSpec.SLOT_IN_0_INDEX, PlatePressMk2UiSpec.SLOT_IN_0_X, PlatePressMk2UiSpec.SLOT_IN_0_Y));
            addSlot(new Slot(inventory, PlatePressMk2UiSpec.SLOT_IN_1_INDEX, PlatePressMk2UiSpec.SLOT_IN_1_X, PlatePressMk2UiSpec.SLOT_IN_1_Y));
            addSlot(new Slot(inventory, PlatePressMk2UiSpec.SLOT_OUT_0_INDEX, PlatePressMk2UiSpec.SLOT_OUT_0_X, PlatePressMk2UiSpec.SLOT_OUT_0_Y));
            addSlot(new Slot(inventory, PlatePressMk2UiSpec.SLOT_OUT_1_INDEX, PlatePressMk2UiSpec.SLOT_OUT_1_X, PlatePressMk2UiSpec.SLOT_OUT_1_Y));
        } else {
            addLaneMachineSlots(inventory, kind);
        }
    }

    private void addGearCutterSlots(Inventory inventory, MachineKind kind) {
        if (kind == MachineKind.GEAR_CUTTER_MK1) {
            addSlot(new Slot(inventory, 0, GearCutterMk1UiSpec.SLOT_IN_0_X, GearCutterMk1UiSpec.SLOT_IN_0_Y));
            addSlot(new Slot(inventory, 1, GearCutterMk1UiSpec.SLOT_OUT_0_X, GearCutterMk1UiSpec.SLOT_OUT_0_Y));
        } else {
            addLaneMachineSlots(inventory, kind);
        }
    }

    private void addCoilFormerSlots(Inventory inventory, MachineKind kind) {
        if (kind == MachineKind.COIL_FORMER_MK1) {
            addSlot(new Slot(inventory, 0, CoilFormerMk1UiSpec.SLOT_IN_0_X, CoilFormerMk1UiSpec.SLOT_IN_0_Y));
            addSlot(new Slot(inventory, 1, CoilFormerMk1UiSpec.SLOT_OUT_0_X, CoilFormerMk1UiSpec.SLOT_OUT_0_Y));
        } else {
            addLaneMachineSlots(inventory, kind);
        }
    }

    private void addElectricFurnaceSlots(Inventory inventory, MachineKind kind) {
        addSlot(new Slot(inventory, 0, ElectricFurnaceMk1UiSpec.SLOT_IN_0_X, ElectricFurnaceMk1UiSpec.SLOT_IN_0_Y));
        addSlot(new Slot(inventory, 1, ElectricFurnaceMk1UiSpec.SLOT_OUT_0_X, ElectricFurnaceMk1UiSpec.SLOT_OUT_0_Y));
    }

    private void addAlloySmelterSlots(Inventory inventory, MachineKind kind) {
        if (kind == MachineKind.ALLOY_SMELTER_MK1) {
            addSlot(new Slot(inventory, AlloySmelterMk1UiSpec.SLOT_IN_0_INDEX, AlloySmelterMk1UiSpec.SLOT_IN_0_X, AlloySmelterMk1UiSpec.SLOT_IN_0_Y));
            addSlot(new Slot(inventory, AlloySmelterMk1UiSpec.SLOT_IN_1_INDEX, AlloySmelterMk1UiSpec.SLOT_IN_1_X, AlloySmelterMk1UiSpec.SLOT_IN_1_Y));
            addSlot(new Slot(inventory, AlloySmelterMk1UiSpec.SLOT_IN_2_INDEX, AlloySmelterMk1UiSpec.SLOT_IN_2_X, AlloySmelterMk1UiSpec.SLOT_IN_2_Y));
            addSlot(new Slot(inventory, AlloySmelterMk1UiSpec.SLOT_OUT_0_INDEX, AlloySmelterMk1UiSpec.SLOT_OUT_0_X, AlloySmelterMk1UiSpec.SLOT_OUT_0_Y));
        } else {
            addAlloySmelterLargeSlots(inventory, kind);
        }
    }

    private void addAlloySmelterLargeSlots(Inventory inventory, MachineKind kind) {
        java.util.List<Integer> inputs = kind.inputGroups().get(0);
        for (int i = 0; i < inputs.size(); i++) {
            addSlot(new Slot(inventory, inputs.get(i), 22 + i * 22, 30));
        }
        addSlot(new Slot(inventory, kind.outputSlots().get(0), 150, 30));
    }

    private void addLaneMachineSlots(Inventory inventory, MachineKind kind) {
        for (int lane = 0; lane < kind.inputGroups().size(); lane++) {
            int y = 28 + lane * 20;
            addSlot(new Slot(inventory, kind.inputGroups().get(lane).get(0), 22, y));
            addSlot(new Slot(inventory, kind.outputSlots().get(lane), 130, y));
        }
    }

    public MachineKind kind() {
        return blockEntity.kind();
    }

    public long getEnergy() {
        long energy = 0;
        for (int i = 0; i < 4; i++) {
            energy |= Integer.toUnsignedLong(propertyDelegate.get(i)) << (i * 8);
        }
        return energy;
    }

    public float progress() {
        int max = propertyDelegate.get(6);
        return max == 0 ? 0.0f : Math.min(1.0f, (float) propertyDelegate.get(4) / max);
    }

    public float secondaryProgress() {
        int max = propertyDelegate.get(6);
        return max == 0 ? 0.0f : Math.min(1.0f, (float) propertyDelegate.get(5) / max);
    }

    public float energyRatio() {
        int capacity = blockEntity.kind().capacity();
        if (capacity <= 0) {
            return 0.0f;
        }
        return Math.max(0.0f, Math.min(1.0f, (float) getEnergy() / capacity));
    }

    public UegMotion.MachineStatus status() {
        return UegMotion.MachineStatus.IDLE;
    }

    public String format(String template) {
        return template
                .replace("{progress_pct}", String.valueOf(Math.round(progress() * 100)))
                .replace("{energy_pct}", String.valueOf(Math.round(energyRatio() * 100)))
                .replace("{burn_pct}", "0")
                .replace("{energy_now}", String.valueOf(getEnergy()))
                .replace("{energy_max}", String.valueOf(blockEntity.kind().capacity()))
                .replace("{power_rate}", String.valueOf(blockEntity.kind().energyPerTick()));
    }

    @Override
    public ItemStack quickMove(PlayerEntity player, int slot) {
        ItemStack result = ItemStack.EMPTY;
        Slot source = slots.get(slot);
        if (source != null && source.hasStack()) {
            ItemStack stack = source.getStack();
            result = stack.copy();
            int machineSlots = blockEntity.size();
            if (slot < machineSlots) {
                if (!insertItem(stack, machineSlots, slots.size(), true)) {
                    return ItemStack.EMPTY;
                }
            } else if (!insertItem(stack, 0, machineSlots, false)) {
                return ItemStack.EMPTY;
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
        return blockEntity.canPlayerUse(player);
    }
}
