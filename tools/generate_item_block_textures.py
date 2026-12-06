"""
Procedural 16x16 Jappa + UEG Hard-Sci-Fi Pixel Art Generator for Annihilation Mod.
Generates:
1. All 55 missing item textures in src/main/resources/assets/annihilation/textures/item/
   (preserving all 70 existing hand-drawn/animated item textures!)
2. All 13 missing item model JSONs in src/main/generated/assets/annihilation/models/item/
3. Upgrades all 63 flat 4-color placeholder block textures in src/main/resources/assets/annihilation/textures/block/
   (10 vanilla-stone-matched ores, 12 38-tone brushed metal blocks, 30 Mk.1-Mk.5 UEG machines, 11 reactor/special blocks).
"""

from __future__ import annotations
import json
import math
import random
from pathlib import Path
from typing import Dict, List, Tuple
from PIL import Image, ImageDraw

REPO_ROOT = Path(__file__).resolve().parent.parent
RES_ASSETS = REPO_ROOT / "src" / "main" / "resources" / "assets" / "annihilation"
GEN_ASSETS = REPO_ROOT / "src" / "main" / "generated" / "assets" / "annihilation"
ITEM_TEX_DIR = RES_ASSETS / "textures" / "item"
BLOCK_TEX_DIR = RES_ASSETS / "textures" / "block"
GEN_ITEM_MODEL_DIR = GEN_ASSETS / "models" / "item"

RGBA = Tuple[int, int, int, int]
RGB = Tuple[int, int, int]


def hex_rgb(h: str) -> RGB:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


def hex_rgba(h: str, a: int = 255) -> RGBA:
    r, g, b = hex_rgb(h)
    return (r, g, b, a)


def lerp_rgb(c0: RGB, c1: RGB, t: float) -> RGB:
    t = max(0.0, min(1.0, t))
    return (
        int(round(c0[0] + (c1[0] - c0[0]) * t)),
        int(round(c0[1] + (c1[1] - c0[1]) * t)),
        int(round(c0[2] + (c1[2] - c0[2]) * t)),
    )


def sample_ramp(ramp: List[RGB], t: float) -> RGB:
    t = max(0.0, min(1.0, t))
    if len(ramp) == 1:
        return ramp[0]
    scaled = t * (len(ramp) - 1)
    idx = min(len(ramp) - 2, int(math.floor(scaled)))
    frac = scaled - idx
    return lerp_rgb(ramp[idx], ramp[idx + 1], frac)


# 5-stop shading ramps: [outline/deep, shadow, mid, light, specular]
MATERIAL_RAMPS: Dict[str, List[RGB]] = {
    "copper": [hex_rgb("#52210D"), hex_rgb("#8F3F1B"), hex_rgb("#CE6E39"), hex_rgb("#EEA063"), hex_rgb("#FFE3BD")],
    "iron": [hex_rgb("#464A52"), hex_rgb("#767C87"), hex_rgb("#AEB6C2"), hex_rgb("#D9E0EA"), hex_rgb("#FFFFFF")],
    "gold": [hex_rgb("#5E3A06"), hex_rgb("#A86E0E"), hex_rgb("#E8B220"), hex_rgb("#FFE054"), hex_rgb("#FFFFCC")],
    "tin": [hex_rgb("#3E5452"), hex_rgb("#6F918C"), hex_rgb("#ABD0CA"), hex_rgb("#DAF2EE"), hex_rgb("#FFFFFF")],
    "silver": [hex_rgb("#454E61"), hex_rgb("#7B88A1"), hex_rgb("#BCC9DE"), hex_rgb("#E6EFFA"), hex_rgb("#FFFFFF")],
    "aluminium": [hex_rgb("#3D4E66"), hex_rgb("#6E85A3"), hex_rgb("#ADC3DE"), hex_rgb("#DCEBFC"), hex_rgb("#FFFFFF")],
    "lead": [hex_rgb("#262336"), hex_rgb("#46415E"), hex_rgb("#6E688C"), hex_rgb("#9891B8"), hex_rgb("#CFC9E8")],
    "nickel": [hex_rgb("#4A442D"), hex_rgb("#7D7550"), hex_rgb("#B5AC7E"), hex_rgb("#DED7AC"), hex_rgb("#FAF6DC")],
    "cobalt": [hex_rgb("#122252"), hex_rgb("#214296"), hex_rgb("#3B6FE0"), hex_rgb("#70A4FF"), hex_rgb("#D6E8FF")],
    "chromium": [hex_rgb("#434054"), hex_rgb("#777391"), hex_rgb("#B5B1CF"), hex_rgb("#E2DFF5"), hex_rgb("#FFFFFF")],
    "tungsten": [hex_rgb("#1E1F1B"), hex_rgb("#383A32"), hex_rgb("#5C5E52"), hex_rgb("#8A8C7B"), hex_rgb("#C4C7B6")],
    "lithium": [hex_rgb("#57303E"), hex_rgb("#8F5368"), hex_rgb("#C9839B"), hex_rgb("#F0B6CA"), hex_rgb("#FFEBF2")],
    "steel": [hex_rgb("#222830"), hex_rgb("#3F4854"), hex_rgb("#687585"), hex_rgb("#96A4B5"), hex_rgb("#D4E0ED")],
    "uranium": [hex_rgb("#1B3B14"), hex_rgb("#316E22"), hex_rgb("#58B835"), hex_rgb("#96F257"), hex_rgb("#E3FFBD")],
    # Sci-Fi Progression Alloys
    "thundervein_alloy": [hex_rgb("#42230B"), hex_rgb("#804918"), hex_rgb("#C97B28"), hex_rgb("#FFB53B"), hex_rgb("#FFF3B0")],
    "duskshade_alloy": [hex_rgb("#101D29"), hex_rgb("#1E394D"), hex_rgb("#346580"), hex_rgb("#5AA6C2"), hex_rgb("#BFF5FF")],
    "starheart_alloy": [hex_rgb("#541F08"), hex_rgb("#9E3F11"), hex_rgb("#E67E17"), hex_rgb("#FFCF33"), hex_rgb("#FFFFD4")],
    "voidreach_alloy": [hex_rgb("#170A2E"), hex_rgb("#31175E"), hex_rgb("#5D30A8"), hex_rgb("#9B66ED"), hex_rgb("#EAD1FF")],
    "annihilation": [hex_rgb("#0A0810"), hex_rgb("#181326"), hex_rgb("#2E2447"), hex_rgb("#5C478A"), hex_rgb("#D6B8FF")],
    "annihilation_alloy": [hex_rgb("#140724"), hex_rgb("#2E1152"), hex_rgb("#6424A8"), hex_rgb("#B44CFF"), hex_rgb("#FFCCFF")],
}

ALLOY_SPARK_COLORS: Dict[str, RGB] = {
    "thundervein_alloy": hex_rgb("#47EEFF"),
    "duskshade_alloy": hex_rgb("#2EE5B5"),
    "starheart_alloy": hex_rgb("#FFF9A6"),
    "voidreach_alloy": hex_rgb("#FF66E3"),
    "annihilation": hex_rgb("#FF2E55"),
    "annihilation_alloy": hex_rgb("#F266FF"),
}

TIER_ACCENTS: Dict[int, Tuple[RGB, RGB]] = {
    1: (hex_rgb("#FF7A1A"), hex_rgb("#FFB347")),
    2: (hex_rgb("#29D3FF"), hex_rgb("#8AE8FF")),
    3: (hex_rgb("#E5D429"), hex_rgb("#FFF480")),
    4: (hex_rgb("#B366FF"), hex_rgb("#E3BDFF")),
    5: (hex_rgb("#FF2E43"), hex_rgb("#FF8593")),
}


