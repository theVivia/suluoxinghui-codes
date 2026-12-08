"""
High-Prestige 16-Frame Animated Progression Alloy Pixel Art Generator (E1 -> E5)
for Annihilation Mod (Minecraft 1.21.1 Fabric).

Matches & elevates the visual language of existing E5 `annihilation_alloy_ingot.png`
and `annihilation_ingot.png`:
  - High-contrast dark armored metallic bevels
  - Glowing internal energy fissures / stellar cores / dimensional rifts
  - White-hot specular core & orbiting/drifting micro-sparks
  - Soft semi-transparent outer energy halo on high-tier items
  - 16-frame smooth animated vertical strips (16x256) + `.png.mcmeta` (`frametime: 2, interpolate: true`)

Does NOT overwrite existing hand-drawn E5 item sprites (`annihilation_alloy_ingot/nugget/plate/dust/gear`,
`annihilation_ingot/nugget/singularity`).
"""

from __future__ import annotations
import json
import math
from pathlib import Path
from typing import Callable, Dict, List, Tuple
from PIL import Image

REPO_ROOT = Path(__file__).resolve().parent.parent
TEX_ROOT = REPO_ROOT / "src" / "main" / "resources" / "assets" / "annihilation" / "textures"
ITEM_DIR = TEX_ROOT / "item"
BLOCK_DIR = TEX_ROOT / "block"

FRAMES = 16
MCMETA_SMOOTH = json.dumps({"animation": {"frametime": 2, "interpolate": True}}, indent=2) + "\n"

RGB = Tuple[int, int, int]
RGBA = Tuple[int, int, int, int]


def hex_rgb(h: str) -> RGB:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


def lerp_rgb(c0: RGB, c1: RGB, t: float) -> RGB:
    t = max(0.0, min(1.0, t))
    return (
        int(round(c0[0] + (c1[0] - c0[0]) * t)),
        int(round(c0[1] + (c1[1] - c0[1]) * t)),
        int(round(c0[2] + (c1[2] - c0[2]) * t)),
    )


def sample_ramp(ramp: List[RGB], t: float) -> RGB:
    t = max(0.0, min(1.0, t))
    scaled = t * (len(ramp) - 1)
    idx = min(len(ramp) - 2, int(math.floor(scaled)))
    return lerp_rgb(ramp[idx], ramp[idx + 1], scaled - idx)


def blend_over(dst: RGBA, src: RGBA) -> RGBA:
    sa = src[3] / 255.0
    da = dst[3] / 255.0
    out_a = sa + da * (1.0 - sa)
    if out_a <= 1e-6:
        return (0, 0, 0, 0)
    r = int(round((src[0] * sa + dst[0] * da * (1.0 - sa)) / out_a))
    g = int(round((src[1] * sa + dst[1] * da * (1.0 - sa)) / out_a))
    b = int(round((src[2] * sa + dst[2] * da * (1.0 - sa)) / out_a))
    return (max(0, min(255, r)), max(0, min(255, g)), max(0, min(255, b)), int(round(out_a * 255)))


