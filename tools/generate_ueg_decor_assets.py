#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Generates ALL assets for the 136 UEG Sci-Fi Architecture & 3D Interior Blocks (v5.7):
  - High-craft 16x16 procedural pixel textures (+ 4 animated 16x64 .mcmeta strips)
  - Custom multi-element 3D JSON block models (60+ distinct sci-fi furniture & exhibit silhouettes)
  - Full MC 1.21.1 blockstates (facing, axis, stairs, slab, wall, cube)
  - Item models, block loot tables, pickaxe mineable tag
  - Survival stonecutting & crafting recipes
  - Bilingual zh_cn.json & en_us.json translations & tooltips
"""
from __future__ import annotations

import json
import math
import pathlib
import random
from PIL import Image, ImageDraw

from ueg_decor_catalog import UEG_DECOR_CATALOG

ROOT = pathlib.Path(__file__).resolve().parents[1]
RES_ASSETS = ROOT / "src" / "main" / "resources" / "assets" / "annihilation"
RES_DATA = ROOT / "src" / "main" / "resources" / "data" / "annihilation"
GEN_ASSETS = ROOT / "src" / "main" / "generated" / "assets" / "annihilation"
GEN_DATA = ROOT / "src" / "main" / "generated" / "data"

TEX_DIR = RES_ASSETS / "textures" / "block"
BS_DIR = RES_ASSETS / "blockstates"
BMOD_DIR = RES_ASSETS / "models" / "block"
IMOD_DIR = RES_ASSETS / "models" / "item"
LOOT_DIR = RES_DATA / "loot_table" / "blocks"
REC_DIR = RES_DATA / "recipe" / "ueg_decor"

for d in (TEX_DIR, BS_DIR, BMOD_DIR, IMOD_DIR, LOOT_DIR, REC_DIR):
    d.mkdir(parents=True, exist_ok=True)


def clamp(v: int) -> int:
    return max(0, min(255, int(v)))


def shade(rgb: tuple[int, int, int], delta: int, a: int = 255) -> tuple[int, int, int, int]:
    return (clamp(rgb[0] + delta), clamp(rgb[1] + delta), clamp(rgb[2] + delta), a)


def write_json(path: pathlib.Path, obj: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


# ---------------------------------------------------------------------------
# 1. Procedural 16x16 Sci-Fi Pixel Texture Synthesizer
# ---------------------------------------------------------------------------

def make_panel_tex(base: tuple[int, int, int], seam: int = -18, hi: int = 16,
                   rivets: bool = True, accent: tuple[int, int, int] | None = None,
                   seed: int = 1) -> Image.Image:
    rng = random.Random(seed)
    im = Image.new("RGBA", (16, 16), shade(base, 0))
    px = im.load()
    for y in range(16):
        for x in range(16):
            n = rng.randint(-5, 5)
            d = n
            if x == 0 or y == 0:
                d = hi
            elif x == 15 or y == 15:
                d = seam
            elif x == 1 or y == 1:
                d = hi // 2
            elif x == 14 or y == 14:
                d = seam // 2
            px[x, y] = shade(base, d)
    if rivets:
        for rx, ry in ((2, 2), (13, 2), (2, 13), (13, 13)):
            px[rx, ry] = shade(base, seam - 10)
            px[min(15, rx + 1), ry] = shade(base, hi)
    if accent is not None:
        for x in range(3, 13):
            px[x, 7] = (*accent, 255)
            px[x, 8] = shade(accent, -25)
    return im


def make_pillar_tex(base: tuple[int, int, int], fluted: bool = False,
                    accent: tuple[int, int, int] | None = None, seed: int = 2) -> tuple[Image.Image, Image.Image]:
    rng = random.Random(seed)
    side = Image.new("RGBA", (16, 16), shade(base, 0))
    sp = side.load()
    for y in range(16):
        for x in range(16):
            n = rng.randint(-4, 4)
            if fluted:
                rib = 14 if (x % 4 == 1) else (-16 if (x % 4 == 0) else 0)
            else:
                rib = 14 if x in (1, 6, 9, 14) else (-16 if x in (0, 7, 8, 15) else 0)
            band = -14 if y in (0, 15) else (10 if y in (1, 14) else 0)
            sp[x, y] = shade(base, rib + band + n)
    if accent:
        for y in range(2, 14):
            sp[7, y] = (*accent, 255)
            sp[8, y] = shade(accent, -20)
    end = make_panel_tex(base, seam=-20, hi=18, rivets=True, seed=seed + 99)
    ep = end.load()
    for i in range(4, 12):
        ep[i, 4] = ep[i, 11] = ep[4, i] = ep[11, i] = shade(base, -24)
    return side, end


def make_glass_tex(frame: tuple[int, int, int], tint: tuple[int, int, int], alpha: int = 92,
                   grid: bool = False, mullion: bool = False, frosted: bool = False) -> Image.Image:
    im = Image.new("RGBA", (16, 16), (*tint, alpha))
    px = im.load()
    rng = random.Random(hash((frame, tint, alpha, grid, mullion, frosted)))
    for y in range(16):
        for x in range(16):
            if frosted:
                px[x, y] = (*shade(tint, rng.randint(-8, 8))[:3], min(210, alpha + rng.randint(-12, 12)))
            elif (x + y) in (5, 6, 19) and 2 <= x <= 13 and 2 <= y <= 13:
                px[x, y] = (235, 250, 255, min(200, alpha + 55))
            if x in (0, 15) or y in (0, 15):
                px[x, y] = (*frame, 255)
            elif grid and (x in (7, 8) or y in (7, 8)):
                px[x, y] = (*shade(frame, 16)[:3], 235)
            elif mullion and x in (7, 8):
                px[x, y] = (*shade(frame, 18)[:3], 255)
    return im


def make_light_strip_tex(frame: tuple[int, int, int], glow: tuple[int, int, int]) -> Image.Image:
    im = make_panel_tex(frame, rivets=False, seed=7)
    px = im.load()
    for y in range(5, 11):
        for x in range(1, 15):
            if y in (6, 7, 8, 9):
                px[x, y] = shade(glow, 22 if y in (7, 8) else 0)
            else:
                px[x, y] = shade(glow, -40)
    return im


def make_animated_strip(frames: list[Image.Image], path: pathlib.Path, frametime: int = 3) -> None:
    strip = Image.new("RGBA", (16, 16 * len(frames)), (0, 0, 0, 0))
    for i, fr in enumerate(frames):
        strip.paste(fr, (0, i * 16))
    strip.save(path)
    write_json(path.with_name(path.name + ".mcmeta"), {"animation": {"frametime": frametime, "interpolate": True}})


ELEMENT_GLYPHS: dict[str, tuple[tuple[int, int, int], list[str]]] = {
    "pyro": ((255, 108, 44), [
        "....x...", "...xx...", "..xxxx..", "..x..x..",
        ".xx..xx.", ".x.xx.x.", "..xxxx..", "...xx...",
    ]),
    "cryo": ((112, 232, 255), [
        "...xx...", "x..xx..x", ".x.xx.x.", "..xxxx..",
        "..xxxx..", ".x.xx.x.", "x..xx..x", "...xx...",
    ]),
    "hydro": ((58, 156, 255), [
        "...xx...", "...xx...", "..xxxx..", ".xxxxxx.",
        ".xx..xx.", ".xxxxxx.", "..xxxx..", "...xx...",
    ]),
    "electro": ((204, 118, 255), [
        "....xxx.", "...xxx..", "..xxx...", ".xxxxxx.",
        "...xxx..", "..xxx...", ".xxx....", ".xx.....",
    ]),
    "anemo": ((86, 240, 196), [
        "..xxxxx.", ".xx...x.", "....xx..", ".xxxxxx.",
        "xx......", ".xxxxxx.", ".....xx.", "..xxxx..",
    ]),
    "geo": ((242, 192, 74), [
        "..xxxx..", ".xxxxxx.", "xxx..xxx", "xx.xx.xx",
        "xx.xx.xx", "xxx..xxx", ".xxxxxx.", "..xxxx..",
    ]),
    "dendro": ((118, 226, 72), [
        "....xxx.", "..xxxxx.", ".xxx.xx.", ".xx.xxx.",
        "..xxxx..", "...xx...", "..xx....", ".xx.....",
    ]),
    "optico": ((255, 246, 178), [
        "...xx...", "x..xx..x", "..xxxx..", "xxxxxxxx",
        "xxxxxxxx", "..xxxx..", "x..xx..x", "...xx...",
    ]),
    "birtho": ((86, 248, 138), [
        "..xxxx..", ".xx..xx.", "xx.xx.xx", "xx.xx.xx",
        ".xx..xx.", "...xx...", "..xxxx..", "...xx...",
    ]),
    "deatho": ((166, 128, 198), [
        "..xxxx..", ".xxxxxx.", "xx.xx.xx", "xxxxxxxx",
        ".xxxxxx.", "..x.x.x.", "..x.x.x.", "........",
    ]),
    "voido": ((178, 76, 255), [
        "..xxxx..", ".xx..xx.", "xx.xx.xx", "x.x..x.x",
        "x.x..x.x", "xx.xx.xx", ".xx..xx.", "..xxxx..",
    ]),
}


def make_emblem_tex(el_key: str) -> Image.Image:
    glow, pattern = ELEMENT_GLYPHS[el_key]
    im = make_panel_tex((34, 40, 54), seam=-16, hi=14, rivets=True, seed=hash(el_key) & 0xFFFF)
    px = im.load()
    # Octagonal luminous ring
    for i in range(3, 13):
        px[i, 2] = px[i, 13] = px[2, i] = px[13, i] = shade(glow, -45)
    for gy, row in enumerate(pattern):
        for gx, ch in enumerate(row):
            if ch == "x":
                px[4 + gx, 4 + gy] = (*glow, 255)
    return im


def generate_shared_and_block_textures() -> None:
    """Create shared core palette textures + bespoke per-block textures."""
    # Core palette helper textures referenced by 3D models
    shared = {
        "ueg_mat_dark": make_panel_tex((36, 44, 58), seed=10),
        "ueg_mat_steel": make_panel_tex((116, 130, 148), seed=11),
        "ueg_mat_white": make_panel_tex((228, 234, 240), seam=-14, hi=12, rivets=False, seed=12),
        "ueg_mat_copper": make_panel_tex((196, 118, 70), seed=13),
        "ueg_mat_gold": make_panel_tex((234, 186, 72), seed=14),
        "ueg_mat_oxidized": make_panel_tex((74, 156, 140), seed=15),
        "ueg_mat_obsidian": make_panel_tex((28, 24, 42), seed=16),
        "ueg_mat_cyan_glow": make_panel_tex((84, 236, 255), seam=-20, hi=18, rivets=False, seed=17),
        "ueg_mat_amber_glow": make_panel_tex((255, 198, 88), seam=-20, hi=18, rivets=False, seed=18),
        "ueg_mat_violet_glow": make_panel_tex((182, 102, 255), seam=-20, hi=18, rivets=False, seed=19),
        "ueg_mat_emerald_glow": make_panel_tex((88, 242, 152), seam=-20, hi=18, rivets=False, seed=20),
        "ueg_mat_red_glow": make_panel_tex((246, 68, 64), seam=-20, hi=18, rivets=False, seed=21),
        "ueg_mat_glass_cyan": make_glass_tex((68, 128, 156), (92, 224, 246), alpha=110),
        "ueg_mat_glass_violet": make_glass_tex((92, 62, 144), (168, 106, 248), alpha=120),
        "ueg_mat_glass_clear": make_glass_tex((122, 154, 174), (186, 228, 242), alpha=86),
        "ueg_mat_leaf": make_panel_tex((66, 168, 86), seam=-22, hi=18, rivets=False, seed=22),
        "ueg_mat_cushion": make_panel_tex((62, 82, 108), seam=-12, hi=10, rivets=False, seed=23),
    }

    # Screen texture with rich sci-fi data waveforms & HUD bars
    scr = Image.new("RGBA", (16, 16), (16, 30, 48, 255))
    sp = scr.load()
    for x in range(16):
        sp[x, 0] = sp[x, 15] = (46, 62, 82, 255)
        sp[0, x] = sp[15, x] = (46, 62, 82, 255)
    for x in range(2, 14):
        sp[x, 2] = (72, 224, 255, 255)
        if x % 2 == 0:
            sp[x, 4] = (255, 196, 86, 255)
        wy = 8 + int(round(2.5 * math.sin(x * 0.75)))
        sp[x, wy] = (92, 248, 220, 255)
    for x in range(2, 10):
        sp[x, 13] = (176, 114, 255, 255)
    shared["ueg_mat_screen"] = scr

    # Equation whiteboard translucent texture
    wb = Image.new("RGBA", (16, 16), (98, 212, 238, 125))
    wp = wb.load()
    for i in range(16):
        wp[i, 0] = wp[i, 15] = (62, 92, 118, 255)
        wp[0, i] = wp[15, i] = (62, 92, 118, 255)
    for y, xs in ((3, [2, 3, 5, 7, 8, 10, 12]), (6, [2, 4, 5, 6, 9, 11, 13]), (9, [3, 4, 7, 8, 9, 12]), (12, [2, 3, 6, 10, 11, 13])):
        for x in xs:
            wp[x, y] = (228, 252, 255, 240)
    shared["ueg_mat_whiteboard"] = wb

    # Timeline mural panel texture
    tl = Image.new("RGBA", (16, 16), (24, 34, 50, 255))
    tp = tl.load()
    for i in range(16):
        tp[i, 0] = tp[i, 15] = (188, 132, 74, 255)
        tp[0, i] = tp[15, i] = (54, 68, 86, 255)
    for x in range(1, 15):
        tp[x, 8] = (78, 228, 252, 255)
    for nx, col in ((3, (255, 168, 68)), (7, (96, 242, 255)), (11, (192, 112, 255))):
        for dy in (-2, -1, 1, 2):
            tp[nx, 8 + dy] = (*col, 255)
        tp[nx, 8] = (255, 255, 255, 255)
    shared["ueg_mat_timeline"] = tl

    # Archive shelves texture
    ar = make_panel_tex((38, 48, 64), rivets=False, seed=25)
    ap = ar.load()
    for row in (3, 7, 11):
        for x in range(2, 14):
            ap[x, row] = (24, 30, 42, 255)
            ap[x, row + 1] = (72, 206, 242, 255) if (x % 3 == 0) else ((192, 126, 255, 255) if (x % 5 == 0) else (126, 146, 168, 255))
    shared["ueg_mat_archive"] = ar

    for name, img in shared.items():
        img.save(TEX_DIR / f"{name}.png")

    # Animated 4-frame textures
    # 1) ueg_server_rack_front
    sr_frames = []
    for f in range(4):
        im = make_panel_tex((30, 38, 52), rivets=False, seed=30)
        p = im.load()
        for row in (2, 5, 8, 11):
            for x in range(2, 14):
                p[x, row] = (18, 22, 30, 255)
                p[x, row + 1] = (26, 32, 44, 255)
            led_x = 3 + ((row + f * 3) % 9)
            p[led_x, row] = (64, 242, 255, 255)
            p[3 + ((row + f * 2 + 5) % 9), row] = (255, 178, 64, 255)
            p[13, row] = (86, 246, 142, 255) if ((row + f) % 2 == 0) else (245, 74, 68, 255)
        sr_frames.append(im)
    make_animated_strip(sr_frames, TEX_DIR / "ueg_mat_server_front.png", frametime=4)

    # 2) ueg_energy_conduit_block (side animated pulse)
    ec_frames = []
    for f in range(4):
        im = Image.new("RGBA", (16, 16), (34, 44, 60, 255))
        p = im.load()
        for y in range(16):
            pulse = 1.0 - min(abs(((y + f * 4) % 16) - 8) / 5.0, 1.0)
            for x in range(16):
                if x in (0, 1, 14, 15):
                    p[x, y] = shade((44, 56, 72), 10 if x in (1, 14) else -10)
                elif x in (2, 13):
                    p[x, y] = (184, 114, 68, 255)
                else:
                    glow_val = int(120 + 135 * pulse)
                    p[x, y] = (clamp(40 + glow_val // 3), clamp(140 + glow_val // 2), 255, 255)
        ec_frames.append(im)
    make_animated_strip(ec_frames, TEX_DIR / "ueg_energy_conduit_block.png", frametime=2)
    make_panel_tex((46, 62, 82), accent=(72, 226, 255), seed=31).save(TEX_DIR / "ueg_energy_conduit_block_top.png")

    # 3) ueg_hologram_barrier (animated scanline forcefield)
    hb_frames = []
    for f in range(4):
        im = Image.new("RGBA", (16, 16), (48, 218, 248, 72))
        p = im.load()
        for y in range(16):
            scan = (y + f * 4) % 8 == 0
            for x in range(16):
                if x in (0, 15) or y in (0, 15):
                    p[x, y] = (62, 224, 255, 220)
                elif scan:
                    p[x, y] = (168, 248, 255, 195)
                elif (x + y) % 4 == 0:
                    p[x, y] = (76, 232, 255, 115)
        hb_frames.append(im)
    make_animated_strip(hb_frames, TEX_DIR / "ueg_hologram_barrier.png", frametime=3)

    # 4) ueg_plasma_pylon_core (violet-cyan animated plasma)
    pp_frames = []
    for f in range(4):
        im = Image.new("RGBA", (16, 16), (34, 24, 54, 255))
        p = im.load()
        for y in range(16):
            wave = 0.5 + 0.5 * math.sin((y + f * 4) * math.pi / 8.0)
            for x in range(16):
                if x in (0, 1, 14, 15):
                    p[x, y] = (32, 26, 48, 255)
                elif x in (2, 13):
                    p[x, y] = (196, 124, 72, 255)
                else:
                    dist = abs(x - 7.5) / 5.5
                    core = max(0.0, 1.0 - dist)
                    r = clamp(120 + 135 * core * wave)
                    g = clamp(64 + 140 * core)
                    b = 255
                    p[x, y] = (r, g, b, 255)
        pp_frames.append(im)
    make_animated_strip(pp_frames, TEX_DIR / "ueg_plasma_pylon_core.png", frametime=2)
    make_panel_tex((32, 26, 48), accent=(186, 98, 255), seed=32).save(TEX_DIR / "ueg_plasma_pylon_core_top.png")

    # Block-specific cube / pillar / glass textures
    # Family A
    make_panel_tex((44, 52, 66), seed=101).save(TEX_DIR / "ueg_titanium_plating.png")
    s, e = make_pillar_tex((52, 62, 78), fluted=False, accent=(74, 198, 224), seed=102)
    s.save(TEX_DIR / "ueg_titanium_ribbed.png")
    e.save(TEX_DIR / "ueg_titanium_ribbed_top.png")
    make_panel_tex((232, 238, 244), seam=-12, hi=10, rivets=False, seed=103).save(TEX_DIR / "ueg_ceramic_wall.png")
    cp = make_panel_tex((220, 230, 238), seam=-16, hi=12, rivets=False, seed=104)
    cpp = cp.load()
    for i in range(16):
        cpp[i, 8] = (138, 178, 198, 255)
        cpp[8, i] = (168, 186, 198, 255)
    cp.save(TEX_DIR / "ueg_ceramic_panel.png")
    make_panel_tex((196, 118, 72), seam=-24, hi=22, rivets=True, seed=105).save(TEX_DIR / "ueg_copper_cladding.png")
    make_panel_tex((28, 24, 42), seam=-14, hi=16, rivets=True, accent=(126, 78, 188), seed=107).save(TEX_DIR / "ueg_obsidian_hull.png")

    # Hazard stripe
    hz = Image.new("RGBA", (16, 16), (34, 38, 46, 255))
    hp = hz.load()
    for y in range(16):
        for x in range(16):
            if ((x + y) // 4) % 2 == 0:
                hp[x, y] = (232, 184, 38, 255)
            if y in (0, 15):
                hp[x, y] = (46, 52, 62, 255)
    hz.save(TEX_DIR / "ueg_hazard_stripe.png")

    # Vent grate (cutout slots)
    vg = make_panel_tex((56, 66, 80), rivets=True, seed=109)
    vp = vg.load()
    for y in (3, 6, 9, 12):
        for x in range(3, 13):
            vp[x, y] = (0, 0, 0, 0)
            vp[x, y + 1] = (28, 34, 44, 255)
    vg.save(TEX_DIR / "ueg_vent_grate.png")

    # Floor tiles
    fd = make_panel_tex((38, 46, 58), rivets=False, seed=110)
    fdp = fd.load()
    for y in range(2, 14, 4):
        for x in range(2, 14, 4):
            fdp[x, y] = (54, 66, 82, 255)
    fd.save(TEX_DIR / "ueg_floor_tile_dark.png")

    fl = make_panel_tex((224, 232, 238), seam=-14, hi=10, rivets=False, seed=111)
    flp = fl.load()
    for i in range(2, 14):
        flp[i, 2] = flp[i, 13] = flp[2, i] = flp[13, i] = (146, 192, 206, 255)
    fl.save(TEX_DIR / "ueg_floor_tile_light.png")

    # Catwalk grate (cutout diamond mesh)
    cw = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    cwp = cw.load()
    for y in range(16):
        for x in range(16):
            if x in (0, 1, 14, 15) or y in (0, 1, 14, 15):
                cwp[x, y] = (72, 86, 102, 255)
            elif (x + y) % 4 == 0 or (x - y) % 4 == 0:
                cwp[x, y] = (112, 130, 148, 255)
    cw.save(TEX_DIR / "ueg_catwalk_grate.png")

    # Hex panel
    hx = make_panel_tex((44, 54, 70), rivets=False, seed=123)
    hxp = hx.load()
    for y in range(16):
        for x in range(16):
            if (x % 6 == 0 and y % 4 in (1, 2)) or (y % 4 == 0 and (x + (y // 4) * 3) % 6 in (1, 2, 3)):
                hxp[x, y] = (68, 86, 108, 255)
    hx.save(TEX_DIR / "ueg_titanium_hex_panel.png")

    # Fluted ceramic pillar
    s, e = make_pillar_tex((234, 238, 244), fluted=True, seed=124)
    s.save(TEX_DIR / "ueg_ceramic_fluted_pillar.png")
    e.save(TEX_DIR / "ueg_ceramic_fluted_pillar_top.png")

    # Copper riveted trim
    ct = make_panel_tex((184, 108, 66), rivets=True, seed=125)
    ctp = ct.load()
    for x in range(16):
        ctp[x, 0] = ctp[x, 1] = ctp[x, 14] = ctp[x, 15] = (44, 52, 66, 255)
        ctp[x, 7] = (232, 164, 96, 255)
    ct.save(TEX_DIR / "ueg_copper_riveted_trim.png")

    # Acoustic baffle
    ab = make_panel_tex((136, 148, 162), rivets=False, seed=126)
    abp = ab.load()
    for y in range(2, 14, 2):
        for x in range(2, 14, 2):
            abp[x, y] = (86, 98, 114, 255)
    ab.save(TEX_DIR / "ueg_acoustic_baffle.png")

    # Reinforced deck
    rd = make_panel_tex((52, 58, 68), rivets=True, seed=127)
    rdp = rd.load()
    for y in range(3, 13, 3):
        for x in range(3, 13, 3):
            rdp[x, y] = (84, 92, 106, 255)
            rdp[x + 1, y + 1] = (34, 38, 46, 255)
    rd.save(TEX_DIR / "ueg_reinforced_deck.png")

    # Cable floor duct
    cd = make_panel_tex((34, 46, 62), rivets=False, seed=128)
    cdp = cd.load()
    for y in range(1, 15):
        cdp[4, y] = (72, 224, 255, 255)
        cdp[7, y] = (255, 168, 68, 255)
        cdp[11, y] = (176, 106, 255, 255)
        for x in range(2, 14):
            if y % 4 == 0:
                cdp[x, y] = (146, 186, 206, 255)
    cd.save(TEX_DIR / "ueg_cable_floor_duct.png")

    # Oxidized copper pillar
    s, e = make_pillar_tex((76, 158, 142), fluted=False, accent=(198, 126, 74), seed=129)
    s.save(TEX_DIR / "ueg_oxidized_copper_pillar.png")
    e.save(TEX_DIR / "ueg_oxidized_copper_pillar_top.png")

    # Basalt structural shoe
    make_panel_tex((36, 38, 46), seam=-16, hi=14, rivets=True, seed=132).save(TEX_DIR / "ueg_basalt_structural_shoe.png")

    # Ceiling coffer tile
    cc = make_panel_tex((196, 206, 218), seam=-22, hi=14, rivets=False, seed=133)
    ccp = cc.load()
    for y in range(3, 13):
        for x in range(3, 13):
            ccp[x, y] = (144, 156, 170, 255) if (x in (3, 12) or y in (3, 12)) else (172, 184, 198, 255)
    cc.save(TEX_DIR / "ueg_ceiling_coffer_tile.png")

    # Floor grate drain
    fg = make_panel_tex((68, 78, 90), rivets=True, seed=137)
    fgp = fg.load()
    for x in range(3, 13, 2):
        for y in range(3, 13):
            fgp[x, y] = (0, 0, 0, 0)
    fg.save(TEX_DIR / "ueg_floor_grate_drain.png")

    # Walkway arrow tile (pointing NORTH = up on top face)
    wa = make_panel_tex((40, 50, 64), rivets=False, seed=138)
    wap = wa.load()
    for step in range(5):
        for dx in (-step, step):
            wap[7 + dx, 4 + step] = (86, 242, 255, 255)
            wap[8 + dx, 4 + step] = (86, 242, 255, 255)
            if 4 + step + 4 < 15:
                wap[7 + dx, 8 + step] = (52, 196, 232, 255)
                wap[8 + dx, 8 + step] = (52, 196, 232, 255)
    wa.save(TEX_DIR / "ueg_walkway_arrow_tile.png")

    # Family B: Glass & Lights
    make_glass_tex((64, 82, 102), (146, 214, 234), alpha=78).save(TEX_DIR / "ueg_armored_glass.png")
    make_glass_tex((78, 52, 128), (156, 102, 242), alpha=108, grid=True).save(TEX_DIR / "ueg_aether_stained_glass.png")
    make_glass_tex((72, 144, 134), (158, 228, 240), alpha=86, grid=True).save(TEX_DIR / "ueg_skylight_grid.png")
    make_glass_tex((112, 128, 146), (176, 214, 232), alpha=94, mullion=True).save(TEX_DIR / "ueg_curtain_wall_mullion.png")
    make_glass_tex((144, 166, 182), (208, 224, 234), alpha=168, frosted=True).save(TEX_DIR / "ueg_frosted_lab_glass.png")

    make_light_strip_tex((42, 52, 66), (82, 238, 255)).save(TEX_DIR / "ueg_light_strip_cyan.png")
    make_light_strip_tex((54, 46, 40), (255, 202, 92)).save(TEX_DIR / "ueg_light_strip_amber.png")
    make_light_strip_tex((34, 26, 52), (192, 108, 255)).save(TEX_DIR / "ueg_light_strip_violet.png")
    make_light_strip_tex((34, 54, 48), (92, 244, 164)).save(TEX_DIR / "ueg_light_strip_emerald.png")

    gl = make_panel_tex((42, 50, 64), rivets=False, seed=148)
    glp = gl.load()
    for y in range(6, 10):
        for x in range(2, 14):
            glp[x, y] = (112, 242, 255, 255)
    gl.save(TEX_DIR / "ueg_floor_guide_light.png")

    # Family C: 11 Element Medallions
    for el_key in ELEMENT_GLYPHS:
        make_emblem_tex(el_key).save(TEX_DIR / f"ueg_emblem_{el_key}.png")

    # Cargo crate, Bulkhead door frame, Vault blast door, Hourglass emblem, Hangar pad
    cr = make_panel_tex((78, 92, 108), rivets=True, seed=200)
    crp = cr.load()
    for i in range(3, 13):
        crp[i, 3] = crp[i, 12] = crp[3, i] = crp[12, i] = (44, 52, 64, 255)
    for x in range(5, 11):
        crp[x, 7] = (234, 176, 48, 255)
    cr.save(TEX_DIR / "ueg_cargo_crate_ueg.png")

    bf = make_panel_tex((48, 58, 74), rivets=True, seed=201)
    bfp = bf.load()
    for i in range(16):
        bfp[i, 2] = bfp[i, 13] = (216, 168, 42, 255) if (i % 3 != 0) else (32, 38, 48, 255)
    bf.save(TEX_DIR / "ueg_bulkhead_door_frame.png")

    vd = make_panel_tex((54, 64, 78), rivets=True, seed=202)
    vdp = vd.load()
    for y in range(16):
        for x in range(16):
            d = math.hypot(x - 7.5, y - 7.5)
            if 4.0 <= d <= 5.6:
                vdp[x, y] = (176, 190, 204, 255)
            elif d <= 1.8:
                vdp[x, y] = (232, 178, 62, 255)
            elif (abs(x - 7.5) < 1.0 or abs(y - 7.5) < 1.0) and d < 5.0:
                vdp[x, y] = (132, 146, 162, 255)
    vd.save(TEX_DIR / "ueg_vault_blast_door.png")

    hg = make_panel_tex((34, 30, 48), rivets=True, seed=203)
    hgp = hg.load()
    for y in range(3, 13):
        span = abs(y - 7.5)
        w = max(1, int(round(span * 0.95)))
        for x in range(8 - w, 8 + w):
            hgp[x, y] = (242, 194, 78, 255) if (y in (3, 12) or abs(x - 7.5) >= w - 1) else (102, 232, 255, 255)
    hg.save(TEX_DIR / "ueg_hourglass_emblem_tile.png")

    hp = make_panel_tex((48, 54, 66), rivets=False, seed=204)
    hpp = hp.load()
    for y in range(2, 14):
        hpp[3, y] = hpp[4, y] = hpp[11, y] = hpp[12, y] = (242, 204, 62, 255)
    for x in range(4, 12):
        hpp[x, 7] = hpp[x, 8] = (242, 204, 62, 255)
    hp.save(TEX_DIR / "ueg_hangar_beacon_pad.png")


# ---------------------------------------------------------------------------
# 2. Custom Multi-Element 3D JSON Voxel Block Model Builder
# ---------------------------------------------------------------------------

def box(x0: float, y0: float, z0: float, x1: float, y1: float, z1: float,
        tex: str, rot: dict | None = None, face_override: dict[str, str] | None = None) -> dict:
    faces = {}
    for f in ("north", "south", "east", "west", "up", "down"):
        t = (face_override or {}).get(f, tex)
        faces[f] = {"texture": f"#{t}"}
    el = {"from": [x0, y0, z0], "to": [x1, y1, z1], "faces": faces}
    if rot:
        el["rotation"] = rot
    return el


def build_3d_model(style: str) -> dict:
    """Return a rich Minecraft 1.21.1 block model JSON with custom multi-part 3D elements."""
    T = {
        "dark": "annihilation:block/ueg_mat_dark",
        "steel": "annihilation:block/ueg_mat_steel",
        "white": "annihilation:block/ueg_mat_white",
        "copper": "annihilation:block/ueg_mat_copper",
        "gold": "annihilation:block/ueg_mat_gold",
        "ox": "annihilation:block/ueg_mat_oxidized",
        "obs": "annihilation:block/ueg_mat_obsidian",
        "cyan": "annihilation:block/ueg_mat_cyan_glow",
        "amber": "annihilation:block/ueg_mat_amber_glow",
        "violet": "annihilation:block/ueg_mat_violet_glow",
        "emerald": "annihilation:block/ueg_mat_emerald_glow",
        "red": "annihilation:block/ueg_mat_red_glow",
        "gcyan": "annihilation:block/ueg_mat_glass_cyan",
        "gviolet": "annihilation:block/ueg_mat_glass_violet",
        "gclear": "annihilation:block/ueg_mat_glass_clear",
        "screen": "annihilation:block/ueg_mat_screen",
        "server": "annihilation:block/ueg_mat_server_front",
        "wb": "annihilation:block/ueg_mat_whiteboard",
        "tl": "annihilation:block/ueg_mat_timeline",
        "arch": "annihilation:block/ueg_mat_archive",
        "leaf": "annihilation:block/ueg_mat_leaf",
        "cushion": "annihilation:block/ueg_mat_cushion",
        "arrow": "annihilation:block/ueg_walkway_arrow_tile",
    }

    def m(elements: list[dict], particle: str = "dark") -> dict:
        used = {particle}
        for el in elements:
            for fd in el["faces"].values():
                used.add(fd["texture"][1:])
        tex_map = {"particle": T[particle]}
        for k in sorted(used):
            tex_map[k] = T[k]
        return {"parent": "minecraft:block/block", "textures": tex_map, "elements": elements}

    if style == "oxidized_truss":
        els = [
            box(0, 0, 0, 2, 16, 2, "ox"), box(14, 0, 0, 16, 16, 2, "ox"),
            box(0, 0, 14, 2, 16, 16, "ox"), box(14, 0, 14, 16, 16, 16, "ox"),
            box(2, 0, 0, 14, 2, 2, "ox"), box(2, 14, 0, 14, 16, 2, "ox"),
            box(2, 0, 14, 14, 2, 16, "ox"), box(2, 14, 14, 14, 16, 16, "ox"),
            box(0, 0, 2, 2, 2, 14, "ox"), box(14, 0, 2, 16, 2, 14, "ox"),
            box(0, 14, 2, 2, 16, 14, "ox"), box(14, 14, 2, 16, 16, 14, "ox"),
            box(7, 1, 7, 9, 15, 9, "copper", {"origin": [8, 8, 8], "axis": "z", "angle": 45}),
            box(7, 1, 7, 9, 15, 9, "copper", {"origin": [8, 8, 8], "axis": "x", "angle": -45}),
        ]
        return m(els, "ox")

    if style == "ceiling_tray":
        return m([
            box(0, 13, 2, 16, 14, 14, "dark"),
            box(0, 13, 2, 16, 16, 3, "steel"),
            box(0, 13, 13, 16, 16, 14, "steel"),
            box(0, 14, 5, 16, 15, 6, "cyan"),
            box(0, 14, 9, 16, 15, 11, "copper"),
        ], "steel")

    if style == "wall_pipe_copper":
        return m([
            box(0, 4, 12, 16, 7, 15, "copper"),
            box(0, 9, 12, 16, 12, 15, "copper"),
            box(3, 3, 11.5, 5, 13, 16, "dark"),
            box(11, 3, 11.5, 13, 13, 16, "dark"),
        ], "copper")

    if style == "wall_pipe_coolant":
        return m([
            box(0, 5, 12, 16, 11, 15, "gcyan"),
            box(0, 6.5, 13, 16, 9.5, 14.5, "cyan"),
            box(2, 4, 11.5, 4, 12, 16, "steel"),
            box(12, 4, 11.5, 14, 12, 16, "steel"),
        ], "cyan")

    if style == "walkway_arrow":
        return m([box(0, 0, 0, 16, 16, 16, "dark", face_override={"up": "arrow"})], "arrow")

    if style == "stair_handrail":
        return m([
            box(1, 0, 13, 3, 14, 15, "dark"),
            box(13, 0, 13, 15, 14, 15, "dark"),
            box(0, 13, 12.5, 16, 15, 15.5, "steel"),
            box(0, 7, 13.5, 16, 8.5, 14.5, "cyan"),
        ], "steel")

    if style == "ceiling_lamp":
        return m([
            box(2, 14, 2, 14, 16, 14, "dark"),
            box(3, 12.5, 3, 13, 14, 13, "cyan"),
            box(5, 12, 5, 11, 13, 11, "white"),
        ], "cyan")

    if style == "neon_tube":
        return m([
            box(6.5, 0, 6.5, 9.5, 2, 9.5, "dark"),
            box(6.5, 14, 6.5, 9.5, 16, 9.5, "dark"),
            box(7, 2, 7, 9, 14, 9, "cyan"),
        ], "cyan")

    if style == "wall_sconce":
        return m([
            box(6, 4, 14, 10, 12, 16, "dark"),
            box(5, 10, 12, 11, 13, 15, "cyan"),
            box(5, 3, 12, 11, 6, 15, "amber"),
        ], "cyan")

    if style == "spot_floodlight":
        return m([
            box(5, 14, 5, 11, 16, 11, "dark"),
            box(7, 12, 7, 9, 14, 9, "steel"),
            box(4, 9, 4, 12, 13, 12, "dark", {"origin": [8, 12, 8], "axis": "x", "angle": 22.5}),
            box(5, 8.5, 5, 11, 10, 11, "amber", {"origin": [8, 12, 8], "axis": "x", "angle": 22.5}),
        ], "amber")

    if style == "beacon_bollard":
        return m([
            box(5, 0, 5, 11, 2, 11, "dark"),
            box(6, 2, 6, 10, 9, 10, "steel"),
            box(5.5, 9, 5.5, 10.5, 12, 10.5, "cyan"),
            box(5.5, 12, 5.5, 10.5, 13, 10.5, "dark"),
        ], "cyan")

    if style == "console_desk":
        return m([
            box(1, 0, 2, 3, 10, 14, "dark"),
            box(13, 0, 2, 15, 10, 14, "dark"),
            box(0, 9, 1, 16, 11, 15, "steel"),
            box(2, 11, 3, 14, 11.8, 7, "dark"),
            box(1, 11, 9, 15, 16, 11, "dark", {"origin": [8, 11, 10], "axis": "x", "angle": -22.5}, face_override={"north": "screen"}),
            box(2, 11.5, 8.6, 14, 15.5, 9.2, "screen", {"origin": [8, 11, 10], "axis": "x", "angle": -22.5}),
        ], "screen")

    if style == "server_rack":
        return m([
            box(1, 0, 1, 15, 16, 15, "dark", face_override={"north": "server"}),
            box(2, 15, 2, 14, 16, 14, "steel"),
            box(1, 0, 1, 2, 16, 2, "cyan"),
            box(14, 0, 1, 15, 16, 2, "cyan"),
        ], "server")

    if style == "lab_bench":
        return m([
            box(1, 0, 2, 3, 10, 14, "dark"),
            box(13, 0, 2, 15, 10, 14, "dark"),
            box(3, 2, 3, 13, 3, 13, "steel"),
            box(0, 10, 1, 16, 12, 15, "white"),
            box(2, 12, 9, 4, 15, 11, "gcyan"),
            box(5, 12, 10, 7, 14.5, 12, "amber"),
            box(10, 12, 9, 14, 15, 13, "steel"),
        ], "white")

    if style == "fume_hood":
        return m([
            box(0, 0, 1, 16, 8, 15, "white"),
            box(0, 8, 12, 16, 16, 15, "dark"),
            box(0, 8, 1, 2, 16, 12, "steel"),
            box(14, 8, 1, 16, 16, 12, "steel"),
            box(0, 14, 1, 16, 16, 12, "steel"),
            box(2, 13.2, 4, 14, 14, 11, "cyan"),
            box(2, 9, 1.5, 14, 14, 2.5, "gclear"),
        ], "gclear")

    if style == "microscope":
        return m([
            box(1, 0, 1, 15, 9, 15, "steel"),
            box(0, 9, 1, 16, 10.5, 15, "white"),
            box(5, 10.5, 5, 11, 11.5, 11, "dark"),
            box(7, 11.5, 8, 9, 15, 10, "steel"),
            box(7, 12, 5.5, 9, 15.5, 7.5, "cyan", {"origin": [8, 13, 7], "axis": "x", "angle": 22.5}),
            box(11, 10.5, 7, 15, 15, 9, "dark", face_override={"north": "screen"}),
        ], "steel")

    if style == "centrifuge_rack":
        return m([
            box(1, 0, 2, 15, 9, 14, "dark"),
            box(0, 9, 1, 16, 10.5, 15, "white"),
            box(2, 10.5, 6, 14, 11.5, 10, "steel"),
            box(3, 11.5, 7, 4.5, 15, 8.5, "cyan"),
            box(6, 11.5, 7, 7.5, 15, 8.5, "emerald"),
            box(9, 11.5, 7, 10.5, 15, 8.5, "amber"),
            box(12, 11.5, 7, 13.5, 15, 8.5, "violet"),
        ], "cyan")

    if style == "cryo_lower":
        return m([
            box(1, 0, 1, 15, 4, 15, "dark"),
            box(2, 4, 11, 14, 16, 15, "steel"),
            box(1, 4, 2, 3, 16, 14, "dark"),
            box(13, 4, 2, 15, 16, 14, "dark"),
            box(3, 4, 2, 13, 16, 4, "gcyan"),
            box(5, 4, 6, 11, 16, 10, "cyan"),
        ], "gcyan")

    if style == "cryo_upper":
        return m([
            box(1, 12, 1, 15, 16, 15, "dark"),
            box(2, 0, 11, 14, 12, 15, "steel"),
            box(1, 0, 2, 3, 12, 14, "dark"),
            box(13, 0, 2, 15, 12, 14, "dark"),
            box(3, 0, 2, 13, 12, 4, "gcyan"),
            box(4, 11, 4, 12, 12.5, 11, "cyan"),
        ], "gcyan")

    if style == "archive_shelf":
        return m([
            box(0, 0, 1, 16, 16, 15, "dark", face_override={"north": "arch"}),
            box(0, 0, 0.5, 1.5, 16, 2, "steel"),
            box(14.5, 0, 0.5, 16, 16, 2, "steel"),
        ], "arch")

    if style == "wall_monitor":
        return m([
            box(0, 2, 14, 16, 15, 16, "dark"),
            box(1, 3, 13.5, 15, 14, 14.5, "screen"),
        ], "screen")

    if style == "radar_dish":
        return m([
            box(4, 0, 4, 12, 3, 12, "dark"),
            box(6.5, 3, 6.5, 9.5, 10, 9.5, "steel"),
            box(2, 9, 4, 14, 15, 12, "white", {"origin": [8, 10, 8], "axis": "x", "angle": -22.5}),
            box(7.2, 11, 2, 8.8, 14, 8, "cyan", {"origin": [8, 10, 8], "axis": "x", "angle": -22.5}),
        ], "white")

    if style == "cooling_manifold":
        return m([
            box(1, 0, 1, 15, 3, 15, "dark"),
            box(1, 13, 1, 15, 16, 15, "dark"),
            box(2, 3, 2, 6, 13, 6, "copper"),
            box(10, 3, 2, 14, 13, 6, "copper"),
            box(2, 3, 10, 6, 13, 14, "copper"),
            box(10, 3, 10, 14, 13, 14, "copper"),
            box(6, 7, 6, 10, 9, 10, "ox"),
        ], "copper")

    if style == "spectrometer":
        return m([
            box(1, 0, 1, 15, 9, 15, "dark"),
            box(2, 9, 2, 6, 15, 14, "steel"),
            box(10, 9, 2, 14, 15, 14, "steel"),
            box(6, 11, 7, 10, 12.5, 9, "violet"),
            box(6, 9, 4, 10, 15, 12, "gviolet"),
        ], "violet")

    if style == "glovebox":
        return m([
            box(0, 0, 1, 16, 7, 15, "steel"),
            box(0, 7, 12, 16, 16, 15, "white"),
            box(0, 14, 1, 16, 16, 12, "white"),
            box(0, 7, 1, 2, 14, 12, "white"),
            box(14, 7, 1, 16, 14, 12, "white"),
            box(2, 7, 1.5, 14, 14, 2.5, "gclear"),
            box(4, 9, 1, 6, 11, 2.8, "dark"),
            box(10, 9, 1, 12, 11, 2.8, "dark"),
            box(3, 13.2, 4, 13, 14, 11, "cyan"),
        ], "white")

    if style == "locker":
        return m([
            box(1, 0, 1, 15, 16, 15, "steel"),
            box(2, 1, 0.5, 7.5, 15, 1.5, "white"),
            box(8.5, 1, 0.5, 14, 15, 1.5, "white"),
            box(6, 7, 0.2, 7, 10, 1, "dark"),
            box(9, 7, 0.2, 10, 10, 1, "dark"),
        ], "steel")

    if style == "medbay_bed":
        return m([
            box(3, 0, 2, 13, 4, 14, "dark"),
            box(4, 1, 1, 12, 2.5, 15, "cyan"),
            box(1, 4, 0, 15, 9, 16, "white"),
            box(2, 9, 11, 14, 11, 15, "cushion"),
            box(11, 9, 12, 15, 14, 14, "dark", face_override={"north": "screen"}),
        ], "white")

    if style == "water_cooler":
        return m([
            box(3, 0, 3, 13, 10, 13, "white"),
            box(4, 6, 2.5, 12, 9, 3.5, "dark"),
            box(5, 10, 5, 11, 16, 11, "gcyan"),
            box(6, 10.5, 6, 10, 14.5, 10, "cyan"),
        ], "white")

    if style == "conference_desk":
        return m([
            box(6, 0, 6, 10, 11, 10, "dark"),
            box(0, 11, 0, 16, 12, 16, "steel"),
            box(0.5, 12, 0.5, 15.5, 13, 15.5, "gcyan"),
        ], "gcyan")

    if style == "whiteboard_holo":
        return m([
            box(1, 0, 6.5, 15, 2, 9.5, "dark"),
            box(1, 2, 7, 2.5, 16, 9, "steel"),
            box(13.5, 2, 7, 15, 16, 9, "steel"),
            box(2.5, 3, 7.5, 13.5, 15, 8.5, "wb"),
        ], "wb")

    if style == "turbine_deco":
        return m([
            box(0, 0, 0, 16, 3, 16, "dark"),
            box(2, 3, 0, 14, 14, 16, "copper"),
            box(1, 5, 2, 15, 12, 5, "dark"),
            box(1, 5, 11, 15, 12, 14, "dark"),
            box(6, 6, 5, 10, 11, 11, "cyan"),
        ], "copper")

    if style == "gas_cylinders":
        return m([
            box(1, 0, 2, 15, 2, 14, "dark"),
            box(1, 9, 2, 15, 10.5, 14, "steel"),
            box(2, 2, 5, 5.5, 15, 11, "cyan"),
            box(6.2, 2, 5, 9.8, 15, 11, "emerald"),
            box(10.5, 2, 5, 14, 15, 11, "amber"),
        ], "steel")

    if style == "quantum_chandelier":
        return m([
            box(2, 14, 2, 14, 16, 14, "dark"),
            box(3, 11, 3, 13, 12.2, 13, "gold"),
            box(4, 7.5, 4, 12, 8.7, 12, "gold"),
            box(5, 4, 5, 11, 5.2, 11, "gold"),
            box(5, 4, 5, 6, 14, 6, "copper"),
            box(10, 4, 5, 11, 14, 6, "copper"),
            box(5, 4, 10, 6, 14, 11, "copper"),
            box(10, 4, 10, 11, 14, 11, "copper"),
            box(6.5, 1, 6.5, 9.5, 4.5, 9.5, "cyan"),
        ], "gold")

    if style == "laser_optics":
        return m([
            box(0, 0, 1, 16, 9, 15, "dark"),
            box(0, 9, 1, 16, 10.5, 15, "steel"),
            box(1, 10.5, 6, 4, 14, 10, "copper"),
            box(12, 10.5, 6, 15, 14, 10, "dark"),
            box(4, 12, 7.5, 12, 12.8, 8.5, "cyan"),
            box(7, 10.5, 3, 9, 13.5, 5, "white"),
        ], "cyan")

    if style == "robotic_arm":
        return m([
            box(3, 0, 3, 13, 3, 13, "dark"),
            box(5, 3, 5, 11, 6, 11, "amber"),
            box(6.5, 5, 6.5, 9.5, 12, 9.5, "amber", {"origin": [8, 6, 8], "axis": "x", "angle": -22.5}),
            box(6.8, 10, 3, 9.2, 13, 10, "steel", {"origin": [8, 11, 6], "axis": "x", "angle": 22.5}),
            box(7, 10.5, 2, 9, 12, 4, "cyan"),
        ], "amber")

    if style == "decon_shower":
        return m([
            box(0, 0, 2, 3, 16, 14, "white"),
            box(13, 0, 2, 16, 16, 14, "white"),
            box(3, 13, 2, 13, 16, 14, "steel"),
            box(3, 12.5, 5, 13, 13.2, 11, "cyan"),
            box(2.5, 4, 6, 3.5, 11, 10, "cyan"),
            box(12.5, 4, 6, 13.5, 11, 10, "cyan"),
        ], "white")

    if style == "sample_freezer":
        return m([
            box(1, 0, 1, 15, 16, 15, "white"),
            box(2, 2, 0.5, 14, 14, 1.5, "steel"),
            box(4, 11, 0.2, 12, 13, 1, "cyan"),
            box(12, 5, 0.2, 13.5, 9, 1, "dark"),
        ], "white")

    if style == "bio_incubator":
        return m([
            box(2, 0, 2, 14, 4, 14, "white"),
            box(3, 4, 3, 13, 5, 13, "emerald"),
            box(6, 5, 6, 10, 11, 10, "leaf"),
            box(2.5, 4, 2.5, 13.5, 15, 13.5, "gclear"),
            box(4, 14.5, 4, 12, 16, 12, "steel"),
        ], "emerald")

    if style == "security_cam":
        return m([
            box(6, 13, 13, 10, 16, 16, "dark"),
            box(7, 11, 9, 9, 14, 14, "steel", {"origin": [8, 13, 13], "axis": "x", "angle": 22.5}),
            box(7.3, 11.4, 8.5, 8.7, 12.8, 9.5, "red", {"origin": [8, 13, 13], "axis": "x", "angle": 22.5}),
        ], "steel")

    if style == "alarm_beacon":
        return m([
            box(5, 14, 5, 11, 16, 11, "dark"),
            box(6, 11, 6, 10, 14, 10, "red"),
        ], "red")

    if style == "display_pedestal":
        return m([
            box(1, 0, 1, 15, 2, 15, "dark"),
            box(2.5, 2, 2.5, 13.5, 11, 13.5, "white"),
            box(1, 11, 1, 15, 13, 15, "white"),
            box(2, 13, 2, 14, 13.8, 14, "cyan"),
        ], "white")

    if style == "specimen_tank":
        return m([
            box(2, 0, 2, 14, 3, 14, "dark"),
            box(2, 13, 2, 14, 16, 14, "dark"),
            box(3, 3, 3, 13, 13, 13, "gcyan"),
            box(6, 5, 6, 10, 11, 10, "cyan", {"origin": [8, 8, 8], "axis": "y", "angle": 45}),
        ], "gcyan")

    if style == "holo_projector":
        return m([
            box(2, 0, 2, 14, 3, 14, "dark"),
            box(4, 3, 4, 12, 4.5, 12, "cyan"),
            box(3, 8, 3, 13, 9, 13, "gcyan"),
            box(5, 11, 5, 11, 12.5, 11, "gcyan", {"origin": [8, 11.5, 8], "axis": "z", "angle": 22.5}),
            box(6.5, 6, 6.5, 9.5, 14, 9.5, "cyan"),
        ], "cyan")

    if style == "element_orrery":
        return m([
            box(2, 0, 2, 14, 3, 14, "dark"),
            box(7, 3, 7, 9, 13, 9, "gold"),
            box(2, 8.5, 2, 14, 9.5, 14, "gold", {"origin": [8, 9, 8], "axis": "x", "angle": 22.5}),
            box(2, 8.5, 2, 14, 9.5, 14, "copper", {"origin": [8, 9, 8], "axis": "z", "angle": -22.5}),
            box(6, 7, 6, 10, 11, 10, "cyan"),
        ], "gold")

    if style == "museum_plaque":
        return m([
            box(4, 0, 5, 12, 1.5, 11, "dark"),
            box(7, 1.5, 7, 9, 9, 9, "steel"),
            box(2, 8.5, 4, 14, 13.5, 12, "dark", {"origin": [8, 10, 8], "axis": "x", "angle": -45}, face_override={"up": "screen"}),
        ], "screen")

    if style == "stasis_case":
        return m([
            box(1, 0, 1, 15, 2, 15, "dark"),
            box(1, 14, 1, 15, 16, 15, "dark"),
            box(1, 2, 1, 2.5, 14, 2.5, "cyan"),
            box(13.5, 2, 1, 15, 14, 2.5, "cyan"),
            box(1, 2, 13.5, 2.5, 14, 15, "cyan"),
            box(13.5, 2, 13.5, 15, 14, 15, "cyan"),
            box(2.5, 2, 13.5, 13.5, 14, 14.5, "gclear"),
        ], "gclear")

    if style == "banner_stand":
        return m([
            box(4, 0, 4, 12, 1.5, 12, "dark"),
            box(7.2, 1.5, 7.2, 8.8, 16, 8.8, "steel"),
            box(3, 14.5, 7, 13, 15.8, 9, "gold"),
            box(4, 4, 7.5, 12, 14.5, 8.5, "cyan"),
        ], "cyan")

    if style == "planter_tech":
        return m([
            box(1, 0, 1, 15, 6, 15, "white"),
            box(1.5, 6, 1.5, 14.5, 7, 14.5, "cyan"),
            box(3, 6.5, 3, 13, 13, 13, "leaf"),
        ], "leaf")

    if style == "glass_railing":
        return m([
            box(0, 0, 13, 16, 2, 16, "steel"),
            box(0, 2, 13.8, 16, 14, 15.2, "gclear"),
            box(0, 14, 13.3, 16, 15, 15.7, "steel"),
        ], "gclear")

    if style == "office_chair":
        return m([
            box(4, 0, 4, 12, 1.5, 12, "dark"),
            box(7, 1.5, 7, 9, 6, 9, "steel"),
            box(3, 6, 3, 13, 8, 13, "cushion"),
            box(3, 8, 11, 13, 15, 13, "cushion"),
        ], "cushion")

    if style == "reception_counter":
        return m([
            box(0, 0, 1, 16, 13, 15, "white"),
            box(0, 13, 0, 16, 15, 15, "white"),
            box(0, 8, 0.5, 16, 10, 1.5, "cyan"),
            box(0, 0, 0.5, 16, 2, 1.5, "dark"),
        ], "white")

    if style == "stanchion":
        return m([
            box(5, 0, 5, 11, 1.5, 11, "dark"),
            box(7, 1.5, 7, 9, 12, 9, "steel"),
            box(6.5, 12, 6.5, 9.5, 13.5, 9.5, "cyan"),
            box(0, 9.5, 7.5, 16, 10.5, 8.5, "cyan"),
        ], "cyan")

    if style == "fossil_monolith":
        return m([
            box(1, 0, 3, 15, 3, 13, "dark"),
            box(3, 3, 5, 13, 16, 11, "obs"),
            box(5, 6, 4.6, 11, 14, 5.2, "amber"),
        ], "obs")

    if style == "crystal_display":
        return m([
            box(2, 0, 2, 14, 3, 14, "dark"),
            box(3, 3, 3, 13, 4, 13, "violet"),
            box(6, 4, 6, 10, 15, 10, "gviolet", {"origin": [8, 4, 8], "axis": "y", "angle": 45}),
            box(3, 4, 6, 6, 11, 9, "violet", {"origin": [5, 4, 8], "axis": "z", "angle": 22.5}),
            box(10, 4, 7, 13, 12, 10, "cyan", {"origin": [11, 4, 8], "axis": "z", "angle": -22.5}),
        ], "violet")

    if style == "timeline_panel":
        return m([
            box(0, 1, 14, 16, 15, 16, "dark"),
            box(0.5, 2, 13.5, 15.5, 14, 14.5, "tl"),
        ], "tl")

    if style == "lectern":
        return m([
            box(3, 0, 3, 13, 2, 13, "dark"),
            box(6, 2, 6, 10, 12, 10, "white"),
            box(2, 11, 3, 14, 14, 13, "steel", {"origin": [8, 12, 8], "axis": "x", "angle": -22.5}, face_override={"up": "screen"}),
        ], "white")

    if style == "elevator_panel":
        return m([
            box(4, 2, 14, 12, 14, 16, "steel"),
            box(5, 8, 13.5, 11, 13, 14.5, "screen"),
            box(6.5, 5, 13.5, 9.5, 6.5, 14.5, "cyan"),
            box(6.5, 3, 13.5, 9.5, 4.5, 14.5, "amber"),
        ], "screen")

    if style == "recycler_bin":
        return m([
            box(3, 0, 3, 13, 12, 13, "steel"),
            box(3.5, 12, 3.5, 12.5, 13, 12.5, "dark"),
            box(4, 8, 2.6, 12, 10, 3.4, "emerald"),
        ], "steel")

    if style == "particle_ring":
        return m([
            box(2, 0, 2, 14, 2, 14, "dark"),
            box(7, 2, 7, 9, 8, 9, "steel"),
            box(1, 7, 1, 15, 10, 4, "copper"),
            box(1, 7, 12, 15, 10, 15, "copper"),
            box(1, 7, 4, 4, 10, 12, "copper"),
            box(12, 7, 4, 15, 10, 12, "copper"),
            box(3, 8, 3, 13, 9, 13, "cyan"),
        ], "copper")

    if style == "holo_globe":
        return m([
            box(3, 0, 3, 13, 3, 13, "dark"),
            box(5, 3, 5, 11, 4.5, 11, "cyan"),
            box(4, 6, 4, 12, 14, 12, "gcyan"),
            box(5.5, 7.5, 5.5, 10.5, 12.5, 10.5, "emerald"),
            box(2, 9.5, 2, 14, 10.5, 14, "amber", {"origin": [8, 10, 8], "axis": "z", "angle": 22.5}),
        ], "cyan")

    if style == "blackbox_pedestal":
        return m([
            box(1, 0, 1, 15, 3, 15, "obs"),
            box(3, 3, 3, 13, 12, 13, "dark"),
            box(2, 12, 2, 14, 14, 14, "gold"),
            box(4, 14, 4, 12, 15, 12, "violet"),
        ], "gold")

    if style == "vending_terminal":
        return m([
            box(1, 0, 1, 15, 16, 15, "dark"),
            box(2, 6, 0.6, 11, 15, 1.6, "gcyan"),
            box(3, 7, 1.5, 10, 8.5, 4, "amber"),
            box(3, 10, 1.5, 10, 11.5, 4, "emerald"),
            box(3, 13, 1.5, 10, 14.5, 4, "cyan"),
            box(12, 8, 0.6, 14.5, 13, 1.5, "screen"),
        ], "gcyan")

    if style == "lounge_sofa":
        return m([
            box(0, 0, 2, 16, 3, 15, "dark"),
            box(0, 3, 2, 16, 7, 14, "cushion"),
            box(0, 7, 11, 16, 13, 15, "cushion"),
        ], "cushion")

    if style == "specimen_cabinet":
        return m([
            box(0, 0, 1, 16, 16, 15, "white"),
            box(1, 1, 0.5, 15, 15, 2, "gclear"),
            box(2, 3, 3, 5, 6, 6, "violet"),
            box(10, 3, 3, 13, 6, 6, "amber"),
            box(3, 10, 3, 6, 13, 6, "cyan"),
            box(9, 10, 3, 12, 13, 6, "emerald"),
        ], "gclear")

    if style == "thruster_nozzle":
        return m([
            box(2, 11, 2, 14, 16, 14, "obs"),
            box(1, 4, 1, 15, 11, 15, "dark"),
            box(3, 0, 3, 13, 5, 13, "cyan"),
            box(5, 0, 5, 11, 4, 11, "violet"),
        ], "cyan")

    if style == "star_map_table":
        return m([
            box(4, 0, 4, 12, 9, 12, "dark"),
            box(0, 9, 0, 16, 12, 16, "steel"),
            box(1, 12, 1, 15, 13, 15, "cyan"),
            box(4, 13, 4, 12, 15, 12, "gcyan"),
            box(6.5, 13.5, 6.5, 9.5, 15.5, 9.5, "amber"),
        ], "cyan")

    if style == "bench_museum":
        return m([
            box(1, 0, 4, 3, 6, 12, "dark"),
            box(13, 0, 4, 15, 6, 12, "dark"),
            box(0, 6, 3, 16, 9, 13, "white"),
        ], "white")

    if style == "shuttle_nose":
        return m([
            box(1, 0, 4, 15, 12, 16, "white"),
            box(2, 2, 0, 14, 8, 6, "white"),
            box(3, 8, 3, 13, 13, 11, "gcyan", {"origin": [8, 8, 7], "axis": "x", "angle": -22.5}),
            box(2, 0, 0, 14, 2, 16, "dark"),
        ], "white")

    if style == "shuttle_wing":
        return m([
            box(0, 4, 0, 16, 7, 16, "dark"),
            box(0, 7, 2, 16, 10, 14, "white"),
            box(0, 7, 0, 16, 9, 2, "copper"),
        ], "white")

    if style == "antigrav_coil":
        return m([
            box(3, 0, 3, 13, 16, 13, "obs"),
            box(1, 2, 1, 15, 5, 15, "cyan"),
            box(1, 11, 1, 15, 14, 15, "violet"),
        ], "cyan")

    if style == "bridge_helm":
        return m([
            box(0, 0, 0, 16, 10, 16, "dark"),
            box(0, 10, 1, 16, 12, 15, "steel"),
            box(1, 11, 10, 15, 16, 13, "dark", {"origin": [8, 11, 11], "axis": "x", "angle": -22.5}, face_override={"north": "screen"}),
            box(0, 11, 3, 3, 15, 12, "cyan"),
            box(13, 11, 3, 16, 15, 12, "cyan"),
        ], "screen")

    if style == "tactical_radar":
        return m([
            box(3, 0, 3, 13, 10, 13, "dark"),
            box(1, 10, 1, 15, 12, 15, "steel"),
            box(2, 12, 2, 14, 13, 14, "emerald"),
            box(4, 13, 4, 12, 15, 12, "gcyan"),
        ], "emerald")

    if style == "cockpit_seat":
        return m([
            box(3, 0, 3, 13, 3, 13, "dark"),
            box(2, 3, 2, 14, 6, 13, "cushion"),
            box(2, 6, 10, 14, 16, 14, "cushion"),
            box(1, 5, 3, 3, 9, 11, "steel"),
            box(13, 5, 3, 15, 9, 11, "steel"),
        ], "cushion")

    if style == "aether_chandelier":
        return m([
            box(7, 12, 7, 9, 16, 9, "gold"),
            box(1, 8, 1, 15, 10, 3, "gold"),
            box(1, 8, 13, 15, 10, 15, "gold"),
            box(1, 8, 3, 3, 10, 13, "gold"),
            box(13, 8, 3, 15, 10, 13, "gold"),
            box(3, 4, 3, 13, 6, 13, "gcyan"),
            box(6, 2, 6, 10, 8, 10, "cyan"),
        ], "cyan")

    # Fallback clean pedestal
    return m([box(0, 0, 0, 16, 16, 16, "dark")], "dark")


# ---------------------------------------------------------------------------
# 3. Blockstates, Stairs/Slab/Wall Models, Loot, Pickaxe Tag, Recipes, Lang
# ---------------------------------------------------------------------------

def write_stairs_assets(bid: str, base_id: str) -> None:
    tex = f"annihilation:block/{base_id}"
    for suf, parent in (("", "minecraft:block/stairs"), ("_inner", "minecraft:block/inner_stairs"), ("_outer", "minecraft:block/outer_stairs")):
        write_json(BMOD_DIR / f"{bid}{suf}.json", {
            "parent": parent,
            "textures": {"bottom": tex, "top": tex, "side": tex},
        })
    variants = {}
    y_map = {"east": 0, "south": 90, "west": 180, "north": 270}
    for facing, y_base in y_map.items():
        for half in ("bottom", "top"):
            x_rot = 180 if half == "top" else 0
            for shape in ("straight", "inner_left", "inner_right", "outer_left", "outer_right"):
                if shape == "straight":
                    mod = f"annihilation:block/{bid}"
                    y = y_base
                elif shape.startswith("inner"):
                    mod = f"annihilation:block/{bid}_inner"
                    delta = -90 if (shape == "inner_left" and half == "bottom") or (shape == "inner_right" and half == "top") else 0
                    y = (y_base + delta) % 360
                else:
                    mod = f"annihilation:block/{bid}_outer"
                    delta = -90 if (shape == "outer_left" and half == "bottom") or (shape == "outer_right" and half == "top") else 0
                    y = (y_base + delta) % 360
                entry = {"model": mod}
                if x_rot:
                    entry["x"] = x_rot
                if y:
                    entry["y"] = y
                if x_rot or y:
                    entry["uvlock"] = True
                variants[f"facing={facing},half={half},shape={shape}"] = entry
    write_json(BS_DIR / f"{bid}.json", {"variants": variants})
    write_json(IMOD_DIR / f"{bid}.json", {"parent": f"annihilation:block/{bid}"})


def write_slab_assets(bid: str, base_id: str) -> None:
    tex = f"annihilation:block/{base_id}"
    write_json(BMOD_DIR / f"{bid}.json", {
        "parent": "minecraft:block/slab",
        "textures": {"bottom": tex, "top": tex, "side": tex},
    })
    write_json(BMOD_DIR / f"{bid}_top.json", {
        "parent": "minecraft:block/slab_top",
        "textures": {"bottom": tex, "top": tex, "side": tex},
    })
    write_json(BS_DIR / f"{bid}.json", {
        "variants": {
            "type=bottom": {"model": f"annihilation:block/{bid}"},
            "type=top": {"model": f"annihilation:block/{bid}_top"},
            "type=double": {"model": f"annihilation:block/{base_id}"},
        }
    })
    write_json(IMOD_DIR / f"{bid}.json", {"parent": f"annihilation:block/{bid}"})


def write_wall_assets(bid: str, base_id: str) -> None:
    tex = f"annihilation:block/{base_id}"
    write_json(BMOD_DIR / f"{bid}_post.json", {"parent": "minecraft:block/template_wall_post", "textures": {"wall": tex}})
    write_json(BMOD_DIR / f"{bid}_side.json", {"parent": "minecraft:block/template_wall_side", "textures": {"wall": tex}})
    write_json(BMOD_DIR / f"{bid}_side_tall.json", {"parent": "minecraft:block/template_wall_side_tall", "textures": {"wall": tex}})
    write_json(BMOD_DIR / f"{bid}_inventory.json", {"parent": "minecraft:block/wall_inventory", "textures": {"wall": tex}})
    mp = [{"when": {"up": "true"}, "apply": {"model": f"annihilation:block/{bid}_post"}}]
    for d, y in (("north", 0), ("east", 90), ("south", 180), ("west", 270)):
        for val, suf in (("low", "_side"), ("tall", "_side_tall")):
            app = {"model": f"annihilation:block/{bid}{suf}", "uvlock": True}
            if y:
                app["y"] = y
            mp.append({"when": {d: val}, "apply": app})
    write_json(BS_DIR / f"{bid}.json", {"multipart": mp})
    write_json(IMOD_DIR / f"{bid}.json", {"parent": f"annihilation:block/{bid}_inventory"})


def write_loot_table(bid: str) -> None:
    write_json(LOOT_DIR / f"{bid}.json", {
        "type": "minecraft:block",
        "pools": [{
            "rolls": 1.0,
            "bonus_rolls": 0.0,
            "entries": [{"type": "minecraft:item", "name": f"annihilation:{bid}"}],
            "conditions": [{"condition": "minecraft:survives_explosion"}],
        }],
    })


RECIPE_BASE_ING: dict[str, tuple[str, int]] = {
    "deepslate": ("minecraft:deepslate", 4),
    "quartz": ("minecraft:smooth_quartz", 4),
    "copper": ("minecraft:copper_ingot", 4),
    "obsidian": ("minecraft:obsidian", 4),
    "iron": ("minecraft:iron_ingot", 2),
    "glass": ("minecraft:glass", 4),
    "lamp": ("minecraft:sea_lantern", 2),
}


def write_recipe(bid: str, kind: str, recipe_mat: str) -> None:
    ing, cnt = RECIPE_BASE_ING[recipe_mat]
    if kind in ("stairs", "slab", "wall"):
        cnt = 2 if kind == "slab" else 1
    write_json(REC_DIR / f"{bid}.json", {
        "type": "minecraft:stonecutting",
        "ingredient": {"item": ing},
        "result": {"id": f"annihilation:{bid}", "count": cnt},
    })


def main() -> None:
    generate_shared_and_block_textures()

    zh_path = GEN_ASSETS / "lang" / "zh_cn.json"
    en_path = GEN_ASSETS / "lang" / "en_us.json"
    zh = json.loads(zh_path.read_text(encoding="utf-8"))
    en = json.loads(en_path.read_text(encoding="utf-8"))
    zh["itemGroup.annihilation.architecture"] = "UEG 建筑与内饰"
    en["itemGroup.annihilation.architecture"] = "UEG Architecture & Interiors"

    pickaxe_path = GEN_DATA / "minecraft" / "tags" / "block" / "mineable" / "pickaxe.json"
    pickaxe_obj = json.loads(pickaxe_path.read_text(encoding="utf-8"))
    pickaxe_vals = list(pickaxe_obj.get("values", []))
    pickaxe_set = set(pickaxe_vals)

    for bid, zh_name, en_name, tip, kind, style, rgb, emissive, translucent, rmat in UEG_DECOR_CATALOG:
        if kind in ("cube", "glass"):
            write_json(BMOD_DIR / f"{bid}.json", {
                "parent": "minecraft:block/cube_all",
                "textures": {"all": f"annihilation:block/{bid}"},
            })
            write_json(BS_DIR / f"{bid}.json", {"variants": {"": {"model": f"annihilation:block/{bid}"}}})
            write_json(IMOD_DIR / f"{bid}.json", {"parent": f"annihilation:block/{bid}"})
        elif kind == "pillar":
            write_json(BMOD_DIR / f"{bid}.json", {
                "parent": "minecraft:block/cube_column",
                "textures": {"end": f"annihilation:block/{bid}_top", "side": f"annihilation:block/{bid}"},
            })
            write_json(BS_DIR / f"{bid}.json", {
                "variants": {
                    "axis=y": {"model": f"annihilation:block/{bid}"},
                    "axis=z": {"model": f"annihilation:block/{bid}", "x": 90},
                    "axis=x": {"model": f"annihilation:block/{bid}", "x": 90, "y": 90},
                }
            })
            write_json(IMOD_DIR / f"{bid}.json", {"parent": f"annihilation:block/{bid}"})
        elif kind == "pillar_model":
            write_json(BMOD_DIR / f"{bid}.json", build_3d_model(style))
            write_json(BS_DIR / f"{bid}.json", {
                "variants": {
                    "axis=y": {"model": f"annihilation:block/{bid}"},
                    "axis=z": {"model": f"annihilation:block/{bid}", "x": 90},
                    "axis=x": {"model": f"annihilation:block/{bid}", "x": 90, "y": 90},
                }
            })
            write_json(IMOD_DIR / f"{bid}.json", {"parent": f"annihilation:block/{bid}"})
        elif kind == "stairs":
            write_stairs_assets(bid, style)
        elif kind == "slab":
            write_slab_assets(bid, style)
        elif kind == "wall":
            write_wall_assets(bid, style)
        elif kind == "catwalk":
            write_json(BMOD_DIR / f"{bid}.json", {
                "parent": "minecraft:block/block",
                "textures": {"all": f"annihilation:block/{bid}", "particle": f"annihilation:block/{bid}"},
                "elements": [{
                    "from": [0, 12, 0], "to": [16, 16, 16],
                    "faces": {f: {"texture": "#all"} for f in ("north", "south", "east", "west", "up", "down")},
                }],
            })
            write_json(BS_DIR / f"{bid}.json", {"variants": {"": {"model": f"annihilation:block/{bid}"}}})
            write_json(IMOD_DIR / f"{bid}.json", {"parent": f"annihilation:block/{bid}"})
        elif kind == "model3d_noface":
            write_json(BMOD_DIR / f"{bid}.json", build_3d_model(style))
            write_json(BS_DIR / f"{bid}.json", {"variants": {"": {"model": f"annihilation:block/{bid}"}}})
            write_json(IMOD_DIR / f"{bid}.json", {"parent": f"annihilation:block/{bid}"})
        elif kind == "model3d":
            write_json(BMOD_DIR / f"{bid}.json", build_3d_model(style))
            write_json(BS_DIR / f"{bid}.json", {
                "variants": {
                    "facing=north": {"model": f"annihilation:block/{bid}"},
                    "facing=east": {"model": f"annihilation:block/{bid}", "y": 90},
                    "facing=south": {"model": f"annihilation:block/{bid}", "y": 180},
                    "facing=west": {"model": f"annihilation:block/{bid}", "y": 270},
                }
            })
            write_json(IMOD_DIR / f"{bid}.json", {"parent": f"annihilation:block/{bid}"})
        else:
            raise ValueError(f"Unknown kind {kind} for {bid}")

        write_loot_table(bid)
        write_recipe(bid, kind, rmat)

        zh[f"block.annihilation.{bid}"] = zh_name
        en[f"block.annihilation.{bid}"] = en_name
        zh[f"tooltip.annihilation.{bid}"] = tip
        en[f"tooltip.annihilation.{bid}"] = en_name

        full_id = f"annihilation:{bid}"
        if full_id not in pickaxe_set:
            pickaxe_vals.append(full_id)
            pickaxe_set.add(full_id)

    zh_path.write_text(json.dumps(zh, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    en_path.write_text(json.dumps(en, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    pickaxe_obj["values"] = pickaxe_vals
    pickaxe_path.write_text(json.dumps(pickaxe_obj, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"[OK] Generated textures, 3D models, blockstates, loot tables, recipes & lang for {len(UEG_DECOR_CATALOG)} UEG decor blocks!")


if __name__ == "__main__":
    main()
