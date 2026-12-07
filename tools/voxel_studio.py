#!/usr/bin/env python3
"""
UEG 3D Voxel Architectural Studio & .uegstruct Blueprint Compiler (v5.6)
-----------------------------------------------------------------------
1. High-capacity sparse/dense numpy VoxelGrid supporting 260x260x150 megastructures;
2. Vectorized DDA 3D raycaster (perspective + orthographic) with realistic Minecraft block palette,
   directional sunlight shading, face-normal contrast, translucent glass blending, emissive glow,
   height fog, and cutaway interior views;
3. 4-Panel 1920x1080 Architectural Review Sheet generator:
   - Top-Left:     High-Angle 3/4 Exterior Perspective
   - Top-Right:    Monumental Front Elevation Perspective
   - Bottom-Left:  Mid-Story Cutaway Interior 3/4 View
   - Bottom-Right: Ground-Floor Architectural Floorplan
4. Compact GZIP + RLE `.uegstruct` binary blueprint exporter consumed directly by Java
   `UegStructureLoader` & `MonumentBuildQueue`.
"""
from __future__ import annotations

import gzip
import math
import pathlib
import struct
import time
from dataclasses import dataclass
from typing import Dict, List, Tuple

import numpy as np
from PIL import Image, ImageDraw, ImageFont