# ---------------------------------------------------------------------------
# Alloy Artistic Palettes (grounded in docs/annihilation-progression.md)
# ---------------------------------------------------------------------------
ALLOY_SPECS: Dict[str, Dict] = {
    # E1 雷纹合金: 3铜 + 3锡 + 红石块 -> 重装锻造暗青铜外壳 + 跃动红石/电光青高压雷纹
    "thundervein_alloy": {
        "armor": [hex_rgb("#170C07"), hex_rgb("#3B1F11"), hex_rgb("#7A4320"), hex_rgb("#C97C36"), hex_rgb("#FFE0A3")],
        "energy_lo": hex_rgb("#D92626"),     # Redstone crimson plasma edge
        "energy_mid": hex_rgb("#2EE8FF"),    # High-voltage cyan lightning arc
        "energy_hi": hex_rgb("#F0FFFF"),     # Blinding white-cyan arc spark
        "aura": hex_rgb("#29D3FF"),
        "aura_alpha": 95,
        "fx": "lightning",
    },
    # E2 暮影合金: 雷纹 + 铅 + 镍 + 萤石粉 -> 极暗子夜铅镍装甲 + 幽邃暮紫/荧光冰青月蚀裂隙
    "duskshade_alloy": {
        "armor": [hex_rgb("#090A17"), hex_rgb("#171B36"), hex_rgb("#2F3869"), hex_rgb("#5E6EA8"), hex_rgb("#B5C8FF")],
        "energy_lo": hex_rgb("#682EE8"),     # Deep twilight violet
        "energy_mid": hex_rgb("#32F2C8"),    # Bioluminescent fluorite cryo-mint
        "energy_hi": hex_rgb("#E8FFF9"),     # Pale moonlight eclipse highlight
        "aura": hex_rgb("#5A42F5"),
        "aura_alpha": 120,
        "fx": "eclipse",
    },
    # E3 星核合金: 暮影 + 铝 + 金 + 银 + 下界之星 -> 锻造白银炽金装甲 + 脉动下界之星聚变太阳核
    "starheart_alloy": {
        "armor": [hex_rgb("#210D03"), hex_rgb("#5C2608"), hex_rgb("#BA6112"), hex_rgb("#FFB82E"), hex_rgb("#FFF8CC")],
        "energy_lo": hex_rgb("#FF4800"),     # Molten solar flare
        "energy_mid": hex_rgb("#FFE24A"),    # Radiant stellar corona
        "energy_hi": hex_rgb("#FFFFFF"),     # Blinding star-heart core
        "aura": hex_rgb("#FFAE24"),
        "aura_alpha": 145,
        "fx": "starheart",
    },
    # E4 虚界合金: 星核 + 钨 + 铬 + 锂 + 钴 + 反物质团 -> 极黑钨钴镜面装甲 + 深空星穹裂隙与品红反物质星尘
    "voidreach_alloy": {
        "armor": [hex_rgb("#060512"), hex_rgb("#131030"), hex_rgb("#28235E"), hex_rgb("#5B65BF"), hex_rgb("#C9DBFF")],
        "energy_lo": hex_rgb("#2B6CFF"),     # Quantum cobalt abyss
        "energy_mid": hex_rgb("#FF42E6"),    # Antimatter magenta rift
        "energy_hi": hex_rgb("#F2FFFF"),     # Twinkling dimensional starlight
        "aura": hex_rgb("#A845FF"),
        "aura_alpha": 165,
        "fx": "voidrift",
    },
    # E5 湮灭合金 (仅用于升级 block & coil，完整保留原有手绘动态 ingot/nugget/plate)
    "annihilation_alloy": {
        "armor": [hex_rgb("#10051F"), hex_rgb("#290E4A"), hex_rgb("#5C1E9E"), hex_rgb("#B847FF"), hex_rgb("#FFCCFF")],
        "energy_lo": hex_rgb("#8F1FFF"),
        "energy_mid": hex_rgb("#FF5CEB"),
        "energy_hi": hex_rgb("#D8FFFF"),
        "aura": hex_rgb("#C832FF"),
        "aura_alpha": 175,
        "fx": "singularity_vortex",
    },
    # E5 湮灭奇点块 (对应原有 annihilation_ingot / annihilation_singularity)
    "annihilation": {
        "armor": [hex_rgb("#090B12"), hex_rgb("#161B2B"), hex_rgb("#2E3852"), hex_rgb("#5E6F96"), hex_rgb("#B0C4E8")],
        "energy_lo": hex_rgb("#E8175D"),
        "energy_mid": hex_rgb("#59F2FF"),
        "energy_hi": hex_rgb("#FFFFFF"),
        "aura": hex_rgb("#E8175D"),
        "aura_alpha": 160,
        "fx": "event_horizon",
    },
}