def remap_template(template: Image.Image, ramp: List[RGB], spark: RGB | None = None, spark_seed: int = 0) -> Image.Image:
    """Luminance-preserving remap of a grayscale/silver Jappa 16x16 sprite onto a 5-stop material ramp."""
    src = template.convert("RGBA")
    w, h = src.size
    lum_vals: List[float] = []
    for y in range(h):
        for x in range(w):
            r, g, b, a = src.getpixel((x, y))
            if a > 0:
                lum_vals.append(0.299 * r + 0.587 * g + 0.114 * b)
    lo = min(lum_vals) if lum_vals else 0.0
    hi = max(lum_vals) if lum_vals else 255.0
    span = max(1.0, hi - lo)

    out = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    interior_coords: List[Tuple[int, int, float]] = []
    for y in range(h):
        for x in range(w):
            r, g, b, a = src.getpixel((x, y))
            if a == 0:
                continue
            lum = 0.299 * r + 0.587 * g + 0.114 * b
            norm = (lum - lo) / span
            nr, ng, nb = sample_ramp(ramp, norm)
            out.putpixel((x, y), (nr, ng, nb, a))
            if 0.35 <= norm <= 0.85 and 2 <= x <= w - 3 and 2 <= y <= h - 3:
                interior_coords.append((x, y, norm))

    if spark and interior_coords:
        rng = random.Random(spark_seed)
        picks = rng.sample(interior_coords, min(4, len(interior_coords)))
        for px, py, norm in picks:
            blend = lerp_rgb(sample_ramp(ramp, norm), spark, 0.72)
            out.putpixel((px, py), (*blend, 255))
    return out


def make_coil_item(mat: str) -> Image.Image:
    """Draw a crisp 16x16 electromagnetic wire spool with dark steel flanges & 5 shaded metallic windings."""
    ramp = MATERIAL_RAMPS[mat]
    spark = ALLOY_SPARK_COLORS.get(mat)
    img = Image.new("RGBA", (16, 16), (0, 0, 0, 0))

    flange_dark = (28, 33, 42, 255)
    flange_mid = (58, 67, 82, 255)
    flange_hi = (108, 120, 138, 255)
    core_hole = (14, 17, 23, 255)

    # Top & bottom spool flanges (y=2..3 and y=12..13, x=3..12)
    for fy in (2, 3, 12, 13):
        for fx in range(3, 13):
            if fx in (3, 12):
                img.putpixel((fx, fy), flange_dark)
            elif fy in (2, 12):
                img.putpixel((fx, fy), flange_hi if 4 <= fx <= 9 else flange_mid)
            else:
                img.putpixel((fx, fy), flange_dark if fx >= 10 else flange_mid)
    # Center spindle tip at y=1 and y=14
    for fx in range(6, 10):
        img.putpixel((fx, 1), flange_dark if fx in (6, 9) else flange_mid)
        img.putpixel((fx, 14), flange_dark)
    img.putpixel((7, 2), core_hole)
    img.putpixel((8, 2), core_hole)

    # 4 tightly wound horizontal wire bands across y=4..11 (2px per coil winding)
    for wy in range(4, 12):
        band = (wy - 4) // 2
        is_top_row = ((wy - 4) % 2 == 0)
        for wx in range(4, 12):
            # Cylindrical shading across x=4..11
            x_norm = 1.0 - abs((wx - 6.7) / 4.8)
            shade = max(0.05, min(1.0, x_norm * (0.98 if is_top_row else 0.72)))
            if wx in (4, 11):
                col = ramp[0]
            else:
                col = sample_ramp(ramp, shade)
            if spark and band in (1, 2) and wx == (6 + (band % 2)) and is_top_row:
                col = lerp_rgb(col, spark, 0.75)
            img.putpixel((wx, wy), (*col, 255))

    return img


def make_gear_item(mat: str, gear_template: Image.Image) -> Image.Image:
    """Upgrade flat 4-color gear template with rich directional bevel shading across teeth & inner ring."""
    ramp = MATERIAL_RAMPS[mat]
    spark = ALLOY_SPARK_COLORS.get(mat)
    src = gear_template.convert("RGBA")
    out = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    for y in range(16):
        for x in range(16):
            r, g, b, a = src.getpixel((x, y))
            if a == 0:
                continue
            # Check if outline pixel (adjacent to transparent)
            is_edge = False
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                nx, ny = x + dx, y + dy
                if not (0 <= nx < 16 and 0 <= ny < 16) or src.getpixel((nx, ny))[3] == 0:
                    is_edge = True
                    break
            # Directional top-left light bevel
            light_bias = ((15 - x) * 0.55 + (15 - y) * 0.45) / 15.0
            dist_center = math.hypot(x - 7.5, y - 7.5)
            if is_edge and (x + y > 16):
                t = 0.06
            elif is_edge:
                t = 0.25 + 0.35 * light_bias
            elif 3.0 <= dist_center <= 4.6:
                t = 0.65 + 0.32 * light_bias
            else:
                t = 0.38 + 0.45 * light_bias
            col = sample_ramp(ramp, t)
            if spark and (x, y) in ((6, 5), (9, 6), (6, 9)):
                col = lerp_rgb(col, spark, 0.65)
            out.putpixel((x, y), (*col, 255))
    return out


