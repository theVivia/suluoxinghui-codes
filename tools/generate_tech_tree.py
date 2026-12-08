#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Unified Tech Tree Data & Developer Line-by-Line Process Chain Manual Generator (v6.2)
-------------------------------------------------------------------------------------
Generates BOTH:
  1. `src/main/resources/assets/annihilation/ui/tech_tree.json`
     — Consumed by in-game `UegTechTreeScreen.java` (with per-node step-by-step `chains`
       so players see concrete `A ─(机器)→ B ─(机器)→ C` chains instead of vague summaries);
  2. `docs/tech-tree/index.html`
     — Developer-oriented, zero-dependency, offline-ready complete process-chain reference:
       * Shows ALL details directly (no fog-of-war hiding on the developer web manual);
       * Organized line-by-line (`一条一条`):
         `原矿 ─(粉碎机)→ 矿粉 ─(电炉)→ 金属锭 ─(合成)→ 金属块 ─(压板机)→ 金属板`
       * Includes every major E0-E6 chain + auto-extracted table of ALL 1017+ real JSON
         recipes with clickable upstream/downstream dependency inspector + 55-reaction matrix.

Strict font rule: open-source Noto Sans SC / Source Han Sans SC / sans-serif ONLY (no commercial fonts).
"""
from __future__ import annotations

import base64
import io
import json
import pathlib
import re
from typing import Any
from PIL import Image

ROOT = pathlib.Path(__file__).resolve().parents[1]
RES_ASSETS = ROOT / "src" / "main" / "resources" / "assets" / "annihilation"
GEN_ASSETS = ROOT / "src" / "main" / "generated" / "assets" / "annihilation"
RES_DATA = ROOT / "src" / "main" / "resources" / "data" / "annihilation"
GEN_DATA = ROOT / "src" / "main" / "generated" / "data" / "annihilation"
ADV_DIR = RES_DATA / "advancement" / "aether"

OUT_JSON = RES_ASSETS / "ui" / "tech_tree.json"
OUT_HTML = ROOT / "docs" / "tech-tree" / "index.html"

CANONICAL_ELEMENTS = [
    {"id": "pyro", "zh": "火", "en": "Pyro", "era": 3, "route": "湿法酸浸 + P507 逆流萃取", "color": "#FF3000", "dim": "主世界"},
    {"id": "cryo", "zh": "冰", "en": "Cryo", "era": 3, "route": "林德双塔深冷精馏", "color": "#C8FFFD", "dim": "主世界"},
    {"id": "hydro", "zh": "水", "en": "Hydro", "era": 3, "route": "林德双塔深冷精馏", "color": "#3151DB", "dim": "主世界"},
    {"id": "electro", "zh": "雷", "en": "Electro", "era": 3, "route": "湿法酸浸 + P507 逆流萃取", "color": "#DE00FF", "dim": "主世界"},
    {"id": "anemo", "zh": "风", "en": "Anemo", "era": 4, "route": "林德双塔深冷精馏", "color": "#B2FFEA", "dim": "主世界"},
    {"id": "geo", "zh": "地", "en": "Geo", "era": 4, "route": "湿法酸浸 + P507 逆流萃取", "color": "#FFDE00", "dim": "核废土旧世"},
    {"id": "dendro", "zh": "木", "en": "Dendro", "era": 4, "route": "-80°C 超临界真空冻干（热敏严禁进电炉）", "color": "#416B22", "dim": "主世界"},
    {"id": "optico", "zh": "光", "en": "Optico", "era": 4, "route": "柴氏单晶拉制炉", "color": "#FFFFFF", "dim": "以太彼岸"},
    {"id": "birtho", "zh": "生", "en": "Birtho", "era": 5, "route": "-80°C 超临界真空冻干（热敏严禁进电炉）", "color": "#65FF70", "dim": "主世界"},
    {"id": "deatho", "zh": "凋", "en": "Deatho", "era": 5, "route": "-80°C 超临界真空冻干（热敏严禁进电炉）", "color": "#A88A76", "dim": "核废土旧世"},
    {"id": "voido", "zh": "空", "en": "Voido", "era": 5, "route": "潘宁超导电磁离子阱", "color": "#B8BEDB", "dim": "以太彼岸"},
]

ERAS = [
    {"era": 0, "code": "E0", "name": "休眠苏醒", "subtitle": "开局算力终端与手工冶金", "color": "#94A3B8"},
    {"era": 1, "code": "E1", "name": "重工重启", "subtitle": "钢外壳、燃炉产能机与 Mk.I 六机", "color": "#38BDF8"},
    {"era": 2, "code": "E2", "name": "雷纹与核废土", "subtitle": "雷纹外壳、氯碱制酸、冷却液与废土折跃", "color": "#F59E0B"},
    {"era": 3, "code": "E3", "name": "暮影与裂变", "subtitle": "暮影外壳、核裂变电站、EP 捕集与分研院", "color": "#34D399"},
    {"era": 4, "code": "E4", "name": "恒星与彼岸", "subtitle": "星核外壳、托卡马克聚变、单晶硅与以太彼岸", "color": "#A78BFA"},
    {"era": 5, "code": "E5", "name": "虚界奇点", "subtitle": "虚界外壳、反物质对撞、奇点与星港决战", "color": "#F472B6"},
    {"era": 6, "code": "E6", "name": "湮灭双冠", "subtitle": "湮灭外壳、湮灭神装、空元造物炉与双环复原", "color": "#FDE047"},
]

TRACKS = [
    {"id": "industry", "name": "工业与合金阶梯", "color": "#38D4F8"},
    {"id": "energy", "name": "能源、化工与核聚变", "color": "#F5B841"},
    {"id": "element", "name": "11 平等元素与魔导神兵", "color": "#5CE89A"},
    {"id": "explore", "name": "跨维折跃、巨构与终局", "color": "#B57CFF"},
]

NODE_SPECS: list[tuple[str, int, str, float, float, list[str] | None, str, dict[str, Any] | None]] = [
    # ---- E0 ----
    ("e0_terminal", 0, "industry", 0.0, 0.5, [], "放置算力终端并投入启动光盘零耗能解锁 E1",
     {"title": "UEG 数据衍化算力终端", "description": "放置【UEG 数据衍化算力终端】投入【休眠舱启动光盘】零耗能破译 E1 蓝图；用铁锭制锻造锤/锉刀/钳子手工处理全 12 种基础金属与钢。",
      "icon": "annihilation:data_research_terminal", "frame": "goal"}),
    ("ueg_architecture", 0, "explore", 0.0, 6.2, ["e0_terminal"], "使用切石机批量加工 136 种 UEG 科幻建筑与 3D 内饰",
     {"title": "UEG 136 种科幻建筑与内饰", "description": "切石机加工暗钛装甲、微晶白瓷、氧化铜桁架、11 元素徽章砖与 3D 家具。",
      "icon": "annihilation:ueg_element_orrery", "frame": "task"}),

    # ---- E1 ----
    ("root", 1, "industry", 1.2, 0.5, ["e0_terminal"], "锻造第一块钢外壳，正式步入 E1 重工业纪元", None),
    ("e1_power", 1, "energy", 1.2, 2.2, ["root"], "搭建燃炉产能机与导能管网，输出第一束工业能流", None),
    ("ueg_wire_grid", 1, "energy", 2.2, 2.8, ["e1_power"], "架设 19 种线圈物理导线、中继塔、12m 无线供能桩与充能底座",
     {"title": "架空输能能网与无线供能桩", "description": "拉线卷轴消耗 19 种线圈架设物理悬链导线（18~64m，8k~500M E/t），配合中继塔（纯有线）、12m 无线供能桩与充能底座供能。",
      "icon": "annihilation:ueg_wireless_power_hub", "frame": "goal"}),
    ("cat_upgrades", 1, "industry", 2.2, 1.3, ["e1_power"], "在终端 CAT 槽依次安装 Mk.I~Mk.IV 算力配件以解锁 E2~E6 纪元",
     {"title": "算力配件 Mk.I ~ Mk.IV", "description": "制造并插入算力终端 CAT 槽，逐阶破译 E2~E6 纪元蓝图。",
      "icon": "annihilation:compute_module_t1", "frame": "goal"}),

    # ---- E2 ----
    ("e2_key", 2, "industry", 3.0, 0.5, ["e1_power", "cat_upgrades"], "合成雷纹合金外壳，解锁 E2 化工与核能设备", None),
    ("chlor_alkali", 2, "energy", 3.9, 1.9, ["e2_key"], "建造工业电解槽，打通氯碱与霍尔炼铝工艺线", None),
    ("coolant_loop", 2, "energy", 3.9, 2.9, ["e2_key"], "建造冷却液加工器，建立氟化冷却循环", None),
    ("acid_leaching", 2, "energy", 4.8, 1.9, ["chlor_alkali"], "建造湿法制酸釜与酸浸反应釜，量产浓硫酸与氢氟酸", None),
    ("wasteland_gate", 2, "explore", 3.2, 6.2, ["e2_key"], "建造旧世焦土折跃门，前往核废土采集 3× 富矿并探索 地/凋 分研院",
     {"title": "旧世焦土折跃门（核废土）", "description": "折跃至【核废土旧世】(E2-E3)：3× 铀/钨/钴/萤石富矿带，坐落 地/凋 两座 169×159 超级分研院。",
      "icon": "annihilation:wasteland_gate_controller", "frame": "goal"}),
    ("hunt_pyroclast", 2, "explore", 4.3, 6.8, ["wasteland_gate"], "在核废土讨伐熔核锻造傀儡获取硫与矿渣", None),

    # ---- E3 ----
    ("e3_key", 3, "industry", 5.6, 0.5, ["acid_leaching"], "合成暮影合金外壳，跨入 E3 核能与元素分离时代", None),
    ("matter_comp", 3, "industry", 6.5, 0.0, ["e3_key"], "建造重子物质压缩机，压缩钨锭制物质团", None),
    ("fission_online", 3, "energy", 5.8, 2.5, ["e3_key", "coolant_loop"], "建造核裂变反应堆多方块电站并安全点火", None),
    ("purex_cycle", 3, "energy", 6.8, 2.1, ["fission_online"], "乏燃料棒酸浸 + 逆流萃取，再生浓缩铀与凋相原料", None),
    ("hunt_wraith", 3, "explore", 5.8, 7.2, ["fission_online", "wasteland_gate"], "清理核废土或辐射区的衰变辐射畸变体", None),
    ("ep_capture", 3, "element", 5.8, 4.2, ["e3_key"], "建造 EP 环境多相捕集塔平等抽取 11 元素", None),
    ("sx_line", 3, "element", 6.8, 3.6, ["ep_capture"], "搭建湿法 P507 逆流萃取线精炼 火/雷/地", None),
    ("cryo_line", 3, "energy", 6.8, 3.0, ["ep_capture"], "建造深冷精馏塔分离 冰/水/风 与聚变氘", None),
    ("institute_monument", 3, "explore", 5.5, 5.7, ["ep_capture"], "探索 11 座唯一 169×159 超级分研院（85% EP 特富集场）",
     {"title": "11 座唯一超级分研院与博物馆", "description": "主世界 7 座 + 核废土 2 座 + 以太彼岸 2 座，每座风格独立且内置 85% 元素特富集锚点、博物馆与金库。",
      "icon": "annihilation:sanctum_core_pyro", "frame": "goal"}),
    ("sanctum_discovery", 3, "explore", 6.5, 5.7, ["institute_monument"], "攻略分研院获取对应元素统御定标芯片", None),
    ("hunt_guardian", 3, "explore", 7.4, 5.4, ["sanctum_discovery"], "击败 950 HP 双阶段圣所守卫者收获相位残片", None),
    ("lore_collector", 3, "explore", 7.4, 6.2, ["sanctum_discovery"], "集齐 #01~#08 黄金纪元黑匣子日志芯片", None),
    ("hunt_phase_jelly", 3, "explore", 6.7, 6.9, ["ep_capture"], "在高空/彼岸讨伐相位织网水母收集风相与残片", None),

    # ---- E4 ----
    ("e4_key", 4, "industry", 7.6, 0.5, ["e3_key"], "合成星核合金外壳，解锁 E4 聚变、单晶硅与以太彼岸", None),
    ("cz_wafer", 4, "industry", 8.5, 0.0, ["e4_key"], "建造单晶拉制炉制备 9N 单晶硅与光相晶体", None),
    ("antimatter_sky", 4, "industry", 8.5, 1.0, ["e4_key"], "在 Y≥128 高空露天架设反物质捕集器", None),
    ("deuterium_tritium", 4, "energy", 7.8, 2.9, ["cryo_line"], "深冷提纯氘气瓶 + 锂增殖氚气瓶", None),
    ("tokamak_fusion", 4, "energy", 8.7, 2.9, ["deuterium_tritium", "e4_key"], "启动托卡马克聚变堆（500k ~ 1M E/t）", None),
    ("aether_siphon", 4, "energy", 8.5, 2.0, ["e4_key"], "建造以太相位反应塔虹吸稳定高维以太", None),
    ("liquid_aether_get", 4, "energy", 9.4, 2.0, ["aether_siphon"], "产出液态以太（裂变/聚变 2× 超频、EP 塔 4× 倍率）", None),
    ("infinite_aether", 4, "energy", 10.3, 2.0, ["liquid_aether_get"], "构筑无限以太源解放后期能源与流体", None),
    ("sfe_bio", 4, "element", 7.8, 3.8, ["e4_key", "ep_capture"], "建造 -80°C 超临界真空冻干机无损提纯 木/生/凋", None),
    ("ec_sinter", 4, "element", 8.6, 4.3, ["e4_key", "sx_line", "sfe_bio"], "使用 EC 热等静压烧结机压制本征元素压块", None),
    ("dual_catalysts", 4, "element", 9.4, 3.6, ["aether_siphon", "ec_sinter"], "合成六大双元素高阶工业合晶", None),
    ("first_blade", 4, "element", 9.4, 4.6, ["ec_sinter"], "锻造首把元素魔导战刃", None),
    ("first_railbow", 4, "element", 10.2, 4.1, ["first_blade"], "制造 44m 电磁相位轨道狙击弓", None),
    ("first_artifact", 4, "element", 10.2, 4.8, ["first_blade"], "制造元素法器支持范围附着与辐射净化", None),
    ("energy_core", 4, "element", 10.2, 5.4, ["first_blade"], "制作随身无线供能核心自动给神兵补能", None),
    ("aether_gate", 4, "explore", 8.3, 6.2, ["e4_key"], "建造以太彼岸相位门前往能量界探索星港圣殿",
     {"title": "以太彼岸相位门（能量界）", "description": "折跃至【能量界·以太彼岸】(E4-E6)，探索 光/空 分研院与 249×245 双界沙漏总控星港圣殿。",
      "icon": "annihilation:aether_realm_gate_controller", "frame": "goal"}),
    ("hunt_voidspawn", 4, "explore", 9.1, 6.9, ["aether_siphon", "aether_gate"], "清剿以太彼岸或失超滋生的噬元生物", None),
    ("monument_beacon", 4, "explore", 9.1, 5.7, ["aether_gate"], "巨构重构信标：遗迹被毁时在原址 180 格内无损重建",
     {"title": "UEG 遗迹重构信标（防坏档）", "description": "在被毁唯一遗迹原址 180 格内放置并投入跨维物料，流式重建巨构（不重复刷箱）。",
      "icon": "annihilation:monument_restoration_beacon", "frame": "task"}),

    # ---- E5 ----
    ("e5_key", 5, "industry", 9.6, 0.5, ["antimatter_sky", "cz_wafer"], "合成虚界合金外壳，开启 E5 正反物质湮灭纪元", None),
    ("collider_online", 5, "energy", 10.4, 1.1, ["e5_key"], "在 4 座磁约束环保护下启动正反物质湮灭反应腔（0% 爆炸）", None),
    ("annihilation_power", 5, "energy", 11.2, 1.5, ["collider_online"], "建造正反物质湮灭发电核（10M~250M E/t）", None),
    ("singularity_forge", 5, "industry", 11.1, 0.5, ["collider_online", "matter_comp"], "视界奇点压制机坍缩出第一颗湮灭奇点", None),
    ("nexus_starport", 5, "explore", 10.1, 6.2, ["aether_gate", "singularity_forge"], "登上 249×245 双界沙漏总控星港圣殿迎战最终 Boss",
     {"title": "双界沙漏总控星港圣殿 (249×245)", "description": "以太彼岸中心全档唯一太空城巨构：120 格星环决战场、4 磁极尖塔、黄金纪元总博物馆与 5×5 奇点祭坛。",
      "icon": "annihilation:aether_altar_core", "frame": "goal"}),
    ("slay_devourer", 5, "explore", 11.1, 6.2, ["nexus_starport", "singularity_forge"], "星港祭坛投入湮灭奇点击败 4200 HP 以太吞噬者", None),

    # ---- E6 ----
    ("e6_key", 6, "industry", 12.1, 0.5, ["slay_devourer"], "合成终极湮灭合金外壳，破译 E6 终局科技", None),
    ("annihilation_sword", 6, "element", 12.1, 4.1, ["singularity_forge", "e6_key"], "锻造终局神剑【湮灭之剑】", None),
    ("annihilation_armor", 6, "element", 12.1, 4.9, ["singularity_forge", "e6_key"], "锻造四件套飞行神甲【湮灭战甲】", None),
    ("e6_graduation", 6, "industry", 13.0, 2.0, ["e6_key", "annihilation_power"], "点亮空元造物炉（100M E/t 零损复制）", None),
    ("world_reboot_dual_ring", 6, "explore", 13.0, 3.6, ["e6_graduation"], "双环共振运行世界环境库与世界基因库将主世界恢复为生机勃勃的世界", None),
]

# 每个节点的逐步骤明细工艺链（供游戏内科技树详情面板直接一条一条展示）
NODE_CHAINS: dict[str, list[str]] = {
    "e0_terminal": [
        "开局休眠舱启动光盘 ─(算力终端 I1 槽 · 0耗能)→ 解锁 E1 工业蓝图",
        "铁锭+木棍 ─(工作台)→ 锻造锤(块→板) / 锉刀(锭→齿) / 钳子(粒→圈)",
        "全 12 种基础金属+钢：原矿 ─(熔炉)→ 金属锭 ─(9×块→锻造锤)→ 金属板 | ─(锉刀)→ 齿轮 | ─(9粒→钳子)→ 线圈",
    ],
    "ueg_architecture": [
        "铁锭 / 铜锭 / 石头 / 玻璃 ─(切石机)→ 136 种 UEG 科幻建筑块与 3D 定制家具",
    ],
    "root": [
        "铁锭 ─(高炉/电炉)→ 钢锭 ─(×9)→ 钢块 ─(锻造锤)→ 钢板",
        "钢锭 ─(锉刀)→ 钢齿轮；铜锭 ─(工作台)→ 9铜粒 ─(钳子)→ 铜线圈",
        "红石×6 + 铜线圈×2 + 钢板×1 ─(工作台)→ 基础电路板",
        "钢板×4 + 基础电路板×2 + 钢齿轮×2 + 钢块×1 ─(工作台)→ 钢外壳 ×2",
    ],
    "e1_power": [
        "钢外壳×2 + 钢板×1 + 铁齿轮×2 + 铜线圈×2 + 熔炉×1 + 红石×1 ─(工作台)→ 燃炉产能机 (1,200 E/t)",
        "原矿/深板岩矿 ─(粉碎机 Mk.X: 1→X粉)→ 矿粉 ─(电炉)→ 金属锭 ─(×9)→ 金属块 ─(板材压制机)→ 金属板",
        "金属锭 ─(齿轮加工机)→ 金属齿轮；金属锭→9粒 ─(线圈成型器)→ 金属线圈",
    ],
    "ueg_wire_grid": [
        "19 种金属/合金/以太/超导线圈 + UEG 拉线卷轴 ─(右键中继塔/接线柱/机器)→ 物理架空导线 (8k~500M E/t)",
        "UEG 无线供能桩 ─(接入导线或能量管)→ 半径 12m × ±6m 自动无线供能整座厂房",
        "UEG 通用能量充能底座 ─(站立或右键/丢入神兵)→ 高速无线/旋转充能",
    ],
    "cat_upgrades": [
        "算力配件 Mk.I (E2·1.5×) → Mk.II (E3·2.5×) → Mk.III (E4·4×) → Mk.IV (E5-6·8×)",
        "插入算力终端 CAT 槽 (不消耗) + I1 槽投入时代外壳/样本 ─(演算)→ 全服永久破译高纪元蓝图",
    ],
    "e2_key": [
        "铜锭×3 + 锡锭×3 + 红石块×1 ─(合金冶炼炉 Mk.I)→ 雷纹合金锭",
        "雷纹合金锭 ─(×9块→压板机)→ 雷纹板 | ─(切齿机)→ 雷纹齿轮 | ─(×9粒→绕线机)→ 雷纹线圈",
        "红石 + 雷纹板 + 雷纹线圈 ─(工作台)→ 雷纹电路板",
        "钢外壳 + 雷纹板 + 雷纹齿轮 + 雷纹电路板 ─(工作台)→ 雷纹合金外壳 (解锁 Mk.II 与 E2 化工)",
    ],
    "chlor_alkali": [
        "水 + 盐/矿粉 ─(工业电解槽)→ 烧碱 / 氯气 / 氢气 / 高产铝锭 (霍尔电解)",
    ],
    "coolant_loop": [
        "萤石矿 ─(粉碎机)→ 萤石粉 + 水 ─(冷却液加工器)→ 工业冷却液 (供裂变堆/深冷塔/以太塔)",
    ],
    "acid_leaching": [
        "硫粉 + 水 ─(湿法制酸釜)→ 浓硫酸；萤石粉 + 浓硫酸 ─(湿法制酸釜)→ 氢氟酸 (AHF)",
        "粗精矿/乏燃料棒 + 浓酸 ─(酸浸反应釜)→ 高纯浸出液 / PUREX 回收空棒与贫铀",
    ],
    "wasteland_gate": [
        "旧世焦土折跃门 ─(右键折跃)→ 核废土旧世 (3× 铀/钨/钴/萤石富矿 + 地/凋 超级分研院)",
    ],
    "hunt_pyroclast": [
        "核废土/高温区 ─(击杀熔核锻造傀儡)→ 工业硫粉与矿渣",
    ],
    "e3_key": [
        "雷纹合金×1 + 铅×3 + 镍×3 + 萤石粉×3 ─(合金冶炼炉 Mk.II)→ 暮影合金锭",
        "暮影合金锭 ─(压板/切齿/绕线)→ 暮影板/齿/圈 ─(工作台)→ 暮影电路板 + 暮影合金外壳 (升级自雷纹外壳)",
    ],
    "matter_comp": [
        "钨矿 ─(粉碎机→电炉)→ 钨锭×64 ─(重子物质压缩机)→ 物质团 ×1",
    ],
    "fission_online": [
        "铀矿 ─(粉碎机)→ 铀粉 ─(工业离心机)→ 浓缩铀 + 贫铀",
        "空燃料棒 + 浓缩铀 ─(燃料组装机)→ 单芯/六联核燃料棒",
        "核燃料棒 + 冷却液/液态以太 ─(核裂变反应堆多方块)→ 大功率电力 (液态以太 2× 超频) + 乏燃料棒",
    ],
    "purex_cycle": [
        "乏燃料棒 ─(酸浸反应釜 PUREX)→ 空燃料棒 + 贫铀 ─(逆流萃取箱)→ 再生浓缩铀 + 凋相原料",
    ],
    "hunt_wraith": [
        "核废土辐射带 ─(讨伐衰变辐射畸变体)→ 凋相粗精矿与核素战利品",
    ],
    "ep_capture": [
        "溶剂 (水 1× / 冷却液 2× / 液态以太 4×) ─(EP 环境多相捕集塔)→ 11 种平等元素粗精矿",
        "将 EP 塔建在分研院【元素谐振核心】12m 内 ─(谐振)→ 该元素产出概率锁定 85%",
    ],
    "sx_line": [
        "火/雷/地粗精矿 + 酸浸液 ─(酸浸反应釜)→ 酸浸浆料 ─(逆流萃取箱 + P507)→ 火/雷/地精炼体",
    ],
    "cryo_line": [
        "冰/水/风粗精矿 + 冷却液 ─(林德双塔深冷精馏塔)→ 冰/水/风精炼体 (+ 副产聚变氘气瓶)",
    ],
    "institute_monument": [
        "主世界 7 座 (火/冰/水/雷/风/木/生) + 核废土 2 座 (地/凋) + 以太彼岸 2 座 (光/空) = 11 座唯一分研院",
    ],
    "sanctum_discovery": [
        "攻略分研院中庭守卫 / 地下金库 ─(拾取)→ 对应元素统御定标芯片 (作模具永不消耗)",
    ],
    "hunt_guardian": [
        "分研院 Boss 战 (950 HP · 50% 血量需双元素反应破盾) ─(击败)→ 统御定标芯片 + 相位引擎残片",
    ],
    "lore_collector": [
        "探索分研院博物馆与星港总馆展柜 ─(收集)→ #01~#08 UEG 加密黑匣子日志",
    ],
    "hunt_phase_jelly": [
        "高空 / 以太彼岸 ─(击杀相位织网水母)→ 风相粗精矿 + 相位引擎残片",
    ],
    "e4_key": [
        "暮影合金×1 + 铝×3 + 金×3 + 银×3 + 下界之星×1 ─(合金冶炼炉 Mk.III)→ 星核合金锭",
        "星核合金锭 ─(压板/切齿/绕线)→ 星核板/齿/圈 ─(工作台)→ 星核电路板 + 星核合金外壳 (升级自暮影外壳)",
    ],
    "cz_wafer": [
        "石英/三氯氢硅 ─(柴氏单晶拉制炉)→ 9N 单晶硅棒 ─(齿轮加工机 Mk.IV/V 切片)→ 单晶硅晶圆 ×4~6",
        "单晶硅晶圆 ─(蚀刻/相位工艺)→ 高维相位晶圆 ─(合成)→ 高维相位集成电路",
    ],
    "antimatter_sky": [
        "物质团×1 + 下界之星×4 ─(高空反物质捕集器 · Y≥128 露天)→ 反物质团 ×1",
    ],
    "deuterium_tritium": [
        "水相粗精矿 + 空耐压钢瓶 + 冷却液 ─(深冷精馏塔)→ 聚变氘气瓶",
        "锂粉×2 + 空耐压钢瓶 ─(以太相位反应塔)→ 聚变氚气瓶",
    ],
    "tokamak_fusion": [
        "聚变氘气瓶 + 聚变氚气瓶 ─(托卡马克聚变堆)→ 500k E/t (注入液态以太增压至 1M E/t)",
    ],
    "aether_siphon": [
        "相位引擎残片 + 冷却液 ─(以太相位反应塔)→ 以太粉 + 液态以太",
        "以太粉 ─(电炉/合金炉 Mk.IV+)→ 以太相位锭 ─(压板/切齿/绕线)→ 以太板/齿/线圈",
    ],
    "liquid_aether_get": [
        "液态以太 ─(输入裂变堆/聚变堆)→ 2× 产能超频；─(输入 EP 塔)→ 4× 元素产出",
    ],
    "infinite_aether": [
        "多桶液态以太 + 星核/相位组件 ─(合成)→ 无限以太源 (自动向邻格无限泵送液态以太)",
    ],
    "sfe_bio": [
        "木/生/凋粗精矿 ─(-80°C 超临界真空冻干机)→ 木/生/凋无损精炼体 (严禁入电炉，入炉直接碳化废灰！)",
    ],
    "ec_sinter": [
        "任意元素精炼体 + 任意工业金属/合金板包壳 ─(EC 热等静压烧结机)→ 对应本征元素压块",
    ],
    "dual_catalysts": [
        "冰+雷压块 → 超导线圈；火+水 → 王水；地+火 → 第一壁；冰+地 → 约束衬套",
        "空+光压块 → 跨维折跃棱镜；生+凋压块 → 生灭双极奇点媒质 (E5 奇点核心料)",
    ],
    "first_blade": [
        "对应元素压块 + 合金组件 ─(工作台)→ 11 元素魔导战刃 (充能底座或无线核心补能)",
    ],
    "first_railbow": [
        "元素压块 + 相位电路 ─(工作台)→ 11 元素 44m 电磁相位轨道狙击弓 (远程瞬发触发 55 反应)",
    ],
    "first_artifact": [
        "元素压块 + 统御定标芯片 ─(工作台)→ 11 元素法器 (范围附着与辐射净化)",
    ],
    "energy_core": [
        "相位电路 + 储能组件 ─(工作台)→ 随身无线供能核心 (放背包自动为全套神兵补能)",
    ],
    "aether_gate": [
        "以太彼岸相位门 ─(右键折跃)→ 能量界·以太彼岸 (光/空分研院 + 249×245 双界沙漏总控星港圣殿)",
    ],
    "hunt_voidspawn": [
        "以太彼岸 / 以太塔断冷失超 ─(清剿噬元生物)→ 以太粉与相位掉落",
    ],
    "monument_beacon": [
        "UEG 遗迹重构信标 ─(放置在被毁遗迹原址 180m 内 + 跨维物料)→ 流式无损重建巨构",
    ],
    "e5_key": [
        "星核合金×1 + 钨×3 + 铬×3 + 锂×3 + 钴×3 + 反物质团×1 ─(合金冶炼炉 Mk.IV)→ 虚界合金锭",
        "虚界合金锭 ─(压板/切齿/绕线)→ 虚界板/齿/圈 ─(工作台)→ 虚界电路板 + 虚界合金外壳 (升级自星核外壳)",
    ],
    "collider_online": [
        "4 座磁约束环 (5×4×5 内 0% 爆炸) + 物质团 + 反物质团 ─(正反物质湮灭反应腔)→ 湮灭粒 ─(×9)→ 湮灭物质锭",
    ],
    "annihilation_power": [
        "物质团+反物质团 ─(湮灭产能核)→ 10M E/t | 湮灭锭+以太锭 → 50M E/t | 湮灭奇点 → 250M E/t",
    ],
    "singularity_forge": [
        "物质团×8 + 反物质团×4 + 虚界合金×1 + 下界之星×1 (+ 稳定器提速) ─(视界奇点压制机)→ 湮灭奇点",
    ],
    "nexus_starport": [
        "以太彼岸 (0, 96, 0) ─(登临星港圣殿 120m 天体星盘祭坛)→ 布置 4 磁约束环 + 4 奇点稳定器",
    ],
    "slay_devourer": [
        "手持湮灭奇点右键 5×5 祭坛核心 ─(召唤并击败 4200 HP 以太吞噬者)→ 失控相位核心 + 世界基因种",
    ],
    "e6_key": [
        "湮灭物质锭×1 + 钨锭×1 + 虚界合金锭×1 ─(合金冶炼炉 Mk.V)→ 湮灭合金锭",
        "湮灭合金锭 ─(压板/切齿/绕线)→ 湮灭板/齿/圈 ─(工作台)→ 湮灭电路板 + 湮灭合金外壳 (升级自虚界外壳)",
    ],
    "annihilation_sword": [
        "湮灭合金 + 湮灭奇点 + 失控相位核心 ─(工作台)→ 终局冠名神兵【湮灭之剑】",
    ],
    "annihilation_armor": [
        "湮灭合金板 + 虚界组件 ─(工作台)→ 湮灭战甲四件套 (永不磨损 + 永久飞行 + 负面免疫)",
    ],
    "e6_graduation": [
        "失控相位核心 + 湮灭合金外壳 + 湮灭产能核 250M E/t 供能 ─(空元造物炉 · 100M E/t)→ 零损复制任意物品",
    ],
    "world_reboot_dual_ring": [
        "世界环境库还原终端 (地/水/风压块 + 60k E/t) ─(逐环 6→96m)→ 封堵虚空裂隙、修复岩层沃土清泉",
        "世界基因库复苏终端 (世界基因种 + 50k E/t · 32m 内双环共振) ─(同步 96m)→ 覆绿生林、和平生灵回归",
    ],
}

# 开发者网页版专用：一条一条的结构化工艺流章节（纯开发视角，全量直出！）
DEV_CHAIN_SECTIONS: list[dict[str, Any]] = [
    {
        "id": "basic-metals",
        "era": 0,
        "title": "一、基础金属与冶钢加工链（12 种基础金属 + 钢 · E0 手工 & E1~E5 机台全覆盖）",
        "desc": "所有 12 种基础金属与钢均可被 E0 手工三件套（锻造锤/锉刀/钳子）处理，也均可走 Mk.I~V 工业机器；粉碎机 Mk.X 严格满足 1 原矿 → X 矿粉（锭保持 1×）。",
        "chains": [
            {
                "label": f"{zh}（{mid}）全加工链",
                "tag": "E0 手工 + Mk.I~V 机台",
                "steps": [
                    {"item": ore, "text": f"{ore_zh}", "via": "粉碎机 Mk.I~V (1→1~5粉)"},
                    {"item": f"annihilation:{mid}_dust", "text": f"{zh}粉", "via": "电炉 / 熔炉"},
                    {"item": ing, "text": f"{zh}锭", "via": "工作台 ×9"},
                    {"item": blk, "text": f"{zh}块", "via": "板材压制机 / E0 锻造锤"},
                    {"item": f"annihilation:{mid}_plate", "text": f"{zh}板", "via": ""},
                ],
                "branches": [
                    f"齿轮支线：{zh}锭 ─(齿轮加工机 / E0 锉刀)→ {zh}齿轮",
                    f"线圈支线：{zh}锭 ─(工作台)→ 9× {zh}粒 ─(线圈成型器 / E0 钳子)→ {zh}线圈",
                ],
            }
            for mid, zh, ore, ore_zh, ing, blk in [
                ("iron", "铁", "minecraft:iron_ore", "铁矿 / 深板岩铁矿", "minecraft:iron_ingot", "minecraft:iron_block"),
                ("copper", "铜", "minecraft:copper_ore", "铜矿 / 深板岩铜矿", "minecraft:copper_ingot", "minecraft:copper_block"),
                ("gold", "金", "minecraft:gold_ore", "金矿 / 深板岩金矿", "minecraft:gold_ingot", "minecraft:gold_block"),
                ("tin", "锡", "annihilation:tin_ore", "锡矿 / 深板岩锡矿", "annihilation:tin_ingot", "annihilation:tin_block"),
                ("silver", "银", "annihilation:silver_ore", "银矿 / 深板岩银矿", "annihilation:silver_ingot", "annihilation:silver_block"),
                ("aluminium", "铝", "annihilation:aluminium_ore", "铝矿 / 深板岩铝矿", "annihilation:aluminium_ingot", "annihilation:aluminium_block"),
                ("lead", "铅", "annihilation:lead_ore", "铅矿 / 深板岩铅矿", "annihilation:lead_ingot", "annihilation:lead_block"),
                ("nickel", "镍", "annihilation:nickel_ore", "镍矿 / 深板岩镍矿", "annihilation:nickel_ingot", "annihilation:nickel_block"),
                ("cobalt", "钴", "annihilation:cobalt_ore", "钴矿 / 深板岩钴矿", "annihilation:cobalt_ingot", "annihilation:cobalt_block"),
                ("chromium", "铬", "annihilation:chromium_ore", "铬矿 / 深板岩铬矿", "annihilation:chromium_ingot", "annihilation:chromium_block"),
                ("tungsten", "钨", "annihilation:tungsten_ore", "钨矿 / 深板岩钨矿", "annihilation:tungsten_ingot", "annihilation:tungsten_block"),
            ]
        ] + [
            {
                "label": "钢（steel）冶炼与全加工链",
                "tag": "E0 手工 + E1 钥匙核心",
                "steps": [
                    {"item": "minecraft:iron_ingot", "text": "铁锭", "via": "高炉 / 电炉冶钢"},
                    {"item": "annihilation:steel_ingot", "text": "钢锭", "via": "工作台 ×9"},
                    {"item": "annihilation:steel_block", "text": "钢块", "via": "板材压制机 / E0 锻造锤"},
                    {"item": "annihilation:steel_plate", "text": "钢板", "via": "与基础电路板+钢齿轮+钢块合成"},
                    {"item": "annihilation:steel_casing", "text": "钢外壳 ×2 (E1 钥匙)", "via": ""},
                ],
                "branches": [
                    "齿轮支线：钢锭 ─(齿轮加工机 / E0 锉刀)→ 钢齿轮",
                    "线圈支线：钢锭 ─(工作台)→ 9× 钢粒 ─(线圈成型器 / E0 钳子)→ 钢线圈",
                    "基础电路板：红石×6 + 铜线圈×2 + 钢板×1 ─(工作台)→ 基础电路板",
                ],
            }
        ],
    },
    {
        "id": "alloy-ladder",
        "era": 2,
        "title": "二、E1~E6 六代时代钥匙链：合金 → 零件 → 电路板 → 机器外壳（严禁 E0 手工）",
        "desc": "铁律：合金限制时代，能源限制合金。所有合金与以太均不可使用 E0 锻造锤/锉刀/钳子，必须使用对应等级机器加工。",
        "chains": [
            {
                "label": "E2 钥匙 · 雷纹合金链（升级自钢外壳）",
                "tag": "E1→E2 · 合金炉 Mk.I",
                "steps": [
                    {"item": "minecraft:copper_ingot", "text": "3铜+3锡+1红石块", "via": "合金冶炼炉 Mk.I"},
                    {"item": "annihilation:thundervein_alloy_ingot", "text": "雷纹合金锭", "via": "压板/切齿/绕线 Mk.I+"},
                    {"item": "annihilation:thundervein_alloy_plate", "text": "雷纹板/齿/圈", "via": "工作台合成电路板"},
                    {"item": "annihilation:thundervein_circuit_board", "text": "雷纹电路板", "via": "升级钢外壳"},
                    {"item": "annihilation:thundervein_alloy_casing", "text": "雷纹合金外壳 (E2 钥匙)", "via": ""},
                ],
                "branches": ["解锁：Mk.II 六机、冷却液加工器、工业电解槽、湿法制酸釜、酸浸反应釜、核裂变三机、T2 雷纹管道、算力配件 Mk.I"],
            },
            {
                "label": "E3 钥匙 · 暮影合金链（升级自雷纹外壳）",
                "tag": "E2→E3 · 合金炉 Mk.II",
                "steps": [
                    {"item": "annihilation:thundervein_alloy_ingot", "text": "1雷纹+3铅+3镍+3萤石粉", "via": "合金冶炼炉 Mk.II"},
                    {"item": "annihilation:duskshade_alloy_ingot", "text": "暮影合金锭", "via": "压板/切齿/绕线 Mk.II+"},
                    {"item": "annihilation:duskshade_alloy_plate", "text": "暮影板/齿/圈", "via": "工作台合成电路板"},
                    {"item": "annihilation:duskshade_circuit_board", "text": "暮影电路板", "via": "升级雷纹外壳"},
                    {"item": "annihilation:duskshade_alloy_casing", "text": "暮影合金外壳 (E3 钥匙)", "via": ""},
                ],
                "branches": ["解锁：Mk.III 六机、EP 捕集塔、逆流萃取箱、深冷精馏塔、重子物质压缩机、托卡马克聚变堆、T3 暮影管道、算力配件 Mk.II"],
            },
            {
                "label": "E4 钥匙 · 星核/恒星合金链（升级自暮影外壳）",
                "tag": "E3→E4 · 合金炉 Mk.III",
                "steps": [
                    {"item": "annihilation:duskshade_alloy_ingot", "text": "1暮影+3铝+3金+3银+1下界之星", "via": "合金冶炼炉 Mk.III"},
                    {"item": "annihilation:starheart_alloy_ingot", "text": "星核合金锭", "via": "压板/切齿/绕线 Mk.III+"},
                    {"item": "annihilation:starheart_alloy_plate", "text": "星核板/齿/圈", "via": "工作台合成电路板"},
                    {"item": "annihilation:starheart_circuit_board", "text": "星核电路板", "via": "升级暮影外壳"},
                    {"item": "annihilation:starheart_alloy_casing", "text": "星核合金外壳 (E4 钥匙)", "via": ""},
                ],
                "branches": ["解锁：Mk.IV 六机、单晶拉制炉、超临界真空冻干机、EC 热等静压机、以太相位反应塔、高空反物质捕集器、T4 导能复合管、算力配件 Mk.III"],
            },
            {
                "label": "E5 钥匙 · 虚界合金链（升级自星核外壳）",
                "tag": "E4→E5 · 合金炉 Mk.IV",
                "steps": [
                    {"item": "annihilation:starheart_alloy_ingot", "text": "1星核+3钨+3铬+3锂+3钴+1反物质团", "via": "合金冶炼炉 Mk.IV"},
                    {"item": "annihilation:voidreach_alloy_ingot", "text": "虚界合金锭", "via": "压板/切齿/绕线 Mk.IV+"},
                    {"item": "annihilation:voidreach_alloy_plate", "text": "虚界板/齿/圈", "via": "工作台合成电路板"},
                    {"item": "annihilation:voidreach_circuit_board", "text": "虚界电路板", "via": "升级星核外壳"},
                    {"item": "annihilation:voidreach_alloy_casing", "text": "虚界合金外壳 (E5 钥匙)", "via": ""},
                ],
                "branches": ["解锁：Mk.V 七并行六机、正反物质湮灭反应腔、视界奇点压制机、正反物质湮灭发电核、T5 终极导能管、算力配件 Mk.IV"],
            },
            {
                "label": "E6 终极钥匙 · 湮灭合金链（升级自虚界外壳）",
                "tag": "E5→E6 · 合金炉 Mk.V",
                "steps": [
                    {"item": "annihilation:annihilation_ingot", "text": "1湮灭锭+1钨+1虚界合金", "via": "合金冶炼炉 Mk.V"},
                    {"item": "annihilation:annihilation_alloy_ingot", "text": "湮灭合金锭", "via": "压板/切齿/绕线 Mk.V"},
                    {"item": "annihilation:annihilation_alloy_plate", "text": "湮灭板/齿/圈", "via": "工作台合成电路板"},
                    {"item": "annihilation:annihilation_circuit_board", "text": "湮灭电路板", "via": "升级虚界外壳"},
                    {"item": "annihilation:annihilation_alloy_casing", "text": "湮灭合金外壳 (E6 终局钥匙)", "via": ""},
                ],
                "branches": ["解锁：空元造物炉 (100M E/t)、世界环境库 & 世界基因库双环复原终端、湮灭之剑、湮灭战甲四件套"],
            },
        ],
    },
    {
        "id": "power-nuclear",
        "era": 2,
        "title": "三、能源发电阶梯、核裂变 PUREX 闭环与托卡马克聚变链",
        "desc": "从 E1 燃炉产能机（1,200 E/t）一路爬坡至 E2 核裂变、E3/E4 托卡马克聚变（1M E/t）、E5 正反物质湮灭发电核（250M E/t）。",
        "chains": [
            {
                "label": "E1 火力发电链（燃炉产能机）",
                "tag": "1,200 E/t · 300k E 储能",
                "steps": [
                    {"item": "minecraft:coal", "text": "煤炭 / 烈焰棒 / 任意燃料", "via": "燃炉产能机"},
                    {"item": "annihilation:furnace_generator", "text": "+1,200 E/t 六面输出", "via": "T1 钢能管 / 架空导线"},
                    {"item": "annihilation:crusher_mk1", "text": "驱动 E1 Mk.I 工业线", "via": ""},
                ],
                "branches": [],
            },
            {
                "label": "E2 冷却液与核裂变发电 + PUREX 乏燃料闭环",
                "tag": "E2 主力核电 · 液态以太 2× 超频",
                "steps": [
                    {"item": "annihilation:uranium_ore", "text": "铀矿", "via": "粉碎机 Mk.X (1→X粉)"},
                    {"item": "annihilation:uranium_dust", "text": "铀粉", "via": "工业离心机"},
                    {"item": "annihilation:enriched_uranium", "text": "浓缩铀 (+贫铀)", "via": "燃料组装机 + 空燃料棒"},
                    {"item": "annihilation:six_fuel_rod", "text": "单/六联核燃料棒", "via": "核裂变反应堆 (+冷却液/液态以太)"},
                    {"item": "annihilation:spent_fuel_rod", "text": "发电 + 乏燃料棒", "via": "酸浸反应釜 PUREX"},
                    {"item": "annihilation:depleted_uranium", "text": "回收空棒 + 贫铀", "via": "逆流萃取箱"},
                    {"item": "annihilation:enriched_uranium", "text": "再生浓缩铀 + 凋相", "via": ""},
                ],
                "branches": [
                    "冷却液支线：萤石矿 ─(粉碎机)→ 萤石粉 + 水 ─(冷却液加工器)→ 工业冷却液",
                    "制酸支线：硫粉/萤石粉 + 水 ─(湿法制酸釜)→ 浓硫酸 / AHF / UF6 / P507 萃取剂",
                ],
            },
            {
                "label": "E3-E4 托卡马克氘氚聚变发电链",
                "tag": "500k E/t（液态以太增压 1M E/t）",
                "steps": [
                    {"item": "annihilation:hydro_crude_concentrate", "text": "水相粗精矿 + 空钢瓶", "via": "深冷精馏塔 (+冷却液)"},
                    {"item": "annihilation:deuterium_cell", "text": "聚变氘气瓶", "via": "与氚气瓶并入聚变堆"},
                    {"item": "annihilation:tokamak_fusion_reactor", "text": "托卡马克聚变堆 (500k~1M E/t)", "via": "T4 导能管 / 架空导线"},
                    {"item": "annihilation:aether_phase_reactor", "text": "驱动 E4 以太/反物质产线", "via": ""},
                ],
                "branches": [
                    "氚气支线：锂矿 ─(粉碎机)→ 锂粉×2 + 空钢瓶 ─(以太相位反应塔)→ 聚变氚气瓶",
                ],
            },
        ],
    },
    {
        "id": "elements-11",
        "era": 3,
        "title": "四、十一大平等本征元素四路化工精炼链（EP 捕集 → 精炼 → 热等静压 → 神兵）",
        "desc": "所有 11 种元素天生平等分布（水 1× / 冷却液 2× / 液态以太 4×；分研院谐振核心 12m 内 85% 特富集），按物化性质分 4 条专业工艺线。",
        "chains": [
            {
                "label": "路线 A · 湿法酸浸 + P507 逆流萃取（火 / 雷 / 地）",
                "tag": "E3 湿法冶金线",
                "steps": [
                    {"item": "annihilation:element_purifier", "text": "EP 环境多相捕集塔", "via": "按地貌/分研院 85% 抽取"},
                    {"item": "annihilation:pyro_crude_concentrate", "text": "火/雷/地 粗精矿", "via": "酸浸反应釜 (+浓硫酸/AHF)"},
                    {"item": "annihilation:mixer_settler_bank", "text": "逆流萃取箱 (+P507)", "via": "高纯萃取分离"},
                    {"item": "annihilation:pyro_refined_powder", "text": "火/雷/地 精炼体", "via": "EC 热等静压机 (+任意金属板)"},
                    {"item": "annihilation:pyro_element_block", "text": "火/雷/地 本征压块", "via": ""},
                ],
                "branches": ["适用元素：火 (Pyro · 沙漠/下界)、雷 (Electro · 山地/雷暴)、地 (Geo · 洞穴/核废土)"],
            },
            {
                "label": "路线 B · 林德双塔深冷精馏（冰 / 水 / 风）",
                "tag": "E3 深冷低温线",
                "steps": [
                    {"item": "annihilation:element_purifier", "text": "EP 环境多相捕集塔", "via": "按地貌/分研院 85% 抽取"},
                    {"item": "annihilation:cryo_crude_concentrate", "text": "冰/水/风 粗精矿", "via": "林德双塔深冷精馏塔 (+冷却液)"},
                    {"item": "annihilation:cryo_refined_powder", "text": "冰/水/风 精炼体", "via": "EC 热等静压机 (+任意金属板)"},
                    {"item": "annihilation:cryo_element_block", "text": "冰/水/风 本征压块", "via": ""},
                ],
                "branches": ["水相精馏可放入空钢瓶顺带副产【聚变氘气瓶】；适用元素：冰 (Cryo)、水 (Hydro)、风 (Anemo)"],
            },
            {
                "label": "路线 C · -80°C 超临界真空冻干（木 / 生 / 凋 · ⚠ 热敏严禁进电炉）",
                "tag": "E4 生物热敏线",
                "steps": [
                    {"item": "annihilation:element_purifier", "text": "EP 环境多相捕集塔", "via": "按地貌/分研院 85% 抽取"},
                    {"item": "annihilation:dendro_crude_concentrate", "text": "木/生/凋 粗精矿", "via": "超临界真空冻干机 (-80°C 无损)"},
                    {"item": "annihilation:dendro_refined_powder", "text": "木/生/凋 精炼体", "via": "EC 热等静压机 (+任意金属板)"},
                    {"item": "annihilation:dendro_element_block", "text": "木/生/凋 本征压块", "via": ""},
                ],
                "branches": ["⚠ 热敏警告：木/生/凋 粗精矿或精炼体若误入电炉将直接碳化报废为【碳化废灰】！"],
            },
            {
                "label": "路线 D · 9N 单晶拉制 & 超导离子阱（光 / 空）+ 双元素母材",
                "tag": "E4-E5 高维晶格线",
                "steps": [
                    {"item": "annihilation:element_purifier", "text": "EP 塔 (以太彼岸/高空)", "via": "抽取 光/空 粗精矿"},
                    {"item": "annihilation:czochralski_puller", "text": "单晶拉制炉 (光) / 离子阱 (空)", "via": "高纯晶格拉制"},
                    {"item": "annihilation:optico_refined_powder", "text": "光/空 精炼体", "via": "EC 热等静压机"},
                    {"item": "annihilation:optico_element_block", "text": "光/空 本征压块", "via": "以太相位反应塔合成双元素母材"},
                    {"item": "annihilation:duality_catalyst", "text": "六大双元素高阶母材 & 33 神兵", "via": ""},
                ],
                "branches": [
                    "E4 四大母材：冰+雷→零阻超导线圈 | 火+水→王水 | 地+火→第一壁 | 冰+地→约束衬套",
                    "E5 两大母材：空+光→跨维折跃棱镜 | 生+凋→生灭双极奇点媒质",
                ],
            },
        ],
    },
    {
        "id": "aether-singularity-e6",
        "era": 4,
        "title": "五、单晶硅、以太相位、反物质、湮灭奇点与 E6 双环复原链",
        "desc": "串联 E4 以太/单晶硅/反物质 → E5 湮灭反应腔/奇点/250M 发电核/以太吞噬者 → E6 空元造物炉与世界基因库/环境库。",
        "chains": [
            {
                "label": "单晶硅 → 相位集成电路 & 以太相位锭链",
                "tag": "E4 核心电子/以太链",
                "steps": [
                    {"item": "annihilation:czochralski_puller", "text": "单晶拉制炉", "via": "石英/三氯氢硅"},
                    {"item": "annihilation:raw_silicon_boule", "text": "9N 单晶硅棒", "via": "齿轮加工机 Mk.IV/V 切片"},
                    {"item": "annihilation:silicon_wafer", "text": "单晶硅晶圆 ×4~6", "via": "蚀刻相位晶圆"},
                    {"item": "annihilation:phase_circuit", "text": "高维相位集成电路", "via": "建造以太相位反应塔"},
                    {"item": "annihilation:aether_ingot", "text": "液态以太 / 以太粉 → 以太相位锭", "via": ""},
                ],
                "branches": [
                    "以太加工：以太相位锭 ─(压板机/切齿机/绕线机 Mk.IV+)→ 以太板 / 以太齿轮 / 以太线圈",
                ],
            },
            {
                "label": "重子物质团 → 高空反物质 → 正反物质湮灭 → 湮灭奇点 & 250M 发电核",
                "tag": "E5 终极能源与奇点链",
                "steps": [
                    {"item": "annihilation:tungsten_ingot", "text": "钨锭 ×64", "via": "重子物质压缩机"},
                    {"item": "annihilation:mass_clump", "text": "物质团 ×1", "via": "高空反物质捕集器 (Y≥128 +4下界之星)"},
                    {"item": "annihilation:antimatter_clump", "text": "反物质团 ×1", "via": "正反物质湮灭反应腔 (+4磁约束环 0%爆炸)"},
                    {"item": "annihilation:annihilation_ingot", "text": "湮灭粒 → 湮灭物质锭", "via": "视界奇点压制机 (+8物质+4反物质+虚界+星)"},
                    {"item": "annihilation:annihilation_singularity", "text": "湮灭奇点", "via": "湮灭产能核 (250M E/t) / 召唤以太吞噬者"},
                    {"item": "annihilation:rogue_phase_core", "text": "击杀 Boss → 失控相位核心 + 世界基因种", "via": ""},
                ],
                "branches": [
                    "湮灭产能核三档燃料：质量+反物质 = 10M E/t | 湮灭锭+以太锭 = 50M E/t | 湮灭奇点 = 250M E/t",
                ],
            },
            {
                "label": "E6 毕业闭环 · 空元造物炉 & 世界双环复原终端",
                "tag": "E6 终局毕业",
                "steps": [
                    {"item": "annihilation:rogue_phase_core", "text": "失控相位核心 + 湮灭合金外壳", "via": "工作台"},
                    {"item": "annihilation:void_creation_furnace", "text": "空元造物炉 (100M E/t 零损复制)", "via": ""},
                ],
                "branches": [
                    "第一环 · 世界环境库还原终端 (60k E/t)：6→96m 逐环封堵破碎主世界虚空裂隙、修复裂沟荒土清泉",
                    "第二环 · 世界基因库复苏终端 (50k E/t · 32m 内双环共振)：同步 96m 覆绿生林、和平生灵回归",
                ],
            },
        ],
    },
]


def load_advancements() -> dict[str, dict[str, Any]]:
    out: dict[str, dict[str, Any]] = {}
    for f in sorted(ADV_DIR.glob("*.json")):
        o = json.loads(f.read_text(encoding="utf-8"))
        d = o.get("display", {})
        out[f.stem] = {
            "adv_id": f"annihilation:aether/{f.stem}",
            "parent": o.get("parent", "").split("/")[-1] if o.get("parent") else "",
            "title": d.get("title", {}).get("text", f.stem),
            "description": d.get("description", {}).get("text", ""),
            "icon": d.get("icon", {}).get("id", "annihilation:steel_casing"),
            "frame": d.get("frame", "task"),
        }
    return out


def parse_55_reactions() -> list[dict[str, str]]:
    src = (ROOT / "src/main/java/com/annihilation/aether/core/ElementReaction.java").read_text(encoding="utf-8")
    pat = re.compile(r'([A-Z0-9_]+)\(ElementType\.([A-Z]+),\s*ElementType\.([A-Z]+),\s*"([^"]+)",\s*"([^"]+)"')
    out = []
    for enum_name, a, b, zh_name, desc in pat.findall(src):
        out.append({"a": a.lower(), "b": b.lower(), "name": zh_name, "desc": desc})
    return out


def load_zh_lang() -> dict[str, str]:
    p = GEN_ASSETS / "lang" / "zh_cn.json"
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else {}


VANILLA_ZH = {
    "iron_ingot": "铁锭", "copper_ingot": "铜锭", "gold_ingot": "金锭", "redstone": "红石",
    "redstone_block": "红石块", "glass": "玻璃", "glass_pane": "玻璃板", "tinted_glass": "遮光玻璃",
    "obsidian": "黑曜石", "deepslate": "深板岩", "smooth_quartz": "平滑石英", "sea_lantern": "海晶灯",
    "glowstone_dust": "荧石粉", "nether_star": "下界之星", "end_crystal": "末地水晶",
    "hopper": "漏斗", "piston": "活塞", "iron_block": "铁块", "copper_block": "铜块", "gold_block": "金块",
    "iron_nugget": "铁粒", "gold_nugget": "金粒", "coal": "煤炭", "sand": "沙子", "stick": "木棍",
    "blast_furnace": "高炉", "furnace": "熔炉", "anvil": "铁砧", "water_bucket": "水桶",
    "iron_ore": "铁矿", "deepslate_iron_ore": "深板岩铁矿", "copper_ore": "铜矿", "deepslate_copper_ore": "深板岩铜矿",
    "gold_ore": "金矿", "deepslate_gold_ore": "深板岩金矿", "diamond": "钻石", "emerald": "绿宝石",
    "quartz": "下界石英", "netherrack": "下界岩", "stone": "石头", "cobblestone": "圆石",
    "diamond_ore": "钻石矿", "deepslate_diamond_ore": "深板岩钻石矿",
    "emerald_ore": "绿宝石矿", "deepslate_emerald_ore": "深板岩绿宝石矿",
    "coal_ore": "煤矿", "deepslate_coal_ore": "深板岩煤矿",
    "redstone_ore": "红石矿", "deepslate_redstone_ore": "深板岩红石矿",
    "lapis_ore": "青金石矿", "deepslate_lapis_ore": "深板岩青金石矿",
    "nether_quartz_ore": "下界石英矿", "lapis_lazuli": "青金石",
    "ender_pearl": "末影珍珠", "blaze_rod": "烈焰棒", "blaze_powder": "烈焰粉",
    "lightning_rod": "避雷针", "beacon": "信标", "lodestone": "磁石", "netherite_ingot": "下界合金锭",
}

RECIPE_TYPE_ZH = {
    "minecraft:crafting_shaped": "工作台(有序)",
    "minecraft:crafting_shapeless": "工作台(无序)",
    "minecraft:smelting": "熔炉熔炼",
    "minecraft:blasting": "高炉烧炼",
    "minecraft:stonecutting": "切石机",
    "annihilation:centrifuge": "工业离心机",
    "annihilation:fuel_assembler": "核燃料棒组装机",
}


def machine_label(rtype: str) -> str:
    if rtype in RECIPE_TYPE_ZH:
        return RECIPE_TYPE_ZH[rtype]
    short = rtype.split(":")[-1]
    prefixes = [
        ("crusher_mk", "粉碎机 Mk."),
        ("plate_press_mk", "板材压制机 Mk."),
        ("gear_cutter_mk", "齿轮加工机 Mk."),
        ("coil_former_mk", "线圈成型器 Mk."),
        ("electric_furnace_mk", "电炉 Mk."),
        ("alloy_smelter_mk", "合金冶炼炉 Mk."),
    ]
    roman = {"1": "I", "2": "II", "3": "III", "4": "IV", "5": "V"}
    for pref, zh_p in prefixes:
        if short.startswith(pref):
            return zh_p + roman.get(short[len(pref):], short[len(pref):])
    return short


def resolve_item_name(item_id: str, zh: dict[str, str]) -> str:
    if ":" not in item_id:
        return item_id
    ns, path = item_id.split(":", 1)
    if ns == "annihilation":
        return zh.get(f"item.annihilation.{path}") or zh.get(f"block.annihilation.{path}") or path
    return VANILLA_ZH.get(path, path)


def extract_all_recipes(zh: dict[str, str]) -> tuple[dict[str, list[dict[str, Any]]], list[dict[str, Any]]]:
    """Extract ALL real recipes (both by output for tech_tree.json and full flat list for developer web manual)."""
    by_out: dict[str, list[dict[str, Any]]] = {}
    all_flat: list[dict[str, Any]] = []
    seen_rel: set[str] = set()

    for rec_root in (RES_DATA / "recipe", GEN_DATA / "recipe"):
        if not rec_root.exists():
            continue
        for rfile in sorted(rec_root.rglob("*.json")):
            rel = rfile.relative_to(rec_root).with_suffix("").as_posix()
            if rel in seen_rel:
                continue
            seen_rel.add(rel)
            try:
                robj = json.loads(rfile.read_text(encoding="utf-8"))
            except Exception:
                continue
            rtype = robj.get("type", "")
            out_id = None
            out_cnt = 1
            in_pairs: list[tuple[str, int]] = []
            label = machine_label(rtype)

            if rtype == "minecraft:crafting_shaped":
                res = robj.get("result", {})
                out_id = res.get("id")
                out_cnt = res.get("count", 1)
                counts: dict[str, int] = {}
                key_map = robj.get("key", {})
                for row in robj.get("pattern", []):
                    for ch in row:
                        if ch in key_map and isinstance(key_map[ch], dict):
                            iid = key_map[ch].get("item") or key_map[ch].get("tag")
                            if iid:
                                counts[iid] = counts.get(iid, 0) + 1
                in_pairs = list(counts.items())
            elif rtype == "minecraft:crafting_shapeless":
                res = robj.get("result", {})
                out_id = res.get("id")
                out_cnt = res.get("count", 1)
                counts = {}
                for ing in robj.get("ingredients", []):
                    if isinstance(ing, dict):
                        iid = ing.get("item") or ing.get("tag")
                        if iid:
                            counts[iid] = counts.get(iid, 0) + 1
                in_pairs = list(counts.items())
            elif rtype in ("minecraft:smelting", "minecraft:blasting", "minecraft:stonecutting"):
                res = robj.get("result", {})
                out_id = res.get("id")
                out_cnt = res.get("count", 1)
                ing = robj.get("ingredient", {})
                if isinstance(ing, dict):
                    iid = ing.get("item") or ing.get("tag")
                    if iid:
                        in_pairs = [(iid, 1)]
            elif rtype.startswith("annihilation:"):
                out_obj = robj.get("output", {})
                out_id = out_obj.get("id")
                out_cnt = out_obj.get("count", 1)
                for ing in robj.get("ingredients", []):
                    if isinstance(ing, dict) and ing.get("item"):
                        in_pairs.append((ing["item"], int(ing.get("count", 1))))

            if not out_id or not in_pairs:
                continue

            ings_str = [f"{resolve_item_name(k, zh)} ×{v}" for k, v in in_pairs]
            out_name = resolve_item_name(out_id, zh)
            by_out.setdefault(out_id, []).append({
                "kind": label,
                "inputs": ings_str[:6],
                "output": f"{out_name} ×{out_cnt}",
            })
            all_flat.append({
                "id": rel,
                "machine": label,
                "type": rtype,
                "inputs": [{"id": k, "name": resolve_item_name(k, zh), "count": v} for k, v in in_pairs],
                "output": {"id": out_id, "name": out_name, "count": out_cnt},
            })

    return by_out, all_flat


def find_icon_png(item_id: str) -> pathlib.Path | None:
    if not item_id.startswith("annihilation:"):
        return None
    name = item_id.split(":", 1)[1]
    candidates = [
        RES_ASSETS / f"textures/item/{name}.png",
        GEN_ASSETS / f"textures/item/{name}.png",
        RES_ASSETS / f"textures/block/{name}.png",
        GEN_ASSETS / f"textures/block/{name}.png",
        RES_ASSETS / f"textures/block/{name}_front.png",
        GEN_ASSETS / f"textures/block/{name}_front.png",
        RES_ASSETS / f"textures/block/{name}_top.png",
        GEN_ASSETS / f"textures/block/{name}_top.png",
    ]
    for c in candidates:
        if c.exists():
            return c
    for base in (RES_ASSETS, GEN_ASSETS):
        im = base / f"models/item/{name}.json"
        if im.exists():
            try:
                obj = json.loads(im.read_text(encoding="utf-8"))
                for tv in obj.get("textures", {}).values():
                    if isinstance(tv, str) and tv.startswith("annihilation:"):
                        rel = tv.split(":", 1)[1]
                        for b2 in (RES_ASSETS, GEN_ASSETS):
                            p = b2 / f"textures/{rel}.png"
                            if p.exists():
                                return p
                par = obj.get("parent", "")
                if par.startswith("annihilation:block/"):
                    bm_name = par.split("/", 1)[1]
                    for b2 in (RES_ASSETS, GEN_ASSETS):
                        bm = b2 / f"models/block/{bm_name}.json"
                        if bm.exists():
                            bobj = json.loads(bm.read_text(encoding="utf-8"))
                            texs = bobj.get("textures", {})
                            for pref in ("front", "particle", "all", "side", "top", "screen", "gold", "cyan"):
                                tv = texs.get(pref)
                                if isinstance(tv, str) and tv.startswith("annihilation:"):
                                    rel = tv.split(":", 1)[1]
                                    for b3 in (RES_ASSETS, GEN_ASSETS):
                                        p = b3 / f"textures/{rel}.png"
                                        if p.exists():
                                            return p
                            for tv in texs.values():
                                if isinstance(tv, str) and tv.startswith("annihilation:"):
                                    rel = tv.split(":", 1)[1]
                                    for b3 in (RES_ASSETS, GEN_ASSETS):
                                        p = b3 / f"textures/{rel}.png"
                                        if p.exists():
                                            return p
            except Exception:
                pass
    return None


def png_to_data_uri(path: pathlib.Path | None) -> str:
    if path is None or not path.exists():
        return ""
    with Image.open(path) as im:
        im = im.convert("RGBA")
        w, h = im.size
        if h > w:
            im = im.crop((0, 0, w, w))
        buf = io.BytesIO()
        im.save(buf, format="PNG")
        return "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode("ascii")


def build_tech_tree_data() -> tuple[dict[str, Any], list[dict[str, Any]]]:
    advs = load_advancements()
    zh = load_zh_lang()
    recipes_by_out, all_flat_recipes = extract_all_recipes(zh)
    reactions = parse_55_reactions()

    nodes = []
    seen_ids = set()
    for nid, era, track, col, row, parents_ovr, hint, extra in NODE_SPECS:
        assert nid not in seen_ids, f"Duplicate tech tree node: {nid}"
        seen_ids.add(nid)
        if nid in advs:
            a = advs[nid]
            title, desc, icon, frame, adv_id = a["title"], a["description"], a["icon"], a["frame"], a["adv_id"]
            parents = parents_ovr if parents_ovr is not None else ([a["parent"]] if a["parent"] else [])
        else:
            assert extra is not None, f"Missing metadata for non-advancement node {nid}"
            title, desc, icon, frame, adv_id = extra["title"], extra["description"], extra["icon"], extra["frame"], ""
            parents = parents_ovr or []

        node_recipes = recipes_by_out.get(icon, [])[:3]
        node_chains = NODE_CHAINS.get(nid, [])
        if not node_recipes and node_chains:
            node_recipes = [
                {
                    "kind": "逐步骤工艺链",
                    "inputs": [ch.split("→", 1)[0].strip() if "→" in ch else ch],
                    "output": ch.split("→", 1)[1].strip() if "→" in ch else hint,
                }
                for ch in node_chains
            ]
        nodes.append({
            "id": nid,
            "advancementId": adv_id,
            "era": era,
            "track": track,
            "col": col,
            "row": row,
            "frame": frame,
            "title": title,
            "description": desc,
            "unlockHint": hint,
            "icon": icon,
            "parents": parents,
            "chains": node_chains,
            "recipes": node_recipes,
        })

    missing_advs = set(advs.keys()) - seen_ids
    assert not missing_advs, f"Advancements missing from tech tree: {missing_advs}"

    payload = {
        "schemaVersion": 2,
        "title": "湮灭：以太纪元 · 细节工艺科技树",
        "subtitle": "Annihilation: Aether Era — E0~E6 逐步骤工艺链",
        "eras": ERAS,
        "tracks": TRACKS,
        "elements": CANONICAL_ELEMENTS,
        "reactions": reactions,
        "nodes": nodes,
    }
    return payload, all_flat_recipes


def collect_icons(data: dict[str, Any], all_recipes: list[dict[str, Any]]) -> dict[str, str]:
    needed: set[str] = set()
    for n in data["nodes"]:
        needed.add(n["icon"])
    for sec in DEV_CHAIN_SECTIONS:
        for ch in sec["chains"]:
            for st in ch["steps"]:
                needed.add(st["item"])
    for r in all_recipes:
        needed.add(r["output"]["id"])
        for inp in r["inputs"]:
            needed.add(inp["id"])
    icons: dict[str, str] = {}
    for iid in sorted(needed):
        if iid.startswith("annihilation:"):
            uri = png_to_data_uri(find_icon_png(iid))
            if uri:
                icons[iid] = uri
    return icons


def build_developer_html(data: dict[str, Any], all_recipes: list[dict[str, Any]], icons: dict[str, str]) -> str:
    payload_js = json.dumps({
        "title": "湮灭：以太纪元 · 开发者全量细节工艺链手册",
        "eras": data["eras"],
        "elements": data["elements"],
        "reactions": data["reactions"],
        "sections": DEV_CHAIN_SECTIONS,
        "nodes": data["nodes"],
        "recipes": all_recipes,
        "icons": icons,
    }, ensure_ascii=False)

    return f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>湮灭：以太纪元 · 开发者全量工艺链手册</title>
<style>
  :root {{
    --bg: #070d16;
    --panel: #0d1726;
    --card: #111f33;
    --border: #203954;
    --accent: #38d4f8;
    --accent2: #5ce89a;
    --warn: #f5b841;
    --danger: #f87171;
    --text: #e6f1ff;
    --muted: #8ea9c6;
  }}
  * {{ box-sizing: border-box; }}
  body {{
    margin: 0;
    background: var(--bg);
    color: var(--text);
    font-family: "Noto Sans SC", "Source Han Sans SC", system-ui, -apple-system, sans-serif;
    line-height: 1.5;
  }}
  header {{
    position: sticky; top: 0; z-index: 40;
    background: rgba(7, 13, 22, 0.96);
    border-bottom: 1px solid var(--border);
    padding: 12px 20px;
    display: flex; flex-wrap: wrap; align-items: center; gap: 12px;
  }}
  header h1 {{ margin: 0; font-size: 18px; color: var(--accent); letter-spacing: 0.5px; }}
  .badge {{
    font-size: 12px; padding: 2px 8px; border-radius: 4px;
    background: #13283f; border: 1px solid #285178; color: #9be8ff;
  }}
  .tabs {{ display: flex; gap: 6px; margin-left: auto; flex-wrap: wrap; }}
  .tab-btn {{
    background: var(--card); color: var(--muted); border: 1px solid var(--border);
    padding: 6px 14px; border-radius: 5px; cursor: pointer; font-size: 13px;
    font-family: inherit;
  }}
  .tab-btn.active {{ background: #143652; color: #fff; border-color: var(--accent); font-weight: 600; }}
  .toolbar {{
    padding: 10px 20px; background: var(--panel); border-bottom: 1px solid var(--border);
    display: flex; flex-wrap: wrap; gap: 10px; align-items: center;
  }}
  .toolbar input, .toolbar select {{
    background: #08111d; color: var(--text); border: 1px solid var(--border);
    padding: 7px 12px; border-radius: 5px; font-size: 13px; font-family: inherit;
  }}
  .toolbar input {{ min-width: 280px; flex: 1; max-width: 460px; }}
  main {{ max-width: 1520px; margin: 0 auto; padding: 18px 20px 80px; }}
  .toc {{
    display: flex; flex-wrap: wrap; gap: 8px; margin-bottom: 16px;
  }}
  .toc a {{
    text-decoration: none; font-size: 12px; color: var(--accent);
    background: var(--card); border: 1px solid var(--border);
    padding: 4px 10px; border-radius: 4px;
  }}
  .toc a:hover {{ border-color: var(--accent); }}
  section.chain-sec {{
    background: var(--panel); border: 1px solid var(--border); border-radius: 8px;
    padding: 16px 18px; margin-bottom: 18px;
  }}
  .sec-head {{ display: flex; align-items: baseline; gap: 10px; flex-wrap: wrap; margin-bottom: 6px; }}
  .sec-head h2 {{ margin: 0; font-size: 16px; color: #fff; }}
  .sec-desc {{ margin: 0 0 14px; font-size: 13px; color: var(--muted); }}
  .chain-card {{
    background: var(--card); border: 1px solid #1d354f; border-left: 3px solid var(--accent);
    border-radius: 6px; padding: 10px 12px; margin-bottom: 10px;
  }}
  .chain-title {{
    display: flex; justify-content: space-between; align-items: center; gap: 8px;
    margin-bottom: 8px; font-size: 13px; font-weight: 600; color: #d6ecff;
  }}
  .chain-tag {{ font-size: 11px; color: var(--warn); background: #261e0c; border: 1px solid #664d14; padding: 1px 7px; border-radius: 3px; }}
  .flow-row {{
    display: flex; flex-wrap: wrap; align-items: center; gap: 6px;
  }}
  .step-pill {{
    display: inline-flex; align-items: center; gap: 6px;
    background: #0a1624; border: 1px solid #294c6e; border-radius: 5px;
    padding: 4px 9px; font-size: 12.5px; color: #eff8ff; cursor: pointer;
    transition: border-color .15s;
  }}
  .step-pill:hover {{ border-color: var(--accent); background: #10243a; }}
  .step-pill img, .mini-icon {{
    width: 18px; height: 18px; image-rendering: pixelated; flex-shrink: 0;
  }}
  .arrow-box {{
    display: inline-flex; flex-direction: column; align-items: center;
    padding: 0 4px; color: var(--accent2); font-size: 11px; line-height: 1.2;
  }}
  .arrow-via {{ color: #7ee2ff; font-size: 11px; white-space: nowrap; }}
  .arrow-sym {{ color: var(--accent2); font-weight: 700; font-size: 13px; }}
  .branches {{
    margin-top: 7px; padding-top: 6px; border-top: 1px dashed #203954;
    display: flex; flex-direction: column; gap: 3px; font-size: 12px; color: #b7d2ec;
  }}
  .recipe-row {{
    display: flex; flex-wrap: wrap; align-items: center; gap: 8px;
    background: var(--card); border: 1px solid #1b3149; border-radius: 5px;
    padding: 7px 10px; margin-bottom: 6px; font-size: 12.5px;
  }}
  .machine-tag {{
    font-size: 11.5px; padding: 2px 8px; border-radius: 4px;
    background: #142a40; border: 1px solid #2b5882; color: #7be2ff; min-width: 112px; text-align: center;
  }}
  .plus {{ color: var(--muted); font-weight: 700; }}
  .out-pill {{ border-color: #2f7a57; background: #0c2119; }}
  table.matrix {{ width: 100%; border-collapse: collapse; font-size: 12px; }}
  table.matrix th, table.matrix td {{
    border: 1px solid var(--border); padding: 6px 8px; text-align: center;
  }}
  table.matrix th {{ background: #102236; color: #fff; }}
  .drawer-backdrop {{
    display: none; position: fixed; inset: 0; background: rgba(0,0,0,0.62); z-index: 90;
  }}
  .drawer {{
    display: none; position: fixed; top: 0; right: 0; bottom: 0; width: min(560px, 94vw);
    background: #0a1421; border-left: 2px solid var(--accent); z-index: 100;
    padding: 16px 18px; overflow-y: auto;
  }}
  .drawer.open, .drawer-backdrop.open {{ display: block; }}
  .drawer h3 {{ margin: 0 0 8px; color: var(--accent); display: flex; align-items: center; gap: 8px; }}
  .close-btn {{
    margin-left: auto; background: #3b171b; color: #ffb4b4; border: 1px solid #8a3038;
    border-radius: 4px; padding: 3px 10px; cursor: pointer;
  }}
  .hidden {{ display: none !important; }}
  .stat-line {{ font-size: 12px; color: var(--muted); margin-bottom: 10px; }}
</style>
</head>
<body>
<header>
  <h1>湮灭：以太纪元 · 开发者全量工艺链手册</h1>
  <span class="badge" id="statBadge">加载中...</span>
  <div class="tabs">
    <button class="tab-btn active" data-tab="chains">① 一条一条核心工艺链（全展开）</button>
    <button class="tab-btn" data-tab="nodes">② 54 科技节点逐条明细</button>
    <button class="tab-btn" data-tab="recipes">③ 全部真实 JSON 配方检索</button>
    <button class="tab-btn" data-tab="reactions">④ 11 元素 × 55 反应表</button>
  </div>
</header>

<div class="toolbar">
  <input id="searchInput" type="search" placeholder="搜索物品名 / 英文 ID / 机台名（例如：钢板、粉碎机、uranium、雷纹）..." />
  <select id="machineFilter" class="hidden"><option value="">全部机台与工作台</option></select>
  <span style="font-size:12px;color:var(--muted)">提示：点击任意物品胶囊即可展开该物品的【上游来源 + 下游用途】完整关联链</span>
</div>

<main>
  <div id="view-chains"></div>
  <div id="view-nodes" class="hidden"></div>
  <div id="view-recipes" class="hidden"></div>
  <div id="view-reactions" class="hidden"></div>
</main>

<div class="drawer-backdrop" id="drawerBackdrop"></div>
<aside class="drawer" id="itemDrawer">
  <h3><img id="drawerIcon" class="mini-icon" alt="" /><span id="drawerTitle">物品详情</span><button class="close-btn" id="drawerClose">关闭 ×</button></h3>
  <div class="stat-line" id="drawerId"></div>
  <h4 style="color:var(--accent2);margin:12px 0 6px">▲ 上游来源（怎么造出来）</h4>
  <div id="drawerSources"></div>
  <h4 style="color:var(--warn);margin:14px 0 6px">▼ 下游用途（能用来造什么）</h4>
  <div id="drawerUsages"></div>
</aside>

<script>
const DATA = {payload_js};
const ICONS = DATA.icons || {{}};
const esc = s => String(s || "").replace(/[&<>"]/g, c => ({{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}}[c]));

function iconHtml(id) {{
  const uri = ICONS[id];
  return uri ? `<img src="${{uri}}" alt="" />` : '';
}}

function pillHtml(id, label, extraCls = '') {{
  return `<span class="step-pill ${{extraCls}}" data-item-id="${{esc(id)}}" data-item-name="${{esc(label)}}">${{iconHtml(id)}}<span>${{esc(label)}}</span></span>`;
}}

document.getElementById('statBadge').textContent =
  `开发全量视图 · ${{DATA.sections.reduce((a,s)=>a+s.chains.length,0)}} 条主干工艺链 · ${{DATA.nodes.length}} 节点 · ${{DATA.recipes.length}} 条真实 JSON 配方 · ${{DATA.reactions.length}} 种双元素反应`;

// Populate machine filter
const machines = [...new Set(DATA.recipes.map(r => r.machine))].sort();
const mf = document.getElementById('machineFilter');
machines.forEach(m => {{
  const opt = document.createElement('option');
  opt.value = m; opt.textContent = m;
  mf.appendChild(opt);
}});

let currentTab = 'chains';

function renderChains(q) {{
  const ql = q.trim().toLowerCase();
  const toc = `<div class="toc">${{DATA.sections.map(s => `<a href="#sec-${{s.id}}">${{esc(s.title)}}</a>`).join('')}}</div>`;
  let html = toc;
  for (const sec of DATA.sections) {{
    const matched = sec.chains.filter(ch => {{
      if (!ql) return true;
      const blob = (ch.label + ' ' + ch.tag + ' ' + ch.steps.map(x => x.text + ' ' + x.item + ' ' + x.via).join(' ') + ' ' + (ch.branches || []).join(' ')).toLowerCase();
      return blob.includes(ql);
    }});
    if (!matched.length) continue;
    html += `<section class="chain-sec" id="sec-${{sec.id}}">
      <div class="sec-head"><h2>${{esc(sec.title)}}</h2><span class="badge">${{matched.length}} 条</span></div>
      <p class="sec-desc">${{esc(sec.desc)}}</p>`;
    for (const ch of matched) {{
      html += `<div class="chain-card">
        <div class="chain-title"><span>${{esc(ch.label)}}</span><span class="chain-tag">${{esc(ch.tag)}}</span></div>
        <div class="flow-row">`;
      ch.steps.forEach((st, idx) => {{
        html += pillHtml(st.item, st.text, idx === ch.steps.length - 1 ? 'out-pill' : '');
        if (idx < ch.steps.length - 1) {{
          html += `<span class="arrow-box"><span class="arrow-via">${{esc(st.via)}}</span><span class="arrow-sym">────▶</span></span>`;
        }}
      }});
      html += `</div>`;
      if (ch.branches && ch.branches.length) {{
        html += `<div class="branches">${{ch.branches.map(b => `<div>↳ ${{esc(b)}}</div>`).join('')}}</div>`;
      }}
      html += `</div>`;
    }}
    html += `</section>`;
  }}
  document.getElementById('view-chains').innerHTML = html || '<p class="stat-line">无匹配工艺链。</p>';
}}

function renderNodes(q) {{
  const ql = q.trim().toLowerCase();
  let html = '';
  for (const era of DATA.eras) {{
    const list = DATA.nodes.filter(n => n.era === era.era && (!ql || (n.title + ' ' + n.description + ' ' + n.icon + ' ' + (n.chains||[]).join(' ')).toLowerCase().includes(ql)));
    if (!list.length) continue;
    html += `<section class="chain-sec">
      <div class="sec-head"><h2 style="color:${{era.color}}">${{era.code}} · ${{esc(era.name)}}</h2><span class="badge">${{esc(era.subtitle)}}</span></div>`;
    for (const n of list) {{
      html += `<div class="chain-card" style="border-left-color:${{era.color}}">
        <div class="chain-title">
          <span style="display:flex;align-items:center;gap:8px">${{pillHtml(n.icon, n.title)}}</span>
          <span class="chain-tag">${{n.advancementId || '辅助节点'}}</span>
        </div>
        <div style="font-size:12.5px;color:var(--muted);margin-bottom:6px">${{esc(n.description)}}</div>
        <div class="branches">
          ${{(n.chains || []).map(c => `<div>▸ ${{esc(c)}}</div>`).join('')}}
        </div>
      </div>`;
    }}
    html += `</section>`;
  }}
  document.getElementById('view-nodes').innerHTML = html || '<p class="stat-line">无匹配节点。</p>';
}}

function recipeRowHtml(r) {{
  const ins = r.inputs.map(i => pillHtml(i.id, `${{i.name}} ×${{i.count}}`)).join('<span class="plus">+</span>');
  const out = pillHtml(r.output.id, `${{r.output.name}} ×${{r.output.count}}`, 'out-pill');
  return `<div class="recipe-row">
    <span class="machine-tag">${{esc(r.machine)}}</span>
    ${{ins}}
    <span class="arrow-sym">──▶</span>
    ${{out}}
  </div>`;
}}

function renderRecipes(q) {{
  const ql = q.trim().toLowerCase();
  const mval = mf.value;
  const filtered = DATA.recipes.filter(r => {{
    if (mval && r.machine !== mval) return false;
    if (!ql) return true;
    const blob = (r.machine + ' ' + r.id + ' ' + r.output.name + ' ' + r.output.id + ' ' + r.inputs.map(i => i.name + ' ' + i.id).join(' ')).toLowerCase();
    return blob.includes(ql);
  }});
  const cap = 260;
  let html = `<div class="stat-line">共匹配 <b>${{filtered.length}}</b> / ${{DATA.recipes.length}} 条真实 JSON 配方${{filtered.length > cap ? `（当前展示前 ${{cap}} 条，请输入关键词或选择机台进一步筛选）` : ''}}</div>`;
  html += filtered.slice(0, cap).map(recipeRowHtml).join('');
  document.getElementById('view-recipes').innerHTML = html;
}}

function renderReactions() {{
  const els = DATA.elements;
  const map = {{}};
  DATA.reactions.forEach(r => {{
    map[r.a + '|' + r.b] = r;
    map[r.b + '|' + r.a] = r;
  }});
  let html = `<section class="chain-sec">
    <div class="sec-head"><h2>11 平等本征元素精炼路线总览</h2></div>
    <div class="branches" style="margin-bottom:14px">
      ${{els.map(e => `<div><b style="color:${{e.color}}">[${{e.zh}} / ${{e.en}}]</b> 所属维度：${{esc(e.dim)}} · 精炼工艺：${{esc(e.route)}}</div>`).join('')}}
    </div>
    <div class="sec-head"><h2>11 × 11 双元素 55 反应速查矩阵</h2></div>
    <div style="overflow-x:auto"><table class="matrix"><thead><tr><th>元素</th>${{els.map(e => `<th style="color:${{e.color}}">${{e.zh}}</th>`).join('')}}</tr></thead><tbody>`;
  for (const rEl of els) {{
    html += `<tr><th style="color:${{rEl.color}}">${{rEl.zh}}</th>`;
    for (const cEl of els) {{
      if (rEl.id === cEl.id) {{ html += `<td style="color:#364b63">—</td>`; continue; }}
      const rx = map[rEl.id + '|' + cEl.id];
      html += rx ? `<td title="${{esc(rx.desc)}}"><b>${{esc(rx.name)}}</b></td>` : `<td>—</td>`;
    }}
    html += `</tr>`;
  }}
  html += `</tbody></table></div></section>`;
  document.getElementById('view-reactions').innerHTML = html;
}}

function openItemDrawer(itemId, itemName) {{
  document.getElementById('drawerTitle').textContent = itemName || itemId;
  document.getElementById('drawerId').textContent = `物品 ID: ${{itemId}}`;
  const ic = document.getElementById('drawerIcon');
  if (ICONS[itemId]) {{ ic.src = ICONS[itemId]; ic.style.display = 'inline'; }} else {{ ic.style.display = 'none'; }}

  const sources = DATA.recipes.filter(r => r.output.id === itemId);
  const usages = DATA.recipes.filter(r => r.inputs.some(i => i.id === itemId));
  document.getElementById('drawerSources').innerHTML = sources.length
    ? sources.map(recipeRowHtml).join('')
    : '<p class="stat-line">（无直接 JSON 合成/机台配方，可能为原矿采集、化工多相流体产线或 Boss 掉落）</p>';
  document.getElementById('drawerUsages').innerHTML = usages.length
    ? usages.slice(0, 80).map(recipeRowHtml).join('')
    : '<p class="stat-line">（暂未作为 JSON 配方原料，可能为终局成品或终端/多方块耗材）</p>';

  document.getElementById('itemDrawer').classList.add('open');
  document.getElementById('drawerBackdrop').classList.add('open');
}}

function closeDrawer() {{
  document.getElementById('itemDrawer').classList.remove('open');
  document.getElementById('drawerBackdrop').classList.remove('open');
}}

document.getElementById('drawerClose').onclick = closeDrawer;
document.getElementById('drawerBackdrop').onclick = closeDrawer;
document.addEventListener('click', e => {{
  const pill = e.target.closest('.step-pill');
  if (pill && pill.dataset.itemId) {{
    openItemDrawer(pill.dataset.itemId, pill.dataset.itemName);
  }}
}});

function refresh() {{
  const q = document.getElementById('searchInput').value;
  if (currentTab === 'chains') renderChains(q);
  else if (currentTab === 'nodes') renderNodes(q);
  else if (currentTab === 'recipes') renderRecipes(q);
}}

document.querySelectorAll('.tab-btn').forEach(btn => {{
  btn.onclick = () => {{
    currentTab = btn.dataset.tab;
    document.querySelectorAll('.tab-btn').forEach(b => b.classList.toggle('active', b === btn));
    ['chains','nodes','recipes','reactions'].forEach(t => {{
      document.getElementById('view-' + t).classList.toggle('hidden', t !== currentTab);
    }});
    mf.classList.toggle('hidden', currentTab !== 'recipes');
    refresh();
  }};
}});

document.getElementById('searchInput').addEventListener('input', refresh);
mf.addEventListener('change', refresh);

renderChains('');
renderReactions();
</script>
</body>
</html>
"""


def main() -> None:
    data, all_recipes = build_tech_tree_data()
    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    icons = collect_icons(data, all_recipes)
    OUT_HTML.parent.mkdir(parents=True, exist_ok=True)
    html = build_developer_html(data, all_recipes, icons)
    OUT_HTML.write_text(html, encoding="utf-8")

    print(f"[OK] Generated {OUT_JSON.relative_to(ROOT)} ({len(data['nodes'])} nodes with step-by-step chains, {len(data['reactions'])} reactions)")
    print(f"[OK] Generated {OUT_HTML.relative_to(ROOT)} ({len(html.encode('utf-8')) / 1024:.1f} KB, {len(all_recipes)} real recipes, {len(icons)} embedded pixel icons)")


if __name__ == "__main__":
    main()