# ---------------------------------------------------------------------------
# Procedural Animated Energy Field Evaluator (0.0 .. 1.0 intensity + color)
# ---------------------------------------------------------------------------
def eval_energy_field(fx: str, spec: Dict, x: int, y: int, frame: int) -> Tuple[float, RGB]:
    """
    Evaluate animated energy intensity in [0, 1] and RGB color at pixel (x, y) and animation frame [0..15].
    Periodic over FRAMES = 16 so animation loops seamlessly with zero jump!
    """
    tau = 2.0 * math.pi
    phase = (frame / FRAMES) * tau
    elo, emid, ehi = spec["energy_lo"], spec["energy_mid"], spec["energy_hi"]

    if fx == "lightning":
        # Diagonal jagged lightning vein surging from bottom-left to top-right
        diag_center = 15.0 - x + math.sin(x * 1.15 + phase) * 1.15 + math.cos(x * 2.1 - phase) * 0.55
        dist = abs(y - diag_center)
        # Travelling voltage surge wave along diagonal
        u = (x + (15 - y)) * 0.5
        surge = 0.5 + 0.5 * math.sin(u * 0.65 - phase * 2.0)
        if dist < 0.72:
            col = lerp_rgb(emid, ehi, 0.35 + 0.65 * surge)
            return (0.95, col)
        elif dist < 1.55:
            col = lerp_rgb(elo, emid, surge)
            return (0.62 * (0.55 + 0.45 * surge), col)
        # Occasional branch spark
        branch_d = abs((y - 7.5) - (x - 7.5) * 0.55 + math.sin(phase) * 1.4)
        if branch_d < 0.6 and 4 <= x <= 11 and surge > 0.65:
            return (0.72, emid)
        return (0.0, elo)

    if fx == "eclipse":
        # Sleek twin-wave twilight aurora + pulsing lunar eclipse crescent core
        d_center = math.hypot(x - 7.5, y - 7.5)
        wave = math.sin((x * 0.55 + y * 0.45) - phase) * 0.5 + 0.5
        slit = abs((x - 7.5) * 0.65 + (y - 7.5) * 0.75 + math.sin(phase + (x - y) * 0.35) * 0.9)
        pulse = 0.55 + 0.45 * math.sin(phase)
        if d_center < 2.0:
            col = lerp_rgb(emid, ehi, 0.45 + 0.55 * pulse)
            return (0.94, col)
        if slit < 0.85:
            col = lerp_rgb(elo, emid, wave)
            return (0.85 * (0.6 + 0.4 * pulse), col)
        if slit < 1.85:
            return (0.42 * wave, elo)
        return (0.0, elo)

    if fx == "starheart":
        # Pulsating miniature star heart with 4-point solar flare spikes + rotating corona rays
        dx, dy = x - 7.5, y - 7.5
        r = math.hypot(dx, dy)
        pulse = 0.6 + 0.4 * math.sin(phase)
        flare_cross = min(abs(dx), abs(dy))
        flare_diag = min(abs(dx + dy), abs(dx - dy)) * 0.707
        if r < 1.85 + 0.35 * pulse:
            return (1.0, ehi)
        if r < 3.1 + 0.5 * pulse:
            t = max(0.0, 1.0 - (r - 1.7) / 2.2)
            return (0.92, lerp_rgb(emid, ehi, t * pulse))
        if flare_cross < 0.85 and r < 5.6 + 1.0 * pulse:
            t = max(0.0, 1.0 - r / 6.6)
            return (0.88 * (0.55 + 0.45 * pulse), lerp_rgb(elo, ehi, t))
        if flare_diag < 0.75 and r < 4.4 + 0.8 * math.cos(phase):
            return (0.72, lerp_rgb(elo, emid, pulse))
        # Orbiting solar ember
        ang = math.atan2(dy, dx)
        if 3.2 <= r <= 5.8 and math.sin(ang * 3.0 - phase) > 0.82:
            return (0.78, emid)
        return (0.0, elo)

    if fx == "voidrift":
        # Pitch-black dimensional abyss inside, torn by cobalt-magenta rift + twinkling micro-stars
        dx, dy = x - 7.5, y - 7.5
        r = math.hypot(dx, dy)
        # Twinkling deterministic cosmic star positions drifting subtly
        stars = [
            (5, 5, 0), (10, 6, 4), (6, 10, 8), (11, 10, 12),
            (8, 4, 2), (4, 8, 6), (9, 11, 10), (7, 7, 14),
        ]
        for sx, sy, s_off in stars:
            if x == sx and y == sy:
                tw = 0.5 + 0.5 * math.sin(phase + (s_off / 16.0) * tau)
                if tw > 0.55:
                    return (0.98, lerp_rgb(emid, ehi, (tw - 0.55) / 0.45))
        # Diagonal dimensional tear line
        tear = abs(dx * 0.75 + dy * 0.65 + math.sin(phase + (dx - dy) * 0.45) * 0.85)
        shimmer = 0.5 + 0.5 * math.sin((dx - dy) * 0.6 - phase)
        if tear < 0.85 and r < 5.8:
            return (0.95, lerp_rgb(emid, ehi, 0.35 + 0.65 * shimmer))
        if tear < 1.85 and r < 6.4:
            return (0.72, lerp_rgb(elo, emid, shimmer))
        if r < 4.8:
            # Deep cosmic void interior (darkens metal into pitch-black starfield!)
            return (0.78, hex_rgb("#070414"))
        return (0.0, elo)

    if fx == "singularity_vortex":
        # Swirling purple-magenta cosmic vortex matching existing annihilation_alloy_ingot
        dx, dy = x - 7.5, y - 7.5
        r = math.hypot(dx, dy)
        ang = math.atan2(dy, dx)
        swirl = 0.5 + 0.5 * math.sin(ang * 2.0 - r * 0.85 - phase)
        pulse = 0.5 + 0.5 * math.sin(phase)
        if r < 1.9:
            return (1.0, ehi)
        if r < 4.5:
            col = lerp_rgb(elo, emid, swirl)
            if swirl > 0.78:
                col = lerp_rgb(col, ehi, 0.55)
            return (0.85 * (0.7 + 0.3 * pulse), col)
        if swirl > 0.86 and r < 6.2:
            return (0.65, emid)
        return (0.0, elo)

    # event_horizon (annihilation_block)
    dx, dy = x - 7.5, y - 7.5
    r = math.hypot(dx, dy)
    ang = math.atan2(dy, dx)
    spin = 0.5 + 0.5 * math.sin(ang * 2.0 - phase)
    if r < 2.0:
        return (1.0, (5, 4, 10))  # Pure black-hole singularity core
    if r < 3.1:
        return (0.98, lerp_rgb(emid, ehi, spin))
    if r < 4.3:
        return (0.85, lerp_rgb(elo, emid, spin * 0.65))
    return (0.0, elo)