def make_nuclear_and_special_items(tpl_dust: Image.Image) -> Dict[str, Image.Image]:
    items: Dict[str, Image.Image] = {}

    # 1. enriched_uranium: Faceted glowing Cherenkov emerald crystal billet
    im = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    u_ramp = MATERIAL_RAMPS["uranium"]
    for y in range(3, 13):
        for x in range(4, 12):
            dist = abs(x - 7.5) * 0.9 + abs(y - 7.5) * 0.75
            if dist > 4.6:
                continue
            if dist > 3.7:
                c = u_ramp[0]
            else:
                t = max(0.2, min(1.0, 1.0 - dist / 4.0 + (12 - x - y * 0.5) * 0.05))
                c = sample_ramp(u_ramp, t)
            im.putpixel((x, y), (*c, 255))
    # Specular radioactive glints
    for gx, gy in ((6, 5), (7, 5), (6, 6)):
        im.putpixel((gx, gy), (*u_ramp[4], 255))
    items["enriched_uranium"] = im

    # 2. depleted_uranium: Heavy dark olive-charcoal dense slug
    im = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    du_ramp = [hex_rgb("#181C16"), hex_rgb("#2C3327"), hex_rgb("#46523E"), hex_rgb("#68785C"), hex_rgb("#94A686")]
    for y in range(5, 13):
        for x in range(3, 13):
            if (x in (3, 12) and y in (5, 12)):
                continue
            is_border = x in (3, 12) or y in (5, 12)
            t = 0.08 if is_border and (x + y > 15) else (0.22 if is_border else 0.4 + 0.45 * ((13 - x) / 10.0) * ((13 - y) / 8.0))
            im.putpixel((x, y), (*sample_ramp(du_ramp, t), 255))
    items["depleted_uranium"] = im

    # 3/4/5. Fuel Rods: empty_fuel_rod, fuel_rod, spent_fuel_rod (diagonal cylinder from bottom-left to top-right)
    def _fuel_rod(core_ramp: List[RGB], empty: bool = False) -> Image.Image:
        rod = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
        cap_dark = hex_rgb("#252C36")
        cap_mid = hex_rgb("#546275")
        cap_hi = hex_rgb("#9EB0C7")
        glass_bg = hex_rgb("#111B24")
        # Diagonal axis s = x + (15 - y), centered around s = 15 -> y = 15 - x
        for y in range(1, 15):
            for x in range(1, 15):
                # Distance along rod (u) and perpendicular to rod (v)
                u = (x + (15 - y)) * 0.5  # 1..14
                v = (x - (15 - y)) * 0.5  # -7..7
                if abs(v) > 2.2 or u < 2.5 or u > 13.5:
                    continue
                is_edge = abs(v) >= 1.5 or u < 3.3 or u > 12.7
                is_cap = u < 4.4 or u > 11.6
                if is_cap:
                    c = cap_dark if (is_edge and v > 0) else (cap_hi if v < -0.4 else cap_mid)
                elif is_edge:
                    c = cap_dark if v > 0 else cap_mid
                else:
                    if empty:
                        c = hex_rgb("#355266") if v < 0 else glass_bg
                    else:
                        # Segmented glowing fuel pellets inside rod
                        seg = int(round(u)) % 2 == 0
                        t = (0.88 if seg else 0.65) - abs(v) * 0.25
                        c = sample_ramp(core_ramp, max(0.2, min(1.0, t)))
                rod.putpixel((x, y), (*c, 255))
        return rod

    items["empty_fuel_rod"] = _fuel_rod(MATERIAL_RAMPS["steel"], empty=True)
    items["fuel_rod"] = _fuel_rod(MATERIAL_RAMPS["uranium"], empty=False)
    items["spent_fuel_rod"] = _fuel_rod(
        [hex_rgb("#24150E"), hex_rgb("#4D2A18"), hex_rgb("#804822"), hex_rgb("#B56C2B"), hex_rgb("#E09B48")],
        empty=False,
    )

    # 6. pliers (铁钳): insulated red/amber grips + steel pivot + jaws
    pliers = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    grip_d, grip_m, grip_h = hex_rgb("#5E1914"), hex_rgb("#B83227"), hex_rgb("#FF6859")
    st_r = MATERIAL_RAMPS["steel"]
    # Two handles bottom-left, pivot center (8,8), two jaws top-right
    handle_pts = [
        (2, 11, grip_m), (3, 10, grip_h), (4, 9, grip_m), (5, 8, grip_d), (2, 12, grip_d), (3, 11, grip_m),
        (4, 13, grip_d), (5, 12, grip_m), (6, 11, grip_h), (7, 10, grip_m), (5, 13, grip_d), (6, 12, grip_d),
    ]
    for px, py, col in handle_pts:
        pliers.putpixel((px, py), (*col, 255))
    pivot_and_jaws = [
        (6, 8, st_r[1]), (7, 7, st_r[3]), (7, 8, st_r[4]), (8, 8, st_r[1]), (8, 9, st_r[0]), (7, 9, st_r[2]),
        # Upper jaw
        (8, 6, st_r[3]), (9, 5, st_r[4]), (10, 4, st_r[3]), (11, 4, st_r[2]), (9, 6, st_r[1]),
        # Lower jaw
        (9, 7, st_r[2]), (10, 7, st_r[3]), (11, 6, st_r[2]), (12, 5, st_r[1]), (10, 8, st_r[0]),
    ]
    for px, py, col in pivot_and_jaws:
        pliers.putpixel((px, py), (*col, 255))
    items["pliers"] = pliers

    # 7. file (锉刀): wooden handle bottom-left + cross-hatched hardened steel blade top-right
    f_im = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    wd_d, wd_m, wd_h = (40, 30, 11), (104, 78, 30), (137, 103, 39)
    for i in range(5):
        hx, hy = 2 + i, 13 - i
        f_im.putpixel((hx, hy), (*wd_h, 255))
        f_im.putpixel((hx + 1, hy), (*wd_m, 255))
        f_im.putpixel((hx, hy + 1), (*wd_d, 255))
    # Collar guard
    f_im.putpixel((6, 8), (*st_r[0], 255))
    f_im.putpixel((7, 9), (*st_r[0], 255))
    # Cross-hatched rasp blade
    for i in range(7):
        bx, by = 7 + i, 8 - i
        c_top = st_r[4] if i % 2 == 0 else st_r[2]
        c_mid = st_r[2] if i % 2 == 0 else st_r[3]
        if 0 <= bx < 16 and 0 <= by < 16:
            f_im.putpixel((bx, by), (*c_top, 255))
        if 0 <= bx + 1 < 16 and 0 <= by < 16:
            f_im.putpixel((bx + 1, by), (*c_mid, 255))
        if 0 <= bx + 1 < 16 and 0 <= by + 1 < 16:
            f_im.putpixel((bx + 1, by + 1), (*st_r[0], 255))
    items["file"] = f_im

    # 8. steel_casing & thundervein_alloy_casing (14x14 armored chassis item icon)
    def _casing_item(ramp: List[RGB], accent: RGB) -> Image.Image:
        c_im = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
        for y in range(1, 15):
            for x in range(1, 15):
                if (x in (1, 14) and y in (1, 14)):
                    continue
                if x in (1, 14) or y in (1, 14):
                    col = ramp[0] if (x == 14 or y == 14) else ramp[3]
                elif x in (2, 13) or y in (2, 13):
                    col = ramp[1] if (x == 13 or y == 13) else ramp[4]
                elif 5 <= x <= 10 and 5 <= y <= 10:
                    # Inner vent grille + glowing core
                    if (x in (6, 9) and 6 <= y <= 9):
                        col = accent
                    elif y % 2 == 0:
                        col = ramp[0]
                    else:
                        col = ramp[2]
                else:
                    col = ramp[2]
                c_im.putpixel((x, y), (*col, 255))
        # 4 corner rivets
        for rx, ry in ((3, 3), (12, 3), (3, 12), (12, 12)):
            c_im.putpixel((rx, ry), (*accent, 255))
        return c_im

    items["steel_casing"] = _casing_item(MATERIAL_RAMPS["steel"], hex_rgb("#9BA8B8"))
    items["thundervein_alloy_casing"] = _casing_item(MATERIAL_RAMPS["thundervein_alloy"], hex_rgb("#29D3FF"))
    items["duskshade_alloy_casing"] = _casing_item(MATERIAL_RAMPS["duskshade_alloy"], hex_rgb("#2EE5B5"))

    # 8b. six_fuel_rod (六联核燃料棒组件：6 根高能铀芯棒 + 钢制定位箍 + 高危红橙端盖)
    six = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    st_d, st_m, st_h = hex_rgb("#1E252E"), hex_rgb("#4C5B6E"), hex_rgb("#9FB2C9")
    hz_d, hz_m, hz_h = hex_rgb("#8F1F18"), hex_rgb("#E83B2E"), hex_rgb("#FF8E6E")
    u_r = MATERIAL_RAMPS["uranium"]
    for y in range(2, 14):
        for x in range(2, 14):
            if (x in (2, 13) and y in (2, 13)):
                continue
            if y in (2, 3, 12, 13):
                # Heavy steel + crimson hazard top/bottom end-caps
                if x in (2, 13) or y in (2, 13):
                    col = st_d if (x == 13 or y == 13) else st_h
                elif y == 3:
                    col = hz_h if x < 7 else (hz_m if x < 11 else hz_d)
                else:
                    col = st_m if x < 9 else st_d
            elif y in (6, 9):
                # Horizontal steel spacer bands locking the 6 fuel rods
                col = st_d if x in (2, 13) else (st_h if x < 6 else (st_m if x < 11 else st_d))
            else:
                # 6 parallel glowing uranium fuel rods (columns 3,5,7,9,11 + glowing highlights)
                if x in (2, 13):
                    col = st_d
                elif x in (3, 5, 7, 9, 11):
                    col = u_r[4] if (y in (4, 7, 10)) else u_r[3]
                elif x in (4, 6, 8, 10, 12):
                    col = u_r[2] if x == 12 else (u_r[1] if y % 2 == 0 else u_r[2])
                else:
                    col = st_d
            six.putpixel((x, y), (*col, 255))
    items["six_fuel_rod"] = six

    # 8c. coolant_bucket (Jappa 质感铁桶 + 荧光冰青冷却液)
    bkt = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    ir = MATERIAL_RAMPS["iron"]
    cl_d, cl_m, cl_h, cl_s = hex_rgb("#0F6B6B"), hex_rgb("#22C9B8"), hex_rgb("#68FFEE"), hex_rgb("#E3FFFC")
    # Curved iron handle (y=2..5)
    for hx, hy, c in [
        (6, 2, ir[2]), (7, 2, ir[3]), (8, 2, ir[3]), (9, 2, ir[2]),
        (5, 3, ir[2]), (10, 3, ir[1]), (4, 4, ir[1]), (11, 4, ir[0]),
    ]:
        bkt.putpixel((hx, hy), (*c, 255))
    # Bucket metallic body + glowing cryo-coolant top pool
    for y in range(4, 15):
        half_w = 5 if y <= 8 else (4 if y <= 12 else 3)
        x_lo = 8 - half_w
        x_hi = 7 + half_w
        for x in range(x_lo, x_hi + 1):
            if y == 4:
                c = ir[1] if x in (x_lo, x_hi) else (ir[4] if x < 8 else ir[2])
            elif y in (5, 6, 7) and x_lo < x < x_hi:
                # Glowing cryo-coolant liquid surface inside bucket rim
                if y == 5:
                    c = cl_s if x in (5, 6, 7) else (cl_h if x < 10 else cl_m)
                elif y == 6:
                    c = cl_h if x < 8 else cl_m
                else:
                    c = cl_m if x < 9 else cl_d
            elif x == x_lo:
                c = ir[1] if y > 11 else ir[3]
            elif x == x_hi or y == 14:
                c = ir[0]
            else:
                # Metallic horizontal sheen across curved bucket wall
                d = (x - 6.0) / max(1.0, float(half_w))
                t = max(0.14, min(0.95, 0.78 - abs(d + 0.35) * 0.55 - (y - 7) * 0.03))
                c = sample_ramp(ir, t)
                # Subtle cyan reflection strip under rim at y=8
                if y == 8 and x_lo + 1 <= x <= x_hi - 1:
                    c = lerp_rgb(c, cl_h, 0.25)
            bkt.putpixel((x, y), (*c, 255))
    items["coolant_bucket"] = bkt

    # 8d. fluorite_dust (萤石粉：基于项目 Jappa 多色阶粉尘模板重映射到翠青荧光色阶)
    fluorite_ramp = [
        hex_rgb("#124A34"), hex_rgb("#218C62"), hex_rgb("#4AE09E"), hex_rgb("#96FFD2"), hex_rgb("#EDFFF7")
    ]
    items["fluorite_dust"] = remap_template(tpl_dust, fluorite_ramp, spark=hex_rgb("#D6FFF5"), spark_seed=777)

    # 9. mass_clump & antimatter_clump
    def _orb_item(core_ramp: List[RGB], halo: RGB) -> Image.Image:
        orb = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
        for y in range(16):
            for x in range(16):
                d = math.hypot(x - 7.5, y - 7.5)
                if d > 6.3:
                    continue
                if d > 5.2:
                    if (x + y) % 2 == 0:
                        orb.putpixel((x, y), (*halo, 210))
                else:
                    light = 1.0 - (math.hypot(x - 6.0, y - 5.8) / 7.5)
                    c = sample_ramp(core_ramp, max(0.05, min(1.0, light)))
                    orb.putpixel((x, y), (*c, 255))
        return orb

    items["mass_clump"] = _orb_item(
        [hex_rgb("#090B12"), hex_rgb("#182036"), hex_rgb("#324675"), hex_rgb("#688CE0"), hex_rgb("#D9E8FF")],
        hex_rgb("#4668B8"),
    )
    items["antimatter_clump"] = _orb_item(
        [hex_rgb("#1C0626"), hex_rgb("#52105E"), hex_rgb("#B825A6"), hex_rgb("#FF66E8"), hex_rgb("#FFFFFF")],
        hex_rgb("#29F2FF"),
    )

    return items


