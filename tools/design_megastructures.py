#!/usr/bin/env python3
"""Build the UEG element institute and orbital starport, their review cards and Java blueprints."""
from __future__ import annotations

import math
import pathlib
import sys

TOOLS_DIR = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(TOOLS_DIR))

from voxel_studio import VoxelGrid, render_review_sheet, render_interior_showcase  # noqa: E402
from furnish_megastructures import (  # noqa: E402
    furnish_element_institute,
    furnish_hourglass_nexus,
    verify_chest_reachability,
)

REPO = TOOLS_DIR.parent
OUT_MONUMENTS = REPO / "src/main/resources/data/annihilation/monuments"
ARTIFACT_DIR = pathlib.Path(
    r"C:\Users\29563\.gemini\antigravity-cli\brain\461b8c0c-0aab-4bb1-8aea-c3b36b831f2d"
)

AIR = "minecraft:air"
DARK_TILE = "annihilation:ueg_floor_tile_dark"
DARK_POL = "annihilation:ueg_titanium_plating"
DARK_BRICK = "annihilation:ueg_basalt_structural_shoe"
OBSIDIAN = "annihilation:ueg_obsidian_hull"
QUARTZ = "annihilation:ueg_ceramic_wall"
Q_PILLAR = "annihilation:ueg_ceramic_fluted_pillar"
COPPER = "annihilation:ueg_oxidized_copper_pillar"
BRIGHT_COPPER = "annihilation:ueg_copper_cladding"
AGED_COPPER = "annihilation:ueg_copper_riveted_trim"
C_GRATE = "annihilation:ueg_oxidized_truss"
C_BULB = "annihilation:ueg_light_strip_amber"
LIGHT = "annihilation:ueg_light_strip_cyan"
END_ROD = "annihilation:ueg_neon_tube"
TINT_GLASS = "annihilation:ueg_armored_glass"
CYAN_GLASS = "annihilation:ueg_skylight_grid"
PURP_GLASS = "annihilation:ueg_aether_stained_glass"
IRON_BLK = "annihilation:ueg_titanium_ribbed"
IRON_BARS = "annihilation:ueg_stair_handrail_metal"
CHAIN = "minecraft:chain"
WATER = "minecraft:water"
BOOKSHELF = "annihilation:ueg_data_archive_shelf"
FURNACE = "annihilation:ueg_fume_hood"
CRAFT = "annihilation:ueg_lab_bench"
ANVIL = "annihilation:ueg_microscope_station"
OBSERVER = "annihilation:ueg_server_rack"
LAMP = "annihilation:ueg_ceiling_lamp"
GRASS = "minecraft:grass_block"
OAK_LOG = "minecraft:oak_log"
OAK_LEAF = "minecraft:oak_leaves"
AETHER_BLK = "annihilation:aether_crystal_block"
VOID_BLK = "annihilation:voidreach_alloy_block"
MAG_RING = "annihilation:magnetic_confinement_ring"
STAB = "annihilation:singularity_stabilizer"
ALTAR_CORE = "annihilation:aether_altar_core"
PLASMA_CORE = "annihilation:ueg_plasma_pylon_core"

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
                    major = (x - x0) % (2 * rib_step) == 0 or x == x1
                    g.set(x, y, z, Q_PILLAR if major else AGED_COPPER)
                    if major or is_spandrel:
                        g.set(x, y, z - inward, QUARTZ if rel >= 2 else DARK_POL)
                elif is_spandrel:
                    g.set(x, y, z, accent_mat if is_accent else DARK_POL)
                    if is_accent:
                        g.set(x, y, z + inward, DARK_POL)
                else:
                    g.set(x, y, z, AIR)
                    g.set(x, y, z + inward, glass_mat)
        for z in range(z0, z1 + 1):
            is_rib = (z == z0 or z == z1 or (z - z0) % rib_step == 0)
            for x in (x0, x1):
                inward = 1 if x == x0 else -1
                if is_rib:
                    major = (z - z0) % (2 * rib_step) == 0 or z == z1
                    g.set(x, y, z, Q_PILLAR if major else AGED_COPPER)
                    if major or is_spandrel:
                        g.set(x - inward, y, z, QUARTZ if rel >= 2 else DARK_POL)
                elif is_spandrel:
                    g.set(x, y, z, accent_mat if is_accent else DARK_POL)
                    if is_accent:
                        g.set(x + inward, y, z, DARK_POL)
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
                for i in range(-2, chamfer + 3):
                    for j in range(-2, chamfer + 3):
                        px, pz = cx_c + sx_c * i, cz_c + sz_c * j
                        if i + j < chamfer or (i + j == chamfer and min(i, j) < 0):
                            g.fill(px, y0, pz, px, y1 + 2, pz, AIR)
                        elif i + j == chamfer:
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
                is_rib = (z == z0 or z == z1 or (z - z0) % 12 == 0)
                is_ridge = abs(dx_i - cx) <= 1.2
                if is_ridge:
                    blk = LIGHT if (z % 4 == 0) else QUARTZ
                elif is_rib:
                    blk = DARK_POL
                else:
                    blk = glass_mat
                g.set(dx_i, arch_y, z, blk)
                if is_rib:
                    g.set(dx_i, arch_y + 1, z, accent_mat if is_ridge else AGED_COPPER)
                elif (z - z0) % 6 == 0:
                    g.set(dx_i, arch_y, z, COPPER)
                # Close the steep haunch where adjacent roof columns step several blocks.
                if abs(norm) > 0.01:
                    inner = max(0, abs(dx_i - cx) - 1) / half_w
                    next_y = round(y_base + height * math.sqrt(1 - inner * inner))
                    if next_y > arch_y + 1:
                        g.fill(dx_i, arch_y + 1, z, dx_i, next_y, z, AGED_COPPER if is_rib else glass_mat)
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
    """Walkable grand ceramic staircase with true directional stairs & brushed-metal handrails."""
    px, pz = -dz, dx  # Perpendicular width axis
    if dz < 0:
        facing = "north"
    elif dz > 0:
        facing = "south"
    elif dx > 0:
        facing = "east"
    else:
        facing = "west"
    stair_blk = f"annihilation:ueg_ceramic_stairs[facing={facing}]"
    rail_left = f"annihilation:ueg_stair_handrail_metal[facing={'east' if dz != 0 else 'south'}]"
    rail_right = f"annihilation:ueg_stair_handrail_metal[facing={'west' if dz != 0 else 'north'}]"
    for i in range(steps):
        sx = x + dx * i
        sz = z + dz * i
        sy = y0 + i
        for w in range(width):
            wx, wz = sx + px * w, sz + pz * w
            g.set(wx, sy, wz, stair_blk)
            g.set(wx, sy - 1, wz, DARK_BRICK)
            g.fill(wx, sy + 1, wz, wx, sy + 4, wz, AIR)
        # Side handrails
        for idx_s, side in enumerate((-1, width)):
            rx, rz = sx + px * side, sz + pz * side
            g.set(rx, sy, rz, DARK_POL)
            g.set(rx, sy + 1, rz, rail_left if idx_s == 0 else rail_right)


