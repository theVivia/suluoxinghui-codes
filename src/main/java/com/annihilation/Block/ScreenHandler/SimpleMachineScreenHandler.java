package com.annihilation.Block.ScreenHandler;

import com.annihilation.Block.Machines.Entity.SimpleMachineBlockEntity;
import com.annihilation.Block.Machines.MachineKind;
import com.annihilation.Block.data.SimpleMachineData;
import com.annihilation.client.ui.UegMotion;
import com.annihilation.client.ui.machines.AlloySmelterMk1UiSpec;
import com.annihilation.client.ui.machines.AlloySmelterMk2UiSpec;
import com.annihilation.client.ui.machines.AlloySmelterMk3UiSpec;
import com.annihilation.client.ui.machines.AlloySmelterMk4UiSpec;
import com.annihilation.client.ui.machines.AlloySmelterMk5UiSpec;
import com.annihilation.client.ui.machines.CentrifugeUiSpec;
import com.annihilation.client.ui.machines.CrusherMk1UiSpec;
import com.annihilation.client.ui.machines.CrusherMk2UiSpec;
import com.annihilation.client.ui.machines.CrusherMk3UiSpec;
import com.annihilation.client.ui.machines.CrusherMk4UiSpec;
import com.annihilation.client.ui.machines.CrusherMk5UiSpec;
import com.annihilation.client.ui.machines.ElectricFurnaceMk1UiSpec;
import com.annihilation.client.ui.machines.FuelAssemblerUiSpec;
import net.minecraft.entity.player.PlayerEntity;
import net.minecraft.entity.player.PlayerInventory;
import net.minecraft.inventory.Inventory;
import net.minecraft.item.ItemStack;
import net.minecraft.screen.PropertyDelegate;
import net.minecraft.screen.ScreenHandler;
import net.minecraft.screen.slot.Slot;

import java.util.List;

public class SimpleMachineScreenHandler extends ScreenHandler {

    private static final int MAX_SYNCED_LANES = 7;
    private static final int PROP_PROGRESS_START = 4;
    private static final int PROP_MAX_PROGRESS = PROP_PROGRESS_START + MAX_SYNCED_LANES; // 11
    private static final int PROP_COUNT = PROP_MAX_PROGRESS + 1; // 12

    private final SimpleMachineBlockEntity blockEntity;
    private final PropertyDelegate propertyDelegate;

    public SimpleMachineScreenHandler(int syncId, PlayerInventory playerInventory, SimpleMachineData data) {
        this(syncId, playerInventory, (SimpleMachineBlockEntity) data.getBlockEntity(playerInventory.player));
    }

