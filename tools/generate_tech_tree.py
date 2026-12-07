#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Unified Tech Tree Data & Standalone Interactive Web App Generator (v5.8)
------------------------------------------------------------------------
Generates BOTH:
  1. `src/main/resources/assets/annihilation/ui/tech_tree.json`
     — Consumed directly by in-game `UegTechTreeScreen.java` (hotkey H + terminal/inventory buttons);
  2. `docs/tech-tree/index.html`
     — Zero-dependency, offline-ready, GitHub-Pages-ready interactive sci-fi Tech Tree Web App
       with real Base64 16x16 mod pixel icons, pan/zoom SVG canvas, live search/filters,
       localStorage progress tracker, real extracted recipes, 11-element x 55-reaction matrix,
       and dual-dimension / 11+1 megastructure field guide.

Strict font rule: open-source Noto Sans SC / Source Han Sans SC only (no commercial fonts).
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

# Canonical 11 elements (strictly aligned with ElementType.java: 火/冰/水/雷/风/地/木/光/生/凋/空)
CANONICAL_ELEMENTS = [
    {"id": "pyro", "zh": "火", "en": "Pyro", "era": 3, "route": "湿法酸浸与逆流萃取", "color": "#FF3000", "dim": "主世界"},
    {"id": "cryo", "zh": "冰", "en": "Cryo", "era": 3, "route": "深冷精馏", "color": "#C8FFFD", "dim": "主世界"},
    {"id": "hydro", "zh": "水", "en": "Hydro", "era": 3, "route": "深冷精馏", "color": "#3151DB", "dim": "主世界"},
    {"id": "electro", "zh": "雷", "en": "Electro", "era": 3, "route": "湿法酸浸与逆流萃取", "color": "#DE00FF", "dim": "主世界"},
    {"id": "anemo", "zh": "风", "en": "Anemo", "era": 4, "route": "深冷精馏", "color": "#B2FFEA", "dim": "主世界"},
    {"id": "geo", "zh": "地", "en": "Geo", "era": 4, "route": "湿法酸浸与逆流萃取", "color": "#FFDE00", "dim": "核废土旧世"},
    {"id": "dendro", "zh": "木", "en": "Dendro", "era": 4, "route": "超临界真空冻干", "color": "#416B22", "dim": "主世界"},
    {"id": "optico", "zh": "光", "en": "Optico", "era": 4, "route": "单晶拉制", "color": "#FFFFFF", "dim": "以太彼岸"},
    {"id": "birtho", "zh": "生", "en": "Birtho", "era": 5, "route": "超临界真空冻干", "color": "#65FF70", "dim": "主世界"},
    {"id": "deatho", "zh": "凋", "en": "Deatho", "era": 5, "route": "超临界真空冻干", "color": "#A88A76", "dim": "核废土旧世"},
    {"id": "voido", "zh": "空", "en": "Voido", "era": 5, "route": "潘宁超导电磁离子阱", "color": "#B8BEDB", "dim": "以太彼岸"},
]

ERAS = [
    {"era": 0, "code": "E0", "name": "休眠苏醒", "subtitle": "开局算力终端与原始冶金", "color": "#94A3B8"},
    {"era": 1, "code": "E1", "name": "星辉重工", "subtitle": "钢外壳、火力发电与基础加工", "color": "#38BDF8"},
    {"era": 2, "code": "E2", "name": "雷纹与核废土", "subtitle": "氯碱化工、冷却循环与旧世折跃", "color": "#F59E0B"},
    {"era": 3, "code": "E3", "name": "暮影与裂变", "subtitle": "核裂变电站、EP 光谱捕集与分研院", "color": "#34D399"},
    {"era": 4, "code": "E4", "name": "恒星与彼岸", "subtitle": "聚变太阳、单晶硅、元素神兵与以太彼岸", "color": "#A78BFA"},
    {"era": 5, "code": "E5", "name": "虚界奇点", "subtitle": "反物质对撞、奇点坍缩与双界星港决战", "color": "#F472B6"},
    {"era": 6, "code": "E6", "name": "湮灭双冠", "subtitle": "湮灭神兵神甲、虚空造物炉与世界基因库", "color": "#FDE047"},
]