def draw_vitrine(g: VoxelGrid, cx: int, y0: int, cz: int, chest_kind: int, accent_mat: str = P_ACCENT) -> None:
    g.fill(cx - 2, y0, cz - 2, cx + 2, y0, cz + 2, "annihilation:ueg_floor_tile_light")
    g.fill(cx - 1, y0 + 1, cz - 1, cx + 1, y0 + 1, cz + 1, "annihilation:ueg_display_pedestal")
    g.set(cx, y0 + 1, cz, LIGHT)
    g.fill(cx - 1, y0 + 2, cz - 1, cx + 1, y0 + 4, cz + 1, TINT_GLASS)
    g.fill(cx, y0 + 2, cz, cx, y0 + 4, cz, AIR)
    # The loader places a north-facing chest here. Leave an open service face and lid clearance.
    g.fill(cx, y0 + 2, cz - 1, cx, y0 + 4, cz - 1, AIR)
    for ox in (-1, 1):
        for oz in (-1, 1):
            g.fill(cx + ox, y0 + 2, cz + oz, cx + ox, y0 + 4, cz + oz, "annihilation:ueg_stasis_relic_case[facing=north]")
    g.fill(cx - 1, y0 + 5, cz - 1, cx + 1, y0 + 5, cz + 1, QUARTZ)
    g.set(cx, y0 + 5, cz, accent_mat)
    g.add_chest(cx, y0 + 2, cz, 0, chest_kind)


def draw_server_rack(g: VoxelGrid, x: int, y0: int, z: int, height: int = 4) -> None:
    for dy in range(height):
        g.set(x, y0 + dy, z, "annihilation:ueg_server_rack[facing=south]")
    g.set(x, y0 + height, z, "annihilation:ueg_ceiling_lamp[facing=south]")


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


