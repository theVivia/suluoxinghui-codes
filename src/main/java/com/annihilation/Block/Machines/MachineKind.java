package com.annihilation.Block.Machines;

import java.util.List;

public enum MachineKind {
    CENTRIFUGE("centrifuge", 3, 1_000, 100_000, List.of(List.of(0)), List.of(1,2)),
    FUEL_ASSEMBLER("fuel_assembler", 3, 400, 100_000, List.of(List.of(0, 1)), List.of(2)),
    ALLOY_SMELTER_MK1("alloy_smelter_mk1", 4, 120, 10_000, List.of(List.of(0, 1, 2)), List.of(3)),
    ALLOY_SMELTER_MK2("alloy_smelter_mk2", 5, 1200, 100_000, List.of(List.of(0, 1, 2, 3)), List.of(4)),
    ALLOY_SMELTER_MK3("alloy_smelter_mk3", 6, 12000, 1_000_000, List.of(List.of(0, 1, 2,3,4)), List.of(5)),
    ALLOY_SMELTER_MK4("alloy_smelter_mk4", 7, 120000, 10_000_000, List.of(List.of(0, 1, 2,3,4,5)), List.of(6)),
    ALLOY_SMELTER_MK5("alloy_smelter_mk5", 8, 1200000, 100_000_000, List.of(List.of(0, 1, 2, 3, 4, 5, 6)), List.of(7)),
    COIL_FORMER_MK1("coil_former_mk1",  2, 60, 10_000, List.of(List.of(0)), List.of(1)),
    COIL_FORMER_MK2("coil_former_mk2", 4, 600, 100_000, List.of(List.of(0), List.of(1)), List.of(2, 3)),
    COIL_FORMER_MK3("coil_former_mk3", 6, 6000, 1_000_000, List.of(List.of(0), List.of(1), List.of(2)), List.of(3, 4, 5)),
    COIL_FORMER_MK4("coil_former_mk4", 10, 60000, 10_000_000, List.of(List.of(0), List.of(1), List.of(2), List.of(3), List.of(4)), List.of(5, 6, 7, 8, 9)),
    COIL_FORMER_MK5("coil_former_mk5", 14, 600000, 100_000_000, List.of(List.of(0), List.of(1), List.of(2), List.of(3), List.of(4), List.of(5), List.of(6)), List.of(7,8,9,10,11,12,13)),
    CRUSHER_MK1("crusher_mk1", 2, 80, 10_000, List.of(List.of(0)), List.of(1)),
    CRUSHER_MK2("crusher_mk2", 4, 800, 100_000, List.of(List.of(0), List.of(1)), List.of(2, 3)),
    CRUSHER_MK3("crusher_mk3", 6, 8000, 1_000_000, List.of(List.of(0), List.of(1), List.of(2)), List.of(3, 4, 5)),
    CRUSHER_MK4("crusher_mk4", 10, 80000, 10_000_000, List.of(List.of(0), List.of(1), List.of(2), List.of(3), List.of(4)), List.of(5, 6, 7, 8, 9)),
    CRUSHER_MK5("crusher_mk5", 14, 800000, 100_000_000, List.of(List.of(0), List.of(1), List.of(2), List.of(3), List.of(4), List.of(5), List.of(6)), List.of(7,8,9,10,11,12,13)),
    ELECTRIC_FURNACE_MK1("electric_furnace_mk1", 2, 70, 10_000, List.of(List.of(0)), List.of(1)),
    ELECTRIC_FURNACE_MK2("electric_furnace_mk2", 2, 140, 100_000, List.of(List.of(0)), List.of(1)),
    ELECTRIC_FURNACE_MK3("electric_furnace_mk3", 2, 280, 1_000_000, List.of(List.of(0)), List.of(1)),
    ELECTRIC_FURNACE_MK4("electric_furnace_mk4", 2, 560, 10_000_000, List.of(List.of(0)), List.of(1)),
    ELECTRIC_FURNACE_MK5("electric_furnace_mk5", 2, 1120, 100_000_000, List.of(List.of(0)), List.of(1)),
    GEAR_CUTTER_MK1("gear_cutter_mk1", 2, 60, 10_000, List.of(List.of(0)), List.of(1)),
    GEAR_CUTTER_MK2("gear_cutter_mk2", 4, 600, 100_000, List.of(List.of(0), List.of(1)), List.of(2, 3)),
    GEAR_CUTTER_MK3("gear_cutter_mk3", 6, 6000, 1_000_000, List.of(List.of(0), List.of(1), List.of(2)), List.of(3, 4, 5)),
    GEAR_CUTTER_MK4("gear_cutter_mk4", 10, 60000, 10_000_000, List.of(List.of(0), List.of(1), List.of(2), List.of(3), List.of(4)), List.of(5, 6, 7, 8, 9)),
    GEAR_CUTTER_MK5("gear_cutter_mk5", 14, 600000, 100_000_000, List.of(List.of(0), List.of(1), List.of(2), List.of(3), List.of(4), List.of(5), List.of(6)), List.of(7,8,9,10,11,12,13)),
    PLATE_PRESS_MK1("plate_press_mk1", 2, 90, 10_000, List.of(List.of(0)), List.of(1)),
    PLATE_PRESS_MK2("plate_press_mk2", 4, 900, 100_000, List.of(List.of(0), List.of(1)), List.of(2, 3)),
    PLATE_PRESS_MK3("plate_press_mk3", 6, 9000, 1_000_000, List.of(List.of(0), List.of(1), List.of(2)), List.of(3, 4, 5)),
    PLATE_PRESS_MK4("plate_press_mk4", 10, 90000, 10_000_000, List.of(List.of(0), List.of(1), List.of(2), List.of(3), List.of(4)), List.of(5, 6, 7, 8, 9)),
    PLATE_PRESS_MK5("plate_press_mk5", 14, 900000, 100_000_000, List.of(List.of(0), List.of(1), List.of(2), List.of(3), List.of(4), List.of(5), List.of(6)), List.of(7,8,9,10,11,12,13));

    private final String id;
    private final int slotCount;
    private final int energyPerTick;
    private final int capacity;
    private final List<List<Integer>> inputGroups;
    private final List<Integer> outputSlots;

    MachineKind(String id, int slotCount, int energyPerTick, int capacity,
                List<List<Integer>> inputGroups, List<Integer> outputSlots) {
        this.id = id;
        this.slotCount = slotCount;
        this.energyPerTick = energyPerTick;
        this.capacity = capacity;
        this.inputGroups = inputGroups;
        this.outputSlots = outputSlots;
    }

    public String id() {
        return id;
    }

    public int slotCount() {
        return slotCount;
    }

    public int energyPerTick() {
        return energyPerTick;
    }

    public int capacity() {
        return capacity;
    }

    public List<List<Integer>> inputGroups() {
        return inputGroups;
    }

    public List<Integer> outputSlots() {
        return outputSlots;
    }
}