TRACKS = [
    {"id": "industry", "name": "工业与合金阶梯", "color": "#38D4F8"},
    {"id": "energy", "name": "能源、化工与核聚变", "color": "#F5B841"},
    {"id": "element", "name": "11 平等元素与魔导神兵", "color": "#5CE89A"},
    {"id": "explore", "name": "跨维折跃、巨构与终局", "color": "#B57CFF"},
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


# Master 52-node layout: (id, era, track, col, row, parents_override, unlock_hint, extra_meta_if_non_adv)
# col: 0..11 horizontal progression column, row: 0..7 vertical lane
NODE_SPECS: list[tuple[str, int, str, float, float, list[str] | None, str, dict[str, Any] | None]] = [
    # ---- E0 ----
    ("e0_terminal", 0, "industry", 0.0, 0.5, [], "在破碎废土主世界苏醒：放置算力终端并投入启动光盘零耗能解锁 E1",
     {"title": "UEG 数据衍化算力终端", "description": "在沙漏裂隙灾变后的破碎主世界苏醒：放置【UEG 数据衍化算力终端】并投入【休眠舱启动光盘】，零耗能破译 E1 蓝图（附 16 份应急口粮）。",
      "icon": "annihilation:data_research_terminal", "frame": "goal"}),
    ("ueg_architecture", 0, "explore", 0.0, 6.2, ["e0_terminal"], "使用切石机用常见建材批量加工 136 种 UEG 科幻建筑与 3D 内饰方块",
     {"title": "UEG 136 种科幻建筑与内饰", "description": "解锁并制造暗钛装甲、微晶白瓷、氧化铜桁架、11 元素发光徽章砖与量子吊灯/休眠舱等 136 种定制 3D 建材。",
      "icon": "annihilation:ueg_element_orrery", "frame": "task"}),

    # ---- E1 ----
    ("root", 1, "industry", 1.2, 0.5, ["e0_terminal"], "锻造第一块钢外壳，正式步入 E1 重工业纪元", None),
    ("e1_power", 1, "energy", 1.2, 2.2, ["root"], "搭建燃炉产能机与导能管网，输出第一束稳定工业能流", None),
    ("ueg_wire_grid", 1, "energy", 2.2, 2.8, ["e1_power"], "架设 19 种线圈独立物理导线、输能中继塔、12m 无线供能桩、通用充能底座与多功能工程拆解器",
     {"title": "架空输能能网与无线供能桩", "description": "使用【UEG 超导拉线卷轴】消耗全部 19 种金属/合金/以太/超导线圈拉设对应材质物理悬链导线（18~64m，8k~500M E/t，副手放线圈可直接指定），配合【UEG 输能中继塔】【UEG 无线供能桩】【UEG 通用能量充能底座】与【UEG 多功能工程调试拆解器】构筑全场无管线工业园区。",
      "icon": "annihilation:ueg_wireless_power_hub", "frame": "goal"}),
    ("cat_upgrades", 1, "industry", 2.2, 1.3, ["e1_power"], "在终端 CAT 槽依次安装 Mk.I~Mk.IV 算力配件以解锁 E2~E6 纪元",
     {"title": "算力配件 Mk.I ~ Mk.IV", "description": "制造并插入算力终端 CAT 槽，逐阶破译 E2 化工与核能、E3 裂变与元素、E4 聚变与以太彼岸、E5-E6 终局科技。",
      "icon": "annihilation:compute_module_mk1", "frame": "goal"}),

    # ---- E2 ----
    ("e2_key", 2, "industry", 3.0, 0.5, ["e1_power", "cat_upgrades"], "合成雷纹合金外壳，解锁 E2 化工与核能设备", None),
    ("chlor_alkali", 2, "energy", 3.9, 1.9, ["e2_key"], "建造工业电解槽，打通氯碱与霍尔炼铝工艺线", None),
    ("coolant_loop", 2, "energy", 3.9, 2.9, ["e2_key"], "建造冷却液处理机，建立核能与高能机器的氟化冷却循环", None),
    ("acid_leaching", 2, "energy", 4.8, 1.9, ["chlor_alkali"], "建造化学酸浸釜，量产浓硫酸与氢氟酸", None),
    ("wasteland_gate", 2, "explore", 3.2, 6.2, ["e2_key"], "建造旧世焦土折跃门，右键前往核废土旧世采集 3× 铀/钨/钴与探索 地/凋 分研院",
     {"title": "旧世焦土折跃门（核废土）", "description": "跨维折跃至【核废土旧世】(E2-E3)：3× 铀/钨/钴/萤石富矿带，并坐落 地/凋 两座 169×159 超级分研院。",
      "icon": "annihilation:wasteland_gate_controller", "frame": "goal"}),
    ("hunt_pyroclast", 2, "explore", 4.3, 6.8, ["wasteland_gate"], "在核废土或高温地带讨伐熔核锻造傀儡获取硫与矿渣", None),

    # ---- E3 ----
    ("e3_key", 3, "industry", 5.6, 0.5, ["acid_leaching"], "合成暮影合金外壳，跨入 E3 核能与元素分离时代", None),
    ("matter_comp", 3, "industry", 6.5, 0.0, ["e3_key"], "建造重子物质压缩机，为高阶奇点压制储备物质团", None),
    ("fission_online", 3, "energy", 5.8, 2.5, ["e3_key", "coolant_loop"], "建造核裂变反应堆控制器与多方块电站并安全点火", None),
    ("purex_cycle", 3, "energy", 6.8, 2.1, ["fission_online"], "乏燃料棒酸浸 + 萃取，再生浓缩铀与高阶凋相原料", None),
    ("hunt_wraith", 3, "explore", 5.8, 7.2, ["fission_online", "wasteland_gate"], "清理核废土或辐射区的衰变辐射畸变体", None),
    ("ep_capture", 3, "element", 5.8, 4.2, ["e3_key"], "建造 EP 元素捕集塔，按群系丰度平等抽取全部 11 元素（水 1×/冷却液 2×/液态以太 4×）", None),
    ("sx_line", 3, "element", 6.8, 3.6, ["ep_capture"], "搭建湿法 P507 逆流萃取线，精炼 火/雷/地 高纯金属元素", None),
    ("cryo_line", 3, "energy", 6.8, 3.0, ["ep_capture"], "建造林德双塔深冷精馏塔，分离 冰/水/风 及聚变燃料", None),
    ("institute_monument", 3, "explore", 5.5, 5.7, ["ep_capture"], "按 K 打开星图定位主世界 7 座、核废土 2 座、以太彼岸 2 座共 11 座唯一 169×159 超级分研院",
     {"title": "11 座唯一超级分研院与博物馆", "description": "探索 169×159×90 博物馆级分研院综合体：公共科学博物馆、四层科研楼、停机坪穿梭机与地下金库，85% EP 特富集场！",
      "icon": "annihilation:sanctum_core_pyro", "frame": "goal"}),
    ("sanctum_discovery", 3, "explore", 6.5, 5.7, ["institute_monument"], "攻略分研院中央守卫者，获取对应元素的统御定标芯片", None),
    ("hunt_guardian", 3, "explore", 7.4, 5.4, ["sanctum_discovery"], "击败 950 HP 双阶段 11 技能上古圣所机甲守卫，收获相位引擎残片", None),
    ("lore_collector", 3, "explore", 7.4, 6.2, ["sanctum_discovery"], "在分研院与总馆展柜中收集 #01~#08 黄金纪元黑匣子日志芯片", None),
    ("hunt_phase_jelly", 3, "explore", 6.7, 6.9, ["ep_capture"], "在高空/彼岸讨伐相位织网水母收集风相精矿", None),

    # ---- E4 ----
    ("e4_key", 4, "industry", 7.6, 0.5, ["e3_key"], "合成恒星合金外壳，解锁 E4 聚变、单晶硅与以太彼岸", None),
    ("cz_wafer", 4, "industry", 8.5, 0.0, ["e4_key"], "建造柴氏单晶拉晶炉，制备 9N 悬浮区熔单晶硅与光相晶体", None),
    ("antimatter_sky", 4, "industry", 8.5, 1.0, ["e4_key"], "在高空架设反物质捕集器，为 E5 对撞反应积累反物质", None),
    ("deuterium_tritium", 4, "energy", 7.8, 2.9, ["cryo_line"], "深冷提纯氘与氚气瓶，点亮受控核聚变之种", None),
    ("tokamak_fusion", 4, "energy", 8.7, 2.9, ["deuterium_tritium", "e4_key"], "启动托卡马克聚变反应堆，跨入百万瓦级清洁能源", None),
    ("aether_siphon", 4, "energy", 8.5, 2.0, ["e4_key"], "建造以太相位反应堆，虹吸并稳定高维以太能量", None),
    ("liquid_aether_get", 4, "energy", 9.4, 2.0, ["aether_siphon"], "获得星钢靛蓝液态以太，可将 EP 塔捕集效率提升至 4×", None),
    ("infinite_aether", 4, "energy", 10.3, 2.0, ["liquid_aether_get"], "构筑无限以太虹吸泉，彻底解放后期流体与能源供给", None),
    ("sfe_bio", 4, "element", 7.8, 3.8, ["e4_key", "ep_capture"], "建造 -80°C 超临界冻干机，无损提纯 木/生/凋 生物法则元素", None),
    ("ec_sinter", 4, "element", 8.6, 4.3, ["e4_key", "sx_line", "sfe_bio"], "使用热等静压机将高纯元素烧结为本征压块", None),
    ("dual_catalysts", 4, "element", 9.4, 3.6, ["aether_siphon", "ec_sinter"], "合成六大双元素工业合晶，驱动高阶奇点配方", None),
    ("first_blade", 4, "element", 9.4, 4.6, ["ec_sinter"], "锻造首把元素魔导战刃（置于通用能量充能底座或携带供能核心高速补能）", None),
    ("first_railbow", 4, "element", 10.2, 4.1, ["first_blade"], "制造 44m 电磁相位轨道狙击弓，远程触发 55 种元素反应", None),
    ("first_artifact", 4, "element", 10.2, 4.8, ["first_blade"], "制造元素法器，支持范围元素附着与核辐射净化术", None),
    ("energy_core", 4, "element", 10.2, 5.4, ["first_blade"], "制作随身无线供能核心，放背包自动为全套神兵补能", None),
    ("aether_gate", 4, "explore", 8.3, 6.2, ["e4_key"], "建造以太彼岸相位门，前往能量界探索 光/空 分研院与中心星港圣殿",
     {"title": "以太彼岸相位门（能量界）", "description": "跨维折跃至【能量界·以太彼岸】(E4-E6)：抵达南侧接驳台，正面仰望 249×245 双界沙漏总控星港圣殿！",
      "icon": "annihilation:aether_realm_gate_controller", "frame": "goal"}),
    ("hunt_voidspawn", 4, "explore", 9.1, 6.9, ["aether_siphon", "aether_gate"], "清剿以太断冷或能量界滋生的噬元生物群", None),
    ("monument_beacon", 4, "explore", 9.1, 5.7, ["aether_gate"], "防坏档终极保险：集齐跨维物料在被毁唯一遗迹原址 180 格内应急重构",
     {"title": "UEG 遗迹重构信标（防坏档）", "description": "当唯一巨构意外被核爆摧毁时，携跨维补足物料在原址 180 格内右键，即可无损重建整座超级巨构（不重复刷箱）。",
      "icon": "annihilation:monument_restoration_beacon", "frame": "task"}),

    # ---- E5 ----
    ("e5_key", 5, "industry", 9.6, 0.5, ["antimatter_sky", "cz_wafer"], "合成虚界合金外壳，开启 E5 正反物质湮灭纪元", None),
    ("collider_online", 5, "energy", 10.4, 1.1, ["e5_key"], "在 4 座磁约束环保护下启动正反物质湮灭反应腔（0% 爆炸率）", None),
    ("annihilation_power", 5, "energy", 11.2, 1.5, ["collider_online"], "建造亿瓦级正反物质湮灭产能核，实现终极海量供能", None),
    ("singularity_forge", 5, "industry", 11.1, 0.5, ["collider_online", "matter_comp"], "以奇点压制机坍缩出第一颗湮灭奇点", None),
    ("nexus_starport", 5, "explore", 10.1, 6.2, ["aether_gate", "singularity_forge"], "登上 249×245×171 双界沙漏总控星港圣殿，在 120 格天体星盘祭坛迎战最终 Boss",
     {"title": "双界沙漏总控星港圣殿 (249×245)", "description": "以太彼岸中心全档唯一太空城巨构：120 格星环决战场、4 座裂爪磁极尖塔、黄金纪元总博物馆、12 舱生态休眠穹顶与三层舰桥。",
      "icon": "annihilation:aether_altar_core", "frame": "goal"}),
    ("slay_devourer", 5, "explore", 11.1, 6.2, ["nexus_starport", "singularity_forge"], "在星港祭坛投入奇点激活 4200 HP 三阶段巨构 Boss【以太吞噬者】，夺回失控相位核心", None),

    # ---- E6 ----
    ("e6_key", 6, "industry", 12.1, 0.5, ["slay_devourer"], "合成终极湮灭合金外壳，破译 E6 黄金纪元终局科技", None),
    ("annihilation_sword", 6, "element", 12.1, 4.1, ["singularity_forge", "e6_key"], "锻造冠名超模终局神剑【湮灭之剑】", None),
    ("annihilation_armor", 6, "element", 12.1, 4.9, ["singularity_forge", "e6_key"], "锻造四件套星辉飞行神甲【湮灭战甲】", None),
    ("e6_graduation", 6, "industry", 13.0, 2.0, ["e6_key", "annihilation_power"], "点亮空元造物炉与重启世界终端，封堵双界连接点！", None),
    ("world_reboot_dual_ring", 6, "explore", 13.0, 3.6, ["e6_graduation"], "同时运行世界环境库还原终端（逐环重建岩层沃土清泉）与世界基因库复苏终端（覆绿生林复苏生灵），将破碎主世界长回正常世界！", None),
]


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


def resolve_item_name(item_id: str, zh: dict[str, str]) -> str:
    if ":" not in item_id:
        return item_id
    ns, path = item_id.split(":", 1)
    if ns == "annihilation":
        return zh.get(f"item.annihilation.{path}") or zh.get(f"block.annihilation.{path}") or path
    vanilla_zh = {
        "iron_ingot": "铁锭", "copper_ingot": "铜锭", "gold_ingot": "金锭", "redstone": "红石",
        "redstone_block": "红石块", "glass": "玻璃", "glass_pane": "玻璃板", "tinted_glass": "遮光玻璃",
        "obsidian": "黑曜石", "deepslate": "深板岩", "smooth_quartz": "平滑石英", "sea_lantern": "海晶灯",
        "glowstone_dust": "荧石粉", "nether_star": "下界之星", "end_crystal": "末地水晶",
        "hopper": "漏斗", "piston": "活塞", "iron_block": "铁块", "coal": "煤炭", "sand": "沙子",
        "blast_furnace": "高炉", "furnace": "熔炉", "anvil": "铁砧", "water_bucket": "水桶",
    }
    return vanilla_zh.get(path, path)


def extract_recipes_by_output(zh: dict[str, str]) -> dict[str, list[dict[str, Any]]]:
    by_out: dict[str, list[dict[str, Any]]] = {}
    for rec_root in (RES_DATA / "recipe", GEN_DATA / "recipe"):
        if not rec_root.exists():
            continue
        for rfile in rec_root.rglob("*.json"):
            try:
                robj = json.loads(rfile.read_text(encoding="utf-8"))
            except Exception:
                continue
            rtype = robj.get("type", "")
            out_id = None
            out_cnt = 1
            ings: list[str] = []
            label = rtype.split(":")[-1]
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
                ings = [f"{resolve_item_name(k, zh)} ×{v}" for k, v in counts.items()]
                label = "工作台合成"
            elif rtype == "minecraft:stonecutting":
                res = robj.get("result", {})
                out_id = res.get("id")
                out_cnt = res.get("count", 1)
                ing = robj.get("ingredient", {})
                if isinstance(ing, dict) and ing.get("item"):
                    ings = [resolve_item_name(ing["item"], zh)]
                label = "切石机加工"
            elif rtype.startswith("annihilation:"):
                out_obj = robj.get("output", {})
                out_id = out_obj.get("id")
                out_cnt = out_obj.get("count", 1)
                for ing in robj.get("ingredients", []):
                    if ing.get("item"):
                        ings.append(f"{resolve_item_name(ing['item'], zh)} ×{ing.get('count', 1)}")
                label = f"机器配方 ({rtype.split(':')[-1]})"
            if out_id and ings:
                by_out.setdefault(out_id, []).append({
                    "kind": label,
                    "inputs": ings[:6],
                    "output": f"{resolve_item_name(out_id, zh)} ×{out_cnt}",
                })
    return by_out


def find_icon_png(item_id: str) -> pathlib.Path | None:
    if not item_id.startswith("annihilation:"):
        return None
    name = item_id.split(":", 1)[1]
    # 1) Direct item or block texture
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
    # 2) Follow item model -> block model -> texture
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
            im = im.crop((0, 0, w, w))  # first animation frame
        buf = io.BytesIO()
        im.save(buf, format="PNG")
        return "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode("ascii")


# 为机器加工 / 讨伐 / 巨构探索类节点补充真实工艺与推进卡片，确保 52/52 节点 0 空白占位文
SUPPLEMENTAL_NODE_RECIPES: dict[str, list[dict[str, Any]]] = {
    "ueg_wire_grid": [
        {"kind": "19 种线圈 1-to-1 独立物理导线", "inputs": ["铅/锡/铁/铜/镍/铝/金/银/钢/钴/铬", "雷纹/钨/暮影/恒星/以太/零阻超导/虚界/湮灭"], "output": "18~64m 跨距 · 8k~500M E/t · 独立色相与轻重垂度（副手直接指定，拆除原样退还）"},
        {"kind": "纯有线中继 & 无线供能桩 & 充能底座", "inputs": ["UEG 输能中继塔(纯有线·8线)", "UEG 无线供能桩(唯一12m无线)", "UEG 通用能量充能底座", "UEG 多功能工程调试拆解器"], "output": "中继塔与接线柱纯有线输能；无线供能桩 12m 覆盖整厂用能设备"},
    ],
    "world_reboot_dual_ring": [
        {"kind": "第一环：世界环境库还原终端", "inputs": ["地/水/风本征压块", "失控相位核心", "湮灭合金外壳", "以太晶块"], "output": "从破碎主世界向外逐环(6→96m)封堵虚空裂隙、修复裂沟荒土与清泉"},
        {"kind": "第二环：世界基因库复苏终端（双环共振）", "inputs": ["32m 内同步运行两座终端", "耗能 60k + 50k E/t"], "output": "同步扩展至 96m：沃土覆绿、花草成林与和平生灵回归，复原正常主世界"},
    ],
    "cat_upgrades": [
        {"kind": "算力配件阶梯", "inputs": ["Mk.I(E2·1.5×)", "Mk.II(E3·2.5×)", "Mk.III(E4·4×)", "Mk.IV(E5-6·8×)"], "output": "插入算力终端 CAT 槽不消耗并解锁高阶蓝图"},
    ],
    "hunt_wraith": [
        {"kind": "核废土生态讨伐", "inputs": ["前往【核废土旧世】(E2 折跃门)", "携带抗辐装备与元素武装"], "output": "击杀辐射畸变体获取核素战利品"},
    ],
    "institute_monument": [
        {"kind": "全存档 11 座唯一巨构", "inputs": ["主世界 7 座(火/冰/水/雷/风/木/生)", "核废土 2 座(地/凋)", "以太彼岸 2 座(光/空)"], "output": "169×159×90 超级分研院（中庭 85% EP 锚点 + 博物馆 + 金库）"},
    ],
    "sanctum_discovery": [
        {"kind": "分研院定标获取", "inputs": ["击败分研院【圣所守卫者】(950 HP)", "或开启地下双层防爆金库展柜"], "output": "11 枚元素统御定标芯片（作模具永不消耗）"},
    ],
    "hunt_guardian": [
        {"kind": "分研院 Boss 战", "inputs": ["任意 169×159 分研院中庭/地下金库", "50% 血量二阶段用双元素反应破 60% 物理减伤"], "output": "必掉对应元素统御芯片与高阶核心材"},
    ],
    "lore_collector": [
        {"kind": "文明考古收藏", "inputs": ["11 座分研院公共博物馆展柜", "星港圣殿东翼黄金纪元总博物馆"], "output": "完整集齐 #01~#08 UEG 加密黑匣子（右键或终端[档案]翻阅）"},
    ],
    "hunt_phase_jelly": [
        {"kind": "以太彼岸高空狩猎", "inputs": ["穿越【以太彼岸相位门】抵达浮岛星海", "推荐电磁导轨弩 44m 瞬发对空狙击"], "output": "击杀相位浮灵掉落相位引擎残片"},
    ],
    "deuterium_tritium": [
        {"kind": "深冷精馏塔（副产氘）", "inputs": ["水相 1N 粗相 ×1", "空耐压钢瓶 ×1", "冷却液 200 mB"], "output": "水相精炼晶粉 ×2 + 聚变氘气瓶 ×1"},
        {"kind": "以太相位反应塔（锂增殖氚）", "inputs": ["锂粉 ×2", "空耐压钢瓶 ×1"], "output": "聚变氚气瓶 ×1"},
    ],
    "liquid_aether_get": [
        {"kind": "以太相位反应塔", "inputs": ["相位引擎残片 ×1", "冷却液 250 mB（防失超刷噬元生物）"], "output": "以太粉 ×2 + 液态以太 1000 mB"},
    ],
    "dual_catalysts": [
        {"kind": "以太相位反应塔（E4 四大母材）", "inputs": ["冰+雷→超导线圈×4", "火+水→王水×4", "地+火→第一壁×4", "冰+地→约束衬套×4"], "output": "对应双元素工业高阶母材"},
        {"kind": "以太相位反应塔（E5 两大终局母材）", "inputs": ["空压块+光压块 → 跨维折跃棱镜×2", "生压块+凋压块 → 生灭双极奇点媒质×2"], "output": "终局奇点压制与湮灭合金核心原料"},
    ],
    "slay_devourer": [
        {"kind": "星港圣殿 5×5 奇点祭坛", "inputs": ["磁约束环 ×4", "奇点稳定器 ×4", "手持湮灭奇点右键祭坛核心"], "output": "召唤 4200 HP 三阶段【以太吞噬者】→ 必掉失控相位核心"},
    ],
}


def build_tech_tree_data() -> dict[str, Any]:
    advs = load_advancements()
    zh = load_zh_lang()
    recipes_by_out = extract_recipes_by_output(zh)
    reactions = parse_55_reactions()

    nodes = []
    seen_ids = set()
    for nid, era, track, col, row, parents_ovr, hint, extra in NODE_SPECS:
        assert nid not in seen_ids, f"Duplicate tech tree node: {nid}"
        seen_ids.add(nid)
        if nid in advs:
            a = advs[nid]
            title = a["title"]
            desc = a["description"]
            icon = a["icon"]
            frame = a["frame"]
            adv_id = a["adv_id"]
            parents = parents_ovr if parents_ovr is not None else ([a["parent"]] if a["parent"] else [])
        else:
            assert extra is not None, f"Missing metadata for non-advancement node {nid}"
            title = extra["title"]
            desc = extra["description"]
            icon = extra["icon"]
            frame = extra["frame"]
            adv_id = ""
            parents = parents_ovr or []

        node_recipes = recipes_by_out.get(icon, [])[:3]
        if not node_recipes and nid in SUPPLEMENTAL_NODE_RECIPES:
            node_recipes = SUPPLEMENTAL_NODE_RECIPES[nid]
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
            "recipes": node_recipes,
        })

    # Verify all 44 advancements are included!
    missing_advs = set(advs.keys()) - seen_ids
    assert not missing_advs, f"Advancements missing from tech tree: {missing_advs}"
    # Verify all parent refs exist!
    for n in nodes:
        for p in n["parents"]:
            assert p in seen_ids, f"Node {n['id']} references unknown parent {p}"

    # Collect Base64 icons for web app
    web_icons: dict[str, str] = {}
    for n in nodes:
        ic = n["icon"]
        if ic not in web_icons:
            web_icons[ic] = png_to_data_uri(find_icon_png(ic))
    for el in CANONICAL_ELEMENTS:
        ic = f"annihilation:ueg_emblem_{el['id']}"
        web_icons[ic] = png_to_data_uri(find_icon_png(ic))

    return {
        "version": "v5.8",
        "title": "UEG 星辉重工 × 以太纪元 全景科技树",
        "eras": ERAS,
        "tracks": TRACKS,
        "elements": CANONICAL_ELEMENTS,
        "reactions": reactions,
        "nodes": nodes,
        "webIcons": web_icons,
    }


