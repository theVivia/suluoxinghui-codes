#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
《湮灭物质 Annihilation》×《以太纪元 Aether Era》v5.2 全统一高精像素纹理生成器。
直接复用本仓库官方 generate_item_block_textures.py 与 generate_prestige_alloys.py 的渲染内核：
- 15 台新机器方块全部基于官方 _ueg_chassis_base（暗钛倒角机壳 + 顶栏时代灯珠 + 底部双接点 + 机械视窗图腾），
  并新增独立 E6 白金星耀（#EAF2FF / #F5D77F）毕业配色；
- 以太金属套全部走 generate_prestige_alloys.py 的 16 帧 NMM 高逼格动态渲染；
- 全部粉尘/粗捕集/精炼粉复用 iron_dust.png Jappa 模板；4 流体桶复用 coolant_bucket.png 3D 金属桶；
- 全部 11 元素严格对齐 12 宫格原设色板与微缩纹章，叠加 5 阶 NMM 倒角与柔和能量光晕。
"""

from __future__ import annotations
import json
import math
import os
import shutil
import struct
import subprocess
import sys
import tempfile
import wave
from pathlib import Path
from PIL import Image, ImageDraw

TOOLS_DIR = Path(__file__).resolve().parent
if str(TOOLS_DIR) not in sys.path:
    sys.path.insert(0, str(TOOLS_DIR))

from generate_item_block_textures import (
    TIER_ACCENTS,
    _ueg_chassis_base,
    hex_rgb,
    lerp_rgb,
    remap_template,
    sample_ramp,
)
from generate_prestige_alloys import (
    FRAMES,
    add_soft_aura,
    nmm_glint,
    render_prestige_casing_frame,
    render_prestige_coil_frame,
    render_prestige_dust_frame,
    render_prestige_gear_frame,
    render_prestige_ingot_frame,
    render_prestige_plate_frame,
)

ROOT = TOOLS_DIR.parent
RES_ASSETS = ROOT / "src" / "main" / "resources" / "assets" / "annihilation"
GEN_ASSETS = ROOT / "src" / "main" / "generated" / "assets" / "annihilation"
GEN_DATA = ROOT / "src" / "main" / "generated" / "data" / "annihilation"
MC_TAGS_BLOCK = ROOT / "src" / "main" / "generated" / "data" / "minecraft" / "tags" / "block"

# 严格采样自用户 12 宫格原设参考图 (id, zh, en, era, primary_rgb, secondary_rgb)
ELEMENTS = [
    ("pyro", "火", "Pyro", 3, (255, 48, 0), (86, 0, 0)),
    ("cryo", "冰", "Cryo", 3, (200, 255, 253), (151, 191, 196)),
    ("hydro", "水", "Hydro", 3, (49, 81, 219), (16, 47, 150)),
    ("electro", "雷", "Electro", 3, (222, 0, 255), (132, 0, 121)),
    ("anemo", "风", "Anemo", 4, (178, 255, 234), (131, 188, 173)),
    ("geo", "地", "Geo", 4, (255, 222, 0), (132, 115, 0)),
    ("dendro", "木", "Dendro", 4, (30, 79, 0), (65, 107, 34)),
    ("optico", "光", "Optico", 4, (255, 255, 255), (173, 173, 173)),
    ("birtho", "生", "Birtho", 5, (101, 255, 112), (95, 184, 93)),
    ("deatho", "凋", "Deatho", 5, (121, 97, 82), (53, 41, 34)),
    ("voido", "空", "Voido", 5, (16, 16, 18), (49, 49, 54)),
]

# 以太（第 12 格：冷调星钢靛蓝正八面体）
AETHER_DARK = (68, 72, 116)    # #444874
AETHER_MID = (99, 104, 143)    # #63688F
AETHER_LIGHT = (136, 145, 175) # #8891AF

# 独立 E6 毕业终局主色：白金星耀 + 香槟金
E6_ACCENT = (hex_rgb("#EAF2FF"), hex_rgb("#F5D77F"))

AETHER_ALLOY_SPEC = {
    "armor": [hex_rgb("#161829"), hex_rgb("#2C3052"), AETHER_DARK, AETHER_MID, AETHER_LIGHT],
    "energy_lo": AETHER_DARK,
    "energy_mid": AETHER_LIGHT,
    "energy_hi": hex_rgb("#F0F6FF"),
    "aura": AETHER_MID,
    "aura_alpha": 135,
    "fx": "eclipse",
}

SUPERCOND_COIL_SPEC = {
    "armor": [hex_rgb("#141926"), hex_rgb("#2D3A4F"), hex_rgb("#5A7891"), hex_rgb("#97BFC4"), hex_rgb("#C8FFFD")],
    "energy_lo": hex_rgb("#840079"),
    "energy_mid": hex_rgb("#DE00FF"),
    "energy_hi": hex_rgb("#C8FFFD"),
    "aura": hex_rgb("#DE00FF"),
    "aura_alpha": 115,
    "fx": "lightning",
}

STELLAR_WALL_SPEC = {
    "armor": [hex_rgb("#261804"), hex_rgb("#5E4406"), hex_rgb("#847300"), hex_rgb("#D6B612"), hex_rgb("#FFDE00")],
    "energy_lo": hex_rgb("#560000"),
    "energy_mid": hex_rgb("#FF3000"),
    "energy_hi": hex_rgb("#FFE680"),
    "aura": hex_rgb("#FF5A1A"),
    "aura_alpha": 110,
    "fx": "starheart",
}

BARYON_LINING_SPEC = {
    "armor": [hex_rgb("#161F24"), hex_rgb("#2D424A"), hex_rgb("#557882"), hex_rgb("#97BFC4"), hex_rgb("#C8FFFD")],
    "energy_lo": hex_rgb("#847300"),
    "energy_mid": hex_rgb("#FFDE00"),
    "energy_hi": hex_rgb("#FFFFFF"),
    "aura": hex_rgb("#97BFC4"),
    "aura_alpha": 100,
    "fx": "eclipse",
}

SINGULARITY_STAB_SPEC = {
    "armor": [hex_rgb("#0A0C14"), hex_rgb("#1A1F33"), hex_rgb("#353F60"), hex_rgb("#6577A8"), hex_rgb("#BACCF0")],
    "energy_lo": hex_rgb("#D9164B"),
    "energy_mid": hex_rgb("#59F2FF"),
    "energy_hi": hex_rgb("#FFFFFF"),
    "aura": hex_rgb("#FF2E55"),
    "aura_alpha": 135,
    "fx": "event_horizon",
}

WEAPONS_TABLE = {
    "voido": ("寰宇之断切", "Universal Cutting", "虚无之去往", "Void Going", "洪流之飞梭", "Torrent Shuttling"),
    "hydro": ("蛟龙回响", "Jiao-loong's Reverberation", "瀑柱指针", "Waterfall's Pointation", "天一校注", "River Defenser's Treatisition"),
    "anemo": ("气波暗涌", "Airwave Undercurrent", "声波破墙", "Ultrasonic Destruction", "大风起兮", "Anemo Rise"),
    "geo": ("大地勘探系G-3000号", "Geodetic Exploration G-3000", "大地勘探系G-4000号", "Geodetic Exploration G-4000", "大地勘探系G-5000号", "Geodetic Exploration G-5000"),
    "optico": ("「脉冲星」", "\"Pulsar\"", "「中子星」", "\"Neutron Star\"", "「恒星」", "\"Fixed Star\""),
    "cryo": ("冻结之时", "Frozen Time", "冰封之心", "Icy Heart", "极寒之流", "Frozen Streams"),
    "pyro": ("炽热之舞", "Fiery Dance", "穿膛之熔", "Piercing Melt", "枪尖之火", "Gun Fire"),
    "dendro": ("草长莺飞", "Exuberance", "生机勃勃", "Ebullience", "万紫千红", "Multicolour"),
    "electro": ("「雷公」", "\"Lord Thunder\"", "「电母」", "\"Lady Lightning\"", "「霹雳」", "\"Fulmination\""),
    "birtho": ("世间续生之管", "Restoring Syringe", "世间续生之针", "Restoring Pin", "世间续生之剂", "Restore Pharmaceutical"),
    "deatho": ("趁你病", "Leverage Illness", "吸你血", "Suck Blood", "要你命", "End Life"),
}

# (id, zh, en, era_tier)  tier: 2=E2青, 3=E3黄, 4=E4紫, 5=E5绯红, 6=E6白金星耀
MACHINES = [
    ("industrial_electrolyzer", "工业氯碱与炼铝电解槽", "Industrial Chlor-Alkali & Hall Electrolyzer", 2),
    ("chemical_leaching_reactor", "衬铅湿法酸浸与氟化釜", "Lead-Lined Acid Leaching & Fluorination Reactor", 2),
    ("element_purifier", "EP 环境多相捕集塔", "Element Purifier (EP Spectrum Tower)", 3),
    ("mixer_settler_bank", "P507 逆流串级萃取箱", "P507 Counter-Current Mixer-Settler Bank", 3),
    ("cryogenic_distillation_column", "林德双塔深冷精馏塔", "Linde Cryogenic Distillation Column (ASU)", 3),
    ("czochralski_puller", "柴氏悬浮区熔单晶炉", "Czochralski Single-Crystal Puller", 4),
    ("supercritical_lyophilizer", "超临界萃取与真空冻干机", "Supercritical CO2 & Vacuum Lyophilizer", 4),
    ("hip_element_compressor", "EC 热等静压烧结机", "Element Compressor (HIP Sintering Press)", 4),
    ("aether_phase_reactor", "以太相位虹吸与潘宁阱", "Aether Phase Siphon & Penning Trap", 4),
    ("matter_compressor", "重子物质压缩机", "Baryonic Matter Compressor", 3),
    ("antimatter_collector", "高空反物质捕集器", "High-Altitude Antimatter Collector", 4),
    ("annihilation_chamber", "正反物质湮灭反应腔", "Matter-Antimatter Annihilation Chamber", 5),
    ("singularity_press", "视界奇点压制机", "Event Horizon Singularity Press", 5),
    ("void_creation_furnace", "空元造物炉", "Void Creation Furnace", 6),
    ("world_gene_bank", "世界基因库复苏终端", "World Gene Bank Terminal", 6),
    ("tokamak_fusion_reactor", "托卡马克氘氚聚变发电堆", "Tokamak D-T Fusion Reactor", 3),
    ("annihilation_power_core", "正反物质湮灭发电核", "Annihilation Power Core", 5),
]


def ensure_dir(p: Path):
    p.mkdir(parents=True, exist_ok=True)


def write_json(path: Path, obj):
    ensure_dir(path.parent)
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def save_png(path: Path, img: Image.Image, animated_frametime: int = 0):
    ensure_dir(path.parent)
    img.save(path, "PNG")
    mcmeta = path.with_name(path.name + ".mcmeta")
    if animated_frametime > 0:
        write_json(mcmeta, {"animation": {"frametime": animated_frametime, "interpolate": True}})
    elif mcmeta.exists():
        mcmeta.unlink()


def make_strip(frame_fn, frametime=2):
    strip = Image.new("RGBA", (16, 16 * FRAMES), (0, 0, 0, 0))
    for f in range(FRAMES):
        strip.paste(frame_fn(f), (0, f * 16))
    return strip, frametime


def make_5stop_ramp(c1, c2, is_void=False):
    if is_void:
        return [(8, 8, 10), (20, 20, 24), (42, 42, 48), (82, 82, 92), (235, 235, 245)]
    deep = lerp_rgb(c2, (10, 12, 16), 0.55)
    sh = lerp_rgb(c2, c1, 0.25)
    hi = lerp_rgb(c1, (255, 255, 255), 0.38)
    spec = lerp_rgb(c1, (255, 255, 255), 0.78)
    return [deep, sh, c1, hi, spec]


# ---------------------------------------------------------------------------
# 1. 11 本征元素微缩纹章（嵌入 8×8 高对比视窗 x=4..11, y=4..11）
# ---------------------------------------------------------------------------
def stamp_element_emblem(px, el_id: str, c1, c2, pulse=0.5):
    p_hi = (*lerp_rgb(c1, (255, 255, 255), 0.35 * pulse), 255)
    p_c1 = (*c1, 255)
    p_c2 = (*c2, 255)
    bg = (10, 12, 17, 255) if el_id != "voido" else (24, 24, 30, 255)
    for y in range(4, 12):
        for x in range(4, 12):
            px[x, y] = bg

    if el_id == "voido":
        for y in range(4, 12):
            for x in range(4, 12):
                d = abs(x - 7.5) + abs(y - 7.5)
                if d <= 4.5:
                    px[x, y] = (14, 14, 17, 255)
                if 2.3 <= d <= 3.6:
                    px[x, y] = (54, 54, 62, 255)
        white = (255, 255, 255, 255) if pulse > 0.25 else (205, 210, 224, 255)
        for sx, sy in [(7, 5), (8, 5), (7, 10), (8, 10), (5, 7), (5, 8), (10, 7), (10, 8)]:
            px[sx, sy] = white
    elif el_id == "hydro":
        drops = [(6, 5), (5, 6), (6, 6), (5, 7), (6, 7), (7, 7), (5, 8), (6, 8),
                 (9, 5), (9, 6), (10, 6), (8, 7), (9, 7), (10, 7), (9, 8), (10, 8)]
        for x, y in drops:
            px[x, y] = p_hi if y == 5 else p_c1
        for x in range(4, 12):
            px[x, 10] = p_c1 if x % 2 == 0 else p_c2
            px[x, 11] = p_c2
    elif el_id == "anemo":
        blades = [(7, 7), (8, 7), (7, 8), (8, 8),
                  (5, 4), (6, 4), (6, 5), (7, 6),
                  (10, 5), (11, 5), (10, 6), (9, 7),
                  (9, 10), (10, 11), (9, 11), (8, 9),
                  (4, 9), (4, 10), (5, 10), (6, 8)]
        for x, y in blades:
            px[x, y] = p_hi if (x in (7, 8) and y in (7, 8)) else (p_c1 if (x + y) % 2 == 0 else p_c2)
    elif el_id == "geo":
        for x in range(4, 12):
            px[x, 4] = p_c2
            px[x, 11] = p_c1
        for y in range(4, 12):
            px[5, y] = p_c1
            px[8, y] = p_hi if y == 6 else p_c1
            px[11, y] = p_c2
        for x, y in [(4, 6), (6, 6), (9, 6), (10, 6)]:
            px[x, y] = p_c1
        px[9, 9] = p_c2
    elif el_id == "optico":
        silver = (173, 173, 173, 255)
        white = (255, 255, 255, 255)
        for i in range(4, 12):
            px[7, i] = silver
            px[8, i] = silver
            px[i, 7] = silver
            px[i, 8] = silver
        for x, y in [(5, 5), (10, 5), (5, 10), (10, 10)]:
            px[x, y] = silver
        for y in range(6, 10):
            for x in range(6, 10):
                px[x, y] = white
    elif el_id == "cryo":
        for i in range(4, 12):
            px[7, i] = p_c1
            px[i, 7] = p_c1
        for d in range(-3, 4):
            px[7 + d, 7 + d] = p_c2
            px[7 + d, 7 - d] = p_c2
        for y in range(6, 9):
            for x in range(6, 9):
                px[x, y] = (238, 255, 255, 255)
    elif el_id == "pyro":
        flames = [(7, 5), (6, 6), (7, 6), (9, 6),
                  (5, 7), (6, 7), (7, 7), (8, 7), (9, 7),
                  (5, 8), (6, 8), (7, 8), (8, 8), (9, 8), (10, 8),
                  (5, 9), (6, 9), (7, 9), (8, 9), (9, 9), (10, 9),
                  (6, 10), (7, 10), (8, 10), (9, 10)]
        for x, y in flames:
            px[x, y] = p_c2 if (x in (5, 10) or y == 10) else (p_hi if (x in (7, 8) and y in (7, 8)) else p_c1)
        px[5, 4] = p_c1
        px[10, 5] = p_c1
    elif el_id == "dendro":
        for y in range(4, 12):
            px[7, y] = p_c1
            px[8, y] = p_c2
        for x in range(4, 12):
            px[x, 6] = p_c1
            px[x, 7] = p_c2
        for d in range(1, 4):
            px[7 - d, 7 + d] = p_c1
            px[8 + d, 7 + d] = p_c2
    elif el_id == "electro":
        bolt = [(8, 4), (9, 4), (7, 5), (8, 5), (6, 6), (7, 6),
                (6, 7), (7, 7), (8, 7), (9, 7),
                (8, 8), (9, 8), (7, 9), (8, 9), (6, 10), (7, 10), (6, 11)]
        for x, y in bolt:
            px[x, y] = p_hi if y == 7 else p_c1
        for x, y in [(4, 5), (5, 4), (10, 9), (11, 8), (5, 9), (10, 5)]:
            px[x, y] = p_c2
    elif el_id == "birtho":
        for cx, cy, rad in [(6, 7, 2), (9, 9, 1), (9, 5, 1)]:
            for d in range(-rad, rad + 1):
                if 4 <= cx + d < 12:
                    px[cx + d, cy] = p_hi if d == 0 else p_c1
                if 4 <= cy + d < 12:
                    px[cx, cy + d] = p_hi if d == 0 else p_c1
        px[5, 5] = p_c2
        px[10, 7] = p_c2
    elif el_id == "deatho":
        for y in range(5, 11):
            for x in range(5, 11):
                if y == 10 and x in (5, 10):
                    continue
                px[x, y] = p_hi if (y == 6 and 6 <= x <= 9) else p_c1
        for sx, sy in [(6, 7), (9, 7), (7, 9), (8, 9)]:
            px[sx, sy] = p_c2


# ---------------------------------------------------------------------------
# 2. 基于官方模板与 NMM 倒角引擎重绘全部物品
# ---------------------------------------------------------------------------
def make_bucket_from_coolant_tpl(tpl_bucket: Image.Image, liq_c1, liq_c2) -> Image.Image:
    """直接基于现有 coolant_bucket.png 的 3D 提手金属桶底图，只重绘液面区域，100% 风格统一！"""
    im = tpl_bucket.convert("RGBA").copy()
    ramp = make_5stop_ramp(liq_c1, liq_c2)
    for y in range(16):
        for x in range(16):
            r, g, b, a = im.getpixel((x, y))
            if a == 0:
                continue
            # coolant_bucket 里亮青绿流体像素的饱和度高 (g > r + 25 and b > r + 20)
            if g > r + 25 and b > r + 15:
                lum = (0.299 * r + 0.587 * g + 0.114 * b) / 255.0
                nr, ng, nb = sample_ramp(ramp, min(1.0, lum * 1.12))
                im.putpixel((x, y), (nr, ng, nb, a))
    return im


def make_pressurized_cell(c1, c2, empty=False) -> Image.Image:
    """高精 3D 圆柱倒角耐压化工钢瓶（匹配 fuel_rod.png / steel_casing 金属拉丝质感）"""
    im = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    steel = [hex_rgb("#191F29"), hex_rgb("#354052"), hex_rgb("#68778C"), hex_rgb("#A7B6C9"), hex_rgb("#E3EDF7")]
    brass = [hex_rgb("#543A0C"), hex_rgb("#9E741E"), hex_rgb("#E3B442"), hex_rgb("#FFF0A6")]
    liq_ramp = make_5stop_ramp(c1, c2)

    # 顶部铜阀与压力帽
    for x in range(6, 10):
        im.putpixel((x, 1), (*brass[0 if x in (6, 9) else (3 if x == 7 else 2)], 255))
        im.putpixel((x, 2), (*steel[1 if x == 9 else (3 if x == 7 else 2)], 255))

    for y in range(3, 15):
        for x in range(4, 12):
            if y in (3, 14) and x in (4, 11):
                continue
            if x in (4, 11) or y in (3, 14):
                col = steel[0] if (x == 11 or y == 14) else steel[1]
            elif y in (4, 13):
                col = steel[3] if x < 8 else steel[1]
            elif 6 <= y <= 11 and 6 <= x <= 9:
                if empty:
                    col = (16, 22, 30) if x > 6 else (28, 38, 52)
                else:
                    cyl = 1.0 - abs((x - 7.0) / 2.6)
                    shade = max(0.15, min(0.98, cyl * (0.95 if y < 9 else 0.72)))
                    col = sample_ramp(liq_ramp, shade)
            else:
                cyl = 1.0 - abs((x - 6.3) / 4.4)
                col = sample_ramp(steel, max(0.15, min(0.95, cyl)))
            im.putpixel((x, y), (*col, 255))
    return im


def make_prestige_eigen_compact_frame(el_id: str, c1, c2, frame: int) -> Image.Image:
    """高精 NMM 倒角重装钛甲包壳 + 11 元素专属微缩纹章 + 柔和外光晕"""
    im = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    armor = [hex_rgb("#11161F"), hex_rgb("#263040"), hex_rgb("#4C5D73"), hex_rgb("#889BB3"), hex_rgb("#D8E6F5")]
    phase = (frame / FRAMES) * math.tau
    pulse = 0.5 + 0.5 * math.sin(phase)

    for y in range(2, 14):
        for x in range(2, 14):
            if x in (2, 13) and y in (2, 13):
                continue
            if x == 2 or y == 2:
                col = armor[3] if (x < 12 and y < 12) else armor[0]
            elif x == 13 or y == 13:
                col = armor[0]
            elif x == 3 or y == 3:
                col = armor[4] if (x < 12 and y < 12) else armor[1]
            elif x == 12 or y == 12:
                col = armor[1]
            else:
                col = sample_ramp(armor, nmm_glint((x - 7.5) + (y - 7.5)))
            im.putpixel((x, y), (*col, 255))

    # 4 角压合能量铆钉
    pin_c = (240, 245, 255) if el_id == "voido" else lerp_rgb(c1, (255, 255, 255), 0.35 * pulse)
    for rx, ry in ((3, 5), (3, 10), (12, 5), (12, 10), (5, 3), (10, 3), (5, 12), (10, 12)):
        im.putpixel((rx, ry), (*pin_c, 255))

    stamp_element_emblem(im.load(), el_id, c1, c2, pulse)
    aura_c = (160, 170, 195) if el_id == "voido" else c1
    return add_soft_aura(im, aura_c, 95, pulse)


def make_prestige_chip(c1, c2, el_id: str | None = None) -> Image.Image:
    """高精 UEG 镀金引脚集成芯片（深蓝绿基板 + NMM 金属压盖 + 专属纹章）"""
    im = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    gold = [hex_rgb("#6E4808"), hex_rgb("#B88318"), hex_rgb("#F0C445"), hex_rgb("#FFF4B8")]
    pcb = [hex_rgb("#0B1622"), hex_rgb("#162A3E"), hex_rgb("#264663")]

    for i in range(4, 12, 2):
        im.putpixel((i, 1), (*gold[3 if i < 8 else 1], 255))
        im.putpixel((i, 14), (*gold[0], 255))
        im.putpixel((1, i), (*gold[2], 255))
        im.putpixel((14, i), (*gold[1], 255))

    for y in range(2, 14):
        for x in range(2, 14):
            if x in (2, 13) or y in (2, 13):
                col = (10, 16, 24) if (x == 13 or y == 13) else (58, 76, 98)
            else:
                col = pcb[2] if (x == 3 or y == 3) else (pcb[1] if (x + y) % 2 == 0 else pcb[0])
            im.putpixel((x, y), (*col, 255))

    if el_id:
        stamp_element_emblem(im.load(), el_id, c1, c2, 0.75)
    else:
        for y in range(5, 11):
            for x in range(5, 11):
                col = c2 if (x in (5, 10) or y in (5, 10)) else lerp_rgb(c1, (255, 255, 255), 0.35 if x < 8 else 0.0)
                im.putpixel((x, y), (*col, 255))
    return im


def make_prestige_octahedron_frame(frame: int, rogue=False) -> Image.Image:
    """星钢靛蓝 NMM 镜面切面正八面体棱晶 + 柔和星辉光晕（rogue 版中央炸裂赤红电弧）"""
    im = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    phase = (frame / FRAMES) * math.tau
    pulse = 0.5 + 0.5 * math.sin(phase)
    ramp = AETHER_ALLOY_SPEC["armor"]

    for y in range(1, 15):
        for x in range(1, 15):
            dist = abs(x - 7.5) + abs(y - 7.5)
            if dist <= 6.2:
                if dist >= 5.3:
                    col = ramp[0] if (x + y > 15) else ramp[3]
                else:
                    # 四象限真实晶体折射切面
                    if y < 8 and x < 8:
                        t = 0.78 + 0.20 * pulse
                    elif y < 8 and x >= 8:
                        t = 0.56 + 0.14 * pulse
                    elif y >= 8 and x < 8:
                        t = 0.44 + 0.12 * pulse
                    else:
                        t = 0.22 + 0.10 * pulse
                    col = sample_ramp(ramp, min(0.99, t))
                im.putpixel((x, y), (*col, 255))

    # 晶棱高光中线
    for i in range(2, 14):
        im.putpixel((7, i), (*lerp_rgb(AETHER_LIGHT, (240, 246, 255), 0.5 * pulse), 255))

    if rogue:
        crack = lerp_rgb((220, 20, 62), (255, 195, 210), pulse)
        for cx, cy in [(7, 4), (7, 5), (8, 6), (7, 7), (8, 8), (6, 8), (9, 7), (7, 10)]:
            im.putpixel((cx, cy), (*crack, 255))
        return add_soft_aura(im, (255, 42, 92), 145, pulse)

    for sx, sy in [(2, 3), (13, 3), (2, 12), (13, 12)]:
        im.putpixel((sx, sy), (*lerp_rgb(AETHER_MID, (245, 250, 255), pulse), 220))
    return add_soft_aura(im, AETHER_LIGHT, 105, pulse)


def make_world_gene_seed_frame(frame: int) -> Image.Image:
    """E6 白金星耀低温培养舱 + 流动双螺旋生命火种"""
    im = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    phase = (frame / FRAMES) * math.tau
    pulse = 0.5 + 0.5 * math.sin(phase)
    plat = [hex_rgb("#262D3B"), hex_rgb("#5A6882"), hex_rgb("#B6C4DB"), hex_rgb("#EAF2FF"), hex_rgb("#F5D77F")]

    for x in range(5, 11):
        im.putpixel((x, 1), (*plat[0 if x in (5, 10) else (4 if x == 7 else 2)], 255))
        im.putpixel((x, 2), (*plat[1 if x == 10 else 3], 255))
        im.putpixel((x, 13), (*plat[1 if x == 10 else 2], 255))
        im.putpixel((x, 14), (*plat[0], 255))

    for y in range(3, 13):
        im.putpixel((4, y), (185, 232, 250, 195))
        im.putpixel((11, y), (92, 132, 162, 195))
        for x in range(5, 11):
            im.putpixel((x, y), (12, 26, 28, 225))
        ox = int(round(math.sin((y * 0.72) + phase) * 1.8))
        ax = max(5, min(10, 7 + ox))
        bx = max(5, min(10, 8 - ox))
        im.putpixel((ax, y), (*lerp_rgb((101, 255, 112), (235, 255, 240), 0.45 * pulse), 255))
        im.putpixel((bx, y), (*lerp_rgb((49, 130, 219), (145, 235, 255), 0.5), 255))

    return add_soft_aura(im, (101, 255, 112), 115, pulse)


def make_recovery_core_frame(tier: int, frame: int) -> Image.Image:
    """高精 NMM 金属倒角以太供能三件套（接口卡 → 协议矩阵 → 四翼跨维信标）"""
    im = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    phase = (frame / FRAMES) * math.tau
    pulse = 0.5 + 0.5 * math.sin(phase)
    ramp = AETHER_ALLOY_SPEC["armor"]
    gold = (245, 210, 95, 255)
    glow = (*lerp_rgb(AETHER_LIGHT, (240, 250, 255), 0.6 * pulse), 255)

    if tier == 1:
        for y in range(3, 12):
            for x in range(3, 13):
                if x in (3, 12) or y in (3, 11):
                    col = ramp[0] if (x == 12 or y == 11) else ramp[3]
                else:
                    col = sample_ramp(ramp, nmm_glint((x - 7.5) + (y - 7.5)) * 0.85)
                im.putpixel((x, y), (*col, 255))
        for x in range(5, 11):
            im.putpixel((x, 6), glow)
            im.putpixel((x, 7), (*AETHER_MID, 255))
        for x in range(4, 12, 2):
            im.putpixel((x, 12), gold)
            im.putpixel((x, 13), (155, 112, 28, 255))
    elif tier == 2:
        for y in range(1, 5):
            im.putpixel((4, y), glow if y == 1 else (*ramp[3], 255))
            im.putpixel((11, y), glow if y == 1 else (*ramp[2], 255))
        for y in range(4, 14):
            for x in range(3, 13):
                if abs(x - 7.5) + abs(y - 8.5) <= 6.2:
                    edge = (x in (3, 12) or y in (4, 13))
                    col = ramp[0] if (edge and (x > 7 or y > 9)) else (ramp[4] if edge else sample_ramp(ramp, nmm_glint((x - 7) + (y - 8))))
                    im.putpixel((x, y), (*col, 255))
        for d in range(-2, 3):
            im.putpixel((7 + d, 8), glow)
            im.putpixel((8, 8 + d), glow)
    else:
        for i in range(1, 6):
            for sx, sy in [(i, i), (15 - i, i), (i, 15 - i), (15 - i, 15 - i)]:
                im.putpixel((sx, sy), gold if i == 1 else (*ramp[3], 255))
                im.putpixel((sx, min(14, sy + 1)), (*ramp[0], 255))
        for y in range(5, 11):
            for x in range(5, 11):
                d = abs(x - 7.5) + abs(y - 7.5)
                if d <= 3.3:
                    im.putpixel((x, y), glow if d <= 1.6 else (*ramp[3], 255))
    return add_soft_aura(im, AETHER_LIGHT, 80 + tier * 25, pulse)


def make_flask_aqua_regia(frame: int) -> Image.Image:
    im = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    phase = (frame / FRAMES) * math.tau
    glass_hi = (220, 240, 255, 225)
    glass_lo = (88, 118, 148, 225)
    for y in range(1, 5):
        im.putpixel((6, y), glass_hi)
        im.putpixel((9, y), glass_lo)
    im.putpixel((5, 1), glass_hi)
    im.putpixel((10, 1), glass_lo)
    for y in range(5, 15):
        for x in range(3, 13):
            r = math.hypot(x - 7.5, y - 9.6)
            if 3.9 <= r <= 5.1:
                im.putpixel((x, y), glass_hi if x < 8 else glass_lo)
            elif r < 3.9:
                if y >= 8:
                    wave_t = 0.5 + 0.5 * math.sin(x * 0.8 + phase)
                    col = lerp_rgb((255, 48, 0), (49, 81, 219), wave_t)
                    if y == 8:
                        col = lerp_rgb(col, (255, 230, 190), 0.5)
                    im.putpixel((x, y), (*col, 245))
                else:
                    im.putpixel((x, y), (22, 30, 42, 140))
    return im


def make_warp_prism_frame(frame: int) -> Image.Image:
    im = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    phase = (frame / FRAMES) * math.tau
    pulse = 0.5 + 0.5 * math.sin(phase)
    for y in range(2, 14):
        half = (y - 1) // 2
        x0, x1 = 7 - half, 8 + half
        for x in range(x0, x1 + 1):
            edge = (x == x0 or x == x1 or y == 13)
            if edge:
                col = (255, 255, 255) if (x == x0 and y < 11) else ((173, 173, 173) if x == x1 else (72, 74, 84))
            else:
                col = (14, 14, 18) if x >= 8 else (32, 34, 42)
            im.putpixel((x, y), (*col, 255))
    # 中心纯白星光折跃核
    im.putpixel((7, 8), (255, 255, 255, 255))
    im.putpixel((8, 9), (*lerp_rgb(AETHER_LIGHT, (255, 255, 255), pulse), 255))
    return add_soft_aura(im, (220, 232, 255), 115, pulse)


def make_duality_orb_frame(frame: int) -> Image.Image:
    im = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    phase = (frame / FRAMES) * math.tau
    pulse = 0.5 + 0.5 * math.sin(phase)
    for y in range(2, 14):
        for x in range(2, 14):
            dx, dy = x - 7.5, y - 7.5
            r = math.hypot(dx, dy)
            if r <= 5.6:
                if r >= 4.7:
                    col = (28, 30, 36) if (dx + dy > 0) else (140, 155, 165)
                elif r <= 1.4:
                    col = (255, 255, 255)
                else:
                    a = math.atan2(dy, dx) + phase + r * 0.35
                    if math.sin(a) >= 0:
                        col = lerp_rgb((95, 184, 93), (101, 255, 112), 0.5 + 0.5 * pulse)
                    else:
                        col = lerp_rgb((53, 41, 34), (121, 97, 82), 0.55)
                im.putpixel((x, y), (*col, 255))
    return add_soft_aura(im, (101, 255, 112), 105, pulse)


def make_prestige_blade(el_id: str, c1, c2) -> Image.Image:
    """高精 5 阶 NMM 倒角元素魔导战刃（带护手能量宝石与金属脊线）"""
    im = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    steel = [hex_rgb("#161B24"), hex_rgb("#354052"), hex_rgb("#68788E"), hex_rgb("#B5C4D8")]
    ramp = make_5stop_ramp(c1, c2, is_void=(el_id == "voido"))

    # 剑柄与配重尾珠
    im.putpixel((1, 14), (*ramp[4], 255))
    for i in range(2, 5):
        im.putpixel((i, 15 - i), (*steel[1], 255))
        im.putpixel((i - 1, 15 - i), (*steel[0], 255))
    # 金属十字护手 + 核心宝石
    for d in range(-2, 3):
        gx, gy = 4 + d, 11 + d
        if 0 <= gx < 16 and 0 <= gy < 16:
            im.putpixel((gx, gy), (*steel[3 if d < 0 else 1], 255))
    im.putpixel((4, 11), (*ramp[4], 255))

    # 双面开刃 NMM 剑身
    for i in range(5, 15):
        bx, by = i, 15 - i
        t = (i - 5) / 9.0
        im.putpixel((bx, by), (*sample_ramp(ramp, 0.72 + 0.28 * t), 255))
        if bx - 1 >= 0:
            im.putpixel((bx - 1, by), (*sample_ramp(ramp, 0.45 + 0.35 * t), 255))
        if by + 1 < 16:
            im.putpixel((bx, by + 1), (*ramp[0], 255))
        if bx - 1 >= 0 and by - 1 >= 0 and i < 14:
            im.putpixel((bx - 1, by - 1), (*ramp[1], 255))
    im.putpixel((15, 0), (*ramp[4], 255))
    return im


def make_prestige_railbow(el_id: str, c1, c2) -> Image.Image:
    """高精暗钛电磁导轨弓弩（双金属弓臂 + 能量导轨 + 激光弦）"""
    im = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    steel = [hex_rgb("#161B24"), hex_rgb("#3A4659"), hex_rgb("#889BB3")]
    ramp = make_5stop_ramp(c1, c2, is_void=(el_id == "voido"))

    arc = [(3, 1), (2, 2), (2, 3), (3, 4), (4, 5), (5, 6), (6, 7), (7, 8),
           (8, 9), (9, 10), (10, 11), (11, 12), (12, 13), (13, 13), (14, 12)]
    for idx, (x, y) in enumerate(arc):
        im.putpixel((x, y), (*ramp[3 if idx % 2 == 0 else 2], 255))
        im.putpixel((x, min(15, y + 1)), (*steel[0 if idx % 3 == 0 else 1], 255))
    for i in range(3, 13):
        im.putpixel((3, i), (*ramp[4], 165))
        im.putpixel((i, 12), (*ramp[4], 165))
    for i in range(3, 14):
        im.putpixel((i, 15 - i), (*ramp[4 if i > 9 else 3], 255))
    im.putpixel((14, 1), (*ramp[4], 255))
    return im


def make_prestige_artifact(el_id: str, c1, c2) -> Image.Image:
    """高精悬浮外环星仪法器（暗钛外环 + 11 元素专属纹章核心）"""
    im = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    steel = [hex_rgb("#161B24"), hex_rgb("#3C485C"), hex_rgb("#96A8BF")]
    ramp = make_5stop_ramp(c1, c2, is_void=(el_id == "voido"))

    for y in range(1, 15):
        for x in range(1, 15):
            r = math.hypot(x - 7.5, y - 7.5)
            if 4.7 <= r <= 6.2:
                if r >= 5.7:
                    col = steel[0] if (x + y > 15) else steel[2]
                else:
                    col = ramp[3] if ((x + y) % 3 == 0) else steel[1]
                im.putpixel((x, y), (*col, 255))
    stamp_element_emblem(im.load(), el_id, c1, c2, 0.85)
    return im


def make_annihilation_sword_frame(frame: int) -> Image.Image:
    """严格对齐 annihilation_ingot / annihilation_alloy_ingot 视觉基因的超模冠名《湮灭之剑》"""
    im = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    phase = (frame / FRAMES) * math.tau
    pulse = 0.5 + 0.5 * math.sin(phase)
    armor = SINGULARITY_STAB_SPEC["armor"]
    crimson = lerp_rgb((220, 20, 72), (255, 92, 168), pulse)
    cyan = lerp_rgb((82, 238, 255), (242, 255, 255), pulse)

    # 暗钛剑柄 + 奇点护手
    im.putpixel((1, 14), (*cyan, 255))
    for i in range(2, 5):
        im.putpixel((i, 15 - i), (*armor[1], 255))
        im.putpixel((i - 1, 15 - i), (*armor[0], 255))
    for dx in range(-2, 3):
        for dy in range(-2, 3):
            if abs(dx) + abs(dy) <= 2:
                col = cyan if (dx == 0 and dy == 0) else (crimson if abs(dx) + abs(dy) == 1 else armor[2])
                im.putpixel((4 + dx, 11 + dy), (*col, 255))

    # 重装双脊裂空宽刃：暗钛装甲包裹流动绯红+星青奇点裂隙
    for i in range(5, 15):
        bx, by = i, 15 - i
        surge = 0.5 + 0.5 * math.sin(i * 0.8 - phase * 2.0)
        core_col = lerp_rgb(crimson, cyan, surge)
        im.putpixel((bx, by), (*core_col, 255))
        if bx - 1 >= 0:
            im.putpixel((bx - 1, by), (*armor[3 if surge > 0.6 else 1], 255))
        if by + 1 < 16:
            im.putpixel((bx, by + 1), (*armor[0], 255))
        if bx - 1 >= 0 and by - 1 >= 0 and i < 14:
            im.putpixel((bx - 1, by - 1), (*armor[0], 255))
    im.putpixel((15, 0), (255, 255, 255, 255))
    return add_soft_aura(im, (232, 38, 128), 145, pulse)


def make_annihilation_armor_frame(slot_k: str, frame: int) -> Image.Image:
    """高精 NMM 重装暗钛 + 绯红/星青奇点裂隙《湮灭神装》图标"""
    im = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    phase = (frame / FRAMES) * math.tau
    pulse = 0.5 + 0.5 * math.sin(phase)
    armor = SINGULARITY_STAB_SPEC["armor"]
    crimson = (*lerp_rgb((215, 24, 78), (255, 110, 170), pulse), 255)
    cyan = (*lerp_rgb((82, 238, 255), (240, 255, 255), pulse), 255)

    def paint_mask(mask, visor_pts, trim_pts):
        for (x, y) in mask:
            edge = any((x + dx, y + dy) not in mask for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
            if (x, y) in visor_pts:
                im.putpixel((x, y), cyan)
            elif (x, y) in trim_pts:
                im.putpixel((x, y), crimson)
            elif edge:
                im.putpixel((x, y), (*armor[0 if (x + y > 15) else 2], 255))
            else:
                im.putpixel((x, y), (*sample_ramp(armor, nmm_glint((x - 7) + (y - 7)) * 0.82), 255))

    mask, vis, trm = set(), set(), set()
    if slot_k == "helmet":
        for y in range(2, 13):
            for x in range(3, 13):
                if y > 9 and 5 <= x <= 10:
                    continue
                mask.add((x, y))
                if y in (6, 7) and 5 <= x <= 10:
                    vis.add((x, y))
                elif y == 4 and 4 <= x <= 11:
                    trm.add((x, y))
    elif slot_k == "chestplate":
        for y in range(2, 14):
            for x in range(2, 14):
                if (y < 5 and 6 <= x <= 9) or (y > 8 and (x < 4 or x > 11)):
                    continue
                mask.add((x, y))
                if 7 <= x <= 8 and 6 <= y <= 8:
                    vis.add((x, y))
                elif (x in (5, 10) and 5 <= y <= 11):
                    trm.add((x, y))
    elif slot_k == "leggings":
        for y in range(2, 14):
            for x in range(3, 13):
                if y >= 6 and 7 <= x <= 8:
                    continue
                mask.add((x, y))
                if y == 3 and 4 <= x <= 11:
                    trm.add((x, y))
                elif y == 9 and x in (5, 10):
                    vis.add((x, y))
    else:
        for y in range(6, 14):
            for x in range(2, 14):
                if 7 <= x <= 8 or (y < 10 and x in (2, 13)):
                    continue
                mask.add((x, y))
                if y == 12:
                    trm.add((x, y))
                elif y == 8 and x in (4, 5, 10, 11):
                    vis.add((x, y))
    paint_mask(mask, vis, trm)
    return add_soft_aura(im, (225, 32, 118), 110, pulse)


# ---------------------------------------------------------------------------
# 3. 15 台新机器方块（100% 沿用官方 _ueg_chassis_base 暗钛机壳 + 时代灯珠 + 专属机械视窗！）
# ---------------------------------------------------------------------------
def make_brushed_panel_side_top(accent: tuple, is_top=False) -> Image.Image:
    """与 reactor_casing / Mk.1~Mk.5 同源的暗钢拉丝机身侧面与顶面"""
    im = Image.new("RGBA", (16, 16), (0, 0, 0, 255))
    r_ramp = [hex_rgb("#141820"), hex_rgb("#222A36"), hex_rgb("#313B4A"), hex_rgb("#4B596E"), hex_rgb("#72849C")]
    for y in range(16):
        for x in range(16):
            if x == 0 or y == 0:
                c = r_ramp[3] if (x < 15 and y < 15) else r_ramp[0]
            elif x == 15 or y == 15:
                c = r_ramp[0]
            elif x in (1, 14) or y in (1, 14):
                c = r_ramp[2]
            else:
                c = r_ramp[2] if (y % 4 == 0) else r_ramp[1]
            im.putpixel((x, y), (*c, 255))
    for rx, ry in ((2, 2), (13, 2), (2, 13), (13, 13)):
        im.putpixel((rx, ry), (*r_ramp[0], 255))
    if is_top:
        # 顶面散热栅与能源端口
        for y in range(5, 11):
            for x in range(5, 11):
                if y % 2 == 1:
                    im.putpixel((x, y), (12, 16, 22, 255))
        for rx, ry in ((4, 4), (11, 4), (4, 11), (11, 11)):
            im.putpixel((rx, ry), (*accent, 255))
    else:
        for x in range(4, 12):
            im.putpixel((x, 8), (*lerp_rgb(r_ramp[1], accent, 0.55), 255))
    return im


def make_unified_machine_front(machine_id: str, tier: int, lit: bool) -> Image.Image:
    """100% 复用官方 _ueg_chassis_base，与 Crusher/Alloy Smelter Mk.1~Mk.5 并排毫无违和感！"""
    accent, accent_hi = E6_ACCENT if tier == 6 else TIER_ACCENTS[tier]
    if not lit:
        acc_draw = lerp_rgb(accent, (32, 38, 48), 0.55)
        hi_draw = lerp_rgb(accent_hi, (48, 56, 68), 0.45)
    else:
        acc_draw, hi_draw = accent, accent_hi

    # E6 用全宽白金星耀冠灯 (tier=0 -> 4px 中央灯条，我们额外拉宽为 6px 铂金皇冠条！)
    img = _ueg_chassis_base(acc_draw, hi_draw, tier=(0 if tier == 6 else tier))
    if tier == 6:
        for tx in range(5, 11):
            img.putpixel((tx, 2), (*(hi_draw if tx in (7, 8) else acc_draw), 255))

    steel_hi = (162, 176, 194, 255)
    steel_mid = (96, 110, 126, 255)
    acc = (*acc_draw, 255)
    hi = (*hi_draw, 255)

    # 在标准深陷视窗 (x=4..11, y=5..11) 内绘制与 Mk.1~5 工艺语言一致的机械图标
    if machine_id == "industrial_electrolyzer":
        # 双极电解板 + 气泡流
        for y in range(5, 12):
            img.putpixel((5, y), steel_hi)
            img.putpixel((10, y), steel_mid)
        for bx, by in ((7, 6), (8, 8), (7, 10), (8, 5)):
            img.putpixel((bx, by), hi if by % 2 == 0 else acc)
    elif machine_id == "chemical_leaching_reactor":
        # 耐酸釜体 + 沸腾酸液面
        for x in range(5, 11):
            img.putpixel((x, 11), steel_mid)
            img.putpixel((x, 10), acc)
            img.putpixel((x, 9), hi if x % 2 == 0 else acc)
        for y in range(6, 11):
            img.putpixel((5, y), steel_hi)
            img.putpixel((10, y), steel_mid)
        img.putpixel((7, 7), hi)
        img.putpixel((8, 6), acc)
    elif machine_id == "element_purifier":
        # 8 柱微缩彩色实时丰度光谱条
        cols = [(255, 48, 0), (200, 255, 253), (49, 81, 219), (222, 0, 255),
                (178, 255, 234), (255, 222, 0), (101, 255, 112), (255, 255, 255)]
        for idx, mc in enumerate(cols):
            bx = 4 + idx
            bh = 2 + (idx * 3 + 1) % 5
            c = mc if lit else lerp_rgb(mc, (24, 30, 38), 0.6)
            for y in range(12 - bh, 12):
                img.putpixel((bx, y), (*c, 255))
    elif machine_id == "mixer_settler_bank":
        # 三级串级橙青分相萃取箱
        for sx in (5, 7, 9):
            for y in range(6, 11):
                c = (255, 152, 48) if y < 9 else (65, 195, 120)
                img.putpixel((sx, y), (*(c if lit else lerp_rgb(c, (24, 30, 38), 0.55)), 255))
    elif machine_id == "cryogenic_distillation_column":
        # 林德高低双冷塔
        for y in range(5, 12):
            img.putpixel((5, y), steel_hi if y in (5, 11) else (200, 255, 253, 255))
            img.putpixel((6, y), steel_mid if y in (5, 11) else (151, 191, 196, 255))
            if y >= 7:
                img.putpixel((9, y), steel_hi if y in (7, 11) else acc)
                img.putpixel((10, y), steel_mid if y in (7, 11) else hi)
    elif machine_id == "czochralski_puller":
        # 提拉单晶柱 + 底部加热坩埚
        for y in range(5, 10):
            img.putpixel((7, y), (255, 255, 255, 255) if lit else steel_hi)
            img.putpixel((8, y), (205, 212, 225, 255) if lit else steel_mid)
        for x in range(5, 11):
            img.putpixel((x, 10), acc)
            img.putpixel((x, 11), steel_mid)
    elif machine_id == "supercritical_lyophilizer":
        # -80C 冻干霜花与生机叶核
        for i in range(5, 11):
            img.putpixel((7, i), (200, 255, 253, 255) if lit else steel_mid)
            img.putpixel((i, 8), (200, 255, 253, 255) if lit else steel_mid)
        for cx, cy in ((7, 8), (8, 8), (7, 7), (8, 9)):
            img.putpixel((cx, cy), (101, 255, 112, 255) if lit else acc)
    elif machine_id == "hip_element_compressor":
        # 四向热等静压冲压头压合中心压块
        for x in range(5, 11):
            img.putpixel((x, 5), steel_hi)
            img.putpixel((x, 11), steel_mid)
        for y in range(6, 11):
            img.putpixel((4, y), steel_mid)
            img.putpixel((11, y), steel_mid)
        for cy in (7, 8, 9):
            for cx in (6, 7, 8, 9):
                img.putpixel((cx, cy), hi if (cx in (7, 8) and cy == 8) else acc)
    elif machine_id == "aether_phase_reactor":
        # 潘宁磁阱 + 星钢靛蓝八面体核
        for y in range(5, 12):
            for x in range(4, 12):
                d = abs(x - 7.5) + abs(y - 8.0)
                if d <= 2.6:
                    img.putpixel((x, y), (*(AETHER_LIGHT if lit else AETHER_DARK), 255))
                elif 3.3 <= d <= 4.1:
                    img.putpixel((x, y), acc)
    elif machine_id == "matter_compressor":
        # 四角向心重子压缩箭头
        for px, py in ((5, 6), (6, 7), (10, 6), (9, 7), (5, 10), (6, 9), (10, 10), (9, 9)):
            img.putpixel((px, py), steel_hi)
        for cx, cy in ((7, 8), (8, 8)):
            img.putpixel((cx, cy), hi)
    elif machine_id == "antimatter_collector":
        # 向上开口天顶抛物线磁捕集天线
        for px, py in ((5, 6), (6, 7), (7, 8), (8, 8), (9, 7), (10, 6), (7, 9), (8, 9), (7, 10), (8, 10)):
            img.putpixel((px, py), steel_hi if py <= 8 else steel_mid)
        img.putpixel((7, 6), hi)
        img.putpixel((8, 6), acc)
    elif machine_id == "annihilation_chamber":
        # 左右对撞束 + 中心奇点爆闪
        for x in (4, 5, 6):
            img.putpixel((x, 8), (76, 230, 255, 255) if lit else steel_mid)
        for x in (9, 10, 11):
            img.putpixel((x, 8), (222, 0, 255, 255) if lit else steel_mid)
        for cx, cy in ((7, 8), (8, 8), (7, 7), (8, 9)):
            img.putpixel((cx, cy), (255, 255, 255, 255) if (cx == 7 and cy == 8) else hi)
    elif machine_id == "singularity_press":
        # 漆黑奇点事件视界 + 绯红吸积光环
        for y in range(5, 12):
            for x in range(4, 12):
                r = math.hypot(x - 7.5, y - 8.0)
                if 2.1 <= r <= 3.1:
                    img.putpixel((x, y), hi if y < 8 else acc)
                elif r < 2.1:
                    img.putpixel((x, y), (4, 4, 6, 255))
    elif machine_id == "void_creation_furnace":
        # E6 白金星耀空元星门（铂金圣白 + 香槟金双环）
        for y in range(5, 12):
            for x in range(4, 12):
                r = math.hypot(x - 7.5, y - 8.0)
                if 2.2 <= r <= 3.2:
                    img.putpixel((x, y), acc if (x + y) % 2 == 0 else hi)
                elif r < 1.3:
                    img.putpixel((x, y), (92, 242, 214, 255) if lit else steel_hi)
    elif machine_id == "world_gene_bank":
        # E6 白金穹顶 + 生命嫩绿基因十字
        for d in range(-2, 3):
            img.putpixel((7 + d, 8), (101, 255, 112, 255) if lit else steel_mid)
            img.putpixel((8 + d, 8), (101, 255, 112, 255) if lit else steel_mid)
            img.putpixel((7, 8 + d), (101, 255, 112, 255) if lit else steel_mid)
            img.putpixel((8, 8 + d), (101, 255, 112, 255) if lit else steel_mid)
        img.putpixel((7, 8), hi)
        img.putpixel((8, 8), acc)

    return img


def make_sanctum_monolith(el_id: str, c1, c2) -> Image.Image:
    """与 reactor_casing 同源的重装做旧联邦谐振锚点方块"""
    im = make_brushed_panel_side_top((235, 240, 250) if el_id == "voido" else c1, is_top=False)
    stamp_element_emblem(im.load(), el_id, c1, c2, 0.9)
    return im


def make_infinite_aether_block() -> Image.Image:
    """与现有 infinite_coolant.png 100% 同构的无限液态以太源方块"""
    img = _ueg_chassis_base(AETHER_MID, AETHER_LIGHT, tier=0)
    for y in range(5, 12):
        for x in range(4, 12):
            d = abs((x - 7.5) + (y - 8.0))
            if d < 1.5:
                col = (232, 240, 255)
            elif d < 3.0:
                col = AETHER_LIGHT
            else:
                col = AETHER_DARK
            img.putpixel((x, y), (*col, 255))
    return img


def make_magnetic_ring_block() -> Image.Image:
    im = make_brushed_panel_side_top(hex_rgb("#29D3FF"), is_top=False)
    for y in range(3, 13):
        for x in range(3, 13):
            r = math.hypot(x - 7.5, y - 7.5)
            if 3.2 <= r <= 4.7:
                c = hex_rgb("#C8FFFD") if (x + y) % 3 == 0 else hex_rgb("#29D3FF")
                im.putpixel((x, y), (*c, 255))
            elif r < 2.2:
                im.putpixel((x, y), (10, 14, 22, 255))
    return im


def write_item_model(item_id: str, parent="minecraft:item/generated"):
    model_path = GEN_ASSETS / "models" / "item" / f"{item_id}.json"
    if parent == "minecraft:item/template_spawn_egg":
        write_json(model_path, {"parent": parent})
    else:
        write_json(model_path, {
            "parent": parent,
            "textures": {"layer0": f"annihilation:item/{item_id}"}
        })


def write_simple_cube_block(block_id: str):
    write_json(GEN_ASSETS / "models" / "block" / f"{block_id}.json", {
        "parent": "minecraft:block/cube_all",
        "textures": {"all": f"annihilation:block/{block_id}"}
    })
    write_json(GEN_ASSETS / "blockstates" / f"{block_id}.json", {
        "variants": {"": {"model": f"annihilation:block/{block_id}"}}
    })
    write_json(GEN_ASSETS / "models" / "item" / f"{block_id}.json", {
        "parent": f"annihilation:block/{block_id}"
    })


def write_machine_block_textures(machine_id: str, tier: int):
    btex = RES_ASSETS / "textures" / "block"
    accent, _ = E6_ACCENT if tier == 6 else TIER_ACCENTS[tier]
    save_png(btex / f"{machine_id}_side.png", make_brushed_panel_side_top(accent, is_top=False))
    save_png(btex / f"{machine_id}_top.png", make_brushed_panel_side_top(accent, is_top=True))
    save_png(btex / f"{machine_id}_front.png", make_unified_machine_front(machine_id, tier, lit=False))
    save_png(btex / f"{machine_id}_front_lit.png", make_unified_machine_front(machine_id, tier, lit=True))


def main():
    itex = RES_ASSETS / "textures" / "item"
    btex = RES_ASSETS / "textures" / "block"
    ensure_dir(itex)
    ensure_dir(btex)

    # 加载本仓库官方 Jappa 模板（绝不修改原模板）
    tpl_dust = Image.open(itex / "iron_dust.png").convert("RGBA")
    tpl_gear = Image.open(itex / "steel_gear.png").convert("RGBA")
    tpl_bucket = Image.open(itex / "coolant_bucket.png").convert("RGBA")

    # 1) 4 化工流体桶（100% 复用 coolant_bucket 3D 金属桶底图！）
    for bid, c1, c2 in [
        ("liquid_aether_bucket", AETHER_MID, AETHER_DARK),
        ("sulfuric_acid_bucket", (198, 224, 52), (120, 145, 18)),
        ("hydrofluoric_acid_bucket", (145, 248, 232), (65, 165, 155)),
        ("p507_extractant_bucket", (255, 152, 48), (165, 78, 12)),
    ]:
        save_png(itex / f"{bid}.png", make_bucket_from_coolant_tpl(tpl_bucket, c1, c2))

    # 2) 11 耐压化工钢瓶
    for cid, c1, c2, is_empty in [
        ("empty_gas_cell", (40, 50, 62), (20, 26, 34), True),
        ("pressurized_h2_cell", (90, 195, 255), (35, 110, 190), False),
        ("pressurized_o2_cell", (49, 105, 225), (16, 47, 150), False),
        ("hcl_acid_cell", (155, 235, 110), (72, 145, 42), False),
        ("sulfuric_acid_cell", (205, 225, 55), (118, 138, 18), False),
        ("ahf_acid_cell", (151, 225, 220), (68, 145, 148), False),
        ("p507_extractant_cell", (245, 145, 45), (145, 68, 12), False),
        ("deuterium_cell", (55, 200, 255), (22, 112, 175), False),
        ("tritium_cell", (101, 255, 112), (45, 145, 55), False),
        ("uf6_gas_cell", (145, 240, 65), (55, 135, 22), False),
        ("trichlorosilane_cell", (180, 205, 230), (96, 118, 145), False),
    ]:
        save_png(itex / f"{cid}.png", make_pressurized_cell(c1, c2, empty=is_empty))

    # 3) 试剂、盐硫、尾渣、硅晶圆（全走 Jappa iron_dust / NMM 模板！）
    save_png(itex / "brine_salt.png", remap_template(tpl_dust, make_5stop_ramp((232, 238, 245), (170, 182, 198))))
    save_png(itex / "sulfur_dust.png", remap_template(tpl_dust, make_5stop_ramp((235, 212, 42), (145, 120, 10))))
    save_png(itex / "caustic_soda.png", remap_template(tpl_dust, make_5stop_ramp((215, 236, 248), (135, 165, 185))))
    save_png(itex / "gypsum_slag.png", remap_template(tpl_dust, make_5stop_ramp((175, 178, 168), (105, 108, 98))))
    save_png(itex / "polymorphic_tailings.png", remap_template(tpl_dust, make_5stop_ramp((125, 110, 138), (58, 48, 68))))
    save_png(itex / "carbon_ash_slag.png", remap_template(tpl_dust, make_5stop_ramp((62, 58, 66), (22, 20, 24))))
    save_png(itex / "zeolite_sieve_empty.png", make_prestige_chip((135, 195, 235), (65, 115, 155)))
    save_png(itex / "raw_silicon_boule.png", render_prestige_ingot_frame({
        "armor": [hex_rgb("#1A222E"), hex_rgb("#39485E"), hex_rgb("#6F85A3"), hex_rgb("#B5C8E0"), hex_rgb("#EFF6FF")],
        "energy_lo": hex_rgb("#486282"), "energy_mid": hex_rgb("#9EC2E8"), "energy_hi": hex_rgb("#FFFFFF"),
        "aura": hex_rgb("#6888B0"), "aura_alpha": 40, "fx": "eclipse"
    }, 0))
    save_png(itex / "silicon_wafer.png", make_prestige_artifact("optico", (145, 185, 225), (65, 95, 135)))
    save_png(itex / "etched_phase_wafer.png", make_prestige_artifact("optico", AETHER_LIGHT, AETHER_DARK))
    save_png(itex / "phase_circuit.png", make_prestige_chip(AETHER_LIGHT, AETHER_DARK))

    # 4) 6 种双元素工业母材（全部走官方 NMM 16 帧动态渲染引擎！）
    st, ft = make_strip(lambda f: render_prestige_coil_frame(SUPERCOND_COIL_SPEC, f))
    save_png(itex / "superconducting_coil.png", st, animated_frametime=ft)
    st, ft = make_strip(make_flask_aqua_regia)
    save_png(itex / "aqua_regia_etchant.png", st, animated_frametime=ft)
    st, ft = make_strip(lambda f: render_prestige_plate_frame(STELLAR_WALL_SPEC, f))
    save_png(itex / "stellar_first_wall.png", st, animated_frametime=ft)
    st, ft = make_strip(lambda f: render_prestige_casing_frame(BARYON_LINING_SPEC, f))
    save_png(itex / "baryon_confinement_lining.png", st, animated_frametime=ft)
    st, ft = make_strip(make_warp_prism_frame)
    save_png(itex / "warp_prism.png", st, animated_frametime=ft)
    st, ft = make_strip(make_duality_orb_frame)
    save_png(itex / "duality_catalyst.png", st, animated_frametime=ft)

    # 5) 以太金属套（直接复用 generate_prestige_alloys.py 全套高逼格 16 帧 NMM 引擎！）
    save_png(itex / "phase_engine_scrap.png", make_prestige_chip(AETHER_MID, AETHER_DARK))
    st, ft = make_strip(lambda f: render_prestige_dust_frame(AETHER_ALLOY_SPEC, f, tpl_dust))
    save_png(itex / "aether_dust.png", st, animated_frametime=ft)
    st, ft = make_strip(lambda f: render_prestige_ingot_frame(AETHER_ALLOY_SPEC, f))
    save_png(itex / "aether_ingot.png", st, animated_frametime=ft)
    st, ft = make_strip(lambda f: render_prestige_plate_frame(AETHER_ALLOY_SPEC, f))
    save_png(itex / "aether_plate.png", st, animated_frametime=ft)
    st, ft = make_strip(lambda f: render_prestige_gear_frame(AETHER_ALLOY_SPEC, f, tpl_gear))
    save_png(itex / "aether_gear.png", st, animated_frametime=ft)
    st, ft = make_strip(lambda f: render_prestige_coil_frame(AETHER_ALLOY_SPEC, f))
    save_png(itex / "aether_coil.png", st, animated_frametime=ft)
    st, ft = make_strip(lambda f: make_prestige_octahedron_frame(f, rogue=True))
    save_png(itex / "rogue_phase_core.png", st, animated_frametime=ft)
    st, ft = make_strip(make_world_gene_seed_frame)
    save_png(itex / "world_gene_seed.png", st, animated_frametime=ft)

    for lid, col in [
        ("ueg_lore_chip_1", (255, 222, 0)),
        ("ueg_lore_chip_2", (255, 48, 0)),
        ("ueg_lore_chip_3", (49, 81, 219)),
        ("ueg_lore_chip_4", AETHER_LIGHT),
    ]:
        save_png(itex / f"{lid}.png", make_prestige_chip(col, (240, 245, 255)))

    # 6) 11 本征元素全套（Jappa 矿粉模板 + NMM 重装压块 + 镀金芯片 + 谐振锚点 + NMM 33 神兵）
    for el_id, _, _, _, c1, c2 in ELEMENTS:
        is_void = (el_id == "voido")
        crude_ramp = make_5stop_ramp(lerp_rgb(c1, (90, 90, 98), 0.35), c2, is_void=is_void)
        ref_ramp = make_5stop_ramp(c1, c2, is_void=is_void)

        save_png(itex / f"{el_id}_crude_concentrate.png", remap_template(tpl_dust, crude_ramp))
        if el_id in ("pyro", "electro", "geo"):
            save_png(itex / f"{el_id}_leach_liquor.png", make_pressurized_cell(c1, c2, empty=False))
        save_png(itex / f"{el_id}_refined_dust.png", remap_template(tpl_dust, ref_ramp, spark=((255, 255, 255) if is_void else None), spark_seed=hash(el_id)))

        st, ft = make_strip(lambda f, eid=el_id, a=c1, b=c2: make_prestige_eigen_compact_frame(eid, a, b, f))
        save_png(itex / f"{el_id}_compact.png", st, animated_frametime=ft)
        save_png(itex / f"{el_id}_mastery_chip.png", make_prestige_chip(c1, c2, el_id=el_id))
        save_png(btex / f"sanctum_core_{el_id}.png", make_sanctum_monolith(el_id, c1, c2))

        save_png(itex / f"{el_id}_blade.png", make_prestige_blade(el_id, c1, c2))
        save_png(itex / f"{el_id}_railbow.png", make_prestige_railbow(el_id, c1, c2))
        save_png(itex / f"{el_id}_artifact.png", make_prestige_artifact(el_id, c1, c2))

    # 7) 以太供能三件套 + 超模《湮灭之剑》与四件套神装
    for cid, tier in [
        ("energy_recovery_interface", 1),
        ("energy_recovery_protocol", 2),
        ("energy_recovery_transmission", 3),
    ]:
        st, ft = make_strip(lambda f, t=tier: make_recovery_core_frame(t, f))
        save_png(itex / f"{cid}.png", st, animated_frametime=ft)

    st, ft = make_strip(make_annihilation_sword_frame)
    save_png(itex / "annihilation_sword.png", st, animated_frametime=ft)

    for slot_k in ("helmet", "chestplate", "leggings", "boots"):
        st, ft = make_strip(lambda f, k=slot_k: make_annihilation_armor_frame(k, f))
        save_png(itex / f"annihilation_{slot_k}.png", st, animated_frametime=ft)

    # 8) 5 个功能结构方块 + 15 台官方 _ueg_chassis_base 机器方块！
    st, ft = make_strip(lambda f: render_prestige_casing_frame(AETHER_ALLOY_SPEC, f))
    save_png(btex / "aether_crystal_block.png", st, animated_frametime=ft)
    save_png(btex / "magnetic_confinement_ring.png", make_magnetic_ring_block())
    st, ft = make_strip(lambda f: render_prestige_casing_frame(SINGULARITY_STAB_SPEC, f))
    save_png(btex / "singularity_stabilizer.png", st, animated_frametime=ft)
    save_png(btex / "infinite_aether.png", make_infinite_aether_block())
    st, ft = make_strip(lambda f: make_prestige_eigen_compact_frame("voido", (16, 16, 18), (49, 49, 54), f))
    save_png(btex / "aether_altar_core.png", st, animated_frametime=ft)

    for mid, _, _, tier in MACHINES:
        write_machine_block_textures(mid, tier)

    print("Upgraded ALL 135 items & 35 blocks to official Jappa/NMM/UEG-chassis visual standard (with dedicated E6 Platinum-Gold tier)!")


if __name__ == "__main__":
    main()
