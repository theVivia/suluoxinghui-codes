package com.annihilation.registry;

import com.annihilation.Annihilation;
import com.annihilation.Block.Machines.Entity.FurnaceGeneratorBlockEntity;
import com.annihilation.Block.Machines.Entity.InfiniteEnergyBlockEntity;
import com.annihilation.Block.Machines.Entity.SimpleMachineBlockEntity;
import com.annihilation.Block.Machines.MachineKind;
import net.fabricmc.fabric.api.object.builder.v1.block.entity.FabricBlockEntityTypeBuilder;
import net.minecraft.block.entity.BlockEntityType;
import net.minecraft.registry.Registries;
import net.minecraft.registry.Registry;
import team.reborn.energy.api.EnergyStorage;
import net.fabricmc.fabric.api.transfer.v1.transaction.TransactionContext;

import java.util.EnumMap;
import java.util.Map;

public final class ModBlockEntities {

    private static final Map<MachineKind, BlockEntityType<SimpleMachineBlockEntity>> TYPES =
            new EnumMap<>(MachineKind.class);

    public static final BlockEntityType<SimpleMachineBlockEntity> CRUSHER_MK1_BLOCK_ENTITY =
            simple(MachineKind.CRUSHER_MK1, ModMachines.CRUSHER_MK1);
    public static final BlockEntityType<SimpleMachineBlockEntity> CRUSHER_MK2_BLOCK_ENTITY =
            simple(MachineKind.CRUSHER_MK2, ModMachines.CRUSHER_MK2);
    public static final BlockEntityType<SimpleMachineBlockEntity> CRUSHER_MK3_BLOCK_ENTITY =
            simple(MachineKind.CRUSHER_MK3, ModMachines.CRUSHER_MK3);
    public static final BlockEntityType<SimpleMachineBlockEntity> CRUSHER_MK4_BLOCK_ENTITY =
            simple(MachineKind.CRUSHER_MK4, ModMachines.CRUSHER_MK4);
    public static final BlockEntityType<SimpleMachineBlockEntity> CRUSHER_MK5_BLOCK_ENTITY =
            simple(MachineKind.CRUSHER_MK5, ModMachines.CRUSHER_MK5);
    public static final BlockEntityType<SimpleMachineBlockEntity> PLATE_PRESS_MK1_BLOCK_ENTITY =
            simple(MachineKind.PLATE_PRESS_MK1, ModMachines.PLATE_PRESS_MK1);
    public static final BlockEntityType<SimpleMachineBlockEntity> PLATE_PRESS_MK2_BLOCK_ENTITY =
            simple(MachineKind.PLATE_PRESS_MK2, ModMachines.PLATE_PRESS_MK2);
    public static final BlockEntityType<SimpleMachineBlockEntity> PLATE_PRESS_MK3_BLOCK_ENTITY =
            simple(MachineKind.PLATE_PRESS_MK3, ModMachines.PLATE_PRESS_MK3);
    public static final BlockEntityType<SimpleMachineBlockEntity> PLATE_PRESS_MK4_BLOCK_ENTITY =
            simple(MachineKind.PLATE_PRESS_MK4, ModMachines.PLATE_PRESS_MK4);
    public static final BlockEntityType<SimpleMachineBlockEntity> PLATE_PRESS_MK5_BLOCK_ENTITY =
            simple(MachineKind.PLATE_PRESS_MK5, ModMachines.PLATE_PRESS_MK5);
    public static final BlockEntityType<SimpleMachineBlockEntity> ALLOY_SMELTER_MK1_BLOCK_ENTITY =
            simple(MachineKind.ALLOY_SMELTER_MK1, ModMachines.ALLOY_SMELTER_MK1);
    public static final BlockEntityType<SimpleMachineBlockEntity> ALLOY_SMELTER_MK2_BLOCK_ENTITY =
            simple(MachineKind.ALLOY_SMELTER_MK2, ModMachines.ALLOY_SMELTER_MK2);
    public static final BlockEntityType<SimpleMachineBlockEntity> ALLOY_SMELTER_MK3_BLOCK_ENTITY =
            simple(MachineKind.ALLOY_SMELTER_MK3, ModMachines.ALLOY_SMELTER_MK3);
    public static final BlockEntityType<SimpleMachineBlockEntity> ALLOY_SMELTER_MK4_BLOCK_ENTITY =
            simple(MachineKind.ALLOY_SMELTER_MK4, ModMachines.ALLOY_SMELTER_MK4);
    public static final BlockEntityType<SimpleMachineBlockEntity> ALLOY_SMELTER_MK5_BLOCK_ENTITY =
            simple(MachineKind.ALLOY_SMELTER_MK5, ModMachines.ALLOY_SMELTER_MK5);
    public static final BlockEntityType<SimpleMachineBlockEntity> CENTRIFUGE_BLOCK_ENTITY =
            simple(MachineKind.CENTRIFUGE, ModMachines.CENTRIFUGE);

