#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
《湮灭物质 × 以太纪元》全分支完整科技树高清信息图生成器（4K 3840×2480）：
- 使用 100% 模组实机像素图标（自动截取动画条第 1 帧并用 NEAREST 锐利放大）；
- 完整覆盖全部 E0~E6 时代、6 级外壳阶梯钥匙链、全部 56 台机器/发电/无限源方块、
  裂变核电 PUREX 闭环、托卡马克聚变 & 正反物质发电核、11 本征元素 4 大精炼线、
  36 神兵 & 55 双元素反应、6 大独立建模生物生态与 E6 双冠毕业；
- 严格使用开源免费可商用字体（得意黑 Smiley Sans + 思源黑体 Source Han Sans SC / Noto Sans SC），
  零微软雅黑、零商业受限字体。
"""

from __future__ import annotations
import math
import shutil
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
RES_TEX = ROOT / "src" / "main" / "resources" / "assets" / "annihilation" / "textures"
GEN_TEX = ROOT / "src" / "main" / "generated" / "assets" / "annihilation" / "textures"

OUT_REPO = ROOT / "docs" / "TECH_TREE.png"
OUT_ARTIFACT = Path(
    r"C:\Users\29563\.gemini\antigravity-cli\brain\461b8c0c-0aab-4bb1-8aea-c3b36b831f2d\tech_tree_colleague.png"
)

# 严格使用已安装的免费可商用开源字体
FONT_DISPLAY = r"C:\Users\29563\AppData\Local\Microsoft\Windows\Fonts\SmileySans-Oblique.ttf"
FONT_SANS = r"C:\Users\29563\AppData\Local\Microsoft\Windows\Fonts\SourceHanSansSC-Regular-2.otf"
FONT_BOLD = r"C:\Windows\Fonts\NotoSansSC-VF.ttf"

W, H = 3840, 2480


def load_font(path: str, size: int, bold: bool = False) -> ImageFont.FreeTypeFont:
    f = ImageFont.truetype(path, size)
    if bold and hasattr(f, "set_variation_by_axes"):
        try:
            f.set_variation_by_axes([700])
        except Exception:
            pass
    return f


F_TITLE = load_font(FONT_DISPLAY, 54)
F_SUB = load_font(FONT_SANS, 22)
F_ERA = load_font(FONT_DISPLAY, 34)
F_ERA_SUB = load_font(FONT_SANS, 17)
F_SEC = load_font(FONT_BOLD, 18, bold=True)
F_NODE = load_font(FONT_BOLD, 17, bold=True)
F_SMALL = load_font(FONT_SANS, 14)
F_TINY = load_font(FONT_SANS, 13)
F_BADGE = load_font(FONT_BOLD, 14, bold=True)

ICON_CACHE: dict[tuple[str, int], Image.Image] = {}


def load_icon(tex_rel: str, size: int = 40) -> Image.Image:
    """加载模组真实贴图（自动搜索 resources 与 generated，动画条自动取第 1 帧 16x16）。"""
    key = (tex_rel, size)
    if key in ICON_CACHE:
        return ICON_CACHE[key]
    found = None
    candidates = [tex_rel]
    if "/" not in tex_rel:
        candidates = [
            f"block/{tex_rel}_front_lit.png",
            f"block/{tex_rel}_front.png",
            f"block/{tex_rel}.png",
            f"item/{tex_rel}.png",
        ]
    for c in candidates:
        for base in (RES_TEX, GEN_TEX):
            p = base / c
            if p.exists():
                found = p
                break
        if found:
            break
    if not found:
        raise FileNotFoundError(f"Missing mod icon texture for: {tex_rel} (tried {candidates})")

    with Image.open(found) as im:
        im = im.convert("RGBA")
        w, h = im.size
        # 动画帧长条图取第 1 帧正方形
        if h > w and h % w == 0:
            im = im.crop((0, 0, w, w))
        elif w == 592 and h == 592:
            # 特殊：用户原版以太吞噬者贴图取中心亮色纹样切片或保持缩放
            im = im.resize((size, size), Image.Resampling.LANCZOS)
            ICON_CACHE[key] = im
            return im
        im = im.resize((size, size), Image.Resampling.NEAREST)
        ICON_CACHE[key] = im
        return im


def hex_rgba(h: str, a: int = 255) -> tuple[int, int, int, int]:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), a)


def draw_chamfer_box(draw: ImageDraw.ImageDraw, x0: int, y0: int, x1: int, y1: int,
                     fill, outline, ch: int = 8, width: int = 2):
    pts = [
        (x0 + ch, y0), (x1 - ch, y0), (x1, y0 + ch), (x1, y1 - ch),
        (x1 - ch, y1), (x0 + ch, y1), (x0, y1 - ch), (x0, y0 + ch),
    ]
    draw.polygon(pts, fill=fill, outline=outline)
    if width > 1:
        draw.line(pts + [pts[0]], fill=outline, width=width)


def draw_arrow(draw: ImageDraw.ImageDraw, p0: tuple[int, int], p1: tuple[int, int],
               color, width: int = 3, dashed: bool = False):
    x0, y0 = p0
    x1, y1 = p1
    if not dashed:
        draw.line([(x0, y0), (x1, y1)], fill=color, width=width)
    else:
        dx, dy = x1 - x0, y1 - y0
        dist = math.hypot(dx, dy)
        if dist < 1:
            return
        step = 14
        ux, uy = dx / dist, dy / dist
        pos = 0.0
        while pos < dist - 8:
            seg_end = min(dist - 6, pos + 8)
            draw.line(
                [(x0 + ux * pos, y0 + uy * pos), (x0 + ux * seg_end, y0 + uy * seg_end)],
                fill=color, width=width,
            )
            pos += step
    # 箭头头部
    ang = math.atan2(y1 - y0, x1 - x0)
    ah = 11
    a1 = (x1 - ah * math.cos(ang - 0.42), y1 - ah * math.sin(ang - 0.42))
    a2 = (x1 - ah * math.cos(ang + 0.42), y1 - ah * math.sin(ang + 0.42))
    draw.polygon([(x1, y1), a1, a2], fill=color)


def draw_poly_arrow(draw: ImageDraw.ImageDraw, pts: list[tuple[int, int]], color, width: int = 3, dashed: bool = False):
    for i in range(len(pts) - 1):
        if i == len(pts) - 2:
            draw_arrow(draw, pts[i], pts[i + 1], color, width=width, dashed=dashed)
        else:
            if not dashed:
                draw.line([pts[i], pts[i + 1]], fill=color, width=width)
            else:
                x0, y0 = pts[i]
                x1, y1 = pts[i + 1]
                dx, dy = x1 - x0, y1 - y0
                dist = math.hypot(dx, dy)
                if dist >= 1:
                    ux, uy = dx / dist, dy / dist
                    pos = 0.0
                    while pos < dist:
                        seg_end = min(dist, pos + 8)
                        draw.line([(x0 + ux * pos, y0 + uy * pos), (x0 + ux * seg_end, y0 + uy * seg_end)],
                                  fill=color, width=width)
                        pos += 14


def paste_icon_framed(canvas: Image.Image, draw: ImageDraw.ImageDraw, icon_id: str,
                      x: int, y: int, size: int, border_col, bg_col=(14, 19, 28, 255)):
    pad = 4
    draw.rectangle([x, y, x + size + pad * 2, y + size + pad * 2], fill=bg_col, outline=border_col, width=2)
    ic = load_icon(icon_id, size)
    canvas.paste(ic, (x + pad, y + pad), ic)


def draw_section_header(draw: ImageDraw.ImageDraw, x: int, y: int, w: int, title: str, accent):
    draw.rectangle([x, y, x + 5, y + 22], fill=accent)
    draw.rectangle([x + 6, y, x + w, y + 22], fill=(accent[0] // 7 + 10, accent[1] // 7 + 12, accent[2] // 7 + 16, 255))
    draw.text((x + 14, y + 1), title, font=F_SEC, fill=(236, 245, 255, 255))


def draw_machine_card(canvas: Image.Image, draw: ImageDraw.ImageDraw,
                      x: int, y: int, w: int, h: int,
                      icon_id: str, title: str, line1: str, line2: str,
                      accent, highlight: bool = False):
    bg = (22, 28, 40, 255) if highlight else (13, 18, 26, 255)
    bd = accent if highlight else (accent[0] // 2 + 24, accent[1] // 2 + 24, accent[2] // 2 + 24, 255)
    draw_chamfer_box(draw, x, y, x + w, y + h, bg, bd, ch=6, width=2 if highlight else 1)
    if highlight:
        draw.rectangle([x + 6, y, x + w - 6, y + 3], fill=accent)
    ic_sz = 44 if h >= 76 else 36
    iy = y + (h - (ic_sz + 8)) // 2
    paste_icon_framed(canvas, draw, icon_id, x + 8, iy, ic_sz, accent)
    tx = x + 8 + ic_sz + 14
    draw.text((tx, y + 7), title, font=F_NODE, fill=(246, 250, 255, 255))
    draw.text((tx, y + 30), line1, font=F_SMALL, fill=accent if highlight else (175, 208, 232, 255))
    if line2:
        draw.text((tx, y + 49), line2, font=F_TINY, fill=(142, 162, 184, 255))


def draw_mk_grid(canvas: Image.Image, draw: ImageDraw.ImageDraw,
                 x: int, y: int, w: int, mk: int, accent, subtitle: str):
    """在每个时代列中绘制完整的 6 台 Mk.X 重工机器（3列×2行真实图标）。"""
    draw_section_header(draw, x, y, w, f"基础重工产线 Mk.{mk}（6台 · {subtitle}）", accent)
    items = [
        (f"crusher_mk{mk}", f"粉碎机 Mk.{mk}"),
        (f"alloy_smelter_mk{mk}", f"合金炉 Mk.{mk}"),
        (f"plate_press_mk{mk}", f"压板机 Mk.{mk}"),
        (f"gear_cutter_mk{mk}", f"切齿机 Mk.{mk}"),
        (f"coil_former_mk{mk}", f"绕线机 Mk.{mk}"),
        (f"electric_furnace_mk{mk}", f"电炉 Mk.{mk}"),
    ]
    cols = 3
    gap_x, gap_y = 6, 6
    cw = (w - gap_x * (cols - 1)) // cols
    ch = 68
    start_y = y + 28
    for idx, (mid, label) in enumerate(items):
        r, c = divmod(idx, cols)
        cx = x + c * (cw + gap_x)
        cy = start_y + r * (ch + gap_y)
        draw_chamfer_box(draw, cx, cy, cx + cw, cy + ch, (12, 17, 24, 255),
                         (accent[0] // 2 + 16, accent[1] // 2 + 16, accent[2] // 2 + 16, 255), ch=4, width=1)
        paste_icon_framed(canvas, draw, mid, cx + 6, cy + 12, 36, accent)
        # 文字居中放右侧
        tx = cx + 52
        parts = label.split(" ")
        draw.text((tx, cy + 14), parts[0], font=F_SMALL, fill=(235, 245, 255, 255))
        draw.text((tx, cy + 35), parts[1], font=F_BADGE, fill=accent)
    return start_y + 2 * ch + gap_y


def main():
    canvas = Image.new("RGBA", (W, H), (7, 10, 16, 255))
    draw = ImageDraw.Draw(canvas)

    # 背景 UEG 精密工程网格
    for gx in range(0, W, 40):
        draw.line([(gx, 0), (gx, H)], fill=(13, 19, 29, 255), width=1)
    for gy in range(0, H, 40):
        draw.line([(0, gy), (W, gy)], fill=(13, 19, 29, 255), width=1)

    # ===== 顶栏标题横幅 =====
    draw.rectangle([0, 0, W, 128], fill=(11, 16, 25, 255))
    draw.rectangle([0, 124, W, 128], fill=hex_rgba("#29D3FF"))
    draw.rectangle([0, 0, 14, 124], fill=hex_rgba("#FF7A1A"))
    draw.text((38, 16), "《湮灭物质 × 以太纪元》全分支完整科技树  //  E0–E6 阶梯钥匙链 · 全部 56 台机器总览",
              font=F_TITLE, fill=(240, 248, 255, 255))
    draw.text((40, 82),
              "核心逻辑：每一代合金外壳均由上一代外壳升级而来，是解锁下一时代全套机器的唯一钥匙；全面打通【重工冶金 × 裂变核电 PUREX × 现代化工 × 11元素55反应 × 核聚变/正反物质发电 × E6终局】",
              font=F_SUB, fill=(142, 196, 224, 255))

    # 右上角图例卡片
    lx0, ly0, lx1, ly1 = 2940, 14, 3805, 112
    draw_chamfer_box(draw, lx0, ly0, lx1, ly1, (16, 22, 34, 255), hex_rgba("#29D3FF"), ch=8, width=2)
    draw.text((lx0 + 18, ly0 + 10), "图例 / 线路标识", font=F_SEC, fill=(235, 245, 255, 255))
    draw_arrow(draw, (lx0 + 18, ly0 + 48), (lx0 + 96, ly0 + 48), hex_rgba("#FFFFFF"), width=4)
    draw.text((lx0 + 108, ly0 + 38), "外壳阶梯钥匙链 (E1→E6 强制升级)", font=F_SMALL, fill=(232, 242, 252, 255))
    draw_arrow(draw, (lx0 + 440, ly0 + 48), (lx0 + 518, ly0 + 48), hex_rgba("#FFD84D"), width=4, dashed=True)
    draw.text((lx0 + 530, ly0 + 38), "能源产能跃迁线 (最高 250M E/t)", font=F_SMALL, fill=hex_rgba("#FFD84D"))
    draw_arrow(draw, (lx0 + 18, ly0 + 80), (lx0 + 96, ly0 + 80), hex_rgba("#4DF0C8"), width=3, dashed=True)
    draw.text((lx0 + 108, ly0 + 70), "跨系统深度耦合 (PUREX / 氘氚聚变 / 液态以太2×超频 / 水生核辐射净化)", font=F_SMALL, fill=hex_rgba("#4DF0C8"))

    # ===== 定义 7 个时代纵列坐标与 UEG 色票 =====
    eras = [
        ("E0", "手工业", "E0 // HAND", 36, 266, "#8B9EB3", "#0D121A"),
        ("E1", "初代重工业", "E1 // MK.I", 316, 464, "#FF7A1A", "#15110E"),
        ("E2", "电化学纪元", "E2 // MK.II", 794, 504, "#29D3FF", "#0B131C"),
        ("E3", "裂变与聚变", "E3 // NUC·FUS", 1312, 678, "#E5D429", "#12150D"),
        ("E4", "以太与芯片", "E4 // AETHER", 2004, 650, "#B366FF", "#120D1C"),
        ("E5", "奇点与湮灭", "E5 // ANNIH", 2668, 580, "#FF2E43", "#180C12"),
        ("E6", "星耀终局", "E6 // GENESIS", 3262, 542, "#EAF2FF", "#111520"),
    ]

    col_top, col_bot = 144, 1986
    era_boxes: dict[str, tuple[int, int, int, int, tuple[int, int, int, int]]] = {}
    for code, name, badge, cx, cw, acc_hex, bg_hex in eras:
        acc = hex_rgba(acc_hex)
        bg = hex_rgba(bg_hex)
        era_boxes[code] = (cx, col_top, cx + cw, col_bot, acc)
        draw_chamfer_box(draw, cx, col_top, cx + cw, col_bot, bg, (acc[0] // 2, acc[1] // 2, acc[2] // 2, 255), ch=10, width=2)
        # 时代顶帽
        draw.rectangle([cx + 2, col_top + 2, cx + cw - 2, col_top + 56], fill=(acc[0] // 5 + 10, acc[1] // 5 + 10, acc[2] // 5 + 14, 255))
        draw.rectangle([cx + 2, col_top + 2, cx + cw - 2, col_top + 6], fill=acc)
        draw.text((cx + 14, col_top + 10), f"{code} · {name}", font=F_ERA, fill=(246, 250, 255, 255))
        bw = draw.textlength(badge, font=F_ERA_SUB) + 18
        bx = cx + cw - int(bw) - 10
        draw.rectangle([bx, col_top + 16, bx + int(bw), col_top + 42], fill=acc)
        text_dark = (10, 14, 20, 255)
        draw.text((bx + 9, col_top + 19), badge, font=F_ERA_SUB, fill=text_dark)

    # 记录关键节点锚点用于绘制发光连接线
    anchors: dict[str, tuple[int, int, int, int]] = {}  # id -> (x, y, w, h)

    def reg_card(aid: str, x: int, y: int, w: int, h: int, icon_id: str,
                 title: str, l1: str, l2: str, accent, highlight: bool = False):
        draw_machine_card(canvas, draw, x, y, w, h, icon_id, title, l1, l2, accent, highlight=highlight)
        anchors[aid] = (x, y, w, h)
        return y + h

    # ==================== COL 0: E0 手工业 ====================
    cx, _, cx1, _, acc0 = era_boxes["E0"]
    iw = (cx1 - cx) - 24
    ix = cx + 12
    y = col_top + 72
    draw_section_header(draw, ix, y, iw, "手工加工工具 (3件)", acc0)
    y += 30
    y = reg_card("tool_hammer", ix, y, iw, 74, "forging_hammer", "锻造锤", "手工敲制初代金属板", "1000 耐久不消耗", acc0) + 10
    y = reg_card("tool_file", ix, y, iw, 74, "file", "锉刀", "手工修锉铁齿轮", "1000 耐久不消耗", acc0) + 10
    y = reg_card("tool_pliers", ix, y, iw, 74, "pliers", "钳子", "手工绕制铜/铁线圈", "1000 耐久不消耗", acc0) + 24

    draw_section_header(draw, ix, y, iw, "10 大工业矿脉", acc0)
    y += 30
    ores = [
        ("tin_ore", "锡矿"), ("silver_ore", "银矿"), ("aluminium_ore", "铝矿"), ("lead_ore", "铅矿"),
        ("nickel_ore", "镍矿"), ("cobalt_ore", "钴矿"), ("chromium_ore", "铬矿"), ("tungsten_ore", "钨矿"),
        ("uranium_ore", "铀矿"), ("fluorite_ore", "萤石"),
    ]
    ow = (iw - 6) // 2
    for idx, (oid, oname) in enumerate(ores):
        r, c = divmod(idx, 2)
        ox = ix + c * (ow + 6)
        oy = y + r * 54
        draw_chamfer_box(draw, ox, oy, ox + ow, oy + 48, (14, 19, 28, 255), (60, 74, 92, 255), ch=4, width=1)
        paste_icon_framed(canvas, draw, oid, ox + 5, oy + 5, 30, acc0)
        draw.text((ox + 48, oy + 14), oname, font=F_SMALL, fill=(228, 238, 248, 255))
    y += 5 * 54 + 24

    draw_section_header(draw, ix, y, iw, "高碳冶钢起点", acc0)
    y += 30
    y = reg_card("e0_steel", ix, y, iw, 80, "steel_ingot", "钢锭 / 钢块", "铁 + 煤炭烧炼", "锻造初代 E1 钢外壳", acc0, highlight=True) + 18

    # 左侧玩法提示小卡
    draw_chamfer_box(draw, ix, y, ix + iw, col_bot - 16, (12, 18, 28, 255), (72, 92, 118, 255), ch=8, width=1)
    draw.text((ix + 12, y + 12), "生存开荒指引", font=F_SEC, fill=hex_rgba("#29D3FF"))
    tips0 = [
        "1. 挖矿+手工工具打制",
        "   铁齿轮、铁线圈、钢板",
        "2. 合成【钢外壳】解锁",
        "   全部 Mk.1 与火力发电",
        "3. 每代外壳均可直接向",
        "   下一代外壳阶梯升级！",
        "4. 全模组 377 项物品/",
        "   方块自带中文说明书",
        "5. 全 56 台机器 UI 顶部",
        "   配实字汉字铭牌框，",
        "   彻底告别同时代脸盲！",
    ]
    ty = y + 44
    for line in tips0:
        draw.text((ix + 12, ty), line, font=F_SMALL, fill=(186, 206, 224, 255))
        ty += 26

    # ==================== COL 1: E1 工业橘 ====================
    cx, _, cx1, _, acc1 = era_boxes["E1"]
    iw = (cx1 - cx) - 24
    ix = cx + 12
    y = col_top + 72
    y = reg_card("key_e1", ix, y, iw, 84, "steel_casing", "★ E1 钥匙：钢外壳", "钢板 + 铁线圈 + 铁齿轮 + 钢块", "解锁全套 Mk.1 重工机与火力发电机", acc1, highlight=True) + 20

    y = draw_mk_grid(canvas, draw, ix, y, iw, 1, acc1, "1路基础产线") + 24

    draw_section_header(draw, ix, y, iw, "E1 能源产能线", acc1)
    y += 30
    y = reg_card("gen_e1", ix, y, iw, 84, "furnace_generator", "火力发电机", "燃烧煤炭/木炭输出初代 E 电力", "为核心 Mk.1 粉碎机/合金炉供电", acc1, highlight=True) + 24

    draw_section_header(draw, ix, y, iw, "E1→E2 合金冶金晋级", acc1)
    y += 30
    y = reg_card("alloy_e2", ix, y, iw, 82, "thundervein_alloy_ingot", "雷纹合金锭（合金炉 Mk.1）", "铜锭 + 锡锭 + 红石/电导辅料", "轧制雷纹板 → 将钢外壳升级为 E2 钥匙", acc1) + 22

    # 补充 E1 工业组件展示卡片
    draw_section_header(draw, ix, y, iw, "标准重工零件加工流", acc1)
    y += 30
    flow1 = [("copper_dust", "粉碎→矿粉"), ("steel_plate", "压板→金属板"), ("iron_gear", "切齿→齿轮"), ("copper_coil", "绕线→线圈")]
    fw = (iw - 12) // 2
    for idx, (fid, flab) in enumerate(flow1):
        r, c = divmod(idx, 2)
        fx = ix + c * (fw + 12)
        fy = y + r * 66
        draw_chamfer_box(draw, fx, fy, fx + fw, fy + 58, (14, 19, 27, 255), (120, 72, 36, 255), ch=5, width=1)
        paste_icon_framed(canvas, draw, fid, fx + 6, fy + 7, 36, acc1)
        draw.text((fx + 54, fy + 18), flab, font=F_SMALL, fill=(235, 240, 248, 255))

    # ==================== COL 2: E2 电弧青 ====================
    cx, _, cx1, _, acc2 = era_boxes["E2"]
    iw = (cx1 - cx) - 24
    ix = cx + 12
    y = col_top + 72
    y = reg_card("key_e2", ix, y, iw, 84, "thundervein_alloy_casing", "★ E2 钥匙：雷纹合金外壳", "由【钢外壳】+ 雷纹板 + 铜线圈 + 锡齿轮升级", "解锁 Mk.2、冷却液加工器与现代无机化工", acc2, highlight=True) + 20

    y = draw_mk_grid(canvas, draw, ix, y, iw, 2, acc2, "2路并行提速") + 22

    draw_section_header(draw, ix, y, iw, "现代无机化工与冷却循环（4台）", acc2)
    y += 30
    y = reg_card("m_electrolyzer", ix, y, iw, 86, "industrial_electrolyzer", "工业氯碱与炼铝电解槽 [400 E/t]", "盐水→盐酸+烧碱 / 纯水→氢+氧", "霍尔-埃鲁法：铝粉+萤石+煤粉→高纯铝锭", acc2) + 10
    y = reg_card("m_leaching", ix, y, iw, 94, "chemical_leaching_reactor", "衬铅湿法酸浸与氟化釜 [800 E/t]", "制浓硫酸/AHF/UF₆/三氯氢硅/沸石筛/P507", "★ 联动 PUREX：酸解乏燃料棒→2贫铀+空壳！", acc2, highlight=True) + 10
    y = reg_card("m_coolant", ix, y, iw, 82, "coolant_processor", "冷却液加工器", "纯水 + 萤石粉 → 氟化冷却液", "供能裂变堆散热、深冷精馏与 EC 烧结", acc2) + 10
    y = reg_card("m_inf_water", ix, y, iw, 74, "infinite_water", "无限水源块", "自动向相邻电解槽/冷却液机供水", "摆脱手动提水桶瓶颈", acc2) + 22

    draw_section_header(draw, ix, y, iw, "核心化工母液与 E3 晋级合金", acc2)
    y += 30
    chems = [("sulfuric_acid_bucket", "浓硫酸"), ("hydrofluoric_acid_bucket", "氢氟酸"), ("p507_extractant_bucket", "P507相"), ("coolant_bucket", "冷却液")]
    cw4 = (iw - 18) // 4
    for idx, (cid, clab) in enumerate(chems):
        bx = ix + idx * (cw4 + 6)
        draw_chamfer_box(draw, bx, y, bx + cw4, y + 76, (12, 19, 28, 255), (42, 118, 150, 255), ch=5, width=1)
        paste_icon_framed(canvas, draw, cid, bx + (cw4 - 40) // 2, y + 6, 32, acc2)
        tw = draw.textlength(clab, font=F_TINY)
        draw.text((bx + (cw4 - int(tw)) // 2, y + 52), clab, font=F_TINY, fill=(210, 240, 255, 255))
    y += 88
    y = reg_card("alloy_e3", ix, y, iw, 80, "duskshade_alloy_ingot", "暮影合金锭（合金炉 Mk.2）", "掺铅防辐射合金，抵御核裂变中子流", "轧制暮影板 → 将雷纹外壳升级为 E3 钥匙", acc2)

    # ==================== COL 3: E3 核警黄绿 ====================
    cx, _, cx1, _, acc3 = era_boxes["E3"]
    iw = (cx1 - cx) - 24
    ix = cx + 12
    y = col_top + 72
    y = reg_card("key_e3", ix, y, iw, 84, "duskshade_alloy_casing", "★ E3 钥匙：暮影合金外壳", "由【雷纹外壳】+ 暮影板 + 镍线圈 + 铅齿轮升级", "解锁 Mk.3、裂变核电、EP 光谱捕集与托卡马克聚变堆！", acc3, highlight=True) + 18

    y = draw_mk_grid(canvas, draw, ix, y, iw, 3, acc3, "3路并行") + 18

    draw_section_header(draw, ix, y, iw, "核裂变发电多方块 & PUREX 乏燃料闭环（4台+4构件）", hex_rgba("#4DF07A"))
    y += 28
    hw = (iw - 10) // 2
    reg_card("m_centrifuge", ix, y, hw, 76, "centrifuge", "离心机", "UF₆/铀粉离心提纯浓缩铀", "副产贫铀 + 回收尾渣/石膏", acc3)
    reg_card("m_fuel_asm", ix + hw + 10, y, hw, 76, "fuel_assembler", "燃料组装机", "浓缩铀+空壳 → 单/六联燃料棒", "组装裂变堆高能核燃料", acc3)
    y += 84
    y = reg_card("m_fission", ix, y, iw, 94, "fission_reactor_controller", "核裂变反应堆控制器 [E3 核电主力]",
                 "配 反应堆外壳/燃料口/能源口/废料口 + 无限冷却液块",
                 "★ 联动：通入【液态以太】触发 2× 超级冷却(64/t) & 2× 超频发电！", hex_rgba("#4DF07A"), highlight=True) + 8
    # 5个多方块结构与无限冷却液并排小图标条
    nuc_parts = [
        ("reactor_casing", "堆体外壳"), ("reactor_fuel_port", "燃料口"), ("reactor_energy_port", "能源口"),
        ("reactor_waste_port", "废料口"), ("infinite_coolant", "无限冷却液"),
    ]
    pw5 = (iw - 24) // 5
    for idx, (pid, plab) in enumerate(nuc_parts):
        px = ix + idx * (pw5 + 6)
        draw_chamfer_box(draw, px, y, px + pw5, y + 64, (14, 20, 14, 255), (84, 128, 62, 255), ch=4, width=1)
        paste_icon_framed(canvas, draw, pid, px + 6, y + 12, 32, hex_rgba("#4DF07A"))
        draw.text((px + 48, y + 23), plab, font=F_TINY, fill=(224, 245, 220, 255))
    y += 76

    draw_section_header(draw, ix, y, iw, "11 本征元素光谱捕集 & 初段化工精炼线（3台）", acc3)
    y += 28
    y = reg_card("m_ep", ix, y, iw, 86, "element_purifier", "EP 环境多相捕集塔 [1.6k E/t]",
                 "内置 11 柱全彩群系丰度光谱仪；消耗沸石筛+溶剂(水E3/冷却液E4/以太全11相)",
                 "插入对应《统御芯片》可在丰度≥1.5% 处锁相定向抽吸！", acc3, highlight=True) + 8
    reg_card("m_sx", ix, y, hw, 88, "mixer_settler_bank", "P507 逆流萃取箱 [2.4k/t]", "精炼火/雷/地(95%闭路)", "★ 2贫铀→浓缩铀+凋相粉!", acc3)
    reg_card("m_cryo", ix + hw + 10, y, hw, 88, "cryogenic_distillation_column", "林德深冷精馏塔 [2.8k/t]", "精炼冰/水/风(-180°C)", "★ 精馏『水』副产氘气瓶!", acc3)
    y += 98

    draw_section_header(draw, ix, y, iw, "核聚变人工太阳 & 重子质量压缩（2台）", hex_rgba("#FFD84D"))
    y += 28
    y = reg_card("m_tokamak", ix, y, iw, 94, "tokamak_fusion_reactor", "★ 托卡马克氘氚聚变发电堆 [500k ~ 1M E/t]",
                 "燃烧【氘气瓶(深冷水相)】+【氚气瓶(以太塔锂增殖)】→ 500,000 E/t",
                 "注入 250mB 液态以太超频至 1,000,000 E/t，六面自动并网推电！", hex_rgba("#FFD84D"), highlight=True) + 8
    y = reg_card("m_matter", ix, y, iw, 78, "matter_compressor", "重子物质压缩机 [2k E/t]",
                 "任意 64 物品/矿渣 → 1 份重子【质量团】", "为 E5 正反物质对撞与发电核储备重子质量", acc3) + 12

    y = reg_card("alloy_e4", ix, y, iw, 74, "starheart_alloy_ingot", "星心合金锭（合金炉 Mk.3）", "高熔点恒星级合金 → 升级 E4 星心合金外壳钥匙", "", acc3)

    # ==================== COL 4: E4 等离子紫 ====================
    cx, _, cx1, _, acc4 = era_boxes["E4"]
    iw = (cx1 - cx) - 24
    ix = cx + 12
    y = col_top + 72
    y = reg_card("key_e4", ix, y, iw, 84, "starheart_alloy_casing", "★ E4 钥匙：星心合金外壳（16帧NMM）", "由【暮影外壳】+ 星心板 + 星心线圈 + 铬齿轮升级", "解锁 Mk.4、单晶/冻干/EC烧结、以太塔与高空反物质！", acc4, highlight=True) + 18

    y = draw_mk_grid(canvas, draw, ix, y, iw, 4, acc4, "5路高速并行") + 18

    draw_section_header(draw, ix, y, iw, "高阶精炼、热等静压烧结与圣所硬门禁（3台）", acc4)
    y += 28
    hw = (iw - 10) // 2
    reg_card("m_cz", ix, y, hw, 86, "czochralski_puller", "柴氏单晶炉 [4k E/t]", "拉制多晶硅 & 9N『光』相", "蚀刻高维相位光刻晶圆", acc4)
    reg_card("m_sfe", ix + hw + 10, y, hw, 86, "supercritical_lyophilizer", "超临界冻干机 [4.2k/t]", "-80°C 精炼木/生/凋相", "⚠ 严禁入电炉(100%碳化)", acc4)
    y += 94
    y = reg_card("m_hip", ix, y, iw, 90, "hip_element_compressor", "EC 热等静压烧结机 [6k E/t]",
                 "4×精炼粉 + 时代包壳板 + 冷却液 +《上古统御芯片(模具不消耗)》",
                 "压制 11 种【本征元素稳态块】—— 铸造 33 神兵与 6 双元素合晶必备！", acc4, highlight=True) + 14

    draw_section_header(draw, ix, y, iw, "以太虹吸、无限以太源与平流层反物质（3台）", hex_rgba("#8891AF"))
    y += 28
    y = reg_card("m_aether_tower", ix, y, iw, 96, "aether_phase_reactor", "以太相位虹吸与潘宁阱 [12k E/t]",
                 "虹吸【液态以太】/ 潘宁阱捕『空』相 / 锂粉增殖【氚气瓶】/ 合成6双元素合晶",
                 "⚠ 高危联动：断冷却液强行虹吸将触发失超，召来【噬元生物】啃食厂区电网！", hex_rgba("#A8B4FF"), highlight=True) + 8
    reg_card("m_inf_aether", ix, y, hw, 84, "infinite_aether", "无限以太源", "右键装桶 + 每10t 自动泵送", "直供相邻裂变堆 2× 超频!", hex_rgba("#8891AF"))
    reg_card("m_antimatter", ix + hw + 10, y, hw, 84, "antimatter_collector", "高空反物质捕集器 [4k/t]", "★ 须放置于 Y≥128 且露天", "氢气+衬套→【反物质团】", acc4, highlight=True)
    y += 96

    draw_section_header(draw, ix, y, iw, "36 充能元素神兵 · 55 双元素反应 · 11 圣所", acc4)
    y += 28
    arsenal = [
        ("pyro_blade", "11 魔导战刃", "6.5m相位弧光斩"),
        ("optico_railbow", "11 电磁弓弩", "44m对空狙击破盾"),
        ("hydro_artifact", "11 元素法器", "水/生可清核辐射!"),
        ("energy_recovery_protocol", "3 能量恢复核", "随身无线抽电续航"),
    ]
    for idx, (aid, aname, adesc) in enumerate(arsenal):
        r, c = divmod(idx, 2)
        ax = ix + c * (hw + 10)
        ay = y + r * 74
        draw_chamfer_box(draw, ax, ay, ax + hw, ay + 66, (17, 13, 28, 255), (128, 86, 196, 255), ch=5, width=1)
        paste_icon_framed(canvas, draw, aid, ax + 6, ay + 11, 36, acc4)
        draw.text((ax + 54, ay + 11), aname, font=F_NODE, fill=(242, 236, 255, 255))
        draw.text((ax + 54, ay + 35), adesc, font=F_TINY, fill=(192, 168, 235, 255))
    y += 156
    y = reg_card("alloy_e5", ix, y, iw, 74, "voidreach_alloy_ingot", "虚界合金锭（合金炉 Mk.4）", "空间折叠高强合金 → 升级 E5 虚界合金外壳钥匙", "", acc4)

    # ==================== COL 5: E5 视界绯红 ====================
    cx, _, cx1, _, acc5 = era_boxes["E5"]
    iw = (cx1 - cx) - 24
    ix = cx + 12
    y = col_top + 72
    y = reg_card("key_e5", ix, y, iw, 84, "voidreach_alloy_casing", "★ E5 钥匙：虚界合金外壳（16帧NMM）", "由【星心外壳】+ 虚界板 + 超导线圈 + 钨齿轮升级", "解锁 Mk.5(7路)、正反物质对撞、奇点与湮灭发电核！", acc5, highlight=True) + 18

    y = draw_mk_grid(canvas, draw, ix, y, iw, 5, acc5, "7路超高速并行") + 18

    draw_section_header(draw, ix, y, iw, "正反物质对撞 & 视界奇点工程（2台+2多方块辅助）", acc5)
    y += 28
    y = reg_card("m_collider", ix, y, iw, 94, "annihilation_chamber", "正反物质湮灭反应腔 [8k E/t]",
                 "质量团 + 反物质团 + 冷却液 → 4~12× 湮灭粒",
                 "★ 周围放满 4 座【磁约束环】= 0% 爆炸率；每座稳定器 +2 产！", acc5, highlight=True) + 8
    hw = (iw - 10) // 2
    reg_card("b_magring", ix, y, hw, 74, "magnetic_confinement_ring", "磁约束环", "每座降 25% 爆炸率", "4座稳态+搭Boss祭坛", hex_rgba("#4AE3FF"))
    reg_card("b_stab", ix + hw + 10, y, hw, 74, "singularity_stabilizer", "奇点稳定器", "反应腔增产至 12 粒", "大幅加速奇点坍缩", hex_rgba("#4AE3FF"))
    y += 84
    y = reg_card("m_singularity", ix, y, iw, 86, "singularity_press", "视界奇点压制机 [20k E/t]",
                 "8× 湮灭锭 + 生灭催化剂/末影水晶 →【湮灭奇点】",
                 "锻造冠名神装、召唤 Boss、驱动 250M E/t 发电核的核心！", acc5, highlight=True) + 16

    draw_section_header(draw, ix, y, iw, "亿瓦级质能终极发电核心（1台）", hex_rgba("#FFD84D"))
    y += 28
    y = reg_card("m_annih_power", ix, y, iw, 102, "annihilation_power_core", "★ 正反物质湮灭发电核 [10M / 50M / 250M E/t]",
                 "档1 质量+反物质(10M/t) | 档2 湮灭+以太锭(50M/t)",
                 "档3 【湮灭奇点】输出 250,000,000 E/t，轻松养活空元造物炉！", hex_rgba("#FFD84D"), highlight=True) + 16

    draw_section_header(draw, ix, y, iw, "模组冠名超模毕业武装", acc5)
    y += 28
    reg_card("w_sword", ix, y, hw, 88, "annihilation_sword", "《湮灭之剑》", "88攻 + 25%最大生命真伤", "无视无敌帧/强碎相位盾!", acc5, highlight=True)
    reg_card("w_armor", ix + hw + 10, y, hw, 88, "annihilation_chestplate", "湮灭合金四件套", "全天候创造飞行能力", "绝境触发相位回溯护盾!", acc5, highlight=True)
    y += 98
    y = reg_card("alloy_e6", ix, y, iw, 74, "annihilation_alloy_ingot", "湮灭合金锭（合金炉 Mk.5）", "终焉奇点级合金 → 升级 E6 白金湮灭合金外壳", "", acc5)

    # ==================== COL 6: E6 白金星耀 ====================
    cx, _, cx1, _, acc6 = era_boxes["E6"]
    iw = (cx1 - cx) - 24
    ix = cx + 12
    gold6 = hex_rgba("#F5D77F")
    y = col_top + 72

    draw_section_header(draw, ix, y, iw, "终局 Boss 讨伐：1:1 原版《以太吞噬者》", gold6)
    y += 28
    y = reg_card("b_altar", ix, y, iw, 96, "aether_altar_core", "以太终局祭坛 → 召唤《以太吞噬者》",
                 "周围摆 4 磁环，手持【湮灭奇点】右键召唤四环巨构 Boss",
                 "1:1 移植原版 373 立方体 Geo 模型 · 需切元素破 11 相护盾！", gold6, highlight=True) + 10
    hw = (iw - 10) // 2
    reg_card("drop_core", ix, y, hw, 74, "rogue_phase_core", "失控相位引擎核", "Boss 必掉终局核", "合成空元造物炉", gold6)
    reg_card("drop_seed", ix + hw + 10, y, hw, 74, "world_gene_seed", "世界基因火种", "Boss 必掉生态核", "合成世界基因库", hex_rgba("#5CF2D6"))
    y += 88

    y = reg_card("key_e6", ix, y, iw, 92, "annihilation_alloy_casing", "★ E6 终极钥匙：湮灭合金外壳",
                 "由【虚界外壳】+ 湮灭合金板 + 以太板 + 跃迁棱镜 + 生灭催化剂",
                 "独立白金星耀金主题（E6_GENESIS）最高权限机壳！", acc6, highlight=True) + 20

    draw_section_header(draw, ix, y, iw, "E6 双冠终局毕业巨构（2台 + 创造源）", acc6)
    y += 28
    y = reg_card("m_void_furnace", ix, y, iw, 114, "void_creation_furnace", "★ 空元造物炉 [100,000,000 E/t]",
                 "由【正反物质湮灭发电核】满载驱动的宇宙物质重组炉！",
                 "可堆叠物 1 → 64；单件附魔神装保留原件并零损克隆新件！", gold6, highlight=True) + 12
    y = reg_card("m_gene_bank", ix, y, iw, 108, "world_gene_bank", "★ 世界基因库复苏终端 [50k E/t]",
                 "展开半径 96m 行星生态复苏穹顶（火种协议终章）",
                 "持续净化中毒/凋零、赐予再生并让荒芜泥土重现生机草地！", hex_rgba("#5CF2D6"), highlight=True) + 14
    y = reg_card("m_inf_energy", ix, y, iw, 78, "infinite_energy", "无限能源块（创造/测试）",
                 "六面无上限 E 电力输出，便于开发与压力测试", "生存毕业请使用正反物质湮灭发电核", acc6) + 20

    # E6 成就与黑匣子考古收尾卡
    draw_chamfer_box(draw, ix, y, ix + iw, col_bot - 14, (15, 20, 30, 255), gold6, ch=8, width=2)
    draw.text((ix + 14, y + 12), "★ 世界观考古 & 完整成就树收官", font=F_SEC, fill=gold6)
    paste_icon_framed(canvas, draw, "ueg_lore_chip_8", ix + 14, y + 46, 44, gold6)
    lore_lines = [
        ("• 8 枚 UEG 联邦加密黑匣子（#01~#08）", True),
        ("  黄金纪元→核能PUREX→失超灾变→火种重启", True),
        ("• 44 节点完整连通成就树（E1~E6 零断层）", False),
        ("• 12 套原创 OGG 音效（含原版以太脉冲音）", False),
        ("• 全部 56 台机器统一 210×184 UEG 界面", False),
        ("  + 顶部实字汉字铭牌框（时代配色一一对应）", False),
    ]
    ly = y + 46
    for ln, indented in lore_lines:
        tx_off = 74 if indented else 14
        draw.text((ix + tx_off, ly), ln, font=F_SMALL, fill=(224, 234, 248, 255))
        ly += 25

    # ==================== 专用底部 PCB 跨时代总线通道 (y = 1994 .. 2058，零遮挡任何卡片！) ====================
    draw.rectangle([36, 1994, 3804, 2058], fill=(10, 15, 23, 255), outline=(30, 44, 64, 255), width=1)
    draw.text((52, 2002), "BUS // 跨时代能源跃迁与物质耦合总线（PCB 专用走线槽）", font=F_TINY, fill=(112, 148, 178, 255))

    def rmid(aid: str) -> tuple[int, int]:
        x, y_, w, h = anchors[aid]
        return (x + w, y_ + h // 2)

    def lmid(aid: str) -> tuple[int, int]:
        x, y_, w, h = anchors[aid]
        return (x, y_ + h // 2)

    def bmid(aid: str) -> tuple[int, int]:
        x, y_, w, h = anchors[aid]
        return (x + w // 2, y_ + h)

    # 1. 主干实线：E0 -> E1 -> E2 -> E3 -> E4 -> E5 -> E6 外壳阶梯钥匙链（仅走相邻列间隙，零穿卡！）
    key_col = hex_rgba("#FFFFFF")
    draw_poly_arrow(draw, [rmid("e0_steel"), (308, rmid("e0_steel")[1]), (308, lmid("key_e1")[1]), lmid("key_e1")], key_col, width=4)
    for src, dst in [("key_e1", "key_e2"), ("key_e2", "key_e3"), ("key_e3", "key_e4"), ("key_e4", "key_e5")]:
        draw_arrow(draw, rmid(src), lmid(dst), key_col, width=4)
    draw_poly_arrow(draw, [rmid("key_e5"), (3255, rmid("key_e5")[1]), (3255, lmid("key_e6")[1]), lmid("key_e6")], gold6, width=4)

    # 2. 金色虚线：能源产能跃迁干线（沿底部专用总线槽 y=2024 走线，绝不穿插卡片文字！）
    pwr_col = hex_rgba("#FFD84D")
    # E1 火力发电 -> 底部总线 -> E3 核裂变控制器
    g1_r = rmid("gen_e1")
    f3_l = lmid("m_fission")
    draw_poly_arrow(draw, [g1_r, (787, g1_r[1]), (787, 2024), (1304, 2024), (1304, f3_l[1]), f3_l], pwr_col, width=3, dashed=True)
    # E3 托卡马克聚变 -> 底部总线 -> E5 正反物质湮灭发电核
    t3_r = rmid("m_tokamak")
    p5_l = lmid("m_annih_power")
    draw_poly_arrow(draw, [t3_r, (1997, t3_r[1]), (1997, 2024), (2661, 2024), (2661, p5_l[1]), p5_l], pwr_col, width=4, dashed=True)
    # E5 正反物质湮灭发电核 -> 相邻间隙 -> E6 空元造物炉
    draw_poly_arrow(draw, [rmid("m_annih_power"), (3255, rmid("m_annih_power")[1]), (3255, lmid("m_void_furnace")[1]), lmid("m_void_furnace")], pwr_col, width=4, dashed=True)

    # 3. 青色虚线：跨系统耦合总线（沿底部专用总线槽 y=2044 + 相邻列间隙，零穿卡！）
    link_col = hex_rgba("#4DF0C8")
    # E3 质量团 -> 底部总线 y=2044 -> E5 湮灭反应腔
    m3_r = rmid("m_matter")
    c5_l = lmid("m_collider")
    draw_poly_arrow(draw, [m3_r, (1993, m3_r[1]), (1993, 2044), (2657, 2044), (2657, c5_l[1] + 12), (c5_l[0], c5_l[1] + 12)], link_col, width=3, dashed=True)
    # E4 反物质团 -> 相邻间隙 -> E5 湮灭反应腔
    draw_poly_arrow(draw, [rmid("m_antimatter"), (2661, rmid("m_antimatter")[1]), (2661, c5_l[1] - 12), (c5_l[0], c5_l[1] - 12)], link_col, width=3, dashed=True)
    # E5 湮灭奇点 -> 相邻间隙 -> E6 Boss 祭坛
    draw_poly_arrow(draw, [rmid("m_singularity"), (3251, rmid("m_singularity")[1]), (3251, lmid("b_altar")[1]), lmid("b_altar")], link_col, width=3, dashed=True)
    # E4 无限以太源 -> 相邻间隙 -> E3 核裂变控制器（2× 超频赋能）
    draw_poly_arrow(draw, [lmid("m_inf_aether"), (1997, lmid("m_inf_aether")[1]), (1997, rmid("m_fission")[1]), rmid("m_fission")], link_col, width=3, dashed=True)

    # ==================== 底部全宽三栏速查带 (y = 2068 .. 2448) ====================
    by0, by1 = 2068, 2448

    # 栏 1：11 大本征元素 + 第 12 格以太原设色板与精炼路线
    c1x0, c1x1 = 36, 1368
    draw_chamfer_box(draw, c1x0, by0, c1x1, by1, (11, 16, 24, 255), hex_rgba("#29D3FF"), ch=10, width=2)
    draw_section_header(draw, c1x0 + 14, by0 + 14, (c1x1 - c1x0) - 28,
                        "11 大本征元素 + 第 12 格以太（严格对齐 12 宫格原设色板 · 四大精炼路线 & 55 种二字中文反应）",
                        hex_rgba("#29D3FF"))
    elem_grid = [
        ("pyro_compact", "火 · Pyro", "E3", "酸浸+P507", "#FF3000"),
        ("cryo_compact", "冰 · Cryo", "E3", "林德深冷", "#C8FFFD"),
        ("hydro_compact", "水 · Hydro", "E3", "深冷(副产氘)", "#3151DB"),
        ("electro_compact", "雷 · Electro", "E3", "酸浸+P507", "#DE00FF"),
        ("anemo_compact", "风 · Anemo", "E4", "林德深冷", "#B2FFEA"),
        ("geo_compact", "地 · Geo", "E4", "酸浸+P507", "#FFDE00"),
        ("dendro_compact", "木 · Dendro", "E4", "超临界冻干", "#3D9E18"),
        ("optico_compact", "光 · Optico", "E4", "柴氏9N单晶", "#FFFFFF"),
        ("birtho_compact", "生 · Birtho", "E5", "超临界冻干", "#65FF70"),
        ("deatho_compact", "凋 · Deatho", "E5", "冻干/PUREX", "#9A7D6A"),
        ("voido_compact", "空 · Voido", "E5", "潘宁超导阱", "#787A88"),
        ("liquid_aether_bucket", "以太 · Aether", "E4+", "虹吸/2×超频", "#63688F"),
    ]
    ew = ((c1x1 - c1x0) - 28 - 5 * 10) // 6
    eh = 152
    for idx, (eicon, ename, eera, eroute, ecol) in enumerate(elem_grid):
        r, c = divmod(idx, 6)
        ex = c1x0 + 14 + c * (ew + 10)
        ey = by0 + 48 + r * (eh + 12)
        ec = hex_rgba(ecol)
        draw_chamfer_box(draw, ex, ey, ex + ew, ey + eh, (15, 20, 30, 255), ec, ch=6, width=2)
        draw.rectangle([ex + 6, ey, ex + ew - 6, ey + 4], fill=ec)
        paste_icon_framed(canvas, draw, eicon, ex + (ew - 56) // 2, ey + 14, 48, ec)
        tw1 = draw.textlength(ename, font=F_NODE)
        draw.text((ex + (ew - int(tw1)) // 2, ey + 78), ename, font=F_NODE, fill=(244, 248, 255, 255))
        badge_txt = f"[{eera}] {eroute}"
        tw2 = draw.textlength(badge_txt, font=F_TINY)
        draw.text((ex + (ew - int(tw2)) // 2, ey + 106), badge_txt, font=F_TINY, fill=ec)
        draw.rectangle([ex + 18, ey + 132, ex + ew - 18, ey + 140], fill=ec)

    # 栏 2：6 大独立建模生物生态图鉴
    c2x0, c2x1 = 1384, 2728
    draw_chamfer_box(draw, c2x0, by0, c2x1, by1, (11, 16, 24, 255), hex_rgba("#B366FF"), ch=10, width=2)
    draw_section_header(draw, c2x0 + 14, by0 + 14, (c2x1 - c2x0) - 28,
                        "6 大独立建模生物生态图鉴（全员专属 Java 模型 + 双层自发光纹理 · 绝不复用偷懒）",
                        hex_rgba("#B366FF"))
    mobs = [
        ("rogue_phase_core", "以太吞噬者 [E6 Boss]", "1:1 原版 373 方块四环巨构", "祭坛召唤 · 11相护盾 · 掉双毕业核", "#F5D77F"),
        ("sanctum_core_pyro", "上古圣所守卫者", "重装 UEG 涡轮机甲模型", "11 圣所驻守 · 掉相位残骸与统御芯片", "#29D3FF"),
        ("aether_dust", "噬元生物", "六足节肢大颚 + 储电腹囊", "以太断冷失超刷出 · 窃取电网掉以太粉", "#B366FF"),
        ("phase_jelly_spawn_egg", "相位织网水母", "脉动伞盖 + 8 根正弦触须", "高山峰林自然生成 · 掉风/光粗捕集相", "#78FFE6"),
        ("pyroclast_automaton_spawn_egg", "熔核锻造傀儡", "双烟囱高炉重甲 + 锻锤臂", "恶地/下界自然生成 · 掉硫磺粉与钨粉", "#FF7A1A"),
        ("isotope_wraith_spawn_egg", "衰变辐射畸变体", "防化兜帽 + 4肋甲 + 切伦科夫环", "沼泽/荒原自然生成 · 掉铀粉与『凋』相", "#65FF70"),
    ]
    mw = ((c2x1 - c2x0) - 28 - 2 * 10) // 3
    mh = 152
    for idx, (megg, mname, mmodel, mdrop, mcol) in enumerate(mobs):
        r, c = divmod(idx, 3)
        mx = c2x0 + 14 + c * (mw + 10)
        my = by0 + 48 + r * (mh + 12)
        mc = hex_rgba(mcol)
        draw_chamfer_box(draw, mx, my, mx + mw, my + mh, (15, 20, 30, 255), mc, ch=6, width=2)
        paste_icon_framed(canvas, draw, megg, mx + 12, my + 20, 48, mc)
        draw.text((mx + 76, my + 16), mname, font=F_NODE, fill=(246, 250, 255, 255))
        draw.text((mx + 76, my + 44), mmodel, font=F_SMALL, fill=mc)
        draw.text((mx + 14, my + 90), mdrop, font=F_SMALL, fill=(182, 204, 224, 255))
        draw.rectangle([mx + 14, my + 124, mx + mw - 14, my + 132], fill=(mc[0] // 2, mc[1] // 2, mc[2] // 2, 255))

    # 栏 3：四大跨系统深度耦合闭环 + 全模组体量总览
    c3x0, c3x1 = 2744, 3804
    draw_chamfer_box(draw, c3x0, by0, c3x1, by1, (11, 16, 24, 255), hex_rgba("#4DF0C8"), ch=10, width=2)
    draw_section_header(draw, c3x0 + 14, by0 + 14, (c3x1 - c3x0) - 28,
                        "四大深度联动闭环 & 模组工程体量速览",
                        hex_rgba("#4DF0C8"))
    loops = [
        ("① 核电 × 化工 PUREX 闭环", "裂变乏燃料棒 → 酸浸釜(2贫铀+空壳) → P507萃取箱(再生浓缩铀 +『凋』相粉)", "#4DF07A"),
        ("② 化工 × 聚变 × 正反物质发电链", "深冷氘+以太塔氚 → 托卡马克1M/t → 反物质捕集 → 湮灭发电核250M/t养活造物炉", "#FFD84D"),
        ("③ 液态以太 2× 超频裂变 & 辐射净化", "无限以太源自动泵送裂变堆实现2×超冷(64/t)与2×发电；水/生法器净化核辐射！", "#29D3FF"),
        ("④ 工程体量与统一体验标准", "56台全图标机器 | 583生存配方 | 44成就 | 12音效 | 377说明 | UI顶部汉字铭牌", "#EAF2FF"),
    ]
    ly = by0 + 52
    for ltitle, lbody, lcol in loops:
        lc = hex_rgba(lcol)
        draw_chamfer_box(draw, c3x0 + 14, ly, c3x1 - 14, ly + 72, (15, 21, 32, 255),
                         (lc[0] // 2 + 20, lc[1] // 2 + 20, lc[2] // 2 + 20, 255), ch=5, width=1)
        draw.rectangle([c3x0 + 14, ly + 6, c3x0 + 20, ly + 66], fill=lc)
        draw.text((c3x0 + 30, ly + 8), ltitle, font=F_NODE, fill=lc)
        draw.text((c3x0 + 30, ly + 38), lbody, font=F_SMALL, fill=(216, 232, 246, 255))
        ly += 81

    # 保存仓库与 Artifact 双副本
    OUT_REPO.parent.mkdir(parents=True, exist_ok=True)
    OUT_ARTIFACT.parent.mkdir(parents=True, exist_ok=True)
    canvas.save(OUT_REPO, "PNG", optimize=True)
    shutil.copy2(OUT_REPO, OUT_ARTIFACT)
    print(f"[OK] Saved 4K full tech tree poster ({W}x{H}):")
    print(f"     Repo:     {OUT_REPO}")
    print(f"     Artifact: {OUT_ARTIFACT}")


if __name__ == "__main__":
    main()