def nmm_glint(d: float) -> float:
    g1 = math.exp(-((d + 2.8) / 2.3) ** 2) * 0.46
    dip = -math.exp(-((d - 2.2) / 2.5) ** 2) * 0.24
    g2 = math.exp(-((d - 6.2) / 1.7) ** 2) * 0.28
    return max(0.06, min(0.99, 0.52 - d * 0.008 + g1 + dip + g2))


def add_soft_aura(frame_img: Image.Image, aura_rgb: RGB, max_alpha: int, pulse01: float) -> Image.Image:
    """Add subtle semi-transparent pixel-art outer energy halo (like annihilation_alloy_ingot)."""
    out = frame_img.copy()
    a_val = int(round(max_alpha * (0.55 + 0.45 * pulse01)))
    solid = {(x, y) for y in range(16) for x in range(16) if frame_img.getpixel((x, y))[3] >= 200}
    for y in range(16):
        for x in range(16):
            if (x, y) in solid:
                continue
            adj = sum(1 for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)) if (x + dx, y + dy) in solid)
            if adj > 0:
                alpha = min(170, int(a_val * (0.45 + 0.22 * adj)))
                out.putpixel((x, y), (*aura_rgb, alpha))
    return out


# ---------------------------------------------------------------------------
# Bespoke High-Prestige Item & Block Renderers (Single Frame)
# ---------------------------------------------------------------------------
# Authentic chunky 3-face Minecraft ingot silhouette (derived from vanilla iron_ingot 16x16 topology):
# ' ' = transparent, '#' = outer dark armor outline, 'T' = top face (beveled metallic + live energy fissure),
# 'H' = bright top-front specular ridge, 'L' = front-left beveled end face, 'R' = front-right thick shadowed side wall
_INGOT_3D_ROWS = [
    "................",
    "................",
    "..........##....",
    "........##HH#...",
    "......##TTTTH#..",
    "....##TTTTTTTH#.",
    "..##TTTTTTTTTTR#",
    ".#HLTTTTTTTTTTR#",
    ".#LLHHTTTTTTTRR#",
    ".#LLLLHHTTTTRRR#",
    ".#LLLLLLHHTTRRR#",
    "..#LLLLLLRRRRR#.",
    "...#LLLLLRRRR#..",
    "....#LLLRRR#....",
    ".....###RR#.....",
    "................",
]