def build_clean_stone_base(copper_ore: Image.Image) -> Image.Image:
    """Extract a 100% pure 4-tone vanilla stone 16x16 canvas from copper_ore.png."""
    stone_tones = [(104, 104, 104), (116, 116, 116), (127, 127, 127), (143, 143, 143)]
    src = copper_ore.convert("RGBA")
    base = Image.new("RGBA", (16, 16), (127, 127, 127, 255))
    rng = random.Random(2044)
    for y in range(16):
        for x in range(16):
            r, g, b, _ = src.getpixel((x, y))
            if r == g == b and (r, g, b) in stone_tones:
                base.putpixel((x, y), (r, g, b, 255))
            else:
                # Fill former copper vein pixel with natural stone texture
                pick = stone_tones[(x * 3 + y * 5 + rng.randint(0, 2)) % len(stone_tones)]
                base.putpixel((x, y), (*pick, 255))
    return base


def make_ore_block(stone_base: Image.Image, mat: str, seed: int, crystalline: bool = False) -> Image.Image:
    """Paint authentic Jappa-shaded mineral veins onto vanilla stone."""
    img = stone_base.copy()
    ramp = MATERIAL_RAMPS[mat]
    rng = random.Random(seed)

    # Place 5~6 organic mineral clusters avoiding 1px outer border where possible so tiling looks natural
    centers: List[Tuple[int, int]] = []
    candidates = [
        (3, 3), (8, 2), (12, 4), (4, 8), (9, 7), (13, 9), (3, 12), (8, 12), (12, 13)
    ]
    rng.shuffle(candidates)
    for cx, cy in candidates[:6]:
        jx = max(1, min(14, cx + rng.choice([-1, 0, 1])))
        jy = max(1, min(14, cy + rng.choice([-1, 0, 1])))
        centers.append((jx, jy))

    vein_pixels = set()
    for cx, cy in centers:
        vein_pixels.add((cx, cy))
        vein_pixels.add((min(14, cx + 1), cy))
        if crystalline:
            vein_pixels.add((cx, max(1, cy - 1)))
            if rng.random() < 0.65:
                vein_pixels.add((min(14, cx + 1), max(1, cy - 1)))
        else:
            vein_pixels.add((max(1, cx - 1), min(14, cy + 1)))
            if rng.random() < 0.7:
                vein_pixels.add((cx, min(14, cy + 1)))

    for vx, vy in sorted(vein_pixels):
        # Top-left pixels of each cluster catch specular highlight; bottom-right gets deep shadow
        has_top = (vx, vy - 1) in vein_pixels
        has_left = (vx - 1, vy) in vein_pixels
        has_bot = (vx, vy + 1) in vein_pixels
        has_right = (vx + 1, vy) in vein_pixels
        if not has_top and not has_left:
            col = ramp[4] if rng.random() < 0.55 else ramp[3]
        elif not has_bot and not has_right:
            col = ramp[0]
        elif not has_bot:
            col = ramp[1]
        else:
            col = ramp[2]
        img.putpixel((vx, vy), (*col, 255))
        # Subtle dark stone crevice right below mineral nugget (classic Jappa ore depth trick!)
        if vy + 1 < 16 and (vx, vy + 1) not in vein_pixels:
            img.putpixel((vx, vy + 1), (96, 96, 96, 255))

    return img


def _nmm_glint_curve(d: float) -> float:
    """
    Non-Metallic Metal (NMM) 45-degree specular reflection profile (zero marble noise!).
    Produces a bright primary gleam, adjacent dark mirror-horizon core, and secondary bounce glint.
    """
    # Primary sharp specular band around d = -3.0
    g1 = math.exp(-((d + 3.0) / 2.4) ** 2) * 0.46
    # Adjacent dark metallic core reflection around d = +2.2 (key to chrome/metal illusion!)
    dip = -math.exp(-((d - 2.2) / 2.6) ** 2) * 0.24
    # Secondary narrow specular streak around d = +6.5
    g2 = math.exp(-((d - 6.5) / 1.7) ** 2) * 0.28
    # Gentle overall top-left -> bottom-right directional falloff
    base = 0.54 - d * 0.008
    return max(0.06, min(0.99, base + g1 + dip + g2))


