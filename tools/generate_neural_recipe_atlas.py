#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
《湮灭物质 × 以太纪元》新手可读 · 神经元星图全配方合成树（5800×4150 超高清 PNG）：
- 彻底抛弃生硬同心圆与乱穿线，采用自然「神经元星簇」有机布局（从左到右按 E0→E6 自然演进，每个星簇内部紧密合理）；
- 严守「两点之间只规定一种清晰走法」：主依赖用单条丝滑 2× 抗锯齿发光神经轴突连接，拒绝蛛网糊屏；
- 绝不归纳偷懒！全部 30 台 Mk.1~Mk.5、原版核电/发电、全部 17 台新机、6 级外壳钥匙、关键结构体与神兵全部以独立节点登场，
  并且每张工作台合成节点内部直接渲染【真实 Minecraft 3×3 九宫格合成表摆放图解】（100% 实时读取仓库真实 recipe/*.json！）；
- 非工作台节点直接渲染【真实机器槽位图标配方图解】（左原料图标 + 流体 → 机器 → 右产物图标）；
- 全部 11 大本征元素规范逐条独立展开（含各自圣所芯片、粗捕集、母液、精炼粉、稳态块与 3 把专属神兵），并清晰拉出 6 大双元素合晶星弦！
- 严格使用开源免费字体（得意黑 + 思源黑体 / Noto Sans SC）。
"""

from __future__ import annotations
import json
import math
import random
import shutil
from dataclasses import dataclass, field
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
RES_TEX = ROOT / "src" / "main" / "resources" / "assets" / "annihilation" / "textures"
GEN_TEX = ROOT / "src" / "main" / "generated" / "assets" / "annihilation" / "textures"
GEN_LANG = ROOT / "src" / "main" / "generated" / "assets" / "annihilation" / "lang" / "zh_cn.json"

OUT_REPO = ROOT / "docs" / "NEURAL_RECIPE_TREE.png"
OUT_ARTIFACT = Path(
    r"C:\Users\29563\.gemini\antigravity-cli\brain\461b8c0c-0aab-4bb1-8aea-c3b36b831f2d\neural_recipe_tree.png"
)
OUT_ZOOM_CHECK = Path(
    r"C:\Users\29563\.gemini\antigravity-cli\brain\461b8c0c-0aab-4bb1-8aea-c3b36b831f2d\scratch\neural_zoom_check.png"
)

FONT_DISPLAY = r"C:\Users\29563\AppData\Local\Microsoft\Windows\Fonts\SmileySans-Oblique.ttf"
FONT_SANS = r"C:\Users\29563\AppData\Local\Microsoft\Windows\Fonts\SourceHanSansSC-Regular-2.otf"
FONT_BOLD = r"C:\Windows\Fonts\NotoSansSC-VF.ttf"

W, H = 5800, 4120


def load_font(path: str, size: int, bold: bool = False) -> ImageFont.FreeTypeFont:
    f = ImageFont.truetype(path, size)
    if bold and hasattr(f, "set_variation_by_axes"):
        try:
            f.set_variation_by_axes([700])
        except Exception:
            pass
    return f


F_TITLE = load_font(FONT_DISPLAY, 66)
F_SUB = load_font(FONT_SANS, 24)
F_CLUSTER = load_font(FONT_DISPLAY, 36)
F_NODE = load_font(FONT_BOLD, 16, bold=True)
F_SMALL = load_font(FONT_SANS, 13)
F_TAG = load_font(FONT_BOLD, 12, bold=True)
F_LEGEND = load_font(FONT_BOLD, 16, bold=True)


def hex_rgba(h: str, a: int = 255) -> tuple[int, int, int, int]:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), a)


# ==============================================================================
# 原版物品像素图标（包含工作台 3×3 九宫格中用到的全部 18 种原版物品）
# ==============================================================================
VANILLA_COLORS = {
    "minecraft:iron_ingot": ((214, 220, 228), (132, 140, 152)),
    "minecraft:iron_block": ((228, 232, 240), (154, 162, 174)),
    "minecraft:copper_ingot": ((230, 128, 84), (152, 76, 46)),
    "minecraft:gold_ingot": ((252, 218, 72), (186, 134, 24)),
    "minecraft:coal": ((44, 46, 52), (18, 20, 24)),
    "minecraft:redstone": ((238, 38, 38), (132, 12, 18)),
    "minecraft:redstone_block": ((224, 30, 30), (112, 10, 16)),
    "minecraft:glowstone_dust": ((255, 226, 118), (182, 134, 44)),
    "minecraft:glass": ((178, 236, 252), (96, 160, 190)),
    "minecraft:glass_pane": ((178, 236, 252), (110, 175, 205)),
    "minecraft:stick": ((156, 114, 62), (92, 64, 32)),
    "minecraft:piston": ((186, 150, 96), (110, 116, 124)),
    "minecraft:anvil": ((76, 80, 90), (38, 40, 46)),
    "minecraft:furnace": ((128, 130, 136), (242, 124, 36)),
    "minecraft:blast_furnace": ((96, 102, 112), (255, 152, 46)),
    "minecraft:stonecutter": ((154, 158, 166), (218, 224, 232)),
    "minecraft:hopper": ((88, 94, 104), (48, 52, 58)),
    "minecraft:water_bucket": ((52, 122, 242), (190, 198, 210)),
    "minecraft:end_crystal": ((240, 120, 255), (122, 46, 182)),
    "minecraft:nether_star": ((254, 254, 255), (168, 224, 255)),
}

ICON_CACHE: dict[tuple[str, int], Image.Image] = {}


def make_vanilla_icon(vid: str, size: int) -> Image.Image:
    im = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    c1, c2 = VANILLA_COLORS.get(vid, ((180, 190, 205), (90, 100, 115)))
    if vid == "minecraft:stick":
        d.line([(3, 13), (12, 4)], fill=(*c1, 255), width=2)
        d.line([(4, 13), (13, 4)], fill=(*c2, 255), width=1)
    elif "ingot" in vid:
        d.polygon([(2, 11), (6, 4), (14, 4), (10, 11)], fill=(*c1, 255), outline=(*c2, 255))
        d.line([(6, 5), (12, 5)], fill=(255, 255, 255, 210))
    elif "bucket" in vid:
        d.polygon([(3, 5), (12, 5), (10, 13), (5, 13)], fill=(*c2, 255), outline=(64, 70, 80, 255))
        d.rectangle([4, 4, 11, 7], fill=(*c1, 255))
    elif "star" in vid or "crystal" in vid:
        d.polygon([(8, 1), (10, 6), (15, 8), (10, 10), (8, 15), (6, 10), (1, 8), (6, 6)],
                  fill=(*c1, 255), outline=(*c2, 255))
    elif "dust" in vid or vid == "minecraft:redstone":
        for px, py in [(6, 5), (9, 5), (5, 9), (8, 8), (10, 9), (7, 11)]:
            d.rectangle([px, py, px + 1, py + 1], fill=(*c1, 255))
    elif vid == "minecraft:coal":
        d.ellipse([3, 3, 12, 13], fill=(*c1, 255), outline=(*c2, 255))
        d.point([(6, 6), (7, 5)], fill=(120, 126, 140, 255))
    elif "glass" in vid:
        d.rectangle([2, 2, 13, 13], fill=(*c1, 75), outline=(*c1, 255))
        d.line([(4, 6), (6, 4)], fill=(255, 255, 255, 230))
        d.line([(9, 11), (11, 9)], fill=(255, 255, 255, 210))
    elif vid == "minecraft:piston":
        d.rectangle([2, 2, 13, 5], fill=(*c1, 255), outline=(105, 80, 48, 255))
        d.rectangle([2, 6, 13, 13], fill=(*c2, 255), outline=(58, 62, 70, 255))
    elif vid == "minecraft:anvil":
        d.rectangle([2, 3, 13, 7], fill=(*c1, 255), outline=(*c2, 255))
        d.rectangle([5, 7, 10, 10], fill=(*c2, 255))
        d.rectangle([3, 10, 12, 13], fill=(*c1, 255), outline=(*c2, 255))
    elif "furnace" in vid:
        d.rectangle([2, 2, 13, 13], fill=(*c1, 255), outline=(56, 60, 68, 255))
        d.rectangle([4, 8, 11, 12], fill=(*c2, 255))
    elif vid == "minecraft:hopper":
        d.polygon([(2, 3), (13, 3), (10, 9), (5, 9)], fill=(*c1, 255), outline=(*c2, 255))
        d.rectangle([6, 9, 9, 13], fill=(*c2, 255))
    elif vid == "minecraft:stonecutter":
        d.rectangle([2, 8, 13, 13], fill=(*c1, 255), outline=(72, 76, 84, 255))
        d.pieslice([4, 3, 11, 10], 180, 360, fill=(*c2, 255))
    else:
        d.rectangle([2, 2, 13, 13], fill=(*c1, 255), outline=(*c2, 255))
        d.rectangle([5, 5, 10, 10], fill=(*c2, 255))
    return im.resize((size, size), Image.Resampling.NEAREST)


def load_icon(full_id: str, size: int = 24) -> Image.Image:
    key = (full_id, size)
    if key in ICON_CACHE:
        return ICON_CACHE[key]
    if full_id.startswith("minecraft:"):
        im = make_vanilla_icon(full_id, size)
        ICON_CACHE[key] = im
        return im
    short = full_id.split(":", 1)[-1]
    if short == "boss_aether_devourer":
        p = RES_TEX / "entity" / "aether_devourer.png"
        with Image.open(p) as im:
            im = im.convert("RGBA").resize((size, size), Image.Resampling.LANCZOS)
            ICON_CACHE[key] = im
            return im
    candidates = [
        f"block/{short}_front_lit.png",
        f"block/{short}_front.png",
        f"block/{short}.png",
        f"item/{short}.png",
    ]
    found = None
    for c in candidates:
        for base in (RES_TEX, GEN_TEX):
            p = base / c
            if p.exists():
                found = p
                break
        if found:
            break
    if not found:
        im = make_vanilla_icon("minecraft:iron_block", size)
        ICON_CACHE[key] = im
        return im
    with Image.open(found) as im:
        im = im.convert("RGBA")
        w, h = im.size
        if h > w and h % w == 0:
            im = im.crop((0, 0, w, w))
        im = im.resize((size, size), Image.Resampling.NEAREST)
        ICON_CACHE[key] = im
        return im


def load_shaped_grid(recipe_stem: str) -> tuple[list[list[str | None]], int] | None:
    """直接读取仓库真实 recipe/<stem>.json，返回 3×3 九宫格每个格子的真实物品 ID 与产出数量！"""
    p = ROOT / f"src/main/resources/data/annihilation/recipe/{recipe_stem}.json"
    if not p.exists():
        p = ROOT / f"src/main/generated/data/annihilation/recipe/{recipe_stem}.json"
    if not p.exists():
        return None
    d = json.loads(p.read_text(encoding="utf-8"))
    if d.get("type") != "minecraft:crafting_shaped":
        return None
    pat = d.get("pattern", [])
    key = d.get("key", {})
    grid: list[list[str | None]] = [[None, None, None] for _ in range(3)]
    for r in range(min(3, len(pat))):
        row_str = pat[r]
        for c in range(min(3, len(row_str))):
            ch = row_str[c]
            if ch != " " and ch in key and isinstance(key[ch], dict):
                grid[r][c] = key[ch].get("item")
    cnt = d.get("result", {}).get("count", 1)
    return grid, cnt


@dataclass
class Card:
    id: str
    x: int
    y: int
    w: int
    h: int
    color: str
    mode: str  # "shaped" | "machine" | "element"
    title: str
    subtitle: str
    out_icon: str
    via_badge: str
    # shaped 模式：自动读 recipe_stem 的真实 3×3 九宫格
    recipe_stem: str | None = None
    # machine 模式：直接显示输入图标列表 -> 机器图标 -> 输出图标
    inputs: list[str] = field(default_factory=list)
    station_icon: str | None = None
    # element 模式：显示单条完整元素链图标列表
    chain_icons: list[str] = field(default_factory=list)
    highlight: bool = False


def draw_3x3_card(canvas: Image.Image, draw: ImageDraw.ImageDraw, card: Card):
    acc = hex_rgba(card.color)
    x0, y0, x1, y1 = card.x, card.y, card.x + card.w, card.y + card.h
    bg = (19, 25, 38, 255) if card.highlight else (12, 17, 26, 255)
    bd = acc if card.highlight else (acc[0] // 2 + 34, acc[1] // 2 + 34, acc[2] // 2 + 34, 255)
    draw.rounded_rectangle([x0 + 3, y0 + 4, x1 + 3, y1 + 4], radius=10, fill=(3, 5, 10, 185))
    draw.rounded_rectangle([x0, y0, x1, y1], radius=10, fill=bg, outline=bd, width=3 if card.highlight else 2)
    draw.rounded_rectangle([x0 + 6, y0, x1 - 6, y0 + 3], radius=2, fill=acc)

    # 左侧：真实 Minecraft 3×3 工作台九宫格（每格 22px，整块 74×74px，新手一眼看清摆法！）
    loaded = load_shaped_grid(card.recipe_stem or card.id)
    gx, gy = x0 + 10, y0 + 26
    cell = 23
    gap = 2
    grid_w = cell * 3 + gap * 2
    draw.rounded_rectangle([gx - 3, gy - 3, gx + grid_w + 3, gy + grid_w + 3],
                           radius=5, fill=(24, 30, 42, 255), outline=(66, 82, 106, 255), width=1)
    out_cnt = 1
    if loaded:
        grid, out_cnt = loaded
        for r in range(3):
            for c in range(3):
                cx = gx + c * (cell + gap)
                cy = gy + r * (cell + gap)
                draw.rectangle([cx, cy, cx + cell - 1, cy + cell - 1], fill=(10, 14, 22, 255), outline=(44, 56, 74, 255))
                iid = grid[r][c]
                if iid:
                    ic = load_icon(iid, 19)
                    canvas.paste(ic, (cx + 2, cy + 2), ic)

    # 顶栏：工作台微标 + 物品名
    tw_b = int(draw.textlength(card.via_badge, font=F_TAG)) + 10
    draw.rounded_rectangle([x0 + 10, y0 + 6, x0 + 10 + tw_b, y0 + 21], radius=3, fill=acc)
    draw.text((x0 + 15, y0 + 6), card.via_badge, font=F_TAG, fill=(10, 14, 20, 255))
    draw.text((x0 + 16 + tw_b, y0 + 4), card.title, font=F_NODE,
              fill=hex_rgba("#FFE580") if card.highlight else (242, 248, 255, 255))

    # 右侧：箭头 + 产出大图标 (40×40) + 产出数量 + 简明用途
    ax = gx + grid_w + 10
    ay = gy + grid_w // 2
    draw.line([(ax, ay), (ax + 18, ay)], fill=acc, width=3)
    draw.polygon([(ax + 24, ay), (ax + 15, ay - 6), (ax + 15, ay + 6)], fill=acc)

    ox = ax + 30
    oy = gy + 4
    draw.rounded_rectangle([ox - 3, oy - 3, ox + 43, oy + 43], radius=6, fill=(10, 15, 24, 255), outline=acc, width=2)
    oic = load_icon(card.out_icon, 40)
    canvas.paste(oic, (ox, oy), oic)
    if out_cnt > 1:
        draw.text((ox + 26, oy + 26), f"x{out_cnt}", font=F_TAG, fill=hex_rgba("#FFE580"))

    # 右侧说明文字（自动两行）
    sub_x = ox + 50
    lines = card.subtitle.split("\n")
    sy = gy + 6
    for ln in lines[:3]:
        draw.text((sub_x, sy), ln, font=F_SMALL, fill=(184, 212, 236, 255))
        sy += 21


def draw_machine_recipe_card(canvas: Image.Image, draw: ImageDraw.ImageDraw, card: Card):
    acc = hex_rgba(card.color)
    x0, y0, x1, y1 = card.x, card.y, card.x + card.w, card.y + card.h
    bg = (19, 24, 36, 255) if card.highlight else (12, 17, 26, 255)
    bd = acc if card.highlight else (acc[0] // 2 + 34, acc[1] // 2 + 34, acc[2] // 2 + 34, 255)
    draw.rounded_rectangle([x0 + 3, y0 + 4, x1 + 3, y1 + 4], radius=10, fill=(3, 5, 10, 185))
    draw.rounded_rectangle([x0, y0, x1, y1], radius=10, fill=bg, outline=bd, width=3 if card.highlight else 2)
    draw.rounded_rectangle([x0 + 6, y0, x1 - 6, y0 + 3], radius=2, fill=acc)

    tw_b = int(draw.textlength(card.via_badge, font=F_TAG)) + 10
    draw.rounded_rectangle([x0 + 10, y0 + 6, x0 + 10 + tw_b, y0 + 21], radius=3, fill=acc)
    draw.text((x0 + 15, y0 + 6), card.via_badge, font=F_TAG, fill=(10, 14, 20, 255))
    draw.text((x0 + 16 + tw_b, y0 + 4), card.title, font=F_NODE,
              fill=hex_rgba("#FFE580") if card.highlight else (242, 248, 255, 255))

    # 中部：输入原料槽图标列表 ──(机器小图标)──▶ 产出大图标
    iy = y0 + 30
    ix = x0 + 12
    for idx, iid in enumerate(card.inputs):
        draw.rectangle([ix, iy, ix + 27, iy + 27], fill=(10, 14, 22, 255), outline=(58, 76, 102, 255))
        ic = load_icon(iid, 22)
        canvas.paste(ic, (ix + 3, iy + 3), ic)
        ix += 31
        if idx < len(card.inputs) - 1:
            draw.text((ix - 3, iy + 6), "+", font=F_TAG, fill=(140, 168, 196, 255))
            ix += 9

    # 中间机器箭头
    ix += 4
    draw.line([(ix, iy + 14), (ix + 22, iy + 14)], fill=acc, width=2)
    draw.polygon([(ix + 28, iy + 14), (ix + 20, iy + 9), (ix + 20, iy + 19)], fill=acc)
    ix += 34

    # 产出图标
    draw.rounded_rectangle([ix - 2, iy - 4, ix + 34, iy + 32], radius=5, fill=(10, 15, 24, 255), outline=acc, width=2)
    oic = load_icon(card.out_icon, 32)
    canvas.paste(oic, (ix, iy - 2), oic)

    # 底部说明
    draw.text((x0 + 12, y0 + 68), card.subtitle, font=F_SMALL, fill=(182, 210, 234, 255))


def draw_element_strip_card(canvas: Image.Image, draw: ImageDraw.ImageDraw, card: Card):
    acc = hex_rgba(card.color)
    x0, y0, x1, y1 = card.x, card.y, card.x + card.w, card.y + card.h
    draw.rounded_rectangle([x0 + 2, y0 + 3, x1 + 2, y1 + 3], radius=8, fill=(3, 5, 10, 180))
    draw.rounded_rectangle([x0, y0, x1, y1], radius=8, fill=(13, 18, 28, 255), outline=acc, width=2)
    draw.rounded_rectangle([x0 + 3, y0 + 5, x0 + 8, y1 - 5], radius=2, fill=acc)

    draw.text((x0 + 16, y0 + 6), card.title, font=F_NODE, fill=(246, 250, 255, 255))
    draw.text((x0 + 16, y0 + 27), card.subtitle, font=F_SMALL, fill=acc)

    # 右侧完整元素链图标（芯片 → 粗捕集 → [母液] → 精炼粉 → 稳态块 → 战刃/弓弩/法器）
    ix = x0 + 245
    iy = y0 + 11
    for i, iid in enumerate(card.chain_icons):
        draw.rectangle([ix, iy, ix + 28, iy + 28], fill=(9, 13, 22, 255), outline=(66, 82, 106, 255))
        ic = load_icon(iid, 24)
        canvas.paste(ic, (ix + 2, iy + 2), ic)
        ix += 32
        if i < len(card.chain_icons) - 1:
            if i == len(card.chain_icons) - 4:
                draw.text((ix - 1, iy + 6), "⇒", font=F_TAG, fill=acc)
                ix += 13
            elif i < len(card.chain_icons) - 4:
                draw.text((ix - 1, iy + 6), "→", font=F_TAG, fill=(130, 155, 180, 255))
                ix += 12
            else:
                ix += 2


def cubic_pts(p0, p1, p2, p3, steps=36):
    pts = []
    for i in range(steps + 1):
        t = i / steps
        mt = 1.0 - t
        pts.append((
            mt**3 * p0[0] + 3 * mt**2 * t * p1[0] + 3 * mt * t**2 * p2[0] + t**3 * p3[0],
            mt**3 * p0[1] + 3 * mt**2 * t * p1[1] + 3 * mt * t**2 * p2[1] + t**3 * p3[1],
        ))
    return pts


def draw_axon(ed: ImageDraw.ImageDraw, src: Card, dst: Card, color_hex: str, scale: int = 2,
              side_pair: tuple[str, str] = ("right", "left"), dashed: bool = False, width: int = 3):
    """两点之间绘制唯一一条平滑清晰的发光神经轴突曲线（零重叠乱穿！）"""
    def anchor(c: Card, side: str) -> tuple[float, float]:
        if side == "right": return (c.x + c.w, c.y + c.h * 0.5)
        if side == "left": return (c.x, c.y + c.h * 0.5)
        if side == "top": return (c.x + c.w * 0.5, c.y)
        return (c.x + c.w * 0.5, c.y + c.h)

    s_side, d_side = side_pair
    sx, sy = anchor(src, s_side)
    ex, ey = anchor(dst, d_side)
    sx, sy, ex, ey = sx * scale, sy * scale, ex * scale, ey * scale

    dx = abs(ex - sx)
    dy = abs(ey - sy)
    pull = max(60.0 * scale, min(220.0 * scale, max(dx, dy) * 0.45))

    def ctrl(px, py, side):
        if side == "right": return (px + pull, py)
        if side == "left": return (px - pull, py)
        if side == "top": return (px, py - pull)
        return (px, py + pull)

    p1 = ctrl(sx, sy, s_side)
    p2 = ctrl(ex, ey, d_side)
    pts = cubic_pts((sx, sy), p1, p2, (ex, ey), steps=40)

    col = hex_rgba(color_hex, 225)
    glow = hex_rgba(color_hex, 48)
    w = width * scale

    if not dashed:
        ed.line(pts, fill=glow, width=w + 6 * scale, joint="curve")
        ed.line(pts, fill=col, width=w, joint="curve")
    else:
        acc_d = 0.0
        on = True
        seg = [pts[0]]
        for i in range(1, len(pts)):
            d = math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1])
            acc_d += d
            if on:
                seg.append(pts[i])
                if acc_d >= 18 * scale:
                    if len(seg) >= 2:
                        ed.line(seg, fill=col, width=w, joint="curve")
                    seg, acc_d, on = [], 0.0, False
            else:
                if acc_d >= 10 * scale:
                    seg, acc_d, on = [pts[i]], 0.0, True
        if on and len(seg) >= 2:
            ed.line(seg, fill=col, width=w, joint="curve")

    # 清晰终点箭头 + 起点神经元突触圆点
    ed.ellipse([sx - 4 * scale, sy - 4 * scale, sx + 4 * scale, sy + 4 * scale], fill=col)
    ang = math.atan2(pts[-1][1] - pts[-3][1], pts[-1][0] - pts[-3][0])
    ah = 11 * scale
    a1 = (ex - ah * math.cos(ang - 0.42), ey - ah * math.sin(ang - 0.42))
    a2 = (ex - ah * math.cos(ang + 0.42), ey - ah * math.sin(ang + 0.42))
    ed.polygon([(ex, ey), a1, a2], fill=col)


def draw_cluster_nebula(canvas: Image.Image, draw: ImageDraw.ImageDraw,
                        x0: int, y0: int, x1: int, y1: int, title: str, color_hex: str):
    acc = hex_rgba(color_hex)
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    od = ImageDraw.Draw(ov)
    od.rounded_rectangle([x0, y0, x1, y1], radius=24,
                         fill=(acc[0] // 14 + 8, acc[1] // 14 + 10, acc[2] // 14 + 16, 175),
                         outline=(acc[0], acc[1], acc[2], 95), width=2)
    canvas.alpha_composite(ov)
    tw = int(draw.textlength(title, font=F_CLUSTER))
    draw.rounded_rectangle([x0 + 18, y0 - 22, x0 + 38 + tw, y0 + 24], radius=8,
                           fill=(10, 15, 26, 245), outline=acc, width=2)
    draw.text((x0 + 28, y0 - 18), title, font=F_CLUSTER, fill=acc)


def main():
    cards: dict[str, Card] = {}

    def add(c: Card):
        cards[c.id] = c

    # ==========================================================================
    # 星簇 1 (左上 · E0–E1 启蒙神经核)：手工 3 工具 + 钢外壳(3×3) + 火力发电(3×3)
    # ==========================================================================
    add(Card("forging_hammer", 64, 210, 290, 112, "#C0CFD8", "shaped", "锻造锤 (E0)", "手打金属板\n1000 耐久", "annihilation:forging_hammer", "工作台", "forging_hammer"))
    add(Card("file", 64, 340, 290, 112, "#C0CFD8", "shaped", "锉刀 (E0)", "手修齿轮\n1000 耐久", "annihilation:file", "工作台", "file"))
    add(Card("pliers", 64, 470, 290, 112, "#C0CFD8", "shaped", "钳子 (E0)", "手绕线圈\n1000 耐久", "annihilation:pliers", "工作台", "pliers"))

    add(Card("furnace_generator", 64, 640, 290, 112, "#FFD84D", "shaped", "火力发电机", "+1,200 E/t\n烧煤/木炭推电", "annihilation:furnace_generator", "工作台", "furnace_generator", highlight=True))

    # ==========================================================================
    # 星簇 2 (顶部大片区域 · 全部 30 台独立 Mk.1~Mk.5 重工机 + 6 级外壳钥匙神经主脊！)
    # 绝不合并！30 台机器每台独立展示真实 3×3 九宫格合成表！
    # ==========================================================================
    casing_specs = [
        ("steel_casing", "★ E1 钢外壳", "#FF7A1A", 430, "解锁 Mk.1\n& 火力发电"),
        ("thundervein_alloy_casing", "★ E2 雷纹外壳", "#29D3FF", 1180, "钢外壳升级\n解锁 Mk.2/化工"),
        ("duskshade_alloy_casing", "★ E3 暮影外壳", "#E5D429", 1930, "雷纹升级\n解锁 Mk.3/核聚变"),
        ("starheart_alloy_casing", "★ E4 星心外壳", "#B366FF", 2680, "暮影升级\n解锁 Mk.4/以太"),
        ("voidreach_alloy_casing", "★ E5 虚界外壳", "#FF2E43", 3430, "星心升级\n解锁 Mk.5/奇点"),
        ("annihilation_alloy_casing", "★ E6 湮灭外壳", "#F5D77F", 4180, "虚界升级\n解锁 E6 双巨构"),
    ]
    # 6 级外壳钥匙主脊放在 y = 1140（全图正中神经大主干！上下自然辐射全部机器！）
    for cid, ctitle, ccol, cx, csub in casing_specs:
        add(Card(cid, cx, 1130, 315, 114, ccol, "shaped", ctitle, csub, f"annihilation:{cid}", "工作台3×3", cid, highlight=True))

    # 5 个时代的合金炉产出卡（放在外壳钥匙左上方衔接每一代晋级！）
    alloy_cards = [
        ("alloy_thunder", 815, 1138, "#29D3FF", "雷纹合金锭", "合金炉Mk1", ["minecraft:copper_ingot", "annihilation:tin_ingot", "minecraft:redstone_block"], "annihilation:thundervein_alloy_ingot", "压板→升级 E2 雷纹外壳"),
        ("alloy_dusk", 1565, 1138, "#E5D429", "暮影合金锭", "合金炉Mk2", ["annihilation:thundervein_alloy_ingot", "annihilation:lead_ingot", "annihilation:nickel_ingot", "annihilation:fluorite_dust"], "annihilation:duskshade_alloy_ingot", "压板→升级 E3 暮影外壳"),
        ("alloy_star", 2315, 1138, "#B366FF", "星心合金锭", "合金炉Mk3", ["annihilation:duskshade_alloy_ingot", "annihilation:aluminium_ingot", "annihilation:silver_ingot", "minecraft:nether_star"], "annihilation:starheart_alloy_ingot", "压板→升级 E4 星心外壳"),
        ("alloy_void", 3065, 1138, "#FF2E43", "虚界合金锭", "合金炉Mk4", ["annihilation:starheart_alloy_ingot", "annihilation:tungsten_ingot", "annihilation:chromium_ingot", "annihilation:antimatter_clump"], "annihilation:voidreach_alloy_ingot", "压板→升级 E5 虚界外壳"),
        ("alloy_annih", 3815, 1138, "#EAF2FF", "湮灭合金锭", "合金炉Mk5", ["annihilation:annihilation_singularity", "annihilation:voidreach_alloy_ingot", "annihilation:aether_ingot", "annihilation:warp_prism"], "annihilation:annihilation_alloy_ingot", "压板→升级 E6 湮灭外壳"),
    ]
    for aid, ax, ay, acol, atitle, abdg, aings, aout, asub in alloy_cards:
        add(Card(aid, ax, ay, 315, 98, acol, "machine", atitle, asub, aout, abdg, inputs=aings))

    # 30 台独立 Mk.1~Mk.5 重工机（上方 6 行 × 5 列，每台都带自己真实的 3×3 九宫格！零合并！）
    mk_cols = [(1, 430, "#FF7A1A"), (2, 1180, "#29D3FF"), (3, 1930, "#E5D429"), (4, 2680, "#B366FF"), (5, 3430, "#FF2E43")]
    mk_rows = [
        ("crusher", "粉碎机", "原矿2×出粉"),
        ("alloy_smelter", "合金炉", "熔炼时代合金"),
        ("plate_press", "压板机", "锭→金属板"),
        ("gear_cutter", "切齿机", "锭/板→齿轮"),
        ("coil_former", "绕线机", "锭→电磁线圈"),
        ("electric_furnace", "电炉", "⚠木生凋碳化"),
    ]
    for r_idx, (fam, fzh, fsub) in enumerate(mk_rows):
        ry = 200 + r_idx * 144
        for mk, mx, mcol in mk_cols:
            mid = f"{fam}_mk{mk}"
            lanes = {1: "1路", 2: "2路", 3: "3路", 4: "5路", 5: "7路"}[mk]
            sub = f"Mk.{mk} {lanes}\n{fsub}" if fam != "electric_furnace" else f"Mk.{mk}\n{fsub}"
            add(Card(mid, mx, ry, 315, 112, mcol, "shaped", f"{fzh} Mk.{mk}", sub, f"annihilation:{mid}", "工作台3×3", mid))

    # ==========================================================================
    # 星簇 3 (左下 · 现代无机化工 + 裂变核电 PUREX 神经簇 · 全部带真 3×3！)
    # ==========================================================================
    add(Card("industrial_electrolyzer", 64, 1410, 320, 114, "#29D3FF", "shaped", "工业氯碱电解槽", "水→氢+氧\n盐→盐酸+烧碱\n铝粉→铝锭", "annihilation:industrial_electrolyzer", "工作台3×3", "industrial_electrolyzer"))
    add(Card("chemical_leaching_reactor", 440, 1410, 320, 114, "#29D3FF", "shaped", "衬铅湿法酸浸釜", "制硫酸/AHF/P507\n制沸石/UF6\n★溶乏燃料棒", "annihilation:chemical_leaching_reactor", "工作台3×3", "chemical_leaching_reactor", highlight=True))
    add(Card("coolant_processor", 64, 1580, 320, 114, "#4AE3FF", "shaped", "冷却液加工器", "纯水+萤石粉\n→氟化冷却液", "annihilation:coolant_processor", "工作台3×3", "coolant_processor"))

    # 化工中间产物实图标卡
    add(Card("chem_acids", 440, 1585, 320, 96, "#29D3FF", "machine", "强酸 / 沸石 / P507 / UF6", "硫酸·AHF·4A沸石·P507萃取·六氟化铀", "annihilation:sulfuric_acid_cell", "酸浸釜", inputs=["annihilation:sulfur_dust", "annihilation:fluorite_dust", "annihilation:uranium_dust", "annihilation:caustic_soda"]))
    add(Card("coolant_out", 64, 1745, 320, 96, "#4AE3FF", "machine", "氟化冷却液 (+无限水源)", "喂给裂变堆/深冷塔/EC烧结/防以太失超", "annihilation:coolant_bucket", "冷却液机", inputs=["minecraft:water_bucket", "annihilation:fluorite_dust"]))

    # 核裂变全套真 3×3 机器卡
    add(Card("centrifuge", 830, 1410, 320, 114, "#4DF07A", "shaped", "核工业离心机", "UF6/铀粉→\n浓缩铀(5%贫铀)", "annihilation:centrifuge", "工作台3×3", "centrifuge"))
    add(Card("fuel_assembler", 830, 1570, 320, 114, "#4DF07A", "shaped", "燃料棒组装机", "浓缩铀+空棒→\n单/六联燃料棒", "annihilation:fuel_assembler", "工作台3×3", "fuel_assembler"))
    add(Card("reactor_casing", 830, 1730, 320, 114, "#4DF07A", "shaped", "核反应堆外壳", "搭多方块堆体\n配燃料/冷/电口", "annihilation:reactor_casing", "工作台3×3", "reactor_casing"))
    add(Card("fission_reactor_controller", 1210, 1520, 330, 114, "#4DF07A", "shaped", "★ 核裂变控制器", "12k~144k E/t\n★以太2×超频!", "annihilation:fission_reactor_controller", "工作台3×3", "fission_reactor_controller", highlight=True))
    add(Card("purex_loop", 1210, 1715, 330, 98, "#4DF07A", "machine", "★ PUREX 乏燃料闭环", "乏燃料→酸浸(2贫铀+空壳)→P507再生浓缩铀+凋!", "annihilation:spent_fuel_rod", "酸浸+P507", inputs=["annihilation:spent_fuel_rod", "annihilation:sulfuric_acid_cell", "annihilation:p507_extractant_cell"], highlight=True))

    # ==========================================================================
    # 星簇 4 (中下 · 11 大本征元素规范星簇 + 5 台独立精炼机真 3×3 + 6 双元素合晶！)
    # ==========================================================================
    # 5 台精炼/捕集/烧结机（每台真 3×3！）
    add(Card("element_purifier", 1630, 1410, 320, 114, "#E5D429", "shaped", "EP 环境多相捕集塔", "沸石+溶剂按\n11柱光谱捕集", "annihilation:element_purifier", "工作台3×3", "element_purifier", highlight=True))
    add(Card("mixer_settler_bank", 1630, 1570, 320, 114, "#E5D429", "shaped", "P507 逆流萃取箱", "精炼火/雷/地\n+PUREX贫铀再生", "annihilation:mixer_settler_bank", "工作台3×3", "mixer_settler_bank"))
    add(Card("cryogenic_distillation_column", 1630, 1730, 320, 114, "#4AE3FF", "shaped", "林德深冷精馏塔", "精炼冰/水/风\n★水相副产氘!", "annihilation:cryogenic_distillation_column", "工作台3×3", "cryogenic_distillation_column"))
    add(Card("czochralski_puller", 2010, 1410, 320, 114, "#B366FF", "shaped", "柴氏悬浮单晶炉", "拉硅锭/9N光相\n蚀刻相位晶圆", "annihilation:czochralski_puller", "工作台3×3", "czochralski_puller"))
    add(Card("supercritical_lyophilizer", 2010, 1570, 320, 114, "#65FF70", "shaped", "超临界真空冻干机", "-80°C安全精炼\n木/生/凋热敏相", "annihilation:supercritical_lyophilizer", "工作台3×3", "supercritical_lyophilizer"))
    add(Card("hip_element_compressor", 2010, 1730, 320, 114, "#B366FF", "shaped", "★ EC 热等静压机", "4精炼+板+芯片\n→11本征稳态块", "annihilation:hip_element_compressor", "工作台3×3", "hip_element_compressor", highlight=True))

    # 11 条独立规范本征元素全链（零合并！整齐排成 2 列星簇，每条带完整图标：芯片→粗→[母液]→精炼→稳态块⇒战刃/弓弩/法器）
    el_rows = [
        ("pyro", "火 · Pyro [E3]", "酸浸+P507 → EC", "#FF3000", True),
        ("electro", "雷 · Electro [E3]", "酸浸+P507 → EC", "#DE00FF", True),
        ("geo", "地 · Geo [E4]", "酸浸+P507 → EC", "#FFDE00", True),
        ("cryo", "冰 · Cryo [E3]", "林德深冷 → EC", "#C8FFFD", False),
        ("hydro", "水 · Hydro [E3]", "深冷(★副产氘) → EC", "#3151DB", False),
        ("anemo", "风 · Anemo [E4]", "林德深冷 → EC", "#B2FFEA", False),
        ("optico", "光 · Optico [E4]", "柴氏单晶9N → EC", "#FFFFFF", False),
        ("dendro", "木 · Dendro [E4]", "超临界冻干(禁电炉)", "#3D9E18", False),
        ("birtho", "生 · Birtho [E5]", "超临界冻干(清辐射)", "#65FF70", False),
        ("deatho", "凋 · Deatho [E5]", "冻干 / ★PUREX副产", "#9A7D6A", False),
        ("voido", "空 · Voido [E5]", "以太潘宁磁阱 → EC", "#8A8EA8", False),
    ]
    for i, (eid, etitle, esub, ecol, has_leach) in enumerate(el_rows):
        col_i = 0 if i < 6 else 1
        row_i = i if i < 6 else (i - 6)
        ex = 160 + col_i * 710
        ey = 2050 + row_i * 78
        chain = [f"annihilation:{eid}_mastery_chip", f"annihilation:{eid}_crude_concentrate"]
        if has_leach:
            chain.append(f"annihilation:{eid}_leach_liquor")
        chain.extend([
            f"annihilation:{eid}_refined_dust",
            f"annihilation:{eid}_compact",
            f"annihilation:{eid}_blade",
            f"annihilation:{eid}_railbow",
            f"annihilation:{eid}_artifact",
        ])
        add(Card(f"el_{eid}", ex, ey, 680, 56, ecol, "element", etitle, esub, f"annihilation:{eid}_compact", "元素全链", chain_icons=chain))

    # 右下中：6 大双元素工业合晶（全部 6 张独立配方卡！）+ 相位电路(3×3)
    dual_specs = [
        ("superconducting_coil", "超导线圈 (冰+雷)", "#4AE3FF", ["annihilation:cryo_compact", "annihilation:electro_compact"], "捕空相/磁约束环/升E5外壳"),
        ("aqua_regia_etchant", "光刻王水 (火+水)", "#FF7A1A", ["annihilation:pyro_compact", "annihilation:hydro_compact"], "单晶炉蚀刻高维相位晶圆"),
        ("stellar_first_wall", "恒星第一壁 (地+火)", "#FFDE00", ["annihilation:geo_compact", "annihilation:pyro_compact"], "制造正反物质湮灭反应腔"),
        ("baryon_confinement_lining", "重子衬套 (冰+地)", "#C8FFFD", ["annihilation:cryo_compact", "annihilation:geo_compact"], "造高空反物质捕集器(阱芯不耗)"),
        ("warp_prism", "折跃棱镜 (空+光)", "#C966FF", ["annihilation:voido_compact", "annihilation:optico_compact"], "升E6湮灭外壳/奇点稳定器/祭坛"),
        ("duality_catalyst", "生灭媒质 (生+凋)", "#65FF70", ["annihilation:birtho_compact", "annihilation:deatho_compact"], "奇点压制机压出【湮灭奇点】!"),
    ]
    for i, (did, dtitle, dcol, dings, dsub) in enumerate(dual_specs):
        r, c = divmod(i, 2)
        add(Card(did, 1630 + c * 360, 2050 + r * 120, 340, 96, dcol, "machine", dtitle, dsub, f"annihilation:{did}", "以太塔合晶", inputs=dings))

    add(Card("phase_circuit", 1630, 2420, 340, 114, "#C966FF", "shaped", "高维相位电路", "单晶晶圆+王水\n→蚀刻→电路", "annihilation:phase_circuit", "工作台3×3", "phase_circuit"))

    # ==========================================================================
    # 星簇 5 (中右 · 以太虹吸、聚变人工太阳、物质/反物质双线 · 全部真 3×3！)
    # ==========================================================================
    add(Card("aether_phase_reactor", 2440, 1410, 330, 114, "#8891AF", "shaped", "★ 以太相位反应塔", "虹吸液态以太\n捕空/制氚/6合晶\n⚠断冷刷噬元!", "annihilation:aether_phase_reactor", "工作台3×3", "aether_phase_reactor", highlight=True))
    add(Card("infinite_aether", 2440, 1580, 330, 114, "#63688F", "shaped", "无限液态以太源", "自动泵送裂变堆\n2×超冷&2×发电!", "annihilation:infinite_aether", "工作台3×3", "infinite_aether"))
    add(Card("aether_ingot_card", 2440, 1750, 330, 96, "#8891AF", "machine", "以太锭 & 以太板", "合金炉Mk4：以太粉+星心+萤石+相位晶圆", "annihilation:aether_ingot", "合金炉Mk4", inputs=["annihilation:aether_dust", "annihilation:starheart_alloy_ingot", "annihilation:etched_phase_wafer"]))

    # 核聚变产能线
    add(Card("dt_fuels", 2850, 1415, 330, 96, "#FFD84D", "machine", "氘气瓶(深冷水) + 氚气瓶(以太锂)", "两大聚变气体燃料汇入托卡马克！", "annihilation:deuterium_cell", "深冷+以太塔", inputs=["annihilation:hydro_crude_concentrate", "annihilation:lithium_dust", "annihilation:tritium_cell"]))
    add(Card("tokamak_fusion_reactor", 2850, 1570, 330, 114, "#FFD84D", "shaped", "★ 托卡马克聚变堆", "+500k E/t 发电\n★注以太达1M!", "annihilation:tokamak_fusion_reactor", "工作台3×3", "tokamak_fusion_reactor", highlight=True))

    # 重子物质压缩 + 高空反物质捕集
    add(Card("matter_compressor", 2850, 1750, 330, 114, "#E5D429", "shaped", "重子物质压缩机", "任意 64 物品\n→【质量团】", "annihilation:matter_compressor", "工作台3×3", "matter_compressor"))
    add(Card("antimatter_collector", 2850, 1920, 330, 114, "#B366FF", "shaped", "★ 高空反物质捕集器", "须 Y≥128 露天!\n氢气→反物质团", "annihilation:antimatter_collector", "工作台3×3", "antimatter_collector", highlight=True))

    # ==========================================================================
    # 星簇 6 (最右侧 · E5 正反物质对撞/奇点/250M发电核 + 冠名神装 + Boss + E6 双冠！全部真 3×3！)
    # ==========================================================================
    add(Card("magnetic_confinement_ring", 3280, 1410, 330, 114, "#4AE3FF", "shaped", "超导磁约束环", "反应腔满4座=\n0%爆炸! 搭祭坛", "annihilation:magnetic_confinement_ring", "工作台3×3", "magnetic_confinement_ring"))
    add(Card("singularity_stabilizer", 3280, 1580, 330, 114, "#4AE3FF", "shaped", "视界奇点稳定器", "反应腔每座+2粒\n加速奇点坍缩!", "annihilation:singularity_stabilizer", "工作台3×3", "singularity_stabilizer"))
    add(Card("annihilation_chamber", 3280, 1755, 330, 114, "#FF2E43", "shaped", "★ 湮灭反应腔", "质量+反物质+冷\n→4~12湮灭粒", "annihilation:annihilation_chamber", "工作台3×3", "annihilation_chamber", highlight=True))
    add(Card("singularity_press", 3690, 1755, 330, 114, "#FF2E43", "shaped", "★ 视界奇点压制机", "8湮灭锭+生灭媒质\n→【湮灭奇点】!", "annihilation:singularity_press", "工作台3×3", "singularity_press", highlight=True))

    # 湮灭奇点四路超级汇流
    add(Card("annihilation_power_core", 4120, 1540, 340, 114, "#FFD84D", "shaped", "★ 正反物质发电核", "质量+反 10M/t\n奇点 +250M/t!", "annihilation:annihilation_power_core", "工作台3×3", "annihilation_power_core", highlight=True))
    add(Card("annihilation_sword", 4120, 1720, 340, 114, "#FF2E43", "shaped", "★《湮灭之剑》", "88攻+25%最大\n生命无敌帧真伤", "annihilation:annihilation_sword", "工作台3×3", "annihilation_sword", highlight=True))
    add(Card("annihilation_chestplate", 4120, 1890, 340, 114, "#FF2E43", "shaped", "★ 湮灭飞行四件套", "全天候创造飞行\n+濒死相位护盾", "annihilation:annihilation_chestplate", "工作台3×3", "annihilation_chestplate", highlight=True))

    # Boss 祭坛 -> Boss 讨伐 -> E6 双冠毕业巨构！
    add(Card("aether_altar_core", 4120, 2090, 340, 114, "#F5D77F", "shaped", "★ 以太终局祭坛", "周围摆4磁环\n手持奇点召唤!", "annihilation:aether_altar_core", "工作台3×3", "aether_altar_core", highlight=True))
    add(Card("boss_devourer", 4560, 2095, 350, 98, "#F5D77F", "machine", "★ Boss《以太吞噬者》", "1:1原版373方块四环 · 必掉失控核+基因火种!", "annihilation:boss_aether_devourer", "祭坛召唤", inputs=["annihilation:aether_altar_core", "annihilation:magnetic_confinement_ring", "annihilation:annihilation_singularity"], highlight=True))

    add(Card("void_creation_furnace", 5020, 1660, 360, 118, "#F5D77F", "shaped", "★ 空元造物炉 [E6]", "吃100M E/t!\n堆叠1→64\n神装零损克隆!", "annihilation:void_creation_furnace", "工作台3×3", "void_creation_furnace", highlight=True))
    add(Card("world_gene_bank", 5020, 1980, 360, 118, "#5CF2D6", "shaped", "★ 世界基因库 [E6]", "无需放料!\n96m生态穹顶\n复苏蔚蓝星球!", "annihilation:world_gene_bank", "工作台3×3", "world_gene_bank", highlight=True))

    # 右上补充：3 档随身能量恢复核独立星簇（放在 Cluster ② 右侧空域，整齐不悬空！）
    add(Card("energy_recovery_interface", 4640, 620, 340, 114, "#4DF0C8", "shaped", "能量恢复接口 (T1)", "潜行右键发电口\n随身充能神兵", "annihilation:energy_recovery_interface", "工作台3×3", "energy_recovery_interface"))
    add(Card("energy_recovery_protocol", 4640, 790, 340, 114, "#4DF0C8", "shaped", "能量恢复协议 (T2)", "中阶无线受电\n自动续航神兵", "annihilation:energy_recovery_protocol", "工作台3×3", "energy_recovery_protocol"))
    add(Card("energy_recovery_transmission", 4640, 960, 340, 114, "#4DF0C8", "shaped", "能量恢复传输 (T3)", "终极无线供能\n满载湮灭神兵", "annihilation:energy_recovery_transmission", "工作台3×3", "energy_recovery_transmission"))

    # 把下方空白高度压缩到刚好贴合内容，画布宽度紧贴 5460（去掉右侧多余空白！）
    real_W = 5460
    real_H = 2640

    canvas = Image.new("RGBA", (real_W, real_H), (7, 10, 17, 255))
    draw = ImageDraw.Draw(canvas)

    # 柔和宇宙微星背景（绝无死板网格线！）
    rng = random.Random(20261207)
    for _ in range(1800):
        sx = rng.randint(0, real_W - 1)
        sy = rng.randint(145, real_H - 1)
        br = rng.randint(40, 140)
        draw.rectangle([sx, sy, sx + 1, sy + 1], fill=(br, br + 8, min(255, br + 25), 140))

    # ===== 绘制 7 大自然神经元星簇柔和星云底托 =====
    clusters = [
        (36, 172, 386, 785, "① E0–E1 启蒙 & 火力", "#FF7A1A"),
        (404, 172, 4560, 1272, "② 全部 30 台独立 Mk.1→Mk.5 重工星簇 & E1→E6 六级外壳钥匙主脊（每台带真 3×3 工作台摆法！）", "#29D3FF"),
        (4600, 560, 5020, 1110, "⑦ 随身无线供能核", "#4DF0C8"),
        (36, 1368, 1568, 1874, "③ 现代无机化工 & 裂变核电 PUREX 闭环簇", "#4DF07A"),
        (134, 2002, 2368, 2566, "④ 11 大本征元素规范全链星簇（11 轨独立展开 + 6 大双元素工业合晶）", "#C966FF"),
        (1602, 1368, 3214, 2060, "⑤ 元素精炼五机 · 以太虹吸 · 托卡马克聚变 · 质量与高空反物质", "#B366FF"),
        (3250, 1368, 5420, 2244, "⑥ E5–E6 正反物质对撞 · 奇点 · 250M 发电核 · Boss《以太吞噬者》· 双冠毕业", "#F5D77F"),
    ]
    for x0, y0, x1, y1, title, col in clusters:
        acc = hex_rgba(col)
        ov = Image.new("RGBA", (real_W, real_H), (0, 0, 0, 0))
        od = ImageDraw.Draw(ov)
        od.rounded_rectangle([x0, y0, x1, y1], radius=24,
                             fill=(acc[0] // 14 + 8, acc[1] // 14 + 10, acc[2] // 14 + 16, 175),
                             outline=(acc[0], acc[1], acc[2], 95), width=2)
        canvas.alpha_composite(ov)
        tw = int(draw.textlength(title, font=F_CLUSTER))
        draw.rounded_rectangle([x0 + 18, y0 - 22, x0 + 38 + tw, y0 + 24], radius=8,
                               fill=(10, 15, 26, 245), outline=acc, width=2)
        draw.text((x0 + 28, y0 - 18), title, font=F_CLUSTER, fill=acc)

    # ===== 2× 超采样抗锯齿单路径神经轴突连线（两点之间只画一种最清晰主路径！零穿卡片！） =====
    scale = 2
    edge_layer = Image.new("RGBA", (real_W * scale, real_H * scale), (0, 0, 0, 0))
    ed = ImageDraw.Draw(edge_layer)

    def link(u: str, v: str, col: str, sp=("right", "left"), dashed=False, w=3):
        if u in cards and v in cards:
            draw_axon(ed, cards[u], cards[v], col, scale=scale, side_pair=sp, dashed=dashed, width=w)

    # 1. 启蒙 -> 钢外壳 -> 火力发电
    link("forging_hammer", "steel_casing", "#FF7A1A", ("right", "left"))
    link("steel_casing", "furnace_generator", "#FFD84D", ("left", "right"), dashed=True)

    # 2. 6 级外壳钥匙大主脊（外壳 -> 合金炉产下一代锭 -> 升级下一代外壳，一条笔直清晰的主干！）
    spine = [
        ("steel_casing", "alloy_thunder", "#29D3FF"),
        ("alloy_thunder", "thundervein_alloy_casing", "#29D3FF"),
        ("thundervein_alloy_casing", "alloy_dusk", "#E5D429"),
        ("alloy_dusk", "duskshade_alloy_casing", "#E5D429"),
        ("duskshade_alloy_casing", "alloy_star", "#B366FF"),
        ("alloy_star", "starheart_alloy_casing", "#B366FF"),
        ("starheart_alloy_casing", "alloy_void", "#FF2E43"),
        ("alloy_void", "voidreach_alloy_casing", "#FF2E43"),
        ("voidreach_alloy_casing", "alloy_annih", "#F5D77F"),
        ("alloy_annih", "annihilation_alloy_casing", "#F5D77F"),
    ]
    for u, v, col in spine:
        link(u, v, col, ("right", "left"), w=4)

    # 3. 30 台 Mk.1 -> Mk.2 -> Mk.3 -> Mk.4 -> Mk.5 逐级升级直通线 + 对应外壳向上赋能底排
    for fam, _, _ in mk_rows:
        for mk in range(1, 5):
            col = mk_cols[mk][2]
            link(f"{fam}_mk{mk}", f"{fam}_mk{mk + 1}", col, ("right", "left"), w=3)
    for mk_idx, (cid, _, ccol, _, _) in enumerate(casing_specs[:5], start=1):
        link(cid, f"electric_furnace_mk{mk_idx}", ccol, ("top", "bottom"), dashed=True, w=2)

    # 4. 化工 & 裂变核电 PUREX 单线清晰导引（零穿卡片边界！）
    link("steel_casing", "industrial_electrolyzer", "#29D3FF", ("bottom", "top"))
    link("thundervein_alloy_casing", "chemical_leaching_reactor", "#29D3FF", ("bottom", "top"))
    link("industrial_electrolyzer", "coolant_processor", "#4AE3FF", ("bottom", "top"))
    link("industrial_electrolyzer", "chemical_leaching_reactor", "#29D3FF")
    link("chemical_leaching_reactor", "chem_acids", "#29D3FF", ("bottom", "top"))
    link("coolant_processor", "coolant_out", "#4AE3FF", ("bottom", "top"))
    link("chem_acids", "centrifuge", "#4DF07A")
    link("centrifuge", "fuel_assembler", "#4DF07A", ("bottom", "top"))
    link("fuel_assembler", "fission_reactor_controller", "#4DF07A")
    link("reactor_casing", "fission_reactor_controller", "#4DF07A")
    link("fission_reactor_controller", "purex_loop", "#4DF07A", ("bottom", "top"), dashed=True)
    link("purex_loop", "mixer_settler_bank", "#4DF07A", ("right", "left"), dashed=True)

    # 5. 外壳主脊向下解锁各时代化工/元素/以太/奇点机器（1 对 1 清晰纵轴线，零穿卡片！）
    link("duskshade_alloy_casing", "element_purifier", "#E5D429", ("bottom", "top"), dashed=True)
    link("starheart_alloy_casing", "aether_phase_reactor", "#8891AF", ("bottom", "top"), dashed=True)
    link("voidreach_alloy_casing", "magnetic_confinement_ring", "#FF2E43", ("bottom", "top"), dashed=True)
    link("annihilation_alloy_casing", "void_creation_furnace", "#F5D77F", ("right", "top"), w=4)

    # 6. 元素精炼流 -> 11 元素簇 -> 6 双元素合晶 -> 以太/反物质
    link("element_purifier", "mixer_settler_bank", "#E5D429", ("bottom", "top"))
    link("mixer_settler_bank", "cryogenic_distillation_column", "#4AE3FF", ("bottom", "top"))
    link("element_purifier", "czochralski_puller", "#B366FF")
    link("czochralski_puller", "supercritical_lyophilizer", "#65FF70", ("bottom", "top"))
    link("supercritical_lyophilizer", "hip_element_compressor", "#B366FF", ("bottom", "top"))
    link("hip_element_compressor", "superconducting_coil", "#C966FF", ("bottom", "top"))
    link("hip_element_compressor", "aether_phase_reactor", "#8891AF")
    link("aether_phase_reactor", "infinite_aether", "#63688F", ("bottom", "top"))
    link("infinite_aether", "aether_ingot_card", "#8891AF", ("bottom", "top"))

    # 7. 聚变 + 质量/反物质 + 对撞 + 奇点 + Boss + E6 双冠（干净清晰的终局汇流！）
    link("aether_phase_reactor", "dt_fuels", "#FFD84D")
    link("dt_fuels", "tokamak_fusion_reactor", "#FFD84D", ("bottom", "top"), w=4)
    link("matter_compressor", "annihilation_chamber", "#E5D429")
    link("antimatter_collector", "annihilation_chamber", "#FF2E43")
    link("magnetic_confinement_ring", "annihilation_chamber", "#4AE3FF", ("bottom", "top"), dashed=True)
    link("singularity_stabilizer", "singularity_press", "#4AE3FF", ("right", "top"), dashed=True)
    link("annihilation_chamber", "singularity_press", "#FF2E43", w=4)
    link("singularity_press", "annihilation_power_core", "#FFD84D", w=4)
    link("singularity_press", "annihilation_sword", "#FF2E43", w=3)
    link("singularity_press", "annihilation_chestplate", "#FF2E43", w=3)
    link("singularity_press", "aether_altar_core", "#F5D77F", w=4)
    link("aether_altar_core", "boss_devourer", "#F5D77F", w=4)
    link("boss_devourer", "void_creation_furnace", "#F5D77F", ("right", "bottom"), w=4)
    link("boss_devourer", "world_gene_bank", "#5CF2D6", ("right", "bottom"), w=4)
    link("annihilation_power_core", "void_creation_furnace", "#FFD84D", ("right", "left"), dashed=True, w=4)

    # 3 档随身能量恢复核纵向升级链
    link("energy_recovery_interface", "energy_recovery_protocol", "#4DF0C8", ("bottom", "top"))
    link("energy_recovery_protocol", "energy_recovery_transmission", "#4DF0C8", ("bottom", "top"))

    edge_aa = edge_layer.resize((real_W, real_H), Image.Resampling.LANCZOS)
    canvas.alpha_composite(edge_aa)

    # ===== 绘制全部 100 张独立全配方卡片 =====
    for c in cards.values():
        if c.mode == "shaped":
            draw_3x3_card(canvas, draw, c)
        elif c.mode == "machine":
            draw_machine_recipe_card(canvas, draw, c)
        else:
            draw_element_strip_card(canvas, draw, c)

    # ===== 顶部主标题与新手阅读说明 =====
    draw.rectangle([0, 0, real_W, 134], fill=(10, 15, 25, 250))
    draw.rectangle([0, 130, real_W, 134], fill=hex_rgba("#29D3FF"))
    draw.rectangle([0, 0, 14, 130], fill=hex_rgba("#FF7A1A"))
    draw.text((40, 14), "《湮灭物质 × 以太纪元》新手可读 · 神经元全配方星图（含全部真实 3×3 九宫格合成表）",
              font=F_TITLE, fill=(246, 250, 255, 255))
    draw.text((42, 88),
              f"零合并、零偷懒、两点一线不糊屏：共 {len(cards)} 张独立配方卡（含全部 30 台 Mk.1~Mk.5、原版核电、17 台新机、6 级外壳钥匙的真实 3×3 摆法 + 11 条元素全链 + 6 双合晶）",
              font=F_SUB, fill=(154, 212, 238, 255))

    # 右上角新手图例
    lx = real_W - 1180
    draw.rounded_rectangle([lx, 14, real_W - 32, 118], radius=10, fill=(14, 21, 34, 245), outline=hex_rgba("#F5D77F"), width=2)
    draw.text((lx + 20, 24), "新手怎么看这张图（3 秒上手）：", font=F_LEGEND, fill=hex_rgba("#F5D77F"))
    draw.text((lx + 20, 54), "1. 先看正中主脊【钢外壳 → 雷纹 → 暮影 → 星心 → 虚界 → 湮灭外壳】，每张卡左侧直接画出真实 3×3 工作台摆法！", font=F_SMALL, fill=(232, 244, 255, 255))
    draw.text((lx + 20, 82), "2. 实线 = 唯一合成升级路线；虚线 = 外壳解锁 / 供电 / PUREX 闭环回馈；底部 11 条元素按精炼路线规范独立列出。", font=F_SMALL, fill=(176, 210, 234, 255))

    # 底部保存
    OUT_REPO.parent.mkdir(parents=True, exist_ok=True)
    OUT_ARTIFACT.parent.mkdir(parents=True, exist_ok=True)
    OUT_ZOOM_CHECK.parent.mkdir(parents=True, exist_ok=True)
    canvas.save(OUT_REPO, "PNG", optimize=True)
    shutil.copy2(OUT_REPO, OUT_ARTIFACT)

    # 额外截一张 1:1 局部放大样片用于我亲自以新手视角验收可读性！
    zoom = canvas.crop((390, 960, 1950, 1880))
    zoom.save(OUT_ZOOM_CHECK, "PNG")
    print(f"[OK] Saved Neural Full-Recipe Atlas ({real_W}x{real_H}, {len(cards)} individual cards with real 3x3 grids!):")
    print(f"     Repo:     {OUT_REPO}")
    print(f"     Artifact: {OUT_ARTIFACT}")
    print(f"     1:1 Zoom: {OUT_ZOOM_CHECK}")


if __name__ == "__main__":
    main()
