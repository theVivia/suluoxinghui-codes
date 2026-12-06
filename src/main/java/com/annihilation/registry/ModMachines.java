package com.annihilation.registry;

import com.annihilation.Annihilation;
import com.annihilation.Block.Machines.FissionReactorControllerBlock;
import com.annihilation.Block.Machines.FurnaceGenerator;
import com.annihilation.Block.Machines.InfiniteEnergyBlock;
import com.annihilation.Block.Machines.MachineKind;
import com.annihilation.Block.Machines.SimpleMachineBlock;
import net.minecraft.block.AbstractBlock;
import net.minecraft.block.Block;
import net.minecraft.item.BlockItem;
import net.minecraft.item.Item;
import net.minecraft.registry.Registries;
import net.minecraft.registry.Registry;

import java.util.ArrayList;
import java.util.List;

public final class ModMachines {

    /** 只给「机器」标签页用 */
    public static final List<Item> MACHINE_ITEMS = new ArrayList<>();

    private static AbstractBlock.Settings machineSettings() {
        return AbstractBlock.Settings.create().strength(3.5F, 6.0F).requiresTool();
    }

    public static final Block CRUSHER_MK1 = simple(MachineKind.CRUSHER_MK1);
    public static final Block CRUSHER_MK2 = simple(MachineKind.CRUSHER_MK2);
    public static final Block CRUSHER_MK3 = simple(MachineKind.CRUSHER_MK3);
    public static final Block CRUSHER_MK4 = simple(MachineKind.CRUSHER_MK4);
    public static final Block CRUSHER_MK5 = simple(MachineKind.CRUSHER_MK5);
    public static final Block ALLOY_SMELTER_MK1 = simple(MachineKind.ALLOY_SMELTER_MK1);
    public static final Block ALLOY_SMELTER_MK2 = simple(MachineKind.ALLOY_SMELTER_MK2);
    public static final Block ALLOY_SMELTER_MK3 = simple(MachineKind.ALLOY_SMELTER_MK3);
    public static final Block ALLOY_SMELTER_MK4 = simple(MachineKind.ALLOY_SMELTER_MK4);
    public static final Block ALLOY_SMELTER_MK5 = simple(MachineKind.ALLOY_SMELTER_MK5);
    public static final Block PLATE_PRESS_MK1 = simple(MachineKind.PLATE_PRESS_MK1);
    public static final Block PLATE_PRESS_MK2 = simple(MachineKind.PLATE_PRESS_MK2);
    public static final Block PLATE_PRESS_MK3 = simple(MachineKind.PLATE_PRESS_MK3);
    public static final Block PLATE_PRESS_MK4 = simple(MachineKind.PLATE_PRESS_MK4);
    public static final Block PLATE_PRESS_MK5 = simple(MachineKind.PLATE_PRESS_MK5);
    public static final Block GEAR_CUTTER_MK1 = simple(MachineKind.GEAR_CUTTER_MK1);
    public static final Block GEAR_CUTTER_MK2 = simple(MachineKind.GEAR_CUTTER_MK2);
    public static final Block GEAR_CUTTER_MK3 = simple(MachineKind.GEAR_CUTTER_MK3);
    public static final Block GEAR_CUTTER_MK4 = simple(MachineKind.GEAR_CUTTER_MK4);
    public static final Block GEAR_CUTTER_MK5 = simple(MachineKind.GEAR_CUTTER_MK5);
    public static final Block COIL_FORMER_MK1 = simple(MachineKind.COIL_FORMER_MK1);
    public static final Block COIL_FORMER_MK2 = simple(MachineKind.COIL_FORMER_MK2);
    public static final Block COIL_FORMER_MK3 = simple(MachineKind.COIL_FORMER_MK3);
    public static final Block COIL_FORMER_MK4 = simple(MachineKind.COIL_FORMER_MK4);
    public static final Block COIL_FORMER_MK5 = simple(MachineKind.COIL_FORMER_MK5);
    public static final Block ELECTRIC_FURNACE_MK1 = simple(MachineKind.ELECTRIC_FURNACE_MK1);
    public static final Block ELECTRIC_FURNACE_MK2 = simple(MachineKind.ELECTRIC_FURNACE_MK2);
    public static final Block ELECTRIC_FURNACE_MK3 = simple(MachineKind.ELECTRIC_FURNACE_MK3);
    public static final Block ELECTRIC_FURNACE_MK4 = simple(MachineKind.ELECTRIC_FURNACE_MK4);
    public static final Block ELECTRIC_FURNACE_MK5 = simple(MachineKind.ELECTRIC_FURNACE_MK5);

