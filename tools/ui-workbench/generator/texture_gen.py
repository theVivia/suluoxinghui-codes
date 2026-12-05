"""
Python + Pillow 程序化像素素材生成引擎。

按流浪地球 / UEG 工业终端规范，用纯代码生成：
1. 每台机器的 256×256 Minecraft 标准 GUI 底图（100% 锐利像素，零抗锯齿模糊）
2. 公共组件精灵图集 ueg_atlas.png（切角框架、槽位底框、高亮锁定框、警示斜纹、状态灯、工艺微图标）
3. 高清展示预览图（3× 放大带像素网格边界，方便直观审查）
"""

from __future__ import annotations
from pathlib import Path
from typing import Dict, Any, List, Tuple
from PIL import Image, ImageDraw

from .themes import get_theme, hex_to_rgba

# 3x5 极简工业等宽点阵字体（用于底图上清晰的微小工程编号/坐标标注，如 E1 // MK.I、01、LOGISTICS）
FONT_3X5: Dict[str, List[str]] = {
    "A": ["010", "101", "111", "101", "101"],
    "B": ["110", "101", "110", "101", "110"],
    "C": ["011", "100", "100", "100", "011"],
    "D": ["110", "101", "101", "101", "110"],
    "E": ["111", "100", "110", "100", "111"],
    "F": ["111", "100", "110", "100", "100"],
    "G": ["011", "100", "101", "101", "011"],
    "H": ["101", "101", "111", "101", "101"],
    "I": ["111", "010", "010", "010", "111"],
    "J": ["001", "001", "001", "101", "010"],
    "K": ["101", "101", "110", "101", "101"],
    "L": ["100", "100", "100", "100", "111"],
    "M": ["101", "111", "111", "101", "101"],
    "N": ["110", "101", "101", "101", "101"],
    "O": ["010", "101", "101", "101", "010"],
    "P": ["110", "101", "110", "100", "100"],
    "Q": ["010", "101", "101", "111", "001"],
    "R": ["110", "101", "110", "101", "101"],
    "S": ["011", "100", "010", "001", "110"],
    "T": ["111", "010", "010", "010", "010"],
    "U": ["101", "101", "101", "101", "111"],
    "V": ["101", "101", "101", "101", "010"],
    "W": ["101", "101", "111", "111", "101"],
    "X": ["101", "101", "010", "101", "101"],
    "Y": ["101", "101", "010", "010", "010"],
    "Z": ["111", "001", "010", "100", "111"],
    "0": ["111", "101", "101", "101", "111"],
    "1": ["010", "110", "010", "010", "111"],
    "2": ["110", "001", "010", "100", "111"],
    "3": ["110", "001", "010", "001", "110"],
    "4": ["101", "101", "111", "001", "001"],
    "5": ["111", "100", "110", "001", "110"],
    "6": ["011", "100", "111", "101", "111"],
    "7": ["111", "001", "010", "010", "010"],
    "8": ["111", "101", "111", "101", "111"],
    "9": ["111", "101", "111", "001", "110"],
    "-": ["000", "000", "111", "000", "000"],
    "/": ["001", "001", "010", "100", "100"],
    ".": ["000", "000", "000", "000", "010"],
    ":": ["000", "010", "000", "010", "000"],
    "+": ["000", "010", "111", "010", "000"],
    "=": ["000", "111", "000", "111", "000"],
    "%": ["101", "001", "010", "100", "101"],
    " ": ["000", "000", "000", "000", "000"],
    "_": ["000", "000", "000", "000", "111"],
}

# 槽位微水印图标 (10x10 居中绘制于 18x18 槽位中)
SLOT_ICONS: Dict[str, List[str]] = {
    "input": [
        "....11....",
        "...1111...",
        "..11..11..",
        "....11....",
        "....11....",
        "..111111..",
        "...1111...",
        "....11....",
        "..........",
        "..111111..",
    ],
    "output": [
        "..111111..",
        "..1....1..",
        "..1.11.1..",
        "..1.11.1..",
        "..1....1..",
        "..111111..",
        "....11....",
        "..111111..",
        "...1111...",
        "....11....",
    ],
    "fuel": [
        "....1.....",
        "...111....",
        "..11.11...",
        "..1...11..",
        ".11.1..1..",
        ".1.111.1..",
        ".1.111.1..",
        "..11111...",
        "...111....",
        "..111111..",
    ],
    "ore": [
        "...1111...",
        "..11..11..",
        ".11.11.11.",
        ".1.1111.1.",
        ".111..111.",
        ".11111111.",
        "..111111..",
        "...1111...",
        "..........",
        "..........",
    ],
    "ingot": [
        "..........",
        "...11111..",
        "..1111111.",
        ".11.....1.",
        ".1.1111.1.",
        ".11111111.",
        ".1111111..",
        "..........",
        "..........",
        "..........",
    ],
    "fluid": [
        "....11....",
        "...1111...",
        "..11..11..",
        "..1....1..",
        ".11.1..11.",
        ".11.1..11.",
        ".111..111.",
        "..111111..",
        "...1111...",
        "..........",
    ],
    "catalyst": [
        "....11....",
        "...1..1...",
        "..1.11.1..",
        ".1..11..1.",
        "1.11..11.1",
        "1.11..11.1",
        ".1..11..1.",
        "..1.11.1..",
        "...1..1...",
        "....11....",
    ],
}


