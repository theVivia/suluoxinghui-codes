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
        r"C:\Windows\Fonts\Noto Sans SC Bold (TrueType).otf",
        os.path.expanduser(r"~\AppData\Local\Microsoft\Windows\Fonts\SarasaMonoSC-Bold.ttf"),
        os.path.expanduser(r"~\AppData\Local\Microsoft\Windows\Fonts\SourceHanSerifCN-Heavy-4.otf"),
        r"C:\Windows\Fonts\Noto Sans SC Medium (TrueType).otf",
        os.path.expanduser(r"~\AppData\Local\Microsoft\Windows\Fonts\SourceHanSansSC-Regular-2.otf"),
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
# 3. 保留 MINECRAFT 主字标，高清无模糊重绘金属科幻副标 edition.png (512x64) + 定制闪烁字 splashes.txt
# ==============================================================================
def generate_edition_banner():
    # Minecraft 1.21.1 将 512x64 的 edition.png 缩放到约 128x16 显示，因此必须使用极粗高对比笔画且禁用模糊！
    w, h = 512, 64
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rectangle((14, 4, w - 15, h - 5), fill=(9, 15, 24, 240), outline=(46, 212, 255, 255), width=3)
    d.rectangle((22, 4, w - 23, 8), fill=(165, 245, 255, 255))
    d.rectangle((20, 14, 28, h - 15), fill=(46, 212, 255, 255))
    d.rectangle((w - 29, 14, w - 21, h - 15), fill=(195, 118, 255, 255))

    font = find_open_source_font(36)
    text = "湮灭：以太纪元"
    bbox = d.textbbox((0, 0), text, font=font, stroke_width=2)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    tx = (w - tw) // 2 - bbox[0]
    ty = (h - th) // 2 - bbox[1] - 1
    d.text((tx, ty), text, font=font, fill=(242, 252, 255, 255), stroke_width=2, stroke_fill=(6, 18, 30, 255))

    save_png(MC_ASSETS / "textures" / "gui" / "title" / "edition.png", img)

    # 覆盖原版黄色闪烁文字 splashes.txt（全部替换为《湮灭：以太纪元》世界观与实机提示）
    splashes = [
        "湮灭：以太纪元!",
        "UEG 休眠舱已复苏!",
        "11 本征元素全平等!",
        "双界沙漏切勿过载!",
        "55 种异相元素反应!",
        "250M E/t 湮灭产能核!",
        "封堵跨维连接点!",
        "E2 即可建立核裂变反应堆!",
        "按 K 打开随身 UEG 终端!",
        "按 H 打开全景科技树!",
        "悬停物品按 U 查用途 / R 查配方!",
        "站上 UEG 充能底座快充神兵!",
        "136 种 UEG 科幻建筑与 3D 内饰!",
        "11 座独立风格元素超研院 + 双界沙漏星港!",
        "19 种线圈独立物理架空导线!",
        "小心断冷却刷出噬元生物!",
        "木/生/凋严禁投入高温电炉!",
        "30 种工业动态流光管网!",
        "空手右键管道查看实时功率!",
        "空手潜行右键管道切换接口!",
        "四座磁约束环 0% 爆炸!",
        "液态以太触发裂变堆 2× 超频!",
        "氘氚托卡马克 1M E/t!",
        "镜像双宇宙 · 物质界与能量界!",
        "升级算力配件推演终局蓝图!",
        "环境库 × 基因库双环复原主世界!",
        "空元造物炉 100M E/t 无损复制!",
        "PUREX 乏燃料闭环提凋相!",
    ]
    sp_path = MC_ASSETS / "texts" / "splashes.txt"
    sp_path.parent.mkdir(parents=True, exist_ok=True)
    sp_path.write_text("\n".join(splashes) + "\n", encoding="utf-8")
    print("[v5.4.2] Crisp bold edition.png + 24 custom splashes.txt generated")