def draw_meridian_frame(g: VoxelGrid) -> None:
    """Two copper instrument bows spring from the drum and meet above its oculus."""
    for angle in (32, 122):
        ca, sa = math.cos(math.radians(angle)), math.sin(math.radians(angle))
        for degree in range(181):
            t = math.radians(degree)
            radius = 32 * math.cos(t)
            x, z = round(ca * radius), round(sa * radius)
            y = 29 + round(36 * math.sin(t))
            g.fill(x - 1, y - 1, z - 1, x + 1, y, z + 1, DARK_POL)
            g.fill(x - 1, y + 1, z - 1, x + 1, y + 1, z + 1, COPPER)
            g.set(x, y + 2, z, BRIGHT_COPPER)
    g.cylinder(0, 65, 0, 66, 3.2, 0, AGED_COPPER)
    g.cylinder(0, 67, 0, 67, 2.0, 0, P_ACCENT)


def draw_institute_portico(g: VoxelGrid) -> None:
    # Two shallow crescent basins follow the flared perimeter of the forecourt.
    for z in range(66, 79):
        t = (z - 66) / 12
        edge = 22 + round(9 * math.sin(math.pi * t))
        g.fill(-edge, -1, z, edge, 0, z, QUARTZ)
        g.fill(-5, 0, z, 5, 0, z, DARK_POL)
        for side in (-1, 1):
            g.set(side * 5, 0, z, AGED_COPPER)
            if 68 <= z <= 76:
                g.fill(side * 8, 0, z, side * (edge - 3), 0, z, WATER)
            g.set(side * (edge - 1), 0, z, DARK_TILE)
    for side in (-1, 1):
        # Copper-faced inverted knees carry the split canopy back to the museum gable.
        for y in range(1, 25):
            x = side * (18 - round(12 * (y / 24) ** 1.6))
            z = 73 - y // 6
            g.fill(x - 1, y, z - 2, x + 1, y, z + 1, DARK_POL)
            g.fill(x - 1, y, z + 2, x + 1, y, z + 2, QUARTZ)
            g.set(x, y, z + 3, BRIGHT_COPPER)
        for d in range(4, 23):
            x = side * d
            y = 24 - (d - 4) // 2
            lip = 75 - (d - 4) // 4
            g.fill(x, y, 65, x, y, lip, TINT_GLASS)
            g.fill(x, y, lip, x, y + 1, lip, AGED_COPPER)
            g.set(x, y - 1, lip, P_ACCENT)
        for z in (68, 74):
            x = side * (27 if z == 74 else 25)
            g.fill(x - 1, 1, z - 1, x + 1, 1, z + 1, DARK_POL)
            g.set(x, 2, z, COPPER)
            g.set(x, 3, z, LIGHT)
    g.fill(-6, 1, 64, 6, 11, 68, AIR)
    g.fill(-7, 12, 65, 7, 12, 66, DARK_POL)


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
        if dy in (0, 11, 20):
            g.cylinder(0, y, 0, y, r_dom + 0.6, r_dom - 1.6, COPPER)
        for k in range(8):
            ang = math.radians(k * 45.0)
            rx = int(round(math.cos(ang) * r_dom))
            rz = int(round(math.sin(ang) * r_dom))
            g.fill(rx - 1, y, rz - 1, rx + 1, y, rz + 1, AGED_COPPER if k % 2 else QUARTZ)
    g.cylinder(0, 55, 0, 57, 9.5, 6.5, QUARTZ)
    g.cylinder(0, 56, 0, 56, 7.2, 6.0, LIGHT)

    draw_meridian_frame(g)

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
        g.fill(cx_c, 38, cz_c, cx_c, 54, cz_c, CHAIN)

    g.cylinder(0, 1, 0, 1, 9.5, 0.0, QUARTZ)
    g.cylinder(0, 2, 0, 2, 7.0, 0.0, DARK_BRICK)
    g.cylinder(0, 3, 0, 3, 4.5, 0.0, P_ACCENT)
    g.set(0, 4, 0, P_CORE)
    # Cut through both basement slabs after the upper floor has been laid.
    draw_staircase(g, 16, -13, -9, steps=14, dx=0, dz=1, width=3)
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
    # Short bridges carry the stairs across the atrium rails to each gallery.
    g.fill(-15, 8, 47, -11, 8, 49, QUARTZ)
    g.fill(-15, 9, 47, -11, 11, 49, AIR)
    g.fill(9, 16, 40, 17, 16, 41, QUARTZ)
    g.fill(9, 17, 40, 17, 19, 41, AIR)
    g.fill(9, 8, 49, 14, 8, 50, QUARTZ)
    g.fill(9, 9, 49, 14, 11, 50, AIR)
    # Central Ground-Floor Museum Exhibition Island (sculpted pedestal + glowing spire!)
    g.cylinder(0, 1, 47, 1, 5.5, 0.0, QUARTZ)
    g.cylinder(0, 2, 47, 2, 3.8, 0.0, DARK_BRICK)
    g.cylinder(0, 3, 47, 6, 1.5, 0.0, P_GLASS)
    g.fill(0, 3, 47, 0, 7, 47, P_ACCENT)
    g.set(0, 8, 47, LIGHT)
    # Bench-scale spectrometer. A copper gimbal cradles the sample in the atrium void.
    for side in (-1, 1):
        g.fill(side * 4, 1, 46, side * 4, 6, 48, DARK_POL)
        g.set(side * 4, 7, 47, BRIGHT_COPPER)
    for degree in range(360):
        t = math.radians(degree)
        x, y = round(4 * math.cos(t)), 7 + round(4 * math.sin(t))
        g.fill(x, y, 47, x, y + 1, 47, COPPER)
    g.fill(0, 7, 45, 0, 7, 49, P_GLASS)

    draw_institute_portico(g)
    g.fill(-7, 1, 24, 7, 13, 32, AIR)
    g.fill(-8, 14, 28, 8, 14, 29, AGED_COPPER)

    vitrine_spots = [
        (-19, 1, 38), (19, 1, 38), (-19, 1, 50), (19, 1, 50),
        (-19, 1, 60), (19, 1, 60), (-20, 9, 44), (20, 9, 44),
    ]
    for vx, vy, vz in vitrine_spots:
        draw_vitrine(g, vx, vy, vz, chest_kind=0)
    # Samples mounted against the outer gallery walls, visible above the accessible cases.
    for side in (-1, 1):
        for z, sample in ((38, P_GLASS), (50, COPPER), (60, P_ACCENT)):
            x = side * 24
            g.fill(x - 1, 1, z - 2, x + 1, 2, z + 2, DARK_POL)
            g.fill(x, 3, z - 1, x, 3, z + 1, AGED_COPPER)
            g.fill(x, 4, z, x, 5, z, sample)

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
    g.fill(-7, 13, -31, 7, 13, -30, AGED_COPPER)

    # Furnish all 4 floors + central stairwell linking Floor 1 -> 2 -> 3!
    for f_idx, fy in enumerate((1, 10, 19)):
        g.fill(-9, fy, -62, -9, fy + 6, -36, DARK_POL)
        g.fill(7, fy, -62, 7, fy + 6, -36, DARK_POL)
        g.fill(-9, fy + 2, -56, -9, fy + 5, -44, TINT_GLASS)
        g.fill(7, fy + 2, -56, 7, fy + 5, -44, TINT_GLASS)
        g.fill(-9, fy, -40, -9, fy + 3, -38, AIR)
        g.fill(7, fy, -40, 7, fy + 3, -38, AIR)
        g.fill(-9, fy, -59, -9, fy + 3, -57, AIR)
        g.fill(7, fy, -59, 7, fy + 3, -57, AIR)
        # Walkable Staircase in Central Hallway
        draw_staircase(g, -2, fy, -46, steps=9, dx=0, dz=-1, width=3)
        # Reserve East Lab Supply Chest (themed furniture built cleanly in furnish_element_institute)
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
        shell_blk = DARK_TILE if y < 58 else DARK_POL
        if y in (19, 63):
            shell_blk = P_ACCENT
        g.cylinder(tx, y, tz, y, r_out, r_in, shell_blk)
        # Four pairs of service risers trace the waist up to the exhaust louvers.
        for k in range(4):
            for offset in (-7, 7):
                angle = math.radians(45 + k * 90 + offset)
                fx = tx + round(math.cos(angle) * (r_out + 0.8))
                fz = tz + round(math.sin(angle) * (r_out + 0.8))
                g.fill(fx - 1, y, fz - 1, fx + 1, y, fz + 1, DARK_POL)
                g.set(fx + round(math.cos(angle)), y, fz + round(math.sin(angle)), BRIGHT_COPPER)
        if y in (59, 63, 67, 71):
            g.cylinder(tx, y, tz, y, r_out + 2.2, r_out - 0.8, AGED_COPPER)
    g.cylinder(tx, 72, tz, 72, 11.6, 8.0, DARK_POL)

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
    for x in range(27, 42):
        y = 11 + abs((x - 27) % 10 - 5)
        for z in (2, 14):
            g.fill(x, y, z, x, y + 1, z, AGED_COPPER)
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
    g.fill(-40, 15, hz - 4, -26, 16, hz - 4, "annihilation:ueg_glass_railing[facing=south]")
    g.fill(-40, 15, hz + 4, -26, 16, hz + 4, "annihilation:ueg_glass_railing[facing=north]")

    # Deeply furnish all 8 interior zones & docked Orbital Shuttle!
    furnish_element_institute(g)
    verify_chest_reachability(g, (0, 1, 74), "element_institute")

    return g