def draw_pixel_text(
    img: Image.Image,
    x: int,
    y: int,
    text: str,
    color: Tuple[int, int, int, int],
    spacing: int = 1,
) -> int:
    """Draw crisp 3x5 pixel uppercase text. Returns width drawn."""
    cx = x
    for ch in text.upper():
        glyph = FONT_3X5.get(ch, FONT_3X5[" "])
        for row_i, row in enumerate(glyph):
            for col_i, bit in enumerate(row):
                if bit == "1":
                    px, py = cx + col_i, y + row_i
                    if 0 <= px < img.width and 0 <= py < img.height:
                        img.putpixel((px, py), color)
        cx += 3 + spacing
    return max(0, cx - x - spacing)


def chamfer_polygon(
    x: int,
    y: int,
    w: int,
    h: int,
    tl: int = 4,
    tr: int = 4,
    bl: int = 4,
    br: int = 4,
) -> List[Tuple[int, int]]:
    x1 = x + w - 1
    y1 = y + h - 1
    return [
        (x + tl, y),
        (x1 - tr, y),
        (x1, y + tr),
        (x1, y1 - br),
        (x1 - br, y1),
        (x + bl, y1),
        (x, y1 - bl),
        (x, y + tl),
    ]


def draw_chamfer_box(
    img: Image.Image,
    x: int,
    y: int,
    w: int,
    h: int,
    fill: Tuple[int, int, int, int],
    border: Tuple[int, int, int, int] | None = None,
    tl: int = 4,
    tr: int = 4,
    bl: int = 4,
    br: int = 4,
) -> None:
    draw = ImageDraw.Draw(img)
    pts = chamfer_polygon(x, y, w, h, tl, tr, bl, br)
    draw.polygon(pts, fill=fill)
    if border is not None:
        for i in range(len(pts)):
            p0 = pts[i]
            p1 = pts[(i + 1) % len(pts)]
            draw.line([p0, p1], fill=border, width=1)


def draw_corner_brackets(
    img: Image.Image,
    x: int,
    y: int,
    w: int,
    h: int,
    length: int,
    color: Tuple[int, int, int, int],
) -> None:
    draw = ImageDraw.Draw(img)
    x1, y1 = x + w - 1, y + h - 1
    # Top-left
    draw.line([(x, y), (x + length - 1, y)], fill=color)
    draw.line([(x, y), (x, y + length - 1)], fill=color)
    # Top-right
    draw.line([(x1 - length + 1, y), (x1, y)], fill=color)
    draw.line([(x1, y), (x1, y + length - 1)], fill=color)
    # Bottom-left
    draw.line([(x, y1), (x + length - 1, y1)], fill=color)
    draw.line([(x, y1 - length + 1), (x, y1)], fill=color)
    # Bottom-right
    draw.line([(x1 - length + 1, y1), (x1, y1)], fill=color)
    draw.line([(x1, y1 - length + 1), (x1, y1)], fill=color)


def draw_hazard_stripes(
    img: Image.Image,
    x: int,
    y: int,
    w: int,
    h: int,
    dark: Tuple[int, int, int, int],
    light: Tuple[int, int, int, int],
    period: int = 6,
    stripe_w: int = 3,
) -> None:
    for dy in range(h):
        for dx in range(w):
            px, py = x + dx, y + dy
            if 0 <= px < img.width and 0 <= py < img.height:
                c = light if ((dx + dy) % period) < stripe_w else dark
                img.putpixel((px, py), c)


def draw_ueg_slot(
    img: Image.Image,
    x: int,
    y: int,
    palette: Dict[str, str],
    role: str = "generic",
    accent_override: str | None = None,
) -> None:
    """Draw a 18x18 industrial UEG slot (item sits at x+1, y+1 in 16x16)."""
    draw = ImageDraw.Draw(img)
    bg = hex_to_rgba(palette["bg_slot"])
    border_dim = hex_to_rgba(palette["border_dim"])
    border_mid = hex_to_rgba(palette["border_mid"])
    accent = hex_to_rgba(accent_override or palette["accent_primary"])
    muted = hex_to_rgba(palette["text_muted"], 140)

    # Recessed slot well
    draw.rectangle([x, y, x + 17, y + 17], fill=bg, outline=border_dim)
    # Top/left inner shadow line for metallic depth
    draw.line([(x + 1, y + 1), (x + 16, y + 1)], fill=(4, 6, 9, 255))
    draw.line([(x + 1, y + 1), (x + 1, y + 16)], fill=(4, 6, 9, 255))
    # Subtle inner highlight on bottom-right
    draw.line([(x + 2, y + 16), (x + 16, y + 16)], fill=hex_to_rgba(palette["bg_panel"]))
    draw.line([(x + 16, y + 2), (x + 16, y + 16)], fill=hex_to_rgba(palette["bg_panel"]))

    # Role-specific corner brackets
    if role in ("input", "output", "fuel", "catalyst", "fluid", "ore", "ingot"):
        bcol = accent if role in ("output", "fuel") else border_mid
        draw_corner_brackets(img, x, y, 18, 18, 3, bcol)
        # Watermark micro icon
        icon_key = role if role in SLOT_ICONS else "input"
        icon = SLOT_ICONS.get(icon_key)
        if icon:
            ox, oy = x + 4, y + 4
            for ri, row in enumerate(icon):
                for ci, ch in enumerate(row):
                    if ch == "1":
                        px, py = ox + ci, oy + ri
                        # Blend subtly onto slot background
                        base = img.getpixel((px, py))
                        blended = (
                            int(base[0] * 0.68 + muted[0] * 0.32),
                            int(base[1] * 0.68 + muted[1] * 0.32),
                            int(base[2] * 0.68 + muted[2] * 0.32),
                            255,
                        )
                        img.putpixel((px, py), blended)
    else:
        # Inventory slot: clean 2px steel corner ticks
        draw_corner_brackets(img, x, y, 18, 18, 2, border_mid)


