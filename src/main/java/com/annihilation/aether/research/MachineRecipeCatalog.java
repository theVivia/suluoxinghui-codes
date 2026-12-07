package com.annihilation.aether.research;

import com.annihilation.aether.core.ElementType;
import com.annihilation.aether.registry.AetherItems;
import com.annihilation.registry.ModBlocks;
import com.annihilation.registry.ModItems;
import net.minecraft.item.Item;
import net.minecraft.item.ItemStack;
import net.minecraft.item.Items;
import net.minecraft.text.Text;
import net.minecraft.util.Formatting;
import org.jetbrains.annotations.Nullable;

import java.util.ArrayList;
import java.util.List;

/**
 * 全模组 58+ 台机器：
 * 1) 分槽量化蓝图工艺单目录（RecipeCard + SlotEntry，明确标明每个槽位 [I1]/[I2]/[CAT]/[O1]/[O2]、
 *    精确数量 ×N、是否消耗、输入/输出流体量、耗电/发电速率与耗时）；
 * 2) 空槽位悬停指引表（slotGuideFor）：鼠标悬停在任意机器空槽位时直接提示该槽位应放什么、放多少、消不消耗。
 */
public final class MachineRecipeCatalog {

    public record SlotEntry(String slotTag, ItemStack stack, boolean consumed) {
    }

    public record RecipeCard(
            String title,
            int requiredEra,
            @Nullable ElementType requiredElement,
            List<SlotEntry> inputs,
            List<SlotEntry> outputs,
            String fluidIn,
            String fluidOut,
            String powerAndTime,
            String note
    ) {
    }

    private static SlotEntry in(String tag, Item item, int count) {
        return new SlotEntry(tag, item == null ? ItemStack.EMPTY : new ItemStack(item, count), true);
    }

    private static SlotEntry keep(String tag, Item item, int count) {
        return new SlotEntry(tag, item == null ? ItemStack.EMPTY : new ItemStack(item, count), false);
    }

    private static SlotEntry out(String tag, Item item, int count) {
        return new SlotEntry(tag, item == null ? ItemStack.EMPTY : new ItemStack(item, count), true);
    }

    private static RecipeCard card(String title, int era, @Nullable ElementType el,
                                   List<SlotEntry> inputs, List<SlotEntry> outputs,
                                   String fluidIn, String fluidOut, String powerAndTime, String note) {
        return new RecipeCard(title, era, el, inputs, outputs, fluidIn, fluidOut, powerAndTime, note);
    }

    /* =========================================================================
     * 一、空槽位极简身份标签（只标明槽位角色，绝不重复罗列配方清单）
     * ========================================================================= */
    public static List<Text> slotGuideFor(String machineId, int slotIndex) {
        if (machineId == null || machineId.isEmpty()) {
            return List.of();
        }
        String label = resolveShortSlotRole(machineId, slotIndex);
        if (label == null) {
            return List.of();
        }
        return List.of(Text.literal(label).formatted(Formatting.AQUA));
    }

    private static String resolveShortSlotRole(String mid, int idx) {
        // 19 台 Aether 通用 6 槽布局（统一对应蓝图角标）
        if (isAether6SlotMachine(mid)) {
            return switch (idx) {
                case 0 -> "主输入槽 [I1]";
                case 1 -> "副输入槽 [I2]";
                case 2 -> mid.equals("data_research_terminal") ? "算力配件槽 [CAT]" : "催化/模具槽 [CAT]";
                case 3 -> "主输出槽 [O1]";
                case 4 -> "副输出槽 [O2]";
                case 5 -> "流体充排槽 [F]";
                default -> null;
            };
        }
        if (mid.startsWith("alloy_smelter")) {
            return switch (idx % 4) {
                case 0 -> "主输入槽 [I1]";
                case 1 -> "副输入槽 [I2]";
                case 2 -> "第三输入槽 [I3]";
                default -> "输出槽 [O1]";
            };
        }
        if (mid.startsWith("crusher") || mid.startsWith("plate_press")
                || mid.startsWith("gear_cutter") || mid.startsWith("coil_former")
                || mid.startsWith("electric_furnace")) {
            return (idx % 2 == 0) ? "输入槽 [I1]" : "输出槽 [O1]";
        }
        if (mid.equals("coolant_processor")) return "原料槽 [I1]";
        if (mid.equals("centrifuge")) return idx == 0 ? "输入槽 [I1]" : "输出槽 [O" + idx + "]";
        if (mid.equals("fuel_assembler")) {
            return switch (idx) {
                case 0 -> "空棒槽 [I1]";
                case 1 -> "核料槽 [I2]";
                default -> "输出槽 [O1]";
            };
        }
        if (mid.equals("thermal_generator") || mid.equals("steam_generator")) {
            return "燃料槽 [FUEL]";
        }
        return null;
    }

    private static boolean isAether6SlotMachine(String mid) {
        return switch (mid) {
            case "industrial_electrolyzer", "wet_acid_synthesizer", "chemical_leaching_reactor",
                 "data_research_terminal", "element_purifier", "mixer_settler_bank",
                 "cryogenic_distillation_column", "czochralski_puller", "supercritical_lyophilizer",
                 "hip_element_compressor", "aether_phase_reactor", "matter_compressor",
                 "antimatter_collector", "annihilation_chamber", "singularity_press",
                 "void_creation_furnace", "world_gene_bank", "tokamak_fusion_reactor",
                 "annihilation_power_core" -> true;
            default -> false;
        };
    }

