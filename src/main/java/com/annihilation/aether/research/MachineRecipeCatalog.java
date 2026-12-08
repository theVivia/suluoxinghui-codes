package com.annihilation.aether.research;

import com.annihilation.aether.core.ElementType;
import com.annihilation.aether.registry.AetherBlocks;
import com.annihilation.aether.registry.AetherItems;
import com.annihilation.registry.ModBlocks;
import com.annihilation.registry.ModItems;
import net.minecraft.item.Item;
import net.minecraft.item.ItemStack;
import net.minecraft.item.Items;
import net.minecraft.text.Text;
import net.minecraft.util.Formatting;
import net.minecraft.util.Util;
import org.jetbrains.annotations.Nullable;

import java.util.ArrayList;
import java.util.List;

/**
 * 全模组机器工艺单与蓝图目录（v5.8.2）：
 * 1) 支持多变体同步轮播序列帧（SlotEntry.variants，按每 1.1s 同步切换输入与输出，媲美原版配方书 / JEI）；
 * 2) 100% 展开 6 大双元素高阶母材与全部 11 本征元素精炼/热等静压/芯片破译工艺，杜绝省写导致「来源 (0)」；
 * 3) 全篇严格统一官方中文术语（物质团 / 恒星合金 / 板材压制机 / 齿轮加工机 / 线圈成型器 / 电炉 / 粉碎机 / Mk.I~V）。
 */
public final class MachineRecipeCatalog {

    private static final long CYCLE_MS = 1100L;

    public record SlotEntry(String slotTag, List<ItemStack> variants, boolean consumed) {
        public SlotEntry(String slotTag, ItemStack stack, boolean consumed) {
            this(slotTag, stack == null || stack.isEmpty() ? List.of(ItemStack.EMPTY) : List.of(stack), consumed);
        }

        public ItemStack stack() {
            return displayStack(Util.getMeasuringTimeMs());
        }

        public ItemStack displayStack(long nowMs) {
            if (variants == null || variants.isEmpty()) {
                return ItemStack.EMPTY;
            }
            if (variants.size() == 1) {
                return variants.get(0);
            }
            int idx = (int) Math.floorMod(nowMs / CYCLE_MS, variants.size());
            return variants.get(idx);
        }

        public boolean matches(Item item) {
            if (item == null || variants == null) {
                return false;
            }
            for (ItemStack st : variants) {
                if (!st.isEmpty() && st.isOf(item)) {
                    return true;
                }
            }
            return false;
        }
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

    private static List<ItemStack> stacksOf(int count, Item... items) {
        List<ItemStack> list = new ArrayList<>();
        for (Item it : items) {
            if (it != null && it != Items.AIR) {
                list.add(new ItemStack(it, count));
            }
        }
        return list.isEmpty() ? List.of(ItemStack.EMPTY) : List.copyOf(list);
    }

    private static SlotEntry in(String tag, Item item, int count) {
        return new SlotEntry(tag, stacksOf(count, item), true);
    }

    private static SlotEntry inAny(String tag, int count, Item... items) {
        return new SlotEntry(tag, stacksOf(count, items), true);
    }

    private static SlotEntry keep(String tag, Item item, int count) {
        return new SlotEntry(tag, stacksOf(count, item), false);
    }

    private static SlotEntry keepAny(String tag, int count, Item... items) {
        return new SlotEntry(tag, stacksOf(count, items), false);
    }

    private static SlotEntry out(String tag, Item item, int count) {
        return new SlotEntry(tag, stacksOf(count, item), true);
    }

    private static SlotEntry outAny(String tag, int count, Item... items) {
        return new SlotEntry(tag, stacksOf(count, items), true);
    }

    private static RecipeCard card(String title, int era, @Nullable ElementType el,
                                   List<SlotEntry> inputs, List<SlotEntry> outputs,
                                   String fluidIn, String fluidOut, String powerAndTime, String note) {
        return new RecipeCard(title, era, el, inputs, outputs, fluidIn, fluidOut, powerAndTime, note);
    }

    /* =========================================================================
     * 一、空槽位极简身份标签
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
                 "void_creation_furnace", "world_gene_bank", "world_environment_bank", "tokamak_fusion_reactor",
                 "annihilation_power_core" -> true;
            default -> false;
        };
    }

    /** 全部机器 ID 与统一中文显示名列表（供随身 UEG 终端查询） */
    public record MachineSummary(String id, String nameZh, int era) {}

    public static List<MachineSummary> allMachines() {
        return List.of(
                new MachineSummary("data_research_terminal", "UEG 数据衍化算力终端", 0),
                new MachineSummary("thermal_generator", "火力产能机 Mk.I", 1),
                new MachineSummary("ueg_charging_dock", "UEG 通用能量充能底座", 1),
                new MachineSummary("alloy_smelter_mk1", "合金冶炼炉 Mk.I~V", 1),
                new MachineSummary("crusher_mk1", "粉碎机 Mk.I~V", 1),
                new MachineSummary("plate_press_mk1", "板材压制机 Mk.I~V", 1),
                new MachineSummary("gear_cutter_mk1", "齿轮加工机 Mk.I~V", 1),
                new MachineSummary("coil_former_mk1", "线圈成型器 Mk.I~V", 1),
                new MachineSummary("electric_furnace_mk1", "电炉 Mk.I~V", 1),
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
                new MachineSummary("annihilation_power_core", "正反物质湮灭产能核", 5),
                new MachineSummary("void_creation_furnace", "空元造物炉", 6),
                new MachineSummary("world_environment_bank", "世界环境库还原终端", 6),
                new MachineSummary("world_gene_bank", "世界基因库复苏终端", 6)
        );
    }

    private static String biomeHint(ElementType el) {
        return switch (el) {
            case PYRO -> "沙漠 / 恶地 / 下界高丰度";
            case CRYO -> "雪原 / 冰刺 / 雪山高丰度";
            case HYDRO -> "海洋 / 河流 / 沼泽高丰度";
            case ELECTRO -> "山地 / 雷暴 / 高空高丰度";
            case ANEMO -> "风袭丘陵 / 山顶高丰度";
            case GEO -> "洞穴 / 山地 / 核废土高丰度";
            case DENDRO -> "丛林 / 森林 / 繁茂洞穴高丰度";
            case OPTICO -> "白昼高空 / 以太彼岸高丰度";
            case BIRTHO -> "繁茂洞穴 / 繁花森林 / 草原高丰度";
            case DEATHO -> "深暗之域 / 核废土旧世高丰度";
            case VOIDO -> "末地 / 以太彼岸高丰度";
        };
    }

