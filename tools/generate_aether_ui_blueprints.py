#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
通过官方 tools/ui-workbench 管线为 15 台《以太纪元 × 现代重工业》机器生成 100% 风格统一的 UEG 210×184 蓝图、
256×256 游戏底图 PNG、运行时 ui/*.json 与高清动态预览图，彻底消除与 Mk.1~Mk.5 UI 的视觉割裂。
"""

from __future__ import annotations
import json
import sys
from pathlib import Path
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
WB_ROOT = ROOT / "tools" / "ui-workbench"
if str(WB_ROOT) not in sys.path:
    sys.path.insert(0, str(WB_ROOT))

from generator.linter import lint_blueprint
from generator.texture_gen import save_machine_assets, render_live_preview, draw_pixel_text

RES_GUI_TEX = ROOT / "src" / "main" / "resources" / "assets" / "annihilation" / "textures" / "gui" / "machines"
RES_UI_JSON = ROOT / "src" / "main" / "resources" / "assets" / "annihilation" / "ui"
BP_DIR = WB_ROOT / "blueprints"
PREV_DIR = WB_ROOT / "output" / "previews"

# (id, name_zh, code, theme, era_badge, serial, panel_label, progress_style, power_rate, energy_max, boot_mode)
AETHER_BLUEPRINTS = [
    ("industrial_electrolyzer", "工业电解槽", "ELECTRO-01", "e2_electric", "E2 // CHEM", "UEG-CH2-01", "ELECTROLYZER", "electric_arc", 400, 200000, "scan_reveal"),
    ("wet_acid_synthesizer", "湿法制酸釜", "ACID-02A", "e2_electric", "E2 // ACID", "UEG-CH2-02A", "WET ACID", "furnace_heat", 600, 300000, "scan_reveal"),
    ("chemical_leaching_reactor", "酸浸反应釜", "LEACH-02B", "e2_electric", "E2 // LEACH", "UEG-CH2-02B", "ACID LEACH", "furnace_heat", 800, 400000, "scan_reveal"),
    ("data_research_terminal", "UEG 数据衍化算力终端", "COMPUTE-00", "e2_electric", "UEG // DATA", "UEG-DR0-00", "DATA COMPUTE", "electric_arc", 200, 1000000, "telemetry_lock"),
    ("element_purifier", "EP 环境多相捕集塔", "EP-SPEC-11", "e3_nuclear", "E3 // EP-11", "UEG-EP3-03", "11-EL SPECTRUM", "alloy_merge", 1600, 800000, "telemetry_lock"),
    ("mixer_settler_bank", "逆流萃取箱", "P507-SX04", "e3_nuclear", "E3 // SX", "UEG-SX3-04", "COUNTER SX", "alloy_merge", 2400, 1200000, "scan_reveal"),
    ("cryogenic_distillation_column", "深冷精馏塔", "CRYO-ASU", "e3_nuclear", "E3 // CRYO", "UEG-AS3-05", "CRYO -180C", "coil_wind", 2800, 1500000, "scan_reveal"),
    ("czochralski_puller", "单晶拉制炉", "CZ-9N-06", "e4_fusion", "E4 // CZ-9N", "UEG-CZ4-06", "SINGLE CRYS", "furnace_heat", 4000, 2500000, "telemetry_lock"),
    ("supercritical_lyophilizer", "超临界真空冻干机", "SFE-LYO07", "e4_fusion", "E4 // SFE", "UEG-SF4-07", "SFE -80C BIO", "coil_wind", 4200, 2500000, "telemetry_lock"),
    ("hip_element_compressor", "EC 热等静压烧结机", "EC-HIP-08", "e4_fusion", "E4 // HIP", "UEG-EC4-08", "HIP SINTER", "press_piston", 6000, 5000000, "center_expand"),
    ("aether_phase_reactor", "以太相位反应塔", "AETHER-09", "e4_fusion", "E4 // AETH", "UEG-AE4-09", "PENNING TRAP", "electric_arc", 12000, 12000000, "center_expand"),
    ("matter_compressor", "重子物质压缩机", "BARYON-10", "e3_nuclear", "E3 // MASS", "UEG-MC3-10", "MASS COMP", "press_piston", 2000, 2000000, "scan_reveal"),
    ("antimatter_collector", "高空反物质捕集器", "ANTIMAT-11", "e4_fusion", "E4 // ANTI", "UEG-AM4-11", "SKY Y>=128", "electric_arc", 4000, 5000000, "telemetry_lock"),
    ("annihilation_chamber", "正反物质湮灭反应腔", "ANNIH-12", "e6_annihilation", "E5 // ANH", "UEG-AN5-12", "COLLIDER", "alloy_merge", 8000, 16000000, "center_expand"),
    ("singularity_press", "视界奇点压制机", "SINGUL-13", "e6_annihilation", "E5 // SING", "UEG-SG5-13", "HORIZON", "press_piston", 20000, 40000000, "center_expand"),
    ("void_creation_furnace", "空元造物炉", "VOID-E6", "e6_genesis", "E6 // VOID", "UEG-VC6-14", "VOID CREATE", "alloy_merge", 100000000, 10000000000, "center_expand"),
    ("world_gene_bank", "世界基因库复苏终端", "GENE-ARK", "e6_genesis", "E6 // ARK", "UEG-WG6-15", "GENE DOME", "electric_arc", 50000, 50000000, "telemetry_lock"),
    ("world_environment_bank", "世界环境库还原终端", "ENV-ARK", "e6_genesis", "E6 // ENV", "UEG-WE6-18", "ENV REBOOT", "vertical_flow", 60000, 60000000, "telemetry_lock"),
    ("tokamak_fusion_reactor", "托卡马克氘氚聚变产能堆", "TOKA-DT16", "e3_nuclear", "E3 // FUS", "UEG-TK3-16", "D-T FUSION", "furnace_heat", 500000, 250000000, "center_expand"),
    ("annihilation_power_core", "正反物质湮灭产能核", "ANHPWR-17", "e6_annihilation", "E5 // PWR", "UEG-AP5-17", "ANNIH PWR", "electric_arc", 10000000, 20000000000, "center_expand"),
]


def build_blueprint(spec) -> dict:
    mid, name_zh, code, theme, era_badge, serial, panel_label, prog_style, power_rate, energy_max, boot_mode = spec
    is_ep = (mid == "element_purifier")

    widgets = [
        # 左舱：进料流体储罐 + 流体容器充排槽
        {"id": "in_fluid_panel", "type": "panel", "x": 10, "y": 27, "w": 28, "h": 62, "chamfer": 3, "brackets": True, "label": "IN-L"},
        {"id": "fluid_in", "type": "fluid_tank", "x": 15, "y": 38, "w": 18, "h": 30, "bind": "fluid"},
        {"id": "slot_fluid", "type": "slot", "x": 15, "y": 70, "w": 18, "h": 18, "slot_index": 5, "role": "fluid", "label": "F"},

        # 中央工艺主舱（3 输入 + 工艺遥测/光谱 + 2 输出）
        {"id": "proc_panel", "type": "panel", "x": 41, "y": 27, "w": 100, "h": 62, "chamfer": 3, "brackets": True, "label": panel_label},
        {"id": "conduit_in", "type": "conduit", "x": 38, "y": 47, "w": 7, "h": 2, "points": [[38, 47], [45, 47]]},
        {"id": "conduit_out", "type": "conduit", "x": 136, "y": 47, "w": 8, "h": 2, "points": [[136, 47], [144, 47]]},
        {"id": "slot_in_0", "type": "slot", "x": 45, "y": 38, "w": 18, "h": 18, "slot_index": 0, "role": "input", "label": "I1"},
        {"id": "slot_in_1", "type": "slot", "x": 45, "y": 58, "w": 18, "h": 18, "slot_index": 1, "role": "input", "label": "I2"},
        {"id": "slot_in_2", "type": "slot", "x": 65, "y": 68, "w": 18, "h": 18, "slot_index": 2, "role": "catalyst", "label": "CAT"},
        {"id": "slot_out_0", "type": "slot", "x": 118, "y": 38, "w": 18, "h": 18, "slot_index": 3, "role": "output", "label": "O1"},
        {"id": "slot_out_1", "type": "slot", "x": 118, "y": 58, "w": 18, "h": 18, "slot_index": 4, "role": "output", "label": "O2"},
    ]

    if is_ep:
        # EP 专属：上方留给实时 11 柱全彩光谱仪，下方紧凑进度条
        widgets.extend([
            {"id": "spectrum_frame", "type": "waveform", "x": 66, "y": 38, "w": 49, "h": 26, "mode": "electric", "bind": "progress"},
            {"id": "progress_main", "type": "progress", "x": 85, "y": 69, "w": 30, "h": 15, "style": prog_style, "bind": "progress"},
        ])
    else:
        widgets.extend([
            {"id": "progress_main", "type": "progress", "x": 67, "y": 40, "w": 47, "h": 15, "style": prog_style, "bind": "progress"},
            {"id": "telemetry_proc", "type": "telemetry_text", "x": 66, "y": 58, "w": 49, "h": 7, "align": "center", "format": "PROC {progress_pct}%", "tone": "accent", "bind": "progress"},
            {"id": "telemetry_pwr", "type": "telemetry_text", "x": 85, "y": 73, "w": 31, "h": 7, "align": "center", "format": "{energy_pct}%", "tone": "secondary", "bind": "energy"},
        ])

    widgets.extend([
        # 右中舱：产出流体储罐
        {"id": "out_fluid_panel", "type": "panel", "x": 144, "y": 27, "w": 28, "h": 62, "chamfer": 3, "brackets": True, "label": "OUT"},
        {"id": "fluid_out", "type": "fluid_tank", "x": 149, "y": 38, "w": 18, "h": 38, "bind": "fluid"},
        {"id": "out_pct", "type": "telemetry_text", "x": 145, "y": 79, "w": 26, "h": 7, "align": "center", "format": "68%", "tone": "accent", "bind": "fluid"},

        # 最右舱：64-bit 分段式储能柱
        {"id": "power_panel", "type": "panel", "x": 174, "y": 27, "w": 26, "h": 62, "chamfer": 3, "brackets": True, "label": "PWR"},
        {"id": "energy_main", "type": "energy_bar", "x": 180, "y": 38, "w": 14, "h": 38, "bind": "energy"},
        {"id": "energy_pct", "type": "telemetry_text", "x": 175, "y": 79, "w": 24, "h": 7, "align": "center", "format": "{energy_pct}%", "tone": "accent", "bind": "energy"},

        # 顶栏状态灯 + 官方标准斜纹警示分割带 + 36 格标准背包
        {"id": "status_beacon", "type": "status_beacon", "x": 176, "y": 7, "w": 22, "h": 9, "bind": "status"},
        {"id": "logistics_divider", "type": "divider_band", "x": 12, "y": 93, "w": 186, "h": 9, "label": "LOGISTICS BAY // 36-SLOT"},
        {"id": "player_inv", "type": "player_inventory", "x": 24, "y": 104, "w": 162, "h": 76},
    ])

    return {
        "schema_version": "1.0",
        "meta": {
            "id": mid,
            "name_zh": name_zh,
            "code": code,
            "theme": theme,
            "era_badge": era_badge,
            "serial": serial,
            "description": f"{name_zh}（UEG 210×184 统一终端）",
            "width": 210,
            "height": 184,
        },
        "motion": {
            "boot": {"mode": boot_mode, "duration_ms": 280, "easing": "ease_out_expo", "bracket_lock_flash": True},
            "ambient": {"scanline_enabled": True, "scanline_speed_px_s": 22.0, "scanline_alpha": 0.13, "grid_breathe_alpha": 0.05},
            "flow": {"pulse_period_ms": 1050, "chevron_step_ms": 150, "energy_wave_speed": 1.8, "fluid_wave_speed": 2.2},
            "beacon": {"idle_period_ms": 2300, "active_period_ms": 1050, "alert_period_ms": 480},
            "hover": {"reticle_enabled": True, "reticle_expand_px": 2, "tooltip_accent_bar": True},
        },
        "simulation": {
            "status": "active",
            "progress": 0.64,
            "progress_2": 0.0,
            "energy": 0.78,
            "energy_max": energy_max,
            "fluid": 0.65,
            "fluid_max": 16000,
            "burn": 0.0,
            "power_rate": power_rate,
            "altitude_y": 128,
        },
        "widgets": widgets,
    }


def main():
    BP_DIR.mkdir(parents=True, exist_ok=True)
    RES_GUI_TEX.mkdir(parents=True, exist_ok=True)
    RES_UI_JSON.mkdir(parents=True, exist_ok=True)
    PREV_DIR.mkdir(parents=True, exist_ok=True)

    # 删除此前旧版脱节底图
    old_tex = RES_GUI_TEX / "aether_chemical_unit.png"
    if old_tex.exists():
        old_tex.unlink()

    built_bps = []
    for spec in AETHER_BLUEPRINTS:
        bp = build_blueprint(spec)
        issues = lint_blueprint(bp)
        errors = [i for i in issues if i["level"] == "error"]
        if errors:
            raise RuntimeError(f"Blueprint {spec[0]} lint errors: {errors}")

        bp_path = BP_DIR / f"{spec[0]}.json"
        bp_path.write_text(json.dumps(bp, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

        ui_json = RES_UI_JSON / f"{spec[0]}.json"
        ui_json.write_text(json.dumps(bp, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

        save_machine_assets(bp, RES_GUI_TEX, PREV_DIR)
        built_bps.append(bp)

    # 生成 3×2 对比图（包含 E2/E3/E4/E5 与全新独立白金星耀 E6 主题同屏对比！）
    compare_ids = [
        "coolant_processor", "industrial_electrolyzer", "element_purifier",
        "alloy_smelter_mk5", "annihilation_chamber", "void_creation_furnace",
    ]
    scale = 2
    cw, ch = 210 * scale + 20, 184 * scale + 32
    sheet = Image.new("RGBA", (3 * cw + 20, 2 * ch + 52), (7, 10, 15, 255))
    draw = ImageDraw.Draw(sheet)
    draw.rectangle([0, 0, sheet.width, 38], fill=(14, 20, 29, 255))
    draw.line([(0, 38), (sheet.width, 38)], fill=(41, 211, 255, 255))
    draw_pixel_text(sheet, 18, 15, "UEG UNIFIED UI COMPARISON // EXISTING MK1-MK5 VS NEW AETHER CHEMICAL & SINGULARITY UNITS", (230, 244, 255, 255))

    for idx, cid in enumerate(compare_ids):
        bp = json.loads((BP_DIR / f"{cid}.json").read_text(encoding="utf-8"))
        live = render_live_preview(bp)
        scaled = live.resize((210 * scale, 184 * scale), Image.Resampling.NEAREST)
        r, c = divmod(idx, 3)
        ox = 16 + c * cw
        oy = 48 + r * ch + 14
        sheet.paste(scaled, (ox, oy), scaled)
        tag = ("EXISTING: " if cid in ("coolant_processor", "alloy_smelter_mk5") else "NEW UEG:  ") + cid.upper()
        draw_pixel_text(sheet, ox, oy - 9, tag, (110, 225, 255, 255) if "NEW" in tag else (255, 195, 90, 255))

    out_cmp = Path(r"C:\Users\29563\.gemini\antigravity-cli\brain\461b8c0c-0aab-4bb1-8aea-c3b36b831f2d\aether_ui_unified_gallery.png")
    sheet.save(out_cmp)
    print(f"Built {len(built_bps)} official UEG 210x184 blueprints, textures & comparison sheet: {out_cmp}")


if __name__ == "__main__":
    main()