# Realistic Minecraft block RGBA + emissive flag
# (R, G, B, alpha [0..1], emissive_boost [0..1])
BLOCK_COLORS: Dict[str, Tuple[int, int, int, float, float]] = {
    "minecraft:air": (0, 0, 0, 0.0, 0.0),
    "minecraft:structure_void": (0, 0, 0, 0.0, 0.0),
    "minecraft:deepslate": (68, 70, 76, 1.0, 0.0),
    "minecraft:cobbled_deepslate": (64, 66, 72, 1.0, 0.0),
    "minecraft:polished_deepslate": (74, 78, 86, 1.0, 0.0),
    "minecraft:deepslate_tiles": (56, 60, 68, 1.0, 0.0),
    "minecraft:deepslate_bricks": (66, 70, 78, 1.0, 0.0),
    "minecraft:polished_blackstone_bricks": (42, 40, 48, 1.0, 0.0),
    "minecraft:polished_blackstone": (46, 44, 54, 1.0, 0.0),
    "minecraft:obsidian": (26, 20, 38, 1.0, 0.0),
    "minecraft:crying_obsidian": (46, 24, 78, 1.0, 0.35),
    "minecraft:smooth_quartz": (236, 234, 228, 1.0, 0.0),
    "minecraft:quartz_pillar": (228, 226, 220, 1.0, 0.0),
    "minecraft:chiseled_quartz_block": (230, 228, 222, 1.0, 0.0),
    "minecraft:quartz_block": (234, 232, 226, 1.0, 0.0),
    "minecraft:iron_block": (212, 218, 224, 1.0, 0.0),
    "minecraft:oxidized_cut_copper": (82, 162, 134, 1.0, 0.0),
    "minecraft:waxed_cut_copper": (194, 111, 77, 1.0, 0.0),
    "minecraft:waxed_exposed_cut_copper": (156, 124, 96, 1.0, 0.0),
    "minecraft:oxidized_copper_grate": (74, 152, 126, 0.72, 0.0),
    "minecraft:copper_bulb": (196, 128, 72, 1.0, 0.45),
    "minecraft:sea_lantern": (166, 238, 244, 1.0, 0.95),
    "minecraft:glowstone": (255, 224, 128, 1.0, 0.85),
    "minecraft:end_rod": (236, 244, 255, 0.85, 0.90),
    "minecraft:redstone_lamp": (248, 198, 108, 1.0, 0.75),
    "minecraft:amethyst_block": (154, 96, 214, 1.0, 0.35),
    "minecraft:cyan_stained_glass": (48, 186, 214, 0.38, 0.15),
    "minecraft:light_blue_stained_glass": (102, 208, 244, 0.36, 0.12),
    "minecraft:blue_stained_glass": (42, 88, 224, 0.42, 0.14),
    "minecraft:orange_stained_glass": (244, 126, 36, 0.44, 0.22),
    "minecraft:red_stained_glass": (214, 46, 46, 0.44, 0.18),
    "minecraft:yellow_stained_glass": (246, 216, 62, 0.40, 0.20),
    "minecraft:magenta_stained_glass": (208, 62, 226, 0.42, 0.22),
    "minecraft:purple_stained_glass": (146, 78, 218, 0.40, 0.18),
    "minecraft:green_stained_glass": (64, 152, 54, 0.40, 0.10),
    "minecraft:lime_stained_glass": (118, 228, 84, 0.38, 0.18),
    "minecraft:white_stained_glass": (240, 246, 255, 0.36, 0.24),
    "minecraft:brown_stained_glass": (122, 86, 56, 0.46, 0.05),
    "minecraft:gray_stained_glass": (74, 78, 86, 0.48, 0.04),
    "minecraft:black_stained_glass": (28, 30, 38, 0.56, 0.04),
    "minecraft:tinted_glass": (36, 42, 54, 0.56, 0.0),
    "minecraft:glass": (200, 230, 242, 0.28, 0.0),
    "minecraft:iron_bars": (132, 144, 156, 0.55, 0.0),
    "minecraft:chain": (78, 86, 98, 0.55, 0.0),
    "minecraft:lightning_rod": (208, 128, 82, 0.85, 0.25),
    "minecraft:bookshelf": (148, 112, 72, 1.0, 0.0),
    "minecraft:crafting_table": (156, 116, 76, 1.0, 0.0),
    "minecraft:blast_furnace": (84, 90, 98, 1.0, 0.0),
    "minecraft:anvil": (66, 70, 76, 1.0, 0.0),
    "minecraft:observer": (92, 96, 104, 1.0, 0.0),
    "minecraft:water": (38, 134, 214, 0.55, 0.08),
    "minecraft:lava": (248, 102, 22, 0.96, 0.92),
    "minecraft:grass_block": (92, 166, 78, 1.0, 0.0),
    "minecraft:moss_block": (96, 144, 58, 1.0, 0.0),
    "minecraft:oak_leaves": (66, 138, 56, 0.88, 0.0),
    "minecraft:spruce_leaves": (48, 96, 62, 0.88, 0.0),
    "minecraft:azalea_leaves": (84, 154, 62, 0.88, 0.0),
    "minecraft:flowering_azalea_leaves": (144, 116, 154, 0.90, 0.12),
    "minecraft:oak_log": (110, 84, 54, 1.0, 0.0),
    "minecraft:spruce_log": (78, 56, 36, 1.0, 0.0),
    "minecraft:stripped_oak_log": (168, 136, 86, 1.0, 0.0),
    "minecraft:magma_block": (228, 92, 32, 1.0, 0.72),
    "minecraft:blue_ice": (122, 184, 255, 1.0, 0.25),
    "minecraft:packed_ice": (152, 198, 246, 1.0, 0.15),
    "minecraft:snow_block": (236, 244, 252, 1.0, 0.08),
    "minecraft:emerald_block": (54, 216, 122, 1.0, 0.30),
    "minecraft:gold_block": (244, 206, 72, 1.0, 0.28),
    "minecraft:copper_block": (198, 114, 78, 1.0, 0.05),
    "minecraft:gilded_blackstone": (72, 62, 46, 1.0, 0.18),
    "minecraft:sculk_catalyst": (24, 54, 62, 1.0, 0.22),
    "minecraft:shroomlight": (248, 174, 82, 1.0, 0.85),
    "minecraft:prismarine_bricks": (88, 174, 162, 1.0, 0.0),
    "minecraft:dark_prismarine": (48, 86, 78, 1.0, 0.0),
    "minecraft:tuff_bricks": (96, 102, 98, 1.0, 0.0),
    "minecraft:polished_tuff": (106, 112, 108, 1.0, 0.0),
    "minecraft:annihilation:aether_crystal_block": (132, 108, 242, 1.0, 0.65),
    "annihilation:aether_crystal_block": (132, 108, 242, 1.0, 0.65),
    "annihilation:voidreach_alloy_block": (76, 44, 118, 1.0, 0.30),
    "annihilation:magnetic_confinement_ring": (54, 198, 244, 1.0, 0.60),
    "annihilation:singularity_stabilizer": (212, 92, 255, 1.0, 0.75),
    "annihilation:aether_altar_core": (244, 116, 255, 1.0, 0.95),
    # Dynamic placeholders (rendered in preview as signature electric cyan/gold)
    "@accent": (46, 212, 255, 1.0, 0.58),
    "@glass": (56, 204, 238, 0.38, 0.16),
    "@core": (255, 206, 62, 1.0, 0.98),
}

# Auto-register all 136 bespoke UEG architectural & 3D interior blocks from ueg_decor_catalog
try:
    from ueg_decor_catalog import UEG_DECOR_CATALOG as _UEG_CAT
    for _bid, _zh, _en, _tip, _kind, _st, _rgb, _em, _tr, _rm in _UEG_CAT:
        _alpha = 0.44 if _tr else (0.78 if _kind in ("catwalk", "model3d_noface") else 1.0)
        _eb = 0.82 if _em else 0.0
        BLOCK_COLORS[f"annihilation:{_bid}"] = (_rgb[0], _rgb[1], _rgb[2], _alpha, _eb)
