#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
UEG E3 Elemental Super Research Institutes Builder (v6.0)
---------------------------------------------------------
Builds, furnishes, validates (palette + @core + 3D BFS reachability), exports `.uegstruct`,
and renders 4-panel 1920x1080 architectural review sheets for the 4 E3 Energy-Phase Institutes:

  1. pyro    — UEG [火相] 恒星托卡马克聚变分研院 (Pyro Tokamak Crucible)
  2. hydro   — UEG [水相] 潮汐水文穹顶分研院 (Hydro Tidal Oceanarium)
  3. cryo    — UEG [冰相] 极地六角冰晶棱镜分研院 (Cryo Hexagonal Prism Spire)
  4. electro — UEG [雷相] 双子特斯拉脉冲阵列分研院 (Electro Twin-Tesla Array Station)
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
    P_ACCENT,
    P_CORE,
    P_GLASS,
    adir,
    draw_hex_prism,
    draw_hyperbolic_tower,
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


# =============================================================================
# Shared Parametric Geometry Utilities
# =============================================================================

def _draw_oct_layer(
    g: VoxelGrid,
    cx: int,
    y: int,
    cz: int,
    radius: float,
    inner_radius: float,
    mat: str,
    corner_mat: Optional[str] = None,
) -> None:
    """Draw a crisp regular octagon slice (solid or ring) centered at (cx, y, cz)."""
    ir = int(math.ceil(radius)) + 1
    k = math.sqrt(2.0) / 2.0
    for dx in range(-ir, ir + 1):
        ax = abs(dx)
        for dz in range(-ir, ir + 1):
            az = abs(dz)
            d_oct = max(ax, az, (ax + az) * k)
            if d_oct > radius + 0.35:
                continue
            if inner_radius > 0.0 and d_oct < inner_radius - 0.25:
                continue
            use = mat
            if corner_mat is not None and inner_radius > 0.0:
                # Highlight the 8 vertices where orthogonal and diagonal bounds meet
                if abs(max(ax, az) - (ax + az) * k) < 1.15:
                    use = corner_mat
            g.set(cx + dx, y, cz + dz, use)


def _draw_line_3d(
    g: VoxelGrid,
    p0: Tuple[float, float, float],
    p1: Tuple[float, float, float],
    radius: int,
    mat: str,
    accent: Optional[str] = None,
    accent_every: int = 0,
) -> None:
    """Draw a 3D structural strut / busbar / conduit beam between p0 and p1."""
    dx, dy, dz = p1[0] - p0[0], p1[1] - p0[1], p1[2] - p0[2]
    dist = max(1.0, math.sqrt(dx * dx + dy * dy + dz * dz))
    steps = int(math.ceil(dist * 2.0))
    for i in range(steps + 1):
        t = i / steps
        x = int(round(p0[0] + dx * t))
        y = int(round(p0[1] + dy * t))
        z = int(round(p0[2] + dz * t))
        use = accent if (accent and accent_every > 0 and i % accent_every == 0) else mat
        if radius <= 0:
            g.set(x, y, z, use)
        else:
            g.fill(x - radius, y - radius, z - radius, x + radius, y + radius, z + radius, use)


def _draw_torus(
    g: VoxelGrid,
    cx: int,
    cy: int,
    cz: int,
    major_r: float,
    minor_r: float,
    shell_mat: str,
    core_mat: Optional[str] = None,
    rib_mat: Optional[str] = None,
    num_ribs: int = 12,
) -> None:
    """Draw a horizontal 3D torus (for Tokamak plasma rings & Tesla toroid crowns)."""
    r_max = int(math.ceil(major_r + minor_r)) + 1
    y_max = int(math.ceil(minor_r)) + 1
    for dy in range(-y_max, y_max + 1):
        for dx in range(-r_max, r_max + 1):
            for dz in range(-r_max, r_max + 1):
                rho = math.hypot(dx, dz)
                d_tube = math.hypot(rho - major_r, dy)
                if d_tube > minor_r + 0.3:
                    continue
                if core_mat is not None and d_tube <= minor_r * 0.52:
                    g.set(cx + dx, cy + dy, cz + dz, core_mat)
                else:
                    use = shell_mat
                    if rib_mat is not None and num_ribs > 0:
                        ang = math.atan2(dz, dx)
                        sector = ((ang / (2.0 * math.pi)) * num_ribs) % 1.0
                        if sector < 0.14 or sector > 0.86:
                            use = rib_mat
                    g.set(cx + dx, cy + dy, cz + dz, use)


def _draw_radial_fin(
    g: VoxelGrid,
    cx: int,
    cz: int,
    angle_rad: float,
    r_start: float,
    r_end: float,
    y_bot: int,
    y_inner_top: int,
    y_outer_top: int,
    half_thick: float,
    spine_mat: str,
    body_mat: str,
    trim_mat: str,
    glow_mat: Optional[str] = None,
) -> None:
    """Draw a sculptural angled radial buttress fin along angle_rad."""
    ca, sa = math.cos(angle_rad), math.sin(angle_rad)
    pa, pb = -sa, ca
    steps = int(math.ceil((r_end - r_start) * 2.2))
    t_steps = int(math.ceil(half_thick * 2.2))
    for i in range(steps + 1):
        u = i / max(1, steps)
        rr = r_start + (r_end - r_start) * u
        # Concave/stepped sculptural slope
        y_top = int(round(y_inner_top + (y_outer_top - y_inner_top) * (u ** 0.85)))
        for y in range(y_bot, y_top + 1):
            is_edge_top = (y >= y_top - 1)
            is_edge_bot = (y <= y_bot + 1)
            for ti in range(-t_steps, t_steps + 1):
                off = (ti / max(1, t_steps)) * half_thick
                wx = int(round(cx + ca * rr + pa * off))
                wz = int(round(cz + sa * rr + pb * off))
                if abs(off) <= 0.65 and is_edge_top and glow_mat is not None and (i % 4 != 0):
                    mat = glow_mat
                elif is_edge_top or is_edge_bot or abs(off) >= half_thick - 0.55:
                    mat = spine_mat if is_edge_top else trim_mat
                else:
                    mat = body_mat
                g.set(wx, y, wz, mat)


# =============================================================================
# 1. PYRO — UEG [火相] 恒星托卡马克聚变分研院 (Pyro Tokamak Crucible)
# =============================================================================

