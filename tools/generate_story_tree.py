#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
《湮灭物质 × 以太纪元》完整剧情树思维导图生成器（XMind 风格 2× 抗锯齿发光贝塞尔曲线）：
- 严格对齐游戏内 8 枚 UEG 加密黑匣子（#01~#08）、11 座上古分研圣所、六大生态生物与 E0~E6 剧情主线；
- 从第一幕黄金纪元 → 第二幕零号失超灾变 → 第三幕复兴核化闭环 → 第四幕圣所远征 → 第五幕湮灭计划 → 第六幕终局决战与双冠结局。
"""

from __future__ import annotations
import shutil
import sys
from pathlib import Path
from PIL import Image, ImageDraw

TOOLS_DIR = Path(__file__).resolve().parent
if str(TOOLS_DIR) not in sys.path:
    sys.path.insert(0, str(TOOLS_DIR))

from generate_tech_mindmap import (
    Node,
    F_BANNER,
    F_BANNER_SUB,
    F_NOTE,
    hex_rgba,
    measure_tree,
    assign_positions,
    max_x_of,
    draw_edges_supersampled,
    draw_nodes,
)

ROOT = TOOLS_DIR.parent
OUT_REPO = ROOT / "docs" / "STORY_TREE.png"
OUT_ARTIFACT = Path(
    r"C:\Users\29563\.gemini\antigravity-cli\brain\461b8c0c-0aab-4bb1-8aea-c3b36b831f2d\story_tree.png"
)


def build_story_tree() -> Node:
    return Node(
        title="《湮灭物质 × 以太纪元》剧情树",
        note="UEG 黑匣子 #01~#08 完整编年史 · 六幕主线 + 阵营/生态/双结局",
        icon="ueg_lore_chip_1",
        color="#29D3FF",
        highlight=True,
        children=[
            # ==================== 第一幕 ====================
            Node(
                title="第一幕 · 黄金纪元：联邦崛起与以太降临",
                note="对应档案：UEG 黑匣子 #01 / #05",
                icon="liquid_aether_bucket",
                color="#29D3FF",
                highlight=True,
                children=[
                    Node("亚空间虹吸【液态以太】", "发现以太并非普通元素，而是凌驾 11 本征物相之上的高维本源，终结能源危机", "aether_phase_reactor", "#29D3FF"),
                    Node("全球 11 座元素分研院落成", "在极端群系建起 11 座圣所，将酸浸/深冷/柴氏单晶/冻干工艺推向 9N 极限", "sanctum_core_pyro", "#29D3FF"),
                    Node("确立【六代合金外壳封印铁律】", "钢→雷纹→暮影→星心→虚界→湮灭：每代机壳皆为防高能晶格蒸散的屏蔽钥匙", "steel_casing", "#29D3FF"),
                ],
            ),
            # ==================== 第二幕 ====================
            Node(
                title="第二幕 · 混乱纪元：零号失超与大灾变",
                note="对应档案：UEG 黑匣子 #02 / #08",
                icon="ueg_lore_chip_2",
                color="#FF2E43",
                highlight=True,
                children=[
                    Node("事故 B-19：中央零号引擎断冷失超", "全功率自催化虹吸时冷却剂断流，现实维度隔膜瞬间撕裂", "aether_dust", "#FF2E43", highlight=True),
                    Node("主机暴走 →【以太吞噬者】降世", "失控相位主机自我演化为四环旋转巨构，反噬并吞没联邦全球电网", "rogue_phase_core", "#FF2E43", highlight=True),
                    Node(
                        "人类阵营分裂 & 灾变生态爆发",
                        "黄金纪元崩塌，地表沦为高能畸变废土",
                        "phase_jelly_spawn_egg",
                        "#FF7A1A",
                        children=[
                            Node("狂热派：以太神教崛起", "将失控的以太吞噬者奉为「神罚」，敌视并阻挠工业复兴", "aether_altar_core", "#FF7A1A"),
                            Node("火种派：统一共合体封存协议", "总工程师把 11 枚《统御芯片》锁入圣所构装体，封存《世界基因火种》", "world_gene_seed", "#4DF0C8"),
                            Node("六大能源共生异变体蔓延", "窃电噬元生物 / 高空相位水母 / 地热熔核傀儡 / 废核辐射畸变体 / 圣所守卫", "isotope_wraith_spawn_egg", "#FF7A1A"),
                        ],
                    ),
                ],
            ),
            # ==================== 第三幕 ====================
            Node(
                title="第三幕 · 复兴启程：重启重工与核化闭环",
                note="玩家作为后来者苏醒（E0 → E3 · 黑匣子 #05 / #06）",
                icon="duskshade_alloy_casing",
                color="#E5D429",
                highlight=True,
                children=[
                    Node("E0→E2：从锻造锤到现代无机化工", "敲出【钢外壳】解锁 Mk.1；升级【雷纹外壳】重建氯碱电解、强酸与冷却液管网", "industrial_electrolyzer", "#FF7A1A"),
                    Node(
                        "E3 暮影纪元：核电与化工的历史性合流",
                        "破解前人留下的【核燃料后处理日志 F-11】",
                        "fission_reactor_controller",
                        "#4DF07A",
                        children=[
                            Node("★ PUREX 乏燃料衰变收割", "酸浸釜溶乏燃料棒 → P507 萃取再生浓缩铀，首次收割核衰变『凋』相晶粉！", "spent_fuel_rod", "#4DF07A", highlight=True),
                            Node("★ 液态以太 2× 超频核电站", "把液态以太注入裂变堆冷却口实现 2× 超冷与 2× 发电，旧核电焕发星际级伟力", "infinite_aether", "#4DF07A", highlight=True),
                        ],
                    ),
                ],
            ),
            # ==================== 第四幕 ====================
            Node(
                title="第四幕 · 圣所远征：11 统御芯片与 55 相神兵",
                note="遵循总工程师留言 C-07（E4 星心钥匙 · 黑匣子 #03）",
                icon="ueg_lore_chip_3",
                color="#B366FF",
                highlight=True,
                children=[
                    Node("深入三界 11 座上古分研圣所", "击败重装涡轮机甲【上古防卫构装体】，缴获相位残片与 11 枚《统御定标芯片》", "pyro_mastery_chip", "#B366FF", highlight=True),
                    Node("重启四大元素精炼与 EC 烧结", "EP 11 柱光谱捕集 → 湿法/深冷/单晶/冻干(⚠ 木生凋禁入电炉!) → EC 压制本征块", "hip_element_compressor", "#B366FF"),
                    Node("36 充能神兵 & 55 双元素反应觉醒", "铸出 33 把元素神兵与 3 能量恢复核；水/生法器清核辐射，异相反应专破 Boss 盾！", "pyro_blade", "#B366FF", highlight=True),
                ],
            ),
            # ==================== 第五幕 ====================
            Node(
                title="第五幕 · 末法计划：人工太阳与『不存在』之剑",
                note="解锁绝密蓝图 D-00 & 能源档案 G-09（E5 虚界钥匙 · 黑匣子 #04 / #07）",
                icon="ueg_lore_chip_4",
                color="#FFD84D",
                highlight=True,
                children=[
                    Node(
                        "创世能源三级跃迁：为终局巨构备电",
                        "常规电力远不足以驱动 1 亿 E/t 的空元造物炉",
                        "tokamak_fusion_reactor",
                        "#FFD84D",
                        children=[
                            Node("★ 托卡马克人工太阳 (1M E/t)", "深冷水相副产【氘】+ 以太塔锂增殖【氚】点燃聚变堆，支撑平流层反物质工程", "deuterium_cell", "#FFD84D", highlight=True),
                            Node("平流层 Y≥128 反物质捕集与对撞", "高空捕反物质团 + 重子压缩质量团 → 4 磁约束环护航下对撞凝结【湮灭物质】", "annihilation_chamber", "#FF2E43"),
                            Node("★ 正反物质湮灭发电核 (250M E/t)", "投入湮灭奇点释放霍金辐射级 2.5 亿 E/t 功率，终结一切能源枷锁！", "annihilation_power_core", "#FFD84D", highlight=True),
                        ],
                    ),
                    Node("坍缩【湮灭奇点】· 铸造冠名神装", "以生灭双极媒质坍缩奇点 → 锻出《湮灭之剑》(存在抹除真伤)与飞行四件套神甲！", "annihilation_sword", "#FF2E43", highlight=True),
                ],
            ),
            # ==================== 第六幕 ====================
            Node(
                title="第六幕 · 终局决战与蔚蓝星球重启",
                note="E6 白金星耀纪元 · 替前人看一眼重启后的蓝天（黑匣子 #04 / #08）",
                icon="annihilation_alloy_casing",
                color="#F5D77F",
                highlight=True,
                children=[
                    Node(
                        "终局祭坛决战：击落《以太吞噬者》",
                        "4 磁约束环祭坛以湮灭奇点引出失控零号主机（1:1 原版 373 方块四环巨构）",
                        "aether_altar_core",
                        "#F5D77F",
                        highlight=True,
                        children=[
                            Node("击破 11 相护盾 → 夺回两大终局核心", "切换元素神兵破盾令四环停摆 8 秒，以湮灭之剑终结灾变，必掉失控核 + 基因火种！", "rogue_phase_core", "#F5D77F"),
                        ],
                    ),
                    Node(
                        "★ 文明双冠大结局（E6 湮灭外壳钥匙）",
                        "昔日联邦的科学火种，终在后来者手中重燃",
                        "void_creation_furnace",
                        "#EAF2FF",
                        highlight=True,
                        children=[
                            Node("结局线 A · 物质主权：【空元造物炉】", "由湮灭发电核满载供电 100M E/t，零损重组万物，踏入真正意义上的后稀缺文明", "void_creation_furnace", "#F5D77F", highlight=True),
                            Node("结局线 B · 星球新生：【世界基因库】", "点亮世界基因火种，96m 生态穹顶涤净毒瘴、令焦土重绿，迎来重启后的蔚蓝天空！", "world_gene_bank", "#5CF2D6", highlight=True),
                        ],
                    ),
                ],
            ),
        ],
    )


def main():
    root = build_story_tree()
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

    for gx in range(24, canvas_w, 48):
        for gy in range(header_h + 24, canvas_h, 48):
            draw.rectangle([gx, gy, gx + 1, gy + 1], fill=(28, 38, 56, 255))

    draw.rectangle([0, 0, canvas_w, header_h], fill=(12, 17, 27, 255))
    draw.rectangle([0, header_h - 3, canvas_w, header_h], fill=hex_rgba("#F5D77F"))
    draw.rectangle([0, 0, 12, header_h - 3], fill=hex_rgba("#29D3FF"))
    draw.text((36, 16), "《湮灭物质 × 以太纪元》完整世界观与六幕剧情树  //  STORY & LORE TREE", font=F_BANNER, fill=(244, 250, 255, 255))
    draw.text((38, 78), "严格同步游戏内 8 枚 UEG 加密黑匣子（#01~#08）与 44 节点成就主线：黄金纪元 → 零号失超灾变 → 核化复兴 → 圣所远征 → 湮灭计划 → 蔚蓝重启", font=F_BANNER_SUB, fill=(176, 212, 236, 255))

    scale = 2
    edge_layer = Image.new("RGBA", (canvas_w * scale, canvas_h * scale), (0, 0, 0, 0))
    edge_draw = ImageDraw.Draw(edge_layer)
    draw_edges_supersampled(root, edge_draw, scale=scale)
    edge_layer_aa = edge_layer.resize((canvas_w, canvas_h), Image.Resampling.LANCZOS)
    canvas.alpha_composite(edge_layer_aa)

    draw_nodes(canvas, draw, root)

    draw.text((38, canvas_h - 34),
              "注：所有剧情文本均已实装至游戏内 ueg_lore_chip_1 ~ ueg_lore_chip_8（手持右键即可在聊天栏解码阅读）；★ 为关键主线转折点。",
              font=F_NOTE, fill=(138, 172, 200, 255))

    OUT_REPO.parent.mkdir(parents=True, exist_ok=True)
    OUT_ARTIFACT.parent.mkdir(parents=True, exist_ok=True)
    canvas.save(OUT_REPO, "PNG", optimize=True)
    shutil.copy2(OUT_REPO, OUT_ARTIFACT)
    print(f"[OK] Saved Story & Lore Tree Mind Map ({canvas_w}x{canvas_h}):")
    print(f"     Repo:     {OUT_REPO}")
    print(f"     Artifact: {OUT_ARTIFACT}")


if __name__ == "__main__":
    main()
