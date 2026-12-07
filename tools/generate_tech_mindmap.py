#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
《湮灭物质 × 以太纪元》真正意义上的 XMind 风格科技树思维导图生成器（高清抗锯齿贝塞尔曲线）：
- 彻底告别表格/网格感：采用经典「中心根节点 → 7 大时代与生态主干 → 多级胶囊节点 + 丝滑三次贝塞尔树枝连线」布局；
- 递归自动计算每个子树高度与节点宽度，保证 100% 零重叠、零穿线、呼吸感充足；
- 完整囊括 E0~E6 阶梯外壳钥匙链、全部 56 台机器/发电/无限源、PUREX、聚变、正反物质、36 神兵与 6 大独立生物；
- 严格使用开源免费字体（得意黑 Smiley Sans + 思源黑体 / Noto Sans SC）与模组实机像素图标。
"""

from __future__ import annotations
import shutil
from dataclasses import dataclass, field
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
RES_TEX = ROOT / "src" / "main" / "resources" / "assets" / "annihilation" / "textures"
GEN_TEX = ROOT / "src" / "main" / "generated" / "assets" / "annihilation" / "textures"

OUT_REPO = ROOT / "docs" / "TECH_MINDMAP.png"
OUT_ARTIFACT = Path(
    r"C:\Users\29563\.gemini\antigravity-cli\brain\461b8c0c-0aab-4bb1-8aea-c3b36b831f2d\tech_mindmap.png"
)

FONT_DISPLAY = r"C:\Users\29563\AppData\Local\Microsoft\Windows\Fonts\SmileySans-Oblique.ttf"
FONT_SANS = r"C:\Users\29563\AppData\Local\Microsoft\Windows\Fonts\SourceHanSansSC-Regular-2.otf"
FONT_BOLD = r"C:\Windows\Fonts\NotoSansSC-VF.ttf"


def load_font(path: str, size: int, bold: bool = False) -> ImageFont.FreeTypeFont:
    f = ImageFont.truetype(path, size)
    if bold and hasattr(f, "set_variation_by_axes"):
        try:
            f.set_variation_by_axes([700])
        except Exception:
            pass
    return f


F_BANNER = load_font(FONT_DISPLAY, 52)
F_BANNER_SUB = load_font(FONT_SANS, 20)
F_ROOT = load_font(FONT_DISPLAY, 36)
F_L1 = load_font(FONT_DISPLAY, 28)
F_L2 = load_font(FONT_BOLD, 18, bold=True)
F_L3 = load_font(FONT_BOLD, 16, bold=True)
F_NOTE = load_font(FONT_SANS, 14)

ICON_CACHE: dict[tuple[str, int], Image.Image] = {}


def load_icon(tex_rel: str, size: int = 32) -> Image.Image:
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


@dataclass
class Node:
    title: str
    note: str = ""
    icon: str | None = None
    color: str = "#29D3FF"
    highlight: bool = False
    children: list["Node"] = field(default_factory=list)
    # 布局计算属性
    depth: int = 0
    w: int = 0
    h: int = 0
    sub_h: int = 0
    x: int = 0
    y: int = 0


def build_mindmap_tree() -> Node:
    return Node(
        title="《湮灭物质 × 以太纪元》",
        note="全分支科技树思维导图 · E0→E6 外壳钥匙链 · 全 56 台机器",
        icon="annihilation_singularity",
        color="#29D3FF",
        highlight=True,
        children=[
            # ==================== 分支 1: E0 ~ E1 ====================
            Node(
                title="E0–E1 · 工业启蒙",
                note="手工打件 → 钢外壳钥匙 → Mk.1 产线与火力发电",
                icon="steel_casing",
                color="#FF7A1A",
                highlight=True,
                children=[
                    Node("E0 手工工具三件套", "锻造锤(板) / 锉刀(齿) / 钳子(圈) · 1000 耐久", "forging_hammer", "#FF7A1A"),
                    Node("10 大工业矿脉 & 高碳冶钢", "锡/银/铝/铅/镍/钴/铬/钨/铀/萤石 → 钢锭", "steel_ingot", "#FF7A1A"),
                    Node(
                        "★ E1 钥匙：钢制机器外壳",
                        "4钢板 + 2铁线圈 + 2铁齿轮 + 钢块 → 解锁 E1 全部机器",
                        "steel_casing",
                        "#FF7A1A",
                        highlight=True,
                        children=[
                            Node("Mk.1 基础重工六机", "粉碎 / 合金 / 压板 / 切齿 / 绕线 / 电炉 (1路)", "crusher_mk1", "#FF7A1A"),
                            Node("★ 火力发电机 (+1.2k E/t)", "烧煤/木炭自动六面推电 · 开荒初代电源", "furnace_generator", "#FFD84D", highlight=True),
                            Node("雷纹合金锭 (合金炉 Mk.1)", "铜+锡+电导辅料 → 轧雷纹板升级 E2 钥匙", "thundervein_alloy_ingot", "#29D3FF"),
                        ],
                    ),
                ],
            ),
            # ==================== 分支 2: E2 电化学 ====================
            Node(
                title="E2 · 电化学与制冷",
                note="雷纹外壳钥匙 → 现代无机酸碱化工与氟化冷却循环",
                icon="thundervein_alloy_casing",
                color="#29D3FF",
                highlight=True,
                children=[
                    Node(
                        "★ E2 钥匙：雷纹合金外壳",
                        "由【钢外壳】+ 雷纹板 + 铜线圈 + 锡齿轮升级",
                        "thundervein_alloy_casing",
                        "#29D3FF",
                        highlight=True,
                        children=[
                            Node("Mk.2 重工六机 (2路并行)", "粉碎/合金/压板/切齿/绕线/电炉 全面提速", "alloy_smelter_mk2", "#29D3FF"),
                            Node("冷却液加工器 + 无限水源", "萤石粉 + 纯水 → 氟化冷却液 (核电/深冷/EC 必备)", "coolant_processor", "#29D3FF"),
                            Node(
                                "工业氯碱与炼铝电解槽 (400 E/t)",
                                "水电解制氢/氧 · 盐水制盐酸/烧碱 · 霍尔法熔盐炼铝",
                                "industrial_electrolyzer",
                                "#29D3FF",
                            ),
                            Node(
                                "衬铅湿法酸浸与氟化釜 (800 E/t)",
                                "现代化工全能核心反应釜",
                                "chemical_leaching_reactor",
                                "#29D3FF",
                                children=[
                                    Node("无机酸与化工耗材", "浓硫酸 / 无水氢氟酸(AHF) / 4A沸石筛 / P507萃取剂", "sulfuric_acid_bucket", "#29D3FF"),
                                    Node("气化 & 固相酸浸", "UF₆(制浓缩铀) / 三氯氢硅(拉硅) / 火·雷·地 3N 母液", "uf6_gas_cell", "#29D3FF"),
                                    Node("★ PUREX 乏燃料酸解", "乏燃料棒 + 酸 → 2贫铀 + 回收空燃料棒 (核电闭环!)", "spent_fuel_rod", "#4DF07A", highlight=True),
                                ],
                            ),
                            Node("暮影合金锭 (合金炉 Mk.2)", "掺铅防辐射合金 → 升级 E3 暮影外壳钥匙", "duskshade_alloy_ingot", "#E5D429"),
                        ],
                    ),
                ],
            ),
            # ==================== 分支 3: E3 裂变与聚变 ====================
            Node(
                title="E3 · 核裂变、光谱与聚变",
                note="暮影外壳钥匙 → 裂变核电 PUREX · 11 元素起步 · 托卡马克人工太阳",
                icon="duskshade_alloy_casing",
                color="#E5D429",
                highlight=True,
                children=[
                    Node(
                        "★ E3 钥匙：暮影合金外壳",
                        "由【雷纹外壳】+ 暮影板 + 镍线圈 + 铅齿轮升级",
                        "duskshade_alloy_casing",
                        "#E5D429",
                        highlight=True,
                        children=[
                            Node("Mk.3 重工六机 (3路并行)", "中阶工业全面量产主力", "plate_press_mk3", "#E5D429"),
                            Node(
                                "核裂变发电 & PUREX 核循环",
                                "高功率主力核电 + 液态以太 2× 超频",
                                "fission_reactor_controller",
                                "#4DF07A",
                                children=[
                                    Node("离心机 + 燃料棒组装机", "UF₆/铀粉→浓缩铀(5%贫铀) → 单芯/六联燃料棒", "centrifuge", "#4DF07A"),
                                    Node("★ 核裂变反应堆多方块", "配外壳+4端口+无限冷却液；通液态以太 2×超冷 & 2×发电!", "fission_reactor_controller", "#4DF07A", highlight=True),
                                ],
                            ),
                            Node(
                                "11 本征元素捕集 & 初段精炼",
                                "按群系连续丰度谱工业开采元素",
                                "element_purifier",
                                "#E5D429",
                                children=[
                                    Node("EP 环境多相捕集塔", "沸石筛+水(E3)/冷(E4)/以太(全11)；插统御芯片≥1.5%锁相", "element_purifier", "#E5D429"),
                                    Node("P507 逆流串级萃取箱", "精炼火/雷/地(95%闭路)；★ 2贫铀→再生浓缩铀 + 凋相粉!", "mixer_settler_bank", "#E5D429"),
                                    Node("林德双塔深冷精馏塔", "精炼冰/水/风(-180°C)；★ 水相+空瓶副产聚变【氘气瓶】!", "cryogenic_distillation_column", "#4AE3FF", highlight=True),
                                ],
                            ),
                            Node("★ 托卡马克氘氚聚变发电堆", "氘气瓶 + 氚气瓶 → +500k E/t；注液态以太超频 +1M E/t!", "tokamak_fusion_reactor", "#FFD84D", highlight=True),
                            Node("重子物质压缩机 (2k E/t)", "任意 64 物品/尾渣 → 1 重子【质量团】(供 E5 对撞)", "matter_compressor", "#E5D429"),
                            Node("星心合金锭 (合金炉 Mk.3)", "恒星级耐热合金 → 升级 E4 星心外壳钥匙", "starheart_alloy_ingot", "#B366FF"),
                        ],
                    ),
                ],
            ),
            # ==================== 分支 4: E4 以太与芯片 ====================
            Node(
                title="E4 · 单晶、以太与反物质",
                note="星心外壳钥匙 → 高阶元素烧结 · 液态以太虹吸 · 平流层反物质",
                icon="starheart_alloy_casing",
                color="#B366FF",
                highlight=True,
                children=[
                    Node(
                        "★ E4 钥匙：星心合金外壳",
                        "由【暮影外壳】+ 星心板 + 星心线圈 + 铬齿轮升级 (16帧NMM)",
                        "starheart_alloy_casing",
                        "#B366FF",
                        highlight=True,
                        children=[
                            Node("Mk.4 重工六机 (5路高速)", "高通量自动化产线", "gear_cutter_mk4", "#B366FF"),
                            Node("柴氏悬浮区熔单晶炉", "拉多晶硅→晶圆→9N『光』相→光刻相位晶圆→相位电路", "czochralski_puller", "#B366FF"),
                            Node("超临界萃取真空冻干机", "-80°C 安全提纯『木/生/凋』；⚠ 进电炉会 100% 碳化废灰!", "supercritical_lyophilizer", "#B366FF"),
                            Node("EC 热等静压烧结机", "4精炼粉+包壳板+冷却液+统御芯片(不耗) → 11本征稳态块", "hip_element_compressor", "#B366FF", highlight=True),
                            Node(
                                "以太相位虹吸与潘宁阱 (12k/t)",
                                "高维以太、空相、聚变氚与双元素合晶中枢",
                                "aether_phase_reactor",
                                "#8891AF",
                                children=[
                                    Node("液态以太 + 无限以太源", "自动泵送裂变堆 2× 超频；⚠ 断冷却液虹吸将刷【噬元生物】!", "infinite_aether", "#8891AF"),
                                    Node("潘宁捕『空』& 锂增殖『氚』", "空粗+超导→空粉；2锂粉+空瓶→【氚气瓶】供托卡马克!", "tritium_cell", "#FFD84D"),
                                    Node("六大双元素工业合晶", "超导线圈 / 王水 / 恒星第一壁 / 重子衬套 / 折跃棱镜 / 生灭媒质", "duality_catalyst", "#4DF0C8"),
                                ],
                            ),
                            Node("高空反物质捕集器 (4k E/t)", "须摆放在 Y≥128 且露天！氢气+重子衬套(不耗)→反物质团", "antimatter_collector", "#B366FF", highlight=True),
                            Node("虚界合金锭 (合金炉 Mk.4)", "空间折叠合金 → 升级 E5 虚界外壳钥匙", "voidreach_alloy_ingot", "#FF2E43"),
                        ],
                    ),
                ],
            ),
            # ==================== 分支 5: E5 奇点与湮灭 ====================
            Node(
                title="E5 · 对撞、奇点与亿瓦核",
                note="虚界外壳钥匙 → 正反物质对撞 · 250M E/t 发电核 · 冠名超模神装",
                icon="voidreach_alloy_casing",
                color="#FF2E43",
                highlight=True,
                children=[
                    Node(
                        "★ E5 钥匙：虚界合金外壳",
                        "由【星心外壳】+ 虚界板 + 超导线圈 + 钨齿轮升级 (16帧NMM)",
                        "voidreach_alloy_casing",
                        "#FF2E43",
                        highlight=True,
                        children=[
                            Node("Mk.5 重工六机 (7路超高速)", "电炉 Mk.5 达 1 tick 瞬烧！", "electric_furnace_mk5", "#FF2E43"),
                            Node("正反物质湮灭反应腔", "质量+反物质+冷却液→4~12湮灭粒；4磁环=0%爆炸 / 稳定器+2产", "annihilation_chamber", "#FF2E43", highlight=True),
                            Node("视界奇点压制机", "8湮灭锭 + 生灭媒质 →【湮灭奇点】；奇点稳定器大幅加速", "singularity_press", "#FF2E43", highlight=True),
                            Node("★ 正反物质湮灭发电核", "质量+反物质 10M / 湮灭+以太锭 50M / 湮灭奇点 +250M E/t!", "annihilation_power_core", "#FFD84D", highlight=True),
                            Node(
                                "模组冠名超模神兵 & 神甲",
                                "由湮灭奇点与湮灭合金铸就的终极个人战力",
                                "annihilation_sword",
                                "#FF2E43",
                                children=[
                                    Node("★ 《湮灭之剑》", "88攻 + 每刀25%最大生命无敌帧真伤碎盾 + 12m视界坍缩", "annihilation_sword", "#FF2E43", highlight=True),
                                    Node("★ 湮灭合金四件套", "全天候创造飞行 + 濒死自动触发绝境相位回溯护盾", "annihilation_chestplate", "#FF2E43", highlight=True),
                                ],
                            ),
                            Node("湮灭合金锭 (合金炉 Mk.5)", "终焉合金 → 升级 E6 白金星耀外壳钥匙", "annihilation_alloy_ingot", "#F5D77F"),
                        ],
                    ),
                ],
            ),
            # ==================== 分支 6: E6 终局毕业 ====================
            Node(
                title="E6 · 终局 Boss 与星耀毕业",
                note="讨伐原版《以太吞噬者》→ 湮灭外壳钥匙 → 物质自由 & 星球复苏",
                icon="annihilation_alloy_casing",
                color="#F5D77F",
                highlight=True,
                children=[
                    Node(
                        "以太相位祭坛 → Boss《以太吞噬者》",
                        "4磁环+湮灭奇点召唤；1:1 原版 373 方块四环Geo · 11相护盾",
                        "aether_altar_core",
                        "#F5D77F",
                        highlight=True,
                        children=[
                            Node("失控相位引擎核心 + 世界基因火种", "击破四环相位护盾 100% 双双掉落", "rogue_phase_core", "#F5D77F"),
                        ],
                    ),
                    Node(
                        "★ E6 终极钥匙：湮灭合金外壳",
                        "由【虚界外壳】+ 湮灭板 + 以太板 + 折跃棱镜 + 生灭媒质升级",
                        "annihilation_alloy_casing",
                        "#EAF2FF",
                        highlight=True,
                        children=[
                            Node("★ 空元造物炉 (100M E/t)", "湮灭发电核满载供能；堆叠1→64，单件神装原件保留并零损克隆!", "void_creation_furnace", "#F5D77F", highlight=True),
                            Node("★ 世界基因库复苏终端 (50k/t)", "无需放料！96m 生态穹顶清中毒/凋零 + 再生 + 复苏荒芜草地", "world_gene_bank", "#5CF2D6", highlight=True),
                            Node("无尽能源块 (创造/测试)", "六面无限供电辅助方块", "infinite_energy", "#EAF2FF"),
                        ],
                    ),
                ],
            ),
            # ==================== 分支 7: 神兵、圣所与 6 大生物生态 ====================
            Node(
                title="神兵 · 55 反应 · 6 大生物生态",
                note="36 充能神兵 · 11 座圣所 · 8 枚黑匣子 · 6 种独立建模生物",
                icon="pyro_blade",
                color="#4DF0C8",
                highlight=True,
                children=[
                    Node(
                        "36 充能武装 & 55 种二字中文反应",
                        "11 本征稳态块铸造 · 永不磨损 · 切换元素破 Boss 盾",
                        "optico_railbow",
                        "#4DF0C8",
                        children=[
                            Node("11 魔导战刃 + 11 电磁弓弩", "战刃 6.5m 弧光斩 / 弓弩无箭 44m 对空瞬发狙击", "pyro_blade", "#4DF0C8"),
                            Node("11 元素法器 + 3 能量恢复核", "群体领域 + 随身无线续航；★ 水/生法器净化核辐射中毒!", "hydro_artifact", "#4DF0C8", highlight=True),
                        ],
                    ),
                    Node("11 座上古圣所 & 8 枚 UEG 黑匣子", "圣所核心 12m 内 85% 丰度 + 统御芯片；黑匣子 #01~#08 解码剧情", "ueg_lore_chip_8", "#4DF0C8"),
                    Node(
                        "6 大独立建模生物生态 (绝不复用)",
                        "全部专属 3D 模型 + 双层自发光纹理 + 自然群系刷怪",
                        "phase_jelly_spawn_egg",
                        "#4DF0C8",
                        children=[
                            Node("噬元生物 & 上古圣所守卫者", "六足窃电蛭(以太断冷刷出) / 重装涡轮机甲(守圣所掉残片)", "aether_dust", "#B366FF"),
                            Node("相位织网水母 (高山) & 熔核傀儡 (恶地)", "8 触须水母掉风·光粗相 / 双烟囱锻锤傀儡掉硫磺·钨粉", "pyroclast_automaton_spawn_egg", "#FF7A1A"),
                            Node("衰变辐射畸变体 (沼泽/荒原)", "切伦科夫光环骸骨，散发辐射脉冲，掉铀粉与『凋』相精粹", "isotope_wraith_spawn_egg", "#65FF70"),
                        ],
                    ),
                ],
            ),
        ],
    )


def measure_tree(node: Node, draw: ImageDraw.ImageDraw, depth: int = 0):
    node.depth = depth
    if depth == 0:
        f_t = F_ROOT
        ic_sz = 52
        pad_x, pad_y = 22, 16
    elif depth == 1:
        f_t = F_L1
        ic_sz = 38
        pad_x, pad_y = 16, 12
    elif depth == 2:
        f_t = F_L2
        ic_sz = 30
        pad_x, pad_y = 14, 9
    else:
        f_t = F_L3
        ic_sz = 26
        pad_x, pad_y = 12, 8

    tw = int(draw.textlength(node.title, font=f_t))
    nw = int(draw.textlength(node.note, font=F_NOTE)) if node.note else 0
    text_w = max(tw, nw)
    icon_area = (ic_sz + 14) if node.icon else 0
    node.w = pad_x * 2 + icon_area + text_w + 8

    title_h = 40 if depth == 0 else (32 if depth == 1 else 23)
    note_h = 20 if node.note else 0
    content_h = max(ic_sz, title_h + (4 + note_h if node.note else 0))
    node.h = content_h + pad_y * 2

    if not node.children:
        node.sub_h = node.h
    else:
        gap_y = 32 if depth == 0 else (16 if depth == 1 else 10)
        total = 0
        for ch in node.children:
            measure_tree(ch, draw, depth + 1)
            total += ch.sub_h
        total += gap_y * (len(node.children) - 1)
        node.sub_h = max(node.h, total)


def assign_positions(node: Node, x: int, top_y: int):
    node.x = x
    if not node.children:
        node.y = top_y + (node.sub_h - node.h) // 2
        return

    gap_x = 92 if node.depth == 0 else (76 if node.depth == 1 else 62)
    gap_y = 32 if node.depth == 0 else (16 if node.depth == 1 else 10)
    child_x = x + node.w + gap_x

    total_children_h = sum(c.sub_h for c in node.children) + gap_y * (len(node.children) - 1)
    cur_y = top_y + max(0, (node.sub_h - total_children_h) // 2)
    for ch in node.children:
        assign_positions(ch, child_x, cur_y)
        cur_y += ch.sub_h + gap_y

    # 父节点垂直居中于第一个与最后一个子节点中心之间（经典 XMind 视觉重心）
    first_cy = node.children[0].y + node.children[0].h // 2
    last_cy = node.children[-1].y + node.children[-1].h // 2
    node.y = (first_cy + last_cy) // 2 - node.h // 2


def max_x_of(node: Node) -> int:
    m = node.x + node.w
    for ch in node.children:
        m = max(m, max_x_of(ch))
    return m


def cubic_bezier_pts(p0, p1, p2, p3, steps: int = 36):
    pts = []
    for i in range(steps + 1):
        t = i / steps
        mt = 1.0 - t
        x = (mt ** 3) * p0[0] + 3 * (mt ** 2) * t * p1[0] + 3 * mt * (t ** 2) * p2[0] + (t ** 3) * p3[0]
        y = (mt ** 3) * p0[1] + 3 * (mt ** 2) * t * p1[1] + 3 * mt * (t ** 2) * p2[1] + (t ** 3) * p3[1]
        pts.append((x, y))
    return pts


def draw_edges_supersampled(node: Node, edge_draw: ImageDraw.ImageDraw, scale: int = 2):
    if not node.children:
        return
    sx = (node.x + node.w) * scale
    sy = (node.y + node.h / 2.0) * scale

    for ch in node.children:
        ex = ch.x * scale
        ey = (ch.y + ch.h / 2.0) * scale
        col = hex_rgba(ch.color)
        glow_col = (col[0], col[1], col[2], 70)

        dx = (ex - sx) * 0.52
        pts = cubic_bezier_pts((sx, sy), (sx + dx, sy), (ex - dx, ey), (ex, ey), steps=44)
        w_line = (6 if node.depth == 0 else (4 if node.depth == 1 else 3)) * scale

        # 柔和光晕底线 + 锐利主曲线
        edge_draw.line(pts, fill=glow_col, width=w_line + 6 * scale, joint="curve")
        edge_draw.line(pts, fill=col, width=w_line, joint="curve")

        # 节点末端圆点锚标
        r = (5 if node.depth <= 1 else 4) * scale
        edge_draw.ellipse([ex - r, ey - r, ex + r, ey + r], fill=col)

        draw_edges_supersampled(ch, edge_draw, scale)


def draw_nodes(canvas: Image.Image, draw: ImageDraw.ImageDraw, node: Node):
    acc = hex_rgba(node.color)
    x0, y0, x1, y1 = node.x, node.y, node.x + node.w, node.y + node.h

    if node.depth == 0:
        f_t, ic_sz, pad_x, rad = F_ROOT, 52, 22, 18
        fill = (16, 26, 40, 255)
        bw = 4
    elif node.depth == 1:
        f_t, ic_sz, pad_x, rad = F_L1, 38, 16, 14
        fill = (acc[0] // 7 + 12, acc[1] // 7 + 14, acc[2] // 7 + 20, 255)
        bw = 3
    elif node.depth == 2:
        f_t, ic_sz, pad_x, rad = F_L2, 30, 14, 12
        fill = (20, 26, 38, 255) if node.highlight else (13, 19, 29, 255)
        bw = 2 if node.highlight else 2
    else:
        f_t, ic_sz, pad_x, rad = F_L3, 26, 12, 10
        fill = (20, 25, 36, 255) if node.highlight else (12, 17, 26, 255)
        bw = 2 if node.highlight else 1

    # 柔和卡片外投影
    draw.rounded_rectangle([x0 + 3, y0 + 4, x1 + 3, y1 + 4], radius=rad, fill=(3, 5, 10, 160))
    # 胶囊主体
    outline = acc if (node.depth <= 1 or node.highlight) else (acc[0] // 2 + 34, acc[1] // 2 + 34, acc[2] // 2 + 34, 255)
    draw.rounded_rectangle([x0, y0, x1, y1], radius=rad, fill=fill, outline=outline, width=bw)

    # 左侧强调色竖条（高光/主分支）
    if node.depth <= 1 or node.highlight:
        draw.rounded_rectangle([x0 + 3, y0 + 6, x0 + 8, y1 - 6], radius=3, fill=acc)

    tx = x0 + pad_x
    if node.icon:
        iy = y0 + (node.h - ic_sz) // 2
        draw.rounded_rectangle([tx - 3, iy - 3, tx + ic_sz + 3, iy + ic_sz + 3],
                               radius=6, fill=(9, 13, 20, 255), outline=acc, width=1)
        ic = load_icon(node.icon, ic_sz)
        canvas.paste(ic, (tx, iy), ic)
        tx += ic_sz + 14

    if node.note:
        title_y = y0 + (node.h - (38 + 22 if node.depth == 0 else (30 + 20 if node.depth == 1 else 21 + 19))) // 2
        draw.text((tx, title_y), node.title, font=f_t, fill=(246, 250, 255, 255) if not node.title.startswith("★") else hex_rgba("#FFE278"))
        note_y = title_y + (42 if node.depth == 0 else (34 if node.depth == 1 else 24))
        note_col = hex_rgba("#FF8290") if "⚠" in node.note else (acc if node.depth <= 1 else (168, 198, 222, 255))
        draw.text((tx, note_y), node.note, font=F_NOTE, fill=note_col)
    else:
        ty = y0 + (node.h - 24) // 2
        draw.text((tx, ty), node.title, font=f_t, fill=(244, 249, 255, 255))

    for ch in node.children:
        draw_nodes(canvas, draw, ch)


def main():
    root = build_mindmap_tree()

    # 测量整棵思维导图尺寸
    dummy = ImageDraw.Draw(Image.new("RGBA", (10, 10)))
    measure_tree(root, dummy, 0)

    header_h = 116
    margin_x = 56
    margin_y = 48
    assign_positions(root, margin_x, header_h + margin_y)

    canvas_w = max_x_of(root) + margin_x + 24
    canvas_h = header_h + root.sub_h + margin_y * 2 + 44

    canvas = Image.new("RGBA", (canvas_w, canvas_h), (8, 11, 18, 255))
    draw = ImageDraw.Draw(canvas)

    # 极淡点阵背景（干净清爽的思维导图画布感，无沉重表格线）
    for gx in range(24, canvas_w, 48):
        for gy in range(header_h + 24, canvas_h, 48):
            draw.rectangle([gx, gy, gx + 1, gy + 1], fill=(28, 38, 56, 255))

    # 顶部简洁思维导图标题栏
    draw.rectangle([0, 0, canvas_w, header_h], fill=(12, 17, 27, 255))
    draw.rectangle([0, header_h - 3, canvas_w, header_h], fill=hex_rgba("#29D3FF"))
    draw.rectangle([0, 0, 12, header_h - 3], fill=hex_rgba("#FF7A1A"))
    draw.text((36, 16), "《湮灭物质 × 以太纪元》全分支科技树思维导图  //  MIND MAP", font=F_BANNER, fill=(244, 250, 255, 255))
    draw.text((38, 78), "从左至右顺着树枝一路展开：E0–E6 阶梯外壳钥匙链 · 全 56 台机器与产能线 · 11 元素精炼 · 36 充能神兵 · 6 大独立建模生物", font=F_BANNER_SUB, fill=(148, 206, 234, 255))

    # 2× 超采样抗锯齿贝塞尔曲线图层（丝滑如矢量 XMind！）
    scale = 2
    edge_layer = Image.new("RGBA", (canvas_w * scale, canvas_h * scale), (0, 0, 0, 0))
    edge_draw = ImageDraw.Draw(edge_layer)
    draw_edges_supersampled(root, edge_draw, scale=scale)
    edge_layer_aa = edge_layer.resize((canvas_w, canvas_h), Image.Resampling.LANCZOS)
    canvas.alpha_composite(edge_layer_aa)

    # 绘制全部胶囊节点与实机图标
    draw_nodes(canvas, draw, root)

    # 底部极简提示条
    draw.text((38, canvas_h - 34),
              "提示：游戏内全部 56 台机器 UI 顶栏自带汉字铭牌框；全部 377 项物品/方块鼠标悬停自带中文说明书；★ 为各阶段核心节点，⚠ 为关键避坑提醒。",
              font=F_NOTE, fill=(130, 168, 198, 255))

    OUT_REPO.parent.mkdir(parents=True, exist_ok=True)
    OUT_ARTIFACT.parent.mkdir(parents=True, exist_ok=True)
    canvas.save(OUT_REPO, "PNG", optimize=True)
    shutil.copy2(OUT_REPO, OUT_ARTIFACT)
    print(f"[OK] Saved XMind-style Tech Tree Mind Map ({canvas_w}x{canvas_h}):")
    print(f"     Repo:     {OUT_REPO}")
    print(f"     Artifact: {OUT_ARTIFACT}")


if __name__ == "__main__":
    main()
