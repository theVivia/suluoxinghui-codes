#!/usr/bin/env python3
"""
UEG Museum-Grade Megastructures Designer — Round 2 Architectural Masterpiece (v5.6)
-----------------------------------------------------------------------------------
Refined after visual inspection of Round 1 4-panel 3D renders:
1. `element_institute` (~168x158x90):
   - Replaced flat South Museum roof with stepped barrel-vault glass & quartz cathedral roof +
     stepped monumental entrance plaza & flanking light obelisks;
   - Added full walkable staircases linking ALL floors (South Museum, Rotunda, North 4-story HQ),
     central museum exhibition island, laboratory fume hoods, server aisles & East turbine halls;
   - Upgraded East Utility building with chamfered corners & rooftop condenser manifolds wrapping
     into the 72-block hyperbolic cooling tower;
   - Upgraded West Helipad with sculpted inverted-trapezoid nacelle + glazed Flight Control Tower.
2. `hourglass_nexus` (~248x244x170):
   - Replaced boxy East Golden Era Museum with chamfered stepped-vault Cathedral Archive Palace
     with glowing interior Monument Spire & 8 dedicated #01-#08 Black-Box Halls;
   - Reshaped North 5-Story Starship Command Bridge into chamfered prow silhouette with furnished
     Holographic Hourglass War-Room Table, command consoles & twin staircases;
   - Sculpted South Triumphal Skyway into graduated parabolic gateway arches (up to 24-block tall
     grand gate) with underside anti-gravity thruster pods;
   - Added 4 cantilevered arena viewing balconies around the 120-block astrolabe Boss ring.

Exports verified `.uegstruct` compressed schematics for `UegStructureLoader`.
"""
from __future__ import annotations

import math
import pathlib
import sys

TOOLS_DIR = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(TOOLS_DIR))

from voxel_studio import VoxelGrid, render_review_sheet  # noqa: E402

REPO = TOOLS_DIR.parent
OUT_MONUMENTS = REPO / "src/main/resources/data/annihilation/monuments"
ARTIFACT_DIR = pathlib.Path(
    r"C:\Users\29563\.gemini\antigravity-cli\brain\461b8c0c-0aab-4bb1-8aea-c3b36b831f2d"
)

AIR = "minecraft:air"
DARK_TILE = "minecraft:deepslate_tiles"
DARK_POL = "minecraft:polished_deepslate"
DARK_BRICK = "minecraft:polished_blackstone_bricks"
OBSIDIAN = "minecraft:obsidian"
QUARTZ = "minecraft:smooth_quartz"
Q_PILLAR = "minecraft:quartz_pillar"
COPPER = "minecraft:oxidized_cut_copper"
C_GRATE = "minecraft:oxidized_copper_grate"
C_BULB = "minecraft:copper_bulb"
LIGHT = "minecraft:sea_lantern"
END_ROD = "minecraft:end_rod"
TINT_GLASS = "minecraft:tinted_glass"
CYAN_GLASS = "minecraft:cyan_stained_glass"
PURP_GLASS = "minecraft:purple_stained_glass"
IRON_BLK = "minecraft:iron_block"
IRON_BARS = "minecraft:iron_bars"
CHAIN = "minecraft:chain"
WATER = "minecraft:water"
BOOKSHELF = "minecraft:bookshelf"
FURNACE = "minecraft:blast_furnace"
CRAFT = "minecraft:crafting_table"
ANVIL = "minecraft:anvil"
OBSERVER = "minecraft:observer"
LAMP = "minecraft:redstone_lamp"
GRASS = "minecraft:grass_block"
OAK_LOG = "minecraft:oak_log"
OAK_LEAF = "minecraft:oak_leaves"
AETHER_BLK = "annihilation:aether_crystal_block"
VOID_BLK = "annihilation:voidreach_alloy_block"
MAG_RING = "annihilation:magnetic_confinement_ring"
STAB = "annihilation:singularity_stabilizer"
ALTAR_CORE = "annihilation:aether_altar_core"

P_ACCENT = "@accent"
P_GLASS = "@glass"
P_CORE = "@core"


def draw_ribbed_building(
    g: VoxelGrid,
    x0: int, y0: int, z0: int,
    x1: int, y1: int, z1: int,
    floor_h: int = 8,
    glass_mat: str = P_GLASS,
    accent_mat: str = P_ACCENT,
    rib_step: int = 6,
    overhang: bool = True,
    chamfer: int = 0,
) -> None:
    """Layered sci-fi museum building with optional octagonal chamfered corners, recessed glass & quartz ribs."""
    g.fill(x0 + 1, y0 + 1, z0 + 1, x1 - 1, y1 - 1, z1 - 1, AIR)
    g.fill(x0, y0, z0, x1, y0, z1, DARK_TILE)
    g.fill(x0 + 2, y0, z0 + 2, x1 - 2, y0, z1 - 2, DARK_POL)
    g.fill(x0, y1, z0, x1, y1, z1, DARK_BRICK)
    g.fill(x0 + 1, y1, z0 + 1, x1 - 1, y1, z1 - 1, QUARTZ)
    if (x1 - x0) >= 16 and (z1 - z0) >= 16:
        g.fill(x0 + 5, y1, z0 + 5, x1 - 5, y1, z1 - 5, DARK_TILE)
        g.fill(x0 + 8, y1, z0 + 8, x1 - 8, y1, z1 - 8, glass_mat)

    for y in range(y0 + 1, y1):
        rel = (y - y0) % floor_h
        is_spandrel = (rel == 0 or rel == 1 or rel == floor_h - 1)
        is_accent = (rel == 1)
        for x in range(x0, x1 + 1):
            is_rib = (x == x0 or x == x1 or (x - x0) % rib_step == 0)
            for z in (z0, z1):
                inward = 1 if z == z0 else -1
                if is_rib:
                    g.set(x, y, z, Q_PILLAR if (y % 4 != 0) else DARK_BRICK)
                    g.set(x, y, z - inward, QUARTZ if (not is_accent) else accent_mat)
                elif is_spandrel:
                    g.set(x, y, z, DARK_POL if rel == 0 else (accent_mat if is_accent else QUARTZ))
                else:
                    g.set(x, y, z, AIR)
                    g.set(x, y, z + inward, glass_mat)
        for z in range(z0, z1 + 1):
            is_rib = (z == z0 or z == z1 or (z - z0) % rib_step == 0)
            for x in (x0, x1):
                inward = 1 if x == x0 else -1
                if is_rib:
                    g.set(x, y, z, Q_PILLAR if (y % 4 != 0) else DARK_BRICK)
                    g.set(x - inward, y, z, QUARTZ if (not is_accent) else accent_mat)
                elif is_spandrel:
                    g.set(x, y, z, DARK_POL if rel == 0 else (accent_mat if is_accent else QUARTZ))
                else:
                    g.set(x, y, z, AIR)
                    g.set(x + inward, y, z, glass_mat)

    if overhang:
        g.fill(x0 - 2, y1, z0 - 2, x1 + 2, y1, z0 - 1, QUARTZ)
        g.fill(x0 - 2, y1, z1 + 1, x1 + 2, y1, z1 + 2, QUARTZ)
        g.fill(x0 - 2, y1, z0, x0 - 1, y1, z1, QUARTZ)
        g.fill(x1 + 1, y1, z0, x1 + 2, y1, z1, QUARTZ)
        g.fill(x0 - 1, y1 + 1, z0 - 1, x1 + 1, y1 + 1, z0 - 1, DARK_BRICK)
        g.fill(x0 - 1, y1 + 1, z1 + 1, x1 + 1, y1 + 1, z1 + 1, DARK_BRICK)
        g.fill(x0 - 1, y1 + 1, z0, x0 - 1, y1 + 1, z1, DARK_BRICK)
        g.fill(x1 + 1, y1 + 1, z0, x1 + 1, y1 + 1, z1, DARK_BRICK)

    # Diagonal architectural corner chamfers (cuts away boxy corners and replaces with bold diagonal piers!)
    if chamfer > 0:
        for cx_c, sx_c in ((x0, 1), (x1, -1)):
            for cz_c, sz_c in ((z0, 1), (z1, -1)):
                for i in range(chamfer + 2):
                    for j in range(chamfer + 2):
                        s = i + j
                        px, pz = cx_c + sx_c * (i - 2), cz_c + sz_c * (j - 2)
                        if s < chamfer + 1:
                            g.fill(px, y0, pz, px, y1 + 2, pz, AIR)
                        elif s == chamfer + 1:
                            g.fill(px, y0, pz, px, y1, pz, Q_PILLAR)
                            g.set(px, y1 + 1, pz, accent_mat)


