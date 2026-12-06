"""
Annihilation Mod E1~E5 全量 33 台机器蓝图模板库（基于 MachineKind.java 与 docs/annihilation-progression.md）：
- 6 大加工机械族 × Mk.1~Mk.5 = 30 台（严格按 Mk.1~Mk.5 映射 E1~E5 时代色票）
  - 4 类多通道并行机（粉碎机 / 板材压制机 / 齿轮加工机 / 线圈成型器）：1 / 2 / 3 / 5 / 7 并行
  - 电炉族（electric_furnace_mk1~mk5）：单进单出高速迭代（1.5x ~ INSTANT）
  - 合金冶炼炉族（alloy_smelter_mk1~mk5）：3 / 4 / 5 / 6 / 7 原料汇流 → 1 产出
- 3 台发电设备（火力发电机 / 蒸汽发电机 / 风力发电机）

所有 33 台机器均严丝合缝落在 210×184 标准 UEG 扩展终端画布内，玩家背包固定 (25, 105) / 快捷栏 163，零重叠、零越界。
"""

from __future__ import annotations
import json
from pathlib import Path
from typing import Dict, Any, List, Tuple


TIER_STYLES: Dict[int, Dict[str, Any]] = {
    1: {
        "theme": "e1_industrial",
        "era_badge": "E1 // MK.I",
        "roman": "Mk.I",
        "boot_mode": "scan_reveal",
        "energy_max": 10_000,
    },
    2: {
        "theme": "e2_electric",
        "era_badge": "E2 // MK.II",
        "roman": "Mk.II",
        "boot_mode": "telemetry_lock",
        "energy_max": 100_000,
    },
    3: {
        "theme": "e3_nuclear",
        "era_badge": "E3 // MK.III",
        "roman": "Mk.III",
        "boot_mode": "center_expand",
        "energy_max": 1_000_000,
    },
    4: {
        "theme": "e4_fusion",
        "era_badge": "E4 // MK.IV",
        "roman": "Mk.IV",
        "boot_mode": "telemetry_lock",
        "energy_max": 10_000_000,
    },
    5: {
        "theme": "e6_annihilation",
        "era_badge": "E5 // MK.V",
        "roman": "Mk.V",
        "boot_mode": "center_expand",
        "energy_max": 100_000_000,
    },
}


def _base_blueprint(
    machine_id: str,
    name_zh: str,
    code: str,
    theme: str,
    era_badge: str,
    serial: str,
    description: str,
    widgets: List[Dict[str, Any]],
    boot_mode: str = "scan_reveal",
    legacy_id: str | None = None,
    sim_defaults: Dict[str, Any] | None = None,
) -> Dict[str, Any]:
    meta: Dict[str, Any] = {
        "id": machine_id,
        "name_zh": name_zh,
        "code": code,
        "theme": theme,
        "era_badge": era_badge,
        "serial": serial,
        "description": description,
        "width": 210,
        "height": 184,
    }
    if legacy_id:
        meta["legacy_id"] = legacy_id

    common_widgets: List[Dict[str, Any]] = [
        {
            "id": "status_beacon",
            "type": "status_beacon",
            "x": 176,
            "y": 7,
            "w": 22,
            "h": 9,
            "bind": "status",
        },
        {
            "id": "logistics_divider",
            "type": "divider_band",
            "x": 12,
            "y": 93,
            "w": 186,
            "h": 9,
            "label": "LOGISTICS BAY // 36-SLOT",
        },
        {
            "id": "player_inv",
            "type": "player_inventory",
            "x": 24,
            "y": 104,
            "w": 162,
            "h": 76,
        },
    ]

    return {
        "schema_version": "1.0",
        "meta": meta,
        "motion": {
            "boot": {
                "mode": boot_mode,
                "duration_ms": 280,
                "easing": "ease_out_expo",
                "bracket_lock_flash": True,
            },
            "ambient": {
                "scanline_enabled": True,
                "scanline_speed_px_s": 22.0,
                "scanline_alpha": 0.13,
                "grid_breathe_alpha": 0.05,
            },
            "flow": {
                "pulse_period_ms": 1050,
                "chevron_step_ms": 150,
                "energy_wave_speed": 1.8,
                "fluid_wave_speed": 2.2,
            },
            "beacon": {
                "idle_period_ms": 2300,
                "active_period_ms": 1050,
                "alert_period_ms": 480,
            },
            "hover": {
                "reticle_enabled": True,
                "reticle_expand_px": 2,
                "tooltip_accent_bar": True,
            },
        },
        "simulation": sim_defaults or {
            "status": "active",
            "progress": 0.68,
            "progress_2": 0.42,
            "energy": 0.76,
            "energy_max": 10_000,
            "fluid": 0.68,
            "fluid_max": 8000,
            "burn": 0.55,
            "power_rate": 80,
            "altitude_y": 144,
        },
        "widgets": widgets + common_widgets,
    }


def _energy_bay_widgets() -> List[Dict[str, Any]]:
    return [
        {
            "id": "power_panel",
            "type": "panel",
            "x": 164,
            "y": 27,
            "w": 32,
            "h": 62,
            "chamfer": 3,
            "brackets": True,
            "label": "PWR",
        },
        {
            "id": "energy_main",
            "type": "energy_bar",
            "x": 171,
            "y": 38,
            "w": 14,
            "h": 38,
            "bind": "energy",
        },
        {
            "id": "energy_pct",
            "type": "telemetry_text",
            "x": 165,
            "y": 79,
            "w": 30,
            "h": 7,
            "align": "center",
            "format": "{energy_pct}%",
            "tone": "accent",
            "bind": "energy",
        },
    ]


