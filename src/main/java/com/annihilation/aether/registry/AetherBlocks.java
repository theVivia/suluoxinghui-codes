package com.annihilation.aether.registry;

import com.annihilation.Annihilation;
import com.annihilation.aether.block.AetherAltarCoreBlock;
import com.annihilation.aether.block.DimensionalGateBlock;
import com.annihilation.aether.block.InfiniteAetherBlock;
import com.annihilation.aether.block.MonumentRestorationBeaconBlock;
import com.annihilation.aether.block.SanctumCoreBlock;
import com.annihilation.aether.block.TooltipStructureBlock;
import com.annihilation.aether.block.UegChargingDockBlock;
import com.annihilation.aether.block.UegChargingDockBlockEntity;
import com.annihilation.aether.wire.UegPowerPylonBlock;
import com.annihilation.aether.wire.UegPowerPylonBlockEntity;
import com.annihilation.aether.wire.UegRelayPostBlock;
import com.annihilation.aether.wire.UegRelayPostBlockEntity;
import com.annihilation.aether.wire.UegWirelessPowerHubBlock;
import com.annihilation.aether.wire.UegWirelessPowerHubBlockEntity;
import com.annihilation.aether.world.AetherDimensions;
import com.annihilation.aether.core.BiomeAbundanceEngine;
import com.annihilation.aether.core.ElementType;
import com.annihilation.aether.machine.AetherMachineBlock;
import com.annihilation.aether.machine.AetherMachineBlockEntity;
import com.annihilation.aether.machine.AetherMachineData;
import com.annihilation.aether.machine.AetherMachineKind;
import com.annihilation.aether.machine.AetherMachineScreenHandler;
import com.annihilation.registry.ModBlocks;
import com.annihilation.registry.ModMachines;
import net.fabricmc.fabric.api.object.builder.v1.block.entity.FabricBlockEntityTypeBuilder;
import net.fabricmc.fabric.api.screenhandler.v1.ExtendedScreenHandlerType;
import net.fabricmc.fabric.api.transfer.v1.fluid.FluidStorage;
import net.minecraft.block.AbstractBlock;
import net.minecraft.block.Block;
import net.minecraft.block.FluidBlock;
import net.minecraft.block.entity.BlockEntityType;
import net.minecraft.item.BlockItem;
import net.minecraft.item.Item;
import net.minecraft.registry.Registries;
import net.minecraft.registry.Registry;
import net.minecraft.sound.BlockSoundGroup;
import net.minecraft.util.math.BlockPos;
import net.minecraft.util.math.Direction;
import team.reborn.energy.api.EnergyStorage;

import java.util.ArrayList;
import java.util.EnumMap;
import java.util.List;
import java.util.Map;

/**
 * 现代重工业与以太纪元全部方块、机器、遗迹谐振锚点、BlockEntity 与 ScreenHandler 统一注册。
 */
public final class AetherBlocks {

    public static final List<Block> ALL_AETHER_BLOCKS = new ArrayList<>();
    public static final List<Item> AETHER_BLOCK_ITEMS = new ArrayList<>();

    /* ===== 1. 流体方块 (4) ===== */
    public static Block LIQUID_AETHER_BLOCK;
    public static Block SULFURIC_ACID_BLOCK;
    public static Block HYDROFLUORIC_ACID_BLOCK;
    public static Block P507_EXTRACTANT_BLOCK;

    /* ===== 2. 功能结构方块与终局祭坛 (5) ===== */
    public static final Block AETHER_CRYSTAL_BLOCK = new Block(
            AbstractBlock.Settings.create().strength(6.0f, 30.0f).requiresTool()
                    .sounds(BlockSoundGroup.AMETHYST_BLOCK).luminance(s -> 12));

    public static final Block MAGNETIC_CONFINEMENT_RING = new TooltipStructureBlock(
            "放于湮灭反应腔周围 5×4×5 区域",
            "每座 -25% 爆炸率（4 座达 0% 爆炸）",
            AbstractBlock.Settings.create().strength(5.5f, 40.0f).requiresTool().sounds(BlockSoundGroup.METAL));

