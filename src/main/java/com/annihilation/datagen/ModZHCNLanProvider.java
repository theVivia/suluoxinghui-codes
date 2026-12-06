package com.annihilation.datagen;

import com.annihilation.Annihilation;
import com.annihilation.registry.ModBlocks;
import com.annihilation.registry.ModItems;
import com.annihilation.registry.ModMachines;
import net.fabricmc.fabric.api.datagen.v1.FabricDataOutput;
import net.fabricmc.fabric.api.datagen.v1.provider.FabricLanguageProvider;
import net.minecraft.registry.RegistryKey;
import net.minecraft.registry.RegistryKeys;
import net.minecraft.registry.RegistryWrapper;

import java.util.concurrent.CompletableFuture;

/**
 * zh_cn 语言文件，由 datagen 生成。
 * 键来自 ModItems / ModBlocks 与三个创造模式标签页。
 */
public class ModZHCNLanProvider extends FabricLanguageProvider {

    public ModZHCNLanProvider(FabricDataOutput dataOutput, CompletableFuture<RegistryWrapper.WrapperLookup> registryLookup) {
        super(dataOutput, "zh_cn", registryLookup);
    }

    @Override
    public void generateTranslations(RegistryWrapper.WrapperLookup registryLookup, TranslationBuilder translationBuilder) {
        translationBuilder.add(ModBlocks.ALUMINIUM_BLOCK, "铝块");
        translationBuilder.add(ModBlocks.ALUMINIUM_ORE, "铝矿");
        translationBuilder.add(ModBlocks.ANNIHILATION_ALLOY_BLOCK, "湮灭合金块");
        translationBuilder.add(ModBlocks.ANNIHILATION_BLOCK, "湮灭物质块");
        translationBuilder.add(ModBlocks.CHROMIUM_BLOCK, "铬块");
        translationBuilder.add(ModBlocks.CHROMIUM_ORE, "铬矿");
        translationBuilder.add(ModBlocks.LEAD_BLOCK, "铅块");
        translationBuilder.add(ModBlocks.LEAD_ORE, "铅矿");
        translationBuilder.add(ModBlocks.LITHIUM_BLOCK, "锂块");
        translationBuilder.add(ModBlocks.LITHIUM_ORE, "锂矿");
        translationBuilder.add(ModBlocks.NICKEL_BLOCK, "镍块");
translationBuilder.add(ModBlocks.COBALT_BLOCK, "钴块");
        translationBuilder.add(ModBlocks.NICKEL_ORE, "镍矿");
translationBuilder.add(ModBlocks.COBALT_ORE, "钴矿");
        translationBuilder.add(ModBlocks.SILVER_BLOCK, "银块");
        translationBuilder.add(ModBlocks.SILVER_ORE, "银矿");
        translationBuilder.add(ModBlocks.STEEL_BLOCK, "钢块");
        translationBuilder.add(ModBlocks.TIN_BLOCK, "锡块");
        translationBuilder.add(ModBlocks.TIN_ORE, "锡矿");
        translationBuilder.add(ModBlocks.TUNGSTEN_BLOCK, "钨块");
        translationBuilder.add(ModBlocks.TUNGSTEN_ORE, "钨矿");
        translationBuilder.add(ModBlocks.URANIUM_ORE, "铀矿");
        translationBuilder.add(ModItems.ANNIHILATION_ALLOY_DUST, "湮灭合金粉");
        translationBuilder.add(ModItems.ALUMINIUM_DUST, "铝粉");
        translationBuilder.add(ModItems.ALUMINIUM_INGOT, "铝锭");
        translationBuilder.add(ModItems.ALUMINIUM_NUGGET, "铝粒");
        translationBuilder.add(ModItems.ALUMINIUM_PLATE, "铝板");
        translationBuilder.add(ModItems.ANNIHILATION_ALLOY, "湮灭合金锭");
        translationBuilder.add(ModItems.ANNIHILATION_ALLOY_NUGGET, "湮灭合金粒");
        translationBuilder.add(ModItems.ANNIHILATION_ALLOY_PLATE, "湮灭合金板");
        translationBuilder.add(ModItems.ANNIHILATION_INGOT, "湮灭物质锭");
        translationBuilder.add(ModItems.ANNIHILATION_NUGGET, "湮灭物质粒");
        translationBuilder.add(ModItems.ANNIHILATION_SINGULARITY, "湮灭奇点");
        translationBuilder.add(ModItems.ANTIMATTER_CLUMP, "反物质团");
        translationBuilder.add(ModItems.CHROMIUM_DUST, "铬粉");
        translationBuilder.add(ModItems.CHROMIUM_INGOT, "铬锭");
        translationBuilder.add(ModItems.CHROMIUM_NUGGET, "铬粒");
        translationBuilder.add(ModItems.CHROMIUM_PLATE, "铬板");
        translationBuilder.add(ModItems.COAL_DUST, "煤粉");
        translationBuilder.add(ModItems.COPPER_DUST, "铜粉");
        translationBuilder.add(ModItems.COPPER_PLATE, "铜板");
        translationBuilder.add(ModItems.DIAMOND_DUST, "钻石粉");
        translationBuilder.add(ModItems.EMERALD_DUST, "绿宝石粉");
        translationBuilder.add(ModItems.FORGING_HAMMER, "锻造锤");
        translationBuilder.add(ModItems.FILE, "锉刀");
        translationBuilder.add(ModItems.GOLD_DUST, "金粉");
        translationBuilder.add(ModItems.IRON_DUST, "铁粉");
        translationBuilder.add(ModItems.IRON_PLATE, "铁板");
        translationBuilder.add(ModItems.GOLD_PLATE, "金板");
        translationBuilder.add(ModItems.LAPIS_DUST, "青金石粉");
        translationBuilder.add(ModItems.LEAD_DUST, "铅粉");
        translationBuilder.add(ModItems.LEAD_INGOT, "铅锭");
        translationBuilder.add(ModItems.LEAD_NUGGET, "铅粒");
        translationBuilder.add(ModItems.LEAD_PLATE, "铅板");
        translationBuilder.add(ModItems.LITHIUM_DUST, "锂粉");
        translationBuilder.add(ModItems.LITHIUM_INGOT, "锂锭");
        translationBuilder.add(ModItems.LITHIUM_NUGGET, "锂粒");
        translationBuilder.add(ModItems.LITHIUM_PLATE, "锂板");
        translationBuilder.add(ModItems.MASS_CLUMP, "物质团");
        translationBuilder.add(ModItems.NICKEL_DUST, "镍粉");
translationBuilder.add(ModItems.COBALT_DUST, "钴粉");
        translationBuilder.add(ModItems.NICKEL_INGOT, "镍锭");
translationBuilder.add(ModItems.COBALT_INGOT, "钴锭");
        translationBuilder.add(ModItems.NICKEL_NUGGET, "镍粒");
translationBuilder.add(ModItems.COBALT_NUGGET, "钴粒");
        translationBuilder.add(ModItems.NICKEL_PLATE, "镍板");
translationBuilder.add(ModItems.COBALT_PLATE, "钴板");
        translationBuilder.add(ModItems.QUARTZ_DUST, "石英粉");
        translationBuilder.add(ModItems.SILVER_DUST, "银粉");
        translationBuilder.add(ModItems.SILVER_INGOT, "银锭");
        translationBuilder.add(ModItems.SILVER_NUGGET, "银粒");
        translationBuilder.add(ModItems.SILVER_PLATE, "银板");
        translationBuilder.add(ModItems.STEEL_DUST, "钢粉");
        translationBuilder.add(ModItems.STEEL_INGOT, "钢锭");
        translationBuilder.add(ModItems.STEEL_NUGGET, "钢粒");
        translationBuilder.add(ModItems.STEEL_PLATE, "钢板");
        translationBuilder.add(ModItems.TIN_DUST, "锡粉");
        translationBuilder.add(ModItems.TIN_INGOT, "锡锭");
        translationBuilder.add(ModItems.TIN_NUGGET, "锡粒");
        translationBuilder.add(ModItems.TIN_PLATE, "锡板");
        translationBuilder.add(ModItems.TUNGSTEN_DUST, "钨粉");
        translationBuilder.add(ModItems.TUNGSTEN_INGOT, "钨锭");
        translationBuilder.add(ModItems.TUNGSTEN_NUGGET, "钨粒");
        translationBuilder.add(ModItems.TUNGSTEN_PLATE, "钨板");
        translationBuilder.add(ModItems.URANIUM_DUST, "铀粉");
        translationBuilder.add(ModItems.ENRICHED_URANIUM, "浓缩铀");
        translationBuilder.add(ModItems.COPPER_GEAR, "铜齿轮");
        translationBuilder.add(ModItems.TIN_GEAR, "锡齿轮");
        translationBuilder.add(ModItems.SILVER_GEAR, "银齿轮");
        translationBuilder.add(ModItems.ALUMINIUM_GEAR, "铝齿轮");
        translationBuilder.add(ModItems.LEAD_GEAR, "铅齿轮");
        translationBuilder.add(ModItems.NICKEL_GEAR, "镍齿轮");
translationBuilder.add(ModItems.COBALT_GEAR, "钴齿轮");
        translationBuilder.add(ModItems.CHROMIUM_GEAR, "铬齿轮");
        translationBuilder.add(ModItems.TUNGSTEN_GEAR, "钨齿轮");
        translationBuilder.add(ModItems.LITHIUM_GEAR, "锂齿轮");
        translationBuilder.add(ModItems.STEEL_GEAR, "钢齿轮");
        translationBuilder.add(ModItems.GOLD_GEAR, "金齿轮");
        translationBuilder.add(ModItems.ANNIHILATION_ALLOY_GEAR, "湮灭合金齿轮");
        translationBuilder.add(ModItems.PLIERS, "钳子");
        translationBuilder.add(ModItems.COPPER_COIL, "铜线圈");
        translationBuilder.add(ModItems.TIN_COIL, "锡线圈");
        translationBuilder.add(ModItems.SILVER_COIL, "银线圈");
        translationBuilder.add(ModItems.ALUMINIUM_COIL, "铝线圈");
        translationBuilder.add(ModItems.LEAD_COIL, "铅线圈");
        translationBuilder.add(ModItems.NICKEL_COIL, "镍线圈");
translationBuilder.add(ModItems.COBALT_COIL, "钴线圈");
        translationBuilder.add(ModItems.CHROMIUM_COIL, "铬线圈");
        translationBuilder.add(ModItems.TUNGSTEN_COIL, "钨线圈");
        translationBuilder.add(ModItems.LITHIUM_COIL, "锂线圈");
        translationBuilder.add(ModItems.STEEL_COIL, "钢线圈");
        translationBuilder.add(ModItems.IRON_COIL, "铁线圈");
        translationBuilder.add(ModItems.GOLD_COIL, "金线圈");
        translationBuilder.add(ModItems.ANNIHILATION_ALLOY_COIL, "湮灭合金线圈");
        translationBuilder.add(ModMachines.CRUSHER_MK1, "粉碎机 Mk.I");
        translationBuilder.add("container.crusher_mk1", "粉碎机 Mk.I");
        translationBuilder.add(ModMachines.FURNACE_GENERATOR, "火力发电机 Mk.I");
        translationBuilder.add(ModMachines.INFINITE_ENERGY, "无尽能源（测试）");
        translationBuilder.add("container.furnace_generator", "火力发电机 Mk.I");
        translationBuilder.add(ModMachines.PLATE_PRESS_MK1, "板材压制机 Mk.I");
        translationBuilder.add(ModMachines.GEAR_CUTTER_MK1, "齿轮加工机 Mk.I");
        translationBuilder.add(ModMachines.COIL_FORMER_MK1, "线圈成型器 Mk.I");
        translationBuilder.add(ModMachines.ELECTRIC_FURNACE_MK1, "电炉 Mk.I");
        translationBuilder.add(ModMachines.CRUSHER_MK2, "粉碎机 Mk.II");
        translationBuilder.add(ModMachines.PLATE_PRESS_MK2, "板材压制机 Mk.II");
        translationBuilder.add(ModMachines.ALLOY_SMELTER_MK1, "合金冶炼炉 Mk.I");
        translationBuilder.add(RegistryKey.of(RegistryKeys.ITEM_GROUP, Annihilation.id("combat")), "湮灭·装备");
        translationBuilder.add(RegistryKey.of(RegistryKeys.ITEM_GROUP, Annihilation.id("materials")), "湮灭·材料");
        translationBuilder.add(RegistryKey.of(RegistryKeys.ITEM_GROUP, Annihilation.id("tools")), "湮灭·工具");
        translationBuilder.add(RegistryKey.of(RegistryKeys.ITEM_GROUP,Annihilation.id("machines")),"湮灭·机器");
    }
}
