#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Imaginative Full-Room Interior & Landmark Furnishing Pass for UEG Megastructures (v5.7 Round 2).
Uses the 136 bespoke `annihilation:ueg_*` architectural & 3D directional furniture blocks
with proper `[facing=...]` and `[axis=...]` blockstates supported by `UegStructureLoader`.

Round 2 upgrades after visual close-up inspection:
- Continuous U-shaped & island lab workbenches + frosted-glass sub-lab partitions + light floor zoning;
- Enclosed golden Quantum Chandelier core chamber with fiber-optic cross ducts & solid server rack walls;
- Shuttle boarding gantry stairs, coolant refueling manifold & walkable Control Tower entrance;
- Clean West Biosphere circular ceramic promenade, 4 arched oasis bridges & 12 recessed cryo-pod alcoves;
- Fixed North Command Bridge 2F->3F stairs to smooth 1:1 twin flights + curved officer console arc;
- East Golden Era Museum cross-axis white-ceramic & violet ceremonial carpet + full 11-element showcase.
"""
from __future__ import annotations

import collections
import math

from ueg_decor_catalog import CATALOG_BY_ID
from voxel_studio import VoxelGrid

AIR = "minecraft:air"


def ueg(name: str, props: str = "") -> str:
    return f"annihilation:ueg_{name}" + (f"[{props}]" if props else "")


def fdir(name: str, facing: str) -> str:
    return ueg(name, f"facing={facing}")


def adir(name: str, axis: str) -> str:
    return ueg(name, f"axis={axis}")


ELEMENT_EMBLEMS = [
    ueg("emblem_pyro"), ueg("emblem_cryo"), ueg("emblem_hydro"), ueg("emblem_electro"),
    ueg("emblem_anemo"), ueg("emblem_geo"), ueg("emblem_dendro"), ueg("emblem_optico"),
    ueg("emblem_birtho"), ueg("emblem_deatho"), ueg("emblem_voido"),
]


def draw_docked_orbital_shuttle(g: VoxelGrid, hx: int, y0: int, hz: int) -> None:
    """Build a detailed 13x9x4 UEG Orbital Research Shuttle + boarding gantry & coolant arm on West Helipad."""
    # Landing skids
    for sx in (-2, 2):
        g.fill(hx + sx, y0, hz - 4, hx + sx, y0, hz + 3, ueg("titanium_plating"))
    # Central fuselage (facing south, +Z)
    g.fill(hx - 1, y0 + 1, hz - 4, hx + 1, y0 + 2, hz + 2, ueg("ceramic_wall"))
    g.fill(hx - 1, y0 + 1, hz - 4, hx + 1, y0 + 1, hz + 2, ueg("titanium_plating"))
    # Cockpit interior & glazed canopy
    g.set(hx, y0 + 2, hz + 1, fdir("shuttle_cockpit_seat", "south"))
    g.set(hx, y0 + 2, hz + 2, fdir("bridge_helm_console", "north"))
    g.fill(hx - 1, y0 + 3, hz - 1, hx + 1, y0 + 3, hz + 2, ueg("armored_glass"))
    # Aerodynamic nose (+Z front)
    g.set(hx, y0 + 1, hz + 3, fdir("shuttle_nose", "south"))
    g.set(hx, y0 + 2, hz + 3, fdir("shuttle_nose", "south"))
    g.set(hx, y0 + 1, hz + 4, fdir("shuttle_nose", "south"))
    # Swept delta thermal wings (-X and +X)
    for dz in (-4, -3, -2, -1, 0):
        span = 5 if dz <= -3 else (4 if dz == -2 else (3 if dz == -1 else 2))
        for wx in range(2, span + 1):
            g.set(hx - wx, y0 + 1, hz + dz, fdir("shuttle_wing", "west"))
            g.set(hx + wx, y0 + 1, hz + dz, fdir("shuttle_wing", "east"))
    # Wingtip nav lights & dorsal copper stabilizer fin
    g.set(hx - 5, y0 + 2, hz - 4, ueg("light_strip_cyan"))
    g.set(hx + 5, y0 + 2, hz - 4, ueg("light_strip_amber"))
    g.fill(hx, y0 + 3, hz - 4, hx, y0 + 4, hz - 2, ueg("copper_cladding"))
    # Twin rear plasma thruster nozzles (-Z tail)
    g.set(hx - 1, y0 + 1, hz - 5, fdir("thruster_nozzle", "north"))
    g.set(hx + 1, y0 + 1, hz - 5, fdir("thruster_nozzle", "north"))
    g.set(hx, y0 + 2, hz - 5, adir("energy_conduit_block", "z"))
    # Boarding gantry stairs + refueling coolant umbilical on starboard (+X) side
    g.set(hx + 3, y0, hz + 1, fdir("titanium_stairs", "west"))
    g.set(hx + 2, y0 + 1, hz + 1, ueg("catwalk_grate"))
    g.set(hx - 5, y0, hz + 2, fdir("cooling_manifold", "east"))
    g.set(hx - 5, y0 + 1, hz + 2, fdir("wall_pipe_coolant", "east"))
    g.set(hx - 4, y0, hz + 2, fdir("gas_cylinder_rack", "east"))


def furnish_element_institute(g: VoxelGrid) -> None:
    """Deeply furnish all 8 zones of the UEG Element Research Institute & Science Museum."""
    # =========================================================================
    # 1. SOUTH PLAZA & CEREMONIAL ENTRY (z = 66..78)
    # =========================================================================
    for z in range(66, 78):
        g.fill(-4, 0, z, 4, 0, z, ueg("floor_tile_light"))
        g.set(0, 0, z, fdir("walkway_arrow_tile", "north") if z % 3 == 0 else ueg("floor_guide_light"))
    for side in (-1, 1):
        for bz in (68, 72, 76):
            g.set(side * 6, 1, bz, fdir("beacon_bollard", "south"))
        g.set(side * 5, 1, 67, fdir("banner_stand", "south"))
        g.set(side * 5, 1, 75, fdir("banner_stand", "south"))
        g.set(side * 7, 1, 66, fdir("planter_tech", "south"))
        g.set(side * 7, 2, 66, ueg("hourglass_emblem_tile"))
        g.set(side * 7, 1, 67, fdir("museum_plaque", "south"))

    # =========================================================================
    # 2. SOUTH WING 1F: PUBLIC SCIENCE MUSEUM GRAND HALL (z = 29..65, y = 1..7)
    # =========================================================================
    # Grand light-ceramic gallery floor with amber/cyan museum sightlines
    g.fill(-15, 0, 31, 15, 0, 64, ueg("floor_tile_light"))
    for z in range(32, 64):
        if abs(z - 47) > 6:
            g.set(0, 0, z, fdir("walkway_arrow_tile", "north") if z % 4 == 0 else ueg("floor_guide_light"))

    # Curved White-Ceramic Museum Reception Desk + Backlit Emblem Feature Wall (z=59..62)
    for rx in range(-4, 5):
        if abs(rx) == 4:
            g.set(rx, 1, 61, fdir("reception_counter", "south"))
        else:
            g.set(rx, 1, 62, fdir("reception_counter", "south"))
    g.fill(-3, 1, 59, 3, 3, 59, ueg("ceramic_panel"))
    g.set(0, 2, 59, ueg("hourglass_emblem_tile"))
    g.set(-2, 2, 59, fdir("wall_monitor", "south"))
    g.set(2, 2, 59, fdir("wall_monitor", "south"))
    g.set(-1, 1, 60, fdir("office_chair", "south"))
    g.set(1, 1, 60, fdir("office_chair", "south"))
    g.set(0, 2, 62, fdir("holo_projector", "south"))
    g.set(-8, 1, 62, fdir("hologram_globe", "south"))
    g.set(8, 1, 62, fdir("element_orrery", "south"))
    g.set(-11, 1, 63, fdir("trash_recycler_bin", "south"))
    g.set(11, 1, 63, fdir("trash_recycler_bin", "south"))

    # Central Exhibition Sculpture Island (around (0, 1..7, 47))
    g.set(0, 2, 43, fdir("element_orrery", "south"))
    g.set(0, 2, 51, fdir("particle_accelerator_ring", "north"))
    g.set(-3, 2, 47, fdir("crystal_cluster_display", "west"))
    g.set(3, 2, 47, fdir("crystal_cluster_display", "east"))
    for sx, sz, sf in ((-6, 43, "west"), (-6, 51, "west"), (6, 43, "east"), (6, 51, "east")):
        g.set(sx, 1, sz, fdir("velvet_stanchion", sf))
    for bx, bz, bf in ((-9, 45, "east"), (-9, 49, "east"), (9, 45, "west"), (9, 49, "west")):
        g.set(bx, 1, bz, fdir("bench_museum", bf))

    # 11-Element Illuminated Wall Medallion Gallery & Golden Era Timeline Panels (elevated to y=4 for clear sightline!)
    for i in range(6):
        ez = 34 + i * 5
        g.set(-25, 4, ez, ELEMENT_EMBLEMS[i])
        g.set(-25, 3, ez, ueg("light_strip_amber"))
        g.set(-24, 1, ez, fdir("museum_plaque", "east"))
        if ez + 2 <= 62:
            g.set(-25, 4, ez + 2, fdir("wall_timeline_panel", "east"))
    for i in range(5):
        ez = 35 + i * 5
        g.set(25, 4, ez, ELEMENT_EMBLEMS[6 + i])
        g.set(25, 3, ez, ueg("light_strip_amber"))
        g.set(24, 1, ez, fdir("museum_plaque", "west"))
        if ez + 2 <= 62:
            g.set(25, 4, ez + 2, fdir("wall_timeline_panel", "west"))
    g.set(25, 4, 60, ueg("hourglass_emblem_tile"))

    # Enhance the 6 ground-floor vitrines with plaques, specimen tanks & overhead spotlights
    for vx, vz in ((-19, 38), (19, 38), (-19, 50), (19, 50), (-19, 60), (19, 60)):
        inward = 1 if vx < 0 else -1
        g.set(vx + inward * 3, 1, vz, fdir("museum_plaque", "east" if inward > 0 else "west"))
        g.set(vx + inward * 3, 1, vz + 2, fdir("specimen_tank", "north"))
        g.set(vx, 7, vz - 1, fdir("spot_floodlight", "south"))
    for side in (-1, 1):
        g.set(side * 10, 1, 32, fdir("fossil_monolith", "south"))
        g.set(side * 12, 1, 32, fdir("planter_tech", "south"))
        g.set(side * 9, 6, 30, fdir("security_camera_mount", "south"))
    for cz in (40, 47, 54):
        g.set(0, 21, cz, fdir("aether_chandelier", "south"))
        g.set(-8, 15, cz, fdir("spot_floodlight", "south"))
        g.set(8, 15, cz, fdir("spot_floodlight", "south"))

    # =========================================================================
    # 3. SOUTH WING 2F & 3F GALLERIES + VISITOR LOUNGE (y = 9..20)
    # =========================================================================
    for z in range(36, 57):
        if g.get(-13, 9, z) != AIR:
            g.set(-13, 9, z, fdir("glass_railing", "west"))
        if g.get(13, 9, z) != AIR:
            g.set(13, 9, z, fdir("glass_railing", "east"))
    for x in range(-12, 13):
        if g.get(x, 9, 35) != AIR:
            g.set(x, 9, 35, fdir("glass_railing", "north"))
        if g.get(x, 9, 57) != AIR:
            g.set(x, 9, 57, fdir("glass_railing", "south"))
    for side, f_in in ((-1, "east"), (1, "west")):
        for gz in (34, 35, 36, 52, 53, 54, 58, 59, 60):
            g.set(side * 24, 9, gz, fdir("bookshelf_specimens" if gz % 2 == 0 else "data_archive_shelf", f_in))
            g.set(side * 24, 10, gz, fdir("bookshelf_specimens" if gz % 2 == 0 else "data_archive_shelf", f_in))
        g.set(side * 20, 9, 62, fdir("lounge_sofa_tech", "north"))
        g.set(side * 19, 9, 62, fdir("lounge_sofa_tech", "north"))
        g.set(side * 18, 9, 62, fdir("lounge_sofa_tech", "north"))
        g.set(side * 16, 9, 62, fdir("planter_tech", "north"))
        g.set(side * 22, 15, 44, fdir("ceiling_lamp", "north"))
        g.set(side * 22, 15, 56, fdir("ceiling_lamp", "north"))
    g.fill(-6, 8, 60, 6, 8, 64, ueg("floor_tile_light"))
    g.set(-4, 9, 63, fdir("vending_terminal", "north"))
    g.set(-2, 9, 63, fdir("water_cooler_dispenser", "north"))
    g.set(2, 9, 63, fdir("vending_terminal", "north"))
    g.set(4, 9, 63, fdir("trash_recycler_bin", "north"))
    g.set(0, 9, 60, fdir("holo_projector", "north"))
    for side in (-1, 1):
        g.set(side * 20, 17, 46, fdir("podium_lectern", "west" if side > 0 else "east"))
        g.set(side * 20, 17, 52, fdir("bench_museum", "west" if side > 0 else "east"))
        g.set(side * 22, 17, 38, fdir("hologram_globe", "south"))

    # =========================================================================
    # 4. CENTRAL ROTUNDA OBSERVATION STATIONS (strictly outside r=12 core!)
    # =========================================================================
    for rx, ry, rz, rf in ((-16, 1, -14, "south"), (16, 1, -14, "south"), (-16, 1, 14, "north"), (16, 1, 14, "north")):
        g.set(rx, ry, rz, fdir("console_desk", rf))
        g.set(rx + (1 if rx < 0 else -1), ry, rz, fdir("tactical_radar_table", rf))
        g.set(rx + (2 if rx < 0 else -2), ry, rz, fdir("console_desk", rf))
        cz = rz + (-1 if rf == "south" else 1)
        g.set(rx, ry, cz, fdir("office_chair", rf))
        g.set(rx + (-2 if rx < 0 else 2), ry, rz, fdir("whiteboard_holo", rf))
    for my in (12, 23):
        for ang in (0, 45, 90, 135, 180, 225, 270, 315):
            ax = int(round(math.cos(math.radians(ang)) * 24))
            az = int(round(math.sin(math.radians(ang)) * 24))
            if g.get(ax, my - 1, az) != AIR and g.get(ax, my, az) == AIR:
                g.set(ax, my, az, fdir("bench_museum" if ang % 90 == 0 else "planter_tech", "north" if az > 0 else "south"))

    # =========================================================================
    # 5. NORTH WING 4-STORY RESEARCH HQ (COHESIVE ZONED & CONTINUOUS INTERIORS!)
    # =========================================================================
    # Airlock Decon Entrance from Rotunda into North HQ
    g.set(-4, 1, -30, fdir("airlock_decon_shower", "south"))
    g.set(4, 1, -30, fdir("airlock_decon_shower", "south"))
    g.set(-6, 1, -31, fdir("cleanroom_locker", "south"))
    g.set(-5, 1, -31, fdir("cleanroom_locker", "south"))
    g.set(5, 1, -31, fdir("cleanroom_locker", "south"))
    g.set(6, 1, -31, fdir("cleanroom_locker", "south"))
    g.set(4, 2, -33, fdir("elevator_call_panel", "south"))

    # --- FLOOR 1 (y=1): PRECISION CHEMISTRY, SPECTROSCOPY & OPTICS/ROBOTICS LABS ---
    # West Lab Zone (x=-29..-11, z=-68..-32): Clean white-ceramic zone flooring + frosted glass sub-room divider!
    g.fill(-27, 0, -64, -12, 0, -36, ueg("floor_tile_light"))
    g.fill(-27, 0, -50, -12, 0, -50, ueg("hazard_stripe"))
    # Frosted-glass partition separating North Bio-Chem Lab from South Spectroscopy Lab (with wide walkway at x=-19..-17)
    g.fill(-28, 1, -50, -11, 5, -50, ueg("frosted_lab_glass"))
    g.fill(-20, 1, -50, -17, 4, -50, AIR)
    # North Sub-Lab (z=-65..-52): Continuous 7-block fume hood wall + central continuous island lab bench!
    for lx in range(-25, -13):
        if lx in (-25, -24, -22, -21, -18, -17, -15, -14):
            g.set(lx, 1, -64, fdir("fume_hood" if lx % 3 == 0 else "glovebox_isolator", "south"))
        else:
            g.set(lx, 1, -64, fdir("lab_bench", "south"))
    for lx in range(-24, -15):
        g.set(lx, 1, -57, fdir("lab_bench" if lx % 2 == 0 else "centrifuge_rack", "south"))
        g.set(lx, 1, -58, fdir("microscope_station" if lx % 3 == 0 else "lab_bench", "north"))
        if lx in (-23, -20, -17):
            g.set(lx, 1, -56, fdir("office_chair", "north"))
            g.set(lx, 1, -59, fdir("office_chair", "south"))
    g.set(-28, 1, -60, fdir("sample_freezer_unit", "east"))
    g.set(-28, 1, -59, fdir("sample_freezer_unit", "east"))
    g.set(-28, 1, -56, fdir("gas_cylinder_rack", "east"))
    g.set(-28, 1, -55, fdir("gas_cylinder_rack", "east"))
    # South Sub-Lab (z=-48..-36): Spectroscopy & Bio-Incubation U-shaped island
    for lx in range(-24, -15):
        g.set(lx, 1, -43, fdir("spectrometer_unit" if lx % 2 == 0 else "lab_bench", "south"))
        g.set(lx, 1, -42, fdir("bio_incubator_dome" if lx in (-23, -19, -16) else "lab_bench", "north"))
    for lz in (-44, -42, -40):
        g.set(-26, 1, lz, fdir("specimen_tank", "east"))
    g.set(-12, 1, -45, fdir("whiteboard_holo", "west"))
    g.set(-12, 1, -43, fdir("whiteboard_holo", "west"))
    for dz in (-61, -53, -46, -39):
        g.set(-20, 0, dz, ueg("floor_grate_drain"))
    for cx_l in (-24, -19, -14):
        g.set(cx_l, 8, -60, fdir("ceiling_lamp", "south"))
        g.set(cx_l, 8, -42, fdir("ceiling_lamp", "south"))

    # East Lab Zone (x=9..25, z=-64..-34): Laser Optics & 6-Axis Robotics Lab (chest at (15,1,-52) kept open!)
    g.fill(10, 0, -64, 24, 0, -36, ueg("floor_tile_light"))
    for rx in range(11, 22):
        g.set(rx, 1, -62, fdir("laser_optics_bench" if rx % 2 == 0 else "lab_bench", "south"))
        if rx in (12, 16, 20):
            g.set(rx, 1, -61, fdir("office_chair", "north"))
    # Robotics assembly island at z=-44..-42
    for rx in range(12, 21):
        g.set(rx, 1, -44, fdir("robotic_arm_assembly" if rx in (12, 16, 20) else "lab_bench", "north"))
        g.set(rx, 1, -43, fdir("console_desk" if rx in (14, 18) else "lab_bench", "south"))
    g.set(14, 1, -42, fdir("office_chair", "north"))
    g.set(18, 1, -42, fdir("office_chair", "north"))
    # East wall equipment bank
    for rz, blk in ((-58, "sample_freezer_unit"), (-57, "sample_freezer_unit"), (-54, "gas_cylinder_rack"), (-48, "bio_incubator_dome"), (-47, "bio_incubator_dome")):
        g.set(24, 1, rz, fdir(blk, "west"))
    g.set(10, 1, -56, fdir("whiteboard_holo", "east"))
    g.set(10, 1, -48, fdir("whiteboard_holo", "east"))
    g.set(18, 8, -56, fdir("ceiling_lamp", "south"))
    g.set(16, 8, -42, fdir("ceiling_lamp", "south"))

    # --- FLOOR 2 (y=10): QUANTUM SUPERCOMPUTING CENTER & RESEARCHER COFFEE LOUNGE ---
    # West Room (x=-26..-11, z=-64..-34): Enclosed Golden Quantum Chandelier Core + Continuous Server Aisles!
    g.fill(-25, 9, -62, -12, 9, -36, ueg("floor_tile_dark"))
    # Glowing Fiber-Optic Cross Ducts across the entire datacenter floor!
    for sz in range(-60, -37):
        g.set(-19, 9, sz, ueg("cable_floor_duct"))
        g.set(-23, 9, sz, ueg("cable_floor_duct"))
        g.set(-15, 9, sz, ueg("cable_floor_duct"))
        if sz % 3 == 0:
            g.set(-23, 17, sz, fdir("ceiling_cable_tray", "north"))
            g.set(-15, 17, sz, fdir("ceiling_cable_tray", "north"))
    # Central Framed Golden Quantum Chandelier Sanctuary (x=-21..-17, z=-54..-44)
    for qz in (-52, -49, -46):
        g.set(-19, 17, qz, fdir("quantum_core_cabinet", "east"))
        g.set(-19, 16, qz, fdir("quantum_core_cabinet", "east"))
        g.set(-19, 10, qz, fdir("holo_projector", "east"))
    for qx in (-21, -17):
        for qz in (-54, -44):
            g.fill(qx, 10, qz, qx, 17, qz, adir("energy_conduit_block", "y"))
        for qz in range(-53, -44):
            g.set(qx, 10, qz, fdir("glass_railing", "west" if qx < -19 else "east"))
    # Continuous Hot/Cold Aisle Server Rack Banks (West x=-26 & East x=-12, 10 racks each × 3 blocks tall!)
    for sz in range(-60, -40, 2):
        for dy in range(3):
            g.set(-26, 10 + dy, sz, fdir("server_rack", "east"))
            g.set(-26, 10 + dy, sz + 1, fdir("server_rack", "east"))
            g.set(-12, 10 + dy, sz, fdir("server_rack", "west"))
            g.set(-12, 10 + dy, sz + 1, fdir("server_rack", "west"))
    g.set(-26, 13, -50, fdir("wall_pipe_coolant", "east"))
    g.set(-26, 13, -48, fdir("wall_pipe_coolant", "east"))

    # East Room (x=9..23, z=-64..-34): Continuous Ops Console Row + Cozy Glass-Partitioned Coffee Lounge (chest (15,10,-52) open!)
    g.fill(10, 9, -62, 22, 9, -36, ueg("floor_tile_light"))
    for ox in range(11, 21):
        g.set(ox, 10, -61, fdir("console_desk", "south"))
        if ox % 2 == 1:
            g.set(ox, 10, -60, fdir("office_chair", "north"))
        g.set(ox, 12, -62, fdir("wall_monitor", "south"))
    # L-Shaped Cozy Researcher Lounge & Refreshment Bar (z=-44..-36)
    for lx in range(11, 16):
        g.set(lx, 10, -37, fdir("lounge_sofa_tech", "north"))
    for lz in (-40, -39, -38):
        g.set(11, 10, lz, fdir("lounge_sofa_tech", "east"))
    g.fill(13, 10, -40, 15, 10, -39, fdir("conference_desk", "north"))
    g.set(19, 10, -37, fdir("vending_terminal", "north"))
    g.set(20, 10, -37, fdir("water_cooler_dispenser", "north"))
    g.set(21, 10, -37, fdir("vending_terminal", "north"))
    g.set(21, 10, -40, fdir("planter_tech", "west"))
    g.set(21, 10, -42, fdir("trash_recycler_bin", "west"))

    # --- FLOOR 3 (y=19): ACADEMIC LECTURE HALL, ARCHIVE LIBRARY & MEDBAY ---
    g.fill(-23, 18, -60, -11, 18, -36, ueg("floor_tile_light"))
    for az in range(-59, -38, 2):
        g.set(-24, 20, az, ueg("acoustic_baffle"))
        g.set(-24, 21, az, ueg("acoustic_baffle"))
    # Raised lecture dais + podium + 3-panel holo whiteboard
    g.fill(-21, 19, -59, -13, 19, -57, ueg("ceramic_slab"))
    g.set(-17, 20, -58, fdir("podium_lectern", "south"))
    for wx in (-19, -17, -15):
        g.set(wx, 20, -60, fdir("whiteboard_holo", "south"))
    # 2 Clean Rows of Continuous Conference Desks + Chairs
    for tz in (-53, -47):
        for tx in range(-21, -13):
            g.set(tx, 19, tz, fdir("conference_desk", "north"))
            if tx % 2 == 0:
                g.set(tx, 19, tz + 1, fdir("office_chair", "north"))
    g.set(-17, 26, -52, fdir("ceiling_lamp", "south"))

    # East Room (y=19): Archive Library + Frosted-Glass Medbay (chest (15,19,-52) open!)
    g.fill(10, 18, -60, 19, 18, -36, ueg("floor_tile_light"))
    for bz in range(-59, -51):
        g.set(19, 19, bz, fdir("data_archive_shelf", "west"))
        g.set(19, 20, bz, fdir("bookshelf_specimens", "west"))
        g.set(19, 21, bz, fdir("data_archive_shelf", "west"))
    g.fill(10, 19, -47, 19, 22, -47, ueg("frosted_lab_glass"))
    g.fill(13, 19, -47, 15, 21, -47, AIR)
    for mz in (-44, -40):
        g.set(11, 19, mz, fdir("medbay_bed", "east"))
        g.set(12, 19, mz, fdir("medbay_bed", "east"))
        g.set(18, 19, mz, fdir("bio_incubator_dome" if mz == -44 else "sample_freezer_unit", "west"))
    g.set(15, 26, -42, fdir("ceiling_lamp", "south"))

    # --- FLOOR 4 (y=28): DIRECTOR'S COMMAND SUITE & ROOF DEEP-SPACE RADARS ---
    for step in range(9):
        for wx in (-2, -1, 0):
            g.set(wx, 19 + step, -46 - step, fdir("ceramic_stairs", "north"))
            g.fill(wx, 20 + step, -46 - step, wx, 23 + step, -46 - step, AIR)
    g.fill(-16, 27, -54, 12, 27, -36, ueg("floor_tile_light"))
    g.fill(-6, 27, -50, 4, 27, -40, ueg("floor_tile_dark"))
    for sx in (-3, -2, -1, 0):
        for sz in (-47, -46):
            g.set(sx, 28, sz, fdir("star_map_table", "south"))
    g.set(-2, 28, -42, fdir("bridge_helm_console", "north"))
    g.set(-2, 28, -41, fdir("shuttle_cockpit_seat", "north"))
    g.set(-10, 28, -48, fdir("element_orrery", "east"))
    g.set(6, 28, -48, fdir("hologram_globe", "west"))
    for lz in (-44, -43, -42):
        g.set(-12, 28, lz, fdir("lounge_sofa_tech", "east"))
        g.set(8, 28, lz, fdir("lounge_sofa_tech", "west"))
    g.set(-2, 35, -45, fdir("aether_chandelier", "south"))
    g.set(-10, 37, -46, fdir("radar_dish", "south"))
    g.set(6, 37, -46, fdir("radar_dish", "south"))
    g.set(-12, 37, -38, fdir("emergency_alarm_beacon", "south"))
    g.set(8, 37, -38, fdir("emergency_alarm_beacon", "south"))

    # =========================================================================
    # 6. EAST POWER PLANT & TURBINE HALL (x = 40..74, z = -10..24)
    # =========================================================================
    for ox, oz in ((-14, -10), (-14, 10), (9, -10), (9, 10)):
        gx, gz = 60 + ox, 8 + oz
        g.set(gx, 1, gz, fdir("turbine_generator_deco", "west"))
        g.set(gx, 2, gz, fdir("cooling_manifold", "west"))
        g.set(gx, 3, gz, adir("energy_conduit_block", "y"))
    for z in range(-6, 22, 2):
        g.set(42, 0, z, ueg("hazard_stripe"))
    g.set(44, 1, 2, fdir("console_desk", "east"))
    g.set(44, 1, 3, fdir("console_desk", "east"))
    g.set(43, 1, 2, fdir("office_chair", "east"))
    g.set(44, 1, 14, fdir("gas_cylinder_rack", "east"))
    g.set(44, 1, 16, ueg("cargo_crate_ueg"))
    g.set(40, 3, 6, fdir("wall_pipe_copper", "east"))
    g.set(40, 3, 10, fdir("wall_pipe_coolant", "east"))
    g.set(42, 6, 8, fdir("emergency_alarm_beacon", "west"))

    # =========================================================================
    # 7. WEST HELIPAD WITH DOCKED ORBITAL SHUTTLE & WALKABLE FLIGHT CONTROL TOWER
    # =========================================================================
    hx, hz = -56, -8
    g.cylinder(hx, 14, hz, 14, 16.0, 0.0, ueg("reinforced_deck"))
    g.fill(hx - 2, 14, hz - 2, hx + 2, 14, hz + 2, ueg("hangar_beacon_pad"))
    g.cylinder(hx, 14, hz, 14, 15.8, 14.8, ueg("hazard_stripe"))
    for ang in range(0, 360, 45):
        bx = hx + int(round(math.cos(math.radians(ang)) * 16.5))
        bz = hz + int(round(math.sin(math.radians(ang)) * 16.5))
        g.set(bx, 15, bz, fdir("beacon_bollard", "south"))
    for ang in (45, 135, 225, 315):
        tx_u = hx + int(round(math.cos(math.radians(ang)) * 11))
        tz_u = hz + int(round(math.sin(math.radians(ang)) * 11))
        g.set(tx_u, 12, tz_u, fdir("thruster_nozzle", "south"))
    draw_docked_orbital_shuttle(g, hx, 15, hz)
    g.set(hx + 9, 15, hz + 5, ueg("cargo_crate_ueg"))
    g.set(hx + 10, 15, hz + 5, ueg("cargo_crate_ueg"))
    g.set(hx + 9, 16, hz + 5, ueg("cargo_crate_ueg"))
    g.set(hx + 8, 15, hz + 7, fdir("robotic_arm_assembly", "west"))
    # Open ground doorway into Flight Control Tower + full ATC interior
    g.fill(hx - 1, 15, hz - 14, hx + 1, 17, hz - 12, AIR)
    g.set(hx, 15, hz - 17, fdir("tactical_radar_table", "south"))
    g.set(hx - 2, 15, hz - 15, fdir("console_desk", "south"))
    g.set(hx + 2, 15, hz - 15, fdir("console_desk", "south"))
    g.set(hx - 2, 15, hz - 16, fdir("office_chair", "south"))
    g.set(hx + 2, 15, hz - 16, fdir("office_chair", "south"))
    g.set(hx, 21, hz - 16, fdir("bridge_helm_console", "south"))
    g.set(hx, 21, hz - 17, fdir("shuttle_cockpit_seat", "south"))
    g.set(hx - 3, 27, hz - 17, fdir("radar_dish", "south"))
    g.set(hx + 3, 27, hz - 17, fdir("radar_dish", "south"))

    # =========================================================================
    # 8. UNDERGROUND DOUBLE-LEVEL CONTAINMENT VAULT (y = -13..-1)
    # =========================================================================
    g.fill(12, -13, 2, 12, -9, 5, ueg("vault_blast_door"))
    g.fill(12, -13, 3, 12, -11, 4, AIR)
    g.set(12, -10, 3, ueg("bulkhead_door_frame"))
    g.set(12, -10, 4, ueg("bulkhead_door_frame"))
    g.set(13, -9, 3, fdir("emergency_alarm_beacon", "west"))
    g.set(13, -9, 4, fdir("security_camera_mount", "west"))
    for ang in (0, 90, 180, 270):
        vx = int(round(math.cos(math.radians(ang)) * 13))
        vz = int(round(math.sin(math.radians(ang)) * 13))
        if abs(vx - 16) <= 4 and abs(vz) <= 6:
            continue
        g.set(vx, -13, vz, fdir("specimen_tank", "north"))
        g.set(vx + (1 if vx < 0 else -1), -13, vz, fdir("sample_freezer_unit", "north"))
    for ang in (30, 120, 210, 300):
        bx = int(round(math.cos(math.radians(ang)) * 16))
        bz = int(round(math.sin(math.radians(ang)) * 16))
        if g.get(bx, -13, bz) == AIR:
            g.set(bx, -13, bz, ueg("cargo_crate_ueg"))
            g.set(bx, -12, bz, fdir("holo_projector", "north"))
    for ang in (0, 90, 180, 270):
        mx = int(round(math.cos(math.radians(ang)) * 10))
        mz = int(round(math.sin(math.radians(ang)) * 10))
        if g.get(mx, -7, mz) != AIR and g.get(mx, -6, mz) == AIR:
            g.set(mx, -6, mz, fdir("console_desk", "north" if mz > 0 else "south"))


def furnish_hourglass_nexus(g: VoxelGrid) -> None:
    """Deeply furnish all 5 epic districts of the UEG Hourglass Nexus Orbital Starport."""
    # =========================================================================
    # 1. SOUTH TRIUMPHAL SKYWAY & MANTA DOCKING WINGS (z = 56..114)
    # =========================================================================
    for z in range(58, 114):
        if z % 4 == 0:
            g.set(0, 1, z, fdir("walkway_arrow_tile", "north"))
        elif z % 2 == 0:
            g.set(0, 1, z, ueg("light_strip_violet"))
    for bz in range(62, 112, 8):
        g.set(-5, 2, bz, fdir("banner_stand", "east"))
        g.set(5, 2, bz, fdir("banner_stand", "west"))
        g.set(-6, 2, bz + 4, fdir("beacon_bollard", "east"))
        g.set(6, 2, bz + 4, fdir("beacon_bollard", "west"))
    for side in (-1, 1):
        for wz in (68, 78, 88, 98):
            wx = side * (22 - (wz - 68) // 3)
            g.set(wx, -4, wz, fdir("thruster_nozzle", "south"))
            g.set(wx - side * 4, -3, wz, adir("antigrav_coil", "y"))

    # =========================================================================
    # 2. 120-BLOCK ARENA PERIMETER BALCONIES & 4 MAGNETIC PYLON TUNING CHAMBERS
    # =========================================================================
    for bx, bz, bf in ((0, -44, "south"), (44, 0, "west"), (-44, 0, "east")):
        g.set(bx, 7, bz, fdir("holo_projector", bf))
        g.set(bx - 3, 7, bz, fdir("bench_museum", bf))
        g.set(bx + 3, 7, bz, fdir("bench_museum", bf))
        g.set(bx, 7, bz + (-2 if bf == "south" else 0), fdir("tactical_radar_table", bf))
    for px, pz in ((-42, -42), (42, -42), (-42, 42), (42, 42)):
        inward_f = "south" if pz < 0 else "north"
        dx_in = 1 if px < 0 else -1
        dz_in = 1 if pz < 0 else -1
        g.fill(px + dx_in * 4, 1, pz + dz_in * 4, px + dx_in * 8, 4, pz + dz_in * 8, AIR)
        g.fill(px - 3, 1, pz - 3, px + 3, 6, pz + 3, AIR)
        g.fill(px - 3, 0, pz - 3, px + 3, 0, pz + 3, ueg("floor_tile_dark"))
        for cy_p in (1, 2, 3):
            g.set(px, cy_p, pz, adir("plasma_pylon_core", "y"))
        g.set(px - 2, 1, pz, fdir("console_desk", inward_f))
        g.set(px + 2, 1, pz, fdir("server_rack", inward_f))
        g.set(px, 1, pz - dz_in * 2, fdir("cooling_manifold", inward_f))

    # =========================================================================
    # 3. EAST WING: GOLDEN ERA GRAND CIVILIZATION MUSEUM (#01-#08 BLACK BOXES!)
    # =========================================================================
    # Ceremonial cross-axis light-ceramic & violet-light gallery floor carpet!
    g.fill(79, 0, -4, 118, 0, 4, ueg("floor_tile_light"))
    g.fill(95, 0, -23, 103, 0, 23, ueg("floor_tile_light"))
    for x in range(80, 118):
        if abs(x - 99) > 6:
            g.set(x, 0, 0, ueg("light_strip_violet") if x % 2 == 0 else ueg("floor_guide_light"))
    for z in range(-22, 23):
        if abs(z) > 6:
            g.set(99, 0, z, ueg("light_strip_violet") if z % 2 == 0 else ueg("floor_guide_light"))

    g.set(78, 3, -6, ueg("hourglass_emblem_tile"))
    g.set(78, 3, 6, ueg("hourglass_emblem_tile"))
    g.set(81, 1, -4, fdir("reception_counter", "west"))
    g.set(81, 1, 4, fdir("reception_counter", "west"))
    g.set(82, 1, -4, fdir("office_chair", "west"))
    g.set(82, 1, 4, fdir("office_chair", "west"))

    # Central Golden Era Monument Spire Surrounds
    for ox, oz, of in ((-7, 0, "west"), (7, 0, "east"), (0, -7, "north"), (0, 7, "south")):
        g.set(99 + ox, 1, oz, fdir("holo_projector", of))
    for ox, oz, of in ((-5, -5, "south"), (5, -5, "south"), (-5, 5, "north"), (5, 5, "north")):
        g.set(99 + ox, 1, oz, fdir("bench_museum", of))
    g.set(99, 1, -10, fdir("hologram_globe", "north"))
    g.set(99, 1, 10, fdir("element_orrery", "south"))
    g.set(93, 1, 0, fdir("particle_accelerator_ring", "west"))
    g.set(105, 1, 0, fdir("crystal_cluster_display", "east"))
    for side in (-1, 1):
        g.set(99 + side * 8, 1, -18, fdir("fossil_monolith", "south"))
        g.set(99 + side * 8, 1, 18, fdir("fossil_monolith", "north"))

    # Enhance all 8 Black-Box Exhibits (#01-#08)
    for idx in range(8):
        vx = 84 + (idx % 2) * 30
        vz = -20 + (idx // 2) * 13
        inward = 1 if vx < 99 else -1
        f_in = "east" if inward > 0 else "west"
        g.set(vx + inward * 3, 1, vz, fdir("museum_plaque", f_in))
        g.set(vx + inward * 3, 1, vz - 2, fdir("velvet_stanchion", f_in))
        g.set(vx + inward * 3, 1, vz + 2, fdir("archival_blackbox_pedestal", f_in))
        g.set(vx, 8, vz - 1, fdir("spot_floodlight", "south"))

    # 11-Element Medallions + Golden Era Timeline Gallery
    for i in range(6):
        ex = 84 + i * 6
        g.set(ex, 4, -26, ELEMENT_EMBLEMS[i])
        g.set(ex, 3, -26, ueg("light_strip_violet"))
        g.set(ex + 3, 4, -26, fdir("wall_timeline_panel", "south"))
    for i in range(5):
        ex = 86 + i * 6
        g.set(ex, 4, 26, ELEMENT_EMBLEMS[6 + i])
        g.set(ex, 3, 26, ueg("light_strip_violet"))
        g.set(ex + 3, 4, 26, fdir("wall_timeline_panel", "north"))
    for cz in (-14, 0, 14):
        g.set(93, 20, cz, fdir("aether_chandelier", "west"))
        g.set(105, 20, cz, fdir("aether_chandelier", "east"))

    # 2F Mezzanine Archive Library & Continuous Glass Balustrade
    for z in range(-22, 23, 2):
        g.set(80, 10, z, fdir("data_archive_shelf", "east"))
        g.set(80, 11, z, fdir("bookshelf_specimens", "east"))
        g.set(118, 10, z, fdir("data_archive_shelf", "west"))
        g.set(118, 11, z, fdir("bookshelf_specimens", "west"))
        if abs(z) <= 16:
            g.set(86, 10, z, fdir("glass_railing", "east"))
            g.set(112, 10, z, fdir("glass_railing", "west"))

    # =========================================================================
    # 4. WEST WING: CLEAN CIRCULAR BIOSPHERE ARK + 4 OASIS BRIDGES + 12 CRYO ALCOVES
    # =========================================================================
    bx_c, bz_c = -99, -6
    # Circular white-ceramic promenade ring (r=14.5..17.5) + emerald grow-light curb
    g.cylinder(bx_c, 1, bz_c, 1, 17.5, 14.2, ueg("floor_tile_light"))
    g.cylinder(bx_c, 1, bz_c, 1, 14.2, 13.4, ueg("light_strip_emerald"))
    # 4 Elegant Ceramic Bridges spanning the Oasis Lake (r=6..15 along N/S/E/W)
    for d in range(5, 16):
        g.fill(bx_c + d, 1, bz_c - 1, bx_c + d, 1, bz_c + 1, ueg("floor_tile_light"))
        g.fill(bx_c - d, 1, bz_c - 1, bx_c - d, 1, bz_c + 1, ueg("floor_tile_light"))
        g.fill(bx_c - 1, 1, bz_c + d, bx_c + 1, 1, bz_c + d, ueg("floor_tile_light"))
        g.fill(bx_c - 1, 1, bz_c - d, bx_c + 1, 1, bz_c - d, ueg("floor_tile_light"))
        if 6 <= d <= 9:
            g.fill(bx_c + d, 2, bz_c - 1, bx_c + d, 2, bz_c + 1, ueg("ceramic_slab"))
            g.fill(bx_c - d, 2, bz_c - 1, bx_c - d, 2, bz_c + 1, ueg("ceramic_slab"))
            g.fill(bx_c - 1, 2, bz_c + d, bx_c + 1, 2, bz_c + d, ueg("ceramic_slab"))
            g.fill(bx_c - 1, 2, bz_c - d, bx_c + 1, 2, bz_c - d, ueg("ceramic_slab"))
    # 12 Framed 2-Block Glowing Cryo-Pods in Recessed Titanium Alcoves around outer wall (r=19.5)
    for k in range(12):
        ang = math.radians(k * 30.0 + 15.0)
        cx_p = bx_c + int(round(math.cos(ang) * 19.5))
        cz_p = bz_c + int(round(math.sin(ang) * 19.5))
        if cx_p > bx_c + 14 and abs(cz_p - bz_c) <= 5:
            continue  # Keep West bridge entry wide open!
        if abs(math.cos(ang)) > abs(math.sin(ang)):
            pf = "west" if math.cos(ang) > 0 else "east"
        else:
            pf = "north" if math.sin(ang) > 0 else "south"
        g.fill(cx_p - 1, 2, cz_p - 1, cx_p + 1, 5, cz_p + 1, AIR)
        g.set(cx_p, 1, cz_p, ueg("floor_tile_dark"))
        g.set(cx_p, 2, cz_p, fdir("cryo_pod_lower", pf))
        g.set(cx_p, 3, cz_p, fdir("cryo_pod_upper", pf))
        g.set(cx_p, 4, cz_p, ueg("titanium_plating"))
        g.set(cx_p, 5, cz_p, ueg("light_strip_emerald"))
    # Medical Triage & Bio-Incubation Deck beside Entry
    for mz in (-11, -1):
        g.set(-83, 2, mz, fdir("medbay_bed", "west"))
        g.set(-85, 2, mz, fdir("console_desk", "east"))
        g.set(-84, 2, mz, fdir("bio_incubator_dome", "west"))
    # Hydroponic Planters & Park Benches circling the inner lake rim (r=11.5)
    for k in range(8):
        ang = math.radians(k * 45.0 + 22.5)
        px_l = bx_c + int(round(math.cos(ang) * 11.5))
        pz_l = bz_c + int(round(math.sin(ang) * 11.5))
        if g.get(px_l, 2, pz_l) == AIR:
            g.set(px_l, 1, pz_l, ueg("floor_tile_light"))
            g.set(px_l, 2, pz_l, fdir("planter_tech" if k % 2 == 0 else "bench_museum", "north"))

    # =========================================================================
    # 5. NORTH WING: 5-STORY STARSHIP ORBITAL COMMAND BRIDGE (z = -118..-74)
    # =========================================================================
    # --- Bridge Floor 1 (y=1): Strategic War-Room & Curved Officer Bridge Deck ---
    g.fill(-16, 0, -110, 16, 0, -78, ueg("floor_tile_dark"))
    g.fill(-10, 0, -104, 10, 0, -82, ueg("floor_tile_light"))
    for tx in (-2, -1, 1, 2):
        g.set(tx, 1, -87, fdir("star_map_table", "south"))
    g.set(0, 1, -83, fdir("bridge_helm_console", "south"))
    g.set(0, 1, -84, fdir("shuttle_cockpit_seat", "south"))
    g.set(-6, 1, -86, fdir("tactical_radar_table", "south"))
    g.set(6, 1, -86, fdir("tactical_radar_table", "south"))
    # Continuous Bridge Officer Console Arcs on West & East Flanks
    for cz_b in range(-106, -83):
        if cz_b in (-96, -95):
            continue  # Clean walkway aisle
        g.set(-14, 1, cz_b, fdir("console_desk", "east"))
        g.set(14, 1, cz_b, fdir("console_desk", "west"))
        if cz_b % 3 == 0:
            g.set(-13, 1, cz_b, fdir("office_chair", "west"))
            g.set(13, 1, cz_b, fdir("office_chair", "east"))
    for mx in range(-12, 13, 2):
        g.set(mx, 3, -116, fdir("wall_monitor", "south"))
        g.set(mx, 4, -116, fdir("wall_monitor", "south"))
    g.set(0, 11, -96, fdir("aether_chandelier", "south"))

    # --- Bridge Floor 2 (y=13): Framed Quantum Fleet Compute + Staff Briefing + SMOOTH 1:1 TWIN STAIRS TO 3F! ---
    g.fill(-24, 12, -112, 24, 12, -80, ueg("floor_tile_dark"))
    g.fill(-12, 12, -100, 12, 12, -84, ueg("floor_tile_light"))
    # Smooth 1:1 Twin Staircases from 2F (y=13) up to 3F (y=25) at x=-15..-13 and x=13..15!
    for step in range(12):
        sy = 13 + step
        sz = -90 - step
        for wx in (-15, -14, -13, 13, 14, 15):
            g.set(wx, sy, sz, fdir("obsidian_stairs", "north"))
            g.set(wx, sy - 1, sz, ueg("titanium_plating"))
            g.fill(wx, sy + 1, sz, wx, sy + 4, sz, AIR)
    # Central Enclosed Golden Quantum Chandelier Core Sanctuary on 2F (x=-5..5, z=-109..-103)
    for qx in (-3, 0, 3):
        g.set(qx, 22, -106, fdir("quantum_core_cabinet", "south"))
        g.set(qx, 21, -106, fdir("quantum_core_cabinet", "south"))
        g.set(qx, 13, -106, fdir("holo_projector", "south"))
        g.set(qx, 12, -106, ueg("cable_floor_duct"))
    for gx in range(-5, 6):
        g.set(gx, 13, -103, fdir("glass_railing", "south"))
        g.set(gx, 12, -104, ueg("cable_floor_duct"))
    for sx in (-6, 6):
        g.fill(sx, 13, -108, sx, 22, -108, adir("energy_conduit_block", "y"))
        g.fill(sx, 13, -103, sx, 22, -103, adir("energy_conduit_block", "y"))
    # Continuous Server Rack Banks along 2F East/West Walls
    for az in range(-108, -86, 2):
        for dy in range(3):
            g.set(-24, 13 + dy, az, fdir("server_rack", "east"))
            g.set(-24, 13 + dy, az + 1, fdir("data_archive_shelf", "east"))
            g.set(24, 13 + dy, az, fdir("server_rack", "west"))
            g.set(24, 13 + dy, az + 1, fdir("data_archive_shelf", "west"))
    # Continuous Staff Briefing Conference Table + Holo Whiteboards (z=-95..-93)
    for cx_c in range(-6, 7):
        g.set(cx_c, 13, -95, fdir("conference_desk", "south"))
        g.set(cx_c, 13, -94, fdir("conference_desk", "north"))
        if cx_c % 2 == 0:
            g.set(cx_c, 13, -93, fdir("office_chair", "north"))
            g.set(cx_c, 13, -96, fdir("office_chair", "south"))
    g.set(0, 13, -86, fdir("hologram_globe", "south"))
    g.set(-9, 13, -94, fdir("whiteboard_holo", "east"))
    g.set(9, 13, -94, fdir("whiteboard_holo", "west"))
    # Staff Break Corner
    g.set(-20, 13, -84, fdir("vending_terminal", "south"))
    g.set(-18, 13, -84, fdir("water_cooler_dispenser", "south"))
    g.set(20, 13, -84, fdir("lounge_sofa_tech", "west"))
    g.set(20, 13, -85, fdir("lounge_sofa_tech", "west"))
    g.set(20, 13, -86, fdir("lounge_sofa_tech", "west"))

    # --- Bridge Floor 3 (y=25): Admiral's Panoramic Overlook Deck & Roof Radar Array ---
    g.fill(-18, 24, -110, 18, 24, -86, ueg("floor_tile_dark"))
    g.fill(-8, 24, -104, 8, 24, -88, ueg("floor_tile_light"))
    # Keep 2F->3F twin stair landings at (-15..-13, 25, -101) and (13..15, 25, -101) open!
    g.fill(-15, 25, -102, -13, 28, -99, AIR)
    g.fill(13, 25, -102, 15, 28, -99, AIR)
    g.set(0, 25, -90, fdir("bridge_helm_console", "south"))
    g.set(0, 25, -91, fdir("shuttle_cockpit_seat", "south"))
    for sx in (-5, -4, 4, 5):
        g.set(sx, 25, -94, fdir("star_map_table", "south"))
    g.set(0, 25, -96, fdir("tactical_radar_table", "south"))
    g.set(-10, 25, -96, fdir("element_orrery", "east"))
    g.set(10, 25, -96, fdir("crystal_cluster_display", "west"))
    g.set(0, 34, -94, fdir("aether_chandelier", "south"))
    g.set(-12, 37, -98, fdir("radar_dish", "south"))
    g.set(12, 37, -98, fdir("radar_dish", "south"))


def verify_chest_reachability(g: VoxelGrid, start: tuple[int, int, int], label: str) -> None:
    """Verify valid palette IDs, chest lid clearance, and walkable 2-high BFS routes to all chests."""
    # 1. Validate every annihilation:ueg_* block ID in palette exists in ueg_decor_catalog
    for state_str in g.palette:
        base = state_str.split("[", 1)[0]
        if base.startswith("annihilation:ueg_"):
            short_id = base.split(":", 1)[1]
            if short_id not in CATALOG_BY_ID:
                raise RuntimeError(f"[{label}] Unregistered UEG block ID in blueprint: {state_str}")

    NON_SOLID = {
        AIR, "minecraft:water", "minecraft:iron_bars",
        ueg("glass_railing"), ueg("stair_handrail_metal"), ueg("velvet_stanchion"),
        ueg("banner_stand"), ueg("museum_plaque"), ueg("beacon_bollard"),
        ueg("ceiling_lamp"), ueg("spot_floodlight"), ueg("wall_sconce_tech"),
        ueg("security_camera_mount"), ueg("emergency_alarm_beacon"),
        ueg("ceiling_cable_tray"), ueg("aether_chandelier"), ueg("neon_tube"),
    }

    def is_passable(blk: str) -> bool:
        return blk.split("[", 1)[0] in NON_SOLID

    def is_standable(x: int, y: int, z: int) -> bool:
        if not (g.min_x <= x <= g.min_x + g.sx - 1 and g.min_z <= z <= g.min_z + g.sz - 1):
            return False
        if not (g.min_y + 1 <= y <= g.min_y + g.sy - 3):
            return False
        below = g.get(x, y - 1, z)
        if below == AIR or below == "minecraft:water":
            return False
        return is_passable(g.get(x, y, z)) and is_passable(g.get(x, y + 1, z))

    for ch in g.chests:
        g.set(ch.x, ch.y, ch.z, AIR)
        g.set(ch.x, ch.y + 1, ch.z, AIR)
        g.set(ch.x, ch.y, ch.z - 1, AIR)
        g.set(ch.x, ch.y + 1, ch.z - 1, AIR)

    q = collections.deque([start])
    visited = {start}
    while q:
        x, y, z = q.popleft()
        for dx, dz in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nx, nz = x + dx, z + dz
            for dy in (0, 1, -1):
                ny = y + dy
                if (nx, ny, nz) not in visited and is_standable(nx, ny, nz):
                    visited.add((nx, ny, nz))
                    q.append((nx, ny, nz))

    unreachable = []
    for ch in g.chests:
        ok = any(
            (ch.x + dx, ch.y + dy, ch.z + dz) in visited
            for dx in range(-2, 3)
            for dz in range(-2, 3)
            for dy in (-1, 0, 1)
        )
        if not ok:
            unreachable.append((ch.x, ch.y, ch.z, ch.kind))
    if unreachable:
        raise RuntimeError(f"[{label}] Unreachable chests from {start}: {unreachable}")
    print(f"  [PASS] {label}: {len(g.palette)} valid palette states, all {len(g.chests)}/{len(g.chests)} chests reachable from {start}!")
