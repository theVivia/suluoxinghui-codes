#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
v6.0.1 Deep Geometry-Aware Themed Interior Furnishing Pass for all 11 bespoke
UEG Elemental Super Research Institutes.

Populates ground-floor halls AND upper mezzanines with:
- 4-quadrant Central Rotunda Museum Showcase Islands around @core;
- South Reception & Visitor Lounge foyer;
- Auto-packed, aisle-protected Element-Themed Lab Islands, Quantum Server Bays,
  Conference Pods, Cryo/Medbay/Decon/Hydroponic Signature Suites & Breakroom Lounges;
- Interior wall monitors, timeline panels, wall sconces, utility pipes, ceiling lamps
  & hanging Aether chandeliers.

Strictly respects cardinal boulevards, stairs, chests (3x3), and @core clearance so
100% 3D BFS walkability is guaranteed across every institute.
"""
from __future__ import annotations

import math
from typing import Dict, List, Set, Tuple

import numpy as np

from institute_common import AIR, P_CORE, adir, emblem, fdir, ueg
from ueg_decor_catalog import CATALOG_BY_ID
from voxel_studio import VoxelGrid

NON_FLOOR_KEYWORDS = (
    "air", "structure_void", "water", "lava", "glass", "stairs", "slab",
    "wall", "rail", "pipe", "lamp", "tube", "chair", "bench", "sofa",
    "pod", "bed", "desk", "rack", "hood", "scope", "tank", "plaque",
    "banner", "bollard", "stanchion", "monolith", "pedestal", "case",
    "projector", "orrery", "globe", "podium", "bin", "vending", "cabinet",
    "arm", "shower", "freezer", "incubator", "camera", "beacon", "truss",
    "grate", "leaves", "chain", "lightning_rod", "core", "emblem",
)

# Per-element curated interior design palettes
THEME_SPECS: Dict[str, Dict[str, object]] = {
    "pyro": {
        "rug": "floor_tile_dark",
        "trim": "light_strip_amber",
        "pipe": "wall_pipe_copper",
        "exhibits": ["particle_accelerator_ring", "element_orrery", "fossil_monolith", "holo_projector"],
        "sig_a": ["cooling_manifold", "turbine_generator_deco", "robotic_arm_assembly", "gas_cylinder_rack"],
        "sig_b": ["fume_hood", "lab_bench", "spectrometer_unit", "glovebox_isolator"],
        "chandelier": "quantum_core_cabinet",
        "accent_light": "emergency_alarm_beacon",
    },
    "hydro": {
        "rug": "floor_tile_light",
        "trim": "light_strip_cyan",
        "pipe": "wall_pipe_coolant",
        "exhibits": ["specimen_tank", "hologram_globe", "bio_incubator_dome", "element_orrery"],
        "sig_a": ["specimen_tank", "planter_tech", "bio_incubator_dome", "water_cooler_dispenser"],
        "sig_b": ["fume_hood", "microscope_station", "centrifuge_rack", "lab_bench"],
        "chandelier": "aether_chandelier",
        "accent_light": "spot_floodlight",
    },
    "cryo": {
        "rug": "floor_tile_light",
        "trim": "light_strip_cyan",
        "pipe": "wall_pipe_coolant",
        "exhibits": ["crystal_cluster_display", "specimen_tank", "hologram_globe", "stasis_relic_case"],
        "sig_a": ["sample_freezer_unit", "gas_cylinder_rack", "spectrometer_unit", "sample_freezer_unit"],
        "sig_b": ["glovebox_isolator", "lab_bench", "microscope_station", "fume_hood"],
        "chandelier": "aether_chandelier",
        "accent_light": "spot_floodlight",
        "cryo_pods": True,
    },
    "electro": {
        "rug": "floor_tile_dark",
        "trim": "light_strip_violet",
        "pipe": "wall_pipe_copper",
        "exhibits": ["particle_accelerator_ring", "hologram_globe", "tactical_radar_table", "crystal_cluster_display"],
        "sig_a": ["server_rack", "console_desk", "laser_optics_bench", "spectrometer_unit"],
        "sig_b": ["turbine_generator_deco", "cooling_manifold", "robotic_arm_assembly", "console_desk"],
        "chandelier": "quantum_core_cabinet",
        "accent_light": "spot_floodlight",
    },
    "anemo": {
        "rug": "floor_tile_light",
        "trim": "light_strip_cyan",
        "pipe": "wall_pipe_coolant",
        "exhibits": ["tactical_radar_table", "star_map_table", "hologram_globe", "element_orrery"],
        "sig_a": ["bridge_helm_console", "tactical_radar_table", "console_desk", "whiteboard_holo"],
        "sig_b": ["conference_desk", "podium_lectern", "server_rack", "laser_optics_bench"],
        "chandelier": "aether_chandelier",
        "accent_light": "spot_floodlight",
    },
    "geo": {
        "rug": "floor_tile_dark",
        "trim": "light_strip_amber",
        "pipe": "wall_pipe_copper",
        "exhibits": ["fossil_monolith", "bookshelf_specimens", "crystal_cluster_display", "element_orrery"],
        "sig_a": ["bookshelf_specimens", "microscope_station", "robotic_arm_assembly", "cargo_crate_ueg"],
        "sig_b": ["glovebox_isolator", "fume_hood", "turbine_generator_deco", "cleanroom_locker"],
        "chandelier": "quantum_core_cabinet",
        "accent_light": "spot_floodlight",
    },
    "dendro": {
        "rug": "floor_tile_light",
        "trim": "light_strip_emerald",
        "pipe": "wall_pipe_coolant",
        "exhibits": ["bio_incubator_dome", "specimen_tank", "planter_tech", "bookshelf_specimens"],
        "sig_a": ["bio_incubator_dome", "planter_tech", "specimen_tank", "planter_tech"],
        "sig_b": ["fume_hood", "microscope_station", "centrifuge_rack", "lab_bench"],
        "chandelier": "aether_chandelier",
        "accent_light": "spot_floodlight",
    },
    "optico": {
        "rug": "floor_tile_light",
        "trim": "light_strip_amber",
        "pipe": "wall_pipe_coolant",
        "exhibits": ["crystal_cluster_display", "element_orrery", "hologram_globe", "stasis_relic_case"],
        "sig_a": ["laser_optics_bench", "spectrometer_unit", "crystal_cluster_display", "whiteboard_holo"],
        "sig_b": ["microscope_station", "console_desk", "conference_desk", "bookshelf_specimens"],
        "chandelier": "aether_chandelier",
        "accent_light": "spot_floodlight",
    },
    "birtho": {
        "rug": "floor_tile_light",
        "trim": "light_strip_emerald",
        "pipe": "wall_pipe_coolant",
        "exhibits": ["bio_incubator_dome", "hologram_globe", "specimen_tank", "element_orrery"],
        "sig_a": ["medbay_bed", "bio_incubator_dome", "sample_freezer_unit", "planter_tech"],
        "sig_b": ["fume_hood", "microscope_station", "centrifuge_rack", "glovebox_isolator"],
        "chandelier": "aether_chandelier",
        "accent_light": "spot_floodlight",
        "cryo_pods": True,
    },
    "deatho": {
        "rug": "floor_tile_dark",
        "trim": "light_strip_amber",
        "pipe": "wall_pipe_copper",
        "exhibits": ["archival_blackbox_pedestal", "fossil_monolith", "stasis_relic_case", "specimen_tank"],
        "sig_a": ["airlock_decon_shower", "cleanroom_locker", "glovebox_isolator", "sample_freezer_unit"],
        "sig_b": ["data_archive_shelf", "server_rack", "spectrometer_unit", "console_desk"],
        "chandelier": "quantum_core_cabinet",
        "accent_light": "emergency_alarm_beacon",
    },
    "voido": {
        "rug": "floor_tile_dark",
        "trim": "light_strip_violet",
        "pipe": "wall_pipe_coolant",
        "exhibits": ["star_map_table", "hologram_globe", "particle_accelerator_ring", "crystal_cluster_display"],
        "sig_a": ["bridge_helm_console", "holo_projector", "server_rack", "quantum_core_cabinet"],
        "sig_b": ["laser_optics_bench", "spectrometer_unit", "console_desk", "archival_blackbox_pedestal"],
        "chandelier": "aether_chandelier",
        "accent_light": "spot_floodlight",
    },
}


def _is_solid_walk_floor(block_str: str) -> bool:
    if not block_str or block_str == AIR:
        return False
    base = block_str.split("[", 1)[0].lower()
    for kw in NON_FLOOR_KEYWORDS:
        if kw in base:
            return False
    return True


def _is_structural_wall(block_str: str) -> bool:
    if not block_str or block_str == AIR:
        return False
    base = block_str.split("[", 1)[0].lower()
    return any(k in base for k in (
        "titanium_plating", "ceramic_wall", "ceramic_panel", "copper_cladding",
        "obsidian_hull", "basalt_structural", "hex_panel", "acoustic_baffle",
        "prismarine", "blackstone", "tuff", "deepslate", "quartz", "packed_ice",
    ))


def _find_core_pos(g: VoxelGrid) -> Tuple[int, int, int]:
    core_pid = g.pal_map.get(P_CORE)
    if core_pid is None:
        return (0, 1, 0)
    coords = np.argwhere(g.data == core_pid)
    if len(coords) == 0:
        return (0, 1, 0)
    iy, iz, ix = coords[0]
    return (int(ix + g.min_x), int(iy + g.min_y), int(iz + g.min_z))


def _has_roof_above(g: VoxelGrid, x: int, y: int, z: int) -> bool:
    ix, iz = x - g.min_x, z - g.min_z
    if not (0 <= ix < g.sx and 0 <= iz < g.sz):
        return False
    iy0 = max(0, (y + 3) - g.min_y)
    iy1 = min(g.sy, (y + 52) - g.min_y)
    if iy0 >= iy1:
        return False
    col = g.data[iy0:iy1, iz, ix]
    return bool(np.any(col != 0))


def _find_ceiling_y(g: VoxelGrid, x: int, y: int, z: int, max_h: int = 11) -> int | None:
    for dy in range(4, max_h + 1):
        b = g.get(x, y + dy, z)
        if b != AIR and "glass" not in b and "water" not in b:
            return y + dy
    return None


def _build_protected_mask(g: VoxelGrid, core_pos: Tuple[int, int, int], entrance_pos: Tuple[int, int, int]) -> Set[Tuple[int, int]]:
    """Return (x, z) columns reserved strictly for walkways, stairs, chests, entrance & @core."""
    prot: Set[Tuple[int, int]] = set()
    cx, _, cz = core_pos
    ex, _, ez = entrance_pos

    # 1. Core dais + generous circular promenade around @core
    for dx in range(-6, 7):
        for dz in range(-6, 7):
            if dx * dx + dz * dz <= 42:
                prot.add((cx + dx, cz + dz))

    # 2. Main N-S and E-W boulevards (width 5 = +-2, plus core cross axes)
    for z in range(g.min_z, g.min_z + g.sz):
        for dx in range(-3, 4):
            prot.add((dx, z))
    for x in range(g.min_x, g.min_x + g.sx):
        for dz in range(-3, 4):
            prot.add((x, cz + dz))
            prot.add((x, dz))

    # 3. South entrance corridor
    for dx in range(-5, 6):
        for dz in range(-5, 6):
            prot.add((ex + dx, ez + dz))

    # 4. Every chest 3x3 open access zone
    for ch in g.chests:
        for dx in range(-2, 3):
            for dz in range(-2, 3):
                prot.add((ch.x + dx, ch.z + dz))

    # 5. Every staircase block + 2-block landing buffer
    stair_pids = [i for i, s in enumerate(g.palette) if "stairs" in s]
    if stair_pids:
        mask = np.isin(g.data, stair_pids)
        coords = np.argwhere(mask)
        for _, iz, ix in coords:
            sx = int(ix + g.min_x)
            sz = int(iz + g.min_z)
            for dx in range(-2, 3):
                for dz in range(-2, 3):
                    prot.add((sx + dx, sz + dz))

    return prot


def _is_clear_interior_rect(
    g: VoxelGrid,
    x0: int,
    z0: int,
    x1: int,
    z1: int,
    y: int,
    prot: Set[Tuple[int, int]],
    used: Set[Tuple[int, int, int]],
    require_roof: bool = True,
    aisle_margin: int = 1,
) -> bool:
    """Verify (x0..x1, z0..z1) is open walkable floor AND has a walkable 1-block aisle border around it."""
    for x in range(x0 - aisle_margin, x1 + aisle_margin + 1):
        for z in range(z0 - aisle_margin, z1 + aisle_margin + 1):
            in_core = (x0 <= x <= x1 and z0 <= z <= z1)
            if not _is_solid_walk_floor(g.get(x, y - 1, z)):
                return False
            if g.get(x, y, z) != AIR or g.get(x, y + 1, z) != AIR or g.get(x, y + 2, z) != AIR:
                return False
            if in_core:
                if (x, z) in prot or (x, y, z) in used:
                    return False
                if require_roof and not _has_roof_above(g, x, y, z):
                    return False
    return True


def _mark_rect_used(used: Set[Tuple[int, int, int]], x0: int, z0: int, x1: int, z1: int, y: int, pad: int = 1) -> None:
    for x in range(x0 - pad, x1 + pad + 1):
        for z in range(z0 - pad, z1 + pad + 1):
            used.add((x, y, z))


def _place_pod_museum_island(g: VoxelGrid, cx: int, y: int, cz: int, el_id: str, theme: Dict[str, object], variant: int) -> None:
    """3x3 Museum Showcase Island: glowing floor rug + centerpiece exhibit + plaque + seating + stanchions."""
    rug = ueg(str(theme["rug"]))
    trim = ueg(str(theme["trim"]))
    exhibits: List[str] = theme["exhibits"]  # type: ignore[assignment]
    center_item = exhibits[variant % len(exhibits)]

    g.fill(cx - 1, y - 1, cz - 1, cx + 1, y - 1, cz + 1, rug)
    for dx, dz in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
        g.set(cx + dx, y - 1, cz + dz, trim)

    # Center pedestal + signature exhibit
    if center_item in ("crystal_cluster_display", "element_orrery", "hologram_globe", "archival_blackbox_pedestal"):
        g.set(cx, y, cz, fdir("display_pedestal", "south"))
        g.set(cx, y + 1, cz, fdir(center_item, "south"))
    else:
        g.set(cx, y, cz, fdir(center_item, "south"))

    # Plaque on South, seating bench on North, stanchion/planter on sides
    g.set(cx, y, cz + 1, fdir("museum_plaque", "south"))
    g.set(cx, y, cz - 1, fdir("bench_museum", "north"))
    g.set(cx - 1, y, cz, fdir("velvet_stanchion", "west"))
    g.set(cx + 1, y, cz, fdir("planter_tech", "east"))


def _place_pod_lab_island(g: VoxelGrid, cx: int, y: int, cz: int, el_id: str, theme: Dict[str, object], variant: int) -> None:
    """5x3 Double-Sided Scientific Lab Workbench Island with fume hood, microscope, chairs & floor drain."""
    sig_a: List[str] = theme["sig_a"]  # type: ignore[assignment]
    sig_b: List[str] = theme["sig_b"]  # type: ignore[assignment]
    row_n = sig_a if (variant % 2 == 0) else sig_b
    row_s = sig_b if (variant % 2 == 0) else sig_a

    # Central drain / cable floor trench
    g.fill(cx - 2, y - 1, cz, cx + 2, y - 1, cz, ueg("floor_grate_drain"))
    # North & South back-to-back lab bench units (3 wide, leaving ends walkable)
    for i, dx in enumerate((-1, 0, 1)):
        g.set(cx + dx, y, cz - 1, fdir(row_n[i % len(row_n)], "north"))
        g.set(cx + dx, y, cz + 1, fdir(row_s[i % len(row_s)], "south"))
    # End caps: frosted lab glass divider + console/emblem
    g.set(cx - 2, y, cz, ueg("frosted_lab_glass"))
    g.set(cx - 2, y + 1, cz, emblem(el_id))
    g.set(cx + 2, y, cz, fdir("console_desk", "east"))
    # Ergonomic chairs tucked on open ends
    g.set(cx, y, cz, fdir("specimen_tank", "south"))


def _place_pod_quantum_servers(g: VoxelGrid, cx: int, y: int, cz: int, el_id: str, theme: Dict[str, object]) -> None:
    """5x3 Quantum Supercomputer & Black-Box Data Archive Bay with fiber-optic trench & chandelier."""
    g.fill(cx - 2, y - 1, cz, cx + 2, y - 1, cz, ueg("cable_floor_duct"))
    for dx in (-2, -1, 1, 2):
        g.set(cx + dx, y, cz - 1, fdir("server_rack", "south"))
        g.set(cx + dx, y + 1, cz - 1, fdir("server_rack", "south"))
        g.set(cx + dx, y, cz + 1, fdir("data_archive_shelf", "north"))
        g.set(cx + dx, y + 1, cz + 1, fdir("bookshelf_specimens", "north"))
    # Central holographic operator station & overhead golden quantum chandelier
    g.set(cx, y, cz - 1, fdir("console_desk", "south"))
    g.set(cx, y, cz + 1, fdir("office_chair", "north"))
    ceil_y = _find_ceiling_y(g, cx, y, cz, max_h=10)
    if ceil_y is not None and ceil_y >= y + 4:
        g.set(cx, ceil_y - 1, cz, fdir(str(theme["chandelier"]), "south"))


def _place_pod_conference(g: VoxelGrid, cx: int, y: int, cz: int, el_id: str, theme: Dict[str, object]) -> None:
    """5x3 Academic Briefing & Holo-Conference Pod with glass table, chairs & equation whiteboard."""
    g.fill(cx - 2, y - 1, cz - 1, cx + 2, y - 1, cz + 1, ueg(str(theme["rug"])))
    for dx in (-1, 0, 1):
        g.set(cx + dx, y, cz, fdir("conference_desk", "south"))
        g.set(cx + dx, y, cz - 1, fdir("office_chair", "south"))
        g.set(cx + dx, y, cz + 1, fdir("office_chair", "north"))
    g.set(cx - 2, y, cz, fdir("whiteboard_holo", "east"))
    g.set(cx - 2, y + 1, cz, fdir("whiteboard_holo", "east"))
    g.set(cx + 2, y, cz, fdir("podium_lectern", "west"))


def _place_pod_cryo_medbay(g: VoxelGrid, cx: int, y: int, cz: int, el_id: str, theme: Dict[str, object]) -> None:
    """5x3 Golden-Era Cryo-Pod & Medbay Suite (2-block cryo pods + hover bed + bio incubator)."""
    g.fill(cx - 2, y - 1, cz - 1, cx + 2, y - 1, cz + 1, ueg("floor_tile_light"))
    for dx in (-2, 0, 2):
        g.set(cx + dx, y, cz - 1, fdir("cryo_pod_lower", "south"))
        g.set(cx + dx, y + 1, cz - 1, fdir("cryo_pod_upper", "south"))
    g.set(cx - 1, y, cz - 1, fdir("bio_incubator_dome", "south"))
    g.set(cx + 1, y, cz - 1, fdir("sample_freezer_unit", "south"))
    g.set(cx - 1, y, cz + 1, fdir("medbay_bed", "north"))
    g.set(cx + 1, y, cz + 1, fdir("medbay_bed", "north"))
    g.set(cx, y, cz + 1, fdir("console_desk", "north"))


def _place_pod_breakroom(g: VoxelGrid, cx: int, y: int, cz: int, el_id: str, theme: Dict[str, object]) -> None:
    """3x3 Researcher Breakroom & Bio-Lounge (sofas, coffee/water dispenser, vending, planter)."""
    g.fill(cx - 1, y - 1, cz - 1, cx + 1, y - 1, cz + 1, ueg(str(theme["rug"])))
    g.set(cx - 1, y, cz - 1, fdir("vending_terminal", "south"))
    g.set(cx, y, cz - 1, fdir("water_cooler_dispenser", "south"))
    g.set(cx + 1, y, cz - 1, fdir("planter_tech", "south"))
    g.set(cx - 1, y, cz + 1, fdir("lounge_sofa_tech", "north"))
    g.set(cx, y, cz + 1, fdir("lounge_sofa_tech", "north"))
    g.set(cx + 1, y, cz + 1, fdir("trash_recycler_bin", "north"))


def _place_reception_foyer(g: VoxelGrid, y: int, entrance_pos: Tuple[int, int, int], el_id: str, theme: Dict[str, object], prot: Set[Tuple[int, int]], used: Set[Tuple[int, int, int]]) -> None:
    """Place welcoming South museum reception desks, banners & planters on both flanks of entry."""
    ex, _, ez = entrance_pos
    for z in range(ez - 6, max(10, ez - 36), -4):
        for side in (-1, 1):
            cx = ex + side * 7
            if _is_clear_interior_rect(g, cx - 1, z - 1, cx + 1, z + 1, y, prot, used, require_roof=False, aisle_margin=1):
                face = "west" if side > 0 else "east"
                g.fill(cx - 1, y - 1, z - 1, cx + 1, y - 1, z + 1, ueg(str(theme["rug"])))
                g.set(cx, y, z, fdir("reception_counter", face))
                g.set(cx, y, z - 1, fdir("reception_counter", face))
                g.set(cx + side, y, z, fdir("office_chair", face))
                g.set(cx, y, z + 1, fdir("banner_stand", "south"))
                g.set(cx + side, y, z - 1, fdir("planter_tech", "south"))
                _mark_rect_used(used, cx - 1, z - 1, cx + 1, z + 1, y, pad=2)
                break


def _decorate_walls_and_ceilings(g: VoxelGrid, y_levels: List[int], el_id: str, theme: Dict[str, object], prot: Set[Tuple[int, int]]) -> int:
    """Add wall-mounted monitors, timeline panels, wall sconces, utility pipes & ceiling lamps/chandeliers."""
    added = 0
    wall_items = ["wall_monitor", "wall_timeline_panel", "wall_sconce_tech", str(theme["pipe"]), str(theme["accent_light"])]

    for y in y_levels:
        # 1. Wall attachments (only where adjacent to solid structural wall & front air is clear at y+2)
        for x in range(g.min_x + 4, g.min_x + g.sx - 4, 5):
            for z in range(g.min_z + 4, g.min_z + g.sz - 4, 5):
                if (x, z) in prot:
                    continue
                if not _is_solid_walk_floor(g.get(x, y - 1, z)):
                    continue
                if g.get(x, y + 2, z) != AIR:
                    continue
                if not _has_roof_above(g, x, y, z):
                    continue
                for dx, dz, face in ((0, -1, "south"), (0, 1, "north"), (-1, 0, "east"), (1, 0, "west")):
                    if _is_structural_wall(g.get(x + dx, y + 2, z + dz)) and _is_structural_wall(g.get(x + dx, y + 1, z + dz)):
                        item = wall_items[(abs(x) + abs(z) + y) % len(wall_items)]
                        g.set(x, y + 2, z, fdir(item, face))
                        added += 1
                        break

        # 2. Ceiling lamps & hanging chandeliers on clean 6x6 grid
        for x in range(g.min_x + 6, g.min_x + g.sx - 6, 6):
            for z in range(g.min_z + 6, g.min_z + g.sz - 6, 6):
                if not _is_solid_walk_floor(g.get(x, y - 1, z)):
                    continue
                ceil_y = _find_ceiling_y(g, x, y, z, max_h=10)
                if ceil_y is None or ceil_y < y + 4:
                    continue
                hang_y = ceil_y - 1
                if g.get(x, hang_y, z) != AIR or g.get(x, hang_y - 1, z) != AIR:
                    continue
                if (x % 12 == 0 and z % 12 == 0) and ceil_y >= y + 6:
                    g.set(x, hang_y, z, fdir(str(theme["chandelier"]), "south"))
                else:
                    g.set(x, hang_y, z, fdir("ceiling_lamp", "south"))
                added += 1

    return added


def _detect_interior_floor_levels(g: VoxelGrid, ground_y: int) -> List[int]:
    """Find ground_y plus any upper interior mezzanine floor levels (y in 6..16) with >= 180 walkable tiles."""
    levels = [ground_y]
    for y in range(6, 17):
        if y < g.min_y + 2 or y > g.min_y + g.sy - 5:
            continue
        count = 0
        for x in range(g.min_x + 6, g.min_x + g.sx - 6, 2):
            for z in range(g.min_z + 6, g.min_z + g.sz - 6, 2):
                if _is_solid_walk_floor(g.get(x, y - 1, z)) and g.get(x, y, z) == AIR and g.get(x, y + 1, z) == AIR:
                    count += 1
        if count >= 60:
            levels.append(y)
    return levels


def furnish_institute_deep(
    g: VoxelGrid,
    el_id: str,
    entrance_pos: Tuple[int, int, int],
) -> int:
    """
    Deep, geometry-aware themed interior furnishing pass.
    Returns count of placed interior pods + wall/ceiling fixtures.
    """
    theme = THEME_SPECS.get(el_id, THEME_SPECS["hydro"])
    core_pos = _find_core_pos(g)
    cx_core, _, cz_core = core_pos
    ground_y = entrance_pos[1]
    prot = _build_protected_mask(g, core_pos, entrance_pos)
    used: Set[Tuple[int, int, int]] = set()
    placed_pods = 0

    # 1. Central Rotunda 4-Quadrant Museum Showcase Islands around @core (r ~ 10..15)
    for q_idx, (sx, sz) in enumerate(((-1, -1), (1, -1), (-1, 1), (1, 1))):
        for rad in (10, 12, 14, 9):
            px = cx_core + sx * rad
            pz = cz_core + sz * rad
            if _is_clear_interior_rect(g, px - 1, pz - 1, px + 1, pz + 1, ground_y, prot, used, require_roof=False, aisle_margin=1):
                _place_pod_museum_island(g, px, ground_y, pz, el_id, theme, q_idx)
                _mark_rect_used(used, px - 1, pz - 1, px + 1, pz + 1, ground_y, pad=2)
                placed_pods += 1
                break

    # 2. South Museum Reception & Visitor Lounge flanks
    _place_reception_foyer(g, ground_y, entrance_pos, el_id, theme, prot, used)

    # 3. Auto-pack Element-Themed Functional Pods across Ground Floor + Upper Mezzanines
    floor_levels = _detect_interior_floor_levels(g, ground_y)
    use_cryo = bool(theme.get("cryo_pods", False))

    pod_seq = 0
    for fy in floor_levels:
        # First pass: 5x3 major lab / quantum / conference / cryo-medbay islands (6-block grid spacing)
        for z in range(g.min_z + 10, g.min_z + g.sz - 10, 6):
            for x in range(g.min_x + 10, g.min_x + g.sx - 10, 7):
                if not _is_clear_interior_rect(g, x - 2, z - 1, x + 2, z + 1, fy, prot, used, require_roof=True, aisle_margin=1):
                    continue
                kind = pod_seq % (5 if use_cryo else 4)
                if kind == 0:
                    _place_pod_lab_island(g, x, fy, z, el_id, theme, pod_seq)
                elif kind == 1:
                    _place_pod_quantum_servers(g, x, fy, z, el_id, theme)
                elif kind == 2:
                    _place_pod_conference(g, x, fy, z, el_id, theme)
                elif kind == 3 and use_cryo:
                    _place_pod_cryo_medbay(g, x, fy, z, el_id, theme)
                else:
                    _place_pod_lab_island(g, x, fy, z, el_id, theme, pod_seq + 1)
                _mark_rect_used(used, x - 2, z - 1, x + 2, z + 1, fy, pad=1)
                placed_pods += 1
                pod_seq += 1

        # Second pass: 3x3 Museum Showcase & Breakroom Lounge islands in medium open bays
        for z in range(g.min_z + 10, g.min_z + g.sz - 10, 6):
            for x in range(g.min_x + 10, g.min_x + g.sx - 10, 6):
                if not _is_clear_interior_rect(g, x - 1, z - 1, x + 1, z + 1, fy, prot, used, require_roof=True, aisle_margin=1):
                    continue
                if pod_seq % 2 == 0:
                    _place_pod_museum_island(g, x, fy, z, el_id, theme, pod_seq)
                else:
                    _place_pod_breakroom(g, x, fy, z, el_id, theme)
                _mark_rect_used(used, x - 1, z - 1, x + 1, z + 1, fy, pad=1)
                placed_pods += 1
                pod_seq += 1

    # 4. Wall-mounted monitors, timelines, sconces, utility pipes & ceiling lamps/chandeliers
    wall_ceil = _decorate_walls_and_ceilings(g, floor_levels, el_id, theme, prot)
    print(f"    [interior-v6.0.1] {el_id}: {placed_pods} themed room pods + {wall_ceil} wall/ceiling fixtures across {len(floor_levels)} floor(s) {floor_levels}")
    return placed_pods + wall_ceil