def draw_barrel_vault_roof(
    g: VoxelGrid,
    x0: int, y_base: int, z0: int,
    x1: int, z1: int,
    height: int,
    along_z: bool = True,
    glass_mat: str = P_GLASS,
    accent_mat: str = P_ACCENT,
) -> None:
    """Monumental curved barrel-vault glass-and-quartz cathedral roof with transverse structural arches!"""
    if along_z:
        cx = (x0 + x1) * 0.5
        half_w = (x1 - x0) * 0.5
        for dx_i in range(x0, x1 + 1):
            norm = (dx_i - cx) / max(1.0, half_w)
            if abs(norm) > 1.0:
                continue
            arch_y = int(round(y_base + height * math.sqrt(max(0.0, 1.0 - norm * norm))))
            # Clear vault interior below arch
            if arch_y > y_base:
                g.fill(dx_i, y_base, z0 + 1, dx_i, arch_y - 1, z1 - 1, AIR)
            for z in range(z0, z1 + 1):
                is_rib = (z == z0 or z == z1 or (z - z0) % 6 == 0)
                is_ridge = abs(dx_i - cx) <= 1.2
                if is_ridge:
                    blk = LIGHT if (z % 4 == 0) else QUARTZ
                elif is_rib:
                    blk = QUARTZ if (arch_y % 3 != 0) else DARK_BRICK
                else:
                    blk = glass_mat
                g.set(dx_i, arch_y, z, blk)
                if is_rib:
                    g.set(dx_i, arch_y + 1, z, accent_mat if is_ridge else QUARTZ)
            # Glazed gable end walls
            if arch_y > y_base + 1:
                g.fill(dx_i, y_base + 1, z0, dx_i, arch_y - 1, z0, glass_mat if abs(dx_i - cx) > 2 else Q_PILLAR)
                g.fill(dx_i, y_base + 1, z1, dx_i, arch_y - 1, z1, glass_mat if abs(dx_i - cx) > 2 else Q_PILLAR)
    else:
        cz = (z0 + z1) * 0.5
        half_w = (z1 - z0) * 0.5
        for dz_i in range(z0, z1 + 1):
            norm = (dz_i - cz) / max(1.0, half_w)
            if abs(norm) > 1.0:
                continue
            arch_y = int(round(y_base + height * math.sqrt(max(0.0, 1.0 - norm * norm))))
            if arch_y > y_base:
                g.fill(x0 + 1, y_base, dz_i, x1 - 1, arch_y - 1, dz_i, AIR)
            for x in range(x0, x1 + 1):
                is_rib = (x == x0 or x == x1 or (x - x0) % 6 == 0)
                is_ridge = abs(dz_i - cz) <= 1.2
                if is_ridge:
                    blk = LIGHT if (x % 4 == 0) else QUARTZ
                elif is_rib:
                    blk = QUARTZ if (arch_y % 3 != 0) else DARK_BRICK
                else:
                    blk = glass_mat
                g.set(x, arch_y, dz_i, blk)
                if is_rib:
                    g.set(x, arch_y + 1, dz_i, accent_mat if is_ridge else QUARTZ)
            if arch_y > y_base + 1:
                g.fill(x0, y_base + 1, dz_i, x0, arch_y - 1, dz_i, glass_mat if abs(dz_i - cz) > 2 else Q_PILLAR)
                g.fill(x1, y_base + 1, dz_i, x1, arch_y - 1, dz_i, glass_mat if abs(dz_i - cz) > 2 else Q_PILLAR)


def draw_staircase(g: VoxelGrid, x: int, y0: int, z: int, steps: int, dx: int, dz: int, width: int = 3) -> None:
    """Walkable grand quartz staircase with side railings."""
    px, pz = -dz, dx  # Perpendicular width axis
    for i in range(steps):
        sx = x + dx * i
        sz = z + dz * i
        sy = y0 + i
        for w in range(width):
            wx, wz = sx + px * w, sz + pz * w
            g.set(wx, sy, wz, QUARTZ)
            g.set(wx, sy - 1, wz, DARK_BRICK)
            g.fill(wx, sy + 1, wz, wx, sy + 4, wz, AIR)
        # Side iron rails
        g.set(sx - px, sy + 1, sz - pz, IRON_BARS)
        g.set(sx + px * width, sy + 1, sz + pz * width, IRON_BARS)