# ==============================================================================
# 2. BUILD: UEG HOURGLASS NEXUS ORBITAL STARPORT & GRAND MUSEUM — ROUND 2
# ==============================================================================
def draw_field_pylon(g: VoxelGrid, px: int, pz: int, height: int) -> None:
    """A flared magnetic yoke with a recessed emitter between two swept pole pieces."""
    shoulder = round(height * 0.70)
    g.cone(px, 0, pz, shoulder, 10, 5.5, DARK_BRICK, hollow_thick=2.5)
    for y in range(shoulder + 1):
        t = y / shoulder
        reach = 6 + round(9 * (1 - t) ** 3)
        for side in (-1, 1):
            x = px + side * reach
            g.fill(x - 2, y, pz - 3, x + 2, y, pz + 3, DARK_POL)
            g.fill(x - 1, y, pz + 3, x + 1, y, pz + 3, AGED_COPPER)
            if y < 16:
                g.fill(min(x, px), y, pz - 2, max(x, px), y, pz + 2, DARK_TILE)
        g.fill(px - 1, y, pz + round(10 - 4.5 * t), px + 1, y, pz + round(10 - 4.5 * t), VOID_BLK)
    # Radial arms physically connect the field collar to its shaft.
    collar = shoulder - 8
    g.fill(px - 13, collar, pz - 1, px + 13, collar + 1, pz + 1, COPPER)
    g.fill(px - 1, collar, pz - 13, px + 1, collar + 1, pz + 13, COPPER)
    g.cylinder(px, collar, pz, collar + 1, 13.5, 11.8, DARK_POL)
    g.cylinder(px, collar + 2, pz, collar + 2, 13, 11.8, AETHER_BLK)
    g.cylinder(px, shoulder, pz, shoulder + 1, 6.2, 0, AGED_COPPER)
    span = height - shoulder
    for dy in range(1, span + 1):
        t = dy / span
        offset = round(4 + 5 * math.sin(t * math.pi) - 2 * t)
        width = 2 if t < 0.72 else 1
        depth = 1 + round(3 * (1 - t))
        y = shoulder + dy
        for side in (-1, 1):
            # The east relay has one long pole. The west yokes enclose their emitter.
            if px > 0 and side == 1 and t > 0.73:
                continue
            x = px + side * offset
            g.fill(x - width, y, pz - depth, x + width, y, pz + depth, DARK_POL)
            g.fill(x - width, y, pz + depth, x + width, y, pz + depth, AGED_COPPER)
            g.fill(x - side * width, y, pz - 1, x - side * width, y, pz + 1, AETHER_BLK)
        if t < 0.67:
            radius = 1 + round(1.7 * math.sin(math.pi * t / 0.67))
            g.cylinder(px, y, pz, y, radius, 0, PURP_GLASS)
            g.set(px, y, pz, PLASMA_CORE)