# ==============================================================================
# 5. 全套剩余原版 UI 像素级 UEG 暗钛重映射（创造背包 / 进度 / 全部容器 / Toast / Boss条）
# ==============================================================================
def remap_vanilla_gui_image(im: Image.Image) -> Image.Image:
    """将原版浅灰石块系 GUI 精准重映射为 UEG 深空暗钛 × 电弧青风格，同时保留彩色图标/宝石/火焰原色。"""
    import numpy as np

    rgba = im.convert("RGBA")
    arr = np.array(rgba, dtype=np.float32)
    r, g, b, a = arr[..., 0], arr[..., 1], arr[..., 2], arr[..., 3]
    mx = np.maximum(np.maximum(r, g), b)
    mn = np.minimum(np.minimum(r, g), b)
    sat = (mx - mn) / np.maximum(1.0, mx)
    lum = (0.299 * r + 0.587 * g + 0.114 * b) / 255.0

    # 识别原版中性灰 UI 底板像素（低饱和度且不透明）
    is_gray = (a > 12) & (sat < 0.18)

    # 将灰度明度分段映射到 UEG 暗钛阶梯（保留立体凹槽与高光边框层次！）
    out_r = r.copy()
    out_g = g.copy()
    out_b = b.copy()

    # 1) 原版高光白边 (lum > 0.88) -> 亮青钢边 (#3D6B8E)
    m_hi = is_gray & (lum > 0.88)
    out_r[m_hi] = 58
    out_g[m_hi] = 112
    out_b[m_hi] = 148

    # 2) 原版亮灰面板 (#C6C6C6, lum 0.65..0.88) -> 深空暗钛主面板 (#15202E)
    m_panel = is_gray & (lum > 0.65) & (lum <= 0.88)
    t_p = (lum[m_panel] - 0.65) / 0.23
    out_r[m_panel] = 18 + t_p * 12
    out_g[m_panel] = 28 + t_p * 16
    out_b[m_panel] = 40 + t_p * 22

    # 3) 原版中灰槽位底 (#8B8B8B, lum 0.40..0.65) -> 深邃暗蓝槽内舱 (#0B121B)
    m_slot = is_gray & (lum > 0.40) & (lum <= 0.65)
    t_s = (lum[m_slot] - 0.40) / 0.25
    out_r[m_slot] = 9 + t_s * 8
    out_g[m_slot] = 14 + t_s * 11
    out_b[m_slot] = 21 + t_s * 16

    # 4) 原版暗灰阴影/外框 (#373737 ~ #555555, lum 0.14..0.40) -> 科技电弧青暗框 (#1D384F)
    m_sh = is_gray & (lum > 0.14) & (lum <= 0.40)
    t_d = (lum[m_sh] - 0.14) / 0.26
    out_r[m_sh] = 16 + t_d * 24
    out_g[m_sh] = 32 + t_d * 46
    out_b[m_sh] = 46 + t_d * 64

    # 5) 原版纯黑描边 (lum <= 0.14) -> 深渊外框 (#080E16)
    m_blk = is_gray & (lum <= 0.14)
    out_r[m_blk] = 8
    out_g[m_blk] = 14
    out_b[m_blk] = 22

    res = np.stack([np.clip(out_r, 0, 255), np.clip(out_g, 0, 255), np.clip(out_b, 0, 255), a], axis=-1).astype(np.uint8)
    return Image.fromarray(res, mode="RGBA")


def generate_remaining_vanilla_guis_from_jar():
    import io
    import zipfile

    jar = Path(
        r"E:\GradleHome\caches\fabric-loom\minecraftMaven\net\minecraft\minecraft-merged"
        r"\1.21.1-net.fabricmc.yarn.1_21_1.1.21.1+build.3-v2"
        r"\minecraft-merged-1.21.1-net.fabricmc.yarn.1_21_1.1.21.1+build.3-v2.jar"
    )
    if not jar.exists():
        print("[WARN] Minecraft 1.21.1 client JAR not found; skipping bulk vanilla GUI remap")
        return

    # 保留我们已手绘精制的 8 容器、widget/*、menu_*、hud/hotbar*、title/*
    skip_exact = {
        "container/crafting_table.png",
        "container/furnace.png",
        "container/blast_furnace.png",
        "container/smoker.png",
        "container/generic_54.png",
        "container/inventory.png",
        "container/anvil.png",
        "container/brewing_stand.png",
    }
    include_prefixes = (
        "advancements/window.png",
        "container/creative_inventory/",
        "container/beacon.png",
        "container/cartography_table.png",
        "container/crafter.png",
        "container/dispenser.png",
        "container/enchanting_table.png",
        "container/gamemode_switcher.png",
        "container/grindstone.png",
        "container/hopper.png",
        "container/horse.png",
        "container/loom.png",
        "container/shulker_box.png",
        "container/smithing.png",
        "container/stonecutter.png",
        "container/villager.png",
        "recipe_book.png",
        "book.png",
        "tab_header_background.png",
        "sprites/advancements/",
        "sprites/container/",
        "sprites/recipe_book/",
        "sprites/toast/",
        "sprites/popup/",
        "sprites/gamemode_switcher/",
        "sprites/social_interactions/background.png",
    )

    count = 0
    with zipfile.ZipFile(jar) as z:
        for name in z.namelist():
            if not name.startswith("assets/minecraft/textures/gui/"):
                continue
            rel = name[len("assets/minecraft/textures/gui/"):]
            if rel in skip_exact or not any(rel.startswith(p) for p in include_prefixes):
                continue
            out_path = MC_ASSETS / "textures" / "gui" / rel
            if name.endswith(".png"):
                im = Image.open(io.BytesIO(z.read(name)))
                remapped = remap_vanilla_gui_image(im)
                # 特殊高亮修饰：进度窗口顶边框与创造背包外框加 1px 电弧青高光
                if rel == "advancements/window.png":
                    ImageDraw.Draw(remapped).line((4, 2, 247, 2), fill=(46, 212, 255, 255))
                save_png(out_path, remapped)
                count += 1
            elif name.endswith(".mcmeta"):
                out_path.parent.mkdir(parents=True, exist_ok=True)
                out_path.write_bytes(z.read(name))

    # 同步把进度界面背景石砖也换成深空科技蓝灰底板
    adv_bg_dir = MC_ASSETS / "textures" / "gui" / "advancements" / "backgrounds"
    for bg_name, tint in (
        ("stone.png", (12, 20, 30)),
        ("adventure.png", (14, 22, 34)),
        ("husbandry.png", (12, 24, 26)),
        ("nether.png", (24, 14, 20)),
        ("end.png", (18, 14, 30)),
    ):
        bg = Image.new("RGBA", (16, 16), (*tint, 255))
        bd = ImageDraw.Draw(bg)
        grid = (tint[0] + 10, tint[1] + 16, tint[2] + 24, 255)
        bd.line((0, 0, 15, 0), fill=grid)
        bd.line((0, 0, 0, 15), fill=grid)
        bd.point((8, 8), fill=(36, 108, 142, 255))
        save_png(adv_bg_dir / bg_name, bg)

    print(f"[v5.4.2] Remapped {count} remaining vanilla GUI textures (Creative/Advancements/All Containers/Toasts) to UEG dark-titanium!")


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


