#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
《湮灭物质 Annihilation》×《以太纪元 Aether Era》全量原创资产、UEG 界面、配方、世界生成与进度树生成器（v5.1 精确 12 宫格原设色板 & 全差异化工业剪影版）。
"""

import json
import math
import os
import shutil
import struct
import subprocess
import tempfile
import wave
from pathlib import Path
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
RES_ASSETS = ROOT / "src" / "main" / "resources" / "assets" / "annihilation"
RES_DATA = ROOT / "src" / "main" / "resources" / "data" / "annihilation"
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

# 以太（第 12 格：冷调星钢靛蓝八面体）
AETHER_MID = (99, 104, 143)    # #63688F
AETHER_DARK = (68, 72, 116)    # #444874
AETHER_LIGHT = (136, 145, 175) # #8891AF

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

MACHINES = [
    ("industrial_electrolyzer", "工业氯碱与炼铝电解槽", "Industrial Chlor-Alkali & Hall Electrolyzer", (49, 130, 219)),
    ("chemical_leaching_reactor", "衬铅湿法酸浸与氟化釜", "Lead-Lined Acid Leaching & Fluorination Reactor", (185, 220, 40)),
    ("element_purifier", "EP 环境多相捕集塔", "Element Purifier (EP Spectrum Tower)", (178, 255, 234)),
    ("mixer_settler_bank", "P507 逆流串级萃取箱", "P507 Counter-Current Mixer-Settler Bank", (245, 145, 35)),
    ("cryogenic_distillation_column", "林德双塔深冷精馏塔", "Linde Cryogenic Distillation Column (ASU)", (200, 255, 253)),
    ("czochralski_puller", "柴氏悬浮区熔单晶炉", "Czochralski Single-Crystal Puller", (245, 245, 250)),
    ("supercritical_lyophilizer", "超临界萃取与真空冻干机", "Supercritical CO2 & Vacuum Lyophilizer", (65, 135, 42)),
    ("hip_element_compressor", "EC 热等静压烧结机", "Element Compressor (HIP Sintering Press)", (255, 210, 40)),
    ("aether_phase_reactor", "以太相位虹吸与潘宁阱", "Aether Phase Siphon & Penning Trap", AETHER_LIGHT),
    ("matter_compressor", "重子物质压缩机", "Baryonic Matter Compressor", (130, 155, 190)),
    ("antimatter_collector", "高空反物质捕集器", "High-Altitude Antimatter Collector", (222, 0, 255)),
    ("annihilation_chamber", "正反物质湮灭反应腔", "Matter-Antimatter Annihilation Chamber", (255, 48, 70)),
    ("singularity_press", "视界奇点压制机", "Event Horizon Singularity Press", (32, 32, 38)),
    ("void_creation_furnace", "空元造物炉", "Void Creation Furnace", (240, 240, 255)),
    ("world_gene_bank", "世界基因库复苏终端", "World Gene Bank Terminal", (101, 255, 112)),
]


def ensure_dir(p: Path):
    p.mkdir(parents=True, exist_ok=True)


def write_json(path: Path, obj):
    ensure_dir(path.parent)
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def clamp(v):
    return max(0, min(255, int(round(v))))


def mix(c1, c2, t):
    return (
        clamp(c1[0] * (1 - t) + c2[0] * t),
        clamp(c1[1] * (1 - t) + c2[1] * t),
        clamp(c1[2] * (1 - t) + c2[2] * t),
    )


def save_png(path: Path, img: Image.Image, animated_frametime: int = 0):
    ensure_dir(path.parent)
    img.save(path, "PNG")
    if animated_frametime > 0:
        mcmeta = path.with_name(path.name + ".mcmeta")
        write_json(mcmeta, {"animation": {"frametime": animated_frametime, "interpolate": True}})


def make_animated_strip(base_fn, frametime=2):
    strip = Image.new("RGBA", (16, 16 * 16), (0, 0, 0, 0))
    for f in range(16):
        phase = f / 16.0
        frame = base_fn(phase)
        strip.paste(frame, (0, f * 16))
    return strip, frametime


# ---------------------------------------------------------------------------
# 1. 11 本征元素微缩纹章绘制（嵌入 8×8 中心视窗 x=4..11, y=4..11）
# ---------------------------------------------------------------------------
def stamp_element_emblem(px, el_id: str, c1, c2, pulse=0.5):
    p_hi = (*mix(c1, (255, 255, 255), 0.25 * pulse), 255)
    p_c1 = (*c1, 255)
    p_c2 = (*c2, 255)

    # 先铺底衬
    bg = (12, 14, 18, 255) if el_id != "voido" else (28, 28, 34, 255)
    for y in range(4, 12):
        for x in range(4, 12):
            px[x, y] = bg

    if el_id == "voido":
        # 墨黑八角轮 + 四极纯白星点
        for y in range(4, 12):
            for x in range(4, 12):
                d = abs(x - 7.5) + abs(y - 7.5)
                if d <= 4.5:
                    px[x, y] = (16, 16, 18, 255)
                if 2.4 <= d <= 3.6:
                    px[x, y] = (54, 54, 60, 255)
        white = (255, 255, 255, 255) if pulse > 0.2 else (210, 210, 220, 255)
        for sx, sy in [(7, 5), (8, 5), (7, 10), (8, 10), (5, 7), (5, 8), (10, 7), (10, 8)]:
            px[sx, sy] = white

    elif el_id == "hydro":
        # 皇家群青双水滴 + 底波纹
        drops = [(6, 5), (5, 6), (6, 6), (5, 7), (6, 7), (7, 7), (5, 8), (6, 8),
                 (9, 5), (9, 6), (10, 6), (8, 7), (9, 7), (10, 7), (9, 8), (10, 8)]
        for x, y in drops:
            px[x, y] = p_hi if y == 5 else p_c1
        for x in range(4, 12):
            px[x, 10] = p_c1 if x % 2 == 0 else p_c2
            px[x, 11] = p_c2

    elif el_id == "anemo":
        # 四叶薄荷青风轮
        blades = [(7, 7), (8, 7), (7, 8), (8, 8),
                  (5, 4), (6, 4), (6, 5), (7, 6),
                  (10, 5), (11, 5), (10, 6), (9, 7),
                  (9, 10), (10, 11), (9, 11), (8, 9),
                  (4, 9), (4, 10), (5, 10), (6, 8)]
        for x, y in blades:
            px[x, y] = p_c1 if (x + y) % 2 == 0 else p_c2

    elif el_id == "geo":
        # 明金黄 + 橄榄暗金方正回纹“地”构型
        for x in range(4, 12):
            px[x, 4] = p_c2
            px[x, 11] = p_c1
        for y in range(4, 12):
            px[5, y] = p_c1
            px[8, y] = p_c1
            px[11, y] = p_c2
        px[4, 6] = p_c1
        px[6, 6] = p_c1
        px[9, 6] = p_c1
        px[10, 6] = p_c1
        px[9, 9] = p_c2

    elif el_id == "optico":
        # 纯白耀核 + 银灰十字光栅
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
        # 霜白青 + 灰青八向冰晶雪花
        for i in range(4, 12):
            px[7, i] = p_c1
            px[i, 7] = p_c1
        for d in range(-3, 4):
            px[7 + d, 7 + d] = p_c2
            px[7 + d, 7 - d] = p_c2
        for y in range(6, 9):
            for x in range(6, 9):
                px[x, y] = (235, 255, 255, 255)

    elif el_id == "pyro":
        # 朱红烈焰 + 暗血焰描边与火星
        flames = [(7, 5), (6, 6), (7, 6), (9, 6),
                  (5, 7), (6, 7), (7, 7), (8, 7), (9, 7),
                  (5, 8), (6, 8), (7, 8), (8, 8), (9, 8), (10, 8),
                  (5, 9), (6, 9), (7, 9), (8, 9), (9, 9), (10, 9),
                  (6, 10), (7, 10), (8, 10), (9, 10)]
        for x, y in flames:
            px[x, y] = p_c2 if (x in (5, 10) or y == 10) else p_c1
        px[5, 4] = p_c1
        px[10, 5] = p_c1

    elif el_id == "dendro":
        # 深林苍松绿“木”字树冠枝干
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
        # 高饱和品红闪电折线 + 暗紫电弧
        bolt = [(8, 4), (9, 4), (7, 5), (8, 5), (6, 6), (7, 6),
                (6, 7), (7, 7), (8, 7), (9, 7),
                (8, 8), (9, 8), (7, 9), (8, 9), (6, 10), (7, 10), (6, 11)]
        for x, y in bolt:
            px[x, y] = p_c1
        for x, y in [(4, 5), (5, 4), (10, 9), (11, 8), (5, 9), (10, 5)]:
            px[x, y] = p_c2

    elif el_id == "birtho":
        # 荧光嫩绿生命医疗双十字
        for cx, cy, rad in [(6, 7, 2), (9, 9, 1), (9, 5, 1)]:
            for d in range(-rad, rad + 1):
                if 4 <= cx + d < 12:
                    px[cx + d, cy] = p_c1
                if 4 <= cy + d < 12:
                    px[cx, cy + d] = p_c1
        px[5, 5] = p_c2
        px[10, 7] = p_c2

    elif el_id == "deatho":
        # 枯骨灰褐骷髅簇 + 深褐空洞眼窝
        for y in range(5, 11):
            for x in range(5, 11):
                if y == 10 and x in (5, 10):
                    continue
                px[x, y] = p_c1
        for sx, sy in [(6, 7), (9, 7), (7, 9), (8, 9)]:
            px[sx, sy] = p_c2


# ---------------------------------------------------------------------------
# 2. 差异化物品像素原语
# ---------------------------------------------------------------------------
def draw_bucket(liq_col, hi_col):
    im = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    px = im.load()
    steel_d, steel_m, steel_l = (58, 66, 78, 255), (132, 145, 162, 255), (205, 216, 230, 255)
    for y in range(4, 14):
        w = 6 if y < 11 else (5 if y < 13 else 4)
        for x in range(8 - w, 8 + w):
            edge = (x == 8 - w or x == 8 + w - 1 or y == 13)
            px[x, y] = steel_d if edge else (steel_l if x < 7 else steel_m)
    for y in range(4, 8):
        for x in range(3, 13):
            if y == 4 and (x == 3 or x == 12):
                continue
            c = hi_col if (x + y) % 4 == 0 else liq_col
            px[x, y] = (*c, 255)
    return im


def draw_gas_cell(fill_col, glow_col, empty=False):
    im = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    px = im.load()
    dark = (36, 44, 56, 255)
    body = (112, 126, 144, 255)
    hi = (190, 206, 224, 255)
    for x in range(6, 10):
        px[x, 1] = dark
        px[x, 2] = hi if x == 7 else body
    for y in range(3, 15):
        for x in range(4, 12):
            if (y in (3, 14)) and (x in (4, 11)):
                continue
            border = x in (4, 11) or y in (3, 14)
            if border:
                px[x, y] = dark
            elif 6 <= y <= 11 and 6 <= x <= 9:
                if empty:
                    px[x, y] = (24, 32, 42, 220)
                else:
                    c = glow_col if (x == 7 and y < 9) else fill_col
                    px[x, y] = (*c, 255)
            else:
                px[x, y] = hi if x == 5 else body
    return im


def draw_powder(c1, c2, coarse=False, white_sparks=False):
    im = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    px = im.load()
    outline = (65, 65, 72, 255) if white_sparks else (*mix(c1, (12, 14, 18), 0.55), 255)
    for y in range(4, 14):
        span = min(6, (y - 2) if y < 10 else (15 - y))
        for x in range(8 - span, 8 + span):
            dist = abs(x - 7.5) + abs(y - 9.5)
            if dist > 6.8:
                continue
            if dist > 5.4:
                px[x, y] = outline
            else:
                if white_sparks and (x * 3 + y * 5) % 11 == 0:
                    px[x, y] = (255, 255, 255, 255)
                elif coarse and (x + y) % 3 == 0:
                    px[x, y] = (*c2, 255)
                else:
                    t = ((x * 7 + y * 13) % 9) / 8.0
                    px[x, y] = (*mix(c1, c2, t * 0.7), 255)
    return im


def draw_ingot_frame(c1, c2, phase=0.0):
    im = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    px = im.load()
    border = (*mix(c1, (18, 20, 32), 0.62), 255)
    wave_pos = phase * 16.0
    for y in range(5, 12):
        shift = (11 - y) // 2
        x0, x1 = 2 + shift, 13 + min(2, shift)
        for x in range(max(1, x0), min(15, x1)):
            if y in (5, 11) or x in (max(1, x0), min(15, x1) - 1):
                px[x, y] = border
            else:
                d = abs((x + y * 0.6) - wave_pos)
                pulse = max(0.0, 1.0 - min(d, abs(d - 16.0)) / 3.2)
                col = mix(c1, c2, min(1.0, (10 - y) * 0.16 + pulse * 0.65))
                px[x, y] = (*col, 255)
    return im


def draw_eigen_compact_frame(el_id: str, c1, c2, phase=0.0):
    """带重工业等静压包壳 + 11 元素专属微缩纹章的本征稳态压块"""
    im = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    px = im.load()
    pulse = 0.5 + 0.5 * math.sin(phase * math.tau)
    rim = (30, 36, 46, 255)
    cladding = (108, 118, 134, 255)
    accent_pin = (255, 255, 255, 255) if el_id == "voido" else (*mix(c1, (255, 255, 255), 0.35 * pulse), 255)

    for y in range(2, 14):
        for x in range(2, 14):
            if x in (2, 13) and y in (2, 13):
                continue
            if x in (2, 13) or y in (2, 13):
                px[x, y] = rim
            elif x in (3, 12) or y in (3, 12):
                px[x, y] = accent_pin if (x in (5, 10) or y in (5, 10)) else cladding

    stamp_element_emblem(px, el_id, c1, c2, pulse)
    return im


def draw_aether_octahedron_frame(phase=0.0, cracked_rogue=False):
    """严格对齐用户 12 宫格右下角的星钢靛蓝正八面体棱晶（rogue_phase_core 为爆裂赤红电弧版）"""
    im = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    px = im.load()
    pulse = 0.5 + 0.5 * math.sin(phase * math.tau)
    top_l = mix(AETHER_LIGHT, (185, 196, 224), 0.35 * pulse)
    top_r = AETHER_MID
    bot_l = AETHER_MID
    bot_r = AETHER_DARK

    for y in range(1, 15):
        for x in range(1, 15):
            dist = abs(x - 7.5) + abs(y - 7.5)
            if dist <= 6.2:
                if y < 8:
                    col = top_l if x < 8 else top_r
                else:
                    col = bot_l if x < 8 else bot_r
                px[x, y] = (*col, 255)
    # 伴生四角微星点
    speck = (255, 55, 95, 255) if cracked_rogue else (*AETHER_LIGHT, 255)
    for sx, sy in [(2, 3), (13, 3), (2, 12), (13, 12)]:
        px[sx, sy] = speck

    if cracked_rogue:
        # 失控核心中央裂隙溢出赤红能量
        crack_col = (*mix((255, 32, 68), (255, 210, 220), pulse), 255)
        for cx, cy in [(7, 5), (7, 6), (8, 7), (7, 8), (8, 9), (6, 7), (9, 8)]:
            px[cx, cy] = crack_col
    return im


def draw_world_gene_seed_frame(phase=0.0):
    """透明低温休眠培养舱 + 双螺旋生命火种（完全区别于方形压块）"""
    im = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    px = im.load()
    pulse = 0.5 + 0.5 * math.sin(phase * math.tau)
    cap = (78, 92, 112, 255)
    glass = (165, 225, 245, 150)
    helix_a = (*mix((101, 255, 112), (220, 255, 225), 0.4 * pulse), 255)
    helix_b = (49, 130, 219, 255)

    for x in range(5, 11):
        px[x, 1] = cap
        px[x, 2] = cap
        px[x, 13] = cap
        px[x, 14] = cap
    for y in range(3, 13):
        px[4, y] = glass
        px[11, y] = glass
        for x in range(5, 11):
            px[x, y] = (18, 36, 32, 210)
        # 双螺旋 DNA
        ox = int(round(math.sin((y * 0.75) + phase * math.tau) * 1.8))
        px[clamp_xy(7 + ox), y] = helix_a
        px[clamp_xy(8 - ox), y] = helix_b
    return im


def clamp_xy(v):
    return max(5, min(10, v))


def draw_recovery_core_frame(tier: int, phase=0.0):
    """以太供能三件套三级递进机械结构：1=插针接口卡，2=六角双天线协议模块，3=四翼跨维传输信标"""
    im = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    px = im.load()
    pulse = 0.5 + 0.5 * math.sin(phase * math.tau)
    glow = (*mix(AETHER_LIGHT, (220, 235, 255), 0.55 * pulse), 255)
    body = (*AETHER_DARK, 255)
    mid = (*AETHER_MID, 255)
    gold = (245, 202, 68, 255)

    if tier == 1:
        # 接口卡：紧凑金手指插槽模块
        for y in range(3, 12):
            for x in range(3, 13):
                px[x, y] = body if (x in (3, 12) or y in (3, 11)) else mid
        for x in range(5, 11):
            px[x, 6] = glow
            px[x, 7] = glow
        for x in range(4, 12, 2):
            px[x, 12] = gold
            px[x, 13] = gold
    elif tier == 2:
        # 协议矩阵：双对称谐振天线 + 星钢六角盘
        for y in range(1, 5):
            px[4, y] = glow if y == 1 else mid
            px[11, y] = glow if y == 1 else mid
        for y in range(4, 14):
            for x in range(3, 13):
                if abs(x - 7.5) + abs(y - 8.5) <= 6.2:
                    px[x, y] = body if (x in (3, 12) or y == 13) else mid
        for d in range(-2, 3):
            px[7 + d, 8] = glow
            px[8, 8 + d] = glow
    else:
        # 跨维传输：X 型四翼折叠曲率信标 + 中心八面体核
        for i in range(1, 6):
            for sx, sy in [(i, i), (15 - i, i), (i, 15 - i), (15 - i, 15 - i)]:
                px[sx, sy] = gold if i == 1 else mid
                if sx + 1 < 15:
                    px[sx, min(14, sy + 1)] = body
        for y in range(5, 11):
            for x in range(5, 11):
                if abs(x - 7.5) + abs(y - 7.5) <= 3.2:
                    px[x, y] = glow if abs(x - 7.5) + abs(y - 7.5) <= 1.5 else mid
    return im


def draw_dual_intermediate_frame(kind: str, phase=0.0):
    """6 种双元素工业合成母材独立剪影（零撞脸！）"""
    im = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    px = im.load()
    pulse = 0.5 + 0.5 * math.sin(phase * math.tau)

    if kind == "superconducting_coil":
        # 环形中空超导螺线管（霜白青 #C8FFFD × 电离品红 #DE00FF）
        c_ice = (200, 255, 253, 255)
        c_mag = (*mix((132, 0, 121), (222, 0, 255), pulse), 255)
        for y in range(1, 15):
            for x in range(1, 15):
                r = math.hypot(x - 7.5, y - 7.5)
                if 3.4 <= r <= 6.3:
                    px[x, y] = c_ice if (x + y) % 3 != 0 else c_mag
    elif kind == "aqua_regia_etchant":
        # 圆肚耐酸烧瓶（朱红火 #FF3000 + 群青水 #3151DB 沸腾王水）
        glass = (195, 225, 245, 210)
        for y in range(1, 5):
            px[6, y] = glass
            px[9, y] = glass
        px[5, 1] = glass
        px[10, 1] = glass
        for y in range(5, 15):
            for x in range(3, 13):
                r = math.hypot(x - 7.5, y - 9.5)
                if 4.0 <= r <= 5.2:
                    px[x, y] = glass
                elif r < 4.0 and y >= 8:
                    col = mix((255, 48, 0), (49, 81, 219), 0.5 + 0.5 * math.sin(x + phase * math.tau))
                    px[x, y] = (*col, 255)
    elif kind == "stellar_first_wall":
        # 斜切铆钉重装防中子第一壁板（明金地 #FFDE00 + 朱红火 #FF3000）
        for y in range(3, 13):
            shift = (12 - y) // 3
            for x in range(2 + shift, 13 + min(2, shift)):
                edge = y in (3, 12) or x in (2 + shift, 12 + min(2, shift))
                px[x, y] = (86, 32, 0, 255) if edge else (255, 222, 0, 255)
        for rx, ry in [(5, 5), (10, 5), (4, 10), (9, 10)]:
            px[rx, ry] = (*mix((180, 20, 0), (255, 80, 20), pulse), 255)
    elif kind == "baryon_confinement_lining":
        # 八角中空磁阱内衬环（霜青冰 #97BFC4 + 暗金地 #847300）
        for y in range(2, 14):
            for x in range(2, 14):
                d = max(abs(x - 7.5), abs(y - 7.5))
                m = abs(x - 7.5) + abs(y - 7.5)
                if d <= 5.5 and m <= 8.5 and d >= 3.2:
                    px[x, y] = (200, 255, 253, 255) if (x == 7 or y == 7) else (132, 115, 0, 255)
    elif kind == "warp_prism":
        # 三角分光折跃棱镜（墨黑空 #16161A + 纯白银边光 #FFFFFF）
        for y in range(2, 14):
            half = (y - 1) // 2
            x0, x1 = 7 - half, 8 + half
            for x in range(x0, x1 + 1):
                edge = (x == x0 or x == x1 or y == 13)
                if edge:
                    px[x, y] = (255, 255, 255, 255) if y < 8 else (173, 173, 173, 255)
                else:
                    px[x, y] = (24, 24, 30, 255)
        px[7, 8] = (255, 255, 255, 255)
        px[8, 9] = (*AETHER_LIGHT, 255)
    else:  # duality_catalyst
        # 生灭太极双旋奇点球（荧光生 #65FF70 × 枯骨凋 #796152/#352922）
        ang0 = phase * math.tau
        for y in range(2, 14):
            for x in range(2, 14):
                dx, dy = x - 7.5, y - 7.5
                r = math.hypot(dx, dy)
                if r <= 5.6:
                    a = math.atan2(dy, dx) + ang0 + r * 0.35
                    if r <= 1.5:
                        px[x, y] = (255, 255, 255, 255)
                    elif math.sin(a) >= 0:
                        px[x, y] = (101, 255, 112, 255)
                    else:
                        px[x, y] = (85, 65, 54, 255)
    return im


def draw_chip(c1, c2, el_id: str | None = None):
    im = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    px = im.load()
    pcb = (20, 30, 42, 255)
    gold = (240, 198, 72, 255)
    for i in range(4, 12, 2):
        px[i, 1] = gold
        px[i, 14] = gold
        px[1, i] = gold
        px[14, i] = gold
    for y in range(2, 14):
        for x in range(2, 14):
            if x in (2, 13) or y in (2, 13):
                px[x, y] = (12, 18, 26, 255)
            else:
                px[x, y] = pcb
    if el_id:
        stamp_element_emblem(px, el_id, c1, c2, 0.7)
    else:
        for y in range(5, 11):
            for x in range(5, 11):
                px[x, y] = (*c2, 255) if (x in (6, 9) and y in (6, 9)) else (*c1, 255)
    return im


def draw_blade(el_id: str, c1, c2):
    im = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    px = im.load()
    hilt = (44, 50, 64, 255)
    spine = (255, 255, 255, 255) if el_id == "voido" else (*c2, 255)
    edge_main = (36, 36, 42, 255) if el_id == "voido" else (*c1, 255)
    edge_dark = (14, 14, 18, 255) if el_id == "voido" else (*mix(c1, (15, 15, 22), 0.55), 255)
    for i in range(1, 5):
        px[i, 15 - i] = hilt
        if i == 1:
            px[1, 15] = spine
    for d in range(-2, 3):
        px[4 + d, 11 + d] = hilt
    px[4, 11] = spine
    for i in range(5, 15):
        bx, by = i, 15 - i
        px[bx, by] = edge_main
        if bx - 1 >= 0:
            px[bx - 1, by] = spine if (el_id in ("voido", "optico") and i % 2 == 0) else edge_main
        if by + 1 < 16:
            px[bx, by + 1] = edge_dark
    px[15, 0] = spine
    return im


def draw_railbow(el_id: str, c1, c2):
    im = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    px = im.load()
    frame = (48, 56, 70, 255)
    beam = (255, 255, 255, 255) if el_id == "voido" else (*c1, 255)
    accent = (56, 56, 64, 255) if el_id == "voido" else (*c2, 255)
    arc = [(3, 1), (2, 2), (2, 3), (3, 4), (4, 5), (5, 6), (6, 7), (7, 8),
           (8, 9), (9, 10), (10, 11), (11, 12), (12, 13), (13, 13), (14, 12)]
    for (x, y) in arc:
        px[x, y] = beam
        px[x, min(15, y + 1)] = accent if (x + y) % 2 == 0 else frame
    for i in range(3, 13):
        px[3, i] = (170, 200, 225, 190)
        px[i, 12] = (170, 200, 225, 190)
    for i in range(3, 14):
        px[i, 15 - i] = beam
    return im


def draw_artifact(el_id: str | None, c1, c2):
    im = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    px = im.load()
    ring = (56, 64, 82, 255)
    for y in range(2, 14):
        for x in range(2, 14):
            r = math.hypot(x - 7.5, y - 7.5)
            if 4.7 <= r <= 5.8:
                px[x, y] = (255, 255, 255, 255) if (el_id == "voido" and (x + y) % 4 == 0) else ((*c1, 255) if (x + y) % 2 == 0 else ring)
    if el_id:
        stamp_element_emblem(px, el_id, c1, c2, 0.8)
    else:
        for y in range(5, 11):
            for x in range(5, 11):
                if math.hypot(x - 7.5, y - 7.5) <= 3.2:
                    px[x, y] = (*c1, 255)
    return im


def draw_annihilation_sword_frame(phase=0.0):
    im = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    px = im.load()
    pulse = 0.5 + 0.5 * math.sin(phase * math.tau)
    crimson = mix((220, 20, 68), (255, 110, 165), pulse)
    cyan = (72, 240, 255)
    obsidian = (18, 12, 28, 255)
    for i in range(1, 5):
        px[i, 15 - i] = obsidian
    for dx in range(-2, 3):
        for dy in range(-2, 3):
            if abs(dx) + abs(dy) <= 2:
                px[4 + dx, 11 + dy] = (*cyan, 255) if (dx == 0 and dy == 0) else (*crimson, 255)
    for i in range(5, 15):
        bx, by = i, 15 - i
        px[bx, by] = (255, 245, 250, 255) if ((i + int(phase * 16)) % 5 == 0) else (*crimson, 255)
        if bx - 1 >= 0:
            px[bx - 1, by] = obsidian
        if by + 1 < 16:
            px[bx, by + 1] = obsidian
        if bx - 1 >= 0 and by - 1 >= 0 and i < 13:
            px[bx - 1, by - 1] = (*cyan, 230)
    px[15, 0] = (255, 255, 255, 255)
    return im


def draw_armor_icon_frame(slot_kind: str, phase=0.0):
    im = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    px = im.load()
    pulse = 0.5 + 0.5 * math.sin(phase * math.tau)
    dark = (20, 14, 30, 255)
    plate = (46, 32, 62, 255)
    trim = (*mix((235, 32, 82), (255, 130, 170), pulse), 255)
    visor = (72, 242, 255, 255)

    if slot_kind == "helmet":
        for y in range(2, 13):
            for x in range(3, 13):
                if y > 9 and 5 <= x <= 10:
                    continue
                border = x in (3, 12) or y == 2
                px[x, y] = dark if border else (visor if (y in (6, 7) and 5 <= x <= 10) else (trim if y == 4 else plate))
    elif slot_kind == "chestplate":
        for y in range(2, 14):
            for x in range(2, 14):
                if y < 5 and 6 <= x <= 9:
                    continue
                if y > 8 and (x < 4 or x > 11):
                    continue
                border = x in (2, 13) or y in (2, 13)
                core = (7 <= x <= 8 and 6 <= y <= 8)
                px[x, y] = visor if core else (trim if (x in (5, 10) and 5 <= y <= 11) else (dark if border else plate))
    elif slot_kind == "leggings":
        for y in range(2, 14):
            for x in range(3, 13):
                if y >= 6 and 7 <= x <= 8:
                    continue
                border = x in (3, 12) or y in (2, 13)
                px[x, y] = trim if y == 3 else (dark if border else plate)
    else:
        for y in range(6, 14):
            for x in range(2, 14):
                if 7 <= x <= 8:
                    continue
                if y < 10 and (x == 2 or x == 13):
                    continue
                px[x, y] = trim if y == 13 else (visor if y == 8 else plate)
    return im


def draw_machine_faces(machine_id: str, accent_rgb, lit=False):
    """为 15 台新工业设备绘制各具特征的前面板工业视窗，彻底告别千篇一律的小方屏"""
    side = Image.new("RGBA", (16, 16), (22, 28, 36, 255))
    spx = side.load()
    for y in range(16):
        for x in range(16):
            if x in (0, 15) or y in (0, 15):
                spx[x, y] = (12, 16, 22, 255)
            elif x in (1, 14) or y in (1, 14):
                spx[x, y] = (46, 56, 70, 255)
            elif y == 8:
                spx[x, y] = (*mix(accent_rgb, (30, 40, 52), 0.45), 255)

    top = side.copy()
    tpx = top.load()
    for y in range(4, 12):
        for x in range(4, 12):
            tpx[x, y] = (*accent_rgb, 255) if (x in (5, 10) and y in (5, 10)) else (34, 44, 56, 255)

    front = side.copy()
    fpx = front.load()
    col_on = (*accent_rgb, 255) if lit else (*mix(accent_rgb, (18, 24, 32), 0.6), 255)
    hi = (255, 255, 255, 255) if lit else col_on

    # 背景暗舱
    for y in range(3, 12):
        for x in range(3, 13):
            fpx[x, y] = (10, 14, 20, 255)

    if machine_id == "element_purifier":
        # 11 柱微缩彩色光谱条！
        mini_cols = [(255, 48, 0), (200, 255, 253), (49, 81, 219), (222, 0, 255),
                     (178, 255, 234), (255, 222, 0), (30, 110, 15), (255, 255, 255),
                     (101, 255, 112), (121, 97, 82)]
        for idx, mc in enumerate(mini_cols):
            bx = 3 + idx
            bh = 3 + (idx * 3) % 5
            for y in range(11 - bh, 11):
                fpx[bx, y] = (*mc, 255) if lit else (*mix(mc, (20, 25, 30), 0.6), 255)
    elif machine_id == "cryogenic_distillation_column":
        # 林德高低双精馏冷塔
        for y in range(3, 12):
            fpx[5, y] = col_on
            fpx[6, y] = hi if (lit and y % 2 == 0) else col_on
            if y >= 5:
                fpx[9, y] = col_on
                fpx[10, y] = (49, 81, 219, 255) if lit else col_on
    elif machine_id == "mixer_settler_bank":
        # 三级串级橙绿分相萃取槽
        for cx in (4, 7, 10):
            for y in range(5, 11):
                fpx[cx, y] = (255, 152, 48, 255) if y < 8 else (65, 135, 55, 255)
                fpx[cx + 1, y] = fpx[cx, y]
    elif machine_id == "czochralski_puller":
        # 竖向提拉白炽单晶硅柱视窗
        for y in range(3, 12):
            fpx[7, y] = hi
            fpx[8, y] = col_on
        for x in range(5, 11):
            fpx[x, 10] = (255, 90, 20, 255) if lit else col_on
    elif machine_id == "aether_phase_reactor":
        # 星钢靛蓝八面体磁阱窗
        for y in range(4, 11):
            for x in range(4, 12):
                if abs(x - 7.5) + abs(y - 7.0) <= 3.2:
                    fpx[x, y] = (*AETHER_LIGHT, 255) if lit else (*AETHER_DARK, 255)
    elif machine_id in ("singularity_press", "void_creation_furnace"):
        # 漆黑奇点视界 + 纯白吸积环
        for y in range(3, 12):
            for x in range(4, 12):
                r = math.hypot(x - 7.5, y - 7.0)
                if 2.2 <= r <= 3.5:
                    fpx[x, y] = (255, 255, 255, 255) if machine_id == "void_creation_furnace" else (255, 48, 88, 255)
                elif r < 2.2:
                    fpx[x, y] = (6, 6, 8, 255)
    elif machine_id == "world_gene_bank":
        # 荧光嫩绿生命十字生态核
        for d in range(-3, 4):
            fpx[7 + d, 7] = col_on
            fpx[8 + d, 8] = col_on
            fpx[7, 7 + d] = col_on
            fpx[8, 7 + d] = col_on
    else:
        # 电解电极 / 酸浸液位 / 液压对冲活塞 / 正反物质对撞束
        for y in range(4, 11):
            for x in range(4, 12):
                if (x + y) % 3 == 0:
                    fpx[x, y] = hi
                elif y in (6, 7, 8):
                    fpx[x, y] = col_on

    for x in range(4, 12):
        fpx[x, 13] = (12, 16, 22, 255)
    fpx[13, 13] = (101, 255, 112, 255) if lit else (255, 160, 40, 255)
    return side, top, front


def draw_sanctum_core(el_id: str, c1, c2):
    im = Image.new("RGBA", (16, 16), (18, 22, 30, 255))
    px = im.load()
    border_acc = (255, 255, 255, 255) if el_id == "voido" else (*mix(c1, (45, 52, 66), 0.45), 255)
    for y in range(16):
        for x in range(16):
            if x in (0, 15) or y in (0, 15):
                px[x, y] = (10, 12, 18, 255)
            elif x in (2, 13) or y in (2, 13):
                px[x, y] = border_acc
    stamp_element_emblem(px, el_id, c1, c2, 0.85)
    return im


def generate_ueg_gui_png(path: Path):
    im = Image.new("RGBA", (256, 256), (0, 0, 0, 0))
    draw = ImageDraw.Draw(im)
    w, h = 210, 204
    draw.rectangle([0, 0, w - 1, h - 1], fill=(12, 17, 25, 250), outline=(66, 98, 132, 255), width=2)
    draw.rectangle([3, 3, w - 4, 21], fill=(18, 28, 42, 255), outline=(42, 68, 96, 255))
    draw.rectangle([8, 25, w - 9, 114], fill=(10, 15, 22, 255), outline=(36, 56, 80, 255))
    draw.rectangle([8, 117, w - 9, h - 6], fill=(14, 20, 30, 255), outline=(36, 56, 80, 255))

    def slot_box(sx, sy):
        draw.rectangle([sx - 1, sy - 1, sx + 16, sy + 16], fill=(7, 11, 17, 255), outline=(58, 88, 118, 255))

    for sy in (34, 54, 74):
        slot_box(42, sy)
    for sy in (44, 66):
        slot_box(126, sy)
    slot_box(16, 84)

    draw.rectangle([15, 34, 15 + 17, 34 + 43], fill=(6, 10, 16, 255), outline=(52, 112, 148, 255))
    draw.rectangle([150, 34, 150 + 17, 34 + 43], fill=(6, 10, 16, 255), outline=(52, 112, 148, 255))
    draw.rectangle([176, 34, 176 + 15, 34 + 57], fill=(6, 10, 16, 255), outline=(88, 128, 168, 255))

    for r in range(3):
        for c in range(9):
            slot_box(25 + c * 18, 122 + r * 18)
    for c in range(9):
        slot_box(25 + c * 18, 122 + 58)

    save_png(path, im)


def generate_entity_and_armor_textures():
    ent_dir = RES_ASSETS / "textures" / "entity"
    ensure_dir(ent_dir)

    # 1) 以太吞噬者 64×64 星钢靛蓝装甲 + 发光能量电路
    dev_base = Image.new("RGBA", (64, 64), (*AETHER_DARK, 255))
    dev_glow = Image.new("RGBA", (64, 64), (0, 0, 0, 0))
    bpx, gpx = dev_base.load(), dev_glow.load()
    for y in range(64):
        for x in range(64):
            if (x % 8 == 0) or (y % 8 == 0):
                bpx[x, y] = (*AETHER_MID, 255)
            if (x + y) % 11 == 0 or (x % 8 == 4 and y % 4 == 0):
                bpx[x, y] = (*AETHER_LIGHT, 255)
                gpx[x, y] = (235, 245, 255, 255)
            elif (x * 3 + y) % 17 == 0:
                bpx[x, y] = (200, 255, 253, 255)
                gpx[x, y] = (200, 255, 253, 220)
    save_png(ent_dir / "aether_devourer.png", dev_base)
    save_png(ent_dir / "aether_devourer_glow.png", dev_glow)

    # 2) 上古分研防卫构装体 64×64
    grd_base = Image.new("RGBA", (64, 64), (38, 44, 54, 255))
    grd_glow = Image.new("RGBA", (64, 64), (0, 0, 0, 0))
    gb, gg = grd_base.load(), grd_glow.load()
    for y in range(64):
        for x in range(64):
            if (x % 6 == 0) or (y % 6 == 0):
                gb[x, y] = (24, 28, 36, 255)
            elif (x % 6 == 3 and y % 6 == 3):
                gb[x, y] = (220, 230, 245, 255)
                gg[x, y] = (255, 255, 255, 255)
    save_png(ent_dir / "sanctum_guardian.png", grd_base)
    save_png(ent_dir / "sanctum_guardian_glow.png", grd_glow)

    # 3) 噬元生物 64×64（深渊墨黑 + 星钢靛蓝晶刺）
    vs_base = Image.new("RGBA", (64, 64), (18, 18, 22, 255))
    vs_glow = Image.new("RGBA", (64, 64), (0, 0, 0, 0))
    vb, vg = vs_base.load(), vs_glow.load()
    for y in range(64):
        for x in range(64):
            if (x * 5 + y * 7) % 9 == 0:
                vb[x, y] = (*AETHER_LIGHT, 255)
                vg[x, y] = (255, 255, 255, 255)
            elif (x + y) % 5 == 0:
                vb[x, y] = (*AETHER_MID, 255)
    save_png(ent_dir / "voidspawn.png", vs_base)
    save_png(ent_dir / "voidspawn_glow.png", vs_glow)

    # 4) 湮灭四件套穿戴 3D 护甲层贴图 (64×32)
    armor_dir = RES_ASSETS / "textures" / "models" / "armor"
    ensure_dir(armor_dir)
    for layer_idx in (1, 2):
        arm = Image.new("RGBA", (64, 32), (22, 14, 32, 255))
        apx = arm.load()
        for y in range(32):
            for x in range(64):
                if (x % 4 == 0 and y % 4 == 0):
                    apx[x, y] = (245, 38, 88, 255)
                elif (x + y) % 9 == 0:
                    apx[x, y] = (72, 240, 255, 255)
                elif x % 8 == 0 or y % 8 == 0:
                    apx[x, y] = (46, 32, 66, 255)
        save_png(armor_dir / f"annihilation_layer_{layer_idx}.png", arm)


def synthesize_aether_pulse_ogg():
    snd_dir = RES_ASSETS / "sounds"
    ensure_dir(snd_dir)
    ogg_path = snd_dir / "aether_pulse.ogg"
    sr = 22050
    dur = 1.15
    n_samples = int(sr * dur)

    with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tf:
        wav_path = tf.name

    try:
        with wave.open(wav_path, "wb") as wf:
            wf.setnchannels(1)
            wf.setsampwidth(2)
            wf.setframerate(sr)
            frames = bytearray()
            for i in range(n_samples):
                t = i / sr
                env = math.sin(min(1.0, t / 0.08) * (math.pi / 2)) * math.exp(-t * 2.4)
                f1 = 110.0 + 95.0 * math.sin(t * 9.0)
                f2 = 440.0 + 220.0 * (t / dur)
                f3 = 880.0 * math.exp(-t * 0.7)
                sig = 0.48 * math.sin(math.tau * f1 * t) + 0.32 * math.sin(math.tau * f2 * t) + 0.20 * math.sin(math.tau * f3 * t)
                val = max(-32767, min(32767, int(sig * env * 26000)))
                frames.extend(struct.pack("<h", val))
            wf.writeframes(bytes(frames))

        ffmpeg_bin = shutil.which("ffmpeg") or r"D:\FFmpeg\bin\ffmpeg.EXE"
        subprocess.run([ffmpeg_bin, "-y", "-i", wav_path, "-c:a", "libvorbis", "-q:a", "4", str(ogg_path)],
                       check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    finally:
        if os.path.exists(wav_path):
            os.remove(wav_path)

    write_json(RES_ASSETS / "sounds.json", {
        "aether_pulse": {
            "subtitle": "subtitles.annihilation.aether_pulse",
            "sounds": ["annihilation:aether_pulse"]
        }
    })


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
    write_block_loot(block_id)


def write_machine_block_assets(machine_id: str, accent_rgb):
    btex_dir = RES_ASSETS / "textures" / "block"
    side, top, front_off = draw_machine_faces(machine_id, accent_rgb, lit=False)
    _, _, front_on = draw_machine_faces(machine_id, accent_rgb, lit=True)
    save_png(btex_dir / f"{machine_id}_side.png", side)
    save_png(btex_dir / f"{machine_id}_top.png", top)
    save_png(btex_dir / f"{machine_id}_front.png", front_off)
    save_png(btex_dir / f"{machine_id}_front_lit.png", front_on)

    for suffix, ftex in (("", f"{machine_id}_front"), ("_lit", f"{machine_id}_front_lit")):
        write_json(GEN_ASSETS / "models" / "block" / f"{machine_id}{suffix}.json", {
            "parent": "minecraft:block/orientable",
            "textures": {
                "top": f"annihilation:block/{machine_id}_top",
                "front": f"annihilation:block/{ftex}",
                "side": f"annihilation:block/{machine_id}_side"
            }
        })

    variants = {}
    rot_map = {"north": 0, "east": 90, "south": 180, "west": 270}
    for facing, yrot in rot_map.items():
        for lit in ("false", "true"):
            m = f"annihilation:block/{machine_id}" + ("_lit" if lit == "true" else "")
            entry = {"model": m}
            if yrot:
                entry["y"] = yrot
            variants[f"facing={facing},lit={lit}"] = entry

    write_json(GEN_ASSETS / "blockstates" / f"{machine_id}.json", {"variants": variants})
    write_json(GEN_ASSETS / "models" / "item" / f"{machine_id}.json", {
        "parent": f"annihilation:block/{machine_id}"
    })
    write_block_loot(machine_id)


def write_block_loot(block_id: str):
    write_json(GEN_DATA / "loot_table" / "blocks" / f"{block_id}.json", {
        "type": "minecraft:block",
        "pools": [{
            "rolls": 1.0,
            "bonus_rolls": 0.0,
            "conditions": [{"condition": "minecraft:survives_explosion"}],
            "entries": [{"type": "minecraft:item", "name": f"annihilation:{block_id}"}]
        }]
    })


def write_fluid_blockstate(block_id: str):
    variants = {f"level={lv}": {"model": "minecraft:block/water"} for lv in range(16)}
    write_json(GEN_ASSETS / "blockstates" / f"{block_id}.json", {"variants": variants})


def update_lang_and_tags(zh_add: dict, en_add: dict, pickaxe_blocks: list):
    zh_path = GEN_ASSETS / "lang" / "zh_cn.json"
    en_path = GEN_ASSETS / "lang" / "en_us.json"
    zh = json.loads(zh_path.read_text(encoding="utf-8"))
    en = json.loads(en_path.read_text(encoding="utf-8"))
    zh.update(zh_add)
    en.update(en_add)
    write_json(zh_path, zh)
    write_json(en_path, en)

    pick_path = MC_TAGS_BLOCK / "mineable" / "pickaxe.json"
    pick = json.loads(pick_path.read_text(encoding="utf-8"))
    vals = list(dict.fromkeys(pick["values"] + [f"annihilation:{b}" for b in pickaxe_blocks]))
    pick["values"] = vals
    write_json(pick_path, pick)


def main():
    itex = RES_ASSETS / "textures" / "item"
    btex = RES_ASSETS / "textures" / "block"
    ensure_dir(itex)
    ensure_dir(btex)

    zh, en = {}, {}
    pickaxe_blocks = []

    zh["itemGroup.annihilation.aether"] = "湮灭·以太化工与本征"
    en["itemGroup.annihilation.aether"] = "Annihilation: Aether & Chemical Engineering"
    zh["subtitles.annihilation.aether_pulse"] = "以太相位引擎：谐振脉冲"
    en["subtitles.annihilation.aether_pulse"] = "Aether Phase Engine: Resonance Pulse"
    zh["entity.annihilation.voidspawn"] = "噬元生物"
    en["entity.annihilation.voidspawn"] = "Voidspawn"
    zh["entity.annihilation.sanctum_guardian"] = "上古分研防卫构装体"
    en["entity.annihilation.sanctum_guardian"] = "Ancient Sanctum Guardian"
    zh["entity.annihilation.aether_devourer"] = "以太吞噬者"
    en["entity.annihilation.aether_devourer"] = "Aether Devourer"

    # 1) 4 流体桶（液态以太采用星钢靛蓝 #63688F / #8891AF）
    buckets = [
        ("liquid_aether_bucket", "液态以太桶", "Liquid Aether Bucket", AETHER_MID, AETHER_LIGHT, "liquid_aether_block", "液态以太", "Liquid Aether"),
        ("sulfuric_acid_bucket", "浓硫酸桶", "Concentrated Sulfuric Acid Bucket", (198, 224, 52), (242, 255, 145), "sulfuric_acid_block", "浓硫酸", "Sulfuric Acid"),
        ("hydrofluoric_acid_bucket", "无水氢氟酸桶", "Anhydrous Hydrofluoric Acid Bucket", (95, 248, 222), (215, 255, 248), "hydrofluoric_acid_block", "无水氢氟酸", "Anhydrous HF"),
        ("p507_extractant_bucket", "P507有机萃取剂桶", "P507 Organic Extractant Bucket", (255, 152, 48), (255, 220, 140), "p507_extractant_block", "P507萃取相", "P507 Extractant"),
    ]
    for bid, n_zh, n_en, c1, c2, fblock, fb_zh, fb_en in buckets:
        save_png(itex / f"{bid}.png", draw_bucket(c1, c2))
        write_item_model(bid)
        zh[f"item.annihilation.{bid}"] = n_zh
        en[f"item.annihilation.{bid}"] = n_en
        write_fluid_blockstate(fblock)
        zh[f"block.annihilation.{fblock}"] = fb_zh
        en[f"block.annihilation.{fblock}"] = fb_en

    # 2) 11 化工气液钢瓶
    cells = [
        ("empty_gas_cell", "空耐压化工钢瓶", "Empty Pressurized Chemical Cell", (40, 50, 62), (60, 75, 90), True),
        ("pressurized_h2_cell", "高压氢气瓶 (H2)", "Pressurized Hydrogen Cell", (90, 195, 255), (210, 245, 255), False),
        ("pressurized_o2_cell", "高压氧气瓶 (O2)", "Pressurized Oxygen Cell", (49, 105, 225), (195, 230, 255), False),
        ("hcl_acid_cell", "工业盐酸瓶 (HCl)", "Hydrochloric Acid Cell", (155, 235, 110), (225, 255, 195), False),
        ("sulfuric_acid_cell", "浓硫酸瓶 (H2SO4)", "Sulfuric Acid Cell", (205, 225, 55), (250, 255, 160), False),
        ("ahf_acid_cell", "无水氢氟酸瓶 (AHF)", "Anhydrous HF Cell", (151, 225, 220), (225, 255, 250), False),
        ("p507_extractant_cell", "P507有机萃取剂瓶", "P507 Extractant Cell", (245, 145, 45), (255, 215, 135), False),
        ("deuterium_cell", "聚变氘气瓶 (D2)", "Deuterium Gas Cell", (55, 200, 255), (200, 255, 255), False),
        ("tritium_cell", "聚变氚气瓶 (T2)", "Tritium Gas Cell", (101, 255, 112), (215, 255, 230), False),
        ("uf6_gas_cell", "六氟化铀气瓶 (UF6)", "Uranium Hexafluoride Cell", (145, 240, 65), (220, 255, 175), False),
        ("trichlorosilane_cell", "三氯氢硅瓶 (SiHCl3)", "Trichlorosilane Cell", (180, 205, 230), (240, 250, 255), False),
    ]
    for cid, n_zh, n_en, c1, c2, is_empty in cells:
        save_png(itex / f"{cid}.png", draw_gas_cell(c1, c2, empty=is_empty))
        write_item_model(cid)
        zh[f"item.annihilation.{cid}"] = n_zh
        en[f"item.annihilation.{cid}"] = n_en

    # 3) 试剂、筛网、尾渣与半导体晶圆
    reagents = [
        ("brine_salt", "工业粗盐 (NaCl)", "Industrial Brine Salt", draw_powder((225, 232, 240), (255, 255, 255), True)),
        ("sulfur_dust", "工业硫磺粉 (S)", "Sulfur Dust", draw_powder((230, 210, 42), (255, 248, 135), False)),
        ("caustic_soda", "工业烧碱片 (NaOH)", "Caustic Soda Flakes", draw_powder((205, 225, 238), (248, 252, 255), True)),
        ("gypsum_slag", "氟石膏副产渣 (CaSO4)", "Fluorogypsum Slag", draw_powder((158, 162, 152), (205, 210, 198), True)),
        ("zeolite_sieve_empty", "4A合成沸石分子筛", "4A Synthetic Zeolite Molecular Sieve", draw_chip((135, 195, 235), (225, 248, 255))),
        ("polymorphic_tailings", "多相富集尾渣", "Polymorphic Element Tailings", draw_powder((96, 86, 108), (156, 142, 172), True)),
        ("carbon_ash_slag", "热失活碳化废灰", "Thermally Denatured Carbon Ash", draw_powder((36, 34, 38), (76, 72, 78), False)),
        ("raw_silicon_boule", "多晶硅棒坯", "Polysilicon Boule", draw_ingot_frame((88, 104, 126), (175, 198, 225), 0.2)),
        ("silicon_wafer", "9N单晶硅晶圆", "9N Monocrystalline Silicon Wafer", draw_artifact(None, (78, 118, 168), (185, 225, 255))),
        ("etched_phase_wafer", "光刻高维相位晶圆", "Lithographed Phase Wafer", draw_artifact(None, AETHER_MID, (255, 255, 255))),
        ("phase_circuit", "高维相位集成电路", "High-Dimensional Phase IC", draw_chip(AETHER_LIGHT, AETHER_DARK)),
    ]
    for rid, n_zh, n_en, img in reagents:
        save_png(itex / f"{rid}.png", img)
        write_item_model(rid)
        zh[f"item.annihilation.{rid}"] = n_zh
        en[f"item.annihilation.{rid}"] = n_en

    # 4) 6 种双元素工业合成母材（全部独立工业剪影，零撞脸！）
    duals = [
        ("superconducting_coil", "零阻超导线圈 (冰+雷)", "Zero-Resistance Superconducting Coil"),
        ("aqua_regia_etchant", "超临界光刻王水 (火+水)", "Supercritical Lithography Etchant"),
        ("stellar_first_wall", "抗中子恒星第一壁 (地+火)", "Neutron-Hardened Stellar First Wall"),
        ("baryon_confinement_lining", "重子磁约束衬套 (冰+地)", "Baryon Confinement Lining"),
        ("warp_prism", "亚空间折跃棱镜 (空+光)", "Subspace Warp Prism"),
        ("duality_catalyst", "生灭双极奇点媒质 (生+凋)", "Life-Death Duality Singularity Catalyst"),
    ]
    for did, n_zh, n_en in duals:
        strip, ft = make_animated_strip(lambda p, k=did: draw_dual_intermediate_frame(k, p), frametime=2)
        save_png(itex / f"{did}.png", strip, animated_frametime=ft)
        write_item_model(did)
        zh[f"item.annihilation.{did}"] = n_zh
        en[f"item.annihilation.{did}"] = n_en

    # 5) 以太系列（星钢靛蓝八面体系）与终局核心
    save_png(itex / "phase_engine_scrap.png", draw_chip(AETHER_MID, AETHER_LIGHT))
    write_item_model("phase_engine_scrap")
    zh["item.annihilation.phase_engine_scrap"] = "上古相位引擎残片"
    en["item.annihilation.phase_engine_scrap"] = "Ancient Phase Engine Scrap"

    save_png(itex / "aether_dust.png", draw_powder(AETHER_DARK, AETHER_LIGHT, True))
    write_item_model("aether_dust")
    zh["item.annihilation.aether_dust"] = "以太相位晶粉"
    en["item.annihilation.aether_dust"] = "Aether Phase Crystal Dust"

    anim_aether_items = [
        ("aether_ingot", "以太相位锭", "Aether Phase Ingot", lambda p: draw_ingot_frame(AETHER_DARK, AETHER_LIGHT, p)),
        ("aether_plate", "以太相位板", "Aether Phase Plate", lambda p: draw_aether_octahedron_frame(p, False)),
        ("aether_gear", "以太相位齿轮", "Aether Phase Gear", lambda p: draw_artifact(None, AETHER_LIGHT, AETHER_DARK)),
        ("aether_coil", "以太谐振线圈", "Aether Resonance Coil", lambda p: draw_ingot_frame(AETHER_MID, (210, 218, 240), p)),
        ("rogue_phase_core", "失控以太相位引擎核心", "Rogue Aether Phase Engine Core", lambda p: draw_aether_octahedron_frame(p, True)),
        ("world_gene_seed", "世界基因火种", "World Gene Seed", draw_world_gene_seed_frame),
    ]
    for aid, n_zh, n_en, fn in anim_aether_items:
        strip, ft = make_animated_strip(fn, frametime=2)
        save_png(itex / f"{aid}.png", strip, animated_frametime=ft)
        write_item_model(aid)
        zh[f"item.annihilation.{aid}"] = n_zh
        en[f"item.annihilation.{aid}"] = n_en

    lore_names = [
        ("ueg_lore_chip_1", "UEG黑匣子 #01：黄金纪元", "UEG Blackbox #01: Golden Era", (255, 222, 0)),
        ("ueg_lore_chip_2", "UEG黑匣子 #02：混乱纪元", "UEG Blackbox #02: Chaos Era", (255, 48, 0)),
        ("ueg_lore_chip_3", "UEG黑匣子 #03：新纪元", "UEG Blackbox #03: New Era", (49, 81, 219)),
        ("ueg_lore_chip_4", "UEG黑匣子 #04：末法与湮灭", "UEG Blackbox #04: Twilight & Annihilation", AETHER_LIGHT),
    ]
    for lid, n_zh, n_en, col in lore_names:
        save_png(itex / f"{lid}.png", draw_chip(col, (255, 255, 255)))
        write_item_model(lid)
        zh[f"item.annihilation.{lid}"] = n_zh
        en[f"item.annihilation.{lid}"] = n_en

    # 6) 11 本征元素全纯度物料 + 专属纹章压块 + 遗迹芯片 + 遗迹锚点 + 33 把神兵
    for el_id, el_zh, el_en, era, c1, c2 in ELEMENTS:
        grade_tag = "3N" if era == 3 else ("5N" if era == 4 else "9N")
        is_void = (el_id == "voido")

        cid = f"{el_id}_crude_concentrate"
        save_png(itex / f"{cid}.png", draw_powder(mix(c1, (75, 75, 82), 0.35), c2, True, white_sparks=is_void))
        write_item_model(cid)
        zh[f"item.annihilation.{cid}"] = f"1N {el_zh}相粗捕集富集物"
        en[f"item.annihilation.{cid}"] = f"1N Crude {el_en} Concentrate"

        if el_id in ("pyro", "electro", "geo"):
            lid = f"{el_id}_leach_liquor"
            save_png(itex / f"{lid}.png", draw_gas_cell(c1, c2, False))
            write_item_model(lid)
            zh[f"item.annihilation.{lid}"] = f"3N {el_zh}相酸浸母液瓶 (PLS)"
            en[f"item.annihilation.{lid}"] = f"3N {el_en} Pregnant Leach Liquor"

        rid = f"{el_id}_refined_dust"
        save_png(itex / f"{rid}.png", draw_powder(c1, c2, False, white_sparks=is_void))
        write_item_model(rid)
        zh[f"item.annihilation.{rid}"] = f"{grade_tag} 高纯{el_zh}相精炼晶粉"
        en[f"item.annihilation.{rid}"] = f"{grade_tag} Refined {el_en} Crystal"

        comp_id = f"{el_id}_compact"
        strip, ft = make_animated_strip(lambda p, eid=el_id, a=c1, b=c2: draw_eigen_compact_frame(eid, a, b, p), frametime=2)
        save_png(itex / f"{comp_id}.png", strip, animated_frametime=ft)
        write_item_model(comp_id)
        zh[f"item.annihilation.{comp_id}"] = f"本征[{el_zh}]稳态压块"
        en[f"item.annihilation.{comp_id}"] = f"Eigen-{el_en} Sintered Compact"

        mchip = f"{el_id}_mastery_chip"
        save_png(itex / f"{mchip}.png", draw_chip(c1, c2, el_id=el_id))
        write_item_model(mchip)
        zh[f"item.annihilation.{mchip}"] = f"上古[{el_zh}相]统御定标芯片"
        en[f"item.annihilation.{mchip}"] = f"Ancient {el_en} Mastery Calibration Chip"

        sc_block = f"sanctum_core_{el_id}"
        save_png(btex / f"{sc_block}.png", draw_sanctum_core(el_id, c1, c2))
        write_json(GEN_ASSETS / "models" / "block" / f"{sc_block}.json", {
            "parent": "minecraft:block/cube_all",
            "textures": {"all": f"annihilation:block/{sc_block}"}
        })
        write_json(GEN_ASSETS / "blockstates" / f"{sc_block}.json", {
            "variants": {
                "awakened=false": {"model": f"annihilation:block/{sc_block}"},
                "awakened=true": {"model": f"annihilation:block/{sc_block}"}
            }
        })
        write_json(GEN_ASSETS / "models" / "item" / f"{sc_block}.json", {
            "parent": f"annihilation:block/{sc_block}"
        })
        write_block_loot(sc_block)
        pickaxe_blocks.append(sc_block)
        zh[f"block.annihilation.{sc_block}"] = f"上古[{el_zh}相]分研谐振锚点"
        en[f"block.annihilation.{sc_block}"] = f"Ancient {el_en} Sanctum Resonance Core"

        b_zh, b_en, r_zh, r_en, a_zh, a_en = WEAPONS_TABLE[el_id]
        save_png(itex / f"{el_id}_blade.png", draw_blade(el_id, c1, c2))
        write_item_model(f"{el_id}_blade", parent="minecraft:item/handheld")
        zh[f"item.annihilation.{el_id}_blade"] = b_zh
        en[f"item.annihilation.{el_id}_blade"] = b_en

        save_png(itex / f"{el_id}_railbow.png", draw_railbow(el_id, c1, c2))
        write_item_model(f"{el_id}_railbow", parent="minecraft:item/handheld")
        zh[f"item.annihilation.{el_id}_railbow"] = r_zh
        en[f"item.annihilation.{el_id}_railbow"] = r_en

        save_png(itex / f"{el_id}_artifact.png", draw_artifact(el_id, c1, c2))
        write_item_model(f"{el_id}_artifact", parent="minecraft:item/generated")
        zh[f"item.annihilation.{el_id}_artifact"] = a_zh
        en[f"item.annihilation.{el_id}_artifact"] = a_en

    # 7) 以太供能三件套（三级独立机械结构）+ 湮灭剑甲
    cores = [
        ("energy_recovery_interface", "能量恢复接口", "Energy Recovery Interface", 1),
        ("energy_recovery_protocol", "能量恢复协议", "Energy Recovery Protocol", 2),
        ("energy_recovery_transmission", "能量恢复传输", "Energy Recovery Transmission", 3),
    ]
    for cid, n_zh, n_en, tier in cores:
        strip, ft = make_animated_strip(lambda p, t=tier: draw_recovery_core_frame(t, p), frametime=2)
        save_png(itex / f"{cid}.png", strip, animated_frametime=ft)
        write_item_model(cid)
        zh[f"item.annihilation.{cid}"] = n_zh
        en[f"item.annihilation.{cid}"] = n_en

    sw_strip, sw_ft = make_animated_strip(draw_annihilation_sword_frame, frametime=2)
    save_png(itex / "annihilation_sword.png", sw_strip, animated_frametime=sw_ft)
    write_item_model("annihilation_sword", parent="minecraft:item/handheld")
    zh["item.annihilation.annihilation_sword"] = "湮灭之剑"
    en["item.annihilation.annihilation_sword"] = "Annihilation Sword"

    for slot_k, n_zh, n_en in [
        ("helmet", "湮灭视界头盔", "Annihilation Horizon Helmet"),
        ("chestplate", "湮灭奇点胸甲", "Annihilation Singularity Chestplate"),
        ("leggings", "湮灭相位护腿", "Annihilation Phase Leggings"),
        ("boots", "湮灭反重力战靴", "Annihilation Antigravity Boots"),
    ]:
        aid = f"annihilation_{slot_k}"
        st, ft = make_animated_strip(lambda p, k=slot_k: draw_armor_icon_frame(k, p), frametime=2)
        save_png(itex / f"{aid}.png", st, animated_frametime=ft)
        write_item_model(aid)
        zh[f"item.annihilation.{aid}"] = n_zh
        en[f"item.annihilation.{aid}"] = n_en

    for egg_id, n_zh, n_en in [
        ("voidspawn_spawn_egg", "噬元生物刷怪蛋", "Voidspawn Spawn Egg"),
        ("sanctum_guardian_spawn_egg", "上古防卫构装体刷怪蛋", "Sanctum Guardian Spawn Egg"),
        ("aether_devourer_spawn_egg", "以太吞噬者刷怪蛋", "Aether Devourer Spawn Egg"),
    ]:
        write_item_model(egg_id, parent="minecraft:item/template_spawn_egg")
        zh[f"item.annihilation.{egg_id}"] = n_zh
        en[f"item.annihilation.{egg_id}"] = n_en

    # 8) 结构装饰方块 + 15 台差异化前面板机器方块
    deco_blocks = [
        ("aether_crystal_block", "以太相位晶块", "Aether Phase Crystal Block", lambda p: draw_aether_octahedron_frame(p, False), True),
        ("magnetic_confinement_ring", "超导磁约束环", "Superconducting Magnetic Confinement Ring", lambda p: draw_dual_intermediate_frame("baryon_confinement_lining", p), False),
        ("singularity_stabilizer", "视界奇点稳定器", "Event Horizon Singularity Stabilizer", lambda p: draw_aether_octahedron_frame(p, True), True),
        ("infinite_aether", "无限液态以太源", "Infinite Liquid Aether Source", lambda p: draw_aether_octahedron_frame(p, False), True),
        ("aether_altar_core", "以太相位祭坛核心", "Aether Phase Altar Core", lambda p: draw_eigen_compact_frame("voido", (16, 16, 18), (255, 255, 255), p), True),
    ]
    for bid, n_zh, n_en, fn, anim in deco_blocks:
        if anim:
            strip, ft = make_animated_strip(fn, frametime=2)
            save_png(btex / f"{bid}.png", strip, animated_frametime=ft)
        else:
            save_png(btex / f"{bid}.png", fn(0.0))
        write_simple_cube_block(bid)
        pickaxe_blocks.append(bid)
        zh[f"block.annihilation.{bid}"] = n_zh
        en[f"block.annihilation.{bid}"] = n_en

    for mid, n_zh, n_en, acc in MACHINES:
        write_machine_block_assets(mid, acc)
        pickaxe_blocks.append(mid)
        zh[f"block.annihilation.{mid}"] = n_zh
        en[f"block.annihilation.{mid}"] = n_en

    generate_ueg_gui_png(RES_ASSETS / "textures" / "gui" / "machines" / "aether_chemical_unit.png")
    generate_entity_and_armor_textures()
    synthesize_aether_pulse_ogg()
    update_lang_and_tags(zh, en, pickaxe_blocks)
    print("Regenerated all v5.1 exact-palette & distinctive-silhouette textures cleanly!")


if __name__ == "__main__":
    main()