    /* =========================================================================
     * 二、全量分槽量化蓝图工艺单目录（支持多变体同步序列帧轮播）
     * ========================================================================= */
    public static List<RecipeCard> recipesFor(String machineId) {
        if (machineId == null || machineId.isEmpty()) {
            return List.of();
        }

        if (machineId.equals("ueg_charging_dock")) {
            return List.of(
                    card("站立无线快充 / 右键挂机充能", 1, null,
                            List.of(inAny("装备", 1,
                                    AetherItems.ENERGY_RECOVERY_INTERFACE,
                                    AetherItems.ENERGY_RECOVERY_PROTOCOL,
                                    AetherItems.ENERGY_RECOVERY_TRANSMISSION,
                                    AetherItems.ANNIHILATION_SWORD,
                                    AetherItems.ELEMENT_BLADES.get(ElementType.PYRO),
                                    AetherItems.ELEMENT_RAILBOWS.get(ElementType.ELECTRO),
                                    AetherItems.ELEMENT_ARTIFACTS.get(ElementType.VOIDO))),
                            List.of(outAny("满能", 1,
                                    AetherItems.ENERGY_RECOVERY_INTERFACE,
                                    AetherItems.ENERGY_RECOVERY_PROTOCOL,
                                    AetherItems.ENERGY_RECOVERY_TRANSMISSION,
                                    AetherItems.ANNIHILATION_SWORD,
                                    AetherItems.ELEMENT_BLADES.get(ElementType.PYRO),
                                    AetherItems.ELEMENT_RAILBOWS.get(ElementType.ELECTRO),
                                    AetherItems.ELEMENT_ARTIFACTS.get(ElementType.VOIDO))),
                            "", "", "⚡ 缓存 100M E · 最高 1M E/t", "六面自动引能；站上去充全背包，或右键放装备挂机充")
            );
        }

        if (machineId.equals("data_research_terminal")) {
            List<RecipeCard> list = new ArrayList<>();
            list.add(card("破译 E1 工业启蒙", 0, null,
                    List.of(in("I1", AetherItems.POD_BOOT_DISC, 1)),
                    List.of(out("O1", AetherItems.UEG_LORE_CHIP_1, 1)),
                    "", "", "⚡ 0 E/t · 6.0s（开局免电）", "解锁 E1 蓝图并导出 #01 黑匣子"));
            list.add(card("破译 E2 电气与核裂变", 0, null,
                    List.of(inAny("I1", 1, ModItems.STEEL_CASING, ModItems.STEEL_INGOT, ModItems.THUNDERVEIN_ALLOY_CASING, ModItems.THUNDERVEIN_ALLOY_INGOT),
                            keep("CAT", AetherItems.COMPUTE_MODULE_T1, 1)),
                    List.of(), "", "", "⚡ 200 E/t · 8.0s（Mk.I 1.5×）", "轮播样本任选其一放入 I1 解锁 E2"));
            list.add(card("破译 E3 聚变与元素化工", 0, null,
                    List.of(inAny("I1", 1, ModItems.DUSKSHADE_ALLOY_CASING, ModItems.DUSKSHADE_ALLOY_INGOT, ModItems.ENRICHED_URANIUM),
                            keep("CAT", AetherItems.COMPUTE_MODULE_T2, 1)),
                    List.of(), "", "", "⚡ 200 E/t · 4.8s（Mk.II 2.5×）", "轮播样本任选其一放入 I1 解锁 E3"));
            list.add(card("破译 E4 恒星与以太虹吸", 0, null,
                    List.of(inAny("I1", 1, ModItems.STARHEART_ALLOY_CASING, ModItems.STARHEART_ALLOY_INGOT, AetherItems.AETHER_INGOT),
                            keep("CAT", AetherItems.COMPUTE_MODULE_T3, 1)),
                    List.of(), "", "", "⚡ 200 E/t · 3.0s（Mk.III 4×）", "轮播样本任选其一放入 I1 解锁 E4"));
            list.add(card("破译 E5-E6 湮灭终局", 0, null,
                    List.of(inAny("I1", 1, ModItems.VOIDREACH_ALLOY_CASING, ModItems.VOIDREACH_ALLOY_INGOT, ModItems.ANNIHILATION_ALLOY_CASING, ModItems.ANNIHILATION_INGOT),
                            keep("CAT", AetherItems.COMPUTE_MODULE_T4, 1)),
                    List.of(), "", "", "⚡ 200 E/t · 1.5s（Mk.IV 8×）", "解锁 E5-E6 全部终局蓝图"));
            for (ElementType el : ElementType.VALUES) {
                list.add(card("圣所芯片破译 · " + el.nameZh() + "相", 0, null,
                        List.of(keep("I1", AetherItems.masteryChip(el), 1)),
                        List.of(), "", "", "⚡ 200 E/t · 3.0s（芯片不消耗）", "无损破译【" + el.nameZh() + "】元素分支蓝图"));
            }
            list.add(card("相位残片随机解码", 0, null,
                    List.of(in("I1", AetherItems.PHASE_ENGINE_SCRAP, 1)),
                    List.of(out("O1", AetherItems.AETHER_DUST, 1)),
                    "", "", "⚡ 200 E/t · 12s（装配件加速）", "随机解码未解锁元素并产出以太粉"));
            return list;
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
                            "-500 mB 纯水", "", "⚡ 400 E/t · 4.0s (32k E)", "氧气供制酸釜，氢气供单晶炉与反物质捕集器"),
                    card("熔盐电解炼铝", 2, null,
                            List.of(in("I1", ModItems.ALUMINIUM_DUST, 2), in("I2", ModItems.FLUORITE_DUST, 1),
                                    inAny("CAT", 1, ModItems.COAL_DUST, Items.COAL, Items.CHARCOAL)),
                            List.of(out("O1", ModItems.ALUMINIUM_INGOT, 2)),
                            "", "", "⚡ 400 E/t · 4.0s (32k E)", "CAT 槽支持煤粉 / 煤炭 / 木炭")
            );
        }

        if (machineId.equals("wet_acid_synthesizer")) {
            return List.of(
                    card("接触法制浓硫酸", 2, null,
                            List.of(in("I1", AetherItems.SULFUR_DUST, 1), in("I2", AetherItems.PRESSURIZED_O2_CELL, 1)),
                            List.of(out("O1", AetherItems.SULFURIC_ACID_CELL, 1)),
                            "-500 mB 纯水", "+500 mB 浓硫酸", "⚡ 600 E/t · 4.0s (48k E)", "同步向输出储罐产出液态浓硫酸"),
                    card("萤石酸解制氢氟酸(AHF)", 2, null,
                            List.of(in("I1", ModItems.FLUORITE_DUST, 2), in("I2", AetherItems.SULFURIC_ACID_CELL, 1)),
                            List.of(out("O1", AetherItems.AHF_ACID_CELL, 1), out("O2", AetherItems.GYPSUM_SLAG, 1)),
                            "", "+500 mB AHF", "⚡ 600 E/t · 4.0s (48k E)", "副产石膏渣可离心回收萤石粉"),
                    card("六氟化铀核料气化", 2, null,
                            List.of(in("I1", ModItems.URANIUM_DUST, 2), in("I2", AetherItems.AHF_ACID_CELL, 1), in("CAT", AetherItems.EMPTY_GAS_CELL, 1)),
                            List.of(out("O1", AetherItems.UF6_GAS_CELL, 2)),
                            "", "", "⚡ 600 E/t · 4.0s (48k E)", "UF6 进工业离心机 3× 高效产出浓缩铀"),
                    card("三氯氢硅合成", 2, null,
                            List.of(in("I1", ModItems.QUARTZ_DUST, 2), in("I2", AetherItems.HCL_ACID_CELL, 1)),
                            List.of(out("O1", AetherItems.TRICHLOROSILANE_CELL, 1)),
                            "", "", "⚡ 600 E/t · 4.0s (48k E)", "送入单晶拉制炉拉制单晶硅棒"),
                    card("4A 沸石分子筛水热合成", 2, null,
                            List.of(in("I1", ModItems.QUARTZ_DUST, 2), in("I2", ModItems.ALUMINIUM_DUST, 1), in("CAT", AetherItems.CAUSTIC_SODA, 1)),
                            List.of(out("O1", AetherItems.ZEOLITE_SIEVE_EMPTY, 4)),
                            "", "", "⚡ 600 E/t · 4.0s (48k E)", "EP 环境多相捕集塔必备分子筛耗材"),
                    card("P507 有机萃取剂合成", 2, null,
                            List.of(in("I1", ModItems.COAL_DUST, 1), in("I2", AetherItems.CAUSTIC_SODA, 1), in("CAT", AetherItems.SULFURIC_ACID_CELL, 1)),
                            List.of(out("O1", AetherItems.P507_EXTRACTANT_CELL, 1)),
                            "", "+500 mB P507", "⚡ 600 E/t · 4.0s (48k E)", "供逆流萃取箱闭路循环提纯")
            );
        }

