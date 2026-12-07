#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Unified runner & 4x3 Master Architectural Gallery composer for all 11 bespoke
UEG Elemental Super Research Institutes (+ Hourglass Nexus Starport) in v6.0.

Usage:
  python tools/design_11_institutes.py               # Build & render all 11 institutes + master gallery
  python tools/design_11_institutes.py --only pyro,voido
  python tools/design_11_institutes.py --gallery-only
"""
from __future__ import annotations

import argparse
import pathlib
import sys
from typing import Dict, List, Tuple

from PIL import Image, ImageDraw, ImageFont, ImageOps

TOOLS_DIR = pathlib.Path(__file__).resolve().parent
if str(TOOLS_DIR) not in sys.path:
    sys.path.insert(0, str(TOOLS_DIR))

from institute_common import ARTIFACT_DIR, OUT_MONUMENTS
import institutes_e3
import institutes_e4
import institutes_e5

ALL_BUILDERS = {
    **institutes_e3.BUILDERS,
    **institutes_e4.BUILDERS,
    **institutes_e5.BUILDERS,
}

GALLERY_ORDER: List[Tuple[str, str, str, str]] = [
    ("pyro", "E3 · 火相", "恒星托卡马克聚变分研院", "institute_pyro_review.png"),
    ("hydro", "E3 · 水相", "潮汐水文穹顶分研院", "institute_hydro_review.png"),
    ("cryo", "E3 · 冰相", "极地六角冰晶棱镜分研院", "institute_cryo_review.png"),
    ("electro", "E3 · 雷相", "双子特斯拉脉冲阵列分研院", "institute_electro_review.png"),
    ("anemo", "E4 · 风相", "涡轮风洞翼帆观测分研院", "institute_anemo_review.png"),
    ("geo", "E4 · 地相", "阶梯巨石深钻要塞分研院", "institute_geo_review.png"),
    ("dendro", "E4 · 木相", "螺旋生态温室世界树分研院", "institute_dendro_review.png"),
    ("optico", "E4 · 光相", "黄金日晷镜阵光棱分研院", "institute_optico_review.png"),
    ("birtho", "E5 · 生相", "双螺旋基因方舟摇篮分研院", "institute_birtho_review.png"),
    ("deatho", "E5 · 凋相", "黑曜石衰变石棺隔离陵殿", "institute_deatho_review.png"),
    ("voido", "E5 · 空相", "悬浮环轨潘宁阱星环分研院", "institute_voido_review.png"),
    ("nexus", "终局 · 双界", "双界沙漏总控星港圣殿 (249×245)", "monument_nexus_final.png"),
]


def load_open_source_font(size: int) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    """Strictly use open-source CJK fonts (Source Han Sans / Noto Sans SC) — NEVER Microsoft YaHei."""
    candidates = [
        r"C:\Windows\Fonts\SourceHanSansSC-Bold.otf",
        r"C:\Windows\Fonts\SourceHanSansCN-Bold.otf",
        r"C:\Windows\Fonts\NotoSansSC-Bold.ttf",
        r"C:\Windows\Fonts\NotoSansCJK-Bold.ttc",
        r"C:\Users\29563\AppData\Local\Microsoft\Windows\Fonts\SourceHanSansSC-Bold.otf",
        r"C:\Users\29563\AppData\Local\Microsoft\Windows\Fonts\SourceHanSansCN-Bold.otf",
        r"C:\Users\29563\AppData\Local\Microsoft\Windows\Fonts\NotoSansSC-Bold.ttf",
        r"C:\Users\29563\AppData\Local\Microsoft\Windows\Fonts\NotoSansSC-VariableFont_wght.ttf",
        r"C:\Users\29563\AppData\Local\Microsoft\Windows\Fonts\SmileySans-Oblique.ttf",
    ]
    for p in candidates:
        if pathlib.Path(p).exists():
            try:
                return ImageFont.truetype(p, size)
            except Exception:
                continue
    return ImageFont.load_default()


def compose_master_gallery() -> pathlib.Path:
    """Compose a 2560x1680 4x3 Master Showcase of all 11 bespoke elemental institutes + Hourglass Nexus."""
    W, H = 2560, 1680
    header_h = 96
    pad = 16
    cols, rows = 4, 3
    cell_w = (W - pad * (cols + 1)) // cols
    cell_h = (H - header_h - pad * (rows + 1)) // rows

    canvas = Image.new("RGB", (W, H), (10, 15, 24))
    draw = ImageDraw.Draw(canvas)

    # Top title banner
    draw.rectangle((0, 0, W, header_h), fill=(14, 22, 36))
    draw.rectangle((0, header_h - 3, W, header_h), fill=(52, 212, 244))
    font_h1 = load_open_source_font(38)
    font_sub = load_open_source_font(20)
    font_tag = load_open_source_font(18)
    font_title = load_open_source_font(22)

    draw.text((28, 16), "UEG 十一大本征元素独立风格超研院 × 双界沙漏总控星港 · 12 座唯一巨构总览 (v6.0)", fill=(236, 246, 255), font=font_h1)
    draw.text((28, 62), "11 种截然不同的建筑流派与剪影 · 100% 3D 寻路可达验证（全部文物箱与圣所核心可步行抵达）· 流式零卡顿蓝图", fill=(122, 214, 238), font=font_sub)

    for idx, (el_id, badge, title_zh, png_name) in enumerate(GALLERY_ORDER):
        r = idx // cols
        c = idx % cols
        x0 = pad + c * (cell_w + pad)
        y0 = header_h + pad + r * (cell_h + pad)
        x1 = x0 + cell_w
        y1 = y0 + cell_h

        # Frame
        border_col = (188, 108, 255) if el_id == "nexus" else (48, 168, 208)
        draw.rectangle((x0 - 2, y0 - 2, x1 + 2, y1 + 2), fill=border_col)
        draw.rectangle((x0, y0, x1, y1), fill=(18, 24, 34))

        src_path = ARTIFACT_DIR / png_name
        label_h = 62
        img_h = cell_h - label_h
        if src_path.exists():
            with Image.open(src_path) as im:
                iw, ih = im.size
                # Crop Panel 1 (Top-Left Aerial 3/4 Exterior), skipping top caption bar, preserving exact aspect ratio!
                crop = im.crop((int(iw * 0.015), int(ih * 0.09), int(iw * 0.49), int(ih * 0.495)))
                crop_fitted = ImageOps.fit(crop, (cell_w, img_h), method=Image.Resampling.LANCZOS, centering=(0.5, 0.5))
                canvas.paste(crop_fitted, (x0, y0))

        # Bottom label strip
        ly0 = y0 + img_h
        draw.rectangle((x0, ly0, x1, y1), fill=(14, 20, 32))
        draw.rectangle((x0, ly0, x1, ly0 + 2), fill=border_col)

        # File size badge
        if el_id == "nexus":
            sfile = OUT_MONUMENTS / "hourglass_nexus.uegstruct"
        else:
            sfile = OUT_MONUMENTS / f"institute_{el_id}.uegstruct"
        kb_txt = f"{sfile.stat().st_size / 1024:.1f} KB" if sfile.exists() else "MISSING"

        draw.text((x0 + 12, ly0 + 8), f"{badge}  |  {kb_txt}", fill=(104, 226, 252) if el_id != "nexus" else (216, 152, 255), font=font_tag)
        draw.text((x0 + 12, ly0 + 32), title_zh, fill=(238, 244, 250), font=font_title)

    out_path = ARTIFACT_DIR / "institutes_11_master_gallery.png"
    canvas.save(out_path, optimize=True)
    print(f"[OK] Composed 12-monument master gallery -> {out_path} ({out_path.stat().st_size / 1024:.1f} KB)")
    return out_path


def main() -> None:
    parser = argparse.ArgumentParser(description="Build and render all 11 bespoke UEG Elemental Super Institutes.")
    parser.add_argument("--only", type=str, default="", help="Comma-separated element ids to build (e.g. pyro,voido)")
    parser.add_argument("--gallery-only", action="store_true", help="Skip voxel rebuild; only compose master gallery")
    args = parser.parse_args()

    if not args.gallery_only:
        targets = [s.strip().lower() for s in args.only.split(",") if s.strip()] if args.only else list(ALL_BUILDERS.keys())
        for t in targets:
            if t not in ALL_BUILDERS:
                raise SystemExit(f"Unknown element id: {t} (valid: {', '.join(ALL_BUILDERS.keys())})")
        for t in targets:
            print(f"\n[v6.0] Building bespoke institute_{t}...")
            ALL_BUILDERS[t]()

    compose_master_gallery()


if __name__ == "__main__":
    main()