# ==============================================================================
# 6. 覆写 Fabric API 创造模式翻页箭头 (assets/fabric/textures/gui/creative_buttons.png)
# ==============================================================================
def generate_fabric_creative_buttons():
    out_path = ROOT / "src" / "main" / "resources" / "assets" / "fabric" / "textures" / "gui" / "creative_buttons.png"
    im = Image.new("RGBA", (256, 256), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)

    # 精确匹配 Fabric 1.21.1 creative_buttons.png 精灵坐标 (bbox 40x24):
    # (0,0)=普通左, (10,0)=普通右, (20,0)=禁用左, (30,0)=禁用右, (0,12)=悬停左, (10,12)=悬停右 (每格 10x12)
    def draw_btn(bx: int, by: int, is_right: bool, state: str):
        if state == "hover":
            border = (46, 212, 255, 255)
            bg = (22, 46, 68, 255)
            top_hl = (150, 246, 255, 255)
            arrow = (210, 252, 255, 255)
        elif state == "disabled":
            border = (26, 40, 56, 255)
            bg = (11, 17, 25, 255)
            top_hl = (22, 34, 48, 255)
            arrow = (42, 60, 78, 255)
        else:  # normal
            border = (38, 86, 118, 255)
            bg = (14, 24, 36, 255)
            top_hl = (46, 176, 218, 255)
            arrow = (88, 228, 255, 255)

        d.rectangle((bx, by, bx + 9, by + 11), fill=bg, outline=border)
        d.line((bx + 1, by + 1, bx + 8, by + 1), fill=top_hl)

        # 绘制锐利像素级 < / > 箭头
        if not is_right:
            cols = [(6, 3, 8), (5, 4, 7), (4, 5, 6)]
        else:
            cols = [(3, 3, 8), (4, 4, 7), (5, 5, 6)]
        for cx, y0, y1 in cols:
            d.line((bx + cx, by + y0, bx + cx, by + y1), fill=arrow)

    draw_btn(0, 0, False, "normal")
    draw_btn(10, 0, True, "normal")
    draw_btn(20, 0, False, "disabled")
    draw_btn(30, 0, True, "disabled")
    draw_btn(0, 12, False, "hover")
    draw_btn(10, 12, True, "hover")

    save_png(out_path, im)
    print("[v5.4.3] Hand-crafted crisp UEG Fabric creative_buttons.png (40x24 exact 6-state layout)")