    public static final Block SINGULARITY_STABILIZER = new TooltipStructureBlock(
            "放于湮灭反应腔或奇点压制机周围",
            "反应腔增产 +2 粒 / 奇点压制提速",
            AbstractBlock.Settings.create().strength(7.0f, 80.0f).requiresTool()
                    .sounds(BlockSoundGroup.METAL).luminance(s -> 10));

    public static final Block INFINITE_AETHER = new InfiniteAetherBlock(
            AbstractBlock.Settings.create().strength(3.0f, 20.0f).requiresTool());

    public static final Block AETHER_ALTAR_CORE = new AetherAltarCoreBlock(
            AbstractBlock.Settings.create().strength(12.0f, 1200.0f).requiresTool().sounds(BlockSoundGroup.NETHERITE));

    public static final Block WASTELAND_GATE_CONTROLLER = new DimensionalGateBlock(
            AetherDimensions.WASTELAND_REMNANT, "核废土旧世", "E2",
            AbstractBlock.Settings.create().strength(6.0f, 60.0f).requiresTool().sounds(BlockSoundGroup.METAL));

    public static final Block AETHER_REALM_GATE_CONTROLLER = new DimensionalGateBlock(
            AetherDimensions.AETHER_REALM, "能量界·以太彼岸", "E4",
            AbstractBlock.Settings.create().strength(8.0f, 120.0f).requiresTool().sounds(BlockSoundGroup.METAL));

    public static final Block MONUMENT_RESTORATION_BEACON = new MonumentRestorationBeaconBlock(
            AbstractBlock.Settings.create().strength(8.0f, 120.0f).requiresTool().sounds(BlockSoundGroup.METAL));

    public static final Block UEG_CHARGING_DOCK = new UegChargingDockBlock(
            AbstractBlock.Settings.create().strength(4.5f, 30.0f).requiresTool().sounds(BlockSoundGroup.METAL));

    public static final Block UEG_POWER_PYLON = new UegPowerPylonBlock(
            AbstractBlock.Settings.create().strength(4.0f, 30.0f).requiresTool().sounds(BlockSoundGroup.METAL));

    public static final Block UEG_RELAY_POST = new UegRelayPostBlock(
            AbstractBlock.Settings.create().strength(3.0f, 18.0f).requiresTool().sounds(BlockSoundGroup.METAL));

    public static final Block UEG_WIRELESS_POWER_HUB = new UegWirelessPowerHubBlock(
            AbstractBlock.Settings.create().strength(4.5f, 35.0f).requiresTool().sounds(BlockSoundGroup.METAL));

    /* ===== 3. 11 座上古元素分研谐振锚点 ===== */
    public static final Map<ElementType, Block> SANCTUM_CORES = new EnumMap<>(ElementType.class);

    /* ===== 4. 15 台现代重工业与奇点终局机器 ===== */
    public static final Map<AetherMachineKind, Block> MACHINES = new EnumMap<>(AetherMachineKind.class);

    public static BlockEntityType<AetherMachineBlockEntity> AETHER_MACHINE_BLOCK_ENTITY;
    public static BlockEntityType<com.annihilation.aether.block.InfiniteAetherBlockEntity> INFINITE_AETHER_BLOCK_ENTITY;
    public static BlockEntityType<UegChargingDockBlockEntity> UEG_CHARGING_DOCK_BLOCK_ENTITY;
    public static BlockEntityType<UegPowerPylonBlockEntity> UEG_POWER_PYLON_BLOCK_ENTITY;
    public static BlockEntityType<UegRelayPostBlockEntity> UEG_RELAY_POST_BLOCK_ENTITY;
    public static BlockEntityType<UegWirelessPowerHubBlockEntity> UEG_WIRELESS_POWER_HUB_BLOCK_ENTITY;
    public static ExtendedScreenHandlerType<AetherMachineScreenHandler, AetherMachineData> AETHER_MACHINE_SCREEN_HANDLER;