def build_pyro() -> Tuple[pathlib.Path, pathlib.Path, int]:
    g = VoxelGrid(-66, -6, -66, 66, 68, 66)

    BASALT = ueg("basalt_structural_shoe")
    TITAN = ueg("titanium_plating")
    TITAN_RIB = adir("titanium_ribbed", "y")
    COPPER = ueg("copper_cladding")
    COPPER_TRIM = ueg("copper_riveted_trim")
    OBSIDIAN = ueg("obsidian_hull")
    FLOOR_DARK = ueg("floor_tile_dark")
    DECK = ueg("reinforced_deck")
    HAZARD = ueg("hazard_stripe")
    CATWALK = ueg("catwalk_grate")
    VENT = ueg("vent_grate")
    DUCT = ueg("cable_floor_duct")
    LIGHT_AMB = ueg("light_strip_amber")
    LIGHT_CYN = ueg("light_strip_cyan")
    MAG_RING = "annihilation:magnetic_confinement_ring"
    MAGMA = "minecraft:magma_block"
    GLASS_ORG = "minecraft:orange_stained_glass"
    GLASS_RED = "minecraft:red_stained_glass"
    ARMOR_GLASS = ueg("armored_glass")
    TRUSS = ueg("oxidized_truss")
    EMBLEM = emblem("pyro")

    CZ = -4  # Main reactor drum center Z

    # 1. Heavy subterranean foundation & volcanic stepped plinth
    for y in range(-6, 0):
        r_plinth = 35.0 if y <= -3 else 32.0
        _draw_oct_layer(g, 0, y, CZ, r_plinth, 0.0, BASALT)
    # South plaza foundation + North lab foundation + E/W cooling tower pads
    g.fill(-26, -6, 20, 26, -1, 58, BASALT)
    g.fill(-26, -6, -54, 26, -1, -24, BASALT)
    g.fill(-62, -6, -22, -24, -1, 14, BASALT)
    g.fill(24, -6, -22, 62, -1, 14, BASALT)

    # Main floor deck at y=0 (solid dark titanium/basalt with copper inlays)
    _draw_oct_layer(g, 0, 0, CZ, 31.0, 0.0, FLOOR_DARK)
    _draw_oct_layer(g, 0, 0, CZ, 31.0, 29.0, COPPER_TRIM)
    g.fill(-24, 0, 22, 24, 0, 56, DECK)
    g.fill(-24, 0, -52, 24, 0, -24, FLOOR_DARK)

    # 2. Central Octagonal Tokamak Reactor Drum (y=0..20)
    for y in range(1, 21):
        is_band = (y in (1, 8, 14, 20))
        wall_m = COPPER_TRIM if is_band else (BASALT if y <= 5 else TITAN)
        _draw_oct_layer(g, 0, y, CZ, 26.0, 23.0, wall_m, corner_mat=OBSIDIAN)
        # Clear interior
        _draw_oct_layer(g, 0, y, CZ, 22.8, 0.0, AIR)
        # Glowing furnace viewport slits on the 4 diagonal faces (y=4..17)
        if 4 <= y <= 17 and y not in (8, 14):
            for sx in (-1, 1):
                for sz in (-1, 1):
                    for k in range(-2, 3):
                        px = sx * (17 + k)
                        pz = CZ + sz * (17 - k)
                        g.set(px, y, pz, GLASS_ORG if y % 2 == 0 else GLASS_RED)
                        if k == 0 and y in (6, 11, 16):
                            g.set(px - sx, y, pz - sz, LIGHT_AMB)

    # 3. Domed Octagonal-to-Circular Tokamak Torus Upper Shell (y=21..39)
    for y in range(21, 40):
        t = (y - 21) / 18.0
        r_out = 26.0 - 14.5 * (t ** 1.35)
        r_in = max(5.5, r_out - 2.6)
        shell_m = COPPER if (y % 3 != 0) else OBSIDIAN
        if y in (21, 27, 33, 39):
            shell_m = COPPER_TRIM
        _draw_oct_layer(g, 0, y, CZ, r_out, r_in, shell_m, corner_mat=OBSIDIAN)
        _draw_oct_layer(g, 0, y, CZ, r_in - 0.3, 0.0, AIR)
        # Skylight orange plasma ribs along cardinal & diagonal rays
        if 23 <= y <= 37 and y not in (27, 33):
            for k in range(8):
                ang = k * math.pi / 4.0 + math.pi / 8.0
                gx = int(round(math.cos(ang) * (r_out - 0.6)))
                gz = int(round(CZ + math.sin(ang) * (r_out - 0.6)))
                g.fill(gx - 1, y, gz - 1, gx + 1, y, gz + 1, GLASS_ORG)

    # 4. Molten-Plasma Exhaust Crown (y=39..64) — towering luminous fusion beacon above cooling towers!
    # Collar ring in magnetic confinement & copper
    g.cylinder(0, 39, CZ, 41, 12.2, 8.0, MAG_RING)
    g.cylinder(0, 40, CZ, 40, 13.2, 11.2, COPPER_TRIM)
    # Tall blazing molten-plasma exhaust core visible through open copper emitter ribs
    g.cylinder(0, 40, CZ, 60, 5.2, 0.0, GLASS_ORG)
    g.cylinder(0, 40, CZ, 59, 3.4, 0.0, MAGMA)
    g.cylinder(0, 42, CZ, 61, 1.8, 0.0, LIGHT_AMB)
    g.cylinder(0, 58, CZ, 64, 3.0, 0.0, GLASS_ORG)
    g.cylinder(0, 59, CZ, 63, 1.4, 0.0, LIGHT_AMB)
    # 8 sleek curved open-cage copper/obsidian emitter ribs (thin so molten core blazes through!)
    for k in range(8):
        ang = k * math.pi / 4.0
        for dy in range(0, 21):
            t_p = dy / 20.0
            r_prong = 10.6 - 3.2 * math.sin(t_p * math.pi * 0.65) + (2.4 if dy > 15 else 0.0)
            px = int(round(math.cos(ang) * r_prong))
            pz = int(round(CZ + math.sin(ang) * r_prong))
            mat_p = COPPER if dy % 3 != 0 else OBSIDIAN
            g.set(px, 40 + dy, pz, mat_p)
            g.set(int(round(math.cos(ang) * (r_prong + 0.9))), 40 + dy, int(round(CZ + math.sin(ang) * (r_prong + 0.9))), mat_p)
            if dy in (6, 12, 18, 20):
                g.set(px, 40 + dy, pz, LIGHT_AMB)
    # Dual hovering magnetic confinement & copper plasma containment halos at y=50 and y=59
    _draw_torus(g, 0, 50, CZ, 9.6, 1.3, COPPER_TRIM, core_mat=MAG_RING, rib_mat=LIGHT_AMB, num_ribs=8)
    _draw_torus(g, 0, 59, CZ, 7.6, 1.2, MAG_RING, core_mat=LIGHT_AMB, rib_mat=COPPER, num_ribs=8)

    # 5. Eight Heavy Angled Blast Buttresses around Central Octagonal Drum
    for k in range(8):
        ang = k * math.pi / 4.0 + math.pi / 8.0
        _draw_radial_fin(
            g, 0, CZ, ang,
            r_start=23.5, r_end=34.5,
            y_bot=0, y_inner_top=22, y_outer_top=4,
            half_thick=1.6,
            spine_mat=COPPER_TRIM,
            body_mat=BASALT,
            trim_mat=OBSIDIAN,
            glow_mat=LIGHT_AMB,
        )

    # 6. Twin Dramatic Hyperbolic Volcanic Cooling Towers (East & West)
    for side in (-1, 1):
        tcx = side * 46
        tcz = CZ
        # Heavy octagonal pedestal base under each tower
        g.cylinder(tcx, -5, tcz, 0, 16.5, 0.0, BASALT)
        g.cylinder(tcx, 0, tcz, 0, 15.5, 0.0, FLOOR_DARK)
        # Glowing sunken heat-exchanger core at bottom of tower
        g.cylinder(tcx, -3, tcz, -1, 6.5, 0.0, MAGMA)
        g.cylinder(tcx, 0, tcz, 0, 6.2, 0.0, GLASS_ORG)
        g.cylinder(tcx, 0, tcz, 0, 7.6, 6.3, MAG_RING)
        # Main hyperbolic tower shell (height=54 -> y=0..55!)
        draw_hyperbolic_tower(
            g, tcx, 0, tcz,
            height=54,
            r_bot=14.5,
            r_waist=8.5,
            r_top=11.5,
            wall_mat=BASALT,
            rib_mat=COPPER_TRIM,
            ring_mat=TITAN,
            glow_mat=LIGHT_AMB,
            num_ribs=8,
            hollow=True,
        )
        # Re-establish walkable interior floor ring inside tower at y=0 (hollow loop cleared y>=1)
        g.cylinder(tcx, 0, tcz, 0, 12.6, 6.4, FLOOR_DARK)
        g.cylinder(tcx, 0, tcz, 0, 12.8, 11.8, COPPER_TRIM)
        # Glowing molten exhaust inner liner near tower rim (y=49..55)
        g.cylinder(tcx, 49, tcz, 54, 9.6, 8.2, GLASS_ORG)
        g.cylinder(tcx, 53, tcz, 55, 8.2, 7.2, MAGMA)
        # Upper copper flare collar & 4 radial exhaust stabilizers at y=56..59
        g.cylinder(tcx, 56, tcz, 56, 12.4, 10.6, COPPER)
        for k in range(4):
            ang = k * math.pi / 2.0 + math.pi / 4.0
            px = int(round(tcx + math.cos(ang) * 12.0))
            pz = int(round(tcz + math.sin(ang) * 12.0))
            g.fill(px - 1, 52, pz - 1, px + 1, 58, pz + 1, OBSIDIAN)
            g.set(px, 59, pz, LIGHT_AMB)

    # 7. Elevated Glowing Magma/Copper Aqueduct Pipe-Bridges + Ground Tower Access Corridors
    for side in (-1, 1):
        xa = min(side * 22, side * 36)
        xb = max(side * 22, side * 36)
        # Ground-level armored access corridor (y=0..8, z=CZ-4..CZ+4)
        g.fill(xa, -1, CZ - 5, xb, 0, CZ + 5, BASALT)
        g.fill(xa, 0, CZ - 4, xb, 0, CZ + 4, FLOOR_DARK)
        g.fill(xa, 1, CZ - 5, xb, 8, CZ + 5, TITAN)
        # Carve wide walkable interior right into both drum and cooling tower!
        c_xa = min(side * 19, side * 38)
        c_xb = max(side * 19, side * 38)
        g.fill(c_xa, 1, CZ - 3, c_xb, 6, CZ + 3, AIR)
        g.fill(c_xa, 0, CZ - 3, c_xb, 0, CZ + 3, FLOOR_DARK)
        # Copper corridor arches & glowing wall conduits
        for x in range(xa, xb + 1, 4):
            g.fill(x, 1, CZ - 4, x, 7, CZ - 4, COPPER_TRIM)
            g.fill(x, 1, CZ + 4, x, 7, CZ + 4, COPPER_TRIM)
            g.fill(x, 7, CZ - 4, x, 7, CZ + 4, COPPER_TRIM)
            g.set(x, 6, CZ, fdir("ceiling_lamp", "south"))
        # Exterior orange viewports along ground corridor
        for x in range(xa + 2, xb - 1, 4):
            g.fill(x, 2, CZ - 5, x + 1, 5, CZ - 5, GLASS_ORG)
            g.fill(x, 2, CZ + 5, x + 1, 5, CZ + 5, GLASS_ORG)

        # Elevated Twin Glowing Magma/Copper Aqueduct Pipe-Bridges (y=21..27) + Sweeping Support Arches
        pipe_xa = min(side * 18, side * 37)
        pipe_xb = max(side * 18, side * 37)
        # Dramatic sweeping copper/basalt parabolic arch trusses under the pipe-bridge!
        for dz_arch in (-4, 4):
            draw_parabolic_arch(
                g, pipe_xa, CZ + dz_arch, pipe_xb, CZ + dz_arch,
                y_base=9, y_peak=21, thickness=1, mat=COPPER_TRIM, accent=LIGHT_AMB,
            )
        # Support A-frame heavy trestle at midpoint
        mid_x = side * 30
        for dy in range(8, 22):
            spread = 5 + int((22 - dy) * 0.30)
            g.fill(mid_x - 1, dy, CZ - spread, mid_x + 1, dy, CZ - spread + 1, BASALT)
            g.fill(mid_x - 1, dy, CZ + spread - 1, mid_x + 1, dy, CZ + spread, BASALT)
        g.fill(mid_x - 1, 20, CZ - 6, mid_x + 1, 21, CZ + 6, COPPER_TRIM)
        # Twin upper glowing plasma/magma ducts (higher & brighter so unmistakable in Front Elevation!)
        for dz_pipe in (-3, 3):
            pz = CZ + dz_pipe
            g.fill(pipe_xa, 22, pz - 2, pipe_xb, 26, pz + 2, COPPER)
            g.fill(pipe_xa, 23, pz - 2, pipe_xb, 25, pz + 2, GLASS_ORG)
            g.fill(pipe_xa, 23, pz - 1, pipe_xb, 25, pz + 1, MAGMA)
            for x in range(pipe_xa, pipe_xb + 1, 3):
                g.fill(x, 22, pz - 2, x, 26, pz + 2, OBSIDIAN)
                g.set(x, 26, pz, LIGHT_AMB)
        # Overhead catwalk spine between the twin pipes
        g.fill(pipe_xa, 22, CZ - 1, pipe_xb, 22, CZ + 1, CATWALK)

    # 8. Sunken Circular Tokamak Reactor Pit + Central Pedestal + Catwalks
    # Pit floor at y=-3, encircled by glowing tokamak magnetic confinement torus
    g.cylinder(0, -5, CZ, -3, 15.5, 0.0, BASALT)
    g.cylinder(0, -3, CZ, -3, 14.5, 0.0, FLOOR_DARK)
    g.cylinder(0, -2, CZ, 6, 14.2, 0.0, AIR)
    # Recessed magma plasma channel ring at r=9.5..11.5 under protective orange glass (solid walkable!)
    g.cylinder(0, -4, CZ, -4, 11.5, 9.2, MAGMA)
    g.cylinder(0, -3, CZ, -3, 11.5, 9.2, GLASS_ORG)
    g.cylinder(0, -3, CZ, -3, 9.1, 8.2, MAG_RING)
    g.cylinder(0, -3, CZ, -3, 12.4, 11.6, MAG_RING)

    # Elevated Glowing Tokamak Torus Ring suspended dramatically above the pit (y=9..15)
    _draw_torus(g, 0, 12, CZ, 11.5, 2.2, GLASS_ORG, core_mat=MAGMA, rib_mat=MAG_RING, num_ribs=12)
    # 4 heavy vertical copper/obsidian magnetic yoke pillars holding the torus (outside walkways)
    for ang_deg in (45, 135, 225, 315):
        ang = math.radians(ang_deg)
        yx = int(round(math.cos(ang) * 14.2))
        yz = int(round(CZ + math.sin(ang) * 14.2))
        g.fill(yx - 1, -3, yz - 1, yx + 1, 20, yz + 1, OBSIDIAN)
        g.set(yx, 12, yz, MAG_RING)
        g.set(yx, 6, yz, LIGHT_AMB)

    # Central @core Sanctum Dais at (0, -2, CZ) -> @core is at (0, -1, CZ)
    place_sanctum_core_altar(g, 0, -2, CZ, "pyro", ring_mat=OBSIDIAN, accent_mat=COPPER_TRIM, light_mat=MAGMA)

    # Perimeter catwalk ring at y=0 (r=14..23) with glass railings
    g.cylinder(0, 0, CZ, 0, 22.8, 14.0, FLOOR_DARK)
    g.cylinder(0, 0, CZ, 0, 15.2, 14.0, CATWALK)
    # Guarantee radial dry walkways at pit floor y=-3 (N, S, E, W)
    g.fill(-2, -3, CZ - 14, 2, -3, CZ + 14, FLOOR_DARK)
    g.fill(-14, -3, CZ - 2, 14, -3, CZ + 2, FLOOR_DARK)

    # Two broad guaranteed-walkable staircases descending from y=0 perimeter ring to y=-3 pit (South & North)
    # Rising from pit y=-3 (treads -2, -1, 0) outward toward z=CZ+14 and z=CZ-14
    draw_stair_flight(g, 0, -2, CZ + 11, 0, 1, 3, 2, FLOOR_DARK, BASALT, rail_mat=COPPER_TRIM)
    draw_stair_flight(g, 0, -2, CZ - 11, 0, -1, 3, 2, FLOOR_DARK, BASALT, rail_mat=COPPER_TRIM)

    # Upper observation mezzanine catwalk ring at y=9 (r=17.5..22.5) reached by E/W stairs
    g.cylinder(0, 9, CZ, 9, 22.5, 17.5, CATWALK)
    g.cylinder(0, 9, CZ, 9, 22.5, 21.0, FLOOR_DARK)
    # Clear headroom on upper mezzanine
    g.cylinder(0, 10, CZ, 15, 22.2, 17.5, AIR)
    # Two clean stairs from main floor (y=0) up to mezzanine (y=9) along SE and SW inner perimeter
    draw_stair_flight(g, 19, 1, CZ + 8, 0, -1, 9, 1, FLOOR_DARK, TITAN, rail_mat=COPPER_TRIM)
    draw_stair_flight(g, -19, 1, CZ + 8, 0, -1, 9, 1, FLOOR_DARK, TITAN, rail_mat=COPPER_TRIM)
    # Clear landing pads at top of stairs (z=CZ-1, y=9)
    g.fill(17, 9, CZ - 4, 21, 9, CZ, FLOOR_DARK)
    g.fill(17, 10, CZ - 4, 21, 14, CZ, AIR)
    g.fill(-21, 9, CZ - 4, -17, 9, CZ, FLOOR_DARK)
    g.fill(-21, 10, CZ - 4, -17, 14, CZ, AIR)

    # 9. South Museum Reception Hall & Ceremonial Blast-Shield Entry Plaza (z=+18..+58)
    # Enclosed South museum hall (x=-22..+22, z=+16..+34, y=0..12)
    g.fill(-22, 0, 16, 22, 0, 34, FLOOR_DARK)
    g.fill(-22, 1, 16, 22, 12, 34, TITAN)
    g.fill(-20, 1, 17, 20, 10, 32, AIR)
    # Wide grand axial opening between South Museum Hall and Reactor Drum
    g.fill(-6, 1, 14, 6, 8, 22, AIR)
    g.fill(-6, 0, 14, 6, 0, 22, FLOOR_DARK)
    # Copper-rimmed skylights & heavy sculptural armor ribs over South museum hall
    g.fill(-18, 12, 19, 18, 12, 31, COPPER_TRIM)
    g.fill(-14, 12, 22, 14, 12, 28, GLASS_ORG)
    for x in range(-22, 23, 5):
        g.fill(x, 1, 17, x, 13, 17, COPPER_TRIM)
        g.fill(x, 13, 17, x, 14, 33, COPPER)
        if abs(x) >= 10:
            g.set(x, 14, 33, LIGHT_AMB)
    # Glowing vertical furnace louver windows on South Museum E/W exterior flanks
    for z in range(19, 32, 4):
        g.fill(-22, 3, z, -22, 9, z + 1, GLASS_ORG)
        g.fill(22, 3, z, 22, 9, z + 1, GLASS_ORG)
        g.fill(-23, 1, z - 1, -23, 12, z - 1, OBSIDIAN)
        g.fill(23, 1, z - 1, 23, 12, z - 1, OBSIDIAN)
    # Monumental South Triumphal Blast Gate (z=33..36, y=0..23)
    g.fill(-16, 0, 33, -7, 21, 37, BASALT)
    g.fill(7, 0, 33, 16, 21, 37, BASALT)
    g.fill(-15, 14, 33, 15, 22, 37, COPPER_TRIM)
    g.fill(-12, 16, 34, 12, 20, 36, OBSIDIAN)
    # Glowing molten ember crest along the top of the Blast Gate
    g.fill(-13, 22, 35, 13, 22, 35, LIGHT_AMB)
    g.fill(-9, 23, 35, 9, 23, 35, COPPER)
    for x in (-11, -9, 9, 11):
        g.fill(x, 2, 37, x, 18, 37, COPPER)
        g.set(x, 10, 37, EMBLEM)
        g.set(x, 19, 37, LIGHT_AMB)
    # Wide open entrance portal (x=-6..+6, y=1..12)
    g.fill(-6, 1, 32, 6, 12, 38, AIR)
    g.fill(-6, 0, 32, 6, 0, 38, DECK)
    g.fill(-2, 0, 18, 2, 0, 56, DUCT)  # Glowing fiber-optic entry runner (solid walkable!)

    # Ceremonial Blast-Shield Wing Walls flanking the South Entry Plaza (z=+36..+56)
    for side in (-1, 1):
        for i in range(20):
            z = 37 + i
            x_in = side * (11 + int(i * 0.72))
            h = max(3, 14 - int(i * 0.52))
            xa, xb = min(x_in, x_in + side * 3), max(x_in, x_in + side * 3)
            g.fill(xa, 0, z, xb, h, z, BASALT if i % 4 != 0 else COPPER_TRIM)
            g.set(x_in, h + 1, z, LIGHT_AMB if i % 3 == 0 else OBSIDIAN)
        # Magma channels beneath armored glass along plaza edges
        g.fill(side * 7, -2, 38, side * 9, -1, 54, MAGMA)
        g.fill(side * 7, 0, 38, side * 9, 0, 54, GLASS_ORG)
        # Ceremonial beacon bollards & banners
        for z in (40, 46, 52):
            g.set(side * 6, 1, z, fdir("beacon_bollard", "south"))
            g.set(side * 10, 1, z, EMBLEM)
            g.set(side * 10, 2, z, fdir("banner_stand", "south"))

    # South museum reception & exhibits
    for x in range(-3, 4):
        g.set(x, 1, 28, fdir("reception_counter", "south"))
    g.set(0, 1, 24, fdir("particle_accelerator_ring", "south"))
    g.set(-10, 1, 24, fdir("element_orrery", "south"))
    g.set(10, 1, 24, fdir("hologram_globe", "south"))
    for x in (-14, -6, 6, 14):
        g.set(x, 9, 25, fdir("aether_chandelier", "south"))

    # 10. North Blast-Shielded Metallurgy & Fusion Control Labs (x=-24..+24, z=-52..-26, y=0..14)
    g.fill(-24, 0, -52, 24, 0, -25, FLOOR_DARK)
    g.fill(-24, 1, -52, 24, 14, -25, BASALT)
    g.fill(-22, 1, -50, 22, 12, -27, AIR)
    # Wide axial corridor connecting Reactor Drum to North Labs
    g.fill(-6, 1, -30, 6, 8, -22, AIR)
    g.fill(-6, 0, -30, 6, 0, -22, FLOOR_DARK)
    # Exterior sculpted copper/basalt armor buttresses & glowing vents on North Lab flanks
    for z in range(-50, -26, 6):
        g.fill(-25, 1, z - 1, -24, 14, z + 1, COPPER_TRIM)
        g.fill(24, 1, z - 1, 25, 14, z + 1, COPPER_TRIM)
        g.fill(-24, 3, z + 2, -24, 9, z + 3, GLASS_ORG)
        g.fill(24, 3, z + 2, 24, 9, z + 3, GLASS_ORG)
    # Exterior tilted copper radiator fins on North roof (y=14..23)
    for x in range(-20, 21, 5):
        for dy in range(0, 8):
            g.fill(x - 1, 14 + dy, -49 + dy, x + 1, 14 + dy, -30, COPPER if dy % 2 == 0 else OBSIDIAN)
        g.fill(x, 22, -42, x, 22, -32, LIGHT_AMB)
    # Furnace/metallurgy wall windows on North exterior
    for x in range(-18, 19, 6):
        g.fill(x - 1, 3, -52, x + 1, 9, -52, GLASS_ORG)
    # Furnish North Fusion Control & Metallurgy Labs (solid walkable center)
    furnish_standard_lab_cluster(g, -22, 1, -50, -3, -32, facing_in="south")
    furnish_standard_lab_cluster(g, 3, 1, -50, 22, -32, facing_in="south")
    for x in (-16, -10, 10, 16):
        g.set(x, 1, -36, fdir("turbine_generator_deco", "south"))
        g.set(x, 1, -40, fdir("robotic_arm_assembly", "south"))
    for x in (-4, 0, 4):
        g.set(x, 1, -44, fdir("bridge_helm_console", "south"))
    # Cooling tower base industrial manifolds
    for side in (-1, 1):
        tcx = side * 46
        for ang_deg in (30, 150, 210, 330):
            ang = math.radians(ang_deg)
            mx = int(round(tcx + math.cos(ang) * 10.0))
            mz = int(round(CZ + math.sin(ang) * 10.0))
            g.set(mx, 1, mz, fdir("cooling_manifold", "south"))

    # 11. Place 20 Open-Front Chest Bays (all 100% BFS reachable!)
    # South Museum Reception (6 chests, facing N/S/E/W into open hall)
    place_open_chest_bay(g, -18, 1, 21, 3, 0, FLOOR_DARK, COPPER_TRIM, EMBLEM)
    place_open_chest_bay(g, -18, 1, 26, 3, 0, FLOOR_DARK, COPPER_TRIM, EMBLEM)
    place_open_chest_bay(g, -18, 1, 30, 3, 0, FLOOR_DARK, COPPER_TRIM, EMBLEM)
    place_open_chest_bay(g, 18, 1, 21, 2, 0, FLOOR_DARK, COPPER_TRIM, EMBLEM)
    place_open_chest_bay(g, 18, 1, 26, 2, 0, FLOOR_DARK, COPPER_TRIM, EMBLEM)
    place_open_chest_bay(g, 18, 1, 30, 2, 0, FLOOR_DARK, COPPER_TRIM, EMBLEM)

    # Reactor Drum Main Ring (2 chests) + Upper Mezzanine Overlook (2 chests)
    place_open_chest_bay(g, -14, 1, CZ + 15, 0, 0, FLOOR_DARK, OBSIDIAN, EMBLEM)
    place_open_chest_bay(g, 14, 1, CZ + 15, 0, 0, FLOOR_DARK, OBSIDIAN, EMBLEM)
    place_open_chest_bay(g, -19, 10, CZ - 6, 1, 2, FLOOR_DARK, COPPER_TRIM, EMBLEM)
    place_open_chest_bay(g, 19, 10, CZ - 6, 1, 2, FLOOR_DARK, COPPER_TRIM, EMBLEM)

    # North Fusion Control & Metallurgy Labs (6 chests)
    place_open_chest_bay(g, -20, 1, -30, 3, 1, FLOOR_DARK, TITAN, EMBLEM)
    place_open_chest_bay(g, -20, 1, -38, 3, 1, FLOOR_DARK, TITAN, EMBLEM)
    place_open_chest_bay(g, -20, 1, -45, 3, 2, FLOOR_DARK, OBSIDIAN, EMBLEM)
    place_open_chest_bay(g, 20, 1, -30, 2, 1, FLOOR_DARK, TITAN, EMBLEM)
    place_open_chest_bay(g, 20, 1, -38, 2, 1, FLOOR_DARK, TITAN, EMBLEM)
    place_open_chest_bay(g, 20, 1, -45, 2, 2, FLOOR_DARK, OBSIDIAN, EMBLEM)

    # West & East Cooling Tower Interior Galleries (4 chests)
    place_open_chest_bay(g, -46, 1, CZ - 10, 1, 1, FLOOR_DARK, COPPER_TRIM, EMBLEM)
    place_open_chest_bay(g, -46, 1, CZ + 10, 0, 1, FLOOR_DARK, COPPER_TRIM, EMBLEM)
    place_open_chest_bay(g, 46, 1, CZ - 10, 1, 1, FLOOR_DARK, COPPER_TRIM, EMBLEM)
    place_open_chest_bay(g, 46, 1, CZ + 10, 0, 1, FLOOR_DARK, COPPER_TRIM, EMBLEM)

    clear_boxes = [
        (-64, 1, -60, 64, 67, 62),
    ]
    clear_cylinders = [
        (0, -3, CZ, 66, 36.0),
        (-46, 1, CZ, 66, 18.0),
        (46, 1, CZ, 66, 18.0),
    ]

    return verify_and_export_institute(
        g,
        el_id="pyro",
        title_zh="UEG [火相] 恒星托卡马克聚变分研院 (Pyro Tokamak Crucible)",
        entrance_pos=(0, 1, 54),
        clear_boxes=clear_boxes,
        clear_cylinders=clear_cylinders,
        aerial_cam=(108, 76, 118),
        front_cam=(12, 28, 138),
        cutaway_cam=(76, 56, 86),
        look_at=(0, 18, -2),
        front_target=(0, 22, -2),
        cutaway_target=(0, 4, -2),
        cutaway_y=13,
        floorplan_y=1,
        sky_top=(24, 14, 18),
        sky_bot=(66, 30, 24),
    )