    public SimpleMachineScreenHandler(int syncId, PlayerInventory playerInventory,
                                      SimpleMachineBlockEntity blockEntity) {
        super(com.annihilation.registry.ModScreenHandlers.typeFor(blockEntity.kind()), syncId);
        this.blockEntity = blockEntity;

        final int[] synced = new int[PROP_COUNT];
        final boolean clientSide = playerInventory.player.getWorld().isClient();
        this.propertyDelegate = new PropertyDelegate() {
            @Override
            public int get(int index) {
                if (clientSide) {
                    return synced[index];
                }
                if (index >= 0 && index < 4) {
                    return (int) ((blockEntity.getEnergy() >>> (index * 8)) & 0xFFL);
                }
                if (index >= PROP_PROGRESS_START && index < PROP_MAX_PROGRESS) {
                    return blockEntity.getProgress(index - PROP_PROGRESS_START);
                }
                if (index == PROP_MAX_PROGRESS) {
                    return blockEntity.getMaxProgress();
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
                return PROP_COUNT;
            }
        };
        addProperties(propertyDelegate);

        MachineKind kind = blockEntity.kind();
        Inventory inventory = blockEntity;

        switch (kind) {
            case CENTRIFUGE -> {
                addSlot(new Slot(inventory, CentrifugeUiSpec.SLOT_IN_0_INDEX,
                        CentrifugeUiSpec.SLOT_IN_0_X, CentrifugeUiSpec.SLOT_IN_0_Y));
                addSlot(outputSlot(inventory, CentrifugeUiSpec.SLOT_OUT_0_INDEX,
                        CentrifugeUiSpec.SLOT_OUT_0_X, CentrifugeUiSpec.SLOT_OUT_0_Y));
                addSlot(outputSlot(inventory, CentrifugeUiSpec.SLOT_OUT_1_INDEX,
                        CentrifugeUiSpec.SLOT_OUT_1_X, CentrifugeUiSpec.SLOT_OUT_1_Y));
            }
            case FUEL_ASSEMBLER -> {
                addSlot(new Slot(inventory, FuelAssemblerUiSpec.SLOT_IN_0_INDEX,
                        FuelAssemblerUiSpec.SLOT_IN_0_X, FuelAssemblerUiSpec.SLOT_IN_0_Y));
                addSlot(new Slot(inventory, FuelAssemblerUiSpec.SLOT_IN_1_INDEX,
                        FuelAssemblerUiSpec.SLOT_IN_1_X, FuelAssemblerUiSpec.SLOT_IN_1_Y));
                addSlot(outputSlot(inventory, FuelAssemblerUiSpec.SLOT_OUT_0_INDEX,
                        FuelAssemblerUiSpec.SLOT_OUT_0_X, FuelAssemblerUiSpec.SLOT_OUT_0_Y));
            }
            case CRUSHER_MK1, PLATE_PRESS_MK1, GEAR_CUTTER_MK1, COIL_FORMER_MK1 ->
                    addSingleLaneSlots(inventory, CrusherMk1UiSpec.SLOT_IN_0_X, CrusherMk1UiSpec.SLOT_IN_0_Y,
                            CrusherMk1UiSpec.SLOT_OUT_0_X, CrusherMk1UiSpec.SLOT_OUT_0_Y);
            case CRUSHER_MK2, PLATE_PRESS_MK2, GEAR_CUTTER_MK2, COIL_FORMER_MK2 ->
                    addDualLaneSlots(inventory, kind);
            case CRUSHER_MK3, PLATE_PRESS_MK3, GEAR_CUTTER_MK3, COIL_FORMER_MK3 ->
                    addMatrixLaneSlots(inventory, kind, new int[]{
                            CrusherMk3UiSpec.SLOT_IN_0_X,
                            CrusherMk3UiSpec.SLOT_IN_1_X,
                            CrusherMk3UiSpec.SLOT_IN_2_X
                    }, CrusherMk3UiSpec.SLOT_IN_0_Y, CrusherMk3UiSpec.SLOT_OUT_0_Y);
            case CRUSHER_MK4, PLATE_PRESS_MK4, GEAR_CUTTER_MK4, COIL_FORMER_MK4 ->
                    addMatrixLaneSlots(inventory, kind, new int[]{
                            CrusherMk4UiSpec.SLOT_IN_0_X,
                            CrusherMk4UiSpec.SLOT_IN_1_X,
                            CrusherMk4UiSpec.SLOT_IN_2_X,
                            CrusherMk4UiSpec.SLOT_IN_3_X,
                            CrusherMk4UiSpec.SLOT_IN_4_X
                    }, CrusherMk4UiSpec.SLOT_IN_0_Y, CrusherMk4UiSpec.SLOT_OUT_0_Y);
            case CRUSHER_MK5, PLATE_PRESS_MK5, GEAR_CUTTER_MK5, COIL_FORMER_MK5 ->
                    addMatrixLaneSlots(inventory, kind, new int[]{
                            CrusherMk5UiSpec.SLOT_IN_0_X,
                            CrusherMk5UiSpec.SLOT_IN_1_X,
                            CrusherMk5UiSpec.SLOT_IN_2_X,
                            CrusherMk5UiSpec.SLOT_IN_3_X,
                            CrusherMk5UiSpec.SLOT_IN_4_X,
                            CrusherMk5UiSpec.SLOT_IN_5_X,
                            CrusherMk5UiSpec.SLOT_IN_6_X
                    }, CrusherMk5UiSpec.SLOT_IN_0_Y, CrusherMk5UiSpec.SLOT_OUT_0_Y);
            case ELECTRIC_FURNACE_MK1, ELECTRIC_FURNACE_MK2, ELECTRIC_FURNACE_MK3,
                 ELECTRIC_FURNACE_MK4, ELECTRIC_FURNACE_MK5 ->
                    addSingleLaneSlots(inventory, ElectricFurnaceMk1UiSpec.SLOT_IN_0_X, ElectricFurnaceMk1UiSpec.SLOT_IN_0_Y,
                            ElectricFurnaceMk1UiSpec.SLOT_OUT_0_X, ElectricFurnaceMk1UiSpec.SLOT_OUT_0_Y);
            case ALLOY_SMELTER_MK1 -> addAlloySmelterSlots(inventory, kind,
                    new int[][]{
                            {AlloySmelterMk1UiSpec.SLOT_IN_0_X, AlloySmelterMk1UiSpec.SLOT_IN_0_Y},
                            {AlloySmelterMk1UiSpec.SLOT_IN_1_X, AlloySmelterMk1UiSpec.SLOT_IN_1_Y},
                            {AlloySmelterMk1UiSpec.SLOT_IN_2_X, AlloySmelterMk1UiSpec.SLOT_IN_2_Y}
                    },
                    AlloySmelterMk1UiSpec.SLOT_OUT_0_X, AlloySmelterMk1UiSpec.SLOT_OUT_0_Y);
            case ALLOY_SMELTER_MK2 -> addAlloySmelterSlots(inventory, kind,
                    new int[][]{
                            {AlloySmelterMk2UiSpec.SLOT_IN_0_X, AlloySmelterMk2UiSpec.SLOT_IN_0_Y},
                            {AlloySmelterMk2UiSpec.SLOT_IN_1_X, AlloySmelterMk2UiSpec.SLOT_IN_1_Y},
                            {AlloySmelterMk2UiSpec.SLOT_IN_2_X, AlloySmelterMk2UiSpec.SLOT_IN_2_Y},
                            {AlloySmelterMk2UiSpec.SLOT_IN_3_X, AlloySmelterMk2UiSpec.SLOT_IN_3_Y}
                    },
                    AlloySmelterMk2UiSpec.SLOT_OUT_0_X, AlloySmelterMk2UiSpec.SLOT_OUT_0_Y);
            case ALLOY_SMELTER_MK3 -> addAlloySmelterSlots(inventory, kind,
                    new int[][]{
                            {AlloySmelterMk3UiSpec.SLOT_IN_0_X, AlloySmelterMk3UiSpec.SLOT_IN_0_Y},
                            {AlloySmelterMk3UiSpec.SLOT_IN_1_X, AlloySmelterMk3UiSpec.SLOT_IN_1_Y},
                            {AlloySmelterMk3UiSpec.SLOT_IN_2_X, AlloySmelterMk3UiSpec.SLOT_IN_2_Y},
                            {AlloySmelterMk3UiSpec.SLOT_IN_3_X, AlloySmelterMk3UiSpec.SLOT_IN_3_Y},
                            {AlloySmelterMk3UiSpec.SLOT_IN_4_X, AlloySmelterMk3UiSpec.SLOT_IN_4_Y}
                    },
                    AlloySmelterMk3UiSpec.SLOT_OUT_0_X, AlloySmelterMk3UiSpec.SLOT_OUT_0_Y);
            case ALLOY_SMELTER_MK4 -> addAlloySmelterSlots(inventory, kind,
                    new int[][]{
                            {AlloySmelterMk4UiSpec.SLOT_IN_0_X, AlloySmelterMk4UiSpec.SLOT_IN_0_Y},
                            {AlloySmelterMk4UiSpec.SLOT_IN_1_X, AlloySmelterMk4UiSpec.SLOT_IN_1_Y},
                            {AlloySmelterMk4UiSpec.SLOT_IN_2_X, AlloySmelterMk4UiSpec.SLOT_IN_2_Y},
                            {AlloySmelterMk4UiSpec.SLOT_IN_3_X, AlloySmelterMk4UiSpec.SLOT_IN_3_Y},
                            {AlloySmelterMk4UiSpec.SLOT_IN_4_X, AlloySmelterMk4UiSpec.SLOT_IN_4_Y},
                            {AlloySmelterMk4UiSpec.SLOT_IN_5_X, AlloySmelterMk4UiSpec.SLOT_IN_5_Y}
                    },
                    AlloySmelterMk4UiSpec.SLOT_OUT_0_X, AlloySmelterMk4UiSpec.SLOT_OUT_0_Y);
            case ALLOY_SMELTER_MK5 -> addAlloySmelterSlots(inventory, kind,
                    new int[][]{
                            {AlloySmelterMk5UiSpec.SLOT_IN_0_X, AlloySmelterMk5UiSpec.SLOT_IN_0_Y},
                            {AlloySmelterMk5UiSpec.SLOT_IN_1_X, AlloySmelterMk5UiSpec.SLOT_IN_1_Y},
                            {AlloySmelterMk5UiSpec.SLOT_IN_2_X, AlloySmelterMk5UiSpec.SLOT_IN_2_Y},
                            {AlloySmelterMk5UiSpec.SLOT_IN_3_X, AlloySmelterMk5UiSpec.SLOT_IN_3_Y},
                            {AlloySmelterMk5UiSpec.SLOT_IN_4_X, AlloySmelterMk5UiSpec.SLOT_IN_4_Y},
                            {AlloySmelterMk5UiSpec.SLOT_IN_5_X, AlloySmelterMk5UiSpec.SLOT_IN_5_Y},
                            {AlloySmelterMk5UiSpec.SLOT_IN_6_X, AlloySmelterMk5UiSpec.SLOT_IN_6_Y}
                    },
                    AlloySmelterMk5UiSpec.SLOT_OUT_0_X, AlloySmelterMk5UiSpec.SLOT_OUT_0_Y);
        }

        // 所有 210×184 UEG 终端共享统一玩家背包与快捷栏坐标
        for (int i = 0; i < 3; ++i) {
            for (int j = 0; j < 9; ++j) {
                addSlot(new Slot(playerInventory, j + i * 9 + 9,
                        CrusherMk1UiSpec.PLAYER_INV_X + j * 18,
                        CrusherMk1UiSpec.PLAYER_INV_Y + i * 18));
            }
        }
        for (int i = 0; i < 9; ++i) {
            addSlot(new Slot(playerInventory, i,
                    CrusherMk1UiSpec.PLAYER_INV_X + i * 18,
                    CrusherMk1UiSpec.PLAYER_HOTBAR_Y));
        }
    }

    private void addSingleLaneSlots(Inventory inventory, int inX, int inY, int outX, int outY) {
        addSlot(new Slot(inventory, 0, inX, inY));
        addSlot(outputSlot(inventory, 1, outX, outY));
    }

    private void addDualLaneSlots(Inventory inventory, MachineKind kind) {
        addSlot(new Slot(inventory, kind.inputGroups().get(0).get(0), CrusherMk2UiSpec.SLOT_IN_0_X, CrusherMk2UiSpec.SLOT_IN_0_Y));
        addSlot(new Slot(inventory, kind.inputGroups().get(1).get(0), CrusherMk2UiSpec.SLOT_IN_1_X, CrusherMk2UiSpec.SLOT_IN_1_Y));
        addSlot(outputSlot(inventory, kind.outputSlots().get(0), CrusherMk2UiSpec.SLOT_OUT_0_X, CrusherMk2UiSpec.SLOT_OUT_0_Y));
        addSlot(outputSlot(inventory, kind.outputSlots().get(1), CrusherMk2UiSpec.SLOT_OUT_1_X, CrusherMk2UiSpec.SLOT_OUT_1_Y));
    }

    private void addMatrixLaneSlots(Inventory inventory, MachineKind kind, int[] colXs, int inY, int outY) {
        int lanes = Math.min(colXs.length, Math.min(kind.inputGroups().size(), kind.outputSlots().size()));
        for (int lane = 0; lane < lanes; lane++) {
            addSlot(new Slot(inventory, kind.inputGroups().get(lane).get(0), colXs[lane], inY));
            addSlot(outputSlot(inventory, kind.outputSlots().get(lane), colXs[lane], outY));
        }
    }

    private void addAlloySmelterSlots(Inventory inventory, MachineKind kind, int[][] inCoords, int outX, int outY) {
        List<Integer> inputs = kind.inputGroups().get(0);
        int count = Math.min(inCoords.length, inputs.size());
        for (int i = 0; i < count; i++) {
            addSlot(new Slot(inventory, inputs.get(i), inCoords[i][0], inCoords[i][1]));
        }
        addSlot(outputSlot(inventory, kind.outputSlots().get(0), outX, outY));
    }

    private Slot outputSlot(Inventory inventory, int index, int x, int y) {
        return new Slot(inventory, index, x, y) {
            @Override
            public boolean canInsert(ItemStack stack) {
                return false;
            }
        };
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

    public long energyMax() {
        return blockEntity.kind().capacity();
    }

    public int powerRate() {
        return blockEntity.kind().energyPerTick();
    }

    public float laneProgress(int lane) {
        if (lane < 0 || lane >= MAX_SYNCED_LANES) {
            return 0.0f;
        }
        int max = propertyDelegate.get(PROP_MAX_PROGRESS);
        return max <= 0 ? 0.0f : Math.max(0.0f, Math.min(1.0f, (float) propertyDelegate.get(PROP_PROGRESS_START + lane) / max));
    }

    public float progress() {
        return laneProgress(0);
    }

    public float secondaryProgress() {
        return laneProgress(1);
    }

    public float energyRatio() {
        long capacity = energyMax();
        if (capacity <= 0) {
            return 0.0f;
        }
        return Math.max(0.0f, Math.min(1.0f, (float) ((double) getEnergy() / capacity)));
    }

    public UegMotion.MachineStatus status() {
        for (int i = 0; i < MAX_SYNCED_LANES; i++) {
            if (laneProgress(i) > 0.0f) {
                return UegMotion.MachineStatus.ACTIVE;
            }
        }
        if (energyMax() > 0 && getEnergy() >= energyMax()) {
            return UegMotion.MachineStatus.FULL;
        }
        return UegMotion.MachineStatus.IDLE;
    }

    private static String formatCompact(long value) {
        if (value >= 1_000_000L) {
            String s = String.format(java.util.Locale.ROOT, "%.1f", value / 1_000_000.0);
            return (s.endsWith(".0") ? s.substring(0, s.length() - 2) : s) + "M";
        }
        if (value >= 10_000L) {
            String s = String.format(java.util.Locale.ROOT, "%.1f", value / 1_000.0);
            return (s.endsWith(".0") ? s.substring(0, s.length() - 2) : s) + "K";
        }
        return String.valueOf(value);
    }

    public String format(String template) {
        if (template == null) {
            return "";
        }
        return template
                .replace("{progress_pct}", String.valueOf(Math.round(progress() * 100)))
                .replace("{progress_2_pct}", String.valueOf(Math.round(secondaryProgress() * 100)))
                .replace("{energy_pct}", String.valueOf(Math.round(energyRatio() * 100)))
                .replace("{burn_pct}", "0")
                .replace("{energy_now}", formatCompact(getEnergy()))
                .replace("{energy_max}", formatCompact(energyMax()))
                .replace("{power_rate}", formatCompact(powerRate()));
    }

    @Override
    public ItemStack quickMove(PlayerEntity player, int slot) {
        ItemStack result = ItemStack.EMPTY;
        Slot source = slots.get(slot);
        if (source != null && source.hasStack()) {
            ItemStack stack = source.getStack();
            result = stack.copy();
            int machineSlots = slots.size() - 36;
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
