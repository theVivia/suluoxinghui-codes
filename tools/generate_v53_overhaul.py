#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
《湮灭物质 × 以太纪元》v5.3 深度联动与打磨一体化资产/音频/配方/成就/Tooltip 生成器：
1. 合成 11 套原创工业/神兵/反应/生物 Ogg Vorbis 音效（严格保留用户原版 aether_pulse.ogg），生成 sounds.json；
2. 生成 3 款高阶合金阶梯外壳（星心/虚界/湮灭）16 帧 NMM 动态贴图、黑匣子 5~8、3 枚新生物刷怪蛋、
   2 台发电巨构（托卡马克氘氚聚变发电堆 & 正反物质湮灭发电核）方块贴图/模型/战利品表；
3. 绘制 5 种独立建模生物专属 64×64 贴图与自发光层（绝不覆盖用户原版 592×592 aether_devourer.png！）；
4. 补全【外壳阶梯钥匙链】与全部 52 台机器生存可合成配方（覆盖原版 Mk.1~Mk.5 + 裂变核电 + 全部 17 台新机）；
5. 扩展完整 44 节点联动成就树（覆盖 E0~E6 全外壳钥匙、核电 PUREX、聚变/正反物质发电、6 种生物、36 把神兵、Boss 与 E6 毕业）；
6. 为全模组 300+ 物品与方块生成无遗漏的 zh_cn.json & en_us.json 名称 + tooltip 工艺说明 + lore 世界观档案！
"""

from __future__ import annotations
import json
import math
import os
import random
import re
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

from generate_item_block_textures import TIER_ACCENTS, _ueg_chassis_base, hex_rgb, lerp_rgb
from generate_prestige_alloys import FRAMES, render_prestige_casing_frame
from generate_aether_dlc_assets import ELEMENTS, WEAPONS_TABLE, E6_ACCENT

ROOT = TOOLS_DIR.parent
RES_ASSETS = ROOT / "src" / "main" / "resources" / "assets" / "annihilation"
RES_DATA = ROOT / "src" / "main" / "resources" / "data" / "annihilation"
GEN_ASSETS = ROOT / "src" / "main" / "generated" / "assets" / "annihilation"
GEN_DATA = ROOT / "src" / "main" / "generated" / "data" / "annihilation"
MC_TAGS_BLOCK = ROOT / "src" / "main" / "generated" / "data" / "minecraft" / "tags" / "block"

FFMPEG_CANDIDATES = [
    r"D:\FFmpeg\bin\ffmpeg.EXE",
    r"D:\FFmpeg\bin\ffmpeg.exe",
    "ffmpeg",
]


def find_ffmpeg() -> str:
    for c in FFMPEG_CANDIDATES:
        if os.path.exists(c):
            return c
    return "ffmpeg"


def write_json(path: Path, data: dict | list):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


# ==============================================================================
# 1. 合成 11 套原创 Ogg Vorbis 工业/神兵/反应/生物音效 + sounds.json
# ==============================================================================
def synth_ogg(out_path: Path, duration_s: float, sample_fn, sample_rate: int = 22050):
    n = int(duration_s * sample_rate)
    samples = bytearray()
    for i in range(n):
        t = i / sample_rate
        v = sample_fn(t, duration_s)
        # 首尾 15ms 软包络避免爆音
        fade_in = min(1.0, t / 0.015)
        fade_out = min(1.0, (duration_s - t) / 0.025)
        v = max(-0.95, min(0.95, v * fade_in * fade_out))
        samples.extend(struct.pack("<h", int(v * 32767)))

    out_path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tf:
        wav_path = tf.name
    try:
        with wave.open(wav_path, "wb") as wf:
            wf.setnchannels(1)
            wf.setsampwidth(2)
            wf.setframerate(sample_rate)
            wf.writeframes(bytes(samples))
        ffmpeg = find_ffmpeg()
        subprocess.run(
            [ffmpeg, "-y", "-loglevel", "error", "-i", wav_path, "-c:a", "libvorbis", "-q:a", "4", str(out_path)],
            check=True,
        )
    finally:
        if os.path.exists(wav_path):
            os.remove(wav_path)


def generate_sounds():
    snd_dir = RES_ASSETS / "sounds"
    rng = random.Random(20260530)
    noise_buf = [rng.uniform(-1.0, 1.0) for _ in range(44100)]

    def n_at(t: float) -> float:
        return noise_buf[int(t * 22050) % len(noise_buf)]

    specs = {
        "machine_electrolyzer_hum": (
            1.6,
            lambda t, d: 0.35 * math.sin(2 * math.pi * 110 * t)
            + 0.22 * math.sin(2 * math.pi * 220 * t + 0.4 * math.sin(6 * t))
            + 0.12 * math.sin(2 * math.pi * 330 * t)
            + 0.04 * n_at(t),
        ),
        "machine_chemical_bubble": (
            1.5,
            lambda t, d: 0.22 * math.sin(2 * math.pi * (240 + 180 * math.sin(14 * t) ** 2) * t) * (0.4 + 0.6 * abs(math.sin(9 * t)))
            + 0.12 * n_at(t) * abs(math.sin(11 * t)),
        ),
        "machine_cryo_hiss": (
            1.4,
            lambda t, d: 0.30 * n_at(t) * (0.5 + 0.5 * math.sin(math.pi * t / d))
            + 0.14 * math.sin(2 * math.pi * (1400 - 300 * t / d) * t),
        ),
        "machine_press_thump": (
            0.75,
            lambda t, d: (0.75 * math.sin(2 * math.pi * (145 * math.exp(-6.5 * t) + 42) * t) + 0.25 * n_at(t))
            * math.exp(-4.2 * t),
        ),
        "machine_collider_charge": (
            1.8,
            lambda t, d: 0.38 * math.sin(2 * math.pi * (120 + 260 * (t / d) ** 1.4) * t)
            + 0.24 * math.sin(2 * math.pi * (240 + 520 * (t / d) ** 1.4) * t)
            + 0.10 * math.sin(2 * math.pi * 55 * t),
        ),
        "machine_void_genesis": (
            2.0,
            lambda t, d: 0.30 * math.sin(2 * math.pi * 440 * t) * math.exp(-0.9 * t)
            + 0.28 * math.sin(2 * math.pi * 659.25 * t) * math.exp(-0.8 * t)
            + 0.24 * math.sin(2 * math.pi * 880 * t) * (0.5 + 0.5 * math.sin(8 * t))
            + 0.15 * math.sin(2 * math.pi * 1318.5 * t) * math.exp(-1.1 * t),
        ),
        "weapon_blade_slash": (
            0.42,
            lambda t, d: (0.45 * math.sin(2 * math.pi * (920 - 650 * t / d) * t) + 0.40 * n_at(t))
            * math.exp(-5.0 * t),
        ),
        "weapon_railbow_fire": (
            0.55,
            lambda t, d: (0.55 * math.sin(2 * math.pi * (1800 * math.exp(-7.0 * t) + 180) * t)
            + 0.30 * math.sin(2 * math.pi * 85 * t)
            + 0.20 * n_at(t)) * math.exp(-4.5 * t),
        ),
        "weapon_annihilation_erase": (
            1.1,
            lambda t, d: (0.50 * math.sin(2 * math.pi * (95 * math.exp(-2.2 * t) + 36) * t)
            + 0.35 * math.sin(2 * math.pi * (680 - 520 * t / d) * t)
            + 0.22 * n_at(t)) * math.exp(-2.1 * t),
        ),
        "reaction_trigger": (
            0.50,
            lambda t, d: (0.42 * math.sin(2 * math.pi * (523.25 + 420 * t / d) * t)
            + 0.32 * math.sin(2 * math.pi * (783.99 + 520 * t / d) * t)) * math.exp(-4.0 * t),
        ),
        "entity_voidspawn_screech": (
            0.85,
            lambda t, d: (0.42 * math.sin(2 * math.pi * (620 + 280 * math.sin(24 * t)) * t)
            + 0.25 * n_at(t)) * math.exp(-2.4 * t),
        ),
    }

    for name, (dur, fn) in specs.items():
        synth_ogg(snd_dir / f"{name}.ogg", dur, fn)

    # 校验用户原版以太能量音效 aether_pulse.ogg 完好存在
    assert (snd_dir / "aether_pulse.ogg").exists(), "Missing ported user aether_pulse.ogg!"

    sounds_json = {
        "aether_pulse": {"subtitle": "subtitles.annihilation.aether_pulse", "sounds": ["annihilation:aether_pulse"]},
        "machine_electrolyzer_hum": {"subtitle": "subtitles.annihilation.machine_electrolyzer_hum", "sounds": ["annihilation:machine_electrolyzer_hum"]},
        "machine_chemical_bubble": {"subtitle": "subtitles.annihilation.machine_chemical_bubble", "sounds": ["annihilation:machine_chemical_bubble"]},
        "machine_cryo_hiss": {"subtitle": "subtitles.annihilation.machine_cryo_hiss", "sounds": ["annihilation:machine_cryo_hiss"]},
        "machine_press_thump": {"subtitle": "subtitles.annihilation.machine_press_thump", "sounds": ["annihilation:machine_press_thump"]},
        "machine_collider_charge": {"subtitle": "subtitles.annihilation.machine_collider_charge", "sounds": ["annihilation:machine_collider_charge"]},
        "machine_void_genesis": {"subtitle": "subtitles.annihilation.machine_void_genesis", "sounds": ["annihilation:machine_void_genesis"]},
        "weapon_blade_slash": {"subtitle": "subtitles.annihilation.weapon_blade_slash", "sounds": ["annihilation:weapon_blade_slash"]},
        "weapon_railbow_fire": {"subtitle": "subtitles.annihilation.weapon_railbow_fire", "sounds": ["annihilation:weapon_railbow_fire"]},
        "weapon_annihilation_erase": {"subtitle": "subtitles.annihilation.weapon_annihilation_erase", "sounds": ["annihilation:weapon_annihilation_erase"]},
        "reaction_trigger": {"subtitle": "subtitles.annihilation.reaction_trigger", "sounds": ["annihilation:reaction_trigger"]},
        "entity_voidspawn_screech": {"subtitle": "subtitles.annihilation.entity_voidspawn_screech", "sounds": ["annihilation:entity_voidspawn_screech"]},
    }
    write_json(RES_ASSETS / "sounds.json", sounds_json)
    print("[OK] Synthesized 11 Ogg Vorbis sounds + preserved aether_pulse.ogg + wrote sounds.json.")


# ==============================================================================
# 2. 高阶外壳 NMM、黑匣子 5~8、刷怪蛋、2 台发电巨构方块资产与 5 种独立生物贴图
# ==============================================================================
def save_item_model(item_id: str):
    write_json(
        RES_ASSETS / "models" / "item" / f"{item_id}.json",
        {"parent": "minecraft:item/generated", "textures": {"layer0": f"annihilation:item/{item_id}"}},
    )


def save_anim_strip(path: Path, frames: list[Image.Image], frametime: int = 2):
    w, h = frames[0].size
    strip = Image.new("RGBA", (w, h * len(frames)), (0, 0, 0, 0))
    for i, fr in enumerate(frames):
        strip.paste(fr, (0, i * h))
    path.parent.mkdir(parents=True, exist_ok=True)
    strip.save(path)
    write_json(Path(str(path) + ".mcmeta"), {"animation": {"frametime": frametime, "interpolate": True}})


def generate_new_items_and_machines():
    item_tex_dir = RES_ASSETS / "textures" / "item"
    block_tex_dir = RES_ASSETS / "textures" / "block"
    item_tex_dir.mkdir(parents=True, exist_ok=True)
    block_tex_dir.mkdir(parents=True, exist_ok=True)

    # 2.1 三款高阶阶梯合金外壳（16 帧 NMM 动态，严格沿用 generate_prestige_alloys 色系）
    casing_specs = {
        "starheart_alloy_casing": {
            "armor": [hex_rgb("#2A1508"), hex_rgb("#643412"), hex_rgb("#B86A22"), hex_rgb("#F2B84B"), hex_rgb("#FFF1B8")],
            "energy_lo": hex_rgb("#FF661A"), "energy_mid": hex_rgb("#FFD866"), "energy_hi": hex_rgb("#FFFFFF"),
            "aura": hex_rgb("#FFB833"), "aura_alpha": 110, "fx": "starheart",
        },
        "voidreach_alloy_casing": {
            "armor": [hex_rgb("#110A1E"), hex_rgb("#2C1A4A"), hex_rgb("#5A348E"), hex_rgb("#A166E8"), hex_rgb("#E5C8FF")],
            "energy_lo": hex_rgb("#6822CC"), "energy_mid": hex_rgb("#C966FF"), "energy_hi": hex_rgb("#F5E8FF"),
            "aura": hex_rgb("#A64DFF"), "aura_alpha": 120, "fx": "eclipse",
        },
        "annihilation_alloy_casing": {
            "armor": [hex_rgb("#0B0A10"), hex_rgb("#201826"), hex_rgb("#48283B"), hex_rgb("#8C3852"), hex_rgb("#F0C8D4")],
            "energy_lo": hex_rgb("#D9164B"), "energy_mid": hex_rgb("#FF4D79"), "energy_hi": hex_rgb("#FFF2F6"),
            "aura": hex_rgb("#FF2E55"), "aura_alpha": 140, "fx": "event_horizon",
        },
    }
    for cid, spec in casing_specs.items():
        frames = [render_prestige_casing_frame(spec, f) for f in range(FRAMES)]
        save_anim_strip(item_tex_dir / f"{cid}.png", frames, frametime=2)
        save_item_model(cid)

    # 2.2 UEG 加密黑匣子 #05 ~ #08
    chip_colors = [
        ("ueg_lore_chip_5", (229, 212, 41), (77, 240, 122)),
        ("ueg_lore_chip_6", (179, 102, 255), (99, 104, 143)),
        ("ueg_lore_chip_7", (255, 46, 67), (74, 227, 255)),
        ("ueg_lore_chip_8", (234, 242, 255), (245, 215, 127)),
    ]
    for cid, c1, c2 in chip_colors:
        im = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        d.rectangle([2, 3, 13, 13], fill=(18, 22, 32, 255), outline=(66, 80, 106, 255))
        d.rectangle([4, 5, 11, 10], fill=(10, 14, 22, 255))
        d.rectangle([5, 6, 10, 7], fill=(*c1, 255))
        d.rectangle([5, 8, 8, 9], fill=(*c2, 255))
        for px in (4, 6, 8, 10):
            d.rectangle([px, 13, px, 14], fill=(235, 198, 92, 255))
        im.save(item_tex_dir / f"{cid}.png")
        save_item_model(cid)

    # 2.3 三枚新增特色生物刷怪蛋
    egg_specs = [
        ("phase_jelly_spawn_egg", (72, 168, 225), (178, 255, 234)),
        ("pyroclast_automaton_spawn_egg", (54, 38, 34), (255, 96, 24)),
        ("isotope_wraith_spawn_egg", (30, 44, 34), (108, 255, 128)),
    ]
    for eid, base_c, spot_c in egg_specs:
        im = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        d.ellipse([3, 2, 12, 14], fill=(*base_c, 255), outline=(14, 16, 24, 255))
        d.ellipse([5, 4, 8, 7], fill=(*spot_c, 255))
        d.ellipse([8, 8, 10, 11], fill=(*spot_c, 255))
        d.point([(6, 10), (9, 5)], fill=(255, 255, 255, 230))
        im.save(item_tex_dir / f"{eid}.png")
        save_item_model(eid)

    # 2.4 两台大型产能巨构方块贴图（官方 _ueg_chassis_base 内核）
    new_machines = [
        ("tokamak_fusion_reactor", 3, TIER_ACCENTS[3][0], TIER_ACCENTS[3][1], (110, 245, 255)),
        ("annihilation_power_core", 5, TIER_ACCENTS[5][0], E6_ACCENT[1], (255, 46, 85)),
    ]
    for mid, tier_int, acc1, acc2, core_c in new_machines:
        for side_type in ("side", "top", "front", "front_lit"):
            img = _ueg_chassis_base(acc1, acc2, tier_int)
            d = ImageDraw.Draw(img)
            if side_type in ("front", "front_lit"):
                lit = (side_type == "front_lit")
                d.rectangle([3, 4, 12, 12], fill=(8, 11, 16, 255), outline=(44, 54, 70, 255))
                if mid == "tokamak_fusion_reactor":
                    ring_c = core_c if lit else lerp_rgb(core_c, (24, 36, 44), 0.65)
                    d.ellipse([4, 5, 11, 11], outline=(*ring_c, 255), width=2)
                    d.rectangle([7, 7, 8, 9], fill=(*(acc2 if lit else (38, 46, 52)), 255))
                else:
                    glow = core_c if lit else lerp_rgb(core_c, (26, 14, 22), 0.65)
                    d.rectangle([4, 5, 11, 11], outline=(*glow, 255))
                    d.line([(4, 5), (11, 11)], fill=(*glow, 255))
                    d.line([(11, 5), (4, 11)], fill=(*glow, 255))
                    d.rectangle([6, 7, 9, 9], fill=(*( (255, 245, 250) if lit else glow), 255))
            img.save(block_tex_dir / f"{mid}_{side_type}.png")

        # blockstate + block models + item model + loot table
        write_json(
            RES_ASSETS / "blockstates" / f"{mid}.json",
            {
                "variants": {
                    f"facing={f},lit={l}": {
                        "model": f"annihilation:block/{mid}{'_lit' if l == 'true' else ''}",
                        "y": rot,
                    }
                    for f, rot in [("north", 0), ("east", 90), ("south", 180), ("west", 270)]
                    for l in ("false", "true")
                }
            },
        )
        for lit_suf, front_suf in (("", "front"), ("_lit", "front_lit")):
            write_json(
                RES_ASSETS / "models" / "block" / f"{mid}{lit_suf}.json",
                {
                    "parent": "minecraft:block/orientable",
                    "textures": {
                        "top": f"annihilation:block/{mid}_top",
                        "front": f"annihilation:block/{mid}_{front_suf}",
                        "side": f"annihilation:block/{mid}_side",
                    },
                },
            )
        write_json(RES_ASSETS / "models" / "item" / f"{mid}.json", {"parent": f"annihilation:block/{mid}"})
        write_json(
            RES_DATA / "loot_table" / "blocks" / f"{mid}.json",
            {
                "type": "minecraft:block",
                "pools": [{
                    "rolls": 1,
                    "entries": [{"type": "minecraft:item", "name": f"annihilation:{mid}"}],
                    "conditions": [{"condition": "minecraft:survives_explosion"}],
                }],
            },
        )

    # 追加进 mineable/pickaxe.json
    pick_path = MC_TAGS_BLOCK / "mineable" / "pickaxe.json"
    if pick_path.exists():
        pick = json.loads(pick_path.read_text(encoding="utf-8"))
        vals = pick.get("values", [])
        for mid, *_ in new_machines:
            fq = f"annihilation:{mid}"
            if fq not in vals:
                vals.append(fq)
        pick["values"] = vals
        write_json(pick_path, pick)

    print("[OK] Generated 3 NMM high-tier casings, 4 lore chips, 3 spawn eggs, and 2 power generator block assets.")


def generate_creature_textures():
    ent_dir = RES_ASSETS / "textures" / "entity"
    ent_dir.mkdir(parents=True, exist_ok=True)
    # 严守红线：绝不触碰用户原版 592x592 aether_devourer.png!
    assert (ent_dir / "aether_devourer.png").exists(), "User aether_devourer.png missing!"

    def make_pair(name: str, base_fill, armor_trim, glow_col, accent_col):
        base = Image.new("RGBA", (64, 64), (*base_fill, 255))
        glow = Image.new("RGBA", (64, 64), (0, 0, 0, 0))
        db = ImageDraw.Draw(base)
        dg = ImageDraw.Draw(glow)
        # 科技装甲面板线 + 铆钉纹理
        for y in range(0, 64, 8):
            db.line([(0, y), (63, y)], fill=(*armor_trim, 255))
        for x in range(0, 64, 8):
            db.line([(x, 0), (x, 63)], fill=(*armor_trim, 255))
        # 核心能量电路纹路 + 同步自发光层
        for y in range(3, 64, 8):
            for x in range(2, 62, 8):
                db.rectangle([x, y, x + 3, y + 1], fill=(*accent_col, 255))
                dg.rectangle([x, y, x + 3, y + 1], fill=(*glow_col, 220))
        # 眼部 / 胸核高亮光栅
        db.rectangle([6, 4, 14, 6], fill=(*glow_col, 255))
        dg.rectangle([6, 4, 14, 6], fill=(*glow_col, 255))
        db.rectangle([10, 20, 18, 26], fill=(*accent_col, 255))
        dg.rectangle([11, 21, 17, 25], fill=(*glow_col, 255))
        base.save(ent_dir / f"{name}.png")
        glow.save(ent_dir / f"{name}_glow.png")

    make_pair("voidspawn", (22, 18, 34), (48, 34, 74), (210, 88, 255), (120, 62, 195))
    make_pair("sanctum_guardian", (32, 38, 48), (64, 76, 94), (255, 255, 255), (126, 214, 245))
    make_pair("phase_jelly", (34, 68, 108), (66, 134, 182), (178, 255, 234), (112, 220, 255))
    make_pair("pyroclast_automaton", (36, 26, 24), (68, 48, 42), (255, 92, 18), (255, 174, 48))
    make_pair("isotope_wraith", (22, 32, 26), (46, 66, 52), (105, 255, 128), (195, 255, 96))
    print("[OK] Generated bespoke 64x64 textures + emissive glow layers for all 5 non-Boss creatures (kept user aether_devourer.png intact).")


# ==============================================================================
# 3. 阶梯外壳钥匙链 + 全部 52 台机器完整生存合成配方
# ==============================================================================
def shaped(pattern: list[str], key: dict[str, str], result_id: str, count: int = 1) -> dict:
    return {
        "type": "minecraft:crafting_shaped",
        "category": "misc",
        "pattern": pattern,
        "key": {k: {"item": v} for k, v in key.items()},
        "result": {"id": result_id, "count": count},
    }


def generate_casing_ladder_and_all_machine_recipes():
    rec_dir = RES_DATA / "recipe"
    gen_rec_dir = GEN_DATA / "recipe"
    rec_dir.mkdir(parents=True, exist_ok=True)

    # --- 3.1 严格外壳升级钥匙链 ---
    # E1: steel_casing (已存在) -> E2: thundervein_alloy_casing (已用 steel_casing)
    # E3: duskshade_alloy_casing 严格改为由 thundervein_alloy_casing 升级！
    write_json(
        gen_rec_dir / "duskshade_alloy_casing.json",
        shaped(
            ["DCD", "GSG", "DCD"],
            {
                "D": "annihilation:duskshade_alloy_plate",
                "C": "annihilation:nickel_coil",
                "G": "annihilation:lead_gear",
                "S": "annihilation:thundervein_alloy_casing",
            },
            "annihilation:duskshade_alloy_casing",
            2,
        ),
    )
    # E4: starheart_alloy_casing 由 duskshade_alloy_casing 升级
    write_json(
        rec_dir / "starheart_alloy_casing.json",
        shaped(
            ["PCP", "GSG", "PCP"],
            {
                "P": "annihilation:starheart_alloy_plate",
                "C": "annihilation:starheart_alloy_coil",
                "G": "annihilation:chromium_gear",
                "S": "annihilation:duskshade_alloy_casing",
            },
            "annihilation:starheart_alloy_casing",
            2,
        ),
    )
    # E5: voidreach_alloy_casing 由 starheart_alloy_casing 升级
    write_json(
        rec_dir / "voidreach_alloy_casing.json",
        shaped(
            ["PCP", "GSG", "PCP"],
            {
                "P": "annihilation:voidreach_alloy_plate",
                "C": "annihilation:superconducting_coil",
                "G": "annihilation:tungsten_gear",
                "S": "annihilation:starheart_alloy_casing",
            },
            "annihilation:voidreach_alloy_casing",
            2,
        ),
    )
    # E6: annihilation_alloy_casing 由 voidreach_alloy_casing 升级
    write_json(
        rec_dir / "annihilation_alloy_casing.json",
        shaped(
            ["PAP", "WSW", "PDP"],
            {
                "P": "annihilation:annihilation_alloy_plate",
                "A": "annihilation:aether_plate",
                "W": "annihilation:warp_prism",
                "D": "annihilation:duality_catalyst",
                "S": "annihilation:voidreach_alloy_casing",
            },
            "annihilation:annihilation_alloy_casing",
            1,
        ),
    )

    # --- 3.2 原版 30 台 Mk.1 ~ Mk.5 工业机（全部严格以对应外壳为核心 + 阶梯升级） ---
    tier_defs = [
        (1, "annihilation:steel_casing", "annihilation:steel_plate", "annihilation:iron_gear", "annihilation:copper_coil"),
        (2, "annihilation:thundervein_alloy_casing", "annihilation:thundervein_alloy_plate", "annihilation:thundervein_alloy_gear", "annihilation:thundervein_alloy_coil"),
        (3, "annihilation:duskshade_alloy_casing", "annihilation:duskshade_alloy_plate", "annihilation:duskshade_alloy_gear", "annihilation:duskshade_alloy_coil"),
        (4, "annihilation:starheart_alloy_casing", "annihilation:starheart_alloy_plate", "annihilation:starheart_alloy_gear", "annihilation:starheart_alloy_coil"),
        (5, "annihilation:voidreach_alloy_casing", "annihilation:voidreach_alloy_plate", "annihilation:voidreach_alloy_gear", "annihilation:voidreach_alloy_coil"),
    ]
    machine_signatures = {
        "crusher": ("minecraft:piston", "minecraft:iron_block"),
        "alloy_smelter": ("minecraft:blast_furnace", "minecraft:redstone_block"),
        "plate_press": ("minecraft:anvil", "minecraft:piston"),
        "gear_cutter": ("minecraft:stonecutter", "annihilation:file"),
        "coil_former": ("minecraft:hopper", "annihilation:pliers"),
        "electric_furnace": ("minecraft:furnace", "minecraft:redstone_block"),
    }
    for mk, casing, plate, gear, coil in tier_defs:
        for family, (spec_a, spec_b) in machine_signatures.items():
            mid = f"{family}_mk{mk}"
            if mk == 1:
                write_json(
                    rec_dir / f"{mid}.json",
                    shaped(
                        ["PAP", "GCG", "PBP"],
                        {"P": plate, "G": gear, "C": casing, "A": spec_a, "B": coil},
                        f"annihilation:{mid}",
                    ),
                )
            else:
                prev = f"annihilation:{family}_mk{mk - 1}"
                write_json(
                    rec_dir / f"{mid}.json",
                    shaped(
                        ["PMP", "GCG", "PKP"],
                        {"P": plate, "M": prev, "G": gear, "C": casing, "K": coil},
                        f"annihilation:{mid}",
                    ),
                )

    # --- 3.3 原版基础发电 & 核电机械（严格绑定对应时代外壳钥匙） ---
    write_json(
        rec_dir / "furnace_generator.json",
        shaped(
            ["PFP", "GCG", "PBP"],
            {
                "P": "annihilation:steel_plate",
                "F": "minecraft:furnace",
                "G": "annihilation:copper_coil",
                "C": "annihilation:steel_casing",
                "B": "minecraft:redstone_block",
            },
            "annihilation:furnace_generator",
        ),
    )
    write_json(
        rec_dir / "coolant_processor.json",
        shaped(
            ["PWP", "GCG", "PFP"],
            {
                "P": "annihilation:thundervein_alloy_plate",
                "W": "minecraft:water_bucket",
                "G": "annihilation:aluminium_gear",
                "C": "annihilation:thundervein_alloy_casing",
                "F": "annihilation:fluorite_dust",
            },
            "annihilation:coolant_processor",
        ),
    )
    write_json(
        rec_dir / "centrifuge.json",
        shaped(
            ["PGP", "DCD", "PKP"],
            {
                "P": "annihilation:duskshade_alloy_plate",
                "G": "annihilation:duskshade_alloy_gear",
                "D": "annihilation:nickel_coil",
                "C": "annihilation:duskshade_alloy_casing",
                "K": "minecraft:hopper",
            },
            "annihilation:centrifuge",
        ),
    )
    write_json(
        rec_dir / "fuel_assembler.json",
        shaped(
            ["PRP", "DCD", "PBP"],
            {
                "P": "annihilation:duskshade_alloy_plate",
                "R": "annihilation:empty_fuel_rod",
                "D": "annihilation:lead_plate",
                "C": "annihilation:duskshade_alloy_casing",
                "B": "minecraft:piston",
            },
            "annihilation:fuel_assembler",
        ),
    )
    write_json(
        rec_dir / "fission_reactor_controller.json",
        shaped(
            ["RCR", "DKD", "RGR"],
            {
                "R": "annihilation:reactor_casing",
                "C": "annihilation:duskshade_alloy_casing",
                "D": "annihilation:duskshade_alloy_coil",
                "K": "minecraft:redstone_block",
                "G": "annihilation:coolant_bucket",
            },
            "annihilation:fission_reactor_controller",
        ),
    )

    # --- 3.4 新增 2 台发电巨构 + 更新高阶新机器外壳严格走钥匙链 ---
    # 托卡马克氘氚聚变发电堆（E3/E4 核心产能 500k~1M E/t — E3 阶段即可真实合成！）
    write_json(
        rec_dir / "tokamak_fusion_reactor.json",
        shaped(
            ["PDP", "ECE", "PBP"],
            {
                "P": "annihilation:duskshade_alloy_plate",
                "D": "annihilation:coolant_bucket",
                "E": "annihilation:duskshade_alloy_coil",
                "C": "annihilation:duskshade_alloy_casing",
                "B": "annihilation:tungsten_plate",
            },
            "annihilation:tokamak_fusion_reactor",
        ),
    )
    # 无限液态以太源（E4 后期可合成：自动向相邻裂变堆与化工塔泵送液态以太！）
    write_json(
        rec_dir / "infinite_aether.json",
        shaped(
            ["ALA", "SCS", "ALA"],
            {
                "A": "annihilation:aether_crystal_block",
                "L": "annihilation:liquid_aether_bucket",
                "S": "annihilation:superconducting_coil",
                "C": "annihilation:starheart_alloy_casing",
            },
            "annihilation:infinite_aether",
        ),
    )
    # 修正重子物质压缩机（E3 真实可造，不提前锁 E4 星心板）
    write_json(
        gen_rec_dir / "matter_compressor.json",
        shaped(
            ["PPP", "GCG", "PIB"],
            {
                "P": "annihilation:duskshade_alloy_plate",
                "G": "annihilation:duskshade_alloy_gear",
                "C": "annihilation:duskshade_alloy_casing",
                "I": "minecraft:piston",
                "B": "minecraft:iron_block",
            },
            "annihilation:matter_compressor",
        ),
    )
    # 修正超导磁约束环（E4 后期可造，消除与虚界合金之间的循环死锁！）
    write_json(
        gen_rec_dir / "magnetic_confinement_ring.json",
        shaped(
            ["TSW", "SPT", "WST"],
            {
                "T": "annihilation:tungsten_plate",
                "W": "annihilation:tungsten_plate",
                "S": "annihilation:superconducting_coil",
                "P": "annihilation:starheart_alloy_plate",
            },
            "annihilation:magnetic_confinement_ring",
        ),
    )
    # 正反物质湮灭发电核（E5/E6 终局产能 10M~250M E/t，真正养活 100M E/t 空元造物炉！）
    write_json(
        rec_dir / "annihilation_power_core.json",
        shaped(
            ["ASA", "MCM", "AIA"],
            {
                "A": "annihilation:annihilation_ingot",
                "S": "annihilation:singularity_stabilizer",
                "M": "annihilation:magnetic_confinement_ring",
                "C": "annihilation:voidreach_alloy_casing",
                "I": "annihilation:aether_ingot",
            },
            "annihilation:annihilation_power_core",
        ),
    )
    # 升级高阶化工/奇点/E6 机器使用对应阶梯外壳（严格消除鸡生蛋循环死锁！）
    for mid, casing, p1, p2, p3 in [
        ("czochralski_puller", "annihilation:starheart_alloy_casing", "annihilation:starheart_alloy_plate", "minecraft:glass", "annihilation:starheart_alloy_coil"),
        ("supercritical_lyophilizer", "annihilation:starheart_alloy_casing", "annihilation:starheart_alloy_plate", "annihilation:coolant_bucket", "annihilation:tungsten_gear"),
        ("hip_element_compressor", "annihilation:starheart_alloy_casing", "annihilation:tungsten_plate", "minecraft:anvil", "annihilation:starheart_alloy_gear"),
        ("aether_phase_reactor", "annihilation:starheart_alloy_casing", "annihilation:starheart_alloy_plate", "annihilation:phase_engine_scrap", "annihilation:starheart_alloy_coil"),
        ("antimatter_collector", "annihilation:starheart_alloy_casing", "annihilation:baryon_confinement_lining", "annihilation:starheart_alloy_coil", "annihilation:superconducting_coil"),
        ("annihilation_chamber", "annihilation:voidreach_alloy_casing", "annihilation:voidreach_alloy_plate", "annihilation:magnetic_confinement_ring", "annihilation:stellar_first_wall"),
        ("singularity_press", "annihilation:voidreach_alloy_casing", "annihilation:voidreach_alloy_plate", "annihilation:singularity_stabilizer", "annihilation:duality_catalyst"),
        ("void_creation_furnace", "annihilation:annihilation_alloy_casing", "annihilation:annihilation_singularity", "annihilation:rogue_phase_core", "annihilation:aether_crystal_block"),
        ("world_gene_bank", "annihilation:annihilation_alloy_casing", "annihilation:world_gene_seed", "annihilation:duality_catalyst", "annihilation:aether_plate"),
    ]:
        write_json(
            gen_rec_dir / f"{mid}.json",
            shaped(
                ["ABA", "DCD", "ABA"],
                {"A": p1, "B": p2, "D": p3, "C": casing},
                f"annihilation:{mid}",
            ),
        )

    print("[OK] Generated complete E1->E6 Casing Key Ladder & survival crafting recipes for all 52 machines.")


# ==============================================================================
# 4. 补全 44 节点深度联动成就树
# ==============================================================================
def generate_44_advancements():
    adv_dir = RES_DATA / "advancement" / "aether"
    adv_dir.mkdir(parents=True, exist_ok=True)
    # 清理旧文件重写完整 44 节点无环有向树
    for old in adv_dir.glob("*.json"):
        old.unlink()

    def inv_adv(aid, parent, icon, title, desc, items, frame="task", toast=True, announce=True, bg=None):
        disp = {
            "icon": {"id": icon},
            "title": {"text": title},
            "description": {"text": desc},
            "frame": frame,
            "show_toast": toast,
            "announce_to_chat": announce,
        }
        if bg:
            disp["background"] = bg
        node = {
            "display": disp,
            "criteria": {
                "has_item": {
                    "trigger": "minecraft:inventory_changed",
                    "conditions": {"items": [{"items": items}]},
                }
            },
        }
        if parent:
            node["parent"] = f"annihilation:aether/{parent}"
        write_json(adv_dir / f"{aid}.json", node)

    def kill_adv(aid, parent, icon, title, desc, entity_id, frame="goal"):
        node = {
            "parent": f"annihilation:aether/{parent}",
            "display": {
                "icon": {"id": icon},
                "title": {"text": title},
                "description": {"text": desc},
                "frame": frame,
                "show_toast": True,
                "announce_to_chat": True,
            },
            "criteria": {
                "killed": {
                    "trigger": "minecraft:player_killed_entity",
                    "conditions": {"entity": {"type": entity_id}},
                }
            },
        }
        write_json(adv_dir / f"{aid}.json", node)

    # ===== 主干线：E1 -> E6 外壳钥匙与文明阶梯 =====
    inv_adv("root", None, "annihilation:steel_casing",
            "星辉重工：重启纪元", "锻造第一块【钢外壳】——开启 E1 机械工业与上古联邦遗产的第一把钥匙",
            ["annihilation:steel_casing"], frame="task", toast=False, announce=False,
            bg="minecraft:textures/block/deepslate_tiles.png")

    inv_adv("e1_power", "root", "annihilation:furnace_generator",
            "第一束工业电流", "制造火力发电机并搭建 E1 Mk.1 重工产线",
            ["annihilation:furnace_generator"])
    inv_adv("e2_key", "e1_power", "annihilation:thundervein_alloy_casing",
            "E2 钥匙：雷纹合金外壳", "用雷纹合金板将钢外壳升级为【雷纹合金外壳】，叩开现代电化学之门",
            ["annihilation:thundervein_alloy_casing"], frame="goal")
    inv_adv("chlor_alkali", "e2_key", "annihilation:industrial_electrolyzer",
            "氯碱与霍尔炼铝", "建造工业氯碱与炼铝电解槽，开启无机化工原料自给",
            ["annihilation:industrial_electrolyzer"])
    inv_adv("acid_leaching", "chlor_alkali", "annihilation:chemical_leaching_reactor",
            "浓硫酸与氢氟酸之海", "建造衬铅湿法酸浸与氟化釜，解锁萤石制 AHF 与酸浸工艺",
            ["annihilation:chemical_leaching_reactor"])
    inv_adv("coolant_loop", "e2_key", "annihilation:coolant_processor",
            "氟化冷却循环", "制造冷却液加工器，为裂变核电与深冷精馏提供核心冷媒",
            ["annihilation:coolant_processor"])

    # ===== E3：暮影钥匙 · 裂变核电 · PUREX · EP 捕集 · 托卡马克聚变 =====
    inv_adv("e3_key", "acid_leaching", "annihilation:duskshade_alloy_casing",
            "E3 钥匙：暮影合金外壳", "以雷纹外壳升级出【暮影合金外壳】，正式踏入裂变核能与元素提纯纪元",
            ["annihilation:duskshade_alloy_casing"], frame="goal")
    inv_adv("fission_online", "e3_key", "annihilation:fission_reactor_controller",
            "临界点火：裂变核电站", "制造核裂变反应堆控制器，搭建高功率裂变堆芯",
            ["annihilation:fission_reactor_controller"], frame="goal")
    inv_adv("purex_cycle", "fission_online", "annihilation:enriched_uranium",
            "PUREX 乏燃料闭环再生", "在酸浸釜溶解乏燃料棒，并在 P507 萃取箱回收浓缩铀与『凋』相精炼粉",
            ["annihilation:spent_fuel_rod"])
    inv_adv("ep_capture", "e3_key", "annihilation:element_purifier",
            "EP 十一相光谱捕集", "建造 EP 环境多相捕集塔，扫描群系 11 元素连续丰度谱",
            ["annihilation:element_purifier"])
    inv_adv("sx_line", "ep_capture", "annihilation:mixer_settler_bank",
            "湿法 P507 逆流萃取线", "建造 P507 逆流串级萃取箱，精炼火/雷/地相元素并支援 PUREX 核回收",
            ["annihilation:mixer_settler_bank"])
    inv_adv("cryo_line", "ep_capture", "annihilation:cryogenic_distillation_column",
            "林德双塔深冷精馏线", "建造林德深冷精馏塔，提纯冰/水/风相并副产聚变氘气瓶",
            ["annihilation:cryogenic_distillation_column"])
    inv_adv("deuterium_tritium", "cryo_line", "annihilation:deuterium_cell",
            "聚变之种：氘与氚", "从深冷精馏获得氘气瓶，迈向人工太阳的能源跃迁",
            ["annihilation:deuterium_cell"])
    inv_adv("tokamak_fusion", "deuterium_tritium", "annihilation:tokamak_fusion_reactor",
            "人工太阳：托卡马克聚变堆", "建成【托卡马克氘氚聚变发电堆】，输出 500k~1M E/t 级超核电力！",
            ["annihilation:tokamak_fusion_reactor"], frame="challenge")
    inv_adv("matter_comp", "e3_key", "annihilation:matter_compressor",
            "重子压实：质量团", "建造重子物质压缩机，为后续正反物质对撞储备重子质量团",
            ["annihilation:matter_compressor"])

    # ===== E4：星心钥匙 · 单晶/冻干 · EC 烧结 · 液态以太 · 高空反物质 =====
    inv_adv("e4_key", "e3_key", "annihilation:starheart_alloy_casing",
            "E4 钥匙：星心合金外壳", "由暮影外壳升级出【星心合金外壳】，进入高维芯片、以太与反物质纪元",
            ["annihilation:starheart_alloy_casing"], frame="goal")
    inv_adv("cz_wafer", "e4_key", "annihilation:czochralski_puller",
            "9N 悬浮区熔单晶硅", "建造柴氏单晶炉，拉制多晶硅晶锭与高维相位光刻晶圆",
            ["annihilation:czochralski_puller"])
    inv_adv("sfe_bio", "e4_key", "annihilation:supercritical_lyophilizer",
            "-80°C 超临界生命冻干", "建造超临界萃取与真空冻干机，安全提炼木/生/凋热敏相（切忌入电炉！）",
            ["annihilation:supercritical_lyophilizer"])
    inv_adv("ec_sinter", "e4_key", "annihilation:hip_element_compressor",
            "EC 热等静压本征烧结", "建造 EC 热等静压烧结机，用上古统御芯片压制 11 本征元素稳态块",
            ["annihilation:hip_element_compressor"])
    inv_adv("aether_siphon", "e4_key", "annihilation:aether_phase_reactor",
            "以太相位虹吸与潘宁阱", "建造以太相位反应塔虹吸液态以太（断冷将引发亚空间噬元入侵！）",
            ["annihilation:aether_phase_reactor"], frame="goal")
    inv_adv("liquid_aether_get", "aether_siphon", "annihilation:liquid_aether_bucket",
            "星钢靛蓝：液态以太", "装桶获取液态以太，可用于裂变堆 2× 超频、托卡马克增压与以太神装",
            ["annihilation:liquid_aether_bucket"])
    inv_adv("infinite_aether", "liquid_aether_get", "annihilation:infinite_aether",
            "永动虹吸泉：无限以太", "合成无限以太源，自动向相邻裂变堆与化工塔泵送液态以太",
            ["annihilation:infinite_aether"], frame="goal")
    inv_adv("antimatter_sky", "e4_key", "annihilation:antimatter_collector",
            "云端捕手：高空反物质", "建造高空反物质捕集器（须置于 Y≥128 露天）收集反物质团",
            ["annihilation:antimatter_collector"], frame="goal")
    inv_adv("dual_catalysts", "aether_siphon", "annihilation:duality_catalyst",
            "六大双元素工业合晶", "在以太反应塔合成超导线圈、星壁、重子衬套、跃迁棱镜与生灭催化剂",
            ["annihilation:superconducting_coil", "annihilation:stellar_first_wall", "annihilation:baryon_confinement_lining", "annihilation:warp_prism", "annihilation:duality_catalyst"])

    # ===== E5：虚界钥匙 · 正反物质对撞 · 湮灭发电核 · 视界奇点 =====
    inv_adv("e5_key", "antimatter_sky", "annihilation:voidreach_alloy_casing",
            "E5 钥匙：虚界合金外壳", "以星心外壳与超导线圈铸成【虚界合金外壳】，触碰宇宙底层视界",
            ["annihilation:voidreach_alloy_casing"], frame="goal")
    inv_adv("collider_online", "e5_key", "annihilation:annihilation_chamber",
            "磁约束正反物质对撞", "建造湮灭反应腔并环绕 4 座磁约束环，安全合成湮灭粒",
            ["annihilation:annihilation_chamber"], frame="goal")
    inv_adv("annihilation_power", "collider_online", "annihilation:annihilation_power_core",
            "亿瓦级引擎：正反物质发电核", "建成【正反物质湮灭发电核】，最高输出 250,000,000 E/t 驱动空元造物炉！",
            ["annihilation:annihilation_power_core"], frame="challenge")
    inv_adv("singularity_forge", "collider_online", "annihilation:singularity_press",
            "视界奇点坍缩", "建造视界奇点压制机，将湮灭锭压制为【湮灭奇点】",
            ["annihilation:annihilation_singularity"], frame="challenge")

    # ===== 武装与 36 神兵分支 =====
    inv_adv("first_blade", "ec_sinter", "annihilation:pyro_blade",
            "元素魔导战刃", "铸造任意一把本征元素魔导战刃，激活 55 种双元素战斗反应",
            [f"annihilation:{e[0]}_blade" for e in ELEMENTS])
    inv_adv("first_railbow", "first_blade", "annihilation:optico_railbow",
            "44m 电磁相位狙击", "铸造任意一把本征元素电磁导轨弓弩，专克高空相位护盾",
            [f"annihilation:{e[0]}_railbow" for e in ELEMENTS])
    inv_adv("first_artifact", "first_blade", "annihilation:hydro_artifact",
            "法器与辐射净化术", "铸造任意一件本征元素法器（水/生法器可瞬间净化裂变核辐射中毒！）",
            [f"annihilation:{e[0]}_artifact" for e in ELEMENTS])
    inv_adv("energy_core", "first_blade", "annihilation:energy_recovery_protocol",
            "随身无线受电核", "制作能量恢复接口/协议/传输核心，从厂区发电口抽能为全身神兵无损续航",
            ["annihilation:energy_recovery_interface", "annihilation:energy_recovery_protocol", "annihilation:energy_recovery_transmission"])
    inv_adv("annihilation_sword", "singularity_forge", "annihilation:annihilation_sword",
            "冠名超模：造就一个『不存在』", "锻造模组至高神兵【湮灭之剑】，一剑抹除 25% 最大生命并碎盾！",
            ["annihilation:annihilation_sword"], frame="challenge")
    inv_adv("annihilation_armor", "singularity_forge", "annihilation:annihilation_chestplate",
            "星辉降临：四件套飞行神甲", "集齐湮灭合金四件套，激活全天候创造飞行与绝境相位回溯护盾！",
            ["annihilation:annihilation_chestplate"], frame="challenge")

    # ===== 6 大生物生态与上古圣所探索分支 =====
    inv_adv("sanctum_discovery", "ep_capture", "annihilation:pyro_mastery_chip",
            "上古圣所统御定标", "探索主世界/下界/末地 11 元素圣所，获取任意《统御定标芯片》",
            [f"annihilation:{e[0]}_mastery_chip" for e in ELEMENTS], frame="goal")
    kill_adv("hunt_voidspawn", "aether_siphon", "annihilation:aether_dust",
             "驱逐厂区窃电蛭", "击杀亚空间渗透而来的【噬元生物】，守护你的化工电网",
             "annihilation:voidspawn", frame="task")
    kill_adv("hunt_guardian", "sanctum_discovery", "annihilation:phase_engine_scrap",
             "解构上古机甲守卫", "击败【上古圣所守卫者】，回收失落的以太相位引擎残骸",
             "annihilation:sanctum_guardian", frame="goal")
    kill_adv("hunt_phase_jelly", "ep_capture", "annihilation:anemo_crude_concentrate",
             "高空相位猎手", "击杀漂浮于高山云海的【相位织网水母】，采集高空风/光本征晶粉",
             "annihilation:phase_jelly", frame="task")
    kill_adv("hunt_pyroclast", "e2_key", "annihilation:sulfur_dust",
             "熄灭深渊锻造傀儡", "击杀盘踞恶地与下界的【熔核锻造傀儡】，缴获工业钨粉与硫磺",
             "annihilation:pyroclast_automaton", frame="task")
    kill_adv("hunt_wraith", "fission_online", "annihilation:deatho_crude_concentrate",
             "净化辐射畸变体", "击杀游荡于幽暗沼泽与荒原的【衰变辐射畸变体】，采集铀粉与『凋』相精粹",
             "annihilation:isotope_wraith", frame="task")

    # ===== E6 终局：黑匣子、Boss 讨伐与双毕业巨构 =====
    inv_adv("lore_collector", "sanctum_discovery", "annihilation:ueg_lore_chip_1",
            "上古联邦黑匣子考古", "收集并破译 UEG 联邦加密黑匣子，拼凑黄金纪元至火种协议真相",
            [f"annihilation:ueg_lore_chip_{i}" for i in range(1, 9)])
    kill_adv("slay_devourer", "singularity_forge", "annihilation:rogue_phase_core",
             "终局讨伐：以太吞噬者", "搭建祭坛召唤并击破四环旋转巨构 Boss【以太吞噬者】的 11 相护盾！",
             "annihilation:aether_devourer", frame="challenge")
    inv_adv("e6_key", "slay_devourer", "annihilation:annihilation_alloy_casing",
            "E6 钥匙：湮灭合金外壳", "升级出白金终局【湮灭合金外壳】，掌握重塑宇宙物质的终极权限",
            ["annihilation:annihilation_alloy_casing"], frame="challenge")
    inv_adv("e6_graduation", "e6_key", "annihilation:void_creation_furnace",
            "火种重燃：双冠毕业", "建造【空元造物炉】或【世界基因库复苏终端】，亲手重启蔚蓝星球！",
            ["annihilation:void_creation_furnace", "annihilation:world_gene_bank"], frame="challenge")

    count = len(list(adv_dir.glob("*.json")))
    print(f"[OK] Generated {count} connected advancements in {adv_dir}.")


# ==============================================================================
# 5. 全模组 300+ 物品与方块中英文名称 + Tooltip 说明书全量补齐
# ==============================================================================
def collect_all_mod_ids() -> tuple[set[str], set[str]]:
    items, blocks = set(), set()
    for rel, rx, is_blk in [
        ("src/main/java/com/annihilation/registry/ModItems.java", r'register\("([a-z0-9_]+)"', False),
        ("src/main/java/com/annihilation/registry/ModBlocks.java", r'registerBlock\("([a-z0-9_]+)"', True),
        ("src/main/java/com/annihilation/registry/ModMachines.java", r'register\("([a-z0-9_]+)"', True),
        ("src/main/java/com/annihilation/aether/registry/AetherItems.java", r'reg(?:Chem|Combat)\("([a-z0-9_]+)"', False),
    ]:
        txt = (ROOT / rel).read_text(encoding="utf-8")
        for m in re.finditer(rx, txt):
            items.add(m.group(1))
            if is_blk:
                blocks.add(m.group(1))
    for el_id, *_ in ELEMENTS:
        for suf in ("crude_concentrate", "refined_dust", "compact", "mastery_chip", "blade", "railbow", "artifact"):
            items.add(f"{el_id}_{suf}")
        if el_id in ("pyro", "electro", "geo"):
            items.add(f"{el_id}_leach_liquor")
        blocks.add(f"sanctum_core_{el_id}")
        items.add(f"sanctum_core_{el_id}")
    for b in (
        "aether_crystal_block", "magnetic_confinement_ring", "singularity_stabilizer",
        "infinite_aether", "aether_altar_core",
        "industrial_electrolyzer", "chemical_leaching_reactor", "element_purifier",
        "mixer_settler_bank", "cryogenic_distillation_column", "czochralski_puller",
        "supercritical_lyophilizer", "hip_element_compressor", "aether_phase_reactor",
        "matter_compressor", "antimatter_collector", "annihilation_chamber",
        "singularity_press", "void_creation_furnace", "world_gene_bank",
        "tokamak_fusion_reactor", "annihilation_power_core",
    ):
        blocks.add(b)
        items.add(b)
    return items, blocks


def generate_full_lang_and_tooltips():
    zh_path = GEN_ASSETS / "lang" / "zh_cn.json"
    en_path = GEN_ASSETS / "lang" / "en_us.json"
    zh = json.loads(zh_path.read_text(encoding="utf-8"))
    en = json.loads(en_path.read_text(encoding="utf-8"))

    # 5.1 新增翻译条目（新实体、新物品、新方块、12 音效字幕）
    extra_names = {
        "item.annihilation.starheart_alloy_casing": ("星心合金外壳", "Starheart Alloy Casing"),
        "item.annihilation.voidreach_alloy_casing": ("虚界合金外壳", "Voidreach Alloy Casing"),
        "item.annihilation.annihilation_alloy_casing": ("湮灭合金外壳", "Annihilation Alloy Casing"),
        "item.annihilation.ueg_lore_chip_5": ("UEG 加密黑匣子 #05 · 核电与 PUREX 闭环", "UEG Blackbox #05 · PUREX & Fission"),
        "item.annihilation.ueg_lore_chip_6": ("UEG 加密黑匣子 #06 · 相位生态畸变录", "UEG Blackbox #06 · Phase Ecology"),
        "item.annihilation.ueg_lore_chip_7": ("UEG 加密黑匣子 #07 · 湮灭奇点对撞日志", "UEG Blackbox #07 · Singularity Log"),
        "item.annihilation.ueg_lore_chip_8": ("UEG 加密黑匣子 #08 · 蔚蓝火种重启协议", "UEG Blackbox #08 · Genesis Protocol"),
        "item.annihilation.phase_jelly_spawn_egg": ("相位织网水母刷怪蛋", "Phase Jelly Spawn Egg"),
        "item.annihilation.pyroclast_automaton_spawn_egg": ("熔核锻造傀儡刷怪蛋", "Pyroclast Automaton Spawn Egg"),
        "item.annihilation.isotope_wraith_spawn_egg": ("衰变辐射畸变体刷怪蛋", "Isotope Wraith Spawn Egg"),
        "block.annihilation.tokamak_fusion_reactor": ("托卡马克氘氚聚变发电堆", "Tokamak D-T Fusion Reactor"),
        "block.annihilation.annihilation_power_core": ("正反物质湮灭发电核", "Annihilation Power Core"),
        "entity.annihilation.phase_jelly": ("相位织网水母", "Phase Jelly"),
        "entity.annihilation.pyroclast_automaton": ("熔核锻造傀儡", "Pyroclast Automaton"),
        "entity.annihilation.isotope_wraith": ("衰变辐射畸变体", "Isotope Wraith"),
        # 12 音效字幕
        "subtitles.annihilation.aether_pulse": ("以太脉冲共鸣", "Aether pulse resonates"),
        "subtitles.annihilation.machine_electrolyzer_hum": ("工业电解槽嗡鸣", "Electrolyzer hums"),
        "subtitles.annihilation.machine_chemical_bubble": ("化工反应釜沸腾", "Chemical reactor bubbles"),
        "subtitles.annihilation.machine_cryo_hiss": ("深冷精馏塔泄压嘶鸣", "Cryo column hisses"),
        "subtitles.annihilation.machine_press_thump": ("重型压机锻打轰鸣", "Heavy press thumps"),
        "subtitles.annihilation.machine_collider_charge": ("高能磁约束炉充能", "High-energy core charges"),
        "subtitles.annihilation.machine_void_genesis": ("空元奇点造物共鸣", "Void genesis chimes"),
        "subtitles.annihilation.weapon_blade_slash": ("元素相位弧光斩", "Elemental arc slash"),
        "subtitles.annihilation.weapon_railbow_fire": ("电磁导轨相位束发射", "Phase railbow fires"),
        "subtitles.annihilation.weapon_annihilation_erase": ("奇点存在抹除震爆", "Singularity erasure shockwave"),
        "subtitles.annihilation.reaction_trigger": ("双元素相位反应触发", "Elemental reaction triggered"),
        "subtitles.annihilation.entity_voidspawn_screech": ("亚空间噬元嘶啸", "Voidspawn screeches"),
    }
    for k, (z, e) in extra_names.items():
        zh[k] = z
        en[k] = e

    # 5.2 精准手工精修核心机器、外壳钥匙与关键物品的 Tooltip 说明书
    curated_tips: dict[str, tuple[str, str, str, str]] = {
        # (zh_tip, zh_lore, en_tip, en_lore)
        "steel_casing": (
            "[E1 阶段钥匙] Mk.1 全套重工机器与火力发电机的基础机壳",
            "联邦工业复兴的起点：以高碳钢与铁齿轮搭建的初代耐压框架。",
            "[E1 Key] Core chassis for all Mk.1 machines and Furnace Generator",
            "Starting point of UEG industrial revival.",
        ),
        "thundervein_alloy_casing": (
            "[E2 阶段钥匙] 由钢外壳升级；解锁 Mk.2 产线、电解槽、酸浸釜与冷却液加工器",
            "雷纹合金赋予机壳优异的导流与抗酸蚀特性。",
            "[E2 Key] Upgraded from Steel Casing; unlocks Mk.2 tier & basic chem machines",
            "Thundervein plating resists industrial acid corrosion.",
        ),
        "duskshade_alloy_casing": (
            "[E3 阶段钥匙] 由雷纹外壳升级；解锁 Mk.3、裂变核电、EP 捕集塔与托卡马克聚变堆",
            "掺铅暮影合金可有效屏蔽中子通量与 γ 辐射。",
            "[E3 Key] Upgraded from Thundervein Casing; unlocks Mk.3, Fission, EP & Fusion",
            "Lead-doped Duskshade shields intense neutron flux.",
        ),
        "starheart_alloy_casing": (
            "[E4 阶段钥匙] 由暮影外壳升级；解锁 Mk.4、单晶炉、冻干机、EC 烧结与以太反应塔",
            "承受恒星级热载荷与高维以太相位虹吸的星心外壳。",
            "[E4 Key] Upgraded from Duskshade Casing; unlocks Mk.4, CZ, SFE, HIP & Aether Reactor",
            "Engineered for stellar heat loads and liquid aether siphoning.",
        ),
        "voidreach_alloy_casing": (
            "[E5 阶段钥匙] 由星心外壳升级；解锁 Mk.5、湮灭反应腔、奇点压制机与正反物质发电核",
            "内置微米级超导磁阱骨架，防止反物质触壁湮灭。",
            "[E5 Key] Upgraded from Starheart Casing; unlocks Mk.5, Collider, Singularity & Antimatter Power",
            "Micro-superconducting ribs confine antimatter safely.",
        ),
        "annihilation_alloy_casing": (
            "[E6 毕业钥匙] 由虚界外壳升级；解锁【空元造物炉】与【世界基因库复苏终端】",
            "黄金纪元最高权限机壳，承载跨维度物质重组与行星生态重启。",
            "[E6 Key] Upgraded from Voidreach Casing; unlocks Void Creation Furnace & World Gene Bank",
            "Apex UEG chassis for matter genesis and planetary restoration.",
        ),
        "furnace_generator": (
            "[E1 发电] 燃烧煤炭/木炭等固体燃料发电，为初代重工产线供能",
            "朴实可靠的热电转换炉，点亮工业基地的第一盏灯。",
            "[E1 Power] Burns solid fuels to power early Mk.1 machinery",
            "Reliable thermoelectric unit for starting bases.",
        ),
        "fission_reactor_controller": (
            "[E3 核电多方块] 裂变发电主力；通入【液态以太】实现 2× 超级冷却(64/t)与 2× 超频发电！",
            "配合 PUREX 湿法酸解与 P507 萃取可实现乏燃料闭环再生。",
            "[E3 Nuclear] Multiblock fission core; Liquid Aether enables 2x supercooling & 2x power",
            "Pairs with PUREX reprocessing for closed-loop uranium recycling.",
        ),
        "tokamak_fusion_reactor": (
            "[E3/E4 聚变发电] 燃烧氘气瓶+氚气瓶发电 500k E/t；注入液态以太超频至 1,000,000 E/t！",
            "环向磁约束人工太阳，输出巨额电力并自动向六面电网推送能量。",
            "[E3/E4 Fusion Power] Burns Deuterium+Tritium for 500k E/t (1M E/t with Liquid Aether)",
            "Magnetic-confinement artificial sun auto-pushing energy to neighbors.",
        ),
        "annihilation_power_core": (
            "[E5/E6 终局发电] 质量+反物质(10M E/t) / 湮灭+以太锭(50M E/t) / 湮灭奇点(250M E/t)！",
            "专为满载驱动 100M E/t【空元造物炉】而生的质能全转换核心。",
            "[E5/E6 Endgame Power] Mass+Antimatter (10M/t), Annih+Aether Ingots (50M/t), Singularity (250M/t)",
            "Total mass-energy converter built to feed the 100M E/t Void Creation Furnace.",
        ),
        "industrial_electrolyzer": (
            "[E2 化工 · 400 E/t] 氯碱电解(制盐酸/烧碱)、纯水电解(制氢/氧)、霍尔法熔盐炼铝",
            "一切无机化工酸碱与高纯轻金属的源头设备。",
            "[E2 Chem · 400 E/t] Chlor-alkali, water electrolysis, and Hall-Heroult aluminium smelting",
            "Foundation of inorganic acids, bases, and industrial light metals.",
        ),
        "chemical_leaching_reactor": (
            "[E2/E3 化工 · 800 E/t] 制浓硫酸/AHF/UF6/P507/沸石筛、火雷地酸浸，以及 PUREX 溶解乏燃料棒",
            "衬铅高压釜，打通传统核电与元素湿法冶金的化学桥梁。",
            "[E2/E3 Chem · 800 E/t] Synthesizes H2SO4/AHF/UF6/P507/Zeolite, acid leaching & PUREX spent fuel dissolution",
            "Lead-lined autoclave bridging nuclear fuel cycles and elemental hydrometallurgy.",
        ),
        "element_purifier": (
            "[E3 元素捕集 · 1.6k E/t] 消耗沸石筛+溶剂(水E3/冷却液E4/液态以太全11相)按群系丰度谱捕集元素",
            "内置 11 柱实时光谱仪；插槽放入统御芯片可在丰度≥1.5% 处定向锁相抽取。",
            "[E3 Capture · 1.6k E/t] Captures crude elements by biome spectrum (Water E3 / Coolant E4 / Aether E5)",
            "Built-in 11-bar live spectrometer; insert a Mastery Chip for targeted lock-on.",
        ),
        "mixer_settler_bank": (
            "[E3 萃取 · 2.4k E/t] 使用 P507 萃取火/雷/地相(95% 闭路循环)；亦将 2 贫铀再生为浓缩铀+凋相粉！",
            "工业级逆流澄清槽，让乏燃料棒中的衰变产物焕发新生。",
            "[E3 SX · 2.4k E/t] Refines Pyro/Electro/Geo with P507, and recycles Depleted Uranium into Enriched U + Deatho",
            "Counter-current solvent extractor closing both chemical and nuclear loops.",
        ),
        "cryogenic_distillation_column": (
            "[E3 深冷 · 2.8k E/t] 消耗冷却液深冷精馏冰/水/风相；精馏『水』相配空瓶可副产聚变氘气瓶！",
            "-180°C 林德双塔空分，核聚变氘燃料的关键来源。",
            "[E3 Cryo · 2.8k E/t] Refines Cryo/Hydro/Anemo with Coolant; Hydro + Empty Cell yields Fusion Deuterium",
            "Linde dual-column ASU supplying fusion-grade deuterium.",
        ),
        "czochralski_puller": (
            "[E4 半导体 · 4k E/t] 拉制多晶硅晶锭、提纯 9N『光』相、蚀刻高维相位光刻晶圆",
            "柴氏悬浮区熔工艺，赋予芯片与光相晶粒完美无瑕的晶格。",
            "[E4 Fab · 4k E/t] Pulls silicon boules, refines 9N Optico, etches Phase Wafers",
            "Czochralski crystal puller for defect-free phase lattices.",
        ),
        "supercritical_lyophilizer": (
            "[E4 生命冻干 · 4.2k E/t] -80°C 低温安全提纯热敏『木/生/凋』相（切勿丢进高温电炉！）",
            "热敏相误入电炉会 100% 碳化为废灰，唯有真空冻干保留其活性。",
            "[E4 Bio-SFE · 4.2k E/t] Safely refines thermally-labile Dendro/Birtho/Deatho (never smelt in furnaces!)",
            "Vacuum lyophilizer preserving volatile bio-entropic phases.",
        ),
        "hip_element_compressor": (
            "[E4 烧结 · 6k E/t] 4 精炼粉+包壳板+统御芯片(不消耗)+冷却液 -> 压制 11 本征元素稳态块",
            "热等静压烧结机，铸造 33 把元素神兵与双元素工业合晶的必备中枢。",
            "[E4 HIP · 6k E/t] 4x Refined Dust + Cladding + Mastery Chip (kept) + Coolant -> Eigen Compact",
            "Hot isostatic press forging stable elemental compacts for weapons and catalysts.",
        ),
        "aether_phase_reactor": (
            "[E4 以太塔 · 12k E/t] 虹吸液态以太、潘宁阱捕『空』相、锂增殖制氚气瓶、合成 6 大双元素合晶",
            "警告：虹吸以太时若未接冷却液，将触发失超并召来噬元生物围攻！",
            "[E4 Aether · 12k E/t] Siphons Liquid Aether, traps Voido, breeds Tritium, crafts 6 dual-element catalysts",
            "Warning: siphoning without Coolant triggers subspace Voidspawn incursions!",
        ),
        "matter_compressor": (
            "[E3 压实 · 2k E/t] 将任意 64 个冗余方块/物品压实为 1 份重子【质量团】",
            "消化产线尾渣与挖矿副产物的终极压缩站。",
            "[E3 Mass · 2k E/t] Compresses any 64 items into 1 baryonic Mass Clump",
            "Turns quarry bulk into collider-grade baryonic mass.",
        ),
        "antimatter_collector": (
            "[E4 高空捕集 · 4k E/t] 须放置于 Y≥128 且露天；消耗氢气瓶+重子衬套(不消耗)捕集【反物质团】",
            "平流层宇宙射线磁捕阱，正反物质能源与奇点路线的核心上游。",
            "[E4 High-Alt · 4k E/t] Must be at Y>=128 with sky view; traps Antimatter Clumps from cosmic rays",
            "Stratospheric Penning trap harvesting cosmic antimatter.",
        ),
        "annihilation_chamber": (
            "[E5 对撞 · 8k E/t] 质量团+反物质团+冷却液 -> 湮灭粒；周围放满 4 座磁约束环达 0% 爆炸率！",
            "每座邻近【奇点稳定器】额外 +2 湮灭粒产出（最高 12 粒）。",
            "[E5 Collider · 8k E/t] Collides Mass + Antimatter into Annihilation Nuggets; 4 Magnetic Rings = 0% blast risk",
            "Nearby Singularity Stabilizers boost yield up to 12 nuggets per cycle.",
        ),
        "singularity_press": (
            "[E5 奇点 · 20k E/t] 8 湮灭锭 + 生灭催化剂/末影水晶 -> 压制【湮灭奇点】",
            "邻近奇点稳定器可显著缩短视界坍缩耗时。",
            "[E5 Singularity · 20k E/t] Compresses 8 Annihilation Ingots + Catalyst into an Annihilation Singularity",
            "Nearby Singularity Stabilizers accelerate event-horizon collapse.",
        ),
        "void_creation_furnace": (
            "[E6 毕业造物 · 100M E/t] 零损复制任意非容器物品（可堆叠 1->64，神兵保留原件并克隆新件）！",
            "须由【正反物质湮灭发电核】供能，黄金纪元物质自由的终极象征。",
            "[E6 Genesis · 100M E/t] Duplicates any non-container item (1->64 stackables, lossless clone for gear)",
            "Powered by the Annihilation Power Core — apex of UEG matter sovereignty.",
        ),
        "world_gene_bank": (
            "[E6 毕业生态 · 50k E/t] 半径 96m 生态穹顶：持续净化中毒/凋零、赐予再生并复苏荒芜地表",
            "火种协议终章：让伤痕累累的大地重现生机。",
            "[E6 Ark · 50k E/t] 96m ecological dome cleansing poison/wither, granting regeneration & regrowing grass",
            "Final chapter of the Seed Protocol: restoring a living planet.",
        ),
        "infinite_aether": (
            "[E4/E5 流体源] 无限液态以太发生器：右键直接装桶，并自动向六面相邻裂变堆与化工机泵送液态以太！",
            "稳定锁定的微型以太裂隙泉眼。",
            "[E4/E5 Infinite Fluid] Right-click to fill buckets; auto-pumps Liquid Aether to adjacent reactors & machines",
            "Stabilized micro-fissure of endless Liquid Aether.",
        ),
        "aether_altar_core": (
            "[E6 终局祭坛] 周围摆放 4 座磁约束环，手持【湮灭奇点】右键召唤终局 Boss《以太吞噬者》！",
            "激活失控相位主机残频的危险共鸣石碑。",
            "[E6 Boss Altar] Place 4 Magnetic Rings around and right-click with an Annihilation Singularity to summon Aether Devourer",
            "Resonant monolith that beckons the rogue phase engine.",
        ),
    }

    el_zh_map = {e[0]: e[1] for e in ELEMENTS}
    el_en_map = {e[0]: e[2] for e in ELEMENTS}
    el_era_map = {e[0]: e[3] for e in ELEMENTS}
    el_route_zh = {
        "pyro": "湿法酸浸 + P507 萃取", "electro": "湿法酸浸 + P507 萃取", "geo": "湿法酸浸 + P507 萃取",
        "cryo": "林德深冷精馏", "hydro": "林德深冷精馏（副产氘气瓶）", "anemo": "林德深冷精馏",
        "optico": "柴氏单晶炉 9N 提拉",
        "dendro": "超临界冻干（严禁电炉！）", "birtho": "超临界冻干（严禁电炉！）", "deatho": "超临界冻干（严禁电炉！）",
        "voido": "以太塔潘宁超导磁阱",
    }

    all_items, all_blocks = collect_all_mod_ids()
    all_ids = sorted(all_items | all_blocks)

    for pid in all_ids:
        tkey = f"tooltip.annihilation.{pid}"
        lkey = f"{tkey}.lore"

        if pid in curated_tips:
            zt, zl, et, el = curated_tips[pid]
            zh[tkey], zh[lkey], en[tkey], en[lkey] = zt, zl, et, el
            continue

        # 按结构化规则为其余 270+ 物品/方块生成精准不敷衍的工艺说明书！
        zt, zl, et, el = None, None, None, None

        # Mk.1~Mk.5 基础重工机器
        m_mk = re.match(r'^(crusher|alloy_smelter|plate_press|gear_cutter|coil_former|electric_furnace)_mk([1-5])$', pid)
        if m_mk:
            fam, tier = m_mk.group(1), int(m_mk.group(2))
            fam_desc = {
                "crusher": ("粉碎机：将矿石/金属锭高效粉碎为高产矿粉", "Crusher: pulverizes ores & ingots into dust"),
                "alloy_smelter": ("合金炉：熔合多元金属粉与元素合成高阶合金", "Alloy Smelter: fuses dusts into era alloys"),
                "plate_press": ("压板机：将金属锭高压轧制为工业金属板", "Plate Press: presses ingots into industrial plates"),
                "gear_cutter": ("切齿机：精密切削金属板/锭成型精密齿轮", "Gear Cutter: machines precision gears"),
                "coil_former": ("绕线机：拉丝绕制电磁传导线圈", "Coil Former: winds electromagnetic coils"),
                "electric_furnace": ("电炉：高速电力烧炼（警告：木/生/凋热敏相入炉会碳化！）", "Electric Furnace: high-speed smelting (Warning: carbonizes bio elements!)"),
            }[fam]
            lanes = {1: "1 路并行", 2: "2 路并行", 3: "3 路并行", 4: "5 路并行", 5: "7 路超高速并行"}[tier]
            keys = {1: "钢外壳", 2: "雷纹外壳", 3: "暮影外壳", 4: "星心外壳", 5: "虚界外壳"}[tier]
            zt = f"[E{tier} · {lanes}] {fam_desc[0]}"
            zl = f"核心钥匙：{keys} · 时代阶梯越级提速与并行通道扩展。"
            et = f"[E{tier} · Mk.{tier}] {fam_desc[1]}"
            el = f"Tier Mk.{tier} industrial processing unit."
        elif pid.startswith("sanctum_core_"):
            el_id = pid[len("sanctum_core_"):]
            zt = f"[E{el_era_map[el_id]} 圣所锚点] 12m 内使 EP 捕集塔『{el_zh_map[el_id]}』相丰度飙升至 85%！"
            zl = f"手持对应精炼粉右键或击败圣所守卫即可获取《{el_zh_map[el_id]}相统御定标芯片》。"
            et = f"[E{el_era_map[el_id]} Sanctum Anchor] Boosts EP capture of {el_en_map[el_id]} to 85% within 12m"
            el = "Ancient UEG elemental resonance monolith."
        elif any(pid.startswith(e + "_") for e in el_zh_map):
            el_id, rest = pid.split("_", 1)
            ez, ee, era = el_zh_map[el_id], el_en_map[el_id], el_era_map[el_id]
            if rest == "crude_concentrate":
                zt = f"[E{era} 粗捕集相] EP 捕集塔产出；精炼路线：{el_route_zh[el_id]}"
                zl = f"未经脱杂的游离态『{ez}』相环境浓缩物。"
                et = f"[E{era} Crude Phase] Captured by EP; refine via dedicated {ee} route"
                el = f"Unrefined ambient {ee} concentrate."
            elif rest == "leach_liquor":
                zt = f"[E{era} 3N 酸浸母液] 送入【P507 逆流串级萃取箱】提纯为高纯『{ez}』相精炼粉"
                zl = "硫酸/氢氟酸高压浸出后的澄清相母液。"
                et = f"[E{era} 3N Leach Liquor] Process in Mixer-Settler Bank with P507"
                el = "Clarified pregnant leach solution."
            elif rest == "refined_dust":
                zt = f"[E{era} 6N~9N 精炼粉] 4 份+包壳板+统御芯片送入【EC 热等静压烧结机】压制稳态块"
                zl = f"高纯度『{ez}』本征晶粉，可直接参与高阶化工与神兵锻造。"
                et = f"[E{era} Refined Dust] Sinter 4x in HIP Compressor with Mastery Chip"
                el = f"High-purity {ee} crystalline powder."
            elif rest == "compact":
                zt = f"[E{era} 本征稳态块] 铸造『{ez}』系 3 把神兵及以太塔双元素工业合晶的核心材料"
                zl = "经受超高压等静压烧结后锁死相位衰变的本征能量块。"
                et = f"[E{era} Eigen Compact] Core material for {ee} weapons and dual-element catalysts"
                el = f"Isostatically locked {ee} eigen-matter block."
            elif rest == "mastery_chip":
                zt = f"[E{era} 统御模具 · 不消耗] 放入 EC 烧结机解锁『{ez}』压块，或放入 EP 塔定向锁相捕集！"
                zl = "上古联邦分研圣所遗留的量子晶格校准秘钥。"
                et = f"[E{era} Reusable Calibration Die] Unlocks {ee} HIP sintering & targeted EP capture"
                el = "Ancient UEG Sanctum lattice calibration key."
            elif rest == "blade":
                zt = f"[E{era} 元素战刃] 普攻挂『{ez}』印记触发 55 双元素反应；右键释放 6.5m 相位弧光斩"
                zl = "充能式近战魔导武装，永不磨损。"
                et = f"[E{era} Elemental Blade] Applies {ee} mark (55 reactions); right-click for 6.5m arc slash"
                el = "Powered melee armament; never breaks."
            elif rest == "railbow":
                zt = f"[E{era} 电磁相位弓] 无需箭矢，右键瞬发 44m 贯穿『{ez}』相光束，专破 Boss 高空护盾"
                zl = "潜行右键任意供电口即可快速补充电容。"
                et = f"[E{era} Phase Railbow] Fires 44m instant {ee} beam; sneak-right-click power ports to recharge"
                el = "High-velocity electromagnetic phase sniper."
            elif rest == "artifact":
                zt = f"[E{era} 元素法器] 右键展开『{ez}』相战术领域，高效大范围挂印记与团队增益"
                zl = "水/生系法器还可瞬间净化核裂变泄漏引发的辐射中毒！"
                et = f"[E{era} Elemental Artifact] Right-click to deploy tactical {ee} field"
                el = "Hydro/Birtho artifacts also cleanse nuclear radiation poisoning."
        elif pid.endswith("_ore") or pid.startswith("deepslate_"):
            zt = "[原生矿脉] 挖掘后送入粉碎机可获双倍矿粉，为重工冶金提供金属原料"
            zl = "分布于主世界不同深层的金属与核工业矿藏。"
            et = "[Raw Ore] Pulverize in a Crusher for doubled dust yield"
            el = "Industrial mineral vein found underground."
        elif pid.endswith("_ingot") or pid == "annihilation_alloy_ingot":
            zt = "[工业金属锭] 可轧制金属板、切削齿轮、绕制线圈或熔合下一代时代合金"
            zl = "星辉重工标准冶金锭材。"
            et = "[Metal Ingot] Press into plates, cut gears, wind coils, or smelt era alloys"
            el = "Standard UEG metallurgical ingot."
        elif pid.endswith("_plate"):
            zt = "[结构金属板] 压板机轧制；用于升级时代外壳钥匙、组装机器与 EC 烧结包壳"
            zl = "高强耐压工业蒙皮板材。"
            et = "[Industrial Plate] Pressed for tier casings, machine frames & HIP cladding"
            el = "High-strength structural plating."
        elif pid.endswith("_gear"):
            zt = "[传动齿轮] 切齿机成型；用于各时代机器传动总成与外壳升级"
            zl = "精密咬合的高扭矩传动元件。"
            et = "[Precision Gear] Machined for casings and mechanical transmissions"
            el = "High-torque industrial drive component."
        elif pid.endswith("_coil"):
            zt = "[电磁线圈] 绕线机成型；用于升级时代外壳与强电磁核心装置"
            zl = "低阻高效绕组，承载兆瓦级感应电流。"
            et = "[Electromagnetic Coil] Wound for tier casings and high-energy cores"
            el = "Low-loss conductive winding."
        elif pid.endswith("_dust"):
            zt = "[精磨矿粉] 粉碎机或化工副产；用于合金熔炼、酸浸反应或电炉烧结"
            zl = "微米级高比表面积反应粉料。"
            et = "[Industrial Dust] Used in alloying, chemical leaching, or smelting"
            el = "Fine micron-grade metallurgical powder."
        elif pid.endswith("_nugget"):
            zt = "[金属粒] 9 粒可合成为对应金属锭，便于精密配料计量"
            zl = "标准化小计量冶金颗粒。"
            et = "[Metal Nugget] Craft 9 into 1 ingot"
            el = "Standardized metallurgical nugget."
        elif pid.endswith("_block"):
            zt = "[高密储能/储材方块] 9 锭压制而成，便于大规模仓储或建造高阶工业结构"
            zl = "致密压铸的工业金属存储块。"
            et = "[Storage Block] Compacted from 9 ingots for storage and heavy framing"
            el = "Dense cast industrial block."
        elif pid.startswith("reactor_"):
            zt = "[E3 裂变多方块构件] 搭建 3×3~9×9 核裂变反应堆壳体、燃料棒通道或能源/冷却液接口"
            zl = "重型防辐射多方块核电标准组件。"
            et = "[E3 Fission Part] Structural casing or I/O port for the Fission Reactor multiblock"
            el = "Radiation-hardened nuclear plant module."
        elif pid.startswith("ueg_lore_chip_"):
            zt = "[世界观黑匣子] 右键接入个人终端，解码上古联邦黄金纪元至火种重启机密档案"
            zl = "抗 EMP 密封存储芯片，记录着这个世界曾经的真相。"
            et = "[UEG Lore Blackbox] Right-click to decode classified Federation historical logs"
            el = "EMP-shielded archive from the Golden Era."
        elif pid.endswith("_spawn_egg"):
            zt = "[生态刷怪蛋] 创造模式测试或召唤对应独立建模生态生物"
            zl = "《以太纪元 × 湮灭物质》专属生态群落成员。"
            et = "[Spawn Egg] Spawns this bespoke ecosystem creature"
            el = "Unique creature of the Aether-Annihilation ecosystem."
        elif pid.endswith("_cell"):
            zt = "[耐压化工钢瓶] 盛装酸液、工业气体或氘氚聚变燃料，可直接投入化工塔与聚变堆"
            zl = "可循环回收的标准耐蚀高压气液钢瓶。"
            et = "[Pressurized Cell] Holds industrial acids, gases, or fusion fuel for machines"
            el = "Reusable corrosion-resistant industrial vessel."
        elif pid.endswith("_bucket"):
            zt = "[特种工业流体桶] 可倒出流体或直接投入机器左下角流体槽自动灌装 1000mB"
            zl = "耐强酸/超低温的工业特种盛液桶。"
            et = "[Industrial Fluid Bucket] Place in world or insert into machine fluid I/O slot (1000mB)"
            el = "Chemical- and cryo-resistant industrial bucket."
        else:
            # 其余工具/核燃料/终局组件兜底精准描述
            fallback_map = {
                "forging_hammer": ("锻造锤：早期手工打制金属板与基础零件的耐耗工具", "Forging Hammer: early manual plate crafting tool"),
                "file": ("锉刀：早期手工修锉齿轮与精密件的耐耗工具", "File: early manual gear filing tool"),
                "pliers": ("钳子：早期手工弯折绕制线圈的耐耗工具", "Pliers: early manual coil bending tool"),
                "fuel_rod": ("单芯核燃料棒：放入裂变堆燃烧发电，燃尽后产出【乏燃料棒】供 PUREX 回收", "Nuclear Fuel Rod: burns in Fission Reactor, producing Spent Fuel Rod for PUREX"),
                "six_fuel_rod": ("六联高密燃料棒：裂变堆高功率核心燃料，建议配合【液态以太】2× 超冷使用！", "Hex Fuel Rod: high-output fission fuel; pair with Liquid Aether supercooling"),
                "empty_fuel_rod": ("空燃料棒壳：在燃料组装机装填浓缩铀，亦可通过酸浸乏燃料棒循环回收", "Empty Fuel Rod: fill with Enriched Uranium or reclaim via PUREX"),
                "spent_fuel_rod": ("乏燃料棒：勿丢弃！送入【酸浸釜】得贫铀+空壳，再经【P507 萃取箱】再生浓缩铀+凋相粉！", "Spent Fuel Rod: dissolve in Leaching Reactor & P507 Extractor to recycle uranium + Deatho!"),
                "enriched_uranium": ("浓缩铀：离心机提纯或 PUREX 再生获取，组装裂变核燃料棒的关键核素", "Enriched Uranium: core fissile fuel from Centrifuge or PUREX loop"),
                "depleted_uranium": ("贫铀：离心机副产或乏燃料酸解产物，2 份入【P507 萃取箱】可再生浓缩铀+凋相粉", "Depleted Uranium: feed 2x into P507 Mixer-Settler to reclaim Enriched U + Deatho"),
                "mass_clump": ("重子质量团：由 64 物品压实，与反物质团对撞制湮灭粒或送入发电核产出 10M E/t", "Mass Clump: collides with Antimatter for Annihilation Nuggets or 10M E/t power"),
                "antimatter_clump": ("反物质团：高空 Y≥128 捕集，与质量团对撞制湮灭粒或送入发电核产出 10M E/t", "Antimatter Clump: harvested at Y>=128 for collider or 10M E/t power"),
                "annihilation_singularity": ("湮灭奇点：铸造湮灭神兵/四件套、激活祭坛召唤 Boss，或在发电核燃烧输出 250M E/t！", "Annihilation Singularity: forges god gear, summons Boss, or fuels 250M E/t power!"),
                "infinite_energy": ("无限能源块（创造/测试）：向六面提供无上限 E 电力", "Infinite Energy (Creative): supplies unlimited E power"),
                "infinite_water": ("无限水源块：向周围裂变堆与化工设备自动供应纯水", "Infinite Water: supplies endless water to adjacent machines"),
                "infinite_coolant": ("无限冷却液块：向周围裂变堆与精馏塔自动供应氟化冷却液", "Infinite Coolant: supplies endless coolant to adjacent machines"),
                "aether_crystal_block": ("以太晶块：高密以太储能结构块，合成空元造物炉与高阶祭坛的珍稀材料", "Aether Crystal Block: dense luminous crystal for endgame megastructures"),
                "magnetic_confinement_ring": ("磁约束环：围绕湮灭反应腔放满 4 座实现 0% 爆炸率，亦用于搭建 Boss 祭坛", "Magnetic Ring: 4 around Annihilation Chamber = 0% blast risk; also builds Boss Altar"),
                "singularity_stabilizer": ("奇点稳定器：围绕湮灭反应腔增产至 12 粒，围绕奇点压制机大幅加速坍缩", "Singularity Stabilizer: boosts collider yield to 12 nuggets & speeds singularity press"),
            }
            if pid in fallback_map:
                zt, et = fallback_map[pid]
                zl = "《湮灭物质 × 以太纪元》核心工业链标准件。"
                el = "Core industrial component of Annihilation x Aether Era."
            else:
                name_z = zh.get(f"item.annihilation.{pid}", zh.get(f"block.annihilation.{pid}", pid))
                name_e = en.get(f"item.annihilation.{pid}", en.get(f"block.annihilation.{pid}", pid))
                zt = f"[工业/元素组件] {name_z} — 参与现代化工、元素提纯或神兵奇点产线"
                zl = "UEG 联邦重工技术标准制品。"
                et = f"[Industrial / Elemental] {name_e} — used in chemical, elemental, or singularity chains"
                el = "Standardized UEG industrial craft."

        if zt:
            zh[tkey] = zt
            zh[lkey] = zl
            en[tkey] = et
            en[lkey] = el

    write_json(zh_path, zh)
    write_json(en_path, en)
    print(f"[OK] Populated full names + tooltips + lore for ALL {len(all_ids)} items & blocks in zh_cn.json / en_us.json.")


def main():
    generate_sounds()
    generate_new_items_and_machines()
    generate_creature_textures()
    generate_casing_ladder_and_all_machine_recipes()
    generate_44_advancements()
    generate_full_lang_and_tooltips()
    print("=== v5.3 Overhaul Asset/Audio/Recipe/Advancement/Tooltip Generation Complete ===")


if __name__ == "__main__":
    main()