# =============================================================================
# 2. HYDRO — UEG [水相] 潮汐水文穹顶分研院 (Hydro Tidal Oceanarium)
# =============================================================================

def build_hydro() -> Tuple[pathlib.Path, pathlib.Path, int]:
    g = VoxelGrid(-66, -6, -66, 66, 68, 66)

    CERAMIC = ueg("ceramic_wall")
    CER_PANEL = ueg("ceramic_panel")
    CER_PILLAR = adir("ceramic_fluted_pillar", "y")
    OX_PILLAR = adir("oxidized_copper_pillar", "y")
    OX_TRUSS = ueg("oxidized_truss")
    SKYLIGHT = ueg("skylight_grid")
    FLOOR_LIGHT = ueg("floor_tile_light")
    LIGHT_CYN = ueg("light_strip_cyan")
    GUIDE = ueg("floor_guide_light")
    WATER = "minecraft:water"
    PRISM = "minecraft:prismarine_bricks"
    DARK_PRISM = "minecraft:dark_prismarine"
    GLASS_BLU = "minecraft:blue_stained_glass"
    GLASS_CYN = "minecraft:cyan_stained_glass"
    LANTERN = "minecraft:sea_lantern"
    EMBLEM = emblem("hydro")

    # 1. Broad Tidal Reflecting Basin (r=60, y=-5..-1)
    g.cylinder(0, -6, 0, -4, 61.0, 0.0, DARK_PRISM)
    g.cylinder(0, -3, 0, -1, 59.0, 0.0, WATER)
    # White-ceramic outer seawall curb ring with glowing cyan prismarine accents
    g.cylinder(0, -4, 0, 0, 61.2, 58.6, CERAMIC)
    g.cylinder(0, 1, 0, 1, 61.2, 60.0, CER_PANEL)
    # Sea-lantern luminous rings on the basin floor
    for r_lit in (18.0, 36.0, 50.0):
        g.cylinder(0, -4, 0, -4, r_lit + 0.6, r_lit - 0.6, LANTERN)

    # 2. Concentric Stepped White-Ceramic Reflecting Water Terraces
    # Terrace 1 (r=42, y=0) — stepped ring with shallow water moat at r=34..40
    g.cylinder(0, -4, 0, -1, 43.0, 0.0, PRISM)
    g.cylinder(0, 0, 0, 0, 42.5, 0.0, CERAMIC)
    g.cylinder(0, 0, 0, 0, 40.2, 34.0, WATER)
    g.cylinder(0, -1, 0, -1, 40.2, 34.0, PRISM)
    g.cylinder(0, 1, 0, 1, 42.6, 41.2, CER_PANEL)
    # Terrace 2 (r=33, y=0..4) — elevated reflecting ledge around the oceanarium drum
    g.cylinder(0, 0, 0, 3, 33.5, 25.0, CERAMIC)
    g.cylinder(0, 4, 0, 4, 33.5, 25.0, CER_PANEL)
    g.cylinder(0, 4, 0, 4, 31.8, 27.2, WATER)
    g.cylinder(0, 3, 0, 3, 31.8, 27.2, PRISM)
    # Terrace 3 (r=27.5, y=8..14) — upper waterfall catch-ring cornice
    g.cylinder(0, 8, 0, 9, 28.0, 25.0, CERAMIC)
    g.cylinder(0, 14, 0, 15, 27.2, 24.5, CER_PANEL)
    g.cylinder(0, 15, 0, 15, 26.6, 25.2, WATER)

    # 3. Four Symmetrical Waterfalls (NE, NW, SE, SW at 45° — leaving N/S/E/W axes dry!)
    for ang_deg in (45, 135, 225, 315):
        ang = math.radians(ang_deg)
        ca, sa = math.cos(ang), math.sin(ang)
        pa, pb = -sa, ca
        # Waterfall chute from r=25 (y=15) cascading down 3 terraced steps to basin (r=44, y=-1)
        steps_def = [
            (25.0, 29.0, 15, 9),
            (29.0, 35.0, 9, 4),
            (35.0, 43.5, 4, -1),
        ]
        for r0, r1, yt, yb in steps_def:
            n_st = int(math.ceil((r1 - r0) * 2.0))
            for i in range(n_st + 1):
                u = i / max(1, n_st)
                rr = r0 + (r1 - r0) * u
                for w in range(-4, 5):
                    wx = int(round(ca * rr + pa * w))
                    wz = int(round(sa * rr + pb * w))
                    if abs(w) >= 4:
                        # Sculpted ceramic & oxidized-copper waterfall weir side-walls
                        g.fill(wx, yb, wz, wx, yt + 1, wz, CERAMIC if abs(w) == 4 else OX_PILLAR)
                    else:
                        # Stepped prismarine back + waterfall water sheet + glowing lantern strip
                        y_step = int(round(yt - (yt - yb) * u))
                        g.fill(wx, yb, wz, wx, y_step, wz, DARK_PRISM if abs(w) <= 1 else PRISM)
                        g.fill(wx, y_step + 1, wz, wx, yt if i <= 2 else y_step + 2, wz, WATER)
                        if i == 0:
                            g.set(wx, y_step, wz, LANTERN)
            # Vertical cascading curtain at lip of each terrace
            r_lip = r1 - 0.5
            for w in range(-3, 4):
                wx = int(round(ca * r_lip + pa * w))
                wz = int(round(sa * r_lip + pb * w))
                g.fill(wx, yb, wz, wx, yt - 1, wz, WATER)

    # 4. Central Oceanarium Drum & Glass-Walled Underwater Aquarium Ring Promenade
    # Main walkable interior floor at y=0 (r=13..24) + central water sanctum basin (r=0..13)
    g.cylinder(0, -4, 0, -4, 25.0, 0.0, DARK_PRISM)
    g.cylinder(0, -3, 0, -1, 13.5, 0.0, WATER)
    g.cylinder(0, -4, 0, -4, 8.5, 6.5, LANTERN)
    g.cylinder(0, 0, 0, 0, 25.0, 13.5, FLOOR_LIGHT)
    g.cylinder(0, 0, 0, 0, 14.5, 13.5, PRISM)
    g.cylinder(0, 1, 0, 15, 24.5, 0.0, AIR)

    # Double-glazed filled WATER AQUARIUM WALL around the promenade (r=22.5..25.5, y=1..12)
    g.cylinder(0, 1, 0, 12, 25.6, 24.6, GLASS_CYN)
    g.cylinder(0, 1, 0, 12, 24.6, 23.4, WATER)
    g.cylinder(0, 1, 0, 12, 23.4, 22.4, GLASS_BLU)
    g.cylinder(0, 0, 0, 0, 24.6, 23.4, LANTERN)  # Uplights inside the aquarium wall!
    g.cylinder(0, 13, 0, 15, 25.8, 22.2, CERAMIC)  # Aquarium cornice ring
    # Exterior white fluted ceramic colonnade around the aquarium drum (16 pillars)
    for k in range(16):
        ang = (2.0 * math.pi * k) / 16.0
        px = int(round(math.cos(ang) * 26.2))
        pz = int(round(math.sin(ang) * 26.2))
        g.fill(px, 0, pz, px, 15, pz, CER_PILLAR)
        g.set(px, 16, pz, OX_PILLAR)

    # 5. Soaring Translucent Arched Glass-Ribbed Oceanarium Dome (true rounded elliptical dome y=15..45!)
    # Translucent rounded hemispherical glass shell (NOT conical!)
    for y in range(16, 44):
        t = (y - 15) / 29.0
        r_dome = 25.2 * math.sqrt(max(0.0, 1.0 - t * t))
        if r_dome < 3.0:
            break
        glass_m = SKYLIGHT if (y % 4 == 0) else (GLASS_CYN if y % 2 == 0 else GLASS_BLU)
        g.cylinder(0, y, 0, y, r_dome, max(0.0, r_dome - 1.3), glass_m)
        if y in (23, 31, 38):
            g.cylinder(0, y, 0, y, r_dome + 0.7, r_dome - 0.5, OX_TRUSS)
    # 4 Crossed Monumental Arched Dome Ribs (N-S, E-W, NE-SW, NW-SE) hugging the rounded oceanarium dome!
    for ang_deg in (0, 45, 90, 135):
        ang = math.radians(ang_deg)
        r_span = 26.8
        x0, z0 = int(round(-math.cos(ang) * r_span)), int(round(-math.sin(ang) * r_span))
        x1, z1 = int(round(math.cos(ang) * r_span)), int(round(math.sin(ang) * r_span))
        draw_parabolic_arch(
            g, x0, z0, x1, z1,
            y_base=14, y_peak=46,
            thickness=2,
            mat=OX_PILLAR if ang_deg in (0, 90) else CERAMIC,
            accent=LIGHT_CYN,
        )
    # Sculptural Tidal Oculus Lantern & Finial crowning the rounded dome (y=43..59)
    g.cylinder(0, 43, 0, 45, 7.6, 4.6, CERAMIC)
    g.cylinder(0, 45, 0, 51, 5.0, 3.0, OX_TRUSS)
    g.cylinder(0, 45, 0, 52, 2.8, 0.0, GLASS_CYN)
    g.cylinder(0, 46, 0, 51, 1.4, 0.0, LANTERN)
    g.cone(0, 52, 0, 59, 4.2, 0.6, OX_PILLAR)
    g.set(0, 60, 0, LIGHT_CYN)

    # Suspended Interior Tidal Gyroscope Turbine Rings hovering above @core (y=18..30)
    _draw_torus(g, 0, 21, 0, 10.5, 1.2, OX_TRUSS, core_mat=LIGHT_CYN, rib_mat=CERAMIC, num_ribs=8)
    _draw_torus(g, 0, 28, 0, 6.8, 1.0, CERAMIC, core_mat=LANTERN, rib_mat=OX_PILLAR, num_ribs=6)

    # 6. Four Dry Axial Bridges crossing the central water sanctum to @core island
    g.fill(-3, 0, -24, 3, 0, 24, FLOOR_LIGHT)
    g.fill(-24, 0, -3, 24, 0, 3, FLOOR_LIGHT)
    g.fill(-1, 0, -24, 1, 0, 24, GUIDE)
    g.fill(-24, 0, -1, 24, 0, 1, GUIDE)
    # Place central @core altar at (0, 0, 0) -> @core at (0, 1, 0)
    place_sanctum_core_altar(g, 0, 0, 0, "hydro", ring_mat=CERAMIC, accent_mat=PRISM, light_mat=LANTERN)

    # 7. Twin Elevated Aqueduct Viaducts (East & West) + Tidal Gauge Pavilions
    for side in (-1, 1):
        xa = min(side * 22, side * 52)
        xb = max(side * 22, side * 52)
        # Lower dry walkable viaduct promenade (y=0, z=-4..+4)
        g.fill(xa, -4, -5, xb, -1, 5, PRISM)
        g.fill(xa, 0, -4, xb, 0, 4, FLOOR_LIGHT)
        g.fill(xa, 0, -1, xb, 0, 1, GUIDE)
        # Carve wide dry portal through the aquarium drum & terraces on East & West!
        g.fill(min(side * 20, side * 36), 1, -3, max(side * 20, side * 36), 7, 3, AIR)
        g.fill(min(side * 20, side * 36), 0, -3, max(side * 20, side * 36), 0, 3, FLOOR_LIGHT)

        # Elevated water-carrying aqueduct channel (y=15..19, z=-3..+3) supported by rhythmic piers & arches
        g.fill(xa, 15, -3, xb, 16, 3, CERAMIC)
        g.fill(xa, 17, -3, xb, 18, -3, CER_PANEL)
        g.fill(xa, 17, 3, xb, 18, 3, CER_PANEL)
        g.fill(xa, 17, -2, xb, 18, 2, WATER)
        g.fill(xa, 16, -2, xb, 16, 2, PRISM)
        g.fill(xa, 15, -3, xb, 15, -3, LIGHT_CYN)
        g.fill(xa, 15, 3, xb, 15, 3, LIGHT_CYN)
        # Arched support piers every 8 blocks along the aqueduct
        for px in range(xa + 4, xb - 2, 8):
            for sz in (-4, 4):
                g.fill(px - 1, -4, sz - 1, px + 1, 15, sz + 1, CER_PILLAR)
                g.set(px, 16, sz, OX_PILLAR)
            # Transverse truss rib under aqueduct
            g.fill(px, 14, -4, px, 14, 4, OX_TRUSS)
            # Parabolic arch between consecutive piers
            if px + 8 <= xb - 2:
                for sz in (-4, 4):
                    draw_parabolic_arch(g, px, sz, px + 8, sz, y_base=6, y_peak=14, thickness=1, mat=CERAMIC, accent=OX_TRUSS)

        # Circular Tidal Gauge Pavilion at outer end of each viaduct (cx=±53, cz=0)
        pcx = side * 53
        g.cylinder(pcx, -4, 0, -1, 11.5, 0.0, DARK_PRISM)
        g.cylinder(pcx, 0, 0, 0, 11.0, 0.0, FLOOR_LIGHT)
        g.cylinder(pcx, 0, 0, 0, 11.2, 9.8, CERAMIC)
        g.cylinder(pcx, 1, 0, 12, 10.5, 0.0, AIR)
        # Open colonnade pillars + oxidized-copper ribbed dome (y=12..25)
        for k in range(8):
            ang = k * math.pi / 4.0 + math.pi / 8.0
            cxp = int(round(pcx + math.cos(ang) * 9.8))
            czp = int(round(math.sin(ang) * 9.8))
            g.fill(cxp, 1, czp, cxp, 12, czp, CER_PILLAR)
        g.cylinder(pcx, 12, 0, 13, 10.8, 8.2, CERAMIC)
        for dy in range(0, 12):
            rr = 10.2 * math.cos((dy / 11.0) * math.pi * 0.48)
            mat_d = OX_PILLAR if dy % 2 == 0 else GLASS_CYN
            g.cylinder(pcx, 14 + dy, 0, 14 + dy, rr, max(0.0, rr - 1.3), mat_d)
        g.set(pcx, 26, 0, LANTERN)
        g.set(pcx, 27, 0, LIGHT_CYN)

    # 8. Sleek South Hydrofoil Research Pier & Museum Foyer (z=+22..+62)
    # South museum foyer pavilion bridging the terrace to the pier (x=-18..+18, z=+23..+35, y=0..11)
    g.fill(-18, -4, 23, 18, -1, 35, PRISM)
    g.fill(-18, 0, 23, 18, 0, 35, FLOOR_LIGHT)
    g.fill(-18, 1, 23, 18, 11, 35, CERAMIC)
    g.fill(-16, 1, 24, 16, 9, 33, AIR)
    # Wide glass curtain walls & vaulted glazed atrium roof on South Foyer
    g.fill(-18, 2, 26, -18, 8, 32, GLASS_CYN)
    g.fill(18, 2, 26, 18, 8, 32, GLASS_CYN)
    g.fill(-15, 11, 25, 15, 11, 33, AIR)
    for x in range(-16, 17):
        arch_y = 11 + int(round(4.0 * math.cos((x / 16.0) * math.pi * 0.5)))
        g.fill(x, arch_y, 24, x, arch_y, 34, SKYLIGHT if abs(x) % 4 != 0 else OX_PILLAR)
    for z_rib in (24, 29, 34):
        draw_parabolic_arch(g, -18, z_rib, 18, z_rib, y_base=11, y_peak=16, thickness=1, mat=OX_PILLAR, accent=LIGHT_CYN)
    # Carve wide portals into Oceanarium Drum (North) and onto Hydrofoil Pier (South)
    g.fill(-5, 1, 19, 5, 8, 26, AIR)
    g.fill(-5, 0, 19, 5, 0, 26, FLOOR_LIGHT)
    g.fill(-5, 1, 32, 5, 8, 37, AIR)
    g.fill(-5, 0, 32, 5, 0, 37, FLOOR_LIGHT)

    # Sleek Hydrofoil Research Pier extending gracefully over the turquoise basin (z=+35..+62)
    for z in range(35, 63):
        # Swept prow taper near tip z=56..62
        hw = 10 if z <= 54 else max(3, 10 - (z - 54))
        g.fill(-hw, -2, z, hw, -1, z, PRISM)
        g.fill(-hw, 0, z, hw, 0, z, FLOOR_LIGHT)
        g.set(-hw, 0, z, CERAMIC)
        g.set(hw, 0, z, CERAMIC)
        # Glass-floored water viewing cutouts flanking the central dry runway (solid glass = walkable!)
        if 38 <= z <= 53:
            g.fill(-6, -1, z, -4, -1, z, WATER)
            g.fill(4, -1, z, 6, -1, z, WATER)
            g.fill(-6, 0, z, -4, 0, z, GLASS_CYN)
            g.fill(4, 0, z, 6, 0, z, GLASS_CYN)
    g.fill(-1, 0, 24, 1, 0, 60, GUIDE)

    # Sculptural Oxidized-Copper & Ceramic Parabolic Canopy Arches spanning the South Pier!
    for z_arch, y_pk in ((38, 15), (46, 14), (54, 12)):
        draw_parabolic_arch(g, -11, z_arch, 11, z_arch, y_base=0, y_peak=y_pk, thickness=1, mat=OX_PILLAR, accent=LIGHT_CYN)
        g.set(-11, 1, z_arch, EMBLEM)
        g.set(11, 1, z_arch, EMBLEM)
    # Sleek docked Hydrofoil Research Vessel cradles flanking the pier (z=42..52)
    for side in (-1, 1):
        hx = side * 14
        g.fill(hx - 2, -1, 41, hx + 2, 0, 51, CERAMIC)
        g.fill(hx - 1, 1, 43, hx + 1, 2, 49, GLASS_CYN)
        g.set(hx, 1, 52, fdir("shuttle_nose", "south"))
        g.set(hx, 1, 42, fdir("thruster_nozzle", "north"))
        # Connecting gangplank to pier
        gx0, gx1 = min(side * 10, side * 12), max(side * 10, side * 12)
        g.fill(gx0, 0, 45, gx1, 0, 47, FLOOR_LIGHT)

    # 9. North Marine Specimen & ASU Distillation Wing (x=-24..+24, z=-54..-26, y=0..14)
    g.fill(-24, -4, -54, 24, -1, -25, DARK_PRISM)
    g.fill(-24, 0, -54, 24, 0, -25, FLOOR_LIGHT)
    g.fill(-24, 1, -54, 24, 13, -25, CERAMIC)
    g.fill(-22, 1, -52, 22, 11, -27, AIR)
    # Wide dry axial entrance from Oceanarium Drum into North Lab
    g.fill(-5, 1, -28, 5, 8, -20, AIR)
    g.fill(-5, 0, -28, 5, 0, -20, FLOOR_LIGHT)
    # Large aquatic bay windows & vaulted oxidized-copper glass barrel roof on North Wing!
    g.fill(-18, 2, -54, 18, 9, -54, GLASS_CYN)
    g.fill(-24, 2, -50, -24, 9, -30, GLASS_CYN)
    g.fill(24, 2, -50, 24, 9, -30, GLASS_CYN)
    g.fill(-21, 13, -51, 21, 13, -28, AIR)
    for x in range(-22, 23):
        arch_y = 13 + int(round(6.0 * math.cos((x / 22.0) * math.pi * 0.5)))
        g.fill(x, arch_y, -53, x, arch_y, -26, SKYLIGHT if abs(x) % 5 != 0 else OX_PILLAR)
    for z_rib in (-53, -44, -35, -26):
        draw_parabolic_arch(g, -24, z_rib, 24, z_rib, y_base=13, y_peak=20, thickness=1, mat=OX_PILLAR, accent=LIGHT_CYN)
    # Twin tall ASU Brine/Water Distillation Glass Columns rising dramatically from North Wing roof (y=13..35)
    for side in (-1, 1):
        dcx = side * 14
        g.cylinder(dcx, 13, -42, 32, 4.2, 2.4, GLASS_CYN)
        g.cylinder(dcx, 14, -42, 31, 2.2, 0.0, WATER)
        g.cylinder(dcx, 14, -42, 31, 0.9, 0.0, LANTERN)
        for yr in (15, 20, 25, 30, 32):
            g.cylinder(dcx, yr, -42, yr, 4.8, 3.0, OX_PILLAR)
        g.cone(dcx, 33, -42, 36, 4.2, 0.8, CERAMIC)
        g.set(dcx, 37, -42, LIGHT_CYN)

    # 10. Interior Furnishing (Museum Foyer + North Marine Labs + Oceanarium Displays)
    for x in range(-3, 4):
        g.set(x, 1, 30, fdir("reception_counter", "south"))
    g.set(-9, 1, 29, fdir("specimen_tank", "south"))
    g.set(9, 1, 29, fdir("specimen_tank", "south"))
    g.set(0, 1, 26, fdir("hologram_globe", "south"))
    # Furnish North Marine Specimen & ASU Distillation Labs
    furnish_standard_lab_cluster(g, -22, 1, -52, -3, -32, facing_in="south")
    furnish_standard_lab_cluster(g, 3, 1, -52, 22, -32, facing_in="south")
    for x in (-14, -8, 8, 14):
        g.set(x, 1, -38, fdir("bio_incubator_dome", "south"))
        g.set(x, 1, -44, fdir("specimen_tank", "south"))
    for x in (-4, 4):
        g.set(x, 1, -46, fdir("gas_cylinder_rack", "south"))
    # Promenade aquarium seating & specimen tanks
    for ang_deg in (30, 60, 120, 150, 210, 240, 300, 330):
        ang = math.radians(ang_deg)
        sx = int(round(math.cos(ang) * 18.0))
        sz = int(round(math.sin(ang) * 18.0))
        g.set(sx, 1, sz, fdir("bench_museum" if ang_deg % 60 == 0 else "specimen_tank", "south"))

    # 11. Place 20 Open-Front Chest Bays (all 100% dry-floor BFS reachable!)
    # South Ceramic Museum Foyer (6 chests)
    place_open_chest_bay(g, -14, 1, 26, 3, 0, FLOOR_LIGHT, CERAMIC, EMBLEM)
    place_open_chest_bay(g, -14, 1, 31, 3, 0, FLOOR_LIGHT, CERAMIC, EMBLEM)
    place_open_chest_bay(g, 14, 1, 26, 2, 0, FLOOR_LIGHT, CERAMIC, EMBLEM)
    place_open_chest_bay(g, 14, 1, 31, 2, 0, FLOOR_LIGHT, CERAMIC, EMBLEM)
    place_open_chest_bay(g, -8, 1, 50, 3, 0, FLOOR_LIGHT, PRISM, EMBLEM)
    place_open_chest_bay(g, 8, 1, 50, 2, 0, FLOOR_LIGHT, PRISM, EMBLEM)

    # Oceanarium Ring Promenade (2 chests)
    place_open_chest_bay(g, -13, 1, 13, 1, 0, FLOOR_LIGHT, PRISM, EMBLEM)
    place_open_chest_bay(g, 13, 1, 13, 1, 0, FLOOR_LIGHT, PRISM, EMBLEM)

    # North Marine Specimen & ASU Distillation Labs (6 chests)
    place_open_chest_bay(g, -20, 1, -30, 3, 1, FLOOR_LIGHT, CERAMIC, EMBLEM)
    place_open_chest_bay(g, -20, 1, -39, 3, 1, FLOOR_LIGHT, CERAMIC, EMBLEM)
    place_open_chest_bay(g, -20, 1, -48, 3, 2, FLOOR_LIGHT, PRISM, EMBLEM)
    place_open_chest_bay(g, 20, 1, -30, 2, 1, FLOOR_LIGHT, CERAMIC, EMBLEM)
    place_open_chest_bay(g, 20, 1, -39, 2, 1, FLOOR_LIGHT, CERAMIC, EMBLEM)
    place_open_chest_bay(g, 20, 1, -48, 2, 2, FLOOR_LIGHT, PRISM, EMBLEM)

    # East & West Tidal Gauge Pavilions (6 chests)
    place_open_chest_bay(g, -53, 1, -7, 1, 1, FLOOR_LIGHT, CERAMIC, EMBLEM)
    place_open_chest_bay(g, -53, 1, 7, 0, 1, FLOOR_LIGHT, CERAMIC, EMBLEM)
    place_open_chest_bay(g, -60, 1, 0, 3, 2, FLOOR_LIGHT, PRISM, EMBLEM)
    place_open_chest_bay(g, 53, 1, -7, 1, 1, FLOOR_LIGHT, CERAMIC, EMBLEM)
    place_open_chest_bay(g, 53, 1, 7, 0, 1, FLOOR_LIGHT, CERAMIC, EMBLEM)
    place_open_chest_bay(g, 60, 1, 0, 2, 2, FLOOR_LIGHT, PRISM, EMBLEM)

    clear_boxes = [
        (-64, 1, -64, 64, 67, 64),
    ]
    clear_cylinders = [
        (0, 0, 0, 66, 62.0),
    ]

    return verify_and_export_institute(
        g,
        el_id="hydro",
        title_zh="UEG [水相] 潮汐水文穹顶分研院 (Hydro Tidal Oceanarium)",
        entrance_pos=(0, 1, 58),
        clear_boxes=clear_boxes,
        clear_cylinders=clear_cylinders,
        aerial_cam=(110, 78, 120),
        front_cam=(12, 26, 142),
        cutaway_cam=(78, 56, 86),
        look_at=(0, 16, 2),
        front_target=(0, 20, 0),
        cutaway_target=(0, 3, 0),
        cutaway_y=12,
        floorplan_y=1,
        sky_top=(14, 42, 78),
        sky_bot=(58, 126, 168),
    )


