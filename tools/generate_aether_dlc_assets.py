#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
《湮灭物质 Annihilation》×《以太纪元 Aether Era》全量原创资产、UEG 界面、配方、世界生成与进度树生成器。
铁律：
1. 100% 纯程序化原创生成，绝不复制任何外部废案二进制文件；
2. 严禁使用微软雅黑等商业受限字体（预览图仅使用像素绘制或开源思源黑体）；
3. 增量合并至 lang / tags，绝不破坏主干已有资产。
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

ELEMENTS = [
    # (id, zh, en, era, primary_rgb, secondary_rgb)
    ("pyro", "火", "Pyro", 3, (255, 77, 41), (255, 196, 102)),
    ("cryo", "冰", "Cryo", 3, (76, 230, 255), (220, 255, 255)),
    ("hydro", "水", "Hydro", 3, (41, 133, 255), (158, 212, 255)),
    ("electro", "雷", "Electro", 3, (184, 77, 255), (242, 184, 255)),
    ("anemo", "风", "Anemo", 4, (77, 255, 204), (214, 255, 242)),
    ("geo", "地", "Geo", 4, (229, 184, 46), (255, 240, 166)),
    ("dendro", "木", "Dendro", 4, (56, 201, 78), (166, 255, 173)),
    ("optico", "光", "Optico", 4, (255, 242, 117), (255, 255, 255)),
    ("birtho", "生", "Birtho", 5, (71, 242, 150), (217, 255, 232)),
    ("deatho", "凋", "Deatho", 5, (158, 90, 71), (224, 176, 158)),
    ("voido", "空", "Voido", 5, (82, 56, 168), (200, 184, 255)),
]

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
    ("industrial_electrolyzer", "工业氯碱与炼铝电解槽", "Industrial Chlor-Alkali & Hall Electrolyzer", (45, 195, 255)),
    ("chemical_leaching_reactor", "衬铅湿法酸浸与氟化釜", "Lead-Lined Acid Leaching & Fluorination Reactor", (190, 230, 60)),
    ("element_purifier", "EP 环境多相捕集塔", "Element Purifier (EP Spectrum Tower)", (60, 240, 180)),
    ("mixer_settler_bank", "P507 逆流串级萃取箱", "P507 Counter-Current Mixer-Settler Bank", (255, 155, 50)),
    ("cryogenic_distillation_column", "林德双塔深冷精馏塔", "Linde Cryogenic Distillation Column (ASU)", (90, 235, 255)),
    ("czochralski_puller", "柴氏悬浮区熔单晶炉", "Czochralski Single-Crystal Puller", (255, 235, 110)),
    ("supercritical_lyophilizer", "超临界萃取与真空冻干机", "Supercritical CO2 & Vacuum Lyophilizer", (75, 225, 120)),
    ("hip_element_compressor", "EC 热等静压烧结机", "Element Compressor (HIP Sintering Press)", (180, 110, 255)),
    ("aether_phase_reactor", "以太相位虹吸与潘宁阱", "Aether Phase Siphon & Penning Trap", (165, 80, 255)),
    ("matter_compressor", "重子物质压缩机", "Baryonic Matter Compressor", (130, 165, 210)),
    ("antimatter_collector", "高空反物质捕集器", "High-Altitude Antimatter Collector", (235, 90, 255)),
    ("annihilation_chamber", "正反物质湮灭反应腔", "Matter-Antimatter Annihilation Chamber", (255, 55, 95)),
    ("singularity_press", "视界奇点压制机", "Event Horizon Singularity Press", (255, 35, 80)),
    ("void_creation_furnace", "空元造物炉", "Void Creation Furnace", (255, 45, 115)),
    ("world_gene_bank", "世界基因库复苏终端", "World Gene Bank Terminal", (80, 255, 185)),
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
# 1. 像素贴图绘制原语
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
    # 阀门顶盖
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


def draw_powder(c1, c2, coarse=False):
    im = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    px = im.load()
    outline = (*mix(c1, (15, 18, 24), 0.55), 255)
    for y in range(4, 14):
        span = min(6, (y - 2) if y < 10 else (15 - y))
        for x in range(8 - span, 8 + span):
            dist = abs(x - 7.5) + abs(y - 9.5)
            if dist > 6.8:
                continue
            if dist > 5.4:
                px[x, y] = outline
            else:
                t = ((x * 7 + y * 13) % 9) / 8.0
                if coarse and (x + y) % 3 == 0:
                    px[x, y] = (*c2, 255)
                else:
                    px[x, y] = (*mix(c1, c2, t * 0.75), 255)
    return im


def draw_ingot_frame(c1, c2, phase=0.0):
    im = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    px = im.load()
    border = (*mix(c1, (12, 10, 22), 0.62), 255)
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


def draw_compact_frame(c1, c2, phase=0.0):
    im = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    px = im.load()
    rim = (38, 44, 58, 255)
    metal = (118, 130, 148, 255)
    pulse = 0.5 + 0.5 * math.sin(phase * math.tau)
    for y in range(2, 14):
        for x in range(2, 14):
            if (x in (2, 13) and y in (2, 13)):
                continue
            if x in (2, 13) or y in (2, 13):
                px[x, y] = rim
            elif x in (3, 12) or y in (3, 12):
                px[x, y] = (*mix(c1, (255, 255, 255), 0.35 * pulse), 255) if (x + y) % 3 == 0 else metal
            else:
                rad = math.hypot(x - 7.5, y - 7.5)
                glow = max(0.0, 1.0 - rad / 5.5)
                col = mix(c1, c2, min(1.0, glow * (0.55 + 0.45 * pulse)))
                px[x, y] = (*col, 255)
    return im


def draw_chip(c1, c2):
    im = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    px = im.load()
    pcb = (22, 34, 46, 255)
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
            elif 5 <= x <= 10 and 5 <= y <= 10:
                px[x, y] = (*c2, 255) if (x in (6, 9) and y in (6, 9)) else (*c1, 255)
            else:
                px[x, y] = (*c1, 255) if (x == 7 or y == 7) else pcb
    return im


def draw_blade(c1, c2):
    im = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    px = im.load()
    hilt = (44, 50, 64, 255)
    edge_d = (*mix(c1, (15, 15, 25), 0.55), 255)
    # 握柄
    for i in range(1, 5):
        px[i, 15 - i] = hilt
        if i == 1:
            px[1, 15] = (*c2, 255)
    # 护手
    for d in range(-2, 3):
        px[4 + d, 11 + d] = hilt
    px[4, 11] = (*c2, 255)
    # 剑刃 (向右上延伸)
    for i in range(5, 15):
        bx, by = i, 15 - i
        px[bx, by] = (*c2, 255)
        if bx - 1 >= 0:
            px[bx - 1, by] = (*c1, 255)
        if by + 1 < 16:
            px[bx, by + 1] = edge_d
    px[15, 0] = (*c2, 255)
    return im


