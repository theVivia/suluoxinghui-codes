#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Unified Tech Tree Data & Developer End-to-End Connected Process Graph Generator (v6.3)
--------------------------------------------------------------------------------------
Generates BOTH:
  1. `src/main/resources/assets/annihilation/ui/tech_tree.json`
     — Consumed by in-game `UegTechTreeScreen.java` (54 nodes with step-by-step `chains`).
  2. `docs/tech-tree/index.html`
     — Developer-first, zero-dependency, offline-ready **UNIFIED CONNECTED ITEM-LEVEL DAG**:
       * Wires ALL real items, fluids, and machines into ONE single end-to-end connected graph
         (from raw ores & E0 tools all the way through Mk.I~V, nuclear, 11 elements, fusion,
         antimatter, singularity, Boss & E6 dual-ring world reboot — ZERO disconnected sections!);
       * Every edge carries its real machine/method label (`粉碎机`, `电炉`, `×9`, `压板机/锻造锤`,
         `合金炉 Mk.I~V`, `工作台`, `离心机`, `酸浸釜`, `深冷塔`, `冻干机`, `热等静压`, etc.);
       * Hover/click ANY node to light up its full transitive upstream chain (back to raw ores)
         + full transitive downstream chain (forward to E6), or isolate that subgraph in 1 click!
       * Also includes full searchable 1017+ real JSON recipe table & 55-reaction matrix tabs.