# =============================================================================
# 3. CRYO — UEG [冰相] 极地六角冰晶棱镜分研院 (Cryo Hexagonal Prism Spire)
# =============================================================================

def build_cryo() -> Tuple[pathlib.Path, pathlib.Path, int]:
    g = VoxelGrid(-66, -6, -66, 66, 68, 66)

    CERAMIC = ueg("ceramic_wall")
    CER_PANEL = ueg("ceramic_panel")
    CER_PILLAR = adir("ceramic_fluted_pillar", "y")
    TITAN_RIB = adir("titanium_ribbed", "y")
    FLOOR_LIGHT = ueg("floor_tile_light")
    LIGHT_CYN = ueg("light_strip_cyan")
    NEON_Y = adir("neon_tube", "y")
    GUIDE = ueg("floor_guide_light")
    BLUE_ICE = "minecraft:blue_ice"
    PACKED_ICE = "minecraft:packed_ice"
    SNOW = "minecraft:snow_block"
    GLASS_LB = "minecraft:light_blue_stained_glass"
    GLASS_WHT = "minecraft:white_stained_glass"
    LANTERN = "minecraft:sea_lantern"
    EMBLEM = emblem("cryo")

    # 1. Broad Hexagonal Glacier Terrace Plinth (r=48, y=-6..0)
    for y in range(-6, 1):
        r_hex = 50.0 if y <= -3 else (47.0 if y <= -1 else 45.0)
        mat_p = PACKED_ICE if y <= -2 else (BLUE_ICE if y == -1 else SNOW)
        draw_hex_prism(g, 0, y, 0, y, r_hex, r_hex, mat_p, CERAMIC, floor_mat=mat_p)

    # Crisp 6-fold snowflake inlaid floor lines on y=0 (solid walkable!)
    for k in range(6):
        ang = math.radians(k * 60.0)
        for rr in range(4, 44):
            fx = int(round(math.cos(ang) * rr))
            fz = int(round(math.sin(ang) * rr))
            g.set(fx, 0, fz, BLUE_ICE)
            if rr % 4 == 0:
                g.set(fx, 0, fz, GUIDE)

    # 2. Nested Crystalline Hexagonal Stepped Prism Citadel (NO round domes!)
    # Tier 1: Main Hexagonal Prism Hall (r=30, y=0..16)
    draw_hex_prism(
        g, 0, 0, 0, 16,
        radius=30.0, wall_thick=2.4,
        wall_mat=CERAMIC, corner_mat=CER_PILLAR,
        floor_mat=FLOOR_LIGHT, roof_mat=CER_PANEL,
        glass_mat=GLASS_LB,
    )
    # Tier 2: Mid Hexagonal Crystal Prism (r=21, y=16..31)
    draw_hex_prism(
        g, 0, 16, 0, 31,
        radius=21.0, wall_thick=2.2,
        wall_mat=BLUE_ICE, corner_mat=TITAN_RIB,
        floor_mat=None, roof_mat=CERAMIC,
        glass_mat=GLASS_WHT,
    )
    # Open central vertical skylight well through Tier 1 roof into Tier 2 & 3!
    draw_hex_prism(g, 0, 15, 0, 17, radius=18.5, wall_thick=0.0, wall_mat=AIR, corner_mat=AIR, floor_mat=AIR, roof_mat=AIR)
    # Tier 3: High Cryostat Prism Chamber (r=13.5, y=31..46)
    draw_hex_prism(
        g, 0, 31, 0, 46,
        radius=13.5, wall_thick=2.0,
        wall_mat=CERAMIC, corner_mat=BLUE_ICE,
        floor_mat=None, roof_mat=BLUE_ICE,
        glass_mat=GLASS_LB,
    )
    draw_hex_prism(g, 0, 30, 0, 32, radius=11.0, wall_thick=0.0, wall_mat=AIR, corner_mat=AIR, floor_mat=AIR, roof_mat=AIR)
    # Tier 4: Towering Razor-Sharp Needle-Like Polar Cryostat Spire (y=46..67!)
    draw_hex_prism(
        g, 0, 46, 0, 54,
        radius=7.8, wall_thick=1.6,
        wall_mat=BLUE_ICE, corner_mat=CERAMIC,
        floor_mat=None, roof_mat=BLUE_ICE,
        glass_mat=GLASS_WHT,
    )
    draw_hex_prism(
        g, 0, 54, 0, 61,
        radius=4.2, wall_thick=1.4,
        wall_mat=GLASS_LB, corner_mat=CERAMIC,
        floor_mat=None, roof_mat=LIGHT_CYN,
        glass_mat=GLASS_WHT,
    )
    # Sharp crystalline needle apex (y=61..67)
    g.fill(-1, 61, -1, 1, 63, 1, BLUE_ICE)
    g.fill(0, 62, 0, 0, 67, 0, NEON_Y)
    g.set(0, 64, 0, LIGHT_CYN)

    # Crystalline hexagonal frost halo crowns encircling the exposed upper spire (y=43, y=51, y=58)
    draw_hex_prism(g, 0, 43, 0, 44, radius=16.5, wall_thick=1.4, wall_mat=GLASS_LB, corner_mat=LIGHT_CYN)
    draw_hex_prism(g, 0, 51, 0, 52, radius=11.8, wall_thick=1.3, wall_mat=BLUE_ICE, corner_mat=LIGHT_CYN)
    draw_hex_prism(g, 0, 58, 0, 59, radius=7.5, wall_thick=1.1, wall_mat=GLASS_WHT, corner_mat=LIGHT_CYN)

    # Glowing vertical neon frost spines along the 6 hex corners of Tiers 1..3
    for k in range(6):
        ang = math.radians(k * 60.0)
        for r_c, y0, y1 in ((34.0, 1, 16), (24.0, 16, 31), (15.4, 31, 46)):
            vx = int(round(math.cos(ang) * r_c))
            vz = int(round(math.sin(ang) * r_c))
            g.fill(vx, y0, vz, vx, y1, vz, NEON_Y)

    # 3. Six Radially Projecting Jagged Frost-Glass & White-Ceramic Buttress Fins (True 6-fold Glacier Crown!)
    # Stepped crystalline fins leave the tall central hexagonal prism spire soaring dramatically above!
    for k in range(6):
        ang = math.radians(k * 60.0)
        ca, sa = math.cos(ang), math.sin(ang)
        # Inner soaring frost-glass sail buttress (r=20..42, y=14..36 — exposes Tier 3 & Spire!)
        _draw_radial_fin(
            g, 0, 0, ang,
            r_start=20.0, r_end=42.0,
            y_bot=14, y_inner_top=36, y_outer_top=22,
            half_thick=1.5,
            spine_mat=CERAMIC,
            body_mat=GLASS_LB,
            trim_mat=BLUE_ICE,
            glow_mat=LIGHT_CYN,
        )
        # Mid crystalline vertical glacier shard tooth rising at r=38 (creates jagged ice-crystal silhouette!)
        sx, sz = int(round(ca * 38.0)), int(round(sa * 38.0))
        g.fill(sx - 1, 16, sz - 1, sx + 1, 29, sz + 1, CERAMIC)
        g.fill(sx, 28, sz, sx, 34, sz, BLUE_ICE)
        g.set(sx, 35, sz, NEON_Y)
        # Outer razor-edged glacier buttress blade (r=32..58, y=0..18)
        _draw_radial_fin(
            g, 0, 0, ang,
            r_start=31.0, r_end=58.0,
            y_bot=0, y_inner_top=20, y_outer_top=6,
            half_thick=2.0,
            spine_mat=BLUE_ICE,
            body_mat=CERAMIC,
            trim_mat=PACKED_ICE,
            glow_mat=LIGHT_CYN,
        )
        # Outer radial crystalline obelisk pylon at r=56
        ox = int(round(ca * 56.0))
        oz = int(round(sa * 56.0))
        g.fill(ox - 2, -5, oz - 2, ox + 2, 0, oz + 2, PACKED_ICE)
        g.fill(ox - 1, 1, oz - 1, ox + 1, 15, oz + 1, CERAMIC)
        g.fill(ox, 16, oz, ox, 23, oz, BLUE_ICE)
        g.set(ox, 24, oz, NEON_Y)
        g.set(ox, 5, oz, EMBLEM)

    # 4. Radial ASU Cryogenic Distillation Wing (North) & Sub-Zero Specimen Freezer Hex-Pods (E/W)
    # North ASU Cryo-Distillation Hex-Wing (cx=0, cz=-42, r=14, y=0..15)
    draw_hex_prism(
        g, 0, 0, -42, 15,
        radius=14.0, wall_thick=2.0,
        wall_mat=CERAMIC, corner_mat=TITAN_RIB,
        floor_mat=FLOOR_LIGHT, roof_mat=CER_PANEL,
        glass_mat=GLASS_LB,
    )
    g.fill(-16, -5, -56, 16, -1, -28, PACKED_ICE)
    # Twin tall liquid-nitrogen distillation columns rising from North hex wing roof (y=15..32)
    for side in (-1, 1):
        dx_c = side * 6
        draw_hex_prism(g, dx_c, 15, -43, 30, radius=3.4, wall_thick=1.2, wall_mat=GLASS_WHT, corner_mat=BLUE_ICE, roof_mat=CERAMIC)
        g.fill(dx_c, 16, -43, dx_c, 29, -43, NEON_Y)
        g.set(dx_c, 31, -43, LIGHT_CYN)
    # Connect North wing to central hex atrium
    g.fill(-5, 0, -34, 5, 0, -24, FLOOR_LIGHT)
    g.fill(-5, 1, -34, 5, 8, -24, AIR)
    g.fill(-6, 9, -34, 6, 10, -24, CERAMIC)
    for z in (-31, -27):
        g.fill(-6, 1, z, -6, 8, z, CER_PILLAR)
        g.fill(6, 1, z, 6, 8, z, CER_PILLAR)

    # West & East Sub-Zero Freezer Vault Hex-Pods (cx=±38, cz=-14 and cx=±36, cz=+18)
    for side in (-1, 1):
        for pod_z, pod_r in ((-14, 10.5), (18, 10.5)):
            pcx = side * 37
            g.fill(pcx - 12, -5, pod_z - 12, pcx + 12, -1, pod_z + 12, PACKED_ICE)
            draw_hex_prism(
                g, pcx, 0, pod_z, 12,
                radius=pod_r, wall_thick=1.8,
                wall_mat=CERAMIC, corner_mat=BLUE_ICE,
                floor_mat=FLOOR_LIGHT, roof_mat=PACKED_ICE,
                glass_mat=GLASS_WHT,
            )
            # Sharp faceted crystalline pyramid spire cap on each hex pod (y=12..24)
            draw_hex_prism(g, pcx, 12, pod_z, 16, radius=7.5, wall_thick=1.5, wall_mat=CERAMIC, corner_mat=BLUE_ICE, roof_mat=GLASS_LB)
            draw_hex_prism(g, pcx, 16, pod_z, 20, radius=4.2, wall_thick=1.3, wall_mat=BLUE_ICE, corner_mat=CERAMIC, roof_mat=LIGHT_CYN)
            g.fill(pcx, 20, pod_z, pcx, 24, pod_z, NEON_Y)
            # Carve clean dry corridor linking pod into central hex atrium!
            x_near = side * 22
            x_far = side * 32
            xa, xb = min(x_near, x_far), max(x_near, x_far)
            g.fill(xa, 0, pod_z - 3, xb, 0, pod_z + 3, FLOOR_LIGHT)
            g.fill(xa, 1, pod_z - 3, xb, 6, pod_z + 3, AIR)
            g.fill(xa, 7, pod_z - 4, xb, 8, pod_z + 4, CERAMIC)
            g.fill(xa, 1, pod_z - 4, xb, 6, pod_z - 4, GLASS_LB)
            g.fill(xa, 1, pod_z + 4, xb, 6, pod_z + 4, GLASS_LB)

    # 5. Grand South Crystalline Entrance Portal & Faceted Approach Causeway (z=+28..+60)
    g.fill(-12, -5, 28, 12, -1, 60, PACKED_ICE)
    g.fill(-10, 0, 28, 10, 0, 60, FLOOR_LIGHT)
    g.fill(-2, 0, 8, 2, 0, 58, GUIDE)
    # Carve wide monumental South doorway into Main Hexagonal Hall (z=26..34)
    g.fill(-6, 1, 25, 6, 10, 35, AIR)
    g.fill(-6, 0, 25, 6, 0, 35, FLOOR_LIGHT)
    # Faceted angular ice-prism portal gable (z=32..36, y=0..24)
    for dy in range(0, 14):
        span_x = 12 - int(dy * 0.75)
        if span_x < 1:
            break
        g.fill(-span_x - 2, 10 + dy, 32, -span_x, 10 + dy, 36, BLUE_ICE if dy % 2 == 0 else CERAMIC)
        g.fill(span_x, 10 + dy, 32, span_x + 2, 10 + dy, 36, BLUE_ICE if dy % 2 == 0 else CERAMIC)
        if dy == 13:
            g.fill(-2, 24, 33, 2, 26, 35, LIGHT_CYN)
    for side in (-1, 1):
        g.fill(side * 10, 1, 32, side * 13, 12, 36, CERAMIC)
        g.set(side * 10, 6, 36, EMBLEM)
        for z in (40, 48, 56):
            g.set(side * 8, 1, z, BLUE_ICE)
            g.set(side * 8, 2, z, fdir("beacon_bollard", "south"))
            g.set(side * 10, 1, z, fdir("banner_stand", "south"))

    # 6. Interior: 6-Fold Snowflake Atrium + Suspended Double-Cone Crystal Prism Chandelier + Upper Balcony
    # Re-inlay 6-fold floor pattern inside main hall (solid walkable!)
    for k in range(6):
        ang = math.radians(k * 60.0)
        for rr in range(5, 28):
            fx = int(round(math.cos(ang) * rr))
            fz = int(round(math.sin(ang) * rr))
            g.set(fx, 0, fz, BLUE_ICE if rr % 3 != 0 else GUIDE)
    # 6 Tall interior hexagonal atrium columns (r=14)
    for k in range(6):
        ang = math.radians(k * 60.0 + 30.0)
        px = int(round(math.cos(ang) * 14.0))
        pz = int(round(math.sin(ang) * 14.0))
        g.fill(px, 1, pz, px, 28, pz, CER_PILLAR)
        g.set(px, 6, pz, EMBLEM)
        g.set(px, 12, pz, LIGHT_CYN)
        g.set(px, 20, pz, LIGHT_CYN)

    # Central @core Sanctum Altar at (0, 0, 0) -> @core at (0, 1, 0)
    place_sanctum_core_altar(g, 0, 0, 0, "cryo", ring_mat=CERAMIC, accent_mat=BLUE_ICE, light_mat=LANTERN)

    # Dramatic Suspended Double-Cone Crystal Prism Chandelier floating above @core (y=9..31 — visible in cutaway!)
    # Lower inverted hex-pyramid (y=9..20) + upper hex-pyramid (y=20..31)
    for dy in range(0, 12):
        r_ch = 0.8 + dy * 0.68
        mat_ch = GLASS_LB if dy % 2 == 0 else GLASS_WHT
        draw_hex_prism(g, 0, 9 + dy, 0, 9 + dy, r_ch, 1.4, mat_ch, BLUE_ICE)
        if dy in (3, 7, 11):
            draw_hex_prism(g, 0, 9 + dy, 0, 9 + dy, r_ch * 0.55, 1.0, LANTERN, LIGHT_CYN)
    for dy in range(1, 12):
        r_ch = 8.3 - dy * 0.68
        if r_ch < 0.8:
            break
        mat_ch = GLASS_WHT if dy % 2 == 0 else BLUE_ICE
        draw_hex_prism(g, 0, 20 + dy, 0, 20 + dy, r_ch, 1.4, mat_ch, LIGHT_CYN)
    # Glowing vertical cryostat tether cable up to spire ceiling
    g.fill(0, 31, 0, 0, 56, 0, NEON_Y)

    # Upper Hexagonal Observation Balcony at y=9 (r=20..26) reached by clean East & West staircases
    draw_hex_prism(g, 0, 9, 0, 9, radius=27.0, wall_thick=6.0, wall_mat=FLOOR_LIGHT, corner_mat=BLUE_ICE)
    draw_hex_prism(g, 0, 10, 0, 14, radius=26.5, wall_thick=5.5, wall_mat=AIR, corner_mat=AIR)
    # Clean 1:1 staircases climbing from y=0 to y=9 on West & East sides
    draw_stair_flight(g, -23, 1, 4, 0, -1, 9, 1, FLOOR_LIGHT, CERAMIC, rail_mat=BLUE_ICE)
    draw_stair_flight(g, 23, 1, 4, 0, -1, 9, 1, FLOOR_LIGHT, CERAMIC, rail_mat=BLUE_ICE)
    # Solid balcony landing pads at top of stairs (z=-5..-9, y=9)
    g.fill(-25, 9, -9, -21, 9, -5, FLOOR_LIGHT)
    g.fill(-25, 10, -9, -21, 14, -5, AIR)
    g.fill(21, 9, -9, 25, 9, -5, FLOOR_LIGHT)
    g.fill(21, 10, -9, 25, 14, -5, AIR)

    # 7. Interior Furnishing (Snowflake Atrium + North ASU Distillation Lab + Sub-Zero Freezer Pods)
    # South reception & crystal exhibits inside atrium
    for x in range(-3, 4):
        g.set(x, 1, 22, fdir("reception_counter", "south"))
    g.set(-9, 1, 19, fdir("crystal_cluster_display", "south"))
    g.set(9, 1, 19, fdir("crystal_cluster_display", "south"))
    g.set(0, 1, 16, fdir("star_map_table", "south"))
    # North ASU Cryo-Distillation Lab
    furnish_standard_lab_cluster(g, -10, 1, -52, 10, -36, facing_in="south")
    for x in (-6, 0, 6):
        g.set(x, 1, -44, fdir("quantum_core_cabinet", "south"))
        g.set(x, 1, -48, fdir("gas_cylinder_rack", "south"))
    # Sub-zero specimen freezer vaults & cryo-pods inside the 4 E/W hex pods
    for side in (-1, 1):
        pcx = side * 37
        # North-flank pods (z=-14): Cryo sleep pods & -80C sample freezers
        for dx in (-4, 0, 4):
            g.set(pcx + dx, 1, -20, fdir("cryo_pod_lower", "south"))
            g.set(pcx + dx, 2, -20, fdir("cryo_pod_upper", "south"))
            g.set(pcx + dx, 1, -8, fdir("sample_freezer_unit", "north"))
        # South-flank pods (z=+18): Crystal specimen museum vaults
        for dx in (-4, 0, 4):
            g.set(pcx + dx, 1, 12, fdir("bookshelf_specimens", "south"))
            g.set(pcx + dx, 1, 24, fdir("crystal_cluster_display", "north"))

    # 8. Place 20 Open-Front Chest Bays (all 100% BFS reachable, including upper balcony!)
    # Main Snowflake Atrium Museum Bays (6 chests)
    place_open_chest_bay(g, -16, 1, 25, 0, 0, FLOOR_LIGHT, BLUE_ICE, EMBLEM)
    place_open_chest_bay(g, -10, 1, 25, 0, 0, FLOOR_LIGHT, BLUE_ICE, EMBLEM)
    place_open_chest_bay(g, 10, 1, 25, 0, 0, FLOOR_LIGHT, BLUE_ICE, EMBLEM)
    place_open_chest_bay(g, 16, 1, 25, 0, 0, FLOOR_LIGHT, BLUE_ICE, EMBLEM)
    place_open_chest_bay(g, -14, 1, -24, 1, 0, FLOOR_LIGHT, CERAMIC, EMBLEM)
    place_open_chest_bay(g, 14, 1, -24, 1, 0, FLOOR_LIGHT, CERAMIC, EMBLEM)

    # Upper Hexagonal Balcony Overlook (2 chests)
    place_open_chest_bay(g, -23, 10, -10, 1, 2, FLOOR_LIGHT, BLUE_ICE, EMBLEM)
    place_open_chest_bay(g, 23, 10, -10, 1, 2, FLOOR_LIGHT, BLUE_ICE, EMBLEM)

    # North ASU Cryogenic Distillation Wing (4 chests)
    place_open_chest_bay(g, -10, 1, -38, 3, 1, FLOOR_LIGHT, CERAMIC, EMBLEM)
    place_open_chest_bay(g, -10, 1, -46, 3, 2, FLOOR_LIGHT, BLUE_ICE, EMBLEM)
    place_open_chest_bay(g, 10, 1, -38, 2, 1, FLOOR_LIGHT, CERAMIC, EMBLEM)
    place_open_chest_bay(g, 10, 1, -46, 2, 2, FLOOR_LIGHT, BLUE_ICE, EMBLEM)

    # 4 Sub-Zero Hex-Pods (2 chests each = 8 chests)
    place_open_chest_bay(g, -43, 1, -14, 3, 1, FLOOR_LIGHT, BLUE_ICE, EMBLEM)
    place_open_chest_bay(g, -37, 1, -18, 1, 1, FLOOR_LIGHT, CERAMIC, EMBLEM)
    place_open_chest_bay(g, 43, 1, -14, 2, 1, FLOOR_LIGHT, BLUE_ICE, EMBLEM)
    place_open_chest_bay(g, 37, 1, -18, 1, 1, FLOOR_LIGHT, CERAMIC, EMBLEM)
    place_open_chest_bay(g, -43, 1, 18, 3, 0, FLOOR_LIGHT, BLUE_ICE, EMBLEM)
    place_open_chest_bay(g, -37, 1, 22, 0, 0, FLOOR_LIGHT, CERAMIC, EMBLEM)
    place_open_chest_bay(g, 43, 1, 18, 2, 0, FLOOR_LIGHT, BLUE_ICE, EMBLEM)
    place_open_chest_bay(g, 37, 1, 22, 0, 0, FLOOR_LIGHT, CERAMIC, EMBLEM)

    clear_boxes = [
        (-64, 1, -64, 64, 67, 64),
    ]
    clear_cylinders = [
        (0, 1, 0, 67, 62.0),
    ]

    return verify_and_export_institute(
        g,
        el_id="cryo",
        title_zh="UEG [冰相] 极地六角冰晶棱镜分研院 (Cryo Hexagonal Prism Spire)",
        entrance_pos=(0, 1, 56),
        clear_boxes=clear_boxes,
        clear_cylinders=clear_cylinders,
        aerial_cam=(108, 82, 118),
        front_cam=(12, 30, 140),
        cutaway_cam=(76, 56, 86),
        look_at=(0, 22, 0),
        front_target=(0, 26, 0),
        cutaway_target=(0, 5, 0),
        cutaway_y=14,
        floorplan_y=1,
        sky_top=(10, 24, 48),
        sky_bot=(34, 88, 128),
    )