def _single_lane_electric_machine(
    machine_id: str,
    name_zh: str,
    code: str,
    serial: str,
    tier: int,
    progress_style: str,
    bay_title: str,
    metric_fmt: str,
    power_rate: int,
    description: str,
    waveform_mode: str = "electric",
) -> Dict[str, Any]:
    ts = TIER_STYLES[tier]
    widgets: List[Dict[str, Any]] = [
        {
            "id": "process_panel",
            "type": "panel",
            "x": 14,
            "y": 27,
            "w": 146,
            "h": 62,
            "chamfer": 3,
            "brackets": True,
            "label": bay_title,
        },
        {
            "id": "conduit_main",
            "type": "conduit",
            "x": 44,
            "y": 49,
            "w": 78,
            "h": 2,
            "points": [[44, 49], [122, 49]],
        },
        {
            "id": "slot_in_0",
            "type": "slot",
            "x": 26,
            "y": 40,
            "w": 18,
            "h": 18,
            "slot_index": 0,
            "role": "input",
            "label": "IN",
        },
        {
            "id": "progress_main",
            "type": "progress",
            "x": 50,
            "y": 41,
            "w": 62,
            "h": 16,
            "style": progress_style,
            "bind": "progress",
        },
        {
            "id": "slot_out_0",
            "type": "slot",
            "x": 118,
            "y": 40,
            "w": 18,
            "h": 18,
            "slot_index": 1,
            "role": "output",
            "label": "OUT",
        },
        {
            "id": "wave_core",
            "type": "waveform",
            "x": 20,
            "y": 65,
            "w": 66,
            "h": 18,
            "bind": "progress",
            "mode": waveform_mode,
        },
        {
            "id": "telemetry_metric",
            "type": "telemetry_text",
            "x": 92,
            "y": 66,
            "w": 62,
            "h": 8,
            "align": "right",
            "format": metric_fmt,
            "tone": "accent",
            "bind": "progress",
        },
        {
            "id": "telemetry_power",
            "type": "telemetry_text",
            "x": 92,
            "y": 76,
            "w": 62,
            "h": 8,
            "align": "right",
            "format": "{power_rate} E/t",
            "tone": "muted",
            "bind": "power_rate",
        },
    ] + _energy_bay_widgets()

    return _base_blueprint(
        machine_id=machine_id,
        name_zh=name_zh,
        code=code,
        theme=ts["theme"],
        era_badge=ts["era_badge"],
        serial=serial,
        description=description,
        boot_mode=ts["boot_mode"],
        widgets=widgets,
        sim_defaults={
            "status": "active",
            "progress": 0.68,
            "progress_2": 0.0,
            "energy": 0.78,
            "energy_max": ts["energy_max"],
            "fluid": 0.0,
            "fluid_max": 8000,
            "burn": 0.0,
            "power_rate": power_rate,
            "altitude_y": 64,
        },
    )


def _dual_lane_machine(
    machine_id: str,
    name_zh: str,
    code: str,
    serial: str,
    tier: int,
    progress_style: str,
    bay_title: str,
    power_rate: int,
    description: str,
) -> Dict[str, Any]:
    ts = TIER_STYLES[tier]
    widgets: List[Dict[str, Any]] = [
        {
            "id": "process_panel",
            "type": "panel",
            "x": 14,
            "y": 27,
            "w": 146,
            "h": 62,
            "chamfer": 3,
            "brackets": True,
            "label": bay_title,
        },
        {"id": "conduit_lane_a", "type": "conduit", "x": 44, "y": 46, "w": 78, "h": 2, "points": [[44, 46], [122, 46]]},
        {"id": "conduit_lane_b", "type": "conduit", "x": 44, "y": 68, "w": 78, "h": 2, "points": [[44, 68], [122, 68]]},
        {"id": "slot_in_0", "type": "slot", "x": 24, "y": 37, "w": 18, "h": 18, "slot_index": 0, "role": "input", "label": "IN-A"},
        {"id": "slot_in_1", "type": "slot", "x": 24, "y": 59, "w": 18, "h": 18, "slot_index": 1, "role": "input", "label": "IN-B"},
        {"id": "progress_0", "type": "progress", "x": 48, "y": 39, "w": 66, "h": 14, "style": progress_style, "bind": "lane_0"},
        {"id": "progress_1", "type": "progress", "x": 48, "y": 61, "w": 66, "h": 14, "style": progress_style, "bind": "lane_1"},
        {"id": "slot_out_0", "type": "slot", "x": 120, "y": 37, "w": 18, "h": 18, "slot_index": 2, "role": "output", "label": "OUT-A"},
        {"id": "slot_out_1", "type": "slot", "x": 120, "y": 59, "w": 18, "h": 18, "slot_index": 3, "role": "output", "label": "OUT-B"},
        {
            "id": "telemetry_lanes",
            "type": "telemetry_text",
            "x": 20,
            "y": 79,
            "w": 134,
            "h": 7,
            "align": "center",
            "format": "2-LANE // {power_rate} E/t",
            "tone": "muted",
            "bind": "power_rate",
        },
    ] + _energy_bay_widgets()

    return _base_blueprint(
        machine_id=machine_id,
        name_zh=name_zh,
        code=code,
        theme=ts["theme"],
        era_badge=ts["era_badge"],
        serial=serial,
        description=description,
        boot_mode=ts["boot_mode"],
        widgets=widgets,
        sim_defaults={
            "status": "active",
            "progress": 0.74,
            "progress_2": 0.42,
            "energy": 0.80,
            "energy_max": ts["energy_max"],
            "fluid": 0.0,
            "fluid_max": 8000,
            "burn": 0.0,
            "power_rate": power_rate,
            "altitude_y": 64,
        },
    )


def _matrix_lane_machine(
    machine_id: str,
    name_zh: str,
    code: str,
    serial: str,
    tier: int,
    lanes: int,
    bay_title: str,
    power_rate: int,
    description: str,
) -> Dict[str, Any]:
    """
    3/5/7 并行通道垂直流矩阵布局（零槽位碰撞、完全兼容 210×184 扩展终端与标准背包位）：
    - 顶行 (y=36): 输入槽位 0..(lanes-1)
    - 中段 (y=56, h=10): 逐通道垂直脉冲进度条 vertical_flow (lane_0..lane_{n-1})
    - 底行 (y=68): 输出槽位 lanes..(2*lanes-1)
    """
    ts = TIER_STYLES[tier]
    # 精确水平居中列坐标（全部落在 process_panel x=14..160 内，左右留边 >= 4px）
    lane_x_map: Dict[int, List[int]] = {
        3: [38, 78, 118],
        5: [26, 52, 78, 104, 130],
        7: [18, 38, 58, 78, 98, 118, 138],
    }
    xs = lane_x_map[lanes]

    widgets: List[Dict[str, Any]] = [
        {
            "id": "process_panel",
            "type": "panel",
            "x": 14,
            "y": 27,
            "w": 146,
            "h": 62,
            "chamfer": 3,
            "brackets": True,
            "label": bay_title,
        }
    ]
    for i, lx in enumerate(xs):
        widgets.append({
            "id": f"slot_in_{i}",
            "type": "slot",
            "x": lx,
            "y": 36,
            "w": 18,
            "h": 18,
            "slot_index": i,
            "role": "input",
            "label": f"I{i + 1}",
        })
        widgets.append({
            "id": f"progress_{i}",
            "type": "progress",
            "x": lx,
            "y": 56,
            "w": 18,
            "h": 10,
            "style": "vertical_flow",
            "bind": f"lane_{i}",
        })
        widgets.append({
            "id": f"slot_out_{i}",
            "type": "slot",
            "x": lx,
            "y": 68,
            "w": 18,
            "h": 18,
            "slot_index": lanes + i,
            "role": "output",
            "label": f"O{i + 1}",
        })

    widgets += _energy_bay_widgets()

    return _base_blueprint(
        machine_id=machine_id,
        name_zh=name_zh,
        code=code,
        theme=ts["theme"],
        era_badge=ts["era_badge"],
        serial=serial,
        description=description,
        boot_mode=ts["boot_mode"],
        widgets=widgets,
        sim_defaults={
            "status": "active",
            "progress": 0.78,
            "progress_2": 0.52,
            "energy": 0.84,
            "energy_max": ts["energy_max"],
            "fluid": 0.0,
            "fluid_max": 8000,
            "burn": 0.0,
            "power_rate": power_rate,
            "altitude_y": 64,
        },
    )