def draw_railbow(c1, c2):
    im = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    px = im.load()
    frame = (48, 56, 70, 255)
    beam = (*c2, 255)
    accent = (*c1, 255)
    # 弓臂弧线
    arc = [(3, 1), (2, 2), (2, 3), (3, 4), (4, 5), (5, 6), (6, 7), (7, 8), (8, 9), (9, 10), (10, 11), (11, 12), (12, 13), (13, 13), (14, 12)]
    for (x, y) in arc:
        px[x, y] = accent
        if x + 1 < 16 and y + 1 < 16:
            px[x, min(15, y + 1)] = frame
    # 激光弦与导轨能量束
    for i in range(3, 13):
        px[3, i] = (160, 230, 255, 200)
        px[i, 12] = (160, 230, 255, 200)
    for i in range(3, 14):
        px[i, 15 - i] = beam
    return im


def draw_artifact(c1, c2):
    im = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    px = im.load()
    ring = (62, 72, 92, 255)
    for y in range(2, 14):
        for x in range(2, 14):
            r = math.hypot(x - 7.5, y - 7.5)
            if 4.6 <= r <= 5.8:
                px[x, y] = (*c1, 255) if (x + y) % 2 == 0 else ring
            elif r <= 3.3:
                px[x, y] = (*c2, 255) if r < 1.6 else (*c1, 255)
    px[7, 1] = (*c2, 255)
    px[8, 14] = (*c2, 255)
    px[1, 8] = (*c2, 255)
    px[14, 7] = (*c2, 255)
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
    # 奇点护手核心
    for dx in range(-2, 3):
        for dy in range(-2, 3):
            if abs(dx) + abs(dy) <= 2:
                px[4 + dx, 11 + dy] = (*cyan, 255) if (dx == 0 and dy == 0) else (*crimson, 255)
    # 宽幅裂空剑身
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
    else:  # boots
        for y in range(6, 14):
            for x in range(2, 14):
                if 7 <= x <= 8:
                    continue
                if y < 10 and (x == 2 or x == 13):
                    continue
                px[x, y] = trim if y == 13 else (visor if y == 8 else plate)
    return im


def draw_machine_faces(accent_rgb, lit=False):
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
    screen_col = (*accent_rgb, 255) if lit else (*mix(accent_rgb, (15, 22, 30), 0.65), 255)
    glow_col = (240, 252, 255, 255) if lit else (*accent_rgb, 255)
    for y in range(3, 10):
        for x in range(3, 13):
            if x in (3, 12) or y in (3, 9):
                fpx[x, y] = (10, 14, 20, 255)
            else:
                fpx[x, y] = glow_col if (lit and y == 6 and x % 2 == 0) else screen_col
    # 底部通风百叶窗与状态灯
    for x in range(4, 12):
        fpx[x, 12] = (12, 16, 22, 255)
    fpx[12, 11] = (60, 255, 160, 255) if lit else (255, 160, 40, 255)
    return side, top, front


def draw_sanctum_core(c1, c2):
    im = Image.new("RGBA", (16, 16), (18, 22, 30, 255))
    px = im.load()
    for y in range(16):
        for x in range(16):
            if x in (0, 15) or y in (0, 15):
                px[x, y] = (10, 12, 18, 255)
            elif abs(x - 7.5) + abs(y - 7.5) <= 4.5:
                px[x, y] = (*c2, 255) if abs(x - 7.5) + abs(y - 7.5) <= 2.0 else (*c1, 255)
            elif x in (2, 13) or y in (2, 13):
                px[x, y] = (*mix(c1, (40, 48, 62), 0.5), 255)
    return im


def generate_ueg_gui_png(path: Path):
    """生成 256×256 的 UEG 工业终端底图（严格对齐 210×204 面板与全部槽位/储罐/光谱框坐标）"""
    im = Image.new("RGBA", (256, 256), (0, 0, 0, 0))
    draw = ImageDraw.Draw(im)
    w, h = 210, 204
    # 外框深空装甲板
    draw.rectangle([0, 0, w - 1, h - 1], fill=(12, 17, 25, 250), outline=(66, 98, 132, 255), width=2)
    # 顶栏标题带
    draw.rectangle([3, 3, w - 4, 21], fill=(18, 28, 42, 255), outline=(42, 68, 96, 255))
    # 工艺工作舱背景
    draw.rectangle([8, 25, w - 9, 114], fill=(10, 15, 22, 255), outline=(36, 56, 80, 255))
    # 背包舱背景
    draw.rectangle([8, 117, w - 9, h - 6], fill=(14, 20, 30, 255), outline=(36, 56, 80, 255))

    def slot_box(sx, sy):
        # MC 槽位图标在 (sx, sy) 16×16，外框为 (sx-1, sy-1, sx+16, sy+16)
        draw.rectangle([sx - 1, sy - 1, sx + 16, sy + 16], fill=(7, 11, 17, 255), outline=(58, 88, 118, 255))

    # 3 输入槽 + 2 输出槽 + 1 流体桶槽
    for sy in (34, 54, 74):
        slot_box(42, sy)
    for sy in (44, 66):
        slot_box(126, sy)
    slot_box(16, 84)

    # 进料储罐框 (15, 34, 18×44)、出料储罐框 (150, 34, 18×44)、储能柱框 (176, 34, 16×58)
    draw.rectangle([15, 34, 15 + 17, 34 + 43], fill=(6, 10, 16, 255), outline=(52, 112, 148, 255))
    draw.rectangle([150, 34, 150 + 17, 34 + 43], fill=(6, 10, 16, 255), outline=(52, 112, 148, 255))
    draw.rectangle([176, 34, 176 + 15, 34 + 57], fill=(6, 10, 16, 255), outline=(88, 128, 168, 255))

    # 玩家背包 9×3 + 快捷栏 9 (invLeft=25, invTop=122)
    for r in range(3):
        for c in range(9):
            slot_box(25 + c * 18, 122 + r * 18)
    for c in range(9):
        slot_box(25 + c * 18, 122 + 58)

    save_png(path, im)


def generate_entity_and_armor_textures():
    ent_dir = RES_ASSETS / "textures" / "entity"
    ensure_dir(ent_dir)

    # 1) 以太吞噬者 64×64 深钛金装甲 + 青紫印刷能量电路
    dev_base = Image.new("RGBA", (64, 64), (18, 22, 34, 255))
    dev_glow = Image.new("RGBA", (64, 64), (0, 0, 0, 0))
    bpx, gpx = dev_base.load(), dev_glow.load()
    for y in range(64):
        for x in range(64):
            if (x % 8 == 0) or (y % 8 == 0):
                bpx[x, y] = (34, 42, 62, 255)
            if (x + y) % 11 == 0 or (x % 8 == 4 and y % 4 == 0):
                bpx[x, y] = (56, 225, 245, 255)
                gpx[x, y] = (235, 245, 255, 255)
            elif (x * 3 + y) % 17 == 0:
                bpx[x, y] = (176, 88, 255, 255)
                gpx[x, y] = (210, 165, 255, 220)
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

    # 3) 噬元生物 64×64
    vs_base = Image.new("RGBA", (64, 64), (24, 12, 42, 255))
    vs_glow = Image.new("RGBA", (64, 64), (0, 0, 0, 0))
    vb, vg = vs_base.load(), vs_glow.load()
    for y in range(64):
        for x in range(64):
            if (x * 5 + y * 7) % 9 == 0:
                vb[x, y] = (64, 245, 230, 255)
                vg[x, y] = (80, 255, 240, 255)
            elif (x + y) % 5 == 0:
                vb[x, y] = (155, 55, 235, 255)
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
    """纯原创数学合成高维相位谐振音效并编码为 Ogg Vorbis"""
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


