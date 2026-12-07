package com.annihilation.aether.research;

import com.annihilation.aether.core.ElementType;
import com.annihilation.aether.registry.AetherItems;
import com.annihilation.registry.ModItems;
import net.minecraft.item.Item;
import net.minecraft.item.ItemStack;
import net.minecraft.item.Items;
import org.jetbrains.annotations.Nullable;

import java.util.ArrayList;
import java.util.List;

/**
 * 全模组 58+ 台机器内置【可解锁科技配方书抽屉】目录。
 * 每条 RecipeCard 均绑定所需破译时代（requiredEra）与可选本征元素门禁（requiredElement），
 * 供 UegMachineScreen 右侧抽屉实时按 ClientResearchCache 状态展示明文配方或加密锁。
 */
public final class MachineRecipeCatalog {

    public record RecipeCard(
            int requiredEra,
            @Nullable ElementType requiredElement,
            List<ItemStack> inputs,
            List<ItemStack> outputs,
            String fluidHint,
            String note
    ) {
    }

    private static ItemStack st(Item item, int count) {
        return item == null ? ItemStack.EMPTY : new ItemStack(item, count);
    }

    private static RecipeCard card(int era, @Nullable ElementType el,
                                   List<ItemStack> in, List<ItemStack> out,
                                   String fluid, String note) {
        return new RecipeCard(era, el, in, out, fluid, note);
    }