def make_metal_storage_block(mat: str, style: str = "bullion") -> Image.Image:
    """
    Hand-crafted 16x16 Jappa-style metallic storage block with anisotropic 45-degree specular
    reflections, crisp machined bevels, and structural metal seams (0% blotchy marble noise).
    """
    ramp = MATERIAL_RAMPS[mat]
    spark = ALLOY_SPARK_COLORS.get(mat)
    img = Image.new("RGBA", (16, 16), (0, 0, 0, 255))

    def put_t(x: int, y: int, t: float) -> None:
        c = sample_ramp(ramp, max(0.0, min(1.0, t)))
        img.putpixel((x, y), (*c, 255))

    if style == "bullion":
        # Classic Gold/Diamond-style stepped bullion bevel + mirror-polished NMM face
        for y in range(16):
            # Subtle coherent horizontal brushed-metal micro-sheen (anisotropic, never blotchy)
            brush = 0.025 if (y % 3 == 0) else (-0.015 if (y % 3 == 2) else 0.0)
            for x in range(16):
                d = (x - 7.5) + (y - 7.5)
                if x == 0 or y == 0:
                    t = 0.28 if (x == 15 or y == 15) else 0.72
                elif x == 15 or y == 15:
                    t = 0.06
                elif x == 1 or y == 1:
                    if x == 14 or y == 14:
                        t = 0.42
                    else:
                        # Bright top/left machined chamfer peaking near top-left corner
                        t = min(0.99, 0.86 + max(0.0, (12 - (x + y)) * 0.012))
                elif x == 14 or y == 14:
                    t = 0.16
                elif x == 2 or y == 2:
                    # Crisp recessed inner bevel groove (dark top/left, bright bounce bottom/right)
                    t = 0.26 if (x < 13 and y < 13) else 0.46
                elif x == 13 or y == 13:
                    t = 0.76  # Inner bottom-right catch-light rim!
                else:
                    # Central mirror-polished metal face (3..12 x 3..12)
                    t = _nmm_glint_curve(d) + brush
                put_t(x, y, t)
        # Sharp white-metal corner glint at (1,1), (2,1), (1,2) and inner catch-light at (3,3)
        put_t(1, 1, 0.99)
        put_t(2, 1, 0.96)
        put_t(1, 2, 0.96)
        put_t(3, 3, 0.95)
        put_t(0, 0, 0.42)
        put_t(15, 15, 0.02)

    elif style == "quad_plate":
        # Cut-Copper / Industrial precision 2x2 riveted sheet-metal plates with per-plate 45-deg gleam
        for py in range(2):
            for px in range(2):
                x0, y0 = px * 8, py * 8
                for ly in range(8):
                    brush = 0.02 if (ly in (2, 5)) else 0.0
                    for lx in range(8):
                        x, y = x0 + lx, y0 + ly
                        d = (lx - 3.5) + (ly - 3.5)
                        if lx == 0 and ly == 0:
                            t = 0.97
                        elif lx == 7 or ly == 7:
                            t = 0.08 if (lx == 7 and ly == 7) else 0.16
                        elif lx == 0 or ly == 0:
                            t = 0.88 - (lx + ly) * 0.02
                        else:
                            t = _nmm_glint_curve(d * 1.45) + brush
                        put_t(x, y, t)
                # Recessed corner rivet on each machined sub-plate
                put_t(x0 + 6, y0 + 1, 0.24)
                put_t(x0 + 1, y0 + 6, 0.24)
        # Extra global outer frame polish so 16x16 block tiles cleanly with strong depth
        for i in range(16):
            if i not in (7, 15):
                put_t(i, 0, min(0.98, 0.92 - i * 0.01))
                put_t(0, i, min(0.98, 0.92 - i * 0.01))
            put_t(i, 15, 0.05)
            put_t(15, i, 0.05)

    elif style == "forged_bars":
        # Vanilla Iron-Block-inspired continuous horizontal rolled steel/metal ribs inside a machined bevel frame (no brick joints!)
        for y in range(16):
            for x in range(16):
                d = (x - 7.5) + (y - 7.5) * 0.75
                sheen = _nmm_glint_curve(d)
                if x == 0 or y == 0:
                    t = 0.30 if (x == 15 or y == 15) else 0.80
                elif x == 15 or y == 15:
                    t = 0.06
                elif x == 1 or y == 1:
                    t = 0.22 if (x == 14 or y == 14) else min(0.98, 0.88 - (x + y) * 0.008)
                elif x == 14 or y == 14:
                    t = 0.16
                else:
                    # Continuous horizontal rolled-metal corrugation grooves at y=5, 8, 11
                    if y in (5, 8, 11):
                        t = max(0.14, sheen - 0.24)
                    elif y in (6, 9, 12):
                        t = min(0.98, sheen + 0.20)
                    else:
                        t = sheen
                put_t(x, y, t)
        # 4 crisp industrial hex-bolt heads in the corners
        for bx, by in ((2, 2), (13, 2), (2, 13), (13, 13)):
            put_t(bx, by, 0.18)
            put_t(bx, max(1, by - 1), 0.92)
        put_t(1, 1, 0.99)

    elif style == "singularity_alloy":
        # Annihilation Alloy Block: Violet-magenta mirror-forged armor plate with X-phase energy inlays
        img = make_metal_storage_block(mat, style="bullion")
        glow = spark if spark else ramp[4]
        glow_hi = lerp_rgb(glow, (255, 255, 255), 0.65)
        for i in range(3, 13):
            if i not in (7, 8):
                img.putpixel((i, i), (*glow, 255))
                img.putpixel((i, 15 - i), (*glow, 255))
        for cx, cy in ((7, 7), (8, 7), (7, 8), (8, 8)):
            img.putpixel((cx, cy), (*glow_hi, 255))

    elif style == "singularity_core":
        # Annihilation Singularity Block: Pitch-dark chrome containment frame around a glowing event-horizon ring
        img = make_metal_storage_block(mat, style="bullion")
        crimson = hex_rgb("#FF2E55")
        violet = hex_rgb("#C966FF")
        white_hot = hex_rgb("#FFF0F5")
        for y in range(4, 12):
            for x in range(4, 12):
                dist = math.hypot(x - 7.5, y - 7.5)
                if dist < 1.6:
                    img.putpixel((x, y), (6, 4, 10, 255))  # Black-hole singularity core
                elif dist < 2.6:
                    img.putpixel((x, y), (*white_hot, 255) if (x + y) % 2 == 0 else (*crimson, 255))
                elif dist < 3.6:
                    img.putpixel((x, y), (*violet, 255))

    elif style == "alloy_vein":
        # Thundervein Alloy Block: Gold-amber NMM bullion + crackling electric-cyan diagonal lightning veins
        img = make_metal_storage_block(mat, style="bullion")
        glow = spark if spark else ramp[4]
        glow_hi = lerp_rgb(glow, (255, 255, 255), 0.55)
        bolt_pts = [(4, 11), (5, 10), (6, 9), (6, 8), (7, 8), (8, 7), (9, 7), (9, 6), (10, 5), (11, 4)]
        for bx, by in bolt_pts:
            img.putpixel((bx, by), (*glow_hi, 255) if (bx in (7, 8)) else (*glow, 255))
        for rx, ry in ((3, 3), (12, 3), (3, 12), (12, 12)):
            img.putpixel((rx, ry), (*glow, 255))

    elif style == "alloy_quad":
        # Duskshade Alloy Block: Abyssal steel-teal quad-plate + luminous mint-cyan containment cross pins
        img = make_metal_storage_block(mat, style="quad_plate")
        glow = spark if spark else ramp[4]
        for px, py in ((6, 1), (1, 6), (14, 1), (9, 6), (6, 9), (1, 14), (14, 9), (9, 14)):
            img.putpixel((px, py), (*glow, 255))
        for cx, cy in ((7, 7), (8, 7), (7, 8), (8, 8)):
            img.putpixel((cx, cy), (*lerp_rgb(glow, (255, 255, 255), 0.45), 255))

    elif style == "alloy_star":
        # Starheart Alloy Block: Radiant solar-gold bullion + white-gold 4-point star flare core
        img = make_metal_storage_block(mat, style="bullion")
        glow = spark if spark else ramp[4]
        white = (255, 255, 240, 255)
        for i in range(4, 12):
            c = white if i in (7, 8) else (*glow, 255)
            img.putpixel((i, 7), c)
            img.putpixel((i, 8), c)
            img.putpixel((7, i), c)
            img.putpixel((8, i), c)
        for cx, cy in ((6, 6), (9, 6), (6, 9), (9, 9)):
            img.putpixel((cx, cy), (*glow, 255))

    elif style == "alloy_void":
        # Voidreach Alloy Block: Deep void-violet corrugated armor + glowing magenta rift diamond
        img = make_metal_storage_block(mat, style="forged_bars")
        glow = spark if spark else ramp[4]
        glow_hi = lerp_rgb(glow, (255, 255, 255), 0.55)
        for dy in range(-3, 4):
            for dx in range(-3, 4):
                d = abs(dx) + abs(dy)
                if d == 3:
                    img.putpixel((7 + dx if dx <= 0 else 8 + dx - 1, 7 + dy if dy <= 0 else 8 + dy - 1), (*glow, 255))
        for cx, cy in ((7, 7), (8, 7), (7, 8), (8, 8)):
            img.putpixel((cx, cy), (*glow_hi, 255))

    return img


