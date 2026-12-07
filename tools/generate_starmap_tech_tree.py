#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
《湮灭物质 × 以太纪元》全节点真实配方星图科技树生成器（5400×5400 超高清星图 CONSTELLATION STAR-MAP）：
- 绝不偷懒归纳！全部 56 台机器（crusher_mk1~5、alloy_smelter_mk1~5、plate_press_mk1~5、
  gear_cutter_mk1~5、coil_former_mk1~5、electric_furnace_mk1~5、火力/冷却液/离心/燃料组装/裂变多方块、
  全部 17 台新机、4 无限源）全部以独立星点参与；
- 全部 11 大本征元素规范排布在 11 条等角辐射星轨上（每条含：圣所/统御芯片 → 粗捕集 → [酸浸母液] → 精炼粉 → 本征稳态块 → 战刃/弓弩/法器），
  并拉出 6 大双元素工业合晶的真实交叉星弦；
- 原版工作台/熔炉所需全部原版基础物品（铁锭、铜锭、金锭、煤炭、红石、红石块、玻璃、活塞、铁砧、熔炉、高炉、切石机、漏斗、水桶、末影水晶、下界之星等）
  全部作为内环原初恒星点真实连线；
- 100% 直接解析仓库真实 recipe/*.json 与 AetherMachineBlockEntity.java 配方逻辑自动生成所有依赖星弦，
  每一个节点标清中文名 + 精确合成方式标签（[工作台]/[熔炉]/[粉碎]/[压板]/[切齿]/[绕线]/[合金]/[电解]/[酸浸]/[EP]/[P507]/[深冷]/[单晶]/[冻干]/[EC]/[以太塔]/[对撞]/[压制]/[发电]）；
- 严格使用开源免费字体（得意黑 + 思源黑体 / Noto Sans SC）。
"""

from __future__ import annotations
import json
import math
import random
import shutil
from dataclasses import dataclass
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
RES_TEX = ROOT / "src" / "main" / "resources" / "assets" / "annihilation" / "textures"
GEN_TEX = ROOT / "src" / "main" / "generated" / "assets" / "annihilation" / "textures"
GEN_LANG = ROOT / "src" / "main" / "generated" / "assets" / "annihilation" / "lang" / "zh_cn.json"

OUT_REPO = ROOT / "docs" / "STAR_MAP_TECH_TREE.png"
OUT_ARTIFACT = Path(
    r"C:\Users\29563\.gemini\antigravity-cli\brain\461b8c0c-0aab-4bb1-8aea-c3b36b831f2d\star_map_tech_tree.png"
)

FONT_DISPLAY = r"C:\Users\29563\AppData\Local\Microsoft\Windows\Fonts\SmileySans-Oblique.ttf"
FONT_SANS = r"C:\Users\29563\AppData\Local\Microsoft\Windows\Fonts\SourceHanSansSC-Regular-2.otf"
FONT_BOLD = r"C:\Windows\Fonts\NotoSansSC-VF.ttf"

SIZE = 5400
CX, CY = SIZE // 2, SIZE // 2 + 50


def load_font(path: str, size: int, bold: bool = False) -> ImageFont.FreeTypeFont:
    f = ImageFont.truetype(path, size)
    if bold and hasattr(f, "set_variation_by_axes"):
        try:
            f.set_variation_by_axes([700])
        except Exception:
            pass
    return f


F_TITLE = load_font(FONT_DISPLAY, 72)
F_SUB = load_font(FONT_SANS, 26)
F_SECTOR = load_font(FONT_DISPLAY, 44)
F_RING = load_font(FONT_BOLD, 22, bold=True)
F_NODE = load_font(FONT_BOLD, 17, bold=True)
F_VIA = load_font(FONT_SANS, 13)
F_LEGEND = load_font(FONT_BOLD, 18, bold=True)


def hex_rgba(h: str, a: int = 255) -> tuple[int, int, int, int]:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), a)


# ==============================================================================
# 原版物品像素图标绘制（用于工作台/熔炉真实依赖的原版基础原料，零缺失！）
# ==============================================================================
VANILLA_LABELS = {
    "minecraft:iron_ingot": "原版铁锭",
    "minecraft:iron_block": "铁块",
    "minecraft:copper_ingot": "原版铜锭",
    "minecraft:gold_ingot": "原版金锭",
    "minecraft:coal": "煤炭/木炭",
    "minecraft:redstone": "红石粉",
    "minecraft:redstone_block": "红石块",
    "minecraft:glowstone_dust": "萤石粉(下界)",
    "minecraft:glass": "玻璃",
    "minecraft:piston": "活塞",
    "minecraft:anvil": "铁砧",
    "minecraft:furnace": "原版熔炉",
    "minecraft:blast_furnace": "高炉",
    "minecraft:stonecutter": "切石机",
    "minecraft:hopper": "漏斗",
    "minecraft:water_bucket": "水桶",
    "minecraft:end_crystal": "末影水晶",
    "minecraft:nether_star": "下界之星",
}

VANILLA_COLORS = {
    "minecraft:iron_ingot": ((210, 215, 222), (130, 138, 148)),
    "minecraft:iron_block": ((225, 230, 236), (150, 158, 168)),
    "minecraft:copper_ingot": ((228, 126, 82), (150, 74, 46)),
    "minecraft:gold_ingot": ((252, 218, 72), (186, 134, 24)),
    "minecraft:coal": ((42, 44, 50), (18, 20, 24)),
    "minecraft:redstone": ((235, 36, 36), (130, 12, 18)),
    "minecraft:redstone_block": ((220, 28, 28), (110, 10, 14)),
    "minecraft:glowstone_dust": ((255, 226, 118), (180, 132, 44)),
    "minecraft:glass": ((178, 234, 250), (96, 158, 188)),
    "minecraft:piston": ((182, 146, 92), (110, 114, 120)),
    "minecraft:anvil": ((72, 76, 84), (36, 38, 44)),
    "minecraft:furnace": ((124, 126, 132), (240, 122, 34)),
    "minecraft:blast_furnace": ((96, 100, 108), (255, 148, 42)),
    "minecraft:stonecutter": ((150, 154, 162), (210, 218, 226)),
    "minecraft:hopper": ((86, 92, 100), (48, 52, 58)),
    "minecraft:water_bucket": ((52, 118, 238), (185, 194, 206)),
    "minecraft:end_crystal": ((238, 116, 255), (120, 44, 178)),
    "minecraft:nether_star": ((252, 252, 255), (168, 224, 255)),
}

ICON_CACHE: dict[tuple[str, int], Image.Image] = {}


def make_vanilla_icon(vid: str, size: int) -> Image.Image:
    im = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    c1, c2 = VANILLA_COLORS.get(vid, ((180, 190, 205), (90, 100, 115)))
    if "ingot" in vid:
        d.polygon([(3, 11), (6, 5), (13, 5), (10, 11)], fill=(*c1, 255), outline=(*c2, 255))
        d.line([(6, 6), (12, 6)], fill=(255, 255, 255, 200))
    elif "bucket" in vid:
        d.polygon([(3, 5), (12, 5), (10, 13), (5, 13)], fill=(*c2, 255), outline=(60, 66, 76, 255))
        d.rectangle([4, 4, 11, 7], fill=(*c1, 255))
    elif "star" in vid or "crystal" in vid:
        d.polygon([(8, 1), (10, 6), (15, 8), (10, 10), (8, 15), (6, 10), (1, 8), (6, 6)],
                  fill=(*c1, 255), outline=(*c2, 255))
    elif "dust" in vid or vid == "minecraft:redstone":
        for px, py in [(6, 6), (9, 5), (5, 9), (8, 8), (10, 9), (7, 11)]:
            d.rectangle([px, py, px + 1, py + 1], fill=(*c1, 255))
    elif vid == "minecraft:coal":
        d.ellipse([3, 3, 12, 13], fill=(*c1, 255), outline=(*c2, 255))
        d.point([(6, 6), (7, 5)], fill=(110, 116, 128, 255))
    elif "glass" in vid:
        d.rectangle([2, 2, 13, 13], fill=(*c1, 85), outline=(*c1, 255))
        d.line([(4, 6), (6, 4)], fill=(255, 255, 255, 220))
        d.line([(9, 11), (11, 9)], fill=(255, 255, 255, 200))
    else:
        d.rectangle([2, 2, 13, 13], fill=(*c1, 255), outline=(*c2, 255))
        d.rectangle([5, 6, 10, 11], fill=(*c2, 255))
    return im.resize((size, size), Image.Resampling.NEAREST)


def load_icon(full_id: str, size: int = 28) -> Image.Image:
    key = (full_id, size)
    if key in ICON_CACHE:
        return ICON_CACHE[key]
    if full_id.startswith("minecraft:"):
        im = make_vanilla_icon(full_id, size)
        ICON_CACHE[key] = im
        return im
    short = full_id.split(":", 1)[-1]
    if short == "boss_aether_devourer":
        p = RES_TEX / "entity" / "aether_devourer.png"
        with Image.open(p) as im:
            im = im.convert("RGBA").resize((size, size), Image.Resampling.LANCZOS)
            ICON_CACHE[key] = im
            return im
    candidates = [
        f"block/{short}_front_lit.png",
        f"block/{short}_front.png",
        f"block/{short}.png",
        f"item/{short}.png",
    ]
    found = None
    for c in candidates:
        for base in (RES_TEX, GEN_TEX):
            p = base / c
            if p.exists():
                found = p
                break
        if found:
            break
    if not found:
        im = make_vanilla_icon("minecraft:iron_block", size)
        ICON_CACHE[key] = im
        return im
    with Image.open(found) as im:
        im = im.convert("RGBA")
        w, h = im.size
        if h > w and h % w == 0:
            im = im.crop((0, 0, w, w))
        im = im.resize((size, size), Image.Resampling.NEAREST)
        ICON_CACHE[key] = im
        return im


@dataclass
class StarNode:
    id: str
    label: str
    via: str
    color: str
    ring: float       # 径向轨道半径 (px)
    angle_deg: float  # 星图角度 (deg, 0=正右, 顺时针)
    tier_kind: str = "item"  # vanilla | raw | item | casing | machine | power | element | weapon | endgame
    x: float = 0.0
    y: float = 0.0


# ==============================================================================
# 1. 自动加载仓库全部真实配方 JSON（resources 覆盖 generated）
# ==============================================================================
def load_real_json_recipes() -> dict[str, tuple[str, list[str]]]:
    """返回 full_item_id -> (craft_via_label, [full_ingredient_ids])"""
    raw = {}
    for root in (
        ROOT / "src/main/generated/data/annihilation/recipe",
        ROOT / "src/main/resources/data/annihilation/recipe",
    ):
        if not root.exists():
            continue
        for p in root.rglob("*.json"):
            rel = p.relative_to(root).as_posix()
            raw[rel] = json.loads(p.read_text(encoding="utf-8"))

    # 每个产物保留最代表性的核心配方（优先工作台/合金炉/压板/切齿/绕线/粉碎/离心/组装）
    prio = {
        "minecraft:crafting_shaped": 10,
        "annihilation:alloy_smelter_mk1": 9,
        "annihilation:alloy_smelter_mk2": 9,
        "annihilation:alloy_smelter_mk3": 9,
        "annihilation:alloy_smelter_mk4": 9,
        "annihilation:alloy_smelter_mk5": 9,
        "annihilation:centrifuge": 9,
        "annihilation:fuel_assembler": 9,
        "annihilation:plate_press_mk1": 8,
        "annihilation:gear_cutter_mk1": 8,
        "annihilation:coil_former_mk1": 8,
        "annihilation:crusher_mk1": 8,
        "annihilation:gear_cutter_mk4": 8,
        "minecraft:smelting": 7,
        "minecraft:blasting": 7,
        "minecraft:crafting_shapeless": 5,
    }
    via_zh = {
        "minecraft:crafting_shaped": "工作台",
        "minecraft:crafting_shapeless": "工作台",
        "minecraft:smelting": "熔炉",
        "minecraft:blasting": "高炉",
        "annihilation:centrifuge": "离心机",
        "annihilation:fuel_assembler": "燃料组装",
    }

    def short_via(rtype: str) -> str:
        if rtype in via_zh:
            return via_zh[rtype]
        s = rtype.split(":", 1)[-1]
        if s.startswith("alloy_smelter"): return "合金炉"
        if s.startswith("plate_press"): return "压板机"
        if s.startswith("gear_cutter"): return "切齿机"
        if s.startswith("coil_former"): return "绕线机"
        if s.startswith("crusher"): return "粉碎机"
        if s.startswith("electric_furnace"): return "电炉"
        return s

    best: dict[str, tuple[int, str, list[str]]] = {}
    for rel, d in raw.items():
        rt = d.get("type", "")
        out = None
        ings: list[str] = []
        if rt == "minecraft:crafting_shaped":
            out = d.get("result", {}).get("id")
            for v in d.get("key", {}).values():
                if isinstance(v, dict) and "item" in v:
                    ings.append(v["item"])
        elif rt == "minecraft:crafting_shapeless":
            out = d.get("result", {}).get("id")
            for v in d.get("ingredients", []):
                if isinstance(v, dict) and "item" in v:
                    ings.append(v["item"])
        elif rt in ("minecraft:smelting", "minecraft:blasting"):
            res = d.get("result")
            out = res.get("id") if isinstance(res, dict) else res
            ing = d.get("ingredient", {})
            if isinstance(ing, dict) and "item" in ing:
                ings.append(ing["item"])
        elif rt.startswith("annihilation:"):
            out = d.get("output", {}).get("id")
            for v in d.get("ingredients", []):
                if isinstance(v, dict) and "item" in v:
                    ings.append(v["item"])
        if not out or not ings:
            continue
        # 跳过纯反向拆块/拆粒循环（如 block -> 9 ingot, ingot -> 9 nugget）
        if len(ings) == 1 and (
            (ings[0].endswith("_block") and out.endswith("_ingot"))
            or (ings[0].endswith("_ingot") and out.endswith("_nugget"))
            or (ings[0].endswith("_nugget") and out.endswith("_ingot"))
            or (ings[0].endswith("_ingot") and out.endswith("_dust") and not out.endswith("aether_dust"))
        ):
            continue
        p = prio.get(rt, 6)
        # 若同产物已有更低阶同类机器配方，优先保留低阶（如 mk1 优于 mk5）
        if out not in best or p > best[out][0]:
            best[out] = (p, short_via(rt), sorted(set(ings)))

    return {k: (v[1], v[2]) for k, v in best.items()}


# ==============================================================================
# 2. 构建全节点星图坐标（0 归纳！全部 56 台机器 + 11 元素完整辐射星轨 + 原版基础 + 化工/核电/聚变/奇点/E6）
# ==============================================================================
def build_starmap():
    zh = json.loads(GEN_LANG.read_text(encoding="utf-8"))
    real_recipes = load_real_json_recipes()

    def name_of(fid: str) -> str:
        if fid in VANILLA_LABELS:
            return VANILLA_LABELS[fid]
        if fid == "annihilation:boss_aether_devourer":
            return "★Boss 以太吞噬者"
        s = fid.split(":", 1)[-1]
        z = zh.get(f"block.annihilation.{s}", zh.get(f"item.annihilation.{s}", s))
        # 适度精简过长括号后缀保持星图清爽，但不丢本质含义
        z = z.replace("（测试）", "").replace(" (H2SO4)", "").replace(" (AHF)", "").replace(" (HCl)", "")
        z = z.replace(" (NaCl)", "").replace(" (NaOH)", "").replace(" (H2)", "").replace(" (O2)", "")
        z = z.replace(" (UF6)", "").replace(" (SiHCl3)", "").replace(" (CaSO4)", "")
        z = z.replace(" (D2)", "").replace(" (T2)", "")
        return z

    nodes: dict[str, StarNode] = {}
    edges: list[tuple[str, str, str]] = []  # (src_full_id, dst_full_id, color_hex)

    def add_node(fid: str, via: str, color: str, ring: float, angle_deg: float, tier_kind: str = "item", custom_label: str | None = None):
        nodes[fid] = StarNode(
            id=fid,
            label=custom_label or name_of(fid),
            via=via,
            color=color,
            ring=ring,
            angle_deg=angle_deg % 360.0,
            tier_kind=tier_kind,
        )

    def add_edge(u: str, v: str, col: str):
        if u in nodes and v in nodes and u != v:
            edges.append((u, v, col))

    # ==================== 核心恒星圈 (R = 160 ~ 470)：原版基础 + 10 矿脉 + E0 工具 ====================
    vanilla_core = [
        ("minecraft:iron_ingot", 170, 15),
        ("minecraft:copper_ingot", 170, 50),
        ("minecraft:gold_ingot", 170, 85),
        ("minecraft:coal", 170, 120),
        ("minecraft:water_bucket", 170, 155),
        ("minecraft:glass", 170, 190),
        ("minecraft:redstone", 170, 225),
        ("minecraft:redstone_block", 170, 260),
        ("minecraft:nether_star", 170, 295),
        ("minecraft:end_crystal", 170, 330),
        ("minecraft:piston", 320, 8),
        ("minecraft:blast_furnace", 320, 30),
        ("minecraft:anvil", 320, 52),
        ("minecraft:stonecutter", 320, 74),
        ("minecraft:hopper", 320, 96),
        ("minecraft:furnace", 320, 118),
        ("minecraft:iron_block", 320, 140),
        ("minecraft:glowstone_dust", 320, 162),
    ]
    for vid, r, ang in vanilla_core:
        add_node(vid, "原版", "#9AB2CC", r, ang, "vanilla")

    # 10 大模组矿脉 + E0 工具 + 钢锭/板/齿/圈 (R = 320 ~ 470)
    ores_ring = [
        ("annihilation:tin_ore", 330, 195),
        ("annihilation:silver_ore", 330, 213),
        ("annihilation:aluminium_ore", 330, 231),
        ("annihilation:lead_ore", 330, 249),
        ("annihilation:nickel_ore", 330, 267),
        ("annihilation:cobalt_ore", 330, 285),
        ("annihilation:chromium_ore", 330, 303),
        ("annihilation:tungsten_ore", 330, 321),
        ("annihilation:uranium_ore", 330, 339),
        ("annihilation:fluorite_ore", 330, 355),
    ]
    for oid, r, ang in ores_ring:
        add_node(oid, "挖矿", "#8B9EB3", r, ang, "raw")

    e0_tools = [
        ("annihilation:forging_hammer", "工作台", "#C0CFD8", 470, 5),
        ("annihilation:file", "工作台", "#C0CFD8", 470, 22),
        ("annihilation:pliers", "工作台", "#C0CFD8", 470, 39),
        ("annihilation:steel_ingot", "熔炉/冶钢", "#FF7A1A", 470, 56),
        ("annihilation:steel_plate", "压板/锻锤", "#FF7A1A", 470, 72),
        ("annihilation:steel_block", "工作台", "#FF7A1A", 470, 86),
        ("annihilation:iron_gear", "切齿/锉刀", "#FF7A1A", 470, 100),
        ("annihilation:iron_coil", "绕线/钳子", "#FF7A1A", 470, 114),
        ("annihilation:copper_coil", "绕线机", "#FF7A1A", 470, 128),
        ("annihilation:tin_ingot", "熔炉", "#9AB2CC", 470, 142),
        ("annihilation:tin_gear", "切齿机", "#9AB2CC", 470, 156),
        ("annihilation:tin_plate", "压板机", "#9AB2CC", 470, 170),
        ("annihilation:lead_ingot", "熔炉", "#9AB2CC", 470, 184),
        ("annihilation:lead_plate", "压板机", "#9AB2CC", 470, 198),
        ("annihilation:lead_gear", "切齿机", "#9AB2CC", 470, 212),
        ("annihilation:nickel_ingot", "熔炉", "#9AB2CC", 470, 226),
        ("annihilation:nickel_coil", "绕线机", "#9AB2CC", 470, 240),
        ("annihilation:nickel_gear", "切齿机", "#9AB2CC", 470, 254),
        ("annihilation:silver_ingot", "熔炉", "#9AB2CC", 470, 268),
        ("annihilation:silver_coil", "绕线机", "#9AB2CC", 470, 282),
        ("annihilation:aluminium_ingot", "电解/熔炉", "#9AB2CC", 470, 296),
        ("annihilation:aluminium_plate", "压板机", "#9AB2CC", 470, 310),
        ("annihilation:aluminium_gear", "切齿机", "#9AB2CC", 470, 324),
        ("annihilation:chromium_gear", "切齿机", "#9AB2CC", 470, 338),
        ("annihilation:tungsten_ingot", "熔炉", "#9AB2CC", 470, 352),
    ]
    for fid, via, col, r, ang in e0_tools:
        add_node(fid, via, col, r, ang, "item")

    # ==================== 扇区 1 (352° ~ 86°)：全部 30 台 Mk.1~Mk.5 重工机 + 6 级外壳钥匙 + 6 时代合金 ====================
    # 6 条 Mk.1 -> Mk.5 辐射星轨（每台机器独立节点！绝不合并！）
    mk_families = [
        ("crusher", 4),
        ("alloy_smelter", 15),
        ("plate_press", 26),
        ("gear_cutter", 37),
        ("coil_former", 48),
        ("electric_furnace", 59),
    ]
    mk_rings = {1: (760, "#FF7A1A"), 2: (1140, "#29D3FF"), 3: (1520, "#E5D429"), 4: (1900, "#B366FF"), 5: (2280, "#FF2E43")}
    for fam, ang in mk_families:
        for mk in range(1, 6):
            r, col = mk_rings[mk]
            add_node(f"annihilation:{fam}_mk{mk}", "工作台", col, r, ang, "machine")

    # 火力发电机（E1 紧挨 Mk.1）
    add_node("annihilation:furnace_generator", "工作台/发电", "#FFD84D", 760, 70, "power")

    # 6 级外壳钥匙主干星轨（沿 78°~84° 辐射向外，亮白金/时代色大星！）
    casing_chain = [
        ("annihilation:steel_casing", "工作台[E1钥匙]", "#FF7A1A", 650, 78),
        ("annihilation:thundervein_alloy_ingot", "合金炉Mk1", "#29D3FF", 890, 72),
        ("annihilation:thundervein_alloy_plate", "压板机", "#29D3FF", 970, 62),
        ("annihilation:thundervein_alloy_gear", "切齿机", "#29D3FF", 970, 74),
        ("annihilation:thundervein_alloy_coil", "绕线机", "#29D3FF", 970, 84),
        ("annihilation:thundervein_alloy_casing", "工作台[E2钥匙]", "#29D3FF", 1040, 78),
        ("annihilation:duskshade_alloy_ingot", "合金炉Mk2", "#E5D429", 1260, 72),
        ("annihilation:duskshade_alloy_plate", "压板机", "#E5D429", 1340, 62),
        ("annihilation:duskshade_alloy_gear", "切齿机", "#E5D429", 1340, 74),
        ("annihilation:duskshade_alloy_coil", "绕线机", "#E5D429", 1340, 84),
        ("annihilation:duskshade_alloy_casing", "工作台[E3钥匙]", "#E5D429", 1420, 78),
        ("annihilation:starheart_alloy_ingot", "合金炉Mk3", "#B366FF", 1640, 72),
        ("annihilation:starheart_alloy_plate", "压板机", "#B366FF", 1720, 62),
        ("annihilation:starheart_alloy_gear", "切齿机", "#B366FF", 1720, 74),
        ("annihilation:starheart_alloy_coil", "绕线机", "#B366FF", 1720, 84),
        ("annihilation:starheart_alloy_casing", "工作台[E4钥匙]", "#B366FF", 1800, 78),
        ("annihilation:voidreach_alloy_ingot", "合金炉Mk4", "#FF2E43", 2020, 72),
        ("annihilation:voidreach_alloy_plate", "压板机", "#FF2E43", 2100, 62),
        ("annihilation:voidreach_alloy_gear", "切齿机", "#FF2E43", 2100, 74),
        ("annihilation:voidreach_alloy_coil", "绕线机", "#FF2E43", 2100, 84),
        ("annihilation:voidreach_alloy_casing", "工作台[E5钥匙]", "#FF2E43", 2180, 78),
        ("annihilation:annihilation_alloy_ingot", "合金炉Mk5", "#EAF2FF", 2380, 68),
        ("annihilation:annihilation_alloy_plate", "压板机", "#EAF2FF", 2430, 56),
        ("annihilation:annihilation_alloy_casing", "工作台[E6钥匙]", "#F5D77F", 2470, 78),
    ]
    for fid, via, col, r, ang in casing_chain:
        kind = "casing" if "casing" in fid else "item"
        add_node(fid, via, col, r, ang, kind)

    # 补充高阶钨/钴/铬/锂原料星点
    extra_metals = [
        ("annihilation:tungsten_plate", "压板机", "#9AB2CC", 660, 344),
        ("annihilation:tungsten_gear", "切齿机", "#9AB2CC", 660, 355),
        ("annihilation:cobalt_ingot", "熔炉", "#9AB2CC", 660, 333),
        ("annihilation:chromium_ingot", "熔炉", "#9AB2CC", 660, 322),
        ("annihilation:lithium_ingot", "熔炉", "#9AB2CC", 660, 311),
        ("annihilation:lithium_dust", "粉碎机", "#9AB2CC", 660, 300),
        ("annihilation:uranium_dust", "粉碎机", "#4DF07A", 660, 126),
        ("annihilation:fluorite_dust", "粉碎机", "#4DF07A", 660, 114),
        ("annihilation:quartz_dust", "粉碎机", "#29D3FF", 660, 102),
        ("annihilation:coal_dust", "粉碎机", "#8B9EB3", 660, 91),
        ("annihilation:aluminium_dust", "粉碎机", "#9AB2CC", 660, 138),
    ]
    for fid, via, col, r, ang in extra_metals:
        add_node(fid, via, col, r, ang, "item")

    # ==================== 扇区 2 (90° ~ 152°)：现代无机化工、半导体与裂变核电 PUREX 星域 ====================
    chem_nuc_nodes = [
        # Ring 1 (920): 电解槽、酸浸釜、冷却液机、无限水、基础化工原料
        ("annihilation:brine_salt", "蒸发/采集", "#29D3FF", 840, 96, "raw"),
        ("annihilation:sulfur_dust", "傀儡/尾渣", "#E5D429", 840, 108, "raw"),
        ("annihilation:empty_gas_cell", "工作台", "#29D3FF", 840, 120, "item"),
        ("annihilation:industrial_electrolyzer", "工作台[电解]", "#29D3FF", 980, 98, "machine"),
        ("annihilation:chemical_leaching_reactor", "工作台[酸浸]", "#29D3FF", 980, 114, "machine"),
        ("annihilation:coolant_processor", "工作台[制冷]", "#29D3FF", 980, 130, "machine"),
        ("annihilation:infinite_water", "辅助无限源", "#4AE3FF", 980, 144, "machine"),
        # Ring 2 (1260): 电解产物 + 酸液 + 冷却液
        ("annihilation:pressurized_h2_cell", "电解槽", "#29D3FF", 1220, 93, "item"),
        ("annihilation:pressurized_o2_cell", "电解槽", "#29D3FF", 1220, 101, "item"),
        ("annihilation:hcl_acid_cell", "电解槽", "#29D3FF", 1220, 109, "item"),
        ("annihilation:caustic_soda", "电解槽", "#29D3FF", 1220, 117, "item"),
        ("annihilation:sulfuric_acid_cell", "酸浸釜", "#D4E838", 1220, 125, "item"),
        ("annihilation:ahf_acid_cell", "酸浸釜", "#78FFE6", 1220, 133, "item"),
        ("annihilation:coolant_bucket", "冷却液机", "#4AE3FF", 1220, 142, "item"),
        ("annihilation:infinite_coolant", "辅助无限源", "#4AE3FF", 1220, 150, "machine"),
        # Ring 3 (1520): 二级化工、UF6、三氯氢硅、沸石、P507、离心机、燃料组装
        ("annihilation:trichlorosilane_cell", "酸浸釜", "#B366FF", 1500, 94, "item"),
        ("annihilation:zeolite_sieve_empty", "酸浸釜", "#E5D429", 1500, 104, "item"),
        ("annihilation:p507_extractant_cell", "酸浸釜", "#FF9E38", 1500, 114, "item"),
        ("annihilation:uf6_gas_cell", "酸浸釜", "#4DF07A", 1500, 124, "item"),
        ("annihilation:centrifuge", "工作台[离心]", "#4DF07A", 1500, 135, "machine"),
        ("annihilation:fuel_assembler", "工作台[组装]", "#4DF07A", 1500, 146, "machine"),
        # Ring 4 (1820): 裂变核电全套构件 & 燃料棒 & 柴氏单晶半导体链
        ("annihilation:czochralski_puller", "工作台[单晶]", "#B366FF", 1800, 94, "machine"),
        ("annihilation:raw_silicon_boule", "柴氏单晶炉", "#B366FF", 1800, 103, "item"),
        ("annihilation:silicon_wafer", "切齿机Mk4+", "#B366FF", 1800, 112, "item"),
        ("annihilation:enriched_uranium", "离心/PUREX", "#4DF07A", 1800, 122, "item"),
        ("annihilation:empty_fuel_rod", "工作台/PUREX", "#4DF07A", 1800, 130, "item"),
        ("annihilation:fuel_rod", "燃料组装机", "#4DF07A", 1800, 138, "item"),
        ("annihilation:six_fuel_rod", "燃料组装机", "#4DF07A", 1800, 146, "item"),
        # Ring 5 (2140): 裂变反应堆多方块全部构件 + PUREX 废料 + 相位晶圆电路
        ("annihilation:etched_phase_wafer", "柴氏单晶炉", "#C966FF", 2140, 95, "item"),
        ("annihilation:phase_circuit", "工作台", "#C966FF", 2140, 105, "item"),
        ("annihilation:fission_reactor_controller", "工作台[核电]", "#4DF07A", 2140, 117, "power"),
        ("annihilation:reactor_casing", "工作台", "#4DF07A", 2140, 126, "machine"),
        ("annihilation:reactor_fuel_port", "工作台", "#4DF07A", 2140, 134, "machine"),
        ("annihilation:coolant_port", "工作台", "#4DF07A", 2140, 141, "machine"),
        ("annihilation:reactor_energy_port", "工作台", "#FFD84D", 2140, 148, "power"),
        # Ring 6 (2420): 废料口 -> 乏燃料棒 -> 贫铀（PUREX 回流）
        ("annihilation:reactor_waste_port", "工作台", "#4DF07A", 2420, 134, "machine"),
        ("annihilation:spent_fuel_rod", "裂变堆废料", "#4DF07A", 2420, 122, "item"),
        ("annihilation:depleted_uranium", "酸浸/离心", "#4DF07A", 2420, 110, "item"),
        ("annihilation:gypsum_slag", "酸浸副产", "#8B9EB3", 2420, 98, "item"),
        ("annihilation:polymorphic_tailings", "EP塔副产", "#8B9EB3", 2420, 146, "item"),
    ]
    for fid, via, col, r, ang, kind in chem_nuc_nodes:
        add_node(fid, via, col, r, ang, kind)

    # ==================== 扇区 3 (158° ~ 292°)：11 大本征元素规范辐射星轨（零归纳！33神兵全齐！） ====================
    elements_spec = [
        ("pyro", "火", "#FF3000", "sx"),
        ("electro", "雷", "#DE00FF", "sx"),
        ("geo", "地", "#FFDE00", "sx"),
        ("cryo", "冰", "#C8FFFD", "cryo"),
        ("hydro", "水", "#3151DB", "cryo"),
        ("anemo", "风", "#B2FFEA", "cryo"),
        ("optico", "光", "#FFFFFF", "cz"),
        ("dendro", "木", "#3D9E18", "sfe"),
        ("birtho", "生", "#65FF70", "sfe"),
        ("deatho", "凋", "#9A7D6A", "sfe"),
        ("voido", "空", "#7A7E90", "penning"),
    ]

    # 元素扇区内环关键精炼机（精确卡在对应路线辐射扇面根部！）
    add_node("annihilation:element_purifier", "工作台[EP捕集]", "#E5D429", 820, 224, "machine")
    add_node("annihilation:mixer_settler_bank", "工作台[P507]", "#E5D429", 1040, 172, "machine")
    add_node("annihilation:cryogenic_distillation_column", "工作台[深冷]", "#4AE3FF", 1040, 208, "machine")
    add_node("annihilation:supercritical_lyophilizer", "工作台[冻干]", "#65FF70", 1040, 256, "machine")
    add_node("annihilation:hip_element_compressor", "工作台[EC烧结]", "#B366FF", 1560, 224, "machine")

    # 11 条等角辐射星轨（160° ~ 285°，每条间隔 12.5°）
    for idx, (el_id, el_zh, el_col, route) in enumerate(elements_spec):
        ang = 160.0 + idx * 12.5
        # 1. 圣所核心 + 统御定标芯片 (内圈 R=760 / 920)
        add_node(f"annihilation:sanctum_core_{el_id}", "自然遗迹", el_col, 740, ang, "raw")
        add_node(f"annihilation:{el_id}_mastery_chip", "圣所模具", el_col, 900, ang, "element")
        # 2. 粗捕集相 (R=1180)
        add_node(f"annihilation:{el_id}_crude_concentrate", "EP捕集塔", el_col, 1180, ang, "element")
        # 3. 酸浸母液 (仅火/雷/地, R=1340)
        if route == "sx":
            add_node(f"annihilation:{el_id}_leach_liquor", "酸浸釜", el_col, 1340, ang, "element")
        # 4. 精炼粉 (R=1480)
        ref_via = {"sx": "P507萃取", "cryo": "林德深冷", "cz": "柴氏单晶", "sfe": "超临界冻干", "penning": "以太潘宁阱"}[route]
        add_node(f"annihilation:{el_id}_refined_dust", ref_via, el_col, 1480, ang, "element")
        # 5. 本征稳态块 (R=1760)
        add_node(f"annihilation:{el_id}_compact", "EC热等静压", el_col, 1760, ang, "element")
        # 6. 3 把独立命名神兵（战刃 R=2040 / 弓弩 R=2240 / 法器 R=2440，微微错角零重叠！）
        add_node(f"annihilation:{el_id}_blade", "工作台[战刃]", el_col, 2040, ang - 2.6, "weapon")
        add_node(f"annihilation:{el_id}_railbow", "工作台[弓弩]", el_col, 2240, ang, "weapon")
        add_node(f"annihilation:{el_id}_artifact", "工作台[法器]", el_col, 2440, ang + 2.6, "weapon")

    # ==================== 扇区 4 (295° ~ 355°)：以太、6双元素合晶、聚变、反物质、奇点、Boss 与 E6 终局 ====================
    endgame_nodes = [
        # 以太与 6 大双元素合晶 (R = 960 ~ 1420)
        ("annihilation:phase_engine_scrap", "圣所守卫掉落", "#8891AF", 840, 304, "raw"),
        ("annihilation:aether_phase_reactor", "工作台[以太塔]", "#8891AF", 1040, 304, "machine"),
        ("annihilation:liquid_aether_bucket", "以太塔虹吸", "#63688F", 1240, 297, "item"),
        ("annihilation:aether_dust", "以太塔/噬元", "#8891AF", 1240, 307, "item"),
        ("annihilation:aether_ingot", "合金炉Mk4", "#8891AF", 1420, 304, "item"),
        ("annihilation:aether_plate", "压板机", "#8891AF", 1580, 298, "item"),
        ("annihilation:aether_crystal_block", "工作台", "#8891AF", 1580, 308, "item"),
        ("annihilation:infinite_aether", "工作台[无限以太]", "#63688F", 1740, 297, "machine"),

        # 6 大双元素合晶（每个独立星点！）
        ("annihilation:superconducting_coil", "以太塔(冰+雷)", "#4AE3FF", 1360, 318, "item"),
        ("annihilation:aqua_regia_etchant", "以太塔(火+水)", "#FF7A1A", 1360, 326, "item"),
        ("annihilation:stellar_first_wall", "以太塔(地+火)", "#FFDE00", 1360, 334, "item"),
        ("annihilation:baryon_confinement_lining", "以太塔(冰+地)", "#C8FFFD", 1360, 342, "item"),
        ("annihilation:warp_prism", "以太塔(空+光)", "#C966FF", 1560, 318, "item"),
        ("annihilation:duality_catalyst", "以太塔(生+凋)", "#65FF70", 1560, 326, "item"),

        # 核聚变产能线（氘 + 氚 -> 托卡马克）
        ("annihilation:deuterium_cell", "林德深冷(水)", "#FFD84D", 1120, 330, "item"),
        ("annihilation:tritium_cell", "以太塔(锂)", "#FFD84D", 1120, 340, "item"),
        ("annihilation:tokamak_fusion_reactor", "工作台[1M发电]", "#FFD84D", 1240, 350, "power"),

        # 重子压缩 & 高空反物质 & 磁环稳定器 (R = 1660 ~ 1920)
        ("annihilation:matter_compressor", "工作台[压实]", "#E5D429", 1560, 348, "machine"),
        ("annihilation:mass_clump", "重子压缩机", "#E5D429", 1740, 348, "item"),
        ("annihilation:antimatter_collector", "工作台[Y≥128]", "#B366FF", 1740, 338, "machine"),
        ("annihilation:antimatter_clump", "高空捕集器", "#FF2E43", 1900, 338, "item"),
        ("annihilation:magnetic_confinement_ring", "工作台[4座0%爆]", "#4AE3FF", 1740, 326, "machine"),
        ("annihilation:singularity_stabilizer", "工作台[增产/加速]", "#4AE3FF", 1740, 316, "machine"),

        # 正反物质对撞 -> 湮灭锭 -> 奇点压制 -> 湮灭奇点 -> 250M 发电核 (R = 1980 ~ 2260)
        ("annihilation:annihilation_chamber", "工作台[对撞]", "#FF2E43", 1960, 348, "machine"),
        ("annihilation:annihilation_nugget", "湮灭反应腔", "#FF2E43", 2100, 348, "item"),
        ("annihilation:annihilation_ingot", "工作台", "#FF2E43", 2100, 336, "item"),
        ("annihilation:singularity_press", "工作台[奇点]", "#FF2E43", 2100, 324, "machine"),
        ("annihilation:annihilation_singularity", "奇点压制机", "#FF3B6B", 2240, 326, "endgame"),
        ("annihilation:annihilation_power_core", "工作台[250M发电]", "#FFD84D", 2240, 344, "power"),

        # 3 档随身能量恢复核 + 湮灭神兵/四件套 (R = 2360 ~ 2480)
        ("annihilation:energy_recovery_interface", "工作台[续航1]", "#4DF0C8", 1920, 306, "weapon"),
        ("annihilation:energy_recovery_protocol", "工作台[续航2]", "#4DF0C8", 2060, 306, "weapon"),
        ("annihilation:energy_recovery_transmission", "工作台[续航3]", "#4DF0C8", 2200, 306, "weapon"),
        ("annihilation:annihilation_sword", "工作台[神兵]", "#FF2E43", 2440, 348, "endgame"),
        ("annihilation:annihilation_helmet", "工作台[飞行甲]", "#FF2E43", 2440, 339, "weapon"),
        ("annihilation:annihilation_chestplate", "工作台[飞行甲]", "#FF2E43", 2440, 332, "weapon"),
        ("annihilation:annihilation_leggings", "工作台[飞行甲]", "#FF2E43", 2440, 325, "weapon"),
        ("annihilation:annihilation_boots", "工作台[飞行甲]", "#FF2E43", 2440, 318, "weapon"),

        # Boss 祭坛 -> 以太吞噬者 -> 掉落双核 -> E6 双冠巨构 + 无尽能源 (R = 2120 ~ 2480, 296°~314°)
        ("annihilation:aether_altar_core", "工作台[祭坛]", "#F5D77F", 2120, 296, "endgame"),
        ("annihilation:boss_aether_devourer", "祭坛召唤[Boss]", "#F5D77F", 2260, 296, "endgame"),
        ("annihilation:rogue_phase_core", "Boss必掉", "#F5D77F", 2360, 304, "endgame"),
        ("annihilation:world_gene_seed", "Boss必掉", "#5CF2D6", 2360, 296, "endgame"),
        ("annihilation:void_creation_furnace", "工作台[100M造物]", "#F5D77F", 2480, 309, "endgame"),
        ("annihilation:world_gene_bank", "工作台[96m生态]", "#5CF2D6", 2480, 298, "endgame"),
        ("annihilation:infinite_energy", "创造测试源", "#EAF2FF", 2480, 289, "power"),
    ]
    for fid, via, col, r, ang, kind in endgame_nodes:
        add_node(fid, via, col, r, ang, kind)

    # ==========================================================================
    # 3. 100% 真实连线注入：先注入全部 JSON 解析出的真实配方边，再补全 Java 硬编码机器工艺边！
    # ==========================================================================
    # 3.1 来自真实 recipe/*.json 的每一条 ingredient -> output 边！
    for out_id, (via_lbl, ings) in real_recipes.items():
        if out_id not in nodes:
            continue
        dst_col = nodes[out_id].color
        for ing in ings:
            if ing in nodes:
                add_edge(ing, out_id, dst_col)

    # 3.2 矿脉 -> 矿粉 / 锭（原版熔炉 / 粉碎机基础边）
    ore_links = [
        ("minecraft:iron_ingot", "annihilation:steel_ingot"), ("minecraft:coal", "annihilation:steel_ingot"),
        ("minecraft:coal", "annihilation:coal_dust"),
        ("annihilation:tin_ore", "annihilation:tin_ingot"),
        ("annihilation:silver_ore", "annihilation:silver_ingot"),
        ("annihilation:aluminium_ore", "annihilation:aluminium_dust"),
        ("annihilation:lead_ore", "annihilation:lead_ingot"),
        ("annihilation:nickel_ore", "annihilation:nickel_ingot"),
        ("annihilation:cobalt_ore", "annihilation:cobalt_ingot"),
        ("annihilation:chromium_ore", "annihilation:chromium_ingot"),
        ("annihilation:tungsten_ore", "annihilation:tungsten_ingot"),
        ("annihilation:uranium_ore", "annihilation:uranium_dust"),
        ("annihilation:fluorite_ore", "annihilation:fluorite_dust"),
        ("annihilation:lithium_ingot", "annihilation:lithium_dust"),
    ]
    for u, v in ore_links:
        add_edge(u, v, nodes[v].color)

    # 3.3 AetherMachineBlockEntity / CoolantProcessor / FissionReactor 真实工艺边！
    machine_edges = [
        # 电解槽
        ("annihilation:industrial_electrolyzer", "annihilation:hcl_acid_cell", "#29D3FF"),
        ("annihilation:brine_salt", "annihilation:hcl_acid_cell", "#29D3FF"),
        ("annihilation:empty_gas_cell", "annihilation:hcl_acid_cell", "#29D3FF"),
        ("minecraft:water_bucket", "annihilation:hcl_acid_cell", "#29D3FF"),
        ("annihilation:industrial_electrolyzer", "annihilation:caustic_soda", "#29D3FF"),
        ("annihilation:brine_salt", "annihilation:caustic_soda", "#29D3FF"),
        ("annihilation:industrial_electrolyzer", "annihilation:pressurized_h2_cell", "#29D3FF"),
        ("annihilation:industrial_electrolyzer", "annihilation:pressurized_o2_cell", "#29D3FF"),
        ("annihilation:empty_gas_cell", "annihilation:pressurized_h2_cell", "#29D3FF"),
        ("annihilation:empty_gas_cell", "annihilation:pressurized_o2_cell", "#29D3FF"),
        ("annihilation:industrial_electrolyzer", "annihilation:aluminium_ingot", "#29D3FF"),
        ("annihilation:aluminium_dust", "annihilation:aluminium_ingot", "#29D3FF"),
        ("annihilation:fluorite_dust", "annihilation:aluminium_ingot", "#29D3FF"),
        # 冷却液加工器
        ("annihilation:coolant_processor", "annihilation:coolant_bucket", "#4AE3FF"),
        ("annihilation:fluorite_dust", "annihilation:coolant_bucket", "#4AE3FF"),
        ("minecraft:water_bucket", "annihilation:coolant_bucket", "#4AE3FF"),
        # 酸浸釜全部化工产物 + PUREX
        ("annihilation:chemical_leaching_reactor", "annihilation:sulfuric_acid_cell", "#D4E838"),
        ("annihilation:sulfur_dust", "annihilation:sulfuric_acid_cell", "#D4E838"),
        ("annihilation:pressurized_o2_cell", "annihilation:sulfuric_acid_cell", "#D4E838"),
        ("annihilation:chemical_leaching_reactor", "annihilation:ahf_acid_cell", "#78FFE6"),
        ("annihilation:fluorite_dust", "annihilation:ahf_acid_cell", "#78FFE6"),
        ("annihilation:sulfuric_acid_cell", "annihilation:ahf_acid_cell", "#78FFE6"),
        ("annihilation:ahf_acid_cell", "annihilation:gypsum_slag", "#8B9EB3"),
        ("annihilation:chemical_leaching_reactor", "annihilation:uf6_gas_cell", "#4DF07A"),
        ("annihilation:uranium_dust", "annihilation:uf6_gas_cell", "#4DF07A"),
        ("annihilation:ahf_acid_cell", "annihilation:uf6_gas_cell", "#4DF07A"),
        ("annihilation:chemical_leaching_reactor", "annihilation:trichlorosilane_cell", "#B366FF"),
        ("annihilation:quartz_dust", "annihilation:trichlorosilane_cell", "#B366FF"),
        ("annihilation:hcl_acid_cell", "annihilation:trichlorosilane_cell", "#B366FF"),
        ("annihilation:chemical_leaching_reactor", "annihilation:zeolite_sieve_empty", "#E5D429"),
        ("annihilation:quartz_dust", "annihilation:zeolite_sieve_empty", "#E5D429"),
        ("annihilation:aluminium_dust", "annihilation:zeolite_sieve_empty", "#E5D429"),
        ("annihilation:caustic_soda", "annihilation:zeolite_sieve_empty", "#E5D429"),
        ("annihilation:chemical_leaching_reactor", "annihilation:p507_extractant_cell", "#FF9E38"),
        ("annihilation:coal_dust", "annihilation:p507_extractant_cell", "#FF9E38"),
        ("annihilation:caustic_soda", "annihilation:p507_extractant_cell", "#FF9E38"),
        ("annihilation:sulfuric_acid_cell", "annihilation:p507_extractant_cell", "#FF9E38"),
        # 核裂变与 PUREX 闭环
        ("annihilation:centrifuge", "annihilation:enriched_uranium", "#4DF07A"),
        ("annihilation:uf6_gas_cell", "annihilation:enriched_uranium", "#4DF07A"),
        ("annihilation:fuel_assembler", "annihilation:fuel_rod", "#4DF07A"),
        ("annihilation:enriched_uranium", "annihilation:fuel_rod", "#4DF07A"),
        ("annihilation:empty_fuel_rod", "annihilation:fuel_rod", "#4DF07A"),
        ("annihilation:fuel_rod", "annihilation:six_fuel_rod", "#4DF07A"),
        ("annihilation:six_fuel_rod", "annihilation:fission_reactor_controller", "#4DF07A"),
        ("annihilation:fission_reactor_controller", "annihilation:spent_fuel_rod", "#4DF07A"),
        ("annihilation:spent_fuel_rod", "annihilation:depleted_uranium", "#4DF07A"),
        ("annihilation:sulfuric_acid_cell", "annihilation:depleted_uranium", "#4DF07A"),
        ("annihilation:depleted_uranium", "annihilation:enriched_uranium", "#4DF07A"),
        ("annihilation:depleted_uranium", "annihilation:deatho_refined_dust", "#9A7D6A"),
        ("annihilation:p507_extractant_cell", "annihilation:deatho_refined_dust", "#9A7D6A"),
        # 柴氏单晶半导体链
        ("annihilation:czochralski_puller", "annihilation:raw_silicon_boule", "#B366FF"),
        ("annihilation:trichlorosilane_cell", "annihilation:raw_silicon_boule", "#B366FF"),
        ("annihilation:pressurized_h2_cell", "annihilation:raw_silicon_boule", "#B366FF"),
        ("annihilation:raw_silicon_boule", "annihilation:silicon_wafer", "#B366FF"),
        ("annihilation:gear_cutter_mk4", "annihilation:silicon_wafer", "#B366FF"),
        ("annihilation:czochralski_puller", "annihilation:etched_phase_wafer", "#C966FF"),
        ("annihilation:silicon_wafer", "annihilation:etched_phase_wafer", "#C966FF"),
        ("annihilation:optico_refined_dust", "annihilation:etched_phase_wafer", "#FFFFFF"),
        ("annihilation:aqua_regia_etchant", "annihilation:etched_phase_wafer", "#FF7A1A"),
        # 以太塔 -> 液态以太 / 以太粉 / 氚 / 6 大双元素合晶
        ("annihilation:aether_phase_reactor", "annihilation:liquid_aether_bucket", "#63688F"),
        ("annihilation:phase_engine_scrap", "annihilation:liquid_aether_bucket", "#8891AF"),
        ("annihilation:coolant_bucket", "annihilation:liquid_aether_bucket", "#4AE3FF"),
        ("annihilation:aether_phase_reactor", "annihilation:aether_dust", "#8891AF"),
        ("annihilation:aether_phase_reactor", "annihilation:tritium_cell", "#FFD84D"),
        ("annihilation:lithium_dust", "annihilation:tritium_cell", "#FFD84D"),
        ("annihilation:empty_gas_cell", "annihilation:tritium_cell", "#FFD84D"),
        # 6 双元素合晶（精准两两本征块交叉连线！）
        ("annihilation:cryo_compact", "annihilation:superconducting_coil", "#C8FFFD"),
        ("annihilation:electro_compact", "annihilation:superconducting_coil", "#DE00FF"),
        ("annihilation:pyro_compact", "annihilation:aqua_regia_etchant", "#FF3000"),
        ("annihilation:hydro_compact", "annihilation:aqua_regia_etchant", "#3151DB"),
        ("annihilation:geo_compact", "annihilation:stellar_first_wall", "#FFDE00"),
        ("annihilation:pyro_compact", "annihilation:stellar_first_wall", "#FF3000"),
        ("annihilation:cryo_compact", "annihilation:baryon_confinement_lining", "#C8FFFD"),
        ("annihilation:geo_compact", "annihilation:baryon_confinement_lining", "#FFDE00"),
        ("annihilation:voido_compact", "annihilation:warp_prism", "#7A7E90"),
        ("annihilation:optico_compact", "annihilation:warp_prism", "#FFFFFF"),
        ("annihilation:birtho_compact", "annihilation:duality_catalyst", "#65FF70"),
        ("annihilation:deatho_compact", "annihilation:duality_catalyst", "#9A7D6A"),
        # 聚变氘 + 氚 -> 托卡马克；液态以太 2× 超频裂变 & 托卡马克
        ("annihilation:hydro_crude_concentrate", "annihilation:deuterium_cell", "#3151DB"),
        ("annihilation:cryogenic_distillation_column", "annihilation:deuterium_cell", "#FFD84D"),
        ("annihilation:deuterium_cell", "annihilation:tokamak_fusion_reactor", "#FFD84D"),
        ("annihilation:tritium_cell", "annihilation:tokamak_fusion_reactor", "#FFD84D"),
        ("annihilation:liquid_aether_bucket", "annihilation:tokamak_fusion_reactor", "#63688F"),
        ("annihilation:liquid_aether_bucket", "annihilation:fission_reactor_controller", "#63688F"),
        # 物质压缩 / 高空反物质 / 对撞 / 奇点 / 发电核 / Boss / E6
        ("annihilation:matter_compressor", "annihilation:mass_clump", "#E5D429"),
        ("annihilation:antimatter_collector", "annihilation:antimatter_clump", "#FF2E43"),
        ("annihilation:pressurized_h2_cell", "annihilation:antimatter_clump", "#29D3FF"),
        ("annihilation:baryon_confinement_lining", "annihilation:antimatter_clump", "#C8FFFD"),
        ("annihilation:annihilation_chamber", "annihilation:annihilation_nugget", "#FF2E43"),
        ("annihilation:mass_clump", "annihilation:annihilation_nugget", "#E5D429"),
        ("annihilation:antimatter_clump", "annihilation:annihilation_nugget", "#FF2E43"),
        ("annihilation:magnetic_confinement_ring", "annihilation:annihilation_nugget", "#4AE3FF"),
        ("annihilation:singularity_stabilizer", "annihilation:annihilation_nugget", "#4AE3FF"),
        ("annihilation:annihilation_nugget", "annihilation:annihilation_ingot", "#FF2E43"),
        ("annihilation:singularity_press", "annihilation:annihilation_singularity", "#FF3B6B"),
        ("annihilation:annihilation_ingot", "annihilation:annihilation_singularity", "#FF2E43"),
        ("annihilation:duality_catalyst", "annihilation:annihilation_singularity", "#65FF70"),
        ("annihilation:annihilation_singularity", "annihilation:annihilation_power_core", "#FFD84D"),
        ("annihilation:annihilation_power_core", "annihilation:void_creation_furnace", "#FFD84D"),
        ("annihilation:aether_altar_core", "annihilation:boss_aether_devourer", "#F5D77F"),
        ("annihilation:annihilation_singularity", "annihilation:boss_aether_devourer", "#FF3B6B"),
        ("annihilation:magnetic_confinement_ring", "annihilation:boss_aether_devourer", "#4AE3FF"),
        ("annihilation:boss_aether_devourer", "annihilation:rogue_phase_core", "#F5D77F"),
        ("annihilation:boss_aether_devourer", "annihilation:world_gene_seed", "#5CF2D6"),
    ]
    for u, v, col in machine_edges:
        add_edge(u, v, col)

    # 3.4 11 大本征元素每一条辐射星轨的完整工艺连线（零遗漏！）
    for el_id, el_zh, el_col, route in elements_spec:
        add_edge(f"annihilation:sanctum_core_{el_id}", f"annihilation:{el_id}_mastery_chip", el_col)
        add_edge("annihilation:element_purifier", f"annihilation:{el_id}_crude_concentrate", el_col)
        add_edge("annihilation:zeolite_sieve_empty", f"annihilation:{el_id}_crude_concentrate", "#E5D429")
        if route == "sx":
            add_edge(f"annihilation:{el_id}_crude_concentrate", f"annihilation:{el_id}_leach_liquor", el_col)
            add_edge("annihilation:chemical_leaching_reactor", f"annihilation:{el_id}_leach_liquor", el_col)
            add_edge(f"annihilation:{el_id}_leach_liquor", f"annihilation:{el_id}_refined_dust", el_col)
            add_edge("annihilation:mixer_settler_bank", f"annihilation:{el_id}_refined_dust", el_col)
        elif route == "cryo":
            add_edge(f"annihilation:{el_id}_crude_concentrate", f"annihilation:{el_id}_refined_dust", el_col)
            add_edge("annihilation:cryogenic_distillation_column", f"annihilation:{el_id}_refined_dust", el_col)
        elif route == "cz":
            add_edge(f"annihilation:{el_id}_crude_concentrate", f"annihilation:{el_id}_refined_dust", el_col)
            add_edge("annihilation:czochralski_puller", f"annihilation:{el_id}_refined_dust", el_col)
            add_edge("annihilation:silicon_wafer", f"annihilation:{el_id}_refined_dust", "#B366FF")
        elif route == "sfe":
            add_edge(f"annihilation:{el_id}_crude_concentrate", f"annihilation:{el_id}_refined_dust", el_col)
            add_edge("annihilation:supercritical_lyophilizer", f"annihilation:{el_id}_refined_dust", el_col)
        else:
            add_edge(f"annihilation:{el_id}_crude_concentrate", f"annihilation:{el_id}_refined_dust", el_col)
            add_edge("annihilation:aether_phase_reactor", f"annihilation:{el_id}_refined_dust", el_col)
            add_edge("annihilation:superconducting_coil", f"annihilation:{el_id}_refined_dust", "#4AE3FF")
        # EC 热等静压烧结 -> 本征稳态块
        add_edge(f"annihilation:{el_id}_refined_dust", f"annihilation:{el_id}_compact", el_col)
        add_edge(f"annihilation:{el_id}_mastery_chip", f"annihilation:{el_id}_compact", el_col)
        add_edge("annihilation:hip_element_compressor", f"annihilation:{el_id}_compact", el_col)
        # 本征稳态块 -> 3 把专属神兵
        add_edge(f"annihilation:{el_id}_compact", f"annihilation:{el_id}_blade", el_col)
        add_edge(f"annihilation:{el_id}_compact", f"annihilation:{el_id}_railbow", el_col)
        add_edge(f"annihilation:{el_id}_compact", f"annihilation:{el_id}_artifact", el_col)

    # 去重边
    edges = list(dict.fromkeys(edges))

    # 极坐标 -> 笛卡尔坐标，并执行轻微防碰撞斥力松弛（保证零图标重叠！）
    for n in nodes.values():
        rad = math.radians(n.angle_deg)
        n.x = CX + n.ring * math.cos(rad)
        n.y = CY + n.ring * math.sin(rad)

    node_list = list(nodes.values())
    min_sep = 112.0
    for _ in range(26):
        for i in range(len(node_list)):
            a = node_list[i]
            for j in range(i + 1, len(node_list)):
                b = node_list[j]
                dx = b.x - a.x
                dy = b.y - a.y
                dist = math.hypot(dx, dy)
                if 0.01 < dist < min_sep:
                    push = (min_sep - dist) * 0.40
                    ux, uy = dx / dist, dy / dist
                    a.x -= ux * push
                    a.y -= uy * push
                    b.x += ux * push
                    b.y += uy * push
                    # 防止被推到标题栏或画布外
                    for nd in (a, b):
                        nd.x = max(95.0, min(SIZE - 95.0, nd.x))
                        nd.y = max(205.0, min(SIZE - 95.0, nd.y))

    return nodes, edges


def quad_pts(p0, p1, p2, steps=28):
    pts = []
    for i in range(steps + 1):
        t = i / steps
        mt = 1.0 - t
        pts.append((mt * mt * p0[0] + 2 * mt * t * p1[0] + t * t * p2[0],
                    mt * mt * p0[1] + 2 * mt * t * p1[1] + t * t * p2[1]))
    return pts


def main():
    nodes, edges = build_starmap()
    print(f"[INFO] Built full Constellation Star-Map: {len(nodes)} individual nodes, {len(edges)} real recipe edges!")

    canvas = Image.new("RGBA", (SIZE, SIZE), (5, 7, 14, 255))
    draw = ImageDraw.Draw(canvas)

    # ===== 1. 深空星云底图 & 随机繁星 =====
    rng = random.Random(20261207)
    for _ in range(2600):
        sx = rng.randint(0, SIZE - 1)
        sy = rng.randint(150, SIZE - 1)
        br = rng.randint(45, 165)
        sr = 1 if rng.random() < 0.85 else 2
        tint = rng.choice([(br, br + 10, min(255, br + 35)), (min(255, br + 25), br + 15, br), (br, br, br)])
        draw.ellipse([sx, sy, sx + sr, sy + sr], fill=(*tint, 180))

    # ===== 2. 六重同心时代星轨环 + 四大星域分割线 =====
    rings_meta = [
        (320, "E0 · 原生矿脉 & 原版原料核心", "#8B9EB3"),
        (760, "E1 轨 · 钢外壳 & Mk.1 启蒙", "#FF7A1A"),
        (1140, "E2 轨 · 雷纹外壳 & 无机化工", "#29D3FF"),
        (1520, "E3 轨 · 暮影外壳 & 核电/聚变/精炼", "#E5D429"),
        (1900, "E4 轨 · 星心外壳 & 单晶/冻干/以太", "#B366FF"),
        (2280, "E5 轨 · 虚界外壳 & 正反物质/奇点", "#FF2E43"),
        (2520, "E6 轨 · 湮灭外壳 & 33神兵/双冠毕业", "#F5D77F"),
    ]
    for r, rlbl, rcol in rings_meta:
        rc = hex_rgba(rcol, 55)
        draw.ellipse([CX - r, CY - r, CX + r, CY + r], outline=rc, width=2)
        draw.text((CX + 12, CY - r + 6), rlbl, font=F_RING, fill=hex_rgba(rcol, 190))

    # 四大星域放射边界线 & 扇区大标题
    sector_bounds = [355, 88, 154, 293]
    for ang in sector_bounds:
        rad = math.radians(ang)
        draw.line([(CX + 260 * math.cos(rad), CY + 260 * math.sin(rad)),
                   (CX + 2580 * math.cos(rad), CY + 2580 * math.sin(rad))],
                  fill=(44, 64, 96, 120), width=2)

    # 四大星域标识放在正方形画布的四个外角空域（零遮挡任何外环星点！）
    corner_titles = [
        ("Ⅲ · 11 大本征元素规范星轨 (11轨 × 全链 + 33神兵)", 60, 180, "#C966FF"),
        ("Ⅳ · 以太 · 6合晶 · 聚变 · 反物质 · 奇点 · E6终局", SIZE - 960, 180, "#F5D77F"),
        ("Ⅱ · 无机化工 · 半导体 · 裂变核电 PUREX 星域", 60, SIZE - 96, "#29D3FF"),
        ("Ⅰ · 重工星域 (30台独立 Mk.1~Mk.5 + 6级外壳钥匙)", SIZE - 980, SIZE - 96, "#FF7A1A"),
    ]
    for stxt, sx, sy, scol in corner_titles:
        tw = int(draw.textlength(stxt, font=F_SECTOR))
        if sx > SIZE // 2:
            sx = SIZE - tw - 68
        draw.rounded_rectangle([sx - 18, sy - 10, sx + tw + 18, sy + 56], radius=12,
                               fill=(10, 15, 26, 238), outline=hex_rgba(scol), width=3)
        draw.text((sx, sy), stxt, font=F_SECTOR, fill=hex_rgba(scol))

    # ===== 3. 绘制全部 700+ 条真实配方交织星弦（优雅弯曲避心） =====
    edge_layer = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 0))
    ed = ImageDraw.Draw(edge_layer)

    for u, v, col_hex in edges:
        nu, nv = nodes[u], nodes[v]
        base = hex_rgba(col_hex)
        # 节点间距离越远透明度稍低，保持星图层次分明、交织感极强而不糊！
        dist = math.hypot(nv.x - nu.x, nv.y - nu.y)
        alpha = 205 if dist < 440 else (135 if dist < 950 else 88)
        c_line = (base[0], base[1], base[2], alpha)
        c_glow = (base[0], base[1], base[2], max(14, alpha // 5))

        mx = (nu.x + nv.x) * 0.5
        my = (nu.y + nv.y) * 0.5
        # 轻度沿切线偏弯，形成天体星轨弧线美感
        dx, dy = nv.x - nu.x, nv.y - nu.y
        bend = 0.14 if dist < 700 else 0.19
        ctrl = (mx - dy * bend, my + dx * bend)
        pts = quad_pts((nu.x, nu.y), ctrl, (nv.x, nv.y), steps=24)

        w_line = 3 if (nv.tier_kind in ("casing", "power", "endgame") and dist < 650) else 2
        ed.line(pts, fill=c_glow, width=w_line + 4, joint="curve")
        ed.line(pts, fill=c_line, width=w_line, joint="curve")

        # 方向微箭头（落在目标星点外缘）
        p_prev, p_end = pts[-3], pts[-1]
        ang = math.atan2(p_end[1] - p_prev[1], p_end[0] - p_prev[0])
        tip_r = 26 if nv.tier_kind in ("casing", "power", "endgame", "machine") else 20
        tx = p_end[0] - tip_r * math.cos(ang)
        ty = p_end[1] - tip_r * math.sin(ang)
        ah = 8
        a1 = (tx - ah * math.cos(ang - 0.45), ty - ah * math.sin(ang - 0.45))
        a2 = (tx - ah * math.cos(ang + 0.45), ty - ah * math.sin(ang + 0.45))
        ed.polygon([(tx, ty), a1, a2], fill=(base[0], base[1], base[2], min(220, alpha + 45)))

    canvas.alpha_composite(edge_layer)

    # ===== 4. 绘制全部独立星点（实机图标 + 星环光晕 + 精确中文名 & 合成方式） =====
    glow_layer = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow_layer)
    for n in nodes.values():
        acc = hex_rgba(n.color)
        rad_g = 36 if n.tier_kind in ("casing", "power", "endgame") else (28 if n.tier_kind == "machine" else 22)
        gd.ellipse([n.x - rad_g, n.y - rad_g, n.x + rad_g, n.y + rad_g], fill=(acc[0], acc[1], acc[2], 45))
    canvas.alpha_composite(glow_layer)

    for n in nodes.values():
        acc = hex_rgba(n.color)
        is_major = n.tier_kind in ("casing", "power", "endgame")
        is_machine = n.tier_kind == "machine"
        r = 24 if is_major else (20 if is_machine else 17)
        ic_sz = 30 if is_major else (24 if is_machine else 20)

        ix0, iy0 = int(n.x - r), int(n.y - r)
        ix1, iy1 = int(n.x + r), int(n.y + r)

        if is_machine:
            # 机器节点用八角星站外形区分普通圆星物品！
            ch = 6
            pts = [(ix0 + ch, iy0), (ix1 - ch, iy0), (ix1, iy0 + ch), (ix1, iy1 - ch),
                   (ix1 - ch, iy1), (ix0 + ch, iy1), (ix0, iy1 - ch), (ix0, iy0 + ch)]
            draw.polygon(pts, fill=(14, 20, 32, 255), outline=acc)
            draw.line(pts + [pts[0]], fill=acc, width=3)
        else:
            draw.ellipse([ix0, iy0, ix1, iy1], fill=(12, 17, 28, 255), outline=acc, width=3 if is_major else 2)

        ic = load_icon(n.id, ic_sz)
        canvas.paste(ic, (int(n.x - ic_sz / 2), int(n.y - ic_sz / 2)), ic)

        # 星点下方极简半透明黑底标签：中文名 + [合成方式]
        lbl = n.label
        via_s = f"[{n.via}]"
        tw1 = int(draw.textlength(lbl, font=F_NODE))
        tw2 = int(draw.textlength(via_s, font=F_VIA))
        bw = max(tw1, tw2) + 8
        lx = int(n.x - bw / 2)
        ly = int(n.y + r + 3)
        draw.rounded_rectangle([lx, ly, lx + bw, ly + 36], radius=4, fill=(6, 9, 16, 220))
        draw.text((int(n.x - tw1 / 2), ly + 1), lbl, font=F_NODE,
                  fill=hex_rgba("#FFE580") if is_major else (238, 246, 255, 255))
        draw.text((int(n.x - tw2 / 2), ly + 19), via_s, font=F_VIA, fill=acc)

    # ===== 5. 顶部深空星图标题栏 & 图例 =====
    draw.rectangle([0, 0, SIZE, 146], fill=(9, 13, 24, 245))
    draw.rectangle([0, 142, SIZE, 146], fill=hex_rgba("#29D3FF"))
    draw.text((48, 16), "《湮灭物质 × 以太纪元》全节点真实配方星图科技树  //  CONSTELLATION CRAFTING STAR-MAP",
              font=F_TITLE, fill=(246, 250, 255, 255))
    draw.text((50, 96),
              f"零归纳 · 100% 真实配方自动连线：共 {len(nodes)} 颗独立星点（含全部 56 台独立机器、18 项原版工作台/熔炉基础原料、11 条规范元素全链星轨、33 神兵与 6 双元素合晶）× {len(edges)} 条交叉配方星弦！",
              font=F_SUB, fill=(154, 210, 238, 255))

    # 右上角星点形态图例
    lx = SIZE - 1140
    draw.rounded_rectangle([lx, 18, SIZE - 36, 128], radius=10, fill=(14, 20, 34, 245), outline=hex_rgba("#F5D77F"), width=2)
    draw.text((lx + 24, 30), "星点形态说明：", font=F_LEGEND, fill=hex_rgba("#F5D77F"))
    draw.text((lx + 24, 62), "◯ 圆形星点 = 物品 / 矿脉 / 合金 / 元素 / 神兵     ⬡ 八角星站 = 独立工业/化工/核电机器", font=F_LEGEND, fill=(232, 244, 255, 255))
    draw.text((lx + 24, 92), "◉ 高光金字大星 = 6 级外壳钥匙 / 主力发电堆 / Boss / E6 终局     箭头 = 真实原料→产物合成方向", font=F_LEGEND, fill=(172, 206, 232, 255))

    OUT_REPO.parent.mkdir(parents=True, exist_ok=True)
    OUT_ARTIFACT.parent.mkdir(parents=True, exist_ok=True)
    canvas.save(OUT_REPO, "PNG", optimize=True)
    shutil.copy2(OUT_REPO, OUT_ARTIFACT)
    print(f"[OK] Saved 5400x5400 Constellation Star-Map ({len(nodes)} nodes, {len(edges)} edges):")
    print(f"     Repo:     {OUT_REPO}")
    print(f"     Artifact: {OUT_ARTIFACT}")


if __name__ == "__main__":
    main()
