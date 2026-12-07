package com.annihilation.registry;

import com.annihilation.Annihilation;
import net.minecraft.block.AbstractBlock;
import net.minecraft.block.Block;
import net.minecraft.block.MapColor;
import net.minecraft.item.BlockItem;
import net.minecraft.item.Item;
import net.minecraft.registry.Registries;
import net.minecraft.registry.Registry;
import net.minecraft.sound.BlockSoundGroup;

/**
 * 所有方块的注册。
 *
 * 约定：方块与其 BlockItem 同 id、成对注册。
 * registerBlock() 会自动创建 BlockItem，并追加进 ModItems.MATERIALS_ENTRIES，
 * 这样材料标签页里的方块会排在所有物品之后。
 *
 * 挖掘等级与镐可挖标签在 data/minecraft/tags/block 下维护：
 * - mineable/pickaxe.json  —— 全部 27 个方块；
 * - needs_stone_tool / needs_iron_tool / needs_diamond_tool。
 */
public final class ModBlocks {

    private static int registeredCount;

    /* 所有方块与对应 BlockItem，供数据生成（战利品表 / 模型 / 标签）遍历 */
    public static final java.util.List<Block> BLOCKS = new java.util.ArrayList<>();
    public static final java.util.List<Item> BLOCK_ITEMS = new java.util.ArrayList<>();
    public static final java.util.List<Block> PIPE_BLOCKS = new java.util.ArrayList<>();
    public static final java.util.List<Item> PIPE_ITEMS = new java.util.ArrayList<>();
    /** 已注册的方块数量（方块与 BlockItem 同 id，数量一致）。 */
    public static int registeredCount() {
        return registeredCount;
    }

    /* ===== 材料 ===== */

    //材料块
    public static final Block ANNIHILATION_BLOCK = metalBlock(10.0f, 100.0f);

    //矿物
    public static final Block TIN_ORE = metalBlock(3.0f, 3.0f);

    public static final Block SILVER_ORE = metalBlock(3.0f, 3.0f);

    public static final Block ALUMINIUM_ORE = metalBlock(3.0f, 3.0f);

    public static final Block LEAD_ORE = metalBlock(3.5f, 3.0f);

    public static final Block NICKEL_ORE = metalBlock(3.5f, 3.0f);

    public static final Block COBALT_ORE = metalBlock(3.5f, 3.0f);

    public static final Block CHROMIUM_ORE = metalBlock(3.5f, 3.0f);

    public static final Block TUNGSTEN_ORE = metalBlock(4.5f, 6.0f);

    public static final Block URANIUM_ORE = metalBlock(3.5f, 3.0f);
    public static final Block FLUORITE_ORE = metalBlock(3.0f, 3.0f);

    public static final Block LITHIUM_ORE = metalBlock(3.0f, 3.0f);

    // 深板岩矿物（11 种与普通矿石一一对应，适配 Y<0 深层矿脉）
    public static final Block DEEPSLATE_TIN_ORE = deepslateOreBlock(4.5f, 3.0f);
    public static final Block DEEPSLATE_SILVER_ORE = deepslateOreBlock(4.5f, 3.0f);
    public static final Block DEEPSLATE_ALUMINIUM_ORE = deepslateOreBlock(4.5f, 3.0f);
    public static final Block DEEPSLATE_LEAD_ORE = deepslateOreBlock(5.0f, 3.0f);
    public static final Block DEEPSLATE_NICKEL_ORE = deepslateOreBlock(5.0f, 3.0f);
    public static final Block DEEPSLATE_COBALT_ORE = deepslateOreBlock(5.0f, 3.0f);
    public static final Block DEEPSLATE_CHROMIUM_ORE = deepslateOreBlock(5.0f, 3.0f);
    public static final Block DEEPSLATE_TUNGSTEN_ORE = deepslateOreBlock(6.0f, 6.0f);
    public static final Block DEEPSLATE_URANIUM_ORE = deepslateOreBlock(5.0f, 3.0f);
    public static final Block DEEPSLATE_FLUORITE_ORE = deepslateOreBlock(4.5f, 3.0f);
    public static final Block DEEPSLATE_LITHIUM_ORE = deepslateOreBlock(4.5f, 3.0f);

    //金属块
    public static final Block TIN_BLOCK = metalBlock(2.0f, 4.0f);

    public static final Block SILVER_BLOCK = metalBlock(3.0f, 5.0f);