def _ueg_chassis_base(accent: RGB, accent_hi: RGB, tier: int = 0) -> Image.Image:
    """Render a detailed 16x16 UEG dark-gunmetal beveled industrial machine block chassis."""
    img = Image.new("RGBA", (16, 16), (0, 0, 0, 255))
    c_edge_dark = (14, 18, 24, 255)
    c_edge_top = (64, 76, 92, 255)
    c_plate_hi = (46, 55, 68, 255)
    c_plate = (31, 38, 48, 255)
    c_plate_lo = (22, 27, 35, 255)
    c_well = (11, 14, 20, 255)

    for y in range(16):
        for x in range(16):
            if x == 0 or y == 0:
                col = c_edge_top if (x < 15 and y < 15) else c_edge_dark
            elif x == 15 or y == 15:
                col = c_edge_dark
            elif y <= 3:
                col = c_plate_hi if y == 1 else c_plate
            elif y >= 13:
                col = c_plate_lo
            else:
                # Subtle vertical brushed metal gradient
                col = c_plate_hi if x in (1, 14) else c_plate
            img.putpixel((x, y), col)

    # 45-degree dark chamfer notches at outer corners + rivets
    for cx, cy in ((0, 0), (15, 0), (0, 15), (15, 15)):
        img.putpixel((cx, cy), (8, 10, 14, 255))
    for rx, ry in ((2, 2), (13, 2), (2, 13), (13, 13)):
        img.putpixel((rx, ry), (16, 20, 27, 255))

    # Top status header strip (x=4..11, y=2) with tier pips (1..5)
    for tx in range(4, 12):
        img.putpixel((tx, 2), (15, 19, 26, 255))
    if tier > 0:
        start_x = 8 - tier
        for p in range(tier):
            px = start_x + p * 2
            if 4 <= px <= 11:
                img.putpixel((px, 2), (*accent_hi, 255))
    else:
        for tx in range(6, 10):
            img.putpixel((tx, 2), (*accent, 255))

    # Central recessed viewport well (x=3..12, y=4..12)
    draw = ImageDraw.Draw(img)
    draw.rectangle([3, 4, 12, 12], fill=c_well, outline=(48, 58, 72, 255))
    # Accent corner ticks on bottom hazard rail (y=14)
    for hx in (4, 5, 10, 11):
        img.putpixel((hx, 14), (*accent, 255))

    return img


def make_tiered_machine_block(family: str, tier: int) -> Image.Image:
    accent, accent_hi = TIER_ACCENTS[tier]
    img = _ueg_chassis_base(accent, accent_hi, tier=tier)
    steel_hi = (156, 170, 188, 255)
    steel_mid = (96, 110, 126, 255)
    acc = (*accent, 255)
    acc_hi = (*accent_hi, 255)

    if family == "crusher":
        # Interlocking upper & lower crusher jaw teeth + glowing pulverized ore core
        for x in (4, 6, 8, 10):
            img.putpixel((x, 5), steel_hi)
            img.putpixel((x + 1, 5), steel_mid)
            img.putpixel((x, 6), steel_mid)
        for x in (5, 7, 9, 11):
            img.putpixel((x, 11), steel_mid)
            img.putpixel((x, 10), steel_hi)
        for x in range(5, 11):
            img.putpixel((x, 8), acc_hi if x in (7, 8) else acc)

    elif family == "plate_press":
        # Upper & lower heavy hydraulic press rams clamping a glowing metal plate
        for x in range(5, 11):
            img.putpixel((x, 5), steel_mid)
            img.putpixel((x, 6), steel_hi)
            img.putpixel((x, 10), steel_hi)
            img.putpixel((x, 11), steel_mid)
            img.putpixel((x, 8), acc_hi if 6 <= x <= 9 else acc)
        img.putpixel((7, 5), acc)
        img.putpixel((8, 5), acc)

    elif family == "gear_cutter":
        # Precision toothed circular saw/gear + laser cutting point
        ring = [(7, 5), (8, 5), (10, 7), (10, 8), (8, 11), (7, 11), (5, 8), (5, 7),
                (6, 6), (9, 6), (6, 10), (9, 10), (6, 7), (9, 7), (6, 9), (9, 9)]
        for gx, gy in ring:
            img.putpixel((gx, gy), steel_hi if gy <= 7 else steel_mid)
        img.putpixel((7, 8), acc_hi)
        img.putpixel((8, 8), acc_hi)
        img.putpixel((7, 7), acc)
        img.putpixel((8, 9), acc)

    elif family == "coil_former":
        # Twin vertical electromagnetic winding bobbins + central plasma arc
        for sx in (5, 10):
            for sy in range(5, 12):
                img.putpixel((sx, sy), steel_hi if sy in (5, 11) else acc)
                img.putpixel((sx + (1 if sx == 5 else -1), sy), steel_mid if sy in (5, 11) else acc_hi)
        img.putpixel((7, 8), acc_hi)
        img.putpixel((8, 8), acc_hi)

    elif family == "electric_furnace":
        # 3 glowing horizontal arc-heating bars inside insulated chamber
        for ry in (6, 8, 10):
            for rx in range(5, 11):
                img.putpixel((rx, ry), acc_hi if 6 <= rx <= 9 else acc)
                if ry < 10:
                    img.putpixel((rx, ry + 1), (26, 20, 28, 255))

    elif family == "alloy_smelter":
        # Twin upper crucibles pouring molten streams into central ingot mold
        for cx in (5, 9):
            img.putpixel((cx, 5), steel_mid)
            img.putpixel((cx + 1, 5), steel_mid)
            img.putpixel((cx, 6), acc_hi)
            img.putpixel((cx + 1, 6), acc)
            img.putpixel((cx + (1 if cx == 5 else 0), 7), acc)
            img.putpixel((cx + (1 if cx == 5 else 0), 8), acc_hi)
        for mx in range(6, 10):
            img.putpixel((mx, 10), acc_hi if mx in (7, 8) else acc)
            img.putpixel((mx, 11), steel_mid)

    return img