except Exception:
    pass


def lookup_block_visual(state_str: str) -> Tuple[int, int, int, float, float]:
    if state_str in BLOCK_COLORS:
        return BLOCK_COLORS[state_str]
    base = state_str.split("[", 1)[0]
    if base in BLOCK_COLORS:
        return BLOCK_COLORS[base]
    if "quartz" in base:
        return (232, 230, 224, 1.0, 0.0)
    if "blackstone" in base:
        return (44, 42, 52, 1.0, 0.0)
    if "deepslate" in base:
        return (64, 68, 76, 1.0, 0.0)
    if "copper" in base:
        return (84, 162, 134, 1.0, 0.0)
    if "glass" in base:
        return (86, 202, 232, 0.38, 0.12)
    if "slab" in base or "stair" in base:
        return (120, 128, 138, 1.0, 0.0)
    return (140, 148, 158, 1.0, 0.0)


@dataclass
class ChestSpec:
    x: int
    y: int
    z: int
    facing: int  # 0=N, 1=S, 2=W, 3=E
    kind: int    # 0=museum_exhibit, 1=lab_supply, 2=vault_rare, 10..17=nexus_lore_1..8


class VoxelGrid:
    """Dense numpy uint16 voxel grid centered on local architectural coordinates."""

    def __init__(self, min_x: int, min_y: int, min_z: int, max_x: int, max_y: int, max_z: int):
        self.min_x, self.min_y, self.min_z = min_x, min_y, min_z
        self.sx = max_x - min_x + 1
        self.sy = max_y - min_y + 1
        self.sz = max_z - min_z + 1
        # Indexed as [y, z, x] so Y-slices are contiguous for fast RLE & rendering!
        self.data = np.zeros((self.sy, self.sz, self.sx), dtype=np.uint16)
        self.palette: List[str] = ["minecraft:air"]
        self.pal_map: Dict[str, int] = {"minecraft:air": 0}
        self.chests: List[ChestSpec] = []

    def pid(self, block_state: str) -> int:
        idx = self.pal_map.get(block_state)
        if idx is None:
            idx = len(self.palette)
            self.palette.append(block_state)
            self.pal_map[block_state] = idx
        return idx

    def _clip(self, x0, y0, z0, x1, y1, z1):
        xa, xb = min(x0, x1) - self.min_x, max(x0, x1) - self.min_x
        ya, yb = min(y0, y1) - self.min_y, max(y0, y1) - self.min_y
        za, zb = min(z0, z1) - self.min_z, max(z0, z1) - self.min_z
        xa, xb = max(0, xa), min(self.sx - 1, xb)
        ya, yb = max(0, ya), min(self.sy - 1, yb)
        za, zb = max(0, za), min(self.sz - 1, zb)
        if xa > xb or ya > yb or za > zb:
            return None
        return xa, xb + 1, ya, yb + 1, za, zb + 1

    def get(self, x: int, y: int, z: int) -> str:
        ix, iy, iz = x - self.min_x, y - self.min_y, z - self.min_z
        if 0 <= ix < self.sx and 0 <= iy < self.sy and 0 <= iz < self.sz:
            return self.palette[int(self.data[iy, iz, ix])]
        return "minecraft:air"

    def set(self, x: int, y: int, z: int, block: str) -> None:
        ix, iy, iz = x - self.min_x, y - self.min_y, z - self.min_z
        if 0 <= ix < self.sx and 0 <= iy < self.sy and 0 <= iz < self.sz:
            self.data[iy, iz, ix] = self.pid(block)

    def fill(self, x0: int, y0: int, z0: int, x1: int, y1: int, z1: int, block: str) -> None:
        c = self._clip(x0, y0, z0, x1, y1, z1)
        if c is None:
            return
        xa, xb, ya, yb, za, zb = c
        self.data[ya:yb, za:zb, xa:xb] = self.pid(block)

    def fill_if_air(self, x0: int, y0: int, z0: int, x1: int, y1: int, z1: int, block: str) -> None:
        c = self._clip(x0, y0, z0, x1, y1, z1)
        if c is None:
            return
        xa, xb, ya, yb, za, zb = c
        sub = self.data[ya:yb, za:zb, xa:xb]
        sub[sub == 0] = self.pid(block)

    def cylinder(self, cx: int, y0: int, cz: int, y1: int, r_out: float, r_in: float, block: str) -> None:
        r = int(math.ceil(r_out))
        c = self._clip(cx - r, y0, cz - r, cx + r, y1, cz + r)
        if c is None:
            return
        xa, xb, ya, yb, za, zb = c
        xs = np.arange(xa, xb) + self.min_x - cx
        zs = np.arange(za, zb) + self.min_z - cz
        d2 = zs[:, None] ** 2 + xs[None, :] ** 2
        mask = (d2 <= (r_out + 0.35) ** 2) & (d2 >= max(0.0, r_in - 0.25) ** 2)
        p = self.pid(block)
        self.data[ya:yb, za:zb, xa:xb][:, mask] = p

    def cone(self, cx: int, y0: int, cz: int, y1: int, r_bot: float, r_top: float, block: str, hollow_thick: float = 0.0) -> None:
        p = self.pid(block)
        span = max(1, y1 - y0)
        for y in range(min(y0, y1), max(y0, y1) + 1):
            frac = (y - y0) / span
            ro = r_bot + (r_top - r_bot) * frac
            ri = max(0.0, ro - hollow_thick) if hollow_thick > 0 else 0.0
            self.cylinder(cx, y, cz, y, ro, ri, block)

    def add_chest(self, x: int, y: int, z: int, facing: int, kind: int) -> None:
        self.chests.append(ChestSpec(x, y, z, facing, kind))

    def non_air_count(self) -> int:
        return int(np.count_nonzero(self.data))

    def export_uegstruct(
        self,
        out_path: pathlib.Path,
        clear_boxes: List[Tuple[int, int, int, int, int, int]] | None = None,
        clear_cylinders: List[Tuple[int, int, int, int, float]] | None = None,
    ) -> int:
        """
        Export compressed GZIP + RLE binary `.uegstruct` blueprint with exact separation of:
        - `minecraft:structure_void` (index 0): untouched exterior space skipped in O(1) by Java;
        - `minecraft:air` (explicit palette ID): architectural interior, doorways, vaults, plazas,
          helipad & arena airspace that MUST forcibly replace any natural stone/dirt/trees/water!
        """
        out_path.parent.mkdir(parents=True, exist_ok=True)
        solid = self.data != 0
        any_below = np.maximum.accumulate(solid, axis=0)
        any_above = np.maximum.accumulate(solid[::-1], axis=0)[::-1]
        any_left = np.maximum.accumulate(solid, axis=2)
        any_right = np.maximum.accumulate(solid[:, :, ::-1], axis=2)[:, :, ::-1]
        any_north = np.maximum.accumulate(solid, axis=1)
        any_south = np.maximum.accumulate(solid[:, ::-1, :], axis=1)[:, ::-1, :]

        # Every empty voxel enclosed vertically (floor..roof) OR horizontally above a floor (atrium/oculus/arena)
        interior_air = (~solid) & any_below & (any_above | (any_left & any_right) | (any_north & any_south))

        # Explicit open-sky architectural clear volumes (entrance plaza, helipad airspace, boss arena, bridges)
        if clear_boxes:
            for (x0, y0, z0, x1, y1, z1) in clear_boxes:
                c = self._clip(x0, y0, z0, x1, y1, z1)
                if c is not None:
                    xa, xb, ya, yb, za, zb = c
                    interior_air[ya:yb, za:zb, xa:xb] |= (~solid[ya:yb, za:zb, xa:xb])
        if clear_cylinders:
            for (cx, y0, cz, y1, r_out) in clear_cylinders:
                r = int(math.ceil(r_out))
                c = self._clip(cx - r, y0, cz - r, cx + r, y1, cz + r)
                if c is not None:
                    xa, xb, ya, yb, za, zb = c
                    xs = np.arange(xa, xb) + self.min_x - cx
                    zs = np.arange(za, zb) + self.min_z - cz
                    mask = (zs[:, None] ** 2 + xs[None, :] ** 2) <= (r_out + 0.35) ** 2
                    sub_s = solid[ya:yb, za:zb, xa:xb]
                    interior_air[ya:yb, za:zb, xa:xb][:, mask] |= (~sub_s[:, mask])

        # Always guarantee chest + 3x3x3 access neighborhood is carved air
        for ch in self.chests:
            c = self._clip(ch.x - 1, ch.y, ch.z - 1, ch.x + 1, ch.y + 2, ch.z + 1)
            if c is not None:
                xa, xb, ya, yb, za, zb = c
                interior_air[ya:yb, za:zb, xa:xb] |= (~solid[ya:yb, za:zb, xa:xb])

        exp_palette = list(self.palette)
        exp_palette[0] = "minecraft:structure_void"
        air_pid = len(exp_palette)
        exp_palette.append("minecraft:air")

        exp_data = self.data.copy()
        exp_data[interior_air] = air_pid

        n_solid = int(np.count_nonzero(solid))
        n_air = int(np.count_nonzero(interior_air))
        n_void = int(exp_data.size - n_solid - n_air)
        print(f"    [air-bake] solid={n_solid:,} | forced_interior_air={n_air:,} | exterior_void_skipped={n_void:,}")

        flat = exp_data.ravel()
        # Vectorized RLE encoding!
        diff_idx = np.flatnonzero(flat[1:] != flat[:-1]) + 1
        starts = np.concatenate(([0], diff_idx))
        ends = np.concatenate((diff_idx, [flat.size]))
        vals = flat[starts]
        lengths = ends - starts

        buf = bytearray()
        buf.extend(b"UEGS")
        buf.extend(struct.pack(">HhhhHHH", 1, self.min_x, self.min_y, self.min_z, self.sx, self.sy, self.sz))
        buf.extend(struct.pack(">H", len(exp_palette)))
        for s in exp_palette:
            b = s.encode("utf-8")
            buf.extend(struct.pack(">H", len(b)))
            buf.extend(b)
        buf.extend(struct.pack(">I", len(vals)))
        # Pack RLE pairs in bulk
        dt = np.dtype([("v", ">u2"), ("n", ">u4")])
        arr = np.empty(len(vals), dtype=dt)
        arr["v"] = vals
        arr["n"] = lengths
        buf.extend(arr.tobytes())
        buf.extend(struct.pack(">H", len(self.chests)))
        for ch in self.chests:
            buf.extend(struct.pack(">hhhBB", ch.x, ch.y, ch.z, ch.facing, ch.kind))

        compressed = gzip.compress(bytes(buf), compresslevel=6)
        out_path.write_bytes(compressed)
        return len(compressed)