    public static final Block ALUMINIUM_BLOCK = metalBlock(2.5f, 5.0f);

    public static final Block LEAD_BLOCK = metalBlock(3.0f, 6.0f);

    public static final Block NICKEL_BLOCK = metalBlock(4.0f, 6.0f);

    public static final Block COBALT_BLOCK = metalBlock(4.0f, 6.0f);

    public static final Block CHROMIUM_BLOCK = metalBlock(4.5f, 6.0f);

    public static final Block TUNGSTEN_BLOCK = metalBlock(5.0f, 9.0f);

    public static final Block LITHIUM_BLOCK = metalBlock(1.5f, 3.0f);

    public static final Block STEEL_BLOCK = metalBlock(5.0f, 6.0f);

    public static final Block STEEL_BARS = new net.minecraft.block.PaneBlock(
            AbstractBlock.Settings.create().strength(5.0f, 6.0f).requiresTool()
                    .sounds(BlockSoundGroup.METAL).nonOpaque());

    public static final Block REACTOR_CASING = metalBlock(5.0f, 100.0f);

    public static final Block REACTOR_FUEL_PORT = new com.annihilation.Block.Machines.FuelPortBlock(
            AbstractBlock.Settings.create().strength(5.0f, 100.0f).requiresTool());

    public static final Block REACTOR_WASTE_PORT = new com.annihilation.Block.Machines.WastePortBlock(
            AbstractBlock.Settings.create().strength(5.0f, 100.0f).requiresTool());

    public static final Block REACTOR_ENERGY_PORT = new com.annihilation.Block.Machines.ReactorEnergyPortBlock(
            AbstractBlock.Settings.create().strength(5.0f, 100.0f).requiresTool());

    public static final Block COOLANT_PORT = new com.annihilation.Block.Machines.CoolantPortBlock(
            AbstractBlock.Settings.create().strength(5.0f, 100.0f).requiresTool());

    public static final Block INFINITE_WATER = new com.annihilation.Block.Machines.InfiniteWaterBlock(
            AbstractBlock.Settings.create().strength(2.0f, 6.0f));

    public static final Block INFINITE_COOLANT = new com.annihilation.Block.Machines.InfiniteCoolantBlock(
            AbstractBlock.Settings.create().strength(2.0f, 6.0f));

    public static final Block COOLANT_FLUID = new com.annihilation.Block.Machines.CoolantFluidBlock(
            (net.minecraft.fluid.FlowableFluid) ModFluids.COOLANT,
            AbstractBlock.Settings.create().replaceable().noCollision().strength(100.0f).dropsNothing());






    public static final Block ANNIHILATION_ALLOY_BLOCK = metalBlock(10.0f, 100.0f);
    public static final Block THUNDERVEIN_ALLOY_BLOCK = metalBlock(6.0f, 8.0f);
    public static final Block DUSKSHADE_ALLOY_BLOCK = metalBlock(6.0f, 8.0f);
    public static final Block STARHEART_ALLOY_BLOCK = metalBlock(7.0f, 10.0f);
    public static final Block VOIDREACH_ALLOY_BLOCK = metalBlock(8.0f, 12.0f);

    /* ===== 注册 ===== */