    /** 全部机器 ID 与中文显示名列表（供随身 UEG 终端查询） */
    public record MachineSummary(String id, String nameZh, int era) {}

    public static List<MachineSummary> allMachines() {
        return List.of(
                new MachineSummary("data_research_terminal", "UEG 数据衍化算力终端", 0),
                new MachineSummary("thermal_generator", "火力发电机", 1),
                new MachineSummary("alloy_smelter_mk1", "合金冶炼炉 Mk.1~5", 1),
                new MachineSummary("crusher_mk1", "工业粉碎机 Mk.1~5", 1),
                new MachineSummary("plate_press_mk1", "金属压板机 Mk.1~5", 1),
                new MachineSummary("gear_cutter_mk1", "精密切齿机 Mk.1~5", 1),
                new MachineSummary("coil_former_mk1", "电磁绕线机 Mk.1~5", 1),
                new MachineSummary("electric_furnace_mk1", "工业电炉 Mk.1~5", 1),
                new MachineSummary("coolant_processor", "冷却液加工器", 2),
                new MachineSummary("centrifuge", "工业离心机", 2),
                new MachineSummary("fuel_assembler", "核燃料棒组装机", 2),
                new MachineSummary("fission_reactor_controller", "核裂变反应堆", 2),
                new MachineSummary("industrial_electrolyzer", "工业电解槽", 2),
                new MachineSummary("wet_acid_synthesizer", "湿法制酸釜", 2),
                new MachineSummary("chemical_leaching_reactor", "酸浸反应釜", 2),
                new MachineSummary("element_purifier", "EP 环境多相捕集塔", 3),
                new MachineSummary("mixer_settler_bank", "逆流萃取箱", 3),
                new MachineSummary("cryogenic_distillation_column", "深冷精馏塔", 3),
                new MachineSummary("matter_compressor", "重子物质压缩机", 3),
                new MachineSummary("tokamak_fusion_reactor", "托卡马克聚变堆", 3),
                new MachineSummary("czochralski_puller", "单晶拉制炉", 4),
                new MachineSummary("supercritical_lyophilizer", "超临界真空冻干机", 4),
                new MachineSummary("hip_element_compressor", "EC 热等静压烧结机", 4),
                new MachineSummary("aether_phase_reactor", "以太相位反应塔", 4),
                new MachineSummary("antimatter_collector", "高空反物质捕集器", 4),
                new MachineSummary("annihilation_chamber", "正反物质湮灭反应腔", 5),
                new MachineSummary("singularity_press", "视界奇点压制机", 5),
                new MachineSummary("annihilation_power_core", "正反物质湮灭发电核", 5),
                new MachineSummary("void_creation_furnace", "空元造物炉", 6),
                new MachineSummary("world_gene_bank", "世界基因库复苏终端", 6)
        );
    }

