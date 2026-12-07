#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Minecraft 1.21.1 全原版系统 UI（按钮/滑块/复选框/输入框/标签页/滚动条）、
3D 深空双界全景背景、副标 edition.png（保留 MINECRAFT 主字标）、菜单暗钛底纹、
HUD 经验条/准星/副手槽与全游戏按钮科技点击音效覆写生成器。
严格遵循字体合规硬红线：仅使用开源免费可商用字体（思源黑体 / 得意黑 / Noto Sans SC）。
"""

from __future__ import annotations
import json
import math
import os
import random
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parents[1]
MC_ASSETS = ROOT / "src" / "main" / "resources" / "assets" / "minecraft"

# UEG 统一深空暗钛 × 电弧青色板
BG_DARK = (11, 17, 25, 255)
BG_BTN = (17, 26, 38, 245)
BG_BTN_HI = (23, 42, 60, 252)
BG_BTN_DIS = (15, 19, 24, 210)
BORDER_DIM = (42, 62, 84, 255)
BORDER_MID = (64, 98, 128, 255)
BORDER_DIS = (34, 42, 50, 220)
CYAN = (46, 212, 255, 255)
CYAN_BRIGHT = (165, 244, 255, 255)
CYAN_DIM = (26, 118, 152, 255)
GREEN_OK = (84, 242, 162, 255)


def save_png(path: Path, img: Image.Image):
    path.parent.mkdir(parents=True, exist_ok=True)
    img.save(path, format="PNG")


def write_json(path: Path, obj):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def find_open_source_font(size: int) -> ImageFont.FreeTypeFont:
    candidates = [
        r"C:\Windows\Fonts\SourceHanSansSC-Bold.otf",
        r"C:\Windows\Fonts\SourceHanSansSC-Medium.otf",
        r"C:\Windows\Fonts\SourceHanSansSC-Regular-2.otf",
        r"C:\Windows\Fonts\NotoSansSC-VF.ttf",
        r"C:\Windows\Fonts\SmileySans-Oblique.ttf",
        os.path.expanduser(r"~\AppData\Local\Microsoft\Windows\Fonts\SourceHanSansSC-Regular-2.otf"),
        os.path.expanduser(r"~\AppData\Local\Microsoft\Windows\Fonts\SmileySans-Oblique.ttf"),
    ]
    for c in candidates:
        if Path(c).exists():
            return ImageFont.truetype(c, size)
    return ImageFont.load_default()


# ==============================================================================
# 1. 全系统控件 Sprites (widget/*) + 精确 Minecraft 1.21.1 nine_slice .mcmeta
# ==============================================================================
def make_button_sprite(state: str) -> Image.Image:
    w, h = 200, 20
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    if state == "disabled":
        d.rectangle((0, 0, w - 1, h - 1), fill=BG_BTN_DIS, outline=BORDER_DIS)
        d.line((2, 1, w - 3, 1), fill=(44, 52, 62, 200))
        return img

    hi = (state == "highlighted")
    bg = BG_BTN_HI if hi else BG_BTN
    border = CYAN if hi else BORDER_MID
    d.rectangle((0, 0, w - 1, h - 1), fill=bg, outline=border)
    # 内层微暗凹线 + 顶底渐变扫描光泽
    d.rectangle((1, 1, w - 2, h - 2), outline=(88, 178, 212, 180) if hi else (24, 38, 54, 255))
    if hi:
        d.rectangle((2, 2, w - 3, 5), fill=(46, 212, 255, 38))
        d.line((2, 1, w - 3, 1), fill=CYAN_BRIGHT)
    else:
        d.line((2, 1, w - 3, 1), fill=(76, 118, 148, 255))
    # 左右战术发光端条（严格留在 border=3 范围内，九宫格拉伸永不变形！）
    bar_col = CYAN_BRIGHT if hi else CYAN_DIM
    d.rectangle((1, 4, 2, h - 5), fill=bar_col)
    d.rectangle((w - 3, 4, w - 2, h - 5), fill=bar_col)
    # 四角瞄准高亮像素
    corner_col = CYAN_BRIGHT if hi else CYAN
    for cx, cy in ((0, 0), (w - 1, 0), (0, h - 1), (w - 1, h - 1)):
        img.putpixel((cx, cy), corner_col)
    return img


def generate_widgets():
    wdir = MC_ASSETS / "textures" / "gui" / "sprites" / "widget"

    # 1) Buttons (200x20, nine_slice border=3)
    btn_meta = {"gui": {"scaling": {"type": "nine_slice", "width": 200, "height": 20, "border": 3}}}
    for name, st in (("button", "normal"), ("button_highlighted", "highlighted"), ("button_disabled", "disabled")):
        save_png(wdir / f"{name}.png", make_button_sprite(st))
        write_json(wdir / f"{name}.png.mcmeta", btn_meta)

    # 2) Sliders (200x20, border=1) + Slider Handles (8x20, border 2/2/2/3)
    slider_meta = {"gui": {"scaling": {"type": "nine_slice", "width": 200, "height": 20, "border": 1}}}
    for name, hi in (("slider", False), ("slider_highlighted", True)):
        im = Image.new("RGBA", (200, 20), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        d.rectangle((0, 0, 199, 19), fill=(10, 15, 22, 235), outline=CYAN if hi else BORDER_DIM)
        # 刻度线
        for tx in range(8, 196, 8):
            d.line((tx, 14, tx, 17), fill=CYAN_DIM if hi else (32, 48, 66, 200))
        d.line((2, 9, 197, 9), fill=(26, 44, 62, 255))
        save_png(wdir / f"{name}.png", im)
        write_json(wdir / f"{name}.png.mcmeta", slider_meta)

    handle_meta = {"gui": {"scaling": {"type": "nine_slice", "width": 8, "height": 20, "border": {"left": 2, "top": 2, "right": 2, "bottom": 3}}}}
    for name, hi in (("slider_handle", False), ("slider_handle_highlighted", True)):
        im = Image.new("RGBA", (8, 20), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        d.rectangle((0, 0, 7, 19), fill=BG_BTN_HI if hi else (28, 44, 62, 255), outline=CYAN_BRIGHT if hi else CYAN)
        d.rectangle((2, 4, 5, 15), fill=CYAN_BRIGHT if hi else CYAN)
        save_png(wdir / f"{name}.png", im)
        write_json(wdir / f"{name}.png.mcmeta", handle_meta)

    # 3) Checkboxes (20x20)
    for name, sel, hi in (
        ("checkbox", False, False),
        ("checkbox_highlighted", False, True),
        ("checkbox_selected", True, False),
        ("checkbox_selected_highlighted", True, True),
    ):
        im = Image.new("RGBA", (20, 20), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        d.rectangle((1, 1, 18, 18), fill=BG_BTN_HI if hi else BG_DARK, outline=CYAN_BRIGHT if hi else BORDER_MID)
        if sel:
            d.rectangle((4, 4, 15, 15), fill=(18, 64, 58, 255), outline=GREEN_OK)
            d.line((6, 10, 9, 13), fill=GREEN_OK, width=2)
            d.line((9, 13, 14, 6), fill=GREEN_OK, width=2)
        save_png(wdir / f"{name}.png", im)

    # 4) Text fields (200x20, border=1)
    tf_meta = {"gui": {"scaling": {"type": "nine_slice", "width": 200, "height": 20, "border": 1}}}
    for name, hi in (("text_field", False), ("text_field_highlighted", True)):
        im = Image.new("RGBA", (200, 20), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        d.rectangle((0, 0, 199, 19), fill=(8, 13, 20, 245), outline=CYAN if hi else BORDER_MID)
        if hi:
            d.line((1, 18, 198, 18), fill=CYAN_BRIGHT)
        save_png(wdir / f"{name}.png", im)
        write_json(wdir / f"{name}.png.mcmeta", tf_meta)

    # 5) Tabs (130x24)
    tab_meta = {"gui": {"scaling": {"type": "nine_slice", "width": 130, "height": 24, "border": {"left": 2, "top": 2, "right": 2, "bottom": 0}}}}
    for name, sel, hi in (
        ("tab", False, False),
        ("tab_highlighted", False, True),
        ("tab_selected", True, False),
        ("tab_selected_highlighted", True, True),
    ):
        im = Image.new("RGBA", (130, 24), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        bg = (22, 36, 52, 250) if sel else (13, 20, 30, 220)
        bdr = CYAN if (sel or hi) else BORDER_DIM
        d.rectangle((0, 0, 129, 23), fill=bg, outline=bdr)
        if sel:
            d.rectangle((2, 0, 127, 2), fill=CYAN_BRIGHT if hi else CYAN)
        save_png(wdir / f"{name}.png", im)
        write_json(wdir / f"{name}.png.mcmeta", tab_meta)

    # 6) Scroller (6x32, border=1)
    scr_meta = {"gui": {"scaling": {"type": "nine_slice", "width": 6, "height": 32, "border": 1}}}
    sb = Image.new("RGBA", (6, 32), (10, 15, 22, 220))
    ImageDraw.Draw(sb).rectangle((0, 0, 5, 31), outline=BORDER_DIM)
    save_png(wdir / "scroller_background.png", sb)
    write_json(wdir / "scroller_background.png.mcmeta", scr_meta)

    sc = Image.new("RGBA", (6, 32), (24, 52, 74, 255))
    sd = ImageDraw.Draw(sc)
    sd.rectangle((0, 0, 5, 31), outline=CYAN)
    sd.rectangle((2, 3, 3, 28), fill=CYAN_BRIGHT)
    save_png(wdir / "scroller.png", sc)
    write_json(wdir / "scroller.png.mcmeta", scr_meta)
    print("[v5.4.1] All vanilla widget sprites & nine_slice .mcmeta generated")


# ==============================================================================
# 2. 菜单暗钛底纹 + 发光激光分割线 + HUD 经验条/准星/副手槽 + 按钮音效覆写
# ==============================================================================
def generate_menu_backgrounds_and_hud():
    gdir = MC_ASSETS / "textures" / "gui"
    hdir = gdir / "sprites" / "hud"

    # 菜单暗钛微网格底纹 (32x32)
    for name, base_rgb, alpha in (
        ("menu_background.png", (10, 16, 24), 255),
        ("inworld_menu_background.png", (9, 14, 21), 225),
        ("menu_list_background.png", (7, 11, 17), 255),
        ("inworld_menu_list_background.png", (7, 11, 17), 210),
    ):
        im = Image.new("RGBA", (32, 32), (*base_rgb, alpha))
        d = ImageDraw.Draw(im)
        grid = (base_rgb[0] + 9, base_rgb[1] + 15, base_rgb[2] + 22, alpha)
        d.line((0, 0, 31, 0), fill=grid)
        d.line((0, 0, 0, 31), fill=grid)
        d.point((16, 16), fill=(32, 92, 120, min(255, alpha)))
        save_png(gdir / name, im)

    # 顶/底电弧青发光激光分割线 (32x2)
    for name in ("header_separator.png", "footer_separator.png", "inworld_header_separator.png", "inworld_footer_separator.png"):
        im = Image.new("RGBA", (32, 2), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        d.line((0, 0, 31, 0), fill=(46, 212, 255, 210))
        d.line((0, 1, 31, 1), fill=(16, 56, 78, 190))
        save_png(gdir / name, im)

    # HUD 经验条 (182x5)
    xp_bg = Image.new("RGBA", (182, 5), (9, 15, 22, 225))
    ImageDraw.Draw(xp_bg).rectangle((0, 0, 181, 4), outline=(36, 58, 78, 240))
    for x in range(10, 180, 10):
        ImageDraw.Draw(xp_bg).line((x, 1, x, 3), fill=(22, 36, 50, 230))
    save_png(hdir / "experience_bar_background.png", xp_bg)

    xp_fg = Image.new("RGBA", (182, 5), (0, 0, 0, 0))
    xd = ImageDraw.Draw(xp_fg)
    xd.rectangle((1, 1, 180, 3), fill=(46, 212, 255, 255))
    xd.line((1, 1, 180, 1), fill=(170, 246, 255, 255))
    for x in range(10, 180, 10):
        xd.line((x, 1, x, 3), fill=(18, 96, 130, 220))
    save_png(hdir / "experience_bar_progress.png", xp_fg)

    # HUD 精简战术准星 (15x15)
    ch = Image.new("RGBA", (15, 15), (0, 0, 0, 0))
    cd = ImageDraw.Draw(ch)
    col = (180, 248, 255, 235)
    cd.point((7, 7), fill=(255, 255, 255, 255))
    cd.line((7, 2, 7, 5), fill=col)
    cd.line((7, 9, 7, 12), fill=col)
    cd.line((2, 7, 5, 7), fill=col)
    cd.line((9, 7, 12, 7), fill=col)
    save_png(hdir / "crosshair.png", ch)

    # HUD 副手槽 (29x24)
    for name, sx in (("hotbar_offhand_left.png", 1), ("hotbar_offhand_right.png", 6)):
        oh = Image.new("RGBA", (29, 24), (0, 0, 0, 0))
        od = ImageDraw.Draw(oh)
        od.rectangle((sx, 1, sx + 21, 22), fill=(11, 17, 25, 232), outline=(44, 68, 92, 255))
        od.line((sx + 2, 1, sx + 19, 1), fill=(46, 212, 255, 200))
        od.rectangle((sx + 2, 3, sx + 19, 20), fill=(14, 21, 31, 220), outline=(34, 50, 68, 255))
        save_png(hdir / name, oh)

    # 全游戏原版按钮点击声覆写为 UEG 科技微动声
    write_json(
        MC_ASSETS / "sounds.json",
        {
            "ui.button.click": {
                "replace": True,
                "sounds": ["annihilation:ui_click_blip"],
            }
        },
    )
    print("[v5.4.1] Menu backgrounds, separators, HUD extras & ui.button.click override generated")


# ==============================================================================
# 3. 保留 MINECRAFT 主字标，重绘金属科幻副标 edition.png (512x64)
# ==============================================================================
def generate_edition_banner():
    w, h = 512, 64
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    # 深空暗钛切角铭牌底条
    d.rectangle((26, 10, w - 27, h - 11), fill=(10, 17, 26, 225), outline=(46, 212, 255, 235), width=2)
    d.rectangle((32, 10, w - 33, 13), fill=(140, 240, 255, 255))
    d.rectangle((30, 18, 36, h - 19), fill=(46, 212, 255, 255))
    d.rectangle((w - 37, 18, w - 31, h - 19), fill=(180, 118, 255, 255))

    font = find_open_source_font(26)
    text = "UEG // 湮灭物质 × 以太纪元"
    bbox = d.textbbox((0, 0), text, font=font)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    tx = (w - tw) // 2 - bbox[0]
    ty = (h - th) // 2 - bbox[1] - 1
    # 轻微外发光 + 高清白青实字
    glow = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    ImageDraw.Draw(glow).text((tx, ty), text, font=font, fill=(46, 212, 255, 190))
    glow = glow.filter(ImageFilter.GaussianBlur(radius=3))
    img = Image.alpha_composite(img, glow)
    d2 = ImageDraw.Draw(img)
    d2.text((tx + 1, ty + 1), text, font=font, fill=(6, 14, 24, 240))
    d2.text((tx, ty), text, font=font, fill=(224, 248, 255, 255))

    save_png(MC_ASSETS / "textures" / "gui" / "title" / "edition.png", img)
    print("[v5.4.1] edition.png (UEG // 湮灭物质 × 以太纪元) generated (minecraft.png untouched)")


# ==============================================================================
# 4. 无缝 6 面 3D 球面投影深空双界沙漏星环全景图 (panorama_0..5.png, 256x256->512x512)
# ==============================================================================
def generate_deep_space_panorama():
    # 使用 numpy 高速矢量化球面投影，保证 6 面立方体贴图 100% 无接缝！
    import numpy as np

    size = 512
    tdir = MC_ASSETS / "textures" / "gui" / "title" / "background"

    # 预生成 900 颗 3D 单位球星辰
    rng = random.Random(20500541)
    stars = []
    for _ in range(900):
        z = rng.uniform(-1.0, 1.0)
        phi = rng.uniform(0.0, 2.0 * math.pi)
        r_xy = math.sqrt(max(0.0, 1.0 - z * z))
        sx, sy, sz = r_xy * math.cos(phi), z, r_xy * math.sin(phi)
        bright = rng.uniform(0.45, 1.0) ** 1.6
        tint = rng.choice([(220, 245, 255), (150, 225, 255), (255, 232, 185), (195, 165, 255)])
        stars.append((sx, sy, sz, bright, tint))

    u = np.linspace(-1.0, 1.0, size, dtype=np.float32)
    v = np.linspace(-1.0, 1.0, size, dtype=np.float32)
    uu, vv = np.meshgrid(u, v)

    # Minecraft 1.21.1 cubemap 面方向映射：0:+Z, 1:+X, 2:-Z, 3:-X, 4:+Y(top), 5:-Y(bottom)
    face_dirs = [
        (uu, -vv, np.ones_like(uu)),      # 0 front
        (np.ones_like(uu), -vv, -uu),     # 1 right
        (-uu, -vv, -np.ones_like(uu)),    # 2 back
        (-np.ones_like(uu), -vv, uu),     # 3 left
        (uu, np.ones_like(uu), vv),       # 4 top
        (uu, -np.ones_like(uu), -vv),     # 5 bottom
    ]

    for face_idx, (dx, dy, dz) in enumerate(face_dirs):
        norm = np.sqrt(dx * dx + dy * dy + dz * dz)
        nx, ny, nz = dx / norm, dy / norm, dz / norm

        # 深空基底渐变（星钢靛蓝 #101628 -> 深渊黑 #050811）
        horizon = np.exp(-np.abs(ny) * 3.8)
        r = 6.0 + 18.0 * horizon
        g = 11.0 + 30.0 * horizon
        b = 22.0 + 52.0 * horizon

        # 倾斜银河 / 以太极光带（穿过天球，无缝衔接 6 面）
        band = ny * 0.82 + nx * 0.42 - nz * 0.38
        wave = 0.14 * np.sin(nx * 5.0 + nz * 4.0) + 0.08 * np.cos(nx * 9.0 - nz * 7.0)
        aurora = np.exp(-((band - wave) ** 2) / 0.045)
        aurora2 = np.exp(-((band + 0.18 + wave * 0.6) ** 2) / 0.08)

        # 以太星钢靛蓝 + 电弧青极光 + 微弱紫曜星云
        r += aurora * 54.0 + aurora2 * 78.0
        g += aurora * 145.0 + aurora2 * 52.0
        b += aurora * 205.0 + aurora2 * 145.0

        # 远方双界沙漏巨构星环（位于方向 [0.35, 0.18, 0.92] 附近的双环光晕）
        dot_core = np.clip(nx * 0.35 + ny * 0.18 + nz * 0.919, -1.0, 1.0)
        ang_dist = np.arccos(dot_core)
        ring1 = np.exp(-((ang_dist - 0.32) ** 2) / 0.00055)
        ring2 = np.exp(-((ang_dist - 0.48) ** 2) / 0.00095)
        core_glow = np.exp(-(ang_dist ** 2) / 0.018)
        r += core_glow * 70.0 + ring1 * 120.0 + ring2 * 165.0
        g += core_glow * 165.0 + ring1 * 235.0 + ring2 * 110.0
        b += core_glow * 255.0 + ring1 * 255.0 + ring2 * 255.0

        # 微弱 UEG 经纬轨道测绘网格
        lon = np.arctan2(nz, nx)
        lat = np.arcsin(np.clip(ny, -1.0, 1.0))
        grid_lon = np.exp(-((np.sin(lon * 6.0)) ** 2) / 0.0012) * horizon
        grid_lat = np.exp(-((np.sin(lat * 6.0)) ** 2) / 0.0012) * 0.6
        grid_mask = np.maximum(grid_lon, grid_lat) * 0.25
        r += grid_mask * 36.0
        g += grid_mask * 170.0
        b += grid_mask * 225.0

        rgb = np.stack([np.clip(r, 0, 255), np.clip(g, 0, 255), np.clip(b, 0, 255)], axis=-1).astype(np.uint8)
        im = Image.fromarray(rgb, mode="RGB")
        draw = ImageDraw.Draw(im)

        # 将 3D 球面星辰精确投影到当前立方体面
        for sx, sy, sz, br, tint in stars:
            proj = None
            if face_idx == 0 and sz > 0.25:
                proj = (sx / sz, -sy / sz)
            elif face_idx == 1 and sx > 0.25:
                proj = (-sz / sx, -sy / sx)
            elif face_idx == 2 and sz < -0.25:
                proj = (-sx / -sz, -sy / -sz)
            elif face_idx == 3 and sx < -0.25:
                proj = (sz / -sx, -sy / -sx)
            elif face_idx == 4 and sy > 0.25:
                proj = (sx / sy, sz / sy)
            elif face_idx == 5 and sy < -0.25:
                proj = (sx / -sy, -sz / -sy)
            if proj is not None and -1.0 <= proj[0] <= 1.0 and -1.0 <= proj[1] <= 1.0:
                px = int((proj[0] + 1.0) * 0.5 * (size - 1))
                py = int((proj[1] + 1.0) * 0.5 * (size - 1))
                c = tuple(int(min(255, ch * br)) for ch in tint)
                if br > 0.72:
                    draw.rectangle((px - 1, py - 1, px + 1, py + 1), fill=c)
                else:
                    im.putpixel((px, py), c)

        save_png(tdir / f"panorama_{face_idx}.png", im)

    # 轻微暗角覆盖层 panorama_overlay.png (16x16)
    ov = Image.new("RGBA", (16, 16), (4, 8, 16, 36))
    save_png(tdir / "panorama_overlay.png", ov)
    print("[v5.4.1] 6-face seamless 512x512 deep-space Aether panorama generated")


def main():
    generate_widgets()
    generate_menu_backgrounds_and_hud()
    generate_edition_banner()
    generate_deep_space_panorama()
    print("[v5.4.1] Full vanilla system UEG UI assets completed!")


if __name__ == "__main__":
    main()