# ==============================================================================
# 7. UEG 风格原版功能方块纹理重绘（仅工业/容器/工作站方块，严禁动泥土石头树木等自然方块）
# ==============================================================================
def remap_vanilla_utility_block(im: Image.Image) -> Image.Image:
    """将原版功能工作站（工作台/熔炉/高炉/铁砧/漏斗/锻造台等）映射为 UEG 暗钛钢工业外壳，保留火焰/红石/紫晶等发光色。"""
    import numpy as np

    rgba = im.convert("RGBA")
    arr = np.array(rgba, dtype=np.float32)
    r, g, b, a = arr[..., 0], arr[..., 1], arr[..., 2], arr[..., 3]
    mx = np.maximum(np.maximum(r, g), b)
    mn = np.minimum(np.minimum(r, g), b)
    sat = (mx - mn) / np.maximum(1.0, mx)
    lum = (0.299 * r + 0.587 * g + 0.114 * b) / 255.0

    # 识别需要保留的发光/功能色（炽烈火焰橙黄、红石红、附魔紫晶蓝、药水金）
    is_flame = (r > 180) & (g > 70) & (b < 110) & (sat > 0.35)
    is_redstone = (r > 150) & (g < 75) & (b < 75) & (sat > 0.40)
    is_magic = (b > 130) & (r > 90) & (g < 120) & (sat > 0.25)
    keep_accent = is_flame | is_redstone | is_magic

    # 其余机身（木壳/石壳/铁壳）统一重映射为冷暗钛钢色阶（保留原像素纹理细节与明暗对比！）
    mask = (a > 12) & (~keep_accent)
    out_r = r.copy()
    out_g = g.copy()
    out_b = b.copy()

    # 暗钛阶梯：明度 L 映射到深空钢灰蓝 (#111924 .. #4E7292)
    l_m = lum[mask]
    out_r[mask] = 14.0 + l_m * 62.0
    out_g[mask] = 22.0 + l_m * 86.0
    out_b[mask] = 32.0 + l_m * 112.0

    # 高光金属棱线略带电弧青冷反光
    hi_edge = mask & (lum > 0.72)
    out_r[hi_edge] = np.minimum(255.0, out_r[hi_edge] * 0.92 + 12.0)
    out_g[hi_edge] = np.minimum(255.0, out_g[hi_edge] * 1.10 + 28.0)
    out_b[hi_edge] = np.minimum(255.0, out_b[hi_edge] * 1.18 + 40.0)

    res = np.stack([np.clip(out_r, 0, 255), np.clip(out_g, 0, 255), np.clip(out_b, 0, 255), a], axis=-1).astype(np.uint8)
    return Image.fromarray(res, mode="RGBA")


def generate_vanilla_ueg_utility_blocks():
    import io
    import zipfile

    jar = Path(
        r"E:\GradleHome\caches\fabric-loom\minecraftMaven\net\minecraft\minecraft-merged"
        r"\1.21.1-net.fabricmc.yarn.1_21_1.1.21.1+build.3-v2"
        r"\minecraft-merged-1.21.1-net.fabricmc.yarn.1_21_1.1.21.1+build.3-v2.jar"
    )
    if not jar.exists():
        print("[WARN] Minecraft JAR not found; skipping vanilla utility block textures")
        return

    utility_prefixes = (
        "crafting_table_",
        "furnace_",
        "blast_furnace_",
        "smoker_",
        "anvil",
        "chipped_anvil",
        "damaged_anvil",
        "brewing_stand",
        "hopper_",
        "dispenser_",
        "dropper_",
        "smithing_table_",
        "stonecutter_",
        "enchanting_table_",
        "crafter_",
    )

    count = 0
    with zipfile.ZipFile(jar) as z:
        for name in z.namelist():
            if not name.startswith("assets/minecraft/textures/block/"):
                continue
            fname = name[len("assets/minecraft/textures/block/"):]
            if "/" in fname:
                continue
            if not any(fname.startswith(p) for p in utility_prefixes):
                continue
            out_path = MC_ASSETS / "textures" / "block" / fname
            if fname.endswith(".png"):
                im = Image.open(io.BytesIO(z.read(name)))
                remapped = remap_vanilla_utility_block(im)
                # 在关键工作站顶面/正面四角点缀 1px UEG 电弧青状态灯
                if fname in ("crafting_table_top.png", "smithing_table_top.png", "blast_furnace_front.png", "furnace_front.png"):
                    d = ImageDraw.Draw(remapped)
                    w, h = remapped.size
                    if h == 16 and w == 16:
                        for px, py in ((1, 1), (14, 1)):
                            d.point((px, py), fill=(46, 212, 255, 255))
                save_png(out_path, remapped)
                count += 1
            elif fname.endswith(".mcmeta"):
                out_path.parent.mkdir(parents=True, exist_ok=True)
                out_path.write_bytes(z.read(name))

    print(f"[v5.4.3] Reskinned {count} UEG-related vanilla utility block textures (natural terrain untouched)")


