#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
《湮灭物质 × 以太纪元》全 56 台机器怎么用 · 逐槽放料实操说明书大图生成器（3840×2780）：
- 严格对照 Java 源码（AetherMachineBlockEntity / SimpleMachineBlockEntity /
  FurnaceGeneratorBlockEntity / CoolantProcessorBlockEntity / FissionReactorControllerBlockEntity），
  100% 真实无误地标注每一台机器的【放什么进哪个槽 → 产什么出哪个槽】及避坑提醒；
- 全程使用模组真实像素图标与开源免费字体（得意黑 + 思源黑体 / Noto Sans SC）。
"""

from __future__ import annotations
import shutil
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
RES_TEX = ROOT / "src" / "main" / "resources" / "assets" / "annihilation" / "textures"
GEN_TEX = ROOT / "src" / "main" / "generated" / "assets" / "annihilation" / "textures"

OUT_REPO = ROOT / "docs" / "MACHINE_USAGE_GUIDE.png"
OUT_ARTIFACT = Path(
    r"C:\Users\29563\.gemini\antigravity-cli\brain\461b8c0c-0aab-4bb1-8aea-c3b36b831f2d\machine_usage_guide.png"
)

FONT_DISPLAY = r"C:\Users\29563\AppData\Local\Microsoft\Windows\Fonts\SmileySans-Oblique.ttf"
FONT_SANS = r"C:\Users\29563\AppData\Local\Microsoft\Windows\Fonts\SourceHanSansSC-Regular-2.otf"
FONT_BOLD = r"C:\Windows\Fonts\NotoSansSC-VF.ttf"

W, H = 3840, 2780


def load_font(path: str, size: int, bold: bool = False) -> ImageFont.FreeTypeFont:
    f = ImageFont.truetype(path, size)
    if bold and hasattr(f, "set_variation_by_axes"):
        try:
            f.set_variation_by_axes([700])
        except Exception:
            pass
    return f


F_TITLE = load_font(FONT_DISPLAY, 54)
F_SUB = load_font(FONT_SANS, 21)
F_SEC = load_font(FONT_DISPLAY, 32)
F_CARD_TITLE = load_font(FONT_BOLD, 21, bold=True)
F_BADGE = load_font(FONT_BOLD, 15, bold=True)
F_SLOT_TAG = load_font(FONT_BOLD, 14, bold=True)
F_LINE = load_font(FONT_SANS, 16)
F_LINE_BOLD = load_font(FONT_BOLD, 16, bold=True)
F_WARN = load_font(FONT_BOLD, 15, bold=True)
F_TINY = load_font(FONT_SANS, 14)

ICON_CACHE: dict[tuple[str, int], Image.Image] = {}


def load_icon(tex_rel: str, size: int = 36) -> Image.Image:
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


def chamfer(draw: ImageDraw.ImageDraw, x0: int, y0: int, x1: int, y1: int, fill, outline, ch: int = 8, width: int = 2):
    pts = [
        (x0 + ch, y0), (x1 - ch, y0), (x1, y0 + ch), (x1, y1 - ch),
        (x1 - ch, y1), (x0 + ch, y1), (x0, y1 - ch), (x0, y0 + ch),
    ]
    draw.polygon(pts, fill=fill, outline=outline)
    if width > 1:
        draw.line(pts + [pts[0]], fill=outline, width=width)


def icon_box(canvas: Image.Image, draw: ImageDraw.ImageDraw, icon_id: str, x: int, y: int, size: int, border):
    pad = 4
    draw.rectangle([x, y, x + size + pad * 2, y + size + pad * 2], fill=(12, 17, 26, 255), outline=border, width=2)
    ic = load_icon(icon_id, size)
    canvas.paste(ic, (x + pad, y + pad), ic)


def pill(draw: ImageDraw.ImageDraw, x: int, y: int, text: str, bg, fg=(10, 14, 20, 255), font=F_SLOT_TAG) -> int:
    tw = int(draw.textlength(text, font=font))
    pw = tw + 14
    draw.rectangle([x, y, x + pw, y + 22], fill=bg)
    draw.text((x + 7, y + 2), text, font=font, fill=fg)
    return pw


def draw_recipe_row(canvas: Image.Image, draw: ImageDraw.ImageDraw, x: int, y: int,
                    tag: str, tag_col, icons: list[str], text: str, text_col=(224, 236, 248, 255)):
    pw = pill(draw, x, y + 3, tag, tag_col, fg=(10, 14, 20, 255))
    cx = x + pw + 8
    for ic_id in icons:
        icon_box(canvas, draw, ic_id, cx, y - 1, 24, (70, 92, 118, 255))
        cx += 36
    draw.text((cx + 4, y + 4), text, font=F_LINE, fill=text_col)


def draw_section_banner(draw: ImageDraw.ImageDraw, x: int, y: int, w: int, title: str, sub: str, accent):
    chamfer(draw, x, y, x + w, y + 44, (14, 20, 30, 255), accent, ch=6, width=2)
    draw.rectangle([x + 6, y, x + 16, y + 44], fill=accent)
    draw.text((x + 28, y + 5), title, font=F_SEC, fill=(244, 250, 255, 255))
    tw = int(draw.textlength(title, font=F_SEC))
    draw.text((x + 48 + tw, y + 11), sub, font=F_LINE, fill=accent)


def draw_header(canvas: Image.Image, draw: ImageDraw.ImageDraw):
    draw.rectangle([0, 0, W, 204], fill=(11, 16, 25, 255))
    draw.rectangle([0, 200, W, 204], fill=hex_rgba("#29D3FF"))
    draw.rectangle([0, 0, 14, 200], fill=hex_rgba("#FF7A1A"))

    draw.text((38, 16), "《湮灭物质 × 以太纪元》全 56 台机器怎么用 · 逐槽放料实操手册", font=F_TITLE, fill=(242, 249, 255, 255))
    draw.text((40, 82), "一眼看懂每一台机器【该往哪个槽放什么、需要什么流体、能不能供电、会产出什么、有哪些坑】", font=F_SUB, fill=(148, 206, 232, 255))
    draw.text((40, 116), "• 耗电机器：只要紧贴发电机 / 裂变能源口 / 聚变堆 / 湮灭发电核（或导线）即可自动吸电；发电机器六面自动向外推电。", font=F_LINE, fill=(208, 224, 240, 255))
    draw.text((40, 144), "• 通用流体槽 [F]（新 17 台机器左下角）：放满桶（水/冷却液/浓硫酸/氢氟酸/P507/液态以太）自动灌进左罐；放空桶自动从右罐接液！", font=F_LINE, fill=hex_rgba("#4DF0C8"))
    draw.text((40, 172), "• 顶栏防脸盲：全部 56 台机器打开 UI 后正上方均配有对应时代颜色的【实体汉字铭牌框】，照着名字对号入座即可。", font=F_LINE, fill=hex_rgba("#FFD84D"))

    # 右上角：新 17 台机器通用槽位分布速览示意图
    sx, sy, sw, sh = 2490, 14, 1314, 174
    chamfer(draw, sx, sy, sx + sw, sy + sh, (15, 22, 34, 255), hex_rgba("#29D3FF"), ch=8, width=2)
    draw.text((sx + 18, sy + 10), "新 17 台化工/元素/聚变/奇点/E6 机器通用槽位图解（记牢这 6 个槽位代号！）", font=F_CARD_TITLE, fill=hex_rgba("#29D3FF"))

    slots_demo = [
        ("F", "左下流体槽", "放满桶/酸瓶灌左罐\n放空桶从右罐接液", "#4AE3FF"),
        ("I1", "左上主料槽", "放核心原料 / 燃料1\n或待复制物品", "#FF9E38"),
        ("I2", "左下副料槽", "放配料 / 燃料2\n或可复用衬套(不消耗)", "#FFD84D"),
        ("CAT", "中下催化/模具", "放统御芯片(不消耗)\n或第三原料/蚀刻液", "#C966FF"),
        ("O1/O2", "右侧主/副输出", "O1 主产物\nO2 副产物/空瓶回收", "#4DF07A"),
        ("OUT/PWR", "右罐 & 能量柱", "OUT 右侧产出液罐\nPWR 64位电量条", "#F5D77F"),
    ]
    bw = (sw - 36 - 5 * 10) // 6
    for i, (code, name, desc, col) in enumerate(slots_demo):
        bx = sx + 18 + i * (bw + 10)
        by = sy + 46
        c = hex_rgba(col)
        chamfer(draw, bx, by, bx + bw, by + 114, (10, 15, 23, 255), c, ch=5, width=2)
        pill(draw, bx + 8, by + 8, code, c)
        draw.text((bx + 8, by + 36), name, font=F_LINE_BOLD, fill=(242, 248, 255, 255))
        lines = desc.split("\n")
        draw.text((bx + 8, by + 62), lines[0], font=F_TINY, fill=(185, 206, 224, 255))
        draw.text((bx + 8, by + 84), lines[1], font=F_TINY, fill=(185, 206, 224, 255))


def draw_section_a_original(canvas: Image.Image, draw: ImageDraw.ImageDraw):
    """区域 A：原版全部 35 台机器（30 台 Mk.1~5 + 5 台独立/核电机）"""
    top = 220
    draw_section_banner(
        draw, 36, top, W - 72,
        "一、原版重工与裂变核电系列（全部 35 台：30 台 Mk.1~Mk.5 + 火力/冷却液/离心/燃料组装/裂变多方块）",
        "Mk.1→Mk.5 同系用法完全一致，仅并行通道/输入槽位与速度逐代提升！",
        hex_rgba("#FF7A1A"),
    )

    cards_a = [
        # (title, badge, col_hex, icons_list, rows[(tag, col, icons, desc)], tip_line)
        (
            "粉碎机 Mk.1 ~ Mk.5（5台）", "E1~E5 · 1/2/3/5/7路并行", "#FF7A1A",
            ["crusher_mk1", "crusher_mk2", "crusher_mk3", "crusher_mk4", "crusher_mk5"],
            [
                ("输入槽", "#FF9E38", ["uranium_ore", "steel_ingot"], "放任意原矿 / 金属锭 / 煤炭 / 石英 / 萤石"),
                ("输出槽", "#4DF07A", ["uranium_dust", "iron_dust"], "产对应矿粉（原矿双倍产粉！合金与化工原料源头）"),
            ],
            "耗时 80t/次 · 80~800k E/t（按时代递增）",
        ),
        (
            "合金炉 Mk.1 ~ Mk.5（5台）", "E1~E5 · 3~7输入槽", "#29D3FF",
            ["alloy_smelter_mk1", "alloy_smelter_mk2", "alloy_smelter_mk3", "alloy_smelter_mk4", "alloy_smelter_mk5"],
            [
                ("多输入槽", "#FF9E38", ["tin_ingot", "lead_ingot"], "按配方放入多种金属锭/矿粉（Mk.1~5 依次支持 3~7 料）"),
                ("输出槽", "#4DF07A", ["thundervein_alloy_ingot", "annihilation_alloy_ingot"], "熔炼雷纹 / 暮影 / 星心 / 虚界 / 湮灭等各时代合金锭"),
            ],
            "耗时 200t/次 · 打造下一代外壳钥匙的必经设备！",
        ),
        (
            "压板机 Mk.1 ~ Mk.5（5台）", "E1~E5 · 1/2/3/5/7路并行", "#E5D429",
            ["plate_press_mk1", "plate_press_mk2", "plate_press_mk3", "plate_press_mk4", "plate_press_mk5"],
            [
                ("输入槽", "#FF9E38", ["steel_ingot", "aether_ingot"], "放任意工业金属锭（钢/铝/钨/各时代合金/以太锭）"),
                ("输出槽", "#4DF07A", ["steel_plate", "aether_plate"], "轧制对应金属板（升级外壳钥匙 & EC烧结包壳用）"),
            ],
            "耗时 40t/次 · 全系最快单件成型机",
        ),
        (
            "切齿机 Mk.1 ~ Mk.5（5台）", "E1~E5 · 1/2/3/5/7路并行", "#B366FF",
            ["gear_cutter_mk1", "gear_cutter_mk2", "gear_cutter_mk3", "gear_cutter_mk4", "gear_cutter_mk5"],
            [
                ("输入槽", "#FF9E38", ["iron_plate", "tungsten_ingot"], "放对应金属锭或金属板"),
                ("输出槽", "#4DF07A", ["iron_gear", "tungsten_gear"], "精密切削对应工业齿轮（组装外壳与机器传动用）"),
            ],
            "耗时 80t/次 · 替代早期手工锉刀",
        ),
        (
            "绕线机 Mk.1 ~ Mk.5（5台）", "E1~E5 · 1/2/3/5/7路并行", "#FF2E43",
            ["coil_former_mk1", "coil_former_mk2", "coil_former_mk3", "coil_former_mk4", "coil_former_mk5"],
            [
                ("输入槽", "#FF9E38", ["nickel_ingot", "starheart_alloy_ingot"], "放铜/铁/镍/各时代合金锭"),
                ("输出槽", "#4DF07A", ["copper_coil", "starheart_alloy_coil"], "绕制电磁线圈（升级外壳与强磁机器必备）"),
            ],
            "耗时 60t/次 · 替代早期手工钳子",
        ),
        (
            "电炉 Mk.1 ~ Mk.5（5台）", "E1~E5 · 极速 100t→1t", "#FF7A1A",
            ["electric_furnace_mk1", "electric_furnace_mk2", "electric_furnace_mk3", "electric_furnace_mk4", "electric_furnace_mk5"],
            [
                ("输入槽", "#FF9E38", ["tin_dust", "steel_dust"], "放任意原版/模组可烧炼矿石、矿粉或食物"),
                ("输出槽", "#4DF07A", ["tin_ingot", "steel_ingot"], "高速产成品（Mk.5 达惊人的 1 tick/件 瞬烧！）"),
            ],
            "⚠ 警告：『木/生/凋』热敏元素放进电炉会 100% 碳化成废灰！",
        ),
        (
            "火力发电机（1台）", "E1 发电 · +1,200 E/t", "#FFD84D",
            ["furnace_generator"],
            [
                ("燃料槽", "#FF9E38", ["coal_dust"], "放煤炭 / 木炭 / 煤炭块 / 木板等任意原版熔炉燃料"),
                ("输出电", "#FFD84D", ["steel_casing"], "存满 300k E，六面自动向相邻机器推送电力！"),
            ],
            "开荒第一台发电设备，紧贴 Mk.1 机器即可供电",
        ),
        (
            "冷却液加工器（1台）", "E2 制冷 · -2,000 E/t", "#29D3FF",
            ["coolant_processor"],
            [
                ("进料+水", "#4AE3FF", ["fluorite_dust", "infinite_water"], "物品槽放【萤石粉】 + 左侧水罐接【纯水/无限水】"),
                ("右液罐", "#4DF07A", ["coolant_bucket"], "200t 产出 1000mB【氟化冷却液】（核电/深冷/EC必备）"),
            ],
            "建议贴着【无限水源块】放置，全自动源源不断产冷却液",
        ),
        (
            "离心机 & 燃料组装机（2台）", "E3 核燃料双机", "#E5D429",
            ["centrifuge", "fuel_assembler"],
            [
                ("离心机", "#FF9E38", ["uranium_dust", "uf6_gas_cell"], "放铀粉 / UF₆ / 尾渣 / 石膏 → 提纯【浓缩铀】(副槽5%贫铀)"),
                ("组装机", "#4DF07A", ["enriched_uranium", "empty_fuel_rod", "fuel_rod"], "左2槽放【浓缩铀 + 空燃料棒壳】→ 产单/六联核燃料棒"),
            ],
            "核裂变发电的直接上游双机；也支持回收化工尾渣与石膏",
        ),
        (
            "核裂变反应堆多方块（1+4构件）", "E3 发电 · 12k~144k E/t", "#4DF07A",
            ["fission_reactor_controller", "reactor_casing", "reactor_fuel_port", "reactor_energy_port", "reactor_waste_port"],
            [
                ("燃料+冷", "#4AE3FF", ["six_fuel_rod", "coolant_bucket", "liquid_aether_bucket"], "燃料口放燃料棒 + 冷却口通冷却液或【液态以太(2×超冷&2×发电!)】"),
                ("电+乏料", "#FFD84D", ["spent_fuel_rod"], "能源口巨量供电；废料口出【乏燃料棒】(送酸浸釜 PUREX 回收!)"),
            ],
            "⚠ 防爆：堆体须用外壳封严并保证冷却不断流；水/生法器可清核辐射！",
        ),
    ]

    cols = 5
    gap_x, gap_y = 14, 14
    cw = (W - 72 - gap_x * (cols - 1)) // cols
    ch = 264
    start_y = top + 56
    for idx, (title, badge, chex, icons, rows, tip) in enumerate(cards_a):
        r, c = divmod(idx, cols)
        x = 36 + c * (cw + gap_x)
        y = start_y + r * (ch + gap_y)
        acc = hex_rgba(chex)
        chamfer(draw, x, y, x + cw, y + ch, (12, 17, 25, 255), (acc[0] // 2 + 25, acc[1] // 2 + 25, acc[2] // 2 + 25, 255), ch=8, width=2)
        draw.rectangle([x + 6, y, x + cw - 6, y + 4], fill=acc)
        # 顶栏：标题 + 时代徽章
        draw.text((x + 12, y + 10), title, font=F_CARD_TITLE, fill=(244, 250, 255, 255))
        bw = int(draw.textlength(badge, font=F_BADGE)) + 14
        draw.rectangle([x + cw - bw - 10, y + 12, x + cw - 10, y + 34], fill=acc)
        draw.text((x + cw - bw - 3, y + 14), badge, font=F_BADGE, fill=(10, 14, 20, 255))

        # 实机图标展示条（全部图标一字排开！）
        ix = x + 12
        iy = y + 44
        for ic in icons:
            icon_box(canvas, draw, ic, ix, iy, 36, acc)
            ix += 50

        # 放料行
        ry = y + 102
        for tag, tcol, r_icons, r_desc in rows:
            draw_recipe_row(canvas, draw, x + 12, ry, tag, hex_rgba(tcol), r_icons, r_desc)
            ry += 56

        # 底部提示条
        tip_is_warn = tip.startswith("⚠")
        draw.rectangle([x + 10, y + ch - 38, x + cw - 10, y + ch - 10],
                       fill=(46, 18, 22, 255) if tip_is_warn else (18, 26, 38, 255))
        draw.text((x + 18, y + ch - 34), tip, font=F_WARN if tip_is_warn else F_TINY,
                  fill=hex_rgba("#FF6E7A") if tip_is_warn else (164, 198, 222, 255))


def draw_section_b_aether_machines(canvas: Image.Image, draw: ImageDraw.ImageDraw):
    """区域 B：全部 17 台新机器逐台大卡 + 1 张辅助方块（4无限源/祭坛/圣所）大卡 = 18 张卡（3列×6行）"""
    top = 846
    draw_section_banner(
        draw, 36, top, W - 72,
        "二、全部 17 台现代化工 · 11 元素精炼 · 核聚变 · 正反物质 · E6 终局机器逐台放料表（+ 辅助方块）",
        "每台机器均直接列出【每个槽位该放什么东西 → 产出什么】，照图放料 100% 运行！",
        hex_rgba("#29D3FF"),
    )

    cards_b = [
        # --- Row 1: E2~E3 基础化工 & EP ---
        (
            "1. 工业氯碱与炼铝电解槽", "E2 · -400 E/t", "#29D3FF", "industrial_electrolyzer",
            [
                ("氯碱", "#4AE3FF", ["brine_salt", "empty_gas_cell", "hcl_acid_cell"], "F通水 + I1盐卤 + I2×2空瓶 → O1盐酸瓶 + O2烧碱"),
                ("水电", "#4AE3FF", ["empty_gas_cell", "pressurized_h2_cell", "pressurized_o2_cell"], "F通水 + I1×2空钢瓶 → O1氢气瓶 + O2氧气瓶"),
                ("炼铝", "#FF9E38", ["aluminium_dust", "fluorite_dust", "aluminium_ingot"], "I1×2铝粉 + I2萤石粉 + CAT煤粉/木炭 → O1×2铝锭"),
            ],
            "化工起点！先给左下槽 [F] 放水桶（或贴无限水源）灌进左液罐",
        ),
        (
            "2. 衬铅湿法酸浸与氟化釜", "E2/E3 · -800 E/t", "#29D3FF", "chemical_leaching_reactor",
            [
                ("制酸", "#E5D429", ["sulfur_dust", "sulfuric_acid_cell", "ahf_acid_cell"], "水+硫+氧→浓硫酸；2萤石+硫酸→氢氟酸+石膏；2石英+铝+烧碱→4沸石筛"),
                ("萃取/硅", "#B366FF", ["uranium_dust", "uf6_gas_cell", "p507_extractant_cell"], "2铀+氢氟酸+空瓶→2UF₆；煤+烧碱+硫酸→P507；2火/雷/地粗相+酸→2母液"),
                ("PUREX", "#4DF07A", ["spent_fuel_rod", "depleted_uranium", "empty_fuel_rod"], "★ I1乏燃料棒 + I2硫酸/氢氟酸瓶 → O1×2贫铀 + O2回收空燃料棒！"),
            ],
            "万能湿法反应釜：同时负责 4×尾渣+硫酸 → 2硫粉+1锂粉回收！",
        ),
        (
            "3. EP 环境多相捕集塔", "E3 · -1,600 E/t", "#E5D429", "element_purifier",
            [
                ("必填", "#4AE3FF", ["zeolite_sieve_empty", "coolant_bucket", "liquid_aether_bucket"], "I1放【空沸石分子筛】 + F灌溶剂（水捕E3 / 冷却液捕E4 / 液态以太捕全11相）"),
                ("锁相", "#C966FF", ["pyro_mastery_chip"], "I2（可选）放某元素《统御芯片》：当地丰度≥1.5%时 100% 定向只抽该元素！"),
                ("产出", "#4DF07A", ["pyro_crude_concentrate", "polymorphic_tailings"], "O1出 2~4× 元素粗捕集相 + O2出多相尾渣（看中央 11 柱光谱选群系！）"),
            ],
            "放圣所核心 12m 内可让对应元素丰度飙到 85%！溶剂越高级单次产量越多",
        ),
        # --- Row 2: E3 精炼 & 质量 & 聚变 ---
        (
            "4. P507 逆流串级萃取箱", "E3 · -2,400 E/t", "#E5D429", "mixer_settler_bank",
            [
                ("火雷地", "#FF9E38", ["pyro_leach_liquor", "p507_extractant_cell", "pyro_refined_dust"], "I1放 2× 火/雷/地【酸浸母液】 + I2(或F罐)放 P507 → O1出 2× 精炼粉"),
                ("PUREX", "#4DF07A", ["depleted_uranium", "enriched_uranium", "deatho_refined_dust"], "★ I1放 2× 贫铀 + I2(或F罐)放 P507 → O1再生【浓缩铀】+ O2【凋相精炼粉】"),
            ],
            "P507 有机相 95% 闭路循环：走 F 液罐每批只耗 50mB，走钢瓶仅 15% 概率消耗！",
        ),
        (
            "5. 林德双塔深冷精馏塔", "E3 · -2,800 E/t", "#E5D429", "cryogenic_distillation_column",
            [
                ("冰水风", "#4AE3FF", ["cryo_crude_concentrate", "coolant_bucket", "cryo_refined_dust"], "F灌【氟化冷却液】(200mB/次) + I1放 冰/水/风 粗捕集相 → O1出 2× 精炼粉"),
                ("副产氘", "#FFD84D", ["hydro_crude_concentrate", "empty_gas_cell", "deuterium_cell"], "★ 精馏『水』相时在 I2 放入【空钢瓶】→ O2 额外副产聚变【氘气瓶】！"),
            ],
            "托卡马克核聚变【氘】燃料的唯一量产源！记得在 I2 常备空钢瓶",
        ),
        (
            "6. 重子物质压缩机", "E3 · -2,000 E/t", "#E5D429", "matter_compressor",
            [
                ("输入", "#FF9E38", ["polymorphic_tailings", "gypsum_slag"], "I1放 任意 64 个同种物品（圆石 / 泥土 / 矿渣 / 多余方块都行，不用流体）"),
                ("输出", "#4DF07A", ["mass_clump"], "每 64 个物品压实成 1 份重子【质量团】（80 tick）"),
            ],
            "专门消化挖矿垃圾与尾渣！产出的质量团供 E5 湮灭反应腔和发电核使用",
        ),
        # --- Row 3: E3 聚变发电 & E4 单晶/冻干 ---
        (
            "7. ★ 托卡马克氘氚聚变发电堆", "E3 发电 · +500k~1M E/t", "#FFD84D", "tokamak_fusion_reactor",
            [
                ("主燃料", "#FFD84D", ["deuterium_cell", "tritium_cell", "empty_gas_cell"], "I1放【氘气瓶】 + I2放【氚气瓶】→ 燃烧 400t 发电 +500,000 E/t 并退还 2 空瓶"),
                ("超频液", "#A8B4FF", ["liquid_aether_bucket"], "★ F罐通入【液态以太】(250mB/轮) → 发电直接翻倍至 +1,000,000 E/t！"),
            ],
            "大型主力发电站！六面自动向外推电，电量满仓时自动暂停绝不浪费燃料",
        ),
        (
            "8. 柴氏悬浮区熔单晶炉", "E4 · -4,000 E/t", "#B366FF", "czochralski_puller",
            [
                ("拉硅锭", "#FF9E38", ["trichlorosilane_cell", "pressurized_h2_cell", "raw_silicon_boule"], "I1三氯氢硅瓶 + I2氢气瓶 → O1×2多晶硅晶锭 + O2×2空瓶"),
                ("9N光相", "#FFFFFF", ["optico_crude_concentrate", "silicon_wafer", "optico_refined_dust"], "I1×2『光』粗捕集相 + I2硅晶圆 → O1×2 9N『光』精炼粉"),
                ("光刻", "#C966FF", ["silicon_wafer", "aqua_regia_etchant", "etched_phase_wafer"], "I1硅晶圆 + I2『光』精炼粉 + CAT王水蚀刻液 → O1×2 高维相位晶圆"),
            ],
            "不用接流体罐！专为半导体晶圆与『光』相 9N 单晶提纯打造",
        ),
        (
            "9. 超临界萃取与真空冻干机", "E4 · -4,200 E/t", "#B366FF", "supercritical_lyophilizer",
            [
                ("木相", "#65FF70", ["dendro_crude_concentrate", "coolant_bucket", "dendro_refined_dust"], "F灌【冷却液】(或液态以太) + I1『木』粗捕集相 → O1×2『木』精炼粉"),
                ("生/凋相", "#A8B4FF", ["birtho_crude_concentrate", "liquid_aether_bucket", "birtho_refined_dust"], "F灌【液态以太】(200mB/次) + I1『生/凋』粗捕集相 → O1×2 对应精炼粉"),
            ],
            "⚠ 唯一安全提炼热敏相（木/生/凋）的机器！丢进高温电炉会烧成废灰",
        ),
        # --- Row 4: E4 EC烧结 & 以太塔 & 反物质 ---
        (
            "10. EC 热等静压烧结机", "E4 · -6,000 E/t", "#B366FF", "hip_element_compressor",
            [
                ("三槽+冷", "#4AE3FF", ["pyro_refined_dust", "aluminium_plate", "pyro_mastery_chip"], "F灌冷却液 + I1×4精炼粉 + I2包壳板(E3铝/E4钨/E5以太板) + CAT统御芯片"),
                ("输出", "#4DF07A", ["pyro_compact"], "产出 1× 对应【本征元素稳态块】（CAT 槽的统御芯片作为模具不消耗！）"),
            ],
            "硬门禁：必须先探索圣所拿对应元素《统御芯片》放入 CAT 槽才能启动压块！",
        ),
        (
            "11. 以太相位虹吸与潘宁阱", "E4 · -12,000 E/t", "#A8B4FF", "aether_phase_reactor",
            [
                ("虹吸液", "#A8B4FF", ["phase_engine_scrap", "aether_dust", "liquid_aether_bucket"], "I1相位残骸(或以太粉+I2萤石) + F冷却液 → OUT出1000mB液态以太 + O1×2以太粉"),
                ("捕空/氚", "#FFD84D", ["voido_crude_concentrate", "lithium_dust", "tritium_cell"], "2空粗相+超导线圈+以太→2空精炼粉；★ 2锂粉+空瓶→聚变【氚气瓶】！"),
                ("双合晶", "#4DF0C8", ["cryo_compact", "electro_compact", "superconducting_coil"], "I1+I2 放 2 种本征稳态块 → 合成超导线圈/王水/星壁/重子衬套/棱镜/生灭催化剂"),
            ],
            "⚠ 高危：虹吸液态以太时如果 F 罐没冷却液，会触发失超并刷出【噬元生物】！",
        ),
        (
            "12. 高空反物质捕集器", "E4 · -4,000 E/t", "#B366FF", "antimatter_collector",
            [
                ("摆放", "#FF6E7A", ["antimatter_collector"], "★ 硬条件：必须摆放在海拔 Y ≥ 128 且头顶直通天空无方块遮挡！"),
                ("放料", "#4DF07A", ["pressurized_h2_cell", "baryon_confinement_lining", "antimatter_clump"], "I1放【氢气瓶】+ I2放【重子衬套/星心线圈(不消耗)】→ O1反物质团 + O2空瓶"),
            ],
            "在云端建塔供电即可全自动量产反物质团；I2 衬套为永久捕集阱芯不消耗",
        ),
        # --- Row 5: E5 对撞 & 奇点 & 湮灭发电核 ---
        (
            "13. 正反物质湮灭反应腔", "E5 · -8,000 E/t", "#FF2E43", "annihilation_chamber",
            [
                ("放料", "#FF9E38", ["mass_clump", "antimatter_clump", "annihilation_nugget"], "F灌冷却液(250mB)或水 + I1【质量团】+ I2【反物质团】→ O1出 4~12× 湮灭粒"),
                ("安全/增产", "#4AE3FF", ["magnetic_confinement_ring", "singularity_stabilizer"], "5×4×5 周围放满 4 座【磁约束环】= 0% 爆炸率；每座【奇点稳定器】+2 粒！"),
            ],
            "⚠ 千万别裸奔开机！没放磁约束环每次对撞都有高额爆炸风险（满 4 座绝对安全）",
        ),
        (
            "14. 视界奇点压制机", "E5 · -20,000 E/t", "#FF2E43", "singularity_press",
            [
                ("放料", "#FF9E38", ["annihilation_ingot", "duality_catalyst", "annihilation_singularity"], "I1放 8×【湮灭锭】 + I2放【生灭催化剂】(或末影水晶) → O1出 1×【湮灭奇点】"),
                ("加速", "#4AE3FF", ["singularity_stabilizer"], "周围 5×4×5 放置【奇点稳定器】，每座可加速 25t（最快 40t/颗！）"),
            ],
            "无需流体！产出的湮灭奇点用于做湮灭之剑/四件套、召唤 Boss 或 250M E/t 发电",
        ),
        (
            "15. ★ 正反物质湮灭发电核", "E5/E6 发电 · 最高+250M E/t", "#FFD84D", "annihilation_power_core",
            [
                ("档1 10M", "#FF9E38", ["mass_clump", "antimatter_clump"], "I1质量团 + I2反物质团 → 400t 持续输出 +10,000,000 E/t (总 4G E)"),
                ("档2 50M", "#A8B4FF", ["annihilation_ingot", "aether_ingot"], "I1湮灭锭 + I2以太锭 → 400t 持续输出 +50,000,000 E/t (总 20G E)"),
                ("档3 250M", "#FFD84D", ["annihilation_singularity"], "★ I1单放【湮灭奇点】→ 400t 输出 +250,000,000 E/t (总 100G E)！"),
            ],
            "终局亿瓦级电源！无需流体、六面自动推电，满载养活 100M E/t 空元造物炉",
        ),
        # --- Row 6: E6 双毕业巨构 + 辅助方块总表 ---
        (
            "16. ★ 空元造物炉（E6 毕业）", "E6 · -100,000,000 E/t", "#F5D77F", "void_creation_furnace",
            [
                ("放料", "#F5D77F", ["annihilation_singularity", "annihilation_sword"], "I1放入 任意非容器物品（禁止放潜影盒 / 收纳袋等带内部物品栏的容器）"),
                ("复制结果", "#4DF07A", ["annihilation_alloy_casing"], "40t(共耗 4G E)：可堆叠物 1→64 满组；单件神兵/附魔甲保留原件并在 O1 克隆新件！"),
            ],
            "请直接贴着【正反物质湮灭发电核】摆放供电，真正实现全模组物质自由！",
        ),
        (
            "17. ★ 世界基因库复苏终端（E6 毕业）", "E6 · -50,000 E/t", "#5CF2D6", "world_gene_bank",
            [
                ("无需放料", "#5CF2D6", ["world_gene_seed"], "无需放入任何物品或流体！只要持续通入 50,000 E/t 电力即可常驻运行"),
                ("生态效果", "#4DF07A", ["birtho_compact"], "每 5 秒为 96m 穹顶内玩家清除中毒/凋零 + 生命再生，并把周围泥土复苏成草方块！"),
            ],
            "火种协议终章：既是最强基地光环奶站，也是重启星球的象征巨构",
        ),
        (
            "18. 辅助方块怎么用：4 无限源 · 祭坛 · 圣所", "零操作自动辅助", "#EAF2FF", "infinite_aether",
            [
                ("4无限源", "#4AE3FF", ["infinite_water", "infinite_coolant", "infinite_aether", "infinite_energy"], "直接贴在机器/裂变口旁自动供水/冷/以太/电（无限以太还可右键空桶直接打液）"),
                ("Boss祭坛", "#F5D77F", ["aether_altar_core", "magnetic_confinement_ring"], "祭坛周围放 4 座磁约束环，手持【湮灭奇点】右键召唤《以太吞噬者》！"),
                ("圣所锚点", "#B366FF", ["sanctum_core_pyro", "pyro_mastery_chip"], "12m 内使 EP 塔该元素丰度提至 85%；右键或打守卫拿统御芯片！"),
            ],
            "全模组 377 项物品/方块鼠标悬停均自带蓝字用法说明，忘记配方随时悬停看！",
        ),
    ]

    cols = 3
    gap_x, gap_y = 18, 16
    cw = (W - 72 - gap_x * (cols - 1)) // cols
    ch = 294
    start_y = top + 56
    for idx, (title, badge, chex, m_icon, rows, tip) in enumerate(cards_b):
        r, c = divmod(idx, cols)
        x = 36 + c * (cw + gap_x)
        y = start_y + r * (ch + gap_y)
        acc = hex_rgba(chex)
        is_gen = "发电" in badge
        bg = (19, 22, 16, 255) if is_gen else (12, 17, 26, 255)
        chamfer(draw, x, y, x + cw, y + ch, bg, acc if is_gen else (acc[0] // 2 + 28, acc[1] // 2 + 28, acc[2] // 2 + 28, 255), ch=8, width=2)
        draw.rectangle([x + 6, y, x + cw - 6, y + 4], fill=acc)

        # 左上角实机大图标 + 标题 + 功率徽章
        icon_box(canvas, draw, m_icon, x + 12, y + 12, 48, acc)
        draw.text((x + 76, y + 14), title, font=F_CARD_TITLE, fill=(246, 250, 255, 255))
        bw = int(draw.textlength(badge, font=F_BADGE)) + 16
        draw.rectangle([x + cw - bw - 12, y + 16, x + cw - 12, y + 40], fill=acc)
        draw.text((x + cw - bw - 4, y + 18), badge, font=F_BADGE, fill=(10, 14, 20, 255))
        draw.line([(x + 76, y + 48), (x + cw - 14, y + 48)], fill=(36, 50, 70, 255), width=1)

        # 逐条放料行
        ry = y + 76
        step_y = 56 if len(rows) == 3 else 76
        for tag, tcol, r_icons, r_desc in rows:
            draw_recipe_row(canvas, draw, x + 14, ry, tag, hex_rgba(tcol), r_icons, r_desc)
            ry += step_y

        # 底部操作要点/避坑提示条
        tip_is_warn = tip.startswith("⚠")
        draw.rectangle([x + 12, y + ch - 38, x + cw - 12, y + ch - 10],
                       fill=(48, 18, 22, 255) if tip_is_warn else (18, 26, 38, 255))
        draw.text((x + 20, y + ch - 34), tip, font=F_WARN if tip_is_warn else F_TINY,
                  fill=hex_rgba("#FF6E7A") if tip_is_warn else (172, 206, 232, 255))


def main():
    canvas = Image.new("RGBA", (W, H), (7, 10, 16, 255))
    draw = ImageDraw.Draw(canvas)

    # 工程网格背景
    for gx in range(0, W, 40):
        draw.line([(gx, 0), (gx, H)], fill=(12, 18, 28, 255), width=1)
    for gy in range(0, H, 40):
        draw.line([(0, gy), (W, gy)], fill=(12, 18, 28, 255), width=1)

    draw_header(canvas, draw)
    draw_section_a_original(canvas, draw)
    draw_section_b_aether_machines(canvas, draw)

    OUT_REPO.parent.mkdir(parents=True, exist_ok=True)
    OUT_ARTIFACT.parent.mkdir(parents=True, exist_ok=True)
    canvas.save(OUT_REPO, "PNG", optimize=True)
    shutil.copy2(OUT_REPO, OUT_ARTIFACT)
    print(f"[OK] Saved 4K Machine Usage Guide ({W}x{H}):")
    print(f"     Repo:     {OUT_REPO}")
    print(f"     Artifact: {OUT_ARTIFACT}")


if __name__ == "__main__":
    main()