def render_prestige_ingot_frame(spec: Dict, frame: int) -> Image.Image:
    """
    Keep 100% of the original high-prestige dark-armored palette, animated energy fissure shader,
    orbiting spark & soft outer aura, reshaped onto an unmistakable chunky 3-face 3D Minecraft ingot!
    """
    im = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    armor = spec["armor"]
    fx = spec["fx"]
    phase = (frame / FRAMES) * 2.0 * math.pi
    pulse = 0.5 + 0.5 * math.sin(phase)

    for y in range(16):
        row = _INGOT_3D_ROWS[y]
        for x in range(16):
            ch = row[x]
            if ch == ".":
                continue
            # Sample original animated energy field shifted slightly up to sit squarely on the chunky top face
            e_int, e_col = eval_energy_field(fx, spec, x, min(15, y + 1), frame)
            d = (x - 7.5) + (y - 6.5)

            if ch == "#":
                # Crisp high-contrast dark armored border (lighter on top-left catchlight, deepest on bottom-right)
                col = armor[1] if (y <= 6 and x <= 11) else armor[0]
            elif ch == "H":
                # Bright beveled specular ridge separating top face from front-left end face
                col = sample_ramp(armor, min(0.99, nmm_glint(d) + 0.30))
                if e_int > 0.55:
                    col = lerp_rgb(col, e_col, min(0.85, (e_int - 0.35) / 0.65))
            elif ch == "T":
                # Recessed armored top face split open by the original live animated energy fissure / core!
                metal_c = sample_ramp(armor, min(0.95, nmm_glint(d) * 0.80 + 0.14))
                col = lerp_rgb(metal_c, e_col, min(1.0, e_int * 1.12))
            elif ch == "L":
                # Front-left beveled end face (medium armor shade + subtle internal glow spill)
                metal_c = sample_ramp(armor, max(0.18, min(0.76, nmm_glint(d + 2.0) * 0.68)))
                col = lerp_rgb(metal_c, e_col, min(0.55, e_int * 0.48))
            else:  # 'R' — front-right thick extruded armored wall (gives real 3D ingot thickness!)
                metal_c = sample_ramp(armor, max(0.06, min(0.44, nmm_glint(d + 4.5) * 0.42)))
                if e_int > 0.72:
                    col = lerp_rgb(metal_c, e_col, 0.38)
                else:
                    col = metal_c
            im.putpixel((x, y), (*col, 255))

    # Orbiting energy spark pixel on the outer contour (original prestige signature)
    sp_ang = phase
    spx = int(round(7.8 + math.cos(sp_ang) * 5.6))
    spy = int(round(7.8 + math.sin(sp_ang) * 4.2))
    if 1 <= spx <= 14 and 1 <= spy <= 14:
        im.putpixel((spx, spy), (*spec["energy_hi"], 240))

    return add_soft_aura(im, spec["aura"], spec["aura_alpha"], pulse)