    public static void register() {
        registerBlock("annihilation_block", ANNIHILATION_BLOCK);
        registerBlock("tin_ore", TIN_ORE);
        registerBlock("silver_ore", SILVER_ORE);
        registerBlock("aluminium_ore", ALUMINIUM_ORE);
        registerBlock("lead_ore", LEAD_ORE);
        registerBlock("nickel_ore", NICKEL_ORE);
        registerBlock("cobalt_ore", COBALT_ORE);
        registerBlock("chromium_ore", CHROMIUM_ORE);
        registerBlock("tungsten_ore", TUNGSTEN_ORE);
        registerBlock("uranium_ore", URANIUM_ORE);
        registerBlock("fluorite_ore", FLUORITE_ORE);
        Registry.register(Registries.BLOCK, Annihilation.id("coolant_fluid"), COOLANT_FLUID);
        BLOCKS.add(COOLANT_FLUID);
        registeredCount++;
        registerBlock("lithium_ore", LITHIUM_ORE);

        registerBlock("deepslate_tin_ore", DEEPSLATE_TIN_ORE);
        registerBlock("deepslate_silver_ore", DEEPSLATE_SILVER_ORE);
        registerBlock("deepslate_aluminium_ore", DEEPSLATE_ALUMINIUM_ORE);
        registerBlock("deepslate_lead_ore", DEEPSLATE_LEAD_ORE);
        registerBlock("deepslate_nickel_ore", DEEPSLATE_NICKEL_ORE);
        registerBlock("deepslate_cobalt_ore", DEEPSLATE_COBALT_ORE);
        registerBlock("deepslate_chromium_ore", DEEPSLATE_CHROMIUM_ORE);
        registerBlock("deepslate_tungsten_ore", DEEPSLATE_TUNGSTEN_ORE);
        registerBlock("deepslate_uranium_ore", DEEPSLATE_URANIUM_ORE);
        registerBlock("deepslate_fluorite_ore", DEEPSLATE_FLUORITE_ORE);
        registerBlock("deepslate_lithium_ore", DEEPSLATE_LITHIUM_ORE);

        registerBlock("tin_block", TIN_BLOCK);
        registerBlock("silver_block", SILVER_BLOCK);
        registerBlock("aluminium_block", ALUMINIUM_BLOCK);
        registerBlock("lead_block", LEAD_BLOCK);
        registerBlock("nickel_block", NICKEL_BLOCK);
        registerBlock("cobalt_block", COBALT_BLOCK);
        registerBlock("chromium_block", CHROMIUM_BLOCK);
        registerBlock("tungsten_block", TUNGSTEN_BLOCK);
        registerBlock("lithium_block", LITHIUM_BLOCK);
        registerBlock("steel_block", STEEL_BLOCK);
        registerBlock("steel_bars", STEEL_BARS);
        registerBlock("reactor_casing", REACTOR_CASING);
        registerBlock("reactor_fuel_port", REACTOR_FUEL_PORT);
        registerBlock("reactor_waste_port", REACTOR_WASTE_PORT);
        registerBlock("reactor_energy_port", REACTOR_ENERGY_PORT);
        registerBlock("coolant_port", COOLANT_PORT);
        registerBlock("infinite_water", INFINITE_WATER);
        registerBlock("infinite_coolant", INFINITE_COOLANT);
        registerBlock("annihilation_alloy_block", ANNIHILATION_ALLOY_BLOCK);
        registerBlock("thundervein_alloy_block", THUNDERVEIN_ALLOY_BLOCK);
        registerBlock("duskshade_alloy_block", DUSKSHADE_ALLOY_BLOCK);
        registerBlock("starheart_alloy_block", STARHEART_ALLOY_BLOCK);
        registerBlock("voidreach_alloy_block", VOIDREACH_ALLOY_BLOCK);

        for (com.annihilation.Block.Machines.PipeType type : com.annihilation.Block.Machines.PipeType.values()) {
            for (int tier = 1; tier <= 5; tier++) {
                if (type.onlyHighTier() && tier < 4) {
                    continue;
                }
                String name = type.id() + "_pipe_" + tier;
                Block block = new com.annihilation.Block.Machines.PipeBlock(
                        AbstractBlock.Settings.create().strength(1.5f, 6.0f).requiresTool()
                                .luminance(s -> type.transfersEnergy() ? 5 : 0),
                        type, tier);
                registerBlock(name, block);
                PIPE_BLOCKS.add(block);
                PIPE_ITEMS.add(block.asItem());
            }
        }
    }

    /**
     * 所有金属/矿物方块共用的基础设置。
     * 硬度、抗爆按设计表填；需要镐来挖（工具类型，不是等级）。
     */
    private static Block metalBlock(float hardness, float resistance) {
        return new Block(AbstractBlock.Settings.create()
                .strength(hardness, resistance)
                .requiresTool());
    }

    private static Block deepslateOreBlock(float hardness, float resistance) {
        return new Block(AbstractBlock.Settings.create()
                .mapColor(MapColor.DEEPSLATE_GRAY)
                .sounds(BlockSoundGroup.DEEPSLATE)
                .strength(hardness, resistance)
                .requiresTool());
    }

    /**
     * 注册方块 + 自动创建同 id 的 BlockItem。
     * 和 ModItems.register(name, item) 对称：一个名字只管一个注册项。
     */
    private static void registerBlock(String name, Block block) {
        Registry.register(Registries.BLOCK, Annihilation.id(name), block);
        BlockItem item = new BlockItem(block, new Item.Settings());
        Registry.register(Registries.ITEM, Annihilation.id(name), item);
        BLOCKS.add(block);
        BLOCK_ITEMS.add(item);
        registeredCount++;
    }

    private ModBlocks() {
    }
}
