#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
E4 Matter-Phase Super Research Institutes (v6.0)
------------------------------------------------
Builds, furnishes, validates (palette + @core + 3D BFS reachability for all chests),
exports `.uegstruct`, and renders 4-panel 1920x1080 architectural review sheets for:
  1. anemo  - UEG [风相] 涡轮风洞翼帆观测分研院 (Anemo Wind-Tunnel Aero-Pavilion)
  2. geo    - UEG [地相] 阶梯巨石深钻要塞分研院 (Geo Stepped Monolith Ziggurat)
  3. dendro - UEG [木相] 螺旋生态温室世界树分研院 (Dendro Botanical Geodesic Arboretum)
  4. optico - UEG [光相] 黄金日晷镜阵光棱分研院 (Optico Solar Heliostat Observatory)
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


# =============================================================================
# Shared Parametric Voxel Sculpting Primitives
# =============================================================================

def _draw_segment_3d(
    g: VoxelGrid,
    p0: Tuple[float, float, float],
    p1: Tuple[float, float, float],
    radius: float,
    mat: str,
    accent_mat: Optional[str] = None,
    accent_every: int = 0,
) -> None:
    """Rasterize a thick 3D structural strut or bough between two 3D points."""
    dx = p1[0] - p0[0]
    dy = p1[1] - p0[1]
    dz = p1[2] - p0[2]
    dist = max(1.0, math.sqrt(dx * dx + dy * dy + dz * dz))
    steps = int(math.ceil(dist * 2.0))
    ir = int(math.ceil(radius))
    r2 = (radius + 0.25) ** 2
    for i in range(steps + 1):
        t = i / steps
        cx = p0[0] + dx * t
        cy = p0[1] + dy * t
        cz = p0[2] + dz * t
        use = accent_mat if (accent_mat and accent_every > 0 and i % accent_every == 0) else mat
        icx, icy, icz = int(round(cx)), int(round(cy)), int(round(cz))
        if ir <= 0:
            g.set(icx, icy, icz, use)
        else:
            for ox in range(-ir, ir + 1):
                for oy in range(-ir, ir + 1):
                    for oz in range(-ir, ir + 1):
                        if ox * ox + oy * oy + oz * oz <= r2:
                            g.set(icx + ox, icy + oy, icz + oz, use)


def _draw_horizontal_cylinder_z(
    g: VoxelGrid,
    cx: int,
    cy: int,
    z0: int,
    z1: int,
    r_outer_fn: Callable[[float], float],
    wall_thick: float,
    shell_mat: str,
    rib_mat: str,
    ring_mat: str,
    glow_mat: str,
    glass_z_band: Optional[Tuple[int, int]] = None,
    glass_mat: Optional[str] = None,
    rib_interval: int = 8,
) -> None:
    """Sculpt a colossal horizontal cylindrical duct running along Z with flared bell-mouths & ribs."""
    za, zb = min(z0, z1), max(z0, z1)
    span = max(1, zb - za)
    for z in range(za, zb + 1):
        t = (z - za) / span
        ro = r_outer_fn(t)
        ri = max(0.0, ro - wall_thick)
        ir = int(math.ceil(ro)) + 1
        is_lip = (z <= za + 2 or z >= zb - 2)
        is_ring = ((z - za) % rib_interval == 0) or is_lip
        in_glass = (glass_z_band is not None and glass_z_band[0] <= z <= glass_z_band[1])
        for dy in range(-ir, ir + 1):
            for dx in range(-ir, ir + 1):
                d = math.hypot(dx, dy)
                wx, wy = cx + dx, cy + dy
                if d < ri - 0.15:
                    g.set(wx, wy, z, AIR)
                elif d <= ro + 0.35:
                    if is_lip and d >= ro - 0.85:
                        g.set(wx, wy, z, glow_mat if (z == za or z == zb) else ring_mat)
                    elif is_ring:
                        # Highlight external structural ring
                        if d >= ro - 0.7 and (abs(dx) <= 2 or abs(dy) <= 2):
                            g.set(wx, wy, z, glow_mat)
                        else:
                            g.set(wx, wy, z, ring_mat if d >= ro - 1.1 else rib_mat)
                    elif in_glass and glass_mat is not None and abs(dy) < ro * 0.72:
                        # Panoramic wind-tunnel observation glass sides
                        if abs(dx) > ro * 0.45:
                            g.set(wx, wy, z, glass_mat)
                        else:
                            g.set(wx, wy, z, shell_mat)
                    else:
                        # Subtle longitudinal stiffener ribs at 8 compass angles
                        ang = math.atan2(dy, dx)
                        on_rib = abs(math.sin(ang * 4.0)) < 0.14
                        g.set(wx, wy, z, rib_mat if on_rib else shell_mat)


def _draw_turbine_rotor_z(
    g: VoxelGrid,
    cx: int,
    cy: int,
    cz: int,
    radius: float,
    n_blades: int,
    blade_mat: str,
    hub_mat: str,
    glow_mat: str,
    cone_dir: int = 1,
) -> None:
    """Sculpt a dramatic multi-blade aerodynamic turbine fan + spinner cone inside a Z-axis duct."""
    # Central aerodynamic spinner cone
    for dz in range(0, 6):
        z = cz + dz * cone_dir
        r_cone = max(0.6, 3.2 * (1.0 - dz / 5.5))
        ir = int(math.ceil(r_cone))
        for dy in range(-ir, ir + 1):
            for dx in range(-ir, ir + 1):
                if dx * dx + dy * dy <= (r_cone + 0.25) ** 2:
                    use = glow_mat if (dz == 5 or dz == 1) else hub_mat
                    g.set(cx + dx, cy + dy, z, use)
    # Twisted radial blades
    for k in range(n_blades):
        base_ang = (2.0 * math.pi * k) / n_blades + 0.18
        steps = int(radius * 2.5)
        for s in range(3, steps + 1):
            r = (s / steps) * (radius - 0.6)
            frac = r / max(1.0, radius)
            # Swept blade curve + aerodynamic pitch twist in Z
            ang = base_ang + 0.22 * frac
            bx = cx + math.cos(ang) * r
            by = cy + math.sin(ang) * r
            # Perpendicular tangent for blade chord width
            tx = -math.sin(ang)
            ty = math.cos(ang)
            half_chord = 1.6 if 0.25 < frac < 0.85 else 1.1
            for c in (-1.2, -0.4, 0.4, 1.2):
                if abs(c) > half_chord:
                    continue
                px = int(round(bx + tx * c))
                py = int(round(by + ty * c))
                pz = int(round(cz + c * 0.65 * cone_dir))
                use = glow_mat if (frac > 0.86 and abs(c) < 0.6) else blade_mat
                g.set(px, py, pz, use)
                g.set(px, py, pz - cone_dir, blade_mat)


def _draw_ellipsoid_foliage(
    g: VoxelGrid,
    cx: int,
    cy: int,
    cz: int,
    rx: float,
    ry: float,
    rz: float,
    primary_leaf: str,
    secondary_leaf: str,
    blossom_leaf: str,
    glow_mat: Optional[str] = None,
    seed: int = 0,
) -> None:
    """Sculpt an organic, layered botanical foliage cloud with flowering highlights."""
    irx, iry, irz = int(math.ceil(rx)), int(math.ceil(ry)), int(math.ceil(rz))
    for dy in range(-iry, iry + 1):
        for dz in range(-irz, irz + 1):
            for dx in range(-irx, irx + 1):
                nx = dx / max(0.5, rx)
                ny = dy / max(0.5, ry)
                nz = dz / max(0.5, rz)
                # Subtle organic surface undulation
                h = ((cx + dx) * 37 + (cy + dy) * 17 + (cz + dz) * 53 + seed * 11) & 255
                jitter = (h / 255.0 - 0.5) * 0.22
                d2 = nx * nx + ny * ny + nz * nz + jitter
                if d2 <= 1.0:
                    wx, wy, wz = cx + dx, cy + dy, cz + dz
                    # Preserve solid wood trunks/branches inside the canopy
                    cur = g.get(wx, wy, wz)
                    if "log" in cur or "copper" in cur or "ceramic" in cur:
                        continue
                    if glow_mat and dy == -iry + 1 and (h % 31 == 0) and d2 < 0.72:
                        g.set(wx, wy, wz, glow_mat)
                    elif d2 > 0.74 and (h % 7 == 0):
                        g.set(wx, wy, wz, blossom_leaf)
                    elif dy > 0 and (h % 3 == 0):
                        g.set(wx, wy, wz, secondary_leaf)
                    else:
                        g.set(wx, wy, wz, primary_leaf)


# =============================================================================
# 1. ANEMO — UEG [风相] 涡轮风洞翼帆观测分研院 (Anemo Wind-Tunnel Aero-Pavilion)
# =============================================================================