        if (machineId.equals("chemical_leaching_reactor")) {
            List<RecipeCard> list = new ArrayList<>();
            for (ElementType el : new ElementType[]{ElementType.PYRO, ElementType.ELECTRO, ElementType.GEO}) {
                list.add(card("湿法酸浸 · " + el.nameZh() + "相 (3N 母液)", 3, el,
                        List.of(in("I1", AetherItems.crude(el), 2),
                                inAny("I2", 1, AetherItems.SULFURIC_ACID_CELL, AetherItems.AHF_ACID_CELL)),
                        List.of(out("O1", AetherItems.leachLiquor(el), 2), out("O2", AetherItems.EMPTY_GAS_CELL, 1)),
                        "", "", "⚡ 800 E/t · 4.5s (72k E)", "I2 支持浓硫酸或氢氟酸钢瓶，回收空钢瓶"));
            }
            list.add(card("多相尾渣酸解回收", 2, null,
                    List.of(in("I1", AetherItems.POLYMORPHIC_TAILINGS, 4),
                            inAny("I2", 1, AetherItems.SULFURIC_ACID_CELL, AetherItems.AHF_ACID_CELL)),
                    List.of(out("O1", AetherItems.SULFUR_DUST, 2), out("O2", ModItems.LITHIUM_DUST, 1)),
                    "", "", "⚡ 800 E/t · 4.5s (72k E)", "稳定回收工业硫粉与聚变锂粉"));
            list.add(card("PUREX 核乏燃料棒酸解", 2, null,
                    List.of(in("I1", ModItems.SPENT_FUEL_ROD, 1),
                            inAny("I2", 1, AetherItems.SULFURIC_ACID_CELL, AetherItems.AHF_ACID_CELL)),
                    List.of(out("O1", ModItems.DEPLETED_URANIUM, 2), out("O2", ModItems.EMPTY_FUEL_ROD, 1)),
                    "", "", "⚡ 800 E/t · 4.5s (72k E)", "回收空燃料棒 + 贫铀进逆流萃取箱提凋相"));
            return list;
        }

        if (machineId.equals("element_purifier")) {
            List<RecipeCard> list = new ArrayList<>();
            for (ElementType el : ElementType.VALUES) {
                list.add(card("EP 捕集 · " + el.nameZh() + "相 (1N 粗相)", 3, null,
                        List.of(in("I1", AetherItems.ZEOLITE_SIEVE_EMPTY, 1), keep("I2", AetherItems.masteryChip(el), 1)),
                        List.of(out("O1", AetherItems.crude(el), 2), out("O2", AetherItems.POLYMORPHIC_TAILINGS, 1)),
                        "-250 mB 水(1×)/冷却液(2×)/以太(4×)", "", "⚡ 1.6k E/t · 5.0s (160k E)",
                        biomeHint(el) + "；I2 放芯片可定向锁相"));
            }
            return list;
        }

        if (machineId.equals("mixer_settler_bank")) {
            List<RecipeCard> list = new ArrayList<>();
            for (ElementType el : new ElementType[]{ElementType.PYRO, ElementType.ELECTRO, ElementType.GEO}) {
                list.add(card("逆流萃取 · " + el.nameZh() + "相精炼晶粉", 3, el,
                        List.of(in("I1", AetherItems.leachLiquor(el), 2), keep("I2", AetherItems.P507_EXTRACTANT_CELL, 1)),
                        List.of(out("O1", AetherItems.refined(el), 2)),
                        "-50 mB P507(或钢瓶)", "", "⚡ 2.4k E/t · 4.5s (216k E)", "P507 闭路循环仅微量损耗"));
            }
            list.add(card("PUREX 贫铀再生 + 凋相精粉", 3, ElementType.DEATHO,
                    List.of(in("I1", ModItems.DEPLETED_URANIUM, 2), keep("I2", AetherItems.P507_EXTRACTANT_CELL, 1)),
                    List.of(out("O1", ModItems.ENRICHED_URANIUM, 1), out("O2", AetherItems.refined(ElementType.DEATHO), 1)),
                    "-50 mB P507(或钢瓶)", "", "⚡ 2.4k E/t · 4.5s (216k E)", "核燃料闭环再生 + 稳定产凋相精炼晶粉"));
            return list;
        }

        if (machineId.equals("cryogenic_distillation_column")) {
            return List.of(
                    card("深冷精馏 · 水相（副产聚变氘）", 3, ElementType.HYDRO,
                            List.of(in("I1", AetherItems.crude(ElementType.HYDRO), 1), in("I2", AetherItems.EMPTY_GAS_CELL, 1)),
                            List.of(out("O1", AetherItems.refined(ElementType.HYDRO), 2), out("O2", AetherItems.DEUTERIUM_CELL, 1)),
                            "-200 mB 冷却液", "", "⚡ 2.8k E/t · 4.5s (252k E)", "I2 放空钢瓶即同步副产聚变氘气瓶"),
                    card("深冷精馏 · 冰相精炼晶粉", 3, ElementType.CRYO,
                            List.of(in("I1", AetherItems.crude(ElementType.CRYO), 1)),
                            List.of(out("O1", AetherItems.refined(ElementType.CRYO), 2)),
                            "-200 mB 冷却液", "", "⚡ 2.8k E/t · 4.5s (252k E)", "低温提纯冰相 1N 粗相"),
                    card("深冷精馏 · 风相精炼晶粉", 4, ElementType.ANEMO,
                            List.of(in("I1", AetherItems.crude(ElementType.ANEMO), 1)),
                            List.of(out("O1", AetherItems.refined(ElementType.ANEMO), 2)),
                            "-200 mB 冷却液", "", "⚡ 2.8k E/t · 4.5s (252k E)", "低温提纯风相 1N 粗相")
            );
        }