# =============================================================================
# 4. ELECTRO — UEG [雷相] 双子特斯拉脉冲阵列分研院 (Electro Twin-Tesla Array Station)
# =============================================================================

def _draw_tesla_coil_pylon(
    g: VoxelGrid,
    cx: int,
    cz: int,
    base_half: int,
    base_h: int,
    coil_top_y: int,
    coil_r_bot: float,
    coil_r_top: float,
    toroid_major_r: float,
    toroid_minor_r: float,
    rod_top_y: int,
    hollow_base: bool = False,
) -> None:
    """Build a monumental copper-wound Tesla Coil Pylon with glowing plasma toroid crown & lightning rods."""
    TITAN = ueg("titanium_plating")
    TITAN_RIB = adir("titanium_ribbed", "y")
    COPPER = ueg("copper_cladding")
    COPPER_RAW = "minecraft:copper_block"
    OX_PILLAR = adir("oxidized_copper_pillar", "y")
    OX_TRUSS = ueg("oxidized_truss")
    PLASMA = adir("plasma_pylon_core", "y")
    LIGHT_CYN = ueg("light_strip_cyan")
    LIGHT_AMB = ueg("light_strip_amber")
    HAZARD = ueg("hazard_stripe")
    GLASS_MAG = "minecraft:magenta_stained_glass"
    GLASS_PUR = "minecraft:purple_stained_glass"
    ROD = "minecraft:lightning_rod"
    EMBLEM = emblem("electro")

    # Stepped brutalist transformer plinth
    g.fill(cx - base_half - 1, -6, cz - base_half - 1, cx + base_half + 1, 0, cz + base_half + 1, TITAN)
    g.fill(cx - base_half, 1, cz - base_half, cx + base_half, base_h, cz + base_half, TITAN)
    # Hazard stripe collar & oxidized corner buttresses
    for sx in (-1, 1):
        for sz in (-1, 1):
            bx = cx + sx * base_half
            bz = cz + sz * base_half
            g.fill(bx - 1, 1, bz - 1, bx + 1, base_h + 2, bz + 1, TITAN_RIB)
            g.set(bx, base_h + 3, bz, LIGHT_CYN)
            # Diagonal copper grounding fins
            for step in range(4):
                g.fill(
                    bx + sx * step, 1, bz + sz * step,
                    bx + sx * step, max(2, base_h - step * 2), bz + sz * step,
                    OX_PILLAR if step % 2 == 0 else COPPER,
                )
    g.fill(cx - base_half, base_h, cz - base_half, cx + base_half, base_h, cz + base_half, COPPER)
    g.set(cx, base_h - 3, cz + base_half, EMBLEM)
    g.set(cx, base_h - 3, cz - base_half, EMBLEM)

    if hollow_base:
        g.fill(cx - base_half + 2, 1, cz - base_half + 2, cx + base_half - 2, base_h - 2, cz + base_half - 2, AIR)

    # Copper-wound primary & secondary Tesla coil column
    span = max(1, coil_top_y - base_h)
    for y in range(base_h + 1, coil_top_y + 1):
        t = (y - base_h) / span
        rr = coil_r_bot + (coil_r_top - coil_r_bot) * t
        # Primary wider helical copper windings on lower 35% of tower
        if t < 0.35 and (y % 3 == 0):
            g.cylinder(cx, y, cz, y, rr + 2.4, rr + 1.1, COPPER_RAW)
            g.cylinder(cx, y, cz, y, rr + 1.1, rr, OX_TRUSS)
        # Main wound secondary coil cylinder with alternating copper & plasma grooves
        if y % 2 == 0:
            g.cylinder(cx, y, cz, y, rr, max(0.0, rr - 1.3), COPPER_RAW if y % 4 == 0 else COPPER)
        else:
            g.cylinder(cx, y, cz, y, rr - 0.3, max(0.0, rr - 1.3), OX_PILLAR)
        # Glowing central plasma spine
        g.cylinder(cx, y, cz, y, max(1.0, rr - 1.5), 0.0, PLASMA)
        # Periodic insulator cooling disks
        if y % 8 == 0:
            g.cylinder(cx, y, cz, y, rr + 1.8, rr - 0.2, GLASS_PUR)
            g.cylinder(cx, y, cz, y, rr + 2.2, rr + 1.6, LIGHT_CYN if y % 16 == 0 else LIGHT_AMB)

    # Colossal Glowing Magenta/Cyan Plasma Toroid Crown!
    tor_y = coil_top_y + int(math.ceil(toroid_minor_r))
    _draw_torus(
        g, cx, tor_y, cz,
        major_r=toroid_major_r,
        minor_r=toroid_minor_r,
        shell_mat=GLASS_MAG,
        core_mat=PLASMA,
        rib_mat=COPPER_RAW,
        num_ribs=12,
    )
    # Secondary upper cyan halo ring just above the main toroid
    _draw_torus(
        g, cx, tor_y + int(toroid_minor_r) + 2, cz,
        major_r=toroid_major_r * 0.68,
        minor_r=1.0,
        shell_mat=LIGHT_CYN,
        core_mat=GLASS_PUR,
        rib_mat=COPPER,
        num_ribs=8,
    )

    # Central Lightning Rod Discharge Needle + 4 Radial Arrestor Prongs
    g.cylinder(cx, coil_top_y, cz, tor_y + 2, 2.2, 0.0, COPPER_RAW)
    g.fill(cx, tor_y + 2, cz, cx, rod_top_y, cz, ROD)
    g.set(cx, rod_top_y, cz, LIGHT_CYN)
    for k in range(4):
        ang = k * math.pi / 2.0 + math.pi / 4.0
        px = int(round(cx + math.cos(ang) * (toroid_major_r + 0.5)))
        pz = int(round(cz + math.sin(ang) * (toroid_major_r + 0.5)))
        g.fill(px, tor_y, pz, px, tor_y + 4, pz, ROD)