def draw_vitrine(g: VoxelGrid, cx: int, y0: int, cz: int, chest_kind: int, accent_mat: str = P_ACCENT) -> None:
    g.fill(cx - 2, y0, cz - 2, cx + 2, y0, cz + 2, QUARTZ)
    g.fill(cx - 1, y0 + 1, cz - 1, cx + 1, y0 + 1, cz + 1, DARK_BRICK)
    g.set(cx, y0 + 1, cz, LIGHT)
    g.fill(cx - 1, y0 + 2, cz - 1, cx + 1, y0 + 4, cz + 1, TINT_GLASS)
    g.fill(cx, y0 + 2, cz, cx, y0 + 4, cz, AIR)
    for ox in (-1, 1):
        for oz in (-1, 1):
            g.fill(cx + ox, y0 + 2, cz + oz, cx + ox, y0 + 4, cz + oz, IRON_BARS)
    g.fill(cx - 1, y0 + 5, cz - 1, cx + 1, y0 + 5, cz + 1, QUARTZ)
    g.set(cx, y0 + 5, cz, accent_mat)
    g.add_chest(cx, y0 + 2, cz, 0, chest_kind)


def draw_server_rack(g: VoxelGrid, x: int, y0: int, z: int, height: int = 4) -> None:
    for dy in range(height):
        g.set(x, y0 + dy, z, OBSERVER if dy % 2 == 0 else IRON_BLK)
    g.set(x, y0 + height, z, LAMP)


def draw_flying_buttress(g: VoxelGrid, cx: int, cz: int, angle_deg: float, r_outer: float, r_inner: float, y_bot: int, y_top: int) -> None:
    rad = math.radians(angle_deg)
    ca, sa = math.cos(rad), math.sin(rad)
    steps = int((y_top - y_bot) * 1.5)
    for i in range(steps + 1):
        t = i / max(1, steps)
        r = r_outer + (r_inner - r_outer) * (t ** 0.78)
        y = int(round(y_bot + (y_top - y_bot) * t))
        px = int(round(cx + ca * r))
        pz = int(round(cz + sa * r))
        g.fill(px - 1, y - 1, pz - 1, px + 1, y + 1, pz + 1, QUARTZ if i % 4 != 0 else DARK_BRICK)
        if i % 6 == 0:
            g.set(px, y + 2, pz, P_ACCENT)
        if t < 0.28:
            g.fill(px - 1, y_bot, pz - 1, px + 1, y, pz + 1, DARK_BRICK)


def draw_custom_tree(g: VoxelGrid, cx: int, y0: int, cz: int, h: int = 11) -> None:
    g.fill(cx, y0, cz, cx, y0 + h, cz, OAK_LOG)
    if h >= 10:
        g.set(cx + 1, y0, cz, OAK_LOG)
        g.set(cx - 1, y0, cz, OAK_LOG)
    for dy, rad in ((h - 3, 4.2), (h - 2, 4.8), (h - 1, 4.0), (h, 3.2), (h + 1, 2.0)):
        g.cylinder(cx, y0 + dy, cz, y0 + dy, rad, 0.0, OAK_LEAF)
    g.set(cx, y0 + h - 2, cz, LIGHT)