Strict font rule: open-source Noto Sans SC / Source Han Sans SC / sans-serif ONLY (no commercial fonts).
"""
from __future__ import annotations

import base64
import collections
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

SWIMLANES = [
    {"id": 0, "name": "基础金属与冶钢（原矿 → 粉 → 锭 → 块/板/齿/粒/圈）", "color": "#38BDF8"},
    {"id": 1, "name": "时代钥匙主干（E0 工具 → 钢/雷纹/暮影/星核/虚界/湮灭外壳 & Mk.I~V 六机）", "color": "#F5B841"},
    {"id": 2, "name": "能源发电、核裂变 PUREX、制酸/电解与托卡马克聚变", "color": "#34D399"},
    {"id": 3, "name": "11 平等本征元素（EP 捕集 → 4 路化工精炼 → EC 热等静压 → 双元素母材 & 神兵）", "color": "#5CE89A"},
    {"id": 4, "name": "单晶硅、以太相位、物质/反物质、奇点、Boss 与 E6 双环复原", "color": "#F472B6"},
    {"id": 5, "name": "工业管网（T1~T5 细管）、架空拉线、算力终端与维度折跃门", "color": "#A78BFA"},
]

NODE_SPECS: list[tuple[str, int, str, float, float, list[str] | None, str, dict[str, Any] | None]] = [
    ("e0_terminal", 0, "industry", 0.0, 0.5, [], "放置算力终端并投入启动光盘零耗能解锁 E1",
     {"title": "UEG 数据衍化算力终端", "description": "放置【UEG 数据衍化算力终端】投入【休眠舱启动光盘】零耗能破译 E1 蓝图；用铁锭制锻造锤/锉刀/钳子手工处理全 12 种基础金属与钢。",
      "icon": "annihilation:data_research_terminal", "frame": "goal"}),
    ("ueg_architecture", 0, "explore", 0.0, 6.2, ["e0_terminal"], "使用切石机批量加工 136 种 UEG 科幻建筑与 3D 内饰",
     {"title": "UEG 136 种科幻建筑与内饰", "description": "切石机加工暗钛装甲、微晶白瓷、氧化铜桁架、11 元素徽章砖与 3D 家具。",
      "icon": "annihilation:ueg_element_orrery", "frame": "task"}),

    ("root", 1, "industry", 1.2, 0.5, ["e0_terminal"], "锻造第一块钢外壳，正式步入 E1 重工业纪元", None),
    ("e1_power", 1, "energy", 1.2, 2.2, ["root"], "搭建燃炉产能机与导能管网，输出第一束工业能流", None),
    ("ueg_wire_grid", 1, "energy", 2.2, 2.8, ["e1_power"], "架设 19 种线圈物理导线、中继塔、12m 无线供能桩与充能底座",
     {"title": "架空输能能网与无线供能桩", "description": "拉线卷轴消耗 19 种线圈架设物理悬链导线（18~64m，8k~500M E/t），配合中继塔（纯有线）、12m 无线供能桩与充能底座供能。",
      "icon": "annihilation:ueg_wireless_power_hub", "frame": "goal"}),
    ("cat_upgrades", 1, "industry", 2.2, 1.3, ["e1_power"], "在终端 CAT 槽依次安装 Mk.I~Mk.IV 算力配件以解锁 E2~E6 纪元",
     {"title": "算力配件 Mk.I ~ Mk.IV", "description": "制造并插入算力终端 CAT 槽，逐阶破译 E2~E6 纪元蓝图。",
      "icon": "annihilation:compute_module_t1", "frame": "goal"}),

    ("e2_key", 2, "industry", 3.0, 0.5, ["e1_power", "cat_upgrades"], "合成雷纹合金外壳，解锁 E2 化工与核能设备", None),
    ("chlor_alkali", 2, "energy", 3.9, 1.9, ["e2_key"], "建造工业电解槽，打通氯碱与霍尔炼铝工艺线", None),
    ("coolant_loop", 2, "energy", 3.9, 2.9, ["e2_key"], "建造冷却液加工器，建立氟化冷却循环", None),
    ("acid_leaching", 2, "energy", 4.8, 1.9, ["chlor_alkali"], "建造湿法制酸釜与酸浸反应釜，量产浓硫酸与氢氟酸", None),
    ("wasteland_gate", 2, "explore", 3.2, 6.2, ["e2_key"], "建造旧世焦土折跃门，前往核废土采集 3× 富矿并探索 地/凋 分研院",
     {"title": "旧世焦土折跃门（核废土）", "description": "折跃至【核废土旧世】(E2-E3)：3× 铀/钨/钴/萤石富矿带，坐落 地/凋 两座 169×159 超级分研院。",
      "icon": "annihilation:wasteland_gate_controller", "frame": "goal"}),
    ("hunt_pyroclast", 2, "explore", 4.3, 6.8, ["wasteland_gate"], "在核废土讨伐熔核锻造傀儡获取硫与矿渣", None),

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

    ("e5_key", 5, "industry", 9.6, 0.5, ["antimatter_sky", "cz_wafer"], "合成虚界合金外壳，开启 E5 正反物质湮灭纪元", None),
    ("collider_online", 5, "energy", 10.4, 1.1, ["e5_key"], "在 4 座磁约束环保护下启动正反物质湮灭反应腔（0% 爆炸）", None),
    ("annihilation_power", 5, "energy", 11.2, 1.5, ["collider_online"], "建造正反物质湮灭产能核（10M~250M E/t）", None),
    ("singularity_forge", 5, "industry", 11.1, 0.5, ["collider_online", "matter_comp"], "视界奇点压制机坍缩出第一颗湮灭奇点", None),
    ("nexus_starport", 5, "explore", 10.1, 6.2, ["aether_gate", "singularity_forge"], "登上 249×245 双界沙漏总控星港圣殿迎战最终 Boss",
     {"title": "双界沙漏总控星港圣殿 (249×245)", "description": "以太彼岸中心全档唯一太空城巨构：120 格星环决战场、4 磁极尖塔、黄金纪元总博物馆与 5×5 奇点祭坛。",
      "icon": "annihilation:aether_altar_core", "frame": "goal"}),
    ("slay_devourer", 5, "explore", 11.1, 6.2, ["nexus_starport", "singularity_forge"], "星港祭坛投入湮灭奇点击败 4200 HP 以太吞噬者", None),

    ("e6_key", 6, "industry", 12.1, 0.5, ["slay_devourer"], "合成终极湮灭合金外壳，破译 E6 终局科技", None),
    ("annihilation_sword", 6, "element", 12.1, 4.1, ["singularity_forge", "e6_key"], "锻造终局神剑【湮灭之剑】", None),
    ("annihilation_armor", 6, "element", 12.1, 4.9, ["singularity_forge", "e6_key"], "锻造四件套飞行神甲【湮灭战甲】", None),
    ("e6_graduation", 6, "industry", 13.0, 2.0, ["e6_key", "annihilation_power"], "点亮空元造物炉（100M E/t 零损复制）", None),
    ("world_reboot_dual_ring", 6, "explore", 13.0, 3.6, ["e6_graduation"], "双环共振运行世界环境库与世界基因库将主世界恢复为生机勃勃的世界", None),
]

NODE_CHAINS: dict[str, list[str]] = {
    "e0_terminal": [
        "开局休眠舱启动光盘 ─(算力终端 I1 槽 · 0耗能)→ 解锁 E1 工业蓝图",
        "铁锭+木棍 ─(工作台)→ 锻造锤(块→板) / 锉刀(锭→齿) / 钳子(粒→圈)",
        "全 12 种基础金属+钢：原矿 ─(熔炉)→ 金属锭 ─(9×块→锻造锤)→ 金属板 | ─(锉刀)→ 齿轮 | ─(9粒→钳子)→ 线圈",
    ],
    "ueg_architecture": ["铁锭 / 铜锭 / 石头 / 玻璃 ─(切石机)→ 136 种 UEG 科幻建筑块与 3D 定制家具"],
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
    "chlor_alkali": ["水 + 盐/矿粉 ─(工业电解槽)→ 烧碱 / 氯气 / 氢气 / 高产铝锭 (霍尔电解)"],
    "coolant_loop": ["萤石矿 ─(粉碎机)→ 萤石粉 + 水 ─(冷却液加工器)→ 工业冷却液 (供裂变堆/深冷塔/以太塔)"],
    "acid_leaching": [
        "硫粉 + 水 ─(湿法制酸釜)→ 浓硫酸；萤石粉 + 浓硫酸 ─(湿法制酸釜)→ 氢氟酸 (AHF)",
        "粗精矿/乏燃料棒 + 浓酸 ─(酸浸反应釜)→ 高纯浸出液 / PUREX 回收空棒与贫铀",
    ],
    "wasteland_gate": ["旧世焦土折跃门 ─(右键折跃)→ 核废土旧世 (3× 铀/钨/钴/萤石富矿 + 地/凋 超级分研院)"],
    "hunt_pyroclast": ["核废土/高温区 ─(击杀熔核锻造傀儡)→ 工业硫粉与矿渣"],
    "e3_key": [
        "雷纹合金×1 + 铅×3 + 镍×3 + 萤石粉×3 ─(合金冶炼炉 Mk.II)→ 暮影合金锭",
        "暮影合金锭 ─(压板/切齿/绕线)→ 暮影板/齿/圈 ─(工作台)→ 暮影电路板 + 暮影合金外壳 (升级自雷纹外壳)",
    ],
    "matter_comp": ["钨矿 ─(粉碎机→电炉)→ 钨锭×64 ─(重子物质压缩机)→ 物质团 ×1"],
    "fission_online": [
        "铀矿 ─(粉碎机)→ 铀粉 ─(工业离心机)→ 浓缩铀 + 贫铀",
        "空燃料棒 + 浓缩铀 ─(燃料组装机)→ 单芯/六联核燃料棒",
        "核燃料棒 + 冷却液/液态以太 ─(核裂变反应堆多方块)→ 大功率产能 (液态以太 2× 超频) + 乏燃料棒",
    ],
    "purex_cycle": ["乏燃料棒 ─(酸浸反应釜 PUREX)→ 空燃料棒 + 贫铀 ─(逆流萃取箱)→ 再生浓缩铀 + 凋相原料"],
    "hunt_wraith": ["核废土辐射带 ─(讨伐衰变辐射畸变体)→ 凋相粗精矿与核素战利品"],
    "ep_capture": [
        "溶剂 (水 1× / 冷却液 2× / 液态以太 4×) ─(EP 环境多相捕集塔)→ 11 种平等元素粗精矿",
        "将 EP 塔建在分研院【元素谐振核心】12m 内 ─(谐振)→ 该元素产出概率锁定 85%",
    ],
    "sx_line": ["火/雷/地粗精矿 + 酸浸液 ─(酸浸反应釜)→ 酸浸浆料 ─(逆流萃取箱 + P507)→ 火/雷/地精炼体"],
    "cryo_line": ["冰/水/风粗精矿 + 冷却液 ─(林德双塔深冷精馏塔)→ 冰/水/风精炼体 (+ 副产聚变氘气瓶)"],
    "institute_monument": ["主世界 7 座 (火/冰/水/雷/风/木/生) + 核废土 2 座 (地/凋) + 以太彼岸 2 座 (光/空) = 11 座唯一分研院"],
    "sanctum_discovery": ["攻略分研院中庭守卫 / 地下金库 ─(拾取)→ 对应元素统御定标芯片 (作模具永不消耗)"],
    "hunt_guardian": ["分研院 Boss 战 (950 HP · 50% 血量需双元素反应破盾) ─(击败)→ 统御定标芯片 + 相位引擎残片"],
    "lore_collector": ["探索分研院博物馆与星港总馆展柜 ─(收集)→ #01~#08 UEG 加密黑匣子日志"],
    "hunt_phase_jelly": ["高空 / 以太彼岸 ─(击杀相位织网水母)→ 风相粗精矿 + 相位引擎残片"],
    "e4_key": [
        "暮影合金×1 + 铝×3 + 金×3 + 银×3 + 下界之星×1 ─(合金冶炼炉 Mk.III)→ 星核合金锭",
        "星核合金锭 ─(压板/切齿/绕线)→ 星核板/齿/圈 ─(工作台)→ 星核电路板 + 星核合金外壳 (升级自暮影外壳)",
    ],
    "cz_wafer": [
        "石英/三氯氢硅 ─(柴氏单晶拉制炉)→ 9N 单晶硅棒 ─(齿轮加工机 Mk.IV/V 切片)→ 单晶硅晶圆 ×4~6",
        "单晶硅晶圆 ─(蚀刻/相位工艺)→ 高维相位晶圆 ─(合成)→ 高维相位集成电路",
    ],
    "antimatter_sky": ["物质团×1 + 下界之星×4 ─(高空反物质捕集器 · Y≥128 露天)→ 反物质团 ×1"],
    "deuterium_tritium": [
        "水相粗精矿 + 空耐压钢瓶 + 冷却液 ─(深冷精馏塔)→ 聚变氘气瓶",
        "锂粉×2 + 空耐压钢瓶 ─(以太相位反应塔)→ 聚变氚气瓶",
    ],
    "tokamak_fusion": ["聚变氘气瓶 + 聚变氚气瓶 ─(托卡马克聚变堆)→ 500k E/t (注入液态以太增压至 1M E/t)"],
    "aether_siphon": [
        "相位引擎残片 + 冷却液 ─(以太相位反应塔)→ 以太粉 + 液态以太",
        "以太粉 ─(电炉/合金炉 Mk.IV+)→ 以太相位锭 ─(压板/切齿/绕线)→ 以太板/齿/线圈",
    ],
    "liquid_aether_get": ["液态以太 ─(输入裂变堆/聚变堆)→ 2× 产能超频；─(输入 EP 塔)→ 4× 元素产出"],
    "infinite_aether": ["多桶液态以太 + 星核/相位组件 ─(合成)→ 无限以太源 (自动向邻格无限泵送液态以太)"],
    "sfe_bio": ["木/生/凋粗精矿 ─(-80°C 超临界真空冻干机)→ 木/生/凋无损精炼体 (严禁入电炉，入炉直接碳化废灰！)"],
    "ec_sinter": ["任意元素精炼体 + 任意工业金属/合金板包壳 ─(EC 热等静压烧结机)→ 对应本征元素压块"],
    "dual_catalysts": [
        "冰+雷压块 → 超导线圈；火+水 → 王水；地+火 → 第一壁；冰+地 → 约束衬套",
        "空+光压块 → 跨维折跃棱镜；生+凋压块 → 生灭双极奇点媒质 (E5 奇点核心料)",
    ],
    "first_blade": ["对应元素压块 + 合金组件 ─(工作台)→ 11 元素魔导战刃 (充能底座或无线核心补能)"],
    "first_railbow": ["元素压块 + 相位电路 ─(工作台)→ 11 元素 44m 电磁相位轨道狙击弓 (远程瞬发触发 55 反应)"],
    "first_artifact": ["元素压块 + 统御定标芯片 ─(工作台)→ 11 元素法器 (范围附着与辐射净化)"],
    "energy_core": ["相位电路 + 储能组件 ─(工作台)→ 随身无线供能核心 (放背包自动为全套神兵补能)"],
    "aether_gate": ["以太彼岸相位门 ─(右键折跃)→ 能量界·以太彼岸 (光/空分研院 + 249×245 双界沙漏总控星港圣殿)"],
    "hunt_voidspawn": ["以太彼岸 / 以太塔断冷失超 ─(清剿噬元生物)→ 以太粉与相位掉落"],
    "monument_beacon": ["UEG 遗迹重构信标 ─(放置在被毁遗迹原址 180m 内 + 跨维物料)→ 流式无损重建巨构"],
    "e5_key": [
        "星核合金×1 + 钨×3 + 铬×3 + 锂×3 + 钴×3 + 反物质团×1 ─(合金冶炼炉 Mk.IV)→ 虚界合金锭",
        "虚界合金锭 ─(压板/切齿/绕线)→ 虚界板/齿/圈 ─(工作台)→ 虚界电路板 + 虚界合金外壳 (升级自星核外壳)",
    ],
    "collider_online": ["4 座磁约束环 (5×4×5 内 0% 爆炸) + 物质团 + 反物质团 ─(正反物质湮灭反应腔)→ 湮灭粒 ─(×9)→ 湮灭物质锭"],
    "annihilation_power": ["物质团+反物质团 ─(湮灭产能核)→ 10M E/t | 湮灭锭+以太锭 → 50M E/t | 湮灭奇点 → 250M E/t"],
    "singularity_forge": ["物质团×8 + 反物质团×4 + 虚界合金×1 + 下界之星×1 (+ 稳定器提速) ─(视界奇点压制机)→ 湮灭奇点"],
    "nexus_starport": ["以太彼岸 (0, 96, 0) ─(登临星港圣殿 120m 天体星盘祭坛)→ 布置 4 磁约束环 + 4 奇点稳定器"],
    "slay_devourer": ["手持湮灭奇点右键 5×5 祭坛核心 ─(召唤并击败 4200 HP 以太吞噬者)→ 失控相位核心 + 世界基因种"],
    "e6_key": [
        "湮灭物质锭×1 + 钨锭×1 + 虚界合金锭×1 ─(合金冶炼炉 Mk.V)→ 湮灭合金锭",
        "湮灭合金锭 ─(压板/切齿/绕线)→ 湮灭板/齿/圈 ─(工作台)→ 湮灭电路板 + 湮灭合金外壳 (升级自虚界外壳)",
    ],
    "annihilation_sword": ["湮灭合金 + 湮灭奇点 + 失控相位核心 ─(工作台)→ 终局冠名神兵【湮灭之剑】"],
    "annihilation_armor": ["湮灭合金板 + 虚界组件 ─(工作台)→ 湮灭战甲四件套 (永不磨损 + 永久飞行 + 负面免疫)"],
    "e6_graduation": ["失控相位核心 + 湮灭合金外壳 + 湮灭产能核 250M E/t 供能 ─(空元造物炉 · 100M E/t)→ 零损复制任意物品"],
    "world_reboot_dual_ring": [
        "世界环境库还原终端 (地/水/风压块 + 60k E/t) ─(逐环 6→96m)→ 封堵虚空裂隙、修复岩层沃土清泉",
        "世界基因库复苏终端 (世界基因种 + 50k E/t · 32m 内双环共振) ─(同步 96m)→ 覆绿生林、和平生灵回归",
    ],
}

VANILLA_ZH = {
    "iron_ingot": "铁锭", "copper_ingot": "铜锭", "gold_ingot": "金锭", "redstone": "红石",
    "redstone_block": "红石块", "glass": "玻璃", "glass_pane": "玻璃板", "tinted_glass": "遮光玻璃",
    "obsidian": "黑曜石", "deepslate": "深板岩", "smooth_quartz": "平滑石英", "sea_lantern": "海晶灯",
    "glowstone_dust": "荧石粉", "nether_star": "下界之星", "end_crystal": "末地水晶",
    "hopper": "漏斗", "piston": "活塞", "iron_block": "铁块", "copper_block": "铜块", "gold_block": "金块",
    "iron_nugget": "铁粒", "gold_nugget": "金粒", "coal": "煤炭", "sand": "沙子", "stick": "木棍",
    "blast_furnace": "高炉", "furnace": "熔炉", "anvil": "铁砧", "water_bucket": "水桶",
    "iron_ore": "铁矿/深板岩铁矿", "deepslate_iron_ore": "深板岩铁矿",
    "copper_ore": "铜矿/深板岩铜矿", "deepslate_copper_ore": "深板岩铜矿",
    "gold_ore": "金矿/深板岩金矿", "deepslate_gold_ore": "深板岩金矿",
    "diamond": "钻石", "emerald": "绿宝石", "quartz": "下界石英", "netherrack": "下界岩",
    "stone": "石头", "cobblestone": "圆石", "diamond_ore": "钻石矿", "emerald_ore": "绿宝石矿",
    "coal_ore": "煤矿", "redstone_ore": "红石矿", "lapis_ore": "青金石矿",
    "nether_quartz_ore": "下界石英矿", "lapis_lazuli": "青金石",
    "ender_pearl": "末影珍珠", "blaze_rod": "烈焰棒", "blaze_powder": "烈焰粉",
    "lightning_rod": "避雷针", "beacon": "信标", "lodestone": "磁石", "netherite_ingot": "下界合金锭",
    "ice": "冰", "blue_ice": "蓝冰", "packed_ice": "浮冰", "snow_block": "雪块",
    "crying_obsidian": "哭泣的黑曜石", "amethyst_shard": "紫水晶碎片", "echo_shard": "回响碎片",
    "bucket": "铁桶", "cauldron": "炼药锅", "iron_bars": "铁栏杆", "chain": "锁链",
    "comparator": "红石比较器", "repeater": "红石中继器", "observer": "侦测器",
    "glowstone": "荧石", "end_stone": "末地石", "magma_block": "岩浆块",
    "nether_brick": "下界砖", "prismarine_crystals": "海晶砂粒", "soul_sand": "灵魂沙",
    "moss_block": "苔藓块", "oak_sapling": "树苗", "bone_meal": "骨粉",
    "slime_ball": "粘液球", "gunpowder": "火药", "clay_ball": "粘土球",
}

RECIPE_TYPE_ZH = {
    "minecraft:crafting_shaped": "工作台",
    "minecraft:crafting_shapeless": "工作台",
    "minecraft:smelting": "熔炉",
    "minecraft:blasting": "高炉",
    "minecraft:stonecutting": "切石机",
    "annihilation:centrifuge": "工业离心机",
    "annihilation:fuel_assembler": "燃料组装机",
}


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
    return [{"a": a.lower(), "b": b.lower(), "name": zh_name, "desc": desc} for _, a, b, zh_name, desc in pat.findall(src)]


def load_zh_lang() -> dict[str, str]:
    p = GEN_ASSETS / "lang" / "zh_cn.json"
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else {}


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
    if ns == "fluid":
        return {
            "coolant": "工业冷却液",
            "sulfuric_acid": "浓硫酸 (H2SO4)",
            "hydrofluoric_acid": "氢氟酸 (AHF)",
            "p507_extractant": "P507 萃取剂",
            "liquid_aether": "液态以太",
            "water": "工业纯水",
        }.get(path, path)
    if ns == "event":
        return {
            "aether_devourer": "以太吞噬者 (Boss · 4200HP)",
            "e1_energy": "E1 工业能流 (1.2k E/t)",
            "e2_fission_power": "E2 核裂变能流 (液态以太2×)",
            "e3_fusion_power": "E3/E4 聚变能流 (500k~1M E/t)",
            "e5_annihilation_power": "E5 湮灭能流 (10M~250M E/t)",
            "world_rebooted": "主世界双环复原 (96m 生态重生)",
        }.get(path, path)
    return VANILLA_ZH.get(path, path)


def extract_all_recipes(zh: dict[str, str]) -> tuple[dict[str, list[dict[str, Any]]], list[dict[str, Any]]]:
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


def canonical_node_id(iid: str) -> str:
    """Fold deepslate_*_ore into its base *_ore node so the graph stays compact and clean."""
    if ":deepslate_" in iid and iid.endswith("_ore"):
        ns, p = iid.split(":", 1)
        return f"{ns}:{p.replace('deepslate_', '', 1)}"
    return iid


BASIC_METALS = ("iron", "copper", "gold", "tin", "silver", "aluminium", "lead", "nickel", "cobalt", "chromium", "tungsten", "steel")
ALLOYS = ("thundervein_alloy", "duskshade_alloy", "starheart_alloy", "voidreach_alloy", "annihilation_alloy")
ELEMENT_IDS = [e["id"] for e in CANONICAL_ELEMENTS]


def classify_lane_and_era(nid: str) -> tuple[int, int]:
    """Assign (swimlane_idx, era) for clean visual organization on the unified connected canvas."""
    if nid.startswith("fluid:"):
        if "aether" in nid:
            return (4, 4)
        return (2, 2)
    if nid.startswith("event:"):
        if "e1" in nid:
            return (2, 1)
        if "e2" in nid:
            return (2, 2)
        if "e3" in nid:
            return (2, 4)
        if "annihilation_power" in nid:
            return (2, 5)
        if "devourer" in nid:
            return (4, 5)
        return (4, 6)

    p = nid.split(":", 1)[-1]
    # Lane 5: pipes, wires, terminal, compute modules, gates, beacons
    if any(k in p for k in ("_pipe", "pipe_", "wire_spool", "power_pylon", "relay_post", "wireless_power_hub",
                            "charging_dock", "omni_wrench", "data_research_terminal", "startup_disc",
                            "compute_module", "gate_controller", "restoration_beacon", "glass_pane")):
        if "t5" in p or "voidreach" in p or "annihilation" in p or "t4" in p:
            return (5, 5 if ("t5" in p or "voidreach" in p or "annihilation" in p) else 4)
        if "aether_realm" in p or "beacon" in p or "t3" in p or "starheart" in p:
            return (5, 4)
        if "t3" in p or "duskshade" in p:
            return (5, 3)
        if "wasteland" in p or "t2" in p or "thundervein" in p or "t1" in p:
            return (5, 2 if ("wasteland" in p or "thundervein" in p or "t2" in p) else 1)
        return (5, 1)

    # Lane 3: 11 elements, EP/SX/SFE/HIP, dual catalysts, weapons
    if any(p.startswith(el + "_") for el in ELEMENT_IDS) or any(k in p for k in (
            "element_purifier", "mixer_settler", "supercritical_lyophilizer", "hip_element_compressor",
            "duality_catalyst", "superconducting_coil", "aqua_regia", "first_wall", "confinement_liner",
            "warp_prism", "biosingularity", "energy_recovery", "annihilation_sword", "annihilation_helmet",
            "annihilation_chestplate", "annihilation_leggings", "annihilation_boots", "mastery_chip")):
        if "annihilation_" in p:
            return (3, 6)
        if any(k in p for k in ("blade", "railbow", "artifact", "duality", "warp_prism", "biosingularity", "superconducting", "first_wall", "confinement", "aqua_regia", "energy_recovery")):
            return (3, 4)
        if "element_block" in p or "hip_" in p or "supercritical" in p:
            return (3, 4)
        return (3, 3)

    # Lane 4: silicon, aether, matter/antimatter, singularity, boss, E6
    if any(k in p for k in ("aether", "silicon", "phase_", "czochralski", "mass_clump", "antimatter",
                            "matter_compressor", "annihilation_chamber", "singularity", "annihilation_nugget",
                            "annihilation_ingot", "annihilation_block", "rogue_phase", "world_gene",
                            "world_environment", "void_creation", "magnetic_confinement", "nether_star", "end_crystal")):
        if any(k in p for k in ("void_creation", "world_gene", "world_environment")):
            return (4, 6)
        if any(k in p for k in ("annihilation_", "singularity", "rogue_phase", "magnetic_confinement")):
            return (4, 5)
        if "matter_compressor" in p or "mass_clump" in p:
            return (4, 3)
        return (4, 4)

    # Lane 2: power, nuclear, coolant, acid, electrolysis, cryo, fusion
    if any(k in p for k in ("furnace_generator", "uranium", "fuel_rod", "centrifuge", "fuel_assembler",
                            "fission_reactor", "reactor_", "coolant", "fluorite", "sulfur", "electrolyzer",
                            "wet_acid", "chemical_leaching", "cryogenic", "deuterium", "tritium",
                            "tokamak", "lithium", "zeolite", "p507", "acid", "coal", "blaze", "water")):
        if "tokamak" in p or "deuterium" in p or "tritium" in p:
            return (2, 4)
        if "fission" in p or "reactor_" in p or "cryogenic" in p or "spent_fuel" in p or "depleted" in p:
            return (2, 3)
        if "furnace_generator" in p or "coal" in p:
            return (2, 1)
        return (2, 2)

    # Lane 1: E0 tools, alloys, circuit boards, casings, Mk.I~V machines
    if any(k in p for k in ("forging_hammer", "file", "pliers", "casing", "circuit_board",
                            "crusher_mk", "plate_press_mk", "gear_cutter_mk", "coil_former_mk",
                            "electric_furnace_mk", "alloy_smelter_mk")) or any(p.startswith(a) for a in ALLOYS):
        if "annihilation_alloy" in p or "mk5" in p:
            return (1, 6 if "annihilation_alloy" in p else 5)
        if "voidreach" in p or "mk4" in p:
            return (1, 5 if "voidreach" in p else 4)
        if "starheart" in p or "mk3" in p:
            return (1, 4 if "starheart" in p else 3)
        if "duskshade" in p or "mk2" in p:
            return (1, 3 if "duskshade" in p else 2)
        if "thundervein" in p:
            return (1, 2)
        if p in ("forging_hammer", "file", "pliers"):
            return (1, 0)
        return (1, 1)

    # Lane 0: basic metals & steel
    if any(p.startswith(m + "_") or p == m for m in BASIC_METALS):
        return (0, 0 if p.endswith("_ore") else 1)

    return (0, 0)


# Generic vanilla filler items to omit from polluting the graph with 80 edges from "stick" or "redstone"
IGNORE_FILLER_NODES = {
    "minecraft:stick", "minecraft:cobblestone", "minecraft:stone", "minecraft:glass",
    "minecraft:glass_pane", "minecraft:hopper", "minecraft:piston", "minecraft:furnace",
    "minecraft:blast_furnace", "minecraft:anvil", "minecraft:iron_bars", "minecraft:chain",
    "minecraft:bucket", "minecraft:cauldron", "minecraft:observer", "minecraft:repeater",
    "minecraft:comparator", "minecraft:redstone", "minecraft:glowstone_dust",
    "minecraft:obsidian", "minecraft:deepslate", "minecraft:smooth_quartz",
    "minecraft:tinted_glass", "minecraft:sea_lantern", "minecraft:sand",
    "minecraft:netherrack", "minecraft:coal_ore", "minecraft:diamond_ore",
    "minecraft:emerald_ore", "minecraft:lapis_ore", "minecraft:redstone_ore",
    "minecraft:nether_quartz_ore", "minecraft:coal", "minecraft:diamond",
    "minecraft:emerald", "minecraft:lapis_lazuli", "minecraft:blaze_powder",
    "minecraft:ender_pearl", "minecraft:lightning_rod", "minecraft:crying_obsidian",
    "minecraft:ice", "minecraft:blue_ice", "minecraft:packed_ice", "minecraft:snow_block",
    "minecraft:amethyst_shard", "minecraft:echo_shard", "minecraft:nether_brick",
    "minecraft:magma_block", "minecraft:soul_sand", "minecraft:moss_block",
    "minecraft:oak_sapling", "minecraft:bone_meal", "minecraft:slime_ball",
    "minecraft:gunpowder", "minecraft:clay_ball", "minecraft:prismarine_crystals",
    "minecraft:end_stone", "minecraft:glowstone", "minecraft:beacon", "minecraft:lodestone",
    "minecraft:netherite_ingot", "minecraft:blaze_rod", "minecraft:water_bucket",
    "minecraft:quartz", "minecraft:redstone_block",
}

# Keep only strategic vanilla anchor nodes (ores, iron/copper/gold metals, nether star, end crystal)
KEEP_VANILLA_NODES = {
    "minecraft:iron_ore", "minecraft:iron_ingot", "minecraft:iron_block", "minecraft:iron_nugget",
    "minecraft:copper_ore", "minecraft:copper_ingot", "minecraft:copper_block",
    "minecraft:gold_ore", "minecraft:gold_ingot", "minecraft:gold_block", "minecraft:gold_nugget",
    "minecraft:nether_star",
}


def build_unified_process_graph(all_recipes: list[dict[str, Any]], zh: dict[str, str]) -> dict[str, Any]:
    """
    Build ONE open, box-free, high-readability connected item-level DAG:
    1) Zero category boxes — domain is encoded purely via icon outer-ring color (`lane`).
    2) Compact ALAP pull-right + 6-pass global barycenter + horizontal chain straightening
       so every natural chain (原矿→粉→锭→块→板) renders as a crisp horizontal straight line.
    3) Smart local upstream reference nodes (`isRef=True`, sharing `canonicalId`) ONLY for
       long-span high-fanout staple inputs (outDegree>=3 and distant), NEVER breaking close
       neighbors or primary chains. Clicking any node or ref highlights ALL occurrences and
       ALL transitive upstream/downstream chains simultaneously!
    """
    nodes: dict[str, dict[str, Any]] = {}
    edge_map: dict[tuple[str, str], dict[str, Any]] = {}

    def ensure_node(nid: str) -> str:
        nid = canonical_node_id(nid)
        if nid not in nodes:
            lane, era = classify_lane_and_era(nid)
            nodes[nid] = {
                "id": nid,
                "canonicalId": nid,
                "isRef": False,
                "name": resolve_item_name(nid, zh),
                "lane": lane,
                "era": era,
            }
        return nid

    def add_edge(src: str, dst: str, label: str) -> None:
        src = canonical_node_id(src)
        dst = canonical_node_id(dst)
        if src == dst:
            return
        if src.startswith("minecraft:") and src not in KEEP_VANILLA_NODES:
            return
        if dst.startswith("minecraft:") and dst not in KEEP_VANILLA_NODES:
            return
        ensure_node(src)
        ensure_node(dst)
        key = (src, dst)
        if key not in edge_map:
            edge_map[key] = {"from": src, "to": dst, "labels": [label]}
        elif label and label not in edge_map[key]["labels"]:
            edge_map[key]["labels"].append(label)

    def family_label(rtype: str, rel: str) -> str:
        if rtype.startswith("annihilation:crusher_mk"):
            return "粉碎机"
        if rtype.startswith("annihilation:electric_furnace_mk"):
            return "电炉"
        if rtype.startswith("annihilation:plate_press_mk"):
            return "压板机"
        if rtype.startswith("annihilation:gear_cutter_mk"):
            return "切齿机"
        if rtype.startswith("annihilation:coil_former_mk"):
            return "绕线机"
        if rtype.startswith("annihilation:alloy_smelter_mk"):
            mk = rtype.split("mk")[-1]
            roman = {"1": "I", "2": "II", "3": "III", "4": "IV", "5": "V"}.get(mk, mk)
            return f"合金炉 Mk.{roman}"
        if "_plate_hammering" in rel:
            return "锻造锤"
        if "_gear_from_file" in rel:
            return "锉刀"
        if "_coil_from_pliers" in rel:
            return "钳子"
        return machine_label(rtype)

    for r in all_recipes:
        rel = r["id"]
        rtype = r["type"]
        if rtype == "minecraft:stonecutting" or rel.startswith("ueg_decor/"):
            continue
        if rel.endswith("_block_to_ingots") or rel.endswith("_ingot_from_nuggets"):
            continue
        out_id = canonical_node_id(r["output"]["id"])
        if rtype.startswith("annihilation:crusher_mk") and out_id.endswith("_dust"):
            in0 = r["inputs"][0]["id"] if r["inputs"] else ""
            if in0.endswith("_ingot"):
                continue
        if out_id.startswith("minecraft:") and out_id not in KEEP_VANILLA_NODES:
            continue
        p_out = out_id.split(":", 1)[-1]
        if p_out in ("diamond_dust", "emerald_dust", "coal_dust", "quartz_dust", "carbon_ash_slag"):
            continue
        if "_pipe" in p_out and not any(k in p_out for k in ("energy_pipe", "conductive_pipe")):
            continue
        if any(p_out.startswith(el + "_") and p_out.endswith(("_blade", "_railbow", "_artifact")) for el in ELEMENT_IDS):
            if not any(p_out.startswith(el + "_") for el in ("pyro_", "cryo_", "optico_", "voido_")):
                continue

        lbl = family_label(rtype, rel)
        for inp in r["inputs"]:
            in_id = canonical_node_id(inp["id"])
            if in_id in ("annihilation:forging_hammer", "annihilation:file", "annihilation:pliers") and (
                "_plate_hammering" in rel or "_gear_from_file" in rel or "_coil_from_pliers" in rel
            ):
                continue
            if in_id in ("annihilation:forging_hammer", "annihilation:file", "annihilation:pliers") and "_mk" in p_out and not p_out.endswith("_mk1"):
                continue
            add_edge(in_id, out_id, lbl)

    # Vanilla metal anchors
    for m in ("iron", "copper", "gold"):
        add_edge(f"minecraft:{m}_ore", f"minecraft:{m}_ingot", "熔炉/电炉")
        add_edge(f"minecraft:{m}_ingot", f"minecraft:{m}_block", "×9")
        if m != "copper":
            add_edge(f"minecraft:{m}_ingot", f"minecraft:{m}_nugget", "→9粒")
    add_edge("minecraft:iron_ingot", "annihilation:steel_ingot", "高炉/电炉")
    add_edge("minecraft:iron_ingot", "annihilation:forging_hammer", "工作台")
    add_edge("minecraft:iron_ingot", "annihilation:file", "工作台")
    add_edge("minecraft:iron_ingot", "annihilation:pliers", "工作台")
    add_edge("annihilation:forging_hammer", "annihilation:steel_plate", "E0 敲板")
    add_edge("annihilation:file", "annihilation:steel_gear", "E0 修齿")
    add_edge("annihilation:pliers", "annihilation:copper_coil", "E0 绕线")

    # Non-JSON runtime chains (terminal, power, nuclear, chemical, 11 elements, fusion, silicon/aether, singularity, E6)
    add_edge("annihilation:startup_disc", "annihilation:data_research_terminal", "0耗能破译E1")
    add_edge("annihilation:data_research_terminal", "annihilation:steel_casing", "解锁E1")
    add_edge("annihilation:compute_module_t1", "annihilation:thundervein_alloy_casing", "破译E2")
    add_edge("annihilation:compute_module_t2", "annihilation:duskshade_alloy_casing", "破译E3")
    add_edge("annihilation:compute_module_t3", "annihilation:starheart_alloy_casing", "破译E4")
    add_edge("annihilation:compute_module_t4", "annihilation:voidreach_alloy_casing", "破译E5-E6")

    add_edge("annihilation:furnace_generator", "event:e1_energy", "1.2k E/t")
    add_edge("event:e1_energy", "annihilation:alloy_smelter_mk1", "E1供能")
    add_edge("event:e1_energy", "annihilation:crusher_mk1", "E1供能")

    add_edge("fluid:water", "fluid:coolant", "冷却液加工器")
    add_edge("annihilation:fluorite_dust", "fluid:coolant", "冷却液加工器")
    add_edge("annihilation:coolant_processor", "fluid:coolant", "加工")
    add_edge("annihilation:sulfur_dust", "fluid:sulfuric_acid", "湿法制酸釜")
    add_edge("fluid:water", "fluid:sulfuric_acid", "湿法制酸釜")
    add_edge("annihilation:wet_acid_synthesizer", "fluid:sulfuric_acid", "制酸")
    add_edge("annihilation:fluorite_dust", "fluid:hydrofluoric_acid", "湿法制酸釜")
    add_edge("fluid:sulfuric_acid", "fluid:hydrofluoric_acid", "湿法制酸釜")
    add_edge("annihilation:wet_acid_synthesizer", "fluid:p507_extractant", "合成萃取剂")
    add_edge("annihilation:industrial_electrolyzer", "annihilation:aluminium_ingot", "霍尔电解")

    add_edge("annihilation:uranium_ore", "annihilation:uranium_dust", "粉碎机")
    add_edge("annihilation:uranium_dust", "annihilation:enriched_uranium", "离心机")
    add_edge("annihilation:uranium_dust", "annihilation:depleted_uranium", "离心机副产")
    add_edge("annihilation:centrifuge", "annihilation:enriched_uranium", "离心浓缩")
    add_edge("annihilation:fuel_assembler", "annihilation:six_fuel_rod", "组装")
    add_edge("annihilation:six_fuel_rod", "annihilation:fission_reactor_controller", "核裂变燃料")
    add_edge("fluid:coolant", "annihilation:fission_reactor_controller", "冷却循环")
    add_edge("annihilation:fission_reactor_controller", "event:e2_fission_power", "核电输出")
    add_edge("annihilation:fission_reactor_controller", "annihilation:spent_fuel_rod", "燃耗产物")
    add_edge("annihilation:spent_fuel_rod", "annihilation:chemical_leaching_reactor", "PUREX酸解")
    add_edge("fluid:sulfuric_acid", "annihilation:chemical_leaching_reactor", "酸浸介质")
    add_edge("annihilation:chemical_leaching_reactor", "annihilation:depleted_uranium", "PUREX回收")
    add_edge("annihilation:depleted_uranium", "annihilation:deatho_crude_concentrate", "萃取副产")

    add_edge("fluid:coolant", "annihilation:element_purifier", "2×溶剂")
    add_edge("fluid:liquid_aether", "annihilation:element_purifier", "4×溶剂")
    wet_els = ("pyro", "electro", "geo")
    cryo_els = ("cryo", "hydro", "anemo")
    bio_els = ("dendro", "birtho", "deatho")
    for el in ELEMENT_IDS:
        crude = f"annihilation:{el}_crude_concentrate"
        ref = f"annihilation:{el}_refined_powder"
        blk = f"annihilation:{el}_element_block"
        add_edge("annihilation:element_purifier", crude, "EP捕集")
        if el in wet_els:
            add_edge(crude, ref, "酸浸+P507萃取")
        elif el in cryo_els:
            add_edge(crude, ref, "深冷精馏")
        elif el in bio_els:
            add_edge(crude, ref, "超临界冻干")
        elif el == "optico":
            add_edge(crude, ref, "单晶拉制")
        else:
            add_edge(crude, ref, "超导离子阱")
        add_edge(ref, blk, "EC热等静压")

    add_edge("annihilation:mixer_settler_bank", "annihilation:pyro_refined_powder", "P507萃取")
    add_edge("fluid:p507_extractant", "annihilation:mixer_settler_bank", "萃取剂")
    add_edge("annihilation:cryogenic_distillation_column", "annihilation:cryo_refined_powder", "深冷精馏")
    add_edge("annihilation:supercritical_lyophilizer", "annihilation:dendro_refined_powder", "真空冻干")
    add_edge("annihilation:hip_element_compressor", "annihilation:pyro_element_block", "热等静压")

    add_edge("annihilation:hydro_crude_concentrate", "annihilation:deuterium_cell", "深冷副产")
    add_edge("annihilation:lithium_dust", "annihilation:tritium_cell", "以太塔锂增殖")
    add_edge("annihilation:deuterium_cell", "annihilation:tokamak_fusion_reactor", "聚变燃料")
    add_edge("annihilation:tritium_cell", "annihilation:tokamak_fusion_reactor", "聚变燃料")
    add_edge("annihilation:tokamak_fusion_reactor", "event:e3_fusion_power", "500k~1M E/t")

    add_edge("annihilation:cryo_element_block", "annihilation:superconducting_coil", "以太塔(冰+雷)")
    add_edge("annihilation:electro_element_block", "annihilation:superconducting_coil", "以太塔(冰+雷)")
    add_edge("annihilation:pyro_element_block", "annihilation:duality_catalyst", "双元合晶")
    add_edge("annihilation:hydro_element_block", "annihilation:duality_catalyst", "双元合晶")
    add_edge("annihilation:voido_element_block", "annihilation:duality_catalyst", "高阶合晶")
    add_edge("annihilation:optico_element_block", "annihilation:duality_catalyst", "高阶合晶")

    add_edge("annihilation:czochralski_puller", "annihilation:raw_silicon_boule", "单晶拉制")
    add_edge("annihilation:raw_silicon_boule", "annihilation:silicon_wafer", "齿轮机切片")
    add_edge("annihilation:silicon_wafer", "annihilation:etched_phase_wafer", "相位蚀刻")
    add_edge("annihilation:etched_phase_wafer", "annihilation:phase_circuit", "工作台")
    add_edge("annihilation:phase_engine_scrap", "annihilation:aether_phase_reactor", "虹吸原料")
    add_edge("fluid:coolant", "annihilation:aether_phase_reactor", "防失超冷却")
    add_edge("annihilation:aether_phase_reactor", "fluid:liquid_aether", "以太虹吸")
    add_edge("annihilation:aether_phase_reactor", "annihilation:aether_dust", "以太结晶")
    add_edge("annihilation:aether_dust", "annihilation:aether_ingot", "电炉Mk.IV+")
    add_edge("fluid:liquid_aether", "annihilation:infinite_aether", "无限以太源")
    add_edge("fluid:liquid_aether", "annihilation:tokamak_fusion_reactor", "2×增压")

    add_edge("annihilation:tungsten_ingot", "annihilation:mass_clump", "物质压缩机×64")
    add_edge("annihilation:matter_compressor", "annihilation:mass_clump", "重子压缩")
    add_edge("annihilation:mass_clump", "annihilation:antimatter_clump", "反物质捕集器")
    add_edge("minecraft:nether_star", "annihilation:antimatter_clump", "反物质捕集×4")
    add_edge("annihilation:antimatter_collector", "annihilation:antimatter_clump", "高空捕集")
    add_edge("annihilation:mass_clump", "annihilation:annihilation_nugget", "湮灭反应腔")
    add_edge("annihilation:antimatter_clump", "annihilation:annihilation_nugget", "湮灭反应腔")
    add_edge("annihilation:annihilation_chamber", "annihilation:annihilation_nugget", "4磁环0%爆")
    add_edge("annihilation:magnetic_confinement_ring", "annihilation:annihilation_chamber", "防爆×4")
    add_edge("annihilation:annihilation_nugget", "annihilation:annihilation_ingot", "×9")
    add_edge("annihilation:mass_clump", "annihilation:annihilation_singularity", "奇点压制机×8")
    add_edge("annihilation:antimatter_clump", "annihilation:annihilation_singularity", "奇点压制机×4")
    add_edge("annihilation:voidreach_alloy_ingot", "annihilation:annihilation_singularity", "奇点压制机")
    add_edge("annihilation:singularity_press", "annihilation:annihilation_singularity", "奇点坍缩")
    add_edge("annihilation:annihilation_singularity", "annihilation:annihilation_power_core", "250M E/t")
    add_edge("annihilation:annihilation_power_core", "event:e5_annihilation_power", "10M~250M E/t")
    add_edge("event:e5_annihilation_power", "annihilation:void_creation_furnace", "100M E/t")
    add_edge("annihilation:annihilation_singularity", "event:aether_devourer", "星港祭坛召唤")
    add_edge("annihilation:aether_realm_gate_controller", "event:aether_devourer", "赴以太彼岸")
    add_edge("event:aether_devourer", "annihilation:rogue_phase_core", "Boss必掉")
    add_edge("event:aether_devourer", "annihilation:world_gene_seed", "Boss必掉")
    add_edge("annihilation:rogue_phase_core", "annihilation:void_creation_furnace", "工作台")
    add_edge("annihilation:world_gene_seed", "annihilation:world_gene_bank", "工作台")
    add_edge("annihilation:world_environment_bank", "event:world_rebooted", "第一环96m")
    add_edge("annihilation:world_gene_bank", "event:world_rebooted", "第二环96m")

    # Build canonical adjacency
    adj: dict[str, list[str]] = collections.defaultdict(list)
    radj: dict[str, list[str]] = collections.defaultdict(list)
    indeg: dict[str, int] = {nid: 0 for nid in nodes}
    raw_edges: list[dict[str, Any]] = []
    for (u, v), e in edge_map.items():
        if u in nodes and v in nodes:
            raw_edges.append({"from": u, "to": v, "label": "/".join(e["labels"][:2])})
            adj[u].append(v)
            radj[v].append(u)
            indeg[v] += 1

    # 1) Strict cycle removal + exclude optional late-era overclock boosters from distorting earlier-era columns!
    OPTIONAL_BOOSTER_EDGES = {
        ("fluid:liquid_aether", "annihilation:element_purifier"),
        ("fluid:liquid_aether", "annihilation:tokamak_fusion_reactor"),
    }
    adj_all: dict[str, list[str]] = collections.defaultdict(list)
    for e in raw_edges:
        if (e["from"], e["to"]) in OPTIONAL_BOOSTER_EDGES:
            continue
        adj_all[e["from"]].append(e["to"])

    state: dict[str, int] = {}  # 0=unvisited, 1=in_stack, 2=done
    back_edges: set[tuple[str, str]] = set(OPTIONAL_BOOSTER_EDGES)
    ordered_nodes = sorted(nodes.keys(), key=lambda x: (nodes[x]["era"], indeg[x], nodes[x]["lane"], x))

    def dfs_cycle(u: str) -> None:
        state[u] = 1
        for v in sorted(adj_all[u], key=lambda x: (nodes[x]["era"], x)):
            st = state.get(v, 0)
            if st == 1:
                back_edges.add((u, v))
            elif st == 0:
                dfs_cycle(v)
        state[u] = 2

    for nid in ordered_nodes:
        if state.get(nid, 0) == 0:
            dfs_cycle(nid)

    dag_adj: dict[str, list[str]] = collections.defaultdict(list)
    dag_radj: dict[str, list[str]] = collections.defaultdict(list)
    dag_indeg: dict[str, int] = {nid: 0 for nid in nodes}
    for e in raw_edges:
        if (e["from"], e["to"]) in back_edges:
            continue
        dag_adj[e["from"]].append(e["to"])
        dag_radj[e["to"]].append(e["from"])
        dag_indeg[e["to"]] += 1

    # Strict Kahn topological sort on guaranteed-acyclic DAG
    q = collections.deque(sorted([n for n, d in dag_indeg.items() if d == 0], key=lambda x: (nodes[x]["era"], nodes[x]["lane"], x)))
    topo: list[str] = []
    while q:
        u = q.popleft()
        topo.append(u)
        for v in dag_adj[u]:
            dag_indeg[v] -= 1
            if dag_indeg[v] == 0:
                q.append(v)

    def is_primary_chain_edge(u: str, v: str) -> bool:
        pu, pv = u.split(":", 1)[-1], v.split(":", 1)[-1]
        if pu.endswith("_casing") and pv.endswith("_casing"):
            return True
        if pu.endswith("_ore") and pv.endswith("_dust") and pu[:-4] == pv[:-5]:
            return True
        if pu.endswith("_dust") and pv.endswith("_ingot") and pu[:-5] == pv[:-6]:
            return True
        if pu.endswith("_ingot"):
            base = pu[:-6]
            if pv == "steel_ingot" and base == "iron":
                return True
            if (pv.endswith("_block") and pv[:-6] == base) or (pv.endswith("_gear") and pv[:-5] == base) or (pv.endswith("_nugget") and pv[:-7] == base):
                return True
        if pu.endswith("_block") and pv.endswith("_plate") and pu[:-6] == pv[:-6]:
            return True
        if pu.endswith("_nugget") and pv.endswith("_coil") and pu[:-7] == pv[:-5]:
            return True
        if pu.endswith("_crude_concentrate") and pv.endswith("_refined_powder") and pu[:-18] == pv[:-15]:
            return True
        if pu.endswith("_refined_powder") and pv.endswith("_element_block") and pu[:-15] == pv[:-14]:
            return True
        return False

    # 2) ASAP longest-path columns on strict DAG (guaranteed: col[u] < col[v] for EVERY DAG edge!)
    col: dict[str, int] = {}
    for u in topo:
        ps = dag_radj[u]
        col[u] = 0 if not ps else (max(col[p] for p in ps) + 1)

    # Gentle ALAP pull-right ONLY for nodes that are NOT locked directly behind a primary chain parent!
    for _ in range(2):
        for u in reversed(topo):
            cs = dag_adj[u]
            if not cs:
                continue
            if any(is_primary_chain_edge(p, u) for p in dag_radj[u]):
                continue
            target = min(col[c] for c in cs) - 1
            if target > col[u]:
                col[u] = target

    # Keep primary chain children tight (col[parent] + 1) unless another non-primary parent forces them further right
    for u in topo:
        ps = dag_radj[u]
        if len(ps) == 1:
            col[u] = col[ps[0]] + 1

    min_c = min(col.values()) if col else 0
    for u in col:
        col[u] -= min_c

    # 3) Global box-free Sugiyama ordering (NO rigid swimlane boxes!)
    col_buckets: dict[int, list[str]] = collections.defaultdict(list)
    for u in topo:
        col_buckets[col[u]].append(u)
    max_col = max(col_buckets.keys()) if col_buckets else 0

    row_pos: dict[str, float] = {}
    for c in range(max_col + 1):
        col_buckets[c].sort(key=lambda u: (nodes[u]["lane"], nodes[u]["era"], nodes[u]["name"]))
        for i, u in enumerate(col_buckets[c]):
            row_pos[u] = float(i)

    # 6 alternating forward & backward global barycenter sweeps
    for sweep in range(6):
        if sweep % 2 == 0:
            for c in range(1, max_col + 1):
                def fwd_key(u: str) -> tuple[float, int, str]:
                    ps = [p for p in dag_radj[u] if col[p] < c]
                    if not ps:
                        return (row_pos[u], nodes[u]["lane"], nodes[u]["name"])
                    wsum, wt = 0.0, 0.0
                    for p in ps:
                        w = 1.0 / (1.0 + 0.5 * (c - col[p]) + 0.15 * len(dag_adj[p]))
                        wsum += row_pos[p] * w
                        wt += w
                    return (wsum / max(1e-6, wt), nodes[u]["lane"], nodes[u]["name"])
                col_buckets[c].sort(key=fwd_key)
                for i, u in enumerate(col_buckets[c]):
                    row_pos[u] = float(i)
        else:
            for c in range(max_col - 1, -1, -1):
                def bwd_key(u: str) -> tuple[float, int, str]:
                    cs = [v for v in dag_adj[u] if col[v] > c]
                    if not cs:
                        return (row_pos[u], nodes[u]["lane"], nodes[u]["name"])
                    wsum, wt = 0.0, 0.0
                    for v in cs:
                        w = 1.0 / (1.0 + 0.5 * (col[v] - c))
                        wsum += row_pos[v] * w
                        wt += w
                    return (wsum / max(1e-6, wt), nodes[u]["lane"], nodes[u]["name"])
                col_buckets[c].sort(key=bwd_key)
                for i, u in enumerate(col_buckets[c]):
                    row_pos[u] = float(i)

    NODE_W = 148
    NODE_H = 34
    COL_STEP = 212
    ROW_STEP = 44

    def assign_coords(buckets: dict[int, list[str]], n_dict: dict[str, dict[str, Any]]) -> tuple[int, int]:
        max_rows_local = max((len(v) for v in buckets.values()), default=1)
        total_h_local = max_rows_local * ROW_STEP + 60
        for c, nlist in buckets.items():
            pad_top = 28 + (max_rows_local - len(nlist)) * ROW_STEP * 0.5
            for idx, nid in enumerate(nlist):
                n_dict[nid]["col"] = c
                n_dict[nid]["x"] = 32 + c * COL_STEP
                n_dict[nid]["y"] = int(pad_top + idx * ROW_STEP)
        mc = max(buckets.keys()) if buckets else 0
        return (32 + (mc + 1) * COL_STEP + NODE_W + 40, int(total_h_local + 40))

    assign_coords(col_buckets, nodes)

    # 4) Smart Local Upstream Reference Copies ONLY for long-span / feedback edges!
    # NEVER break close edges (col_span <= 2 and |dy| <= 240) or dedicated single-chain edges (out_deg == 1)
    # or core primary chains (ore->dust->ingot->block->plate/gear/nugget->coil, casing->casing).
    final_nodes: dict[str, dict[str, Any]] = dict(nodes)
    final_edges: list[dict[str, Any]] = []
    ref_pool: dict[tuple[str, int, int], str] = {}
    ref_counter = 0

    for e in raw_edges:
        u, v, lbl = e["from"], e["to"], e["label"]
        du_col = nodes[v]["col"] - nodes[u]["col"]
        dy = abs(nodes[v]["y"] - nodes[u]["y"])
        is_feedback = (u, v) in back_edges
        can_ref = (len(adj[u]) >= 2) or is_feedback or (du_col > 4)
        is_long = is_feedback or (du_col > 2) or (du_col <= 0) or (dy > 240)

        if can_ref and is_long and not is_primary_chain_edge(u, v) and nodes[v]["col"] >= 1:
            ref_col = nodes[v]["col"] - 1
            y_band = nodes[v]["y"] // 180
            rkey = (u, ref_col, y_band)
            if rkey not in ref_pool:
                ref_counter += 1
                rid = f"{u}@ref{ref_counter}"
                base = nodes[u]
                final_nodes[rid] = {
                    "id": rid,
                    "canonicalId": u,
                    "isRef": True,
                    "name": base["name"],
                    "lane": base["lane"],
                    "era": base["era"],
                    "col": ref_col,
                    "x": 32 + ref_col * COL_STEP,
                    "y": nodes[v]["y"],
                }
                col_buckets[ref_col].append(rid)
                ref_pool[rkey] = rid
            final_edges.append({"from": ref_pool[rkey], "to": v, "label": lbl, "canonFrom": u, "canonTo": v})
        else:
            final_edges.append({"from": u, "to": v, "label": lbl, "canonFrom": u, "canonTo": v})

    # 5) Re-sort each column cleanly so local ref chips sit RIGHT NEXT to the consumer(s) they feed!
    f_out: dict[str, list[str]] = collections.defaultdict(list)
    f_in: dict[str, list[str]] = collections.defaultdict(list)
    for e in final_edges:
        f_out[e["from"]].append(e["to"])
        f_in[e["to"]].append(e["from"])

    # Assign provisional y for refs = average y of their consumers, then sort every column by smoothed y
    for _ in range(3):
        for c in range(max_col, -1, -1):
            for nid in col_buckets[c]:
                if final_nodes[nid]["isRef"]:
                    cs = f_out[nid]
                    if cs:
                        final_nodes[nid]["y"] = int(sum(final_nodes[t]["y"] for t in cs) / len(cs))
                else:
                    # Blend parent and child Y to keep natural chains dead-straight horizontally
                    nbrs = f_in[nid] + f_out[nid]
                    if nbrs:
                        avg_y = sum(final_nodes[t]["y"] for t in nbrs) / len(nbrs)
                        final_nodes[nid]["y"] = int(0.45 * final_nodes[nid]["y"] + 0.55 * avg_y)
            col_buckets[c].sort(key=lambda nid: (final_nodes[nid]["y"], 1 if final_nodes[nid]["isRef"] else 0, final_nodes[nid]["name"]))
            # Enforce crisp collision-free ROW_STEP spacing while keeping vertical compactness
            prev_y = 24
            for nid in col_buckets[c]:
                y_target = max(prev_y, final_nodes[nid]["y"])
                final_nodes[nid]["y"] = y_target
                prev_y = y_target + ROW_STEP

    # Normalize top margin & compute tight canvas bounds
    min_y = min(n["y"] for n in final_nodes.values()) if final_nodes else 24
    for n in final_nodes.values():
        n["y"] = n["y"] - min_y + 24
        n["x"] = 32 + n["col"] * COL_STEP

    canvas_w = max((n["x"] + NODE_W for n in final_nodes.values()), default=1200) + 60
    canvas_h = max((n["y"] + NODE_H for n in final_nodes.values()), default=800) + 60

    # Compute average edge pixel length for readability audit
    edge_lens = []
    for e in final_edges:
        a, b = final_nodes[e["from"]], final_nodes[e["to"]]
        edge_lens.append(((b["x"] - a["x"]) ** 2 + (b["y"] - a["y"]) ** 2) ** 0.5)
    avg_len = sum(edge_lens) / max(1, len(edge_lens))

    # Canonical connectivity (all canonical items in 1 single connected network)
    undir: dict[str, list[str]] = collections.defaultdict(list)
    for e in raw_edges:
        undir[e["from"]].append(e["to"])
        undir[e["to"]].append(e["from"])
    seen_cc = set()
    comp_sizes = []
    for nid in nodes:
        if nid in seen_cc:
            continue
        dq = collections.deque([nid])
        seen_cc.add(nid)
        sz = 0
        while dq:
            x = dq.popleft()
            sz += 1
            for y in undir[x]:
                if y not in seen_cc:
                    seen_cc.add(y)
                    dq.append(y)
        comp_sizes.append(sz)
    comp_sizes.sort(reverse=True)

    return {
        "nodes": list(final_nodes.values()),
        "edges": final_edges,
        "rawEdges": raw_edges,
        "domains": SWIMLANES,
        "nodeW": NODE_W,
        "nodeH": NODE_H,
        "canvasW": canvas_w,
        "canvasH": canvas_h,
        "maxCol": max_col,
        "compSizes": comp_sizes,
        "refCount": ref_counter,
        "avgEdgePx": round(avg_len, 1),
    }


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


def build_tech_tree_data() -> tuple[dict[str, Any], list[dict[str, Any]], dict[str, Any]]:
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
    graph = build_unified_process_graph(all_flat_recipes, zh)
    return payload, all_flat_recipes, graph


def collect_icons(data: dict[str, Any], all_recipes: list[dict[str, Any]], graph: dict[str, Any]) -> dict[str, str]:
    needed: set[str] = set()
    for n in data["nodes"]:
        needed.add(n["icon"])
    for n in graph["nodes"]:
        needed.add(n["canonicalId"])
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


def build_developer_html(
    data: dict[str, Any],
    all_recipes: list[dict[str, Any]],
    graph: dict[str, Any],
    icons: dict[str, str],
) -> str:
    payload_js = json.dumps({
        "eras": data["eras"],
        "elements": data["elements"],
        "reactions": data["reactions"],
        "graph": graph,
        "recipes": all_recipes,
        "icons": icons,
    }, ensure_ascii=False)

    return f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>湮灭：以太纪元 · 开发者全链路贯通工艺总图</title>
<style>
  :root {{
    --bg: #060b14;
    --panel: #0b1422;
    --card: #101d30;
    --border: #1f3954;
    --accent: #38d4f8;
    --up: #38d4f8;
    --down: #f5b841;
    --ok: #5ce89a;
    --text: #e8f3ff;
    --muted: #8aa5c4;
  }}
  * {{ box-sizing: border-box; }}
  html, body {{ margin: 0; height: 100%; overflow: hidden; background: var(--bg); color: var(--text);
    font-family: "Noto Sans SC", "Source Han Sans SC", system-ui, -apple-system, sans-serif; }}
  body {{ display: flex; flex-direction: column; }}

  header {{
    flex: 0 0 auto; background: #08111e; border-bottom: 1px solid var(--border);
    padding: 8px 14px; display: flex; align-items: center; gap: 10px; flex-wrap: wrap; z-index: 30;
  }}
  header h1 {{ margin: 0; font-size: 15px; color: var(--accent); letter-spacing: 0.4px; white-space: nowrap; }}
  .badge {{ font-size: 11.5px; padding: 2px 8px; border-radius: 4px; background: #10243a; border: 1px solid #264f78; color: #9ae8ff; }}
  .tabs {{ display: flex; gap: 5px; margin-left: auto; }}
  .btn {{
    background: var(--card); color: var(--muted); border: 1px solid var(--border);
    padding: 5px 11px; border-radius: 5px; cursor: pointer; font-size: 12px; font-family: inherit;
    white-space: nowrap;
  }}
  .btn:hover {{ border-color: var(--accent); color: #fff; }}
  .btn.active {{ background: #143652; color: #fff; border-color: var(--accent); font-weight: 600; }}
  .btn.warn {{ border-color: #9e7418; color: #ffe08a; background: #241c0a; }}
  .btn.warn.active {{ background: #4a370e; border-color: var(--down); color: #fff; }}

  .toolbar {{
    flex: 0 0 auto; background: var(--panel); border-bottom: 1px solid var(--border);
    padding: 6px 14px; display: flex; align-items: center; gap: 8px; flex-wrap: wrap; z-index: 25;
  }}
  .toolbar input, .toolbar select {{
    background: #07101c; color: var(--text); border: 1px solid var(--border);
    padding: 5px 10px; border-radius: 5px; font-size: 12.5px; font-family: inherit;
  }}
  .toolbar input {{ width: 250px; }}
  .legend {{ display: flex; gap: 10px; font-size: 11.5px; color: var(--muted); align-items: center; margin-left: auto; }}
  .dot {{ display: inline-block; width: 9px; height: 9px; border-radius: 50%; margin-right: 4px; vertical-align: -1px; }}

  .workspace {{ flex: 1 1 auto; position: relative; display: flex; min-height: 0; overflow: hidden; }}
  #graphStage {{
    flex: 1 1 auto; position: relative; overflow: hidden; cursor: grab;
    background:
      radial-gradient(circle at 20% 20%, rgba(56,212,248,0.06), transparent 55%),
      linear-gradient(to right, rgba(35,68,104,0.16) 1px, transparent 1px),
      linear-gradient(to bottom, rgba(35,68,104,0.16) 1px, transparent 1px);
    background-size: 100% 100%, 40px 40px, 40px 40px;
  }}
  #graphStage.dragging {{ cursor: grabbing; }}
  svg#graphSvg {{ width: 100%; height: 100%; display: block; user-select: none; }}

  .edge-path {{ fill: none; stroke: #2b5075; stroke-width: 1.5; opacity: 0.45; transition: opacity .15s; }}
  .edge-path.dim {{ opacity: 0.05; }}
  .edge-path.up {{ stroke: var(--up); stroke-width: 2.5; opacity: 0.96; stroke-dasharray: 7 4; animation: flow 1.1s linear infinite; }}
  .edge-path.down {{ stroke: var(--down); stroke-width: 2.5; opacity: 0.96; stroke-dasharray: 7 4; animation: flow 1.1s linear infinite; }}
  @keyframes flow {{ from {{ stroke-dashoffset: 22; }} to {{ stroke-dashoffset: 0; }} }}

  .edge-lbl {{ pointer-events: none; font-size: 9.5px; font-weight: 600; }}
  .edge-lbl rect {{ fill: #071321; stroke: #2b5984; stroke-width: 0.8; rx: 3; }}
  .edge-lbl.up rect {{ fill: #082338; stroke: var(--up); }}
  .edge-lbl.down rect {{ fill: #291e07; stroke: var(--down); }}
  .edge-lbl text {{ fill: #b8e8ff; text-anchor: middle; dominant-baseline: central; }}
  .edge-lbl.down text {{ fill: #ffe394; }}

  .gnode {{ cursor: pointer; transition: opacity .15s; }}
  .gnode.dim {{ opacity: 0.13; }}
  .gnode rect.box {{ fill: #0c1828; stroke: #234263; stroke-width: 1.1; rx: 5; }}
  .gnode.ref rect.box {{ fill: #091320; stroke: #2b4d6e; stroke-dasharray: 3 2; }}
  .gnode:hover rect.box {{ stroke: #7ee8ff; fill: #12263f; }}
  .gnode.sel rect.box {{ stroke: #ffffff; stroke-width: 2.2; fill: #173758; stroke-dasharray: none; }}
  .gnode.up rect.box {{ stroke: var(--up); stroke-width: 1.7; fill: #0c243a; }}
  .gnode.down rect.box {{ stroke: var(--down); stroke-width: 1.7; fill: #261c0a; }}
  .gnode text.ntitle {{ fill: #edf6ff; font-size: 11px; font-weight: 600; }}
  .gnode.ref text.ntitle {{ fill: #c2dcf5; font-weight: 500; }}
  .gnode text.nsub {{ fill: #7f9ec0; font-size: 9px; }}

  aside#inspector {{
    width: 360px; flex: 0 0 360px; background: #091322; border-left: 1px solid var(--border);
    padding: 12px 14px; overflow-y: auto; z-index: 20;
  }}
  aside#inspector h2 {{ margin: 0 0 4px; font-size: 15px; color: var(--accent); display: flex; align-items: center; gap: 8px; }}
  .mini-icon {{ width: 20px; height: 20px; image-rendering: pixelated; flex-shrink: 0; }}
  .sub-id {{ font-size: 11px; color: var(--muted); margin-bottom: 10px; word-break: break-all; }}
  .sec-title {{ font-size: 12px; font-weight: 700; color: var(--ok); margin: 12px 0 6px; padding-bottom: 3px; border-bottom: 1px solid #1a334e; }}
  .sec-title.down {{ color: var(--down); }}
  .chip-list {{ display: flex; flex-direction: column; gap: 5px; }}
  .chip {{
    display: flex; align-items: center; gap: 7px; padding: 5px 8px; border-radius: 5px;
    background: var(--card); border: 1px solid #1e3a57; cursor: pointer; font-size: 12px;
  }}
  .chip:hover {{ border-color: var(--accent); background: #142a44; }}
  .chip .via {{ margin-left: auto; font-size: 10.5px; color: #7ee2ff; background: #081829; padding: 1px 6px; border-radius: 3px; }}
  .rec-box {{
    background: #0c1828; border: 1px solid #1b344f; border-radius: 5px; padding: 7px 9px; margin-bottom: 6px; font-size: 11.5px;
  }}
  .rec-box .rm {{ color: var(--accent); font-weight: 600; margin-bottom: 3px; }}

  .minimap {{
    position: absolute; left: 12px; bottom: 12px; width: 210px; height: 120px;
    background: rgba(6, 12, 22, 0.9); border: 1px solid var(--border); border-radius: 6px;
    overflow: hidden; z-index: 15; pointer-events: none;
  }}
  .zoom-hud {{
    position: absolute; right: 374px; bottom: 12px; display: flex; gap: 5px; z-index: 15;
  }}

  .scroll-view {{
    flex: 1 1 auto; overflow-y: auto; padding: 16px 22px 60px; max-width: 1500px; width: 100%; margin: 0 auto;
  }}
  .recipe-row {{
    display: flex; flex-wrap: wrap; align-items: center; gap: 7px;
    background: var(--card); border: 1px solid #1b3149; border-radius: 5px;
    padding: 6px 10px; margin-bottom: 5px; font-size: 12px;
  }}
  .mtag {{ font-size: 11px; padding: 2px 7px; border-radius: 4px; background: #142a40; border: 1px solid #2b5882; color: #7be2ff; min-width: 108px; text-align: center; }}
  .pill {{ display: inline-flex; align-items: center; gap: 5px; background: #0a1624; border: 1px solid #294c6e; border-radius: 4px; padding: 3px 8px; cursor: pointer; }}
  .pill:hover {{ border-color: var(--accent); }}
  .pill.out {{ border-color: #2f7a57; background: #0c2119; }}
  table.matrix {{ width: 100%; border-collapse: collapse; font-size: 12px; }}
  table.matrix th, table.matrix td {{ border: 1px solid var(--border); padding: 6px 8px; text-align: center; }}
  table.matrix th {{ background: #102236; }}
  .hidden {{ display: none !important; }}
</style>
</head>
<body>
<header>
  <h1>湮灭：以太纪元 · 开发者全链路贯通工艺总图</h1>
  <span class="badge" id="statBadge">加载中...</span>
  <div class="tabs">
    <button class="btn active" data-tab="graph">① 全量贯通依赖总图（单图串通）</button>
    <button class="btn" data-tab="recipes">② 全部真实 JSON 配方明细表</button>
    <button class="btn" data-tab="reactions">③ 11 元素 × 55 反应矩阵</button>
  </div>
</header>

<div class="toolbar">
  <input id="searchInput" type="search" placeholder="搜任意物品定位并点亮全链路（如：铁板、钢外壳、浓缩铀、湮灭奇点）..." />
  <select id="eraFilter">
    <option value="">全部纪元 (E0~E6)</option>
    <option value="0">E0 原始与原矿</option>
    <option value="1">E1 钢外壳与 Mk.I</option>
    <option value="2">E2 雷纹与核化工</option>
    <option value="3">E3 暮影与裂变/元素</option>
    <option value="4">E4 星核/聚变/以太</option>
    <option value="5">E5 虚界与奇点</option>
    <option value="6">E6 湮灭双冠</option>
  </select>
  <select id="machineFilter" class="hidden"><option value="">全部机台与工作台</option></select>
  <button class="btn warn" id="isolateBtn" title="仅保留当前选中物品的完整上游+下游依赖树">仅看选中物品完整链</button>
  <button class="btn" id="allLabelsBtn">显示全部连线机台名</button>
  <button class="btn" id="fitBtn">适配全图</button>
  <div class="legend">
    <span>图标外框色：</span>
    <span><i class="dot" style="background:#38BDF8"></i>基础金属</span>
    <span><i class="dot" style="background:#F5B841"></i>合金/机台</span>
    <span><i class="dot" style="background:#34D399"></i>能源/核化工</span>
    <span><i class="dot" style="background:#5CE89A"></i>11元素/神兵</span>
    <span><i class="dot" style="background:#F472B6"></i>以太/奇点/E6</span>
    <span><i class="dot" style="background:#A78BFA"></i>管网/终端</span>
    <span style="margin-left:6px"><i class="dot" style="background:var(--up)"></i>上游</span>
    <span><i class="dot" style="background:var(--down)"></i>下游</span>
  </div>
</div>

<div class="workspace" id="view-graph">
  <div id="graphStage">
    <svg id="graphSvg">
      <defs>
        <marker id="arr" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6" markerHeight="6" orient="auto">
          <path d="M0,1 L9,5 L0,9 z" fill="#3a6a99"></path>
        </marker>
        <marker id="arrUp" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6.5" markerHeight="6.5" orient="auto">
          <path d="M0,1 L9,5 L0,9 z" fill="#38d4f8"></path>
        </marker>
        <marker id="arrDown" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6.5" markerHeight="6.5" orient="auto">
          <path d="M0,1 L9,5 L0,9 z" fill="#f5b841"></path>
        </marker>
      </defs>
      <g id="viewport"></g>
    </svg>
    <div class="minimap"><svg id="miniSvg" width="210" height="120"></svg></div>
  </div>
  <div class="zoom-hud">
    <button class="btn" id="zoomInBtn">＋</button>
    <button class="btn" id="zoomOutBtn">－</button>
    <button class="btn" id="resetBtn">定位钢外壳</button>
  </div>
  <aside id="inspector">
    <div id="inspectorBody" style="color:var(--muted);font-size:12.5px">
      点击画布中任意物品/机器节点，或顶部搜索定位，即可立刻点亮它的<b>整条上游来源链（一直溯源到原矿）</b>与<b>整条下游用途链（一直串到 E6 终局）</b>。
    </div>
  </aside>
</div>

<div class="scroll-view hidden" id="view-recipes"></div>
<div class="scroll-view hidden" id="view-reactions"></div>

<script>
const DATA = {payload_js};
const G = DATA.graph;
const ICONS = DATA.icons || {{}};
const esc = s => String(s || "").replace(/[&<>"]/g, c => ({{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}}[c]));
const ERA_COLORS = ['#94a3b8','#38bdf8','#f59e0b','#34d399','#a78bfa','#f472b6','#fde047'];

const DOMAIN_COLORS = ['#38BDF8','#F5B841','#34D399','#5CE89A','#F472B6','#A78BFA'];

const nodeMap = new Map();
const canonPrimary = new Map();
G.nodes.forEach(n => {{
  nodeMap.set(n.id, n);
  if (!n.isRef) canonPrimary.set(n.canonicalId, n);
}});

// Canonical graph adjacency (for highlighting ALL related chains across all occurrences!)
const canonOut = new Map();
const canonIn = new Map();
canonPrimary.forEach((_, cid) => {{ canonOut.set(cid, []); canonIn.set(cid, []); }});
(G.rawEdges || []).forEach(e => {{
  canonOut.get(e.from)?.push(e);
  canonIn.get(e.to)?.push(e);
}});
G.edges.forEach((e, idx) => {{ e._idx = idx; }});

document.getElementById('statBadge').textContent =
  `无框自由拓扑 · ${{canonPrimary.size}} 物品 + ${{G.refCount}} 就近引用 · ${{G.edges.length}} 连线 · 均距 ${{G.avgEdgePx}}px`;

// Camera state
const svg = document.getElementById('graphSvg');
const vp = document.getElementById('viewport');
const stage = document.getElementById('graphStage');
let cam = {{ x: 40, y: 20, k: 0.86 }};
let selectedCanon = 'annihilation:steel_casing';
let isolateMode = false;
let showAllLabels = false;
let eraFilterVal = '';

function applyCam() {{
  vp.setAttribute('transform', `translate(${{cam.x}},${{cam.y}}) scale(${{cam.k}})`);
  updateMinimapRect();
  updateLabelVisibility();
}}

function transitiveCanonical(rootCanon) {{
  const upC = new Set(), downC = new Set();
  if (!rootCanon || !canonPrimary.has(rootCanon)) return {{ upC, downC }};
  const q1 = [rootCanon];
  while (q1.length) {{
    const cur = q1.shift();
    for (const e of (canonIn.get(cur) || [])) {{
      if (!upC.has(e.from) && e.from !== rootCanon) {{ upC.add(e.from); q1.push(e.from); }}
    }}
  }}
  const q2 = [rootCanon];
  while (q2.length) {{
    const cur = q2.shift();
    for (const e of (canonOut.get(cur) || [])) {{
      if (!downC.has(e.to) && e.to !== rootCanon) {{ downC.add(e.to); q2.push(e.to); }}
    }}
  }}
  return {{ upC, downC }};
}}

function buildGraphDom() {{
  const ns = 'http://www.w3.org/2000/svg';
  const el = (tag, attrs = {{}}) => {{
    const d = document.createElementNS(ns, tag);
    for (const [k, v] of Object.entries(attrs)) d.setAttribute(k, v);
    return d;
  }};
  vp.innerHTML = '';

  // ZERO big category boxes — open blueprint canvas!
  // 1. Edges
  const gEdges = el('g', {{ id: 'gEdges' }});
  const gEdgeLabels = el('g', {{ id: 'gEdgeLabels' }});
  for (const e of G.edges) {{
    const a = nodeMap.get(e.from), b = nodeMap.get(e.to);
    if (!a || !b) continue;
    const x1 = a.x + G.nodeW, y1 = a.y + G.nodeH / 2;
    const x2 = b.x, y2 = b.y + G.nodeH / 2;
    const dx = Math.max(28, Math.abs(x2 - x1) * 0.45);
    const d = (x2 >= x1)
      ? `M ${{x1}} ${{y1}} C ${{x1 + dx}} ${{y1}}, ${{x2 - dx}} ${{y2}}, ${{x2}} ${{y2}}`
      : `M ${{x1}} ${{y1}} C ${{x1 + 52}} ${{y1 - 36}}, ${{x2 - 52}} ${{y2 - 36}}, ${{x2}} ${{y2}}`;
    const p = el('path', {{ d, class: 'edge-path', 'marker-end': 'url(#arr)', 'data-eidx': e._idx }});
    gEdges.appendChild(p);
    e._el = p;

    const mx = (x1 + x2) / 2;
    const my = (x2 >= x1) ? ((y1 + y2) / 2) : (Math.min(y1, y2) - 28);
    const lg = el('g', {{ class: 'edge-lbl hidden', 'data-eidx': e._idx }});
    const txt = e.label.length > 14 ? e.label.slice(0, 13) + '…' : e.label;
    const bw = Math.max(32, txt.length * 8.2 + 8);
    lg.appendChild(el('rect', {{ x: mx - bw / 2, y: my - 7.5, width: bw, height: 15 }}));
    const t = el('text', {{ x: mx, y: my }});
    t.textContent = txt;
    lg.appendChild(t);
    gEdgeLabels.appendChild(lg);
    e._lblEl = lg;
  }}
  vp.appendChild(gEdges);

  // 2. Nodes (distinguished ONLY by crisp colored icon outer ring!)
  const gNodes = el('g', {{ id: 'gNodes' }});
  for (const n of G.nodes) {{
    const g = el('g', {{ class: 'gnode' + (n.isRef ? ' ref' : ''), transform: `translate(${{n.x}},${{n.y}})`, 'data-nid': n.id }});
    g.appendChild(el('rect', {{ class: 'box', width: G.nodeW, height: G.nodeH }}));

    // Icon outer ring color = domain category (no big boxes!)
    const ringCol = DOMAIN_COLORS[n.lane] || '#38BDF8';
    g.appendChild(el('rect', {{
      x: 5, y: 5, width: 24, height: 24, rx: 4,
      fill: '#07101c', stroke: ringCol, 'stroke-width': 2
    }}));
    const uri = ICONS[n.canonicalId];
    if (uri) {{
      g.appendChild(el('image', {{ href: uri, x: 8, y: 8, width: 18, height: 18, style: 'image-rendering:pixelated' }}));
    }} else {{
      const ic = el('text', {{ x: 17, y: 17, fill: ringCol, 'font-size': 10, 'text-anchor': 'middle', 'dominant-baseline': 'central', 'font-weight': 700 }});
      ic.textContent = n.canonicalId.startsWith('fluid:') ? '液' : (n.canonicalId.startsWith('event:') ? '⚡' : '矿');
      g.appendChild(ic);
    }}

    const nm = n.name.length > 9 ? n.name.slice(0, 8) + '…' : n.name;
    const t1 = el('text', {{ class: 'ntitle', x: 34, y: 15 }});
    t1.textContent = (n.isRef ? '↩ ' : '') + nm;
    g.appendChild(t1);

    const t2 = el('text', {{ class: 'nsub', x: 34, y: 28 }});
    const inC = (canonIn.get(n.canonicalId) || []).length;
    const outC = (canonOut.get(n.canonicalId) || []).length;
    t2.textContent = n.isRef ? `E${{n.era}} · 复用上游(点亮全链)` : `E${{n.era}} · 入${{inC}} 出${{outC}}`;
    g.appendChild(t2);

    g.addEventListener('click', ev => {{
      ev.stopPropagation();
      selectNode(n.canonicalId, false);
    }});
    g.addEventListener('dblclick', ev => {{
      ev.stopPropagation();
      selectNode(n.canonicalId, true);
    }});
    gNodes.appendChild(g);
    n._el = g;
  }}
  vp.appendChild(gNodes);
  vp.appendChild(gEdgeLabels);

  buildMinimap();
}}

function buildMinimap() {{
  const ms = document.getElementById('miniSvg');
  const ns = 'http://www.w3.org/2000/svg';
  const sx = 210 / G.canvasW, sy = 120 / G.canvasH;
  ms.innerHTML = '';
  for (const n of G.nodes) {{
    const r = document.createElementNS(ns, 'rect');
    r.setAttribute('x', (n.x * sx).toFixed(1));
    r.setAttribute('y', (n.y * sy).toFixed(1));
    r.setAttribute('width', Math.max(2, G.nodeW * sx).toFixed(1));
    r.setAttribute('height', Math.max(1.5, G.nodeH * sy).toFixed(1));
    r.setAttribute('fill', DOMAIN_COLORS[n.lane] || '#38d4f8');
    r.setAttribute('opacity', n.isRef ? '0.4' : '0.85');
    ms.appendChild(r);
  }}
  const vr = document.createElementNS(ns, 'rect');
  vr.id = 'miniRect';
  vr.setAttribute('fill', 'rgba(56,212,248,0.14)');
  vr.setAttribute('stroke', '#38d4f8');
  vr.setAttribute('stroke-width', '1');
  ms.appendChild(vr);
}}

function updateMinimapRect() {{
  const vr = document.getElementById('miniRect');
  if (!vr) return;
  const rect = stage.getBoundingClientRect();
  const sx = 210 / G.canvasW, sy = 120 / G.canvasH;
  const vx = (-cam.x / cam.k) * sx;
  const vy = (-cam.y / cam.k) * sy;
  const vw = (rect.width / cam.k) * sx;
  const vh = (rect.height / cam.k) * sy;
  vr.setAttribute('x', Math.max(0, vx).toFixed(1));
  vr.setAttribute('y', Math.max(0, vy).toFixed(1));
  vr.setAttribute('width', Math.min(210, Math.max(8, vw)).toFixed(1));
  vr.setAttribute('height', Math.min(120, Math.max(6, vh)).toFixed(1));
}}

function edgeDirectionClass(e, rootC, upC, downC) {{
  const cf = e.canonFrom, ct = e.canonTo;
  if ((cf === rootC || downC.has(cf)) && downC.has(ct)) return 'down';
  if ((ct === rootC || upC.has(ct)) && upC.has(cf)) return 'up';
  return '';
}}

function updateLabelVisibility() {{
  const {{ upC, downC }} = transitiveCanonical(selectedCanon);
  for (const e of G.edges) {{
    if (!e._lblEl) continue;
    const dir = edgeDirectionClass(e, selectedCanon, upC, downC);
    const vis = (dir !== '' && cam.k >= 0.45) || (showAllLabels && cam.k >= 0.55 && !isolateMode);
    e._lblEl.classList.toggle('hidden', !vis);
  }}
}}

function updateHighlight() {{
  const {{ upC, downC }} = transitiveCanonical(selectedCanon);
  const hasSel = Boolean(selectedCanon && canonPrimary.has(selectedCanon));
  const eraNum = eraFilterVal === '' ? null : Number(eraFilterVal);

  for (const n of G.nodes) {{
    const c = n.canonicalId;
    const isSel = c === selectedCanon;
    const isUp = upC.has(c);
    const isDown = downC.has(c);
    const inChain = !hasSel || isSel || isUp || isDown;
    const eraOk = eraNum === null || n.era === eraNum;
    const hide = isolateMode && hasSel && !inChain;
    n._el.classList.toggle('hidden', hide);
    n._el.classList.toggle('sel', isSel);
    n._el.classList.toggle('up', isUp);
    n._el.classList.toggle('down', isDown);
    n._el.classList.toggle('dim', (!inChain && hasSel) || !eraOk);
  }}

  for (const e of G.edges) {{
    const dir = edgeDirectionClass(e, selectedCanon, upC, downC);
    const inChain = dir !== '';
    const hide = isolateMode && hasSel && !inChain;
    e._el.classList.toggle('hidden', hide);
    e._el.classList.toggle('up', dir === 'up');
    e._el.classList.toggle('down', dir === 'down');
    e._el.classList.toggle('dim', hasSel && !inChain);
    e._el.setAttribute('marker-end', dir === 'up' ? 'url(#arrUp)' : (dir === 'down' ? 'url(#arrDown)' : 'url(#arr)'));
    if (e._lblEl) {{
      e._lblEl.classList.toggle('up', dir === 'up');
      e._lblEl.classList.toggle('down', dir === 'down');
    }}
  }}
  updateLabelVisibility();
}}

function renderInspector(cid) {{
  const box = document.getElementById('inspectorBody');
  const n = canonPrimary.get(cid);
  if (!n) {{
    box.innerHTML = '<div style="color:var(--muted)">点击画布中任意节点（含 ↩ 复用节点）即可点亮全部相关上下游链路。</div>';
    return;
  }}
  const {{ upC, downC }} = transitiveCanonical(cid);
  const directIn = canonIn.get(cid) || [];
  const directOut = canonOut.get(cid) || [];
  const copies = G.nodes.filter(x => x.canonicalId === cid).length;
  const uri = ICONS[cid];
  const img = uri ? `<img class="mini-icon" src="${{uri}}" alt="" />` : '';

  const chip = (id, via) => {{
    const tn = canonPrimary.get(id);
    const tu = ICONS[id];
    return `<div class="chip" data-jump="${{esc(id)}}">
      ${{tu ? `<img class="mini-icon" style="width:16px;height:16px" src="${{tu}}" alt="" />` : ''}}
      <span>${{esc(tn ? tn.name : id)}}</span>
      <span class="via">${{esc(via)}}</span>
    </div>`;
  }};

  const realRecs = DATA.recipes.filter(r => r.output.id === cid);
  let recHtml = '';
  if (realRecs.length) {{
    recHtml = `<div class="sec-title">真实 JSON 配方明细 (${{realRecs.length}})</div>` + realRecs.slice(0, 12).map(r => {{
      const ins = r.inputs.map(i => `${{i.name}}×${{i.count}}`).join(' + ');
      return `<div class="rec-box"><div class="rm">${{esc(r.machine)}}</div><div>${{esc(ins)}} ──▶ <b style="color:var(--ok)">${{esc(r.output.name)}}×${{r.output.count}}</b></div></div>`;
    }}).join('');
  }}

  box.innerHTML = `
    <h2>${{img}}<span>${{esc(n.name)}}</span></h2>
    <div class="sub-id">ID: ${{esc(cid)}} · <b>E${{n.era}}</b> · 图中出现 ${{copies}} 处 · 上游 ${{upC.size}} / 下游 ${{downC.size}}</div>
    <div style="display:flex;gap:6px;margin-bottom:8px">
      <button class="btn warn" onclick="toggleIsolate(true)">隔离看它的完整链</button>
      <button class="btn" onclick="centerOnNode('${{esc(cid)}}', 0.95)">定位主节点</button>
    </div>
    <div class="sec-title">▲ 直接上游原料 (${{directIn.length}})</div>
    <div class="chip-list">${{directIn.length ? directIn.map(e => chip(e.from, e.label)).join('') : '<span style="color:var(--muted);font-size:12px">源头原矿 / 起始节点</span>'}}</div>
    <div class="sec-title down">▼ 直接下游产物 (${{directOut.length}})</div>
    <div class="chip-list">${{directOut.length ? directOut.map(e => chip(e.to, e.label)).join('') : '<span style="color:var(--muted);font-size:12px">终局产物 / 终端</span>'}}</div>
    ${{recHtml}}
  `;
}}

function selectNode(cid, recenter) {{
  selectedCanon = cid;
  updateHighlight();
  renderInspector(cid);
  if (recenter) centerOnNode(cid, Math.max(cam.k, 0.88));
}}

function centerOnNode(cid, targetK) {{
  const n = canonPrimary.get(cid);
  if (!n) return;
  const rect = stage.getBoundingClientRect();
  cam.k = targetK || cam.k;
  cam.x = rect.width / 2 - (n.x + G.nodeW / 2) * cam.k;
  cam.y = rect.height / 2 - (n.y + G.nodeH / 2) * cam.k;
  applyCam();
}}

function fitNodes(nodeList) {{
  if (!nodeList.length) return;
  const rect = stage.getBoundingClientRect();
  let minX = Infinity, minY = Infinity, maxX = -Infinity, maxY = -Infinity;
  for (const n of nodeList) {{
    minX = Math.min(minX, n.x);
    minY = Math.min(minY, n.y);
    maxX = Math.max(maxX, n.x + G.nodeW);
    maxY = Math.max(maxY, n.y + G.nodeH);
  }}
  const bw = Math.max(200, maxX - minX + 80);
  const bh = Math.max(160, maxY - minY + 80);
  cam.k = Math.max(0.18, Math.min(1.15, Math.min(rect.width / bw, rect.height / bh)));
  cam.x = (rect.width - (maxX + minX) * cam.k) / 2;
  cam.y = (rect.height - (maxY + minY) * cam.k) / 2;
  applyCam();
}}

function toggleIsolate(forceOn) {{
  isolateMode = typeof forceOn === 'boolean' ? forceOn : !isolateMode;
  document.getElementById('isolateBtn').classList.toggle('active', isolateMode);
  updateHighlight();
  if (isolateMode && selectedCanon && canonPrimary.has(selectedCanon)) {{
    const {{ upC, downC }} = transitiveCanonical(selectedCanon);
    const sub = G.nodes.filter(n => n.canonicalId === selectedCanon || upC.has(n.canonicalId) || downC.has(n.canonicalId));
    fitNodes(sub);
  }}
}}

// Pan & Zoom
let dragging = false, lx = 0, ly = 0;
stage.addEventListener('mousedown', e => {{
  if (e.button !== 0) return;
  dragging = true; lx = e.clientX; ly = e.clientY;
  stage.classList.add('dragging');
}});
window.addEventListener('mousemove', e => {{
  if (!dragging) return;
  cam.x += e.clientX - lx;
  cam.y += e.clientY - ly;
  lx = e.clientX; ly = e.clientY;
  applyCam();
}});
window.addEventListener('mouseup', () => {{
  dragging = false; stage.classList.remove('dragging');
}});
stage.addEventListener('wheel', e => {{
  e.preventDefault();
  const rect = stage.getBoundingClientRect();
  const mx = e.clientX - rect.left, my = e.clientY - rect.top;
  const factor = e.deltaY < 0 ? 1.14 : 0.88;
  const nk = Math.max(0.14, Math.min(2.2, cam.k * factor));
  cam.x = mx - (mx - cam.x) * (nk / cam.k);
  cam.y = my - (my - cam.y) * (nk / cam.k);
  cam.k = nk;
  applyCam();
}}, {{ passive: false }});

document.getElementById('inspector').addEventListener('click', e => {{
  const c = e.target.closest('.chip[data-jump]');
  if (c) selectNode(c.dataset.jump, true);
}});
document.getElementById('isolateBtn').onclick = () => toggleIsolate();
document.getElementById('allLabelsBtn').onclick = function() {{
  showAllLabels = !showAllLabels;
  this.classList.toggle('active', showAllLabels);
  updateLabelVisibility();
}};
document.getElementById('fitBtn').onclick = () => {{ isolateMode = false; document.getElementById('isolateBtn').classList.remove('active'); updateHighlight(); fitNodes(G.nodes); }};
document.getElementById('zoomInBtn').onclick = () => {{ cam.k = Math.min(2.2, cam.k * 1.2); applyCam(); }};
document.getElementById('zoomOutBtn').onclick = () => {{ cam.k = Math.max(0.14, cam.k / 1.2); applyCam(); }};
document.getElementById('resetBtn').onclick = () => {{ isolateMode = false; document.getElementById('isolateBtn').classList.remove('active'); selectNode('annihilation:steel_casing', true); }};

// Search + Era filter
const searchEl = document.getElementById('searchInput');
const eraEl = document.getElementById('eraFilter');
const machEl = document.getElementById('machineFilter');
[...new Set(DATA.recipes.map(r => r.machine))].sort().forEach(m => {{
  const o = document.createElement('option'); o.value = m; o.textContent = m; machEl.appendChild(o);
}});

let currentTab = 'graph';
searchEl.addEventListener('input', () => {{
  const q = searchEl.value.trim().toLowerCase();
  if (currentTab === 'graph') {{
    if (!q) return;
    const prims = [...canonPrimary.values()];
    const hit = prims.find(n => n.name.toLowerCase() === q)
      || prims.find(n => n.name.toLowerCase().includes(q) || n.canonicalId.toLowerCase().includes(q));
    if (hit) selectNode(hit.canonicalId, true);
  }} else if (currentTab === 'recipes') {{
    renderRecipeTable(q);
  }}
}});
eraEl.addEventListener('change', () => {{ eraFilterVal = eraEl.value; updateHighlight(); }});
machEl.addEventListener('change', () => renderRecipeTable(searchEl.value.trim().toLowerCase()));

// Tab 2: Recipe table
function renderRecipeTable(q) {{
  const mval = machEl.value;
  const list = DATA.recipes.filter(r => {{
    if (mval && r.machine !== mval) return false;
    if (!q) return true;
    const blob = (r.machine + ' ' + r.id + ' ' + r.output.name + ' ' + r.output.id + ' ' + r.inputs.map(i => i.name + ' ' + i.id).join(' ')).toLowerCase();
    return blob.includes(q);
  }});
  const pill = (id, label, out) => `<span class="pill ${{out ? 'out' : ''}}" data-goto="${{esc(id)}}">${{ICONS[id] ? `<img class="mini-icon" style="width:16px;height:16px" src="${{ICONS[id]}}" />` : ''}}${{esc(label)}}</span>`;
  let html = `<div style="font-size:12px;color:var(--muted);margin-bottom:8px">共匹配 <b>${{list.length}}</b> / ${{DATA.recipes.length}} 条真实配方（点击任意物品直接跳回总图点亮它的完整上下游链）</div>`;
  html += list.slice(0, 300).map(r => `<div class="recipe-row">
    <span class="mtag">${{esc(r.machine)}}</span>
    ${{r.inputs.map(i => pill(i.id, `${{i.name}} ×${{i.count}}`, false)).join('<span>+</span>')}}
    <span style="color:var(--ok);font-weight:700">──▶</span>
    ${{pill(r.output.id, `${{r.output.name}} ×${{r.output.count}}`, true)}}
  </div>`).join('');
  document.getElementById('view-recipes').innerHTML = html;
}}
document.getElementById('view-recipes').addEventListener('click', e => {{
  const p = e.target.closest('.pill[data-goto]');
  if (!p) return;
  const id = p.dataset.goto;
  if (canonPrimary.has(id)) {{
    switchTab('graph');
    selectNode(id, true);
  }}
}});

// Tab 3: 55 reactions
function renderReactions() {{
  const els = DATA.elements;
  const map = {{}};
  DATA.reactions.forEach(r => {{ map[r.a + '|' + r.b] = r; map[r.b + '|' + r.a] = r; }});
  let html = `<h2 style="color:var(--accent);margin-top:0">11 × 11 双元素 55 反应速查矩阵</h2><div style="overflow-x:auto"><table class="matrix"><thead><tr><th>元素</th>${{els.map(e => `<th style="color:${{e.color}}">${{e.zh}}</th>`).join('')}}</tr></thead><tbody>`;
  for (const rEl of els) {{
    html += `<tr><th style="color:${{rEl.color}}">${{rEl.zh}}</th>`;
    for (const cEl of els) {{
      if (rEl.id === cEl.id) {{ html += `<td style="color:#364b63">—</td>`; continue; }}
      const rx = map[rEl.id + '|' + cEl.id];
      html += rx ? `<td title="${{esc(rx.desc)}}"><b>${{esc(rx.name)}}</b></td>` : `<td>—</td>`;
    }}
    html += `</tr>`;
  }}
  html += `</tbody></table></div>`;
  document.getElementById('view-reactions').innerHTML = html;
}}

function switchTab(tab) {{
  currentTab = tab;
  document.querySelectorAll('header .btn[data-tab]').forEach(b => b.classList.toggle('active', b.dataset.tab === tab));
  document.getElementById('view-graph').classList.toggle('hidden', tab !== 'graph');
  document.getElementById('view-recipes').classList.toggle('hidden', tab !== 'recipes');
  document.getElementById('view-reactions').classList.toggle('hidden', tab !== 'reactions');
  machEl.classList.toggle('hidden', tab !== 'recipes');
  eraEl.classList.toggle('hidden', tab !== 'graph');
  document.getElementById('isolateBtn').classList.toggle('hidden', tab !== 'graph');
  document.getElementById('allLabelsBtn').classList.toggle('hidden', tab !== 'graph');
  document.getElementById('fitBtn').classList.toggle('hidden', tab !== 'graph');
  if (tab === 'recipes') renderRecipeTable(searchEl.value.trim().toLowerCase());
}}
document.querySelectorAll('header .btn[data-tab]').forEach(b => b.onclick = () => switchTab(b.dataset.tab));

buildGraphDom();
renderReactions();
selectNode('annihilation:steel_casing', true);
</script>
</body>
</html>
"""


def main() -> None:
    data, all_recipes, graph = build_tech_tree_data()
    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    icons = collect_icons(data, all_recipes, graph)
    OUT_HTML.parent.mkdir(parents=True, exist_ok=True)
    html = build_developer_html(data, all_recipes, graph, icons)
    OUT_HTML.write_text(html, encoding="utf-8")

    print(f"[OK] Generated {OUT_JSON.relative_to(ROOT)} ({len(data['nodes'])} nodes, {len(data['reactions'])} reactions)")
    print(f"[OK] Generated {OUT_HTML.relative_to(ROOT)} ({len(html.encode('utf-8')) / 1024:.1f} KB, "
          f"BOX-FREE GRAPH: {len(graph['nodes'])} nodes ({graph['refCount']} local refs), {len(graph['edges'])} edges, "
          f"avg edge {graph['avgEdgePx']}px, canvas {graph['canvasW']}x{graph['canvasH']}, "
          f"connected components: {graph['compSizes'][:5]}, {len(icons)} embedded icons)")


if __name__ == "__main__":
    main()