def make_special_blocks() -> Dict[str, Image.Image]:
    blocks: Dict[str, Image.Image] = {}

    # 1. furnace_generator (E1 amber firebox grate + glowing coal embers)
    fg_acc, fg_hi = TIER_ACCENTS[1]
    fg = _ueg_chassis_base(fg_acc, fg_hi, tier=1)
    for y in range(6, 12):
        for x in range(5, 11):
            if x % 2 == 1 and y <= 8:
                fg.putpixel((x, y), (62, 70, 82, 255))
            elif y >= 9:
                fg.putpixel((x, y), (*fg_hi, 255) if (x + y) % 2 == 0 else (*fg_acc, 255))
    blocks["furnace_generator"] = fg

    # 2. centrifuge (E2 cyan isotope rotor)
    c_acc, c_hi = TIER_ACCENTS[2]
    cent = _ueg_chassis_base(c_acc, c_hi, tier=2)
    for px, py in ((7, 5), (8, 5), (5, 9), (6, 10), (10, 9), (9, 10), (7, 7), (8, 7), (7, 8), (8, 8)):
        cent.putpixel((px, py), (*c_hi, 255) if (px in (7, 8) and py in (7, 8)) else (*c_acc, 255))
    blocks["centrifuge"] = cent

    # 3. fuel_assembler (E2 cyan robotic clamp + glowing green nuclear fuel rod)
    fa = _ueg_chassis_base(c_acc, c_hi, tier=2)
    for y in range(5, 12):
        fa.putpixel((7, y), hex_rgba("#58B835") if y in (5, 11) else hex_rgba("#96F257"))
        fa.putpixel((8, y), hex_rgba("#316E22") if y in (5, 11) else hex_rgba("#58B835"))
    for x in (5, 6, 9, 10):
        fa.putpixel((x, 8), (*c_hi, 255))
    blocks["fuel_assembler"] = fa

    # 4. fission_reactor_controller (UEG reactor master screen + Cherenkov core + hazard stripes)
    fr = _ueg_chassis_base(c_acc, c_hi, tier=0)
    # Trefoil / nuclear core display inside well
    core_pts = [(7, 6), (8, 6), (6, 8), (9, 8), (7, 10), (8, 10)]
    for px, py in core_pts:
        fr.putpixel((px, py), hex_rgba("#96F257"))
    fr.putpixel((7, 8), (255, 255, 255, 255))
    fr.putpixel((8, 8), (*c_hi, 255))
    for hx in range(3, 13):
        fr.putpixel((hx, 14), hex_rgba("#FF9F1C") if hx % 2 == 0 else (20, 24, 30, 255))
    blocks["fission_reactor_controller"] = fr

    # 5. reactor_casing (Seamless heavy radiation-shielded lead-steel armor plating)
    rc = Image.new("RGBA", (16, 16), (0, 0, 0, 255))
    r_ramp = [hex_rgb("#161D26"), hex_rgb("#263240"), hex_rgb("#3B4C5E"), hex_rgb("#566C82"), hex_rgb("#7D97B0")]
    for y in range(16):
        for x in range(16):
            if x == 0 or y == 0:
                c = r_ramp[3] if (x < 15 and y < 15) else r_ramp[0]
            elif x == 15 or y == 15:
                c = r_ramp[0]
            elif x in (1, 14) or y in (1, 14):
                c = r_ramp[1] if (x == 14 or y == 14) else r_ramp[2]
            elif x == 7 or x == 8 or y == 7 or y == 8:
                # Subtle structural cross-rib seam
                c = r_ramp[1] if (x == 8 or y == 8) else r_ramp[2]
            else:
                c = r_ramp[2] if (x + y) % 5 != 0 else r_ramp[3]
            rc.putpixel((x, y), (*c, 255))
    for bx, by in ((2, 2), (13, 2), (2, 13), (13, 13)):
        rc.putpixel((bx, by), (*r_ramp[0], 255))
        rc.putpixel((bx, by - 1 if by > 2 else by + 1), (*r_ramp[4], 255))
    blocks["reactor_casing"] = rc

    # Helper for reactor ports built directly on reactor_casing so the 3x3x3 multiblock blends seamlessly!
    def _port_on_casing(ring_col: RGB, core_col: RGB, symbol: str) -> Image.Image:
        p = rc.copy()
        draw = ImageDraw.Draw(p)
        draw.rectangle([4, 4, 11, 11], fill=(12, 16, 22, 255), outline=(*ring_col, 255))
        p.putpixel((4, 4), (*r_ramp[1], 255))
        p.putpixel((11, 4), (*r_ramp[1], 255))
        p.putpixel((4, 11), (*r_ramp[1], 255))
        p.putpixel((11, 11), (*r_ramp[1], 255))
        if symbol == "fuel_in":
            # Glowing green fuel rod socket + inward arrow
            for x in range(6, 10):
                p.putpixel((x, 8), (*core_col, 255))
            p.putpixel((7, 6), (*core_col, 255))
            p.putpixel((8, 6), (*core_col, 255))
            p.putpixel((7, 7), (255, 255, 255, 255))
            p.putpixel((8, 7), (255, 255, 255, 255))
            p.putpixel((6, 7), (*ring_col, 255))
            p.putpixel((9, 7), (*ring_col, 255))
        elif symbol == "waste_out":
            # Amber-red hazard waste socket + downward/outward arrow
            for x in range(6, 10):
                p.putpixel((x, 7), (*ring_col, 255))
            p.putpixel((6, 8), (*core_col, 255))
            p.putpixel((9, 8), (*core_col, 255))
            p.putpixel((7, 8), (255, 220, 160, 255))
            p.putpixel((8, 8), (255, 220, 160, 255))
            p.putpixel((7, 9), (*core_col, 255))
            p.putpixel((8, 9), (*core_col, 255))
        elif symbol == "energy":
            # High-voltage lightning busbar
            bolt = [(8, 5), (7, 6), (6, 7), (7, 7), (8, 7), (7, 8), (8, 8), (9, 8), (8, 9), (7, 10)]
            for bx, by in bolt:
                p.putpixel((bx, by), (255, 255, 255, 255) if (bx, by) in ((7, 7), (8, 8)) else (*core_col, 255))
        elif symbol == "coolant":
            # Pressurized hydro-coolant intake valve
            for y in range(6, 10):
                for x in range(6, 10):
                    p.putpixel((x, y), (*core_col, 255) if y >= 8 else (20, 46, 68, 255))
            p.putpixel((7, 7), (220, 250, 255, 255))
            p.putpixel((8, 8), (220, 250, 255, 255))
        return p

    blocks["reactor_fuel_port"] = _port_on_casing(hex_rgb("#58B835"), hex_rgb("#96F257"), "fuel_in")
    blocks["reactor_waste_port"] = _port_on_casing(hex_rgb("#E06D1B"), hex_rgb("#FFB020"), "waste_out")
    blocks["reactor_energy_port"] = _port_on_casing(hex_rgb("#29D3FF"), hex_rgb("#99F0FF"), "energy")
    blocks["coolant_port"] = _port_on_casing(hex_rgb("#1E96FF"), hex_rgb("#70DCFF"), "coolant")

    # 6. infinite_energy & infinite_water (Creative / Endgame utility blocks)
    ie = _ueg_chassis_base(hex_rgb("#FF47D1"), hex_rgb("#FFB3F0"), tier=5)
    for y in range(5, 12):
        for x in range(4, 12):
            d = math.hypot(x - 7.5, y - 8.0)
            if d < 1.6:
                ie.putpixel((x, y), (255, 255, 255, 255))
            elif d < 3.2:
                ie.putpixel((x, y), hex_rgba("#FF47D1") if (x + y) % 2 == 0 else hex_rgba("#B366FF"))
    blocks["infinite_energy"] = ie

    iw = _ueg_chassis_base(hex_rgb("#29B8FF"), hex_rgb("#99E6FF"), tier=2)
    for y in range(5, 12):
        for x in range(4, 12):
            wave = math.sin(x * 0.9 + y * 0.6)
            col = hex_rgba("#E0FAFF") if wave > 0.65 else (hex_rgba("#29B8FF") if wave > -0.2 else hex_rgba("#12588C"))
            iw.putpixel((x, y), col)
    blocks["infinite_water"] = iw

    # 7. coolant_processor (E2 冷却液加工器：左水右冷却液双液位玻璃窗 + 中央萤石混合桥)
    cp = _ueg_chassis_base(hex_rgb("#2CEAD4"), hex_rgb("#A6FFF5"), tier=2)
    for y in range(5, 12):
        # Left water column (x=4..6)
        for x in (4, 5, 6):
            cp.putpixel((x, y), hex_rgba("#8CD4FF") if y == 6 else (hex_rgba("#2B95FF") if y >= 7 else (15, 28, 42, 255)))
        # Right processed cryo-coolant column (x=9..11)
        for x in (9, 10, 11):
            cp.putpixel((x, y), hex_rgba("#C8FFF8") if y == 6 else (hex_rgba("#2CEAD4") if y >= 7 else (12, 34, 38, 255)))
    # Central fluorite mixing chamber bridge (x=7..8)
    for y in (7, 8, 9):
        cp.putpixel((7, y), hex_rgba("#5DF2B4") if y == 8 else (38, 52, 66, 255))
        cp.putpixel((8, y), hex_rgba("#D6FFF5") if y == 8 else (38, 52, 66, 255))
    blocks["coolant_processor"] = cp

    # 8. infinite_coolant (创造无线冷却液源：荧光冰青涡旋能量核心)
    ic = _ueg_chassis_base(hex_rgb("#2CEAD4"), hex_rgb("#B8FFF6"), tier=2)
    for y in range(5, 12):
        for x in range(4, 12):
            d = math.hypot(x - 7.5, y - 8.0)
            wave = math.sin(x * 0.85 - y * 0.7)
            if d < 1.5:
                col = hex_rgba("#EDFFFD")
            elif wave > 0.5:
                col = hex_rgba("#8CFFF2")
            elif wave > -0.25:
                col = hex_rgba("#22C9B8")
            else:
                col = hex_rgba("#0E5454")
            ic.putpixel((x, y), col)
    blocks["infinite_coolant"] = ic

    return blocks