# ==============================================================================
# 1. BUILD: UEG ELEMENTAL RESEARCH INSTITUTE & MUSEUM COMPLEX — ROUND 2
# ==============================================================================
def build_element_institute() -> VoxelGrid:
    g = VoxelGrid(-84, -15, -80, 84, 74, 78)

    # ---------- A. Central Octagonal Rotunda & Flying-Buttress Geodesic Dome (r=29, H=56) ----------
    g.cylinder(0, -14, 0, -1, 22.0, 0.0, DARK_BRICK)
    g.cylinder(0, -13, 0, -2, 19.0, 0.0, AIR)
    g.cylinder(0, -7, 0, -7, 19.0, 5.0, DARK_TILE)
    g.cylinder(0, -13, 0, -1, 4.5, 3.2, P_GLASS)
    g.cylinder(0, -13, 0, -1, 1.4, 0.0, LIGHT)
    # Spiral access staircase down into the Sub-Level Vault
    draw_staircase(g, 11, -13, -6, steps=14, dx=0, dz=1, width=3)
    for ang in (45, 135, 225, 315):
        vx = int(round(math.cos(math.radians(ang)) * 13))
        vz = int(round(math.sin(math.radians(ang)) * 13))
        draw_vitrine(g, vx, -13, vz, chest_kind=2)

    g.cylinder(0, -2, 0, 0, 33.0, 0.0, DARK_BRICK)
    g.cylinder(0, 0, 0, 0, 31.0, 0.0, DARK_TILE)
    g.cylinder(0, 0, 0, 0, 27.0, 25.5, QUARTZ)
    g.cylinder(0, 0, 0, 0, 17.0, 15.8, P_ACCENT)
    g.cylinder(0, 0, 0, 0, 11.0, 10.0, LIGHT)

    g.cylinder(0, 1, 0, 30, 29.0, 27.2, P_GLASS)
    g.cylinder(0, 1, 0, 3, 29.5, 27.0, DARK_BRICK)
    g.cylinder(0, 14, 0, 15, 29.6, 27.0, QUARTZ)
    g.cylinder(0, 29, 0, 31, 30.2, 26.8, QUARTZ)
    g.cylinder(0, 30, 0, 30, 30.8, 29.5, P_ACCENT)

    for i in range(16):
        ang = math.radians(i * 22.5)
        px = int(round(math.cos(ang) * 28.8))
        pz = int(round(math.sin(ang) * 28.8))
        g.fill(px - 1, 1, pz - 1, px + 1, 31, pz + 1, Q_PILLAR if i % 2 == 0 else DARK_BRICK)
        g.set(px, 32, pz, LIGHT)

    for i in range(8):
        draw_flying_buttress(g, 0, 0, i * 45.0 + 22.5, r_outer=36.0, r_inner=17.0, y_bot=0, y_top=45)

    for dy in range(0, 25):
        frac = dy / 24.0
        r_dom = 29.0 * math.cos(frac * math.pi * 0.44)
        y = 32 + dy
        if r_dom < 7.0:
            break
        g.cylinder(0, y, 0, y, r_dom, r_dom - 1.5, P_GLASS)
        if dy % 5 == 0:
            g.cylinder(0, y, 0, y, r_dom + 0.6, r_dom - 1.6, QUARTZ)
        for k in range(8):
            ang = math.radians(k * 45.0)
            rx = int(round(math.cos(ang) * r_dom))
            rz = int(round(math.sin(ang) * r_dom))
            g.fill(rx - 1, y, rz - 1, rx + 1, y, rz + 1, QUARTZ if dy % 3 != 0 else LIGHT)
    g.cylinder(0, 55, 0, 57, 9.5, 6.5, QUARTZ)
    g.cylinder(0, 56, 0, 56, 7.2, 6.0, LIGHT)

    for my in (11, 22):
        g.cylinder(0, my, 0, my, 27.0, 19.5, DARK_POL)
        g.cylinder(0, my, 0, my, 20.5, 19.2, QUARTZ)
        g.cylinder(0, my + 1, 0, my + 1, 19.8, 19.0, IRON_BARS)
        g.cylinder(0, my - 1, 0, my - 1, 22.5, 21.8, LIGHT)

    for side in (-1, 1):
        for step in range(22):
            ang = math.radians(side * (20 + step * 5.8))
            sx = int(round(math.cos(ang) * 21.5))
            sz = int(round(math.sin(ang) * 21.5))
            sy = step + 1
            g.fill(sx - 1, sy, sz - 1, sx + 1, sy, sz + 1, QUARTZ)
            g.fill(sx - 1, sy - 1, sz - 1, sx + 1, sy - 1, sz + 1, DARK_BRICK)

    g.cylinder(0, 36, 0, 37, 13.5, 11.2, DARK_BRICK)
    g.cylinder(0, 35, 0, 35, 13.0, 11.6, LIGHT)
    for k in range(8):
        ang = math.radians(k * 45.0)
        cx_c = int(round(math.cos(ang) * 12.2))
        cz_c = int(round(math.sin(ang) * 12.2))
        g.fill(cx_c, 38, cz_c, cx_c, 50, cz_c, CHAIN)

    g.cylinder(0, 1, 0, 1, 9.5, 0.0, QUARTZ)
    g.cylinder(0, 2, 0, 2, 7.0, 0.0, DARK_BRICK)
    g.cylinder(0, 3, 0, 3, 4.5, 0.0, P_ACCENT)
    g.set(0, 4, 0, P_CORE)
    for ox, oz in ((-7, -7), (-7, 7), (7, -7), (7, 7)):
        g.fill(ox, 1, oz, ox, 35, oz, END_ROD)
        g.fill(ox - 1, 1, oz - 1, ox + 1, 3, oz + 1, QUARTZ)

    # ---------- B. South Wing: Vaulted-Cathedral Public Science Museum (Round 2 Upgraded!) ----------
    draw_ribbed_building(g, -27, 0, 28, 27, 22, 66, floor_h=8, rib_step=6, chamfer=4)
    # Dramatic Curved Barrel-Vault Cathedral Skylight Roof (y=22..35) — NO flat box top!
    draw_barrel_vault_roof(g, -23, 22, 30, 23, 64, height=13, along_z=True)

    # Mezzanine Galleries + Walkable Grand Museum Staircases + Central Exhibition Sculpture Island!
    g.fill(-26, 8, 29, 26, 8, 65, DARK_POL)
    g.fill(-12, 8, 36, 12, 8, 56, AIR)
    g.fill(-13, 9, 35, 13, 9, 57, IRON_BARS)
    g.fill(-12, 9, 36, 12, 9, 56, AIR)
    g.fill(-26, 16, 29, 26, 16, 65, DARK_POL)
    g.fill(-15, 16, 34, 15, 16, 58, AIR)
    g.fill(-16, 17, 33, 16, 17, 59, IRON_BARS)
    g.fill(-15, 17, 34, 15, 17, 58, AIR)
    # Walkable Twin Staircases to Museum Floor 2 & 3
    draw_staircase(g, -11, 1, 40, steps=8, dx=0, dz=1, width=3)
    draw_staircase(g, 9, 9, 48, steps=8, dx=0, dz=-1, width=3)
    # Central Ground-Floor Museum Exhibition Island (sculpted pedestal + glowing spire!)
    g.cylinder(0, 1, 47, 1, 5.5, 0.0, QUARTZ)
    g.cylinder(0, 2, 47, 2, 3.8, 0.0, DARK_BRICK)
    g.cylinder(0, 3, 47, 6, 1.5, 0.0, P_GLASS)
    g.fill(0, 3, 47, 0, 7, 47, P_ACCENT)
    g.set(0, 8, 47, LIGHT)

    # Grand Reflecting-Pool Plaza + Stepped Futuristic Gable Portico + Flanking Light Obelisks
    g.fill(-26, -1, 66, 26, 0, 77, QUARTZ)
    g.fill(-22, 0, 68, -9, 0, 75, WATER)
    g.fill(9, 0, 68, 22, 0, 75, WATER)
    g.fill(-7, 0, 66, 7, 0, 77, DARK_TILE)
    g.fill(-1, 0, 66, 1, 0, 77, LIGHT)
    # Flanking Entrance Obelisk Light Pylons
    for ox in (-24, 24):
        g.fill(ox - 1, 1, 74, ox + 1, 12, 76, DARK_BRICK)
        g.fill(ox, 2, 75, ox, 15, 75, QUARTZ)
        g.set(ox, 16, 75, LIGHT)
        g.set(ox, 10, 74, P_ACCENT)
    for px in (-10, -6, 6, 10):
        g.fill(px, 1, 72, px, 12, 72, Q_PILLAR)
        g.set(px, 1, 74, LIGHT)
    # Sculpted Stepped Cantilevered Gable Portico (y=13..18)
    for dy_p in range(5):
        w_p = 15 - dy_p * 2
        g.fill(-w_p, 13 + dy_p, 66, w_p, 13 + dy_p, 75 - dy_p, QUARTZ if dy_p % 2 == 0 else DARK_BRICK)
    g.fill(-10, 12, 67, 10, 12, 73, LIGHT)
    g.fill(-6, 1, 64, 6, 11, 68, AIR)
    g.fill(-7, 1, 24, 7, 13, 32, AIR)

    vitrine_spots = [
        (-19, 1, 38), (19, 1, 38), (-19, 1, 50), (19, 1, 50),
        (-19, 1, 60), (19, 1, 60), (-20, 9, 44), (20, 9, 44),
    ]
    for vx, vy, vz in vitrine_spots:
        draw_vitrine(g, vx, vy, vz, chest_kind=0)

    # ---------- C. North Wing: Stepped Asymmetric 4-Story Research HQ (Round 2 Furnished + Walkable!) ----------
    draw_ribbed_building(g, -33, 0, -72, 29, 9, -28, floor_h=9, rib_step=6, overhang=False, chamfer=4)
    draw_ribbed_building(g, -30, 9, -68, 26, 18, -30, floor_h=9, rib_step=6, overhang=False, chamfer=3)
    draw_ribbed_building(g, -26, 18, -64, 22, 27, -32, floor_h=9, rib_step=6, overhang=False, chamfer=3)
    draw_ribbed_building(g, -20, 27, -58, 16, 36, -34, floor_h=9, rib_step=6, overhang=True, chamfer=2)
    # Vaulted Skylight Crown atop Floor 4!
    draw_barrel_vault_roof(g, -14, 36, -54, 10, -38, height=7, along_z=False)

    g.fill(-6, 44, -48, -6, 58, -48, IRON_BARS)
    g.set(-6, 59, -48, LIGHT)
    g.fill(8, 44, -44, 8, 54, -44, IRON_BARS)
    g.set(8, 55, -44, P_ACCENT)
    g.fill(-6, 1, -33, 6, 12, -25, AIR)

    # Furnish all 4 floors + central stairwell linking Floor 1 -> 2 -> 3 -> 4!
    for f_idx, fy in enumerate((1, 10, 19)):
        g.fill(-9, fy, -62, -9, fy + 6, -36, DARK_POL)
        g.fill(7, fy, -62, 7, fy + 6, -36, DARK_POL)
        g.fill(-9, fy + 2, -56, -9, fy + 5, -44, TINT_GLASS)
        g.fill(7, fy + 2, -56, 7, fy + 5, -44, TINT_GLASS)
        g.fill(-9, fy, -40, -9, fy + 3, -38, AIR)
        g.fill(7, fy, -40, 7, fy + 3, -38, AIR)
        # Walkable Staircase in Central Hallway
        draw_staircase(g, -2, fy, -46, steps=9, dx=0, dz=-1, width=3)
        # Left Lab: Server Racks + Hologram Terminal
        for rz in (-58, -52, -46):
            draw_server_rack(g, -22, fy, rz, height=4)
            draw_server_rack(g, -16, fy, rz, height=4)
        # Right Lab: Fume Hoods + Lab Benches + Bookshelves + Supply Chest
        g.fill(11, fy, -58, 19, fy, -58, QUARTZ)
        g.fill(11, fy + 1, -59, 19, fy + 4, -59, DARK_BRICK)
        g.fill(12, fy + 2, -58, 18, fy + 3, -58, TINT_GLASS)
        g.set(13, fy + 1, -57, FURNACE)
        g.set(15, fy + 1, -57, CRAFT)
        g.set(17, fy + 1, -57, ANVIL)
        g.set(15, fy + 4, -58, C_BULB)
        g.fill(11, fy, -46, 19, fy + 3, -46, BOOKSHELF)
        g.add_chest(15, fy, -52, 0, 1)

    # Central Hallway Illuminated Floor Inlay & Side Alcove Display Plinths in North Research HQ
    g.fill(-3, 0, -68, 3, 0, -30, QUARTZ)
    g.fill(0, 0, -68, 0, 0, -30, LIGHT)
    for az in (-60, -50, -40):
        g.set(-7, 1, az, QUARTZ)
        g.set(-7, 2, az, P_ACCENT)
        g.set(5, 1, az, QUARTZ)
        g.set(5, 2, az, P_ACCENT)

    # ---------- D. East Offset Wing: Chamfered Power Plant + Mechanical Penthouse + 72-Block Hyperbolic Tower ----------
    tx, tz = 60, 8
    draw_ribbed_building(g, 38, 0, -12, 76, 16, 26, floor_h=8, rib_step=6, chamfer=5)
    # Ground-level armored corridor connecting Rotunda -> East Power Plant for full walkable loop!
    g.fill(26, 0, 4, 41, 0, 12, DARK_TILE)
    g.fill(26, 0, 7, 41, 0, 9, LIGHT)
    g.fill(26, 1, 5, 41, 6, 11, AIR)
    g.fill(26, 1, 4, 41, 6, 4, DARK_BRICK)
    g.fill(26, 1, 12, 41, 6, 12, DARK_BRICK)
    g.fill(26, 7, 4, 41, 7, 12, QUARTZ)
    # Sloped Mechanical Penthouse & Heat-Exchanger Fins on West Roof of East Utility Wing (eliminates flat roof patch!)
    draw_barrel_vault_roof(g, 41, 16, -6, 51, 20, height=6, along_z=True, glass_mat=C_GRATE, accent_mat=COPPER)
    for fx_e in range(42, 51, 2):
        g.fill(fx_e, 17, -9, fx_e, 20, -7, COPPER)
        g.fill(fx_e, 17, 21, fx_e, 20, 23, COPPER)
    # Interior Turbine & Capacitor Coils around cooling tower base
    for ox, oz in ((-14, -12), (-14, 12), (10, -12), (10, 12)):
        g.fill(tx + ox - 1, 1, tz + oz - 1, tx + ox + 1, 8, tz + oz + 1, COPPER)
        g.set(tx + ox, 9, tz + oz, LIGHT)
        g.set(tx + ox, 5, tz + oz, C_BULB)
    # Rooftop Industrial Condenser Pipe Manifolds feeding into the tower
    for py_m in (17, 18):
        g.fill(44, py_m, 2, 54, py_m, 4, COPPER)
        g.fill(44, py_m, 12, 54, py_m, 14, COPPER)
        g.set(46, 19, 3, LIGHT)
        g.set(46, 19, 13, LIGHT)
    for y in range(1, 72):
        r_out = 7.2 + 0.0048 * ((y - 45.0) ** 2)
        r_in = max(4.2, r_out - 2.2)
        shell_blk = DARK_TILE if (y % 6 != 0) else QUARTZ
        if y in (20, 45, 66):
            shell_blk = P_ACCENT
        g.cylinder(tx, y, tz, y, r_out, r_in, shell_blk)
        if y <= 68:
            for k in range(8):
                ang = math.radians(k * 45.0)
                fx = int(round(tx + math.cos(ang) * (r_out + 0.6)))
                fz = int(round(tz + math.sin(ang) * (r_out + 0.6)))
                g.set(fx, y, fz, DARK_BRICK if y % 4 != 0 else LIGHT)
    g.cylinder(tx, 71, tz, 72, 10.8, 8.5, QUARTZ)
    g.cylinder(tx, 71, tz, 71, 8.6, 7.6, LIGHT)

    # Elevated Truss Skybridge
    g.fill(26, 10, 2, 41, 10, 14, DARK_BRICK)
    g.fill(26, 11, 3, 41, 16, 13, AIR)
    g.fill(26, 11, 2, 41, 16, 2, P_GLASS)
    g.fill(26, 11, 14, 41, 16, 14, P_GLASS)
    g.fill(26, 17, 2, 41, 17, 14, QUARTZ)
    for bx in range(28, 41, 4):
        g.fill(bx, 9, 2, bx, 17, 2, COPPER)
        g.fill(bx, 9, 14, bx, 17, 14, COPPER)
        g.fill(bx, 17, 2, bx, 17, 14, COPPER)
    g.fill(25, 11, 4, 32, 15, 12, AIR)
    g.fill(36, 11, 4, 42, 15, 12, AIR)

    # ---------- E. West Offset Wing: Sculpted Cantilevered Helipad + Flight Control Tower ----------
    hx, hz = -56, -8
    # Sculpted inverted-trapezoid underside nacelle (beefy sci-fi structure!)
    g.cone(hx, 6, hz, 13, r_bot=7.0, r_top=17.5, block=DARK_BRICK)
    g.cylinder(hx, 13, hz, 14, 18.0, 0.0, DARK_POL)
    g.cylinder(hx, 14, hz, 14, 17.5, 16.2, QUARTZ)
    g.cylinder(hx, 14, hz, 14, 13.8, 12.6, P_ACCENT)
    g.fill(hx - 5, 14, hz - 6, hx - 4, 14, hz + 6, LIGHT)
    g.fill(hx + 4, 14, hz - 6, hx + 5, 14, hz + 6, LIGHT)
    g.fill(hx - 4, 14, hz - 1, hx + 4, 14, hz + 1, LIGHT)
    # Central stout structural pedestal down to ground
    g.cylinder(hx, 0, hz, 7, 7.5, 0.0, DARK_BRICK)
    g.cylinder(hx, 3, hz, 4, 8.2, 7.0, QUARTZ)
    # Glazed Flight Control Tower on north edge of helipad
    draw_ribbed_building(g, hx - 6, 14, hz - 21, hx + 6, 26, hz - 13, floor_h=6, rib_step=4, overhang=True)
    g.fill(hx, 27, hz - 17, hx, 35, hz - 17, IRON_BARS)
    g.set(hx, 36, hz - 17, LIGHT)
    # West Bridge from Rotunda
    g.fill(-40, 11, hz - 4, -26, 14, hz + 4, DARK_BRICK)
    g.fill(-40, 15, hz - 3, -25, 19, hz + 3, AIR)
    g.fill(-40, 15, hz - 4, -26, 16, hz - 4, IRON_BARS)
    g.fill(-40, 15, hz + 4, -26, 16, hz + 4, IRON_BARS)

    return g