# ---------------------------------------------------------------------------
# 2. 模型、BlockState、战利品表与挖掘标签生成
# ---------------------------------------------------------------------------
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
    side, top, front_off = draw_machine_faces(accent_rgb, lit=False)
    _, _, front_on = draw_machine_faces(accent_rgb, lit=True)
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


# ---------------------------------------------------------------------------
# 3. 配方、世界生成与 32 节点全链路进度树
# ---------------------------------------------------------------------------
def write_machine_recipe(machine_type: str, name: str, ings: list, counts: list, out_id: str, out_count: int = 1):
    write_json(GEN_DATA / "recipe" / machine_type / f"{name}.json", {
        "type": f"annihilation:{machine_type}",
        "ingredients": [{"item": i} for i in ings],
        "counts": counts,
        "output": {"id": out_id, "count": out_count}
    })


def write_shaped(name: str, pattern: list, key: dict, out_id: str, count: int = 1):
    k_obj = {k: {"item": v} for k, v in key.items()}
    write_json(GEN_DATA / "recipe" / f"{name}.json", {
        "type": "minecraft:crafting_shaped",
        "category": "misc",
        "pattern": pattern,
        "key": k_obj,
        "result": {"id": out_id, "count": count}
    })


def write_smelting(name: str, in_id: str, out_id: str, xp: float = 0.2, time: int = 200):
    write_json(GEN_DATA / "recipe" / f"{name}.json", {
        "type": "minecraft:smelting",
        "category": "misc",
        "ingredient": {"item": in_id},
        "result": {"id": out_id, "count": 1},
        "experience": xp,
        "cookingtime": time
    })