def build_electro() -> Tuple[pathlib.Path, pathlib.Path, int]:
    g = VoxelGrid(-66, -6, -66, 66, 68, 66)

    TITAN = ueg("titanium_plating")
    TITAN_RIB = adir("titanium_ribbed", "y")
    HEX_TITAN = ueg("titanium_hex_panel")
    COPPER = ueg("copper_cladding")
    COPPER_RAW = "minecraft:copper_block"
    OX_PILLAR = adir("oxidized_copper_pillar", "y")
    OX_TRUSS = ueg("oxidized_truss")
    FLOOR_DARK = ueg("floor_tile_dark")
    DECK = ueg("reinforced_deck")
    HAZARD = ueg("hazard_stripe")
    CATWALK = ueg("catwalk_grate")
    VENT = ueg("vent_grate")
    DUCT = ueg("cable_floor_duct")
    LIGHT_CYN = ueg("light_strip_cyan")
    LIGHT_AMB = ueg("light_strip_amber")
    PLASMA = adir("plasma_pylon_core", "y")
    CONDUIT_X = adir("energy_conduit_block", "x")
    CONDUIT_Z = adir("energy_conduit_block", "z")
    MAG_RING = "annihilation:magnetic_confinement_ring"
    GLASS_MAG = "minecraft:magenta_stained_glass"
    GLASS_PUR = "minecraft:purple_stained_glass"
    ROD = "minecraft:lightning_rod"
    EMBLEM = emblem("electro")

    # 1. Brutalist High-Voltage Power Yard Foundation Slab (asymmetric industrial compound)
    g.fill(-54, -6, -50, 54, -1, 58, TITAN)
    g.fill(-52, 0, -48, 52, 0, 56, DECK)
    # Industrial hazard stripe yard border
    for x in range(-52, 53):
        g.set(x, 0, 56, HAZARD)
        g.set(x, 0, -48, HAZARD)
    for z in range(-48, 57):
        g.set(-52, 0, z, HAZARD)
        g.set(52, 0, z, HAZARD)

    # 2. Central Stepped Brutalist Faraday-Cage Test Hall & Capacitor Hall (x=-26..+26, z=-18..+28)
    # Main Hall interior floor at y=0
    g.fill(-26, 0, -18, 26, 0, 28, FLOOR_DARK)
    # Lower heavy armored wall tier (y=1..14)
    g.fill(-26, 1, -18, 26, 14, 28, TITAN)
    g.fill(-24, 1, -16, 24, 13, 26, AIR)
    # Upper stepped clerestory monitor over Faraday test bay (x=-16..+16, z=-12..+22, y=14..22)
    g.fill(-16, 14, -12, 16, 22, 22, HEX_TITAN)
    g.fill(-14, 14, -10, 14, 20, 20, AIR)
    # Clear opening in roof from y=13..15 so the test hall is a soaring 20m volume!
    g.fill(-14, 12, -10, 14, 15, 20, AIR)
    # Glazed purple/magenta clerestory skylight roof + oxidized space truss ribs
    g.fill(-13, 22, -9, 13, 22, 19, GLASS_PUR)
    for z in range(-10, 21, 5):
        g.fill(-15, 21, z, 15, 22, z, OX_TRUSS)
        g.fill(-16, 15, z, -16, 21, z, COPPER)
        g.fill(16, 15, z, 16, 21, z, COPPER)
        # Glowing violet/magenta clerestory windows on E/W upper tier
        if z < 16:
            g.fill(-16, 16, z + 1, -16, 20, z + 4, GLASS_MAG)
            g.fill(16, 16, z + 1, 16, 20, z + 4, GLASS_MAG)

    # Exterior brutalist vertical titanium ribs, louvers & rooftop copper capacitor banks!
    for z in range(-16, 27, 6):
        g.fill(-27, 1, z - 1, -26, 14, z + 1, TITAN_RIB)
        g.fill(26, 1, z - 1, 27, 14, z + 1, TITAN_RIB)
        g.set(-27, 12, z, LIGHT_CYN)
        g.set(27, 12, z, LIGHT_CYN)
    # Giant rooftop copper capacitor cylinder banks along East & West lower roofs (y=15..19)
    for side in (-1, 1):
        for cz_cap in (-11, -3, 5, 13, 21):
            g.cylinder(side * 21, 15, cz_cap, 19, 2.6, 0.0, COPPER_RAW)
            g.cylinder(side * 21, 17, cz_cap, 17, 2.9, 2.2, OX_PILLAR)
            g.set(side * 21, 20, cz_cap, ROD)
            g.set(side * 21, 15, cz_cap, LIGHT_AMB)

    # 3. Three Towering Copper-Wound Tesla Coil Pylons (Dramatic Asymmetric Triad!)
    # (A) Prime Tallest North-Central Pylon (cx=0, cz=-34, peaks at y=66!)
    _draw_tesla_coil_pylon(
        g, cx=0, cz=-34,
        base_half=11, base_h=11,
        coil_top_y=50,
        coil_r_bot=5.8, coil_r_top=3.2,
        toroid_major_r=11.0, toroid_minor_r=2.1,
        rod_top_y=66,
        hollow_base=True,
    )
    # (B) West Flanking Tesla Coil Pylon (cx=-40, cz=+6, peaks at y=49 for bolder asymmetric triad!)
    _draw_tesla_coil_pylon(
        g, cx=-40, cz=6,
        base_half=7, base_h=10,
        coil_top_y=36,
        coil_r_bot=4.4, coil_r_top=2.5,
        toroid_major_r=8.2, toroid_minor_r=1.7,
        rod_top_y=49,
        hollow_base=True,
    )
    # (C) East Flanking Tesla Coil Pylon (cx=+39, cz=-8, peaks at y=57 — asymmetric height & Z!)
    _draw_tesla_coil_pylon(
        g, cx=39, cz=-8,
        base_half=7, base_h=10,
        coil_top_y=43,
        coil_r_bot=4.6, coil_r_top=2.6,
        toroid_major_r=8.8, toroid_minor_r=1.8,
        rod_top_y=57,
        hollow_base=True,
    )

    # 4. Elevated Overhead Superconducting Busbar Trusses Linking All 3 Tesla Coils + Hall!
    # Truss 1: West Pylon (-40, 27, 6) -> Prime North Pylon (0, 35, -34)
    _draw_line_3d(g, (-40, 27, 6), (0, 35, -34), 1, OX_TRUSS, accent=COPPER_RAW, accent_every=8)
    _draw_line_3d(g, (-40, 29, 6), (0, 37, -34), 0, LIGHT_CYN)
    _draw_line_3d(g, (-40, 25, 6), (0, 33, -34), 0, GLASS_MAG)
    # Jagged high-voltage plasma arc crackling between West Toroid (-40, 38, 6) and North Toroid (0, 52, -34)
    _draw_line_3d(g, (-34, 38, 0), (-19, 47, -14), 0, LIGHT_CYN)
    _draw_line_3d(g, (-19, 47, -14), (-8, 52, -26), 0, GLASS_MAG)
    # Truss 2: East Pylon (+39, 31, -8) -> Prime North Pylon (0, 35, -34)
    _draw_line_3d(g, (39, 31, -8), (0, 35, -34), 1, OX_TRUSS, accent=COPPER_RAW, accent_every=8)
    _draw_line_3d(g, (39, 33, -8), (0, 37, -34), 0, LIGHT_CYN)
    _draw_line_3d(g, (39, 29, -8), (0, 33, -34), 0, GLASS_MAG)
    # Jagged high-voltage plasma arc crackling between East Toroid (+39, 45, -8) and North Toroid (0, 52, -34)
    _draw_line_3d(g, (31, 45, -12), (17, 51, -21), 0, LIGHT_CYN)
    _draw_line_3d(g, (17, 51, -21), (8, 52, -28), 0, GLASS_MAG)
    # Truss 3: Cross-Yard Superconducting Busbar Bridge spanning West (-40, 26, 6) -> Hall Roof (0, 25, 6) -> East (+39, 29, -8)
    _draw_line_3d(g, (-40, 26, 6), (0, 25, 6), 1, OX_TRUSS, accent=LIGHT_AMB, accent_every=7)
    _draw_line_3d(g, (-40, 28, 6), (0, 27, 6), 0, GLASS_MAG)
    _draw_line_3d(g, (0, 25, 6), (39, 29, -8), 1, OX_TRUSS, accent=LIGHT_AMB, accent_every=7)
    _draw_line_3d(g, (0, 27, 6), (39, 31, -8), 0, GLASS_MAG)
    # Vertical plasma busbar drop-feeders from Hall Roof center (0, 25, 6) down into the Faraday Cage crown!
    g.cylinder(0, 14, 6, 26, 2.2, 1.0, OX_TRUSS)
    g.fill(0, 14, 6, 0, 25, 6, PLASMA)
    # Overhead busbar spine from Prime North Pylon (0, 26, -34) directly to Hall Roof (0, 25, 6)
    _draw_line_3d(g, (0, 26, -34), (0, 25, 6), 1, OX_TRUSS, accent=COPPER, accent_every=6)
    _draw_line_3d(g, (0, 28, -34), (0, 27, 6), 0, LIGHT_CYN)

    # 5. Ground-Level Armored Walkways Connecting Central Hall to All 3 Tesla Pylon Base Chambers!
    # North Busbar Corridor to Prime North Pylon (z=-25..-15)
    g.fill(-6, 0, -26, 6, 0, -15, FLOOR_DARK)
    g.fill(-6, 1, -26, 6, 8, -15, TITAN)
    g.fill(-4, 1, -27, 4, 6, -14, AIR)
    g.fill(-4, 0, -27, 4, 0, -14, FLOOR_DARK)
    # West Corridor to West Pylon (x=-34..-23, z=2..10)
    g.fill(-35, 0, 2, -23, 0, 10, FLOOR_DARK)
    g.fill(-35, 1, 2, -23, 7, 10, TITAN)
    g.fill(-36, 1, 4, -22, 5, 8, AIR)
    g.fill(-36, 0, 4, -22, 0, 8, FLOOR_DARK)
    # East Corridor to East Pylon (x=+23..+33, z=-12..-4)
    g.fill(23, 0, -12, 34, 0, -4, FLOOR_DARK)
    g.fill(23, 1, -12, 34, 7, -4, TITAN)
    g.fill(22, 1, -10, 35, 5, -6, AIR)
    g.fill(22, 0, -10, 35, 0, -6, FLOOR_DARK)
    # Re-floor inside the 3 hollow pylon base chambers
    g.fill(-9, 0, -43, 9, 0, -25, FLOOR_DARK)
    g.fill(-45, 0, 1, -35, 0, 11, FLOOR_DARK)
    g.fill(34, 0, -13, 44, 0, -3, FLOOR_DARK)

    # 6. Central High-Voltage Faraday-Cage Test Hall (cx=0, cz=6)
    # Glowing cable floor ducts radiating out from Faraday cage (solid walkable!)
    g.fill(-20, 0, 5, 20, 0, 7, DUCT)
    g.fill(-1, 0, -14, 1, 0, 54, DUCT)
    # Open-entry Cylindrical Faraday Electromagnetic Ring Cage (r=9.5, y=0..14)
    for y in (1, 6, 11, 14):
        g.cylinder(0, y, 6, y, 9.8, 8.6, MAG_RING if y in (6, 14) else OX_TRUSS)
    for k in range(8):
        ang = k * math.pi / 4.0 + math.pi / 8.0
        px = int(round(math.cos(ang) * 9.2))
        pz = int(round(6 + math.sin(ang) * 9.2))
        g.fill(px, 1, pz, px, 14, pz, PLASMA if k % 2 == 0 else COPPER)
    # Carve 4 wide open cardinal doorways into the Faraday cage (N, S, E, W, width=5, height=5)
    g.fill(-2, 1, -5, 2, 5, 17, AIR)
    g.fill(-11, 1, 4, 11, 5, 8, AIR)
    # Central @core Sanctum Altar at (0, 0, 6) -> @core at (0, 1, 6)
    place_sanctum_core_altar(g, 0, 0, 6, "electro", ring_mat=TITAN, accent_mat=COPPER, light_mat=MAG_RING)

    # 7. Elevated Oscilloscope / High-Voltage Control Mezzanine (y=7, North end of Hall x=-23..+23, z=-16..-6)
    g.fill(-23, 7, -16, 23, 7, -6, CATWALK)
    g.fill(-23, 7, -15, 23, 7, -9, FLOOR_DARK)
    g.fill(-23, 8, -16, 23, 12, -6, AIR)
    # Glass safety railing overlooking the Faraday cage
    for x in range(-18, 19):
        if abs(x) > 2:
            g.set(x, 8, -6, fdir("glass_railing", "south"))
    # Two clean guaranteed-walkable staircases rising from y=0 to y=7 (West & East sides!)
    draw_stair_flight(g, -21, 1, 1, 0, -1, 7, 1, FLOOR_DARK, TITAN, rail_mat=COPPER)
    draw_stair_flight(g, 21, 1, 1, 0, -1, 7, 1, FLOOR_DARK, TITAN, rail_mat=COPPER)
    # Guarantee solid top landing at z=-6..-8, y=7
    g.fill(-23, 7, -9, -19, 7, -6, FLOOR_DARK)
    g.fill(-23, 8, -9, -19, 12, -6, AIR)
    g.fill(19, 7, -9, 23, 7, -6, FLOOR_DARK)
    g.fill(19, 8, -9, 23, 12, -6, AIR)

    # Furnish elevated Control Mezzanine with oscilloscopes, helm consoles, holo whiteboards!
    for x in (-14, -10, -6, 6, 10, 14):
        g.set(x, 8, -10, fdir("console_desk", "south"))
        g.set(x, 8, -14, fdir("server_rack", "south"))
    g.set(0, 8, -10, fdir("bridge_helm_console", "south"))
    g.set(-3, 8, -14, fdir("spectrometer_unit", "south"))
    g.set(3, 8, -14, fdir("laser_optics_bench", "south"))
    g.set(0, 9, -15, fdir("wall_monitor", "south"))

    # 8. South Transformer Courtyard & Brutalist Gantry Portal (z=+28..+56)
    # Wide grand South entrance doorway into Faraday Test Hall (x=-6..+6, z=25..30)
    g.fill(-6, 1, 25, 6, 9, 30, AIR)
    g.fill(-6, 0, 25, 6, 0, 30, FLOOR_DARK)
    # Brutalist overhead entrance visor, exposed truss bracing & glowing electro emblem banner
    g.fill(-12, 10, 28, 12, 12, 32, COPPER)
    g.fill(-10, 11, 32, 10, 11, 32, LIGHT_CYN)
    g.set(-8, 8, 29, EMBLEM)
    g.set(8, 8, 29, EMBLEM)
    # High-voltage front clerestory insulator array on South wall of upper Faraday Hall
    for x in (-12, -6, 0, 6, 12):
        g.fill(x, 15, 22, x, 21, 23, COPPER_RAW if abs(x) == 6 else OX_PILLAR)
        g.set(x, 18, 23, GLASS_MAG)
        g.set(x, 22, 23, ROD)
    g.fill(-14, 21, 23, 14, 21, 23, OX_TRUSS)

    # 4 Outdoor High-Voltage Step-Up Transformer Islands + Substation Busbar Ducts & Corner Arresters!
    for side in (-1, 1):
        # Recessed glowing high-voltage ground cable trenches feeding the transformers (solid walkable!)
        g.fill(min(side * 24, side * 44), 0, 35, max(side * 24, side * 44), 0, 37, DUCT)
        g.fill(side * 23, 0, 28, side * 25, 0, 50, DUCT)
        for tz in (36, 48):
            tx = side * 24
            g.fill(tx - 5, 0, tz - 4, tx + 5, 0, tz + 4, HAZARD)
            g.fill(tx - 4, 1, tz - 3, tx + 4, 5, tz + 3, TITAN)
            g.fill(tx - 3, 2, tz - 3, tx + 3, 4, tz + 3, VENT)
            # Copper transformer bushings + lightning arresters
            for bx in (tx - 2, tx + 2):
                g.fill(bx, 6, tz, bx, 10, tz, COPPER_RAW)
                g.set(bx, 11, tz, GLASS_MAG)
                g.fill(bx, 12, tz, bx, 14, tz, ROD)
            # Overhead truss gantry linking the two outdoor transformers on each side
            if tz == 36:
                _draw_line_3d(g, (tx, 11, 36), (tx, 11, 48), 0, OX_TRUSS)
                _draw_line_3d(g, (tx, 12, 36), (tx, 12, 48), 0, LIGHT_CYN)
        # Outer courtyard corner surge-arrester masts & industrial substation perimeter posts (fills empty yard corners!)
        for cz_mast in (32, 44, 54):
            mx = side * 48
            g.fill(mx - 1, 1, cz_mast - 1, mx + 1, 5, cz_mast + 1, TITAN_RIB)
            g.fill(mx, 6, cz_mast, mx, 12, cz_mast, OX_TRUSS)
            g.set(mx, 13, cz_mast, LIGHT_AMB if cz_mast == 54 else LIGHT_CYN)
            g.fill(mx, 14, cz_mast, mx, 17, cz_mast, ROD)
        # Overhead substation guard wire connecting outer yard masts
        _draw_line_3d(g, (side * 48, 12, 32), (side * 48, 12, 54), 0, OX_TRUSS)
        # Extra South-side outdoor capacitor rack in far SE/SW yard (x=±40, z=44)
        cx_out = side * 40
        g.fill(cx_out - 4, 0, 41, cx_out + 4, 0, 47, HAZARD)
        for dx_c in (-2, 0, 2):
            g.fill(cx_out + dx_c, 1, 43, cx_out + dx_c, 6, 45, COPPER_RAW if dx_c == 0 else OX_PILLAR)
            g.set(cx_out + dx_c, 7, 44, GLASS_PUR)
            g.set(cx_out + dx_c, 8, 44, ROD)

    # Asymmetric Brutalist South Entrance Gantry Portal (z=50..53, y=0..18)
    g.fill(-16, 1, 50, -11, 18, 53, TITAN_RIB)
    g.fill(11, 1, 50, 16, 14, 53, TITAN_RIB)  # Deliberately asymmetric taller West pylon!
    g.fill(-15, 13, 50, 15, 15, 53, OX_TRUSS)
    g.fill(-15, 16, 51, -11, 22, 52, COPPER_RAW)
    g.fill(-13, 23, 51, -13, 27, 51, ROD)
    g.set(-13, 10, 53, EMBLEM)
    g.set(13, 10, 53, EMBLEM)
    g.fill(-10, 14, 53, 10, 14, 53, LIGHT_CYN)
    for side in (-1, 1):
        for z in (34, 42, 50):
            g.set(side * 8, 1, z, fdir("beacon_bollard", "south"))

    # 9. Ground-Floor Capacitor Bank Galleries & Prime Pylon Lab Furnishing
    # East & West interior capacitor galleries inside the main hall
    for side in (-1, 1):
        for z in (12, 16, 20):
            g.set(side * 18, 1, z, fdir("turbine_generator_deco", "west" if side > 0 else "east"))
            g.set(side * 22, 1, z, fdir("cooling_manifold", "west" if side > 0 else "east"))
    # South reception & electro museum exhibits inside hall
    for x in range(-3, 4):
        g.set(x, 1, 22, fdir("reception_counter", "south"))
    g.set(-11, 1, 22, fdir("particle_accelerator_ring", "south"))
    g.set(11, 1, 22, fdir("holo_projector", "south"))
    # North Prime Pylon grounding lab cluster
    furnish_standard_lab_cluster(g, -9, 1, -43, 9, -27, facing_in="south")

    # 10. Place 20 Open-Front Chest Bays (all 100% BFS reachable including mezzanine & all 3 pylon bases!)
    # Main Hall South & Side Capacitor Galleries (8 chests)
    place_open_chest_bay(g, -16, 1, 25, 0, 0, FLOOR_DARK, COPPER, EMBLEM)
    place_open_chest_bay(g, -10, 1, 25, 0, 0, FLOOR_DARK, COPPER, EMBLEM)
    place_open_chest_bay(g, 10, 1, 25, 0, 0, FLOOR_DARK, COPPER, EMBLEM)
    place_open_chest_bay(g, 16, 1, 25, 0, 0, FLOOR_DARK, COPPER, EMBLEM)
    place_open_chest_bay(g, -22, 1, 9, 3, 1, FLOOR_DARK, TITAN, EMBLEM)
    place_open_chest_bay(g, -22, 1, 14, 3, 1, FLOOR_DARK, TITAN, EMBLEM)
    place_open_chest_bay(g, 22, 1, 9, 2, 1, FLOOR_DARK, TITAN, EMBLEM)
    place_open_chest_bay(g, 22, 1, 14, 2, 1, FLOOR_DARK, TITAN, EMBLEM)

    # Elevated Control Mezzanine (4 chests — verifies mezzanine staircases via BFS!)
    place_open_chest_bay(g, -18, 8, -14, 1, 1, FLOOR_DARK, COPPER, EMBLEM)
    place_open_chest_bay(g, -12, 8, -15, 1, 2, FLOOR_DARK, OX_PILLAR, EMBLEM)
    place_open_chest_bay(g, 12, 8, -15, 1, 2, FLOOR_DARK, OX_PILLAR, EMBLEM)
    place_open_chest_bay(g, 18, 8, -14, 1, 1, FLOOR_DARK, COPPER, EMBLEM)

    # Prime North Pylon Base Chamber (4 chests)
    place_open_chest_bay(g, -8, 1, -30, 3, 1, FLOOR_DARK, TITAN, EMBLEM)
    place_open_chest_bay(g, -8, 1, -38, 3, 2, FLOOR_DARK, COPPER, EMBLEM)
    place_open_chest_bay(g, 8, 1, -30, 2, 1, FLOOR_DARK, TITAN, EMBLEM)
    place_open_chest_bay(g, 8, 1, -38, 2, 2, FLOOR_DARK, COPPER, EMBLEM)

    # West & East Flanking Tesla Pylon Base Chambers (4 chests)
    place_open_chest_bay(g, -44, 1, 6, 3, 1, FLOOR_DARK, COPPER, EMBLEM)
    place_open_chest_bay(g, -40, 1, 2, 1, 0, FLOOR_DARK, TITAN, EMBLEM)
    place_open_chest_bay(g, 43, 1, -8, 2, 1, FLOOR_DARK, COPPER, EMBLEM)
    place_open_chest_bay(g, 39, 1, -12, 1, 0, FLOOR_DARK, TITAN, EMBLEM)

    clear_boxes = [
        (-62, 1, -56, 62, 67, 62),
    ]
    clear_cylinders = [
        (0, 1, -34, 67, 18.0),
        (-40, 1, 6, 60, 14.0),
        (39, 1, -8, 62, 14.0),
    ]

    return verify_and_export_institute(
        g,
        el_id="electro",
        title_zh="UEG [雷相] 双子特斯拉脉冲阵列分研院 (Electro Twin-Tesla Array Station)",
        entrance_pos=(0, 1, 54),
        clear_boxes=clear_boxes,
        clear_cylinders=clear_cylinders,
        aerial_cam=(108, 78, 118),
        front_cam=(12, 28, 140),
        cutaway_cam=(76, 56, 86),
        look_at=(0, 20, -4),
        front_target=(0, 24, -4),
        cutaway_target=(0, 4, 4),
        cutaway_y=12,
        floorplan_y=1,
        sky_top=(18, 12, 38),
        sky_bot=(54, 34, 88),
    )


BUILDERS: Dict[str, Callable[[], Tuple[pathlib.Path, pathlib.Path, int]]] = {
    "pyro": build_pyro,
    "hydro": build_hydro,
    "cryo": build_cryo,
    "electro": build_electro,
}


def main(argv: Optional[List[str]] = None) -> None:
    parser = argparse.ArgumentParser(description="Build & verify UEG E3 Super Research Institutes.")
    parser.add_argument(
        "--only",
        type=str,
        default="",
        help="Comma-separated subset of institutes to build (e.g. pyro,hydro).",
    )
    args = parser.parse_args(argv)
    if args.only.strip():
        targets = [t.strip().lower() for t in args.only.split(",") if t.strip()]
    else:
        targets = list(BUILDERS.keys())

    for name in targets:
        if name not in BUILDERS:
            raise SystemExit(f"Unknown E3 institute '{name}'. Valid: {', '.join(BUILDERS.keys())}")
        print(f"\n=== Building E3 Institute: {name} ===")
        BUILDERS[name]()


if __name__ == "__main__":
    main()