    public static final BlockEntityType<SimpleMachineBlockEntity> FUEL_ASSEMBLER_BLOCK_ENTITY =
            simple(MachineKind.FUEL_ASSEMBLER, ModMachines.FUEL_ASSEMBLER);

    public static final BlockEntityType<com.annihilation.Block.Machines.Entity.FissionReactorControllerBlockEntity> FISSION_REACTOR_CONTROLLER_BLOCK_ENTITY =
            Registry.register(Registries.BLOCK_ENTITY_TYPE, Annihilation.id("fission_reactor_controller"),
                    FabricBlockEntityTypeBuilder.create(
                            com.annihilation.Block.Machines.Entity.FissionReactorControllerBlockEntity::new,
                            ModMachines.FISSION_REACTOR_CONTROLLER
                    ).build());

    public static final BlockEntityType<com.annihilation.Block.Machines.Entity.ReactorItemPortBlockEntity> REACTOR_ITEM_PORT_BLOCK_ENTITY =
            Registry.register(Registries.BLOCK_ENTITY_TYPE, Annihilation.id("reactor_item_port"),
                    FabricBlockEntityTypeBuilder.create(
                            com.annihilation.Block.Machines.Entity.ReactorItemPortBlockEntity::new,
                            com.annihilation.registry.ModBlocks.REACTOR_FUEL_PORT,
                            com.annihilation.registry.ModBlocks.REACTOR_WASTE_PORT
                    ).build());

    public static final BlockEntityType<com.annihilation.Block.Machines.Entity.ReactorEnergyPortBlockEntity> REACTOR_ENERGY_PORT_BLOCK_ENTITY =
            Registry.register(Registries.BLOCK_ENTITY_TYPE, Annihilation.id("reactor_energy_port"),
                    FabricBlockEntityTypeBuilder.create(
                            com.annihilation.Block.Machines.Entity.ReactorEnergyPortBlockEntity::new,
                            com.annihilation.registry.ModBlocks.REACTOR_ENERGY_PORT
                    ).build());

    public static final BlockEntityType<com.annihilation.Block.Machines.Entity.CoolantPortBlockEntity> COOLANT_PORT_BLOCK_ENTITY =
            Registry.register(Registries.BLOCK_ENTITY_TYPE, Annihilation.id("coolant_port"),
                    FabricBlockEntityTypeBuilder.create(
                            com.annihilation.Block.Machines.Entity.CoolantPortBlockEntity::new,
                            com.annihilation.registry.ModBlocks.COOLANT_PORT
                    ).build());

    public static final BlockEntityType<com.annihilation.Block.Machines.Entity.InfiniteWaterBlockEntity> INFINITE_WATER_BLOCK_ENTITY =
            Registry.register(Registries.BLOCK_ENTITY_TYPE, Annihilation.id("infinite_water"),
                    FabricBlockEntityTypeBuilder.create(
                            com.annihilation.Block.Machines.Entity.InfiniteWaterBlockEntity::new,
                            com.annihilation.registry.ModBlocks.INFINITE_WATER
                    ).build());

    public static final BlockEntityType<com.annihilation.Block.Machines.Entity.InfiniteCoolantBlockEntity> INFINITE_COOLANT_BLOCK_ENTITY =
            Registry.register(Registries.BLOCK_ENTITY_TYPE, Annihilation.id("infinite_coolant"),
                    FabricBlockEntityTypeBuilder.create(
                            com.annihilation.Block.Machines.Entity.InfiniteCoolantBlockEntity::new,
                            com.annihilation.registry.ModBlocks.INFINITE_COOLANT
                    ).build());

