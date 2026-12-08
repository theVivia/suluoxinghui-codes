#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Shared high-craft parametric architectural toolkit & strict validator for all 11 bespoke
UEG Elemental Super Research Institutes (v6.0).
"""
from __future__ import annotations

import collections
import math
import pathlib
import sys
from typing import Iterable, List, Optional, Tuple

TOOLS_DIR = pathlib.Path(__file__).resolve().parent
if str(TOOLS_DIR) not in sys.path:
    sys.path.insert(0, str(TOOLS_DIR))

from ueg_decor_catalog import CATALOG_BY_ID
from voxel_studio import VoxelGrid, render_review_sheet

REPO = TOOLS_DIR.parent
OUT_MONUMENTS = REPO / "src/main/resources/data/annihilation/monuments"
ARTIFACT_DIR = pathlib.Path(
    r"C:\Users\29563\.gemini\antigravity-cli\brain\461b8c0c-0aab-4bb1-8aea-c3b36b831f2d"
)

AIR = "minecraft:air"
P_ACCENT = "@accent"
P_GLASS = "@glass"
P_CORE = "@core"

# Known extra mod blocks outside UEG_DECOR_CATALOG
VALID_EXTRA_MOD_BLOCKS = {
    "annihilation:aether_crystal_block",
    "annihilation:voidreach_alloy_block",
    "annihilation:starheart_alloy_block",
    "annihilation:thundervein_alloy_block",
    "annihilation:duskshade_alloy_block",
    "annihilation:annihilation_alloy_block",
    "annihilation:steel_block",
    "annihilation:magnetic_confinement_ring",
    "annihilation:singularity_stabilizer",
    "annihilation:aether_altar_core",
}

PASSABLE_KEYWORDS = (
    "air", "structure_void", "water", "carpet", "light_strip",
    "banner_stand", "velvet_stanchion", "ceiling_lamp", "neon_tube",
    "wall_sconce", "spot_floodlight", "security_camera", "emergency_alarm",
    "elevator_call_panel", "wall_monitor", "wall_timeline", "aether_chandelier",
    "wall_pipe", "ceiling_cable_tray", "lightning_rod", "chain",
)


def ueg(name: str) -> str:
    full_id = name if name.startswith("ueg_") else f"ueg_{name}"
    if full_id not in CATALOG_BY_ID:
        raise ValueError(f"Unknown UEG decor block: {full_id}")
    return f"annihilation:{full_id}"


def fdir(name: str, facing: str) -> str:
    full_id = name if name.startswith("ueg_") else f"ueg_{name}"
    row = CATALOG_BY_ID.get(full_id)
    if row is None:
        raise ValueError(f"Unknown UEG decor block: {full_id}")
    if facing not in ("north", "south", "east", "west"):
        raise ValueError(f"Invalid facing: {facing}")
    kind = row[4]
    if kind not in ("model3d", "stairs"):
        raise ValueError(f"Block {full_id} (kind={kind}) does not support [facing=...]")
    return f"annihilation:{full_id}[facing={facing}]"


def adir(name: str, axis: str) -> str:
    full_id = name if name.startswith("ueg_") else f"ueg_{name}"
    row = CATALOG_BY_ID.get(full_id)
    if row is None:
        raise ValueError(f"Unknown UEG decor block: {full_id}")
    if axis not in ("x", "y", "z"):
        raise ValueError(f"Invalid axis: {axis}")
    kind = row[4]
    if kind not in ("pillar", "pillar_model"):
        raise ValueError(f"Block {full_id} (kind={kind}) does not support [axis=...]")
    return f"annihilation:{full_id}[axis={axis}]"


def emblem(el_id: str) -> str:
    return ueg(f"emblem_{el_id}")


# =========================================================================
# Parametric 3D Architectural Primitives
# =========================================================================

def draw_hyperbolic_tower(
    g: VoxelGrid,
    cx: int,
    y0: int,
    cz: int,
    height: int,
    r_bot: float,
    r_waist: float,
    r_top: float,
    wall_mat: str,
    rib_mat: str,
    ring_mat: str,
    glow_mat: str,
    num_ribs: int = 8,
    hollow: bool = True,
) -> None:
    """Sculptural hyperbolic industrial tower with vertical ribs, horizontal rings & glowing crown."""
    for dy in range(height + 1):
        t = dy / max(1, height)
        # Hyperbolic waist at t=0.62
        if t <= 0.62:
            u = t / 0.62
            r = r_bot + (r_waist - r_bot) * math.sin(u * math.pi * 0.5)
        else:
            u = (t - 0.62) / 0.38
            r = r_waist + (r_top - r_waist) * (1.0 - math.cos(u * math.pi * 0.5))
        r_in = max(0.0, r - 2.0) if hollow else 0.0
        is_ring = (dy == 0 or dy == height or dy % 8 == 0)
        mat = ring_mat if is_ring else wall_mat
        g.cylinder(cx, y0 + dy, cz, y0 + dy, r, r_in, mat)
        if hollow and r_in > 1.2:
            g.cylinder(cx, y0 + dy, cz, y0 + dy, r_in - 0.4, 0.0, AIR)
        # External vertical structural ribs
        for k in range(num_ribs):
            ang = (2.0 * math.pi * k) / num_ribs
            rx = int(round(cx + math.cos(ang) * (r + 0.5)))
            rz = int(round(cz + math.sin(ang) * (r + 0.5)))
            g.set(rx, y0 + dy, rz, glow_mat if (dy == height - 1 or dy % 12 == 6) else rib_mat)
    # Glowing upper crown ring
    g.cylinder(cx, y0 + height + 1, cz, y0 + height + 1, r_top + 0.6, max(0.0, r_top - 1.0), glow_mat)


def draw_parabolic_arch(
    g: VoxelGrid,
    x0: int,
    z0: int,
    x1: int,
    z1: int,
    y_base: int,
    y_peak: int,
    thickness: int,
    mat: str,
    accent: str,
) -> None:
    """3D parabolic structural arch rib spanning from (x0, y_base, z0) to (x1, y_base, z1)."""
    dist = max(1.0, math.hypot(x1 - x0, z1 - z0))
    steps = int(math.ceil(dist * 2.2))
    r = max(0, thickness // 2)
    for i in range(steps + 1):
        t = i / steps
        x = int(round(x0 + (x1 - x0) * t))
        z = int(round(z0 + (z1 - z0) * t))
        y = int(round(y_base + (y_peak - y_base) * (4.0 * t * (1.0 - t))))
        use = accent if (0.44 <= t <= 0.56 or i % 10 == 0) else mat
        g.fill(x - r, y - r, z - r, x + r, y + r, z + r, use)


def draw_hex_prism(
    g: VoxelGrid,
    cx: int,
    y0: int,
    cz: int,
    y1: int,
    radius: float,
    wall_thick: float,
    wall_mat: str,
    corner_mat: str,
    floor_mat: Optional[str] = None,
    roof_mat: Optional[str] = None,
    glass_mat: Optional[str] = None,
) -> None:
    """Crisp hexagonal prism hall/tower (true 6-sided geometry with corner pilasters & glass faces)."""
    ir = int(math.ceil(radius)) + 1
    s3 = math.sqrt(3.0) / 2.0
    for dx in range(-ir, ir + 1):
        for dz in range(-ir, ir + 1):
            # Hexagonal infinity-norm distance (flat sides on N/S, pointed on E/W)
            d_hex = max(abs(dz), abs(dx) * s3 + abs(dz) * 0.5)
            if d_hex > radius + 0.3:
                continue
            in_core = d_hex < (radius - wall_thick)
            on_corner = (
                abs(abs(dz) - (abs(dx) * s3 + abs(dz) * 0.5)) < 1.3
                or (abs(dz) < 1.4 and abs(dx) > radius * 0.8)
            )
            wx, wz = cx + dx, cz + dz
            if floor_mat is not None:
                g.set(wx, y0, wz, floor_mat)
            if roof_mat is not None:
                g.set(wx, y1, wz, roof_mat)
            for y in range(y0 + 1, y1):
                if in_core:
                    g.set(wx, y, wz, AIR)
                else:
                    if on_corner:
                        g.set(wx, y, wz, corner_mat)
                    elif glass_mat is not None and (y0 + 2 <= y <= y1 - 2) and (y - y0) % 5 != 0:
                        g.set(wx, y, wz, glass_mat)
                    else:
                        g.set(wx, y, wz, wall_mat)


def draw_stair_flight(
    g: VoxelGrid,
    start_x: int,
    start_y: int,
    start_z: int,
    step_dx: int,
    step_dz: int,
    steps: int,
    half_width: int,
    stair_mat: str,
    support_mat: str,
    rail_mat: Optional[str] = None,
) -> Tuple[int, int, int]:
    """
    Build a guaranteed 1:1 walkable staircase with automatic 5-block vertical headroom clearance.
    Returns the (end_x, end_y, end_z) landing coordinate.
    """
    # Perpendicular vector for width
    px, pz = -step_dz, step_dx
    for i in range(steps):
        cx = start_x + step_dx * i
        cy = start_y + i
        cz = start_z + step_dz * i
        for w in range(-half_width, half_width + 1):
            bx = cx + px * w
            bz = cz + pz * w
            # Solid tread + support below
            g.set(bx, cy, bz, stair_mat)
            g.set(bx, cy - 1, bz, support_mat)
            # Clear generous headroom above every step
            g.fill(bx, cy + 1, bz, bx, cy + 5, bz, AIR)
        if rail_mat is not None:
            for side in (-half_width - 1, half_width + 1):
                rx = cx + px * side
                rz = cz + pz * side
                g.set(rx, cy, rz, support_mat)
                g.set(rx, cy + 1, rz, rail_mat)
                g.fill(rx, cy + 2, rz, rx, cy + 5, rz, AIR)
    return (
        start_x + step_dx * steps,
        start_y + steps,
        start_z + step_dz * steps,
    )


def place_open_chest_bay(
    g: VoxelGrid,
    x: int,
    y: int,
    z: int,
    facing_ord: int,
    kind: int,
    pedestal_mat: str,
    accent_mat: str,
    emblem_mat: Optional[str] = None,
) -> None:
    """
    Place an open-front museum display chest on a lit pedestal, guaranteeing 3x3 walkable access
    in front of the chest (NEVER sealed behind glass!).
    facing_ord: 0=N(-z), 1=S(+z), 2=W(-x), 3=E(+x)
    """
    fdx, fdz = [(0, -1), (0, 1), (-1, 0), (1, 0)][facing_ord & 3]
    fname = ["north", "south", "west", "east"][facing_ord & 3]
    # Floor plinth beneath chest + air around chest & access tile
    g.set(x, y - 1, z, pedestal_mat)
    g.fill(x, y, z, x, y + 3, z, AIR)
    # Front access space (2 blocks deep, 3 blocks tall) guaranteed open air & solid floor
    for dist in (1, 2):
        ax, az = x + fdx * dist, z + fdz * dist
        if g.get(ax, y - 1, az) == AIR:
            g.set(ax, y - 1, az, pedestal_mat)
        g.fill(ax, y, az, ax, y + 3, az, AIR)
    # Back accent backdrop & emblem
    bx, bz = x - fdx, z - fdz
    g.set(bx, y, bz, accent_mat)
    g.set(bx, y + 1, bz, emblem_mat if emblem_mat else accent_mat)
    g.set(bx, y + 2, bz, ueg("light_strip_cyan"))
    # Plaque beside chest on open side
    px, pz = -fdz, fdx
    g.set(x + px, y, z + pz, fdir("museum_plaque", fname))
    g.add_chest(x, y, z, facing_ord, kind)


def place_sanctum_core_altar(
    g: VoxelGrid,
    cx: int,
    cy: int,
    cz: int,
    el_id: str,
    ring_mat: str,
    accent_mat: str,
    light_mat: str,
) -> None:
    """Place the single ceremonial @core block on a clean stepped walkable dais with 4m+ headroom."""
    g.cylinder(cx, cy - 1, cz, cy - 1, 5.2, 0.0, ring_mat)
    g.cylinder(cx, cy, cz, cy, 3.2, 0.0, accent_mat)
    g.cylinder(cx, cy, cz, cy, 2.0, 0.0, ring_mat)
    g.cylinder(cx, cy + 1, cz, cy + 6, 4.8, 0.0, AIR)
    g.set(cx, cy, cz, light_mat)
    g.set(cx, cy + 1, cz, P_CORE)
    # 4 cardinal emblem bollards around the dais (leaving wide open walkways)
    for dx, dz, fn in ((0, 4, "south"), (0, -4, "north"), (4, 0, "east"), (-4, 0, "west")):
        g.set(cx + dx, cy, cz + dz, emblem(el_id))
        g.set(cx + dx, cy + 1, cz + dz, fdir("beacon_bollard", fn))


def furnish_standard_lab_cluster(
    g: VoxelGrid,
    x0: int,
    y: int,
    z0: int,
    x1: int,
    z1: int,
    facing_in: str = "south",
) -> None:
    """Populate a rectangular lab room perimeter with rich 3D UEG lab furniture while keeping center walkable."""
    # Back wall equipment line
    wz = z0 + 1 if facing_in == "south" else z1 - 1
    equip = [
        "fume_hood", "lab_bench", "microscope_station", "centrifuge_rack",
        "spectrometer_unit", "glovebox_isolator", "server_rack", "console_desk",
        "laser_optics_bench", "sample_freezer_unit",
    ]
    idx = 0
    for x in range(x0 + 2, x1 - 1, 2):
        g.set(x, y, wz, fdir(equip[idx % len(equip)], facing_in))
        g.fill(x, y + 1, wz, x, y + 3, wz, AIR)
        idx += 1
    # Ceiling lamps
    for x in range(x0 + 3, x1 - 2, 5):
        for z in range(z0 + 3, z1 - 2, 5):
            if g.get(x, y + 4, z) == AIR:
                g.set(x, y + 4, z, fdir("ceiling_lamp", "south"))


# =========================================================================
# Strict Automated Validation + Blueprint Export + 4-Panel Review Render
# =========================================================================

def _is_passable(block_str: str) -> bool:
    if block_str == AIR or block_str == "minecraft:structure_void":
        return True
    base = block_str.split("[", 1)[0]
    for kw in PASSABLE_KEYWORDS:
        if kw in base:
            return True
    return False


def _is_walkable_stand(g: VoxelGrid, x: int, y: int, z: int) -> bool:
    below = g.get(x, y - 1, z)
    if _is_passable(below):
        return False
    return _is_passable(g.get(x, y, z)) and _is_passable(g.get(x, y + 1, z))


def validate_palette(g: VoxelGrid, label: str) -> None:
    bad: List[str] = []
    for raw in g.palette:
        if raw in (AIR, "minecraft:structure_void", P_ACCENT, P_GLASS, P_CORE):
            continue
        base = raw.split("[", 1)[0]
        if base.startswith("minecraft:"):
            continue
        if base.startswith("annihilation:"):
            if base in VALID_EXTRA_MOD_BLOCKS:
                continue
            short = base.split(":", 1)[1]
            row = CATALOG_BY_ID.get(short)
            if row is None:
                bad.append(f"Unknown block {raw}")
                continue
            if "[" in raw:
                props = raw.split("[", 1)[1].rstrip("]")
                kind = row[4]
                if "facing=" in props and kind not in ("model3d", "stairs"):
                    bad.append(f"Invalid facing on {raw} (kind={kind})")
                if "axis=" in props and kind not in ("pillar", "pillar_model"):
                    bad.append(f"Invalid axis on {raw} (kind={kind})")
        else:
            bad.append(f"Unexpected namespace {raw}")
    if bad:
        raise ValueError(f"[{label}] Invalid palette entries ({len(bad)}): {bad[:8]}")


def verify_reachability_full(
    g: VoxelGrid,
    start: Tuple[int, int, int],
    core_pos: Tuple[int, int, int],
    label: str,
) -> None:
    """3D BFS walkability verification from South entrance to EVERY chest AND the @core pedestal."""
    sx, sy, sz = start
    seed = None
    for dy in range(-2, 4):
        for r in range(0, 6):
            for dx in range(-r, r + 1):
                for dz in range(-r, r + 1):
                    if _is_walkable_stand(g, sx + dx, sy + dy, sz + dz):
                        seed = (sx + dx, sy + dy, sz + dz)
                        break
                if seed:
                    break
            if seed:
                break
        if seed:
            break
    if seed is None:
        raise RuntimeError(f"[{label}] No walkable entrance tile found near {start}!")

    visited = {seed}
    q = collections.deque([seed])
    while q:
        x, y, z = q.popleft()
        for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nx, nz = x + dx, z + dz
            for dy in (0, 1, -1, -2):
                ny = y + dy
                nxt = (nx, ny, nz)
                if nxt in visited:
                    continue
                if ny < g.min_y + 1 or ny > g.min_y + g.sy - 3:
                    continue
                if nx < g.min_x or nx >= g.min_x + g.sx or nz < g.min_z or nz >= g.min_z + g.sz:
                    continue
                if dy == 1 and not _is_passable(g.get(x, y + 2, z)):
                    continue
                if _is_walkable_stand(g, nx, ny, nz):
                    visited.add(nxt)
                    q.append(nxt)

    # Check every chest (player can interact from within manhattan/euclid <= 3.2 blocks)
    unreachable_chests = []
    for ch in g.chests:
        ok = False
        for dx in range(-3, 4):
            for dy in range(-2, 3):
                for dz in range(-3, 4):
                    if dx * dx + dy * dy + dz * dz <= 10 and (ch.x + dx, ch.y + dy, ch.z + dz) in visited:
                        ok = True
                        break
                if ok:
                    break
            if ok:
                break
        if not ok:
            unreachable_chests.append((ch.x, ch.y, ch.z))

    # Check @core pedestal reachability (within 4 blocks)
    cx, cy, cz = core_pos
    core_ok = False
    for dx in range(-4, 5):
        for dy in range(-3, 3):
            for dz in range(-4, 5):
                if dx * dx + dy * dy + dz * dz <= 18 and (cx + dx, cy + dy, cz + dz) in visited:
                    core_ok = True
                    break
            if core_ok:
                break
        if core_ok:
            break

    if unreachable_chests:
        raise RuntimeError(
            f"[{label}] {len(unreachable_chests)}/{len(g.chests)} chests UNREACHABLE from {seed}: {unreachable_chests[:8]}"
        )
    if not core_ok:
        raise RuntimeError(
            f"[{label}] @core at {core_pos} is UNREACHABLE from {seed} (visited {len(visited):,} tiles)!"
        )
    print(f"    [bfs-ok] {label}: {len(visited):,} walkable tiles | {len(g.chests)}/{len(g.chests)} chests & @core{core_pos} REACHABLE!")


def verify_and_export_institute(
    g: VoxelGrid,
    el_id: str,
    title_zh: str,
    entrance_pos: Tuple[int, int, int],
    clear_boxes: List[Tuple[int, int, int, int, int, int]],
    clear_cylinders: List[Tuple[int, int, int, int, float]],
    aerial_cam: Tuple[float, float, float] = (102, 78, 114),
    front_cam: Tuple[float, float, float] = (10, 26, 134),
    cutaway_cam: Tuple[float, float, float] = (74, 58, 84),
    look_at: Tuple[float, float, float] = (0, 14, 0),
    front_target: Tuple[float, float, float] = (0, 20, 0),
    cutaway_target: Tuple[float, float, float] = (0, 4, 0),
    cutaway_y: int = 12,
    floorplan_y: int = 1,
    sky_top: Tuple[int, int, int] = (16, 28, 52),
    sky_bot: Tuple[int, int, int] = (46, 74, 108),
) -> Tuple[pathlib.Path, pathlib.Path, int]:
    """Validate invariants, export .uegstruct blueprint, and render 4-panel 1920x1080 review sheet."""
    import numpy as np

    label = f"institute_{el_id}"
    # Deep themed interior furnishing pass (v6.0.1) BEFORE palette & 3D BFS validation
    from furnish_11_institutes import furnish_institute_deep
    furnish_institute_deep(g, el_id, entrance_pos)

    validate_palette(g, label)

    # Verify exactly 1 @core block
    core_pid = g.pal_map.get(P_CORE)
    if core_pid is None:
        raise RuntimeError(f"[{label}] Missing @core block!")
    coords = np.argwhere(g.data == core_pid)
    if len(coords) != 1:
        raise RuntimeError(f"[{label}] Expected exactly 1 @core block, found {len(coords)}!")
    iy, iz, ix = coords[0]
    core_pos = (int(ix + g.min_x), int(iy + g.min_y), int(iz + g.min_z))

    if len(g.chests) < 14:
        raise RuntimeError(f"[{label}] Expected >= 14 chests, found {len(g.chests)}")

    verify_reachability_full(g, entrance_pos, core_pos, label)

    out_struct = OUT_MONUMENTS / f"{label}.uegstruct"
    sz = g.export_uegstruct(out_struct, clear_boxes=clear_boxes, clear_cylinders=clear_cylinders)

    out_png = ARTIFACT_DIR / f"{label}_review.png"
    dt = render_review_sheet(
        g,
        title_zh,
        out_png,
        aerial_cam=aerial_cam,
        front_cam=front_cam,
        cutaway_cam=cutaway_cam,
        look_at=look_at,
        front_target=front_target,
        cutaway_target=cutaway_target,
        cutaway_y=cutaway_y,
        floorplan_y=floorplan_y,
        sky_top=sky_top,
        sky_bot=sky_bot,
    )
    print(f"  [OK] {label}: {g.non_air_count():,} blocks | {len(g.palette)} states | {len(g.chests)} chests | {sz/1024:.1f} KB | render {dt:.1f}s -> {out_png.name}")
    return out_struct, out_png, sz