def draw_tick_ruler(
    img: Image.Image,
    x: int,
    y: int,
    length: int,
    horizontal: bool,
    step: int,
    color_minor: Tuple[int, int, int, int],
    color_major: Tuple[int, int, int, int],
) -> None:
    draw = ImageDraw.Draw(img)
    for i in range(0, length, step):
        major = (i % (step * 5) == 0)
        col = color_major if major else color_minor
        tick_len = 3 if major else 2
        if horizontal:
            draw.line([(x + i, y), (x + i, y + tick_len - 1)], fill=col)
        else:
            draw.line([(x, y + i), (x + tick_len - 1, y + i)], fill=col)


def draw_widget_static(img: Image.Image, widget: Dict[str, Any], palette: Dict[str, str]) -> None:
    """Draw the static base plate of a blueprint widget onto the GUI texture."""
    draw = ImageDraw.Draw(img)
    wtype = widget.get("type")
    x = int(widget.get("x", 0))
    y = int(widget.get("y", 0))
    w = int(widget.get("w", 18))
    h = int(widget.get("h", 18))

    bg_sub = hex_to_rgba(palette["bg_subpanel"])
    bg_slot = hex_to_rgba(palette["bg_slot"])
    border_dim = hex_to_rgba(palette["border_dim"])
    border_mid = hex_to_rgba(palette["border_mid"])
    accent = hex_to_rgba(widget.get("accent") or palette["accent_primary"])
    text_sec = hex_to_rgba(palette["text_secondary"])
    text_muted = hex_to_rgba(palette["text_muted"])

    if wtype == "panel":
        ch = int(widget.get("chamfer", 3))
        draw_chamfer_box(img, x, y, w, h, fill=bg_sub, border=border_dim, tl=ch, tr=ch, bl=ch, br=ch)
        if widget.get("brackets", True):
            draw_corner_brackets(img, x, y, w, h, 3, border_mid)
        if widget.get("label"):
            draw_pixel_text(img, x + 4, y + 3, str(widget["label"]), text_muted)

    elif wtype == "hazard_strip":
        draw_hazard_stripes(
            img,
            x,
            y,
            w,
            h,
            hex_to_rgba(palette["hazard_dark"]),
            hex_to_rgba(palette["hazard_light"]),
            period=int(widget.get("period", 6)),
            stripe_w=int(widget.get("stripe_w", 3)),
        )
        draw.rectangle([x, y, x + w - 1, y + h - 1], outline=border_dim)

    elif wtype == "divider_band":
        draw.rectangle([x, y, x + w - 1, y + h - 1], fill=hex_to_rgba(palette["bg_header"]))
        draw.line([(x, y), (x + w - 1, y)], fill=border_dim)
        draw.line([(x, y + h - 1), (x + w - 1, y + h - 1)], fill=border_dim)
        # Left & right micro hazard blocks
        hz_w = min(14, w // 6)
        draw_hazard_stripes(
            img, x + 2, y + 2, hz_w, max(1, h - 4),
            hex_to_rgba(palette["hazard_dark"]), hex_to_rgba(palette["hazard_light"]), 6, 3
        )
        draw_hazard_stripes(
            img, x + w - 2 - hz_w, y + 2, hz_w, max(1, h - 4),
            hex_to_rgba(palette["hazard_dark"]), hex_to_rgba(palette["hazard_light"]), 6, 3
        )
        label = widget.get("label", "LOGISTICS BAY")
        tw = len(label) * 4 - 1
        draw_pixel_text(img, x + (w - tw) // 2, y + (h - 5) // 2, label, text_sec)

    elif wtype == "slot":
        draw_ueg_slot(img, x, y, palette, role=widget.get("role", "input"), accent_override=widget.get("accent"))

    elif wtype == "player_inventory":
        # 3x9 inventory + 4px gap + 1x9 hotbar
        for row in range(3):
            for col in range(9):
                draw_ueg_slot(img, x + col * 18, y + row * 18, palette, role="inventory")
        hotbar_y = y + 3 * 18 + 4
        for col in range(9):
            draw_ueg_slot(img, x + col * 18, hotbar_y, palette, role="inventory")

    elif wtype == "energy_bar":
        # Recessed industrial energy column housing
        draw.rectangle([x, y, x + w - 1, y + h - 1], fill=bg_slot, outline=border_mid)
        draw_corner_brackets(img, x - 1, y - 1, w + 2, h + 2, 3, accent)
        # Inner dim empty LED segments
        seg_h = 3
        gap = 1
        inner_h = h - 4
        y_cursor = y + h - 2 - seg_h
        while y_cursor >= y + 2:
            draw.rectangle(
                [x + 2, y_cursor, x + w - 3, y_cursor + seg_h - 1],
                fill=hex_to_rgba(palette["bg_panel"]),
            )
            y_cursor -= seg_h + gap
        # Side tick marks
        if x + w + 3 < img.width:
            draw_tick_ruler(img, x + w + 1, y + 1, h - 2, False, 4, border_dim, border_mid)

    elif wtype == "fluid_tank":
        draw.rectangle([x, y, x + w - 1, y + h - 1], fill=bg_slot, outline=border_mid)
        draw_corner_brackets(img, x - 1, y - 1, w + 2, h + 2, 3, hex_to_rgba(palette["fluid_primary"]))
        # Calibration tick overlay lines inside tank glass
        for ty in range(y + 4, y + h - 2, 6):
            tick_w = 5 if ((ty - y) % 12 == 4) else 3
            draw.line([(x + 2, ty), (x + 2 + tick_w, ty)], fill=border_dim)

    elif wtype == "progress":
        # Dark precision housing for animated process indicator
        draw.rectangle([x, y, x + w - 1, y + h - 1], fill=bg_sub, outline=border_dim)
        # Subtle chevron track ghost
        style = widget.get("style", "chevron_arrow")
        cx = x + 3
        cy = y + h // 2
        if style in ("chevron_arrow", "alloy_merge"):
            while cx + 4 < x + w - 2:
                draw.line([(cx, cy - 3), (cx + 3, cy)], fill=border_dim)
                draw.line([(cx + 3, cy), (cx, cy + 3)], fill=border_dim)
                cx += 6
        elif style == "vertical_flow":
            mid_x = x + w // 2
            draw.line([(mid_x - 4, y + 1), (mid_x - 4, y + h - 2)], fill=border_dim)
            draw.line([(mid_x + 3, y + 1), (mid_x + 3, y + h - 2)], fill=border_dim)
            draw.line([(mid_x, y + 2), (mid_x, y + h - 3)], fill=hex_to_rgba(palette["grid_dot"]))
        else:
            # Horizontal track line for machine-specific indicators
            draw.line([(x + 3, cy), (x + w - 4, cy)], fill=border_dim)
            draw_corner_brackets(img, x, y, w, h, 3, border_mid)

    elif wtype == "waveform":
        draw.rectangle([x, y, x + w - 1, y + h - 1], fill=bg_slot, outline=border_dim)
        # Oscilloscope grid
        mid_y = y + h // 2
        for gx in range(x + 4, x + w - 2, 6):
            draw.line([(gx, y + 1), (gx, y + h - 2)], fill=hex_to_rgba(palette["grid_dot"]))
        draw.line([(x + 1, mid_y), (x + w - 2, mid_y)], fill=border_dim)
        draw_corner_brackets(img, x, y, w, h, 3, border_mid)

    elif wtype == "status_beacon":
        draw.rectangle([x, y, x + w - 1, y + h - 1], fill=bg_slot, outline=border_dim)

    elif wtype == "telemetry_text":
        # Optionally draw micro backing pill if boxed=True
        if widget.get("boxed"):
            draw.rectangle([x, y, x + w - 1, y + h - 1], fill=bg_slot, outline=border_dim)

    elif wtype == "conduit":
        # Connecting pipe/wire guide line between slots and processor
        points = widget.get("points", [])
        if len(points) >= 2:
            for i in range(len(points) - 1):
                p0 = (int(points[i][0]), int(points[i][1]))
                p1 = (int(points[i + 1][0]), int(points[i + 1][1]))
                draw.line([p0, p1], fill=border_mid, width=1)


def render_machine_texture(blueprint: Dict[str, Any], canvas_256: bool = True) -> Image.Image:
    """
    根据蓝图 JSON 程序化渲染单台机器的像素级 GUI 底图。
    canvas_256=True 输出 Minecraft 1.21.1 标准的 256x256 贴图（有效区位于左上 0..W, 0..H）。
    """
    meta = blueprint["meta"]
    theme = get_theme(meta.get("theme", "e1_industrial"))
    pal = theme["palette"]
    geom = theme["geometry"]

    w = int(meta.get("width", 210))
    h = int(meta.get("height", 184))
    out_w = 256 if canvas_256 else w
    out_h = 256 if canvas_256 else h

    img = Image.new("RGBA", (out_w, out_h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # 1. Outer chassis with asymmetric 45° UEG chamfers
    tl = int(geom["chamfer_tl"])
    tr = int(geom["chamfer_tr"])
    bl = int(geom["chamfer_bl"])
    br = int(geom["chamfer_br"])

    draw_chamfer_box(
        img, 0, 0, w, h,
        fill=hex_to_rgba(pal["bg_outer"]),
        border=hex_to_rgba(pal["border_mid"]),
        tl=tl, tr=tr, bl=bl, br=br,
    )
    # Inner chassis plate
    draw_chamfer_box(
        img, 2, 2, w - 4, h - 4,
        fill=hex_to_rgba(pal["bg_panel"]),
        border=hex_to_rgba(pal["border_dim"]),
        tl=max(2, tl - 1), tr=max(2, tr - 1), bl=max(2, bl - 1), br=max(2, br - 1),
    )

    # 2. Subtle engineering dot-grid inside panel body
    grid_step = int(geom["grid_step"])
    dot_col = hex_to_rgba(pal["grid_dot"])
    header_h = int(geom["header_height"])
    for gy in range(header_h + 6, h - 6, grid_step):
        for gx in range(8, w - 8, grid_step):
            img.putpixel((gx, gy), dot_col)

    # 3. Top UEG header nameplate bar
    draw.rectangle([3, 3, w - 4, 3 + header_h - 1], fill=hex_to_rgba(pal["bg_header"]))
    # Re-mask top-left & top-right chamfer corner pixels cleanly
    for dy in range(tl + 1):
        for dx in range(tl - dy):
            if dx + dy < tl - 1:
                img.putpixel((dx, dy), (0, 0, 0, 0))
    for dy in range(tr + 1):
        for dx in range(tr - dy):
            if dx + dy < tr - 1:
                img.putpixel((w - 1 - dx, dy), (0, 0, 0, 0))

    # Header bottom divider + precision tick marks
    div_y = 3 + header_h
    draw.line([(3, div_y), (w - 4, div_y)], fill=hex_to_rgba(pal["border_mid"]))
    draw_tick_ruler(img, 8, div_y + 1, w - 16, True, 8, hex_to_rgba(pal["border_dim"]), hex_to_rgba(pal["border_mid"]))

    # Left slanted era accent badge
    badge_text = meta.get("era_badge") or theme["era_badge"]
    badge_w = max(44, len(badge_text) * 4 + 10)
    accent_rgba = hex_to_rgba(pal["accent_primary"])
    badge_pts = [
        (7, 5),
        (7 + badge_w, 5),
        (7 + badge_w - 5, 17),
        (7, 17),
    ]
    draw.polygon(badge_pts, fill=accent_rgba)
    draw_pixel_text(img, 10, 9, badge_text, hex_to_rgba(pal["bg_outer"]))

    # Machine code tag right next to badge
    code_tag = meta.get("code", meta["id"].upper())
    draw_pixel_text(img, 7 + badge_w + 5, 9, code_tag, hex_to_rgba(pal["text_primary"]))

    # Side engineering rail ticks (only when extended width has side rails >= 16px)
    if w >= 196:
        draw_tick_ruler(img, 5, div_y + 12, h - div_y - 24, False, 6, hex_to_rgba(pal["border_dim"]), hex_to_rgba(pal["border_mid"]))
        draw_tick_ruler(img, w - 8, div_y + 12, h - div_y - 24, False, 6, hex_to_rgba(pal["border_dim"]), hex_to_rgba(pal["border_mid"]))
        # Top-right micro serial tag cleanly inside header bar (never collides with hotbar)
        serial = meta.get("serial") or theme["serial_prefix"]
        sw = len(serial) * 4 - 1
        serial_x = w - 38 - sw
        if serial_x > 7 + badge_w + 5 + len(code_tag) * 4 + 4:
            draw_pixel_text(img, serial_x, 9, serial, hex_to_rgba(pal["text_muted"]))

    # 4. Accent corner brackets on outer frame
    draw.line([(tl + 1, 1), (tl + 14, 1)], fill=accent_rgba)
    draw.line([(1, tl + 1), (1, tl + 12)], fill=accent_rgba)
    draw.line([(w - br - 14, h - 2), (w - br - 1, h - 2)], fill=accent_rgba)
    draw.line([(w - 2, h - br - 12), (w - 2, h - br - 1)], fill=accent_rgba)

    # 5. Render all widgets' static plates in z-order
    z_order = {"panel": 0, "divider_band": 1, "hazard_strip": 2, "conduit": 3, "waveform": 4,
               "energy_bar": 5, "fluid_tank": 5, "progress": 6, "slot": 7, "player_inventory": 7,
               "status_beacon": 8, "telemetry_text": 9}
    widgets = sorted(blueprint.get("widgets", []), key=lambda item: z_order.get(item.get("type", ""), 5))
    for widget in widgets:
        draw_widget_static(img, widget, pal)

    return img


def generate_shared_atlas() -> Image.Image:
    """
    生成公共 UEG 组件精灵图集 ueg_atlas.png (256x256)：
    供 MC 1.21.1 客户端运行时直接裁切绘制通用组件、槽位高亮、状态灯、进度微图标与警示条。
    """
    img = Image.new("RGBA", (256, 256), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # Row 0 (y=0..23): Slots across themes + hover lock frames
    e1 = get_theme("e1_industrial")["palette"]
    e2 = get_theme("e2_electric")["palette"]
    roles = ["inventory", "input", "output", "fuel", "fluid", "catalyst"]
    for idx, role in enumerate(roles):
        draw_ueg_slot(img, idx * 20, 0, e1, role=role)
        draw_ueg_slot(img, idx * 20, 20, e2, role=role)

    # Hover reticle lock boxes (20x20) at x=128
    for idx, col_hex in enumerate([e1["accent_primary"], e2["accent_primary"], "#FF2E43", "#2EE59D"]):
        bx = 128 + idx * 22
        draw_corner_brackets(img, bx, 0, 20, 20, 5, hex_to_rgba(col_hex))
        draw.rectangle([bx + 1, 1, bx + 18, 18], outline=hex_to_rgba(col_hex, 110))

    # Row 2 (y=44..60): Hazard strips (E1 orange, E2 cyan, Alert red)
    draw_hazard_stripes(img, 0, 44, 96, 8, hex_to_rgba("#151920"), hex_to_rgba("#D96A16"), 8, 4)
    draw_hazard_stripes(img, 0, 54, 96, 8, hex_to_rgba("#0E1621"), hex_to_rgba("#29D3FF"), 8, 4)
    draw_hazard_stripes(img, 0, 64, 96, 8, hex_to_rgba("#1A0C10"), hex_to_rgba("#FF2E43"), 8, 4)

    # Row 3 (y=80..104): Status beacons (OFF, IDLE, ACTIVE_E1, ACTIVE_E2, WARN, ALERT)
    beacon_colors = ["#303A46", "#5C6E82", "#FF7A1A", "#29D3FF", "#FFB020", "#FF2E43", "#2EE59D"]
    for idx, c_hex in enumerate(beacon_colors):
        bx = idx * 14
        col = hex_to_rgba(c_hex)
        draw.rectangle([bx, 80, bx + 11, 91], fill=(8, 11, 16, 255), outline=(60, 76, 94, 255))
        draw.rectangle([bx + 2, 82, bx + 9, 89], fill=col)
        draw.rectangle([bx + 4, 84, bx + 7, 87], fill=(255, 255, 255, 220))

    # Row 4 (y=104..128): Energy segment tiles & chevron progress frames
    for idx, col_hex in enumerate(["#FF5E1A", "#FF9E1B", "#FFD166", "#1DBBFF", "#7BF0FF", "#2EE59D"]):
        bx = idx * 16
        draw.rectangle([bx, 104, bx + 13, 108], fill=hex_to_rgba(col_hex))
        draw.line([(bx, 104), (bx + 13, 104)], fill=(255, 255, 255, 160))

    # Label header inside unused bottom area of atlas for human readability
    draw_pixel_text(img, 4, 246, "UEG-UI-ATLAS // ANNIHILATION MOD // 256X256", (120, 145, 170, 200))
    return img


def _compact_num(val: int) -> str:
    if val >= 1_000_000:
        s = f"{val / 1_000_000:.1f}".rstrip("0").rstrip(".")
        return f"{s}M"
    if val >= 10_000:
        s = f"{val / 1_000:.1f}".rstrip("0").rstrip(".")
        return f"{s}K"
    return str(val)


def _format_sim_telemetry(template: str, sim: Dict[str, Any]) -> str:
    energy_max = int(sim.get("energy_max", 30000))
    energy_now = round(float(sim.get("energy", 0.0)) * energy_max)
    fluid_max = int(sim.get("fluid_max", 8000))
    fluid_mb = round(float(sim.get("fluid", 0.0)) * fluid_max)
    power_rate = round(float(sim.get("power_rate", 0)))
    return (
        str(template or "")
        .replace("{progress_pct}", str(round(float(sim.get("progress", 0.0)) * 100)))
        .replace("{progress_2_pct}", str(round(float(sim.get("progress_2", 0.0)) * 100)))
        .replace("{energy_pct}", str(round(float(sim.get("energy", 0.0)) * 100)))
        .replace("{energy_now}", _compact_num(energy_now))
        .replace("{energy_max}", _compact_num(energy_max))
        .replace("{fluid_mb}", str(fluid_mb))
        .replace("{burn_pct}", str(round(float(sim.get("burn", 0.0)) * 100)))
        .replace("{power_rate}", _compact_num(power_rate))
        .replace("{altitude_y}", str(round(float(sim.get("altitude_y", 64)))))
    )


def _sim_ratio(bind: str, sim: Dict[str, Any]) -> float:
    if bind == "progress_2":
        return max(0.0, min(1.0, float(sim.get("progress_2", 0.0))))
    if bind.startswith("lane_"):
        try:
            lane_idx = int(bind.split("_", 1)[1])
        except ValueError:
            lane_idx = 0
        base = float(sim.get("progress", 0.68))
        if lane_idx == 1 and float(sim.get("progress_2", 0.0)) > 0.0:
            return max(0.0, min(1.0, float(sim.get("progress_2", 0.0))))
        # Stagger multi-lane demo ratios so matrix previews look vividly alive
        stagger = [0.0, -0.22, 0.14, -0.34, 0.08, -0.15, 0.20]
        delta = stagger[lane_idx % len(stagger)]
        return max(0.15, min(0.96, base + delta))
    if bind == "energy":
        return max(0.0, min(1.0, float(sim.get("energy", 0.0))))
    if bind == "fluid":
        return max(0.0, min(1.0, float(sim.get("fluid", 0.0))))
    if bind == "burn":
        return max(0.0, min(1.0, float(sim.get("burn", 0.0))))
    if bind == "altitude_y":
        return max(0.0, min(1.0, float(sim.get("altitude_y", 64)) / 320.0))
    return max(0.0, min(1.0, float(sim.get("progress", 0.0))))


def render_live_preview(blueprint: Dict[str, Any]) -> Image.Image:
    """
    渲染带实时动态遥测态（点亮能量柱、流体波纹、工艺进度、波形、状态灯与读数）的高颜值展示预览图。
    注意：游戏内 256x256 贴图仍使用静态底图 render_machine_texture(canvas_256=True)。
    """
    import math

    img = render_machine_texture(blueprint, canvas_256=False)
    draw = ImageDraw.Draw(img, "RGBA")
    meta = blueprint["meta"]
    theme = get_theme(meta.get("theme", "e1_industrial"))
    pal = theme["palette"]
    sim = blueprint.get("simulation") or {"status": "active", "progress": 0.65, "energy": 0.78}

    accent_p = hex_to_rgba(pal["accent_primary"])
    accent_s = hex_to_rgba(pal["accent_secondary"])
    border_dim = hex_to_rgba(pal["border_dim"])

    for wg in blueprint.get("widgets", []):
        wt = wg.get("type")
        x, y = int(wg.get("x", 0)), int(wg.get("y", 0))
        w, h = int(wg.get("w", 18)), int(wg.get("h", 18))
        ratio = _sim_ratio(str(wg.get("bind", "progress")), sim)

        if wt == "energy_bar":
            seg_h, gap = 3, 1
            inner_top, inner_bot = y + 2, y + h - 2
            inner_h = max(1, inner_bot - inner_top)
            fill_top = inner_bot - round(inner_h * ratio)
            sy = inner_bot - seg_h
            while sy >= inner_top:
                if sy + seg_h > fill_top:
                    norm = 1.0 - (sy - inner_top) / inner_h
                    c_hex = pal["energy_low"] if norm < 0.25 else (pal["energy_mid"] if norm < 0.78 else pal["energy_high"])
                    draw.rectangle([x + 2, sy, x + w - 3, sy + seg_h - 1], fill=hex_to_rgba(c_hex))
                sy -= seg_h + gap
            if ratio > 0.01:
                cy = max(inner_top, min(inner_bot - 1, fill_top))
                draw.line([(x + 1, cy), (x + w - 2, cy)], fill=accent_s)

        elif wt == "fluid_tank" and ratio > 0.01:
            inner_w, inner_h = max(1, w - 4), max(1, h - 4)
            fill_h = max(2, round(inner_h * ratio))
            base_bot = y + h - 2
            surf_y = base_bot - fill_h
            draw.rectangle([x + 2, surf_y, x + w - 3, base_bot - 1], fill=hex_to_rgba(pal["fluid_primary"], 210))
            for dx in range(inner_w):
                dy = round(math.sin(dx * 0.65))
                py = max(y + 2, min(base_bot - 1, surf_y + dy))
                img.putpixel((x + 2 + dx, py), hex_to_rgba(pal["fluid_secondary"]))

        elif wt == "progress":
            style = wg.get("style", "chevron_arrow")
            if style == "vertical_flow":
                mid_x = x + w // 2
                fill_h = round(max(1, h - 2) * ratio)
                if fill_h > 0:
                    draw.rectangle([mid_x - 2, y + 1, mid_x + 1, y + fill_h], fill=accent_p)
                    tip_y = min(y + h - 2, y + 1 + fill_h - 1)
                    draw.rectangle([mid_x - 3, tip_y, mid_x + 2, tip_y], fill=accent_s)
            else:
                fill_w = round((w - 4) * ratio)
                mid_y = y + h // 2
                if fill_w > 0:
                    draw.rectangle([x + 2, y + h - 4, x + 1 + fill_w, y + h - 3], fill=accent_p)
                if style == "crusher_jaws":
                    for tx in range(x + 6, x + w - 8, 8):
                        draw.rectangle([tx, y + 4, tx + 3, y + 6], fill=accent_p)
                        draw.rectangle([tx + 3, y + h - 8, tx + 6, y + h - 6], fill=accent_s)
                elif style == "press_piston":
                    stroke = round(ratio * max(1, (h // 2) - 4))
                    draw.rectangle([x + 4, y + 2, x + w - 5, y + 3 + stroke], fill=accent_p)
                    draw.rectangle([x + 4, y + h - 4 - stroke, x + w - 5, y + h - 3], fill=accent_s)
                elif style == "gear_mesh":
                    for gx in range(x + 5, x + w - 5, 6):
                        draw.rectangle([gx, mid_y - 3, gx + 2, mid_y - 1], fill=accent_p)
                        draw.rectangle([gx + 2, mid_y + 1, gx + 4, mid_y + 2], fill=accent_s)
                elif style == "coil_wind":
                    turns = max(3, (w - 8) // 4)
                    active = round(turns * ratio)
                    start_x = x + max(3, (w - (turns * 4 - 2)) // 2)
                    for i in range(turns):
                        col = accent_p if i < active else border_dim
                        draw.rectangle([start_x + i * 4, y + 3, start_x + i * 4 + 1, y + h - 5], fill=col)
                elif style == "furnace_heat":
                    bars = max(4, (w - 6) // 5)
                    lit = round(bars * ratio)
                    start_x = x + max(3, (w - (bars * 5 - 2)) // 2)
                    for i in range(bars):
                        col = (hex_to_rgba(pal["energy_high"]) if i > bars * 0.7 else accent_p) if i < lit else border_dim
                        draw.rectangle([start_x + i * 5, y + 3, start_x + i * 5 + 2, y + h - 6], fill=col)
                elif style == "alloy_merge":
                    if fill_w > 0:
                        draw.rectangle([x + 2, mid_y - 1, x + 1 + fill_w, mid_y], fill=accent_p)
                    px = x + 2 + round(0.6 * max(1, w - 8))
                    draw.rectangle([px, mid_y - 2, min(x + w - 3, px + 4), mid_y + 1], fill=accent_s)
                else:
                    count = max(1, (w - 6) // 6)
                    start_x = x + max(3, (w - (count * 6 - 2)) // 2)
                    for i in range(count):
                        cx = start_x + i * 6
                        col = accent_s if i == round(count * ratio) else (accent_p if (i / count) < ratio else border_dim)
                        draw.rectangle([cx, mid_y - 3, cx + 1, mid_y - 2], fill=col)
                        draw.rectangle([cx + 2, mid_y - 1, cx + 3, mid_y], fill=col)
                        draw.rectangle([cx, mid_y + 1, cx + 1, mid_y + 2], fill=col)

        elif wt == "waveform":
            inner_w = w - 4
            if inner_w > 4:
                mid_y = y + h // 2
                min_y, max_y = y + 2, y + h - 3
                max_amp = max(2, (h // 2) - 3)
                amp = max(0.15, ratio) * max_amp
                mode = wg.get("mode", "electric")
                head_dx = round(inner_w * 0.72)
                gap_w = max(3, inner_w // 10)
                trace_span = max(1, inner_w - gap_w)

                def _sample_scope(col: int, cyc: int) -> float:
                    if mode == "wind":
                        ph = (cyc % 17) * 0.9
                        return math.sin(col * 0.16 + ph) * 0.55 + math.sin(col * 0.37 - ph * 0.7) * 0.32 + math.cos(col * 0.08 + ph * 1.3) * 0.13
                    if mode == "mechanical":
                        u = ((col + (cyc * 2) % 16) % 16) / 16.0
                        if u < 0.25:
                            return 0.82
                        if u < 0.42:
                            return -0.38
                        if u < 0.55:
                            return 0.18
                        return 0.0
                    u = ((col + (cyc * 3) % 22) % 22) / 22.0
                    gain = 0.86 + 0.14 * math.sin(cyc * 1.7)
                    if u < 0.26 or u > 0.70:
                        raw = 0.0
                    elif u < 0.34:
                        raw = -0.24 * math.sin(((u - 0.26) / 0.08) * math.pi)
                    elif u < 0.45:
                        raw = math.sin(((u - 0.34) / 0.11) * math.pi)
                    elif u < 0.55:
                        raw = -0.62 * math.sin(((u - 0.45) / 0.10) * math.pi)
                    else:
                        raw = 0.26 * math.sin(((u - 0.55) / 0.15) * math.pi)
                    return raw * gain

                scope_ov = Image.new("RGBA", img.size, (0, 0, 0, 0))
                sdraw = ImageDraw.Draw(scope_ov)
                has_prev = False
                prev_y = mid_y
                head_y = mid_y
                for i in range(inner_w):
                    age = (head_dx - i + inner_w) % inner_w
                    if age >= trace_span:
                        has_prev = False
                        continue
                    col_cyc = 3 if i <= head_dx else 2
                    py = max(min_y, min(max_y, mid_y - round(_sample_scope(i, col_cyc) * amp)))
                    if i == head_dx:
                        head_y = py
                    decay = 1.0 - (age / trace_span)
                    alpha = int(round((0.22 + 0.78 * decay * decay) * 255))
                    col_rgba = hex_to_rgba(pal["accent_primary"], alpha)
                    seg_top = min(prev_y, py) if (has_prev and i != head_dx + 1) else py
                    seg_bot = max(prev_y, py) if (has_prev and i != head_dx + 1) else py
                    sdraw.line([(x + 2 + i, seg_top), (x + 2 + i, seg_bot)], fill=col_rgba)
                    prev_y = py
                    has_prev = True

                hx = x + 2 + head_dx
                sdraw.line([(hx, min_y), (hx, max_y)], fill=hex_to_rgba(pal["accent_secondary"], 42))
                sdraw.rectangle([max(x + 2, hx - 1), max(min_y, head_y - 1), min(x + w - 3, hx + 1), min(max_y, head_y + 1)], fill=hex_to_rgba(pal["accent_secondary"], 140))
                scope_ov.putpixel((hx, head_y), (255, 255, 255, 255))
                img = Image.alpha_composite(img, scope_ov)
                draw = ImageDraw.Draw(img)

        elif wt == "status_beacon":
            draw.rectangle([x + 2, y + 2, x + 6, y + h - 3], fill=accent_p)
            draw.rectangle([x + 3, y + 3, x + 4, y + 4], fill=(255, 255, 255, 235))
            draw.rectangle([x + 9, y + 3, x + w - 3, y + h - 4], fill=accent_p)

        elif wt == "telemetry_text":
            txt = _format_sim_telemetry(wg.get("format", ""), sim)
            tone = wg.get("tone", "primary")
            col_hex = {
                "accent": pal["accent_primary"],
                "muted": pal["text_secondary"],
                "warn": pal["status_warn"],
            }.get(tone, pal["text_primary"])
            tw = max(0, len(txt) * 4 - 1)
            align = wg.get("align", "left")
            tx = x + (w - tw) // 2 if align == "center" else (x + w - tw if align == "right" else x)
            draw_pixel_text(img, tx, y + 1, txt, hex_to_rgba(col_hex))

    return img


def save_machine_assets(
    blueprint: Dict[str, Any],
    textures_dir: Path,
    previews_dir: Path | None = None,
) -> Dict[str, str]:
    """Generate and write machine 256x256 PNG texture and optional 3x live-state preview PNG."""
    machine_id = blueprint["meta"]["id"]
    textures_dir.mkdir(parents=True, exist_ok=True)
    tex_path = textures_dir / f"{machine_id}.png"

    tex_256 = render_machine_texture(blueprint, canvas_256=True)
    tex_256.save(tex_path, format="PNG")

    result = {"texture": str(tex_path)}

    if previews_dir is not None:
        previews_dir.mkdir(parents=True, exist_ok=True)
        w = int(blueprint["meta"].get("width", 210))
        h = int(blueprint["meta"].get("height", 184))
        live = render_live_preview(blueprint)
        preview_3x = live.resize((w * 3, h * 3), resample=Image.Resampling.NEAREST)
        prev_path = previews_dir / f"{machine_id}_preview.png"
        preview_3x.save(prev_path, format="PNG")
        result["preview"] = str(prev_path)

    return result