    public static final BlockEntityType<com.annihilation.Block.Machines.Entity.CoolantProcessorBlockEntity> COOLANT_PROCESSOR_BLOCK_ENTITY =
            Registry.register(Registries.BLOCK_ENTITY_TYPE, Annihilation.id("coolant_processor"),
                    FabricBlockEntityTypeBuilder.create(
                            com.annihilation.Block.Machines.Entity.CoolantProcessorBlockEntity::new,
                            ModMachines.COOLANT_PROCESSOR
                    ).build());

    public static final BlockEntityType<com.annihilation.Block.Machines.Entity.PipeBlockEntity> PIPE_BLOCK_ENTITY =
            Registry.register(Registries.BLOCK_ENTITY_TYPE, Annihilation.id("pipe"),
                    FabricBlockEntityTypeBuilder.create(
                            com.annihilation.Block.Machines.Entity.PipeBlockEntity::new,
                            com.annihilation.registry.ModBlocks.PIPE_BLOCKS.toArray(new net.minecraft.block.Block[0])
                    ).build());

    public static final BlockEntityType<SimpleMachineBlockEntity> ELECTRIC_FURNACE_MK1_BLOCK_ENTITY =
            simple(MachineKind.ELECTRIC_FURNACE_MK1, ModMachines.ELECTRIC_FURNACE_MK1);
    public static final BlockEntityType<SimpleMachineBlockEntity> ELECTRIC_FURNACE_MK2_BLOCK_ENTITY =
            simple(MachineKind.ELECTRIC_FURNACE_MK2, ModMachines.ELECTRIC_FURNACE_MK2);
    public static final BlockEntityType<SimpleMachineBlockEntity> ELECTRIC_FURNACE_MK3_BLOCK_ENTITY =
            simple(MachineKind.ELECTRIC_FURNACE_MK3, ModMachines.ELECTRIC_FURNACE_MK3);
    public static final BlockEntityType<SimpleMachineBlockEntity> ELECTRIC_FURNACE_MK4_BLOCK_ENTITY =
            simple(MachineKind.ELECTRIC_FURNACE_MK4, ModMachines.ELECTRIC_FURNACE_MK4);
    public static final BlockEntityType<SimpleMachineBlockEntity> ELECTRIC_FURNACE_MK5_BLOCK_ENTITY =
            simple(MachineKind.ELECTRIC_FURNACE_MK5, ModMachines.ELECTRIC_FURNACE_MK5);
    public static final BlockEntityType<SimpleMachineBlockEntity> GEAR_CUTTER_MK1_BLOCK_ENTITY =
            simple(MachineKind.GEAR_CUTTER_MK1, ModMachines.GEAR_CUTTER_MK1);
    public static final BlockEntityType<SimpleMachineBlockEntity> GEAR_CUTTER_MK2_BLOCK_ENTITY =
            simple(MachineKind.GEAR_CUTTER_MK2, ModMachines.GEAR_CUTTER_MK2);
    public static final BlockEntityType<SimpleMachineBlockEntity> GEAR_CUTTER_MK3_BLOCK_ENTITY =
            simple(MachineKind.GEAR_CUTTER_MK3, ModMachines.GEAR_CUTTER_MK3);
    public static final BlockEntityType<SimpleMachineBlockEntity> GEAR_CUTTER_MK4_BLOCK_ENTITY =
            simple(MachineKind.GEAR_CUTTER_MK4, ModMachines.GEAR_CUTTER_MK4);
    public static final BlockEntityType<SimpleMachineBlockEntity> GEAR_CUTTER_MK5_BLOCK_ENTITY =
            simple(MachineKind.GEAR_CUTTER_MK5, ModMachines.GEAR_CUTTER_MK5);
    public static final BlockEntityType<SimpleMachineBlockEntity> COIL_FORMER_MK1_BLOCK_ENTITY =
            simple(MachineKind.COIL_FORMER_MK1, ModMachines.COIL_FORMER_MK1);
    public static final BlockEntityType<SimpleMachineBlockEntity> COIL_FORMER_MK2_BLOCK_ENTITY =
            simple(MachineKind.COIL_FORMER_MK2, ModMachines.COIL_FORMER_MK2);
    public static final BlockEntityType<SimpleMachineBlockEntity> COIL_FORMER_MK3_BLOCK_ENTITY =
            simple(MachineKind.COIL_FORMER_MK3, ModMachines.COIL_FORMER_MK3);
    public static final BlockEntityType<SimpleMachineBlockEntity> COIL_FORMER_MK4_BLOCK_ENTITY =
            simple(MachineKind.COIL_FORMER_MK4, ModMachines.COIL_FORMER_MK4);
    public static final BlockEntityType<SimpleMachineBlockEntity> COIL_FORMER_MK5_BLOCK_ENTITY =
            simple(MachineKind.COIL_FORMER_MK5, ModMachines.COIL_FORMER_MK5);