def generate_all_recipes_and_worldgen():
    # 1) 世界生成：上古分研遗迹 configured_feature & placed_feature
    write_json(RES_DATA / "worldgen" / "configured_feature" / "aether_sanctum.json", {
        "type": "annihilation:aether_sanctum",
        "config": {}
    })
    write_json(RES_DATA / "worldgen" / "placed_feature" / "aether_sanctum.json", {
        "feature": "annihilation:aether_sanctum",
        "placement": [
            {"type": "minecraft:rarity_filter", "chance": 32},
            {"type": "minecraft:in_square"},
            {"type": "minecraft:heightmap", "heightmap": "WORLD_SURFACE_WG"},
            {"type": "minecraft:biome"}
        ]
    })

    # 2) 热敏元素高温误烧成碳化废灰（原版熔炉 + 电炉 Mk.1~5 自动继承！）
    for labile in ("dendro", "birtho", "deatho"):
        write_smelting(f"thermal_degrade_{labile}_crude", f"annihilation:{labile}_crude_concentrate", "annihilation:carbon_ash_slag", 0.0, 100)
        write_smelting(f"thermal_degrade_{labile}_refined", f"annihilation:{labile}_refined_dust", "annihilation:carbon_ash_slag", 0.0, 100)

    # 3) 离心机新增真实核化工与盐硫富集配方
    write_machine_recipe("centrifuge", "uf6_enrichment", ["annihilation:uf6_gas_cell"], [1], "annihilation:enriched_uranium", 3)
    write_machine_recipe("centrifuge", "brine_salt_from_sand", ["minecraft:sand"], [4], "annihilation:brine_salt", 2)
    write_machine_recipe("centrifuge", "sulfur_from_coal_dust", ["annihilation:coal_dust"], [2], "annihilation:sulfur_dust", 1)

    # 4) 全面填满 Mk.V 7 并行机器（Plate Press / Gear Cutter / Coil Former / Crusher / Electric Furnace Mk.5）
    metals = [
        ("copper", "minecraft:copper_ingot"),
        ("iron", "minecraft:iron_ingot"),
        ("gold", "minecraft:gold_ingot"),
        ("tin", "annihilation:tin_ingot"),
        ("silver", "annihilation:silver_ingot"),
        ("aluminium", "annihilation:aluminium_ingot"),
        ("lead", "annihilation:lead_ingot"),
        ("nickel", "annihilation:nickel_ingot"),
        ("cobalt", "annihilation:cobalt_ingot"),
        ("chromium", "annihilation:chromium_ingot"),
        ("tungsten", "annihilation:tungsten_ingot"),
        ("lithium", "annihilation:lithium_ingot"),
        ("steel", "annihilation:steel_ingot"),
        ("thundervein_alloy", "annihilation:thundervein_alloy_ingot"),
        ("duskshade_alloy", "annihilation:duskshade_alloy_ingot"),
        ("starheart_alloy", "annihilation:starheart_alloy_ingot"),
        ("voidreach_alloy", "annihilation:voidreach_alloy_ingot"),
        ("annihilation_alloy", "annihilation:annihilation_alloy_ingot"),
        ("aether", "annihilation:aether_ingot"),
    ]
    for m_key, ingot_id in metals:
        write_machine_recipe("plate_press_mk5", f"{m_key}_plate", [ingot_id], [1], f"annihilation:{m_key}_plate", 1)
        if m_key != "iron":
            write_machine_recipe("gear_cutter_mk5", f"{m_key}_gear", [ingot_id], [4], f"annihilation:{m_key}_gear", 1)
        else:
            write_machine_recipe("gear_cutter_mk5", "iron_gear", [ingot_id], [4], "annihilation:iron_gear", 1)
        write_machine_recipe("coil_former_mk5", f"{m_key}_coil", [ingot_id], [2], f"annihilation:{m_key}_coil", 1)
        write_machine_recipe("electric_furnace_mk5", f"{m_key}_ingot", [f"annihilation:{m_key}_dust"], [1], ingot_id, 1)

    # Mk.4 也支持以太锭基础加工
    write_machine_recipe("plate_press_mk4", "aether_plate", ["annihilation:aether_ingot"], [1], "annihilation:aether_plate", 1)
    write_machine_recipe("gear_cutter_mk4", "aether_gear", ["annihilation:aether_ingot"], [4], "annihilation:aether_gear", 1)
    write_machine_recipe("coil_former_mk4", "aether_coil", ["annihilation:aether_ingot"], [2], "annihilation:aether_coil", 1)
    write_machine_recipe("electric_furnace_mk4", "aether_ingot", ["annihilation:aether_dust"], [1], "annihilation:aether_ingot", 1)

    # 半导体硅锭线切割晶圆（Gear Cutter Mk.4 / Mk.5 精密线切）
    write_machine_recipe("gear_cutter_mk4", "silicon_wafer_slicing", ["annihilation:raw_silicon_boule"], [1], "annihilation:silicon_wafer", 4)
    write_machine_recipe("gear_cutter_mk5", "silicon_wafer_slicing", ["annihilation:raw_silicon_boule"], [1], "annihilation:silicon_wafer", 6)
    write_machine_recipe("crusher_mk5", "aether_ingot_to_dust", ["annihilation:aether_ingot"], [1], "annihilation:aether_dust", 1)
    write_machine_recipe("crusher_mk3", "pyrite_sulfur_from_netherrack", ["minecraft:netherrack"], [4], "annihilation:sulfur_dust", 2)
    write_machine_recipe("crusher_mk5", "pyrite_sulfur_from_netherrack", ["minecraft:netherrack"], [2], "annihilation:sulfur_dust", 2)

    # 5) Alloy Smelter Mk.3 ~ Mk.5 高阶工业与奇点终局大合龙配方！
    for mk in ("alloy_smelter_mk3", "alloy_smelter_mk4", "alloy_smelter_mk5"):
        write_machine_recipe(mk, "starheart_alloy_elemental", [
            "annihilation:duskshade_alloy_ingot",
            "annihilation:aluminium_ingot",
            "annihilation:silver_ingot",
            "annihilation:pyro_compact",
            "annihilation:cryo_compact"
        ], [1, 3, 3, 1, 1], "annihilation:starheart_alloy_ingot", 2)

    for mk in ("alloy_smelter_mk4", "alloy_smelter_mk5"):
        write_machine_recipe(mk, "voidreach_alloy_elemental", [
            "annihilation:starheart_alloy_ingot",
            "annihilation:tungsten_ingot",
            "annihilation:chromium_ingot",
            "annihilation:cobalt_ingot",
            "annihilation:optico_compact",
            "annihilation:antimatter_clump"
        ], [1, 3, 3, 3, 1, 1], "annihilation:voidreach_alloy_ingot", 2)

        write_machine_recipe(mk, "aether_ingot_smelt", [
            "annihilation:aether_dust",
            "annihilation:starheart_alloy_ingot",
            "annihilation:fluorite_dust",
            "annihilation:etched_phase_wafer"
        ], [2, 1, 2, 1], "annihilation:aether_ingot", 2)

    # ★ 同事钦定 E5 终局 7 槽奇点铸造《湮灭合金锭》！
    write_machine_recipe("alloy_smelter_mk5", "annihilation_alloy", [
        "annihilation:annihilation_singularity",
        "annihilation:voidreach_alloy_ingot",
        "annihilation:tungsten_ingot",
        "annihilation:aether_ingot",
        "annihilation:voido_compact",
        "annihilation:warp_prism",
        "annihilation:superconducting_coil"
    ], [1, 1, 3, 1, 1, 1, 1], "annihilation:annihilation_alloy_ingot", 2)

    # 6) 基础组件与 15 台新机器 + 结构块工作台合成表
    write_shaped("empty_gas_cell", [" T ", "TGT", " T "],
                 {"T": "annihilation:tin_plate", "G": "minecraft:glass_pane"}, "annihilation:empty_gas_cell", 4)
    write_shaped("phase_circuit", ["CPC", "WEW", "AGA"], {
        "C": "annihilation:superconducting_coil",
        "P": "annihilation:etched_phase_wafer",
        "W": "minecraft:redstone",
        "E": "annihilation:starheart_alloy_plate",
        "A": "annihilation:silver_coil",
        "G": "minecraft:gold_plate" if False else "annihilation:gold_plate"
    }, "annihilation:phase_circuit", 2)

    write_shaped("aether_crystal_block", ["AAA", "AAA", "AAA"],
                 {"A": "annihilation:aether_ingot"}, "annihilation:aether_crystal_block", 1)

    write_shaped("industrial_electrolyzer", ["CPC", "GCG", "SPS"], {
        "C": "annihilation:copper_coil", "P": "annihilation:steel_plate",
        "G": "minecraft:glass", "S": "annihilation:tin_plate"
    }, "annihilation:industrial_electrolyzer", 1)

    write_shaped("chemical_leaching_reactor", ["LPL", "GCG", "LML"], {
        "L": "annihilation:lead_plate", "P": "annihilation:nickel_gear",
        "G": "minecraft:glass", "C": "annihilation:steel_casing", "M": "annihilation:thundervein_alloy_coil"
    }, "annihilation:chemical_leaching_reactor", 1)

    write_shaped("element_purifier", ["AZA", "DCD", "EFE"], {
        "A": "annihilation:aluminium_plate", "Z": "annihilation:zeolite_sieve_empty",
        "D": "annihilation:duskshade_alloy_plate", "C": "annihilation:duskshade_alloy_casing",
        "E": "annihilation:silver_coil", "F": "minecraft:hopper"
    }, "annihilation:element_purifier", 1)

    write_shaped("mixer_settler_bank", ["LGL", "DCD", "NPN"], {
        "L": "annihilation:lead_plate", "G": "minecraft:glass",
        "D": "annihilation:duskshade_alloy_gear", "C": "annihilation:duskshade_alloy_casing",
        "N": "annihilation:nickel_plate", "P": "annihilation:p507_extractant_cell"
    }, "annihilation:mixer_settler_bank", 1)

    write_shaped("cryogenic_distillation_column", ["ABA", "ACA", "SCS"], {
        "A": "annihilation:aluminium_plate", "B": "annihilation:coolant_bucket",
        "C": "annihilation:duskshade_alloy_casing", "S": "annihilation:silver_coil"
    }, "annihilation:cryogenic_distillation_column", 1)

    write_shaped("czochralski_puller", ["WGW", "SCS", "TPT"], {
        "W": "annihilation:tungsten_plate", "G": "minecraft:tinted_glass",
        "S": "annihilation:starheart_alloy_coil", "C": "annihilation:starheart_alloy_plate",
        "T": "annihilation:chromium_plate", "P": "annihilation:quartz_dust"
    }, "annihilation:czochralski_puller", 1)

    write_shaped("supercritical_lyophilizer", ["CHC", "SGS", "WBW"], {
        "C": "annihilation:chromium_plate", "H": "annihilation:cobalt_gear",
        "S": "annihilation:starheart_alloy_plate", "G": "annihilation:coolant_bucket",
        "W": "annihilation:tungsten_coil", "B": "annihilation:duskshade_alloy_casing"
    }, "annihilation:supercritical_lyophilizer", 1)

    write_shaped("hip_element_compressor", ["WTW", "PCP", "WGW"], {
        "W": "annihilation:tungsten_plate", "T": "minecraft:piston",
        "P": "annihilation:starheart_alloy_plate", "C": "annihilation:duskshade_alloy_casing",
        "G": "annihilation:cobalt_gear"
    }, "annihilation:hip_element_compressor", 1)

    write_shaped("aether_phase_reactor", ["VSV", "PCP", "WEW"], {
        "V": "annihilation:voidreach_alloy_plate", "S": "annihilation:phase_engine_scrap",
        "P": "annihilation:phase_circuit", "C": "annihilation:starheart_alloy_coil",
        "W": "annihilation:tungsten_plate", "E": "annihilation:stellar_first_wall"
    }, "annihilation:aether_phase_reactor", 1)

    write_shaped("matter_compressor", ["SPS", "GCG", "SIS"], {
        "S": "annihilation:starheart_alloy_plate", "P": "minecraft:piston",
        "G": "annihilation:starheart_alloy_gear", "C": "annihilation:duskshade_alloy_casing",
        "I": "minecraft:iron_block"
    }, "annihilation:matter_compressor", 1)

    write_shaped("antimatter_collector", ["VGV", "BCB", "VPV"], {
        "V": "annihilation:starheart_alloy_plate", "G": "minecraft:glass",
        "B": "annihilation:baryon_confinement_lining", "C": "annihilation:starheart_alloy_coil",
        "P": "annihilation:phase_circuit"
    }, "annihilation:antimatter_collector", 1)

    write_shaped("magnetic_confinement_ring", ["WCW", "CSC", "WCW"], {
        "W": "annihilation:tungsten_plate", "C": "annihilation:superconducting_coil",
        "S": "annihilation:voidreach_alloy_plate"
    }, "annihilation:magnetic_confinement_ring", 2)

    write_shaped("singularity_stabilizer", ["VPV", "CEC", "VWV"], {
        "V": "annihilation:voidreach_alloy_plate", "P": "annihilation:phase_circuit",
        "C": "annihilation:superconducting_coil", "E": "minecraft:end_crystal",
        "W": "annihilation:warp_prism"
    }, "annihilation:singularity_stabilizer", 1)

    write_shaped("annihilation_chamber", ["VSV", "MCM", "VPV"], {
        "V": "annihilation:voidreach_alloy_plate", "S": "annihilation:stellar_first_wall",
        "M": "annihilation:magnetic_confinement_ring", "C": "annihilation:baryon_confinement_lining",
        "P": "annihilation:phase_circuit"
    }, "annihilation:annihilation_chamber", 1)

    write_shaped("singularity_press", ["VAV", "PSP", "VWV"], {
        "V": "annihilation:voidreach_alloy_plate", "A": "annihilation:annihilation_ingot",
        "P": "annihilation:singularity_stabilizer", "S": "minecraft:anvil",
        "W": "annihilation:tungsten_block"
    }, "annihilation:singularity_press", 1)

    write_shaped("aether_altar_core", ["APA", "VSV", "ACA"], {
        "A": "annihilation:aether_plate", "P": "annihilation:warp_prism",
        "V": "annihilation:voidreach_alloy_plate", "S": "annihilation:annihilation_singularity",
        "C": "annihilation:phase_circuit"
    }, "annihilation:aether_altar_core", 1)

    # E6 毕业双终端：空元造物炉 + 世界基因库
    write_shaped("void_creation_furnace", ["ARA", "SCS", "APA"], {
        "A": "annihilation:annihilation_alloy_plate", "R": "annihilation:rogue_phase_core",
        "S": "annihilation:annihilation_singularity", "C": "annihilation:voido_compact",
        "P": "annihilation:aether_coil"
    }, "annihilation:void_creation_furnace", 1)

    write_shaped("world_gene_bank", ["ABA", "GWG", "ADA"], {
        "A": "annihilation:annihilation_alloy_plate", "B": "annihilation:birtho_compact",
        "G": "annihilation:dendro_compact", "W": "annihilation:world_gene_seed",
        "D": "annihilation:hydro_compact"
    }, "annihilation:world_gene_bank", 1)

    # 7) 超模《湮灭之剑》与《湮灭四件套神装》合成表
    write_shaped("annihilation_sword", [" A ", " A ", " S "], {
        "A": "annihilation:annihilation_alloy_ingot",
        "S": "annihilation:annihilation_singularity"
    }, "annihilation:annihilation_sword", 1)

    write_shaped("annihilation_helmet", ["AAA", "ASA"], {
        "A": "annihilation:annihilation_alloy_plate", "S": "annihilation:annihilation_singularity"
    }, "annihilation:annihilation_helmet", 1)
    write_shaped("annihilation_chestplate", ["ASA", "AAA", "AAA"], {
        "A": "annihilation:annihilation_alloy_plate", "S": "annihilation:annihilation_singularity"
    }, "annihilation:annihilation_chestplate", 1)
    write_shaped("annihilation_leggings", ["AAA", "ASA", "A A"], {
        "A": "annihilation:annihilation_alloy_plate", "S": "annihilation:annihilation_singularity"
    }, "annihilation:annihilation_leggings", 1)
    write_shaped("annihilation_boots", ["A A", "ASA"], {
        "A": "annihilation:annihilation_alloy_plate", "S": "annihilation:aether_ingot"
    }, "annihilation:annihilation_boots", 1)

    # 8) 以太能量恢复三件套 + 33 把元素神兵全配方
    write_shaped("energy_recovery_interface", ["SCS", "EAE", "SCS"], {
        "S": "annihilation:starheart_alloy_plate", "C": "annihilation:silver_coil",
        "E": "annihilation:electro_compact", "A": "annihilation:phase_engine_scrap"
    }, "annihilation:energy_recovery_interface", 1)

    write_shaped("energy_recovery_protocol", ["VPV", "ACA", "VPV"], {
        "V": "annihilation:voidreach_alloy_plate", "P": "annihilation:phase_circuit",
        "A": "annihilation:aether_ingot", "C": "annihilation:energy_recovery_interface"
    }, "annihilation:energy_recovery_protocol", 1)

    write_shaped("energy_recovery_transmission", ["AWA", "PCP", "ASA"], {
        "A": "annihilation:aether_plate", "W": "annihilation:warp_prism",
        "P": "annihilation:superconducting_coil", "C": "annihilation:energy_recovery_protocol",
        "S": "annihilation:voido_compact"
    }, "annihilation:energy_recovery_transmission", 1)

    for el_id, _, _, era, _, _ in ELEMENTS:
        alloy_ingot = "annihilation:starheart_alloy_ingot" if era == 3 else (
            "annihilation:voidreach_alloy_ingot" if era == 4 else "annihilation:aether_ingot")
        alloy_coil = "annihilation:starheart_alloy_coil" if era == 3 else (
            "annihilation:voidreach_alloy_coil" if era == 4 else "annihilation:aether_coil")
        compact = f"annihilation:{el_id}_compact"

        write_shaped(f"{el_id}_blade", [" C ", " C ", " A "],
                     {"C": compact, "A": alloy_ingot}, f"annihilation:{el_id}_blade", 1)
        write_shaped(f"{el_id}_railbow", [" AC", "L C", " AC"],
                     {"A": alloy_ingot, "C": compact, "L": alloy_coil}, f"annihilation:{el_id}_railbow", 1)
        write_shaped(f"{el_id}_artifact", [" L ", "CAC", " L "],
                     {"C": compact, "A": alloy_ingot, "L": alloy_coil}, f"annihilation:{el_id}_artifact", 1)


