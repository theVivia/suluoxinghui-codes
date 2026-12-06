"""
批量构建与导出 CLI：
读取 blueprints/*.json，程序化生成全部：
1. 公共精灵图集 ueg_atlas.png + 每台机器的 256x256 PNG 底图
2. 3x 动态高清预览图 + 全量 E1~E2 机器动态拼图总览 contact_sheet.png
3. 客户端运行时 JSON（assets/annihilation/ui/*.json）
4. Minecraft 1.21.1 Java 动效语言运行时库与每台机器 UiSpec / Screen 代码

默认只导出到 tools/ui-workbench/output/，不改动模组 src/。
"""

from __future__ import annotations
import argparse
import json
import sys
from pathlib import Path
from typing import Dict, Any, List
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from generator.texture_gen import (
    generate_shared_atlas,
    save_machine_assets,
    render_live_preview,
    draw_pixel_text,
)
from generator.java_codegen import write_runtime_library, write_machine_java
from generator.motion_lang import format_motion_dsl
from generator.presets import write_all_presets
from generator.linter import lint_blueprint


def _gallery_sort_key(bp: Dict[str, Any]) -> tuple[int, int, str]:
    mid = bp.get("meta", {}).get("id", "")
    families = [
        "crusher_mk",
        "plate_press_mk",
        "gear_cutter_mk",
        "coil_former_mk",
        "electric_furnace_mk",
        "alloy_smelter_mk",
    ]
    for f_idx, prefix in enumerate(families):
        if mid.startswith(prefix):
            try:
                tier = int(mid[len(prefix):])
            except ValueError:
                tier = 99
            return (f_idx, tier, mid)
    specials = [
        "thermal_generator",
        "wind_generator",
        "steam_generator",
        "centrifuge",
        "fuel_assembler",
        "fission_reactor_controller",
        "reactor_item_port",
        "reactor_coolant_port",
        "reactor_energy_port",
    ]
    if mid in specials:
        return (50, specials.index(mid), mid)
    return (99, 0, mid)


def build_contact_sheet(blueprints: List[Dict[str, Any]], out_path: Path) -> Path:
    """将全部机器底图按家族 × Mk.1~Mk.5 拼成 5 列高清动态总览图，方便一眼对比跨时代视觉体系。"""
    ordered = sorted(blueprints, key=_gallery_sort_key)
    cols = 5 if len(ordered) >= 15 else 3
    scale = 2
    cell_w = 210 * scale + 24
    cell_h = 184 * scale + 36
    rows = (len(ordered) + cols - 1) // cols
    sheet = Image.new("RGBA", (cols * cell_w + 24, rows * cell_h + 64), (7, 10, 15, 255))
    draw = ImageDraw.Draw(sheet)

    # Top banner
    draw.rectangle([0, 0, sheet.width, 44], fill=(14, 20, 29, 255))
    draw.line([(0, 44), (sheet.width, 44)], fill=(41, 211, 255, 255))
    draw_pixel_text(sheet, 20, 16, f"UEG // ANNIHILATION MOD E1-E5 LIVE UI GALLERY ({len(ordered)} MACHINES)", (230, 244, 255, 255))

    for idx, bp in enumerate(ordered):
        r = idx // cols
        c = idx % cols
        ox = 12 + c * cell_w + 12
        oy = 56 + r * cell_h + 18
        w = int(bp["meta"].get("width", 210))
        h = int(bp["meta"].get("height", 184))
        tex = render_live_preview(bp)
        scaled = tex.resize((w * scale, h * scale), resample=Image.Resampling.NEAREST)
        sheet.paste(scaled, (ox, oy), scaled)
        title = f"{idx + 1:02d} {bp['meta']['id'].upper()} [{bp['meta']['era_badge']}]"
        draw_pixel_text(sheet, ox, oy - 10, title, (140, 180, 215, 255))

    out_path.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out_path, format="PNG")
    return out_path


def export_single(blueprint: Dict[str, Any], out_root: Path) -> Dict[str, Any]:
    tex_dir = out_root / "assets" / "annihilation" / "textures" / "gui" / "machines"
    ui_dir = out_root / "assets" / "annihilation" / "ui"
    java_dir = out_root / "java"
    previews_dir = out_root / "previews"
    dsl_dir = out_root / "motion-dsl"

    assets = save_machine_assets(blueprint, tex_dir, previews_dir)

    ui_dir.mkdir(parents=True, exist_ok=True)
    ui_json_path = ui_dir / f"{blueprint['meta']['id']}.json"
    ui_json_path.write_text(json.dumps(blueprint, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    dsl_dir.mkdir(parents=True, exist_ok=True)
    dsl_path = dsl_dir / f"{blueprint['meta']['id']}.uegml"
    dsl_path.write_text(
        format_motion_dsl(
            blueprint["meta"]["id"],
            blueprint["meta"].get("theme", "e1_industrial"),
            blueprint.get("motion", {}),
        ),
        encoding="utf-8",
    )

    java_files = write_machine_java(blueprint, java_dir)
    return {
        "machine_id": blueprint["meta"]["id"],
        "ui_json": str(ui_json_path),
        "motion_dsl": str(dsl_path),
        **assets,
        **java_files,
    }


def build_all(blueprints_dir: Path, out_root: Path) -> Dict[str, Any]:
    if not blueprints_dir.exists() or not any(blueprints_dir.glob("*.json")):
        write_all_presets(blueprints_dir, overwrite=False)

    # 1. Shared atlas
    atlas_path = out_root / "assets" / "annihilation" / "textures" / "gui" / "ueg_atlas.png"
    atlas_path.parent.mkdir(parents=True, exist_ok=True)
    generate_shared_atlas().save(atlas_path, format="PNG")

    # 2. Shared MC 1.21.1 Java motion & UI runtime
    runtime_files = write_runtime_library(out_root / "java")

    # 3. All machines
    bp_files = sorted(blueprints_dir.glob("*.json"))
    blueprints: List[Dict[str, Any]] = []
    exported: List[Dict[str, Any]] = []
    lint_warnings = 0
    for f in bp_files:
        bp = json.loads(f.read_text(encoding="utf-8"))
        issues = lint_blueprint(bp)
        lint_warnings += len(issues)
        blueprints.append(bp)
        exported.append(export_single(bp, out_root))

    # 4. Contact sheet preview
    sheet_path = build_contact_sheet(blueprints, out_root / "previews" / "contact_sheet.png")

    return {
        "count": len(exported),
        "lint_issues": lint_warnings,
        "atlas": str(atlas_path),
        "contact_sheet": str(sheet_path),
        "runtime_java": [str(p) for p in runtime_files],
        "machines": exported,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="UEG Wandering Earth UI Workbench Batch Generator")
    parser.add_argument("--blueprints", type=Path, default=ROOT / "blueprints")
    parser.add_argument("--out", type=Path, default=ROOT / "output")
    parser.add_argument("--reset-presets", action="store_true", help="重置并重写全部内置预设蓝图")
    args = parser.parse_args()

    if args.reset_presets:
        write_all_presets(args.blueprints, overwrite=True)

    summary = build_all(args.blueprints, args.out)
    print(f"[UEG-UI] Generated {summary['count']} machine UIs -> {args.out}")
    print(f"[UEG-UI] Lint issues  : {summary['lint_issues']}")
    print(f"[UEG-UI] Shared atlas : {summary['atlas']}")
    print(f"[UEG-UI] Contact sheet: {summary['contact_sheet']}")
    print(f"[UEG-UI] Java runtime : {len(summary['runtime_java'])} files")


if __name__ == "__main__":
    main()