        if (machineId.equals("czochralski_puller")) {
            return List.of(
                    card("单晶硅棒 CVD 拉制", 4, null,
                            List.of(in("I1", AetherItems.TRICHLOROSILANE_CELL, 1), in("I2", AetherItems.PRESSURIZED_H2_CELL, 1)),
                            List.of(out("O1", AetherItems.RAW_SILICON_BOULE, 2), out("O2", AetherItems.EMPTY_GAS_CELL, 2)),
                            "", "", "⚡ 4.0k E/t · 6.0s (480k E)", "送齿轮加工机 Mk.IV/V 切片得硅晶圆"),
                    card("单晶提拉 · 光相精炼晶粉", 4, ElementType.OPTICO,
                            List.of(in("I1", AetherItems.crude(ElementType.OPTICO), 2), in("I2", AetherItems.SILICON_WAFER, 1)),
                            List.of(out("O1", AetherItems.refined(ElementType.OPTICO), 2)),
                            "", "", "⚡ 4.0k E/t · 6.0s (480k E)", "9N 级光相单晶提纯"),
                    card("高维相位晶圆蚀刻", 4, ElementType.OPTICO,
                            List.of(in("I1", AetherItems.SILICON_WAFER, 1), in("I2", AetherItems.refined(ElementType.OPTICO), 1), in("CAT", AetherItems.AQUA_REGIA_ETCHANT, 1)),
                            List.of(out("O1", AetherItems.ETCHED_PHASE_WAFER, 2)),
                            "", "", "⚡ 4.0k E/t · 6.0s (480k E)", "制作相位电路与算力核 Mk.III")
            );
        }

        if (machineId.equals("supercritical_lyophilizer")) {
            List<RecipeCard> list = new ArrayList<>();
            for (ElementType el : new ElementType[]{ElementType.DENDRO, ElementType.BIRTHO, ElementType.DEATHO}) {
                list.add(card("真空冻干 · " + el.nameZh() + "相精炼晶粉", 4, el,
                        List.of(in("I1", AetherItems.crude(el), 1)),
                        List.of(out("O1", AetherItems.refined(el), 2)),
                        "-200mB 冷却液 / -150mB 以太", "", "⚡ 4.2k E/t · 5.0s (420k E)",
                        "热敏相专用低温工艺，严禁投入电炉！"));
            }
            return list;
        }

        if (machineId.equals("hip_element_compressor")) {
            List<RecipeCard> list = new ArrayList<>();
            Item[] validPlates = {
                    ModItems.STEEL_PLATE, ModItems.ALUMINIUM_PLATE, ModItems.TUNGSTEN_PLATE,
                    ModItems.THUNDERVEIN_ALLOY_PLATE, ModItems.DUSKSHADE_ALLOY_PLATE,
                    ModItems.STARHEART_ALLOY_PLATE, ModItems.VOIDREACH_ALLOY_PLATE,
                    ModItems.ANNIHILATION_ALLOY_PLATE, AetherItems.AETHER_PLATE
            };
            for (ElementType el : ElementType.VALUES) {
                list.add(card("热等静压烧结 · " + el.nameZh() + "相本征压块", 3, el,
                        List.of(in("I1", AetherItems.refined(el), 4),
                                inAny("I2", 1, validPlates),
                                keep("CAT", AetherItems.masteryChip(el), 1)),
                        List.of(out("O1", AetherItems.compact(el), 1)),
                        "-250 mB 冷却液", "", "⚡ 6.0k E/t · 5.5s (660k E)",
                        "I2 轮播 9 种工业板任选；CAT 芯片不消耗"));
            }
            return list;
        }

        if (machineId.equals("aether_phase_reactor")) {
            return List.of(
                    card("以太相位虹吸增殖", 4, null,
                            List.of(in("I1", AetherItems.PHASE_ENGINE_SCRAP, 1)),
                            List.of(out("O1", AetherItems.AETHER_DUST, 2)),
                            "-250 mB 冷却液(防失超)", "+1000 mB 液态以太", "⚡ 12k E/t · 5.0s (1.2M E)", "断冷却强行虹吸会刷出噬元生物！"),
                    card("潘宁磁阱 · 空相精炼晶粉", 4, ElementType.VOIDO,
                            List.of(in("I1", AetherItems.crude(ElementType.VOIDO), 2), keep("I2", AetherItems.SUPERCONDUCTING_COIL, 1)),
                            List.of(out("O1", AetherItems.refined(ElementType.VOIDO), 2)),
                            "-200 mB 液态以太", "", "⚡ 12k E/t · 5.0s (1.2M E)", "I2 超导线圈不消耗"),
                    card("锂中子增殖制聚变氚", 3, null,
                            List.of(in("I1", ModItems.LITHIUM_DUST, 2), in("I2", AetherItems.EMPTY_GAS_CELL, 1)),
                            List.of(out("O1", AetherItems.TRITIUM_CELL, 1)),
                            "", "", "⚡ 12k E/t · 5.0s (1.2M E)", "与氘气瓶配对驱动托卡马克聚变堆"),
                    // 完整展开全部 6 大双元素工业高阶母材！
                    card("双元素母材 · 超导磁约束线圈 (冰+雷)", 4, null,
                            List.of(in("I1", AetherItems.compact(ElementType.CRYO), 1), in("I2", AetherItems.compact(ElementType.ELECTRO), 1)),
                            List.of(out("O1", AetherItems.SUPERCONDUCTING_COIL, 4)),
                            "", "", "⚡ 12k E/t · 5.0s (1.2M E)", "潘宁磁阱模具、磁约束环与湮灭合金核心件"),
                    card("双元素母材 · 王水晶圆蚀刻液 (火+水)", 4, null,
                            List.of(in("I1", AetherItems.compact(ElementType.PYRO), 1), in("I2", AetherItems.compact(ElementType.HYDRO), 1)),
                            List.of(out("O1", AetherItems.AQUA_REGIA_ETCHANT, 4)),
                            "", "", "⚡ 12k E/t · 5.0s (1.2M E)", "单晶拉制炉蚀刻高维相位晶圆必备触媒"),
                    card("双元素母材 · 恒星级第一壁装甲 (地+火)", 4, null,
                            List.of(in("I1", AetherItems.compact(ElementType.GEO), 1), in("I2", AetherItems.compact(ElementType.PYRO), 1)),
                            List.of(out("O1", AetherItems.STELLAR_FIRST_WALL, 4)),
                            "", "", "⚡ 12k E/t · 5.0s (1.2M E)", "托卡马克聚变堆与高温反应舱装甲母材"),
                    card("双元素母材 · 重子低温约束衬套 (冰+地)", 4, null,
                            List.of(in("I1", AetherItems.compact(ElementType.CRYO), 1), in("I2", AetherItems.compact(ElementType.GEO), 1)),
                            List.of(out("O1", AetherItems.BARYON_CONFINEMENT_LINING, 4)),
                            "", "", "⚡ 12k E/t · 5.0s (1.2M E)", "高空反物质捕集器 I2 槽永久约束衬套"),
                    card("双元素母材 · 跨维折跃棱镜 (空+光)", 5, null,
                            List.of(in("I1", AetherItems.compact(ElementType.VOIDO), 1), in("I2", AetherItems.compact(ElementType.OPTICO), 1)),
                            List.of(out("O1", AetherItems.WARP_PRISM, 2)),
                            "", "", "⚡ 12k E/t · 5.0s (1.2M E)", "跨维传输、以太彼岸相位门与湮灭合金原料"),
                    card("双元素母材 · 生灭双极奇点媒质 (生+凋)", 5, null,
                            List.of(in("I1", AetherItems.compact(ElementType.BIRTHO), 1), in("I2", AetherItems.compact(ElementType.DEATHO), 1)),
                            List.of(out("O1", AetherItems.DUALITY_CATALYST, 2)),
                            "", "", "⚡ 12k E/t · 5.0s (1.2M E)", "视界奇点压制机 I2 槽奇点坍缩核心媒质")
            );
        }