def generate_advancements_tree():
    adv_dir = RES_DATA / "advancement" / "aether"
    ensure_dir(adv_dir)

    def adv(file_id, parent, icon, title_zh, desc_zh, frame, items_req=None, kill_entity=None):
        criteria = {}
        if kill_entity:
            criteria["killed"] = {
                "trigger": "minecraft:player_killed_entity",
                "conditions": {"entity": {"type": kill_entity}}
            }
        else:
            criteria["has_item"] = {
                "trigger": "minecraft:inventory_changed",
                "conditions": {"items": [{"items": items_req}]}
            }
        obj = {
            "display": {
                "icon": {"id": icon},
                "title": {"text": title_zh},
                "description": {"text": desc_zh},
                "frame": frame,
                "show_toast": True,
                "announce_to_chat": frame in ("goal", "challenge"),
                "hidden": False
            },
            "criteria": criteria
        }
        if parent:
            obj["parent"] = f"annihilation:aether/{parent}"
        else:
            obj["display"]["background"] = "annihilation:textures/block/steel_block.png"
        write_json(adv_dir / f"{file_id}.json", obj)

    adv("root", None, "annihilation:forging_hammer",
        "湮灭物质 · 以太重工业纪元", "从一柄锻造锤起步，重建氯碱、湿法冶金、深冷空分与奇点湮灭重工业帝国",
        "task", ["annihilation:forging_hammer", "annihilation:steel_plate"])

    adv("chlor_alkali", "root", "annihilation:industrial_electrolyzer",
        "零号无机化工：氯碱与炼铝", "建造工业氯碱电解槽，制取盐酸、烧碱并通过霍尔-埃鲁熔盐法炼出第一块铝锭",
        "task", ["annihilation:industrial_electrolyzer", "annihilation:hcl_acid_cell", "annihilation:caustic_soda"])

    adv("acid_leaching", "chlor_alkali", "annihilation:chemical_leaching_reactor",
        "三酸两碱与无水氢氟酸", "建造衬铅酸浸与氟化釜，用萤石与浓硫酸合成无水氢氟酸 AHF",
        "task", ["annihilation:ahf_acid_cell"])

    adv("uf6_nuclear", "acid_leaching", "annihilation:uf6_gas_cell",
        "真实核化工：六氟化铀离心", "将铀粉氟化为 UF6 气体送入离心机，单批浓缩产率跃升至 3 倍！",
        "goal", ["annihilation:uf6_gas_cell"])

    adv("zeolite_ep", "acid_leaching", "annihilation:element_purifier",
        "环境连续丰度捕集 (EP)", "水热合成 4A 沸石分子筛，架设 EP 环境多相捕集塔观测 11 元素实时光谱",
        "goal", ["annihilation:element_purifier"])

    adv("thermal_ash_mistake", "zeolite_ep", "annihilation:carbon_ash_slag",
        "热失活惨案！", "把热敏生物活性相（木/生/凋）误丢进高温熔炉或电炉，收获一堆毫无用处的失活碳灰",
        "task", ["annihilation:carbon_ash_slag"])

    adv("cryo_distillation", "zeolite_ep", "annihilation:cryogenic_distillation_column",
        "林德双塔深冷空分", "在 -180°C 下分馏风、冰、水高纯馏分，并从水相侧线抽出聚变氘气",
        "task", ["annihilation:cryogenic_distillation_column", "annihilation:deuterium_cell"])

    adv("sx_mixer_settler", "zeolite_ep", "annihilation:mixer_settler_bank",
        "稀土湿法串级萃取", "使用 P507 有机萃取相逆流分离地、火、雷浸出母液（95% 溶剂闭路循环）",
        "task", ["annihilation:mixer_settler_bank"])

    adv("cz_single_crystal", "zeolite_ep", "annihilation:czochralski_puller",
        "9N 半导体区熔与拉晶", "从三氯氢硅提拉单晶硅棒切制晶圆，生长 9N 曜光单晶并完成王水光刻",
        "goal", ["annihilation:etched_phase_wafer"])

    adv("sfe_lyophilizer", "zeolite_ep", "annihilation:supercritical_lyophilizer",
        "-80°C 超临界真空冻干", "温和萃取并升华冻干热敏元素木、生、凋，完整保留生物与熵变活性",
        "task", ["annihilation:supercritical_lyophilizer"])

    adv("ueg_blackbox", "zeolite_ep", "annihilation:ueg_lore_chip_1",
        "失落联邦的黑匣子", "在野外上古元素分研遗迹中找到并解码 UEG 纪元科研日志芯片",
        "task", ["annihilation:ueg_lore_chip_1", "annihilation:ueg_lore_chip_2", "annihilation:ueg_lore_chip_3", "annihilation:ueg_lore_chip_4"])

    adv("sanctum_guardian_kill", "ueg_blackbox", "annihilation:pyro_mastery_chip",
        "硬门禁突破：统御定标芯片", "唤醒并击败任意一座上古分研院的防卫构装体，夺取 EC 烧结必需的统御芯片",
        "goal", None, "annihilation:sanctum_guardian")

    adv("hip_eigen_compact", "sanctum_guardian_kill", "annihilation:hip_element_compressor",
        "等静压致密化：本征稳态压块", "在 EC 热等静压烧结机中凭统御芯片与合金包壳压制出第一枚本征压块",
        "goal", [f"annihilation:{e[0]}_compact" for e in ELEMENTS])

    adv("aether_siphon", "hip_eigen_compact", "annihilation:liquid_aether_bucket",
        "高维本源：液态以太自增殖", "启动以太相位虹吸塔实现引子自催化增殖（千万盯紧冷却液储罐，谨防噬元生物袭厂！）",
        "goal", ["annihilation:liquid_aether_bucket", "annihilation:aether_ingot"])

    adv("voidspawn_defense", "aether_siphon", "annihilation:phase_engine_scrap",
        "保卫化工厂！", "击退因虹吸失超而从亚空间渗透进厂区啃食电网的噬元生物",
        "task", None, "annihilation:voidspawn")

    adv("elemental_arsenal", "hip_eigen_compact", "annihilation:pyro_blade",
        "三十三神兵与五十五相", "锻造任意一把充能本征元素神兵，在实战中挂附印记触发双元素反应",
        "goal", [f"annihilation:{e[0]}_blade" for e in ELEMENTS] + [f"annihilation:{e[0]}_railbow" for e in ELEMENTS])

    adv("wireless_aether_core", "aether_siphon", "annihilation:energy_recovery_transmission",
        "跨维无线以太供能网", "制造《能量恢复传输》，潜行绑定基地反应堆实现全维度随身无线快充",
        "challenge", ["annihilation:energy_recovery_transmission"])

    adv("matter_and_antimatter", "aether_siphon", "annihilation:antimatter_clump",
        "正反物质双极", "用物质压缩机压出物质团，并在 Y>=128 露天高空架设反物质捕集器捕获反物质团",
        "goal", ["annihilation:antimatter_clump"])

    adv("annihilation_matter", "matter_and_antimatter", "annihilation:annihilation_ingot",
        "全新物质：『湮灭物质』", "在磁约束环与奇点稳定器拱卫下启动湮灭反应腔，使正反物质对撞凝结出湮灭物质锭",
        "challenge", ["annihilation:annihilation_ingot"])

    adv("singularity_collapse", "annihilation_matter", "annihilation:annihilation_singularity",
        "视界之内：坍缩为奇点", "在奇点压制机中注入生灭双极媒质，将 8 枚湮灭物质锭坍缩为一颗【湮灭奇点】",
        "challenge", ["annihilation:annihilation_singularity"])

    adv("annihilation_alloy_mk5", "singularity_collapse", "annihilation:annihilation_alloy_ingot",
        "七槽合龙：铸造超模湮灭合金", "在合金冶炼炉 Mk.V 中汇聚湮灭奇点、虚界合金、以太锭、虚空本征块与曲率棱镜，铸出湮灭合金锭",
        "challenge", ["annihilation:annihilation_alloy_ingot"])

    adv("god_sword_and_armor", "annihilation_alloy_mk5", "annihilation:annihilation_sword",
        "造就一个『不存在』", "锻造附带 25% 最大生命真伤的《湮灭之剑》或赋予反重力飞行的《湮灭神装》",
        "challenge", ["annihilation:annihilation_sword", "annihilation:annihilation_chestplate"])

    adv("slay_aether_devourer", "god_sword_and_armor", "annihilation:rogue_phase_core",
        "弑神：终结以太吞噬者", "搭建 3×3 以太祭坛唤醒四环巨构 Boss【以太吞噬者】，击碎其 11 相防护协议夺回世界火种！",
        "challenge", None, "annihilation:aether_devourer")

    adv("graduation_e6", "slay_aether_devourer", "annihilation:void_creation_furnace",
        "E6 毕业：重启世界与无中生有", "点亮【世界基因库复苏终端】或建成每秒吞吐百亿电力的【空元造物炉】！",
        "challenge", ["annihilation:void_creation_furnace", "annihilation:world_gene_bank"])


