#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
《湮灭物质 × 以太纪元》v5.4 全统一资产、细管多向模型、UI 科技音效、原版 UEG 重绘 GUI、配方与本地化生成器。
严格不碰任何用户原创资产（aether_devourer.png / aether_devourer.geo.json / aether_pulse.ogg）。
"""

from __future__ import annotations
import json
import math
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
)
from generate_aether_dlc_assets import make_brushed_panel_side_top

ROOT = TOOLS_DIR.parent
RES_ASSETS = ROOT / "src" / "main" / "resources" / "assets" / "annihilation"
MC_RES_ASSETS = ROOT / "src" / "main" / "resources" / "assets" / "minecraft"
RES_DATA = ROOT / "src" / "main" / "resources" / "data" / "annihilation"
GEN_ASSETS = ROOT / "src" / "main" / "generated" / "assets" / "annihilation"
GEN_DATA = ROOT / "src" / "main" / "generated" / "data" / "annihilation"
MC_TAGS_BLOCK = ROOT / "src" / "main" / "generated" / "data" / "minecraft" / "tags" / "block"
FFMPEG = Path(r"D:\FFmpeg\bin\ffmpeg.EXE")

PIPE_SPECS = [
    # (id, zh_name, en_name, kind_zh, tier, rate_desc)
    ("item_pipe_1", "钢制物品管道", "Steel Item Pipe", "物品", 1, "8 个/次 · 128 格直达"),
    ("item_pipe_2", "雷纹合金物品管道", "Thundervein Item Pipe", "物品", 2, "16 个/次 · 128 格直达"),
    ("item_pipe_3", "暮影合金物品管道", "Duskshade Item Pipe", "物品", 3, "32 个/次 · 128 格直达"),
    ("item_pipe_4", "恒星合金物品管道", "Starheart Item Pipe", "物品", 4, "64 个/次 · 128 格直达"),
    ("item_pipe_5", "虚界合金物品管道", "Voidreach Item Pipe", "物品", 5, "256 个/次 · 极速分流"),
    ("liquid_pipe_1", "钢制液体管道", "Steel Liquid Pipe", "液体", 1, "250 mB/t"),
    ("liquid_pipe_2", "雷纹合金液体管道", "Thundervein Liquid Pipe", "液体", 2, "1,000 mB/t"),
    ("liquid_pipe_3", "暮影合金液体管道", "Duskshade Liquid Pipe", "液体", 3, "4,000 mB/t"),
    ("liquid_pipe_4", "恒星合金液体管道", "Starheart Liquid Pipe", "液体", 4, "8,000 mB/t"),
    ("liquid_pipe_5", "虚界合金液体管道", "Voidreach Liquid Pipe", "液体", 5, "16,000 mB/t"),
    ("gas_pipe_1", "钢制气体管道", "Steel Gas Pipe", "气体", 1, "250 mB/t"),
    ("gas_pipe_2", "雷纹合金气体管道", "Thundervein Gas Pipe", "气体", 2, "1,000 mB/t"),
    ("gas_pipe_3", "暮影合金气体管道", "Duskshade Gas Pipe", "气体", 3, "4,000 mB/t"),
    ("gas_pipe_4", "恒星合金气体管道", "Starheart Gas Pipe", "气体", 4, "8,000 mB/t"),
    ("gas_pipe_5", "虚界合金气体管道", "Voidreach Gas Pipe", "气体", 5, "16,000 mB/t"),
    ("energy_pipe_1", "钢制能量管道", "Steel Energy Pipe", "能量", 1, "4,000 E/t"),
    ("energy_pipe_2", "雷纹合金能量管道", "Thundervein Energy Pipe", "能量", 2, "32,000 E/t"),
    ("energy_pipe_3", "暮影合金能量管道", "Duskshade Energy Pipe", "能量", 3, "250,000 E/t"),
    ("energy_pipe_4", "恒星合金能量管道", "Starheart Energy Pipe", "能量", 4, "4,000,000 E/t"),
    ("energy_pipe_5", "虚界合金能量管道", "Voidreach Energy Pipe", "能量", 5, "250,000,000 E/t（满载空元造物炉）"),
    ("fluid_pipe_4", "恒星合金通用流体管道", "Starheart Universal Fluid Pipe", "液气通用", 4, "8,000 mB/t（液/气双通）"),
    ("fluid_pipe_5", "虚界合金通用流体管道", "Voidreach Universal Fluid Pipe", "液气通用", 5, "16,000 mB/t（液/气双通）"),
    ("item_conductive_pipe_4", "恒星合金导能物品管道", "Starheart Conductive Item Pipe", "物品+能量", 4, "64 个/次 + 4M E/t 同步传输"),
    ("item_conductive_pipe_5", "虚界合金导能物品管道", "Voidreach Conductive Item Pipe", "物品+能量", 5, "256 个/次 + 250M E/t 同步传输"),
    ("liquid_conductive_pipe_4", "恒星合金导能液体管道", "Starheart Conductive Liquid Pipe", "液体+能量", 4, "8B/t + 4M E/t 同步传输"),
    ("liquid_conductive_pipe_5", "虚界合金导能液体管道", "Voidreach Conductive Liquid Pipe", "液体+能量", 5, "16B/t + 250M E/t 同步传输"),
    ("gas_conductive_pipe_4", "恒星合金导能气体管道", "Starheart Conductive Gas Pipe", "气体+能量", 4, "8B/t + 4M E/t 同步传输"),
    ("gas_conductive_pipe_5", "虚界合金导能气体管道", "Voidreach Conductive Gas Pipe", "气体+能量", 5, "16B/t + 250M E/t 同步传输"),
    ("fluid_conductive_pipe_4", "恒星合金导能通用流体管道", "Starheart Conductive Fluid Pipe", "流体+能量", 4, "8B/t + 4M E/t 全通"),
    ("fluid_conductive_pipe_5", "虚界合金导能通用流体管道", "Voidreach Conductive Fluid Pipe", "流体+能量", 5, "16B/t + 250M E/t 全通"),
]

GLASS_PANES = [
    ("thundervein_alloy_glass_pane", "雷纹合金玻璃板", "Thundervein Alloy Glass Pane", "E2 级高压视窗玻璃，用于高阶管道与核电观察窗。"),
    ("duskshade_alloy_glass_pane", "暮影合金玻璃板", "Duskshade Alloy Glass Pane", "E3 级抗辐射合金玻璃，用于聚变与精馏管网。"),
    ("starheart_alloy_glass_pane", "恒星合金玻璃板", "Starheart Alloy Glass Pane", "E4 级高导能透明腔壁，承载以太与流体复合管。"),
    ("voidreach_alloy_glass_pane", "虚界合金玻璃板", "Voidreach Alloy Glass Pane", "E5 级空间稳定观察窗，用于奇点与 250M E/t 导能管。"),
    ("annihilation_alloy_glass_pane", "湮灭合金玻璃板", "Annihilation Alloy Glass Pane", "E5-E6 级绝对防爆视界玻璃，可直视正反物质湮灭。"),
]


def write_json(path: Path, obj):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def save_png(path: Path, img: Image.Image):
    path.parent.mkdir(parents=True, exist_ok=True)
    img.save(path, format="PNG")


# ==============================================================================
# 1. 合成 4 套 UI 全息科技音效（OGG Vorbis，补齐至全模组 16 套）
# ==============================================================================
def synth_ogg(out_ogg: Path, duration_s: float, sample_fn):
    sr = 44100
    n = int(sr * duration_s)
    pcm = bytearray()
    for i in range(n):
        t = i / sr
        v = max(-0.95, min(0.95, sample_fn(t, duration_s)))
        pcm += struct.pack("<h", int(v * 32767))
    out_ogg.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tf:
        wav_path = Path(tf.name)
    try:
        with wave.open(str(wav_path), "wb") as wf:
            wf.setnchannels(1)
            wf.setsampwidth(2)
            wf.setframerate(sr)
            wf.writeframes(bytes(pcm))
        subprocess.run(
            [str(FFMPEG), "-y", "-loglevel", "error", "-i", str(wav_path), "-c:a", "libvorbis", "-q:a", "5", str(out_ogg)],
            check=True,
        )
    finally:
        if wav_path.exists():
            wav_path.unlink()


def generate_ui_sounds():
    snd_dir = RES_ASSETS / "sounds"

    # 1) ui_open_boot: 清脆全息界面展开升调双音
    def fn_open(t, d):
        env = math.sin(math.pi * min(1.0, t / 0.015)) * math.exp(-t * 11.0)
        f1 = 520.0 + 680.0 * (t / d)
        f2 = 1040.0 + 420.0 * (t / d)
        return env * (0.42 * math.sin(2 * math.pi * f1 * t) + 0.24 * math.sin(2 * math.pi * f2 * t))

    # 2) ui_close_shut: 低沉消磁收起降调短音
    def fn_close(t, d):
        env = math.sin(math.pi * min(1.0, t / 0.01)) * math.exp(-t * 14.0)
        f1 = 640.0 - 380.0 * (t / d)
        return env * (0.45 * math.sin(2 * math.pi * f1 * t) + 0.18 * math.sin(2 * math.pi * (f1 * 0.5) * t))

    # 3) ui_click_blip: 极短机械微动开关+科技蜂鸣（切面/翻页/蓝图抽屉）
    def fn_blip(t, d):
        env = math.exp(-t * 36.0)
        return env * (0.48 * math.sin(2 * math.pi * 1380.0 * t) + 0.22 * math.sin(2 * math.pi * 2120.0 * t))

    # 4) ui_research_unlock: 科幻三音阶琶音和弦（蓝图破译完成）
    def fn_unlock(t, d):
        notes = [(0.0, 523.25), (0.11, 659.25), (0.22, 783.99), (0.34, 1046.5)]
        val = 0.0
        for start, freq in notes:
            if t >= start:
                dt = t - start
                env = min(1.0, dt / 0.012) * math.exp(-dt * 4.2)
                val += env * (0.30 * math.sin(2 * math.pi * freq * dt) + 0.12 * math.sin(2 * math.pi * freq * 2.0 * dt))
        return val

    synth_ogg(snd_dir / "ui_open_boot.ogg", 0.22, fn_open)
    synth_ogg(snd_dir / "ui_close_shut.ogg", 0.18, fn_close)
    synth_ogg(snd_dir / "ui_click_blip.ogg", 0.09, fn_blip)
    synth_ogg(snd_dir / "ui_research_unlock.ogg", 0.95, fn_unlock)

    sounds_json = RES_ASSETS / "sounds.json"
    data = json.loads(sounds_json.read_text(encoding="utf-8"))
    for sid in ("ui_open_boot", "ui_close_shut", "ui_click_blip", "ui_research_unlock"):
        data[sid] = {
            "subtitle": f"subtitles.annihilation.{sid}",
            "sounds": [f"annihilation:{sid}"],
        }
    write_json(sounds_json, data)
    print(f"[v5.4] 4 UI OGG sounds synthesized -> sounds.json ({len(data)} total)")


# ==============================================================================
# 2. 30 种管道升级为 6 向细管 Multipart 模型 + 物品横管模型 + 掉落表 + 挖掘标签
# ==============================================================================
def generate_slim_pipe_models():
    for pid, *_ in PIPE_SPECS:
        tex = f"annihilation:block/{pid}"
        # 中心管芯 6x6x6 (5..11)
        core_model = {
            "textures": {"pipe": tex, "particle": tex},
            "elements": [
                {
                    "from": [5, 5, 5],
                    "to": [11, 11, 11],
                    "faces": {
                        d: {"uv": [5, 5, 11, 11], "texture": "#pipe"}
                        for d in ("north", "south", "east", "west", "up", "down")
                    },
                }
            ],
        }
        # 北向延伸管臂 5x5x5 (5.5..10.5, 5.5..10.5, 0..5)
        arm_model = {
            "textures": {"pipe": tex, "particle": tex},
            "elements": [
                {
                    "from": [5.5, 5.5, 0],
                    "to": [10.5, 10.5, 5],
                    "faces": {
                        "north": {"uv": [5, 5, 11, 11], "texture": "#pipe"},
                        "east": {"uv": [0, 5, 5, 11], "texture": "#pipe"},
                        "west": {"uv": [11, 5, 16, 11], "texture": "#pipe"},
                        "up": {"uv": [5, 0, 11, 5], "texture": "#pipe"},
                        "down": {"uv": [5, 11, 11, 16], "texture": "#pipe"},
                    },
                }
            ],
        }
        # 物品手持展示模型：精致横向细管（中心法兰 + 左右管段）
        item_model = {
            "parent": "minecraft:block/block",
            "textures": {"pipe": tex, "particle": tex},
            "elements": [
                {
                    "from": [5, 5, 5],
                    "to": [11, 11, 11],
                    "faces": {
                        d: {"uv": [4, 4, 12, 12], "texture": "#pipe"}
                        for d in ("north", "south", "east", "west", "up", "down")
                    },
                },
                {
                    "from": [1, 5.5, 5.5],
                    "to": [5, 10.5, 10.5],
                    "faces": {
                        d: {"uv": [1, 5, 5, 11], "texture": "#pipe"}
                        for d in ("north", "south", "west", "up", "down")
                    },
                },
                {
                    "from": [11, 5.5, 5.5],
                    "to": [15, 10.5, 10.5],
                    "faces": {
                        d: {"uv": [11, 5, 15, 11], "texture": "#pipe"}
                        for d in ("north", "south", "east", "up", "down")
                    },
                },
            ],
        }
        bs = {
            "multipart": [
                {"apply": {"model": f"annihilation:block/{pid}_core"}},
                {"when": {"north": "true"}, "apply": {"model": f"annihilation:block/{pid}_arm"}},
                {"when": {"east": "true"}, "apply": {"model": f"annihilation:block/{pid}_arm", "y": 90}},
                {"when": {"south": "true"}, "apply": {"model": f"annihilation:block/{pid}_arm", "y": 180}},
                {"when": {"west": "true"}, "apply": {"model": f"annihilation:block/{pid}_arm", "y": 270}},
                {"when": {"up": "true"}, "apply": {"model": f"annihilation:block/{pid}_arm", "x": 270}},
                {"when": {"down": "true"}, "apply": {"model": f"annihilation:block/{pid}_arm", "x": 90}},
            ]
        }
        write_json(GEN_ASSETS / "models" / "block" / f"{pid}_core.json", core_model)
        write_json(GEN_ASSETS / "models" / "block" / f"{pid}_arm.json", arm_model)
        write_json(GEN_ASSETS / "models" / "item" / f"{pid}.json", item_model)
        write_json(GEN_ASSETS / "blockstates" / f"{pid}.json", bs)

        # 掉落表
        loot = {
            "type": "minecraft:block",
            "pools": [
                {
                    "rolls": 1,
                    "bonus_rolls": 0,
                    "entries": [{"type": "minecraft:item", "name": f"annihilation:{pid}"}],
                    "conditions": [{"condition": "minecraft:survives_explosion"}],
                }
            ],
        }
        write_json(GEN_DATA / "loot_table" / "blocks" / f"{pid}.json", loot)
    print(f"[v5.4] 30 slim 6-way multipart pipes generated")


# ==============================================================================
# 3. 两台新机器 (wet_acid_synthesizer, data_research_terminal) 与 5 件算力物品
# ==============================================================================
def make_machine_front(mid: str, lit: bool) -> Image.Image:
    acc_main, acc_hi = TIER_ACCENTS[2]  # E2 工业青
    acc_draw = acc_main if lit else lerp_rgb(acc_main, (34, 42, 54), 0.55)
    hi_draw = acc_hi if lit else lerp_rgb(acc_hi, (56, 68, 84), 0.55)
    img = _ueg_chassis_base(acc_draw, hi_draw, tier=2)
    steel_hi = (160, 174, 192, 255)
    steel_mid = (96, 108, 124, 255)
    acc = (*acc_draw, 255)
    hi = (*hi_draw, 255)

    if mid == "wet_acid_synthesizer":
        # 双试剂罐 + 荧光黄绿硫酸液滴合成视窗
        acid = (212, 232, 56, 255) if lit else (112, 126, 48, 255)
        ahf = (120, 255, 230, 255) if lit else (68, 124, 118, 255)
        for y in range(6, 12):
            img.putpixel((5, y), steel_hi)
            img.putpixel((6, y), acid if y >= 8 else steel_mid)
            img.putpixel((9, y), ahf if y >= 8 else steel_mid)
            img.putpixel((10, y), steel_mid)
        img.putpixel((7, 7), hi)
        img.putpixel((8, 9), acc)
    elif mid == "data_research_terminal":
        # 全息波形屏幕 + 数据光盘插槽
        for y in range(5, 10):
            for x in range(4, 12):
                img.putpixel((x, y), (14, 28, 42, 255))
        # 全息折线波形
        wave_pts = [(5, 8), (6, 7), (7, 6), (8, 8), (9, 6), (10, 7)]
        for wx, wy in wave_pts:
            img.putpixel((wx, wy), hi if (wx % 2 == 0) else acc)
        # 底部光驱读盘槽
        for x in range(5, 11):
            img.putpixel((x, 11), steel_hi if x in (5, 10) else (24, 34, 46, 255))
        if lit:
            img.putpixel((10, 10), (101, 255, 112, 255))
    return img


def generate_new_machines_and_research_items():
    for mid in ("wet_acid_synthesizer", "data_research_terminal"):
        tex_dir = GEN_ASSETS / "textures" / "block"
        acc_e2, _ = TIER_ACCENTS[2]
        save_png(tex_dir / f"{mid}_front.png", make_machine_front(mid, False))
        save_png(tex_dir / f"{mid}_front_on.png", make_machine_front(mid, True))
        save_png(tex_dir / f"{mid}_side.png", make_brushed_panel_side_top(acc_e2, is_top=False))
        save_png(tex_dir / f"{mid}_top.png", make_brushed_panel_side_top(acc_e2, is_top=True))
        save_png(tex_dir / f"{mid}_bottom.png", make_brushed_panel_side_top(acc_e2, is_top=False))

        for suffix, front_tex in (("", f"{mid}_front"), ("_on", f"{mid}_front_on")):
            write_json(
                GEN_ASSETS / "models" / "block" / f"{mid}{suffix}.json",
                {
                    "parent": "minecraft:block/orientable",
                    "textures": {
                        "top": f"annihilation:block/{mid}_top",
                        "bottom": f"annihilation:block/{mid}_bottom",
                        "side": f"annihilation:block/{mid}_side",
                        "front": f"annihilation:block/{front_tex}",
                    },
                },
            )
        write_json(GEN_ASSETS / "models" / "item" / f"{mid}.json", {"parent": f"annihilation:block/{mid}"})
        bs = {"variants": {}}
        for facing, yrot in (("north", 0), ("east", 90), ("south", 180), ("west", 270)):
            for lit_str, suf in (("false", ""), ("true", "_on")):
                ent = {"model": f"annihilation:block/{mid}{suf}"}
                if yrot:
                    ent["y"] = yrot
                bs["variants"][f"facing={facing},lit={lit_str}"] = ent
        write_json(GEN_ASSETS / "blockstates" / f"{mid}.json", bs)
        write_json(
            GEN_DATA / "loot_table" / "blocks" / f"{mid}.json",
            {
                "type": "minecraft:block",
                "pools": [
                    {
                        "rolls": 1,
                        "bonus_rolls": 0,
                        "entries": [{"type": "minecraft:item", "name": f"annihilation:{mid}"}],
                        "conditions": [{"condition": "minecraft:survives_explosion"}],
                    }
                ],
            },
        )

    # 1) 休眠舱启动光盘 pod_boot_disc (16x16 金属虹彩蓝光碟)
    disc = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    for y in range(16):
        for x in range(16):
            dx, dy = x - 7.5, y - 7.5
            r = math.hypot(dx, dy)
            if 2.2 <= r <= 6.5:
                ang = math.atan2(dy, dx)
                if r > 5.7:
                    col = (44, 62, 86, 255)
                elif r < 3.0:
                    col = (180, 210, 230, 255)
                else:
                    shimmer = 0.5 + 0.5 * math.sin(ang * 2.0 + r * 0.8)
                    c = lerp_rgb((40, 180, 235), (195, 250, 255), shimmer)
                    col = (*c, 255)
                disc.putpixel((x, y), col)
    save_png(GEN_ASSETS / "textures" / "item" / "pod_boot_disc.png", disc)
    write_json(
        GEN_ASSETS / "models" / "item" / "pod_boot_disc.json",
        {"parent": "minecraft:item/generated", "textures": {"layer0": "annihilation:item/pod_boot_disc"}},
    )

    # 2) 4 档可升级算力配件 compute_module_t1..t4 (刀片式计算模块)
    module_palettes = [
        ("compute_module_t1", (46, 216, 255), (150, 245, 255)),  # E2 雷纹青
        ("compute_module_t2", (255, 198, 52), (255, 242, 168)),  # E3 暮影金
        ("compute_module_t3", (196, 108, 255), (242, 198, 255)), # E4 恒星紫
        ("compute_module_t4", (255, 78, 128), (242, 246, 255)),  # E5-E6 奇点绯白
    ]
    for idx, (mid, c_main, c_hi) in enumerate(module_palettes, start=1):
        img = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
        d = ImageDraw.Draw(img)
        # 刀片主板外框
        d.rectangle((2, 2, 13, 13), fill=(22, 28, 38, 255), outline=(64, 78, 96, 255))
        d.rectangle((3, 3, 12, 12), fill=(15, 20, 28, 255))
        # 金手指插针
        for x in (4, 6, 8, 10):
            img.putpixel((x, 14), (226, 182, 64, 255))
            img.putpixel((x, 13), (186, 142, 42, 255))
        # 核心算力芯片
        d.rectangle((5, 5, 10, 10), fill=(*c_main, 255), outline=(*c_hi, 255))
        d.rectangle((6, 6, 9, 9), fill=(26, 36, 52, 255))
        # 等级指示点 (1..4 颗亮珠)
        for k in range(idx):
            img.putpixel((4 + k * 2, 3), (*c_hi, 255))
        img.putpixel((7, 7), (*c_hi, 255))
        img.putpixel((8, 8), (*c_main, 255))
        save_png(GEN_ASSETS / "textures" / "item" / f"{mid}.png", img)
        write_json(
            GEN_ASSETS / "models" / "item" / f"{mid}.json",
            {"parent": "minecraft:item/generated", "textures": {"layer0": f"annihilation:item/{mid}"}},
        )

    # 更新 mineable/pickaxe.json 标签确保 30 管道 + 2 新机都可用镐正常挖掘
    pick_path = MC_TAGS_BLOCK / "mineable" / "pickaxe.json"
    if pick_path.exists():
        pick = json.loads(pick_path.read_text(encoding="utf-8"))
        vals = list(pick.get("values", []))
        for bid in ["wet_acid_synthesizer", "data_research_terminal"] + [p[0] for p in PIPE_SPECS]:
            full = f"annihilation:{bid}"
            if full not in vals:
                vals.append(full)
        pick["values"] = vals
        write_json(pick_path, pick)
    print("[v5.4] wet_acid_synthesizer + data_research_terminal + 5 research items generated")


# ==============================================================================
# 4. 决策 1A（E2 核电前移）+ 新机/算力配件/启动盘重制配方
# ==============================================================================
def update_v54_recipes():
    # 决策 1A：裂变三机从 E3 暮影前移至 E2 雷纹合金外壳
    write_json(
        RES_DATA / "recipe" / "centrifuge.json",
        {
            "type": "minecraft:crafting_shaped",
            "category": "misc",
            "pattern": ["PGP", "DCD", "PKP"],
            "key": {
                "P": {"item": "annihilation:thundervein_alloy_plate"},
                "G": {"item": "annihilation:thundervein_alloy_gear"},
                "D": {"item": "annihilation:nickel_coil"},
                "C": {"item": "annihilation:thundervein_alloy_casing"},
                "K": {"item": "minecraft:hopper"},
            },
            "result": {"id": "annihilation:centrifuge", "count": 1},
        },
    )
    write_json(
        RES_DATA / "recipe" / "fuel_assembler.json",
        {
            "type": "minecraft:crafting_shaped",
            "category": "misc",
            "pattern": ["PRP", "DCD", "PBP"],
            "key": {
                "P": {"item": "annihilation:thundervein_alloy_plate"},
                "R": {"item": "annihilation:empty_fuel_rod"},
                "D": {"item": "annihilation:lead_plate"},
                "C": {"item": "annihilation:thundervein_alloy_casing"},
                "B": {"item": "minecraft:piston"},
            },
            "result": {"id": "annihilation:fuel_assembler", "count": 1},
        },
    )
    write_json(
        RES_DATA / "recipe" / "fission_reactor_controller.json",
        {
            "type": "minecraft:crafting_shaped",
            "category": "misc",
            "pattern": ["RCR", "DKD", "RGR"],
            "key": {
                "R": {"item": "annihilation:reactor_casing"},
                "C": {"item": "annihilation:thundervein_alloy_casing"},
                "D": {"item": "annihilation:thundervein_alloy_coil"},
                "K": {"item": "minecraft:redstone_block"},
                "G": {"item": "annihilation:coolant_bucket"},
            },
            "result": {"id": "annihilation:fission_reactor_controller", "count": 1},
        },
    )

    # 湿法制酸釜 (E2 雷纹外壳)
    write_json(
        GEN_DATA / "recipe" / "wet_acid_synthesizer.json",
        {
            "type": "minecraft:crafting_shaped",
            "category": "misc",
            "pattern": ["PGP", "BCB", "PLP"],
            "key": {
                "P": {"item": "annihilation:lead_plate"},
                "G": {"item": "minecraft:glass"},
                "B": {"item": "minecraft:bucket"},
                "C": {"item": "annihilation:thundervein_alloy_casing"},
                "L": {"item": "annihilation:copper_coil"},
            },
            "result": {"id": "annihilation:wet_acid_synthesizer", "count": 1},
        },
    )

    # UEG 数据衍化算力终端 & 休眠舱启动光盘（低门槛可重制防丢失卡死）
    write_json(
        GEN_DATA / "recipe" / "data_research_terminal.json",
        {
            "type": "minecraft:crafting_shaped",
            "category": "misc",
            "pattern": ["IGI", "CRC", "III"],
            "key": {
                "I": {"item": "minecraft:iron_ingot"},
                "G": {"item": "minecraft:glass_pane"},
                "C": {"item": "minecraft:copper_ingot"},
                "R": {"item": "minecraft:redstone"},
            },
            "result": {"id": "annihilation:data_research_terminal", "count": 1},
        },
    )
    write_json(
        GEN_DATA / "recipe" / "pod_boot_disc.json",
        {
            "type": "minecraft:crafting_shaped",
            "category": "misc",
            "pattern": [" C ", "GRG", " C "],
            "key": {
                "C": {"item": "minecraft:copper_ingot"},
                "G": {"item": "minecraft:glass_pane"},
                "R": {"item": "minecraft:redstone"},
            },
            "result": {"id": "annihilation:pod_boot_disc", "count": 1},
        },
    )

    # 4 档算力配件
    write_json(
        GEN_DATA / "recipe" / "compute_module_t1.json",
        {
            "type": "minecraft:crafting_shaped",
            "category": "misc",
            "pattern": ["PRP", "GCG", "PRP"],
            "key": {
                "P": {"item": "annihilation:steel_plate"},
                "R": {"item": "minecraft:redstone"},
                "G": {"item": "annihilation:copper_coil"},
                "C": {"item": "annihilation:steel_casing"},
            },
            "result": {"id": "annihilation:compute_module_t1", "count": 1},
        },
    )
    write_json(
        GEN_DATA / "recipe" / "compute_module_t2.json",
        {
            "type": "minecraft:crafting_shaped",
            "category": "misc",
            "pattern": ["PTP", "RMR", "PGP"],
            "key": {
                "P": {"item": "annihilation:thundervein_alloy_plate"},
                "T": {"item": "annihilation:thundervein_alloy_coil"},
                "R": {"item": "minecraft:redstone_block"},
                "M": {"item": "annihilation:compute_module_t1"},
                "G": {"item": "annihilation:thundervein_alloy_glass_pane"},
            },
            "result": {"id": "annihilation:compute_module_t2", "count": 1},
        },
    )
    write_json(
        GEN_DATA / "recipe" / "compute_module_t3.json",
        {
            "type": "minecraft:crafting_shaped",
            "category": "misc",
            "pattern": ["PDP", "WMW", "PGP"],
            "key": {
                "P": {"item": "annihilation:duskshade_alloy_plate"},
                "D": {"item": "annihilation:duskshade_alloy_coil"},
                "W": {"item": "annihilation:phase_circuit"},
                "M": {"item": "annihilation:compute_module_t2"},
                "G": {"item": "annihilation:duskshade_alloy_glass_pane"},
            },
            "result": {"id": "annihilation:compute_module_t3", "count": 1},
        },
    )
    write_json(
        GEN_DATA / "recipe" / "compute_module_t4.json",
        {
            "type": "minecraft:crafting_shaped",
            "category": "misc",
            "pattern": ["PAP", "WMW", "PGP"],
            "key": {
                "P": {"item": "annihilation:starheart_alloy_plate"},
                "A": {"item": "annihilation:aether_coil"},
                "W": {"item": "annihilation:warp_prism"},
                "M": {"item": "annihilation:compute_module_t3"},
                "G": {"item": "annihilation:starheart_alloy_glass_pane"},
            },
            "result": {"id": "annihilation:compute_module_t4", "count": 1},
        },
    )
    print("[v5.4] E2 nuclear shift (1A) + research & wet_acid_synthesizer recipes updated")


# ==============================================================================
# 5. Minecraft 原版常用容器 UI 与快捷栏 UEG 暗钛科幻重绘（严格对齐 1.21.1 UV 槽位）
# ==============================================================================
BG_OUTER = (13, 19, 27, 255)
BG_PANEL = (19, 28, 40, 255)
BG_SUB = (24, 36, 50, 255)
SLOT_BG = (11, 16, 24, 255)
SLOT_DARK = (7, 11, 16, 255)
SLOT_EDGE = (44, 62, 82, 255)
BORDER_DIM = (38, 54, 72, 255)
BORDER_MID = (56, 82, 108, 255)
CYAN = (46, 212, 255, 255)
CYAN_SOFT = (30, 128, 166, 255)
AMBER = (245, 178, 56, 255)
GREEN = (86, 232, 148, 255)


def draw_ueg_shell(img: Image.Image, w: int, h: int, accent=CYAN):
    d = ImageDraw.Draw(img)
    d.rectangle((0, 0, w - 1, h - 1), fill=BG_OUTER, outline=BORDER_DIM)
    d.rectangle((2, 2, w - 3, h - 3), fill=BG_PANEL, outline=BORDER_MID)
    # 顶栏 2px 强调光带 + 四角科技铆钉
    d.rectangle((4, 2, w - 5, 3), fill=accent)
    for cx, cy in ((3, 3), (w - 5, 3), (3, h - 5), (w - 5, h - 5)):
        d.rectangle((cx, cy, cx + 1, cy + 1), fill=accent)
    # 极淡背景网格
    for y in range(8, h - 6, 8):
        for x in range(6, w - 6, 2):
            img.putpixel((x, y), (22, 33, 46, 255))


def draw_ueg_slot(img: Image.Image, x: int, y: int, size: int = 18, accent_corner=None):
    d = ImageDraw.Draw(img)
    d.rectangle((x, y, x + size - 1, y + size - 1), fill=SLOT_BG, outline=SLOT_EDGE)
    d.line((x, y, x + size - 2, y), fill=SLOT_DARK)
    d.line((x, y, x, y + size - 2), fill=SLOT_DARK)
    if accent_corner is not None:
        d.point((x + 1, y + 1), fill=accent_corner)
        d.point((x + size - 2, y + size - 2), fill=accent_corner)


def draw_player_inv(img: Image.Image, inv_y: int = 83, hotbar_y: int = 141):
    d = ImageDraw.Draw(img)
    # 背包分隔警示细带
    d.rectangle((6, inv_y - 5, 169, inv_y - 3), fill=(26, 40, 56, 255))
    for sx in range(8, 168, 6):
        d.line((sx, inv_y - 5, sx + 2, inv_y - 3), fill=CYAN_SOFT)
    for row in range(3):
        for col in range(9):
            draw_ueg_slot(img, 7 + col * 18, inv_y + row * 18)
    for col in range(9):
        draw_ueg_slot(img, 7 + col * 18, hotbar_y, accent_corner=CYAN_SOFT)


def draw_arrow_socket(img: Image.Image, x: int, y: int, accent=CYAN_SOFT):
    d = ImageDraw.Draw(img)
    d.rectangle((x, y + 5, x + 15, y + 10), fill=SLOT_DARK, outline=BORDER_DIM)
    d.polygon([(x + 14, y + 1), (x + 22, y + 7), (x + 14, y + 14)], fill=SLOT_DARK, outline=accent)


def generate_vanilla_ueg_guis():
    cdir = MC_RES_ASSETS / "textures" / "gui" / "container"
    hdir = MC_RES_ASSETS / "textures" / "gui" / "sprites" / "hud"

    # 1) crafting_table.png (176x166 in 256x256)
    img = Image.new("RGBA", (256, 256), (0, 0, 0, 0))
    draw_ueg_shell(img, 176, 166, CYAN)
    ImageDraw.Draw(img).rectangle((26, 14, 86, 73), fill=BG_SUB, outline=BORDER_DIM)
    for r in range(3):
        for c in range(3):
            draw_ueg_slot(img, 29 + c * 18, 16 + r * 18)
    draw_arrow_socket(img, 89, 34, CYAN)
    draw_ueg_slot(img, 119, 30, size=26, accent_corner=CYAN)
    draw_player_inv(img, 83, 141)
    save_png(cdir / "crafting_table.png", img)

    # 2) furnace.png / blast_furnace.png / smoker.png
    for fname, accent in (("furnace.png", AMBER), ("blast_furnace.png", (255, 118, 52, 255)), ("smoker.png", GREEN)):
        img = Image.new("RGBA", (256, 256), (0, 0, 0, 0))
        draw_ueg_shell(img, 176, 166, accent)
        ImageDraw.Draw(img).rectangle((50, 13, 142, 74), fill=BG_SUB, outline=BORDER_DIM)
        draw_ueg_slot(img, 55, 16, accent_corner=accent)
        draw_ueg_slot(img, 55, 52, accent_corner=accent)
        # 火焰底槽 (56, 36, 14x14)
        ImageDraw.Draw(img).rectangle((56, 36, 69, 49), fill=SLOT_DARK, outline=BORDER_DIM)
        draw_arrow_socket(img, 79, 34, accent)
        draw_ueg_slot(img, 111, 30, size=26, accent_corner=accent)
        draw_player_inv(img, 83, 141)
        save_png(cdir / fname, img)

    # 3) generic_54.png (176x222 in 256x256: 6 rows chest + player inv)
    img = Image.new("RGBA", (256, 256), (0, 0, 0, 0))
    draw_ueg_shell(img, 176, 222, CYAN)
    for r in range(6):
        for c in range(9):
            draw_ueg_slot(img, 7 + c * 18, 17 + r * 18)
    draw_player_inv(img, 139, 197)
    save_png(cdir / "generic_54.png", img)

    # 4) inventory.png (176x166 in 256x256)
    img = Image.new("RGBA", (256, 256), (0, 0, 0, 0))
    draw_ueg_shell(img, 176, 166, CYAN)
    for r in range(4):
        draw_ueg_slot(img, 7, 7 + r * 18, accent_corner=CYAN_SOFT)
    # 角色 3D 全息投影框 (25,7) -> (78,78)
    d = ImageDraw.Draw(img)
    d.rectangle((25, 7, 78, 78), fill=(8, 13, 20, 255), outline=CYAN_SOFT)
    for sy in range(12, 76, 6):
        d.line((27, sy, 76, sy), fill=(16, 32, 46, 255))
    draw_ueg_slot(img, 76, 61, accent_corner=CYAN)
    for r in range(2):
        for c in range(2):
            draw_ueg_slot(img, 97 + c * 18, 17 + r * 18)
    draw_arrow_socket(img, 133, 27, CYAN)
    draw_ueg_slot(img, 153, 27, accent_corner=CYAN)
    draw_player_inv(img, 83, 141)
    save_png(cdir / "inventory.png", img)

    # 5) anvil.png (176x166 in 256x256)
    img = Image.new("RGBA", (256, 256), (0, 0, 0, 0))
    draw_ueg_shell(img, 176, 166, CYAN)
    d = ImageDraw.Draw(img)
    # 重命名输入框底框 (59, 19, 110x16)
    d.rectangle((59, 19, 168, 34), fill=SLOT_DARK, outline=CYAN_SOFT)
    draw_ueg_slot(img, 26, 46, accent_corner=CYAN_SOFT)
    # 加号标记
    d.rectangle((53, 50, 55, 60), fill=CYAN_SOFT)
    d.rectangle((49, 54, 59, 56), fill=CYAN_SOFT)
    draw_ueg_slot(img, 75, 46, accent_corner=CYAN_SOFT)
    draw_arrow_socket(img, 99, 47, CYAN)
    draw_ueg_slot(img, 133, 46, accent_corner=CYAN)
    draw_player_inv(img, 83, 141)
    save_png(cdir / "anvil.png", img)

    # 6) brewing_stand.png (176x166 in 256x256)
    img = Image.new("RGBA", (256, 256), (0, 0, 0, 0))
    draw_ueg_shell(img, 176, 166, (176, 112, 255, 255))
    d = ImageDraw.Draw(img)
    draw_ueg_slot(img, 16, 16, accent_corner=AMBER)
    d.rectangle((60, 44, 77, 47), fill=SLOT_DARK, outline=BORDER_DIM)
    draw_ueg_slot(img, 78, 16, accent_corner=(176, 112, 255, 255))
    # 导流管线
    d.line((87, 34, 87, 56), fill=CYAN_SOFT, width=2)
    d.line((64, 48, 110, 48), fill=CYAN_SOFT, width=2)
    draw_ueg_slot(img, 55, 50, accent_corner=CYAN_SOFT)
    draw_ueg_slot(img, 78, 57, accent_corner=CYAN_SOFT)
    draw_ueg_slot(img, 101, 50, accent_corner=CYAN_SOFT)
    draw_player_inv(img, 83, 141)
    save_png(cdir / "brewing_stand.png", img)

    # 7) HUD hotbar.png (182x22) + hotbar_selection.png (24x23)
    hb = Image.new("RGBA", (182, 22), (0, 0, 0, 0))
    hd = ImageDraw.Draw(hb)
    hd.rectangle((0, 0, 181, 21), fill=(11, 17, 25, 232), outline=(44, 68, 92, 255))
    hd.line((2, 0, 179, 0), fill=(46, 212, 255, 190))
    for i in range(9):
        sx = 1 + i * 20
        hd.rectangle((sx + 1, 2, sx + 18, 19), fill=(14, 21, 31, 220), outline=(34, 50, 68, 255))
    save_png(hdir / "hotbar.png", hb)

    sel = Image.new("RGBA", (24, 23), (0, 0, 0, 0))
    sd = ImageDraw.Draw(sel)
    sd.rectangle((0, 0, 23, 22), outline=(46, 212, 255, 255))
    sd.rectangle((1, 1, 22, 21), outline=(145, 240, 255, 255))
    # 四角高亮括号
    for bx, by in ((0, 0), (20, 0), (0, 19), (20, 19)):
        sd.rectangle((bx, by, bx + 3, by + 3), fill=(215, 252, 255, 255))
    save_png(hdir / "hotbar_selection.png", sel)
    print("[v5.4] 8 vanilla container GUIs + HUD hotbar reskinned in UEG dark-titanium style")


# ==============================================================================
# 6. 全局本地化同步（恒星合金 + 去人名改名 + 30 管道 + 5 玻璃板 + 2 新机 + 5 算力物 + 4 音效 + 100% Tooltip）
# ==============================================================================
def update_lang_files():
    zh_path = GEN_ASSETS / "lang" / "zh_cn.json"
    en_path = GEN_ASSETS / "lang" / "en_us.json"
    zh = json.loads(zh_path.read_text(encoding="utf-8"))
    en = json.loads(en_path.read_text(encoding="utf-8"))

    # A) 全局文本替换（恒星合金 + 去人名）
    replacements_zh = [
        ("星心合金", "恒星合金"),
        ("星核外壳", "恒星合金外壳"),
        ("星核合金外壳", "恒星合金外壳"),
        ("工业氯碱与炼铝电解槽", "工业电解槽"),
        ("林德双塔深冷精馏塔", "深冷精馏塔"),
        ("柴氏悬浮区熔单晶炉", "单晶拉制炉"),
        ("P507 逆流串级萃取箱", "逆流萃取箱"),
        ("衬铅湿法酸浸与氟化釜", "酸浸反应釜"),
        ("以太相位虹吸与潘宁阱", "以太相位反应塔"),
        ("超临界萃取与真空冻干机", "超临界真空冻干机"),
    ]
    for k, v in list(zh.items()):
        if isinstance(v, str):
            nv = v
            for old, new in replacements_zh:
                nv = nv.replace(old, new)
            zh[k] = nv

    # B) 精确修正两台拆分机 & 算力终端 & 5 算力物品 & 创意标签 & 4 UI 音效字幕
    zh_updates = {
        "itemGroup.annihilation.pipes": "工业传输管网",
        "block.annihilation.industrial_electrolyzer": "工业电解槽",
        "block.annihilation.wet_acid_synthesizer": "湿法制酸釜",
        "tooltip.annihilation.wet_acid_synthesizer": "E2 化工制酸中心：专职合成浓硫酸、无水氢氟酸(AHF)、六氟化铀(UF6)、三氯氢硅、4A 沸石筛与 P507 萃取剂。",
        "tooltip.annihilation.wet_acid_synthesizer.lore": "『制酸与酸浸彻底解耦，让每一条现代化工管线一目了然。』",
        "block.annihilation.chemical_leaching_reactor": "酸浸反应釜",
        "tooltip.annihilation.chemical_leaching_reactor": "E2-E3 湿法酸浸与 PUREX 核后处理：酸浸火/雷/地粗相、回收多相尾渣硫锂、酸解核乏燃料棒提贫铀。",
        "tooltip.annihilation.chemical_leaching_reactor.lore": "『绝不浪费一根乏燃料棒——贫铀再萃取还能稳定产出凋相精粉。』",
        "block.annihilation.data_research_terminal": "UEG 数据衍化算力终端",
        "tooltip.annihilation.data_research_terminal": "开局自带基础终端：放入启动光盘（0 耗电 6 秒）解锁 E1 蓝图；装入 4 档算力配件推演 E2~E6 蓝图，投入圣所芯片不消耗极速破译元素分支。",
        "tooltip.annihilation.data_research_terminal.lore": "『前文明留给休眠舱火种的最后一台离线演算法机。』",
        "item.annihilation.pod_boot_disc": "休眠舱启动光盘",
        "tooltip.annihilation.pod_boot_disc": "放入【UEG 数据衍化算力终端】输入槽（0 耗电，6 秒）即可破译 E1 蓝图包并导出 01 号黑匣子。",
        "tooltip.annihilation.pod_boot_disc.lore": "『盘面刻着前文明最后的留言：唤醒火种，封堵双界连接点。』",
        "item.annihilation.compute_module_t1": "算力协处理模块 Mk.I",
        "tooltip.annihilation.compute_module_t1": "装入【UEG 数据衍化算力终端】CAT 槽（不消耗）：解锁 E2 蓝图推演权限，算力加速 1.5×。",
        "tooltip.annihilation.compute_module_t1.lore": "『第一代钢-铜协处理刀片，足以演算雷纹合金与核裂变模型。』",
        "item.annihilation.compute_module_t2": "光谱解析阵列 Mk.II",
        "tooltip.annihilation.compute_module_t2": "装入【UEG 数据衍化算力终端】CAT 槽（不消耗）：解锁 E3 蓝图推演权限，算力加速 2.5×。",
        "tooltip.annihilation.compute_module_t2.lore": "『可并行解算十一本征元素连续光谱与托卡马克磁约束方程。』",
        "item.annihilation.compute_module_t3": "相位量子演算核 Mk.III",
        "tooltip.annihilation.compute_module_t3": "装入【UEG 数据衍化算力终端】CAT 槽（不消耗）：解锁 E4 蓝图推演权限，算力加速 4.0×。",
        "tooltip.annihilation.compute_module_t3.lore": "『基于蚀刻相位晶圆打造，推演跨维以太虹吸与高空反物质捕集。』",
        "item.annihilation.compute_module_t4": "奇点视界衍算矩阵 Mk.IV",
        "tooltip.annihilation.compute_module_t4": "装入【UEG 数据衍化算力终端】CAT 槽（不消耗）：解锁 E5-E6 全终局蓝图推演权限，算力加速 8.0×。",
        "tooltip.annihilation.compute_module_t4.lore": "『以跃迁棱镜折算视界边界——将翻面的双界沙漏重新掰回正轨。』",
        "subtitles.annihilation.ui_open_boot": "UEG 终端：全息界面展开",
        "subtitles.annihilation.ui_close_shut": "UEG 终端：界面消磁收起",
        "subtitles.annihilation.ui_click_blip": "UEG 终端：战术按键提示",
        "subtitles.annihilation.ui_research_unlock": "UEG 算力终端：蓝图破译完成",
    }
    en_updates = {
        "itemGroup.annihilation.pipes": "Industrial Pipe Network",
        "block.annihilation.industrial_electrolyzer": "Industrial Electrolyzer",
        "block.annihilation.wet_acid_synthesizer": "Wet Acid Synthesizer",
        "block.annihilation.chemical_leaching_reactor": "Acid Leaching Reactor",
        "block.annihilation.data_research_terminal": "UEG Data Research Terminal",
        "block.annihilation.mixer_settler_bank": "Counter-Current Extractor",
        "block.annihilation.cryogenic_distillation_column": "Cryogenic Distillation Column",
        "block.annihilation.czochralski_puller": "Single-Crystal Puller",
        "block.annihilation.aether_phase_reactor": "Aether Phase Reactor",
        "item.annihilation.pod_boot_disc": "Cryopod Boot Disc",
        "item.annihilation.compute_module_t1": "Compute Co-Processor Module Mk.I",
        "item.annihilation.compute_module_t2": "Spectrum Analysis Array Mk.II",
        "item.annihilation.compute_module_t3": "Phase Quantum Core Mk.III",
        "item.annihilation.compute_module_t4": "Singularity Compute Matrix Mk.IV",
        "subtitles.annihilation.ui_open_boot": "UEG Terminal: Boot Open",
        "subtitles.annihilation.ui_close_shut": "UEG Terminal: Shut Down",
        "subtitles.annihilation.ui_click_blip": "UEG Terminal: Tactical Click",
        "subtitles.annihilation.ui_research_unlock": "UEG Compute Terminal: Blueprint Decoded",
    }

    for pid, zhn, enn, kind_zh, tier, rate_desc in PIPE_SPECS:
        zh_updates[f"block.annihilation.{pid}"] = zhn
        zh_updates[f"tooltip.annihilation.{pid}"] = (
            f"T{tier} {kind_zh}管道（{rate_desc}）| 6向自动连通；空手潜行右键某面循环切换 [自动/主动抽取/禁用]。"
        )
        zh_updates[f"tooltip.annihilation.{pid}.lore"] = "『UEG 工业总线标准细管——BFS 多跳直达、防回弹、严守机器输入/输出槽位。』"
        en_updates[f"block.annihilation.{pid}"] = enn

    for gid, zhn, enn, desc in GLASS_PANES:
        zh_updates[f"item.annihilation.{gid}"] = zhn
        zh_updates[f"tooltip.annihilation.{gid}"] = desc
        zh_updates[f"tooltip.annihilation.{gid}.lore"] = "『高强耐压合金透明材料，用于制造流体与复合导能管壁。』"
        en_updates[f"item.annihilation.{gid}"] = enn

    zh.update(zh_updates)
    en.update(en_updates)
    write_json(zh_path, zh)
    write_json(en_path, en)
    print(f"[v5.4] Lang synced: zh_cn={len(zh)} keys, en_us={len(en)} keys")


def main():
    generate_ui_sounds()
    generate_slim_pipe_models()
    generate_new_machines_and_research_items()
    update_v54_recipes()
    update_lang_files()
    generate_vanilla_ueg_guis()
    print("[v5.4] ALL unified assets & configs generated successfully!")


if __name__ == "__main__":
    main()