# ==============================================================================
# High-Speed Vectorized 3D Voxel DDA Raycaster + 4-Panel Architectural Sheet
# ==============================================================================
def _build_color_lut(palette: List[str]):
    n = len(palette)
    rgb = np.zeros((n, 3), dtype=np.float32)
    alpha = np.zeros(n, dtype=np.float32)
    emissive = np.zeros(n, dtype=np.float32)
    for i, s in enumerate(palette):
        r, g, b, a, e = lookup_block_visual(s)
        rgb[i] = (r, g, b)
        alpha[i] = a
        emissive[i] = e
    return rgb, alpha, emissive


def render_perspective_view(
    grid: VoxelGrid,
    cam_pos: Tuple[float, float, float],
    look_at: Tuple[float, float, float],
    width: int = 940,
    height: int = 510,
    fov_deg: float = 44.0,
    y_cut_max: int | None = None,
    sky_top: Tuple[int, int, int] = (14, 24, 44),
    sky_bot: Tuple[int, int, int] = (32, 54, 82),
) -> Image.Image:
    """Vectorized 3D DDA voxel raytracer with directional lighting, glass blending & emissive glow."""
    rgb_lut, alpha_lut, emis_lut = _build_color_lut(grid.palette)
    vol = grid.data
    if y_cut_max is not None:
        cut_iy = max(1, min(grid.sy, y_cut_max - grid.min_y + 1))
        vol = vol[:cut_iy]
    sy, sz, sx = vol.shape

    # Camera orthonormal basis in grid-index space
    cam = np.array([cam_pos[0] - grid.min_x, cam_pos[1] - grid.min_y, cam_pos[2] - grid.min_z], dtype=np.float32)
    tgt = np.array([look_at[0] - grid.min_x, look_at[1] - grid.min_y, look_at[2] - grid.min_z], dtype=np.float32)
    fwd = tgt - cam
    fwd /= max(1e-6, float(np.linalg.norm(fwd)))
    world_up = np.array([0.0, 1.0, 0.0], dtype=np.float32)
    right = np.cross(fwd, world_up)
    right /= max(1e-6, float(np.linalg.norm(right)))
    up = np.cross(right, fwd)

    aspect = width / float(height)
    tan_half = math.tan(math.radians(fov_deg * 0.5))
    u = np.linspace(-1.0, 1.0, width, dtype=np.float32) * aspect * tan_half
    v = np.linspace(1.0, -1.0, height, dtype=np.float32) * tan_half
    uu, vv = np.meshgrid(u, v)

    # Ray directions [H, W, 3]
    dx = fwd[0] + uu * right[0] + vv * up[0]
    dy = fwd[1] + uu * right[1] + vv * up[1]
    dz = fwd[2] + uu * right[2] + vv * up[2]
    inv_len = 1.0 / np.sqrt(dx * dx + dy * dy + dz * dz)
    dx *= inv_len
    dy *= inv_len
    dz *= inv_len

    # Background sky gradient
    grad = np.linspace(0.0, 1.0, height, dtype=np.float32)[:, None, None]
    sky = (1.0 - grad) * np.array(sky_top, dtype=np.float32) + grad * np.array(sky_bot, dtype=np.float32)
    img = np.broadcast_to(sky, (height, width, 3)).copy()

    # Ray-AABB intersection with [0..sx, 0..sy, 0..sz]
    eps = 1e-6
    rx = np.where(np.abs(dx) < eps, eps, dx)
    ry = np.where(np.abs(dy) < eps, eps, dy)
    rz = np.where(np.abs(dz) < eps, eps, dz)

    t0x, t1x = (0.0 - cam[0]) / rx, (sx - cam[0]) / rx
    t0y, t1y = (0.0 - cam[1]) / ry, (sy - cam[1]) / ry
    t0z, t1z = (0.0 - cam[2]) / rz, (sz - cam[2]) / rz

    tmin = np.maximum(np.maximum(np.minimum(t0x, t1x), np.minimum(t0y, t1y)), np.minimum(t0z, t1z))
    tmax = np.minimum(np.minimum(np.maximum(t0x, t1x), np.maximum(t0y, t1y)), np.maximum(t0z, t1z))
    hit_box = (tmax > np.maximum(tmin, 0.0))

    ys, xs = np.nonzero(hit_box)
    if ys.size == 0:
        return Image.fromarray(np.clip(img, 0, 255).astype(np.uint8))

    # Compact active ray arrays
    t_start = np.maximum(tmin[ys, xs], 0.0) + 1e-3
    rdx, rdy, rdz = dx[ys, xs], dy[ys, xs], dz[ys, xs]
    px = cam[0] + rdx * t_start
    py = cam[1] + rdy * t_start
    pz = cam[2] + rdz * t_start

    ix = np.floor(px).astype(np.int32)
    iy = np.floor(py).astype(np.int32)
    iz = np.floor(pz).astype(np.int32)

    step_x = np.where(rdx >= 0, 1, -1).astype(np.int32)
    step_y = np.where(rdy >= 0, 1, -1).astype(np.int32)
    step_z = np.where(rdz >= 0, 1, -1).astype(np.int32)

    adx = np.maximum(np.abs(rdx), 1e-6)
    ady = np.maximum(np.abs(rdy), 1e-6)
    adz = np.maximum(np.abs(rdz), 1e-6)

    tdx = 1.0 / adx
    tdy = 1.0 / ady
    tdz = 1.0 / adz

    tmx = np.where(rdx >= 0, (ix + 1.0 - px), (px - ix)) * tdx
    tmy = np.where(rdy >= 0, (iy + 1.0 - py), (py - iy)) * tdy
    tmz = np.where(rdz >= 0, (iz + 1.0 - pz), (pz - iz)) * tdz

    accum_rgb = np.zeros((ys.size, 3), dtype=np.float32)
    trans = np.ones(ys.size, dtype=np.float32)
    alive = np.ones(ys.size, dtype=bool)
    last_axis = np.full(ys.size, 1, dtype=np.int8)  # 0=x, 1=y, 2=z

    # Sun directional shading factors per face normal (top brightest, x-side mid, z-side darker)
    max_steps = int((sx + sy + sz) * 1.45)
    active_idx = np.arange(ys.size, dtype=np.int32)

    for _ in range(max_steps):
        if active_idx.size == 0:
            break
        ax = ix[active_idx]
        ay = iy[active_idx]
        az = iz[active_idx]

        in_b = (ax >= 0) & (ax < sx) & (ay >= 0) & (ay < sy) & (az >= 0) & (az < sz)
        if not np.all(in_b):
            active_idx = active_idx[in_b]
            if active_idx.size == 0:
                break
            ax, ay, az = ix[active_idx], iy[active_idx], iz[active_idx]

        vids = vol[ay, az, ax]
        hit_m = vids != 0
        if np.any(hit_m):
            h_idx = active_idx[hit_m]
            hv = vids[hit_m]
            ha = alpha_lut[hv]
            he = emis_lut[hv]
            hcol = rgb_lut[hv]

            # Directional face lighting + subtle elevation lighting for rich architectural readability
            la = last_axis[h_idx]
            face_shade = np.where(la == 1, 1.08, np.where(la == 0, 0.84, 0.68)).astype(np.float32)
            # Bottom face darker
            face_shade = np.where((la == 1) & (step_y[h_idx] > 0), 0.52, face_shade)
            elev = np.clip(ay[hit_m] / max(1.0, float(sy)), 0.0, 1.0)
            ao = 0.80 + 0.24 * elev
            shade = np.maximum(face_shade * ao, he * 1.22 + 0.15)
            shaded = np.clip(hcol * shade[:, None], 0.0, 255.0)

            # Atmospheric depth tint
            dist_t = np.minimum(np.minimum(tmx[h_idx], tmy[h_idx]), tmz[h_idx]) + t_start[h_idx]
            fog = np.clip((dist_t - 180.0) / 360.0, 0.0, 0.35)[:, None]
            fog_col = np.array(sky_bot, dtype=np.float32)
            shaded = shaded * (1.0 - fog) + fog_col * fog

            contrib = (trans[h_idx] * ha)[:, None]
            accum_rgb[h_idx] += shaded * contrib
            trans[h_idx] *= (1.0 - ha)
            # Terminate opaque rays
            still = trans[active_idx] > 0.04
            if not np.all(still):
                active_idx = active_idx[still]
                if active_idx.size == 0:
                    break

        # DDA step on active rays
        x_m = tmx[active_idx]
        y_m = tmy[active_idx]
        z_m = tmz[active_idx]
        go_x = (x_m <= y_m) & (x_m <= z_m)
        go_y = (~go_x) & (y_m <= z_m)
        go_z = (~go_x) & (~go_y)

        if np.any(go_x):
            gx = active_idx[go_x]
            ix[gx] += step_x[gx]
            tmx[gx] += tdx[gx]
            last_axis[gx] = 0
        if np.any(go_y):
            gy = active_idx[go_y]
            iy[gy] += step_y[gy]
            tmy[gy] += tdy[gy]
            last_axis[gy] = 1
        if np.any(go_z):
            gz = active_idx[go_z]
            iz[gz] += step_z[gz]
            tmz[gz] += tdz[gz]
            last_axis[gz] = 2

    img[ys, xs] = accum_rgb + img[ys, xs] * trans[:, None]
    return Image.fromarray(np.clip(img, 0, 255).astype(np.uint8), mode="RGB")