# ---------------------------------------------------------------------------
# 4. 增量合并中英文翻译与镐挖掘标签
# ---------------------------------------------------------------------------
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

    # 1) 4 流体桶 + 4 流体方块
    buckets = [
        ("liquid_aether_bucket", "液态以太桶", "Liquid Aether Bucket", (142, 76, 255), (225, 185, 255), "liquid_aether_block", "液态以太", "Liquid Aether"),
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
        ("pressurized_o2_cell", "高压氧气瓶 (O2)", "Pressurized Oxygen Cell", (65, 145, 255), (195, 230, 255), False),
        ("hcl_acid_cell", "工业盐酸瓶 (HCl)", "Hydrochloric Acid Cell", (155, 235, 110), (225, 255, 195), False),
        ("sulfuric_acid_cell", "浓硫酸瓶 (H2SO4)", "Sulfuric Acid Cell", (205, 225, 55), (250, 255, 160), False),
        ("ahf_acid_cell", "无水氢氟酸瓶 (AHF)", "Anhydrous HF Cell", (85, 245, 215), (215, 255, 245), False),
        ("p507_extractant_cell", "P507有机萃取剂瓶", "P507 Extractant Cell", (245, 145, 45), (255, 215, 135), False),
        ("deuterium_cell", "聚变氘气瓶 (D2)", "Deuterium Gas Cell", (55, 220, 255), (200, 255, 255), False),
        ("tritium_cell", "聚变氚气瓶 (T2)", "Tritium Gas Cell", (80, 250, 155), (215, 255, 230), False),
        ("uf6_gas_cell", "六氟化铀气瓶 (UF6)", "Uranium Hexafluoride Cell", (125, 245, 75), (220, 255, 175), False),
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
        ("silicon_wafer", "9N单晶硅晶圆", "9N Monocrystalline Silicon Wafer", draw_artifact((78, 118, 168), (185, 225, 255))),
        ("etched_phase_wafer", "光刻高维相位晶圆", "Lithographed Phase Wafer", draw_artifact((165, 85, 255), (95, 245, 255))),
        ("phase_circuit", "高维相位集成电路", "High-Dimensional Phase IC", draw_chip((168, 82, 255), (85, 248, 255))),
    ]
    for rid, n_zh, n_en, img in reagents:
        save_png(itex / f"{rid}.png", img)
        write_item_model(rid)
        zh[f"item.annihilation.{rid}"] = n_zh
        en[f"item.annihilation.{rid}"] = n_en

    # 4) 6 种双元素工业合成母材
    duals = [
        ("superconducting_coil", "零阻超导线圈 (冰+雷)", "Zero-Resistance Superconducting Coil", (76, 230, 255), (195, 110, 255)),
        ("aqua_regia_etchant", "超临界光刻王水 (火+水)", "Supercritical Lithography Etchant", (255, 115, 45), (110, 210, 255)),
        ("stellar_first_wall", "抗中子恒星第一壁 (地+火)", "Neutron-Hardened Stellar First Wall", (235, 175, 45), (255, 95, 45)),
        ("baryon_confinement_lining", "重子磁约束衬套 (冰+地)", "Baryon Confinement Lining", (85, 225, 255), (235, 195, 75)),
        ("warp_prism", "亚空间折跃棱镜 (空+光)", "Subspace Warp Prism", (110, 70, 235), (255, 248, 150)),
        ("duality_catalyst", "生灭双极奇点媒质 (生+凋)", "Life-Death Duality Singularity Catalyst", (71, 242, 150), (195, 90, 75)),
    ]
    for did, n_zh, n_en, c1, c2 in duals:
        strip, ft = make_animated_strip(lambda p, a=c1, b=c2: draw_compact_frame(a, b, p), frametime=2)
        save_png(itex / f"{did}.png", strip, animated_frametime=ft)
        write_item_model(did)
        zh[f"item.annihilation.{did}"] = n_zh
        en[f"item.annihilation.{did}"] = n_en

    # 5) 以太系列、终局核心与纪元黑匣子
    aether_c1, aether_c2 = (142, 72, 255), (92, 248, 255)
    save_png(itex / "phase_engine_scrap.png", draw_chip((95, 72, 138), (92, 240, 255)))
    write_item_model("phase_engine_scrap")
    zh["item.annihilation.phase_engine_scrap"] = "上古相位引擎残片"
    en["item.annihilation.phase_engine_scrap"] = "Ancient Phase Engine Scrap"

    save_png(itex / "aether_dust.png", draw_powder(aether_c1, aether_c2, True))
    write_item_model("aether_dust")
    zh["item.annihilation.aether_dust"] = "以太相位晶粉"
    en["item.annihilation.aether_dust"] = "Aether Phase Crystal Dust"

    anim_aether_items = [
        ("aether_ingot", "以太相位锭", "Aether Phase Ingot", lambda p: draw_ingot_frame(aether_c1, aether_c2, p)),
        ("aether_plate", "以太相位板", "Aether Phase Plate", lambda p: draw_compact_frame(aether_c1, aether_c2, p)),
        ("aether_gear", "以太相位齿轮", "Aether Phase Gear", lambda p: draw_artifact(aether_c1, mix(aether_c2, (255, 255, 255), 0.5 + 0.5 * math.sin(p * math.tau)))),
        ("aether_coil", "以太谐振线圈", "Aether Resonance Coil", lambda p: draw_ingot_frame(aether_c2, aether_c1, p)),
        ("rogue_phase_core", "失控以太相位引擎核心", "Rogue Aether Phase Engine Core", lambda p: draw_compact_frame((255, 42, 108), (92, 248, 255), p)),
        ("world_gene_seed", "世界基因火种", "World Gene Seed", lambda p: draw_compact_frame((65, 245, 155), (220, 255, 195), p)),
    ]
    for aid, n_zh, n_en, fn in anim_aether_items:
        strip, ft = make_animated_strip(fn, frametime=2)
        save_png(itex / f"{aid}.png", strip, animated_frametime=ft)
        write_item_model(aid)
        zh[f"item.annihilation.{aid}"] = n_zh
        en[f"item.annihilation.{aid}"] = n_en

    lore_names = [
        ("ueg_lore_chip_1", "UEG黑匣子 #01：黄金纪元", "UEG Blackbox #01: Golden Era", (255, 210, 65)),
        ("ueg_lore_chip_2", "UEG黑匣子 #02：混乱纪元", "UEG Blackbox #02: Chaos Era", (255, 75, 75)),
        ("ueg_lore_chip_3", "UEG黑匣子 #03：新纪元", "UEG Blackbox #03: New Era", (75, 225, 255)),
        ("ueg_lore_chip_4", "UEG黑匣子 #04：末法与湮灭", "UEG Blackbox #04: Twilight & Annihilation", (185, 95, 255)),
    ]
    for lid, n_zh, n_en, col in lore_names:
        save_png(itex / f"{lid}.png", draw_chip(col, (255, 255, 255)))
        write_item_model(lid)
        zh[f"item.annihilation.{lid}"] = n_zh
        en[f"item.annihilation.{lid}"] = n_en

    # 6) 11 本征元素全纯度物料 + 遗迹统御芯片 + 遗迹锚点方块 + 33 把神兵
    for el_id, el_zh, el_en, era, c1, c2 in ELEMENTS:
        grade_tag = "3N" if era == 3 else ("5N" if era == 4 else "9N")

        # 1N 粗捕集物
        cid = f"{el_id}_crude_concentrate"
        save_png(itex / f"{cid}.png", draw_powder(mix(c1, (85, 85, 95), 0.45), c1, True))
        write_item_model(cid)
        zh[f"item.annihilation.{cid}"] = f"1N {el_zh}相粗捕集富集物"
        en[f"item.annihilation.{cid}"] = f"1N Crude {el_en} Concentrate"

        # 3N 酸浸母液 (火/雷/地)
        if el_id in ("pyro", "electro", "geo"):
            lid = f"{el_id}_leach_liquor"
            save_png(itex / f"{lid}.png", draw_gas_cell(c1, c2, False))
            write_item_model(lid)
            zh[f"item.annihilation.{lid}"] = f"3N {el_zh}相酸浸母液瓶 (PLS)"
            en[f"item.annihilation.{lid}"] = f"3N {el_en} Pregnant Leach Liquor"

        # 高纯精炼粉晶
        rid = f"{el_id}_refined_dust"
        save_png(itex / f"{rid}.png", draw_powder(c1, c2, False))
        write_item_model(rid)
        zh[f"item.annihilation.{rid}"] = f"{grade_tag} 高纯{el_zh}相精炼晶粉"
        en[f"item.annihilation.{rid}"] = f"{grade_tag} Refined {el_en} Crystal"

        # 本征稳态压块 (16 帧动态流光！)
        comp_id = f"{el_id}_compact"
        strip, ft = make_animated_strip(lambda p, a=c1, b=c2: draw_compact_frame(a, b, p), frametime=2)
        save_png(itex / f"{comp_id}.png", strip, animated_frametime=ft)
        write_item_model(comp_id)
        zh[f"item.annihilation.{comp_id}"] = f"本征[{el_zh}]稳态压块"
        en[f"item.annihilation.{comp_id}"] = f"Eigen-{el_en} Sintered Compact"

        # 统御定标芯片
        mchip = f"{el_id}_mastery_chip"
        save_png(itex / f"{mchip}.png", draw_chip(c1, c2))
        write_item_model(mchip)
        zh[f"item.annihilation.{mchip}"] = f"上古[{el_zh}相]统御定标芯片"
        en[f"item.annihilation.{mchip}"] = f"Ancient {el_en} Mastery Calibration Chip"

        # 遗迹中心谐振锚点方块
        sc_block = f"sanctum_core_{el_id}"
        save_png(btex / f"{sc_block}.png", draw_sanctum_core(c1, c2))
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

        # 33 把元素神兵（严格对齐武器名设定表）
        b_zh, b_en, r_zh, r_en, a_zh, a_en = WEAPONS_TABLE[el_id]
        save_png(itex / f"{el_id}_blade.png", draw_blade(c1, c2))
        write_item_model(f"{el_id}_blade", parent="minecraft:item/handheld")
        zh[f"item.annihilation.{el_id}_blade"] = b_zh
        en[f"item.annihilation.{el_id}_blade"] = b_en

        save_png(itex / f"{el_id}_railbow.png", draw_railbow(c1, c2))
        write_item_model(f"{el_id}_railbow", parent="minecraft:item/handheld")
        zh[f"item.annihilation.{el_id}_railbow"] = r_zh
        en[f"item.annihilation.{el_id}_railbow"] = r_en

        save_png(itex / f"{el_id}_artifact.png", draw_artifact(c1, c2))
        write_item_model(f"{el_id}_artifact", parent="minecraft:item/generated")
        zh[f"item.annihilation.{el_id}_artifact"] = a_zh
        en[f"item.annihilation.{el_id}_artifact"] = a_en

    # 7) 以太供能三件套 + 超模《湮灭之剑》与《湮灭四件套神装》+ 3 刷怪蛋
    cores = [
        ("energy_recovery_interface", "能量恢复接口", "Energy Recovery Interface", (65, 210, 255), (210, 250, 255)),
        ("energy_recovery_protocol", "能量恢复协议", "Energy Recovery Protocol", (150, 90, 255), (90, 245, 255)),
        ("energy_recovery_transmission", "能量恢复传输", "Energy Recovery Transmission", (255, 65, 145), (105, 250, 255)),
    ]
    for cid, n_zh, n_en, c1, c2 in cores:
        strip, ft = make_animated_strip(lambda p, a=c1, b=c2: draw_compact_frame(a, b, p), frametime=2)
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

    # 8) 结构装饰方块 + 15 台新机器方块
    deco_blocks = [
        ("aether_crystal_block", "以太相位晶块", "Aether Phase Crystal Block", (142, 72, 255), (92, 248, 255), True),
        ("magnetic_confinement_ring", "超导磁约束环", "Superconducting Magnetic Confinement Ring", (65, 195, 255), (210, 245, 255), False),
        ("singularity_stabilizer", "视界奇点稳定器", "Event Horizon Singularity Stabilizer", (235, 45, 95), (95, 245, 255), True),
        ("infinite_aether", "无限液态以太源", "Infinite Liquid Aether Source", (165, 75, 255), (245, 200, 255), True),
        ("aether_altar_core", "以太相位祭坛核心", "Aether Phase Altar Core", (255, 55, 125), (95, 250, 255), True),
    ]
    for bid, n_zh, n_en, c1, c2, anim in deco_blocks:
        if anim:
            strip, ft = make_animated_strip(lambda p, a=c1, b=c2: draw_compact_frame(a, b, p), frametime=2)
            save_png(btex / f"{bid}.png", strip, animated_frametime=ft)
        else:
            save_png(btex / f"{bid}.png", draw_sanctum_core(c1, c2))
        write_simple_cube_block(bid)
        pickaxe_blocks.append(bid)
        zh[f"block.annihilation.{bid}"] = n_zh
        en[f"block.annihilation.{bid}"] = n_en

    for mid, n_zh, n_en, acc in MACHINES:
        write_machine_block_assets(mid, acc)
        pickaxe_blocks.append(mid)
        zh[f"block.annihilation.{mid}"] = n_zh
        en[f"block.annihilation.{mid}"] = n_en

    # 9) 生成 UEG 界面底图、实体贴图、3D 护甲层、合成音效、全部配方与进度树
    generate_ueg_gui_png(RES_ASSETS / "textures" / "gui" / "machines" / "aether_chemical_unit.png")
    generate_entity_and_armor_textures()
    synthesize_aether_pulse_ogg()
    generate_all_recipes_and_worldgen()
    generate_advancements_tree()
    update_lang_and_tags(zh, en, pickaxe_blocks)
    print(f"Generated {len(zh)} zh_cn keys, {len(pickaxe_blocks)} pickaxe blocks, GUI, entities, audio, recipes, and advancements.")


if __name__ == "__main__":
    main()
