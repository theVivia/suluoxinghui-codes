package com.annihilation.aether.research;

import com.annihilation.aether.core.ElementType;
import com.annihilation.aether.registry.AetherItems;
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
     * 一、空槽位悬停指引卡（鼠标悬停在机器空槽位时自动弹出）
     * ========================================================================= */
    public static List<Text> slotGuideFor(String machineId, int slotIndex) {
        if (machineId == null || machineId.isEmpty()) {
            return List.of();
        }
        String[] spec = resolveSlotGuide(machineId, slotIndex);
        if (spec == null || spec.length < 2) {
            return List.of();
        }
        List<Text> lines = new ArrayList<>();
        lines.add(Text.literal(spec[0]).formatted(Formatting.AQUA, Formatting.BOLD));
        for (int i = 1; i < spec.length; i++) {
            lines.add(Text.literal(spec[i]).formatted(i == spec.length - 1 && spec[i].startsWith("※")
                    ? Formatting.YELLOW : Formatting.GRAY));
        }
        return lines;
    }

    private static String[] resolveSlotGuide(String mid, int idx) {
        return switch (mid) {
            case "data_research_terminal" -> switch (idx) {
                case 0 -> new String[]{"[I1] 研究样本 / 数据介质槽", "• 放入：休眠舱启动光盘(E1，0耗电) / 时代外壳或合金锭(E2~E6)", "• 也可放入：任意圣所统御芯片(3秒极速破译，不消耗) / 相位残片"};
                case 1 -> new String[]{"[I2] 备用输入槽", "• 本机暂不使用此槽位"};
                case 2 -> new String[]{"[CAT] 算力升级配件槽（不消耗）", "• 安装：算力配件 Mk.I(E2,1.5×) / Mk.II(E3,2.5×)", "• Mk.III(E4,4×) / Mk.IV(E5-E6,8×)", "※ 配件永久留槽不消耗！"};
                case 3 -> new String[]{"[O1] 数据导出槽", "• 产出：破译启动盘得到的 01 号黑匣子 / 残片还原以太粉"};
                case 4 -> new String[]{"[O2] 备用输出槽", "• 本机暂不使用"};
                case 5 -> new String[]{"[F] 流体槽", "• 本机无需流体"};
                default -> null;
            };
            case "element_purifier" -> switch (idx) {
                case 0 -> new String[]{"[I1] 主输入槽 · 吸附分子筛（必填）", "• 放入：4A 沸石分子筛 ×1（由湿法制酸釜合成）", "• 每次捕集消耗 1 个分子筛"};
                case 1 -> new String[]{"[I2] 副输入槽 · 定向锁相芯片（可选）", "• 放入：任意《上古统御定标芯片》", "• 当地该元素丰度 ≥1.5% 时 100% 定向抽吸该元素", "※ 芯片作为定标模具，绝不消耗！"};
                case 2 -> new String[]{"[CAT] 催化槽", "• 本机暂不使用此槽位"};
                case 3 -> new String[]{"[O1] 主输出槽 · 1N 粗捕集相", "• 按当前群系 11 元素光谱平等产出粗捕集相", "• 产量随左侧溶剂倍率：水 ×1 / 冷却液 ×2 / 液态以太 ×4"};
                case 4 -> new String[]{"[O2] 副输出槽 · 多相尾渣", "• 固定副产：多相富集尾渣 ×1", "• 4 个尾渣进【酸浸反应釜】可回收硫粉 + 锂粉"};
                case 5 -> new String[]{"[F] 溶剂充排槽（必填，每次耗 250 mB）", "• 放入：水桶(1×产量) / 冷却液桶(2×产量) / 液态以太桶(4×产量)", "• 也可通过液体管道从侧面/顶部直接泵入"};
                default -> null;
            };
            case "industrial_electrolyzer" -> switch (idx) {
                case 0 -> new String[]{"[I1] 主输入槽", "• 氯碱：粗盐 ×1 | 电解水：空耐压钢瓶 ×2 | 炼铝：铝粉 ×2"};
                case 1 -> new String[]{"[I2] 副输入槽", "• 氯碱：空耐压钢瓶 ×2 | 炼铝：萤石粉 ×1"};
                case 2 -> new String[]{"[CAT] 碳阳极槽（炼铝必填）", "• 熔盐炼铝放入：煤粉 / 煤炭 / 木炭 ×1（消耗）"};
                case 3 -> new String[]{"[O1] 主输出槽", "• 产出：盐酸钢瓶 / 高压氢气瓶 / 铝锭 ×2"};
                case 4 -> new String[]{"[O2] 副输出槽", "• 产出：烧碱 / 高压氧气瓶"};
                case 5 -> new String[]{"[F] 进水充排槽", "• 氯碱与电解水需通入纯水（每次耗 500 mB），放水桶或接水管"};
                default -> null;
            };
            case "wet_acid_synthesizer" -> switch (idx) {
                case 0 -> new String[]{"[I1] 主原料槽", "• 硫粉×1(制硫酸) / 萤石粉×2(制AHF) / 铀粉×2(制UF6)", "• 石英粉×2(制三氯氢硅/沸石筛) / 煤粉×1(制P507)"};
                case 1 -> new String[]{"[I2] 酸化试剂 / 副料槽", "• 氧气瓶(制硫酸) / 浓硫酸瓶(制AHF) / AHF瓶(制UF6)", "• 盐酸瓶(制三氯氢硅) / 铝粉(制沸石筛) / 烧碱(制P507)"};
                case 2 -> new String[]{"[CAT] 第三原料槽", "• 制UF6放空钢瓶×1 / 制沸石筛放烧碱×1 / 制P507放浓硫酸瓶×1"};
                case 3 -> new String[]{"[O1] 主产物输出槽", "• 产出对应酸瓶、UF6、三氯氢硅、4×沸石筛或 P507 萃取瓶"};
                case 4 -> new String[]{"[O2] 副产渣输出槽", "• 制 AHF 时副产：工业石膏渣 ×1（可进离心机回收萤石）"};
                case 5 -> new String[]{"[F] 流体桶充排槽", "• 制浓硫酸需水 500 mB；放入空桶可从右侧罐接出浓硫酸/AHF/P507"};
                default -> null;
            };
            case "chemical_leaching_reactor" -> switch (idx) {
                case 0 -> new String[]{"[I1] 酸浸固体原料槽", "• 放入：火/雷/地粗相 ×2 | 多相尾渣 ×4 | 核乏燃料棒 ×1"};
                case 1 -> new String[]{"[I2] 强酸介质槽（必填）", "• 放入：浓硫酸钢瓶 ×1（火/雷/地与乏燃料棒也可用 AHF 氢氟酸瓶）"};
                case 2 -> new String[]{"[CAT] 备用槽", "• 本机不使用此槽位"};
                case 3 -> new String[]{"[O1] 主输出槽", "• 产出：3N 酸浸母液 ×2 | 硫粉 ×2 | 贫铀 ×2"};
                case 4 -> new String[]{"[O2] 副输出槽", "• 回收：空钢瓶 ×1 | 锂粉 ×1 | 空燃料棒外壳 ×1"};
                case 5 -> new String[]{"[F] 流体充排槽", "• 可选：辅助充排化工流体桶"};
                default -> null;
            };
            case "mixer_settler_bank" -> switch (idx) {
                case 0 -> new String[]{"[I1] 主输入槽", "• 放入：火/雷/地 3N 酸浸母液 ×2 | 贫铀 ×2（PUREX 后段）"};
                case 1 -> new String[]{"[I2] 有机萃取相槽", "• 放入：P507 萃取剂瓶（闭路循环仅 15% 概率消耗）", "• 或在左侧储罐直接灌入 P507 流体（每次仅耗 50 mB）"};
                case 2 -> new String[]{"[CAT] 备用槽", "• 本机不使用"};
                case 3 -> new String[]{"[O1] 主输出槽", "• 产出：对应元素精炼晶粉 ×2 | 再生浓缩铀 ×1"};
                case 4 -> new String[]{"[O2] 副输出槽", "• 萃取贫铀时固定副产：核衰变『凋』相精炼晶粉 ×1！"};
                case 5 -> new String[]{"[F] P507 流体灌注槽", "• 放入 P507 萃取剂桶或 P507 钢瓶灌入左侧储罐"};
                default -> null;
            };
            case "cryogenic_distillation_column" -> switch (idx) {
                case 0 -> new String[]{"[I1] 低温粗相输入槽", "• 放入：冰 / 水 / 风 1N 粗捕集相 ×1"};
                case 1 -> new String[]{"[I2] 聚变副产集气槽（精馏水相时可选）", "• 精馏『水』相时在此放空耐压钢瓶 ×1 → 额外副产聚变『氘气瓶』×1！"};
                case 2 -> new String[]{"[CAT] 备用槽", "• 本机不使用"};
                case 3 -> new String[]{"[O1] 主输出槽", "• 产出：冰 / 水 / 风精炼晶粉 ×2"};
                case 4 -> new String[]{"[O2] 聚变氘副产槽", "• 产出：聚变氘气瓶 ×1（供托卡马克发电堆）"};
                case 5 -> new String[]{"[F] 冷却液充排槽（必填，每次耗 200 mB）", "• 放入：氟化冷却液桶，或用液体管道泵入冷却液"};
                default -> null;
            };
            case "czochralski_puller" -> switch (idx) {
                case 0 -> new String[]{"[I1] 主输入槽", "• 硅棒：三氯氢硅瓶 ×1 | 光晶：光粗相 ×2 | 晶圆：硅晶圆 ×1"};
                case 1 -> new String[]{"[I2] 副输入槽", "• 硅棒：高压氢气瓶 ×1 | 光晶：硅晶圆 ×1 | 晶圆：光精粉 ×1"};
                case 2 -> new String[]{"[CAT] 蚀刻液槽", "• 制作高维相位晶圆时放入：王水蚀刻液 ×1"};
                case 3 -> new String[]{"[O1] 主输出槽", "• 产出：单晶硅棒 ×2 | 光精粉 ×2 | 蚀刻相位晶圆 ×2"};
                case 4 -> new String[]{"[O2] 钢瓶回收槽", "• 拉制单晶硅棒时回收：空耐压钢瓶 ×2"};
                case 5 -> new String[]{"[F] 流体槽", "• 本机无需流体"};
                default -> null;
            };
            case "supercritical_lyophilizer" -> switch (idx) {
                case 0 -> new String[]{"[I1] 热敏生物相输入槽", "• 放入：木 / 生 / 凋 1N 粗捕集相 ×1", "※ 切勿将木/生/凋放入高温电炉，会烧成碳化废灰！"};
                case 1, 2 -> new String[]{"[I2/CAT] 备用槽", "• 本机不使用此槽位"};
                case 3 -> new String[]{"[O1] 主输出槽", "• 产出：木 / 生 / 凋精炼晶粉 ×2"};
                case 4 -> new String[]{"[O2] 备用输出槽", "• 本机不使用"};
                case 5 -> new String[]{"[F] 超临界冷媒槽（必填）", "• 投入：冷却液桶(耗 200 mB) 或 液态以太桶(耗 150 mB)"};
                default -> null;
            };
            case "hip_element_compressor" -> switch (idx) {
                case 0 -> new String[]{"[I1] 精炼晶粉输入槽（必填 ×4）", "• 放入：任意 11 本征元素的精炼晶粉 ×4"};
                case 1 -> new String[]{"[I2] 等静压金属包壳槽（必填 ×1）", "• 放入：任意工业金属/合金板（钢板/铝板/钨板/各代合金板/以太板）"};
                case 2 -> new String[]{"[CAT] 圣所统御定标芯片槽（必填，不消耗！）", "• 放入：与 I1 元素严格对应的《上古统御定标芯片》", "※ 芯片作为压制模具，绝不消耗！"};
                case 3 -> new String[]{"[O1] 主输出槽", "• 产出：对应元素的【本征压块 ×1】（锻造元素神兵核心材料）"};
                case 4 -> new String[]{"[O2] 备用输出槽", "• 本机不使用"};
                case 5 -> new String[]{"[F] 冷却液充排槽（必填，每次耗 250 mB）", "• 放入氟化冷却液桶或接入冷却液管道"};
                default -> null;
            };
            case "aether_phase_reactor" -> switch (idx) {
                case 0 -> new String[]{"[I1] 主输入槽", "• 虹吸以太：相位引擎残骸×1 或 以太粉×1 | 囚禁空相：空粗相×2", "• 制氚：锂粉×2 | 双元母材：任意对应本征压块×1"};
                case 1 -> new String[]{"[I2] 副输入槽", "• 增殖以太：萤石粉×1 | 囚禁空相：超导线圈×1", "• 制氚：空钢瓶×1 | 双元母材：另一本征压块×1"};
                case 2 -> new String[]{"[CAT] 备用槽", "• 本机不使用"};
                case 3 -> new String[]{"[O1] 主输出槽", "• 产出：以太粉×2 / 空精粉×2 / 氚气瓶×1 / 6大双元母材"};
                case 4 -> new String[]{"[O2] 备用输出槽", "• 本机不使用"};
                case 5 -> new String[]{"[F] 冷却液/液态以太充排槽", "• 虹吸以太时务必通入冷却液(250mB)，断冷却会刷噬元生物！", "• 放入空桶可从右侧罐接出【液态以太桶】"};
                default -> null;
            };
            case "matter_compressor" -> switch (idx) {
                case 0 -> new String[]{"[I1] 物质压缩槽（必填 ×64）", "• 放入：任意 64 个相同方块或物品（圆石/泥土均可）"};
                case 3 -> new String[]{"[O1] 主输出槽", "• 产出：重子质量团 ×1"};
                default -> new String[]{"[备用槽]", "• 本机仅需 I1 输入 64 任意物品，O1 产出质量团"};
            };
            case "antimatter_collector" -> switch (idx) {
                case 0 -> new String[]{"[I1] 质子源槽（必填 ×1）", "• 放入：高压氢气瓶 ×1（消耗）", "※ 必须放置在 Y>=128 且顶部露天位置！"};
                case 1 -> new String[]{"[I2] 磁阱衬套槽（必填，不消耗！）", "• 放入：重子约束衬套 或 恒星合金线圈", "※ 作为捕集阱芯复用，绝不消耗！"};
                case 3 -> new String[]{"[O1] 主输出槽", "• 产出：反物质团 ×1"};
                case 4 -> new String[]{"[O2] 回收槽", "• 回收：空耐压钢瓶 ×1"};
                default -> new String[]{"[备用槽]", "• 本机无需流体与催化槽"};
            };
            case "annihilation_chamber" -> switch (idx) {
                case 0 -> new String[]{"[I1] 质量团槽（必填 ×1）", "• 放入：质量团 ×1"};
                case 1 -> new String[]{"[I2] 反物质团槽（必填 ×1）", "• 放入：反物质团 ×1", "※ 周围放 4 座【磁约束环】达 0% 爆炸，放【奇点稳定器】增产至 12 粒！"};
                case 3 -> new String[]{"[O1] 主输出槽", "• 产出：湮灭粒 ×4~12（依周围稳定器数量）"};
                case 5 -> new String[]{"[F] 冷却液槽（必填）", "• 通入冷却液 250 mB 或纯水 500 mB"};
                default -> new String[]{"[备用槽]", "• 本机不使用此槽位"};
            };
            case "singularity_press" -> switch (idx) {
                case 0 -> new String[]{"[I1] 湮灭锭输入槽（必填 ×8）", "• 放入：湮灭锭 ×8"};
                case 1 -> new String[]{"[I2] 坍缩触媒槽（必填 ×1）", "• 放入：生灭媒质 ×1 或 末地水晶 ×1"};
                case 3 -> new String[]{"[O1] 主输出槽", "• 产出：湮灭奇点 ×1（周围放奇点稳定器大幅加速）"};
                default -> new String[]{"[备用槽]", "• 本机不使用此槽位"};
            };
            case "tokamak_fusion_reactor" -> switch (idx) {
                case 0 -> new String[]{"[I1] 聚变燃料槽 1（必填）", "• 放入：氘气瓶 ×1（与 I2 氚气瓶可互换）"};
                case 1 -> new String[]{"[I2] 聚变燃料槽 2（必填）", "• 放入：氚气瓶 ×1 → 基础发电 +500,000 E/t（持续 20s）"};
                case 3 -> new String[]{"[O1] 回收槽", "• 回收：空耐压钢瓶 ×2"};
                case 5 -> new String[]{"[F] 以太超频注入槽（可选）", "• 通入 250 mB 液态以太 → 触发 2× 超频，发电飙升至 +1,000,000 E/t！"};
                default -> new String[]{"[备用槽]", "• 发电堆自动向六面相连管道/机器供电"};
            };
            case "annihilation_power_core" -> switch (idx) {
                case 0 -> new String[]{"[I1] 高能燃料主槽", "• 档1：质量团×1 (+10M E/t) | 档2：湮灭锭×1 (+50M E/t)", "• 档3：湮灭奇点×1（单槽即可触发 +250M E/t 满载！）"};
                case 1 -> new String[]{"[I2] 对撞配对副槽（档1/档2必填）", "• 档1配：反物质团×1 | 档2配：以太锭×1 | 档3无需配对"};
                default -> new String[]{"[输出总线]", "• 建议配 T5 虚界能量管(250M E/t) 直驱空元造物炉！"};
            };
            case "void_creation_furnace" -> switch (idx) {
                case 0 -> new String[]{"[I1] 创世复制样本槽", "• 放入任意非容器物品（保留全部附魔/NBT）", "• 可堆叠物 1→64；不可堆叠神装保留原件并免费多复刻 1 件！", "※ 耗电 100,000,000 E/t，需湮灭发电核 + T5 管道供能"};
                case 3 -> new String[]{"[O1] 复制产出槽", "• 产出完整复制品（请及时取出以继续复制）"};
                default -> new String[]{"[备用槽]", "• 本机仅使用 I1 与 O1"};
            };
            case "world_gene_bank" -> new String[]{"[生态穹顶终端]", "• 通入 50,000 E/t 即可自动激活 96m 治愈净化穹顶并复苏地表绿草"};
            default -> resolveClassicSlotGuide(mid, idx);
        };
    }

    private static String[] resolveClassicSlotGuide(String mid, int idx) {
        if (mid.startsWith("alloy_smelter")) {
            return switch (idx % 4) {
                case 0 -> new String[]{"[主合金输入槽]", "• 放入主金属锭/粉（如铁锭/铜粉/钨锭/上代合金）"};
                case 1 -> new String[]{"[副合金输入槽]", "• 放入配对金属粉或催化物（如煤粉/锡粉/浓缩铀/以太锭）"};
                case 2 -> new String[]{"[第三合金输入槽]", "• 3 元合金配料槽（如红石/钢锭），2 元配方可留空"};
                default -> new String[]{"[合金成品输出槽]", "• 产出冶炼后的各代合金锭"};
            };
        }
        if (mid.startsWith("crusher")) {
            return (idx % 2 == 0)
                    ? new String[]{"[粉碎输入槽]", "• 放入原矿/粗矿/煤炭/石英/萤石/下界岩等原料"}
                    : new String[]{"[粉碎产物输出槽]", "• 产出双倍矿粉或化工原料粉"};
        }
        if (mid.startsWith("plate_press")) {
            return (idx % 2 == 0)
                    ? new String[]{"[压板输入槽]", "• 放入各代金属/合金锭 ×1"}
                    : new String[]{"[板材输出槽]", "• 产出对应金属板材 ×1（制作机壳与包壳必备）"};
        }
        if (mid.startsWith("gear_cutter")) {
            return (idx % 2 == 0)
                    ? new String[]{"[切齿输入槽]", "• 放入金属板材 ×4"}
                    : new String[]{"[齿轮输出槽]", "• 产出精密传动齿轮 ×1"};
        }
        if (mid.startsWith("coil_former")) {
            return (idx % 2 == 0)
                    ? new String[]{"[绕线输入槽]", "• 放入金属锭 ×4"}
                    : new String[]{"[线圈输出槽]", "• 产出电磁线圈 ×1"};
        }
        if (mid.startsWith("electric_furnace")) {
            return (idx % 2 == 0)
                    ? new String[]{"[电炉烧炼输入槽]", "• 放入矿粉/原版可烧炼物", "※ 警告：木/生/凋热敏粗相进电炉会直接碳化为废灰！"}
                    : new String[]{"[电炉成品输出槽]", "• 产出烧炼后的金属锭/成品"};
        }
        if (mid.equals("coolant_processor")) {
            return new String[]{"[萤石粉输入槽]", "• 放入萤石粉 ×1 + 顶部通入 1,000 mB 水 → 产出 1,000 mB 氟化冷却液"};
        }
        if (mid.equals("centrifuge")) {
            return (idx == 0)
                    ? new String[]{"[离心原料槽]", "• 放入铀粉×4 / UF6气瓶×2 / 石膏渣 / 沙子(提粗盐) / 煤粉(提硫)"}
                    : new String[]{"[离心分离输出槽]", "• 产出浓缩铀 / 贫铀 / 伴生化工原料"};
        }
        if (mid.equals("fuel_assembler")) {
            return switch (idx) {
                case 0 -> new String[]{"[核料输入槽]", "• 放入：浓缩铀 ×1"};
                case 1 -> new String[]{"[外壳输入槽]", "• 放入：空燃料棒 ×1"};
                default -> new String[]{"[燃料棒输出槽]", "• 产出：核裂变铀燃料棒 ×1"};
            };
        }
        if (mid.equals("thermal_generator") || mid.equals("steam_generator")) {
            return new String[]{"[可燃燃料槽]", "• 放入煤炭 / 木炭 / 煤炭块 / 烈焰棒等原版燃料 → 发电 +1,200 E/t"};
        }
        return null;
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
                            List.of(in("I1", ModItems.URANIUM_DUST, 4)),
                            List.of(out("O1", ModItems.ENRICHED_URANIUM, 1), out("O2", ModItems.DEPLETED_URANIUM, 3)),
                            "", "", "⚡ E2 离心 · 10s", "分离出浓缩铀与贫铀"),
                    card("UF6 气相高效浓缩", 2, null,
                            List.of(in("I1", AetherItems.UF6_GAS_CELL, 2)),
                            List.of(out("O1", ModItems.ENRICHED_URANIUM, 1), out("O2", AetherItems.EMPTY_GAS_CELL, 2)),
                            "", "", "⚡ E2 离心 · 10s", "双倍产率并回收空钢瓶")
            );
        }
        if (machineId.equals("fuel_assembler")) {
            return List.of(
                    card("核燃料棒装配", 2, null,
                            List.of(in("I1", ModItems.ENRICHED_URANIUM, 1), in("I2", ModItems.EMPTY_FUEL_ROD, 1)),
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
                    card("E1 冶炼钢锭", 1, null,
                            List.of(in("I1", Items.IRON_INGOT, 1), in("I2", ModItems.COAL_DUST, 1)),
                            List.of(out("O1", ModItems.STEEL_INGOT, 1)), "", "", "⚡ 合金炉 · 10s", "合成钢外壳的起点"),
                    card("E2 冶炼雷纹合金", 2, null,
                            List.of(in("I1", ModItems.COPPER_DUST, 1), in("I2", ModItems.TIN_DUST, 1), in("I3", Items.REDSTONE, 1)),
                            List.of(out("O1", ModItems.THUNDERVEIN_ALLOY_INGOT, 1)), "", "", "⚡ 合金炉 · 10s", "解锁 E2 核电与化工产线"),
                    card("E3 冶炼暮影合金", 3, null,
                            List.of(in("I1", ModItems.TUNGSTEN_INGOT, 1), in("I2", ModItems.STEEL_INGOT, 1), in("I3", ModItems.ENRICHED_URANIUM, 1)),
                            List.of(out("O1", ModItems.DUSKSHADE_ALLOY_INGOT, 1)), "", "", "⚡ 合金炉 · 10s", "解锁 E3 聚变与元素精炼"),
                    card("E4 冶炼恒星合金", 4, null,
                            List.of(in("I1", ModItems.DUSKSHADE_ALLOY_INGOT, 1), in("I2", AetherItems.AETHER_INGOT, 1)),
                            List.of(out("O1", ModItems.STARHEART_ALLOY_INGOT, 1)), "", "", "⚡ 合金炉 · 10s", "解锁 E4 高维设备与导能管"),
                    card("E5 冶炼虚界合金", 5, null,
                            List.of(in("I1", ModItems.STARHEART_ALLOY_INGOT, 1), in("I2", ModItems.ANNIHILATION_INGOT, 1)),
                            List.of(out("O1", ModItems.VOIDREACH_ALLOY_INGOT, 1)), "", "", "⚡ 合金炉 · 10s", "解锁 E5 湮灭奇点与 T5 管网")
            );
        }
        if (machineId.startsWith("crusher")) {
            return List.of(
                    card("矿石双倍粉碎增产", 1, null,
                            List.of(in("I1", Items.RAW_IRON, 1)),
                            List.of(out("O1", ModItems.IRON_DUST, 2)), "", "", "⚡ 粉碎机 · 4.0s", "全模组粗矿/原矿双倍得粉"),
                    card("煤炭/萤石/铀矿制粉", 1, null,
                            List.of(in("I1", Items.COAL, 1)),
                            List.of(out("O1", ModItems.COAL_DUST, 1)), "", "", "⚡ 粉碎机 · 4.0s", "供应合金炉与制酸釜原料")
            );
        }
        if (machineId.startsWith("plate_press")) {
            return List.of(
                    card("工业金属辊压制板", 1, null,
                            List.of(in("I1", ModItems.STEEL_INGOT, 1)),
                            List.of(out("O1", ModItems.STEEL_PLATE, 1)), "", "", "⚡ 压板机 · 2.0s", "1 锭压制 1 板，各代合金通用")
            );
        }
        if (machineId.startsWith("gear_cutter")) {
            return List.of(
                    card("精密金属切齿", 1, null,
                            List.of(in("I1", ModItems.STEEL_PLATE, 4)),
                            List.of(out("O1", ModItems.STEEL_GEAR, 1)), "", "", "⚡ 切齿机 · 4.0s", "4 板加工 1 齿轮，各代合金通用")
            );
        }
        if (machineId.startsWith("coil_former")) {
            return List.of(
                    card("电磁线圈高速绕制", 1, null,
                            List.of(in("I1", Items.COPPER_INGOT, 4)),
                            List.of(out("O1", ModItems.COPPER_COIL, 1)), "", "", "⚡ 绕线机 · 3.0s", "4 锭绕制 1 线圈，各代合金通用")
            );
        }
        if (machineId.startsWith("electric_furnace")) {
            return List.of(
                    card("高速电热烧结", 1, null,
                            List.of(in("I1", ModItems.IRON_DUST, 1)),
                            List.of(out("O1", Items.IRON_INGOT, 1)), "", "", "⚡ 电炉 · 0.05~5s", "兼容全部原版熔炉配方"),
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