def render_prestige_nugget_frame(spec: Dict, frame: int) -> Image.Image:
    """Crystalline armored alloy shard / core nugget with live pulsing heart."""
    im = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    armor = spec["armor"]
    fx = spec["fx"]
    phase = (frame / FRAMES) * 2.0 * math.pi
    pulse = 0.5 + 0.5 * math.sin(phase)

    mask = set()
    for y in range(4, 12):
        for x in range(4, 12):
            if abs(x - 7.5) * 0.95 + abs(y - 7.5) * 1.05 <= 4.1:
                mask.add((x, y))

    for x, y in mask:
        is_border = any((x + dx, y + dy) not in mask for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if is_border:
            col = armor[0] if (x + y > 15) else armor[2]
        else:
            e_int, e_col = eval_energy_field(fx, spec, x, y, frame)
            m_col = sample_ramp(armor, nmm_glint((x - 7.5) + (y - 7.5)))
            col = lerp_rgb(m_col, e_col, max(0.35 * pulse, e_int))
        im.putpixel((x, y), (*col, 255))

    return add_soft_aura(im, spec["aura"], int(spec["aura_alpha"] * 0.85), pulse)


def render_prestige_dust_frame(spec: Dict, frame: int, tpl_dust: Image.Image) -> Image.Image:
    """High-energy glowing alloy powder pile with rising shimmering particles."""
    im = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    src = tpl_dust.convert("RGBA")
    armor = spec["armor"]
    fx = spec["fx"]
    phase = (frame / FRAMES) * 2.0 * math.pi
    pulse = 0.5 + 0.5 * math.sin(phase)

    for y in range(16):
        for x in range(16):
            r, g, b, a = src.getpixel((x, y))
            if a == 0:
                continue
            lum = (0.299 * r + 0.587 * g + 0.114 * b) / 255.0
            base_c = sample_ramp(armor, lum)
            e_int, e_col = eval_energy_field(fx, spec, x, y, frame)
            col = lerp_rgb(base_c, e_col, min(1.0, e_int * 0.95))
            im.putpixel((x, y), (*col, a))

    # 2 rising glowing energy motes drifting upward over 16 frames
    for idx, bx in enumerate((6, 10)):
        by = 5 - ((frame // 4 + idx * 2) % 4)
        if 1 <= by <= 6:
            im.putpixel((bx, by), (*spec["energy_hi"], 190))

    return im


def render_prestige_plate_frame(spec: Dict, frame: int) -> Image.Image:
    """Heavy beveled armored alloy plate with glowing core conduit & corner bolts."""
    im = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    armor = spec["armor"]
    fx = spec["fx"]
    phase = (frame / FRAMES) * 2.0 * math.pi
    pulse = 0.5 + 0.5 * math.sin(phase)

    for y in range(2, 14):
        for x in range(2, 14):
            if (x in (2, 13) and y in (2, 13)):
                continue
            if x == 2 or y == 2:
                col = armor[3] if (x < 12 and y < 12) else armor[0]
            elif x == 13 or y == 13:
                col = armor[0]
            elif x == 3 or y == 3:
                col = armor[4] if (x < 12 and y < 12) else armor[1]
            elif x == 12 or y == 12:
                col = armor[1]
            else:
                d = (x - 7.5) + (y - 7.5)
                m_col = sample_ramp(armor, nmm_glint(d) * 0.85)
                e_int, e_col = eval_energy_field(fx, spec, x, y, frame)
                col = lerp_rgb(m_col, e_col, min(1.0, e_int * 1.05))
            im.putpixel((x, y), (*col, 255))

    for rx, ry in ((4, 4), (11, 4), (4, 11), (11, 11)):
        im.putpixel((rx, ry), (*lerp_rgb(armor[0], spec["energy_mid"], 0.45 + 0.45 * pulse), 255))

    return add_soft_aura(im, spec["aura"], int(spec["aura_alpha"] * 0.85), pulse)


def render_prestige_gear_frame(spec: Dict, frame: int, tpl_gear: Image.Image) -> Image.Image:
    """Heavy dark-armored alloy gear with glowing spinning energy core ring."""
    im = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    src = tpl_gear.convert("RGBA")
    armor = spec["armor"]
    fx = spec["fx"]
    phase = (frame / FRAMES) * 2.0 * math.pi
    pulse = 0.5 + 0.5 * math.sin(phase)

    for y in range(16):
        for x in range(16):
            r, g, b, a = src.getpixel((x, y))
            if a == 0:
                continue
            lum = (0.299 * r + 0.587 * g + 0.114 * b) / 255.0
            base_c = sample_ramp(armor, lum)
            dist = math.hypot(x - 7.5, y - 7.5)
            e_int, e_col = eval_energy_field(fx, spec, x, y, frame)
            if 2.2 <= dist <= 4.6:
                col = lerp_rgb(base_c, e_col, max(0.45, e_int))
            else:
                col = lerp_rgb(base_c, e_col, e_int * 0.65)
            im.putpixel((x, y), (*col, a))

    return add_soft_aura(im, spec["aura"], int(spec["aura_alpha"] * 0.7), pulse)


def render_prestige_coil_frame(spec: Dict, frame: int) -> Image.Image:
    """High-voltage industrial alloy spool coil with travelling glowing current pulse."""
    im = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    armor = spec["armor"]
    flange = [hex_rgb("#161B24"), hex_rgb("#313B4D"), hex_rgb("#5A6982"), hex_rgb("#8FA1BD"), hex_rgb("#C9D7ED")]
    phase = (frame / FRAMES) * 2.0 * math.pi
    pulse = 0.5 + 0.5 * math.sin(phase)

    # Top & bottom armored flanges (y=2..3, y=12..13)
    for y in (2, 3, 12, 13):
        for x in range(3, 13):
            is_edge = x in (3, 12) or y in (2, 13)
            t = 0.15 if (x == 12 or y == 13) else (0.85 if y in (2, 12) and x < 9 else 0.55)
            if is_edge and (x == 12 or y == 13):
                t = 0.08
            im.putpixel((x, y), (*sample_ramp(flange, t), 255))

    # 8 energized wire turns (y=4..11, x=4..11) with vivid current wave travelling top -> bottom!
    for y in range(4, 12):
        turn_wave = 0.5 + 0.5 * math.sin((y - 4) * 0.9 - phase * 2.0)
        for x in range(4, 12):
            cyl = 1.0 - abs((x - 7.0) / 4.2)
            base = sample_ramp(armor, max(0.12, min(0.95, cyl * 0.72 + (0.14 if y % 2 == 0 else -0.08))))
            e_col = lerp_rgb(spec["energy_lo"], spec["energy_mid"], 0.55 + 0.45 * turn_wave)
            if turn_wave > 0.78 and abs(x - 7.5) < 2.2:
                e_col = lerp_rgb(e_col, spec["energy_hi"], 0.65)
            glow_w = (0.42 + 0.55 * turn_wave) * max(0.35, cyl) if (y % 2 == 0) else (0.28 + 0.30 * turn_wave)
            col = lerp_rgb(base, e_col, min(1.0, glow_w))
            im.putpixel((x, y), (*col, 255))

    return add_soft_aura(im, spec["aura"], int(spec["aura_alpha"] * 0.6), pulse)


def render_prestige_casing_frame(spec: Dict, frame: int) -> Image.Image:
    """High-prestige armored alloy machine casing with pulsing energy core grille."""
    im = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    armor = spec["armor"]
    fx = spec["fx"]
    phase = (frame / FRAMES) * 2.0 * math.pi
    pulse = 0.5 + 0.5 * math.sin(phase)

    for y in range(1, 15):
        for x in range(1, 15):
            if x in (1, 14) and y in (1, 14):
                continue
            if x == 1 or y == 1:
                col = armor[3] if (x < 13 and y < 13) else armor[0]
            elif x == 14 or y == 14:
                col = armor[0]
            elif x == 2 or y == 2:
                col = armor[4] if (x < 13 and y < 13) else armor[1]
            elif x == 13 or y == 13:
                col = armor[1]
            elif 4 <= x <= 11 and 4 <= y <= 11:
                e_int, e_col = eval_energy_field(fx, spec, x, y, frame)
                if (x in (4, 11) or y in (4, 11)):
                    col = lerp_rgb(armor[0], e_col, 0.35 + 0.35 * pulse)
                elif x in (6, 9) and 5 <= y <= 10:
                    # Armored containment ribs over glowing core
                    col = armor[2] if y % 2 == 0 else armor[1]
                else:
                    col = lerp_rgb(armor[0], e_col, max(0.35, e_int))
            else:
                col = sample_ramp(armor, nmm_glint((x - 7.5) + (y - 7.5)) * 0.72)
            im.putpixel((x, y), (*col, 255))

    for rx, ry in ((3, 3), (12, 3), (3, 12), (12, 12)):
        im.putpixel((rx, ry), (*lerp_rgb(spec["energy_mid"], spec["energy_hi"], pulse), 255))

    return im


def render_prestige_block_frame(spec: Dict, frame: int) -> Image.Image:
    """
    16x16 High-Prestige Animated Alloy Storage Block:
    Heavy stepped dark-armored chamfered frame + razor NMM sheen + blazing live energy core/vein!
    """
    im = Image.new("RGBA", (16, 16), (0, 0, 0, 255))
    armor = spec["armor"]
    fx = spec["fx"]
    phase = (frame / FRAMES) * 2.0 * math.pi
    pulse = 0.5 + 0.5 * math.sin(phase)

    for y in range(16):
        for x in range(16):
            d = (x - 7.5) + (y - 7.5)
            # Outer chamfered heavy containment frame (0..2 and 13..15)
            if x == 0 or y == 0:
                col = armor[0] if (x == 15 or y == 15) else armor[3]
            elif x == 15 or y == 15:
                col = armor[0]
            elif x == 1 or y == 1:
                col = armor[1] if (x == 14 or y == 14) else armor[4]
            elif x == 14 or y == 14:
                col = armor[1]
            elif x == 2 or y == 2 or x == 13 or y == 13:
                # Recessed inner groove catching subtle energy bounce!
                e_int, e_col = eval_energy_field(fx, spec, x, y, frame)
                groove = armor[0] if (x == 2 or y == 2) else armor[2]
                col = lerp_rgb(groove, e_col, min(0.85, e_int * 0.75))
            else:
                # Central 10x10 armored core window (3..12 x 3..12)
                m_col = sample_ramp(armor, nmm_glint(d) * 0.78)
                e_int, e_col = eval_energy_field(fx, spec, x, y, frame)
                col = lerp_rgb(m_col, e_col, min(1.0, e_int * 1.08))
            im.putpixel((x, y), (*col, 255))

    # Crisp corner energy lock pins at (2,2), (13,2), (2,13), (13,13)
    pin_col = lerp_rgb(spec["energy_mid"], spec["energy_hi"], pulse)
    for px, py in ((2, 2), (13, 2), (2, 13), (13, 13)):
        im.putpixel((px, py), (*pin_col, 255))
    im.putpixel((1, 1), (*armor[4], 255))
    im.putpixel((0, 0), (*armor[1], 255))
    im.putpixel((15, 15), (*armor[0], 255))
    return im


def save_animated_strip(path: Path, frame_fn: Callable[[int], Image.Image]) -> None:
    strip = Image.new("RGBA", (16, 16 * FRAMES), (0, 0, 0, 0))
    for f in range(FRAMES):
        strip.paste(frame_fn(f), (0, f * 16))
    strip.save(path, format="PNG")
    mcmeta_path = path.with_suffix(".png.mcmeta")
    mcmeta_path.write_text(MCMETA_SMOOTH, encoding="utf-8")


def generate_all_prestige_alloys() -> Tuple[int, int]:
    tpl_dust = Image.open(ITEM_DIR / "silver_dust.png")
    tpl_gear = Image.open(ITEM_DIR / "silver_gear.png")

    items_written = 0
    blocks_written = 0

    # Full E1..E4 progression alloys: animated ingot, nugget, dust, plate, gear, coil, block (+ casings)
    for mat in ("thundervein_alloy", "duskshade_alloy", "starheart_alloy", "voidreach_alloy"):
        spec = ALLOY_SPECS[mat]
        save_animated_strip(ITEM_DIR / f"{mat}_ingot.png", lambda f, s=spec: render_prestige_ingot_frame(s, f))
        save_animated_strip(ITEM_DIR / f"{mat}_nugget.png", lambda f, s=spec: render_prestige_nugget_frame(s, f))
        save_animated_strip(ITEM_DIR / f"{mat}_dust.png", lambda f, s=spec: render_prestige_dust_frame(s, f, tpl_dust))
        save_animated_strip(ITEM_DIR / f"{mat}_plate.png", lambda f, s=spec: render_prestige_plate_frame(s, f))
        save_animated_strip(ITEM_DIR / f"{mat}_gear.png", lambda f, s=spec: render_prestige_gear_frame(s, f, tpl_gear))
        save_animated_strip(ITEM_DIR / f"{mat}_coil.png", lambda f, s=spec: render_prestige_coil_frame(s, f))
        items_written += 6

        if mat in ("thundervein_alloy", "duskshade_alloy"):
            save_animated_strip(ITEM_DIR / f"{mat}_casing.png", lambda f, s=spec: render_prestige_casing_frame(s, f))
            items_written += 1

        save_animated_strip(BLOCK_DIR / f"{mat}_block.png", lambda f, s=spec: render_prestige_block_frame(s, f))
        blocks_written += 1

    # Upgrade E5 annihilation blocks & coil to 16-frame animated too (preserving existing hand-drawn E5 ingot/nugget/plate/dust/gear!)
    save_animated_strip(
        ITEM_DIR / "annihilation_alloy_coil.png",
        lambda f: render_prestige_coil_frame(ALLOY_SPECS["annihilation_alloy"], f),
    )
    items_written += 1
    save_animated_strip(
        BLOCK_DIR / "annihilation_alloy_block.png",
        lambda f: render_prestige_block_frame(ALLOY_SPECS["annihilation_alloy"], f),
    )
    save_animated_strip(
        BLOCK_DIR / "annihilation_block.png",
        lambda f: render_prestige_block_frame(ALLOY_SPECS["annihilation"], f),
    )
    blocks_written += 2

    print(f"[PRESTIGE-ALLOYS] Generated {items_written} animated item strips + {blocks_written} animated block strips (16 frames each + .mcmeta).")
    return items_written, blocks_written


if __name__ == "__main__":
    generate_all_prestige_alloys()
