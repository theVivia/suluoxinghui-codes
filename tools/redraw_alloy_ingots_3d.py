#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Redraw all 7 high-tier prestige alloy & aether ingots onto the authentic chunky 3-face
beveled 3D Minecraft ingot geometry (derived directly from vanilla MC 1.21.1 iron_ingot
surface topology), preserving each alloy's signature animated 16-frame energy shimmer!
"""
from __future__ import annotations

import io
import json
import math
import pathlib
import zipfile
from typing import Callable, Tuple

from PIL import Image, ImageDraw

REPO = pathlib.Path(__file__).resolve().parents[1]
TEX_DIR = REPO / "src/main/resources/assets/annihilation/textures/item"
MC_JAR = pathlib.Path(
    r"E:\GradleHome\caches\fabric-loom\minecraftMaven\net\minecraft\minecraft-merged"
    r"\1.21.1-net.fabricmc.yarn.1_21_1.1.21.1+build.3-v2"
    r"\minecraft-merged-1.21.1-net.fabricmc.yarn.1_21_1.1.21.1+build.3-v2.jar"
)
SCRATCH = pathlib.Path(
    r"C:\Users\29563\.gemini\antigravity-cli\brain\461b8c0c-0aab-4bb1-8aea-c3b36b831f2d\scratch"
)

RGB = Tuple[int, int, int]


def lerp(a: RGB, b: RGB, t: float) -> RGB:
    t = max(0.0, min(1.0, t))
    return (
        int(round(a[0] + (b[0] - a[0]) * t)),
        int(round(a[1] + (b[1] - a[1]) * t)),
        int(round(a[2] + (b[2] - a[2]) * t)),
    )


def blend(base: RGB, overlay: RGB, alpha: float) -> RGB:
    return lerp(base, overlay, alpha)


def load_vanilla_ingot_template() -> tuple[list[list[float]], list[list[str]]]:
    """
    Extract exact 16x16 alpha/luminance & 3D face region classification from vanilla iron_ingot.png:
    - 'out'  : outer dark beveled border outline
    - 'top'  : bright flat/beveled top face of the chunky ingot
    - 'left' : front-left bright beveled end face
    - 'right': front-right shadowed thick extruded side wall
    - 'none' : transparent exterior
    """
    with zipfile.ZipFile(MC_JAR) as zf:
        im = Image.open(io.BytesIO(zf.read("assets/minecraft/textures/item/iron_ingot.png"))).convert("RGBA")
    px = im.load()
    lum = [[0.0] * 16 for _ in range(16)]
    region = [["none"] * 16 for _ in range(16)]

    # Classify each opaque pixel cleanly based on vanilla iron_ingot's exact 3D facet layout
    for y in range(16):
        for x in range(16):
            r, g, b, a = px[x, y]
            if a < 128:
                continue
            lv = (0.299 * r + 0.587 * g + 0.114 * b) / 255.0
            lum[y][x] = lv
            # Check if on outer silhouette boundary (any 4-neighbor transparent)
            is_edge = False
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                nx, ny = x + dx, y + dy
                if not (0 <= nx < 16 and 0 <= ny < 16) or px[nx, ny][3] < 128:
                    is_edge = True
                    break
            if is_edge:
                region[y][x] = "out"
            elif y >= 9 and x >= 6:
                region[y][x] = "right"
            elif y >= 8 and x <= 5:
                region[y][x] = "left"
            else:
                region[y][x] = "top"
    return lum, region


def ramp_color(ramp: list[RGB], t: float) -> RGB:
    t = max(0.0, min(1.0, t))
    pos = t * (len(ramp) - 1)
    i0 = int(math.floor(pos))
    i1 = min(len(ramp) - 1, i0 + 1)
    return lerp(ramp[i0], ramp[i1], pos - i0)


def render_animated_ingot(
    name: str,
    lum: list[list[float]],
    region: list[list[str]],
    ramp: list[RGB],
    fx_fn: Callable[[int, int, str, int, int, RGB], RGB],
    frames: int = 16,
    frametime: int = 2,
) -> None:
    strip = Image.new("RGBA", (16, 16 * frames), (0, 0, 0, 0))
    px = strip.load()

    for f in range(frames):
        y_off = f * 16
        for y in range(16):
            for x in range(16):
                reg = region[y][x]
                if reg == "none":
                    continue
                lv = lum[y][x]
                # Preserve crisp 3-face shading contrast (top bright, left mid-bright, right deep shadow, outline crisp dark)
                if reg == "out":
                    t = lv * 0.42
                elif reg == "right":
                    t = 0.14 + lv * 0.48
                elif reg == "left":
                    t = 0.24 + lv * 0.62
                else:  # top face
                    t = 0.36 + lv * 0.64
                col = ramp_color(ramp, t)
                col = fx_fn(x, y, reg, f, frames, col)
                px[x, y_off + y] = (col[0], col[1], col[2], 255)

    out_png = TEX_DIR / f"{name}.png"
    strip.save(out_png)
    mcmeta = TEX_DIR / f"{name}.png.mcmeta"
    mcmeta.write_text(
        json.dumps({"animation": {"frametime": frametime, "interpolate": True}}, indent=2) + "\n",
        encoding="utf-8",
    )
    print(f"  [OK] {name}.png (16x{16 * frames}, chunky 3D ingot)")


def main() -> None:
    lum, region = load_vanilla_ingot_template()

    # 1. Thundervein Alloy Ingot (warm forged bronze-copper chunky ingot + crackling cyan lightning vein)
    def fx_thunder(x, y, reg, f, n, col):
        if reg == "top":
            phase = (f / n) * 2.0 * math.pi
            # Diagonal lightning crack across the top face
            crack_y = 6.2 - (x - 8.0) * 0.35 + math.sin(x * 1.3 + phase) * 0.55
            d = abs(y - crack_y)
            if d < 0.72 and 3 <= x <= 12:
                pulse = 0.65 + 0.35 * math.sin(phase * 2.0 - x * 0.7)
                return blend(col, (142, 248, 255), 0.78 * pulse)
        elif reg == "left" and x == 4 and y == 10:
            return blend(col, (112, 236, 255), 0.55)
        return col

    render_animated_ingot(
        "thundervein_alloy_ingot", lum, region,
        ramp=[(28, 18, 14), (78, 42, 26), (138, 76, 44), (196, 122, 68), (242, 178, 114), (255, 224, 178)],
        fx_fn=fx_thunder,
    )

    # 2. Duskshade Alloy Ingot (deep indigo-obsidian chunky ingot + sweeping spectral cyan-mint core sheen)
    def fx_dusk(x, y, reg, f, n, col):
        sweep = ((x - y) * 0.35 - (f / n) * 6.0) % 6.0
        if reg in ("top", "left"):
            if sweep < 1.3:
                k = 1.0 - sweep / 1.3
                return blend(col, (118, 252, 232), 0.68 * k)
        elif reg == "right" and sweep < 0.9:
            return blend(col, (64, 176, 184), 0.35)
        return col

    render_animated_ingot(
        "duskshade_alloy_ingot", lum, region,
        ramp=[(12, 14, 28), (28, 32, 62), (48, 56, 102), (76, 94, 148), (118, 152, 198), (178, 226, 240)],
        fx_fn=fx_dusk,
    )

    # 3. Starheart Alloy Ingot (forged solar-gold & warm ember chunky ingot + blazing white-gold stellar core pulse)
    def fx_starheart(x, y, reg, f, n, col):
        phase = (f / n) * 2.0 * math.pi
        if reg == "top":
            dist = math.hypot((x - 7.8) * 0.85, (y - 6.0) * 1.15)
            pulse = 0.72 + 0.28 * math.sin(phase)
            if dist < 2.6:
                k = (1.0 - dist / 2.6) * pulse
                return blend(col, (255, 252, 224), 0.82 * k)
        elif reg == "left" and (x + y) % 3 == 0:
            return blend(col, (255, 210, 92), 0.28)
        return col

    render_animated_ingot(
        "starheart_alloy_ingot", lum, region,
        ramp=[(44, 18, 8), (112, 48, 16), (178, 92, 24), (236, 154, 42), (255, 214, 96), (255, 248, 196)],
        fx_fn=fx_starheart,
    )

    # 4. Voidreach Alloy Ingot (deep violet-void chunky ingot + animated magenta/cyan spatial rift across top)
    def fx_voidreach(x, y, reg, f, n, col):
        phase = (f / n) * 2.0 * math.pi
        if reg in ("top", "left"):
            wave = math.sin((x * 0.55 + y * 0.45) - phase)
            if wave > 0.55:
                k = (wave - 0.55) / 0.45
                accent = (244, 126, 255) if (x + y + f) % 2 == 0 else (112, 224, 255)
                return blend(col, accent, 0.72 * k)
        return col

    render_animated_ingot(
        "voidreach_alloy_ingot", lum, region,
        ramp=[(18, 10, 32), (46, 22, 78), (82, 38, 134), (126, 62, 192), (178, 108, 238), (232, 188, 255)],
        fx_fn=fx_voidreach,
    )

    # 5. Annihilation Alloy Ingot (obsidian-platinum royal violet chunky ingot + singularity prism flare)
    def fx_annih_alloy(x, y, reg, f, n, col):
        phase = (f / n) * 2.0 * math.pi
        if reg == "top":
            cx = 7.8 + math.cos(phase) * 1.4
            cy = 5.8 + math.sin(phase) * 0.7
            d = math.hypot(x - cx, (y - cy) * 1.3)
            if d < 2.5:
                k = 1.0 - d / 2.5
                return blend(col, (255, 244, 255), 0.88 * k)
            elif d < 4.2:
                k = 1.0 - (d - 2.5) / 1.7
                return blend(col, (232, 92, 255), 0.55 * k)
        elif reg == "left":
            return blend(col, (198, 96, 244), 0.25)
        return col

    render_animated_ingot(
        "annihilation_alloy_ingot", lum, region,
        ramp=[(14, 8, 24), (42, 18, 66), (88, 34, 128), (146, 66, 198), (206, 136, 242), (248, 226, 255)],
        fx_fn=fx_annih_alloy,
    )

    # 6. Annihilation Matter Ingot (pitch-black event horizon chunky ingot + glowing crimson-magenta & white core band)
    def fx_annih_matter(x, y, reg, f, n, col):
        phase = (f / n) * 2.0 * math.pi
        if reg == "top":
            d = abs((x - 8.0) * 0.65 + (y - 6.0) * 0.9 - math.sin(phase) * 1.8)
            if d < 0.9:
                return blend(col, (255, 248, 252), 0.86)
            elif d < 2.1:
                return blend(col, (242, 52, 118), 0.72 * (1.0 - (d - 0.9) / 1.2))
        elif reg == "right" and y == 10 and 7 <= x <= 11:
            return blend(col, (224, 48, 108), 0.45)
        return col

    render_animated_ingot(
        "annihilation_ingot", lum, region,
        ramp=[(8, 8, 14), (20, 22, 34), (38, 42, 62), (66, 74, 102), (108, 122, 158), (186, 204, 232)],
        fx_fn=fx_annih_matter,
    )

    # 7. Aether Ingot (luminous star-steel indigo chunky ingot + flowing sky-cyan aether wave)
    def fx_aether(x, y, reg, f, n, col):
        phase = (f / n) * 2.0 * math.pi
        if reg in ("top", "left"):
            wave = 0.5 + 0.5 * math.sin(x * 0.65 - y * 0.35 - phase)
            if wave > 0.62:
                k = (wave - 0.62) / 0.38
                return blend(col, (168, 242, 255), 0.75 * k)
        return col

    render_animated_ingot(
        "aether_ingot", lum, region,
        ramp=[(16, 22, 42), (38, 52, 92), (68, 92, 148), (112, 148, 206), (168, 208, 244), (232, 248, 255)],
        fx_fn=fx_aether,
    )

    # Render zoomed side-by-side comparison sheet (vanilla iron/gold/netherite + our 7 redrawn chunky 3D ingots!)
    samples = []
    with zipfile.ZipFile(MC_JAR) as zf:
        for vn in ("iron_ingot", "gold_ingot", "netherite_ingot"):
            samples.append(("MC:" + vn, Image.open(io.BytesIO(zf.read(f"assets/minecraft/textures/item/{vn}.png"))).convert("RGBA")))
    for name in (
        "steel_ingot", "thundervein_alloy_ingot", "duskshade_alloy_ingot",
        "starheart_alloy_ingot", "voidreach_alloy_ingot", "annihilation_alloy_ingot",
        "annihilation_ingot", "aether_ingot",
    ):
        im = Image.open(TEX_DIR / f"{name}.png").convert("RGBA")
        samples.append((name, im.crop((0, 0, im.width, im.width))))

    cols = 4
    rows = (len(samples) + cols - 1) // cols
    cell = 136
    sheet = Image.new("RGBA", (cols * cell, rows * cell), (22, 26, 36, 255))
    draw = ImageDraw.Draw(sheet)
    for idx, (lbl, im) in enumerate(samples):
        r, c = divmod(idx, cols)
        x0, y0 = c * cell, r * cell
        sheet.alpha_composite(im.resize((96, 96), Image.NEAREST), (x0 + 20, y0 + 8))
        draw.text((x0 + 4, y0 + 110), lbl[:21], fill=(224, 236, 248, 255))
    out = SCRATCH / "ingots_after.png"
    sheet.save(out)
    print(f"[OK] Saved after comparison sheet -> {out}")


if __name__ == "__main__":
    main()