def draw_docking_wings(g: VoxelGrid) -> None:
    """Swept landing shoulders with open truss webs between the armor and lower chord."""
    for z in range(63, 111):
        t = (z - 63) / 47
        reach = 10 + round(22 * (1 - t))
        deck = 2 + round(5 * (1 - t))
        for side in (-1, 1):
            g.fill(side * 8, deck, z, side * reach, deck, z, AGED_COPPER)
            g.fill(side * 8, deck - 1, z, side * reach, deck - 1, z, DARK_POL)
            g.set(side * reach, deck, z, QUARTZ)
            g.set(side * (reach - 2), deck, z, BRIGHT_COPPER)
            if reach >= 17:
                g.set(side * 12, deck, z, DARK_TILE)
                if (z - 63) % 12 < 7:
                    g.fill(side * 14, deck, z, side * (reach - 3), deck, z, C_GRATE)
            g.fill(side * 8, -2, z, side * 9, deck - 1, z, DARK_BRICK)
            g.fill(side * (reach - 1), -3, z, side * reach, -2, z, DARK_POL)
            web = -2 + round((deck + 1) * abs((z - 63) % 12 - 6) / 6)
            g.fill(side * (reach - 2), web - 2, z, side * reach, web, z, COPPER)
            if (z - 63) % 12 == 0:
                g.fill(side * 8, -3, z, side * reach, -2, z, DARK_POL)
                g.set(side * reach, deck, z, LIGHT)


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
        draw_field_pylon(g, px, pz, ph)

    for (ax0, az0, ay0), (ax1, az1, ay1) in (
        ((-42, -42, 68), (42, -42, 68)),
        ((-42, -42, 58), (-42, 42, 58)),
        ((42, -42, 58), (42, 42, 58)),
    ):
        for i in range(85):
            t = i / 84
            bx = round(ax0 + (ax1 - ax0) * t)
            bz = round(az0 + (az1 - az0) * t)
            rise = math.sin(t * math.pi)
            by = round(ay0 + 18 * rise)
            lower = round(ay0 + 10 * rise)
            g.fill(bx - 1, by - 1, bz - 1, bx + 1, by, bz + 1, AGED_COPPER)
            g.set(bx, by + 1, bz, COPPER)
            g.fill(bx - 1, lower - 1, bz - 1, bx + 1, lower, bz + 1, DARK_POL)
            web = lower + round((by - lower) * abs(i % 12 - 6) / 6)
            g.fill(bx, web - 1, bz, bx, web + 1, bz, AETHER_BLK)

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
        if bx % 4 == 0:
            for z in (-5, 5):
                g.fill(bx, ay, z, bx, 0, z, AGED_COPPER)

    # Chamfered Cathedral Archive Palace + Sweeping Barrel-Vault Skylight Roof + Central Monument Spire!
    g.cone(99, -18, 0, -1, r_bot=6.0, r_top=25.0, block=OBSIDIAN)
    draw_ribbed_building(g, 76, 0, -28, 122, 22, 28, floor_h=8, glass_mat=PURP_GLASS, accent_mat=AETHER_BLK, rib_step=6, chamfer=6)
    draw_barrel_vault_roof(g, 80, 22, -24, 118, 24, height=16, along_z=True, glass_mat=PURP_GLASS, accent_mat=AETHER_BLK)
    # Paired archive buttresses follow the vault across the end gable and fold onto the nave.
    for side in (-1, 1):
        for z in (-23, -10, 10, 23):
            for y in range(1, 35):
                dist = 23 - round(13 * (y / 34) ** 2)
                x = 99 + side * dist
                g.fill(x - 1, y, z - 1, x + 1, y, z + 1, DARK_POL)
                g.fill(x + side, y, z - 1, x + side, y, z + 1, AGED_COPPER)
                if y in (8, 21, 32):
                    g.set(x + side, y, z, LIGHT)
        for y in range(1, 40):
            x = 99 + side * (18 - round(16 * (y / 39) ** 1.6))
            g.fill(x - 1, y, 24, x + 1, y, 28, DARK_POL)
            g.fill(x - 1, y, 29, x + 1, y, 29, BRIGHT_COPPER)
            g.set(x - side, y, 29, AETHER_BLK)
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
    # Rejoin the spire through both mezzanine openings and carry the instrument ring on spokes.
    for y in (9, 17):
        g.cylinder(99, y, 0, y, 2.2, 0, AETHER_BLK)
    g.fill(94, 13, 0, 104, 13, 0, AGED_COPPER)
    g.fill(99, 13, -5, 99, 13, 5, AGED_COPPER)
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
    g.fill(76, 10, -6, 77, 10, 6, AGED_COPPER)
    for idx in range(8):
        vx = 84 + (idx % 2) * 30
        vz = -20 + (idx // 2) * 13
        draw_vitrine(g, vx, 1, vz, chest_kind=10 + idx, accent_mat=AETHER_BLK)
        # One to eight illuminated catalog ticks on the display's rear lintel.
        g.fill(vx - 2, 4, vz + 2, vx + 2, 5, vz + 2, AGED_COPPER)
        for i in range(idx + 1):
            g.set(vx - 2 + i % 4, 5 - i // 4, vz + 2, LIGHT)
        g.fill(vx - 2, 1, vz + 2, vx - 2, 4, vz + 2, DARK_POL)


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
    # Recessed cryo-pod alcoves & oasis bridges are built cleanly in furnish_hourglass_nexus()!
    for dy in range(0, 24):
        r_d = 24.5 * math.cos((dy / 23.0) * math.pi * 0.48)
        if r_d < 3.0:
            break
        g.cylinder(bx_c, 2 + dy, bz_c, 2 + dy, r_d, r_d - 1.2, CYAN_GLASS)
        if dy % 6 == 0:
            g.cylinder(bx_c, 2 + dy, bz_c, 2 + dy, r_d + 0.5, r_d - 1.2, QUARTZ)
        if dy > 0:
            previous = 24.5 * math.cos(((dy - 1) / 23) * math.pi * 0.48)
            g.cylinder(bx_c, 1 + dy, bz_c, 1 + dy, previous, r_d - 0.5, CYAN_GLASS)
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
    # Bridge interior consoles, quantum racks & 2F->3F stairs are crafted in furnish_hourglass_nexus()!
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

    # ---------- 6. South approach and docking shoulders ----------
    g.fill(-8, 0, 56, 8, 1, 114, DARK_BRICK)
    g.fill(-6, 1, 56, 6, 1, 114, QUARTZ)
    for z in range(56, 115):
        g.fill(-3, 1, z, 3, 1, z, DARK_TILE)
        g.set(0, 1, z, LIGHT if z % 8 < 3 else AGED_COPPER)
    g.fill(-7, 2, 54, 7, 18, 62, AIR)
    draw_docking_wings(g)
    # A single tall threshold, then two progressively lower approach frames.
    arch_specs = [(64, 23), (84, 15), (104, 10)]
    for az, ah in arch_specs:
        # Left & right tapered piers + parabolic overhead crown
        g.fill(-9, 2, az, -7, ah - 4, az + 2, DARK_POL)
        g.fill(7, 2, az, 9, ah - 4, az + 2, DARK_POL)
        for dx_a in range(-9, 10):
            norm = dx_a / 9.5
            cy_a = int(round((ah - 5) + 5.0 * math.sqrt(max(0.0, 1.0 - norm * norm))))
            g.fill(dx_a, cy_a, az, dx_a, cy_a + 1, az + 2, AGED_COPPER if abs(dx_a) > 2 else LIGHT)
            if abs(dx_a) >= 7:
                g.fill(dx_a, ah - 4, az, dx_a, cy_a, az + 2, DARK_POL)
                g.fill(dx_a, cy_a, az + 3, dx_a, cy_a + 1, az + 3, BRIGHT_COPPER)
        g.set(-9, ah // 2, az + 1, AETHER_BLK)
        g.set(9, ah // 2, az + 1, AETHER_BLK)
        # Underside Anti-Gravity Suspension Thruster Pods!
        g.cone(0, -8, az + 1, -1, r_bot=2.5, r_top=6.5, block=OBSIDIAN)
        g.set(0, -9, az + 1, LIGHT)

    # Link the four decks through the raised perimeter tiers with level, lit thresholds.
    for z in range(46, 63):
        g.fill(-5, 1, z, 5, 6, z, AIR)
        g.fill(-5, 0, z, 5, 0, z, DARK_POL)
        g.set(0, 0, z, AETHER_BLK)
    for a in range(46, 64):
        for x, z in ((a, 0), (-a, -6), (0, -a)):
            g.fill(x - 2, 1, z - 2, x + 2, 6, z + 2, AIR)
            g.fill(x - 2, 0, z - 2, x + 2, 0, z + 2, DARK_POL)
    # Anchor the three elevated observation boxes to the inside lip beside the openings.
    for side in (-1, 1):
        g.fill(side * 46, 5, 3, side * 58, 6, 4, DARK_POL)
    g.set(-50, 7, -4, AIR)
    g.set(-50, 7, -3, LIGHT)
    g.fill(4, 5, -58, 5, 6, -46, DARK_POL)

    # Deeply furnish all 5 epic districts of the Orbital Starport!
    furnish_hourglass_nexus(g)
    verify_chest_reachability(g, (0, 2, 112), "hourglass_nexus")

    return g


def main() -> None:
    print("[v5.7] Building UEG Element Research Institute (136-Block Architecture & Rich Interiors)...")
    inst = build_element_institute()
    t1 = render_review_sheet(
        inst,
        "UEG 本征元素分研院超级综合体 · v5.7 全精装定稿",
        ARTIFACT_DIR / "monument_institute_final.png",
        aerial_cam=(108, 86, 127),
        front_cam=(14, 30, 156),
        cutaway_cam=(80, 67, 93),
        look_at=(4, 13, 5),
        front_target=(8, 25, 0),
        cutaway_target=(6, -11, 8),
        cutaway_y=13,
        floorplan_y=1,
        sky_top=(18, 32, 58),
        sky_bot=(48, 78, 112),
    )
    t1_int = render_interior_showcase(
        inst,
        "UEG 本征元素分研院 · 室内四大功能区近景特写",
        ARTIFACT_DIR / "monument_institute_interiors.png",
        panels=[
            ((28, 24, 78), (0, 2, 48), 7, "1. 南翼公共科学博物馆大厅 (接待台/11元素徽章/展柜/天体仪)"),
            ((-36, 26, -24), (-4, 2, -52), 7, "2. 北翼 1F 精密理化与光学实验室 (通风橱/手套箱/机械臂/激光台)"),
            ((-34, 34, -26), (-8, 11, -50), 17, "3. 北翼 2F 量子超算中心与休息吧 (倒挂金铜量子机/光纤地沟/沙发吧)"),
            ((-30, 32, 14), (-56, 17, -10), 28, "4. 西翼高架停机坪实景穿梭机 + 航管塔台"),
        ],
        sky_top=(14, 24, 42),
        sky_bot=(30, 50, 76),
    )
    sz1 = inst.export_uegstruct(
        OUT_MONUMENTS / "element_institute.uegstruct",
        clear_boxes=[
            # South ceremonial forecourt & reflecting pools open air
            (-32, 1, 65, 32, 26, 78),
            # West bridge & helipad flight deck open air
            (-42, 15, -14, -24, 24, -2),
            # North HQ rooftop radar deck open air
            (-22, 37, -60, 18, 52, -34),
            # East power plant roof & cooling manifold open air
            (38, 17, -12, 76, 28, 26),
        ],
        clear_cylinders=[
            # West helipad airspace (for docked orbital shuttle)
            (-56, 15, -8, 32, 19.0),
            # Central dome oculus open skylight chimney
            (0, 1, 0, 66, 9.5),
            # Cooling tower inner hollow stack
            (60, 1, 8, 74, 7.0),
        ],
    )
    print(f"  Institute: ext {t1:.1f}s + int {t1_int:.1f}s | {inst.non_air_count():,} blocks | {len(inst.palette)} palette states -> {sz1/1024:.1f} KB")

    print("[v5.7] Building UEG Hourglass Nexus Orbital Starport (136-Block Architecture & Rich Interiors)...")
    nexus = build_hourglass_nexus()
    t2 = render_review_sheet(
        nexus,
        "UEG 双界沙漏总控星港圣殿 · v5.7 全精装定稿",
        ARTIFACT_DIR / "monument_nexus_final.png",
        aerial_cam=(175, 164, 198),
        front_cam=(45, 45, 227),
        cutaway_cam=(127, 91, 123),
        look_at=(11, 41, -9),
        front_target=(13, 34, -1),
        cutaway_target=(14, -14, 1),
        cutaway_y=12,
        floorplan_y=1,
        sky_top=(10, 14, 34),
        sky_bot=(26, 36, 72),
    )
    t2_int = render_interior_showcase(
        nexus,
        "UEG 双界沙漏总控星港 · 四大室内圣殿近景特写",
        ARTIFACT_DIR / "monument_nexus_interiors.png",
        panels=[
            ((66, 26, 32), (99, 3, 0), 8, "1. 东翼黄金纪元总博物馆 (#01-#08黑匣子/11元素墙/全息展岛)"),
            ((-68, 28, 22), (-99, 3, -6), 8, "2. 西翼生态休眠穹顶 (12座2格休眠舱/医疗床/水培生态湖)"),
            ((34, 26, -64), (0, 3, -94), 11, "3. 北翼 1F 轨道司令舰桥 (全息沙漏桌/星舰总舵台/作战席)"),
            ((30, 36, -66), (0, 14, -96), 22, "4. 北翼 2F 量子算力甲板 & 参谋会议室 (倒挂量子机/白板/长桌)"),
        ],
        sky_top=(10, 14, 32),
        sky_bot=(22, 34, 62),
    )
    sz2 = nexus.export_uegstruct(
        OUT_MONUMENTS / "hourglass_nexus.uegstruct",
        clear_boxes=[
            # South triumphal arch skyway & manta wings open airspace
            (-32, 2, 56, 32, 28, 118),
            # East, West, North bridge open walkways
            (54, 2, -7, 78, 14, 7),
            (-78, 2, -13, -54, 14, 1),
            (-9, 2, -78, 9, 14, -56),
        ],
        clear_cylinders=[
            # Colossal 120-block open-sky Boss arena!
            (0, 1, 0, 74, 61.5),
            # West Biosphere dome interior airspace
            (-99, 2, -6, 26, 23.5),
        ],
    )
    print(f"  Nexus: ext {t2:.1f}s + int {t2_int:.1f}s | {nexus.non_air_count():,} blocks | {len(nexus.palette)} palette states -> {sz2/1024:.1f} KB")


if __name__ == "__main__":
    main()
