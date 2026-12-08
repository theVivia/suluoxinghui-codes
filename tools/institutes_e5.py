#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
E5 Law-Phase Elemental Super Research Institutes (v6.0)
-------------------------------------------------------
Builds, furnishes, validates (palette + single @core + 100% 3D BFS reachability),
exports `.uegstruct` blueprints, and renders 4-panel 1920x1080 architectural review sheets for:
  1. birtho — UEG [生相] 双螺旋基因方舟摇篮分研院 (Twin-Crescent Bio-Ark + DNA Double-Helix Tower)
  2. deatho — UEG [凋相] 黑曜石衰变石棺隔离陵殿 (Brutalist Obsidian Sarcophagus + 4 Decay-Stack Obelisks)
  3. voido  — UEG [空相] 悬浮环轨潘宁阱星环分研院 (Floating Diamond Core + 3 Tilted 3D Penning Rings + 4 Anchor Obelisks)
"""
from __future__ import annotations

import argparse
import math
import pathlib
import sys
from typing import Callable, Dict, List, Optional, Tuple

TOOLS_DIR = pathlib.Path(__file__).resolve().parent
if str(TOOLS_DIR) not in sys.path:
    sys.path.insert(0, str(TOOLS_DIR))

from institute_common import (
    AIR,
    P_CORE,
    adir,
    draw_parabolic_arch,
    draw_stair_flight,
    emblem,
    fdir,
    furnish_standard_lab_cluster,
    place_open_chest_bay,
    place_sanctum_core_altar,
    ueg,
    verify_and_export_institute,
)
from voxel_studio import VoxelGrid

# ---------------------------------------------------------------------------
# Shared Architectural Helpers
# ---------------------------------------------------------------------------

def _draw_thick_sphere(g: VoxelGrid, cx: float, cy: float, cz: float, radius: float, mat: str) -> None:
    r = int(math.ceil(radius))
    r2 = (radius + 0.15) ** 2
    ix0, iy0, iz0 = int(round(cx)), int(round(cy)), int(round(cz))
    for dy in range(-r, r + 1):
        for dz in range(-r, r + 1):
            for dx in range(-r, r + 1):
                if dx * dx + dy * dy + dz * dz <= r2:
                    g.set(ix0 + dx, iy0 + dy, iz0 + dz, mat)


def _draw_3d_segment(
    g: VoxelGrid,
    p0: Tuple[float, float, float],
    p1: Tuple[float, float, float],
    radius: float,
    mat: str,
    core_mat: Optional[str] = None,
) -> None:
    dx, dy, dz = p1[0] - p0[0], p1[1] - p0[1], p1[2] - p0[2]
    dist = math.sqrt(dx * dx + dy * dy + dz * dz)
    steps = max(1, int(math.ceil(dist * 2.0)))
    for i in range(steps + 1):
        t = i / steps
        x = p0[0] + dx * t
        y = p0[1] + dy * t
        z = p0[2] + dz * t
        _draw_thick_sphere(g, x, y, z, radius, mat)
        if core_mat is not None and radius >= 1.2:
            g.set(int(round(x)), int(round(y)), int(round(z)), core_mat)


def _place_custom_chest_bay(
    g: VoxelGrid,
    x: int,
    y: int,
    z: int,
    facing_ord: int,
    kind: int,
    pedestal_mat: str,
    accent_mat: str,
    emblem_mat: str,
    light_mat: str,
) -> None:
    """Wrapper over place_open_chest_bay that also tints the overhead light strip to institute theme."""
    place_open_chest_bay(g, x, y, z, facing_ord, kind, pedestal_mat, accent_mat, emblem_mat)
    fdx, fdz = [(0, -1), (0, 1), (-1, 0), (1, 0)][facing_ord & 3]
    g.set(x - fdx, y + 2, z - fdz, light_mat)


def _draw_hanging_garden_patch(
    g: VoxelGrid,
    cx: int,
    y: int,
    cz: int,
    rx: int,
    rz: int,
    moss_mat: str,
    leaf_mat: str,
    flower_mat: str,
    light_mat: str,
    vine_drop: int = 3,
) -> None:
    """Organic terraced moss & leaf cluster with glowing grow-strip trim and hanging leaf tendrils."""
    for dx in range(-rx, rx + 1):
        for dz in range(-rz, rz + 1):
            norm = (dx / max(1, rx)) ** 2 + (dz / max(1, rz)) ** 2
            if norm > 1.05:
                continue
            wx, wz = cx + dx, cz + dz
            g.set(wx, y, wz, moss_mat)
            if norm < 0.55 and (dx + dz) % 2 == 0:
                g.set(wx, y + 1, wz, flower_mat if (dx * 3 + dz) % 5 == 0 else leaf_mat)
                if norm < 0.22:
                    g.set(wx, y + 2, wz, leaf_mat)
            elif norm > 0.78 and (dx + dz) % 3 == 0:
                g.set(wx, y, wz, light_mat)
                # Hanging vines on outer lip
                drop = 1 + abs(dx * 7 + dz * 11) % max(1, vine_drop)
                for dy in range(1, drop + 1):
                    if g.get(wx, y - dy, wz) == AIR:
                        g.set(wx, y - dy, wz, leaf_mat)


# ===========================================================================
# 1. BIRTHO — UEG [生相] 双螺旋基因方舟摇篮分研院 (Double-Helix Gene Ark)
# ===========================================================================

def build_birtho() -> Tuple[pathlib.Path, pathlib.Path, int]:
    """Build UEG Birtho Double-Helix Gene Ark Institute."""
    g = VoxelGrid(-66, -12, -66, 66, 68, 66)

    CERAMIC = ueg("ceramic_wall")
    CER_PANEL = ueg("ceramic_panel")
    CER_FLUTED = adir("ceramic_fluted_pillar", "y")
    CER_SLAB = ueg("ceramic_slab")
    FLOOR_L = ueg("floor_tile_light")
    FLOOR_D = ueg("floor_tile_dark")
    GUIDE_L = ueg("floor_guide_light")
    BASALT = ueg("basalt_structural_shoe")
    TITAN = ueg("titanium_plating")
    LIGHT_EM = ueg("light_strip_emerald")
    LIGHT_CY = ueg("light_strip_cyan")
    EMERALD = "minecraft:emerald_block"
    MOSS = "minecraft:moss_block"
    LEAF = "minecraft:oak_leaves"
    AZALEA = "minecraft:azalea_leaves"
    FLOWER = "minecraft:flowering_azalea_leaves"
    G_LIME = "minecraft:lime_stained_glass"
    G_WHITE = "minecraft:white_stained_glass"
    G_MULLION = ueg("curtain_wall_mullion")
    G_SKY = ueg("skylight_grid")
    G_ARMOR = ueg("armored_glass")
    EMB = emblem("birtho")

    # ------------------------------------------------------------------
    # A. Stepped Organic Foundation & Ceremonial Plaza (y = -12..0)
    # ------------------------------------------------------------------
    # Deep foundation core so building embeds cleanly on hilly terrain
    for y in range(-12, 0):
        # Taper outward slightly near ground level
        grow = (y + 12) * 0.45
        g.cylinder(0, y, 0, y, 54.0 + grow, 0.0, BASALT if y < -4 else TITAN)
        # South promenade foundation
        g.fill(-14, y, 22, 14, y, 60, BASALT if y < -4 else TITAN)
        # North conservatory foundation
        g.cylinder(0, y, -34, y, 21.0 + grow * 0.3, 0.0, BASALT if y < -4 else TITAN)

    # White ceramic perimeter skirt band at y=-2..-1
    g.cylinder(0, -2, 0, -1, 59.5, 56.5, CER_PANEL)
    g.cylinder(0, -1, 0, -1, 59.8, 58.6, LIGHT_EM)

    # Main bright gallery floor deck at y=0
    g.cylinder(0, 0, 0, 0, 58.0, 0.0, FLOOR_L)
    g.cylinder(0, 0, 0, 0, 58.5, 56.8, CERAMIC)
    g.cylinder(0, 0, 0, 0, 56.8, 55.8, MOSS)
    # Concentric emerald & guide-light architectural rings in main plaza
    g.cylinder(0, 0, 0, 0, 21.5, 20.5, GUIDE_L)
    g.cylinder(0, 0, 0, 0, 18.0, 16.5, CER_PANEL)
    g.cylinder(0, 0, 0, 0, 13.5, 12.2, EMERALD)
    g.cylinder(0, 0, 0, 0, 12.0, 7.5, FLOOR_L)
    g.cylinder(0, 0, 0, 0, 7.5, 6.4, GUIDE_L)

    # South ceremonial promenade deck (z=+18..+60)
    g.fill(-14, 0, 18, 14, 0, 60, FLOOR_L)
    g.fill(-14, 0, 18, -13, 0, 60, CERAMIC)
    g.fill(13, 0, 18, 14, 0, 60, CERAMIC)
    g.fill(-4, 0, 18, 4, 0, 59, CER_PANEL)
    g.fill(-5, 0, 18, -5, 0, 59, GUIDE_L)
    g.fill(5, 0, 18, 5, 0, 59, GUIDE_L)
    g.fill(0, 0, 20, 0, 0, 58, GUIDE_L)
    # South promenade lush moss borders + glowing curved bio-ribs
    for side in (-1, 1):
        g.fill(side * 9, 0, 32, side * 12, 0, 56, MOSS)
        for z in range(34, 57, 6):
            g.set(side * 10, 1, z, fdir("planter_tech", "west" if side > 0 else "east"))
            g.set(side * 7, 1, z, fdir("beacon_bollard", "south"))
            # Curved ceremonial gateway ribs arching over the promenade
            if z in (38, 46, 54):
                peak = 13 if z == 38 else (11 if z == 46 else 9)
                draw_parabolic_arch(g, -13, z, 13, z, 1, peak, 1, CERAMIC, LIGHT_EM)
                g.set(-13, 2, z, EMB)
                g.set(13, 2, z, EMB)

    # Entry welcome banners & reception pavilion markers at z=58
    for sx in (-12, 12):
        g.fill(sx - 1, 1, 57, sx + 1, 6, 59, CERAMIC)
        g.set(sx, 3, 59, EMB)
        g.set(sx, 4, 59, LIGHT_EM)
        g.set(sx, 7, 58, fdir("beacon_bollard", "south"))
    for sx in (-7, 7):
        g.set(sx, 1, 57, fdir("banner_stand", "south"))

    # ------------------------------------------------------------------
    # B. Twin Sweeping Curved Crescent Bio-Ark Wings (East & West)
    # ------------------------------------------------------------------
    # Parametric crescent wings embracing central rotunda:
    # East wing: angle in [-64 deg, +64 deg] around +X
    # West wing: angle in [116 deg, 244 deg] around -X
    for side in (-1, 1):
        base_ang = 0.0 if side > 0 else math.pi
        for ix in range(-60, 61):
            if side > 0 and ix < 12:
                continue
            if side < 0 and ix > -12:
                continue
            for iz in range(-54, 55):
                r = math.hypot(ix, iz)
                if r < 18.5 or r > 57.5:
                    continue
                ang = math.atan2(iz, ix)
                # Angular offset from wing centerline
                dang = math.atan2(math.sin(ang - base_ang), math.cos(ang - base_ang))
                max_a = math.radians(66.0)
                if abs(dang) > max_a:
                    continue
                t = abs(dang) / max_a  # 0 at wing belly (E/W), 1 at sharp crescent prow tips (N/S)
                # Sweeping crescent radial bounds
                r_in = 22.0 + 4.5 * (t ** 1.7)
                r_out = 53.5 - 17.5 * (t ** 1.55)
                if r < r_in or r > r_out:
                    continue
                # Radial normalized position u in [0..1] from inner court to outer back
                span_r = max(1.0, r_out - r_in)
                u = (r - r_in) / span_r

                # Dramatic swooping roof elevation:
                # Rises high over the belly (y=21) and flares gracefully upward at the outer spine & prow tips!
                h_belly = 18.0 * (1.0 - 0.30 * (t ** 1.4))
                h_arch = 5.5 * math.sin(u * math.pi) + 3.5 * (u ** 1.6)
                # Dramatic uplifted prow tips for futuristic bio-ark silhouette
                h_prow = 4.0 * (t ** 2.6) * (0.4 + 0.6 * u)
                y_roof = int(round(h_belly + h_arch + h_prow))

                # Wall vs interior classification
                on_inner = (r - r_in) < 1.6
                on_outer = (r_out - r) < 1.8
                on_tip = (max_a - abs(dang)) * r < 2.2
                # Curved structural rib spacing every 13 degrees
                ang_deg = math.degrees(dang)
                is_rib = abs(((ang_deg + 65.0) % 13.0) - 6.5) > 5.45

                # Floor at y=0
                g.set(ix, 0, iz, FLOOR_L if not on_outer else CERAMIC)
                # Second story mezzanine terrace deck at y=10 (recessed from inner wall for double-height gallery feel!)
                has_mezz = (u >= 0.34 and u <= 0.92 and t < 0.80)
                if has_mezz:
                    g.set(ix, 10, iz, FLOOR_L if u < 0.84 else CER_PANEL)
                    if u < 0.40:
                        g.set(ix, 11, iz, fdir("glass_railing", "west" if side > 0 else "east"))

                # Clear interior air
                for y in range(1, y_roof):
                    if has_mezz and y in (10, 11):
                        continue
                    g.set(ix, y, iz, AIR)

                # Outer shell walls (layered ceramic ribs + recessed emerald/white glass + glowing bands)
                if on_inner or on_outer or on_tip:
                    for y in range(1, y_roof + 1):
                        if is_rib or on_tip:
                            g.set(ix, y, iz, CER_FLUTED if y % 4 != 0 else CER_PANEL)
                        elif y in (1, 9, 10, y_roof - 1, y_roof):
                            if y == 10 or y == y_roof - 1:
                                g.set(ix, y, iz, LIGHT_EM if on_outer else LIGHT_CY)
                            else:
                                g.set(ix, y, iz, CERAMIC)
                        else:
                            # Panoramic curved bio-glass facade
                            g.set(ix, y, iz, G_LIME if (y % 3 == 0) else G_WHITE)

                # Sculpted sweeping carapace roof shell (2 blocks thick at ribs)
                if is_rib:
                    g.set(ix, y_roof, iz, CERAMIC)
                    g.set(ix, y_roof + 1, iz, CERAMIC)
                    if u > 0.25 and u < 0.85:
                        g.set(ix, y_roof + 2, iz, LIGHT_EM if (int(round(r)) % 4 == 0) else CER_PANEL)
                else:
                    # Stepped hanging garden terraces embedded into the outer upper ark roof!
                    if 0.50 <= u <= 0.82 and t < 0.65:
                        g.set(ix, y_roof, iz, MOSS)
                        if (ix + iz) % 2 == 0:
                            g.set(ix, y_roof + 1, iz, FLOWER if (ix * 3 + iz) % 7 == 0 else LEAF)
                    elif 0.16 <= u <= 0.44:
                        g.set(ix, y_roof, iz, G_SKY if (ix + iz) % 3 != 0 else G_LIME)
                    else:
                        g.set(ix, y_roof, iz, CER_PANEL)

    # Dramatic sweeping cantilevered parabolic exterior ribs landing EXACTLY on each crescent's outer wall!
    for side in (-1, 1):
        max_a = math.radians(66.0)
        for ang_deg in (-44, -22, 0, 22, 44):
            t_a = abs(math.radians(ang_deg)) / max_a
            r_in_rib = 22.0 + 4.5 * (t_a ** 1.7)
            r_out_rib = 52.5 - 17.5 * (t_a ** 1.55)
            ang = math.radians(ang_deg) if side > 0 else math.pi - math.radians(ang_deg)
            x_in = int(round(math.cos(ang) * r_in_rib))
            z_in = int(round(math.sin(ang) * r_in_rib))
            x_out = int(round(math.cos(ang) * r_out_rib))
            z_out = int(round(math.sin(ang) * r_out_rib))
            draw_parabolic_arch(g, x_in, z_in, x_out, z_out, 14, 28 if ang_deg == 0 else 25, 1, CERAMIC, LIGHT_EM)

    # Hanging sky-gardens cascading from the crescent terraces (visible in Aerial & Front Elevation!)
    for sx, sy, sz in (
        (36, 12, 26), (-36, 12, 26),
        (42, 16, 12), (-42, 16, 12),
        (44, 17, -12), (-44, 17, -12),
        (35, 13, -26), (-35, 13, -26),
    ):
        _draw_hanging_garden_patch(g, sx, sy, sz, 4, 4, MOSS, LEAF, FLOWER, LIGHT_EM, vine_drop=4)

    # ------------------------------------------------------------------
    # C. Central Sunlit Emerald Rotunda + Soaring DNA Double-Helix Tower
    # ------------------------------------------------------------------
    # Ground rotunda enclosure (r=18.5, y=0..18)
    g.cylinder(0, 1, 0, 17, 18.5, 17.2, G_WHITE)
    g.cylinder(0, 1, 0, 17, 17.0, 0.0, AIR)
    # Horizontal emerald & white ceramic rotunda rings
    for ry in (1, 9, 17, 18):
        g.cylinder(0, ry, 0, ry, 19.2, 17.2, CERAMIC if ry != 9 else CER_PANEL)
    g.cylinder(0, 10, 0, 10, 19.4, 18.4, LIGHT_EM)
    g.cylinder(0, 18, 0, 18, 19.6, 18.6, LIGHT_CY)

    # 12 fluted ceramic perimeter columns around the rotunda
    for k in range(12):
        ang = (2.0 * math.pi * k) / 12.0
        px = int(round(math.cos(ang) * 18.2))
        pz = int(round(math.sin(ang) * 18.2))
        g.fill(px, 1, pz, px, 18, pz, CER_FLUTED)
        if k % 3 == 0:
            g.set(px, 19, pz, LIGHT_EM)

    # Wide open ceremonial glass-bridged portals connecting Rotunda to S, N, E, W!
    # South & North portals (x=-5..5, y=1..9)
    g.fill(-5, 1, 15, 5, 9, 25, AIR)
    g.fill(-5, 1, -26, 5, 9, -15, AIR)
    # East & West broad gallery connectors into the twin crescent wings (z=-7..7, y=1..9)
    g.fill(15, 1, -7, 27, 9, 7, AIR)
    g.fill(-27, 1, -7, -15, 9, 7, AIR)
    # Ensure solid floor under all 4 connectors
    g.fill(-6, 0, 15, 6, 0, 26, FLOOR_L)
    g.fill(-6, 0, -26, 6, 0, -15, FLOOR_L)
    g.fill(15, 0, -8, 28, 0, 8, FLOOR_L)
    g.fill(-28, 0, -8, -15, 0, 8, FLOOR_L)
    # Glowing guide lines radiating along N/S/E/W axes
    g.fill(0, 0, -25, 0, 0, 25, GUIDE_L)
    g.fill(-26, 0, 0, 26, 0, 0, GUIDE_L)
    # Portal arch trim frames
    for z in (18, -18):
        g.fill(-6, 1, z, -6, 10, z, CER_FLUTED)
        g.fill(6, 1, z, 6, 10, z, CER_FLUTED)
        g.fill(-6, 10, z, 6, 10, z, CERAMIC)
        g.fill(-5, 9, z, 5, 9, z, LIGHT_EM)
    for x in (18, -18):
        g.fill(x, 1, -8, x, 10, -8, CER_FLUTED)
        g.fill(x, 1, 8, x, 10, 8, CER_FLUTED)
        g.fill(x, 10, -8, x, 10, 8, CERAMIC)
        g.fill(x, 9, -7, x, 9, 7, LIGHT_EM)

    # Inner Translucent Bio-Atrium Glass Core Cylinder (y=18..56, slender r=8.2 so outer DNA helix pops cleanly!)
    for y in range(18, 56):
        # Gentle waist curve
        t = (y - 18) / 38.0
        r_core = 8.4 - 1.2 * math.sin(t * math.pi)
        glass_c = G_LIME if (y % 6 == 0) else G_WHITE
        g.cylinder(0, y, 0, y, r_core, r_core - 1.0, glass_c)
        g.cylinder(0, y, 0, y, r_core - 1.1, 0.0, AIR)
        # Vertical mullion ribs
        for k in range(8):
            ang = (2.0 * math.pi * k) / 8.0
            mx = int(round(math.cos(ang) * r_core))
            mz = int(round(math.sin(ang) * r_core))
            g.set(mx, y, mz, CER_PANEL if y % 6 != 0 else LIGHT_CY)

    # Suspended Hanging Bio-Garden Rings inside the Glass Helix Core (y=24, 36, 48)
    for gy in (24, 36, 48):
        g.cylinder(0, gy, 0, gy, 6.8, 3.6, CER_PANEL)
        g.cylinder(0, gy + 1, 0, gy + 1, 6.4, 4.0, MOSS)
        g.cylinder(0, gy, 0, gy, 3.5, 2.8, LIGHT_EM)
        for k in range(8):
            ang = (2.0 * math.pi * k) / 8.0
            bx = int(round(math.cos(ang) * 5.2))
            bz = int(round(math.sin(ang) * 5.2))
            g.set(bx, gy + 2, bz, LEAF if k % 2 == 0 else FLOWER)
            if k % 2 == 0:
                g.set(bx, gy + 3, bz, fdir("bio_incubator_dome", "south"))

    # ==================================================================
    # SIGNATURE ICON: INTERTWINED DNA DOUBLE-HELIX RIBBONS (y = 10..58)
    # ==================================================================
    # 1.35 full sweeping twists over 48 blocks with airy separation from the inner glass core ->
    # unmistakable, crisp diagonal DNA double-helix S-curves + glowing horizontal base-pair rungs!
    helix_y0, helix_y1 = 10, 58
    total_turns = 1.35
    steps = 300
    for i in range(steps + 1):
        t = i / steps
        y = helix_y0 + (helix_y1 - helix_y0) * t
        # Bold outer helix radius (15.5 -> 13.0 waist -> 14.2 crown) cleanly separated from r=8 inner glass!
        r_h = 15.6 - 2.6 * math.sin(t * math.pi * 0.85) + 1.2 * (t ** 2.2)
        ang_a = t * total_turns * 2.0 * math.pi + 0.25
        ang_b = ang_a + math.pi

        for strand_idx, ang in enumerate((ang_a, ang_b)):
            sx = math.cos(ang) * r_h
            sz = math.sin(ang) * r_h
            # Crisp 1.55-radius white ceramic structural ribbon
            _draw_thick_sphere(g, sx, y, sz, 1.55, CERAMIC)
            # Inner glowing emerald/cyan backbone ridge
            ix = math.cos(ang) * (r_h - 1.1)
            iz = math.sin(ang) * (r_h - 1.1)
            _draw_thick_sphere(g, ix, y, iz, 0.95, LIGHT_EM if strand_idx == 0 else LIGHT_CY)
            # Outer emerald jewel highlight beads every step
            if i % 9 == 0:
                ox = math.cos(ang) * (r_h + 1.2)
                oz = math.sin(ang) * (r_h + 1.2)
                _draw_thick_sphere(g, ox, y, oz, 0.8, EMERALD if strand_idx == 0 else LIGHT_EM)

    # Glowing DNA Base-Pair Rungs every 5 blocks in Y (y = 16, 21, 26, ..., 51)
    for ry in range(16, 55, 5):
        t = (ry - helix_y0) / float(helix_y1 - helix_y0)
        r_h = 15.6 - 2.6 * math.sin(t * math.pi * 0.85) + 1.2 * (t ** 2.2)
        ang_a = t * total_turns * 2.0 * math.pi + 0.25
        ang_b = ang_a + math.pi
        pa = (math.cos(ang_a) * (r_h - 1.0), float(ry), math.sin(ang_a) * (r_h - 1.0))
        pb = (math.cos(ang_b) * (r_h - 1.0), float(ry), math.sin(ang_b) * (r_h - 1.0))
        pm = (0.0, float(ry), 0.0)
        # Half emerald rung, half cyan rung, joined by central luminous emerald-ceramic bond node!
        _draw_3d_segment(g, pa, pm, 0.85, LIGHT_EM, EMERALD)
        _draw_3d_segment(g, pm, pb, 0.85, LIGHT_CY, CERAMIC)
        _draw_thick_sphere(g, 0.0, float(ry), 0.0, 1.4, EMERALD if (ry // 5) % 2 == 0 else CERAMIC)

    # Crown Lotus Halo & Gene-Cradle Spire Peak (y = 56..65)
    g.cylinder(0, 56, 0, 57, 14.5, 11.5, CERAMIC)
    g.cylinder(0, 58, 0, 58, 15.0, 13.0, LIGHT_EM)
    g.cylinder(0, 57, 0, 57, 11.4, 0.0, G_SKY)
    for k in range(4):
        ang = (math.pi * 0.5) * k + math.pi * 0.25
        x0, z0 = int(round(math.cos(ang) * 14)), int(round(math.sin(ang) * 14))
        x1, z1 = int(round(math.cos(ang + math.pi) * 14)), int(round(math.sin(ang + math.pi) * 14))
        draw_parabolic_arch(g, x0, z0, x1, z1, 56, 65, 1, CERAMIC, LIGHT_CY)
    # Central luminous beacon spire at peak
    g.fill(0, 57, 0, 0, 64, 0, LIGHT_EM)
    g.set(0, 65, 0, EMERALD)
    for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        g.fill(dx, 58, dz, dx, 62, dz, CERAMIC)

    # ------------------------------------------------------------------
    # D. North Botanical Conservatory Dome Apse (z = -24..-52, y = 0..22)
    # ------------------------------------------------------------------
    ncz = -35
    g.cylinder(0, 0, ncz, 0, 19.0, 0.0, FLOOR_L)
    g.cylinder(0, 0, ncz, 0, 19.5, 18.0, CERAMIC)
    # Hemispherical glass-and-ceramic ribbed dome conservatory
    for y in range(1, 21):
        frac = (y - 1) / 19.5
        r_d = 18.5 * math.sqrt(max(0.0, 1.0 - (frac * 0.94) ** 2))
        if r_d < 2.0:
            break
        mat_d = CERAMIC if y in (1, 10) else (G_LIME if y % 4 == 0 else G_WHITE)
        g.cylinder(0, y, ncz, y, r_d, max(0.0, r_d - 1.3), mat_d)
        g.cylinder(0, y, ncz, y, max(0.0, r_d - 1.4), 0.0, AIR)
        # 8 meridian ribs
        for k in range(8):
            ang = (2.0 * math.pi * k) / 8.0
            rx = int(round(math.cos(ang) * r_d))
            rz = ncz + int(round(math.sin(ang) * r_d))
            g.set(rx, y, rz, CERAMIC if y % 5 != 0 else LIGHT_EM)
    g.cylinder(0, 20, ncz, 20, 6.2, 0.0, G_SKY)
    g.cylinder(0, 21, ncz, 21, 5.5, 4.2, LIGHT_EM)
    # Open wide arched doorway from Central Rotunda into North Conservatory
    g.fill(-6, 1, -24, 6, 9, -15, AIR)
    g.fill(-6, 0, -24, 6, 0, -15, FLOOR_L)

    # ------------------------------------------------------------------
    # E. Interior Furnishing, @core Sanctuary, Cryo/Medbay, Labs & 18 Chests
    # ------------------------------------------------------------------
    # 1. Central Sunlit Emerald Garden Rotunda & @core Dais at (0, 2, 0)
    place_sanctum_core_altar(g, 0, 1, 0, "birtho", CER_PANEL, EMERALD, LIGHT_EM)
    # Ring of 4 lush emerald garden beds + bio-incubators on the 45-deg diagonals inside rotunda
    for sx in (-1, 1):
        for sz in (-1, 1):
            gx, gz = sx * 9, sz * 9
            g.fill(gx - 2, 0, gz - 2, gx + 2, 0, gz + 2, MOSS)
            g.set(gx, 1, gz, fdir("bio_incubator_dome", "south" if sz < 0 else "north"))
            g.set(gx + sx * 2, 1, gz, fdir("planter_tech", "west" if sx > 0 else "east"))
            g.set(gx, 1, gz + sz * 2, fdir("specimen_tank", "north" if sz > 0 else "south"))
            # Open-front rotunda display chest facing inward toward @core!
            ch_x, ch_z = sx * 13, sz * 11
            face_ord = 2 if sx > 0 else 3  # W if on East, E if on West
            _place_custom_chest_bay(g, ch_x, 1, ch_z, face_ord, 0, CER_PANEL, CERAMIC, EMB, LIGHT_EM)

    # 2. South Reception Pavilion (z = +22..+34)
    g.fill(-4, 1, 28, 4, 1, 28, fdir("reception_counter", "south"))
    g.set(0, 1, 33, fdir("hologram_globe", "south"))
    for sx in (-1, 1):
        g.set(sx * 7, 1, 26, fdir("bench_museum", "west" if sx > 0 else "east"))
        g.set(sx * 7, 1, 30, fdir("bench_museum", "west" if sx > 0 else "east"))
        g.set(sx * 10, 1, 24, fdir("wall_timeline_panel", "south"))

    # 3. West Crescent Ark Wing (x = -24..-48): Cryo-Hibernation Pods & Medical Hover-Beds!
    # Line outer curved wall with 2-block cryo-hibernation pod alcoves (cryo_pod_lower + cryo_pod_upper)
    for iz in range(-22, 23, 4):
        # Compute safe interior X along West crescent belly
        t_ang = abs(iz) / 36.0
        pod_x = -int(round(46.0 - 9.0 * (t_ang ** 1.4)))
        if g.get(pod_x, 0, iz) != AIR:
            g.fill(pod_x - 1, 1, iz - 1, pod_x + 2, 4, iz + 1, AIR)
            g.set(pod_x, 1, iz, fdir("cryo_pod_lower", "east"))
            g.set(pod_x, 2, iz, fdir("cryo_pod_upper", "east"))
            g.set(pod_x - 1, 1, iz, CER_PANEL)
            g.set(pod_x - 1, 2, iz, LIGHT_CY)
            # Medical hover-bed & bio-monitor opposite cryo alcove
            bed_x = pod_x + 8
            if bed_x < -25:
                g.set(bed_x, 1, iz, fdir("medbay_bed", "west"))
                g.set(bed_x, 1, iz + 1, fdir("console_desk", "west"))
    # Cleanroom lockers & sample freezers in West North/South alcoves
    for iz in (-26, 26):
        for ix in range(-36, -27, 2):
            g.set(ix, 1, iz, fdir("sample_freezer_unit" if ix % 4 == 0 else "cleanroom_locker", "south" if iz < 0 else "north"))

    # 5 Open-front Exhibit/Lab Chest Bays in West Crescent Wing
    west_chests = [
        (-30, 1, -18, 3, 1),
        (-36, 1, -10, 3, 0),
        (-38, 1, 0, 3, 2),
        (-36, 1, 10, 3, 0),
        (-30, 1, 18, 3, 1),
    ]
    for cx, cy, cz, fo, kd in west_chests:
        _place_custom_chest_bay(g, cx, cy, cz, fo, kd, CER_PANEL, CERAMIC, EMB, LIGHT_EM)

    # 4. East Crescent Ark Wing (x = +24..+48): Embryology & Genetic Sequencing Cleanrooms!
    for iz in range(-22, 23, 4):
        t_ang = abs(iz) / 36.0
        lab_x = int(round(46.0 - 9.0 * (t_ang ** 1.4)))
        if g.get(lab_x, 0, iz) != AIR:
            g.fill(lab_x - 2, 1, iz - 1, lab_x + 1, 4, iz + 1, AIR)
            eq_cycle = [
                "bio_incubator_dome", "microscope_station", "centrifuge_rack",
                "fume_hood", "glovebox_isolator", "spectrometer_unit",
                "laser_optics_bench", "server_rack",
            ]
            eq = eq_cycle[(iz + 22) // 4 % len(eq_cycle)]
            g.set(lab_x, 1, iz, fdir(eq, "west"))
            g.set(lab_x + 1, 1, iz, CER_PANEL)
            g.set(lab_x + 1, 2, iz, LIGHT_EM)
            # Inner lab bench island
            bench_x = lab_x - 8
            if bench_x > 25:
                g.set(bench_x, 1, iz, fdir("lab_bench" if iz % 8 == 0 else "bio_incubator_dome", "east"))
                g.set(bench_x, 1, iz + 1, fdir("whiteboard_holo" if iz % 8 == 0 else "specimen_tank", "east"))
    # Lab clusters along East wing inner corridor
    furnish_standard_lab_cluster(g, 28, 1, -24, 38, -16, facing_in="south")
    furnish_standard_lab_cluster(g, 28, 1, 16, 38, 24, facing_in="north")

    # 5 Open-front Exhibit/Lab Chest Bays in East Crescent Wing
    east_chests = [
        (30, 1, -18, 2, 1),
        (36, 1, -10, 2, 0),
        (38, 1, 0, 2, 2),
        (36, 1, 10, 2, 0),
        (30, 1, 18, 2, 1),
    ]
    for cx, cy, cz, fo, kd in east_chests:
        _place_custom_chest_bay(g, cx, cy, cz, fo, kd, CER_PANEL, CERAMIC, EMB, LIGHT_EM)

    # 5. North Botanical Conservatory Sanctuary (z = -24..-48)
    g.cylinder(0, 0, ncz, 0, 11.0, 6.5, MOSS)
    g.cylinder(0, 0, ncz, 0, 6.4, 0.0, FLOOR_L)
    # Lush bio-grove ring + central Element Orrery & Bio-Incubator cluster
    g.set(0, 1, ncz, fdir("element_orrery", "south"))
    for k in range(6):
        ang = (2.0 * math.pi * k) / 6.0 + 0.52
        bx = int(round(math.cos(ang) * 8.5))
        bz = ncz + int(round(math.sin(ang) * 8.5))
        g.set(bx, 1, bz, fdir("bio_incubator_dome" if k % 2 == 0 else "specimen_tank", "south"))
        g.set(bx, 2, bz, AIR)
    # Keep wide straight center walkway through North Conservatory
    g.fill(-3, 0, -49, 3, 0, -18, FLOOR_L)
    g.fill(-3, 1, -48, 3, 4, -18, AIR)
    g.set(0, 1, ncz, fdir("element_orrery", "south"))  # restore centerpiece

    # 4 Open-front Vault/Museum Chest Bays in North Conservatory
    north_chests = [
        (-12, 1, -30, 3, 0),
        (12, 1, -30, 2, 0),
        (-9, 1, -43, 1, 2),
        (9, 1, -43, 1, 2),
    ]
    for cx, cy, cz, fo, kd in north_chests:
        _place_custom_chest_bay(g, cx, cy, cz, fo, kd, CER_PANEL, CERAMIC, EMB, LIGHT_EM)

    # 6. Twin Grand Staircases up to East & West Mezzanine Balconies (y = 0 -> 10)
    # East stair ascending South->North along x=32, z=8..-2
    draw_stair_flight(g, 32, 1, 14, 0, -1, 10, 1, CERAMIC, CER_PANEL, fdir("glass_railing", "west"))
    # West stair ascending South->North along x=-32, z=14..4
    draw_stair_flight(g, -32, 1, 14, 0, -1, 10, 1, CERAMIC, CER_PANEL, fdir("glass_railing", "east"))
    # Furnish mezzanine observation galleries at y=11 (clear landing + displays)
    for sx in (-1, 1):
        g.fill(sx * 30, 10, -8, sx * 36, 10, 5, FLOOR_L)
        g.fill(sx * 30, 11, -8, sx * 36, 15, 5, AIR)
        g.set(sx * 35, 11, -4, fdir("holo_projector", "west" if sx > 0 else "east"))
        g.set(sx * 35, 11, 0, fdir("bio_incubator_dome", "west" if sx > 0 else "east"))
        g.set(sx * 35, 11, 3, fdir("bench_museum", "west" if sx > 0 else "east"))

    # Add glowing ceiling disc lamps across ground-floor galleries
    for sx in (-1, 1):
        for iz in range(-16, 17, 8):
            if g.get(sx * 33, 8, iz) == AIR:
                g.set(sx * 33, 8, iz, fdir("ceiling_lamp", "south"))

    # Guarantee wide unobstructed circulation ring inside the crescent wings
    for sx in (-1, 1):
        g.fill(sx * 24, 1, -14, sx * 29, 4, 14, AIR)
        g.fill(sx * 24, 0, -14, sx * 29, 0, 14, FLOOR_L)

    clear_boxes = [
        (-16, 1, 34, 16, 26, 62),  # South ceremonial promenade sky clearance
    ]
    clear_cylinders = [
        (0, 1, 0, 66, 20.5),       # Central helix tower vertical airspace
        (0, 1, ncz, 26, 20.0),     # North conservatory dome clearance
    ]

    return verify_and_export_institute(
        g=g,
        el_id="birtho",
        title_zh="UEG [生相] 双螺旋基因方舟摇篮分研院 (Birtho Gene Ark)",
        entrance_pos=(0, 1, 56),
        clear_boxes=clear_boxes,
        clear_cylinders=clear_cylinders,
        aerial_cam=(110, 84, 118),
        front_cam=(18, 28, 152),
        cutaway_cam=(70, 54, 78),
        look_at=(0, 22, -2),
        front_target=(0, 27, 0),
        cutaway_target=(0, 3, -4),
        cutaway_y=8,
        floorplan_y=1,
        sky_top=(14, 34, 48),
        sky_bot=(48, 108, 118),
    )


# ===========================================================================
# 2. DEATHO — UEG [凋相] 黑曜石衰变石棺隔离陵殿 (Obsidian Sarcophagus Vault)
# ===========================================================================

def build_deatho() -> Tuple[pathlib.Path, pathlib.Path, int]:
    """Build UEG Deatho Obsidian Sarcophagus Containment Vault Institute."""
    g = VoxelGrid(-66, -12, -66, 66, 68, 66)

    OBS = ueg("obsidian_hull")
    BASALT = ueg("basalt_structural_shoe")
    TITAN = ueg("titanium_plating")
    HEX = ueg("titanium_hex_panel")
    RIB_Y = adir("titanium_ribbed", "y")
    BLAST = ueg("vault_blast_door")
    BULK = ueg("bulkhead_door_frame")
    VENT = ueg("vent_grate")
    HAZ = ueg("hazard_stripe")
    FLOOR_D = ueg("floor_tile_dark")
    DECK = ueg("reinforced_deck")
    DRAIN = ueg("floor_grate_drain")
    GUIDE_L = ueg("floor_guide_light")
    LIGHT_AM = ueg("light_strip_amber")
    SCULK = "minecraft:sculk_catalyst"
    G_GRAY = "minecraft:gray_stained_glass"
    G_BLACK = "minecraft:black_stained_glass"
    G_BROWN = "minecraft:brown_stained_glass"
    TUFF = "minecraft:polished_tuff"
    EMB = emblem("deatho")

    # ------------------------------------------------------------------
    # A. Heavy Wasteland Foundation & Sunken Decontamination Causeway
    # ------------------------------------------------------------------
    for y in range(-12, 0):
        # Main sarcophagus foundation
        g.fill(-38, y, -54, 38, y, 40, BASALT if y < -3 else OBS)
        # South causeway foundation
        g.fill(-18, y, 36, 18, y, 62, BASALT if y < -3 else TITAN)
        # 4 Decay-stack obelisk foundations
        for sx in (-1, 1):
            for sz in (-1, 1):
                ox, oz = sx * 46, sz * 38
                g.fill(ox - 8, y, oz - 8, ox + 8, y, oz + 8, BASALT if y < -3 else OBS)

    # Outer quarantine courtyard apron at y=0 (heavy stepped dark basalt/obsidian curb + intermittent amber bollards)
    g.fill(-56, -2, -52, 56, -1, 48, BASALT)
    g.fill(-56, 0, -52, 56, 0, 48, DECK)
    g.fill(-56, 0, -52, 56, 0, -51, OBS)
    g.fill(-56, 0, 47, 56, 0, 48, OBS)
    g.fill(-56, 0, -52, -55, 0, 48, OBS)
    g.fill(55, 0, -52, 56, 0, 48, OBS)
    # Subtle industrial hazard accents only at apron corners & perimeter warning bollards
    for sx in (-1, 1):
        for sz_c in (-51, 47):
            g.fill(sx * 55, 0, sz_c, sx * 55, 0, sz_c + (1 if sz_c > 0 else -1), HAZ)
        for bx in (-36, -20, 20, 36):
            g.set(bx, 1, 47, fdir("beacon_bollard", "south"))
            g.set(bx, 1, -51, fdir("beacon_bollard", "north"))

    # Sunken Decontamination Causeway (z = +34..+62)
    # Recessed decontamination trenches on both sides of the central armored bridge!
    g.fill(-16, 0, 34, 16, 0, 62, BASALT)
    # Central solid walkable armored causeway (x=-7..+7)
    g.fill(-7, 0, 34, 7, 0, 62, FLOOR_D)
    g.fill(-6, 0, 34, -6, 0, 61, HAZ)
    g.fill(6, 0, 34, 6, 0, 61, HAZ)
    g.fill(-2, 0, 34, 2, 0, 61, DECK)
    g.fill(0, 0, 34, 0, 0, 60, GUIDE_L)
    # Sunken glowing amber radiation-scrubbing trenches (x = ±8..±12, y = -2..0)
    for side in (-1, 1):
        xa, xb = (8, 12) if side > 0 else (-12, -8)
        g.fill(xa, -2, 36, xb, -2, 60, SCULK)
        g.fill(xa, -1, 36, xb, -1, 60, AIR)
        for z in range(38, 60, 4):
            g.fill(xa, -2, z, xb, -2, z, LIGHT_AM)
            g.fill(xa, 0, z, xb, 0, z, VENT)
        # Flanking battered obsidian blast walls along causeway
        wx = side * 14
        g.fill(wx - 1, 0, 36, wx + 1, 7, 60, OBS)
        g.fill(wx, 1, 36, wx, 6, 60, HEX)
        g.fill(wx, 7, 36, wx, 7, 60, TUFF)
        for z in range(38, 61, 6):
            g.fill(wx - 1, 1, z, wx + 1, 10, z + 1, OBS)
            g.set(wx - side, 4, z, EMB)
            g.set(wx - side, 5, z, LIGHT_AM)
            g.set(wx, 11, z, fdir("emergency_alarm_beacon", "south"))
            # Heavy overhead decon gantry beam across the causeway
            if z in (44, 56):
                g.fill(-14, 10, z, 14, 11, z + 1, OBS)
                g.fill(-12, 10, z, 12, 10, z, HEX)
                g.fill(-6, 9, z, 6, 9, z, LIGHT_AM)

    # ------------------------------------------------------------------
    # B. Colossal Inward-Leaning Obsidian Sarcophagus Hull (y = 0..46)
    # ------------------------------------------------------------------
    # Brutalist trapezoidal mausoleum hull:
    # At y=0: half_w = 32, z in [-38..+34]
    # At y=42: tapers inward to half_w = 13, z in [-34..+30]
    z_n0, z_s0 = -38, 34
    h_hull = 42
    for y in range(0, h_hull + 1):
        t = y / float(h_hull)
        # Smooth inward-leaning battered profile (slight gothic curve)
        hw = int(round(32.0 - 19.0 * (t ** 1.15)))
        zn = int(round(z_n0 + 4.0 * t))
        zs = int(round(z_s0 - 4.0 * t))
        # Floor at y=0
        if y == 0:
            g.fill(-hw, 0, zn, hw, 0, zs, FLOOR_D)
            continue
        # Hollow interior air
        g.fill(-hw + 2, y, zn + 2, hw - 2, y, zs - 2, AIR)

        # Outer battered armor skin (East & West sloping walls)
        for x_side in (-1, 1):
            wx = x_side * hw
            wx_in = x_side * (hw - 1)
            for z in range(zn, zs + 1):
                is_band = (y % 7 == 0)
                is_slit = (z % 8 in (3, 4)) and (4 <= y <= h_hull - 5) and not is_band
                if is_band:
                    g.set(wx, y, z, TUFF if y % 14 == 0 else HEX)
                    g.set(wx_in, y, z, TITAN)
                elif is_slit:
                    # Deep narrow gothic-industrial darkened glass slit with recessed amber glow
                    g.set(wx, y, z, G_BLACK if y % 2 == 0 else G_BROWN)
                    g.set(wx_in, y, z, G_GRAY if y % 6 != 0 else LIGHT_AM)
                else:
                    # Recessed armored cladding (titanium / hex / vent louver panels for crisp shading)
                    if y % 7 in (2, 3) and z % 8 in (1, 6):
                        g.set(wx, y, z, VENT)
                    elif y % 7 == 5:
                        g.set(wx, y, z, HEX)
                    else:
                        g.set(wx, y, z, TITAN)
                    g.set(wx_in, y, z, OBS)

        # North & South battered gabled end walls
        for z_end in (zn, zs):
            z_in = z_end + (1 if z_end == zn else -1)
            for x in range(-hw, hw + 1):
                is_col = (abs(x) in (hw, hw - 1, 14, 15, 7))
                is_band = (y % 7 == 0)
                if is_col:
                    g.set(x, y, z_end, OBS)
                    g.set(x, y, z_in, TITAN)
                elif is_band:
                    g.set(x, y, z_end, TUFF if y % 14 == 0 else HEX)
                    g.set(x, y, z_in, OBS)
                elif abs(x) <= 5 and 16 <= y <= 34:
                    # Monumental tall narrow gothic slit window high on S/N gables
                    g.set(x, y, z_end, G_BROWN if abs(x) <= 1 else G_BLACK)
                    g.set(x, y, z_in, LIGHT_AM if (abs(x) == 0 and y % 4 == 0) else G_GRAY)
                elif abs(x) in (10, 11) and 6 <= y <= 24:
                    g.set(x, y, z_end, VENT)
                    g.set(x, y, z_in, TITAN)
                else:
                    g.set(x, y, z_end, TITAN if (x + y) % 3 != 0 else HEX)
                    g.set(x, y, z_in, OBS)

    # Heavy Armored Sarcophagus Roof Spine & Radiation Vent Crest (y = 42..47)
    g.fill(-14, 42, -34, 14, 43, 30, OBS)
    g.fill(-11, 44, -32, 11, 44, 28, HEX)
    g.fill(-8, 45, -30, 8, 45, 26, VENT)
    g.fill(-3, 46, -28, 3, 46, 24, OBS)
    g.fill(-1, 46, -26, 1, 46, 22, LIGHT_AM)
    # Dorsal amber beacons along the spine
    for z in range(-26, 25, 10):
        g.set(0, 47, z, fdir("emergency_alarm_beacon", "south"))
        g.fill(-4, 45, z, 4, 46, z, TUFF)

    # ==================================================================
    # SIGNATURE ICON: 9 COLOSSAL INWARD-LEANING OBSIDIAN RIBS (Exoskeleton)
    # ==================================================================
    for rz in range(-34, 31, 8):
        # Each rib sweeps from massive basalt/obsidian ground buttresses (x=±37, y=0)
        # leaning inward all the way over the roof crest (y=47)!
        for y in range(0, 46):
            t = y / float(h_hull)
            hw = 32.0 - 19.0 * (min(1.0, t) ** 1.15)
            # Rib projects 4.5 blocks out at base, 3.0 blocks out at shoulder!
            proj = 4.6 - 1.6 * min(1.0, t)
            for side in (-1, 1):
                x_in = int(round(side * (hw - 0.5)))
                x_out = int(round(side * (hw + proj)))
                xa, xb = min(x_in, x_out), max(x_in, x_out)
                # Heavy 3-block thick rib in Z (rz-1..rz+1)
                g.fill(xa, y, rz - 1, xb, y, rz + 1, OBS)
                # Contrasting lighter chamfer edge & glowing amber seam on rib spine!
                g.set(x_out, y, rz, TUFF if y % 6 != 0 else LIGHT_AM)
                if y <= 5:
                    # Heavy flared basalt structural shoe at ground contact
                    g.fill(xa - (1 if side < 0 else 0), y, rz - 2, xb + (1 if side > 0 else 0), y, rz + 2, BASALT)
                # Stepped buttress haunches at y=14, 28
                if y in (14, 28):
                    g.fill(xa, y, rz - 1, xb + side, y + 1, rz + 1, HEX)
        # Crown rib bridge arching cleanly across top spine at y=46..47
        g.fill(-14, 45, rz - 1, 14, 47, rz + 1, OBS)
        g.fill(-12, 47, rz, 12, 47, rz, TUFF)
        g.set(-13, 47, rz, LIGHT_AM)
        g.set(13, 47, rz, LIGHT_AM)

    # Monumental South Blast-Portal Facade (z = +32..+38)
    # Massive trapezoidal containment portal with flanking locked-open vault blast doors
    for y in range(1, 18):
        half_p = 11 - int(y * 0.22)
        g.fill(-half_p - 2, y, 33, -half_p, y, 37, OBS)
        g.fill(half_p, y, 33, half_p + 2, y, 37, OBS)
        if y <= 12:
            # Flanking heavy vault blast door leaves recessed at sides (open center!)
            g.fill(-half_p + 1, y, 35, -half_p + 2, y, 35, BLAST)
            g.fill(half_p - 2, y, 35, half_p - 1, y, 35, BLAST)
            g.set(-half_p, y, 37, BULK)
            g.set(half_p, y, 37, BULK)
    # Heavy lintel over South Portal with Deatho Emblem Medallion
    g.fill(-10, 13, 33, 10, 17, 37, OBS)
    g.fill(-8, 14, 37, 8, 16, 37, HEX)
    g.fill(-2, 14, 37, 2, 16, 37, EMB)
    g.fill(-6, 13, 37, 6, 13, 37, LIGHT_AM)
    # Dramatic Gothic-Brutalist South Gable Buttress Relief & Glowing Containment Chevron (y = 18..43)
    for y in range(18, 43):
        t = y / float(h_hull)
        zs_g = int(round(z_s0 - 4.0 * t))
        hw_g = int(round(32.0 - 19.0 * (t ** 1.15)))
        # Twin bold projecting obsidian vertical piers framing the central lancet slit
        for sx in (-1, 1):
            g.fill(sx * 6, y, zs_g, sx * 8, y, zs_g + 2, OBS)
            g.set(sx * 7, y, zs_g + 2, TUFF if y % 5 != 0 else LIGHT_AM)
            # Outer stepped flank buttress ribs matching the gable slope
            if hw_g >= 14:
                g.fill(sx * (hw_g - 2), y, zs_g, sx * hw_g, y, zs_g + 1, OBS)
                g.set(sx * (hw_g - 1), y, zs_g + 1, TUFF if y % 6 != 0 else LIGHT_AM)
        # Central vertical amber containment bar inside the tall recessed gothic lancet slit
        if 20 <= y <= 37 and y % 3 == 0:
            g.set(0, y, zs_g, LIGHT_AM)
    # High South Gable Crown Collar & Emblem Relief (y = 38..41)
    g.fill(-8, 39, 31, 8, 41, 32, OBS)
    g.fill(-5, 40, 32, 5, 40, 32, LIGHT_AM)
    g.fill(-1, 39, 32, 1, 41, 32, EMB)
    # Carve wide open 9-block-wide entrance throat through the South portal!
    g.fill(-5, 1, 24, 5, 11, 38, AIR)
    g.fill(-5, 0, 24, 5, 0, 38, FLOOR_D)

    # North Monolithic Reliquary Tomb Apse (z = -38..-52, y = 0..34)
    for y in range(0, 35):
        t = y / 34.0
        hw_n = int(round(17.0 - 6.0 * t))
        zn_a = int(round(-52.0 + 4.0 * t))
        if y == 0:
            g.fill(-hw_n, 0, zn_a, hw_n, 0, -34, FLOOR_D)
            continue
        g.fill(-hw_n + 2, y, zn_a + 2, hw_n - 2, y, -35, AIR)
        # Perimeter walls
        for x in range(-hw_n, hw_n + 1):
            g.set(x, y, zn_a, OBS if abs(x) in (hw_n, hw_n - 1, 6) else (HEX if y % 5 == 0 else TITAN))
            g.set(x, y, zn_a + 1, OBS)
        for z in range(zn_a, -34):
            for s in (-1, 1):
                g.set(s * hw_n, y, z, OBS if z % 6 == 0 else TITAN)
                g.set(s * (hw_n - 1), y, z, OBS)
    g.fill(-11, 34, -48, 11, 35, -34, OBS)
    g.fill(-8, 35, -46, 8, 35, -36, VENT)
    # Open wide arched doorway from Nave into North Reliquary Crypt
    g.fill(-6, 1, -40, 6, 12, -32, AIR)
    g.fill(-6, 0, -40, 6, 0, -32, FLOOR_D)

    # ------------------------------------------------------------------
    # C. 4 Tall Vented Rectangular Decay-Stack Obelisks (NE, NW, SE, SW)
    # ------------------------------------------------------------------
    for sx in (-1, 1):
        for sz in (-1, 1):
            ox, oz = sx * 46, sz * 38
            # Tall tapering rectangular brutalist exhaust stack obelisk (y = 0..63)
            for y in range(0, 60):
                t = y / 59.0
                # Step-taper from half-size 6 at base to 4 at y=58
                hs = 6 if y < 14 else (5 if y < 38 else 4)
                # Hollow exhaust flue core
                g.fill(ox - hs + 1, y, oz - hs + 1, ox + hs - 1, y, oz + hs - 1, AIR)
                for dx in range(-hs, hs + 1):
                    for dz in range(-hs, hs + 1):
                        on_x = abs(dx) == hs
                        on_z = abs(dz) == hs
                        if not (on_x or on_z):
                            continue
                        wx, wz = ox + dx, oz + dz
                        is_corner = (abs(dx) >= hs - 1) and (abs(dz) >= hs - 1)
                        if is_corner:
                            g.set(wx, y, wz, BASALT if y < 8 else OBS)
                        elif y in (0, 14, 26, 38, 50, 58, 59):
                            g.set(wx, y, wz, TUFF if y in (14, 38, 58) else HEX)
                        elif abs(dx) <= hs - 2 or abs(dz) <= hs - 2:
                            # Deep tall vertical vented exhaust louver channels!
                            if y % 3 == 0:
                                g.set(wx, y, wz, VENT)
                            elif y % 9 == 4 and (dx == 0 or dz == 0):
                                g.set(wx, y, wz, LIGHT_AM)
                            else:
                                g.set(wx, y, wz, TITAN)
                        else:
                            g.set(wx, y, wz, OBS)
            # Slatted crown cowl & glowing amber + red alarm warning beacons (y = 60..64)
            g.fill(ox - 4, 60, oz - 4, ox + 4, 60, oz + 4, OBS)
            g.fill(ox - 3, 60, oz - 3, ox + 3, 60, oz + 3, VENT)
            for dx in (-4, 4):
                for dz in (-4, 4):
                    g.fill(ox + dx, 60, oz + dz, ox + dx, 63, oz + dz, OBS)
                    g.set(ox + dx, 64, oz + dz, fdir("emergency_alarm_beacon", "south"))
            # Glowing amber warning collar at y=57
            g.fill(ox - 4, 57, oz - 4, ox + 4, 57, oz - 4, LIGHT_AM)
            g.fill(ox - 4, 57, oz + 4, ox + 4, 57, oz + 4, LIGHT_AM)
            g.fill(ox - 4, 57, oz - 4, ox - 4, 57, oz + 4, LIGHT_AM)
            g.fill(ox + 4, 57, oz - 4, ox + 4, 57, oz + 4, LIGHT_AM)
            # Emblem plaque near obelisk base facing South
            g.set(ox, 8, oz + 6, EMB)
            g.set(ox, 9, oz + 6, LIGHT_AM)

            # Angled Heavy Exhaust Duct Bridge tying each obelisk cleanly into the Sarcophagus flank!
            bx_near = sx * 24
            bz_near = sz * 26
            _draw_3d_segment(g, (float(ox), 14.0, float(oz)), (float(bx_near), 18.0, float(bz_near)), 2.4, OBS, VENT)
            _draw_3d_segment(g, (float(ox), 17.0, float(oz)), (float(bx_near), 21.0, float(bz_near)), 1.0, TUFF, LIGHT_AM)
            # Ground-level support pipe truss strut
            _draw_3d_segment(g, (float(ox), 3.0, float(oz)), (float(sx * 31), 5.0, float(sz * 28)), 1.6, BASALT, HEX)

    # ------------------------------------------------------------------
    # D. Solemn Gothic-Industrial Interior, Decon Airlock, @core Nave & 18 Chests
    # ------------------------------------------------------------------
    # Clear clean nave & side-aisle floor space
    g.fill(-28, 1, -33, 28, 12, 29, AIR)
    g.fill(-28, 0, -33, 28, 0, 29, FLOOR_D)

    # Interior soaring Gothic-Brutalist Nave Colonade Ribs (at x = ±12, z = -28..+20)
    for z in range(-28, 21, 8):
        for side in (-1, 1):
            px = side * 12
            g.fill(px - 1, 1, z - 1, px + 1, 24, z + 1, OBS)
            g.set(px - side, 3, z, EMB)
            g.set(px - side, 4, z, LIGHT_AM)
            g.set(px - side, 12, z, LIGHT_AM)
            g.set(px - side, 20, z, LIGHT_AM)
            # Overhead gothic vault arch across the nave
            if side == 1:
                draw_parabolic_arch(g, -12, z, 12, z, 22, 36, 1, OBS, LIGHT_AM)
                # Suspended ceremonial chandelier at nave vault center
                g.set(0, 20, z, fdir("aether_chandelier", "south"))

    # 1. South Radiation Decontamination Airlock Corridor (z = +16..+32)
    # Framing walls separating decon airlock from side crypts (leaving doors open at z=16!)
    for side in (-1, 1):
        g.fill(side * 6, 1, 18, side * 7, 9, 32, OBS)
        g.fill(side * 6, 4, 18, side * 6, 4, 32, LIGHT_AM)
        # Decon showers & lockers inside the airlock tunnel
        for z in (20, 24, 28):
            g.set(side * 5, 1, z, fdir("airlock_decon_shower", "west" if side > 0 else "east"))
            g.set(side * 5, 1, z + 2, fdir("cleanroom_locker", "west" if side > 0 else "east"))
            g.set(side * 5, 3, z, fdir("wall_monitor", "west" if side > 0 else "east"))
        g.set(side * 5, 7, 24, fdir("emergency_alarm_beacon", "west" if side > 0 else "east"))
    # Bulkhead threshold portals at z=32 and z=18
    for pz in (18, 32):
        g.fill(-6, 1, pz, -6, 8, pz, BULK)
        g.fill(6, 1, pz, 6, 8, pz, BULK)
        g.fill(-6, 8, pz, 6, 8, pz, BULK)
        g.fill(-4, 0, pz, 4, 0, pz, HAZ)
    # Floor drainage grates & central guide aisle
    for z in range(19, 32, 2):
        g.set(-3, 0, z, DRAIN)
        g.set(3, 0, z, DRAIN)
    g.fill(0, 0, -34, 0, 0, 34, GUIDE_L)

    # 2. Central Solemn Decay-Chamber Nave & Obsidian Reliquary @core Dais at (0, 2, -6)
    # Flanking sculk-catalyst decay monitoring channels along nave floor (covered by walkable black glass!)
    for side in (-1, 1):
        g.fill(side * 7, -1, -24, side * 8, -1, 14, SCULK)
        g.fill(side * 7, 0, -24, side * 8, 0, 14, G_BLACK)
        for z in range(-22, 15, 6):
            g.set(side * 7, -1, z, LIGHT_AM)
    # Ceremonial @core Reliquary Dais at (0, 1, -6) -> @core at (0, 2, -6)
    place_sanctum_core_altar(g, 0, 1, -6, "deatho", OBS, HEX, LIGHT_AM)
    # Ring the reliquary dais with solemn obsidian monoliths & blackbox pedestals (keeping wide access)
    for sx in (-1, 1):
        for sz in (-1, 1):
            g.set(sx * 5, 1, -6 + sz * 5, fdir("fossil_monolith", "south" if sz < 0 else "north"))
            g.set(sx * 8, 1, -6 + sz * 3, fdir("archival_blackbox_pedestal", "west" if sx > 0 else "east"))

    # 3. East & West Spent-Fuel Isotope Archive Crypts & Armored Exhibit Bays (x = ±14..±28)
    for side in (-1, 1):
        fn_in = "west" if side > 0 else "east"
        fo_in = 2 if side > 0 else 3
        # Partition stub walls dividing crypts into rhythmic armored alcoves (wide open front!)
        for z in (-20, -4, 12):
            g.fill(side * 20, 1, z, side * 28, 9, z, OBS)
            g.set(side * 20, 2, z, BULK)
            g.set(side * 20, 3, z, LIGHT_AM)
        # Armored blast-door backdrop relief along outer crypt wall (purely decorative backing!)
        for z in (-26, -12, 4, 20):
            wx = side * 28
            g.fill(wx, 1, z - 1, wx, 4, z + 1, BLAST)
            g.set(wx - side, 5, z, fdir("emergency_alarm_beacon", fn_in))
        # Isotope research & spent-fuel lab stations in side crypts
        lab_equip = [
            "glovebox_isolator", "fume_hood", "spectrometer_unit",
            "sample_freezer_unit", "data_archive_shelf", "server_rack",
            "console_desk", "gas_cylinder_rack",
        ]
        for idx, z in enumerate((-28, -24, -16, -8, 0, 8, 16, 22)):
            ex = side * 26
            if g.get(ex, 0, z) != AIR:
                g.set(ex, 1, z, fdir(lab_equip[idx % len(lab_equip)], fn_in))
        # Armored cargo crates & specimen displays along aisle
        for z in (-14, 2, 18):
            g.set(side * 16, 1, z, ueg("cargo_crate_ueg"))
            g.set(side * 16, 1, z + 1, fdir("stasis_relic_case", fn_in))

        # 6 Open-Front Armored Exhibit Chest Bays per side (= 12 chests in E/W crypts!)
        for idx, z in enumerate((-26, -18, -10, -2, 6, 16)):
            cx = side * 24
            kd = [0, 1, 2, 0, 1, 2][idx]
            _place_custom_chest_bay(g, cx, 1, z, fo_in, kd, HEX, BLAST, EMB, LIGHT_AM)

    # 4. North Decay-Monitoring Reliquary Crypt (z = -36..-49)
    g.fill(-12, 0, -49, 12, 0, -35, FLOOR_D)
    g.fill(-12, 1, -49, 12, 9, -35, AIR)
    # Central sculk-reliquary display pool under walkable dark glass
    g.fill(-4, -1, -46, 4, -1, -39, SCULK)
    g.fill(-4, 0, -46, 4, 0, -39, G_GRAY)
    g.set(0, 1, -43, fdir("archival_blackbox_pedestal", "south"))
    for sx in (-1, 1):
        g.set(sx * 3, 1, -45, fdir("fossil_monolith", "south"))
        g.set(sx * 9, 1, -42, fdir("data_archive_shelf", "west" if sx > 0 else "east"))
        g.set(sx * 9, 1, -40, fdir("server_rack", "west" if sx > 0 else "east"))
    # 4 Open-front Crypt Vault Chests in North Apse
    for cx, cz, fo, kd in (
        (-10, -38, 3, 2),
        (10, -38, 2, 2),
        (-6, -48, 1, 0),
        (6, -48, 1, 0),
    ):
        _place_custom_chest_bay(g, cx, 1, cz, fo, kd, HEX, BLAST, EMB, LIGHT_AM)

    # 5. Nave Entrance Relic Chests (2 chests flanking decon exit at z=12)
    _place_custom_chest_bay(g, -9, 1, 12, 3, 0, HEX, OBS, EMB, LIGHT_AM)
    _place_custom_chest_bay(g, 9, 1, 12, 2, 0, HEX, OBS, EMB, LIGHT_AM)

    # 6. Twin Side Inspection Catwalks at y=9 & Staircases (y = 0 -> 9)
    for side in (-1, 1):
        g.fill(side * 15, 9, -24, side * 19, 9, 14, ueg("catwalk_grate"))
        g.fill(side * 15, 10, -24, side * 19, 14, 14, AIR)
        # Handrail overlooking nave
        rx = side * 15
        for z in range(-24, 15):
            g.set(rx, 10, z, fdir("stair_handrail_metal", "west" if side > 0 else "east"))
        # Console stations on catwalk
        for z in (-16, -6, 4):
            g.set(side * 18, 10, z, fdir("console_desk", "west" if side > 0 else "east"))
        # Guaranteed 1:1 walkable staircase ascending from z=24 -> z=15
        draw_stair_flight(g, side * 17, 1, 23, 0, -1, 9, 1, TITAN, OBS, fdir("stair_handrail_metal", "west" if side > 0 else "east"))

    # Guarantee wide open main nave & side-crypt corridor walkways
    g.fill(-4, 1, -36, 4, 6, 36, AIR)
    g.fill(-21, 1, -30, -16, 4, 18, AIR)
    g.fill(16, 1, -30, 21, 4, 18, AIR)
    # Restore @core pedestal cleanly in case corridor clear touched it
    place_sanctum_core_altar(g, 0, 1, -6, "deatho", OBS, HEX, LIGHT_AM)

    clear_boxes = [
        (-18, 1, 36, 18, 22, 64),   # South decon causeway open sky
        (-56, 1, -52, 56, 65, 48),  # Clear surrounding wasteland terrain around sarcophagus & 4 obelisks
    ]
    clear_cylinders: List[Tuple[int, int, int, int, float]] = []

    return verify_and_export_institute(
        g=g,
        el_id="deatho",
        title_zh="UEG [凋相] 黑曜石衰变石棺隔离陵殿 (Deatho Sarcophagus Vault)",
        entrance_pos=(0, 1, 58),
        clear_boxes=clear_boxes,
        clear_cylinders=clear_cylinders,
        aerial_cam=(114, 86, 122),
        front_cam=(18, 32, 164),
        cutaway_cam=(70, 52, 78),
        look_at=(0, 24, 0),
        front_target=(0, 28, 0),
        cutaway_target=(0, 3, -4),
        cutaway_y=8,
        floorplan_y=1,
        sky_top=(30, 32, 46),
        sky_bot=(88, 76, 68),
    )


# ===========================================================================
# 3. VOIDO — UEG [空相] 悬浮环轨潘宁阱星环分研院 (Floating Penning-Ring Citadel)
# ===========================================================================

def _draw_tilted_ring(
    g: VoxelGrid,
    center: Tuple[float, float, float],
    radius: float,
    tilt_x_deg: float,
    tilt_z_deg: float,
    thick: float,
    body_mat: str,
    edge_mat: str,
    node_mat: str,
    num_nodes: int = 8,
    steps: int = 360,
) -> None:
    """Draw a colossal 3D tilted orbital ring with glowing inner rail & periodic stabilizer nodes."""
    cx, cy, cz = center
    ax = math.radians(tilt_x_deg)
    az = math.radians(tilt_z_deg)
    cax, sax = math.cos(ax), math.sin(ax)
    caz, saz = math.cos(az), math.sin(az)

    def xform(x: float, y: float, z: float) -> Tuple[float, float, float]:
        # Rotate around X then Z
        y1 = y * cax - z * sax
        z1 = y * sax + z * cax
        x2 = x * caz - y1 * saz
        y2 = x * saz + y1 * caz
        return cx + x2, cy + y2, cz + z1

    for i in range(steps):
        ang = (2.0 * math.pi * i) / steps
        ca, sa = math.cos(ang), math.sin(ang)
        # Main ring spine
        px, py, pz = xform(ca * radius, 0.0, sa * radius)
        _draw_thick_sphere(g, px, py, pz, thick, body_mat)
        # Glowing inner plasma rail
        ix, iy, iz = xform(ca * (radius - thick * 0.9), 0.0, sa * (radius - thick * 0.9))
        _draw_thick_sphere(g, ix, iy, iz, max(0.75, thick * 0.48), edge_mat)

    # Periodic protruding stabilizer fins / emitter pods around the tilted ring
    for k in range(num_nodes):
        ang = (2.0 * math.pi * k) / num_nodes
        ca, sa = math.cos(ang), math.sin(ang)
        px, py, pz = xform(ca * (radius + 0.8), 0.0, sa * (radius + 0.8))
        _draw_thick_sphere(g, px, py, pz, thick + 0.8, node_mat)
        # Short perpendicular pylon horns above/below ring plane
        for dy in (-2.2, 2.2):
            hx, hy, hz = xform(ca * radius, dy, sa * radius)
            _draw_thick_sphere(g, hx, hy, hz, 0.95, edge_mat)


def _draw_octa_disk(
    g: VoxelGrid,
    cx: int,
    y: int,
    cz: int,
    r_out: float,
    r_in: float,
    mat: str,
) -> None:
    """Crisp 8-sided octagonal disk/ring using octagonal norm max(|x|, |z|, (|x|+|z|)*0.7071)."""
    ir = int(math.ceil(r_out)) + 1
    k = 0.70710678
    for dx in range(-ir, ir + 1):
        for dz in range(-ir, ir + 1):
            d = max(abs(dx), abs(dz), (abs(dx) + abs(dz)) * k)
            if r_in <= d <= r_out + 0.25:
                g.set(cx + dx, y, cz + dz, mat)


def build_voido() -> Tuple[pathlib.Path, pathlib.Path, int]:
    """Build UEG Voido Floating Orbital Penning-Ring Citadel Institute."""
    g = VoxelGrid(-66, -16, -66, 66, 68, 66)

    OBS = ueg("obsidian_hull")
    TITAN = ueg("titanium_plating")
    HEX = ueg("titanium_hex_panel")
    FLOOR_D = ueg("floor_tile_dark")
    GUIDE_L = ueg("floor_guide_light")
    VOID_ALLOY = "annihilation:voidreach_alloy_block"
    AETHER_CRY = "annihilation:aether_crystal_block"
    MAG_RING = "annihilation:magnetic_confinement_ring"
    STAB = "annihilation:singularity_stabilizer"
    CRY_OBS = "minecraft:crying_obsidian"
    PLASMA_Y = adir("plasma_pylon_core", "y")
    ANTIGRAV_Y = adir("antigrav_coil", "y")
    LIGHT_VI = ueg("light_strip_violet")
    LIGHT_CY = ueg("light_strip_cyan")
    G_AETHER = ueg("aether_stained_glass")
    G_PURPLE = "minecraft:purple_stained_glass"
    G_BLACK = "minecraft:black_stained_glass"
    G_ARMOR = ueg("armored_glass")
    EMB = emblem("voido")

    # ------------------------------------------------------------------
    # A. 3 Colossal Concentric Tilted 3D Orbital Penning-Trap Rings
    #    (Drawn FIRST so central citadel interior & bridges carve clean air!)
    # ------------------------------------------------------------------
    # Ring 1: Inner Equatorial Stabilizer Ring (R=31, tilt +15° X, -10° Z)
    _draw_tilted_ring(
        g, center=(0.0, 17.0, 0.0), radius=31.0,
        tilt_x_deg=15.0, tilt_z_deg=-10.0, thick=1.55,
        body_mat=OBS, edge_mat=MAG_RING, node_mat=STAB, num_nodes=8, steps=300,
    )
    # Ring 2: Mid Inclined Penning-Trap Orbit Ring (R=43, tilt -30° X, +24° Z)
    _draw_tilted_ring(
        g, center=(0.0, 19.0, 0.0), radius=43.0,
        tilt_x_deg=-30.0, tilt_z_deg=24.0, thick=1.85,
        body_mat=VOID_ALLOY, edge_mat=LIGHT_VI, node_mat=AETHER_CRY, num_nodes=12, steps=360,
    )
    # Ring 3: Outer Grand Polar-Tilted Astrolabe Ring (R=54, tilt +42° X, -30° Z)
    _draw_tilted_ring(
        g, center=(0.0, 21.0, 0.0), radius=54.0,
        tilt_x_deg=42.0, tilt_z_deg=-30.0, thick=1.95,
        body_mat=OBS, edge_mat=LIGHT_CY, node_mat=VOID_ALLOY, num_nodes=12, steps=420,
    )

    # ------------------------------------------------------------------
    # B. Inverted-Stepped Underside Floating Diamond Hull & Thruster Cones (y = -14..0)
    # ------------------------------------------------------------------
    # Dramatic floating inverted diamond keel — NO ground plinth!
    for y in range(-14, 0):
        t = (y + 14) / 14.0  # 0 at bottom spire tip (-14), 1 at main deck (0)
        # Stepped crystalline diamond facets
        r_ext = 2.0 + 24.5 * (t ** 0.85)
        r_in = max(0.0, r_ext - 3.0) if y >= -9 else 0.0
        mat_shell = OBS if y % 3 != 0 else VOID_ALLOY
        if y in (-12, -8, -4):
            mat_shell = MAG_RING
        _draw_octa_disk(g, 0, y, 0, r_ext, r_in, mat_shell)
        if r_in > 1.5:
            _draw_octa_disk(g, 0, y, 0, r_in - 0.5, 0.0, AIR)
        # Glowing violet/cyan diagonal underside ribs
        for k in range(8):
            ang = (math.pi * 0.25) * k
            rx = int(round(math.cos(ang) * (r_ext + 0.4)))
            rz = int(round(math.sin(ang) * (r_ext + 0.4)))
            g.set(rx, y, rz, LIGHT_VI if k % 2 == 0 else LIGHT_CY)

    # Central Underside Singularity Anti-Gravity Spire & Thruster Pit (y = -15..-2)
    g.fill(0, -15, 0, 0, -3, 0, ANTIGRAV_Y)
    g.set(0, -15, 0, STAB)
    for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        g.fill(dx, -13, dz, dx, -4, dz, CRY_OBS)
        g.set(dx * 2, -10, dz * 2, fdir("thruster_nozzle", "south"))
    # Glowing concentric underside energy core visible through the glass Penning floor!
    g.cylinder(0, -5, 0, -5, 11.0, 9.5, MAG_RING)
    g.cylinder(0, -3, 0, -3, 7.5, 6.2, LIGHT_VI)
    g.cylinder(0, -7, 0, -7, 5.5, 4.2, AETHER_CRY)

    # 4 Secondary Underside Anti-Gravity Thruster Pods at (±17, ±17)
    for sx in (-1, 1):
        for sz in (-1, 1):
            px, pz = sx * 17, sz * 17
            for dy in range(-9, 0):
                rt = 1.0 + (dy + 9) * 0.45
                g.cylinder(px, dy, pz, dy, rt, 0.0, OBS if dy % 2 == 0 else VOID_ALLOY)
            g.set(px, -10, pz, fdir("thruster_nozzle", "south"))
            g.fill(px, -9, pz, px, -3, pz, ANTIGRAV_Y)
            g.cylinder(px, -4, pz, -4, 4.0, 3.0, LIGHT_CY)

    # ------------------------------------------------------------------
    # C. Main Octagonal Diamond Citadel Core & Penning-Trap Chamber (y = 0..54)
    # ------------------------------------------------------------------
    # Main Deck Floor at y = 0: Panoramic Aether-Glass Abyss Floor + Solid Obsidian Framing
    _draw_octa_disk(g, 0, 0, 0, 26.5, 0.0, FLOOR_D)
    _draw_octa_disk(g, 0, 0, 0, 26.5, 24.5, OBS)
    # Panoramic violet/aether glass ring revealing the glowing underside thruster pit!
    _draw_octa_disk(g, 0, 0, 0, 14.5, 6.5, G_AETHER)
    _draw_octa_disk(g, 0, 0, 0, 15.2, 14.4, MAG_RING)
    # Solid cross-walkways across the panoramic glass floor
    g.fill(-2, 0, -25, 2, 0, 25, FLOOR_D)
    g.fill(-25, 0, -2, 25, 0, 2, FLOOR_D)
    g.fill(0, 0, -24, 0, 0, 24, GUIDE_L)
    g.fill(-24, 0, 0, 24, 0, 0, GUIDE_L)
    # Diagonal solid walkways out to the 4 Energy Bridges!
    for i in range(-25, 26):
        for w in range(-2, 3):
            g.set(i + w, 0, i, FLOOR_D)
            g.set(i + w, 0, -i, FLOOR_D)
        g.set(i, 0, i, GUIDE_L)
        g.set(i, 0, -i, GUIDE_L)

    # Clear entire citadel chamber interior so tilted rings NEVER intrude inside!
    for y in range(1, 24):
        _draw_octa_disk(g, 0, y, 0, 23.8, 0.0, AIR)

    # Octagonal Citadel Faceted Walls (y = 1..22): Dark Obsidian & Voidreach Ribs + Aether Glass
    for y in range(1, 23):
        # Slight dramatic outward flare at mid-height (diamond belly at y=11!)
        flare = 1.6 * math.sin((y / 22.0) * math.pi)
        r_wall = 24.5 + flare
        ir = int(math.ceil(r_wall)) + 1
        k_oct = 0.70710678
        for dx in range(-ir, ir + 1):
            for dz in range(-ir, ir + 1):
                d = max(abs(dx), abs(dz), (abs(dx) + abs(dz)) * k_oct)
                if d < r_wall - 1.6 or d > r_wall + 0.35:
                    continue
                # Detect octagonal corner pilasters
                on_corner = (
                    abs(abs(dx) - abs(dz)) < 1.8
                    or (abs(dx) < 2.0 and abs(dz) > r_wall * 0.85)
                    or (abs(dz) < 2.0 and abs(dx) > r_wall * 0.85)
                )
                if on_corner:
                    g.set(dx, y, dz, VOID_ALLOY if y % 4 == 0 else OBS)
                elif y in (1, 11, 21, 22):
                    g.set(dx, y, dz, MAG_RING if y == 11 else (LIGHT_VI if y == 21 else OBS))
                elif y % 5 == 0:
                    g.set(dx, y, dz, TITAN)
                else:
                    g.set(dx, y, dz, G_AETHER if (dx + dz + y) % 3 == 0 else G_PURPLE)

    # Upper Stepped Faceted Diamond Crown (y = 22..42)
    for y in range(22, 43):
        t = (y - 22) / 20.0
        r_c = 25.0 * (1.0 - 0.76 * (t ** 0.92))
        mat_c = OBS if y % 3 != 0 else VOID_ALLOY
        if y in (23, 30, 37):
            mat_c = MAG_RING
        _draw_octa_disk(g, 0, y, 0, r_c, max(0.0, r_c - 2.0), mat_c)
        if r_c > 3.2:
            _draw_octa_disk(g, 0, y, 0, r_c - 2.1, 0.0, AIR)
        # Translucent starlight skylights in the upper diamond facets
        if y in (25, 26, 27, 32, 33, 34):
            _draw_octa_disk(g, 0, y, 0, r_c - 0.3, r_c - 1.4, G_AETHER)
        # 8 glowing diagonal crown spines + 4 bold protruding Voidreach-Alloy diamond fins
        for k in range(8):
            ang = (math.pi * 0.25) * k
            rx = int(round(math.cos(ang) * (r_c + 0.5)))
            rz = int(round(math.sin(ang) * (r_c + 0.5)))
            g.set(rx, y, rz, LIGHT_CY if k % 2 == 0 else LIGHT_VI)
            if k % 2 == 0 and y <= 38:
                fx = int(round(math.cos(ang) * (r_c + 2.0)))
                fz = int(round(math.sin(ang) * (r_c + 2.0)))
                g.fill(min(rx, fx), y, min(rz, fz), max(rx, fx), y, max(rz, fz), VOID_ALLOY if y % 3 != 0 else OBS)
                g.set(fx, y, fz, LIGHT_CY if y % 4 == 0 else OBS)

    # Soaring Plasma Containment Needle Spire Peak (y = 42..58)
    g.cylinder(0, 42, 0, 44, 6.2, 0.0, VOID_ALLOY)
    g.cylinder(0, 45, 0, 45, 7.0, 5.5, MAG_RING)
    g.fill(0, 43, 0, 0, 57, 0, PLASMA_Y)
    g.set(0, 58, 0, AETHER_CRY)
    for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        g.fill(dx, 43, dz, dx, 52, dz, OBS)
        g.set(dx * 2, 46, dz * 2, STAB)
    # 4 Hovering Crown Stabilizer Fins around Spire
    for k in range(4):
        ang = (math.pi * 0.5) * k + math.pi * 0.25
        fx = int(round(math.cos(ang) * 9.5))
        fz = int(round(math.sin(ang) * 9.5))
        g.fill(fx, 43, fz, fx, 51, fz, OBS)
        g.set(fx, 47, fz, AETHER_CRY)
        g.set(fx, 52, fz, STAB)

    # ------------------------------------------------------------------
    # D. 4 Detached Floating Crystal Anchor Obelisks + Glowing Energy Bridges
    # ------------------------------------------------------------------
    for sx in (-1, 1):
        for sz in (-1, 1):
            ox, oz = sx * 44, sz * 44
            # 1. Floating Anchor Obelisk Underside Inverted Crystal Taper (y = -13..0)
            for y in range(-13, 0):
                t = (y + 13) / 13.0
                r_o = 1.0 + 8.5 * (t ** 0.82)
                _draw_octa_disk(g, ox, y, oz, r_o, 0.0, OBS if y % 3 != 0 else VOID_ALLOY)
                if y in (-9, -5):
                    _draw_octa_disk(g, ox, y, oz, r_o + 0.5, r_o - 0.5, LIGHT_VI)
            g.set(ox, -14, oz, AETHER_CRY)
            g.fill(ox, -13, oz, ox, -6, oz, ANTIGRAV_Y)

            # 2. Telemetry Deck Platform at y = 0 (octagonal r=10.5)
            _draw_octa_disk(g, ox, 0, oz, 10.5, 0.0, FLOOR_D)
            _draw_octa_disk(g, ox, 0, oz, 10.8, 9.4, OBS)
            _draw_octa_disk(g, ox, 0, oz, 9.2, 8.2, VOID_ALLOY)
            # Clear open headroom above telemetry deck (clears any tilted ring passing nearby!)
            for y in range(1, 14):
                _draw_octa_disk(g, ox, y, oz, 11.0, 0.0, AIR)

            # 3. Soaring Fractured Twin-Prong Crystal Anchor Obelisk Spire on Outer Corner (y = 1..52)
            # Positioned on the outer quadrant edge so the deck stays wide open for telemetry & chests!
            px, pz = ox + sx * 5, oz + sz * 5
            for y in range(1, 48):
                t = y / 47.0
                r_p = 3.6 * (1.0 - 0.65 * t)
                # Dramatic fractured floating gap at y=28..30 bridged by pure glowing Aether crystal!
                if 28 <= y <= 30:
                    g.set(px, y, pz, PLASMA_Y)
                    if y == 29:
                        g.cylinder(px, y, pz, y, 2.6, 1.8, LIGHT_CY)
                else:
                    g.cylinder(px, y, pz, y, r_p, 0.0, OBS if y % 4 != 0 else CRY_OBS)
                    if y % 6 == 0:
                        g.cylinder(px, y, pz, y, r_p + 0.5, r_p - 0.3, LIGHT_VI)
            # Jagged floating crystal crown & magnetic emitter prongs (y = 46..54)
            g.fill(px, 46, pz, px, 53, pz, AETHER_CRY)
            g.set(px, 54, pz, STAB)
            # Flanking floating obsidian wing-shards around obelisk spire
            for d_ang in (-0.9, 0.9):
                ang_f = math.atan2(sz, sx) + d_ang
                fx = px + int(round(math.cos(ang_f) * 3.8))
                fz = pz + int(round(math.sin(ang_f) * 3.8))
                g.fill(fx, 14, fz, fx, 40, fz, OBS)
                g.set(fx, 26, fz, AETHER_CRY)
                g.set(fx, 41, fz, LIGHT_CY)

            # Hovering crystal energy tether beam from obelisk spire peak back to Citadel Crown!
            _draw_3d_segment(
                g,
                (float(px), 44.0, float(pz)),
                (float(sx * 10), 42.0, float(sz * 10)),
                0.95, LIGHT_VI, LIGHT_CY,
            )

            # 4. Glowing Diagonal Energy Bridge connecting Main Citadel Deck (r=22) -> Obelisk Deck (r=54)
            # True perpendicular vector for (sx, sz) is (px, pz) = (-sz, sx), and fill both parity offsets
            # so the 45-degree deck is 100% solid & 4-connected walkable in Minecraft and BFS!
            px_b, pz_b = -sz, sx
            for step in range(15, 42):
                bx = sx * step
                bz = sz * step
                for d_fill in ((0, 0), (sx, 0)):
                    for w in range(-3, 4):
                        tx = bx + px_b * w + d_fill[0]
                        tz = bz + pz_b * w + d_fill[1]
                        if abs(w) <= 2:
                            mat_b = G_AETHER if abs(w) == 1 else (GUIDE_L if w == 0 else VOID_ALLOY)
                            g.set(tx, 0, tz, mat_b)
                            g.set(tx, -1, tz, OBS)
                        else:
                            g.set(tx, 0, tz, OBS)
                        # Clear generous 7-block walk headroom over the bridge (clears any tilted ring!)
                        g.fill(tx, 1, tz, tx, 7, tz, AIR)
                        if abs(w) == 3 and d_fill == (0, 0):
                            g.set(tx, 1, tz, LIGHT_VI if step % 3 != 0 else LIGHT_CY)
                # Periodic glowing arch frames along the energy bridge
                if step in (24, 30, 36):
                    for w in (-3, 3):
                        ax_f, az_f = bx + px_b * w, bz + pz_b * w
                        g.fill(ax_f, 1, az_f, ax_f, 6, az_f, OBS)
                        g.set(ax_f, 4, az_f, LIGHT_CY)
                    for w in range(-3, 4):
                        ax_f, az_f = bx + px_b * w, bz + pz_b * w
                        g.set(ax_f, 7, az_f, LIGHT_VI if abs(w) <= 1 else VOID_ALLOY)

            # Carve open diagonal portal doorways through Citadel outer wall at (sx*14..22, sz*14..22)
            for step in range(12, 23):
                bx, bz = sx * step, sz * step
                for d_fill in ((0, 0), (sx, 0)):
                    for w in range(-2, 3):
                        tx = bx + px_b * w + d_fill[0]
                        tz = bz + pz_b * w + d_fill[1]
                        g.fill(tx, 1, tz, tx, 8, tz, AIR)
                        g.set(tx, 0, tz, FLOOR_D if w != 0 else GUIDE_L)

            # 5. Furnish Spatial-Fold Telemetry Pavilion on each Floating Anchor Obelisk!
            # Center telemetry table + side consoles + 2 open-front artifact archive chests!
            in_fn = "west" if sx > 0 else "east"
            in_fo = 2 if sx > 0 else 3
            g.set(ox, 1, oz, fdir("star_map_table" if sx * sz > 0 else "tactical_radar_table", "south" if sz < 0 else "north"))
            g.set(ox - sx * 3, 1, oz + sz * 4, fdir("bridge_helm_console", "north" if sz > 0 else "south"))
            g.set(ox + sx * 4, 1, oz - sz * 3, fdir("quantum_core_cabinet", in_fn))
            g.set(ox, 1, oz + sz * 6, fdir("crystal_cluster_display", "north" if sz > 0 else "south"))
            g.set(ox + sx * 6, 1, oz, fdir("holo_projector", in_fn))
            # Emblem pylon facing inward
            g.set(ox + sx * 3, 1, oz + sz * 3, EMB)
            g.set(ox + sx * 3, 2, oz + sz * 3, STAB)
            # 2 Open-front artifact chests per floating obelisk (= 8 chests across the 4 obelisks!)
            _place_custom_chest_bay(
                g, ox - sx * 5, 1, oz + sz * 3, 0 if sz > 0 else 1,
                2 if sx > 0 else 0, VOID_ALLOY, OBS, EMB, LIGHT_VI,
            )
            _place_custom_chest_bay(
                g, ox + sx * 3, 1, oz - sz * 5, 2 if sx > 0 else 3,
                1, VOID_ALLOY, OBS, EMB, LIGHT_CY,
            )

    # ------------------------------------------------------------------
    # E. South Floating Orbital Arrival Pier (z = +23..+58)
    # ------------------------------------------------------------------
    # Sculpted floating pier deck with underside thruster cones (no ground column!)
    g.fill(-9, 0, 22, 9, 0, 58, FLOOR_D)
    g.fill(-9, -1, 22, 9, -1, 58, OBS)
    g.fill(-9, 0, 22, -8, 0, 58, VOID_ALLOY)
    g.fill(8, 0, 22, 9, 0, 58, VOID_ALLOY)
    g.fill(-3, 0, 22, 3, 0, 57, HEX)
    g.fill(0, 0, 22, 0, 0, 56, GUIDE_L)
    # Landing H-pad beacon tiles at South pier tip (z=50..56)
    g.fill(-5, 0, 49, 5, 0, 56, ueg("hangar_beacon_pad"))
    g.fill(-4, 0, 50, 4, 0, 55, FLOOR_D)
    g.fill(-2, 0, 51, -2, 0, 54, ueg("hangar_beacon_pad"))
    g.fill(2, 0, 51, 2, 0, 54, ueg("hangar_beacon_pad"))
    g.fill(-2, 0, 52, 2, 0, 53, ueg("hangar_beacon_pad"))
    # Clear headroom over arrival pier (clears tilted rings along approach!)
    g.fill(-10, 1, 22, 10, 11, 58, AIR)
    # Underside floating thruster pods beneath arrival pier
    for tz in (36, 52):
        for sx in (-6, 6):
            g.cylinder(sx, -5, tz, -1, 2.2, 0.0, OBS)
            g.set(sx, -6, tz, fdir("thruster_nozzle", "south"))
            g.set(sx, -3, tz, ANTIGRAV_Y)
    # Arrival pier energy pylons, railings & monumental South portal arch
    for z in (30, 40, 50, 57):
        for sx in (-1, 1):
            g.fill(sx * 9, 1, z, sx * 9, 5, z, OBS)
            g.set(sx * 9, 3, z, EMB if z == 57 else LIGHT_VI)
            g.set(sx * 9, 6, z, fdir("beacon_bollard", "south"))
    # Glowing parabolic energy portal over South entrance (z=26)
    draw_parabolic_arch(g, -9, 26, 9, 26, 1, 14, 1, OBS, LIGHT_CY)
    # Carve wide open 9-block-wide South Entrance into Penning Chamber!
    g.fill(-5, 1, 18, 5, 10, 28, AIR)
    g.fill(-5, 0, 18, 5, 0, 28, FLOOR_D)
    g.fill(0, 0, 18, 0, 0, 28, GUIDE_L)

    # ------------------------------------------------------------------
    # F. Central Penning Magnetic Ion-Trap Chamber, @core & 10 Interior Chests
    # ------------------------------------------------------------------
    # 1. Central @core Pedestal at (0, 2, 0) inside glowing concentric Penning Stabilizer Rings!
    place_sanctum_core_altar(g, 0, 1, 0, "voido", VOID_ALLOY, OBS, LIGHT_CY)
    # Concentric hovering Penning-Trap magnetic confinement halos high overhead (y = 9, 16, 23)
    for hy, hr, hmat in ((9, 8.5, MAG_RING), (16, 11.5, LIGHT_VI), (23, 8.0, AETHER_CRY)):
        g.cylinder(0, hy, 0, hy, hr, hr - 1.1, hmat)
        for k in range(4):
            ang = (math.pi * 0.5) * k
            g.set(int(round(math.cos(ang) * hr)), hy, int(round(math.sin(ang) * hr)), STAB)
    # Vertical containment crystal emitter columns at cardinal radius 11 (leaving wide walkways!)
    for sx in (-1, 1):
        for sz in (-1, 1):
            px, pz = sx * 9, sz * 9
            g.fill(px, 1, pz, px, 21, pz, OBS)
            g.set(px, 5, pz, AETHER_CRY)
            g.set(px, 11, pz, STAB)
            g.set(px, 17, pz, LIGHT_CY)

    # 2. Inner Ring Gallery Labs & Artifact Exhibits (r = 16..23)
    # East & West Spatial-Fold Instrumentation Alcoves
    for sx in (-1, 1):
        fn_in = "west" if sx > 0 else "east"
        fo_in = 2 if sx > 0 else 3
        for idx, z in enumerate((-8, -4, 4, 8)):
            eq = ["laser_optics_bench", "quantum_core_cabinet", "spectrometer_unit", "particle_accelerator_ring"][idx]
            g.set(sx * 21, 1, z, fdir(eq, fn_in))
        g.set(sx * 19, 1, 0, fdir("holo_projector", fn_in))
        g.set(sx * 22, 1, -10, fdir("server_rack", fn_in))
        g.set(sx * 22, 1, 10, fdir("console_desk", fn_in))
        # 3 Open-front artifact archive chest bays on East & West flanks (= 6 chests)
        _place_custom_chest_bay(g, sx * 21, 1, -6, fo_in, 0, VOID_ALLOY, OBS, EMB, LIGHT_VI)
        _place_custom_chest_bay(g, sx * 21, 1, 0, fo_in, 2, VOID_ALLOY, OBS, EMB, LIGHT_CY)
        _place_custom_chest_bay(g, sx * 21, 1, 6, fo_in, 1, VOID_ALLOY, OBS, EMB, LIGHT_VI)

    # North Singularity Archive Apse (z = -16..-23)
    g.set(0, 1, -20, fdir("archival_blackbox_pedestal", "south"))
    for sx in (-1, 1):
        g.set(sx * 4, 1, -21, fdir("bookshelf_specimens", "south"))
        g.set(sx * 8, 1, -20, fdir("stasis_relic_case", "south"))
        g.set(sx * 11, 1, -18, fdir("data_archive_shelf", "south"))
        # 2 North Archive Vault Chests
        _place_custom_chest_bay(g, sx * 6, 1, -21, 1, 2, VOID_ALLOY, OBS, EMB, LIGHT_CY)
    # 2 South Foyer Exhibit Chests flanking arrival entrance
    _place_custom_chest_bay(g, -8, 1, 20, 0, 0, VOID_ALLOY, OBS, EMB, LIGHT_VI)
    _place_custom_chest_bay(g, 8, 1, 20, 0, 0, VOID_ALLOY, OBS, EMB, LIGHT_VI)

    # Ensure @core pedestal & central walkways remain 100% clear
    place_sanctum_core_altar(g, 0, 1, 0, "voido", VOID_ALLOY, OBS, LIGHT_CY)

    clear_boxes = [
        (-12, 1, 22, 12, 16, 60),   # South orbital arrival pier sky clearance
    ]
    clear_cylinders = [
        (0, -16, 0, 64, 62.0),      # Floating Aether citadel full abyssal airspace envelope!
    ]

    return verify_and_export_institute(
        g=g,
        el_id="voido",
        title_zh="UEG [空相] 悬浮环轨潘宁阱星环分研院 (Voido Orbital Penning Citadel)",
        entrance_pos=(0, 1, 54),
        clear_boxes=clear_boxes,
        clear_cylinders=clear_cylinders,
        aerial_cam=(126, 90, 132),
        front_cam=(24, 15, 166),
        cutaway_cam=(82, 60, 88),
        look_at=(0, 17, 0),
        front_target=(0, 18, 0),
        cutaway_target=(0, 3, 0),
        cutaway_y=10,
        floorplan_y=1,
        sky_top=(10, 8, 28),
        sky_bot=(34, 22, 68),
    )


# ===========================================================================
# Registry & CLI
# ===========================================================================

BUILDERS: Dict[str, Callable[[], Tuple[pathlib.Path, pathlib.Path, int]]] = {
    "birtho": build_birtho,
    "deatho": build_deatho,
    "voido": build_voido,
}


def main(argv: Optional[List[str]] = None) -> None:
    parser = argparse.ArgumentParser(description="Build E5 Law-Phase UEG Elemental Super Research Institutes.")
    parser.add_argument(
        "--only",
        type=str,
        default="",
        help="Comma-separated subset to build (e.g. birtho,voido). Defaults to all 3.",
    )
    args = parser.parse_args(argv)

    if args.only.strip():
        targets = [s.strip().lower() for s in args.only.split(",") if s.strip()]
        unknown = [t for t in targets if t not in BUILDERS]
        if unknown:
            raise SystemExit(f"Unknown institute(s): {unknown}. Valid: {list(BUILDERS.keys())}")
    else:
        targets = list(BUILDERS.keys())

    print(f"=== Building E5 Law-Phase Institutes: {targets} ===")
    for name in targets:
        print(f"\n>>> Building institute_{name} ...")
        BUILDERS[name]()
    print("\n=== All requested E5 institutes built & verified! ===")


if __name__ == "__main__":
    main()