def build_anemo() -> Tuple[pathlib.Path, pathlib.Path, int]:
    print("\n[1/4] Building institute_anemo (Anemo Wind-Tunnel Aero-Pavilion)...")
    g = VoxelGrid(-66, -8, -66, 66, 70, 66)

    CERAMIC = ueg("ceramic_wall")
    CER_PANEL = ueg("ceramic_panel")
    FLUTED = ueg("ceramic_fluted_pillar")
    FLOOR_L = ueg("floor_tile_light")
    FLOOR_D = ueg("floor_tile_dark")
    TITAN = ueg("titanium_plating")
    RIB = ueg("titanium_ribbed")
    RIB_Z = adir("titanium_ribbed", "z")
    RIB_X = adir("titanium_ribbed", "x")
    TRUSS = ueg("oxidized_truss")
    SKYLIGHT = ueg("skylight_grid")
    L_CYAN = ueg("light_strip_cyan")
    G_CYAN = "minecraft:cyan_stained_glass"
    G_LBLUE = "minecraft:light_blue_stained_glass"
    G_WHITE = "minecraft:white_stained_glass"
    EMB = emblem("anemo")

    # 1. Aerodynamic Fuselage Plinth & South Aviation Plaza (y=-8..0)
    # Sculpted circular plinth cleanly matching the circular pavilion + fitted wing/hall substructures (no boxy corners!)
    g.cylinder(0, -8, 0, -1, 49.0, 0.0, TITAN)
    g.cylinder(0, -2, 0, -1, 49.5, 47.5, CER_PANEL)
    # Tapered South apron runway approach
    g.fill(-19, -8, 42, 19, -1, 62, TITAN)
    g.fill(-19, 0, 42, 19, 0, 62, FLOOR_L)
    # Fitted wing lab foundations (matching wing labs exactly)
    g.fill(-55, -8, -16, -32, -1, 16, TITAN)
    g.fill(32, -8, -16, 55, -1, 16, TITAN)
    g.fill(-55, 0, -16, -32, 0, 16, FLOOR_L)
    g.fill(32, 0, -16, 55, 0, 16, FLOOR_L)
    # Fitted North hall foundation
    g.fill(-23, -8, -47, 23, -1, -33, TITAN)
    # Main circular ground floor deck
    g.cylinder(0, 0, 0, 0, 48.0, 0.0, FLOOR_L)
    g.cylinder(0, 0, 0, 0, 48.5, 46.5, CER_PANEL)
    # Decorative wind-streamline floor inlays
    for x in (-6, 0, 6):
        g.fill(x, 0, -40, x, 0, 60, L_CYAN if x == 0 else FLOOR_D)
    for z in range(-36, 58, 8):
        g.set(-10, 0, z, L_CYAN)
        g.set(10, 0, z, L_CYAN)
    g.cylinder(0, 0, 0, 0, 17.5, 16.5, L_CYAN)
    g.cylinder(0, 0, 0, 0, 11.5, 10.8, FLOOR_D)

    # 2. Ground Floor Aviation Museum, Central Atrium & Aerodynamic Lab Wings (y=1..12)
    # Outer curved pavilion drum (radius 36..38) with wide South open-front foyer & E/W wing openings
    for y in range(1, 13):
        is_band = (y in (1, 6, 12))
        for dx in range(-39, 40):
            for dz in range(-39, 40):
                d = math.hypot(dx, dz)
                if 35.5 <= d <= 38.2:
                    # Wide open South aviation foyer entrance (z > 24, |x| < 16)
                    if dz > 22 and abs(dx) <= 15:
                        continue
                    # Open passages into East/West wing labs (|z| <= 12)
                    if abs(dz) <= 11 and abs(dx) > 30:
                        continue
                    # Open passage into North instrumentation hall (z < -26, |x| <= 14)
                    if dz < -26 and abs(dx) <= 13:
                        continue
                    ang = math.atan2(dz, dx)
                    on_col = abs(math.sin(ang * 8.0)) < 0.14
                    if on_col:
                        g.set(dx, y, dz, FLUTED)
                    elif is_band:
                        g.set(dx, y, dz, L_CYAN if y == 12 else CER_PANEL)
                    else:
                        g.set(dx, y, dz, G_LBLUE if (abs(dx) + abs(dz)) % 2 == 0 else SKYLIGHT)
    # Clear interior drum
    g.cylinder(0, 1, 0, 12, 35.0, 0.0, AIR)

    # West & East Aerodynamic Lab Wing Enclosures (x = -54..-34 and 34..54, z = -15..15)
    for side in (-1, 1):
        xa, xb = (33, 54) if side == 1 else (-54, -33)
        g.fill(xa, 0, -15, xb, 0, 15, FLOOR_D)
        g.fill(xa, 1, -15, xb, 11, 15, AIR)
        # Outer tapered glass & ceramic perimeter walls
        for z in (-15, 15):
            g.fill(xa, 1, z, xb, 11, z, CERAMIC)
            g.fill(xa + 3, 2, z, xb - 3, 9, z, G_CYAN)
            g.fill(xa, 10, z, xb, 10, z, L_CYAN)
        outer_x = 54 if side == 1 else -54
        g.fill(outer_x, 1, -15, outer_x, 11, 15, CER_PANEL)
        g.fill(outer_x, 2, -10, outer_x, 9, 10, G_LBLUE)
        # Roof deck over wing labs (supports the sweeping wings above)
        g.fill(xa, 12, -16, xb, 12, 16, CERAMIC)
        # Interior structural pillars
        for px in (xa + 5, xb - 5):
            for pz in (-13, 13):
                g.fill(px, 1, pz, px, 11, pz, FLUTED)

    # North Exhaust Instrumentation Hall (x = -22..22, z = -46..-34)
    g.fill(-22, 0, -46, 22, 0, -34, FLOOR_D)
    g.fill(-22, 1, -46, 22, 11, -34, AIR)
    for x in (-22, 22):
        g.fill(x, 1, -46, x, 11, -34, CERAMIC)
        g.fill(x, 2, -43, x, 9, -37, G_CYAN)
    g.fill(-22, 1, -46, 22, 11, -46, CER_PANEL)
    g.fill(-14, 2, -46, 14, 9, -46, G_LBLUE)
    g.fill(-22, 12, -46, 22, 12, -34, CERAMIC)

    # South Open-Front Aviation Museum Foyer Canopy (z = 34..54, x = -22..22)
    for side in (-1, 1):
        # Sweeping sculpted pylon piers flanking the open front
        px = side * 17
        g.fill(px - 2, 1, 36, px + 2, 13, 42, CERAMIC)
        g.fill(px - 1, 1, 43, px + 1, 11, 50, CER_PANEL)
        g.fill(px, 2, 51, px, 9, 53, L_CYAN)
        g.set(px, 5, 51, EMB)
        # Plaza approach bollards
        for bz in (48, 54, 60):
            g.set(side * 12, 1, bz, fdir("beacon_bollard", "south"))
            g.set(side * 18, 1, bz, fdir("banner_stand", "south"))
    # Sleek forward portico eyebrow arch at y=12..14
    draw_parabolic_arch(g, -18, 48, 18, 48, 11, 17, 2, CERAMIC, L_CYAN)
    draw_parabolic_arch(g, -18, 40, 18, 40, 12, 18, 2, CER_PANEL, EMB)

    # 3. Upper Observation Sky-Bridges & Balcony Ring (y=12) overlooking the Central Vortex Dais!
    # Ring mezzanine at r = 19..35 (leaving huge central r < 19 open vertical shaft up to the wind tunnel!)
    for dx in range(-36, 37):
        for dz in range(-36, 37):
            d = math.hypot(dx, dz)
            if 18.5 <= d <= 35.5:
                # Keep South front atrium open for grand sightline from entrance
                if dz > 22 and abs(dx) < 16:
                    continue
                g.set(dx, 12, dz, FLOOR_L if d < 22.0 else CER_PANEL)
                if 18.5 <= d <= 19.6:
                    g.set(dx, 13, dz, fdir("glass_railing", "south"))
    # Cantilevered Sky-Bridges connecting West/East observation balconies across the North side
    g.fill(-24, 12, -28, 24, 12, -20, FLOOR_L)
    g.fill(-24, 13, -20, 24, 13, -20, fdir("glass_railing", "south"))

    # Twin Sweeping Staircases (ground y=1 -> upper sky-deck y=13)
    draw_stair_flight(g, -22, 1, 20, 0, -1, 12, 2, CERAMIC, TITAN, fdir("glass_railing", "west"))
    draw_stair_flight(g, 22, 1, 20, 0, -1, 12, 2, CERAMIC, TITAN, fdir("glass_railing", "east"))
    # Ensure clean spacious stair landings at top (y=12 floor, y=13..18 air)
    for side in (-1, 1):
        lx = side * 22
        g.fill(lx - 3, 12, 3, lx + 3, 12, 8, FLOOR_L)
        g.fill(lx - 3, 13, 3, lx + 3, 18, 12, AIR)

    # 4. COLOSSAL HORIZONTAL WIND-TUNNEL TURBINE DUCT (North-South, z = -46..+40, centered at x=0, y=28!)
    # Structural support cradles anchoring the giant turbine barrel to the ground piers (avoiding walkways!)
    for cz_sup in (-24, 0, 24):
        for side in (-1, 1):
            _draw_segment_3d(
                g,
                (side * 22, 12, cz_sup),
                (side * 12, 22, cz_sup),
                1.6,
                RIB,
                L_CYAN,
                accent_every=7,
            )
            # Ground-to-mezzanine load column directly under support cradle
            g.fill(side * 22 - 1, 1, cz_sup - 1, side * 22 + 1, 12, cz_sup + 1, FLUTED)

    def _tunnel_radius(t: float) -> float:
        # Bell-mouth flare at South intake (t -> 1.0) & North exhaust (t -> 0.0), sleek venturi waist at center
        bell_s = 3.8 * max(0.0, (t - 0.78) / 0.22) ** 2
        bell_n = 2.8 * max(0.0, (0.22 - t) / 0.22) ** 2
        waist = -1.6 * math.sin(t * math.pi)
        return 13.0 + waist + bell_s + bell_n

    _draw_horizontal_cylinder_z(
        g,
        cx=0,
        cy=28,
        z0=-46,
        z1=40,
        r_outer_fn=_tunnel_radius,
        wall_thick=2.2,
        shell_mat=CERAMIC,
        rib_mat=RIB_Z,
        ring_mat=TITAN,
        glow_mat=L_CYAN,
        glass_z_band=(-16, 16),
        glass_mat=G_LBLUE,
        rib_interval=8,
    )

    # Giant Radial 6-Blade Turbine Rotors inside BOTH South intake (z=33) AND North exhaust (z=-39)!
    _draw_turbine_rotor_z(g, 0, 28, 33, radius=13.4, n_blades=6, blade_mat=TITAN, hub_mat=RIB, glow_mat=L_CYAN, cone_dir=1)
    _draw_turbine_rotor_z(g, 0, 28, -39, radius=12.6, n_blades=6, blade_mat=TITAN, hub_mat=RIB, glow_mat=L_CYAN, cone_dir=-1)
    # Central aerodynamic test model suspended inside the middle transparent wind-tunnel chamber!
    g.fill(-2, 27, -6, 2, 29, 6, TITAN)
    g.fill(-6, 28, -2, 6, 28, 2, L_CYAN)
    g.fill(0, 28, -9, 0, 28, 9, L_CYAN)

    # 5. SWEEPING AERODYNAMIC AIRCRAFT-WING CANOPY (x = ±12..±62!)
    for side in (-1, 1):
        for span_i in range(0, 51):
            u = span_i / 50.0  # 0 at nacelle root -> 1 at wingtip
            wx = side * (12 + span_i)
            # Swept-back chord (leading edge sweeps back from z=+24 to z=-18; trailing edge from z=-22 to z=-36)
            z_lead = int(round(24 - 40 * (u ** 1.15)))
            z_trail = int(round(-22 - 14 * u))
            # Sweeping dihedral upward lift + dramatic winglet curl at tip!
            y_base = 22.0 + 11.0 * (u ** 1.35) + (12.0 * max(0.0, (u - 0.80) / 0.20) ** 1.8)
            chord = max(4, z_lead - z_trail)
            for z in range(z_trail, z_lead + 1):
                c = (z - z_trail) / max(1, chord)  # 0=trailing, 1=leading
                # NACA-like cambered airfoil upper & lower curve
                camber = 3.2 * (1.0 - 0.55 * u) * math.sin(c * math.pi)
                thick = max(1.0, 2.2 * (1.0 - 0.65 * u) * math.sin(c * math.pi) ** 0.7)
                y_top = int(round(y_base + camber + thick * 0.5))
                y_bot = int(round(y_base + camber - thick * 0.5))
                is_lead = (z >= z_lead - 1)
                is_rib = (span_i % 8 == 0)
                is_skylight = (0.28 < c < 0.72 and not is_rib and span_i < 42 and (span_i % 8 not in (0, 1)))
                for y in range(y_bot, y_top + 1):
                    if is_lead:
                        g.set(wx, y, z, L_CYAN if y == y_top else TITAN)
                    elif is_rib:
                        g.set(wx, y, z, RIB_X if y == y_bot else CER_PANEL)
                    elif is_skylight and y == y_top:
                        g.set(wx, y, z, G_WHITE if span_i % 3 == 0 else SKYLIGHT)
                    else:
                        g.set(wx, y, z, CERAMIC if y == y_top else CER_PANEL)

    # 6. TWIN SOARING CURVED AIRFOIL VERTICAL SAILS (flanking the turbine, rising to y=56!)
    for side in (-1, 1):
        for dy in range(0, 34):
            t = dy / 33.0
            wy = 24 + dy
            # Graceful outward-then-inward crescent curve in X and swept-back curve in Z
            wx = side * int(round(19.0 + 13.0 * math.sin(t * math.pi * 0.85)))
            z_front = int(round(16 - 26 * (t ** 1.25)))
            z_back = int(round(-16 - 18 * t))
            if z_back >= z_front:
                continue
            for z in range(z_back, z_front + 1):
                is_edge = (z >= z_front - 1 or z <= z_back + 1 or dy >= 32)
                is_rib = (dy % 6 == 0)
                use = L_CYAN if (z == z_front or dy == 33) else (
                    TRUSS if is_rib else (G_CYAN if (not is_edge and (z + dy) % 3 != 0) else CERAMIC)
                )
                g.set(wx, wy, z, use)
                if not is_edge:
                    g.set(wx - side, wy, z, CER_PANEL if is_rib else G_WHITE)
        # Solid structural oxidized-truss diagonal braces tying sails cleanly to wing canopy & turbine spine
        _draw_segment_3d(g, (side * 24, 27, -4), (side * 38, 29, -8), 1.25, TRUSS, L_CYAN, 6)
        _draw_segment_3d(g, (side * 26, 38, -10), (side * 12, 35, -8), 1.25, TRUSS, L_CYAN, 6)

    # 7. CANTILEVERED SKY-DECK METEOROLOGICAL RADAR SPIRE (z = -30, y = 39..67)
    spire_z = -30
    for dy in range(0, 26):
        wy = 40 + dy
        t = dy / 25.0
        r = max(1.0, 5.2 * (1.0 - 0.72 * t))
        g.cylinder(0, wy, spire_z, wy, r, max(0.0, r - 1.4), TRUSS if dy % 4 != 0 else CERAMIC)
        if dy % 6 == 0:
            g.cylinder(0, wy, spire_z, wy, r + 1.2, r + 0.1, L_CYAN if dy == 18 else TITAN)
    # Sweeping anemometer cross-arms & glowing weather beacon crown at y=60..67
    g.fill(-12, 58, spire_z, 12, 58, spire_z, RIB_X)
    g.fill(0, 58, spire_z - 10, 0, 58, spire_z + 10, RIB_Z)
    for ax, az in ((-12, spire_z), (12, spire_z), (0, spire_z - 10), (0, spire_z + 10)):
        g.fill(ax - 1, 57, az - 1, ax + 1, 59, az + 1, CERAMIC)
        g.set(ax, 60, az, L_CYAN)
    g.fill(0, 62, spire_z, 0, 67, spire_z, L_CYAN)
    g.set(0, 68, spire_z, G_WHITE)
    # Dorsal aerodynamic tail-fin spine connecting turbine top to radar spire
    for z in range(-44, 18):
        t = (z + 44) / 62.0
        fin_h = int(round(41 + 9 * (1.0 - t) ** 1.4))
        for y in range(40, fin_h + 1):
            g.set(0, y, z, L_CYAN if y == fin_h else (TRUSS if z % 5 == 0 else CERAMIC))

    # 8. CENTRAL @CORE VORTEX DAIS & RICH INTERIOR FURNISHING + 20 REACHABLE CHESTS
    place_sanctum_core_altar(g, 0, 1, 0, "anemo", FLOOR_D, CERAMIC, L_CYAN)

    # South Aviation Museum Foyer Exhibits
    for side in (-1, 1):
        g.set(side * 9, 1, 34, fdir("reception_counter", "south"))
        g.set(side * 9, 1, 26, fdir("shuttle_nose", "south"))
        g.set(side * 10, 1, 25, fdir("shuttle_wing", "south"))
        g.set(side * 8, 1, 25, fdir("shuttle_wing", "south"))
        g.set(side * 6, 1, 40, fdir("bench_museum", "south"))
    g.set(0, 1, 30, fdir("tactical_radar_table", "south"))
    g.set(0, 1, 22, fdir("hologram_globe", "south"))

    # West & East Aerodynamic Lab Clusters
    furnish_standard_lab_cluster(g, -52, 1, -13, -35, 13, facing_in="south")
    furnish_standard_lab_cluster(g, 35, 1, -13, 52, 13, facing_in="south")
    for side in (-1, 1):
        g.set(side * 44, 1, 0, fdir("turbine_generator_deco", "west" if side == 1 else "east"))
        g.set(side * 40, 1, 5, fdir("tactical_radar_table", "north"))
        g.set(side * 48, 1, 5, fdir("quantum_core_cabinet", "north"))
    # North Exhaust Instrumentation Hall Labs
    furnish_standard_lab_cluster(g, -18, 1, -44, 18, -36, facing_in="south")

    # 20 Open-Front Museum & Lab Chests (100% reachable!)
    chest_specs = [
        # 4 South Foyer Museum Exhibits
        (-13, 1, 38, 3, 0),
        (13, 1, 38, 2, 0),
        (-13, 1, 28, 3, 0),
        (13, 1, 28, 2, 0),
        # 4 Central Atrium Radial Exhibits
        (-12, 1, -10, 3, 0),
        (12, 1, -10, 2, 0),
        (-12, 1, 10, 3, 0),
        (12, 1, 10, 2, 0),
        # 4 West & East Wing Lab Supply Chests
        (-46, 1, 10, 0, 1),
        (-38, 1, 10, 0, 1),
        (38, 1, 10, 0, 1),
        (46, 1, 10, 0, 1),
        # 2 North Vault Rare Chests
        (-10, 1, -38, 1, 2),
        (10, 1, -38, 1, 2),
        # 6 Upper Sky-Deck Observation Gallery Chests (y=13, reached via twin staircases!)
        (-28, 13, 0, 3, 0),
        (-28, 13, -10, 3, 1),
        (28, 13, 0, 2, 0),
        (28, 13, -10, 2, 1),
        (-10, 13, -26, 1, 2),
        (10, 13, -26, 1, 2),
    ]
    for cx, cy, cz, fo, kind in chest_specs:
        place_open_chest_bay(g, cx, cy, cz, fo, kind, FLOOR_D, CER_PANEL, EMB)

    # Clear open-sky plazas & wind-tunnel intake/exhaust airspace
    clear_boxes = [
        (-22, 1, 42, 22, 24, 64),   # South aviation foyer entrance plaza
        (-16, 14, -52, 16, 44, 48), # Wind-tunnel full bore & intake/exhaust sightlines
    ]
    clear_cylinders = [
        (0, 1, 0, 16, 18.0),
    ]

    return verify_and_export_institute(
        g,
        el_id="anemo",
        title_zh="UEG [风相] 涡轮风洞翼帆观测分研院 (Anemo Wind-Tunnel Aero-Pavilion)",
        entrance_pos=(0, 1, 56),
        clear_boxes=clear_boxes,
        clear_cylinders=clear_cylinders,
        aerial_cam=(108, 76, 120),
        front_cam=(16, 27, 138),
        cutaway_cam=(70, 52, 82),
        look_at=(0, 22, -4),
        front_target=(0, 26, 0),
        cutaway_target=(0, 4, 0),
        cutaway_y=10,
        floorplan_y=1,
        sky_top=(14, 40, 76),
        sky_bot=(88, 158, 206),
    )


