#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
《湮灭物质 × 以太纪元》全模组 377 项机器 · 方块 · 物品用途总纲大表生成器（4200×3340 高清双栏海报表格）：
- 严格对齐模组源码与 377 项注册表，分 8 大结构化数据表 100% 完整收纳所有 56 台机器/发电/无限源、
  6 级外壳钥匙、全部金属矿脉与合金家族、核电 PUREX、化工气液、半导体、6 双元素合晶、
  11 本征元素全链、36 充能神兵、湮灭超模装、8 枚黑匣子与 6 大生态生物；
- 全程使用模组真实像素图标与开源免费字体（得意黑 Smiley Sans + 思源黑体 / Noto Sans SC）。
"""

from __future__ import annotations
import shutil
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
RES_TEX = ROOT / "src" / "main" / "resources" / "assets" / "annihilation" / "textures"
GEN_TEX = ROOT / "src" / "main" / "generated" / "assets" / "annihilation" / "textures"

OUT_REPO = ROOT / "docs" / "ALL_ITEMS_MACHINES_TABLE.png"
OUT_ARTIFACT = Path(
    r"C:\Users\29563\.gemini\antigravity-cli\brain\461b8c0c-0aab-4bb1-8aea-c3b36b831f2d\all_items_machines_table.png"
)

FONT_DISPLAY = r"C:\Users\29563\AppData\Local\Microsoft\Windows\Fonts\SmileySans-Oblique.ttf"
FONT_SANS = r"C:\Users\29563\AppData\Local\Microsoft\Windows\Fonts\SourceHanSansSC-Regular-2.otf"
FONT_BOLD = r"C:\Windows\Fonts\NotoSansSC-VF.ttf"

W, H = 4200, 2380


def load_font(path: str, size: int, bold: bool = False) -> ImageFont.FreeTypeFont:
    f = ImageFont.truetype(path, size)
    if bold and hasattr(f, "set_variation_by_axes"):
        try:
            f.set_variation_by_axes([700])
        except Exception:
            pass
    return f


F_TITLE = load_font(FONT_DISPLAY, 56)
F_SUB = load_font(FONT_SANS, 21)
F_TBL_TITLE = load_font(FONT_DISPLAY, 29)
F_TH = load_font(FONT_BOLD, 16, bold=True)
F_NAME = load_font(FONT_BOLD, 16, bold=True)
F_CELL = load_font(FONT_SANS, 15)
F_BADGE = load_font(FONT_BOLD, 14, bold=True)

ICON_CACHE: dict[tuple[str, int], Image.Image] = {}


def load_icon(tex_rel: str, size: int = 26) -> Image.Image:
    key = (tex_rel, size)
    if key in ICON_CACHE:
        return ICON_CACHE[key]
    found = None
    candidates = [tex_rel] if "/" in tex_rel else [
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
        raise FileNotFoundError(f"Missing texture icon: {tex_rel}")
    with Image.open(found) as im:
        im = im.convert("RGBA")
        w, h = im.size
        if h > w and h % w == 0:
            im = im.crop((0, 0, w, w))
        im = im.resize((size, size), Image.Resampling.NEAREST)
        ICON_CACHE[key] = im
        return im


def hex_rgba(h: str, a: int = 255) -> tuple[int, int, int, int]:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), a)


def draw_table(
    canvas: Image.Image,
    draw: ImageDraw.ImageDraw,
    x: int,
    y: int,
    w: int,
    title: str,
    accent_hex: str,
    headers: list[str],
    col_widths: list[int],
    rows: list[tuple[list[str], str, str, str, str]],
    row_h: int = 38,
) -> int:
    """绘制标准 UEG 高清数据表：每行含 (icons[], 名称, 时代/规格, 来源/放料, 用途说明)。"""
    assert sum(col_widths) == w, f"Column widths {sum(col_widths)} != {w}"
    acc = hex_rgba(accent_hex)
    title_h = 40
    th_h = 30
    total_h = title_h + th_h + len(rows) * row_h

    # 外框
    draw.rectangle([x, y, x + w, y + total_h], fill=(11, 16, 24, 255), outline=(acc[0] // 2 + 24, acc[1] // 2 + 24, acc[2] // 2 + 24, 255), width=2)
    # 表标题栏
    draw.rectangle([x + 1, y + 1, x + w - 1, y + title_h], fill=(acc[0] // 6 + 12, acc[1] // 6 + 14, acc[2] // 6 + 20, 255))
    draw.rectangle([x + 1, y + 1, x + 9, y + title_h], fill=acc)
    draw.text((x + 20, y + 4), title, font=F_TBL_TITLE, fill=(244, 250, 255, 255))

    # 表头栏
    thy = y + title_h
    draw.rectangle([x + 1, thy, x + w - 1, thy + th_h], fill=(18, 26, 38, 255))
    draw.line([(x, thy + th_h), (x + w, thy + th_h)], fill=acc, width=2)
    cx = x
    for h_txt, cw in zip(headers, col_widths):
        draw.text((cx + 10, thy + 5), h_txt, font=F_TH, fill=acc)
        if cx > x:
            draw.line([(cx, thy), (cx, y + total_h)], fill=(28, 40, 56, 255), width=1)
        cx += cw

    # 数据行
    ry = thy + th_h
    for idx, (icons, name, tag, col3, col4) in enumerate(rows):
        row_bg = (13, 19, 28, 255) if idx % 2 == 0 else (16, 23, 34, 255)
        draw.rectangle([x + 1, ry, x + w - 1, ry + row_h - 1], fill=row_bg)
        draw.line([(x + 1, ry + row_h - 1), (x + w - 1, ry + row_h - 1)], fill=(24, 34, 48, 255), width=1)

        # 竖分隔线
        cx = x
        for cw in col_widths[:-1]:
            cx += cw
            draw.line([(cx, ry), (cx, ry + row_h)], fill=(26, 37, 52, 255), width=1)

        # Col 0: 图标列表（1~4 个 24×24 像素图标）
        ic_x = x + 8
        ic_sz = 24 if len(icons) <= 3 else 20
        ic_step = ic_sz + 4
        ic_y = ry + (row_h - ic_sz) // 2
        for ic_id in icons:
            ic = load_icon(ic_id, ic_sz)
            draw.rectangle([ic_x - 1, ic_y - 1, ic_x + ic_sz, ic_y + ic_sz], fill=(9, 13, 20, 255), outline=(56, 72, 94, 255), width=1)
            canvas.paste(ic, (ic_x, ic_y), ic)
            ic_x += ic_step

        # Col 1: 名称
        c1 = x + col_widths[0]
        is_star = name.startswith("★")
        draw.text((c1 + 10, ry + (row_h - 20) // 2), name, font=F_NAME,
                  fill=hex_rgba("#FFD84D") if is_star else (238, 246, 255, 255))

        # Col 2: 时代 / 规格徽章
        c2 = c1 + col_widths[1]
        draw.text((c2 + 10, ry + (row_h - 18) // 2), tag, font=F_BADGE, fill=acc)

        # Col 3: 来源 / 放料
        c3 = c2 + col_widths[2]
        draw.text((c3 + 10, ry + (row_h - 18) // 2), col3, font=F_CELL, fill=(182, 212, 236, 255))

        # Col 4: 核心用途
        c4 = c3 + col_widths[3]
        warn = "⚠" in col4
        draw.text((c4 + 10, ry + (row_h - 18) // 2), col4, font=F_CELL,
                  fill=hex_rgba("#FF808E") if warn else (218, 232, 246, 255))

        ry += row_h

    return y + total_h


def main():
    canvas = Image.new("RGBA", (W, H), (7, 10, 16, 255))
    draw = ImageDraw.Draw(canvas)

    # 工程暗网格底纹
    for gx in range(0, W, 40):
        draw.line([(gx, 0), (gx, H)], fill=(12, 18, 28, 255), width=1)
    for gy in range(0, H, 40):
        draw.line([(0, gy), (W, gy)], fill=(12, 18, 28, 255), width=1)

    # ===== 顶部主横幅 =====
    draw.rectangle([0, 0, W, 128], fill=(11, 16, 25, 255))
    draw.rectangle([0, 124, W, 128], fill=hex_rgba("#29D3FF"))
    draw.rectangle([0, 0, 14, 124], fill=hex_rgba("#FF7A1A"))
    draw.text((38, 16), "《湮灭物质 × 以太纪元》全模组 377 项机器 · 方块 · 物品用途总纲大表", font=F_TITLE, fill=(244, 250, 255, 255))
    draw.text((40, 82),
              "100% 全量汇总：左栏 = 全部 56 台机器 / 发电 / 核电多方块 / 无限源 / 6 级外壳钥匙与功能方块   |   右栏 = 全部金属矿脉 / 合金 / 核燃料 / 化工气液 / 11 元素全链 / 36 神兵 / 湮灭神装 / 8 黑匣子与 6 生物",
              font=F_SUB, fill=(148, 206, 234, 255))

    LW = 2050
    LX = 36
    RX = LX + LW + 28
    RW = W - RX - 36  # 2050

    # ==========================================================================
    # 左栏：所有机器、发电、外壳钥匙与功能结构方块
    # ==========================================================================
    ly = 144

    # Table 1: E0 工具 + E1~E6 外壳钥匙链 (7 行)
    ly = draw_table(
        canvas, draw, LX, ly, LW,
        "表 1 · E0 手工工具 & E1–E6 阶梯外壳钥匙链（9 项 · 每代外壳均为开启下一阶段的唯一核心钥匙）",
        "#FF7A1A",
        ["图标", "物品名称", "阶段定位", "获取 / 升级配方链", "核心用途（解锁哪些机器）"],
        [100, 260, 170, 620, 900],
        [
            (["forging_hammer", "file", "pliers"], "锻造锤 / 锉刀 / 钳子", "E0 手工工具", "早期工作台制作（1000 耐久，合成不消耗）", "分别替代初期压板、切齿、绕线，手工打出钢外壳第一批零件"),
            (["steel_casing"], "★ 钢制机器外壳", "E1 阶段钥匙", "4钢板 + 2铁线圈 + 2铁齿轮 + 钢块 → 2个", "解锁全部 6 台 Mk.1 基础重工机器 + 火力发电机"),
            (["thundervein_alloy_casing"], "★ 雷纹合金外壳", "E2 阶段钥匙", "由【钢外壳】+ 4雷纹板 + 2铜线圈 + 2锡齿轮升级", "解锁全部 6 台 Mk.2 + 冷却液加工器 + 工业电解槽 + 衬铅酸浸釜"),
            (["duskshade_alloy_casing"], "★ 暮影合金外壳", "E3 阶段钥匙", "由【雷纹外壳】+ 4暮影板 + 2镍线圈 + 2铅齿轮升级", "解锁 Mk.3 + 离心机/燃料组装/裂变核电 + EP/P507/深冷/压缩机/托卡马克聚变堆"),
            (["starheart_alloy_casing"], "★ 星心合金外壳", "E4 阶段钥匙", "由【暮影外壳】+ 4星心板 + 2星心线圈 + 2铬齿轮升级", "解锁 Mk.4 + 柴氏单晶炉 + 超临界冻干机 + EC烧结机 + 以太反应塔 + 反物质捕集器"),
            (["voidreach_alloy_casing"], "★ 虚界合金外壳", "E5 阶段钥匙", "由【星心外壳】+ 4虚界板 + 2超导线圈 + 2钨齿轮升级", "解锁 Mk.5(7路并行) + 湮灭反应腔 + 视界奇点压制机 + 正反物质湮灭发电核"),
            (["annihilation_alloy_casing"], "★ 湮灭合金外壳", "E6 毕业钥匙", "由【虚界外壳】+ 湮灭合金板 + 以太板 + 折跃棱镜 + 生灭催化剂", "解锁 E6 双冠终局巨构：【空元造物炉】与【世界基因库复苏终端】"),
        ],
        row_h=40,
    ) + 18

    # Table 2: 原版 35 台机器 + 5 核电构件 + 4 无限源 (13 行)
    ly = draw_table(
        canvas, draw, LX, ly, LW,
        "表 2 · 原版重工产线（30 台 Mk.1–Mk.5）、发电与裂变核电多方块、4 种无限源（共 44 项）",
        "#29D3FF",
        ["图标", "机器 / 方块名称", "时代 / 功耗", "输入槽位放什么", "核心产出与使用要点"],
        [136, 264, 210, 560, 880],
        [
            (["crusher_mk1", "crusher_mk2", "crusher_mk3", "crusher_mk5"], "粉碎机 Mk.1 ~ Mk.5 (5台)", "E1~E5 · 1~7路", "输入槽放：任意原矿 / 金属锭 / 煤炭 / 石英 / 萤石", "产对应矿粉（原矿 2× 翻倍出粉，所有合金与化工的原料起点）"),
            (["alloy_smelter_mk1", "alloy_smelter_mk2", "alloy_smelter_mk4", "alloy_smelter_mk5"], "合金炉 Mk.1 ~ Mk.5 (5台)", "E1~E5 · 3~7槽", "左侧多槽放：配方所需多种金属锭 / 矿粉", "熔炼雷纹 / 暮影 / 星心 / 虚界 / 湮灭合金锭（每代晋级必用）"),
            (["plate_press_mk1", "plate_press_mk3", "plate_press_mk5"], "压板机 Mk.1 ~ Mk.5 (5台)", "E1~E5 · 1~7路", "输入槽放：任意金属锭 / 合金锭 / 以太锭", "轧制金属板（升级外壳钥匙、造机器、做 EC 热等静压包壳）"),
            (["gear_cutter_mk1", "gear_cutter_mk3", "gear_cutter_mk5"], "切齿机 Mk.1 ~ Mk.5 (5台)", "E1~E5 · 1~7路", "输入槽放：对应金属锭或金属板", "切削工业齿轮（组装外壳钥匙与各时代重工机器传动总成）"),
            (["coil_former_mk1", "coil_former_mk3", "coil_former_mk5"], "绕线机 Mk.1 ~ Mk.5 (5台)", "E1~E5 · 1~7路", "输入槽放：铜 / 铁 / 镍 / 各时代合金锭", "绕制电磁线圈（升级外壳钥匙与高能强磁设备必备）"),
            (["electric_furnace_mk1", "electric_furnace_mk3", "electric_furnace_mk5"], "电炉 Mk.1 ~ Mk.5 (5台)", "E1~E5 · 100→1t", "输入槽放：任意可烧炼矿石、矿粉或食物", "极速电炉烧炼（Mk.5 为 1t 瞬烧）；⚠ 木/生/凋热敏相入炉 100% 碳化废灰！"),
            (["furnace_generator"], "★ 火力发电机 Mk.I", "E1 发电 · +1.2k/t", "燃料槽放：煤炭 / 木炭 / 木板等任意原版燃料", "存电 300k E，六面自动向外推电，驱动前期 E1/E2 机器"),
            (["coolant_processor"], "冷却液加工器", "E2 · -2,000 E/t", "物品槽放【萤石粉】 + 左液罐通【纯水/无限水】", "200t 产 1000mB【氟化冷却液】，供裂变堆、深冷塔与 EC 烧结"),
            (["centrifuge"], "离心机", "E3 · -1,000 E/t", "输入槽放：铀粉 / UF₆气瓶 / 多相尾渣 / 氟石膏渣", "提纯【浓缩铀】（副槽 5% 产贫铀）；亦回收化工废渣提炼伴生矿粉"),
            (["fuel_assembler"], "燃料棒组装机", "E3 · -400 E/t", "双输入槽放：【浓缩铀】 + 【空燃料棒壳】", "组装单芯【燃料棒】与高密【六联燃料棒】送入核裂变反应堆"),
            (["fission_reactor_controller", "reactor_casing"], "★ 裂变堆控制器 & 外壳", "E3 发电 · 12k~144k/t", "搭空心多方块壳体，配齐 4 类功能端口", "烧单/六联燃料棒发电；★ 通【液态以太】触发 2× 超冷(64/t) & 2× 超频发电！"),
            (["reactor_fuel_port", "coolant_port", "reactor_energy_port", "reactor_waste_port"], "裂变堆 4 大功能端口", "E3 多方块接口", "燃料口塞燃料棒 / 冷却口接水·冷却液·以太", "能源口对外供电；废料口排【乏燃料棒】→ 送酸浸釜 PUREX 回收再生！"),
            (["infinite_water", "infinite_coolant", "infinite_aether", "infinite_energy"], "4 种无限源方块", "自动化辅助源", "无需放料，直接紧贴机器或反应堆接口摆放", "分别无限自动泵送纯水 / 冷却液 / 液态以太(右键可装桶) / 创造无限电力"),
        ],
        row_h=41,
    ) + 18

    # Table 3: 新增 17 台化工/元素/聚变/正反物质/E6 机器 (17 行逐台单列!)
    ly = draw_table(
        canvas, draw, LX, ly, LW,
        "表 3 · 新增全部 17 台现代化工 · 11 元素精炼 · 核聚变 · 正反物质 · E6 终局机器逐台总纲（17 项）",
        "#B366FF",
        ["图标", "机器名称", "时代 / 功率", "逐槽放料规则（F / I1 / I2 / CAT）", "核心产出与特殊机制"],
        [80, 270, 210, 680, 810],
        [
            (["industrial_electrolyzer"], "工业氯碱与炼铝电解槽", "E2 · -400 E/t", "F水+I1盐卤+I2×2空瓶 | F水+I1×2空瓶 | I1×2铝粉+I2萤石+CAT煤粉", "产盐酸+烧碱 / 氢气+氧气 / 霍尔法 2× 高纯铝锭（现代化工总源头）"),
            (["chemical_leaching_reactor"], "衬铅湿法酸浸与氟化釜", "E2 · -800 E/t", "制浓硫酸/AHF/UF₆/三氯氢硅/沸石/P507；火雷地粗相+酸；乏燃料棒+酸", "万能湿法釜；★ PUREX 酸解乏燃料棒→2贫铀+空壳；4尾渣+硫酸→2硫+1锂"),
            (["element_purifier"], "EP 环境多相捕集塔", "E3 · -1.6k E/t", "F溶剂(水E3/冷E4/以太全11) + I1沸石筛 + I2(可选)统御芯片锁相", "按群系 11 柱光谱产 2~4× 元素粗捕集相 + 尾渣；圣所 12m 内特富集至 85%"),
            (["mixer_settler_bank"], "P507 逆流串级萃取箱", "E3 · -2.4k E/t", "I1×2 火/雷/地酸浸母液 + I2/F P507 | ★ I1×2贫铀 + P507", "95%闭路萃取精炼火/雷/地；★ PUREX 后段把 2 贫铀再生为浓缩铀 + 凋相粉！"),
            (["cryogenic_distillation_column"], "林德双塔深冷精馏塔", "E3 · -2.8k E/t", "F冷却液(200mB) + I1 冰/水/风粗相 + I2(水相时放空钢瓶)", "提纯冰/水/风 2× 精炼粉；★ 精馏『水』相+空瓶副产聚变【氘气瓶】！"),
            (["matter_compressor"], "重子物质压缩机", "E3 · -2k E/t", "I1 放任意 64 个同种物品 / 方块 / 矿渣（无需流体）", "80t 压实成 1 份重子【质量团】，供正反物质对撞与发电核使用"),
            (["tokamak_fusion_reactor"], "★ 托卡马克氘氚聚变堆", "E3 发电 · +500k~1M", "I1【氘气瓶】 + I2【氚气瓶】 + F(可选)250mB【液态以太】", "烧 400t 发电 500k E/t（注液态以太翻倍至 1,000,000 E/t！）+ 退 2 空瓶"),
            (["czochralski_puller"], "柴氏悬浮区熔单晶炉", "E4 · -4k E/t", "三氯氢硅+氢→2多晶硅 | 2光粗相+晶圆→2光粉 | 晶圆+光粉+王水→相位晶圆", "无需流体；9N 半导体晶圆与『光』相高纯单晶提拉核心设备"),
            (["supercritical_lyophilizer"], "超临界萃取真空冻干机", "E4 · -4.2k E/t", "F冷却液(木)或液态以太(生/凋) + I1 木/生/凋粗捕集相", "安全产出 2× 木/生/凋精炼粉（⚠ 唯一防热变性碳化的生物/熵变精炼机）"),
            (["hip_element_compressor"], "EC 热等静压烧结机", "E4 · -6k E/t", "F冷却液 + I1×4精炼粉 + I2包壳板(铝/钨/以太) + CAT统御芯片(不耗)", "压制 11 种【本征元素稳态块】——铸造 33 元素神兵与 6 双元素合晶核心"),
            (["aether_phase_reactor"], "以太相位虹吸与潘宁阱", "E4 · -12k E/t", "相位残片+F冷却液→以太 | 2空粗+超导→空粉 | 2锂+空瓶→氚 | 双本征块→合晶", "产液态以太/空相/聚变氚/6合晶；⚠ 虹吸断冷却液将失超刷出【噬元生物】！"),
            (["antimatter_collector"], "高空反物质捕集器", "E4 · -4k E/t", "I1【氢气瓶】 + I2【重子衬套/星心线圈(不消耗)】（须 Y≥128 露天！）", "捕获宇宙射线产出【反物质团】+ 空钢瓶，正反物质能源上游"),
            (["annihilation_chamber"], "正反物质湮灭反应腔", "E5 · -8k E/t", "F冷却液/水 + I1【质量团】 + I2【反物质团】", "产 4~12×【湮灭粒】；⚠ 周围须放满 4 磁约束环=0%爆炸，每座稳定器+2粒！"),
            (["singularity_press"], "视界奇点压制机", "E5 · -20k E/t", "I1×8【湮灭锭】 + I2【生灭催化剂】(或末影水晶)", "压制终局【湮灭奇点】；周围摆奇点稳定器大幅加速坍缩（最快 40t）"),
            (["annihilation_power_core"], "★ 正反物质湮灭发电核", "E5 发电 · +10~250M", "档1 质量+反物质(10M) | 档2 湮灭+以太锭(50M) | 档3 湮灭奇点(250M)", "亿瓦级六面推电巨核！单颗湮灭奇点输出 250M E/t 满载养活空元造物炉"),
            (["void_creation_furnace"], "★ 空元造物炉", "E6 · -100M E/t", "I1 放任意非容器物品（禁潜影盒/收纳袋），由湮灭发电核供电", "40t 零损复制：可堆叠物 1→64 满组；单件神装/武器保留原件并克隆一件！"),
            (["world_gene_bank"], "★ 世界基因库复苏终端", "E6 · -50k E/t", "无需放入任何物品或流体，持续通电 50k E/t 即可全自动运行", "半径 96m 生态穹顶：持续清中毒/凋零 + 生命再生 + 复苏荒芜泥土为草地！"),
        ],
        row_h=43,
    ) + 18

    # Table 4: 功能结构方块、祭坛与 11 圣所锚点 (6 行)
    ly = draw_table(
        canvas, draw, LX, ly, LW,
        "表 4 · 多方块辅助结构、Boss 终局祭坛、建筑块与 11 座上古圣所核心（16 项）",
        "#F5D77F",
        ["图标", "方块名称", "时代", "摆放 / 交互方式", "核心功能与联动效果"],
        [100, 260, 170, 620, 900],
        [
            (["magnetic_confinement_ring"], "超导磁约束环", "E5 多方块", "置于【湮灭反应腔】5×4×5 内；或围绕【以太祭坛】摆 4 座", "每座降 25% 反应腔爆炸率（满 4 座 100% 安全）；亦为召唤 Boss 祭坛必需结构"),
            (["singularity_stabilizer"], "视界奇点稳定器", "E5 多方块", "置于【湮灭反应腔】或【奇点压制机】周围 5×4×5 内", "反应腔每座 +2 湮灭粒（最高 12 粒）；压制机每座 -25t 耗时（最快 40t）"),
            (["aether_altar_core"], "★ 以太相位祭坛核心", "E6 Boss祭坛", "周围放 4 座磁约束环，手持【湮灭奇点】右键激活", "召唤 1:1 原版 373 方块四环巨构终局 Boss《以太吞噬者》！"),
            (["aether_crystal_block"], "以太晶块", "E4+ 储能块", "9× 以太锭压制，发光亮度 12", "合成【空元造物炉】等 E6 终局巨构的高密储能结构方块"),
            (["sanctum_core_pyro", "sanctum_core_hydro", "sanctum_core_voido"], "11 座上古圣所核心 (11种)", "E3~E5 遗迹", "自然生成于主世界/下界/末地 11 处元素分研圣所", "12m 内使 EP 捕集塔对应元素丰度飙升至 85%；右键或打守卫领《统御芯片》"),
            (["steel_block"], "工业钢栏杆 & 钢方块", "E1 工业建材", "钢锭合成，与原版铁栏杆同连接规则", "高强度工业厂房与核电隔离区防爆护栏与重型承重钢结构"),
        ],
        row_h=41,
    )

    # ==========================================================================
    # 右栏：全部物品、金属合金、化工核电、11 元素、36 神兵、神装与生态
    # ==========================================================================
    ry = 144

    # Table 5: 全部矿脉、金属与六大时代合金家族 (11 行覆盖 161 项)
    ry = draw_table(
        canvas, draw, RX, ry, RW,
        "表 5 · 全部矿脉、基础金属、六大时代合金与奇点物质家族（覆盖 161 项物品与方块）",
        "#E5D429",
        ["图标", "材料家族（涵盖形态）", "时代", "主要获取途径", "核心工业用途"],
        [118, 292, 160, 560, 920],
        [
            (["tin_ore", "aluminium_ore", "tungsten_ore", "uranium_ore"], "10 大工业矿脉 + 深层矿 (20种)", "E0~E4 矿脉", "主世界各深度自然生成：锡/银/铝/铅/镍/钴/铬/钨/铀/萤石", "入粉碎机享 2× 矿粉翻倍，是全部工业冶金、核燃料与氟化工的矿石源头"),
            (["iron_dust", "copper_plate", "gold_gear", "quartz_dust"], "原版金属件 & 辅助矿粉 (20种)", "E0~E2 基础", "铁/金/铜之粒·粉·板·齿·圈 + 煤/钻/绿宝石/青金石/石英粉", "前期机器框架、电解阳极、三氯氢硅/沸石筛原料与合金配料"),
            (["tin_ingot", "silver_ingot", "aluminium_ingot", "lead_ingot"], "轻重基础金属：锡/银/铝/铅 (28)", "E1~E3 金属", "各含 锭/粒/粉/板/齿/圈/块（铝可霍尔电解高产）", "锡/银做 E2 雷纹；铝板做 E3 EC包壳；铅防辐射做 E3 暮影与燃料组装"),
            (["nickel_ingot", "cobalt_ingot", "chromium_ingot", "tungsten_ingot"], "耐高温特种金属：镍/钴/铬/钨 (28)", "E3~E5 金属", "各含 锭/粒/粉/板/齿/圈/块（钨亦由熔核傀儡掉落）", "镍做暮影/离心；钴/铬做 E4 星心；钨板做 E4 EC包壳、钨齿轮做 E5 虚界"),
            (["lithium_ingot", "steel_ingot"], "能源碱金属 & 钢系：锂/钢 (14)", "E1~E4 金属", "钢由铁+煤冶炼；锂由矿脉或化工尾渣酸解回收", "钢是 E1 全系基石；锂粉在以太塔中子增殖制取核聚变【氚气瓶】！"),
            (["thundervein_alloy_ingot", "thundervein_alloy_plate"], "雷纹合金套 (锭/粒/粉/板/齿/圈/块)", "E2 核心合金", "合金炉 Mk.1 熔炼铜+锡+电导辅料", "升级 E2 雷纹合金外壳钥匙与全套 Mk.2 重工产线"),
            (["duskshade_alloy_ingot", "duskshade_alloy_plate"], "暮影合金套 (锭/粒/粉/板/齿/圈/块)", "E3 核心合金", "合金炉 Mk.2 熔炼掺铅防辐射合金", "升级 E3 暮影外壳钥匙、全套 Mk.3 与裂变/托卡马克核电设备"),
            (["starheart_alloy_ingot", "starheart_alloy_plate"], "星心合金套 (16帧NMM全套7件)", "E4 核心合金", "合金炉 Mk.3 熔炼钴/铬恒星耐热合金", "升级 E4 星心外壳钥匙、Mk.4 产线，线圈亦可当高空反物质捕集芯"),
            (["voidreach_alloy_ingot", "voidreach_alloy_plate"], "虚界合金套 (16帧NMM全套7件)", "E5 核心合金", "合金炉 Mk.4 熔炼空间折跃特种合金", "升级 E5 虚界外壳钥匙、7 路超高速 Mk.5 产线与湮灭对撞设备"),
            (["aether_ingot", "aether_plate", "aether_dust"], "以太金属套 (粉/锭/粒/板/齿/圈)", "E4+ 高维金属", "以太反应塔虹吸、击杀噬元生物/以太吞噬者掉落", "E5 EC包壳板、高阶神兵、湮灭发电核档2燃料(50M/t)与 E6 外壳升级"),
            (["mass_clump", "antimatter_clump", "annihilation_ingot", "annihilation_singularity"], "奇点 & 湮灭合金套 (12种)", "E5~E6 终极", "压缩机→质量团；Y≥128→反物质团；反应腔→湮灭粒/锭；压制→奇点", "锻造湮灭合金全套/湮灭之剑/四件套、召唤 Boss、250M E/t 发电核心！"),
        ],
        row_h=41,
    ) + 18

    # Table 6: 核燃料、无机化工气液、半导体与六大双元素合晶 (13 行覆盖 41 项)
    ry = draw_table(
        canvas, draw, RX, ry, RW,
        "表 6 · 核燃料 PUREX 链、现代化工气液钢瓶、半导体晶圆、六大双元素合晶与 Boss 核心（41 项）",
        "#4DF0C8",
        ["图标", "物品 / 流体名称", "时代", "来源设备", "核心用途与关键联动"],
        [118, 292, 160, 560, 920],
        [
            (["enriched_uranium", "empty_fuel_rod", "fuel_rod", "six_fuel_rod"], "浓缩铀 / 空棒 / 单&六联燃料棒", "E3 裂变核电", "离心机提纯浓缩铀 → 燃料组装机装填进空棒", "投入裂变堆燃料口燃烧发电（单棒 12k/t，六联 72k/t，以太超频翻倍！）"),
            (["spent_fuel_rod", "depleted_uranium"], "乏燃料棒 & 贫铀废料", "E3 PUREX闭环", "裂变堆废料口产出乏燃料棒；离心机副产贫铀", "★ 勿丢！酸浸釜把乏燃料溶成 2 贫铀+空壳 → P507 萃取再生浓缩铀+凋相粉！"),
            (["brine_salt", "sulfur_dust", "caustic_soda"], "工业粗盐 / 硫磺粉 / 工业烧碱", "E2 无机化工", "粗盐合成/采集；硫磺由熔核傀儡或尾渣酸解；烧碱由电解槽", "氯碱电解制盐酸、接触法制浓硫酸、水热合成 4A 沸石筛与 P507 萃取剂"),
            (["zeolite_sieve_empty", "gypsum_slag", "polymorphic_tailings", "carbon_ash_slag"], "4A沸石筛 / 石膏 / 尾渣 / 碳化废灰", "E2~E4 耗材渣", "酸浸釜制沸石筛；化工/EP产石膏与尾渣；热敏相入电炉变废灰", "沸石筛是 EP 捕集塔必消耗材；石膏/尾渣可进离心机/酸浸釜/压实机回收！"),
            (["empty_gas_cell", "pressurized_h2_cell", "pressurized_o2_cell", "hcl_acid_cell"], "空钢瓶 / 氢·氧·盐酸瓶 (4种)", "E2 气液容器", "金属制空钢瓶 → 工业电解槽电解水/盐水罐装", "氢气供单晶炉 & 高空反物质捕集；氧气制硫酸；盐酸制三氯氢硅"),
            (["sulfuric_acid_bucket", "hydrofluoric_acid_bucket", "p507_extractant_bucket", "coolant_bucket"], "浓硫酸 / AHF / P507 / 冷却液 (桶&瓶)", "E2~E3 工业液", "酸浸釜产浓硫酸/氢氟酸/P507；冷却液加工器产冷却液", "硫酸/AHF 酸浸与 PUREX；P507 逆流萃取；冷却液供裂变/深冷/EC/防失超"),
            (["uf6_gas_cell", "trichlorosilane_cell"], "六氟化铀(UF₆) / 三氯氢硅瓶", "E3~E4 气相", "衬铅酸浸釜：铀+AHF→UF₆；石英+盐酸→三氯氢硅", "UF₆ 进离心机高效提纯浓缩铀；三氯氢硅进柴氏单晶炉拉制多晶硅棒坯"),
            (["deuterium_cell", "tritium_cell"], "★ 聚变氘气瓶 & 氚气瓶", "E3~E4 聚变料", "深冷精馏『水』相+空瓶→氘；以太塔 2锂粉+空瓶→氚", "投入【托卡马克氘氚聚变发电堆】直接输出 500k ~ 1,000,000 E/t！"),
            (["liquid_aether_bucket", "phase_engine_scrap"], "液态以太桶 & 上古相位残片", "E4 以太源头", "打圣所守卫得残片 → 以太反应塔虹吸出液态以太", "裂变堆 2× 超冷超频、托卡马克 2× 增压、EP 全 11 相捕集、生/凋/空精炼！"),
            (["raw_silicon_boule", "silicon_wafer", "etched_phase_wafer", "phase_circuit"], "多晶硅→晶圆→光刻晶圆→相位电路", "E4 半导体链", "柴氏单晶炉拉多晶硅→切晶圆→光相+王水蚀刻→装配电路", "E4~E6 高端科研设备、充能神兵核心与超算控制板必备电子元件"),
            (["superconducting_coil", "aqua_regia_etchant", "stellar_first_wall"], "超导线圈 / 光刻王水 / 恒星第一壁", "E4 双元素合晶", "以太塔合晶：冰+雷→超导；火+水→王水；地+火→恒星第一壁", "超导捕空相/升E5外壳；王水蚀刻相位晶圆；恒星第一壁造托卡马克与反应腔"),
            (["baryon_confinement_lining", "warp_prism", "duality_catalyst"], "重子衬套 / 折跃棱镜 / 生灭媒质", "E4~E5 合晶", "以太塔合晶：冰+地→衬套；空+光→棱镜；生+凋→生灭催化剂", "衬套做反物质捕集芯(不耗)；棱镜升E6外壳；生灭催化剂压制【湮灭奇点】"),
            (["rogue_phase_core", "world_gene_seed"], "★ 失控相位引擎核 & 世界基因火种", "E6 Boss必掉", "击败终局 Boss《以太吞噬者》100% 双双掉落", "分别合成 E6 双冠毕业巨构：【空元造物炉】与【世界基因库复苏终端】！"),
        ],
        row_h=41,
    ) + 18

    # Table 7: 11 大本征元素全链材料速查表 (11 行覆盖 58 项元素材料与芯片)
    ry = draw_table(
        canvas, draw, RX, ry, RW,
        "表 7 · 11 大本征元素全阶材料速查（每元素均含：粗捕集 → [酸浸母液] → 精炼粉 → 本征稳态块 + 统御芯片，共 58 项）",
        "#63688F",
        ["图标", "本征元素 (12宫格原色)", "时代", "专属精炼工艺线", "核心联动用途与特色神兵方向"],
        [118, 242, 110, 480, 1100],
        [
            (["pyro_crude_concentrate", "pyro_refined_dust", "pyro_compact", "pyro_mastery_chip"], "火 · Pyro (#FF3000)", "E3", "酸浸釜(3N母液) → P507萃取箱 → EC烧结", "合晶【光刻王水/恒星第一壁】；神兵《炽热之舞/穿膛之熔/枪尖之火》高频聚爆"),
            (["cryo_crude_concentrate", "cryo_refined_dust", "cryo_compact", "cryo_mastery_chip"], "冰 · Cryo (#C8FFFD)", "E3", "林德双塔深冷精馏塔(冷媒) → EC烧结", "合晶【超导线圈/重子衬套】；神兵《冻结之时/冰封之心/极寒之流》绝对零度定身"),
            (["hydro_crude_concentrate", "hydro_refined_dust", "hydro_compact", "hydro_mastery_chip"], "水 · Hydro (#3151DB)", "E3", "林德深冷精馏塔(★+空瓶副产氘气瓶!) → EC", "★ 核聚变【氘】量产源！神兵《天一校注》水法器可一键净化裂变核辐射中毒！"),
            (["electro_crude_concentrate", "electro_refined_dust", "electro_compact", "electro_mastery_chip"], "雷 · Electro (#DE00FF)", "E3", "酸浸釜(3N母液) → P507萃取箱 → EC烧结", "合晶【超导线圈】；神兵《雷公/电母/霹雳》链式电解跳跃与高频相变破甲"),
            (["anemo_crude_concentrate", "anemo_refined_dust", "anemo_compact", "anemo_mastery_chip"], "风 · Anemo (#B2FFEA)", "E4", "林德深冷精馏塔(亦由相位水母掉落) → EC", "神兵《气波暗涌/声波破墙/大风起兮》漩涡聚怪牵引、移速/急迫谐振增益"),
            (["geo_crude_concentrate", "geo_refined_dust", "geo_compact", "geo_mastery_chip"], "地 · Geo (#FFDE00)", "E4", "酸浸釜(3N母液) → P507萃取箱 → EC烧结", "合晶【恒星第一壁/重子衬套】；神兵《大地勘探系 G-3000/4000/5000》重盾护甲"),
            (["dendro_crude_concentrate", "dendro_refined_dust", "dendro_compact", "dendro_mastery_chip"], "木 · Dendro (#1E4F00)", "E4", "超临界真空冻干机(⚠ 严禁进电炉!) → EC", "神兵《草长莺飞/生机勃勃/万紫千红》缠绕禁锢、光合回饱食度与烈焰蔓延"),
            (["optico_crude_concentrate", "optico_refined_dust", "optico_compact", "optico_mastery_chip"], "光 · Optico (#FFFFFF)", "E4", "柴氏单晶炉(+硅晶圆提拉9N单晶) → EC", "蚀刻相位晶圆 + 合晶【折跃棱镜】；神兵《脉冲星/中子星/恒星》耀斑致盲狙击"),
            (["birtho_crude_concentrate", "birtho_refined_dust", "birtho_compact", "birtho_mastery_chip"], "生 · Birtho (#65FF70)", "E5", "超临界冻干机(+液态以太 · ⚠禁电炉) → EC", "合晶【生灭双极媒质】；神兵《世间续生之管/针/剂》强效回血 + 净化核辐射中毒！"),
            (["deatho_crude_concentrate", "deatho_refined_dust", "deatho_compact", "deatho_mastery_chip"], "凋 · Deatho (#796152)", "E5", "超临界冻干 / ★ P507处理贫铀PUREX副产!", "合晶【生灭媒质】；神兵《趁你病/吸你血/要你命》叠层熵增侵蚀与生灭法则真伤"),
            (["voido_crude_concentrate", "voido_refined_dust", "voido_compact", "voido_mastery_chip"], "空 · Voido (#101012)", "E5", "以太反应塔潘宁超导磁阱(+超导+以太) → EC", "合晶【亚空间折跃棱镜】；神兵《寰宇之断切/虚无之去往/洪流之飞梭》虚无斩杀"),
        ],
        row_h=41,
    ) + 18

    # Table 8: 全 41 件武装、湮灭超模装、8 黑匣子与 6 生物刷怪蛋 (8 行覆盖 55 项)
    ry = draw_table(
        canvas, draw, RX, ry, RW,
        "表 8 · 36 充能神兵、湮灭冠名超模神装、8 枚 UEG 加密黑匣子与 6 大独立建模生物生态（共 55 项）",
        "#FF2E43",
        ["图标", "装备 / 收藏 / 生态类别", "数量 / 档位", "获取 / 充能方式", "核心战斗用途与世界观功能"],
        [118, 292, 160, 560, 920],
        [
            (["pyro_blade", "electro_blade", "voido_blade"], "11 把元素魔导战刃", "11 把 · E3~E5", "对应本征稳态块+相位电路铸造；永不磨损，吃 E 电", "普攻挂 6s 元素印记触发 55 双元素反应；右键(2.5k E) 6.5m 扇形相位弧光斩！"),
            (["cryo_railbow", "optico_railbow", "deatho_railbow"], "11 把电磁导轨相位弓弩", "11 把 · E3~E5", "无需箭矢！潜行右键任意供电口可快充电容", "右键(2k E) 瞬发 44m 贯穿相位束，专为远距离切元素击碎 Boss 高空护盾而生！"),
            (["hydro_artifact", "birtho_artifact", "anemo_artifact"], "11 件元素战术法器", "11 件 · E3~E5", "同上充能；右键展开范围元素战术领域", "大范围群体挂印记/回血/增伤；★ 水系《天一校注》& 生系《续生之剂》净化核辐射！"),
            (["energy_recovery_interface", "energy_recovery_protocol", "energy_recovery_transmission"], "随身能量恢复核 (3 档)", "3 件 · E3~E5", "潜行右键发电口/能源口蓄电，放背包自动生效", "随身无线为全身 36 把充能神兵、湮灭之剑与四件套持续无损补电续航！"),
            (["annihilation_sword"], "★ 《湮灭之剑》", "1 把 · 冠名神兵", "湮灭奇点 + 湮灭合金锭 + 以太锭锻造；50M E 电容", "88 基础攻、永不磨损；每刀抹除 25% 最大生命无敌帧真伤并碎盾；右键 12m 视界坍缩！"),
            (["annihilation_helmet", "annihilation_chestplate", "annihilation_leggings", "annihilation_boots"], "★ 湮灭合金四件套神甲", "4 件 · 头胸腿靴", "湮灭奇点 + 湮灭合金板铸造；整套穿戴自动激活", "全天候创造模式自由飞行 + 极高减伤 + 濒死自动触发绝境相位回溯护盾！"),
            (["ueg_lore_chip_1", "ueg_lore_chip_4", "ueg_lore_chip_7", "ueg_lore_chip_8"], "UEG 联邦加密黑匣子 #01~#08", "8 枚 · 剧情档案", "圣所探索 / 合成解锁，手持右键接入个人终端解码", "完整拼凑黄金纪元→核能PUREX→失超灾变→六大生态→奇点对撞→火种重启全剧情！"),
            (["phase_jelly_spawn_egg", "pyroclast_automaton_spawn_egg", "isotope_wraith_spawn_egg", "rogue_phase_core"], "6 大独立建模生物生态", "6 生物 / 刷怪蛋", "自然群系生成 + 祭坛召唤（每只均有专属 3D 模型）", "以太吞噬者(原版373方块Boss) / 圣所守卫 / 噬元生物 / 相位水母 / 熔核傀儡 / 辐射畸变体"),
        ],
        row_h=43,
    )

    # ===== 底部汇总状态栏 =====
    fy = max(ly, ry) + 20
    draw.rectangle([36, fy, W - 36, H - 24], fill=(12, 18, 28, 255), outline=hex_rgba("#29D3FF"), width=2)
    draw.text((60, fy + 18),
              "★ 全模组 377 项物品/方块均已在游戏内挂载自动中文 Tooltip 说明书（蓝字写工艺定位，灰斜体写世界观档案）  |  配套大图：docs/TECH_TREE.png（全分支科技树） · docs/MACHINE_USAGE_GUIDE.png（56台机器逐槽放料图） · docs/PROJECT_OUTLINE.md（项目大纲）",
              font=F_SUB, fill=hex_rgba("#4DF0C8"))

    OUT_REPO.parent.mkdir(parents=True, exist_ok=True)
    OUT_ARTIFACT.parent.mkdir(parents=True, exist_ok=True)
    canvas.save(OUT_REPO, "PNG", optimize=True)
    shutil.copy2(OUT_REPO, OUT_ARTIFACT)
    print(f"[OK] Saved 4K Master Catalog Table ({W}x{H}), left_end={ly}, right_end={ry}:")
    print(f"     Repo:     {OUT_REPO}")
    print(f"     Artifact: {OUT_ARTIFACT}")


if __name__ == "__main__":
    main()