def main() -> None:
    ITEM_TEX_DIR.mkdir(parents=True, exist_ok=True)
    BLOCK_TEX_DIR.mkdir(parents=True, exist_ok=True)
    GEN_ITEM_MODEL_DIR.mkdir(parents=True, exist_ok=True)

    # Load existing authentic Jappa templates
    tpl_ingot = Image.open(ITEM_TEX_DIR / "silver_ingot.png")
    tpl_nugget = Image.open(ITEM_TEX_DIR / "silver_nugget.png")
    tpl_dust = Image.open(ITEM_TEX_DIR / "silver_dust.png")
    tpl_plate = Image.open(ITEM_TEX_DIR / "silver_plate.png")
    tpl_gear = Image.open(ITEM_TEX_DIR / "silver_gear.png")
    tpl_copper_ore = Image.open(BLOCK_TEX_DIR / "copper_ore.png")
    tpl_copper_block = Image.open(BLOCK_TEX_DIR / "copper_block.png")

    written_items = 0
    written_models = 0
    written_blocks = 0

    # ------------------------------------------------------------------
    # 1. Generate ALL 55 missing item PNGs (NEVER overwrite existing 70!)
    # ------------------------------------------------------------------
    missing_sets = ["cobalt", "thundervein_alloy", "duskshade_alloy", "starheart_alloy", "voidreach_alloy"]
    for idx, mat in enumerate(missing_sets):
        ramp = MATERIAL_RAMPS[mat]
        spark = ALLOY_SPARK_COLORS.get(mat)
        forms = [
            ("ingot", tpl_ingot),
            ("nugget", tpl_nugget),
            ("dust", tpl_dust),
            ("plate", tpl_plate),
        ]
        for suffix, tpl in forms:
            out_path = ITEM_TEX_DIR / f"{mat}_{suffix}.png"
            im = remap_template(tpl, ramp, spark=spark, spark_seed=100 + idx * 13 + len(suffix))
            im.save(out_path, format="PNG")
            written_items += 1

        gear_path = ITEM_TEX_DIR / f"{mat}_gear.png"
        make_gear_item(mat, tpl_gear).save(gear_path, format="PNG")
        written_items += 1

    # Missing iron_gear
    make_gear_item("iron", tpl_gear).save(ITEM_TEX_DIR / "iron_gear.png", format="PNG")
    written_items += 1

    # All 18 coils
    coil_mats = [
        "copper", "tin", "silver", "aluminium", "lead", "nickel", "cobalt",
        "chromium", "tungsten", "lithium", "steel", "iron", "gold",
        "thundervein_alloy", "duskshade_alloy", "starheart_alloy", "voidreach_alloy", "annihilation_alloy",
    ]
    for mat in coil_mats:
        make_coil_item(mat).save(ITEM_TEX_DIR / f"{mat}_coil.png", format="PNG")
        written_items += 1

    # Nuclear, tools, casings, coolant, and clumps (15 items)
    for item_id, im in make_nuclear_and_special_items(tpl_dust).items():
        im.save(ITEM_TEX_DIR / f"{item_id}.png", format="PNG")
        written_items += 1

    # ------------------------------------------------------------------
    # 2. Generate ALL 13 missing item model JSONs
    # ------------------------------------------------------------------
    missing_model_ids = [
        "cobalt_ingot", "cobalt_nugget", "cobalt_dust", "cobalt_plate", "cobalt_gear", "cobalt_coil",
        "enriched_uranium", "depleted_uranium", "empty_fuel_rod", "fuel_rod", "spent_fuel_rod",
        "steel_casing", "thundervein_alloy_casing",
    ]
    for iid in missing_model_ids:
        mpath = GEN_ITEM_MODEL_DIR / f"{iid}.json"
        if not mpath.exists():
            payload = {
                "parent": "minecraft:item/generated",
                "textures": {"layer0": f"annihilation:item/{iid}"},
            }
            mpath.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
            written_models += 1

    # ------------------------------------------------------------------
    # 3. Upgrade ALL 63 placeholder block PNGs
    # ------------------------------------------------------------------
    stone_base = build_clean_stone_base(tpl_copper_ore)
    ore_specs = [
        ("tin_ore", "tin", 101, False),
        ("silver_ore", "silver", 202, False),
        ("aluminium_ore", "aluminium", 303, False),
        ("lead_ore", "lead", 404, False),
        ("nickel_ore", "nickel", 505, False),
        ("cobalt_ore", "cobalt", 606, True),
        ("chromium_ore", "chromium", 707, True),
        ("tungsten_ore", "tungsten", 808, False),
        ("uranium_ore", "uranium", 909, True),
        ("lithium_ore", "lithium", 1010, True),
    ]
    for block_id, mat, seed, cryst in ore_specs:
        make_ore_block(stone_base, mat, seed, crystalline=cryst).save(BLOCK_TEX_DIR / f"{block_id}.png", format="PNG")
        written_blocks += 1

    storage_blocks = [
        ("copper_block", "copper", "quad_plate"),
        ("tin_block", "tin", "bullion"),
        ("silver_block", "silver", "bullion"),
        ("aluminium_block", "aluminium", "quad_plate"),
        ("lead_block", "lead", "forged_bars"),
        ("nickel_block", "nickel", "bullion"),
        ("cobalt_block", "cobalt", "bullion"),
        ("chromium_block", "chromium", "bullion"),
        ("tungsten_block", "tungsten", "forged_bars"),
        ("lithium_block", "lithium", "quad_plate"),
        ("steel_block", "steel", "forged_bars"),
        ("thundervein_alloy_block", "thundervein_alloy", "alloy_vein"),
        ("duskshade_alloy_block", "duskshade_alloy", "alloy_quad"),
        ("starheart_alloy_block", "starheart_alloy", "alloy_star"),
        ("voidreach_alloy_block", "voidreach_alloy", "alloy_void"),
        ("annihilation_block", "annihilation", "singularity_core"),
        ("annihilation_alloy_block", "annihilation_alloy", "singularity_alloy"),
    ]
    for block_id, mat, style in storage_blocks:
        make_metal_storage_block(mat, style=style).save(BLOCK_TEX_DIR / f"{block_id}.png", format="PNG")
        written_blocks += 1

    families = ["crusher", "plate_press", "gear_cutter", "coil_former", "electric_furnace", "alloy_smelter"]
    for fam in families:
        for tier in range(1, 6):
            make_tiered_machine_block(fam, tier).save(BLOCK_TEX_DIR / f"{fam}_mk{tier}.png", format="PNG")
            written_blocks += 1

    for block_id, im in make_special_blocks().items():
        im.save(BLOCK_TEX_DIR / f"{block_id}.png", format="PNG")
        written_blocks += 1

    # 4. Elevate E1..E5 progression alloys to 16-frame animated high-prestige strips (.png.mcmeta)
    from generate_prestige_alloys import generate_all_prestige_alloys
    generate_all_prestige_alloys()

    print(f"[ART-GEN] Generated {written_items} item PNGs, {written_models} item model JSONs, {written_blocks} block PNGs.")


if __name__ == "__main__":
    main()
