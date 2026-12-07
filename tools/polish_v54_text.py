#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
全局文案瘦身与规范化工具（v5.4.2）：
1. 彻底清除 zh_cn.json 中 380+ 条千篇一律的套话 .lore；
2. 清除物品名/方块名/Tooltip 中滥用的书名号《》、花括号【】与『』；
3. 将全部物品/方块/管道/机器 Tooltip 精简为短小精悍的 1 行实用标签（6~18 字），不糊屏、零误导。
"""

from __future__ import annotations
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ZH_PATH = ROOT / "src/main/generated/assets/annihilation/lang/zh_cn.json"

# 仅对 8 枚黑匣子和极少数终局核心保留 1 行精简风味短句
KEEP_LORE_IDS = {
    "ueg_lore_chip_1", "ueg_lore_chip_2", "ueg_lore_chip_3", "ueg_lore_chip_4",
    "ueg_lore_chip_5", "ueg_lore_chip_6", "ueg_lore_chip_7", "ueg_lore_chip_8",
    "pod_boot_disc", "annihilation_sword", "rogue_phase_core", "world_gene_seed",
}

EXACT_TOOLTIPS = {
    "data_research_terminal": "解锁时代与元素蓝图（装配件加速）",
    "pod_boot_disc": "放算力终端破译 E1 蓝图（0 耗电）",
    "compute_module_t1": "算力配件 Mk.I · E2 权限 · 1.5×",
    "compute_module_t2": "算力配件 Mk.II · E3 权限 · 2.5×",
    "compute_module_t3": "算力配件 Mk.III · E4 权限 · 4×",
    "compute_module_t4": "算力配件 Mk.IV · E5-E6 权限 · 8×",
    "industrial_electrolyzer": "E2 · 氯碱电解 / 电解水 / 熔盐炼铝",
    "wet_acid_synthesizer": "E2 · 制硫酸/AHF/UF6/沸石筛/P507",
    "chemical_leaching_reactor": "E2-E3 · 元素酸浸 / 尾渣回收 / PUREX",
    "element_purifier": "E3 · 11 元素平等抽吸（水1×/冷2×/以太4×）",
    "mixer_settler_bank": "E3 · 萃取 3N 母液与贫铀（副产凋相）",
    "cryogenic_distillation_column": "E3 · 冰水风精馏（水相副产氘瓶）",
    "czochralski_puller": "E4 · 单晶硅 / 光相提纯 / 相位晶圆",
    "supercritical_lyophilizer": "E4 · 木/生/凋低温真空冻干",
    "hip_element_compressor": "E4 · 精粉 + 工业板 + 芯片压制本征块",
    "aether_phase_reactor": "E4 · 以太虹吸 / 制氚 / 双元母材 / 空相",
    "matter_compressor": "E3 · 64 任意物品压缩为质量团",
    "antimatter_collector": "E4 · Y>=128 露天捕集反物质",
    "annihilation_chamber": "E5 · 对撞产湮灭粒（配4磁环防爆）",
    "singularity_press": "E5 · 8 湮灭锭压制湮灭奇点",
    "tokamak_fusion_reactor": "E3 发电 · 氘+氚 +500k E/t（以太2×）",
    "annihilation_power_core": "E5 发电 · 最高 +250M E/t",
    "void_creation_furnace": "E6 · 100M E/t 无损复制物品",
    "world_gene_bank": "E6 · 96m 生态治愈与草地复苏",
    "aether_altar_core": "E6 祭坛 · 4 磁环+奇点召唤以太吞噬者",
    "magnetic_confinement_ring": "湮灭反应腔防爆（每座 -25% 爆炸率）",
    "singularity_stabilizer": "反应腔增产 +2 粒 / 奇点机提速",
    "infinite_aether": "自动泵送液态以太（裂变堆 2× 超频）",
    "zeolite_sieve_empty": "EP 捕集塔分子筛耗材",
    "polymorphic_tailings": "4 个进酸浸釜回收硫粉与锂粉",
    "carbon_ash_slag": "热敏元素误入电炉的碳化废渣",
    "steel_casing": "E1 机壳 · 基础重工与 T1 管网",
    "thundervein_alloy_casing": "E2 机壳 · 解锁核裂变与化工",
    "duskshade_alloy_casing": "E3 机壳 · 解锁聚变与元素提纯",
    "starheart_alloy_casing": "E4 机壳 · 解锁以太与高阶产线",
    "voidreach_alloy_casing": "E5 机壳 · 解锁湮灭与 T5 管网",
    "annihilation_alloy_casing": "E6 机壳 · 终局巨构核心外壳",
    "annihilation_sword": "终局武装 · 无视护甲真伤 / 右键坍缩",
}


def strip_noise_brackets(s: str) -> str:
    s = s.replace("《", "").replace("》", "")
    s = s.replace("【", "").replace("】", "")
    s = s.replace("『", "").replace("』", "")
    return re.sub(r"\s{2,}", " ", s).strip()


def concise_tooltip(item_id: str, old_val: str) -> str:
    if item_id in EXACT_TOOLTIPS:
        return EXACT_TOOLTIPS[item_id]
    # 管道：极简 1 行参数
    m_pipe = re.match(r"^(item|liquid|gas|energy|fluid|item_conductive|liquid_conductive|gas_conductive|fluid_conductive)_pipe_(\d)$", item_id)
    if m_pipe:
        pt, t = m_pipe.group(1), int(m_pipe.group(2))
        e_rates = {1: "4k", 2: "32k", 3: "250k", 4: "4M", 5: "250M"}
        f_rates = {1: "250mB", 2: "1B", 3: "4B", 4: "8B", 5: "16B"}
        i_rates = {1: "1/8t", 2: "4/4t", 3: "16/2t", 4: "32/t", 5: "64/t"}
        if pt == "energy":
            return f"T{t} 能量管 · {e_rates[t]} E/t"
        if pt == "item":
            return f"T{t} 物品管 · {i_rates[t]}"
        if pt in ("liquid", "gas"):
            lbl = "液体管" if pt == "liquid" else "气体管"
            return f"T{t} {lbl} · {f_rates[t]}/t"
        if pt == "fluid":
            return f"T{t} 液气通用管 · {f_rates[t]}/t"
        if pt == "item_conductive":
            return f"T{t} 导能物品管 · {i_rates[t]} + {e_rates[t]} E/t"
        return f"T{t} 导能流体管 · {f_rates[t]}/t + {e_rates[t]} E/t"

    if item_id.endswith("_glass_pane"):
        return "高阶管道与观察窗材料"
    if item_id.endswith("_crude_concentrate"):
        return "1N 粗相 · 进对应精炼机提纯"
    if item_id.endswith("_leach_liquor"):
        return "3N 母液 · 进逆流萃取箱提纯"
    if item_id.endswith("_refined_dust"):
        return "精炼晶粉 · 4 份进热等静压机压块"
    if item_id.endswith("_compact"):
        return "本征压块 · 铸造神兵与双元母材"
    if item_id.endswith("_mastery_chip"):
        return "圣所芯片 · 压块/终端模具（不消耗）"
    if item_id.endswith("_blade"):
        return "元素战刃 · 近战挂印记触发反应"
    if item_id.endswith("_railbow"):
        return "电磁导轨弩 · 44m 瞬发对空狙击"
    if item_id.endswith("_artifact"):
        return "元素法器 · 右键展开元素领域"
    if item_id.startswith("sanctum_core_"):
        return "圣所锚点 · 12m 内该元素丰度 85%"
    if item_id.startswith("ueg_lore_chip_"):
        return "UEG 黑匣子 · 右键阅读档案"
    if item_id.endswith("_spawn_egg"):
        return "生物刷怪蛋"
    if item_id.endswith("_plate"):
        return "压板机加工板材"
    if item_id.endswith("_gear"):
        return "切齿机加工齿轮"
    if item_id.endswith("_coil"):
        return "绕线机加工电磁线圈"
    if item_id.endswith("_dust"):
        return "粉碎机矿粉 / 化工原料"
    if item_id.endswith("_ingot"):
        return "冶炼金属 / 合金锭"
    if item_id.endswith("_nugget"):
        return "9 粒合成为 1 锭"
    if item_id.endswith("_ore") or item_id.startswith("deepslate_"):
        return "工业矿石 · 粉碎机双倍得粉"
    if item_id.startswith("raw_"):
        return "粗矿 · 粉碎机双倍得粉"
    if item_id.endswith("_block"):
        return "9 锭压缩存储方块"
    if item_id.endswith("_bucket"):
        return "工业流体桶"
    if item_id.endswith("_cell"):
        return "耐压化工钢瓶"
    if re.search(r"_mk[1-5]$", item_id):
        mk = item_id[-1]
        return f"E{mk} 工业加工机 · 右侧点蓝图查配方"

    # 其余兜底：清符号并截断到精简短句（≤ 20 字）
    clean = strip_noise_brackets(old_val)
    clean = re.split(r"[。！？|；]", clean)[0].strip()
    if len(clean) > 22:
        clean = clean[:20] + "…"
    return clean


def main():
    zh = json.loads(ZH_PATH.read_text(encoding="utf-8"))
    new_zh = {}
    removed_lore = 0

    for k, v in zh.items():
        if not isinstance(v, str):
            new_zh[k] = v
            continue
        # 1) 删除绝大多数套话 .lore
        if k.startswith("tooltip.annihilation.") and k.endswith(".lore"):
            iid = k[len("tooltip.annihilation."):-len(".lore")]
            if iid not in KEEP_LORE_IDS:
                removed_lore += 1
                continue
            new_zh[k] = strip_noise_brackets(v)
            continue
        # 2) Tooltip 统一精简为短行
        if k.startswith("tooltip.annihilation."):
            iid = k[len("tooltip.annihilation."):]
            new_zh[k] = concise_tooltip(iid, v)
            continue
        # 3) 物品名、方块名、成就名等去除多余书名号
        new_zh[k] = strip_noise_brackets(v)

    ZH_PATH.write_text(json.dumps(new_zh, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    tips = [v for k, v in new_zh.items() if k.startswith("tooltip.annihilation.") and not k.endswith(".lore")]
    avg_len = sum(len(x) for x in tips) / max(1, len(tips))
    max_len = max((len(x) for x in tips), default=0)
    guillemets = sum(1 for v in new_zh.values() if isinstance(v, str) and ("《" in v or "》" in v))
    print(f"[v5.4.2] Text polished: removed {removed_lore} filler .lore, {len(tips)} tooltips avg={avg_len:.1f} chars (max={max_len}), remaining 《》={guillemets}")


if __name__ == "__main__":
    main()