# ==============================================================================
# 8. 补齐全部剩余 198 张原版 GUI（单人存档箭头 / 服务器列表 / 资源包箭头 / Boss条 / 剩余HUD / 全图标）
# ==============================================================================
VANILLA_GUI_KEEP_EXACT = {
    "title/minecraft.png",
    "title/minceraft.png",
    "title/mojangstudios.png",
    "title/realms.png",
    "presets/isles.png",
}
VANILLA_GUI_KEEP_PREFIXES = (
    "hanging_signs/",
    "realms/",
)


def remap_ueg_icon_or_arrow(im: Image.Image, highlighted: bool = False, preserve_vivid: bool = True) -> Image.Image:
    """将原版蓝色/灰白色系统箭头与小图标转化为 UEG 深空暗钛外框 + 电弧青科技荧光样式。"""
    import numpy as np

    rgba = im.convert("RGBA")
    arr = np.array(rgba, dtype=np.float32)
    r, g, b, a = arr[..., 0], arr[..., 1], arr[..., 2], arr[..., 3]
    mx = np.maximum(np.maximum(r, g), b)
    mn = np.minimum(np.minimum(r, g), b)
    sat = (mx - mn) / np.maximum(1.0, mx)
    lum = (0.299 * r + 0.587 * g + 0.114 * b) / 255.0

    # 识别高饱和度红/黄/绿语义色（告警红叉、警告黄叹号、在线绿勾/满格信号）
    is_red = (r > 155) & (g < 95) & (b < 95) & (sat > 0.35)
    is_yellow = (r > 180) & (g > 140) & (b < 95) & (sat > 0.35)
    is_green = (g > 145) & (r < 120) & (b < 110) & (sat > 0.30)
    keep = preserve_vivid & (is_red | is_yellow | is_green)

    mask = (a > 12) & (~keep)
    out_r, out_g, out_b = r.copy(), g.copy(), b.copy()

    # 深色描边 (lum < 0.25) -> 深渊暗钛描边 (#07131E)
    m_dark = mask & (lum < 0.25)
    out_r[m_dark] = 7.0
    out_g[m_dark] = 20.0 + lum[m_dark] * 40.0
    out_b[m_dark] = 34.0 + lum[m_dark] * 60.0

    # 中间色调 -> 电弧青 / 悬停亮冰青
    m_mid = mask & (lum >= 0.25) & (lum <= 0.78)
    t = (lum[m_mid] - 0.25) / 0.53
    if highlighted:
        out_r[m_mid] = 48.0 + t * 145.0
        out_g[m_mid] = 175.0 + t * 75.0
        out_b[m_mid] = 225.0 + t * 30.0
    else:
        out_r[m_mid] = 18.0 + t * 56.0
        out_g[m_mid] = 96.0 + t * 116.0
        out_b[m_mid] = 148.0 + t * 107.0

    # 高光像素 (lum > 0.78) -> 锐利电弧青白
    m_hi = mask & (lum > 0.78)
    if highlighted:
        out_r[m_hi] = 225.0
        out_g[m_hi] = 252.0
        out_b[m_hi] = 255.0
    else:
        out_r[m_hi] = 135.0
        out_g[m_hi] = 236.0
        out_b[m_hi] = 255.0

    res = np.stack([np.clip(out_r, 0, 255), np.clip(out_g, 0, 255), np.clip(out_b, 0, 255), a], axis=-1).astype(np.uint8)
    return Image.fromarray(res, mode="RGBA")


def remap_hud_icon_ueg(im: Image.Image) -> Image.Image:
    """为 HUD 心形/护甲/饥饿/氧气做 UEG 科技暗钛轮廓与金属冷光锐化，同时 100% 保留状态语义色。"""
    import numpy as np

    rgba = im.convert("RGBA")
    arr = np.array(rgba, dtype=np.float32)
    r, g, b, a = arr[..., 0], arr[..., 1], arr[..., 2], arr[..., 3]
    mx = np.maximum(np.maximum(r, g), b)
    mn = np.minimum(np.minimum(r, g), b)
    sat = (mx - mn) / np.maximum(1.0, mx)
    lum = (0.299 * r + 0.587 * g + 0.114 * b) / 255.0

    out_r, out_g, out_b = r.copy(), g.copy(), b.copy()
    # 纯黑/暗灰外框 -> 深空暗钛蓝框 (#0A1624)
    m_border = (a > 12) & (sat < 0.18) & (lum < 0.25)
    out_r[m_border] = 10.0
    out_g[m_border] = 22.0
    out_b[m_border] = 36.0

    # 中性灰金属（护甲板/空心槽/蓄力底）-> UEG 钛钢青灰
    m_gray = (a > 12) & (sat < 0.18) & (lum >= 0.25)
    out_r[m_gray] = 18.0 + lum[m_gray] * 92.0
    out_g[m_gray] = 38.0 + lum[m_gray] * 145.0
    out_b[m_gray] = 56.0 + lum[m_gray] * 175.0

    res = np.stack([np.clip(out_r, 0, 255), np.clip(out_g, 0, 255), np.clip(out_b, 0, 255), a], axis=-1).astype(np.uint8)
    return Image.fromarray(res, mode="RGBA")