    public static List<RecipeCard> recipesFor(String machineId) {
        if (machineId == null || machineId.isEmpty()) {
            return List.of();
        }

        // ===== 1. 《UEG 数据衍化算力终端》 =====
        if (machineId.equals("data_research_terminal")) {
            return List.of(
                    card(0, null, List.of(st(AetherItems.POD_BOOT_DISC, 1)),
                            List.of(st(AetherItems.UEG_LORE_CHIP_1, 1)), "0 E/t · 6s", "破译解锁 E1 工业启蒙蓝图"),
                    card(0, null, List.of(st(ModItems.STEEL_CASING, 1), st(AetherItems.COMPUTE_MODULE_T1, 1)),
                            List.of(st(ModItems.THUNDERVEIN_ALLOY_INGOT, 1)), "200 E/t · 装Mk.I", "破译解锁 E2 电气与核裂变"),
                    card(0, null, List.of(st(ModItems.DUSKSHADE_ALLOY_CASING, 1), st(AetherItems.COMPUTE_MODULE_T2, 1)),
                            List.of(st(ModItems.DUSKSHADE_ALLOY_INGOT, 1)), "200 E/t · 装Mk.II", "破译解锁 E3 聚变与元素化工"),
                    card(0, null, List.of(st(AetherItems.STARHEART_ALLOY_CASING, 1), st(AetherItems.COMPUTE_MODULE_T3, 1)),
                            List.of(st(AetherItems.AETHER_INGOT, 1)), "200 E/t · 装Mk.III", "破译解锁 E4 恒星与以太虹吸"),
                    card(0, null, List.of(st(AetherItems.VOIDREACH_ALLOY_CASING, 1), st(AetherItems.COMPUTE_MODULE_T4, 1)),
                            List.of(st(ModItems.ANNIHILATION_INGOT, 1)), "200 E/t · 装Mk.IV", "破译解锁 E5-E6 湮灭终局"),
                    card(0, null, List.of(st(AetherItems.masteryChip(ElementType.PYRO), 1)),
                            List.of(st(AetherItems.compact(ElementType.PYRO), 1)), "不消耗芯片 · 3s", "任一圣所芯片解锁对应元素"),
                    card(0, null, List.of(st(AetherItems.PHASE_ENGINE_SCRAP, 1)),
                            List.of(st(AetherItems.AETHER_DUST, 1)), "200 E/t", "相位残片还原随机锁定元素")
            );
        }

        // ===== 2. 19 台 Aether 化工 / 能源 / 奇点 / 终局机器 =====
        if (machineId.equals("industrial_electrolyzer")) {
            return List.of(
                    card(2, null, List.of(st(AetherItems.BRINE_SALT, 1), st(AetherItems.EMPTY_GAS_CELL, 2)),
                            List.of(st(AetherItems.HCL_ACID_CELL, 1), st(AetherItems.CAUSTIC_SODA, 1)), "500mB 水", "氯碱电解制盐酸与烧碱"),
                    card(2, null, List.of(st(AetherItems.EMPTY_GAS_CELL, 2)),
                            List.of(st(AetherItems.PRESSURIZED_H2_CELL, 1), st(AetherItems.PRESSURIZED_O2_CELL, 1)), "500mB 水", "电解水制氢氧钢瓶"),
                    card(2, null, List.of(st(ModItems.ALUMINIUM_DUST, 2), st(ModItems.FLUORITE_DUST, 1), st(ModItems.COAL_DUST, 1)),
                            List.of(st(ModItems.ALUMINIUM_INGOT, 2)), "400 E/t", "熔盐电解炼铝")
            );
        }
        if (machineId.equals("wet_acid_synthesizer")) {
            return List.of(
                    card(2, null, List.of(st(AetherItems.SULFUR_DUST, 1), st(AetherItems.PRESSURIZED_O2_CELL, 1)),
                            List.of(st(AetherItems.SULFURIC_ACID_CELL, 1)), "500mB 水->硫酸", "接触法合成浓硫酸"),
                    card(2, null, List.of(st(ModItems.FLUORITE_DUST, 2), st(AetherItems.SULFURIC_ACID_CELL, 1)),
                            List.of(st(AetherItems.AHF_ACID_CELL, 1), st(AetherItems.GYPSUM_SLAG, 1)), "+500mB AHF", "萤石酸解制无水氢氟酸"),
                    card(2, null, List.of(st(ModItems.URANIUM_DUST, 2), st(AetherItems.AHF_ACID_CELL, 1), st(AetherItems.EMPTY_GAS_CELL, 1)),
                            List.of(st(AetherItems.UF6_GAS_CELL, 2)), "600 E/t", "六氟化铀核料气化"),
                    card(2, null, List.of(st(ModItems.QUARTZ_DUST, 2), st(AetherItems.HCL_ACID_CELL, 1)),
                            List.of(st(AetherItems.TRICHLOROSILANE_CELL, 1)), "600 E/t", "合成多晶硅原料三氯氢硅"),
                    card(2, null, List.of(st(ModItems.QUARTZ_DUST, 2), st(ModItems.ALUMINIUM_DUST, 1), st(AetherItems.CAUSTIC_SODA, 1)),
                            List.of(st(AetherItems.ZEOLITE_SIEVE_EMPTY, 4)), "600 E/t", "水热合成 4A 沸石分子筛"),
                    card(2, null, List.of(st(ModItems.COAL_DUST, 1), st(AetherItems.CAUSTIC_SODA, 1), st(AetherItems.SULFURIC_ACID_CELL, 1)),
                            List.of(st(AetherItems.P507_EXTRACTANT_CELL, 1)), "+500mB P507", "合成 P507 有机萃取剂")
            );
        }
        if (machineId.equals("chemical_leaching_reactor")) {
            return List.of(
                    card(3, ElementType.PYRO, List.of(st(AetherItems.crude(ElementType.PYRO), 2), st(AetherItems.SULFURIC_ACID_CELL, 1)),
                            List.of(st(AetherItems.leachLiquor(ElementType.PYRO), 2), st(AetherItems.EMPTY_GAS_CELL, 1)), "酸浸", "火/雷/地粗相酸浸母液"),
                    card(2, null, List.of(st(AetherItems.POLYMORPHIC_TAILINGS, 4), st(AetherItems.SULFURIC_ACID_CELL, 1)),
                            List.of(st(AetherItems.SULFUR_DUST, 2), st(ModItems.LITHIUM_DUST, 1)), "800 E/t", "多相尾渣回收硫粉与锂粉"),
                    card(2, null, List.of(st(ModItems.SPENT_FUEL_ROD, 1), st(AetherItems.SULFURIC_ACID_CELL, 1)),
                            List.of(st(ModItems.DEPLETED_URANIUM, 2), st(ModItems.EMPTY_FUEL_ROD, 1)), "PUREX 核后处理", "乏燃料棒酸解提贫铀")
            );
        }
        if (machineId.equals("element_purifier")) {
            return List.of(
                    card(3, null, List.of(st(AetherItems.ZEOLITE_SIEVE_EMPTY, 1)),
                            List.of(st(AetherItems.crude(ElementType.HYDRO), 1), st(AetherItems.POLYMORPHIC_TAILINGS, 1)), "250mB 水 (1×)", "全11相按地貌平等捕集"),
                    card(3, null, List.of(st(AetherItems.ZEOLITE_SIEVE_EMPTY, 1)),
                            List.of(st(AetherItems.crude(ElementType.ANEMO), 2), st(AetherItems.POLYMORPHIC_TAILINGS, 1)), "250mB 冷却液 (2×)", "冷却液双倍效率捕集"),
                    card(4, null, List.of(st(AetherItems.ZEOLITE_SIEVE_EMPTY, 1)),
                            List.of(st(AetherItems.crude(ElementType.VOIDO), 4), st(AetherItems.POLYMORPHIC_TAILINGS, 1)), "250mB 液态以太 (4×)", "液态以太四倍高效捕集")
            );
        }
        if (machineId.equals("mixer_settler_bank")) {
            return List.of(
                    card(3, ElementType.PYRO, List.of(st(AetherItems.leachLiquor(ElementType.PYRO), 2), st(AetherItems.P507_EXTRACTANT_CELL, 1)),
                            List.of(st(AetherItems.refined(ElementType.PYRO), 2)), "P507 闭路循环", "火/雷/地 3N 母液提纯"),
                    card(3, ElementType.DEATHO, List.of(st(ModItems.DEPLETED_URANIUM, 2), st(AetherItems.P507_EXTRACTANT_CELL, 1)),
                            List.of(st(ModItems.ENRICHED_URANIUM, 1), st(AetherItems.refined(ElementType.DEATHO), 1)), "PUREX 后段", "贫铀再生浓缩铀 + 凋相精粉")
            );
        }
        if (machineId.equals("cryogenic_distillation_column")) {
            return List.of(
                    card(3, ElementType.HYDRO, List.of(st(AetherItems.crude(ElementType.HYDRO), 1), st(AetherItems.EMPTY_GAS_CELL, 1)),
                            List.of(st(AetherItems.refined(ElementType.HYDRO), 2), st(AetherItems.DEUTERIUM_CELL, 1)), "200mB 冷却液", "水相精馏副产聚变氘瓶"),
                    card(3, ElementType.CRYO, List.of(st(AetherItems.crude(ElementType.CRYO), 1)),
                            List.of(st(AetherItems.refined(ElementType.CRYO), 2)), "200mB 冷却液", "冰/风相深冷精馏提纯")
            );
        }
        if (machineId.equals("czochralski_puller")) {
            return List.of(
                    card(4, null, List.of(st(AetherItems.TRICHLOROSILANE_CELL, 1), st(AetherItems.PRESSURIZED_H2_CELL, 1)),
                            List.of(st(AetherItems.RAW_SILICON_BOULE, 2), st(AetherItems.EMPTY_GAS_CELL, 2)), "4000 E/t", "拉制单晶硅棒"),
                    card(4, ElementType.OPTICO, List.of(st(AetherItems.crude(ElementType.OPTICO), 2), st(AetherItems.SILICON_WAFER, 1)),
                            List.of(st(AetherItems.refined(ElementType.OPTICO), 2)), "4000 E/t", "9N 光相单晶提拉"),
                    card(4, ElementType.OPTICO, List.of(st(AetherItems.SILICON_WAFER, 1), st(AetherItems.refined(ElementType.OPTICO), 1), st(AetherItems.AQUA_REGIA_ETCHANT, 1)),
                            List.of(st(AetherItems.ETCHED_PHASE_WAFER, 2)), "4000 E/t", "蚀刻高维相位晶圆")
            );
        }
        if (machineId.equals("supercritical_lyophilizer")) {
            return List.of(
                    card(4, ElementType.DENDRO, List.of(st(AetherItems.crude(ElementType.DENDRO), 1)),
                            List.of(st(AetherItems.refined(ElementType.DENDRO), 2)), "200mB 冷却液/以太", "木/生/凋低温真空冻干"),
                    card(4, ElementType.BIRTHO, List.of(st(AetherItems.crude(ElementType.BIRTHO), 1)),
                            List.of(st(AetherItems.refined(ElementType.BIRTHO), 2)), "防热变性", "严禁进高温电炉(变碳灰)")
            );
        }
        if (machineId.equals("hip_element_compressor")) {
            return List.of(
                    card(3, ElementType.PYRO, List.of(st(AetherItems.refined(ElementType.PYRO), 4), st(ModItems.ALUMINIUM_PLATE, 1), st(AetherItems.masteryChip(ElementType.PYRO), 1)),
                            List.of(st(AetherItems.compact(ElementType.PYRO), 1)), "250mB 冷却液", "任意工业板+芯片(不消耗)压块"),
                    card(4, ElementType.VOIDO, List.of(st(AetherItems.refined(ElementType.VOIDO), 4), st(AetherItems.AETHER_PLATE, 1), st(AetherItems.masteryChip(ElementType.VOIDO), 1)),
                            List.of(st(AetherItems.compact(ElementType.VOIDO), 1)), "250mB 冷却液", "11 本征元素通用热等静压")
            );
        }
        if (machineId.equals("aether_phase_reactor")) {
            return List.of(
                    card(4, null, List.of(st(AetherItems.PHASE_ENGINE_SCRAP, 1)),
                            List.of(st(AetherItems.AETHER_DUST, 2)), "250mB 冷却液->1B以太", "虹吸以太(断冷却刷噬元生物!)"),
                    card(4, ElementType.VOIDO, List.of(st(AetherItems.crude(ElementType.VOIDO), 2), st(AetherItems.SUPERCONDUCTING_COIL, 1)),
                            List.of(st(AetherItems.refined(ElementType.VOIDO), 2)), "200mB 液态以太", "潘宁磁阱囚禁空相"),
                    card(3, null, List.of(st(ModItems.LITHIUM_DUST, 2), st(AetherItems.EMPTY_GAS_CELL, 1)),
                            List.of(st(AetherItems.TRITIUM_CELL, 1)), "12k E/t", "锂粉中子增殖制氚气瓶"),
                    card(4, null, List.of(st(AetherItems.compact(ElementType.CRYO), 1), st(AetherItems.compact(ElementType.ELECTRO), 1)),
                            List.of(st(AetherItems.SUPERCONDUCTING_COIL, 4)), "双元素母材", "冰+雷=超导 / 6大双元母材")
            );
        }
        if (machineId.equals("matter_compressor")) {
            return List.of(
                    card(3, null, List.of(st(Items.COBBLESTONE, 64)),
                            List.of(st(ModItems.MASS_CLUMP, 1)), "2k E/t", "任意64个物品压缩为质量团")
            );
        }
        if (machineId.equals("antimatter_collector")) {
            return List.of(
                    card(4, null, List.of(st(AetherItems.PRESSURIZED_H2_CELL, 1), st(AetherItems.BARYON_CONFINEMENT_LINING, 1)),
                            List.of(st(ModItems.ANTIMATTER_CLUMP, 1), st(AetherItems.EMPTY_GAS_CELL, 1)), "需 Y>=128 露天", "高空捕集反物质(衬套不消耗)")
            );
        }
        if (machineId.equals("annihilation_chamber")) {
            return List.of(
                    card(5, null, List.of(st(ModItems.MASS_CLUMP, 1), st(ModItems.ANTIMATTER_CLUMP, 1)),
                            List.of(st(ModItems.ANNIHILATION_NUGGET, 12)), "250mB 冷却液", "配4磁约束环防爆+稳定器增产")
            );
        }
        if (machineId.equals("singularity_press")) {
            return List.of(
                    card(5, null, List.of(st(ModItems.ANNIHILATION_INGOT, 8), st(AetherItems.DUALITY_CATALYST, 1)),
                            List.of(st(ModItems.ANNIHILATION_SINGULARITY, 1)), "20k E/t", "周围放奇点稳定器大幅提速")
            );
        }
        if (machineId.equals("tokamak_fusion_reactor")) {
            return List.of(
                    card(3, null, List.of(st(AetherItems.DEUTERIUM_CELL, 1), st(AetherItems.TRITIUM_CELL, 1)),
                            List.of(st(AetherItems.EMPTY_GAS_CELL, 2)), "+500k E/t (基础)", "E3 主力 D-T 核聚变发电"),
                    card(4, null, List.of(st(AetherItems.DEUTERIUM_CELL, 1), st(AetherItems.TRITIUM_CELL, 1)),
                            List.of(st(AetherItems.EMPTY_GAS_CELL, 2)), "250mB 以太 -> +1M E/t", "注入液态以太进入双倍超频")
            );
        }
        if (machineId.equals("annihilation_power_core")) {
            return List.of(
                    card(5, null, List.of(st(ModItems.MASS_CLUMP, 1), st(ModItems.ANTIMATTER_CLUMP, 1)),
                            List.of(), "+10M E/t", "档位1：正反物质对撞发电"),
                    card(5, null, List.of(st(ModItems.ANNIHILATION_INGOT, 1), st(AetherItems.AETHER_INGOT, 1)),
                            List.of(), "+50M E/t", "档位2：湮灭×以太共鸣发电"),
                    card(5, null, List.of(st(ModItems.ANNIHILATION_SINGULARITY, 1)),
                            List.of(), "+250M E/t", "档位3：奇点满载驱动造物炉")
            );
        }
        if (machineId.equals("void_creation_furnace")) {
            return List.of(
                    card(6, null, List.of(st(ModItems.ANNIHILATION_SINGULARITY, 1)),
                            List.of(st(ModItems.ANNIHILATION_SINGULARITY, 64)), "100M E/t", "保留NBT无损复制(禁容器)")
            );
        }
        if (machineId.equals("world_gene_bank")) {
            return List.of(
                    card(6, null, List.of(st(AetherItems.WORLD_GENE_SEED, 1)),
                            List.of(st(Items.GRASS_BLOCK, 1)), "50k E/t", "96m 生态治愈穹顶+地表复苏")
            );
        }

        // ===== 3. 核心能源与核裂变（E1~E2） =====
        if (machineId.equals("thermal_generator") || machineId.equals("steam_generator")) {
            return List.of(
                    card(1, null, List.of(st(Items.COAL, 1)), List.of(), "+1200 E/t", "E1 火力启动电源"),
                    card(1, null, List.of(st(Items.BLAZE_ROD, 1)), List.of(), "+1200 E/t", "支持原版全部可燃燃料")
            );
        }
        if (machineId.equals("wind_generator")) {
            return List.of(
                    card(1, null, List.of(), List.of(), "高空风能发电", "无需燃料，海拔越高发电越高")
            );
        }
        if (machineId.equals("coolant_processor")) {
            return List.of(
                    card(2, null, List.of(st(ModItems.FLUORITE_DUST, 1)),
                            List.of(st(ModItems.COOLANT_BUCKET, 1)), "水 -> 冷却液", "核裂变堆与化工塔核心冷却剂")
            );
        }
        if (machineId.equals("centrifuge")) {
            return List.of(
                    card(2, null, List.of(st(ModItems.URANIUM_DUST, 4)),
                            List.of(st(ModItems.ENRICHED_URANIUM, 1), st(ModItems.DEPLETED_URANIUM, 3)), "E2 核电离心", "分离浓缩铀与贫铀"),
                    card(2, null, List.of(st(AetherItems.UF6_GAS_CELL, 2)),
                            List.of(st(ModItems.ENRICHED_URANIUM, 1), st(AetherItems.EMPTY_GAS_CELL, 2)), "高效气相离心", "UF6 高产率浓缩")
            );
        }
        if (machineId.equals("fuel_assembler")) {
            return List.of(
                    card(2, null, List.of(st(ModItems.ENRICHED_URANIUM, 1), st(ModItems.EMPTY_FUEL_ROD, 1)),
                            List.of(st(ModItems.FUEL_ROD, 1)), "E2 核燃料装配", "组装裂变堆铀燃料棒")
            );
        }
        if (machineId.contains("fission_reactor") || machineId.contains("reactor_")) {
            return List.of(
                    card(2, null, List.of(st(ModItems.FUEL_ROD, 1)),
                            List.of(st(ModItems.SPENT_FUEL_ROD, 1)), "需通入冷却液", "E2 主力核电站(带6~10台机)"),
                    card(4, null, List.of(st(ModItems.FUEL_ROD, 1)),
                            List.of(st(ModItems.SPENT_FUEL_ROD, 1)), "液态以太冷却", "触发【以太超频 2×】发电翻倍")
            );
        }

        // ===== 4. 经典 7 大系工业机器（Mk.1~Mk.5） =====
        if (machineId.startsWith("alloy_smelter")) {
            return List.of(
                    card(1, null, List.of(st(Items.IRON_INGOT, 1), st(ModItems.COAL_DUST, 1)),
                            List.of(st(ModItems.STEEL_INGOT, 1)), "E1 基础冶金", "冶炼钢锭 -> 钢外壳"),
                    card(2, null, List.of(st(ModItems.COPPER_DUST, 1), st(ModItems.TIN_DUST, 1), st(Items.REDSTONE, 1)),
                            List.of(st(ModItems.THUNDERVEIN_ALLOY_INGOT, 1)), "E2 时代钥匙", "冶炼雷纹合金 -> 解锁核电"),
                    card(3, null, List.of(st(ModItems.TUNGSTEN_INGOT, 1), st(ModItems.STEEL_INGOT, 1), st(ModItems.ENRICHED_URANIUM, 1)),
                            List.of(st(ModItems.DUSKSHADE_ALLOY_INGOT, 1)), "E3 时代钥匙", "冶炼暮影合金 -> 解锁聚变"),
                    card(4, null, List.of(st(ModItems.DUSKSHADE_ALLOY_INGOT, 1), st(AetherItems.AETHER_INGOT, 1)),
                            List.of(st(ModItems.STARHEART_ALLOY_INGOT, 1)), "E4 恒星合金", "冶炼恒星合金 -> 高维产线"),
                    card(5, null, List.of(st(ModItems.STARHEART_ALLOY_INGOT, 1), st(ModItems.ANNIHILATION_INGOT, 1)),
                            List.of(st(ModItems.VOIDREACH_ALLOY_INGOT, 1)), "E5 虚界合金", "冶炼虚界与湮灭终局合金")
            );
        }
        if (machineId.startsWith("crusher")) {
            return List.of(
                    card(1, null, List.of(st(Items.RAW_IRON, 1)), List.of(st(ModItems.IRON_DUST, 2)), "矿石双倍增产", "粗矿/原矿粉碎得双倍粉"),
                    card(1, null, List.of(st(Items.COAL, 1)), List.of(st(ModItems.COAL_DUST, 1)), "化工原料", "煤炭/石英/萤石/铀矿制粉")
            );
        }
        if (machineId.startsWith("plate_press")) {
            return List.of(
                    card(1, null, List.of(st(ModItems.STEEL_INGOT, 1)), List.of(st(ModItems.STEEL_PLATE, 1)), "辊压成型", "各代金属锭压制工业板材"),
                    card(2, null, List.of(st(ModItems.THUNDERVEIN_ALLOY_INGOT, 1)), List.of(st(ModItems.THUNDERVEIN_ALLOY_PLATE, 1)), "外壳零件", "用于合成时代机壳与包壳")
            );
        }
        if (machineId.startsWith("gear_cutter")) {
            return List.of(
                    card(1, null, List.of(st(ModItems.STEEL_PLATE, 4)), List.of(st(ModItems.STEEL_GEAR, 1)), "精密切齿", "各代板材加工传动齿轮"),
                    card(2, null, List.of(st(ModItems.THUNDERVEIN_ALLOY_PLATE, 4)), List.of(st(ModItems.THUNDERVEIN_ALLOY_GEAR, 1)), "精密零件", "高阶机器与管道必备零件")
            );
        }
        if (machineId.startsWith("coil_former")) {
            return List.of(
                    card(1, null, List.of(st(Items.COPPER_INGOT, 4)), List.of(st(ModItems.COPPER_COIL, 1)), "绕线成型", "金属锭绕制电磁线圈"),
                    card(2, null, List.of(st(ModItems.THUNDERVEIN_ALLOY_INGOT, 4)), List.of(st(ModItems.THUNDERVEIN_ALLOY_COIL, 1)), "强磁绕组", "高阶发电机与电解槽核心")
            );
        }
        if (machineId.startsWith("wire_mill")) {
            return List.of(
                    card(1, null, List.of(st(Items.COPPER_INGOT, 2)), List.of(st(ModItems.COPPER_COIL, 1)), "拉丝成型", "拉制电磁线与线圈零件")
            );
        }
        if (machineId.startsWith("electric_furnace")) {
            return List.of(
                    card(1, null, List.of(st(ModItems.IRON_DUST, 1)), List.of(st(Items.IRON_INGOT, 1)), "高速电热烧结", "兼容原版全部熔炉配方"),
                    card(3, null, List.of(st(AetherItems.crude(ElementType.DENDRO), 1)), List.of(st(AetherItems.CARBON_ASH_SLAG, 1)), "警告:热敏碳化", "木/生/凋进电炉会烧成废灰!")
            );
        }

        return new ArrayList<>();
    }

    private MachineRecipeCatalog() {
    }
}