    public static void register() {
        LIQUID_AETHER_BLOCK = regFluidBlock("liquid_aether_block",
                new FluidBlock(AetherFluids.LIQUID_AETHER,
                        AbstractBlock.Settings.create().replaceable().noCollision().strength(100.0f).dropsNothing().luminance(s -> 12)));
        SULFURIC_ACID_BLOCK = regFluidBlock("sulfuric_acid_block",
                new FluidBlock(AetherFluids.SULFURIC_ACID,
                        AbstractBlock.Settings.create().replaceable().noCollision().strength(100.0f).dropsNothing()));
        HYDROFLUORIC_ACID_BLOCK = regFluidBlock("hydrofluoric_acid_block",
                new FluidBlock(AetherFluids.HYDROFLUORIC_ACID,
                        AbstractBlock.Settings.create().replaceable().noCollision().strength(100.0f).dropsNothing()));
        P507_EXTRACTANT_BLOCK = regFluidBlock("p507_extractant_block",
                new FluidBlock(AetherFluids.P507_EXTRACTANT,
                        AbstractBlock.Settings.create().replaceable().noCollision().strength(100.0f).dropsNothing()));

        regDecoBlock("aether_crystal_block", AETHER_CRYSTAL_BLOCK);
        regMachineTabBlock("magnetic_confinement_ring", MAGNETIC_CONFINEMENT_RING);
        regMachineTabBlock("singularity_stabilizer", SINGULARITY_STABILIZER);
        regMachineTabBlock("infinite_aether", INFINITE_AETHER);
        regDecoBlock("aether_altar_core", AETHER_ALTAR_CORE);
        regMachineTabBlock("wasteland_gate_controller", WASTELAND_GATE_CONTROLLER);
        regMachineTabBlock("aether_realm_gate_controller", AETHER_REALM_GATE_CONTROLLER);
        regMachineTabBlock("monument_restoration_beacon", MONUMENT_RESTORATION_BEACON);
        regMachineTabBlock("ueg_charging_dock", UEG_CHARGING_DOCK);
        regMachineTabBlock("ueg_power_pylon", UEG_POWER_PYLON);
        regMachineTabBlock("ueg_relay_post", UEG_RELAY_POST);
        regMachineTabBlock("ueg_wireless_power_hub", UEG_WIRELESS_POWER_HUB);

        for (ElementType el : ElementType.VALUES) {
            Block core = new SanctumCoreBlock(el,
                    AbstractBlock.Settings.create().strength(8.0f, 600.0f).requiresTool().sounds(BlockSoundGroup.DEEPSLATE_TILES));
            SANCTUM_CORES.put(el, regDecoBlock("sanctum_core_" + el.id(), core));
        }

        List<Block> machineBlockList = new ArrayList<>();
        for (AetherMachineKind kind : AetherMachineKind.VALUES) {
            Block mb = new AetherMachineBlock(
                    AbstractBlock.Settings.create().strength(4.5f, 20.0f).requiresTool().sounds(BlockSoundGroup.METAL),
                    kind);
            MACHINES.put(kind, regMachineTabBlock(kind.id(), mb));
            machineBlockList.add(mb);
        }

        AETHER_MACHINE_BLOCK_ENTITY = Registry.register(
                Registries.BLOCK_ENTITY_TYPE,
                Annihilation.id("aether_machine"),
                FabricBlockEntityTypeBuilder.create(
                        AetherMachineBlockEntity::new,
                        machineBlockList.toArray(new Block[0])
                ).build());

        INFINITE_AETHER_BLOCK_ENTITY = Registry.register(
                Registries.BLOCK_ENTITY_TYPE,
                Annihilation.id("infinite_aether"),
                FabricBlockEntityTypeBuilder.create(
                        com.annihilation.aether.block.InfiniteAetherBlockEntity::new,
                        INFINITE_AETHER
                ).build());

        UEG_CHARGING_DOCK_BLOCK_ENTITY = Registry.register(
                Registries.BLOCK_ENTITY_TYPE,
                Annihilation.id("ueg_charging_dock"),
                FabricBlockEntityTypeBuilder.create(
                        UegChargingDockBlockEntity::new,
                        UEG_CHARGING_DOCK
                ).build());

        UEG_POWER_PYLON_BLOCK_ENTITY = Registry.register(
                Registries.BLOCK_ENTITY_TYPE,
                Annihilation.id("ueg_power_pylon"),
                FabricBlockEntityTypeBuilder.create(
                        UegPowerPylonBlockEntity::new,
                        UEG_POWER_PYLON
                ).build());

        UEG_RELAY_POST_BLOCK_ENTITY = Registry.register(
                Registries.BLOCK_ENTITY_TYPE,
                Annihilation.id("ueg_relay_post"),
                FabricBlockEntityTypeBuilder.create(
                        UegRelayPostBlockEntity::new,
                        UEG_RELAY_POST
                ).build());

        UEG_WIRELESS_POWER_HUB_BLOCK_ENTITY = Registry.register(
                Registries.BLOCK_ENTITY_TYPE,
                Annihilation.id("ueg_wireless_power_hub"),
                FabricBlockEntityTypeBuilder.create(
                        UegWirelessPowerHubBlockEntity::new,
                        UEG_WIRELESS_POWER_HUB
                ).build());

        AETHER_MACHINE_SCREEN_HANDLER = Registry.register(
                Registries.SCREEN_HANDLER,
                Annihilation.id("aether_machine"),
                new ExtendedScreenHandlerType<>(AetherMachineScreenHandler::new, AetherMachineData.CODEC));

        // 注册 EnergyStorage.SIDED 与 FluidStorage.SIDED
        EnergyStorage.SIDED.registerForBlockEntity((be, dir) -> be, AETHER_MACHINE_BLOCK_ENTITY);
        EnergyStorage.SIDED.registerForBlockEntity((be, dir) -> be.energy, UEG_CHARGING_DOCK_BLOCK_ENTITY);
        EnergyStorage.SIDED.registerForBlockEntity((be, dir) -> be.energy, UEG_POWER_PYLON_BLOCK_ENTITY);
        EnergyStorage.SIDED.registerForBlockEntity((be, dir) -> be.energy, UEG_WIRELESS_POWER_HUB_BLOCK_ENTITY);
        FluidStorage.SIDED.registerForBlockEntity((be, dir) -> {
            if (dir == Direction.DOWN) {
                return be.outputTank;
            }
            if (dir == Direction.UP) {
                return be.inputTank;
            }
            return new net.fabricmc.fabric.api.transfer.v1.storage.base.CombinedStorage<>(List.of(
                    net.fabricmc.fabric.api.transfer.v1.storage.base.FilteringStorage.insertOnlyOf(be.inputTank),
                    net.fabricmc.fabric.api.transfer.v1.storage.base.FilteringStorage.extractOnlyOf(be.outputTank)
            ));
        }, AETHER_MACHINE_BLOCK_ENTITY);
        FluidStorage.SIDED.registerForBlockEntity((be, dir) -> be.fluidStorage, INFINITE_AETHER_BLOCK_ENTITY);

        // 挂载 BiomeAbundanceEngine 遗迹谐振锚点扫描回调：12m 内存在对应 SanctumCoreBlock 即激活 85% 特富集！
        BiomeAbundanceEngine.setAnchorResolver((world, pos) -> {
            for (BlockPos bp : BlockPos.iterate(pos.add(-12, -6, -12), pos.add(12, 6, 12))) {
                if (world.getBlockState(bp).getBlock() instanceof SanctumCoreBlock core) {
                    return core.element();
                }
            }
            return null;
        });

        // 注册 48 种 UEG 科幻建筑与 3D 定制内饰方块（v5.7）
        UegDecorBlocks.register();
    }

    private static Block regFluidBlock(String id, Block b) {
        Registry.register(Registries.BLOCK, Annihilation.id(id), b);
        ModBlocks.BLOCKS.add(b);
        return b;
    }

    private static Block regDecoBlock(String id, Block b) {
        Registry.register(Registries.BLOCK, Annihilation.id(id), b);
        BlockItem bi = new BlockItem(b, new Item.Settings());
        Registry.register(Registries.ITEM, Annihilation.id(id), bi);
        ALL_AETHER_BLOCKS.add(b);
        AETHER_BLOCK_ITEMS.add(bi);
        ModBlocks.BLOCKS.add(b);
        return b;
    }

    private static Block regMachineTabBlock(String id, Block b) {
        Registry.register(Registries.BLOCK, Annihilation.id(id), b);
        BlockItem bi = new BlockItem(b, new Item.Settings());
        Registry.register(Registries.ITEM, Annihilation.id(id), bi);
        ALL_AETHER_BLOCKS.add(b);
        AETHER_BLOCK_ITEMS.add(bi);
        ModBlocks.BLOCKS.add(b);
        ModMachines.MACHINE_ITEMS.add(bi);
        return b;
    }

    private AetherBlocks() {
    }
}