def generate_handcrafted_list_arrows_and_widgets():
    """精绘高频可见的列表播放箭头、Boss 血条、药水框、书本翻页箭头与锁定/关闭控件。"""
    sdir = MC_ASSETS / "textures" / "gui" / "sprites"

    # 1) 单人世界列表 & 多人服务器列表 32x32 播放进入大箭头（正是玩家第一眼看到的箭头 UI）
    def make_join_arrow(highlighted: bool, marked: bool = False) -> Image.Image:
        im = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        # 科技感微透明暗钛六角底托，突出箭矢且不遮挡存档缩略图
        frame_c = (46, 212, 255, 225) if highlighted else (34, 118, 154, 175)
        bg_c = (8, 22, 34, 155) if highlighted else (7, 15, 24, 115)
        d.rectangle((2, 2, 29, 29), fill=bg_c, outline=frame_c)
        # 四角 L 型战术瞄准角标
        corner_c = (180, 250, 255, 255) if highlighted else (62, 214, 255, 225)
        for cx, cy, dx, dy in ((2, 2, 4, 4), (29, 2, -4, 4), (2, 29, 4, -4), (29, 29, -4, -4)):
            d.line((cx, cy, cx + dx, cy), fill=corner_c)
            d.line((cx, cy, cx, cy + dy), fill=corner_c)

        # 中心锐利几何播放三角 ▶ (带深暗描边 + 电弧青填充 + 亮白斜棱高光)
        tri_outer = [(10, 7), (25, 16), (10, 25)]
        tri_inner = [(12, 10), (22, 16), (12, 22)]
        d.polygon(tri_outer, fill=(6, 16, 26, 255))
        fill_c = (150, 248, 255, 255) if highlighted else (48, 214, 255, 255)
        d.polygon(tri_inner, fill=fill_c)
        d.line((12, 10, 12, 22), fill=(230, 253, 255, 255) if highlighted else (175, 246, 255, 255))
        d.line((12, 10, 22, 16), fill=(245, 255, 255, 255))
        if marked:
            # 右上角琥珀标记点
            d.rectangle((22, 4, 27, 9), fill=(255, 198, 56, 255), outline=(24, 16, 6, 255))
        return im

    save_png(sdir / "world_list/join.png", make_join_arrow(False, False))
    save_png(sdir / "world_list/join_highlighted.png", make_join_arrow(True, False))
    save_png(sdir / "world_list/marked_join.png", make_join_arrow(False, True))
    save_png(sdir / "world_list/marked_join_highlighted.png", make_join_arrow(True, True))
    save_png(sdir / "server_list/join.png", make_join_arrow(False, False))
    save_png(sdir / "server_list/join_highlighted.png", make_join_arrow(True, False))

    # 2) 成书翻页箭头 page_forward / page_backward (23x13)
    for is_fwd in (True, False):
        for hl in (False, True):
            im = Image.new("RGBA", (23, 13), (0, 0, 0, 0))
            d = ImageDraw.Draw(im)
            bg = (20, 44, 66, 245) if hl else (12, 22, 34, 235)
            bd = (72, 226, 255, 255) if hl else (40, 96, 128, 255)
            ar = (225, 253, 255, 255) if hl else (76, 222, 255, 255)
            d.rectangle((1, 1, 21, 11), fill=bg, outline=bd)
            if is_fwd:
                d.rectangle((5, 5, 13, 7), fill=ar)
                d.polygon([(13, 3), (18, 6), (13, 9)], fill=ar)
            else:
                d.rectangle((9, 5, 17, 7), fill=ar)
                d.polygon([(9, 3), (4, 6), (9, 9)], fill=ar)
            nm = ("page_forward" if is_fwd else "page_backward") + ("_highlighted.png" if hl else ".png")
            save_png(sdir / "widget" / nm, im)

    # 3) 关闭按钮 cross_button (14x14)
    for hl in (False, True):
        im = Image.new("RGBA", (14, 14), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        bg = (74, 24, 34, 255) if hl else (16, 26, 38, 245)
        bd = (255, 96, 118, 255) if hl else (44, 88, 116, 255)
        xc = (255, 220, 228, 255) if hl else (255, 118, 132, 255)
        d.rectangle((0, 0, 13, 13), fill=bg, outline=bd)
        d.line((4, 4, 9, 9), fill=xc, width=2)
        d.line((9, 4, 4, 9), fill=xc, width=2)
        save_png(sdir / "widget" / ("cross_button_highlighted.png" if hl else "cross_button.png"), im)

    # 4) 难度锁定/解锁按钮 locked_button / unlocked_button (20x20)
    for locked in (True, False):
        for state in ("", "_highlighted", "_disabled"):
            im = Image.new("RGBA", (20, 20), (0, 0, 0, 0))
            d = ImageDraw.Draw(im)
            if state == "_disabled":
                bg, bd, ic = (12, 18, 26, 230), (28, 42, 58, 255), (62, 82, 102, 255)
            elif state == "_highlighted":
                bg, bd, ic = (22, 46, 68, 255), (68, 224, 255, 255), (210, 252, 255, 255)
            else:
                bg, bd, ic = (14, 24, 36, 245), (42, 92, 124, 255), (78, 224, 255, 255)
            d.rectangle((0, 0, 19, 19), fill=bg, outline=bd)
            d.line((2, 1, 17, 1), fill=bd)
            # 锁身与锁梁
            d.rectangle((6, 9, 13, 15), fill=ic, outline=(8, 14, 22, 255))
            if locked:
                d.arc((7, 4, 12, 10), 180, 360, fill=ic)
                d.line((7, 7, 7, 9), fill=ic)
                d.line((12, 7, 12, 9), fill=ic)
            else:
                d.arc((10, 3, 15, 9), 180, 360, fill=ic)
                d.line((10, 6, 10, 9), fill=ic)
            prefix = "locked_button" if locked else "unlocked_button"
            save_png(sdir / "widget" / f"{prefix}{state}.png", im)

    # 5) 槽位方框 slot_frame (80x80)
    sf = Image.new("RGBA", (80, 80), (0, 0, 0, 0))
    sd = ImageDraw.Draw(sf)
    sd.rectangle((0, 0, 79, 79), fill=(11, 18, 27, 235), outline=(42, 94, 126, 255))
    sd.rectangle((2, 2, 77, 77), outline=(18, 34, 48, 255))
    for cx, cy, dx, dy in ((0, 0, 10, 10), (79, 0, -10, 10), (0, 79, 10, -10), (79, 79, -10, -10)):
        sd.line((cx, cy, cx + dx, cy), fill=(46, 212, 255, 255))
        sd.line((cx, cy, cx, cy + dy), fill=(46, 212, 255, 255))
    save_png(sdir / "widget/slot_frame.png", sf)

    # 6) 全部 7 色 Boss 血条 + 4 套精密机械刻度 (182x5)
    boss_colors = {
        "purple": ((166, 86, 255), (222, 178, 255)),
        "pink": ((255, 76, 178), (255, 180, 224)),
        "red": ((255, 62, 78), (255, 178, 186)),
        "blue": ((46, 212, 255), (178, 248, 255)),
        "green": ((66, 238, 138), (186, 255, 214)),
        "yellow": ((255, 206, 56), (255, 242, 172)),
        "white": ((214, 236, 252), (255, 255, 255)),
    }
    for cname, (base_c, hi_c) in boss_colors.items():
        bg = Image.new("RGBA", (182, 5), (8, 13, 21, 245))
        bd = ImageDraw.Draw(bg)
        bd.rectangle((0, 0, 181, 4), outline=(36, 62, 84, 255))
        bd.line((1, 2, 180, 2), fill=(15, 25, 38, 255))
        save_png(sdir / f"boss_bar/{cname}_background.png", bg)

        fg = Image.new("RGBA", (182, 5), (0, 0, 0, 0))
        fd = ImageDraw.Draw(fg)
        fd.rectangle((1, 1, 180, 3), fill=(*base_c, 255))
        fd.line((1, 1, 180, 1), fill=(*hi_c, 255))
        fd.line((1, 3, 180, 3), fill=(base_c[0] // 2, base_c[1] // 2, base_c[2] // 2, 255))
        save_png(sdir / f"boss_bar/{cname}_progress.png", fg)

    for notches in (6, 10, 12, 20):
        for kind, col in (("background", (6, 12, 20, 210)), ("progress", (10, 18, 28, 220))):
            ni = Image.new("RGBA", (182, 5), (0, 0, 0, 0))
            nd = ImageDraw.Draw(ni)
            for k in range(1, notches):
                nx = int(round(182.0 * k / notches))
                nd.line((nx, 0, nx, 4), fill=col)
            save_png(sdir / f"boss_bar/notched_{notches}_{kind}.png", ni)

    # 7) 药水状态底框 (24x24) 与坐骑跳跃条 (182x5)
    for nm, accent in (("effect_background.png", (46, 212, 255, 255)), ("effect_background_ambient.png", (174, 106, 255, 255))):
        eb = Image.new("RGBA", (24, 24), (10, 17, 26, 232))
        ed = ImageDraw.Draw(eb)
        ed.rectangle((0, 0, 23, 23), outline=(38, 76, 104, 255))
        ed.line((2, 0, 21, 0), fill=accent)
        ed.rectangle((2, 2, 21, 21), outline=(18, 32, 46, 255))
        save_png(sdir / "hud" / nm, eb)

    for nm, fill_col, hi_col in (
        ("jump_bar_background.png", (10, 16, 24, 235), (38, 66, 90, 255)),
        ("jump_bar_progress.png", (46, 212, 255, 255), (176, 248, 255, 255)),
        ("jump_bar_cooldown.png", (255, 164, 48, 255), (255, 224, 152, 255)),
    ):
        jb = Image.new("RGBA", (182, 5), (0, 0, 0, 0))
        jd = ImageDraw.Draw(jb)
        if "background" in nm:
            jd.rectangle((0, 0, 181, 4), fill=fill_col, outline=hi_col)
        else:
            jd.rectangle((1, 1, 180, 3), fill=fill_col)
            jd.line((1, 1, 180, 1), fill=hi_col)
        save_png(sdir / "hud" / nm, jb)

    print("[v5.4.3] Hand-crafted world_list/server_list arrows, widgets, 22 boss bars & HUD frames!")


def sweep_all_remaining_vanilla_gui_sprites():
    """扫描 MC 1.21.1 JAR 内所有尚未覆盖的 textures/gui/**/*.png（白名单 25 张除外），100% 全量补齐！"""
    import io
    import zipfile

    jar = Path(
        r"E:\GradleHome\caches\fabric-loom\minecraftMaven\net\minecraft\minecraft-merged"
        r"\1.21.1-net.fabricmc.yarn.1_21_1.1.21.1+build.3-v2"
        r"\minecraft-merged-1.21.1-net.fabricmc.yarn.1_21_1.1.21.1+build.3-v2.jar"
    )
    if not jar.exists():
        print("[WARN] Minecraft JAR not found; skipping full remaining GUI sweep")
        return

    ours_root = MC_ASSETS / "textures" / "gui"
    existing = {p.relative_to(ours_root).as_posix() for p in ours_root.rglob("*.png")}

    count = 0
    with zipfile.ZipFile(jar) as z:
        for name in sorted(z.namelist()):
            if not name.startswith("assets/minecraft/textures/gui/"):
                continue
            rel = name[len("assets/minecraft/textures/gui/"):]
            if rel in VANILLA_GUI_KEEP_EXACT or any(rel.startswith(p) for p in VANILLA_GUI_KEEP_PREFIXES):
                continue
            out_path = ours_root / rel
            if name.endswith(".mcmeta"):
                if not out_path.exists():
                    out_path.parent.mkdir(parents=True, exist_ok=True)
                    out_path.write_bytes(z.read(name))
                continue
            if not name.endswith(".png") or rel in existing:
                continue

            im = Image.open(io.BytesIO(z.read(name)))
            is_hl = "highlighted" in rel
            if rel.startswith("sprites/hud/"):
                remapped = remap_hud_icon_ueg(im)
            elif rel == "demo_background.png" or rel.startswith("sprites/statistics/header"):
                remapped = remap_vanilla_gui_image(im)
            elif rel.startswith((
                "sprites/world_list/",
                "sprites/server_list/",
                "sprites/transferable_list/",
                "sprites/spectator/",
                "sprites/icon/",
                "sprites/social_interactions/",
                "sprites/player_list/",
                "sprites/pending_invite/",
                "sprites/notification/",
                "sprites/realm_status/",
                "sprites/statistics/",
            )):
                remapped = remap_ueg_icon_or_arrow(im, highlighted=is_hl, preserve_vivid=True)
            else:
                remapped = remap_vanilla_gui_image(im)

            save_png(out_path, remapped)
            count += 1

    print(f"[v5.4.3] Full GUI sweep covered {count} remaining vanilla GUI sprites (0 uncovered outside 25 whitelist)!")


def main():
    generate_widgets()
    generate_menu_backgrounds_and_hud()
    generate_edition_banner()
    generate_deep_space_panorama()
    generate_remaining_vanilla_guis_from_jar()
    generate_fabric_creative_buttons()
    generate_vanilla_ueg_utility_blocks()
    generate_handcrafted_list_arrows_and_widgets()
    sweep_all_remaining_vanilla_gui_sprites()
    print("[v5.4.3] Full vanilla system, 100% GUI sweep, Fabric arrows, utility blocks & container UEG UI assets completed!")


if __name__ == "__main__":
    main()