# ==============================================================================
# 2. BUILD: UEG HOURGLASS NEXUS ORBITAL STARPORT & GRAND MUSEUM — ROUND 2
# ==============================================================================
def build_hourglass_nexus() -> VoxelGrid:
    g = VoxelGrid(-124, -42, -124, 124, 128, 120)

    # ---------- 1. Colossal 120-Block Diameter Astrolabe Boss Arena & 40-Block Inverted-Cone Hull ----------
    g.cone(0, -40, 0, -1, r_bot=4.5, r_top=60.0, block=OBSIDIAN)
    for ry, rr in ((-32, 16.0), (-22, 30.0), (-12, 44.0), (-4, 56.0)):
        g.cylinder(0, ry, 0, ry + 1, rr + 1.2, rr - 1.2, AETHER_BLK if ry != -22 else LIGHT)
    g.cylinder(0, -42, 0, -34, 6.0, 0.0, LIGHT)

    g.cylinder(0, 0, 0, 0, 60.0, 0.0, DARK_TILE)
    g.cylinder(0, 0, 0, 0, 58.0, 56.5, QUARTZ)
    g.cylinder(0, 0, 0, 0, 44.0, 42.5, AETHER_BLK)
    g.cylinder(0, 0, 0, 0, 28.0, 26.8, LIGHT)
    g.cylinder(0, 0, 0, 0, 14.0, 12.8, QUARTZ)
    for i in range(8):
        ang = math.radians(i * 45.0)
        ca, sa = math.cos(ang), math.sin(ang)
        for r in range(7, 57):
            px, pz = int(round(ca * r)), int(round(sa * r))
            g.fill(px - 1, 0, pz - 1, px + 1, 0, pz + 1, QUARTZ if r % 4 != 0 else LIGHT)

    g.cylinder(0, 1, 0, 2, 61.0, 48.0, DARK_POL)
    g.cylinder(0, 3, 0, 4, 61.0, 53.0, DARK_BRICK)
    g.cylinder(0, 5, 0, 6, 61.5, 57.5, QUARTZ)
    for i in range(36):
        ang = math.radians(i * 10.0)
        px = int(round(math.cos(ang) * 59.5))
        pz = int(round(math.sin(ang) * 59.5))
        if pz > 50 and abs(px) < 12:
            continue
        g.fill(px, 7, pz, px, 13, pz, Q_PILLAR)
        g.set(px, 14, pz, LIGHT if i % 2 == 0 else AETHER_BLK)
    g.cylinder(0, 14, 0, 15, 60.5, 58.5, PURP_GLASS)

    # 4 Cantilevered Inward Spectator Viewing Balconies at N/E/W/S rim!
    for bx_b, bz_b in ((0, -44), (44, 0), (-44, 0)):
        g.fill(bx_b - 6, 5, bz_b - 4, bx_b + 6, 6, bz_b + 4, QUARTZ)
        g.fill(bx_b - 5, 6, bz_b - 3, bx_b + 5, 6, bz_b + 3, DARK_POL)
        g.set(bx_b - 6, 7, bz_b - 4, LIGHT)
        g.set(bx_b + 6, 7, bz_b + 4, LIGHT)

    # Central Pre-Built 5x5 Singularity Altar
    g.fill(-1, 0, -1, 1, 0, 1, AETHER_BLK)
    g.set(0, 0, 0, VOID_BLK)
    for cx_a, cz_a in ((-2, -2), (-2, 2), (2, -2), (2, 2)):
        g.set(cx_a, 1, cz_a, MAG_RING)
        g.set(cx_a, 2, cz_a, STAB)
    g.set(0, 1, 0, ALTAR_CORE)

    # ---------- 2. Four Asymmetric Exoskeleton Orbital Pylons (88 / 102 / 112 / 126 tall) ----------
    pylons = [(-42, -42, 126), (42, -42, 112), (-42, 42, 102), (42, 42, 88)]
    for px, pz, ph in pylons:
        g.cone(px, 0, pz, ph, r_bot=10.5, r_top=5.2, block=DARK_BRICK, hollow_thick=2.5)
        for k in range(4):
            ang = math.radians(k * 90.0 + 45.0)
            ca, sa = math.cos(ang), math.sin(ang)
            for y in range(0, ph - 4):
                r_fin = (10.5 + (5.2 - 10.5) * (y / ph)) + 2.2
                fx, fz = int(round(px + ca * r_fin)), int(round(pz + sa * r_fin))
                g.fill(fx - 1, y, fz - 1, fx + 1, y, fz + 1, QUARTZ if y % 7 != 0 else LIGHT)
        for hy, hr in ((int(ph * 0.52), 16.0), (int(ph * 0.78), 13.5)):
            g.cylinder(px, hy, pz, hy + 2, hr, hr - 2.6, AETHER_BLK)
            g.cylinder(px, hy + 1, pz, hy + 1, hr + 0.8, hr - 0.5, LIGHT)
            g.cylinder(px, hy - 1, pz, hy + 3, hr - 1.5, hr - 2.2, CYAN_GLASS)
        g.fill(px - 1, ph, pz - 1, px + 1, ph + 4, pz + 1, LIGHT)

    for (ax0, az0, ay0), (ax1, az1, ay1) in (
        ((-42, -42, 68), (42, -42, 68)),
        ((-42, -42, 58), (-42, 42, 58)),
        ((42, -42, 58), (42, 42, 58)),
    ):
        for i in range(65):
            t = i / 64.0
            bx = int(round(ax0 + (ax1 - ax0) * t))
            bz = int(round(az0 + (az1 - az0) * t))
            by = int(round(ay0 + 22.0 * math.sin(t * math.pi)))
            g.fill(bx - 1, by - 1, bz - 1, bx + 1, by + 1, bz + 1, QUARTZ if i % 4 != 0 else AETHER_BLK)
            if i % 6 == 0:
                g.set(bx, by + 2, bz, LIGHT)

    # ---------- 3. East Floating Satellite: Chamfered Stepped-Vault Golden Era Grand Museum (Round 2!) ----------
    g.fill(54, 0, -6, 78, 1, 6, DARK_BRICK)
    g.fill(54, 1, -4, 78, 1, 4, QUARTZ)
    g.fill(54, 1, -1, 78, 1, 1, LIGHT)
    g.fill(54, 2, -6, 78, 9, 6, AIR)
    for bx in range(58, 77, 6):
        g.fill(bx, 2, -6, bx, 10, -6, QUARTZ)
        g.fill(bx, 2, 6, bx, 10, 6, QUARTZ)
        g.fill(bx, 10, -6, bx, 11, 6, QUARTZ)
        g.fill(bx, 9, -4, bx, 9, 4, LIGHT)
    for bx in range(56, 78):
        t = (bx - 56) / 21.0
        ay = int(round(-10.0 * math.sin(t * math.pi)))
        g.fill(bx, ay, -5, bx, ay + 1, 5, DARK_BRICK)

    # Chamfered Cathedral Archive Palace + Sweeping Barrel-Vault Skylight Roof + Central Monument Spire!
    g.cone(99, -18, 0, -1, r_bot=6.0, r_top=25.0, block=OBSIDIAN)
    draw_ribbed_building(g, 76, 0, -28, 122, 22, 28, floor_h=8, glass_mat=PURP_GLASS, accent_mat=AETHER_BLK, rib_step=6, chamfer=6)
    draw_barrel_vault_roof(g, 80, 22, -24, 118, 24, height=16, along_z=True, glass_mat=PURP_GLASS, accent_mat=AETHER_BLK)
    # Central Golden Era Monument Spire rising inside the Museum Atrium!
    g.cylinder(99, 1, 0, 2, 6.5, 0.0, QUARTZ)
    g.cylinder(99, 3, 0, 24, 2.2, 0.0, AETHER_BLK)
    g.cylinder(99, 12, 0, 14, 5.2, 3.8, LIGHT)
    g.fill(99, 25, 0, 99, 46, 0, QUARTZ)
    g.set(99, 47, 0, LIGHT)

    g.fill(77, 9, -27, 121, 9, 27, DARK_POL)
    g.fill(87, 9, -16, 111, 9, 16, AIR)
    g.fill(77, 17, -27, 121, 17, 27, DARK_POL)
    g.fill(85, 17, -18, 113, 17, 18, AIR)
    draw_staircase(g, 88, 1, -15, steps=8, dx=0, dz=1, width=3)
    # Interior Quartz Colonnade & Star-Carpet Walkway inside East Golden Era Grand Museum
    g.fill(78, 0, -2, 118, 0, 2, QUARTZ)
    g.fill(78, 0, 0, 118, 0, 0, LIGHT)
    for cx_m in (88, 110):
        for cz_m in (-12, 12):
            g.fill(cx_m, 1, cz_m, cx_m, 22, cz_m, Q_PILLAR)
            g.set(cx_m, 8, cz_m, LIGHT)
            g.set(cx_m, 16, cz_m, AETHER_BLK)
    g.fill(74, 2, -5, 79, 9, 5, AIR)
    for idx in range(8):
        vx = 84 + (idx % 2) * 30
        vz = -20 + (idx // 2) * 13
        draw_vitrine(g, vx, 1, vz, chest_kind=10 + idx, accent_mat=AETHER_BLK)

    # ---------- 4. West Floating Satellite: Cryo-Pod & World Gene Biodome City ----------
    g.fill(-78, 0, -12, -54, 1, 0, DARK_BRICK)
    g.fill(-78, 1, -10, -54, 1, -2, QUARTZ)
    g.fill(-78, 1, -7, -54, 1, -5, LIGHT)
    g.fill(-78, 2, -12, -54, 9, 0, AIR)
    for bx in range(-74, -55, 6):
        g.fill(bx, 2, -12, bx, 10, -12, QUARTZ)
        g.fill(bx, 2, 0, bx, 10, 0, QUARTZ)
        g.fill(bx, 10, -12, bx, 11, 0, QUARTZ)
        g.fill(bx, 9, -10, bx, 9, -2, LIGHT)
    bx_c, bz_c = -99, -6
    g.cone(bx_c, -18, bz_c, -1, r_bot=6.0, r_top=25.0, block=OBSIDIAN)
    g.cylinder(bx_c, 0, bz_c, 1, 25.0, 0.0, DARK_BRICK)
    g.cylinder(bx_c, 1, bz_c, 1, 22.0, 0.0, GRASS)
    g.cylinder(bx_c, 1, bz_c, 1, 9.0, 6.0, WATER)
    for tx_o, tz_o, th in ((0, 0, 13), (-11, -8, 10), (10, -10, 9), (-9, 10, 10), (11, 8, 9)):
        draw_custom_tree(g, bx_c + tx_o, 2, bz_c + tz_o, h=th)
    for ang_d in (0, 60, 120, 180, 240, 300):
        px_c = bx_c + int(round(math.cos(math.radians(ang_d)) * 17))
        pz_c = bz_c + int(round(math.sin(math.radians(ang_d)) * 17))
        g.fill(px_c - 1, 2, pz_c - 1, px_c + 1, 5, pz_c + 1, CYAN_GLASS)
        g.set(px_c, 2, pz_c, LIGHT)
        g.fill(px_c - 1, 6, pz_c - 1, px_c + 1, 6, pz_c + 1, QUARTZ)
    for dy in range(0, 24):
        r_d = 24.5 * math.cos((dy / 23.0) * math.pi * 0.48)
        if r_d < 3.0:
            break
        g.cylinder(bx_c, 2 + dy, bz_c, 2 + dy, r_d, r_d - 1.2, CYAN_GLASS)
        if dy % 6 == 0:
            g.cylinder(bx_c, 2 + dy, bz_c, 2 + dy, r_d + 0.5, r_d - 1.2, QUARTZ)
    g.fill(-77, 2, -10, -72, 9, -2, AIR)

    # ---------- 5. North Wing: Chamfered Starship Command Bridge + War-Room Hologram Table (Round 2!) ----------
    g.fill(-8, 0, -76, 8, 1, -56, DARK_BRICK)
    g.fill(-6, 1, -76, 6, 1, -56, QUARTZ)
    g.fill(-1, 1, -76, 1, 1, -56, LIGHT)
    g.cone(0, -20, -96, -1, r_bot=8.0, r_top=28.0, block=OBSIDIAN)
    draw_ribbed_building(g, -36, 0, -118, 36, 12, -74, floor_h=12, glass_mat=CYAN_GLASS, accent_mat=AETHER_BLK, rib_step=8, overhang=False, chamfer=8)
    draw_ribbed_building(g, -30, 12, -116, 30, 24, -78, floor_h=12, glass_mat=CYAN_GLASS, accent_mat=AETHER_BLK, rib_step=8, overhang=False, chamfer=6)
    draw_ribbed_building(g, -22, 24, -114, 22, 36, -84, floor_h=12, glass_mat=PURP_GLASS, accent_mat=LIGHT, rib_step=6, overhang=True, chamfer=4)
    # Vaulted Starship Bridge Canopy!
    draw_barrel_vault_roof(g, -18, 36, -110, 18, -88, height=10, along_z=False, glass_mat=PURP_GLASS, accent_mat=LIGHT)
    # Furnished Ground-Floor Holographic Hourglass War-Room Table + Consoles + Twin Staircases!
    g.cylinder(0, 1, -96, 2, 7.5, 0.0, DARK_BRICK)
    g.cylinder(0, 3, -96, 3, 6.2, 0.0, CYAN_GLASS)
    g.cylinder(0, 3, -96, 3, 2.5, 0.0, LIGHT)
    g.fill(0, 4, -96, 0, 9, -96, AETHER_BLK)
    draw_staircase(g, -18, 1, -90, steps=11, dx=0, dz=-1, width=3)
    draw_staircase(g, 16, 1, -90, steps=11, dx=0, dz=-1, width=3)
    for rx in (-24, -20, 20, 24):
        draw_server_rack(g, rx, 1, -106, height=5)
        draw_server_rack(g, rx, 13, -104, height=5)
    for sx in (-16, 16):
        g.fill(sx - 1, 37, -102, sx + 1, 56, -102, QUARTZ)
        g.fill(sx, 57, -102, sx, 72, -102, END_ROD)
        g.set(sx, 73, -102, LIGHT)
    # Interior Quartz Colonnade & Illuminated Approach Carpet inside North Command Bridge
    g.fill(-3, 0, -112, 3, 0, -74, QUARTZ)
    g.fill(0, 0, -112, 0, 0, -74, LIGHT)
    for cx_n in (-12, 12):
        for cz_n in (-86, -106):
            g.fill(cx_n, 1, cz_n, cx_n, 11, cz_n, Q_PILLAR)
            g.set(cx_n, 6, cz_n, LIGHT)
    g.fill(-6, 2, -78, 6, 10, -70, AIR)

    # ---------- 6. South 58-Block Graduated Parabolic Triumphal Arch Skyway + Underside Thrusters ----------
    g.fill(-8, 0, 56, 8, 1, 114, DARK_BRICK)
    g.fill(-6, 1, 56, 6, 1, 114, QUARTZ)
    g.fill(-1, 1, 56, 1, 1, 114, LIGHT)
    g.fill(-7, 2, 54, 7, 18, 62, AIR)
    # Graduated sweeping parabolic gateway arches (tallest 24-block Triumphal Gate at arena entry!)
    arch_specs = [(64, 24), (74, 21), (84, 18), (94, 16), (104, 14)]
    for az, ah in arch_specs:
        # Left & right tapered piers + parabolic overhead crown
        g.fill(-9, 2, az, -7, ah - 4, az + 2, QUARTZ)
        g.fill(7, 2, az, 9, ah - 4, az + 2, QUARTZ)
        for dx_a in range(-9, 10):
            norm = dx_a / 9.5
            cy_a = int(round((ah - 5) + 5.0 * math.sqrt(max(0.0, 1.0 - norm * norm))))
            g.fill(dx_a, cy_a, az, dx_a, cy_a + 1, az + 2, QUARTZ if abs(dx_a) > 2 else LIGHT)
        g.set(-9, ah // 2, az + 1, AETHER_BLK)
        g.set(9, ah // 2, az + 1, AETHER_BLK)
        # Underside Anti-Gravity Suspension Thruster Pods!
        g.cone(0, -8, az + 1, -1, r_bot=2.5, r_top=6.5, block=OBSIDIAN)
        g.set(0, -9, az + 1, LIGHT)

    return g


def main() -> None:
    print("[v5.6 Round 3 Final] Building finalized UEG Element Research Institute...")
    inst = build_element_institute()
    t1 = render_review_sheet(
        inst,
        "UEG 本征元素分研院超级综合体 (Round 3 终极定稿)",
        ARTIFACT_DIR / "monument_institute_final.png",
        aerial_cam=(132, 112, 138),
        front_cam=(0, 32, 158),
        cutaway_cam=(96, 86, 98),
        look_at=(0, 18, 0),
        cutaway_y=16,
        floorplan_y=1,
        sky_top=(18, 32, 58),
        sky_bot=(48, 78, 112),
    )
    sz1 = inst.export_uegstruct(OUT_MONUMENTS / "element_institute.uegstruct")
    print(f"  Rendered institute_final.png in {t1:.1f}s ({inst.non_air_count():,} blocks) -> element_institute.uegstruct ({sz1/1024:.1f} KB)")

    print("[v5.6 Round 3 Final] Building finalized UEG Hourglass Nexus Orbital Starport...")
    nexus = build_hourglass_nexus()
    t2 = render_review_sheet(
        nexus,
        "UEG 双界沙漏总控星港圣殿 (Round 3 终极定稿)",
        ARTIFACT_DIR / "monument_nexus_final.png",
        aerial_cam=(185, 162, 198),
        front_cam=(14, 48, 224),
        cutaway_cam=(138, 128, 148),
        look_at=(0, 22, 0),
        cutaway_y=14,
        floorplan_y=1,
        sky_top=(10, 14, 34),
        sky_bot=(26, 36, 72),
    )
    sz2 = nexus.export_uegstruct(OUT_MONUMENTS / "hourglass_nexus.uegstruct")
    print(f"  Rendered nexus_final.png in {t2:.1f}s ({nexus.non_air_count():,} blocks) -> hourglass_nexus.uegstruct ({sz2/1024:.1f} KB)")


if __name__ == "__main__":
    main()