def render_floorplan(grid: VoxelGrid, y_slice: int, width: int = 940, height: int = 510) -> Image.Image:
    """High-contrast architectural floorplan at `y_slice` (walls solid, floors dimmed, lights bright)."""
    rgb_lut, _, emis_lut = _build_color_lut(grid.palette)
    iy_floor = max(0, min(grid.sy - 1, y_slice - grid.min_y))
    iy_wall = max(0, min(grid.sy - 1, y_slice + 2 - grid.min_y))

    fl = grid.data[iy_floor]  # [sz, sx]
    wl = grid.data[iy_wall]   # [sz, sx]

    canvas = np.full((grid.sz, grid.sx, 3), (12, 18, 28), dtype=np.float32)
    if iy_floor > 0:
        below = grid.data[iy_floor - 1]
        visible_floor = (fl == 0) & (below != 0)
        canvas[visible_floor] = rgb_lut[below[visible_floor]] * 0.54
    m_fl = fl != 0
    canvas[m_fl] = rgb_lut[fl[m_fl]] * 0.65
    m_wl = wl != 0
    canvas[m_wl] = np.clip(rgb_lut[wl[m_wl]] * (1.05 + emis_lut[wl[m_wl]][:, None] * 0.3), 0, 255)

    # Mark museum chests as vivid gold dots
    for ch in grid.chests:
        ix, iz = ch.x - grid.min_x, ch.z - grid.min_z
        if 1 <= ix < grid.sx - 1 and 1 <= iz < grid.sz - 1:
            canvas[iz - 1:iz + 2, ix - 1:ix + 2] = (255, 212, 56)

    im = Image.fromarray(canvas.astype(np.uint8), mode="RGB")
    scale = min((width - 24) / grid.sx, (height - 24) / grid.sz)
    nw, nh = max(1, int(grid.sx * scale)), max(1, int(grid.sz * scale))
    im = im.resize((nw, nh), Image.NEAREST)
    out = Image.new("RGB", (width, height), (10, 16, 26))
    out.paste(im, ((width - nw) // 2, (height - nh) // 2))
    return out


def render_review_sheet(
    grid: VoxelGrid,
    title: str,
    out_png: pathlib.Path,
    aerial_cam: Tuple[float, float, float],
    front_cam: Tuple[float, float, float],
    cutaway_cam: Tuple[float, float, float],
    look_at: Tuple[float, float, float],
    cutaway_y: int,
    floorplan_y: int,
    sky_top=(14, 24, 44),
    sky_bot=(34, 58, 86),
    front_target: Tuple[float, float, float] | None = None,
    cutaway_target: Tuple[float, float, float] | None = None,
) -> float:
    t0 = time.time()
    p1 = render_perspective_view(grid, aerial_cam, look_at, 936, 496, 42.0, None, sky_top, sky_bot)
    p2 = render_perspective_view(grid, front_cam, front_target or look_at, 936, 496, 44.0, None, sky_top, sky_bot)
    p3 = render_perspective_view(grid, cutaway_cam, cutaway_target or look_at, 936, 496, 44.0, cutaway_y, sky_top, sky_bot)
    p4 = render_floorplan(grid, floorplan_y, 936, 496)

    sheet = Image.new("RGB", (1920, 1080), (8, 13, 22))
    draw = ImageDraw.Draw(sheet)
    sheet.paste(p1, (16, 52))
    sheet.paste(p2, (968, 52))
    sheet.paste(p3, (16, 568))
    sheet.paste(p4, (968, 568))

    # Crisp borders & captions
    for bx, by in ((16, 52), (968, 52), (16, 568), (968, 568)):
        draw.rectangle((bx - 1, by - 1, bx + 936, by + 496), outline=(46, 212, 255))

    font_path = pathlib.Path(r"C:\Windows\Fonts\Noto Sans SC Bold (TrueType).otf")
    if font_path.exists():
        f_title = ImageFont.truetype(str(font_path), 24)
        f_lbl = ImageFont.truetype(str(font_path), 16)
    else:
        f_title = ImageFont.load_default()
        f_lbl = ImageFont.load_default()

    draw.text((20, 12), f"{title}  |  {grid.sx}×{grid.sz}×{grid.sy}  |  {grid.non_air_count():,} blocks", fill=(180, 245, 255), font=f_title)
    labels = [
        (26, 60, "1. 高空 3/4 鸟瞰外观 (Exterior Aerial)"),
        (978, 60, "2. 正面低角宏伟立面 (Front Elevation)"),
        (26, 576, f"3. 中层内部剖面透视 Y<={cutaway_y} (Interior Cutaway)"),
        (978, 576, f"4. 地面层建筑动线平面图 Y={floorplan_y} (Floorplan + 金点=文物箱)"),
    ]
    for lx, ly, txt in labels:
        draw.rectangle((lx - 4, ly - 2, lx + 380, ly + 22), fill=(6, 12, 20))
        draw.text((lx, ly), txt, fill=(235, 250, 255), font=f_lbl)

    out_png.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out_png)
    return time.time() - t0


def render_interior_showcase(
    grid: VoxelGrid,
    title: str,
    out_png: pathlib.Path,
    panels: List[Tuple[Tuple[float, float, float], Tuple[float, float, float], int, str]],
    sky_top=(12, 20, 36),
    sky_bot=(24, 42, 66),
) -> float:
    """Render a 1920x1080 4-panel close-up interior cutaway review sheet for deep room inspection."""
    t0 = time.time()
    sheet = Image.new("RGB", (1920, 1080), (8, 13, 22))
    draw = ImageDraw.Draw(sheet)
    positions = [(16, 52), (968, 52), (16, 568), (968, 568)]
    font_path = pathlib.Path(r"C:\Windows\Fonts\Noto Sans SC Bold (TrueType).otf")
    if font_path.exists():
        f_title = ImageFont.truetype(str(font_path), 24)
        f_lbl = ImageFont.truetype(str(font_path), 16)
    else:
        f_title = ImageFont.load_default()
        f_lbl = ImageFont.load_default()

    draw.text((20, 12), f"{title}  |  室内近景四宫格精装审图", fill=(180, 245, 255), font=f_title)
    for idx, (cam, target, cut_y, label) in enumerate(panels[:4]):
        bx, by = positions[idx]
        im = render_perspective_view(grid, cam, target, 936, 496, 46.0, cut_y, sky_top, sky_bot)
        sheet.paste(im, (bx, by))
        draw.rectangle((bx - 1, by - 1, bx + 936, by + 496), outline=(46, 212, 255))
        draw.rectangle((bx + 6, by + 6, bx + 480, by + 30), fill=(6, 12, 20))
        draw.text((bx + 10, by + 8), label, fill=(235, 250, 255), font=f_lbl)

    out_png.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out_png)
    return time.time() - t0