    public static final BlockEntityType<FurnaceGeneratorBlockEntity> FURNACE_GENERATOR_BLOCK_ENTITY =
            Registry.register(Registries.BLOCK_ENTITY_TYPE, Annihilation.id("furnace_generator"),
                    FabricBlockEntityTypeBuilder.create(
                            FurnaceGeneratorBlockEntity::new,
                            ModMachines.FURNACE_GENERATOR
                    ).build());

    public static final BlockEntityType<InfiniteEnergyBlockEntity> INFINITE_ENERGY_BLOCK_ENTITY =
            Registry.register(Registries.BLOCK_ENTITY_TYPE, Annihilation.id("infinite_energy"),
                    FabricBlockEntityTypeBuilder.create(
                            InfiniteEnergyBlockEntity::new,
                            ModMachines.INFINITE_ENERGY
                    ).build());

    private static BlockEntityType<SimpleMachineBlockEntity> simple(MachineKind kind, net.minecraft.block.Block block) {
        BlockEntityType<SimpleMachineBlockEntity> type = Registry.register(
                Registries.BLOCK_ENTITY_TYPE,
                Annihilation.id(kind.id()),
                FabricBlockEntityTypeBuilder.create(
                        (pos, state) -> new SimpleMachineBlockEntity(typeFor(kind), pos, state, kind),
                        block
                ).build());
        TYPES.put(kind, type);
        return type;
    }

    public static BlockEntityType<SimpleMachineBlockEntity> typeFor(MachineKind kind) {
        return TYPES.get(kind);
    }