# =============================================================================
# 2. GEO — UEG [地相] 阶梯巨石深钻要塞分研院 (Geo Stepped Monolith Ziggurat)
# =============================================================================

def build_geo() -> Tuple[pathlib.Path, pathlib.Path, int]:
    print("\n[2/4] Building institute_geo (Geo Stepped Monolith Ziggurat)...")
    g = VoxelGrid(-66, -8, -66, 66, 70, 66)

    BASALT = ueg("basalt_structural_shoe")
    TITAN = ueg("titanium_plating")
    HEX = ueg("titanium_hex_panel")
    RIB = ueg("titanium_ribbed")
    COPPER = ueg("copper_riveted_trim")
    TRUSS = ueg("oxidized_truss")
    L_AMBER = ueg("light_strip_amber")
    HAZARD = ueg("hazard_stripe")
    FLOOR_D = ueg("floor_tile_dark")
    GILDED = "minecraft:gilded_blackstone"
    TUFF_B = "minecraft:tuff_bricks"
    TUFF_P = "minecraft:polished_tuff"
    G_YELLOW = "minecraft:yellow_stained_glass"
    G_BROWN = "minecraft:brown_stained_glass"
    EMB = emblem("geo")

    # 1. Heavy Terraced Basalt Foundation & Fortified Apron (y=-8..0)
    g.fill(-58, -8, -58, 58, -1, 58, BASALT)
    g.fill(-56, 0, -56, 56, 0, 56, TUFF_P)
    # South Blast-Portal Approach Causeway
    g.fill(-18, -8, 52, 18, -1, 64, BASALT)
    g.fill(-16, 0, 50, 16, 0, 64, TUFF_B)
    for x in (-14, 14):
        g.fill(x, 0, 46, x, 0, 64, HAZARD)
    g.fill(-3, 0, -48, 3, 0, 62, FLOOR_D)
    for z in range(-44, 62, 6):
        g.set(-3, 0, z, L_AMBER)
        g.set(3, 0, z, L_AMBER)

    # 2. FIVE MASSIVE RECEDING BRUTALIST ZIGGURAT TIERS (y = 1..40)
    tiers = [
        # (y0, y1, half_size, chamfer, hollow_inner)
        (1, 10, 52, 10, 47),
        (11, 18, 42, 8, 37),
        (19, 26, 33, 6, 28),
        (27, 34, 24, 5, 19),
        (35, 40, 16, 3, 12),
    ]
    for tidx, (y0, y1, hs, cham, hin) in enumerate(tiers):
        for y in range(y0, y1 + 1):
            is_base = (y == y0)
            is_top = (y == y1)
            is_mid = (y == (y0 + y1) // 2)
            for dx in range(-hs, hs + 1):
                for dz in range(-hs, hs + 1):
                    # Chamfered octagonal-square monolith silhouette!
                    if abs(dx) + abs(dz) > 2 * hs - cham:
                        continue
                    on_shell = (
                        abs(dx) >= hs - 2
                        or abs(dz) >= hs - 2
                        or abs(dx) + abs(dz) >= 2 * hs - cham - 2
                    )
                    if is_top:
                        # Terrace slab roof with central open borehole well (r <= 11)
                        if math.hypot(dx, dz) > 11.2:
                            if on_shell:
                                g.set(dx, y, dz, COPPER if tidx % 2 == 0 else GILDED)
                            else:
                                g.set(dx, y, dz, TUFF_B if (abs(dx) % 6 == 0 or abs(dz) % 6 == 0) else TITAN)
                    elif on_shell:
                        # Bold vertical brutalist pilasters + amber slit windows
                        on_rib = (abs(dx) % 8 <= 1 or abs(dz) % 8 <= 1)
                        if is_base:
                            g.set(dx, y, dz, BASALT)
                        elif is_mid and not on_rib:
                            g.set(dx, y, dz, G_YELLOW if (abs(dx) + abs(dz)) % 3 == 0 else G_BROWN)
                        elif y == y1 - 1:
                            g.set(dx, y, dz, L_AMBER if not on_rib else COPPER)
                        elif on_rib:
                            g.set(dx, y, dz, GILDED if tidx >= 2 else BASALT)
                        else:
                            g.set(dx, y, dz, HEX if tidx % 2 == 1 else TITAN)
        # Parapet crenellation blocks along each ziggurat terrace edge
        for s in range(-hs + cham, hs - cham + 1, 4):
            for sign in (-1, 1):
                g.fill(s, y1 + 1, sign * hs, s + 1, y1 + 1, sign * hs, BASALT)
                g.fill(sign * hs, y1 + 1, s, sign * hs, y1 + 1, s + 1, BASALT)
        # Glowing corner seismic pylons on Tiers 1..4
        if tidx < 4:
            cp = hs - cham // 2 - 2
            for sx in (-1, 1):
                for sz in (-1, 1):
                    g.fill(sx * cp - 1, y1 + 1, sz * cp - 1, sx * cp + 1, y1 + 4, sz * cp + 1, BASALT)
                    g.set(sx * cp, y1 + 5, sz * cp, L_AMBER)

    # 3. HEAVY ANGLED BUTTRESS RAMPS ON ALL 4 CARDINAL FACES!
    # Sloping monolithic ribs projecting outward from Tier 5 (y=38) down to ground plaza (y=1)
    for face in range(4):
        for step in range(0, 44):
            t = step / 43.0  # 0 at summit -> 1 at ground outer toe
            dist = int(round(14 + 44 * t))
            top_y = int(round(39 * (1.0 - t) + 2))
            hw = int(round(7 + 3 * t))
            for w in range(-hw, hw + 1):
                # Twin parallel monumental cheek buttresses framing a central recessed spine
                on_cheek = abs(w) >= hw - 2
                on_edge = abs(w) == hw
                for y in range(1, top_y + 1):
                    if face == 0:    # South (+Z)
                        bx, bz = w, dist
                    elif face == 1:  # North (-Z)
                        bx, bz = w, -dist
                    elif face == 2:  # East (+X)
                        bx, bz = dist, w
                    else:            # West (-X)
                        bx, bz = -dist, w
                    # Keep South ground bunker portal tunnel clear inside!
                    if face == 0 and abs(w) <= 6 and y <= 9:
                        continue
                    if on_edge and y == top_y:
                        mat = L_AMBER if step % 4 == 0 else COPPER
                    elif on_cheek:
                        mat = BASALT if y <= 4 else (GILDED if step % 6 == 0 else TITAN)
                    elif y == top_y:
                        mat = HAZARD if (step % 8 == 0) else TUFF_B
                    else:
                        mat = HEX
                    g.set(bx, y, bz, mat)

    # 4. FORTIFIED SOUTH BUNKER BLAST-PORTAL APPROACH (z = 46..63)
    # Monumental blast-shield wing pylons & recessed trapezoidal portal framing the South entrance
    g.fill(-8, 1, 36, 8, 9, 63, AIR)
    for side in (-1, 1):
        # Angled bunker guard bastions
        for dz in range(0, 14):
            z = 48 + dz
            x_in = side * (9 + dz // 3)
            x_out = side * (16 + dz // 2)
            xa, xb = min(x_in, x_out), max(x_in, x_out)
            h = max(5, 16 - dz // 2)
            g.fill(xa, 1, z, xb, h, z, BASALT if dz % 3 == 0 else TITAN)
            g.fill(xa, h + 1, z, xb, h + 1, z, COPPER)
        # Tall twin Geo emblem monoliths flanking portal
        g.fill(side * 11, 1, 56, side * 14, 15, 59, BASALT)
        g.fill(side * 12, 16, 57, side * 13, 18, 58, GILDED)
        g.set(side * 12, 19, 58, L_AMBER)
        g.set(side * 11, 6, 59, EMB)
        g.set(side * 12, 6, 59, EMB)
        g.set(side * 9, 1, 61, fdir("beacon_bollard", "south"))
    # Armored portal lintel & hazard chevron beam
    g.fill(-12, 10, 48, 12, 13, 56, BASALT)
    g.fill(-9, 10, 56, 9, 10, 56, HAZARD)
    g.fill(-7, 11, 56, 7, 12, 56, GILDED)
    g.fill(-2, 11, 56, 2, 12, 56, EMB)

    # 5. TOWERING OPEN-TRUSS DEEP-CORE GEOLOGICAL DRILLING DERRICK (y = 39..68!)
    # Clear central vertical borehole shaft from y=11 up to y=42 (open sightline from altar to derrick!)
    g.cylinder(0, 11, 0, 41, 10.5, 0.0, AIR)
    # Summit drilling collar ring (y=39..41)
    g.cylinder(0, 39, 0, 41, 14.5, 10.6, BASALT)
    g.cylinder(0, 41, 0, 41, 14.0, 11.2, HAZARD)

    # 4 heavy angled derrick legs tapering from (±12, 40, ±12) to (±3.5, 65, ±3.5)
    corners = [(-1, -1), (1, -1), (1, 1), (-1, 1)]
    for sx, sz in corners:
        _draw_segment_3d(
            g,
            (sx * 12.0, 40.0, sz * 12.0),
            (sx * 3.5, 65.0, sz * 3.5),
            1.15,
            TITAN,
            COPPER,
            accent_every=8,
        )
    # Horizontal collar frames & open-truss X-bracing on all 4 derrick faces
    bay_ys = [41, 47, 53, 59, 65]
    for bi in range(len(bay_ys) - 1):
        ya, yb = bay_ys[bi], bay_ys[bi + 1]
        ta = (ya - 40) / 25.0
        tb = (yb - 40) / 25.0
        ra = 12.0 * (1.0 - ta) + 3.5 * ta
        rb = 12.0 * (1.0 - tb) + 3.5 * tb
        for k in range(4):
            sx0, sz0 = corners[k]
            sx1, sz1 = corners[(k + 1) % 4]
            p_bl = (sx0 * ra, float(ya), sz0 * ra)
            p_br = (sx1 * ra, float(ya), sz1 * ra)
            p_tl = (sx0 * rb, float(yb), sz0 * rb)
            p_tr = (sx1 * rb, float(yb), sz1 * rb)
            # Horizontal beam + X-bracing in oxidized truss!
            _draw_segment_3d(g, p_tl, p_tr, 0.65, COPPER if bi % 2 == 0 else TITAN)
            _draw_segment_3d(g, p_bl, p_tr, 0.45, TRUSS)
            _draw_segment_3d(g, p_br, p_tl, 0.45, TRUSS)
    # Crown-block driller's platform at y=59 & cantilevered summit pulley boom at y=65..68
    g.fill(-6, 59, -6, 6, 59, 6, COPPER)
    g.fill(-7, 60, -7, 7, 60, 7, TRUSS)
    g.fill(-5, 60, -5, 5, 60, 5, AIR)
    g.fill(-4, 65, -4, 4, 66, 4, BASALT)
    g.fill(-7, 66, -1, 7, 66, 1, COPPER)  # Cantilevered crown pulley cross-boom
    for sx, sz in corners:
        g.set(sx * 4, 67, sz * 4, L_AMBER)
    g.fill(-1, 66, -1, 1, 68, 1, L_AMBER)

    # Colossal Vertical Deep-Core Drill String plunging down the central borehole (y=66 -> y=16!)
    for y in range(16, 66):
        is_collar = (y % 6 == 0)
        r_drill = 2.6 if is_collar else 1.7
        mat = L_AMBER if (y in (17, 29, 41, 53)) else (GILDED if is_collar else RIB)
        g.cylinder(0, y, 0, y, r_drill, 0.0, mat)
    # Suspended drill-bit rotary head glowing right above the @core altar (y=12..16)
    g.cone(0, 12, 0, 16, 0.8, 3.4, GILDED)
    g.cylinder(0, 14, 0, 15, 3.6, 2.5, L_AMBER)

    # 6. MONUMENTAL VAULTED MULTI-TIERED INTERIOR (y=1..10 ground + y=11..17 Tier-2 Ring!)
    # Carve grand vaulted ground-floor cross & ring halls
    g.cylinder(0, 1, 0, 10, 16.0, 0.0, AIR)  # Central borehole sanctum
    g.fill(-10, 1, 12, 10, 9, 47, AIR)       # South entry gallery
    g.fill(-44, 1, -16, -14, 9, 16, AIR)     # West Seismic Tomography wing
    g.fill(14, 1, -16, 44, 9, 16, AIR)       # East Ore-Assay & Petrology wing
    g.fill(-22, 1, -44, 22, 9, -14, AIR)     # North Deep-Crust Vault gallery
    # Wide connecting ring corridors so every hall flows smoothly
    g.fill(-24, 1, 14, 24, 9, 24, AIR)
    g.fill(-24, 1, -24, 24, 9, -14, AIR)

    # Heavy interior structural ribs, room partition walls (with wide 10-block portals!) & gilded basalt pillars
    for side in (-1, 1):
        # Partition walls separating West/East lab wings from central borehole hall (clear of stairs at x=±18!)
        wx = side * 23
        g.fill(wx, 1, -16, wx, 9, -6, BASALT)
        g.fill(wx, 1, 6, wx, 9, 16, BASALT)
        g.fill(wx, 2, -14, wx, 7, -8, G_YELLOW)
        g.fill(wx, 2, 8, wx, 7, 14, G_YELLOW)
        g.fill(wx, 8, -16, wx, 8, 16, COPPER)
    # North Vault partition bulkhead with grand central portal
    g.fill(-22, 1, -26, -7, 9, -26, BASALT)
    g.fill(7, 1, -26, 22, 9, -26, BASALT)
    g.fill(-22, 8, -26, 22, 8, -26, COPPER)
    for px in (-12, 12):
        for pz in (-32, -16, 16, 32):
            g.fill(px - 1, 1, pz - 1, px + 1, 10, pz + 1, BASALT)
            g.set(px, 4, pz, L_AMBER)
    for px in (-30, 30):
        for pz in (-12, 12):
            g.fill(px - 1, 1, pz - 1, px + 1, 10, pz + 1, BASALT)
            g.set(px, 4, pz, GILDED)

    # Tier-2 Interior Borehole Observation Gallery (y=11..17, floor at y=10)
    g.fill(-32, 10, -32, 32, 10, 32, TUFF_B)
    g.cylinder(0, 10, 0, 10, 11.5, 0.0, AIR)  # Keep central borehole wide open!
    g.fill(-30, 11, -30, 30, 16, 30, AIR)
    # Protective railing around central borehole overlook on Tier 2
    g.cylinder(0, 11, 0, 11, 12.6, 11.4, COPPER)
    for a in range(0, 360, 45):
        rad = math.radians(a)
        g.set(int(round(math.cos(rad) * 12)), 12, int(round(math.sin(rad) * 12)), L_AMBER)

    # Grand Interior Stepped Ramps (draw_stair_flight from ground y=1 -> Tier 2 y=11!)
    draw_stair_flight(g, -18, 1, 24, 0, -1, 10, 2, TUFF_B, BASALT, COPPER)
    draw_stair_flight(g, 18, 1, 24, 0, -1, 10, 2, TUFF_B, BASALT, COPPER)
    for side in (-1, 1):
        g.fill(side * 18 - 3, 10, 8, side * 18 + 3, 10, 14, TUFF_B)
        g.fill(side * 18 - 3, 11, 8, side * 18 + 3, 16, 15, AIR)

    # 7. CENTRAL @CORE GILDED BEDROCK ALTAR + RICH LABS & 18 REACHABLE CHESTS
    place_sanctum_core_altar(g, 0, 1, 0, "geo", BASALT, GILDED, L_AMBER)

    # South Core-Sample Museum Gallery Exhibits
    for side in (-1, 1):
        g.set(side * 7, 1, 40, fdir("fossil_monolith", "west" if side == 1 else "east"))
        g.set(side * 7, 1, 32, fdir("bookshelf_specimens", "west" if side == 1 else "east"))
        g.set(side * 7, 1, 24, fdir("stasis_relic_case", "west" if side == 1 else "east"))

    # West Seismic Tomography & East Ore-Assay Lab Clusters
    furnish_standard_lab_cluster(g, -42, 1, -14, -22, 14, facing_in="south")
    furnish_standard_lab_cluster(g, 22, 1, -14, 42, 14, facing_in="south")
    for side in (-1, 1):
        g.set(side * 34, 1, 0, fdir("robotic_arm_assembly", "south"))
        g.set(side * 28, 1, 4, fdir("tactical_radar_table", "north"))
        g.set(side * 38, 1, 4, fdir("cooling_manifold", "north"))

    # North Deep-Crust Armored Vault Wall
    g.fill(-16, 1, -44, 16, 7, -44, ueg("vault_blast_door"))
    g.fill(-12, 1, -42, 12, 1, -42, AIR)
    g.set(0, 1, -36, fdir("archival_blackbox_pedestal", "south"))

    # 18 Open-Front Chest Bays (all guaranteed 100% BFS reachable!)
    chest_specs = [
        # 4 South Core-Sample Museum Exhibits
        (-8, 1, 42, 3, 0),
        (8, 1, 42, 2, 0),
        (-8, 1, 28, 3, 0),
        (8, 1, 28, 2, 0),
        # 4 West Seismic Tomography Wing
        (-40, 1, 10, 0, 1),
        (-30, 1, 10, 0, 1),
        (-40, 1, -8, 1, 0),
        (-30, 1, -8, 1, 1),
        # 4 East Ore-Assay Wing
        (30, 1, 10, 0, 1),
        (40, 1, 10, 0, 1),
        (30, 1, -8, 1, 0),
        (40, 1, -8, 1, 1),
        # 2 North Deep-Crust Vault Rare Chests
        (-8, 1, -38, 1, 2),
        (8, 1, -38, 1, 2),
        # 4 Tier-2 Borehole Overlook Gallery Chests (y=11!)
        (-24, 11, -12, 3, 0),
        (24, 11, -12, 2, 0),
        (-12, 11, -24, 1, 2),
        (12, 11, -24, 1, 2),
    ]
    for cx, cy, cz, fo, kind in chest_specs:
        place_open_chest_bay(g, cx, cy, cz, fo, kind, BASALT, GILDED, EMB)

    clear_boxes = [
        (-18, 1, 50, 18, 24, 65),  # South fortified bunker portal approach
    ]
    clear_cylinders = [
        (0, 1, 0, 44, 10.5),       # Central open borehole shaft
    ]

    return verify_and_export_institute(
        g,
        el_id="geo",
        title_zh="UEG [地相] 阶梯巨石深钻要塞分研院 (Geo Stepped Monolith Ziggurat)",
        entrance_pos=(0, 1, 60),
        clear_boxes=clear_boxes,
        clear_cylinders=clear_cylinders,
        aerial_cam=(114, 80, 124),
        front_cam=(16, 28, 148),
        cutaway_cam=(72, 54, 84),
        look_at=(0, 22, 0),
        front_target=(0, 27, 0),
        cutaway_target=(0, 3, 0),
        cutaway_y=8,
        floorplan_y=1,
        sky_top=(34, 22, 16),
        sky_bot=(116, 80, 46),
    )


# =============================================================================
# 3. DENDRO — UEG [木相] 螺旋生态温室世界树分研院 (Dendro Botanical Geodesic Arboretum)
# =============================================================================

def build_dendro() -> Tuple[pathlib.Path, pathlib.Path, int]:
    print("\n[3/4] Building institute_dendro (Dendro Botanical Geodesic Arboretum)...")
    g = VoxelGrid(-66, -8, -66, 66, 70, 66)

    CERAMIC = ueg("ceramic_wall")
    FLOOR_L = ueg("floor_tile_light")
    COPPER = ueg("copper_cladding")
    L_EMERALD = ueg("light_strip_emerald")
    L_AMBER = ueg("light_strip_amber")
    SKYLIGHT = ueg("skylight_grid")
    PLANTER = fdir("planter_tech", "south")
    OAK_LOG = "minecraft:oak_log"
    SPRUCE_LOG = "minecraft:spruce_log"
    MOSS = "minecraft:moss_block"
    GRASS = "minecraft:grass_block"
    OAK_LEAF = "minecraft:oak_leaves"
    AZALEA = "minecraft:azalea_leaves"
    FLOWER_AZ = "minecraft:flowering_azalea_leaves"
    G_GREEN = "minecraft:green_stained_glass"
    G_LIME = "minecraft:lime_stained_glass"
    EMB = emblem("dendro")

    # 1. Organic Stepped Botanical Terrace Foundation (y=-8..0)
    g.cylinder(0, -8, 0, -1, 52.0, 0.0, CERAMIC)
    g.cylinder(0, -1, 0, -1, 52.5, 50.5, COPPER)
    g.fill(-60, -8, -18, 60, -1, 18, CERAMIC)
    g.fill(-16, -8, 38, 16, -1, 58, CERAMIC)
    g.fill(-16, -1, 58, 16, -1, 58, COPPER)

    # Outer terraced lawn & moss planter ring
    g.cylinder(0, 0, 0, 0, 52.0, 40.0, GRASS)
    g.cylinder(0, 0, 0, 0, 40.5, 38.5, COPPER)
    g.cylinder(0, 0, 0, 0, 38.5, 0.0, FLOOR_L)
    # Lush mossy central botanical sanctuary ring around the World-Tree roots
    g.cylinder(0, 0, 0, 0, 17.0, 9.0, MOSS)
    g.cylinder(0, 0, 0, 0, 17.5, 16.5, L_EMERALD)
    # Walkable ceramic stepping paths radiating N/S/E/W across the moss grove
    g.fill(-4, 0, -38, 4, 0, 60, FLOOR_L)
    g.fill(-56, 0, -4, 56, 0, 4, FLOOR_L)
    for d in range(-36, 58, 6):
        g.set(-4, 0, d, L_EMERALD)
        g.set(4, 0, d, L_EMERALD)

    # 2. MULTI-TIERED GEODESIC GLASS CONSERVATORY + SPIRAL HANGING-GARDEN TERRACES (y=1..33)
    # Tier 1 Drum (y=1..12, r=36..38) + Exterior Hanging-Garden Balcony (r=38..43 at y=11!)
    for y in range(1, 13):
        for dx in range(-39, 40):
            for dz in range(-39, 40):
                d = math.hypot(dx, dz)
                if 35.8 <= d <= 38.0:
                    # Open wide South Conservatory entrance (z > 28, |x| <= 12)
                    if dz > 28 and abs(dx) <= 12:
                        continue
                    # Open passages into East & West Greenhouse Arboretum Wings (|z| <= 12)
                    if abs(dz) <= 12 and abs(dx) > 30:
                        continue
                    ang = math.atan2(dz, dx)
                    on_rib = abs(math.sin(ang * 6.0)) < 0.13
                    if y in (1, 12):
                        g.set(dx, y, dz, COPPER if on_rib else CERAMIC)
                    elif on_rib:
                        g.set(dx, y, dz, OAK_LOG if y % 2 == 0 else COPPER)
                    elif y == 6:
                        g.set(dx, y, dz, L_EMERALD if abs(math.sin(ang * 12.0)) < 0.35 else COPPER)
                    else:
                        g.set(dx, y, dz, SKYLIGHT if (y + int(ang * 12)) % 3 == 0 else G_LIME)

    # Exterior Hanging-Garden Terrace #1 (y=11..12, r=37..43) with cascading foliage!
    g.cylinder(0, 11, 0, 11, 43.2, 37.0, CERAMIC)
    g.cylinder(0, 12, 0, 12, 42.5, 38.2, MOSS)
    g.cylinder(0, 12, 0, 12, 43.5, 42.4, COPPER)
    for k in range(24):
        ang = (2.0 * math.pi * k) / 24.0
        # Keep South portico opening clean
        if math.sin(ang) > 0.85 and abs(math.cos(ang)) < 0.4:
            continue
        bx = int(round(math.cos(ang) * 40.5))
        bz = int(round(math.sin(ang) * 40.5))
        g.set(bx, 13, bz, FLOWER_AZ if k % 3 == 0 else AZALEA)
        # Hanging vine trails draping down the terrace lip
        vx = int(round(math.cos(ang) * 43.3))
        vz = int(round(math.sin(ang) * 43.3))
        for vy in range(9, 13):
            g.set(vx, vy, vz, OAK_LEAF if vy > 10 else AZALEA)

    # Tier 2 Geodesic Conservatory Dome curving inward to Open Oculus Skylight (y=13..32, r=35 -> 16!)
    for dy in range(0, 20):
        y = 13 + dy
        t = dy / 19.0
        r_out = 35.5 - 19.0 * (t ** 1.25)
        r_in = r_out - 1.8
        ir = int(math.ceil(r_out)) + 1
        for dx in range(-ir, ir + 1):
            for dz in range(-ir, ir + 1):
                d = math.hypot(dx, dz)
                if r_in <= d <= r_out + 0.3:
                    ang = math.atan2(dz, dx)
                    # Spiraling geodesic diagonal ribs!
                    diag1 = abs(math.sin(ang * 6.0 + t * 2.2)) < 0.14
                    diag2 = abs(math.sin(ang * 6.0 - t * 2.2)) < 0.14
                    if dy in (0, 10, 19):
                        g.set(dx, y, dz, L_EMERALD if dy == 19 else COPPER)
                    elif diag1 or diag2:
                        g.set(dx, y, dz, COPPER if dy % 2 == 0 else SPRUCE_LOG)
                    else:
                        g.set(dx, y, dz, G_GREEN if (dy + int(d)) % 3 == 0 else SKYLIGHT)

    # Exterior Hanging-Garden Terrace #2 (mid-dome ring at y=22, r=27..32)
    g.cylinder(0, 22, 0, 22, 32.0, 26.5, COPPER)
    g.cylinder(0, 23, 0, 23, 31.2, 27.5, MOSS)
    for k in range(20):
        ang = (2.0 * math.pi * k) / 20.0
        bx = int(round(math.cos(ang) * 29.5))
        bz = int(round(math.sin(ang) * 29.5))
        g.set(bx, 24, bz, FLOWER_AZ if k % 2 == 0 else AZALEA)
        g.set(int(round(math.cos(ang) * 32.2)), 21, int(round(math.sin(ang) * 32.2)), OAK_LEAF)

    # Open Geodesic Oculus Crown Collar (y=32..34, r=15.5..18.5)
    g.cylinder(0, 32, 0, 33, 18.5, 15.5, COPPER)
    g.cylinder(0, 34, 0, 34, 17.8, 16.2, L_AMBER)

    # 3. TWIN CURVED GREENHOUSE ARBORETUM WINGS (East & West, x = ±34..±60, z = -16..16)
    for side in (-1, 1):
        xa, xb = (34, 60) if side == 1 else (-60, -34)
        g.fill(xa, 0, -16, xb, 0, 16, FLOOR_L)
        g.fill(xa, 1, -15, xb, 16, 15, AIR)
        # Barrel-vault glasshouse ribs along X
        for x in range(xa, xb + 1):
            is_arch = ((x - xa) % 5 == 0 or x == xa or x == xb)
            for dz in range(-16, 17):
                # Elliptical greenhouse vault arch (height 16 at center z=0, vertical wall up to y=6 at z=±16)
                nz = abs(dz) / 16.0
                y_arch = int(round(6 + 11.5 * math.sqrt(max(0.0, 1.0 - nz * nz))))
                if abs(dz) == 16:
                    for y in range(1, 7):
                        g.set(x, y, dz, COPPER if is_arch else (CERAMIC if y <= 2 else G_LIME))
                g.set(x, y_arch, dz, COPPER if is_arch else (L_EMERALD if dz == 0 else (SKYLIGHT if abs(dz) % 2 == 0 else G_GREEN)))
                g.set(x, y_arch - 1, dz, OAK_LOG if is_arch else AIR)
                # Clear everything inside the wing vault
                if abs(dz) < 16:
                    for y in range(1, y_arch - 1):
                        g.set(x, y, dz, AIR)
        # Glazed outer end gable wall at x = ±60 with copper rose-trellis ribs
        ex = 60 if side == 1 else -60
        for dz in range(-15, 16):
            nz = abs(dz) / 16.0
            y_arch = int(round(6 + 11.5 * math.sqrt(max(0.0, 1.0 - nz * nz))))
            for y in range(1, y_arch):
                on_mull = (abs(dz) % 5 == 0 or y == 6)
                g.set(ex, y, dz, COPPER if on_mull else G_LIME)
        g.set(ex, 8, 0, EMB)
        # Exterior hanging planter gardens hugging the greenhouse flank
        for z_side in (-18, 18):
            g.fill(xa + 2, 0, z_side - 1, xb - 2, 1, z_side + 1, MOSS)
            for x in range(xa + 4, xb - 2, 4):
                g.set(x, 2, z_side, FLOWER_AZ if x % 8 == 0 else AZALEA)

    # 4. SOUTH BOTANICAL PERGOLA PORTICO (z = 36..58, x = -16..16)
    g.fill(-12, 1, 30, 12, 11, 56, AIR)
    for z_arch in (38, 44, 50, 56):
        draw_parabolic_arch(g, -14, z_arch, 14, z_arch, 1, 14, 2, COPPER, L_EMERALD)
    # Lush pergola canopy slats + glazed copper-pilaster portico side walls & flowering trellises
    for side in (-1, 1):
        g.fill(side * 14, 1, 36, side * 15, 2, 56, CERAMIC)
        g.fill(side * 14, 3, 36, side * 15, 8, 56, G_LIME)
        g.fill(side * 14, 9, 36, side * 15, 9, 56, COPPER)
        for bz in (38, 44, 50, 56):
            g.fill(side * 14, 1, bz, side * 15, 9, bz, COPPER)
            g.set(side * 12, 1, bz + 1, fdir("beacon_bollard", "south"))
            g.set(side * 14, 10, bz, FLOWER_AZ)
            g.set(side * 15, 10, bz + 1, AZALEA)
        g.set(side * 13, 6, 56, EMB)
    g.fill(-8, 13, 38, 8, 13, 56, SKYLIGHT)

    # 5. WALKABLE UPPER CANOPY RING MEZZANINE (y=12, r=19..30) + DUAL STAIRCASES!
    for dx in range(-31, 32):
        for dz in range(-31, 32):
            d = math.hypot(dx, dz)
            if 18.8 <= d <= 30.2:
                # Keep South grand sightline open
                if dz > 19 and abs(dx) < 14:
                    continue
                g.set(dx, 11, dz, COPPER if d > 29.0 else FLOOR_L)
                if 18.8 <= d <= 19.9:
                    g.set(dx, 12, dz, fdir("glass_railing", "south"))
    # Clear generous headroom above mezzanine ring
    g.cylinder(0, 12, 0, 17, 29.5, 19.8, AIR)
    # Dual sweeping staircases climbing cleanly from ground (y=1) to mezzanine (y=12)
    draw_stair_flight(g, -22, 1, 18, 0, -1, 11, 2, CERAMIC, COPPER, fdir("glass_railing", "west"))
    draw_stair_flight(g, 22, 1, 18, 0, -1, 11, 2, CERAMIC, COPPER, fdir("glass_railing", "east"))
    for side in (-1, 1):
        g.fill(side * 22 - 3, 11, 3, side * 22 + 3, 11, 7, FLOOR_L)
        g.fill(side * 22 - 3, 12, 3, side * 22 + 3, 17, 10, AIR)

    # 6. COLOSSAL CENTRAL LIVING WORLD-TREE SAPLING CANOPY (y=0..69!)
    # 4 Sculptural Braided Trunk-Roots rising from (±8, 0, ±8) -> spiraling cleanly AROUND the open @core grove
    # -> merging at y=16..48 into a towering gnarled braided trunk bursting gracefully high above the geodesic oculus!
    for r_idx in range(4):
        base_ang = r_idx * (math.pi * 0.5) + math.pi * 0.25
        prev = None
        for dy in range(0, 47):
            t = dy / 46.0
            wy = float(dy)
            # Wide arched root sanctuary below (r=9 at y=0..8), gracefully braiding together into r=3.2 at y=22..46
            if dy <= 16:
                u = dy / 16.0
                rad = 9.2 * (1.0 - 0.65 * (u ** 1.3))
            else:
                u = (dy - 16) / 30.0
                rad = 3.2 + 1.1 * math.sin(u * math.pi)
            ang = base_ang + 1.85 * t
            pt = (math.cos(ang) * rad, wy, math.sin(ang) * rad)
            if prev is not None:
                trunk_r = 1.9 if dy < 20 else 2.2
                mat = OAK_LOG if (r_idx % 2 == 0) else SPRUCE_LOG
                _draw_segment_3d(g, prev, pt, trunk_r, mat, L_EMERALD if dy > 14 else None, accent_every=12)
            prev = pt
        # Flared buttress root toes gripping the mossy grove floor (outside @core walkway!)
        rx = math.cos(base_ang) * 13.5
        rz = math.sin(base_ang) * 13.5
        _draw_segment_3d(g, (math.cos(base_ang) * 9.0, 4.0, math.sin(base_ang) * 9.0), (rx, 0.0, rz), 1.4, SPRUCE_LOG)

    # Tall central trunk core rising proudly above the y=34 oculus up to y=50 (revealing sculpted trunk & boughs!)
    g.cylinder(0, 18, 0, 50, 3.8, 0.0, OAK_LOG)
    g.cylinder(0, 22, 0, 47, 4.4, 3.6, SPRUCE_LOG)

    # Sculptural Sweeping Canopy Boughs & Multi-Layered Lush Living Leaf Crown (y=43..69, spread r=31!)
    boughs = [
        # (target_x, target_y, target_z, leaf_rx, leaf_ry, leaf_rz, seed)
        (0, 62, 0, 14.0, 7.5, 14.0, 1),          # Majestic apex umbrella crown (reaches y=69!)
        (19, 53, 14, 12.5, 6.2, 11.5, 2),
        (-20, 54, 13, 12.5, 6.4, 11.0, 3),
        (18, 55, -16, 12.0, 6.4, 12.0, 4),
        (-18, 52, -17, 12.5, 6.0, 11.5, 5),
        (26, 47, -2, 10.5, 5.2, 10.0, 6),
        (-26, 48, -1, 10.5, 5.4, 10.0, 7),
        (1, 49, 25, 11.0, 5.4, 10.0, 8),
        (-2, 50, -25, 11.0, 5.4, 10.0, 9),
        (12, 59, 8, 10.0, 5.5, 9.5, 10),
        (-11, 60, -8, 10.0, 5.5, 10.0, 11),
    ]
    for bx, by, bz, rx, ry, rz, sd in boughs:
        start_y = 39.0 if by < 55 else 47.0
        mid = (bx * 0.52, (start_y + by) * 0.50 - 1.2, bz * 0.52)
        _draw_segment_3d(g, (0.0, start_y, 0.0), mid, 2.0, OAK_LOG)
        _draw_segment_3d(g, mid, (float(bx), float(by), float(bz)), 1.4, SPRUCE_LOG)
        _draw_ellipsoid_foliage(g, bx, by + 1, bz, rx, ry, rz, OAK_LEAF, AZALEA, FLOWER_AZ, L_AMBER, seed=sd)

    # Cascading emerald firefly lantern vines draping gracefully below the World-Tree boughs!
    for k in range(10):
        ang = (2.0 * math.pi * k) / 10.0 + 0.25
        vx = int(round(math.cos(ang) * 16.5))
        vz = int(round(math.sin(ang) * 16.5))
        for vy in range(38, 46):
            g.set(vx, vy, vz, L_EMERALD if vy == 38 else (FLOWER_AZ if vy == 41 else AZALEA))

    # 7. CENTRAL @CORE BOTANICAL GROVE + HYDROPONIC LABS + 20 REACHABLE CHESTS
    place_sanctum_core_altar(g, 0, 1, 0, "dendro", MOSS, COPPER, L_EMERALD)

    # South Botanical Museum Foyer Exhibits
    for side in (-1, 1):
        g.set(side * 8, 1, 34, fdir("reception_counter", "south"))
        g.set(side * 10, 1, 26, fdir("bio_incubator_dome", "south"))
        g.set(side * 6, 1, 26, PLANTER)
        g.set(side * 8, 1, 44, fdir("bench_museum", "south"))

    # West Hydroponic Seed-Vault Greenhouse Wing (x = -56..-36)
    for x in range(-54, -36, 4):
        g.set(x, 1, -10, PLANTER)
        g.set(x, 1, 10, PLANTER)
        g.set(x, 1, -6, fdir("bio_incubator_dome", "south"))
    furnish_standard_lab_cluster(g, -56, 1, -14, -38, 14, facing_in="south")

    # East Supercritical Bio-Freeze-Dryer Lab Wing (x = 36..56)
    furnish_standard_lab_cluster(g, 38, 1, -14, 56, 14, facing_in="south")
    for x in (42, 48, 54):
        g.set(x, 1, 10, fdir("sample_freezer_unit", "north"))
        g.set(x, 1, -6, fdir("specimen_tank", "south"))

    # North Botanical Seed-Vault Alcove
    for x in (-12, -6, 6, 12):
        g.set(x, 1, -30, fdir("bio_incubator_dome", "south"))

    # 20 Open-Front Chest Bays (all guaranteed 100% BFS reachable!)
    chest_specs = [
        # 4 South Botanical Foyer
        (-10, 1, 40, 3, 0),
        (10, 1, 40, 2, 0),
        (-12, 1, 24, 3, 0),
        (12, 1, 24, 2, 0),
        # 4 Central Grove Radial Exhibits
        (-14, 1, -8, 3, 0),
        (14, 1, -8, 2, 0),
        (-14, 1, 8, 3, 0),
        (14, 1, 8, 2, 0),
        # 4 West Hydroponic Seed-Vault Wing
        (-52, 1, 8, 0, 1),
        (-42, 1, 8, 0, 1),
        (-52, 1, -8, 1, 0),
        (-42, 1, -8, 1, 2),
        # 4 East Bio-Freeze-Dryer Lab Wing
        (42, 1, 8, 0, 1),
        (52, 1, 8, 0, 1),
        (42, 1, -8, 1, 0),
        (52, 1, -8, 1, 2),
        # 4 Upper Canopy Ring Mezzanine Overlook Chests (y=12!)
        (-24, 12, -6, 3, 0),
        (24, 12, -6, 2, 0),
        (-10, 12, -24, 1, 2),
        (10, 12, -24, 1, 2),
    ]
    for cx, cy, cz, fo, kind in chest_specs:
        place_open_chest_bay(g, cx, cy, cz, fo, kind, FLOOR_L, COPPER, EMB)

    clear_boxes = [
        (-16, 1, 42, 16, 20, 62),  # South botanical pergola entrance
    ]
    clear_cylinders = [
        (0, 1, 0, 16, 16.0),
    ]

    return verify_and_export_institute(
        g,
        el_id="dendro",
        title_zh="UEG [木相] 螺旋生态温室世界树分研院 (Dendro Botanical Geodesic Arboretum)",
        entrance_pos=(0, 1, 56),
        clear_boxes=clear_boxes,
        clear_cylinders=clear_cylinders,
        aerial_cam=(116, 84, 128),
        front_cam=(16, 30, 152),
        cutaway_cam=(72, 54, 84),
        look_at=(0, 26, 0),
        front_target=(0, 30, 0),
        cutaway_target=(0, 3, 0),
        cutaway_y=9,
        floorplan_y=1,
        sky_top=(18, 48, 44),
        sky_bot=(106, 174, 130),
    )


# =============================================================================
# 4. OPTICO — UEG [光相] 黄金日晷镜阵光棱分研院 (Optico Solar Heliostat Observatory)
# =============================================================================

def _draw_heliostat_dish(
    g: VoxelGrid,
    cx: int,
    cy: int,
    cz: int,
    target: Tuple[float, float, float],
    dish_radius: float,
    pedestal_mat: str,
    rim_mat: str,
    copper_mat: str,
    mirror_w: str,
    mirror_y: str,
    glow_mat: str,
    amber_mat: str,
) -> None:
    """Sculpt a mathematically tilted concave 3D parabolic solar-mirror heliostat aimed at `target`."""
    # Pedestal & gimbal fork from y=1 up to dish pivot (cy)
    g.cylinder(cx, 1, cz, cy - 3, 2.2, 0.0, pedestal_mat)
    g.cylinder(cx, 1, cz, 2, 3.2, 0.0, rim_mat)
    g.cylinder(cx, cy - 2, cz, cy - 1, 1.5, 0.0, copper_mat)

    # Compute unit normal vector N pointing directly from dish center to central beacon receiver!
    vx, vy, vz = target[0] - cx, target[1] - cy, target[2] - cz
    vlen = max(1e-5, math.sqrt(vx * vx + vy * vy + vz * vz))
    nx, ny, nz = vx / vlen, vy / vlen, vz / vlen

    # Construct orthonormal basis (U, V) on the mirror tangent plane
    # U = normalize(cross((0,1,0), N))
    ux, uy, uz = nz, 0.0, -nx
    ulen = max(1e-5, math.hypot(ux, uz))
    ux, uz = ux / ulen, uz / ulen
    # V = cross(N, U)
    vx2 = ny * uz - nz * uy
    vy2 = nz * ux - nx * uz
    vz2 = nx * uy - ny * ux

    steps = int(math.ceil(dish_radius * 2.4))
    for iu in range(-steps, steps + 1):
        u = (iu / steps) * dish_radius
        for iv in range(-steps, steps + 1):
            v = (iv / steps) * dish_radius
            r = math.hypot(u, v)
            if r > dish_radius:
                continue
            # Concave parabolic dish depth along normal N
            depth = 0.075 * (r * r)
            # Back structural shell (1 block behind mirror face)
            px = int(round(cx + ux * u + vx2 * v + nx * depth))
            py = int(round(cy + uy * u + vy2 * v + ny * depth))
            pz = int(round(cz + uz * u + vz2 * v + nz * depth))
            bx = int(round(cx + ux * u + vx2 * v + nx * (depth - 1.1)))
            by = int(round(cy + uy * u + vy2 * v + ny * (depth - 1.1)))
            bz = int(round(cz + uz * u + vz2 * v + nz * (depth - 1.1)))
            if r >= dish_radius - 1.1:
                g.set(px, py, pz, rim_mat)
                g.set(bx, by, bz, copper_mat)
            elif r <= 1.5:
                g.set(px, py, pz, glow_mat)
                g.set(bx, by, bz, rim_mat)
            else:
                # Radiant solar-mirror checkerboard facets
                is_spoke = (abs(u) < 0.7 or abs(v) < 0.7)
                mat = amber_mat if is_spoke else (mirror_y if (iu + iv) % 3 == 0 else mirror_w)
                g.set(px, py, pz, mat)
                g.set(bx, by, bz, pedestal_mat)

    # Focal collector needle projecting slightly out in front of the dish center
    for s in range(1, 5):
        fx = int(round(cx + nx * (s + 0.8)))
        fy = int(round(cy + ny * (s + 0.8)))
        fz = int(round(cz + nz * (s + 0.8)))
        g.set(fx, fy, fz, glow_mat if s == 4 else rim_mat)


def build_optico() -> Tuple[pathlib.Path, pathlib.Path, int]:
    print("\n[4/4] Building institute_optico (Optico Solar Heliostat Observatory)...")
    g = VoxelGrid(-66, -16, -66, 66, 72, 66)

    CERAMIC = ueg("ceramic_wall")
    FLUTED = ueg("ceramic_fluted_pillar")
    FLOOR_L = ueg("floor_tile_light")
    COPPER = ueg("copper_cladding")
    L_AMBER = ueg("light_strip_amber")
    L_CYAN = ueg("light_strip_cyan")
    HOURGLASS = ueg("hourglass_emblem_tile")
    GOLD = "minecraft:gold_block"
    GLOW = "minecraft:glowstone"
    G_WHITE = "minecraft:white_stained_glass"
    G_YELLOW = "minecraft:yellow_stained_glass"
    AETHER = "annihilation:aether_crystal_block"
    ANTIGRAV = ueg("antigrav_coil")
    EMB = emblem("optico")

    # 1. SLEEK FLOATING AETHER UNDERSIDE ANTI-GRAVITY THRUSTER KEEL (y = -15..0!)
    # Dramatic inverted-lotus stepped hull tapering gracefully down to a radiant Aether resonance keel
    under_profile = [
        # (y, r_out, mat, ring_mat)
        (0, 52.5, FLOOR_L, GOLD),
        (-1, 51.0, CERAMIC, COPPER),
        (-2, 46.5, CERAMIC, GOLD),
        (-3, 41.5, COPPER, L_AMBER),
        (-4, 36.0, CERAMIC, L_CYAN),
        (-5, 30.5, CERAMIC, GOLD),
        (-6, 25.0, COPPER, L_AMBER),
        (-7, 20.0, CERAMIC, L_CYAN),
        (-8, 15.5, GOLD, L_AMBER),
        (-9, 12.0, CERAMIC, AETHER),
        (-10, 9.0, GOLD, L_CYAN),
        (-11, 6.5, AETHER, GLOW),
        (-12, 4.5, GOLD, L_CYAN),
        (-13, 3.0, AETHER, GLOW),
        (-14, 1.8, GLOW, AETHER),
        (-15, 0.8, AETHER, AETHER),
    ]
    for y, ro, mat, rmat in under_profile:
        g.cylinder(0, y, 0, y, ro, 0.0, mat)
        if ro > 3.5:
            g.cylinder(0, y, 0, y, ro + 0.4, ro - 1.5, rmat)

    # 8 Perimeter Anti-Gravity Thruster Pods under the outer amphitheater ring (y = -8..-1)
    for k in range(8):
        ang = (2.0 * math.pi * k) / 8.0 + math.pi / 8.0
        tx = int(round(math.cos(ang) * 44.0))
        tz = int(round(math.sin(ang) * 44.0))
        g.cylinder(tx, -4, tz, -1, 4.4, 0.0, CERAMIC)
        g.cylinder(tx, -5, tz, -5, 3.5, 0.0, GOLD)
        g.cylinder(tx, -6, tz, -6, 2.6, 0.0, L_CYAN)
        g.cylinder(tx, -7, tz, -7, 1.8, 0.0, ANTIGRAV)
        g.set(tx, -8, tz, AETHER)
        g.set(tx, -9, tz, L_CYAN)

    # South Floating Ceremonial Sun-Bridge Approach (z = 48..62, y = -3..0)
    g.fill(-12, -1, 46, 12, 0, 62, FLOOR_L)
    g.fill(-10, -2, 48, 10, -2, 60, CERAMIC)
    g.fill(-7, -3, 50, 7, -3, 58, GOLD)
    g.fill(-12, 0, 48, -11, 0, 62, GOLD)
    g.fill(11, 0, 48, 12, 0, 62, GOLD)
    g.fill(-2, 0, 46, 2, 0, 62, L_AMBER)

    # Radiant Sun-Dial Azimuth Floor Inlays across the grand circular amphitheater (y=0)
    for k in range(16):
        ang = (2.0 * math.pi * k) / 16.0
        for r in range(8, 52):
            rx = int(round(math.cos(ang) * r))
            rz = int(round(math.sin(ang) * r))
            use = GOLD if (k % 2 == 0) else HOURGLASS
            if r % 8 == 0:
                use = L_AMBER
            g.set(rx, 0, rz, use)
    g.cylinder(0, 0, 0, 0, 38.0, 37.0, GOLD)
    g.cylinder(0, 0, 0, 0, 17.5, 16.5, L_AMBER)

    # 2. STEPPED WHITE-AND-GOLD AMPHITHEATER RING & COLONNADE PAVILIONS (y=1..14)
    # Outer amphitheater low sculptural balustrade around r=51..52.5 (open at South sun-bridge!)
    for dx in range(-54, 55):
        for dz in range(-54, 55):
            d = math.hypot(dx, dz)
            if 51.0 <= d <= 52.6:
                if dz > 46 and abs(dx) <= 12:
                    continue
                ang = math.atan2(dz, dx)
                on_post = abs(math.sin(ang * 8.0)) < 0.10
                g.set(dx, 1, dz, GOLD if on_post else CERAMIC)
                g.set(dx, 2, dz, L_AMBER if on_post else fdir("glass_railing", "south"))
                if on_post:
                    g.set(dx, 3, dz, GLOW)

    # Inner Sun-Prism Cleanroom & Colonnade Rotunda (r = 35..37, y = 1..11)
    for y in range(1, 12):
        for dx in range(-38, 39):
            for dz in range(-38, 39):
                d = math.hypot(dx, dz)
                if 34.8 <= d <= 37.2:
                    # 4 wide cardinal ceremonial colonnade portals (N, S, E, W)
                    if abs(dx) <= 10 or abs(dz) <= 10:
                        if y <= 9:
                            continue
                    ang = math.atan2(dz, dx)
                    on_col = abs(math.sin(ang * 8.0)) < 0.14
                    if y == 11:
                        g.set(dx, y, dz, GOLD if on_col else CERAMIC)
                    elif y == 10:
                        g.set(dx, y, dz, L_AMBER if not on_col else COPPER)
                    elif on_col:
                        g.set(dx, y, dz, FLUTED)
                    else:
                        g.set(dx, y, dz, G_YELLOW if (y == 5 or y == 6) else G_WHITE)

    # Sculpted Fluted Ceramic Colonnade Portico on South Bridge (z = 48..60)
    for side in (-1, 1):
        for bz in (48, 54, 60):
            g.fill(side * 10, 1, bz, side * 11, 10, bz + 1, FLUTED)
            g.fill(side * 10, 11, bz, side * 11, 11, bz + 1, GOLD)
            g.set(side * 10, 12, bz, L_AMBER)
        g.set(side * 10, 5, 61, EMB)
        g.set(side * 8, 1, 61, fdir("beacon_bollard", "south"))
    draw_parabolic_arch(g, -11, 59, 11, 59, 10, 17, 2, CERAMIC, GOLD)

    # Upper Heliodome Observation Ring Mezzanine (y=11, r=18..36, open central sun-prism atrium r < 18!)
    for dx in range(-37, 38):
        for dz in range(-37, 38):
            d = math.hypot(dx, dz)
            if 18.0 <= d <= 36.2:
                # Keep South ceremonial sightline grand and open
                if dz > 22 and abs(dx) < 11:
                    continue
                g.set(dx, 10, dz, FLOOR_L if d < 34.5 else GOLD)
                if 18.0 <= d <= 19.2:
                    g.set(dx, 11, dz, fdir("glass_railing", "south"))
    g.cylinder(0, 11, 0, 16, 34.5, 19.2, AIR)

    # Dual Graceful Staircases (ground y=1 -> Upper Heliodome Ring y=11!)
    draw_stair_flight(g, -20, 1, 20, 0, -1, 10, 2, CERAMIC, GOLD, fdir("glass_railing", "west"))
    draw_stair_flight(g, 20, 1, 20, 0, -1, 10, 2, CERAMIC, GOLD, fdir("glass_railing", "east"))
    for side in (-1, 1):
        g.fill(side * 20 - 3, 10, 6, side * 20 + 3, 10, 10, FLOOR_L)
        g.fill(side * 20 - 3, 11, 6, side * 20 + 3, 16, 12, AIR)

    # 3. 8 ANGLED PARABOLIC SOLAR-MIRROR HELIOSTAT DISHES (at r=45, every 45° offset by 22.5°!)
    receiver_pos = (0.0, 48.0, 0.0)
    for k in range(8):
        ang = (2.0 * math.pi * k) / 8.0 + math.pi / 8.0
        hx = int(round(math.cos(ang) * 45.0))
        hz = int(round(math.sin(ang) * 45.0))
        _draw_heliostat_dish(
            g,
            cx=hx,
            cy=10,
            cz=hz,
            target=receiver_pos,
            dish_radius=8.0,
            pedestal_mat=CERAMIC,
            rim_mat=GOLD,
            copper_mat=COPPER,
            mirror_w=G_WHITE,
            mirror_y=G_YELLOW,
            glow_mat=GLOW,
            amber_mat=L_AMBER,
        )

    # 4. 4 SLENDER MONUMENTAL PARABOLIC LIGHT-ARCHES (`draw_parabolic_arch`!)
    # Spanning cardinally & framing the soaring central beacon spire up to y=56!
    draw_parabolic_arch(g, -34, 0, 34, 0, 10, 57, 2, CERAMIC, GOLD)
    draw_parabolic_arch(g, 0, -34, 0, 34, 10, 57, 2, CERAMIC, GOLD)
    # 4 Golden arch anchor piers on the upper deck
    for ax, az in ((-34, 0), (34, 0), (0, -34), (0, 34)):
        g.cylinder(ax, 1, az, 12, 2.4, 0.0, FLUTED)
        g.cylinder(ax, 11, az, 12, 2.8, 0.0, GOLD)

    # 5. SOARING CENTRAL WHITE-CERAMIC & GOLD CRYSTAL BEACON SPIRE (y = 14..70!)
    # Clerestory Light Drum hovering cleanly on 8 slender fluted columns around the central atrium (r=16)
    for k in range(8):
        ang = (2.0 * math.pi * k) / 8.0 + math.pi / 8.0
        px = int(round(math.cos(ang) * 16.5))
        pz = int(round(math.sin(ang) * 16.5))
        g.fill(px - 1, 1, pz - 1, px + 1, 18, pz + 1, FLUTED)
        g.set(px, 11, pz, GOLD)
        g.set(px, 15, pz, L_AMBER)
    # Radiant Stepped Skylight Lantern Tower (y = 16..40, tapering r = 17 -> 7)
    for dy in range(0, 25):
        y = 16 + dy
        t = dy / 24.0
        ro = 17.5 * (1.0 - 0.58 * (t ** 0.85))
        ri = max(0.0, ro - 2.0)
        is_ring = (dy in (0, 6, 12, 18, 24))
        ir = int(math.ceil(ro)) + 1
        for dx in range(-ir, ir + 1):
            for dz in range(-ir, ir + 1):
                d = math.hypot(dx, dz)
                if ri <= d <= ro + 0.3:
                    ang = math.atan2(dz, dx)
                    on_rib = abs(math.sin(ang * 4.0)) < 0.16
                    if is_ring:
                        g.set(dx, y, dz, GOLD if dy % 12 == 0 else L_AMBER)
                    elif on_rib:
                        g.set(dx, y, dz, CERAMIC if dy % 2 == 0 else COPPER)
                    else:
                        g.set(dx, y, dz, G_YELLOW if dy % 4 == 2 else G_WHITE)
                elif d < ri - 0.2:
                    g.set(dx, y, dz, AIR)

    # Solar Prism Crystal Receiver Chamber (y = 40..56) — Giant Glowing Aether & Gold Octahedron + Orbiting Focal Halo!
    g.cylinder(0, 40, 0, 41, 8.6, 5.2, GOLD)
    g.cylinder(0, 48, 0, 48, 10.6, 8.8, GOLD)  # Equatorial solar-collector halo ring
    g.cylinder(0, 48, 0, 48, 11.2, 10.4, L_AMBER)
    g.cylinder(0, 55, 0, 56, 7.8, 4.8, GOLD)
    # 4 corner gold prism cage struts
    for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
        g.fill(sx * 5, 41, sz * 5, sx * 6, 55, sz * 6, CERAMIC)
        g.set(sx * 6, 48, sz * 6, L_AMBER)
    # Giant radiant faceted prism crystal hovering inside the cage (y=42..54)
    for dy in range(-6, 7):
        y = 48 + dy
        rad = max(0.8, 5.2 - abs(dy) * 0.78)
        g.cylinder(0, y, 0, y, rad, 0.0, AETHER if abs(dy) % 2 == 0 else GLOW)
        if abs(dy) <= 2:
            g.cylinder(0, y, 0, y, rad + 0.8, rad, GOLD if dy == 0 else G_YELLOW)

    # Soaring Needle-Fine Gilded Beacon Finial (y = 57..70!)
    g.cone(0, 57, 0, 64, 4.2, 1.0, CERAMIC)
    g.cylinder(0, 59, 0, 59, 5.4, 3.6, GOLD)
    g.cylinder(0, 62, 0, 62, 3.8, 2.2, L_AMBER)
    g.fill(0, 64, 0, 0, 70, 0, GOLD)
    g.set(0, 66, 0, AETHER)
    g.set(0, 68, 0, L_CYAN)
    g.set(0, 71, 0, GLOW)

    # 6. CENTRAL @CORE SUN-PRISM GALLERY + OPTICAL CLEANROOMS + 20 REACHABLE CHESTS
    place_sanctum_core_altar(g, 0, 1, 0, "optico", FLOOR_L, GOLD, L_AMBER)

    # Central gallery ceremonial astronomical instruments
    for dx, dz in ((-9, 9), (9, 9), (-9, -9), (9, -9)):
        g.set(dx, 1, dz, fdir("element_orrery", "south"))
    g.set(0, 1, 22, fdir("star_map_table", "south"))
    for side in (-1, 1):
        g.set(side * 7, 1, 30, fdir("reception_counter", "south"))
        g.set(side * 7, 1, 42, fdir("bench_museum", "south"))

    # Interior glazed cleanroom partition walls framing West Crystal Cleanroom & East Optical Wing (clear of stairs at x=±20!)
    for side in (-1, 1):
        g.fill(side * 24, 1, -12, side * 34, 9, -12, CERAMIC)
        g.fill(side * 25, 2, -12, side * 33, 7, -12, G_WHITE)
        g.fill(side * 24, 1, 12, side * 34, 9, 12, CERAMIC)
        g.fill(side * 25, 2, 12, side * 33, 7, 12, G_WHITE)

    # West Czochralski Crystal Cleanroom (x = -32..-18, z = -12..12)
    furnish_standard_lab_cluster(g, -32, 1, -12, -18, 12, facing_in="south")
    for z in (-6, 0, 6):
        g.set(-26, 1, z, fdir("crystal_cluster_display", "east"))

    # East Laser-Interferometer Optical Wing (x = 18..32, z = -12..12)
    furnish_standard_lab_cluster(g, 18, 1, -12, 32, 12, facing_in="south")
    for z in (-6, 0, 6):
        g.set(26, 1, z, fdir("laser_optics_bench", "west"))

    # North Solar-Spectrum Archive Rotunda
    for x in (-10, -4, 4, 10):
        g.set(x, 1, -28, fdir("data_archive_shelf", "south"))
    g.set(0, 1, -24, fdir("archival_blackbox_pedestal", "south"))

    # 20 Open-Front Chest Bays (all guaranteed 100% BFS reachable!)
    chest_specs = [
        # 4 South Ceremonial Sun-Bridge Foyer
        (-9, 1, 36, 3, 0),
        (9, 1, 36, 2, 0),
        (-12, 1, 22, 3, 0),
        (12, 1, 22, 2, 0),
        # 4 Central Sun-Prism Gallery
        (-11, 1, -4, 3, 0),
        (11, 1, -4, 2, 0),
        (-11, 1, 4, 3, 0),
        (11, 1, 4, 2, 0),
        # 3 West Czochralski Crystal Cleanroom
        (-28, 1, 8, 0, 1),
        (-22, 1, 8, 0, 1),
        (-28, 1, -8, 1, 2),
        # 3 East Laser-Interferometer Wing
        (22, 1, 8, 0, 1),
        (28, 1, 8, 0, 1),
        (28, 1, -8, 1, 2),
        # 2 North Solar-Spectrum Archive Vault
        (-8, 1, -22, 1, 2),
        (8, 1, -22, 1, 2),
        # 4 Upper Heliodome Observation Ring Chests (y=11!)
        (-25, 11, -6, 3, 0),
        (25, 11, -6, 2, 0),
        (-10, 11, -25, 1, 2),
        (10, 11, -25, 1, 2),
    ]
    for cx, cy, cz, fo, kind in chest_specs:
        place_open_chest_bay(g, cx, cy, cz, fo, kind, FLOOR_L, GOLD, EMB)

    clear_boxes = [
        (-14, 1, 46, 14, 22, 64),  # South floating sun-bridge portico
    ]
    clear_cylinders = [
        (0, 1, 0, 16, 16.0),
        (0, -16, 0, -1, 54.0),     # Ensure clean floating sky beneath anti-gravity keel!
    ]

    return verify_and_export_institute(
        g,
        el_id="optico",
        title_zh="UEG [光相] 黄金日晷镜阵光棱分研院 (Optico Solar Heliostat Observatory)",
        entrance_pos=(0, 1, 58),
        clear_boxes=clear_boxes,
        clear_cylinders=clear_cylinders,
        aerial_cam=(116, 82, 128),
        front_cam=(18, 10, 162),
        cutaway_cam=(72, 54, 84),
        look_at=(0, 22, 0),
        front_target=(0, 22, 0),
        cutaway_target=(0, 3, 0),
        cutaway_y=8,
        floorplan_y=1,
        sky_top=(20, 32, 66),
        sky_bot=(116, 146, 198),
    )


# =============================================================================
# Registry & CLI Entrypoint
# =============================================================================

BUILDERS: Dict[str, Callable[[], Tuple[pathlib.Path, pathlib.Path, int]]] = {
    "anemo": build_anemo,
    "geo": build_geo,
    "dendro": build_dendro,
    "optico": build_optico,
}


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(description="Build & verify the 4 E4 Matter-Phase Super Research Institutes.")
    parser.add_argument(
        "--only",
        type=str,
        default="",
        help="Comma-separated subset of institutes to build (e.g. anemo,geo).",
    )
    args = parser.parse_args(argv)

    targets = [k.strip().lower() for k in args.only.split(",") if k.strip()] if args.only else list(BUILDERS.keys())
    unknown = [t for t in targets if t not in BUILDERS]
    if unknown:
        print(f"ERROR: Unknown institute IDs: {unknown}. Valid: {list(BUILDERS.keys())}", file=sys.stderr)
        return 2

    print(f"=== E4 Matter-Phase Super Research Institutes Builder ({', '.join(targets)}) ===")
    for key in targets:
        BUILDERS[key]()
    print("\n=== ALL REQUESTED E4 INSTITUTES BUILT, VERIFIED & RENDERED ===")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