    public static final Block FURNACE_GENERATOR = new FurnaceGenerator(machineSettings());

    public static final Block CENTRIFUGE = simple(MachineKind.CENTRIFUGE);

    public static final Block FUEL_ASSEMBLER = simple(MachineKind.FUEL_ASSEMBLER);

    public static final Block FISSION_REACTOR_CONTROLLER = new FissionReactorControllerBlock(machineSettings());

    public static final Block INFINITE_ENERGY = new InfiniteEnergyBlock(machineSettings());
    public static final Block COOLANT_PROCESSOR = new com.annihilation.Block.Machines.CoolantProcessorBlock(machineSettings());




    private static Block simple(MachineKind kind) {
        return new SimpleMachineBlock(machineSettings(), kind);
    }

    public static void register() {
        register("crusher_mk1", CRUSHER_MK1);
        register("crusher_mk2", CRUSHER_MK2);
        register("crusher_mk3", CRUSHER_MK3);
        register("crusher_mk4", CRUSHER_MK4);
        register("crusher_mk5", CRUSHER_MK5);
        register("alloy_smelter_mk1", ALLOY_SMELTER_MK1);
        register("alloy_smelter_mk2", ALLOY_SMELTER_MK2);
        register("alloy_smelter_mk3", ALLOY_SMELTER_MK3);
        register("alloy_smelter_mk4", ALLOY_SMELTER_MK4);
        register("alloy_smelter_mk5", ALLOY_SMELTER_MK5);
        register("plate_press_mk1", PLATE_PRESS_MK1);
        register("plate_press_mk2", PLATE_PRESS_MK2);
        register("plate_press_mk3", PLATE_PRESS_MK3);
        register("plate_press_mk4", PLATE_PRESS_MK4);
        register("plate_press_mk5", PLATE_PRESS_MK5);
        register("gear_cutter_mk1", GEAR_CUTTER_MK1);
        register("gear_cutter_mk2", GEAR_CUTTER_MK2);
        register("gear_cutter_mk3", GEAR_CUTTER_MK3);
        register("gear_cutter_mk4", GEAR_CUTTER_MK4);
        register("gear_cutter_mk5", GEAR_CUTTER_MK5);
        register("coil_former_mk1", COIL_FORMER_MK1);
        register("coil_former_mk2", COIL_FORMER_MK2);
        register("coil_former_mk3", COIL_FORMER_MK3);
        register("coil_former_mk4", COIL_FORMER_MK4);
        register("coil_former_mk5", COIL_FORMER_MK5);
        register("electric_furnace_mk1", ELECTRIC_FURNACE_MK1);
        register("electric_furnace_mk2", ELECTRIC_FURNACE_MK2);
        register("electric_furnace_mk3", ELECTRIC_FURNACE_MK3);
        register("electric_furnace_mk4", ELECTRIC_FURNACE_MK4);
        register("electric_furnace_mk5", ELECTRIC_FURNACE_MK5);
        register("furnace_generator", FURNACE_GENERATOR);
        register("centrifuge", CENTRIFUGE);
        register("fuel_assembler", FUEL_ASSEMBLER);
        register("fission_reactor_controller", FISSION_REACTOR_CONTROLLER);
        register("infinite_energy", INFINITE_ENERGY);
        register("coolant_processor", COOLANT_PROCESSOR);
        MACHINE_ITEMS.add(ModBlocks.INFINITE_WATER.asItem());
        MACHINE_ITEMS.add(ModBlocks.INFINITE_COOLANT.asItem());
    }

    private static void register(String name, Block block) {
        Registry.register(Registries.BLOCK, Annihilation.id(name), block);

        BlockItem item = new BlockItem(block, new Item.Settings());
        Registry.register(Registries.ITEM, Annihilation.id(name), item);

        // 让 datagen 的模型 / 战利品表 / 标签仍然能遍历到机器方块
        ModBlocks.BLOCKS.add(block);
        MACHINE_ITEMS.add(item);
    }

    private ModMachines() {
    }
}
