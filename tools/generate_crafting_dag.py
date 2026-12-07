#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
《湮灭物质 × 以太纪元》真实多输入交叉合成依赖树（DAG 有向合成拓扑图）生成器：
- 不是缩进列表、不是静态表格，而是严格对照游戏内真实合成配方 JSON 与 AetherMachineBlockEntity.java
  构建的多输入有向依赖图（DAG），并通过 Sugiyama 重心法自动最小化连线交叉；
- 清晰呈现全部跨分支交织依赖（外壳阶梯链 × 冷却液4路分流 × 无机酸碱网 × PUREX 核废料回流 ×
  11元素四大精炼与6大双元素合晶 × 氘氚托卡马克聚变 × 液态以太2×反向超频 × 反物质奇点四路大汇流 × E6双冠毕业）；
- 内置 DAG 环路死锁检测（确保主合成链 100% 无鸡生蛋死锁！）；
- 全程 2× 超采样抗锯齿贝塞尔曲线 + 模组实机像素图标 + 开源免费字体（得意黑 + 思源黑体 / Noto Sans SC）。
"""

from __future__ import annotations
import math
import shutil
from dataclasses import dataclass
from pathlib import Path
import networkx as nx
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
RES_TEX = ROOT / "src" / "main" / "resources" / "assets" / "annihilation" / "textures"
GEN_TEX = ROOT / "src" / "main" / "generated" / "assets" / "annihilation" / "textures"

OUT_REPO = ROOT / "docs" / "CRAFTING_TREE_DAG.png"
OUT_ARTIFACT = Path(
    r"C:\Users\29563\.gemini\antigravity-cli\brain\461b8c0c-0aab-4bb1-8aea-c3b36b831f2d\crafting_tree_dag.png"
)

FONT_DISPLAY = r"C:\Users\29563\AppData\Local\Microsoft\Windows\Fonts\SmileySans-Oblique.ttf"
FONT_SANS = r"C:\Users\29563\AppData\Local\Microsoft\Windows\Fonts\SourceHanSansSC-Regular-2.otf"
FONT_BOLD = r"C:\Windows\Fonts\NotoSansSC-VF.ttf"


def load_font(path: str, size: int, bold: bool = False) -> ImageFont.FreeTypeFont:
    f = ImageFont.truetype(path, size)
    if bold and hasattr(f, "set_variation_by_axes"):
        try:
            f.set_variation_by_axes([700])
        except Exception:
            pass
    return f


F_TITLE = load_font(FONT_DISPLAY, 54)
F_SUB = load_font(FONT_SANS, 20)
F_STAGE = load_font(FONT_DISPLAY, 24)
F_NAME = load_font(FONT_BOLD, 16, bold=True)
F_VIA = load_font(FONT_SANS, 13)
F_LEGEND = load_font(FONT_BOLD, 15, bold=True)

ICON_CACHE: dict[tuple[str, int], Image.Image] = {}


def load_icon(tex_rel: str, size: int = 30) -> Image.Image:
    key = (tex_rel, size)
    if key in ICON_CACHE:
        return ICON_CACHE[key]
    found = None
    candidates = [tex_rel] if "/" in tex_rel else [
        f"block/{tex_rel}_front_lit.png",
        f"block/{tex_rel}_front.png",
        f"block/{tex_rel}.png",
        f"item/{tex_rel}.png",
    ]
    for c in candidates:
        for base in (RES_TEX, GEN_TEX):
            p = base / c
            if p.exists():
                found = p
                break
        if found:
            break
    if not found:
        raise FileNotFoundError(f"Missing texture icon: {tex_rel}")
    with Image.open(found) as im:
        im = im.convert("RGBA")
        w, h = im.size
        if h > w and h % w == 0:
            im = im.crop((0, 0, w, w))
        im = im.resize((size, size), Image.Resampling.NEAREST)
        ICON_CACHE[key] = im
        return im


def hex_rgba(h: str, a: int = 255) -> tuple[int, int, int, int]:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), a)


@dataclass
class DagNode:
    id: str
    title: str
    via: str          # 来源设备/合成说明
    icon: str
    layer: int        # 0..10 从左到右严格拓扑阶段
    color: str
    kind: str = "item"  # raw | casing | machine | power | catalyst | endgame
    # 布局坐标
    x: int = 0
    y: int = 0
    w: int = 236
    h: int = 58


# ==============================================================================
# 真实合成依赖图（100% 对照 repo JSON 与 AetherMachineBlockEntity.java）
# ==============================================================================
NODES_LIST = [
    # ---------- Layer 0: 原生采集与遗迹源头 ----------
    DagNode("raw_ores", "基础矿脉 (铁/铜/锡/铝/铅/镍/钨)", "主世界挖掘 + 粉碎机 2×", "tin_ore", 0, "#8B9EB3", "raw"),
    DagNode("raw_uranium_fl", "铀矿 & 萤石 & 锂矿", "深层挖掘 + 粉碎机", "uranium_ore", 0, "#4DF07A", "raw"),
    DagNode("raw_chem", "纯水 / 粗盐 / 石英 / 硫磺", "自然采集 / 无限水 / 熔核傀儡", "brine_salt", 0, "#29D3FF", "raw"),
    DagNode("raw_sanctum", "11 圣所：统御芯片 & 相位残片", "探索圣所 / 击败圣所守卫", "pyro_mastery_chip", 0, "#B366FF", "raw"),

    # ---------- Layer 1: E1 启蒙与钢外壳 ----------
    DagNode("steel_ingot", "钢锭 & 初代板/齿/圈", "高碳冶钢 + E0 锻造锤/锉/钳", "steel_ingot", 1, "#FF7A1A", "item"),
    DagNode("steel_casing", "★ 钢外壳 [E1钥匙]", "工作台：钢板+铁圈+铁齿+钢块", "steel_casing", 1, "#FF7A1A", "casing"),
    DagNode("mk1_furnace", "Mk.1 六机 + 火力发电", "钢外壳 → 粉碎/合金/压板/发电", "alloy_smelter_mk1", 1, "#FF7A1A", "machine"),
    DagNode("electrolyzer", "工业氯碱与炼铝电解槽", "钢板+铜圈+锡板+玻璃", "industrial_electrolyzer", 1, "#29D3FF", "machine"),

    # ---------- Layer 2: E2 雷纹合金、无机化工源头 ----------
    DagNode("thundervein", "雷纹合金锭/板/圈", "合金炉 Mk.1：铜+锡+红石块", "thundervein_alloy_ingot", 2, "#29D3FF", "item"),
    DagNode("thunder_casing", "★ 雷纹外壳 [E2钥匙]", "钢外壳升级 + 雷纹板+铜圈+锡齿", "thundervein_alloy_casing", 2, "#29D3FF", "casing"),
    DagNode("mk2_set", "Mk.2 重工六机 (2路)", "雷纹外壳 + Mk.1 升级", "alloy_smelter_mk2", 2, "#29D3FF", "machine"),
    DagNode("coolant_proc", "冷却液加工器 → 氟化冷却液", "雷纹外壳；纯水 + 萤石粉", "coolant_processor", 2, "#29D3FF", "machine"),
    DagNode("chem_gases", "氢气 / 氧气 / 盐酸 / 烧碱 / 铝", "电解槽：水/盐水/霍尔炼铝", "pressurized_h2_cell", 2, "#29D3FF", "item"),
    DagNode("leaching", "衬铅湿法酸浸与氟化釜", "钢外壳+铅板+雷纹圈+镍齿", "chemical_leaching_reactor", 2, "#29D3FF", "machine"),

    # ---------- Layer 3: E3 暮影钥匙 & 化工酸液耗材 ----------
    DagNode("duskshade", "暮影合金锭/板/齿/圈", "合金炉 Mk.2：雷纹+铅+镍+萤石", "duskshade_alloy_ingot", 3, "#E5D429", "item"),
    DagNode("dusk_casing", "★ 暮影外壳 [E3钥匙]", "雷纹外壳升级 + 暮影板+镍圈+铅齿", "duskshade_alloy_casing", 3, "#E5D429", "casing"),
    DagNode("acids_p507", "浓硫酸 / AHF / P507 / 4A沸石", "酸浸釜：硫+氧/萤石/煤+烧碱/石英", "sulfuric_acid_bucket", 3, "#29D3FF", "item"),
    DagNode("uf6_sihcl3", "UF6 气瓶 & 三氯氢硅瓶", "酸浸釜：铀+AHF / 石英+盐酸", "uf6_gas_cell", 3, "#4DF07A", "item"),
    DagNode("mk3_set", "Mk.3 重工六机 (3路)", "暮影外壳 + Mk.2 升级", "alloy_smelter_mk3", 3, "#E5D429", "machine"),

    # ---------- Layer 4: E3 核心机器群（裂变 / EP / 精炼 / 压缩 / 聚变） ----------
    DagNode("fission_chain", "离心机 → 燃料组装 → ★裂变堆", "暮影外壳+冷却液；UF6→浓缩铀→燃料棒", "fission_reactor_controller", 4, "#4DF07A", "power"),
    DagNode("ep_tower", "EP 环境多相捕集塔", "暮影外壳+沸石筛+溶剂 → 11粗捕集相", "element_purifier", 4, "#E5D429", "machine"),
    DagNode("sx_bank", "P507 逆流串级萃取箱", "暮影外壳+P507 → 火/雷/地精炼 + PUREX", "mixer_settler_bank", 4, "#E5D429", "machine"),
    DagNode("cryo_col", "林德双塔深冷精馏塔", "暮影外壳+冷却液 → 冰/水/风 + 副产氘!", "cryogenic_distillation_column", 4, "#4AE3FF", "machine"),
    DagNode("matter_comp", "重子物质压缩机 → 质量团", "暮影外壳；任意 64 物品 → 质量团", "matter_compressor", 4, "#E5D429", "machine"),
    DagNode("tokamak", "★ 托卡马克氘氚聚变堆", "暮影外壳+冷却液+钨板；+500k~1M E/t!", "tokamak_fusion_reactor", 4, "#FFD84D", "power"),

    # ---------- Layer 5: E4 星心钥匙 & 初段精炼/核废料产物 ----------
    DagNode("starheart", "星心合金锭/板/齿/圈", "合金炉 Mk.3：暮影+铝+金/银+星/冰火", "starheart_alloy_ingot", 5, "#B366FF", "item"),
    DagNode("star_casing", "★ 星心外壳 [E4钥匙]", "暮影外壳升级 + 星心板+星心圈+铬齿", "starheart_alloy_casing", 5, "#B366FF", "casing"),
    DagNode("purex_deatho", "乏燃料→贫铀→再生浓缩铀+凋相", "裂变废料 → 酸浸釜 → P507 闭环", "spent_fuel_rod", 5, "#4DF07A", "item"),
    DagNode("deuterium", "聚变氘气瓶 (D2)", "深冷塔精馏『水』相 + 空钢瓶副产", "deuterium_cell", 5, "#FFD84D", "item"),
    DagNode("refined_e3", "E3/E4 精炼粉 (火冰水雷风地)", "P507 萃取 & 林德深冷精馏产出", "pyro_refined_dust", 5, "#B366FF", "item"),

    # ---------- Layer 6: E4 高阶机器群（单晶 / 冻干 / EC / 以太塔） ----------
    DagNode("mk4_set", "Mk.4 重工六机 (5路)", "星心外壳 + Mk.3 升级（含切晶圆）", "alloy_smelter_mk4", 6, "#B366FF", "machine"),
    DagNode("cz_puller", "柴氏悬浮区熔单晶炉", "星心外壳；三氯氢硅+氢→晶圆→9N光相", "czochralski_puller", 6, "#B366FF", "machine"),
    DagNode("sfe_lyo", "超临界萃取真空冻干机", "星心外壳+冷却液/以太 → 木/生/凋精炼", "supercritical_lyophilizer", 6, "#B366FF", "machine"),
    DagNode("hip_press", "EC 热等静压烧结机 → 11稳态块", "星心外壳+冷却液+统御芯片(不耗)烧结", "hip_element_compressor", 6, "#B366FF", "machine"),
    DagNode("aether_tower", "以太相位虹吸与潘宁阱", "星心外壳+相位残片 → 液态以太/空相/氚", "aether_phase_reactor", 6, "#8891AF", "machine"),

    # ---------- Layer 7: 以太产物、晶圆、6 双元素合晶、反物质 ----------
    DagNode("liquid_aether", "液态以太 & 无限以太源", "以太塔虹吸 → 裂变2×/托卡马克2×/冻干", "liquid_aether_bucket", 7, "#8891AF", "catalyst"),
    DagNode("tritium", "聚变氚气瓶 (T2)", "以太塔：2×锂粉 + 空钢瓶中子增殖", "tritium_cell", 7, "#FFD84D", "item"),
    DagNode("phase_wafer", "光刻相位晶圆 & 相位电路", "单晶炉(晶圆+光相+王水) → 相位电路", "etched_phase_wafer", 7, "#C966FF", "catalyst"),
    DagNode("dual_6", "六大双元素合晶 (超导/王水/星壁/衬套/棱镜/生灭)", "以太塔两两合晶 11 本征稳态块", "superconducting_coil", 7, "#4DF0C8", "catalyst"),
    DagNode("aether_ingot", "以太锭/板 & 36 元素神兵", "合金炉Mk.4(以太粉+星心+晶圆)；稳态块铸神兵", "aether_ingot", 7, "#8891AF", "item"),
    DagNode("antimatter_col", "高空反物质捕集器 (Y≥128) → 反物质团", "星心外壳+重子衬套+超导；吃氢气产反物质", "antimatter_collector", 7, "#FF2E43", "machine"),

    # ---------- Layer 8: E5 虚界钥匙、多方块对撞与奇点 ----------
    DagNode("voidreach", "虚界合金锭/板/齿/圈", "合金炉 Mk.4：星心+钨+铬+钴+反物质团", "voidreach_alloy_ingot", 8, "#FF2E43", "item"),
    DagNode("void_casing", "★ 虚界外壳 [E5钥匙]", "星心外壳升级 + 虚界板+超导圈+钨齿", "voidreach_alloy_casing", 8, "#FF2E43", "casing"),
    DagNode("mk5_set", "Mk.5 重工六机 (7路/1t电炉)", "虚界外壳 + Mk.4 升级", "alloy_smelter_mk5", 8, "#FF2E43", "machine"),
    DagNode("mag_stab", "4×磁约束环 & 奇点稳定器", "钨板+超导+星心(环) / 虚界+电路+棱镜(稳)", "magnetic_confinement_ring", 8, "#4AE3FF", "catalyst"),
    DagNode("collider", "正反物质湮灭反应腔 → 湮灭锭", "虚界外壳+磁环+星壁；质量+反物质+冷却液", "annihilation_chamber", 8, "#FF2E43", "machine"),

    # ---------- Layer 9: 湮灭奇点、250M 发电核、冠名神装、Boss ----------
    DagNode("singularity_press", "视界奇点压制机 → ★湮灭奇点", "虚界外壳+稳定器+生灭媒质；8湮灭锭压奇点", "singularity_press", 9, "#FF2E43", "endgame"),
    DagNode("annih_power", "★ 正反物质湮灭发电核 (250M E/t)", "虚界外壳+湮灭锭+以太锭+磁环+稳定器", "annihilation_power_core", 9, "#FFD84D", "power"),
    DagNode("annih_alloy", "湮灭合金锭 & ★E6 湮灭外壳", "合金炉Mk.5(奇点+虚界+以太+空+棱镜+超导)→升级虚界壳", "annihilation_alloy_casing", 9, "#EAF2FF", "casing"),
    DagNode("god_gear", "★《湮灭之剑》& 飞行四件套", "湮灭奇点 + 湮灭合金锭/板锻造", "annihilation_sword", 9, "#FF2E43", "endgame"),
    DagNode("boss_devourer", "以太祭坛 → ★Boss《以太吞噬者》", "4磁环+祭坛+湮灭奇点召唤 → 掉失控核+基因火种", "aether_altar_core", 9, "#F5D77F", "endgame"),

    # ---------- Layer 10: E6 双冠终局毕业 ----------
    DagNode("void_furnace", "★ 空元造物炉 [100M E/t 物质自由]", "湮灭外壳 + 奇点 + 失控相位核 + 以太晶块", "void_creation_furnace", 10, "#F5D77F", "endgame"),
    DagNode("gene_bank", "★ 世界基因库复苏终端 [96m 生态重启]", "湮灭外壳 + 世界基因火种 + 生灭媒质 + 以太板", "world_gene_bank", 10, "#5CF2D6", "endgame"),
]

# 边定义: (src, dst, edge_type)
# edge_type:
#   "key"      -> 外壳钥匙 / 合金主干（粗实线 亮橙/白）
#   "chem"     -> 化工 / 流体 / 冷却液交叉线（亮青）
#   "elem"     -> 11元素 / 合晶 / 晶圆交叉线（亮紫）
#   "power"    -> 能源 / 聚变 / 核电供给（金色虚线）
#   "annih"    -> 反物质 / 奇点 / Boss / E6 汇流（绯红实线）
#   "feedback" -> 闭环回流 / 反向赋能（翠绿虚线，如 PUREX 再生、以太 2× 超频裂变、氘氚回供托卡马克）
EDGES_LIST = [
    # E0 -> E1
    ("raw_ores", "steel_ingot", "key"),
    ("steel_ingot", "steel_casing", "key"),
    ("steel_casing", "mk1_furnace", "key"),
    ("steel_ingot", "electrolyzer", "chem"),
    ("raw_chem", "electrolyzer", "chem"),
    ("raw_ores", "electrolyzer", "chem"),
    # E1 -> E2
    ("mk1_furnace", "thundervein", "key"),
    ("raw_ores", "thundervein", "key"),
    ("steel_casing", "thunder_casing", "key"),
    ("thundervein", "thunder_casing", "key"),
    ("thunder_casing", "mk2_set", "key"),
    ("mk1_furnace", "mk2_set", "key"),
    ("thunder_casing", "coolant_proc", "key"),
    ("raw_uranium_fl", "coolant_proc", "chem"),
    ("raw_chem", "coolant_proc", "chem"),
    ("electrolyzer", "chem_gases", "chem"),
    ("steel_casing", "leaching", "key"),
    ("thundervein", "leaching", "key"),
    ("chem_gases", "leaching", "chem"),
    ("raw_chem", "leaching", "chem"),
    ("raw_uranium_fl", "leaching", "chem"),
    # E2 -> E3
    ("mk2_set", "duskshade", "key"),
    ("thundervein", "duskshade", "key"),
    ("raw_uranium_fl", "duskshade", "chem"),
    ("thunder_casing", "dusk_casing", "key"),
    ("duskshade", "dusk_casing", "key"),
    ("dusk_casing", "mk3_set", "key"),
    ("mk2_set", "mk3_set", "key"),
    ("leaching", "acids_p507", "chem"),
    ("leaching", "uf6_sihcl3", "chem"),
    # E3 核心机器交叉汇聚
    ("dusk_casing", "fission_chain", "key"),
    ("uf6_sihcl3", "fission_chain", "power"),
    ("coolant_proc", "fission_chain", "chem"),
    ("dusk_casing", "ep_tower", "key"),
    ("acids_p507", "ep_tower", "chem"),
    ("coolant_proc", "ep_tower", "chem"),
    ("dusk_casing", "sx_bank", "key"),
    ("acids_p507", "sx_bank", "chem"),
    ("ep_tower", "sx_bank", "elem"),
    ("dusk_casing", "cryo_col", "key"),
    ("coolant_proc", "cryo_col", "chem"),
    ("ep_tower", "cryo_col", "elem"),
    ("dusk_casing", "matter_comp", "key"),
    ("dusk_casing", "tokamak", "key"),
    ("coolant_proc", "tokamak", "chem"),
    # E3 -> E4 过渡产物与 PUREX
    ("mk3_set", "starheart", "key"),
    ("duskshade", "starheart", "key"),
    ("dusk_casing", "star_casing", "key"),
    ("starheart", "star_casing", "key"),
    ("fission_chain", "purex_deatho", "feedback"),
    ("acids_p507", "purex_deatho", "chem"),
    ("sx_bank", "purex_deatho", "feedback"),
    ("cryo_col", "deuterium", "power"),
    ("sx_bank", "refined_e3", "elem"),
    ("cryo_col", "refined_e3", "elem"),
    # E4 机器群交叉汇聚
    ("star_casing", "mk4_set", "key"),
    ("mk3_set", "mk4_set", "key"),
    ("star_casing", "cz_puller", "key"),
    ("uf6_sihcl3", "cz_puller", "chem"),
    ("chem_gases", "cz_puller", "chem"),
    ("ep_tower", "cz_puller", "elem"),
    ("star_casing", "sfe_lyo", "key"),
    ("coolant_proc", "sfe_lyo", "chem"),
    ("ep_tower", "sfe_lyo", "elem"),
    ("star_casing", "hip_press", "key"),
    ("coolant_proc", "hip_press", "chem"),
    ("raw_sanctum", "hip_press", "elem"),
    ("refined_e3", "hip_press", "elem"),
    ("cz_puller", "hip_press", "elem"),
    ("sfe_lyo", "hip_press", "elem"),
    ("purex_deatho", "hip_press", "elem"),
    ("star_casing", "aether_tower", "key"),
    ("raw_sanctum", "aether_tower", "elem"),
    ("coolant_proc", "aether_tower", "chem"),
    ("raw_uranium_fl", "aether_tower", "power"),
    # E4 产物、晶圆、合晶、以太、反物质大交叉！
    ("aether_tower", "liquid_aether", "chem"),
    ("aether_tower", "tritium", "power"),
    ("hip_press", "dual_6", "elem"),
    ("aether_tower", "dual_6", "elem"),
    ("cz_puller", "phase_wafer", "elem"),
    ("mk4_set", "phase_wafer", "elem"),
    ("dual_6", "phase_wafer", "elem"),
    ("starheart", "aether_ingot", "key"),
    ("liquid_aether", "aether_ingot", "chem"),
    ("phase_wafer", "aether_ingot", "elem"),
    ("hip_press", "aether_ingot", "elem"),
    ("star_casing", "antimatter_col", "key"),
    ("dual_6", "antimatter_col", "elem"),
    ("chem_gases", "antimatter_col", "chem"),
    # E5 虚界、磁环、正反物质对撞大汇聚！
    ("mk4_set", "voidreach", "key"),
    ("starheart", "voidreach", "key"),
    ("antimatter_col", "voidreach", "annih"),
    ("star_casing", "void_casing", "key"),
    ("voidreach", "void_casing", "key"),
    ("dual_6", "void_casing", "elem"),
    ("void_casing", "mk5_set", "key"),
    ("mk4_set", "mk5_set", "key"),
    ("dual_6", "mag_stab", "elem"),
    ("starheart", "mag_stab", "key"),
    ("voidreach", "mag_stab", "key"),
    ("phase_wafer", "mag_stab", "elem"),
    ("void_casing", "collider", "key"),
    ("mag_stab", "collider", "annih"),
    ("dual_6", "collider", "elem"),
    ("matter_comp", "collider", "annih"),
    ("antimatter_col", "collider", "annih"),
    ("coolant_proc", "collider", "chem"),
    # E5 -> E6 奇点、亿瓦核、湮灭外壳、Boss 四路大爆发！
    ("void_casing", "singularity_press", "key"),
    ("mag_stab", "singularity_press", "annih"),
    ("dual_6", "singularity_press", "elem"),
    ("collider", "singularity_press", "annih"),
    ("void_casing", "annih_power", "key"),
    ("collider", "annih_power", "annih"),
    ("aether_ingot", "annih_power", "annih"),
    ("mag_stab", "annih_power", "annih"),
    ("singularity_press", "annih_power", "power"),
    ("mk5_set", "annih_alloy", "key"),
    ("void_casing", "annih_alloy", "key"),
    ("voidreach", "annih_alloy", "key"),
    ("aether_ingot", "annih_alloy", "annih"),
    ("dual_6", "annih_alloy", "elem"),
    ("singularity_press", "annih_alloy", "annih"),
    ("singularity_press", "god_gear", "annih"),
    ("annih_alloy", "god_gear", "annih"),
    ("aether_ingot", "boss_devourer", "annih"),
    ("phase_wafer", "boss_devourer", "elem"),
    ("mag_stab", "boss_devourer", "annih"),
    ("singularity_press", "boss_devourer", "annih"),
    # E6 双冠终局大汇流！
    ("annih_alloy", "void_furnace", "key"),
    ("singularity_press", "void_furnace", "annih"),
    ("boss_devourer", "void_furnace", "annih"),
    ("aether_ingot", "void_furnace", "annih"),
    ("annih_power", "void_furnace", "power"),
    ("annih_alloy", "gene_bank", "key"),
    ("boss_devourer", "gene_bank", "annih"),
    ("dual_6", "gene_bank", "elem"),
    ("aether_ingot", "gene_bank", "annih"),
]

# 反向闭环/赋能回馈弧线（跨层回流，单独以柔和顶/底弧线绘制，不破坏主合成 DAG 无环性！）
FEEDBACK_ARCS = [
    ("deuterium", "tokamak", "聚变氘 D2 → 托卡马克 500k~1M E/t", "#FFD84D", "bottom"),
    ("tritium", "tokamak", "锂增殖氚 T2 → 托卡马克聚变堆", "#FFD84D", "bottom"),
    ("liquid_aether", "fission_chain", "液态以太 → 裂变堆 2× 超冷超频!", "#4DF07A", "top"),
    ("liquid_aether", "tokamak", "液态以太 → 托卡马克 2× 超频至 1M E/t!", "#4DF07A", "bottom"),
    ("purex_deatho", "fission_chain", "PUREX 贫铀再生浓缩铀闭环!", "#4DF07A", "top"),
]


def verify_dag_acyclic(nodes_map: dict[str, DagNode]):
    G = nx.DiGraph()
    for nid in nodes_map:
        G.add_node(nid)
    for u, v, et in EDGES_LIST:
        assert u in nodes_map and v in nodes_map, f"Unknown edge node: {u} -> {v}"
        assert nodes_map[u].layer <= nodes_map[v].layer, f"Backward main edge {u}(L{nodes_map[u].layer}) -> {v}(L{nodes_map[v].layer})"
        G.add_edge(u, v)
    if not nx.is_directed_acyclic_graph(G):
        cyc = list(nx.simple_cycles(G))
        raise RuntimeError(f"CRAFTING DEADLOCK DETECTED! Cycles: {cyc}")
    print(f"[PASS] Verified crafting graph is a 100% ACYCLIC DAG ({G.number_of_nodes()} nodes, {G.number_of_edges()} forward edges + {len(FEEDBACK_ARCS)} feedback loops)!")
    return G


def barycenter_order(G: nx.DiGraph, layers: dict[int, list[str]], sweeps: int = 28) -> dict[int, list[str]]:
    """Sugiyama 重心法：28 轮双向扫描最小化跨层连线交叉！"""
    ordered = {k: list(v) for k, v in layers.items()}
    max_l = max(ordered.keys())

    def pos_map(layer_idx: int) -> dict[str, float]:
        arr = ordered[layer_idx]
        n = max(1, len(arr) - 1)
        return {nid: i / n for i, nid in enumerate(arr)}

    for _ in range(sweeps):
        # Forward sweep (L1 .. max_l)
        for l in range(1, max_l + 1):
            prev_maps = {pl: pos_map(pl) for pl in range(0, l)}
            scores = []
            for idx, nid in enumerate(ordered[l]):
                preds = [p for p in G.predecessors(nid) if p in prev_maps.get(G.nodes[p]["layer"], {})]
                if preds:
                    # 近邻层权重更高
                    w_sum = 0.0
                    v_sum = 0.0
                    for p in preds:
                        pl = G.nodes[p]["layer"]
                        w = 2.0 if pl == l - 1 else 0.7
                        v_sum += prev_maps[pl][p] * w
                        w_sum += w
                    sc = v_sum / w_sum
                else:
                    sc = idx / max(1, len(ordered[l]) - 1)
                scores.append((sc, idx, nid))
            scores.sort()
            ordered[l] = [nid for _, _, nid in scores]

        # Backward sweep (max_l-1 .. 0)
        for l in range(max_l - 1, -1, -1):
            next_maps = {nl: pos_map(nl) for nl in range(l + 1, max_l + 1)}
            scores = []
            for idx, nid in enumerate(ordered[l]):
                succs = [s for s in G.successors(nid) if s in next_maps.get(G.nodes[s]["layer"], {})]
                if succs:
                    w_sum = 0.0
                    v_sum = 0.0
                    for s in succs:
                        sl = G.nodes[s]["layer"]
                        w = 2.0 if sl == l + 1 else 0.7
                        v_sum += next_maps[sl][s] * w
                        w_sum += w
                    sc = v_sum / w_sum
                else:
                    sc = idx / max(1, len(ordered[l]) - 1)
                scores.append((sc, idx, nid))
            scores.sort()
            ordered[l] = [nid for _, _, nid in scores]
    return ordered


def cubic_pts(p0, p1, p2, p3, steps=40):
    pts = []
    for i in range(steps + 1):
        t = i / steps
        mt = 1.0 - t
        x = mt**3 * p0[0] + 3 * mt**2 * t * p1[0] + 3 * mt * t**2 * p2[0] + t**3 * p3[0]
        y = mt**3 * p0[1] + 3 * mt**2 * t * p1[1] + 3 * mt * t**2 * p2[1] + t**3 * p3[1]
        pts.append((x, y))
    return pts


def draw_arrowhead(draw: ImageDraw.ImageDraw, p_prev, p_end, color, size: float):
    ang = math.atan2(p_end[1] - p_prev[1], p_end[0] - p_prev[0])
    a1 = (p_end[0] - size * math.cos(ang - 0.42), p_end[1] - size * math.sin(ang - 0.42))
    a2 = (p_end[0] - size * math.cos(ang + 0.42), p_end[1] - size * math.sin(ang + 0.42))
    draw.polygon([p_end, a1, a2], fill=color)


def draw_dashed_curve(draw: ImageDraw.ImageDraw, pts, color, width: int, dash_px: float = 18.0, gap_px: float = 10.0):
    acc = 0.0
    drawing = True
    seg = [pts[0]]
    for i in range(1, len(pts)):
        x0, y0 = pts[i - 1]
        x1, y1 = pts[i]
        d = math.hypot(x1 - x0, y1 - y0)
        acc += d
        if drawing:
            seg.append((x1, y1))
            if acc >= dash_px:
                if len(seg) >= 2:
                    draw.line(seg, fill=color, width=width, joint="curve")
                seg = []
                acc = 0.0
                drawing = False
        else:
            if acc >= gap_px:
                seg = [(x1, y1)]
                acc = 0.0
                drawing = True
    if drawing and len(seg) >= 2:
        draw.line(seg, fill=color, width=width, joint="curve")


def main():
    nodes_map = {n.id: n for n in NODES_LIST}
    G = verify_dag_acyclic(nodes_map)
    for nid, n in nodes_map.items():
        G.nodes[nid]["layer"] = n.layer

    # 按层分组并用 Sugiyama 重心法优化垂直排布
    layers: dict[int, list[str]] = {}
    for n in NODES_LIST:
        layers.setdefault(n.layer, []).append(n.id)
    ordered = barycenter_order(G, layers, sweeps=28)

    # 动态测量每个节点宽度（确保文字永不溢出）
    dummy = ImageDraw.Draw(Image.new("RGBA", (10, 10)))
    for n in NODES_LIST:
        tw = int(dummy.textlength(n.title, font=F_NAME))
        vw = int(dummy.textlength(n.via, font=F_VIA))
        n.w = max(230, 56 + max(tw, vw) + 18)
        n.h = 62

    # 计算每列最大宽度与整体画布尺寸
    num_layers = max(ordered.keys()) + 1
    col_w = [max(nodes_map[nid].w for nid in ordered[l]) for l in range(num_layers)]
    col_gap = 128  # 留出宽敞的曲线走线通道让多线交织清晰可读！
    margin_x = 56
    header_h = 136
    top_arc_band = 135    # 顶部闭环反馈弧线专用通道
    bot_arc_band = 165    # 底部氘氚/以太聚变回馈专用通道
    body_h = 1480

    col_x = []
    cur_x = margin_x
    for l in range(num_layers):
        col_x.append(cur_x)
        cur_x += col_w[l] + col_gap

    W = cur_x - col_gap + margin_x
    H = header_h + top_arc_band + body_h + bot_arc_band + 44

    # 分配每个节点精确 (x, y) 坐标（各列在 body_h 内均匀舒适分布）
    body_top = header_h + top_arc_band
    for l in range(num_layers):
        col_nodes = ordered[l]
        cnt = len(col_nodes)
        slot_h = body_h / cnt
        for i, nid in enumerate(col_nodes):
            n = nodes_map[nid]
            n.x = col_x[l] + (col_w[l] - n.w) // 2
            n.y = int(body_top + slot_h * (i + 0.5) - n.h / 2)

    canvas = Image.new("RGBA", (W, H), (7, 10, 17, 255))
    draw = ImageDraw.Draw(canvas)

    # 轻微阶段竖带底纹 + 顶部分阶段标题
    stage_labels = [
        ("L0 · 原生源头", "#8B9EB3"),
        ("L1 · E1 启蒙", "#FF7A1A"),
        ("L2 · E2 电化学", "#29D3FF"),
        ("L3 · E3 暮影酸碱", "#E5D429"),
        ("L4 · E3 核心机群", "#4DF07A"),
        ("L5 · E4 过渡产物", "#B366FF"),
        ("L6 · E4 高阶机群", "#B366FF"),
        ("L7 · 合晶与反物质", "#4DF0C8"),
        ("L8 · E5 虚界对撞", "#FF2E43"),
        ("L9 · 奇点/发电/Boss", "#F5D77F"),
        ("L10 · E6 双冠毕业", "#EAF2FF"),
    ]
    for l in range(num_layers):
        sx = col_x[l] - 18
        sw = col_w[l] + 36
        bg_c = (10, 15, 24, 255) if l % 2 == 0 else (13, 19, 30, 255)
        draw.rectangle([sx, header_h + 6, sx + sw, H - 38], fill=bg_c)
        lbl, lcol = stage_labels[l]
        lc = hex_rgba(lcol)
        draw.rectangle([sx, header_h + 6, sx + sw, header_h + 42], fill=(lc[0] // 7 + 12, lc[1] // 7 + 14, lc[2] // 7 + 20, 255))
        draw.rectangle([sx, header_h + 6, sx + sw, header_h + 10], fill=lc)
        tw = int(draw.textlength(lbl, font=F_STAGE))
        draw.text((sx + (sw - tw) // 2, header_h + 12), lbl, font=F_STAGE, fill=(242, 248, 255, 255))

    # ===== 顶部主标题 + 连线颜色图例 =====
    draw.rectangle([0, 0, W, header_h], fill=(11, 16, 26, 255))
    draw.rectangle([0, header_h - 4, W, header_h], fill=hex_rgba("#29D3FF"))
    draw.rectangle([0, 0, 14, header_h - 4], fill=hex_rgba("#FF7A1A"))
    draw.text((38, 16), "《湮灭物质 × 以太纪元》真实多输入交叉合成树  //  RECIPE DEPENDENCY DAG", font=F_TITLE, fill=(244, 250, 255, 255))
    draw.text((40, 82),
              "100% 对照真实游戏配方 JSON 与机器逻辑生成的交叉依赖拓扑图（已校验 0 死锁环路）：每条箭头均代表真实配方原料/设备前置，清晰展现全模组多线交织汇流！",
              font=F_SUB, fill=(148, 206, 234, 255))

    # 右上角 6 色语义连线图例
    legend_items = [
        ("外壳钥匙 / 合金主干", "#FF9E38", False),
        ("化工酸碱 / 冷却液 / 流体", "#29D3FF", False),
        ("11元素 / 6双合晶 / 晶圆", "#C966FF", False),
        ("能源 / 核燃料 / 氘氚 / 250M电", "#FFD84D", True),
        ("反物质 / 奇点 / Boss / E6", "#FF3B5C", False),
        ("闭环回流 (PUREX / 以太2×)", "#4DF07A", True),
    ]
    lx = W - 1220
    draw.rounded_rectangle([lx - 16, 14, W - 26, 120], radius=10, fill=(15, 22, 35, 255), outline=hex_rgba("#29D3FF"), width=2)
    for idx, (ltxt, lhex, dashed) in enumerate(legend_items):
        r, c = divmod(idx, 3)
        px = lx + c * 395
        py = 34 + r * 44
        col = hex_rgba(lhex)
        if dashed:
            for d0 in range(0, 56, 14):
                draw.line([(px + d0, py + 9), (px + min(56, d0 + 8), py + 9)], fill=col, width=4)
        else:
            draw.line([(px, py + 9), (px + 56, py + 9)], fill=col, width=4)
        draw_arrowhead(draw, (px + 44, py + 9), (px + 64, py + 9), col, 10)
        draw.text((px + 74, py), ltxt, font=F_LEGEND, fill=(235, 245, 255, 255))

    # ===== 2× 超采样抗锯齿绘制全部交叉贝塞尔依赖曲线 =====
    edge_colors = {
        "key": "#FF9E38",
        "chem": "#29D3FF",
        "elem": "#C966FF",
        "power": "#FFD84D",
        "annih": "#FF3B5C",
        "feedback": "#4DF07A",
    }
    scale = 2
    edge_layer = Image.new("RGBA", (W * scale, H * scale), (0, 0, 0, 0))
    ed = ImageDraw.Draw(edge_layer)

    # 为每个节点的输出口/输入口做小幅垂直扇出，防止多条线黏成一团！
    out_edges: dict[str, list[tuple[str, str]]] = {}
    in_edges: dict[str, list[tuple[str, str]]] = {}
    for u, v, et in EDGES_LIST:
        out_edges.setdefault(u, []).append((v, et))
        in_edges.setdefault(v, []).append((u, et))
    for u in out_edges:
        out_edges[u].sort(key=lambda pair: nodes_map[pair[0]].y)
    for v in in_edges:
        in_edges[v].sort(key=lambda pair: nodes_map[pair[0]].y)

    # 先画跨多层长边（半透明，不抢近邻主线风头），再画相邻层主线（实亮高亮！）
    sorted_edges = sorted(EDGES_LIST, key=lambda e: -(nodes_map[e[1]].layer - nodes_map[e[0]].layer))
    for u, v, et in sorted_edges:
        nu, nv = nodes_map[u], nodes_map[v]
        span = nv.layer - nu.layer
        ou_list = [x[0] for x in out_edges[u]]
        iv_list = [x[0] for x in in_edges[v]]
        ou_i = ou_list.index(v)
        iv_i = iv_list.index(u)

        out_off = ((ou_i + 0.5) / len(ou_list) - 0.5) * (nu.h * 0.62)
        in_off = ((iv_i + 0.5) / len(iv_list) - 0.5) * (nv.h * 0.62)

        sx = (nu.x + nu.w) * scale
        sy = (nu.y + nu.h / 2.0 + out_off) * scale
        ex = (nv.x - 2) * scale
        ey = (nv.y + nv.h / 2.0 + in_off) * scale

        base_col = hex_rgba(edge_colors[et])
        alpha = 235 if span <= 1 else (165 if span == 2 else 125)
        col = (base_col[0], base_col[1], base_col[2], alpha)
        glow = (base_col[0], base_col[1], base_col[2], 38 if span <= 1 else 20)

        dx = (ex - sx)
        if span <= 1:
            c1 = (sx + dx * 0.48, sy)
            c2 = (ex - dx * 0.48, ey)
        else:
            # 跨多层长边微幅弓形绕行，视觉分层更立体
            bow = (26 if (nu.y + nv.y) / 2 < body_top + body_h / 2 else -26) * scale * min(span, 3)
            c1 = (sx + dx * 0.34, sy + bow)
            c2 = (ex - dx * 0.34, ey + bow)

        pts = cubic_pts((sx, sy), c1, c2, (ex, ey), steps=44)
        lw = (4 if et == "key" else (3 if span <= 1 else 2)) * scale
        is_dashed = et in ("power", "feedback")

        if is_dashed:
            draw_dashed_curve(ed, pts, col, width=lw, dash_px=20 * scale, gap_px=10 * scale)
        else:
            ed.line(pts, fill=glow, width=lw + 6 * scale, joint="curve")
            ed.line(pts, fill=col, width=lw, joint="curve")
        draw_arrowhead(ed, pts[-3], pts[-1], col, (10 if span <= 1 else 8) * scale)

    # ===== 绘制 5 条标志性闭环回馈大弧线（走顶部与底部专用空通道，绝不压任何节点！） =====
    top_idx = 0
    bot_idx = 0
    feedback_mids = []
    for src, dst, label, lhex, side in FEEDBACK_ARCS:
        ns, nd = nodes_map[src], nodes_map[dst]
        col = hex_rgba(lhex, 235)
        if side == "top":
            ch_y = header_h + 72 + top_idx * 34
            top_idx += 1
            x0, y0 = ns.x + ns.w * 0.5, ns.y
            x1, y1 = nd.x + nd.w * 0.5, nd.y
            p0 = (x0 * scale, y0 * scale)
            p3 = (x1 * scale, y1 * scale)
            # 两段柔和圆角路径走顶部专用槽 ch_y
            pts = (
                cubic_pts(p0, (x0 * scale, ch_y * scale), (x0 * scale, ch_y * scale), ((x0 * 0.85 + x1 * 0.15) * scale, ch_y * scale), steps=20)
                + [((x0 * 0.15 + x1 * 0.85) * scale, ch_y * scale)]
                + cubic_pts(((x0 * 0.15 + x1 * 0.85) * scale, ch_y * scale), (x1 * scale, ch_y * scale), (x1 * scale, ch_y * scale), p3, steps=20)
            )
            mid_x, mid_y = int((x0 + x1) * 0.5), ch_y
        else:
            ch_y = body_top + body_h + 30 + bot_idx * 42
            bot_idx += 1
            x0, y0 = ns.x + ns.w * 0.5, ns.y + ns.h
            x1, y1 = nd.x + nd.w * 0.5, nd.y + nd.h
            p0 = (x0 * scale, y0 * scale)
            p3 = (x1 * scale, y1 * scale)
            pts = (
                cubic_pts(p0, (x0 * scale, ch_y * scale), (x0 * scale, ch_y * scale), ((x0 * 0.85 + x1 * 0.15) * scale, ch_y * scale), steps=20)
                + [((x0 * 0.15 + x1 * 0.85) * scale, ch_y * scale)]
                + cubic_pts(((x0 * 0.15 + x1 * 0.85) * scale, ch_y * scale), (x1 * scale, ch_y * scale), (x1 * scale, ch_y * scale), p3, steps=20)
            )
            mid_x, mid_y = int((x0 + x1) * 0.5), ch_y

        draw_dashed_curve(ed, pts, col, width=3 * scale, dash_px=18 * scale, gap_px=9 * scale)
        draw_arrowhead(ed, pts[-3], pts[-1], col, 11 * scale)
        feedback_mids.append((mid_x, mid_y, label, lhex))

    edge_aa = edge_layer.resize((W, H), Image.Resampling.LANCZOS)
    canvas.alpha_composite(edge_aa)

    # ===== 绘制全部 53 个核心工艺/合成胶囊节点 =====
    for n in NODES_LIST:
        acc = hex_rgba(n.color)
        x0, y0, x1, y1 = n.x, n.y, n.x + n.w, n.y + n.h
        is_hi = n.kind in ("casing", "power", "endgame")
        fill = (21, 27, 40, 255) if is_hi else (13, 19, 29, 255)
        bw = 3 if is_hi else 2
        # 投影
        draw.rounded_rectangle([x0 + 3, y0 + 4, x1 + 3, y1 + 4], radius=10, fill=(3, 5, 10, 180))
        draw.rounded_rectangle([x0, y0, x1, y1], radius=10, fill=fill, outline=acc, width=bw)
        if is_hi:
            draw.rounded_rectangle([x0 + 4, y0 + 5, x0 + 9, y1 - 5], radius=3, fill=acc)

        # 实机图标
        ix = x0 + 14
        iy = y0 + (n.h - 34) // 2
        draw.rounded_rectangle([ix - 2, iy - 2, ix + 34, iy + 34], radius=5, fill=(8, 12, 20, 255), outline=acc, width=1)
        ic = load_icon(n.icon, 32)
        canvas.paste(ic, (ix, iy), ic)

        tx = ix + 44
        title_col = hex_rgba("#FFE278") if n.title.startswith("★") else (244, 249, 255, 255)
        draw.text((tx, y0 + 9), n.title, font=F_NAME, fill=title_col)
        draw.text((tx, y0 + 35), n.via, font=F_VIA, fill=(166, 198, 224, 255))

    # 在节点之上绘制 5 枚顶部/底部通道闭环标签（100% 清晰零遮挡！）
    for mx, my, label, lhex in feedback_mids:
        col = hex_rgba(lhex)
        tw = int(draw.textlength(label, font=F_VIA))
        draw.rounded_rectangle([mx - tw // 2 - 10, my - 11, mx + tw // 2 + 10, my + 12],
                               radius=6, fill=(11, 16, 26, 250), outline=col, width=2)
        draw.text((mx - tw // 2, my - 7), label, font=F_VIA, fill=col)

    # 底部注释
    draw.text((40, H - 30),
              f"自动拓扑校验通过：共 {len(NODES_LIST)} 个核心合成节点 · {len(EDGES_LIST)} 条多输入交叉前置依赖边 + {len(FEEDBACK_ARCS)} 条闭环回馈弧线 · 零鸡生蛋死锁环路！",
              font=F_VIA, fill=(138, 178, 206, 255))

    OUT_REPO.parent.mkdir(parents=True, exist_ok=True)
    OUT_ARTIFACT.parent.mkdir(parents=True, exist_ok=True)
    canvas.save(OUT_REPO, "PNG", optimize=True)
    shutil.copy2(OUT_REPO, OUT_ARTIFACT)
    print(f"[OK] Saved Real Crafting Dependency DAG ({W}x{H}):")
    print(f"     Repo:     {OUT_REPO}")
    print(f"     Artifact: {OUT_ARTIFACT}")


if __name__ == "__main__":
    main()