        if (machineId.equals("matter_compressor")) {
            return List.of(
                    card("重子物质极压成型", 3, null,
                            List.of(inAny("I1", 64, Items.COBBLESTONE, Items.COBBLED_DEEPSLATE, Items.DIRT, Items.SAND, Items.NETHERRACK, Items.END_STONE)),
                            List.of(out("O1", ModItems.MASS_CLUMP, 1)),
                            "", "", "⚡ 2.0k E/t · 4.0s (160k E)", "任意 64 个同种方块/物品压成 1 个物质团")
            );
        }

        if (machineId.equals("antimatter_collector")) {
            return List.of(
                    card("高空平流层反物质捕集", 4, null,
                            List.of(in("I1", AetherItems.PRESSURIZED_H2_CELL, 1),
                                    keepAny("I2", 1, AetherItems.BARYON_CONFINEMENT_LINING, ModItems.STARHEART_ALLOY_COIL)),
                            List.of(out("O1", ModItems.ANTIMATTER_CLUMP, 1), out("O2", AetherItems.EMPTY_GAS_CELL, 1)),
                            "", "", "⚡ 4.0k E/t · 8.0s (需Y>=128)", "必须露天；I2 约束衬套或恒星线圈不消耗")
            );
        }

        if (machineId.equals("annihilation_chamber")) {
            return List.of(
                    card("正反物质对撞凝结", 5, null,
                            List.of(in("I1", ModItems.MASS_CLUMP, 1), in("I2", ModItems.ANTIMATTER_CLUMP, 1)),
                            List.of(out("O1", ModItems.ANNIHILATION_NUGGET, 12)),
                            "-250 mB 冷却液", "", "⚡ 8.0k E/t · 6.0s (960k E)", "4 座磁约束环 0% 爆炸；稳定器增产至 12 粒")
            );
        }

        if (machineId.equals("singularity_press")) {
            return List.of(
                    card("视界湮灭奇点坍缩", 5, null,
                            List.of(in("I1", ModItems.ANNIHILATION_INGOT, 8),
                                    inAny("I2", 1, AetherItems.DUALITY_CATALYST, Items.END_CRYSTAL)),
                            List.of(out("O1", ModItems.ANNIHILATION_SINGULARITY, 1)),
                            "", "", "⚡ 20k E/t · 8.0s (稳定器提速)", "I2 支持生灭双极奇点媒质或末地水晶")
            );
        }

        if (machineId.equals("tokamak_fusion_reactor")) {
            return List.of(
                    card("D-T 氘氚聚变产能", 3, null,
                            List.of(in("I1", AetherItems.DEUTERIUM_CELL, 1), in("I2", AetherItems.TRITIUM_CELL, 1)),
                            List.of(out("O1", AetherItems.EMPTY_GAS_CELL, 2)),
                            "", "", "⚡ 产能 +500k E/t · 20s (200M E)", "E3-E4 主力聚变电源，自动回收空钢瓶"),
                    card("以太超频 D-T 聚变（2×）", 4, null,
                            List.of(in("I1", AetherItems.DEUTERIUM_CELL, 1), in("I2", AetherItems.TRITIUM_CELL, 1)),
                            List.of(out("O1", AetherItems.EMPTY_GAS_CELL, 2)),
                            "-250 mB 液态以太", "", "⚡ 产能 +1.0M E/t · 20s (400M E)", "通入液态以太功率直接翻倍")
            );
        }

        if (machineId.equals("annihilation_power_core")) {
            return List.of(
                    card("档位 1 · 正反物质对撞产能", 5, null,
                            List.of(in("I1", ModItems.MASS_CLUMP, 1), in("I2", ModItems.ANTIMATTER_CLUMP, 1)),
                            List.of(), "", "", "⚡ 产能 +10M E/t · 20s (4G E)", "常规高能产能档位"),
                    card("档位 2 · 湮灭×以太共鸣产能", 5, null,
                            List.of(in("I1", ModItems.ANNIHILATION_INGOT, 1), in("I2", AetherItems.AETHER_INGOT, 1)),
                            List.of(), "", "", "⚡ 产能 +50M E/t · 20s (20G E)", "高密度星际能网供能"),
                    card("档位 3 · 湮灭奇点满载核", 5, null,
                            List.of(in("I1", ModItems.ANNIHILATION_SINGULARITY, 1)),
                            List.of(), "", "", "⚡ 产能 +250M E/t · 20s (100G E)", "配 T5 虚界能量管满载驱动空元造物炉！")
            );
        }

        if (machineId.equals("void_creation_furnace")) {
            return List.of(
                    card("空元无损万物复制", 6, null,
                            List.of(inAny("I1", 1, ModItems.ANNIHILATION_SINGULARITY, ModItems.ANNIHILATION_ALLOY, AetherItems.AETHER_INGOT, AetherItems.ANNIHILATION_SWORD)),
                            List.of(outAny("O1", 64, ModItems.ANNIHILATION_SINGULARITY, ModItems.ANNIHILATION_ALLOY, AetherItems.AETHER_INGOT, AetherItems.ANNIHILATION_SWORD)),
                            "", "", "⚡ 耗能 100M E/t · 2.0s (4G E)", "堆叠物 1→64；神装保留原件复刻 +1")
            );
        }

        if (machineId.equals("world_environment_bank")) {
            return List.of(
                    card("重启第一环 · 地质水文复原", 6, null,
                            List.of(in("I1", ModItems.MASS_CLUMP, 1)),
                            List.of(out("O1", Items.DIRT, 1), out("O2", Items.WATER_BUCKET, 1)),
                            "纯水 (可选催化)", "", "⚡ 60k E/t · 半径 6→96m 复原",
                            "修复破碎主世界裂谷、荒土与水体，与基因库双环共振")
            );
        }

        if (machineId.equals("world_gene_bank")) {
            return List.of(
                    card("重启第二环 · 双环生态复苏", 6, null,
                            List.of(), List.of(out("O1", Items.GRASS_BLOCK, 1), out("O2", Items.OAK_SAPLING, 1)),
                            "", "", "⚡ 50k E/t · 共振扩展至 96m",
                            "沃土覆绿、林木与生灵回归，复原正常主世界生态")
            );
        }