    /* =========================================================================
     * 二、分槽量化蓝图工艺单目录（右侧 [蓝图] 抽屉单页完整工程展示）
     * ========================================================================= */
    public static List<RecipeCard> recipesFor(String machineId) {
        if (machineId == null || machineId.isEmpty()) {
            return List.of();
        }

        if (machineId.equals("data_research_terminal")) {
            return List.of(
                    card("破译 E1 工业启蒙", 0, null,
                            List.of(in("I1", AetherItems.POD_BOOT_DISC, 1)),
                            List.of(out("O1", AetherItems.UEG_LORE_CHIP_1, 1)),
                            "", "", "⚡ 0 E/t · 6.0s（开局免电）", "解锁 E1 蓝图并导出 01 号黑匣子"),
                    card("破译 E2 电气与核裂变", 0, null,
                            List.of(in("I1", ModItems.STEEL_CASING, 1), keep("CAT", AetherItems.COMPUTE_MODULE_T1, 1)),
                            List.of(), "", "", "⚡ 200 E/t · 8.0s（Mk.I 1.5×）", "I1 也可用钢锭/雷纹壳；解锁 E2"),
                    card("破译 E3 聚变与元素化工", 0, null,
                            List.of(in("I1", ModItems.DUSKSHADE_ALLOY_CASING, 1), keep("CAT", AetherItems.COMPUTE_MODULE_T2, 1)),
                            List.of(), "", "", "⚡ 200 E/t · 4.8s（Mk.II 2.5×）", "I1 也可用浓缩铀/暮影锭；解锁 E3"),
                    card("破译 E4 恒星与以太虹吸", 0, null,
                            List.of(in("I1", AetherItems.STARHEART_ALLOY_CASING, 1), keep("CAT", AetherItems.COMPUTE_MODULE_T3, 1)),
                            List.of(), "", "", "⚡ 200 E/t · 3.0s（Mk.III 4×）", "I1 也可用恒星锭/以太锭；解锁 E4"),
                    card("破译 E5-E6 湮灭终局", 0, null,
                            List.of(in("I1", AetherItems.VOIDREACH_ALLOY_CASING, 1), keep("CAT", AetherItems.COMPUTE_MODULE_T4, 1)),
                            List.of(), "", "", "⚡ 200 E/t · 1.5s（Mk.IV 8×）", "解锁 E5-E6 全部终局蓝图"),
                    card("圣所统御芯片极速破译", 0, null,
                            List.of(keep("I1", AetherItems.masteryChip(ElementType.PYRO), 1)),
                            List.of(), "", "", "⚡ 200 E/t · 3.0s（芯片不消耗）", "任一圣所芯片解锁对应元素分支"),
                    card("相位残片随机解码", 0, null,
                            List.of(in("I1", AetherItems.PHASE_ENGINE_SCRAP, 1)),
                            List.of(out("O1", AetherItems.AETHER_DUST, 1)),
                            "", "", "⚡ 200 E/t · 12s（装配件加速）", "还原随机未解锁元素 + 产出以太粉")
            );
        }

        if (machineId.equals("industrial_electrolyzer")) {
            return List.of(
                    card("氯碱电解（盐酸+烧碱）", 2, null,
                            List.of(in("I1", AetherItems.BRINE_SALT, 1), in("I2", AetherItems.EMPTY_GAS_CELL, 2)),
                            List.of(out("O1", AetherItems.HCL_ACID_CELL, 1), out("O2", AetherItems.CAUSTIC_SODA, 1)),
                            "-500 mB 纯水", "", "⚡ 400 E/t · 4.0s (32k E)", "核心化工原料盐酸与烧碱来源"),
                    card("纯水电解（氢+氧）", 2, null,
                            List.of(in("I1", AetherItems.EMPTY_GAS_CELL, 2)),
                            List.of(out("O1", AetherItems.PRESSURIZED_H2_CELL, 1), out("O2", AetherItems.PRESSURIZED_O2_CELL, 1)),
                            "-500 mB 纯水", "", "⚡ 400 E/t · 4.0s (32k E)", "O2 供制酸釜，H2 供单晶炉与反物质"),
                    card("熔盐电解炼铝", 2, null,
                            List.of(in("I1", ModItems.ALUMINIUM_DUST, 2), in("I2", ModItems.FLUORITE_DUST, 1), in("CAT", ModItems.COAL_DUST, 1)),
                            List.of(out("O1", ModItems.ALUMINIUM_INGOT, 2)),
                            "", "", "⚡ 400 E/t · 4.0s (32k E)", "CAT 槽也接受煤炭/木炭")
            );
        }
        if (machineId.equals("wet_acid_synthesizer")) {
            return List.of(
                    card("接触法制浓硫酸", 2, null,
                            List.of(in("I1", AetherItems.SULFUR_DUST, 1), in("I2", AetherItems.PRESSURIZED_O2_CELL, 1)),
                            List.of(out("O1", AetherItems.SULFURIC_ACID_CELL, 1)),
                            "-500 mB 纯水", "+500 mB 浓硫酸", "⚡ 600 E/t · 4.0s (48k E)", "同步向右侧储罐产出液态浓硫酸"),
                    card("萤石酸解制氢氟酸(AHF)", 2, null,
                            List.of(in("I1", ModItems.FLUORITE_DUST, 2), in("I2", AetherItems.SULFURIC_ACID_CELL, 1)),
                            List.of(out("O1", AetherItems.AHF_ACID_CELL, 1), out("O2", AetherItems.GYPSUM_SLAG, 1)),
                            "", "+500 mB AHF", "⚡ 600 E/t · 4.0s (48k E)", "副产石膏渣可离心回收萤石"),
                    card("六氟化铀核料气化", 2, null,
                            List.of(in("I1", ModItems.URANIUM_DUST, 2), in("I2", AetherItems.AHF_ACID_CELL, 1), in("CAT", AetherItems.EMPTY_GAS_CELL, 1)),
                            List.of(out("O1", AetherItems.UF6_GAS_CELL, 2)),
                            "", "", "⚡ 600 E/t · 4.0s (48k E)", "UF6 进离心机高效产出浓缩铀"),
                    card("三氯氢硅合成", 2, null,
                            List.of(in("I1", ModItems.QUARTZ_DUST, 2), in("I2", AetherItems.HCL_ACID_CELL, 1)),
                            List.of(out("O1", AetherItems.TRICHLOROSILANE_CELL, 1)),
                            "", "", "⚡ 600 E/t · 4.0s (48k E)", "送入单晶拉制炉拉制单晶硅棒"),
                    card("4A 沸石分子筛水热合成", 2, null,
                            List.of(in("I1", ModItems.QUARTZ_DUST, 2), in("I2", ModItems.ALUMINIUM_DUST, 1), in("CAT", AetherItems.CAUSTIC_SODA, 1)),
                            List.of(out("O1", AetherItems.ZEOLITE_SIEVE_EMPTY, 4)),
                            "", "", "⚡ 600 E/t · 4.0s (48k E)", "EP 捕集塔必备分子筛耗材"),
                    card("P507 有机萃取剂合成", 2, null,
                            List.of(in("I1", ModItems.COAL_DUST, 1), in("I2", AetherItems.CAUSTIC_SODA, 1), in("CAT", AetherItems.SULFURIC_ACID_CELL, 1)),
                            List.of(out("O1", AetherItems.P507_EXTRACTANT_CELL, 1)),
                            "", "+500 mB P507", "⚡ 600 E/t · 4.0s (48k E)", "供逆流萃取箱 95% 闭路循环")
            );
        }
        if (machineId.equals("chemical_leaching_reactor")) {
            return List.of(
                    card("固相元素湿法酸浸", 3, ElementType.PYRO,
                            List.of(in("I1", AetherItems.crude(ElementType.PYRO), 2), in("I2", AetherItems.SULFURIC_ACID_CELL, 1)),
                            List.of(out("O1", AetherItems.leachLiquor(ElementType.PYRO), 2), out("O2", AetherItems.EMPTY_GAS_CELL, 1)),
                            "", "", "⚡ 800 E/t · 4.5s (72k E)", "适用于火/雷/地粗相，也可用 AHF 瓶"),
                    card("多相尾渣酸解回收", 2, null,
                            List.of(in("I1", AetherItems.POLYMORPHIC_TAILINGS, 4), in("I2", AetherItems.SULFURIC_ACID_CELL, 1)),
                            List.of(out("O1", AetherItems.SULFUR_DUST, 2), out("O2", ModItems.LITHIUM_DUST, 1)),
                            "", "", "⚡ 800 E/t · 4.5s (72k E)", "稳定回收工业硫粉与聚变锂粉"),
                    card("PUREX 核乏燃料棒酸解", 2, null,
                            List.of(in("I1", ModItems.SPENT_FUEL_ROD, 1), in("I2", AetherItems.SULFURIC_ACID_CELL, 1)),
                            List.of(out("O1", ModItems.DEPLETED_URANIUM, 2), out("O2", ModItems.EMPTY_FUEL_ROD, 1)),
                            "", "", "⚡ 800 E/t · 4.5s (72k E)", "回收空燃料棒 + 贫铀进萃取箱提凋相")
            );
        }
        if (machineId.equals("element_purifier")) {
            return List.of(
                    card("纯水捕集（1× 效率）", 3, null,
                            List.of(in("I1", AetherItems.ZEOLITE_SIEVE_EMPTY, 1), keep("I2", AetherItems.masteryChip(ElementType.HYDRO), 1)),
                            List.of(out("O1", AetherItems.crude(ElementType.HYDRO), 1), out("O2", AetherItems.POLYMORPHIC_TAILINGS, 1)),
                            "-250 mB 纯水", "", "⚡ 1.6k E/t · 5.0s (160k E)", "11 元素平等抽取；I2 放芯片可定向锁相"),
                    card("冷却液捕集（2× 效率）", 3, null,
                            List.of(in("I1", AetherItems.ZEOLITE_SIEVE_EMPTY, 1)),
                            List.of(out("O1", AetherItems.crude(ElementType.ANEMO), 2), out("O2", AetherItems.POLYMORPHIC_TAILINGS, 1)),
                            "-250 mB 冷却液", "", "⚡ 1.6k E/t · 5.0s (160k E)", "相同耗筛下双倍产出 1N 粗相"),
                    card("液态以太捕集（4× 效率）", 4, null,
                            List.of(in("I1", AetherItems.ZEOLITE_SIEVE_EMPTY, 1)),
                            List.of(out("O1", AetherItems.crude(ElementType.VOIDO), 4), out("O2", AetherItems.POLYMORPHIC_TAILINGS, 1)),
                            "-250 mB 液态以太", "", "⚡ 1.6k E/t · 5.0s (160k E)", "最高 4 倍效率，按当地群系光谱产出")
            );
        }
        if (machineId.equals("mixer_settler_bank")) {
            return List.of(
                    card("火/雷/地 3N 母液萃取", 3, ElementType.PYRO,
                            List.of(in("I1", AetherItems.leachLiquor(ElementType.PYRO), 2), keep("I2", AetherItems.P507_EXTRACTANT_CELL, 1)),
                            List.of(out("O1", AetherItems.refined(ElementType.PYRO), 2)),
                            "-50 mB P507(或瓶)", "", "⚡ 2.4k E/t · 4.5s (216k E)", "P507 闭路循环仅微量损耗"),
                    card("PUREX 贫铀再生 + 凋相提取", 3, ElementType.DEATHO,
                            List.of(in("I1", ModItems.DEPLETED_URANIUM, 2), keep("I2", AetherItems.P507_EXTRACTANT_CELL, 1)),
                            List.of(out("O1", ModItems.ENRICHED_URANIUM, 1), out("O2", AetherItems.refined(ElementType.DEATHO), 1)),
                            "-50 mB P507(或瓶)", "", "⚡ 2.4k E/t · 4.5s (216k E)", "核燃料闭环再生 + 稳定产凋相精粉")
            );
        }
        if (machineId.equals("cryogenic_distillation_column")) {
            return List.of(
                    card("水相深冷精馏（副产聚变氘）", 3, ElementType.HYDRO,
                            List.of(in("I1", AetherItems.crude(ElementType.HYDRO), 1), in("I2", AetherItems.EMPTY_GAS_CELL, 1)),
                            List.of(out("O1", AetherItems.refined(ElementType.HYDRO), 2), out("O2", AetherItems.DEUTERIUM_CELL, 1)),
                            "-200 mB 冷却液", "", "⚡ 2.8k E/t · 4.5s (252k E)", "I2 放空钢瓶即同步副产聚变氘瓶"),
                    card("冰/风相深冷精馏", 3, ElementType.CRYO,
                            List.of(in("I1", AetherItems.crude(ElementType.CRYO), 1)),
                            List.of(out("O1", AetherItems.refined(ElementType.CRYO), 2)),
                            "-200 mB 冷却液", "", "⚡ 2.8k E/t · 4.5s (252k E)", "适用于冰相与风相粗捕集相")
            );
        }
        if (machineId.equals("czochralski_puller")) {
            return List.of(
                    card("单晶硅棒 CVD 拉制", 4, null,
                            List.of(in("I1", AetherItems.TRICHLOROSILANE_CELL, 1), in("I2", AetherItems.PRESSURIZED_H2_CELL, 1)),
                            List.of(out("O1", AetherItems.RAW_SILICON_BOULE, 2), out("O2", AetherItems.EMPTY_GAS_CELL, 2)),
                            "", "", "⚡ 4.0k E/t · 6.0s (480k E)", "回收 2 个空耐压钢瓶"),
                    card("9N 光相单晶提拉", 4, ElementType.OPTICO,
                            List.of(in("I1", AetherItems.crude(ElementType.OPTICO), 2), in("I2", AetherItems.SILICON_WAFER, 1)),
                            List.of(out("O1", AetherItems.refined(ElementType.OPTICO), 2)),
                            "", "", "⚡ 4.0k E/t · 6.0s (480k E)", "提纯高纯光相精炼晶粉"),
                    card("高维相位晶圆蚀刻", 4, ElementType.OPTICO,
                            List.of(in("I1", AetherItems.SILICON_WAFER, 1), in("I2", AetherItems.refined(ElementType.OPTICO), 1), in("CAT", AetherItems.AQUA_REGIA_ETCHANT, 1)),
                            List.of(out("O1", AetherItems.ETCHED_PHASE_WAFER, 2)),
                            "", "", "⚡ 4.0k E/t · 6.0s (480k E)", "制作相位电路与算力核 Mk.III")
            );
        }
        if (machineId.equals("supercritical_lyophilizer")) {
            return List.of(
                    card("木/生/凋低温真空冻干", 4, ElementType.DENDRO,
                            List.of(in("I1", AetherItems.crude(ElementType.DENDRO), 1)),
                            List.of(out("O1", AetherItems.refined(ElementType.DENDRO), 2)),
                            "-200mB 冷却液 / -150mB 以太", "", "⚡ 4.2k E/t · 5.0s (420k E)", "平等支持木/生/凋三相，严禁进高温电炉")
            );
        }
        if (machineId.equals("hip_element_compressor")) {
            return List.of(
                    card("11 元素通用热等静压烧结", 3, ElementType.PYRO,
                            List.of(in("I1", AetherItems.refined(ElementType.PYRO), 4), in("I2", ModItems.ALUMINIUM_PLATE, 1), keep("CAT", AetherItems.masteryChip(ElementType.PYRO), 1)),
                            List.of(out("O1", AetherItems.compact(ElementType.PYRO), 1)),
                            "-250 mB 冷却液", "", "⚡ 6.0k E/t · 5.5s (660k E)", "I2 支持任意工业板；CAT 对应芯片不消耗")
            );
        }
        if (machineId.equals("aether_phase_reactor")) {
            return List.of(
                    card("以太相位虹吸增殖", 4, null,
                            List.of(in("I1", AetherItems.PHASE_ENGINE_SCRAP, 1)),
                            List.of(out("O1", AetherItems.AETHER_DUST, 2)),
                            "-250 mB 冷却液(防失超)", "+1000 mB 液态以太", "⚡ 12k E/t · 5.0s (1.2M E)", "断冷却强行虹吸会刷出噬元生物！"),
                    card("潘宁磁阱囚禁空相", 4, ElementType.VOIDO,
                            List.of(in("I1", AetherItems.crude(ElementType.VOIDO), 2), keep("I2", AetherItems.SUPERCONDUCTING_COIL, 1)),
                            List.of(out("O1", AetherItems.refined(ElementType.VOIDO), 2)),
                            "-200 mB 液态以太", "", "⚡ 12k E/t · 5.0s (1.2M E)", "I2 超导线圈不消耗"),
                    card("锂中子增殖制聚变氚", 3, null,
                            List.of(in("I1", ModItems.LITHIUM_DUST, 2), in("I2", AetherItems.EMPTY_GAS_CELL, 1)),
                            List.of(out("O1", AetherItems.TRITIUM_CELL, 1)),
                            "", "", "⚡ 12k E/t · 5.0s (1.2M E)", "与氘气瓶配对驱动托卡马克聚变堆"),
                    card("双元素高阶工业母材(6种)", 4, null,
                            List.of(in("I1", AetherItems.compact(ElementType.CRYO), 1), in("I2", AetherItems.compact(ElementType.ELECTRO), 1)),
                            List.of(out("O1", AetherItems.SUPERCONDUCTING_COIL, 4)),
                            "", "", "⚡ 12k E/t · 5.0s (1.2M E)", "冰雷/火水/地火/冰地/空光/生凋=6大母材")
            );
        }
        if (machineId.equals("matter_compressor")) {
            return List.of(
                    card("重子物质极压成型", 3, null,
                            List.of(in("I1", Items.COBBLESTONE, 64)),
                            List.of(out("O1", ModItems.MASS_CLUMP, 1)),
                            "", "", "⚡ 2.0k E/t · 4.0s (160k E)", "任意 64 个同种物品压缩为 1 质量团")
            );
        }
        if (machineId.equals("antimatter_collector")) {
            return List.of(
                    card("高空平流层反物质捕集", 4, null,
                            List.of(in("I1", AetherItems.PRESSURIZED_H2_CELL, 1), keep("I2", AetherItems.BARYON_CONFINEMENT_LINING, 1)),
                            List.of(out("O1", ModItems.ANTIMATTER_CLUMP, 1), out("O2", AetherItems.EMPTY_GAS_CELL, 1)),
                            "", "", "⚡ 4.0k E/t · 8.0s (需Y>=128)", "必须露天；I2 衬套/恒星线圈不消耗")
            );
        }
        if (machineId.equals("annihilation_chamber")) {
            return List.of(
                    card("正反物质对撞凝结", 5, null,
                            List.of(in("I1", ModItems.MASS_CLUMP, 1), in("I2", ModItems.ANTIMATTER_CLUMP, 1)),
                            List.of(out("O1", ModItems.ANNIHILATION_NUGGET, 12)),
                            "-250 mB 冷却液", "", "⚡ 8.0k E/t · 6.0s (960k E)", "4座磁约束环0%爆炸；稳定器增产至12粒")
            );
        }
        if (machineId.equals("singularity_press")) {
            return List.of(
                    card("视界湮灭奇点坍缩", 5, null,
                            List.of(in("I1", ModItems.ANNIHILATION_INGOT, 8), in("I2", AetherItems.DUALITY_CATALYST, 1)),
                            List.of(out("O1", ModItems.ANNIHILATION_SINGULARITY, 1)),
                            "", "", "⚡ 20k E/t · 8.0s (稳定器提速)", "I2 也可用末地水晶；铸造终局奇点")
            );
        }
        if (machineId.equals("tokamak_fusion_reactor")) {
            return List.of(
                    card("D-T 氘氚聚变发电", 3, null,
                            List.of(in("I1", AetherItems.DEUTERIUM_CELL, 1), in("I2", AetherItems.TRITIUM_CELL, 1)),
                            List.of(out("O1", AetherItems.EMPTY_GAS_CELL, 2)),
                            "", "", "⚡ 发电 +500k E/t · 20s (200M E)", "E3-E4 主力聚变电源，自动回收空钢瓶"),
                    card("以太超频 D-T 聚变（2×）", 4, null,
                            List.of(in("I1", AetherItems.DEUTERIUM_CELL, 1), in("I2", AetherItems.TRITIUM_CELL, 1)),
                            List.of(out("O1", AetherItems.EMPTY_GAS_CELL, 2)),
                            "-250 mB 液态以太", "", "⚡ 发电 +1.0M E/t · 20s (400M E)", "通入液态以太功率直接翻倍")
            );
        }
        if (machineId.equals("annihilation_power_core")) {
            return List.of(
                    card("档位1 · 正反物质对撞发电", 5, null,
                            List.of(in("I1", ModItems.MASS_CLUMP, 1), in("I2", ModItems.ANTIMATTER_CLUMP, 1)),
                            List.of(), "", "", "⚡ 发电 +10M E/t · 20s (4G E)", "常规高能发电档位"),
                    card("档位2 · 湮灭×以太共鸣发电", 5, null,
                            List.of(in("I1", ModItems.ANNIHILATION_INGOT, 1), in("I2", AetherItems.AETHER_INGOT, 1)),
                            List.of(), "", "", "⚡ 发电 +50M E/t · 20s (20G E)", "高密度星际电网供能"),
                    card("档位3 · 湮灭奇点满载核", 5, null,
                            List.of(in("I1", ModItems.ANNIHILATION_SINGULARITY, 1)),
                            List.of(), "", "", "⚡ 发电 +250M E/t · 20s (100G E)", "配 T5 虚界能量管满载驱动空元造物炉！")
            );
        }
        if (machineId.equals("void_creation_furnace")) {
            return List.of(
                    card("空元无损万物复制", 6, null,
                            List.of(in("I1", ModItems.ANNIHILATION_SINGULARITY, 1)),
                            List.of(out("O1", ModItems.ANNIHILATION_SINGULARITY, 64)),
                            "", "", "⚡ 耗电 100M E/t · 2.0s (4G E)", "堆叠物 1→64；神装保留原件复刻+1")
            );
        }
        if (machineId.equals("world_gene_bank")) {
            return List.of(
                    card("96m 生态治愈复苏穹顶", 6, null,
                            List.of(), List.of(out("O1", Items.GRASS_BLOCK, 1)),
                            "", "", "⚡ 耗电 50k E/t · 持续脉冲", "净化辐射中毒 + 自动恢复周围草地")
            );
        }
        if (machineId.equals("thermal_generator") || machineId.equals("steam_generator")) {
            return List.of(
                    card("煤炭火力启动发电", 1, null,
                            List.of(in("FUEL", Items.COAL, 1)), List.of(),
                            "", "", "⚡ 发电 +1,200 E/t · 80s (1.92M E)", "支持原版全部可燃燃料，向六面供能")
            );
        }
        if (machineId.equals("coolant_processor")) {
            return List.of(
                    card("氟化冷却液合成", 2, null,
                            List.of(in("I1", ModItems.FLUORITE_DUST, 1)),
                            List.of(out("O1", ModItems.COOLANT_BUCKET, 1)),
                            "-1000 mB 纯水(顶)", "+1000 mB 冷却液", "⚡ 2,000 E/t · 10s (400k E)", "核裂变与深冷化工必需冷媒")
            );
        }
        if (machineId.equals("centrifuge")) {
            return List.of(
                    card("铀粉离心浓缩", 2, null,
                            List.of(in("I1", ModItems.URANIUM_DUST, 2)),
                            List.of(out("O1", ModItems.ENRICHED_URANIUM, 1), out("O2", ModItems.DEPLETED_URANIUM, 1)),
                            "", "", "⚡ 1k E/t · 10s", "100% 稳定分出 1 浓缩铀 + 1 贫铀"),
                    card("UF6 气相高效浓缩", 2, null,
                            List.of(in("I1", AetherItems.UF6_GAS_CELL, 1)),
                            List.of(out("O1", ModItems.ENRICHED_URANIUM, 3), out("O2", AetherItems.EMPTY_GAS_CELL, 1)),
                            "", "", "⚡ 1k E/t · 10s", "3× 浓缩铀产率并回收空钢瓶"),
                    card("沙子离心提工业卤盐", 2, null,
                            List.of(in("I1", Items.SAND, 4)),
                            List.of(out("O1", AetherItems.BRINE_SALT, 2)),
                            "", "", "⚡ 1k E/t · 10s", "氯碱电解制盐酸与烧碱原料"),
                    card("煤粉离心提工业硫粉", 2, null,
                            List.of(in("I1", ModItems.COAL_DUST, 2)),
                            List.of(out("O1", AetherItems.SULFUR_DUST, 1)),
                            "", "", "⚡ 1k E/t · 10s", "湿法制酸釜合成浓硫酸原料"),
                    card("石膏废渣回收萤石粉", 2, null,
                            List.of(in("I1", AetherItems.GYPSUM_SLAG, 2)),
                            List.of(out("O1", ModItems.FLUORITE_DUST, 1)),
                            "", "", "⚡ 1k E/t · 10s", "回收萤石循环制氢氟酸与冷却液"),
                    card("多相尾渣提取钨粉", 3, null,
                            List.of(in("I1", AetherItems.POLYMORPHIC_TAILINGS, 4)),
                            List.of(out("O1", ModItems.TUNGSTEN_DUST, 1)),
                            "", "", "⚡ 1k E/t · 10s", "EP 塔尾渣高价值重金属回收")
            );
        }
        if (machineId.equals("fuel_assembler")) {
            return List.of(
                    card("核燃料棒装配", 2, null,
                            List.of(in("I1", ModItems.EMPTY_FUEL_ROD, 1), in("I2", ModItems.ENRICHED_URANIUM, 1)),
                            List.of(out("O1", ModItems.FUEL_ROD, 1)),
                            "", "", "⚡ E2 装配 · 5.0s", "装入裂变反应堆燃料口发电")
            );
        }
        if (machineId.contains("fission_reactor") || machineId.contains("reactor_")) {
            return List.of(
                    card("E2 核裂变主力电站", 2, null,
                            List.of(in("燃料口", ModItems.FUEL_ROD, 1)),
                            List.of(out("废料口", ModItems.SPENT_FUEL_ROD, 1)),
                            "需通冷却液", "", "⚡ E2 大功率主力发电", "1 座轻松带 6~10 台 E2 机器"),
                    card("液态以太 2× 超频裂变", 4, null,
                            List.of(in("燃料口", ModItems.FUEL_ROD, 1)),
                            List.of(out("废料口", ModItems.SPENT_FUEL_ROD, 1)),
                            "通入液态以太", "", "⚡ 2× 超级散热 + 2× 发电倍率", "旧时代核电跃升星际级电源")
            );
        }
        if (machineId.startsWith("alloy_smelter")) {
            return List.of(
                    card("Mk.1 雷纹合金冶炼", 2, null,
                            List.of(in("I1", Items.COPPER_INGOT, 3), in("I2", ModItems.TIN_INGOT, 3), in("I3", Items.REDSTONE_BLOCK, 1)),
                            List.of(out("O1", ModItems.THUNDERVEIN_ALLOY_INGOT, 1)), "", "", "⚡ Mk.1+ 合金炉", "注：钢锭由铁锭直接熔炼获得"),
                    card("Mk.2 暮影合金(常规)", 3, null,
                            List.of(in("I1", ModItems.THUNDERVEIN_ALLOY_INGOT, 1), in("I2", ModItems.LEAD_INGOT, 3), in("I3", ModItems.NICKEL_INGOT, 3), in("I4", Items.GLOWSTONE_DUST, 3)),
                            List.of(out("O1", ModItems.DUSKSHADE_ALLOY_INGOT, 1)), "", "", "⚡ Mk.2+ 合金炉", "另有萤石酸法配方：2铅+2镍+2萤石→2锭"),
                    card("Mk.3 恒星合金(元素2×)", 4, null,
                            List.of(in("I1", ModItems.DUSKSHADE_ALLOY_INGOT, 1), in("I2", ModItems.ALUMINIUM_INGOT, 3), in("I3", ModItems.SILVER_INGOT, 3), in("I4", AetherItems.compact(ElementType.PYRO), 1), in("I5", AetherItems.compact(ElementType.CRYO), 1)),
                            List.of(out("O1", ModItems.STARHEART_ALLOY_INGOT, 2)), "", "", "⚡ Mk.3+ 合金炉", "也可 3金锭+1下界之星 替代火/冰结晶"),
                    card("Mk.4 以太锭冶炼", 4, null,
                            List.of(in("I1", AetherItems.AETHER_DUST, 2), in("I2", ModItems.STARHEART_ALLOY_INGOT, 1), in("I3", ModItems.FLUORITE_DUST, 2), in("I4", AetherItems.ETCHED_PHASE_WAFER, 1)),
                            List.of(out("O1", AetherItems.AETHER_INGOT, 2)), "", "", "⚡ Mk.4+ 合金炉", "高维以太装备与终局合金原料"),
                    card("Mk.4 虚界合金冶炼", 5, null,
                            List.of(in("I1", ModItems.STARHEART_ALLOY_INGOT, 1), in("I2", ModItems.TUNGSTEN_INGOT, 3), in("I3", ModItems.CHROMIUM_INGOT, 3), in("I4", ModItems.LITHIUM_INGOT, 3), in("I5", ModItems.COBALT_INGOT, 3), in("I6", ModItems.ANTIMATTER_CLUMP, 1)),
                            List.of(out("O1", ModItems.VOIDREACH_ALLOY_INGOT, 1)), "", "", "⚡ Mk.4+ 合金炉", "需 Mk.4 六槽合金炉"),
                    card("Mk.5 湮灭合金冶炼", 5, null,
                            List.of(in("I1", ModItems.ANNIHILATION_SINGULARITY, 1), in("I2", ModItems.VOIDREACH_ALLOY_INGOT, 1), in("I3", ModItems.TUNGSTEN_INGOT, 3), in("I4", AetherItems.AETHER_INGOT, 1), in("I5", AetherItems.compact(ElementType.VOIDO), 1), in("I6", AetherItems.WARP_PRISM, 1), in("I7", AetherItems.SUPERCONDUCTING_COIL, 1)),
                            List.of(out("O1", ModItems.ANNIHILATION_ALLOY, 2)), "", "", "⚡ Mk.5 七槽合金炉", "终局最高阶合金材料")
            );
        }
        if (machineId.startsWith("crusher")) {
            return List.of(
                    card("原矿/深板岩矿双倍制粉", 1, null,
                            List.of(in("I1", Items.IRON_ORE, 1)),
                            List.of(out("O1", ModItems.IRON_DUST, 2)), "", "", "⚡ 粉碎机 · 双倍", "全模组原矿与深板岩矿双倍得粉"),
                    card("煤炭与石英制粉", 1, null,
                            List.of(in("I1", Items.COAL, 1)),
                            List.of(out("O1", ModItems.COAL_DUST, 1)), "", "", "⚡ 粉碎机", "下界石英同样可粉碎为石英粉")
            );
        }
        if (machineId.startsWith("plate_press")) {
            return List.of(
                    card("金属块压制工业板", 1, null,
                            List.of(in("I1", ModBlocks.STEEL_BLOCK.asItem(), 1)),
                            List.of(out("O1", ModItems.STEEL_PLATE, 1)), "", "", "⚡ 压板机", "1 金属块 → 1 金属板（各代合金通用）")
            );
        }
        if (machineId.startsWith("gear_cutter")) {
            return List.of(
                    card("金属锭精密切齿", 1, null,
                            List.of(in("I1", ModItems.STEEL_INGOT, 1)),
                            List.of(out("O1", ModItems.STEEL_GEAR, 1)), "", "", "⚡ 切齿机", "1 金属锭 → 1 金属齿轮（各代合金通用）")
            );
        }
        if (machineId.startsWith("coil_former")) {
            return List.of(
                    card("金属粒绕制电磁线圈", 1, null,
                            List.of(in("I1", ModItems.COPPER_NUGGET, 1)),
                            List.of(out("O1", ModItems.COPPER_COIL, 1)), "", "", "⚡ 绕线机", "1 金属粒 → 1 电磁线圈（各代合金通用）")
            );
        }
        if (machineId.startsWith("electric_furnace")) {
            return List.of(
                    card("铁锭高速炼钢", 1, null,
                            List.of(in("I1", Items.IRON_INGOT, 1)),
                            List.of(out("O1", ModItems.STEEL_INGOT, 1)), "", "", "⚡ 电炉 / 熔炉", "兼容全部原版熔炉与金属粉烧锭"),
                    card("⚠ 热敏元素碳化警告", 3, null,
                            List.of(in("I1", AetherItems.crude(ElementType.DENDRO), 1)),
                            List.of(out("O1", AetherItems.CARBON_ASH_SLAG, 1)), "", "", "⚠ 严禁进电炉", "木/生/凋必须走超临界真空冻干机！")
            );
        }
        return List.of();
    }

    private MachineRecipeCatalog() {
    }
}