def _alloy_smelter_machine(tier: int, power_rate: int) -> Dict[str, Any]:
    """合金冶炼炉 Mk.1~Mk.5：3 / 4 / 5 / 6 / 7 原料槽位汇流 → 1 产出槽位。"""
    ts = TIER_STYLES[tier]
    n_inputs = 2 + tier  # Mk.1=3, Mk.2=4, Mk.3=5, Mk.4=6, Mk.5=7

    # 精确多原料矩阵坐标（零碰撞，完全落在 process_panel x=14..160 内）
    layouts: Dict[int, Tuple[List[Tuple[int, int]], Tuple[int, int, int, int], Tuple[int, int], Tuple[int, int, int]]] = {
        # (inputs[(x,y)], progress(x,y,w,h), output(x,y), telemetry(x,y,w))
        1: (
            [(20, 42), (40, 42), (60, 42)],
            (84, 43, 42, 16),
            (134, 42),
            (20, 68, 134),
        ),
        2: (
            [(24, 36), (44, 36), (24, 56), (44, 56)],
            (70, 47, 52, 16),
            (130, 46),
            (70, 72, 82),
        ),
        3: (
            [(18, 36), (38, 36), (58, 36), (28, 56), (48, 56)],
            (82, 47, 42, 16),
            (132, 46),
            (82, 72, 72),
        ),
        4: (
            [(18, 36), (38, 36), (58, 36), (18, 56), (38, 56), (58, 56)],
            (82, 47, 42, 16),
            (132, 46),
            (82, 72, 72),
        ),
        5: (
            [(17, 36), (36, 36), (55, 36), (74, 36), (26, 56), (45, 56), (64, 56)],
            (96, 47, 32, 16),
            (135, 46),
            (92, 72, 64),
        ),
    }

    in_coords, (px, py, pw, ph), (ox, oy), (tx, ty, tw) = layouts[tier]
    widgets: List[Dict[str, Any]] = [
        {
            "id": "alloy_panel",
            "type": "panel",
            "x": 14,
            "y": 27,
            "w": 146,
            "h": 62,
            "chamfer": 3,
            "brackets": True,
            "label": f"ALLOY MATRIX // {n_inputs}-IN",
        },
        {
            "id": "conduit_merge",
            "type": "conduit",
            "x": px,
            "y": py + ph // 2,
            "w": ox - px,
            "h": 2,
            "points": [[px, py + ph // 2], [ox, py + ph // 2]],
        },
    ]
    for idx, (ix, iy) in enumerate(in_coords):
        widgets.append({
            "id": f"slot_in_{idx}",
            "type": "slot",
            "x": ix,
            "y": iy,
            "w": 18,
            "h": 18,
            "slot_index": idx,
            "role": "input",
            "label": f"M{idx + 1}",
        })

    widgets.append({
        "id": "progress_alloy",
        "type": "progress",
        "x": px,
        "y": py,
        "w": pw,
        "h": ph,
        "style": "alloy_merge",
        "bind": "progress",
    })
    widgets.append({
        "id": "slot_out_0",
        "type": "slot",
        "x": ox,
        "y": oy,
        "w": 18,
        "h": 18,
        "slot_index": n_inputs,
        "role": "output",
        "label": "ALY",
    })
    widgets.append({
        "id": "telemetry_alloy",
        "type": "telemetry_text",
        "x": tx,
        "y": ty,
        "w": tw,
        "h": 8,
        "align": "right" if tier >= 2 else "center",
        "format": f"{n_inputs}-IN {{progress_pct}}%",
        "tone": "accent",
        "bind": "progress",
    })
    if tier == 1:
        widgets.append({
            "id": "telemetry_rate",
            "type": "telemetry_text",
            "x": 20,
            "y": 78,
            "w": 134,
            "h": 7,
            "align": "center",
            "format": "{power_rate} E/t",
            "tone": "muted",
            "bind": "power_rate",
        })

    widgets += _energy_bay_widgets()

    return _base_blueprint(
        machine_id=f"alloy_smelter_mk{tier}",
        name_zh=f"合金冶炼炉 {ts['roman']}",
        code=f"ALLOY-MK{tier}",
        theme=ts["theme"],
        era_badge=ts["era_badge"],
        serial=f"UEG-AS{tier}-{tier:02d}",
        description=f"E{tier} 合金冶炼炉 {ts['roman']}（{n_inputs} 原料汇流合成，{power_rate:,} E/t）",
        boot_mode=ts["boot_mode"],
        widgets=widgets,
        sim_defaults={
            "status": "active",
            "progress": 0.62,
            "progress_2": 0.0,
            "energy": 0.82,
            "energy_max": ts["energy_max"],
            "fluid": 0.0,
            "fluid_max": 8000,
            "burn": 0.0,
            "power_rate": power_rate,
            "altitude_y": 64,
        },
    )


def build_all_presets() -> List[Dict[str, Any]]:
    """
    返回全量 33 台机器蓝图：
    按 6 大机械族（每族 Mk.1~Mk.5 共 5 台，方便 5 列总览图鉴按行成列展示）+ 3 台发电机排序。
    """
    presets: List[Dict[str, Any]] = []

    lane_families = [
        ("crusher", "粉碎机", "CRUSH", "CR", "crusher_jaws", "CRUSHING CHAMBER", "CRUSH {progress_pct}%", 80, "mechanical"),
        ("plate_press", "板材压制机", "PRESS", "PP", "press_piston", "HYDRAULIC PRESS", "FORCE {progress_pct}%", 90, "mechanical"),
        ("gear_cutter", "齿轮加工机", "GEARCUT", "GC", "gear_mesh", "CNC GEAR CUTTER", "CUT {progress_pct}%", 60, "mechanical"),
        ("coil_former", "线圈成型器", "COILFRM", "CF", "coil_wind", "COIL WINDING RIG", "WIND {progress_pct}%", 60, "electric"),
    ]
    tier_lanes = {1: 1, 2: 2, 3: 3, 4: 5, 5: 7}
    tier_power_mult = {1: 1, 2: 10, 3: 100, 4: 1000, 5: 10000}

    for fam_id, fam_zh, code_prefix, ser_prefix, prog_style, bay_base, metric_fmt, base_pwr, wf_mode in lane_families:
        for tier in range(1, 6):
            lanes = tier_lanes[tier]
            pwr = base_pwr * tier_power_mult[tier]
            roman = TIER_STYLES[tier]["roman"]
            mid = f"{fam_id}_mk{tier}"
            code = f"{code_prefix}-MK{tier}"
            serial = f"UEG-{ser_prefix}{tier}-{tier:02d}"
            desc = f"E{tier} {fam_zh} {roman}（{lanes} 并行，{pwr:,} E/t）"

            if lanes == 1:
                presets.append(_single_lane_electric_machine(
                    machine_id=mid,
                    name_zh=f"{fam_zh} {roman}",
                    code=code,
                    serial=serial,
                    tier=tier,
                    progress_style=prog_style,
                    bay_title=bay_base,
                    metric_fmt=metric_fmt,
                    power_rate=pwr,
                    description=desc,
                    waveform_mode=wf_mode,
                ))
            elif lanes == 2:
                presets.append(_dual_lane_machine(
                    machine_id=mid,
                    name_zh=f"{fam_zh} {roman}",
                    code=code,
                    serial=serial,
                    tier=tier,
                    progress_style=prog_style,
                    bay_title=f"{bay_base} // 2-LANE",
                    power_rate=pwr,
                    description=desc,
                ))
            else:
                presets.append(_matrix_lane_machine(
                    machine_id=mid,
                    name_zh=f"{fam_zh} {roman}",
                    code=code,
                    serial=serial,
                    tier=tier,
                    lanes=lanes,
                    bay_title=f"{lanes}-LANE MATRIX // {code}",
                    power_rate=pwr,
                    description=desc,
                ))

    # 5. 电炉族 Mk.1~Mk.5 (单通道高速电弧熔炼)
    furnace_specs = [
        (1, 70, "1.5X // {progress_pct}%"),
        (2, 140, "3.0X // {progress_pct}%"),
        (3, 280, "7.5X // {progress_pct}%"),
        (4, 560, "22X // {progress_pct}%"),
        (5, 1120, "MAX // {progress_pct}%"),
    ]
    for tier, pwr, fmt in furnace_specs:
        roman = TIER_STYLES[tier]["roman"]
        presets.append(_single_lane_electric_machine(
            machine_id=f"electric_furnace_mk{tier}",
            name_zh=f"电炉 {roman}",
            code=f"EFURN-MK{tier}",
            serial=f"UEG-EF{tier}-{tier:02d}",
            tier=tier,
            progress_style="furnace_heat",
            bay_title=f"ARC SMELTING // MK.{tier}",
            metric_fmt=fmt,
            power_rate=pwr,
            description=f"E{tier} 高速电炉 {roman}（{pwr:,} E/t）",
            waveform_mode="electric",
        ))

    # 6. 合金冶炼炉族 Mk.1~Mk.5 (3/4/5/6/7 输入汇流)
    alloy_powers = {1: 120, 2: 1_200, 3: 12_000, 4: 120_000, 5: 1_200_000}
    for tier in range(1, 6):
        presets.append(_alloy_smelter_machine(tier, alloy_powers[tier]))

    # 7. 发电设备（3 台）
    # 7a. 火力发电机（兼容现有 furnace_generator）
    presets.append(_base_blueprint(
        machine_id="thermal_generator",
        legacy_id="furnace_generator",
        name_zh="火力发电机",
        code="THERMAL-01",
        serial="UEG-TG1-31",
        theme="e2_electric",
        era_badge="E1 // THERM",
        description="火力发电机（燃烧燃料产电 120 E/t，容量 30,000 E；对应现有 furnace_generator）",
        boot_mode="scan_reveal",
        widgets=[
            {"id": "chamber_panel", "type": "panel", "x": 14, "y": 27, "w": 146, "h": 62, "chamfer": 3, "brackets": True, "label": "COMBUSTION CHAMBER"},
            {"id": "conduit_burn", "type": "conduit", "x": 46, "y": 51, "w": 114, "h": 2, "points": [[46, 51], [160, 51]]},
            {"id": "slot_fuel", "type": "slot", "x": 26, "y": 42, "w": 18, "h": 18, "slot_index": 0, "role": "fuel", "label": "FUEL"},
            {"id": "progress_burn", "type": "progress", "x": 54, "y": 43, "w": 48, "h": 16, "style": "furnace_heat", "bind": "burn"},
            {"id": "wave_output", "type": "waveform", "x": 108, "y": 41, "w": 46, "h": 20, "bind": "burn", "mode": "electric"},
            {"id": "hazard_burn", "type": "hazard_strip", "x": 20, "y": 79, "w": 62, "h": 5, "period": 6, "stripe_w": 3},
            {"id": "burn_val", "type": "telemetry_text", "x": 26, "y": 65, "w": 56, "h": 8, "format": "BURN {burn_pct}%", "tone": "warn", "bind": "burn"},
            {"id": "energy_val", "type": "telemetry_text", "x": 86, "y": 66, "w": 70, "h": 8, "align": "right", "format": "{energy_now}/{energy_max} E", "tone": "accent", "bind": "energy"},
            {"id": "rate_val", "type": "telemetry_text", "x": 86, "y": 76, "w": 70, "h": 8, "align": "right", "format": "+{power_rate} E/t", "tone": "muted", "bind": "power_rate"},
        ] + _energy_bay_widgets(),
        sim_defaults={
            "status": "active",
            "progress": 0.58,
            "progress_2": 0.0,
            "energy": 0.62,
            "energy_max": 30_000,
            "fluid": 0.0,
            "fluid_max": 8000,
            "burn": 0.68,
            "power_rate": 120,
            "altitude_y": 64,
        },
    ))

    # 7b. 蒸汽发电机
    presets.append(_base_blueprint(
        machine_id="steam_generator",
        name_zh="蒸汽发电机",
        code="STEAMGEN-01",
        serial="UEG-SG1-32",
        theme="e2_electric",
        era_badge="E2 // TURBINE",
        description="蒸汽汽轮发电机（输入蒸汽驱动涡轮输出电力）",
        boot_mode="scan_reveal",
        widgets=[
            {"id": "fluid_panel", "type": "panel", "x": 14, "y": 27, "w": 52, "h": 62, "chamfer": 3, "brackets": True, "label": "STEAM"},
            {"id": "turbine_panel", "type": "panel", "x": 70, "y": 27, "w": 90, "h": 62, "chamfer": 3, "brackets": True, "label": "TURBINE CORE"},
            {"id": "steam_tank", "type": "fluid_tank", "x": 20, "y": 38, "w": 16, "h": 38, "bind": "fluid"},
            {"id": "slot_fluid_in", "type": "slot", "x": 42, "y": 48, "w": 18, "h": 18, "slot_index": 0, "role": "fluid", "label": "CELL"},
            {"id": "steam_val", "type": "telemetry_text", "x": 18, "y": 80, "w": 44, "h": 7, "format": "{fluid_mb} MB", "tone": "accent", "bind": "fluid"},
            {"id": "progress_turbine", "type": "progress", "x": 78, "y": 39, "w": 74, "h": 14, "style": "chevron_arrow", "bind": "fluid"},
            {"id": "wave_turbine", "type": "waveform", "x": 78, "y": 56, "w": 74, "h": 18, "bind": "fluid", "mode": "electric"},
            {"id": "out_rate", "type": "telemetry_text", "x": 78, "y": 77, "w": 74, "h": 8, "align": "center", "format": "OUT +{power_rate} E/t", "tone": "accent", "bind": "power_rate"},
        ] + _energy_bay_widgets(),
        sim_defaults={
            "status": "active",
            "progress": 0.80,
            "progress_2": 0.0,
            "energy": 0.66,
            "energy_max": 40_000,
            "fluid": 0.74,
            "fluid_max": 8000,
            "burn": 0.0,
            "power_rate": 320,
            "altitude_y": 64,
        },
    ))

    # 7c. 风力发电机
    presets.append(_base_blueprint(
        machine_id="wind_generator",
        name_zh="风力发电机",
        code="WINDGEN-01",
        serial="UEG-WG1-33",
        theme="e2_electric",
        era_badge="E1 // AERO",
        description="风力发电机（发电效率随放置高度 Y 轴提升，无原料槽）",
        boot_mode="center_expand",
        widgets=[
            {"id": "aero_panel", "type": "panel", "x": 14, "y": 27, "w": 146, "h": 62, "chamfer": 3, "brackets": True, "label": "AERO TELEMETRY // Y-AXIS"},
            {"id": "wave_wind", "type": "waveform", "x": 20, "y": 38, "w": 84, "h": 28, "bind": "altitude_y", "mode": "wind"},
            {"id": "progress_rotor", "type": "progress", "x": 20, "y": 70, "w": 84, "h": 12, "style": "chevron_arrow", "bind": "progress"},
            {"id": "alt_lbl", "type": "telemetry_text", "x": 110, "y": 39, "w": 46, "h": 7, "format": "ALTITUDE", "tone": "muted"},
            {"id": "alt_val", "type": "telemetry_text", "x": 110, "y": 48, "w": 46, "h": 8, "format": "Y = {altitude_y}", "tone": "accent", "bind": "altitude_y"},
            {"id": "eff_lbl", "type": "telemetry_text", "x": 110, "y": 60, "w": 46, "h": 7, "format": "OUTPUT", "tone": "muted"},
            {"id": "eff_val", "type": "telemetry_text", "x": 110, "y": 69, "w": 46, "h": 8, "format": "+{power_rate} E/t", "tone": "accent", "bind": "power_rate"},
        ] + _energy_bay_widgets(),
        sim_defaults={
            "status": "active",
            "progress": 0.78,
            "progress_2": 0.0,
            "energy": 0.88,
            "energy_max": 30_000,
            "fluid": 0.0,
            "fluid_max": 8000,
            "burn": 0.0,
            "power_rate": 165,
            "altitude_y": 192,
        },
    ))

    # 8. E2 核电链（3 台：离心机 / 燃料棒组装机 / 裂变反应堆控制器）
    # 8a. 离心机（1 进 2 出：铀粉 -> 浓缩铀 + 贫铀）
    presets.append(_base_blueprint(
        machine_id="centrifuge",
        name_zh="离心机",
        code="CENTRIF-01",
        serial="UEG-CT2-34",
        theme="e2_electric",
        era_badge="E2 // CENTRIF",
        description="E2 核电同位素离心机（1 进 2 出：4 铀粉 -> 浓缩铀 + 贫铀，1,000 E/t）",
        boot_mode="telemetry_lock",
        widgets=[
            {"id": "centrifuge_panel", "type": "panel", "x": 14, "y": 27, "w": 146, "h": 62, "chamfer": 3, "brackets": True, "label": "ISOTOPE CENTRIFUGE"},
            {"id": "conduit_in", "type": "conduit", "x": 42, "y": 53, "w": 66, "h": 2, "points": [[42, 53], [108, 53]]},
            {"id": "conduit_split_top", "type": "conduit", "x": 108, "y": 45, "w": 10, "h": 9, "points": [[108, 53], [108, 45], [118, 45]]},
            {"id": "conduit_split_bot", "type": "conduit", "x": 108, "y": 53, "w": 10, "h": 17, "points": [[108, 53], [108, 69], [118, 69]]},
            {"id": "slot_in_0", "type": "slot", "x": 22, "y": 44, "w": 18, "h": 18, "slot_index": 0, "role": "input", "label": "RAW"},
            {"id": "progress_centrifuge", "type": "progress", "x": 46, "y": 45, "w": 58, "h": 16, "style": "gear_mesh", "bind": "progress"},
            {"id": "slot_out_0", "type": "slot", "x": 118, "y": 36, "w": 18, "h": 18, "slot_index": 1, "role": "output", "label": "U235"},
            {"id": "slot_out_1", "type": "slot", "x": 118, "y": 60, "w": 18, "h": 18, "slot_index": 2, "role": "output", "label": "U238"},
            {"id": "wave_rpm", "type": "waveform", "x": 20, "y": 68, "w": 46, "h": 16, "bind": "progress", "mode": "mechanical"},
            {"id": "telemetry_rpm", "type": "telemetry_text", "x": 68, "y": 68, "w": 44, "h": 8, "align": "right", "format": "RPM {progress_pct}%", "tone": "accent", "bind": "progress"},
            {"id": "telemetry_pwr", "type": "telemetry_text", "x": 68, "y": 77, "w": 44, "h": 8, "align": "right", "format": "{power_rate} E/t", "tone": "muted", "bind": "power_rate"},
        ] + _energy_bay_widgets(),
        sim_defaults={
            "status": "active",
            "progress": 0.66,
            "progress_2": 0.0,
            "energy": 0.82,
            "energy_max": 100_000,
            "fluid": 0.0,
            "fluid_max": 8000,
            "burn": 0.0,
            "power_rate": 1000,
            "altitude_y": 64,
        },
    ))

    # 8b. 燃料棒组装机（2 进 1 出：浓缩铀 + 铁锭 -> 燃料棒）
    presets.append(_base_blueprint(
        machine_id="fuel_assembler",
        name_zh="燃料棒组装机",
        code="FUELASM-01",
        serial="UEG-FA2-35",
        theme="e2_electric",
        era_badge="E2 // FUELASM",
        description="E2 核电燃料棒组装机（2 进 1 出：浓缩铀 + 铁锭 -> 燃料棒，400 E/t）",
        boot_mode="scan_reveal",
        widgets=[
            {"id": "assembler_panel", "type": "panel", "x": 14, "y": 27, "w": 146, "h": 62, "chamfer": 3, "brackets": True, "label": "FUEL ROD ASSEMBLER"},
            {"id": "conduit_top", "type": "conduit", "x": 40, "y": 45, "w": 10, "h": 9, "points": [[40, 45], [46, 45], [46, 53]]},
            {"id": "conduit_bot", "type": "conduit", "x": 40, "y": 53, "w": 10, "h": 17, "points": [[40, 69], [46, 69], [46, 53]]},
            {"id": "conduit_out", "type": "conduit", "x": 46, "y": 53, "w": 76, "h": 2, "points": [[46, 53], [122, 53]]},
            {"id": "slot_in_0", "type": "slot", "x": 22, "y": 36, "w": 18, "h": 18, "slot_index": 0, "role": "input", "label": "U235"},
            {"id": "slot_in_1", "type": "slot", "x": 22, "y": 60, "w": 18, "h": 18, "slot_index": 1, "role": "input", "label": "CLAD"},
            {"id": "progress_asm", "type": "progress", "x": 52, "y": 45, "w": 62, "h": 16, "style": "alloy_merge", "bind": "progress"},
            {"id": "slot_out_0", "type": "slot", "x": 122, "y": 44, "w": 18, "h": 18, "slot_index": 2, "role": "output", "label": "ROD"},
            {"id": "telemetry_asm", "type": "telemetry_text", "x": 52, "y": 68, "w": 100, "h": 8, "align": "right", "format": "ASM {progress_pct}%", "tone": "accent", "bind": "progress"},
            {"id": "telemetry_pwr", "type": "telemetry_text", "x": 52, "y": 77, "w": 100, "h": 8, "align": "right", "format": "{power_rate} E/t", "tone": "muted", "bind": "power_rate"},
        ] + _energy_bay_widgets(),
        sim_defaults={
            "status": "active",
            "progress": 0.72,
            "progress_2": 0.0,
            "energy": 0.78,
            "energy_max": 100_000,
            "fluid": 0.0,
            "fluid_max": 8000,
            "burn": 0.0,
            "power_rate": 400,
            "altitude_y": 64,
        },
    ))

    # 8c. 裂变反应堆控制器（多方块主控台：堆芯中子通量示波器 + 燃料进度 + 热量柱 + SCRAM 急停区）
    presets.append(_base_blueprint(
        machine_id="fission_reactor_controller",
        name_zh="裂变反应堆控制器",
        code="REACTOR-01",
        serial="UEG-FR2-36",
        theme="e2_electric",
        era_badge="E2 // FISSION",
        description="E2 核裂变多方块反应堆主控台（结构诊断 + 燃料燃耗 + 堆芯热量监控 + SCRAM 紧急停堆）",
        boot_mode="center_expand",
        widgets=[
            {"id": "core_panel", "type": "panel", "x": 14, "y": 27, "w": 146, "h": 62, "chamfer": 3, "brackets": True, "label": "FISSION CORE // CTRL"},
            {"id": "heat_panel", "type": "panel", "x": 164, "y": 27, "w": 32, "h": 62, "chamfer": 3, "brackets": True, "label": "HEAT"},
            {"id": "struct_val", "type": "telemetry_text", "x": 20, "y": 36, "w": 74, "h": 7, "align": "left", "format": "CORE: ONLINE", "tone": "accent"},
            {"id": "out_val", "type": "telemetry_text", "x": 96, "y": 36, "w": 58, "h": 7, "align": "right", "format": "+{power_rate} E/t", "tone": "accent", "bind": "power_rate"},
            {"id": "wave_flux", "type": "waveform", "x": 20, "y": 46, "w": 58, "h": 18, "bind": "burn", "mode": "electric"},
            {"id": "progress_fuel", "type": "progress", "x": 82, "y": 46, "w": 72, "h": 11, "style": "furnace_heat", "bind": "burn"},
            {"id": "fuel_val", "type": "telemetry_text", "x": 82, "y": 58, "w": 72, "h": 7, "align": "right", "format": "FUEL {burn_pct}%", "tone": "muted", "bind": "burn"},
            {"id": "scram_frame", "type": "hazard_strip", "x": 20, "y": 68, "w": 134, "h": 16, "period": 8, "stripe_w": 3},
            {"id": "heat_bar", "type": "energy_bar", "x": 171, "y": 38, "w": 14, "h": 38, "bind": "energy"},
            {"id": "heat_pct", "type": "telemetry_text", "x": 165, "y": 79, "w": 30, "h": 7, "align": "center", "format": "{energy_pct}%", "tone": "warn", "bind": "energy"},
        ],
        sim_defaults={
            "status": "active",
            "progress": 0.75,
            "progress_2": 0.0,
            "energy": 0.36,
            "energy_max": 10_000,
            "fluid": 0.80,
            "fluid_max": 8000,
            "burn": 0.72,
            "power_rate": 2000,
            "altitude_y": 64,
        },
    ))

    # 8d. 反应堆燃料/废料端口（共用 1 槽位 UEG 端口终端）
    presets.append(_base_blueprint(
        machine_id="reactor_item_port",
        name_zh="反应堆物品端口",
        code="PORT-ITEM",
        serial="UEG-RP2-37",
        theme="e2_electric",
        era_badge="E2 // ITEMPORT",
        description="E2 裂变反应堆燃料输入口 / 乏燃料排出口（1 槽位装甲隔离舱）",
        boot_mode="telemetry_lock",
        widgets=[
            {"id": "port_panel", "type": "panel", "x": 14, "y": 27, "w": 182, "h": 62, "chamfer": 3, "brackets": True, "label": "REACTOR PORT // FUEL-WASTE"},
            {"id": "conduit_left", "type": "conduit", "x": 20, "y": 55, "w": 76, "h": 2, "points": [[20, 55], [96, 55]]},
            {"id": "conduit_right", "type": "conduit", "x": 114, "y": 55, "w": 76, "h": 2, "points": [[114, 55], [190, 55]]},
            {"id": "slot_port_0", "type": "slot", "x": 96, "y": 46, "w": 18, "h": 18, "slot_index": 0, "role": "fuel", "label": "ROD"},
            {"id": "mode_val", "type": "telemetry_text", "x": 20, "y": 40, "w": 70, "h": 8, "align": "left", "format": "FUEL INPUT", "tone": "accent"},
            {"id": "state_val", "type": "telemetry_text", "x": 20, "y": 64, "w": 70, "h": 8, "align": "left", "format": "SLOT: READY", "tone": "muted"},
            {"id": "ch_val", "type": "telemetry_text", "x": 120, "y": 40, "w": 70, "h": 8, "align": "right", "format": "1-SLOT LOCK", "tone": "accent"},
            {"id": "auto_val", "type": "telemetry_text", "x": 120, "y": 64, "w": 70, "h": 8, "align": "right", "format": "AUTO FEED", "tone": "muted"},
            {"id": "hazard_port", "type": "hazard_strip", "x": 20, "y": 78, "w": 170, "h": 5, "period": 8, "stripe_w": 3},
        ],
        sim_defaults={
            "status": "active",
            "progress": 0.50,
            "progress_2": 0.0,
            "energy": 0.0,
            "energy_max": 100_000,
            "fluid": 0.0,
            "fluid_max": 8000,
            "burn": 0.0,
            "power_rate": 0,
            "altitude_y": 64,
        },
    ))

    # 8e. 反应堆冷却液端口（100B 冷却液储罐 + 流量 CRT 示波器）
    presets.append(_base_blueprint(
        machine_id="reactor_coolant_port",
        name_zh="反应堆冷却液端口",
        code="PORT-COOL",
        serial="UEG-CP2-38",
        theme="e2_electric",
        era_badge="E2 // COOLANT",
        description="E2 裂变反应堆冷却液端口（100 桶 = 100,000 mB 储罐与液位遥测）",
        boot_mode="scan_reveal",
        widgets=[
            {"id": "tank_panel", "type": "panel", "x": 14, "y": 27, "w": 46, "h": 62, "chamfer": 3, "brackets": True, "label": "TANK"},
            {"id": "flow_panel", "type": "panel", "x": 64, "y": 27, "w": 132, "h": 62, "chamfer": 3, "brackets": True, "label": "COOLANT INTAKE // 100B"},
            {"id": "coolant_tank", "type": "fluid_tank", "x": 27, "y": 38, "w": 20, "h": 38, "bind": "fluid"},
            {"id": "coolant_pct", "type": "telemetry_text", "x": 18, "y": 79, "w": 38, "h": 7, "align": "center", "format": "74%", "tone": "accent", "bind": "fluid"},
            {"id": "wave_flow", "type": "waveform", "x": 70, "y": 38, "w": 120, "h": 20, "bind": "fluid", "mode": "wind"},
            {"id": "fluid_name", "type": "telemetry_text", "x": 70, "y": 63, "w": 120, "h": 8, "align": "left", "format": "WATER // COOLANT", "tone": "accent"},
            {"id": "fluid_vol", "type": "telemetry_text", "x": 70, "y": 74, "w": 120, "h": 8, "align": "left", "format": "{fluid_mb} / 100K MB", "tone": "muted", "bind": "fluid"},
        ],
        sim_defaults={
            "status": "active",
            "progress": 0.74,
            "progress_2": 0.0,
            "energy": 0.0,
            "energy_max": 100_000,
            "fluid": 0.74,
            "fluid_max": 100_000,
            "burn": 0.0,
            "power_rate": 0,
            "altitude_y": 64,
        },
    ))

    # 8f. 反应堆能量输出口（1M E 缓冲母线 + 示波器 + 能量柱）
    presets.append(_base_blueprint(
        machine_id="reactor_energy_port",
        name_zh="反应堆能量输出口",
        code="PORT-PWR",
        serial="UEG-EP2-39",
        theme="e2_electric",
        era_badge="E2 // PWR-OUT",
        description="E2 裂变反应堆能量输出口（1,000,000 E 高压母线缓冲）",
        boot_mode="telemetry_lock",
        widgets=[
            {"id": "bus_panel", "type": "panel", "x": 14, "y": 27, "w": 146, "h": 62, "chamfer": 3, "brackets": True, "label": "REACTOR HV BUS // OUT"},
            {"id": "wave_bus", "type": "waveform", "x": 20, "y": 38, "w": 134, "h": 22, "bind": "energy", "mode": "electric"},
            {"id": "bus_lbl", "type": "telemetry_text", "x": 20, "y": 65, "w": 134, "h": 8, "align": "left", "format": "HV OUTPUT BUFFER", "tone": "muted"},
            {"id": "bus_val", "type": "telemetry_text", "x": 20, "y": 75, "w": 134, "h": 8, "align": "left", "format": "{energy_now} / {energy_max} E", "tone": "accent", "bind": "energy"},
        ] + _energy_bay_widgets(),
        sim_defaults={
            "status": "active",
            "progress": 0.80,
            "progress_2": 0.0,
            "energy": 0.78,
            "energy_max": 1_000_000,
            "fluid": 0.0,
            "fluid_max": 8000,
            "burn": 0.0,
            "power_rate": 2000,
            "altitude_y": 64,
        },
    ))

    # 8g. 冷却液加工器（水 + 萤石粉 + 2,000 E/t -> 冷却液）
    presets.append(_base_blueprint(
        machine_id="coolant_processor",
        name_zh="冷却液加工器",
        code="CRYOMIX-01",
        serial="UEG-CM2-40",
        theme="e2_electric",
        era_badge="E2 // CRYO-MIX",
        description="E2 核电冷却液加工器（1 桶水 + 1 萤石粉 + 2,000 E/t -> 1 桶冷却液）",
        boot_mode="scan_reveal",
        widgets=[
            {"id": "water_panel", "type": "panel", "x": 14, "y": 27, "w": 34, "h": 62, "chamfer": 3, "brackets": True, "label": "H2O"},
            {"id": "water_tank", "type": "fluid_tank", "x": 21, "y": 38, "w": 20, "h": 38, "bind": "fluid"},
            {"id": "water_pct", "type": "telemetry_text", "x": 15, "y": 79, "w": 32, "h": 7, "align": "center", "format": "68%", "tone": "accent", "bind": "fluid"},
            {"id": "mix_panel", "type": "panel", "x": 51, "y": 27, "w": 72, "h": 62, "chamfer": 3, "brackets": True, "label": "CRYO SYNTH"},
            {"id": "conduit_in", "type": "conduit", "x": 48, "y": 51, "w": 10, "h": 2, "points": [[48, 51], [58, 51]]},
            {"id": "conduit_out", "type": "conduit", "x": 116, "y": 51, "w": 10, "h": 2, "points": [[116, 51], [126, 51]]},
            {"id": "slot_in_0", "type": "slot", "x": 58, "y": 42, "w": 18, "h": 18, "slot_index": 0, "role": "input", "label": "FLUOR"},
            {"id": "progress_synth", "type": "progress", "x": 80, "y": 43, "w": 36, "h": 16, "style": "electric_arc", "bind": "progress"},
            {"id": "telemetry_prog", "type": "telemetry_text", "x": 56, "y": 66, "w": 62, "h": 8, "align": "center", "format": "SYNTH {progress_pct}%", "tone": "accent", "bind": "progress"},
            {"id": "telemetry_rate", "type": "telemetry_text", "x": 56, "y": 76, "w": 62, "h": 8, "align": "center", "format": "{power_rate} E/t", "tone": "muted", "bind": "power_rate"},
            {"id": "coolant_panel", "type": "panel", "x": 126, "y": 27, "w": 34, "h": 62, "chamfer": 3, "brackets": True, "label": "COOL"},
            {"id": "coolant_tank", "type": "fluid_tank", "x": 133, "y": 38, "w": 20, "h": 38, "bind": "fluid"},
            {"id": "coolant_pct", "type": "telemetry_text", "x": 127, "y": 79, "w": 32, "h": 7, "align": "center", "format": "68%", "tone": "accent", "bind": "fluid"},
        ] + _energy_bay_widgets(),
        sim_defaults={
            "status": "active",
            "progress": 0.64,
            "progress_2": 0.0,
            "energy": 0.78,
            "energy_max": 100_000,
            "fluid": 0.68,
            "fluid_max": 10_000,
            "burn": 0.0,
            "power_rate": 2000,
            "altitude_y": 64,
        },
    ))

    return presets


def create_from_archetype(
    archetype: str,
    machine_id: str,
    name_zh: str,
    code: str | None = None,
    theme_id: str | None = None,
    width: int = 210,
    height: int = 184,
) -> Dict[str, Any]:
    """根据模板原型生成一台可直接编辑的新机器蓝图（供工作台新建向导使用）。"""
    clean_code = (code or machine_id.upper())[:12]
    presets_by_id = {bp["meta"]["id"]: bp for bp in build_all_presets()}

    if archetype == "blank":
        bp = _base_blueprint(
            machine_id=machine_id,
            name_zh=name_zh or machine_id,
            code=clean_code,
            theme=theme_id or "e2_electric",
            era_badge="E2 // CUSTOM",
            serial="UEG-CUS-99",
            description="自定义 UEG 机器界面",
            widgets=[
                {
                    "id": "main_panel",
                    "type": "panel",
                    "x": 14,
                    "y": 27,
                    "w": 182,
                    "h": 62,
                    "chamfer": 3,
                    "brackets": True,
                    "label": "PROCESS MODULE",
                }
            ],
        )
    else:
        source_map = {
            "e1_single": "crusher_mk1",
            "e2_dual": "crusher_mk2",
            "e3_triple": "crusher_mk3",
            "e4_penta": "crusher_mk4",
            "e5_hepta": "crusher_mk5",
            "e2_alloy": "alloy_smelter_mk1",
            "e5_alloy": "alloy_smelter_mk5",
            "e2_generator": "thermal_generator",
            "e2_steam": "steam_generator",
            "e2_aero": "wind_generator",
        }
        src = presets_by_id.get(source_map.get(archetype, "crusher_mk1"), presets_by_id["crusher_mk1"])
        bp = json.loads(json.dumps(src))
        bp["meta"]["id"] = machine_id
        bp["meta"]["name_zh"] = name_zh or machine_id
        bp["meta"]["code"] = clean_code
        bp["meta"].pop("legacy_id", None)
        if theme_id:
            bp["meta"]["theme"] = theme_id

    if width == 176 and height == 166:
        bp["meta"]["width"] = 176
        bp["meta"]["height"] = 166
        for wg in bp["widgets"]:
            if wg["type"] == "player_inventory":
                wg["x"], wg["y"] = 7, 83
            elif wg["type"] == "divider_band":
                wg["x"], wg["y"], wg["w"] = 7, 73, 162
            elif wg["type"] == "status_beacon":
                wg["x"], wg["y"] = 142, 7
            else:
                wg["x"] = max(6, min(176 - int(wg["w"]) - 6, int(wg["x"])))
                wg["y"] = max(6, min(166 - int(wg["h"]) - 6, int(wg["y"])))
    else:
        bp["meta"]["width"] = width
        bp["meta"]["height"] = height

    return bp


def write_all_presets(blueprints_dir: Path, overwrite: bool = False) -> List[Path]:
    blueprints_dir.mkdir(parents=True, exist_ok=True)
    written: List[Path] = []
    for bp in build_all_presets():
        out_path = blueprints_dir / f"{bp['meta']['id']}.json"
        if overwrite or not out_path.exists():
            out_path.write_text(json.dumps(bp, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
            written.append(out_path)
    return written
