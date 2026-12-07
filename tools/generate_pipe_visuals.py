#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
30 种工业细管彻底美术与 3D 建模重做（v5.4.1）：
1. 5 时代装甲材质严格区分（T1 钢 / T2 雷纹合金 / T3 暮影合金 / T4 恒星合金 / T5 虚界合金），
   拥有高对比金属倒角边框、铆钉法兰与清晰机械结构；
2. 全部 30 种管道升级为 16 帧真实动态流光动画（16×256 动画条 + .png.mcmeta），
   能量电弧、液体波纹、气体脉冲、物品物流光点、通用流体双相流、导能复合双母线一眼分辨；
3. 升级为立体法兰 3D 细管模型（中心八角感金属接箍 + 发光透明管芯 + 连接臂末端凸起法兰盘）。
"""

from __future__ import annotations
import json
import math
from pathlib import Path
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
RES_TEX = ROOT / "src" / "main" / "resources" / "assets" / "annihilation" / "textures" / "block"
GEN_ASSETS = ROOT / "src" / "main" / "generated" / "assets" / "annihilation"

# 5 时代独特装甲色板：(dark, mid, light, rivet_trim)
TIER_ARMOR = {
    1: ((48, 54, 62), (104, 114, 126), (168, 178, 190), (225, 134, 52)),   # T1 钢制：冷银拉丝钢 + 橘铜铆钉
    2: ((18, 34, 52), (42, 76, 106), (82, 142, 182), (56, 224, 255)),      # T2 雷纹：深蓝钛甲 + 电弧青雷纹
    3: ((38, 36, 24), (84, 78, 50), (144, 134, 82), (245, 214, 62)),       # T3 暮影：重装暗金 + 核警金黄条
    4: ((36, 18, 56), (82, 42, 122), (146, 86, 204), (255, 210, 102)),     # T4 恒星：星冕深紫 + 恒星金芒
    5: ((14, 16, 24), (34, 38, 56), (72, 82, 114), (255, 62, 132)),        # T5 虚界：曜黑空间甲 + 视界绯白
}

# 介质动态核心色板：(base_dark, flow_mid, flow_bright, pulse_white)
MEDIUM_COLORS = {
    "energy_1": ((62, 22, 6), (235, 118, 24), (255, 206, 92), (255, 248, 220)),
    "energy_2": ((8, 42, 58), (28, 188, 245), (128, 240, 255), (236, 252, 255)),
    "energy_3": ((52, 46, 8), (224, 202, 32), (255, 242, 112), (255, 255, 230)),
    "energy_4": ((48, 14, 74), (192, 68, 255), (240, 152, 255), (255, 232, 255)),
    "energy_5": ((56, 8, 32), (245, 42, 118), (255, 154, 196), (248, 250, 255)),
    "liquid":   ((8, 28, 62), (24, 116, 214), (82, 206, 255), (205, 245, 255)),
    "gas":      ((14, 48, 48), (62, 198, 188), (156, 248, 238), (238, 255, 252)),
    "item":     ((36, 24, 10), (196, 126, 36), (255, 198, 72), (255, 244, 190)),
    "fluid":    ((10, 36, 60), (42, 174, 212), (124, 245, 236), (232, 255, 255)),
}

PIPE_LIST = []
for ptype in ("item", "liquid", "gas", "energy", "fluid",
              "item_conductive", "liquid_conductive", "gas_conductive", "fluid_conductive"):
    min_t = 4 if (ptype == "fluid" or ptype.endswith("_conductive")) else 1
    for t in range(min_t, 6):
        PIPE_LIST.append((f"{ptype}_pipe_{t}", ptype, t))


def lerp_rgb(a, b, t: float):
    t = max(0.0, min(1.0, t))
    return (
        int(a[0] + (b[0] - a[0]) * t),
        int(a[1] + (b[1] - a[1]) * t),
        int(a[2] + (b[2] - a[2]) * t),
    )


def write_json(path: Path, obj):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def render_pipe_frame(ptype: str, tier: int, frame: int, total_frames: int = 16) -> Image.Image:
    im = Image.new("RGBA", (16, 16), (0, 0, 0, 255))
    px = im.load()

    dark, mid, light, trim = TIER_ARMOR[tier]
    is_cond = ptype.endswith("_conductive")
    base_med = ptype.replace("_conductive", "")
    med_key = f"energy_{tier}" if base_med == "energy" else base_med
    m_dark, m_mid, m_hi, m_peak = MEDIUM_COLORS[med_key]
    e_dark, e_mid, e_hi, e_peak = MEDIUM_COLORS[f"energy_{tier}"]

    phase = (frame / total_frames) * 2.0 * math.pi

    for y in range(16):
        for x in range(16):
            # 1) 外框装甲护箍区（x in 0..3 or 12..15, y in 0..3 or 12..15）
            edge_dist = min(x, 15 - x, y, 15 - y)
            if edge_dist <= 2:
                if edge_dist == 0:
                    c = dark
                elif edge_dist == 1:
                    c = light if (x < 14 and y < 14) else mid
                else:
                    # 第 2 圈嵌装时代特色识别条（5 时代一眼区分！）
                    if (x in (2, 13) and y in (2, 13)) or (x in (2, 13) and y in (6, 9)) or (y in (2, 13) and x in (6, 9)):
                        c = trim
                    else:
                        c = mid if ((x + y) % 2 == 0) else lerp_rgb(mid, dark, 0.35)
                px[x, y] = (*c, 255)
                continue

            # 2) 内嵌玻璃导管视窗 (3..12 x 3..12)
            # 导能复合管：左右边缘 (x == 3 or x == 12) 铺设独立流动高压电弧母线！
            if is_cond and x in (3, 12):
                wave_e = 0.5 + 0.5 * math.sin((y / 16.0) * 2.0 * math.pi - phase * 2.0)
                ce = lerp_rgb(e_mid, e_peak, wave_e ** 2)
                px[x, y] = (*ce, 255)
                continue

            if y in (3, 12) or x in (3, 12):
                # 金属玻璃窗框细槽
                px[x, y] = (*lerp_rgb(dark, trim, 0.25), 255)
                continue

            # 3) 动态介质流光核心（4..11 x 4..11）
            # 沿 y 方向（管身延伸方向）高速向前奔涌，确保在管臂上呈现清晰单向/双向流动动画！
            cx_dist = abs(x - 7.5) / 4.0  # 0 at center, 1 at rim
            if base_med == "energy":
                w1 = 0.5 + 0.5 * math.sin((y / 8.0) * math.pi - phase)
                w2 = 0.5 + 0.5 * math.sin(((y + x * 0.6) / 4.0) * math.pi - phase * 2.0)
                intensity = (1.0 - cx_dist * 0.65) * (0.45 + 0.55 * (w1 * 0.65 + w2 * 0.35))
            elif base_med == "item":
                # 气动物流滑轨：明亮光包每隔 8px 向前穿梭
                packet = ((y - frame) % 8)
                if packet in (0, 1):
                    intensity = 0.95 - cx_dist * 0.45
                elif packet == 2:
                    intensity = 0.55 - cx_dist * 0.35
                else:
                    intensity = 0.12 + (0.10 if x in (7, 8) else 0.0)
            elif base_med == "liquid":
                ripple = 0.5 + 0.5 * math.sin((y / 6.0) * math.pi - phase + math.sin(x * 0.9) * 0.8)
                intensity = (0.35 + 0.65 * ripple) * (1.0 - cx_dist * 0.35)
            elif base_med == "gas":
                mist = 0.5 + 0.5 * math.sin((y / 5.0) * math.pi - phase * 1.5 + x * 0.7)
                intensity = (0.28 + 0.72 * (mist ** 1.3)) * (1.0 - cx_dist * 0.45)
            else:  # fluid (liquid + gas braided)
                braid = 0.5 + 0.5 * math.sin((y / 5.5) * math.pi - phase + (1.2 if x < 8 else -1.2))
                intensity = (0.35 + 0.65 * braid) * (1.0 - cx_dist * 0.35)

            intensity = max(0.0, min(1.0, intensity))
            if intensity < 0.35:
                c = lerp_rgb(m_dark, m_mid, intensity / 0.35)
            elif intensity < 0.75:
                c = lerp_rgb(m_mid, m_hi, (intensity - 0.35) / 0.40)
            else:
                c = lerp_rgb(m_hi, m_peak, (intensity - 0.75) / 0.25)

            # 轻微玻璃高光反光线 (x == 5)
            if x == 5 and base_med in ("liquid", "gas", "fluid"):
                c = lerp_rgb(c, (240, 252, 255), 0.22)
            px[x, y] = (*c, 255)

    return im


def generate_pipe_textures_and_models():
    RES_TEX.mkdir(parents=True, exist_ok=True)
    frames = 16

    for pid, ptype, tier in PIPE_LIST:
        # 1) 16 帧动态动画长条 (16x256) + .png.mcmeta
        strip = Image.new("RGBA", (16, 16 * frames), (0, 0, 0, 0))
        for f in range(frames):
            fr = render_pipe_frame(ptype, tier, f, frames)
            strip.paste(fr, (0, f * 16))
        png_path = RES_TEX / f"{pid}.png"
        strip.save(png_path, format="PNG")
        frametime = 1 if (ptype == "energy" or ptype.endswith("_conductive") or tier >= 4) else 2
        write_json(
            RES_TEX / f"{pid}.png.mcmeta",
            {"animation": {"frametime": frametime, "interpolate": True}},
        )

        # 2) 立体工业法兰 3D 模型（中心接箍 + 内发光核 + 延伸管臂 + 末端凸起连接法兰盘）
        tex = f"annihilation:block/{pid}"
        core_model = {
            "textures": {"pipe": tex, "particle": tex},
            "elements": [
                # 中央发光导管核 (5..11)
                {
                    "from": [5, 5, 5],
                    "to": [11, 11, 11],
                    "faces": {
                        d: {"uv": [3, 3, 13, 13], "texture": "#pipe"}
                        for d in ("north", "south", "east", "west", "up", "down")
                    },
                },
                # 立体外箍加强环 (X/Z/Y 交叉暗钛护箍 4.5..11.5)
                {
                    "from": [4.5, 5.5, 5.5],
                    "to": [11.5, 10.5, 10.5],
                    "faces": {
                        "east": {"uv": [0, 0, 16, 16], "texture": "#pipe"},
                        "west": {"uv": [0, 0, 16, 16], "texture": "#pipe"},
                        "north": {"uv": [0, 0, 16, 3], "texture": "#pipe"},
                        "south": {"uv": [0, 0, 16, 3], "texture": "#pipe"},
                        "up": {"uv": [0, 0, 16, 3], "texture": "#pipe"},
                        "down": {"uv": [0, 0, 16, 3], "texture": "#pipe"},
                    },
                },
            ],
        }
        arm_model = {
            "textures": {"pipe": tex, "particle": tex},
            "elements": [
                # 动态流光导管身 (5.5..10.5, z=1.5..5)
                {
                    "from": [5.5, 5.5, 1.5],
                    "to": [10.5, 10.5, 5],
                    "faces": {
                        "east": {"uv": [3, 3, 13, 13], "rotation": 90, "texture": "#pipe"},
                        "west": {"uv": [3, 3, 13, 13], "rotation": 90, "texture": "#pipe"},
                        "up": {"uv": [3, 3, 13, 13], "texture": "#pipe"},
                        "down": {"uv": [3, 3, 13, 13], "texture": "#pipe"},
                    },
                },
                # 末端立体金属连接法兰环 (4.5..11.5, z=0..1.5)
                {
                    "from": [4.5, 4.5, 0],
                    "to": [11.5, 11.5, 1.5],
                    "faces": {
                        "north": {"uv": [0, 0, 16, 16], "texture": "#pipe"},
                        "south": {"uv": [0, 0, 16, 16], "texture": "#pipe"},
                        "east": {"uv": [0, 0, 3, 16], "texture": "#pipe"},
                        "west": {"uv": [13, 0, 16, 16], "texture": "#pipe"},
                        "up": {"uv": [0, 0, 16, 3], "texture": "#pipe"},
                        "down": {"uv": [0, 13, 16, 16], "texture": "#pipe"},
                    },
                },
            ],
        }
        item_model = {
            "parent": "minecraft:block/block",
            "textures": {"pipe": tex, "particle": tex},
            "elements": [
                # 左右法兰 + 中央流光导管（背包与手持极具工业辨识度！）
                {
                    "from": [1, 4.5, 4.5],
                    "to": [3, 11.5, 11.5],
                    "faces": {d: {"uv": [0, 0, 16, 16], "texture": "#pipe"} for d in ("north", "south", "east", "west", "up", "down")},
                },
                {
                    "from": [13, 4.5, 4.5],
                    "to": [15, 11.5, 11.5],
                    "faces": {d: {"uv": [0, 0, 16, 16], "texture": "#pipe"} for d in ("north", "south", "east", "west", "up", "down")},
                },
                {
                    "from": [3, 5.25, 5.25],
                    "to": [13, 10.75, 10.75],
                    "faces": {
                        "north": {"uv": [3, 3, 13, 13], "rotation": 90, "texture": "#pipe"},
                        "south": {"uv": [3, 3, 13, 13], "rotation": 90, "texture": "#pipe"},
                        "up": {"uv": [3, 3, 13, 13], "rotation": 90, "texture": "#pipe"},
                        "down": {"uv": [3, 3, 13, 13], "rotation": 90, "texture": "#pipe"},
                    },
                },
            ],
        }
        write_json(GEN_ASSETS / "models" / "block" / f"{pid}_core.json", core_model)
        write_json(GEN_ASSETS / "models" / "block" / f"{pid}_arm.json", arm_model)
        write_json(GEN_ASSETS / "models" / "item" / f"{pid}.json", item_model)

    print(f"[v5.4.1] 30 pipes upgraded: 5 era armor materials + 16-frame animated flow + flanged 3D models!")


if __name__ == "__main__":
    generate_pipe_textures_and_models()