def write_web_app(data: dict[str, Any]) -> None:
    OUT_HTML.parent.mkdir(parents=True, exist_ok=True)
    payload_json = json.dumps(data, ensure_ascii=False)
    html = f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>UEG 星辉重工 × 以太纪元 — 交互式全景科技树 (v5.8)</title>
<style>
:root {{
  --bg-deep: #070C16;
  --bg-panel: #0D1626;
  --bg-card: #122038;
  --border: #213A5E;
  --border-hi: #38D4F8;
  --text: #E6F2FF;
  --muted: #8FA8C8;
  --accent: #38D4F8;
  --gold: #F5B841;
  --emerald: #5CE89A;
  --violet: #B57CFF;
}}
* {{ box-sizing: border-box; margin: 0; padding: 0; }}
html, body {{
  width: 100%; height: 100%; overflow: hidden;
  background: radial-gradient(circle at 25% 18%, #10203A 0%, #070C16 70%);
  color: var(--text);
  font-family: 'Noto Sans SC', 'Source Han Sans SC', 'PingFang SC', system-ui, -apple-system, sans-serif;
}}
.topbar {{
  height: 54px; display: flex; align-items: center; gap: 12px; padding: 0 18px;
  background: rgba(10, 18, 32, 0.94); border-bottom: 1px solid var(--border);
  position: relative; z-index: 30;
}}
.brand {{
  font-weight: 800; font-size: 16px; letter-spacing: 0.6px; color: var(--accent);
  display: flex; align-items: center; gap: 8px; white-space: nowrap;
}}
.brand small {{ font-size: 11px; color: var(--muted); font-weight: 500; }}
.view-tabs {{ display: flex; gap: 6px; margin-left: 8px; }}
.vtab {{
  padding: 6px 13px; border-radius: 6px; border: 1px solid var(--border);
  background: #0F1B30; color: var(--muted); cursor: pointer; font-size: 13px; font-weight: 600;
  transition: all .15s;
}}
.vtab:hover {{ border-color: var(--accent); color: var(--text); }}
.vtab.active {{ background: rgba(56, 212, 248, 0.16); border-color: var(--accent); color: #fff; }}
.toolbar {{ display: flex; align-items: center; gap: 8px; margin-left: auto; }}
.search-box {{
  background: #091222; border: 1px solid var(--border); border-radius: 6px;
  padding: 6px 10px; color: var(--text); font-size: 13px; width: 210px; outline: none;
}}
.search-box:focus {{ border-color: var(--accent); }}
.btn {{
  padding: 6px 11px; border-radius: 6px; border: 1px solid var(--border);
  background: #12213A; color: var(--text); cursor: pointer; font-size: 12px; font-weight: 600;
}}
.btn:hover {{ border-color: var(--accent); background: #172B4B; }}
.stat-pill {{
  font-size: 12px; padding: 5px 10px; border-radius: 999px;
  background: rgba(92, 232, 154, 0.14); border: 1px solid rgba(92, 232, 154, 0.45); color: var(--emerald);
  white-space: nowrap;
}}

.subbar {{
  height: 40px; display: flex; align-items: center; gap: 8px; padding: 0 18px;
  background: rgba(9, 16, 29, 0.88); border-bottom: 1px solid rgba(33,58,94,0.65);
  position: relative; z-index: 25; overflow-x: auto;
}}
.chip {{
  padding: 4px 10px; border-radius: 999px; border: 1px solid var(--border);
  background: #0E192C; color: var(--muted); font-size: 12px; cursor: pointer; white-space: nowrap;
}}
.chip.active {{ color: #fff; border-color: var(--accent); background: rgba(56,212,248,0.18); }}
.sep {{ width: 1px; height: 18px; background: var(--border); margin: 0 4px; }}

.main {{ position: relative; width: 100%; height: calc(100% - 94px); display: flex; }}
#tree-stage {{
  flex: 1; position: relative; overflow: hidden; cursor: grab;
  background-image:
    linear-gradient(rgba(56,212,248,0.04) 1px, transparent 1px),
    linear-gradient(90deg, rgba(56,212,248,0.04) 1px, transparent 1px);
  background-size: 40px 40px;
}}
#tree-stage:active {{ cursor: grabbing; }}
#canvas-world {{
  position: absolute; left: 0; top: 0; transform-origin: 0 0;
  width: 3100px; height: 1120px;
}}
.era-band {{
  position: absolute; top: 14px; bottom: 14px; border-radius: 10px;
  background: rgba(15, 27, 48, 0.38); border: 1px dashed rgba(56, 212, 248, 0.18);
  pointer-events: none;
}}
.era-header {{
  padding: 8px 12px; font-size: 13px; font-weight: 800; letter-spacing: 0.5px;
  border-bottom: 1px solid rgba(255,255,255,0.07);
}}
.era-header span {{ font-size: 11px; font-weight: 400; color: var(--muted); margin-left: 6px; }}
#edges-svg {{ position: absolute; inset: 0; width: 3100px; height: 1120px; pointer-events: none; }}

.node {{
  position: absolute; width: 186px; min-height: 62px; padding: 8px 10px;
  border-radius: 9px; background: linear-gradient(150deg, #13233E 0%, #0C1628 100%);
  border: 1.5px solid var(--border); cursor: pointer; user-select: none;
  display: flex; align-items: center; gap: 9px;
  box-shadow: 0 6px 18px rgba(0,0,0,0.45);
  transition: transform .12s, border-color .15s, box-shadow .15s;
}}
.node:hover {{ transform: translateY(-2px); border-color: var(--accent); box-shadow: 0 0 18px rgba(56,212,248,0.32); z-index: 12; }}
.node.selected {{ border-color: #fff; box-shadow: 0 0 24px rgba(56,212,248,0.62); z-index: 15; }}
.node.done {{ border-color: var(--emerald); background: linear-gradient(150deg, #102D2D 0%, #0B1B24 100%); }}
.node.frame-challenge {{ border-width: 2px; border-color: #C084FC; }}
.node.frame-goal {{ border-color: #F5B841; }}
.node.dimmed {{ opacity: 0.22; }}
.node-icon {{
  width: 34px; height: 34px; flex-shrink: 0; border-radius: 6px;
  background: #08101E; border: 1px solid rgba(56,212,248,0.35);
  display: flex; align-items: center; justify-content: center; position: relative;
}}
.node-icon img {{ width: 26px; height: 26px; image-rendering: pixelated; }}
.node-meta {{ min-width: 0; flex: 1; }}
.node-title {{ font-size: 12.5px; font-weight: 700; color: #F1F8FF; line-height: 1.25; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }}
.node-sub {{ font-size: 10.5px; color: var(--muted); margin-top: 3px; display: flex; align-items: center; gap: 5px; }}
.era-badge {{
  font-size: 10px; font-weight: 800; padding: 1px 5px; border-radius: 4px;
  background: rgba(56,212,248,0.16); color: var(--accent);
}}
.check-dot {{
  position: absolute; right: -5px; top: -5px; width: 15px; height: 15px; border-radius: 50%;
  background: var(--emerald); color: #052216; font-size: 10px; font-weight: 900;
  display: none; align-items: center; justify-content: center;
}}
.node.done .check-dot {{ display: flex; }}

/* Right Inspector Drawer */
.drawer {{
  width: 370px; background: rgba(11, 20, 36, 0.97); border-left: 1px solid var(--border);
  padding: 16px; overflow-y: auto; display: flex; flex-direction: column; gap: 12px;
  z-index: 20;
}}
.drawer-head {{ display: flex; align-items: center; gap: 12px; }}
.drawer-icon {{
  width: 52px; height: 52px; border-radius: 10px; background: #070E1A;
  border: 1.5px solid var(--accent); display: flex; align-items: center; justify-content: center; flex-shrink: 0;
}}
.drawer-icon img {{ width: 40px; height: 40px; image-rendering: pixelated; }}
.drawer h2 {{ font-size: 16px; line-height: 1.3; }}
.drawer-tags {{ display: flex; flex-wrap: wrap; gap: 6px; margin-top: 4px; }}
.tag {{ font-size: 11px; padding: 2px 7px; border-radius: 4px; background: #162845; color: #B8D8F8; }}
.card {{
  background: #0F1C32; border: 1px solid rgba(56,212,248,0.18); border-radius: 8px; padding: 11px 12px;
}}
.card h3 {{ font-size: 12px; color: var(--accent); margin-bottom: 6px; letter-spacing: 0.4px; }}
.card p {{ font-size: 12.5px; line-height: 1.65; color: #D4E6FA; }}
.link-list {{ display: flex; flex-wrap: wrap; gap: 6px; }}
.node-link {{
  padding: 4px 9px; border-radius: 5px; background: #142642; border: 1px solid var(--border);
  color: #E2F2FF; font-size: 12px; cursor: pointer;
}}
.node-link:hover {{ border-color: var(--accent); color: var(--accent); }}
.recipe-item {{ padding: 6px 8px; background: #0A1324; border-radius: 6px; margin-top: 6px; font-size: 12px; }}
.recipe-item .rk {{ color: var(--gold); font-weight: 700; font-size: 11px; }}
.toggle-done {{
  width: 100%; padding: 9px; border-radius: 7px; border: 1px solid var(--emerald);
  background: rgba(92,232,154,0.14); color: var(--emerald); font-weight: 700; cursor: pointer; font-size: 13px;
}}
.toggle-done.is-done {{ background: var(--emerald); color: #052014; }}

/* Secondary Views (Elements Matrix & Megastructures Guide) */
.page-panel {{
  display: none; width: 100%; height: calc(100% - 54px); overflow-y: auto; padding: 24px 32px;
}}
.page-panel.active {{ display: block; }}
.el-grid {{ display: grid; grid-template-columns: repeat(auto-fill, minmax(195px, 1fr)); gap: 12px; margin-top: 14px; }}
.el-card {{
  background: #0F1C32; border: 1px solid var(--border); border-radius: 10px; padding: 12px;
  display: flex; align-items: center; gap: 10px; cursor: pointer;
}}
.el-card.sel {{ border-color: var(--accent); box-shadow: 0 0 14px rgba(56,212,248,0.3); }}
.el-card img {{ width: 32px; height: 32px; image-rendering: pixelated; }}
.rx-table {{ width: 100%; border-collapse: collapse; margin-top: 16px; font-size: 12px; }}
.rx-table th, .rx-table td {{
  border: 1px solid var(--border); padding: 6px 5px; text-align: center; background: #0D1729;
}}
.rx-table th {{ background: #142440; color: var(--accent); }}
.rx-cell {{ cursor: pointer; transition: background .12s; }}
.rx-cell:hover {{ background: #1D355C !important; }}
.mono-grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(340px, 1fr)); gap: 16px; margin-top: 16px; }}
.mono-card {{ background: #0F1C32; border: 1px solid var(--border); border-radius: 12px; padding: 18px; line-height: 1.75; font-size: 13px; }}
.mono-card h3 {{ color: var(--accent); margin-bottom: 8px; font-size: 16px; }}
</style>
</head>
<body>
<div class="topbar">
  <div class="brand">◈ UEG 星辉重工 × 以太纪元 <small>v5.8 交互式全景科技树</small></div>
  <div class="view-tabs">
    <button class="vtab active" data-view="tree">全景科技树 (52 节点)</button>
    <button class="vtab" data-view="elements">11 本征元素 × 55 双元素反应</button>
    <button class="vtab" data-view="monuments">双维度 &amp; 11+1 巨构建筑图鉴</button>
  </div>
  <div class="toolbar">
    <input id="search" class="search-box" type="text" placeholder="搜索节点 / 机器 / 元素 / Boss..." />
    <button class="btn" id="btn-fit">适应屏幕</button>
    <button class="btn" id="btn-reset">重置打卡</button>
    <div class="stat-pill" id="stat-pill">已点亮 0 / 52</div>
  </div>
</div>

<div class="subbar" id="tree-subbar">
  <span style="font-size:12px;color:#8FA8C8;">轨道筛选：</span>
  <button class="chip active" data-track="all">全部轨道</button>
  <button class="chip" data-track="industry">工业与合金阶梯</button>
  <button class="chip" data-track="energy">能源、化工与核聚变</button>
  <button class="chip" data-track="element">11 平等元素与神兵</button>
  <button class="chip" data-track="explore">跨维折跃与巨构</button>
  <div class="sep"></div>
  <span style="font-size:12px;color:#8FA8C8;">快速定位：</span>
  <div id="era-jumps" style="display:flex;gap:6px;"></div>
</div>

<div class="main" id="view-tree">
  <div id="tree-stage">
    <div id="canvas-world">
      <svg id="edges-svg"></svg>
    </div>
  </div>
  <aside class="drawer" id="drawer">
    <div class="drawer-head">
      <div class="drawer-icon"><img id="d-icon" alt="" /></div>
      <div>
        <h2 id="d-title">点击任意节点查看详情</h2>
        <div class="drawer-tags" id="d-tags"></div>
      </div>
    </div>
    <button class="toggle-done" id="d-toggle">✓ 标记为已完成 / 已破译</button>
    <div class="card">
      <h3>节点说明与世界观</h3>
      <p id="d-desc"></p>
    </div>
    <div class="card">
      <h3>推进指引</h3>
      <p id="d-hint"></p>
    </div>
    <div class="card">
      <h3>前置依赖</h3>
      <div class="link-list" id="d-parents"></div>
    </div>
    <div class="card">
      <h3>后续解锁</h3>
      <div class="link-list" id="d-children"></div>
    </div>
    <div class="card" id="d-recipes-card">
      <h3>关联游戏内配方</h3>
      <div id="d-recipes"></div>
    </div>
  </aside>
</div>

<section class="page-panel" id="view-elements">
  <h2 style="color:var(--accent);font-size:20px;">11 平等本征元素（火 / 冰 / 水 / 雷 / 风 / 地 / 木 / 光 / 生 / 凋 / 空）× 55 双元素反应</h2>
  <p style="color:var(--muted);margin-top:6px;font-size:13px;">全部 11 种元素按生物群系真实丰度由 EP 捕集塔平等抽取（水 1× / 冷却液 2× / 液态以太 4×）；点击矩阵任意格子查看反应效果。</p>
  <div id="rx-banner" class="card" style="margin-top:14px;">
    <h3>反应详情</h3>
    <p id="rx-detail">点击下方 11×11 反应矩阵中的任意组合，即时查看二字中文反应名与实战效果。</p>
  </div>
  <div class="el-grid" id="el-grid"></div>
  <table class="rx-table" id="rx-table"></table>
</section>

<section class="page-panel" id="view-monuments">
  <h2 style="color:var(--accent);font-size:20px;">两大自定义维度 × 全存档唯一 11+1 座博物馆级超级巨构</h2>
  <div class="mono-grid">
    <div class="mono-card">
      <h3>1. UEG 本征元素分研院超级综合体（169×159×90 · 全档 11 座唯一）</h3>
      <p><strong>维度分布：</strong>主世界 7 座（火/冰/水/雷/风/木/生）、核废土旧世 2 座（地/凋）、能量界·以太彼岸 2 座（光/空）。<br/>
      <strong>建筑布局：</strong>中央子午仪双拱巨穹中庭（内置对应元素悬浮雕塑与 85% EP 特富集锚点）+ 南翼公共科学博物馆（弧形接待台、11 元素徽章长廊与 8 座开放式文物展柜）+ 北翼四层分主题科研楼（1F 理化与机械臂实验室 / 2F 倒挂金铜量子超算中心与咖啡休息吧 / 3F 学术报告厅与医务室 / 4F 院长战略指挥室）+ 西翼停机坪 13×9×4 实景轨道穿梭机与可入航管塔台 + 东翼 72 格双曲冷却塔 + 地下双层防爆金库。</p>
    </div>
    <div class="mono-card">
      <h3>2. 双界沙漏总控星港圣殿 · 磁极星门（249×245×171 · 全档唯一）</h3>
      <p><strong>坐标位置：</strong>【能量界·以太彼岸】中心 `(0, 96, 0)`，跨维折跃门直达南侧接驳台 `(0, 96, 118)`。<br/>
      <strong>建筑布局：</strong>直径 120 格天体星盘露天决战巨场（预装 5×5 奇点召唤祭坛，迎战 4200 HP 三阶段巨构 Boss【以太吞噬者】）+ 4 座裂爪分叉磁极脉冲尖塔 + 南侧蝠翼铜甲星港引桥 + 东翼黄金纪元文明总博物馆（完整收藏 #01~#08 黑匣子）+ 西翼环形步道与 12 座 2 格高蓝光休眠舱生态穹顶 + 北翼三层轨道司令舰桥。</p>
    </div>
    <div class="mono-card">
      <h3>3. 136 种 UEG 科幻建筑与 3D 定制内饰方块</h3>
      <p>游戏内独立创造标签页「<strong>UEG 建筑与内饰</strong>」，全部支持切石机低成本量产与铁镐无损回收：涵盖暗钛/微晶白瓷/航天暖铜/黑曜/氧化铜全套楼梯半砖矮墙、4 套动态发光动画纹理（超算机柜/导能管/激光光幕/裂爪磁极核心）、正统 11 元素徽章壁砖，以及 60+ 套独立 3D 模型家具仪器（量子吊灯计算机、六轴机械臂、拉曼光谱仪、休眠舱、穿梭机组件等）。</p>
    </div>
    <div class="mono-card">
      <h3>4. 灾后应急重构（UEG 遗迹重构信标 · 防坏档）</h3>
      <p>若唯一巨构因核电站爆炸等极端事故损毁，可在原遗迹坐标半径 180 格内放置《UEG 遗迹重构信标》，携齐跨维度补足物料右键即可无损重建整座超级巨构（恢复模式严格跳过文物宝箱防刷宝），且游戏内按 <strong>H</strong> 随时打开交互科技树、按 <strong>K</strong> 打开随身终端星图导航。</p>
    </div>
  </div>
</section>

<script>
const DATA = {payload_json};
const STORE_KEY = "ueg_tech_tree_done_v58";
let doneSet = new Set(JSON.parse(localStorage.getItem(STORE_KEY) || "[]"));
let selectedId = "root";
let activeTrack = "all";
let searchQuery = "";
let panX = 36, panY = 24, zoom = 0.82;

const COL_W = 216, ROW_H = 112, PAD_X = 56, PAD_Y = 74;
const nodeById = Object.fromEntries(DATA.nodes.map(n => [n.id, n]));
const childrenMap = Object.fromEntries(DATA.nodes.map(n => [n.id, []]));
DATA.nodes.forEach(n => n.parents.forEach(p => {{ if (childrenMap[p]) childrenMap[p].push(n.id); }}));

function nodePos(n) {{
  return {{ x: PAD_X + n.col * COL_W, y: PAD_Y + n.row * ROW_H }};
}}

function saveDone() {{
  localStorage.setItem(STORE_KEY, JSON.stringify([...doneSet]));
  document.getElementById("stat-pill").textContent = `已点亮 ${{doneSet.size}} / ${{DATA.nodes.length}}`;
}}

function renderTree() {{
  const world = document.getElementById("canvas-world");
  world.querySelectorAll(".era-band, .node").forEach(e => e.remove());

  // Era background columns
  const eraBounds = {{}};
  DATA.nodes.forEach(n => {{
    const p = nodePos(n);
    if (!eraBounds[n.era]) eraBounds[n.era] = {{ min: p.x, max: p.x + 190 }};
    eraBounds[n.era].min = Math.min(eraBounds[n.era].min, p.x);
    eraBounds[n.era].max = Math.max(eraBounds[n.era].max, p.x + 190);
  }});
  const jumpBox = document.getElementById("era-jumps");
  jumpBox.innerHTML = "";
  DATA.eras.forEach(e => {{
    const b = eraBounds[e.era];
    if (!b) return;
    const band = document.createElement("div");
    band.className = "era-band";
    band.style.left = (b.min - 14) + "px";
    band.style.width = (b.max - b.min + 28) + "px";
    band.innerHTML = `<div class="era-header" style="color:${{e.color}}">${{e.code}} · ${{e.name}}<span>${{e.subtitle}}</span></div>`;
    world.appendChild(band);

    const jb = document.createElement("button");
    jb.className = "chip";
    jb.textContent = e.code;
    jb.onclick = () => {{
      const st = document.getElementById("tree-stage");
      panX = st.clientWidth * 0.14 - (b.min - 20) * zoom;
      applyTransform();
    }};
    jumpBox.appendChild(jb);
  }});

  // SVG edges
  const svg = document.getElementById("edges-svg");
  svg.innerHTML = "";
  const trackColor = Object.fromEntries(DATA.tracks.map(t => [t.id, t.color]));
  DATA.nodes.forEach(n => {{
    const p2 = nodePos(n);
    n.parents.forEach(pid => {{
      const pn = nodeById[pid];
      if (!pn) return;
      const p1 = nodePos(pn);
      const x1 = p1.x + 186, y1 = p1.y + 31;
      const x2 = p2.x, y2 = p2.y + 31;
      const mx = (x1 + x2) * 0.5;
      const path = document.createElementNS("http://www.w3.org/2000/svg", "path");
      path.setAttribute("d", `M ${{x1}} ${{y1}} C ${{mx}} ${{y1}}, ${{mx}} ${{y2}}, ${{x2}} ${{y2}}`);
      path.setAttribute("fill", "none");
      const active = doneSet.has(pid) || selectedId === n.id || selectedId === pid;
      path.setAttribute("stroke", doneSet.has(pid) && doneSet.has(n.id) ? "#5CE89A" : (active ? trackColor[n.track] : "#2A4366"));
      path.setAttribute("stroke-width", active ? "2.6" : "1.6");
      path.setAttribute("opacity", active ? "0.95" : "0.55");
      svg.appendChild(path);
    }});
  }});

  // Nodes
  const q = searchQuery.trim().toLowerCase();
  DATA.nodes.forEach(n => {{
    const pos = nodePos(n);
    const el = document.createElement("div");
    const matchTrack = activeTrack === "all" || n.track === activeTrack;
    const matchSearch = !q || n.title.toLowerCase().includes(q) || n.description.toLowerCase().includes(q) || n.id.toLowerCase().includes(q);
    el.className = "node frame-" + n.frame
      + (doneSet.has(n.id) ? " done" : "")
      + (selectedId === n.id ? " selected" : "")
      + ((!matchTrack || !matchSearch) ? " dimmed" : "");
    el.style.left = pos.x + "px";
    el.style.top = pos.y + "px";
    const uri = DATA.webIcons[n.icon] || "";
    const tcol = trackColor[n.track] || "#38D4F8";
    el.innerHTML = `
      <div class="node-icon" style="border-color:${{tcol}}66">
        ${{uri ? `<img src="${{uri}}" alt="" />` : `<span style="color:${{tcol}};font-weight:800;">◈</span>`}}
        <div class="check-dot">✓</div>
      </div>
      <div class="node-meta">
        <div class="node-title">${{n.title}}</div>
        <div class="node-sub"><span class="era-badge">E${{n.era}}</span><span>${{n.track === "industry" ? "工业" : n.track === "energy" ? "能源" : n.track === "element" ? "元素" : "探索"}}</span></div>
      </div>`;
    el.onclick = (ev) => {{ ev.stopPropagation(); selectNode(n.id); }};
    world.appendChild(el);
  }});
  saveDone();
}}

function selectNode(id, centerOn = false) {{
  const n = nodeById[id];
  if (!n) return;
  selectedId = id;
  if (centerOn) {{
    const st = document.getElementById("tree-stage");
    const p = nodePos(n);
    panX = st.clientWidth * 0.45 - (p.x + 93) * zoom;
    panY = st.clientHeight * 0.45 - (p.y + 31) * zoom;
    applyTransform();
  }}
  const eraInfo = DATA.eras[n.era] || DATA.eras[0];
  const trackInfo = DATA.tracks.find(t => t.id === n.track);
  document.getElementById("d-icon").src = DATA.webIcons[n.icon] || "";
  document.getElementById("d-title").textContent = n.title;
  document.getElementById("d-tags").innerHTML = `
    <span class="tag" style="color:${{eraInfo.color}}">${{eraInfo.code}} · ${{eraInfo.name}}</span>
    <span class="tag">${{trackInfo ? trackInfo.name : n.track}}</span>
    <span class="tag">${{n.icon.split(":")[1]}}</span>`;
  document.getElementById("d-desc").textContent = n.description;
  document.getElementById("d-hint").textContent = n.unlockHint;

  const btn = document.getElementById("d-toggle");
  const isDone = doneSet.has(n.id);
  btn.className = "toggle-done" + (isDone ? " is-done" : "");
  btn.textContent = isDone ? "✓ 已完成（点击取消）" : "✓ 标记为已完成 / 已破译";
  btn.onclick = () => {{
    if (doneSet.has(n.id)) doneSet.delete(n.id); else doneSet.add(n.id);
    selectNode(n.id);
    renderTree();
  }};

  const pBox = document.getElementById("d-parents");
  pBox.innerHTML = n.parents.length ? "" : `<span style="font-size:12px;color:var(--muted)">起始节点（无前置）</span>`;
  n.parents.forEach(pid => {{
    const pn = nodeById[pid];
    if (!pn) return;
    const b = document.createElement("button");
    b.className = "node-link";
    b.textContent = `E${{pn.era}} · ${{pn.title}}`;
    b.onclick = () => selectNode(pid, true);
    pBox.appendChild(b);
  }});

  const cBox = document.getElementById("d-children");
  const kids = childrenMap[n.id] || [];
  cBox.innerHTML = kids.length ? "" : `<span style="font-size:12px;color:var(--muted)">终局分支末端</span>`;
  kids.forEach(cid => {{
    const cn = nodeById[cid];
    if (!cn) return;
    const b = document.createElement("button");
    b.className = "node-link";
    b.textContent = `E${{cn.era}} · ${{cn.title}}`;
    b.onclick = () => selectNode(cid, true);
    cBox.appendChild(b);
  }});

  const rBox = document.getElementById("d-recipes");
  rBox.innerHTML = (n.recipes || []).map(r => `<div class="recipe-item"><div class="rk">${{r.kind}}</div><div>条件/输入：${{r.inputs.join(" + ")}}</div><div style="color:var(--emerald)">产物/效果：${{r.output}}</div></div>`).join("");
  renderTree();
}}

function applyTransform() {{
  document.getElementById("canvas-world").style.transform = `translate(${{panX}}px, ${{panY}}px) scale(${{zoom}})`;
}}

function fitView() {{
  const st = document.getElementById("tree-stage");
  zoom = Math.max(0.45, Math.min(1.0, Math.min(st.clientWidth / 2980, st.clientHeight / 980) * 1.15));
  panX = 24; panY = 18;
  applyTransform();
}}

// Pan & Zoom
const stage = document.getElementById("tree-stage");
let dragging = false, sx = 0, sy = 0;
stage.addEventListener("mousedown", e => {{ dragging = true; sx = e.clientX - panX; sy = e.clientY - panY; }});
window.addEventListener("mouseup", () => {{ dragging = false; }});
window.addEventListener("mousemove", e => {{
  if (!dragging) return;
  panX = e.clientX - sx; panY = e.clientY - sy;
  applyTransform();
}});
stage.addEventListener("wheel", e => {{
  e.preventDefault();
  const rect = stage.getBoundingClientRect();
  const mx = e.clientX - rect.left, my = e.clientY - rect.top;
  const oldZoom = zoom;
  zoom = Math.max(0.35, Math.min(1.75, zoom * (e.deltaY < 0 ? 1.12 : 0.89)));
  panX = mx - (mx - panX) * (zoom / oldZoom);
  panY = my - (my - panY) * (zoom / oldZoom);
  applyTransform();
}}, {{ passive: false }});

// Tabs & filters
document.querySelectorAll(".vtab").forEach(btn => {{
  btn.onclick = () => {{
    document.querySelectorAll(".vtab").forEach(b => b.classList.remove("active"));
    btn.classList.add("active");
    const v = btn.dataset.view;
    document.getElementById("view-tree").style.display = v === "tree" ? "flex" : "none";
    document.getElementById("tree-subbar").style.display = v === "tree" ? "flex" : "none";
    document.getElementById("view-elements").classList.toggle("active", v === "elements");
    document.getElementById("view-monuments").classList.toggle("active", v === "monuments");
  }};
}});
document.querySelectorAll("[data-track]").forEach(btn => {{
  btn.onclick = () => {{
    document.querySelectorAll("[data-track]").forEach(b => b.classList.remove("active"));
    btn.classList.add("active");
    activeTrack = btn.dataset.track;
    renderTree();
  }};
}});
document.getElementById("search").addEventListener("input", e => {{ searchQuery = e.target.value; renderTree(); }});
document.getElementById("btn-fit").onclick = fitView;
document.getElementById("btn-reset").onclick = () => {{ doneSet.clear(); saveDone(); selectNode(selectedId); }};

// Render 11 elements & 55 reaction matrix
function renderElementsPage() {{
  const grid = document.getElementById("el-grid");
  DATA.elements.forEach(el => {{
    const uri = DATA.webIcons["annihilation:ueg_emblem_" + el.id] || "";
    const d = document.createElement("div");
    d.className = "el-card";
    d.innerHTML = `<img src="${{uri}}" alt="" /><div><div style="font-weight:800;color:${{el.color}}">${{el.zh}} (${{el.en}}) · E${{el.era}}</div><div style="font-size:11px;color:var(--muted)">${{el.route}} · 分研院：${{el.dim}}</div></div>`;
    grid.appendChild(d);
  }});
  const rxMap = {{}};
  DATA.reactions.forEach(r => {{
    rxMap[r.a + "|" + r.b] = r;
    rxMap[r.b + "|" + r.a] = r;
  }});
  const tbl = document.getElementById("rx-table");
  let html = "<tr><th>元素</th>" + DATA.elements.map(e => `<th style="color:${{e.color}}">${{e.zh}}</th>`).join("") + "</tr>";
  DATA.elements.forEach(rEl => {{
    html += `<tr><th style="color:${{rEl.color}}">${{rEl.zh}}</th>`;
    DATA.elements.forEach(cEl => {{
      if (rEl.id === cEl.id) {{
        html += `<td style="color:#445B7A">—</td>`;
      }} else {{
        const rx = rxMap[rEl.id + "|" + cEl.id];
        html += `<td class="rx-cell" data-a="${{rEl.zh}}" data-b="${{cEl.zh}}" data-name="${{rx ? rx.name : ''}}" data-desc="${{rx ? rx.desc : ''}}">${{rx ? rx.name : ''}}</td>`;
      }}
    }});
    html += "</tr>";
  }});
  tbl.innerHTML = html;
  tbl.querySelectorAll(".rx-cell").forEach(td => {{
    td.onclick = () => {{
      document.getElementById("rx-detail").innerHTML = `<strong style="color:var(--gold);font-size:15px;">【${{td.dataset.name}}】</strong>（${{td.dataset.a}} + ${{td.dataset.b}}）：${{td.dataset.desc}}`;
    }};
  }});
}}

renderElementsPage();
fitView();
selectNode("root");
</script>
</body>
</html>
"""
    OUT_HTML.write_text(html, encoding="utf-8")


def main() -> None:
    data = build_tech_tree_data()
    # Save slim JSON for in-game Java UegTechTreeScreen (exclude base64 webIcons!)
    game_json = {k: v for k, v in data.items() if k != "webIcons"}
    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps(game_json, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    write_web_app(data)
    print(f"[OK] Generated {OUT_JSON.relative_to(ROOT)} ({len(data['nodes'])} nodes, {len(data['reactions'])} reactions)")
    print(f"[OK] Generated {OUT_HTML.relative_to(ROOT)} ({OUT_HTML.stat().st_size / 1024:.1f} KB, {len(data['webIcons'])} embedded pixel icons)")


if __name__ == "__main__":
    main()