        if (machineId.equals("thermal_generator") || machineId.equals("steam_generator")) {
            return List.of(
                    card("燃料火力产能", 1, null,
                            List.of(inAny("FUEL", 1, Items.COAL, Items.CHARCOAL, Items.COAL_BLOCK, Items.BLAZE_ROD, Items.LAVA_BUCKET)),
                            List.of(), "", "", "⚡ 产能 +1,200 E/t · 80s (1.92M E)", "兼容原版全部可燃燃料，六面自动输出能源")
            );
        }

        if (machineId.equals("coolant_processor")) {
            return List.of(
                    card("氟化冷却液合成", 2, null,
                            List.of(in("I1", ModItems.FLUORITE_DUST, 1)),
                            List.of(out("O1", ModItems.COOLANT_BUCKET, 1)),
                            "-1000 mB 纯水(顶)", "+1000 mB 冷却液", "⚡ 2,000 E/t · 10s (400k E)", "核裂变反应堆与深冷精馏塔必需冷媒")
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
                            "", "", "⚡ 1k E/t · 10s", "回收萤石粉循环制氢氟酸与冷却液"),
                    card("多相尾渣提取钨粉", 3, null,
                            List.of(in("I1", AetherItems.POLYMORPHIC_TAILINGS, 4)),
                            List.of(out("O1", ModItems.TUNGSTEN_DUST, 1)),
                            "", "", "⚡ 1k E/t · 10s", "EP 环境多相捕集塔尾渣高价值重金属回收")
            );
        }

        if (machineId.equals("fuel_assembler")) {
            return List.of(
                    card("核燃料棒装配", 2, null,
                            List.of(in("I1", ModItems.EMPTY_FUEL_ROD, 1), in("I2", ModItems.ENRICHED_URANIUM, 1)),
                            List.of(out("O1", ModItems.FUEL_ROD, 1)),
                            "", "", "⚡ E2 装配 · 5.0s", "装入核裂变反应堆燃料口产能")
            );
        }

        if (machineId.contains("fission_reactor") || machineId.contains("reactor_")) {
            return List.of(
                    card("E2 核裂变主力电站（单棒 / 六联棒）", 2, null,
                            List.of(inAny("燃料口", 1, ModItems.FUEL_ROD, ModItems.SIX_FUEL_ROD)),
                            List.of(out("废料口", ModItems.SPENT_FUEL_ROD, 1)),
                            "需通冷却液", "", "⚡ E2 大功率主力产能", "支持单燃料棒与六联燃料棒（6×输出）"),
                    card("液态以太 2× 超频裂变", 4, null,
                            List.of(inAny("燃料口", 1, ModItems.FUEL_ROD, ModItems.SIX_FUEL_ROD)),
                            List.of(out("废料口", ModItems.SPENT_FUEL_ROD, 1)),
                            "通入液态以太", "", "⚡ 2× 超级散热 + 2× 产能倍率", "核裂变反应堆跃升星际级电源")
            );
        }

        if (machineId.startsWith("alloy_smelter")) {
            return List.of(
                    card("Mk.I 雷纹合金冶炼", 2, null,
                            List.of(in("I1", Items.COPPER_INGOT, 3), in("I2", ModItems.TIN_INGOT, 3), in("I3", Items.REDSTONE_BLOCK, 1)),
                            List.of(out("O1", ModItems.THUNDERVEIN_ALLOY_INGOT, 1)), "", "", "⚡ 合金冶炼炉 Mk.I+", "注：钢锭由铁锭在熔炉/电炉直接烧炼"),
                    card("Mk.II 暮影合金冶炼", 3, null,
                            List.of(in("I1", ModItems.THUNDERVEIN_ALLOY_INGOT, 1), in("I2", ModItems.LEAD_INGOT, 3), in("I3", ModItems.NICKEL_INGOT, 3), in("I4", Items.GLOWSTONE_DUST, 3)),
                            List.of(out("O1", ModItems.DUSKSHADE_ALLOY_INGOT, 1)), "", "", "⚡ 合金冶炼炉 Mk.II+", "另有萤石酸法配方：2 铅 + 2 镍 + 2 萤石粉 → 2 锭"),
                    card("Mk.III 恒星合金冶炼 (元素 2×)", 4, null,
                            List.of(in("I1", ModItems.DUSKSHADE_ALLOY_INGOT, 1), in("I2", ModItems.ALUMINIUM_INGOT, 3), in("I3", ModItems.SILVER_INGOT, 3), in("I4", AetherItems.compact(ElementType.PYRO), 1), in("I5", AetherItems.compact(ElementType.CRYO), 1)),
                            List.of(out("O1", ModItems.STARHEART_ALLOY_INGOT, 2)), "", "", "⚡ 合金冶炼炉 Mk.III+", "常规路线可用 3 金锭 + 1 下界之星替代火/冰压块"),
                    card("Mk.IV 以太锭冶炼", 4, null,
                            List.of(in("I1", AetherItems.AETHER_DUST, 2), in("I2", ModItems.STARHEART_ALLOY_INGOT, 1), in("I3", ModItems.FLUORITE_DUST, 2), in("I4", AetherItems.ETCHED_PHASE_WAFER, 1)),
                            List.of(out("O1", AetherItems.AETHER_INGOT, 2)), "", "", "⚡ 合金冶炼炉 Mk.IV+", "高维以太装备与终局湮灭合金原料"),
                    card("Mk.IV 虚界合金冶炼", 5, null,
                            List.of(in("I1", ModItems.STARHEART_ALLOY_INGOT, 1), in("I2", ModItems.TUNGSTEN_INGOT, 3), in("I3", ModItems.CHROMIUM_INGOT, 3), in("I4", ModItems.LITHIUM_INGOT, 3), in("I5", ModItems.COBALT_INGOT, 3), in("I6", ModItems.ANTIMATTER_CLUMP, 1)),
                            List.of(out("O1", ModItems.VOIDREACH_ALLOY_INGOT, 1)), "", "", "⚡ 合金冶炼炉 Mk.IV+", "加入光相压块走元素路线可双倍产出"),
                    card("Mk.V 湮灭合金冶炼", 5, null,
                            List.of(in("I1", ModItems.ANNIHILATION_SINGULARITY, 1), in("I2", ModItems.VOIDREACH_ALLOY_INGOT, 1), in("I3", ModItems.TUNGSTEN_INGOT, 3), in("I4", AetherItems.AETHER_INGOT, 1), in("I5", AetherItems.compact(ElementType.VOIDO), 1), in("I6", AetherItems.WARP_PRISM, 1), in("I7", AetherItems.SUPERCONDUCTING_COIL, 1)),
                            List.of(out("O1", ModItems.ANNIHILATION_ALLOY, 2)), "", "", "⚡ 合金冶炼炉 Mk.V", "终局最高阶合金材料")
            );
        }

        if (machineId.startsWith("crusher")) {
            Item[] oresIn = {
                    Items.IRON_ORE, Items.COPPER_ORE, Items.GOLD_ORE,
                    ModBlocks.TIN_ORE.asItem(), ModBlocks.SILVER_ORE.asItem(), ModBlocks.ALUMINIUM_ORE.asItem(),
                    ModBlocks.LEAD_ORE.asItem(), ModBlocks.NICKEL_ORE.asItem(), ModBlocks.COBALT_ORE.asItem(),
                    ModBlocks.CHROMIUM_ORE.asItem(), ModBlocks.TUNGSTEN_ORE.asItem(), ModBlocks.URANIUM_ORE.asItem(),
                    ModBlocks.FLUORITE_ORE.asItem(), ModBlocks.LITHIUM_ORE.asItem(),
                    ModBlocks.DEEPSLATE_TIN_ORE.asItem(), ModBlocks.DEEPSLATE_URANIUM_ORE.asItem()
            };
            Item[] dustsOut = {
                    ModItems.IRON_DUST, ModItems.COPPER_DUST, ModItems.GOLD_DUST,
                    ModItems.TIN_DUST, ModItems.SILVER_DUST, ModItems.ALUMINIUM_DUST,
                    ModItems.LEAD_DUST, ModItems.NICKEL_DUST, ModItems.COBALT_DUST,
                    ModItems.CHROMIUM_DUST, ModItems.TUNGSTEN_DUST, ModItems.URANIUM_DUST,
                    ModItems.FLUORITE_DUST, ModItems.LITHIUM_DUST,
                    ModItems.TIN_DUST, ModItems.URANIUM_DUST
            };
            Item[] ingotsIn = {
                    Items.IRON_INGOT, Items.COPPER_INGOT, Items.GOLD_INGOT, ModItems.STEEL_INGOT,
                    ModItems.TIN_INGOT, ModItems.SILVER_INGOT, ModItems.ALUMINIUM_INGOT, ModItems.LEAD_INGOT,
                    ModItems.NICKEL_INGOT, ModItems.COBALT_INGOT, ModItems.CHROMIUM_INGOT, ModItems.TUNGSTEN_INGOT,
                    AetherItems.AETHER_INGOT
            };
            Item[] ingotsOut = {
                    ModItems.IRON_DUST, ModItems.COPPER_DUST, ModItems.GOLD_DUST, ModItems.STEEL_DUST,
                    ModItems.TIN_DUST, ModItems.SILVER_DUST, ModItems.ALUMINIUM_DUST, ModItems.LEAD_DUST,
                    ModItems.NICKEL_DUST, ModItems.COBALT_DUST, ModItems.CHROMIUM_DUST, ModItems.TUNGSTEN_DUST,
                    AetherItems.AETHER_DUST
            };
            int mkTier = 1;
            if (machineId.endsWith("mk2")) mkTier = 2;
            else if (machineId.endsWith("mk3")) mkTier = 3;
            else if (machineId.endsWith("mk4")) mkTier = 4;
            else if (machineId.endsWith("mk5")) mkTier = 5;
            String mkLabel = switch (mkTier) {
                case 2 -> "Mk.II";
                case 3 -> "Mk.III";
                case 4 -> "Mk.IV";
                case 5 -> "Mk.V";
                default -> "Mk.I";
            };
            return List.of(
                    card("全矿石按阶倍产制粉（" + mkLabel + " · 1 矿 → " + mkTier + " 粉）", mkTier, null,
                            List.of(inAny("I1", 1, oresIn)),
                            List.of(outAny("O1", mkTier, dustsOut)), "", "",
                            "⚡ 粉碎机 " + mkLabel + " · 1 矿 → " + mkTier + " 粉",
                            "浅层/深层矿石均按 Mk.X 阶位产出 X 倍矿粉（Mk.I~V 为 1×~5×）"),
                    card("金属锭等量粉碎（1 锭 → 1 粉）", 1, null,
                            List.of(inAny("I1", 1, ingotsIn)),
                            List.of(outAny("O1", 1, ingotsOut)), "", "", "⚡ 粉碎机 · 1× 粉", "全部金属/以太锭均可等量粉碎为对应金属粉"),
                    card("煤炭 / 石英 / 下界岩制粉", 1, null,
                            List.of(inAny("I1", 1, Items.COAL, Items.QUARTZ, Items.NETHERRACK)),
                            List.of(outAny("O1", 1, ModItems.COAL_DUST, ModItems.QUARTZ_DUST, AetherItems.SULFUR_DUST)),
                            "", "", "⚡ 粉碎机", "下界岩在 Mk.III/V 粉碎可得工业硫粉 ×2")
            );
        }

        if (machineId.startsWith("plate_press")) {
            Item[] blocksIn = {
                    ModBlocks.STEEL_BLOCK.asItem(), Items.IRON_BLOCK, Items.COPPER_BLOCK, Items.GOLD_BLOCK,
                    ModBlocks.TIN_BLOCK.asItem(), ModBlocks.SILVER_BLOCK.asItem(), ModBlocks.ALUMINIUM_BLOCK.asItem(),
                    ModBlocks.LEAD_BLOCK.asItem(), ModBlocks.NICKEL_BLOCK.asItem(), ModBlocks.COBALT_BLOCK.asItem(),
                    ModBlocks.CHROMIUM_BLOCK.asItem(), ModBlocks.TUNGSTEN_BLOCK.asItem(),
                    ModBlocks.THUNDERVEIN_ALLOY_BLOCK.asItem(), ModBlocks.DUSKSHADE_ALLOY_BLOCK.asItem(),
                    ModBlocks.STARHEART_ALLOY_BLOCK.asItem(), ModBlocks.VOIDREACH_ALLOY_BLOCK.asItem(),
                    ModBlocks.ANNIHILATION_ALLOY_BLOCK.asItem(), AetherBlocks.AETHER_CRYSTAL_BLOCK.asItem()
            };
            Item[] platesOut = {
                    ModItems.STEEL_PLATE, ModItems.IRON_PLATE, ModItems.COPPER_PLATE, ModItems.GOLD_PLATE,
                    ModItems.TIN_PLATE, ModItems.SILVER_PLATE, ModItems.ALUMINIUM_PLATE,
                    ModItems.LEAD_PLATE, ModItems.NICKEL_PLATE, ModItems.COBALT_PLATE,
                    ModItems.CHROMIUM_PLATE, ModItems.TUNGSTEN_PLATE,
                    ModItems.THUNDERVEIN_ALLOY_PLATE, ModItems.DUSKSHADE_ALLOY_PLATE,
                    ModItems.STARHEART_ALLOY_PLATE, ModItems.VOIDREACH_ALLOY_PLATE,
                    ModItems.ANNIHILATION_ALLOY_PLATE, AetherItems.AETHER_PLATE
            };
            return List.of(
                    card("全系金属块压制工业板（统一 1 块 → 1 板）", 1, null,
                            List.of(inAny("I1", 1, blocksIn)),
                            List.of(outAny("O1", 1, platesOut)), "", "", "⚡ 板材压制机 Mk.I~V", "轮播展示全部 18 种金属/合金块与对应板材")
            );
        }

        if (machineId.startsWith("gear_cutter")) {
            Item[] ingotsIn = {
                    ModItems.STEEL_INGOT, Items.IRON_INGOT, Items.COPPER_INGOT, Items.GOLD_INGOT,
                    ModItems.TIN_INGOT, ModItems.SILVER_INGOT, ModItems.ALUMINIUM_INGOT,
                    ModItems.LEAD_INGOT, ModItems.NICKEL_INGOT, ModItems.COBALT_INGOT,
                    ModItems.CHROMIUM_INGOT, ModItems.TUNGSTEN_INGOT,
                    ModItems.THUNDERVEIN_ALLOY_INGOT, ModItems.DUSKSHADE_ALLOY_INGOT,
                    ModItems.STARHEART_ALLOY_INGOT, ModItems.VOIDREACH_ALLOY_INGOT,
                    ModItems.ANNIHILATION_ALLOY, AetherItems.AETHER_INGOT
            };
            Item[] gearsOut = {
                    ModItems.STEEL_GEAR, ModItems.IRON_GEAR, ModItems.COPPER_GEAR, ModItems.GOLD_GEAR,
                    ModItems.TIN_GEAR, ModItems.SILVER_GEAR, ModItems.ALUMINIUM_GEAR,
                    ModItems.LEAD_GEAR, ModItems.NICKEL_GEAR, ModItems.COBALT_GEAR,
                    ModItems.CHROMIUM_GEAR, ModItems.TUNGSTEN_GEAR,
                    ModItems.THUNDERVEIN_ALLOY_GEAR, ModItems.DUSKSHADE_ALLOY_GEAR,
                    ModItems.STARHEART_ALLOY_GEAR, ModItems.VOIDREACH_ALLOY_GEAR,
                    ModItems.ANNIHILATION_ALLOY_GEAR, AetherItems.AETHER_GEAR
            };
            return List.of(
                    card("全系金属锭精密切齿（统一 1 锭 → 1 齿轮）", 1, null,
                            List.of(inAny("I1", 1, ingotsIn)),
                            List.of(outAny("O1", 1, gearsOut)), "", "", "⚡ 齿轮加工机 Mk.I~V", "轮播展示全部 18 种金属/合金锭与对应齿轮"),
                    card("单晶硅棒精密切片（Mk.IV/V）", 4, null,
                            List.of(in("I1", AetherItems.RAW_SILICON_BOULE, 1)),
                            List.of(out("O1", AetherItems.SILICON_WAFER, 4)), "", "", "⚡ 齿轮加工机 Mk.IV(4片)/Mk.V(6片)", "切割单晶硅棒制高纯硅晶圆")
            );
        }

        if (machineId.startsWith("coil_former")) {
            Item[] nuggetsIn = {
                    ModItems.COPPER_NUGGET, Items.IRON_NUGGET, Items.GOLD_NUGGET, ModItems.STEEL_NUGGET,
                    ModItems.TIN_NUGGET, ModItems.SILVER_NUGGET, ModItems.ALUMINIUM_NUGGET,
                    ModItems.LEAD_NUGGET, ModItems.NICKEL_NUGGET, ModItems.COBALT_NUGGET,
                    ModItems.CHROMIUM_NUGGET, ModItems.TUNGSTEN_NUGGET,
                    ModItems.THUNDERVEIN_ALLOY_NUGGET, ModItems.DUSKSHADE_ALLOY_NUGGET,
                    ModItems.STARHEART_ALLOY_NUGGET, ModItems.VOIDREACH_ALLOY_NUGGET,
                    ModItems.ANNIHILATION_ALLOY_NUGGET
            };
            Item[] coilsOut = {
                    ModItems.COPPER_COIL, ModItems.IRON_COIL, ModItems.GOLD_COIL, ModItems.STEEL_COIL,
                    ModItems.TIN_COIL, ModItems.SILVER_COIL, ModItems.ALUMINIUM_COIL,
                    ModItems.LEAD_COIL, ModItems.NICKEL_COIL, ModItems.COBALT_COIL,
                    ModItems.CHROMIUM_COIL, ModItems.TUNGSTEN_COIL,
                    ModItems.THUNDERVEIN_ALLOY_COIL, ModItems.DUSKSHADE_ALLOY_COIL,
                    ModItems.STARHEART_ALLOY_COIL, ModItems.VOIDREACH_ALLOY_COIL,
                    ModItems.ANNIHILATION_ALLOY_COIL
            };
            return List.of(
                    card("全系金属粒绕制线圈（统一 1 粒 → 1 线圈）", 1, null,
                            List.of(inAny("I1", 1, nuggetsIn)),
                            List.of(outAny("O1", 1, coilsOut)), "", "", "⚡ 线圈成型器 Mk.I~V", "轮播展示全部 17 种金属/合金粒与对应线圈"),
                    card("以太锭绕制以太线圈（Mk.IV/V）", 4, null,
                            List.of(in("I1", AetherItems.AETHER_INGOT, 1)),
                            List.of(out("O1", AetherItems.AETHER_COIL, 4)), "", "", "⚡ 线圈成型器 Mk.IV/V", "1 以太锭拉丝绕制 4 枚以太线圈")
            );
        }

        if (machineId.startsWith("electric_furnace")) {
            Item[] dustsIn = {
                    Items.IRON_INGOT, ModItems.IRON_DUST, ModItems.COPPER_DUST, ModItems.GOLD_DUST,
                    ModItems.TIN_DUST, ModItems.SILVER_DUST, ModItems.ALUMINIUM_DUST, ModItems.LEAD_DUST,
                    ModItems.NICKEL_DUST, ModItems.COBALT_DUST, ModItems.CHROMIUM_DUST, ModItems.TUNGSTEN_DUST,
                    ModItems.LITHIUM_DUST, AetherItems.AETHER_DUST
            };
            Item[] ingotsOut = {
                    ModItems.STEEL_INGOT, Items.IRON_INGOT, Items.COPPER_INGOT, Items.GOLD_INGOT,
                    ModItems.TIN_INGOT, ModItems.SILVER_INGOT, ModItems.ALUMINIUM_INGOT, ModItems.LEAD_INGOT,
                    ModItems.NICKEL_INGOT, ModItems.COBALT_INGOT, ModItems.CHROMIUM_INGOT, ModItems.TUNGSTEN_INGOT,
                    ModItems.LITHIUM_INGOT, AetherItems.AETHER_INGOT
            };
            return List.of(
                    card("全系矿粉高速烧锭 / 铁锭炼钢", 1, null,
                            List.of(inAny("I1", 1, dustsIn)),
                            List.of(outAny("O1", 1, ingotsOut)), "", "", "⚡ 电炉 Mk.I~V", "轮播支持全部矿石与金属粉高速熔炼"),
                    card("⚠ 热敏元素碳化警告（木 / 生 / 凋）", 3, null,
                            List.of(inAny("I1", 1,
                                    AetherItems.crude(ElementType.DENDRO), AetherItems.crude(ElementType.BIRTHO), AetherItems.crude(ElementType.DEATHO),
                                    AetherItems.refined(ElementType.DENDRO), AetherItems.refined(ElementType.BIRTHO), AetherItems.refined(ElementType.DEATHO))),
                            List.of(out("O1", AetherItems.CARBON_ASH_SLAG, 1)), "", "", "⚠ 严禁进电炉", "木/生/凋入炉将碳化为废灰，必须走超临界真空冻干机！")
            );
        }
        return List.of();
    }

    private MachineRecipeCatalog() {
    }
}