    public static void register() {
        // 发电机：六个面都只输出能量（明确声明 supportsInsertion=false，防止管道倒灌）
        EnergyStorage.SIDED.registerForBlockEntity(
                (blockEntity, direction) -> new EnergyStorage() {
                    @Override
                    public boolean supportsInsertion() {
                        return false;
                    }

                    @Override
                    public long insert(long maxAmount, TransactionContext transaction) {
                        return 0;
                    }

                    @Override
                    public long extract(long maxAmount, TransactionContext transaction) {
                        return blockEntity.extract(maxAmount, transaction);
                    }

                    @Override
                    public long getAmount() {
                        return blockEntity.getAmount();
                    }

                    @Override
                    public long getCapacity() {
                        return blockEntity.getCapacity();
                    }
                },
                FURNACE_GENERATOR_BLOCK_ENTITY);

        // 测试用无尽能源：六面只输出
        EnergyStorage.SIDED.registerForBlockEntity(
                (blockEntity, direction) -> new EnergyStorage() {
                    @Override
                    public boolean supportsInsertion() {
                        return false;
                    }

                    @Override
                    public long insert(long maxAmount, TransactionContext transaction) {
                        return 0;
                    }

                    @Override
                    public long extract(long maxAmount, TransactionContext transaction) {
                        return blockEntity.extract(maxAmount, transaction);
                    }

                    @Override
                    public long getAmount() {
                        return blockEntity.getAmount();
                    }

                    @Override
                    public long getCapacity() {
                        return blockEntity.getCapacity();
                    }
                },
                INFINITE_ENERGY_BLOCK_ENTITY);

        // 加工机器：六个面都只接收能量（extract 返回 0）
        EnergyStorage.SIDED.registerForBlockEntity((blockEntity, direction) -> blockEntity, CRUSHER_MK1_BLOCK_ENTITY);
        EnergyStorage.SIDED.registerForBlockEntity((blockEntity, direction) -> blockEntity, CENTRIFUGE_BLOCK_ENTITY);
        EnergyStorage.SIDED.registerForBlockEntity((blockEntity, direction) -> blockEntity, FUEL_ASSEMBLER_BLOCK_ENTITY);
        EnergyStorage.SIDED.registerForBlockEntity((blockEntity, direction) -> blockEntity, REACTOR_ENERGY_PORT_BLOCK_ENTITY);
        EnergyStorage.SIDED.registerForBlockEntity((blockEntity, direction) -> blockEntity, COOLANT_PROCESSOR_BLOCK_ENTITY);
        net.fabricmc.fabric.api.transfer.v1.fluid.FluidStorage.SIDED.registerForBlockEntity(
                (blockEntity, direction) -> blockEntity.type().transfersFluids()
                        && (direction == null || blockEntity.getFaceMode(direction) != com.annihilation.Block.Machines.Entity.PipeBlockEntity.MODE_DISABLED)
                        ? blockEntity.fluid : null,
                PIPE_BLOCK_ENTITY);
        EnergyStorage.SIDED.registerForBlockEntity(
                (blockEntity, direction) -> blockEntity.type().transfersEnergy()
                        && (direction == null || blockEntity.getFaceMode(direction) != com.annihilation.Block.Machines.Entity.PipeBlockEntity.MODE_DISABLED)
                        ? blockEntity : null,
                PIPE_BLOCK_ENTITY);
        net.fabricmc.fabric.api.transfer.v1.fluid.FluidStorage.SIDED.registerForBlockEntity(
                (blockEntity, direction) -> {
                    if (direction == net.minecraft.util.math.Direction.UP) {
                        return blockEntity.waterTank;
                    }
                    if (direction == net.minecraft.util.math.Direction.DOWN) {
                        return blockEntity.coolantTank;
                    }
                    // 侧面同时支持入水与抽出冷却液，彻底修复侧面贴无尽水源/流体管无法注水的问题
                    return new net.fabricmc.fabric.api.transfer.v1.storage.base.CombinedStorage<>(java.util.List.of(
                            net.fabricmc.fabric.api.transfer.v1.storage.base.FilteringStorage.insertOnlyOf(blockEntity.waterTank),
                            net.fabricmc.fabric.api.transfer.v1.storage.base.FilteringStorage.extractOnlyOf(blockEntity.coolantTank)
                    ));
                },
                COOLANT_PROCESSOR_BLOCK_ENTITY);
        net.fabricmc.fabric.api.transfer.v1.fluid.FluidStorage.SIDED.registerForBlockEntity(
                (blockEntity, direction) -> blockEntity.storage,
                COOLANT_PORT_BLOCK_ENTITY);
        net.fabricmc.fabric.api.transfer.v1.fluid.FluidStorage.SIDED.registerForBlockEntity(
                (blockEntity, direction) -> blockEntity.fluidStorage,
                INFINITE_WATER_BLOCK_ENTITY);
        net.fabricmc.fabric.api.transfer.v1.fluid.FluidStorage.SIDED.registerForBlockEntity(
                (blockEntity, direction) -> blockEntity.fluidStorage,
                INFINITE_COOLANT_BLOCK_ENTITY);
        EnergyStorage.SIDED.registerForBlockEntity((blockEntity, direction) -> blockEntity, CRUSHER_MK2_BLOCK_ENTITY);
        EnergyStorage.SIDED.registerForBlockEntity((blockEntity, direction) -> blockEntity, CRUSHER_MK3_BLOCK_ENTITY);
        EnergyStorage.SIDED.registerForBlockEntity((blockEntity, direction) -> blockEntity, CRUSHER_MK4_BLOCK_ENTITY);
        EnergyStorage.SIDED.registerForBlockEntity((blockEntity, direction) -> blockEntity, CRUSHER_MK5_BLOCK_ENTITY);
        EnergyStorage.SIDED.registerForBlockEntity((blockEntity, direction) -> blockEntity, PLATE_PRESS_MK1_BLOCK_ENTITY);
        EnergyStorage.SIDED.registerForBlockEntity((blockEntity, direction) -> blockEntity, PLATE_PRESS_MK2_BLOCK_ENTITY);
        EnergyStorage.SIDED.registerForBlockEntity((blockEntity, direction) -> blockEntity, PLATE_PRESS_MK3_BLOCK_ENTITY);
        EnergyStorage.SIDED.registerForBlockEntity((blockEntity, direction) -> blockEntity, PLATE_PRESS_MK4_BLOCK_ENTITY);
        EnergyStorage.SIDED.registerForBlockEntity((blockEntity, direction) -> blockEntity, PLATE_PRESS_MK5_BLOCK_ENTITY);
        EnergyStorage.SIDED.registerForBlockEntity((blockEntity, direction) -> blockEntity, GEAR_CUTTER_MK1_BLOCK_ENTITY);
        EnergyStorage.SIDED.registerForBlockEntity((blockEntity, direction) -> blockEntity, GEAR_CUTTER_MK2_BLOCK_ENTITY);
        EnergyStorage.SIDED.registerForBlockEntity((blockEntity, direction) -> blockEntity, GEAR_CUTTER_MK3_BLOCK_ENTITY);
        EnergyStorage.SIDED.registerForBlockEntity((blockEntity, direction) -> blockEntity, GEAR_CUTTER_MK4_BLOCK_ENTITY);
        EnergyStorage.SIDED.registerForBlockEntity((blockEntity, direction) -> blockEntity, GEAR_CUTTER_MK5_BLOCK_ENTITY);
        EnergyStorage.SIDED.registerForBlockEntity((blockEntity, direction) -> blockEntity, COIL_FORMER_MK1_BLOCK_ENTITY);
        EnergyStorage.SIDED.registerForBlockEntity((blockEntity, direction) -> blockEntity, COIL_FORMER_MK2_BLOCK_ENTITY);
        EnergyStorage.SIDED.registerForBlockEntity((blockEntity, direction) -> blockEntity, COIL_FORMER_MK3_BLOCK_ENTITY);
        EnergyStorage.SIDED.registerForBlockEntity((blockEntity, direction) -> blockEntity, COIL_FORMER_MK4_BLOCK_ENTITY);
        EnergyStorage.SIDED.registerForBlockEntity((blockEntity, direction) -> blockEntity, COIL_FORMER_MK5_BLOCK_ENTITY);
        EnergyStorage.SIDED.registerForBlockEntity((blockEntity, direction) -> blockEntity, ELECTRIC_FURNACE_MK1_BLOCK_ENTITY);
        EnergyStorage.SIDED.registerForBlockEntity((blockEntity, direction) -> blockEntity, ELECTRIC_FURNACE_MK2_BLOCK_ENTITY);
        EnergyStorage.SIDED.registerForBlockEntity((blockEntity, direction) -> blockEntity, ELECTRIC_FURNACE_MK3_BLOCK_ENTITY);
        EnergyStorage.SIDED.registerForBlockEntity((blockEntity, direction) -> blockEntity, ELECTRIC_FURNACE_MK4_BLOCK_ENTITY);
        EnergyStorage.SIDED.registerForBlockEntity((blockEntity, direction) -> blockEntity, ELECTRIC_FURNACE_MK5_BLOCK_ENTITY);
        EnergyStorage.SIDED.registerForBlockEntity((blockEntity, direction) -> blockEntity, ALLOY_SMELTER_MK1_BLOCK_ENTITY);
        EnergyStorage.SIDED.registerForBlockEntity((blockEntity, direction) -> blockEntity, ALLOY_SMELTER_MK2_BLOCK_ENTITY);
        EnergyStorage.SIDED.registerForBlockEntity((blockEntity, direction) -> blockEntity, ALLOY_SMELTER_MK3_BLOCK_ENTITY);
        EnergyStorage.SIDED.registerForBlockEntity((blockEntity, direction) -> blockEntity, ALLOY_SMELTER_MK4_BLOCK_ENTITY);
        EnergyStorage.SIDED.registerForBlockEntity((blockEntity, direction) -> blockEntity, ALLOY_SMELTER_MK5_BLOCK_ENTITY);
    }

    private ModBlockEntities() {
    }
}
