#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Master catalog of all 136 UEG Sci-Fi Architecture & 3D Interior Blocks (v5.7).
Shared single source of truth for:
  - tools/generate_ueg_decor_assets.py (textures, animations, 3D JSON models, blockstates, recipes, loot, lang)
  - tools/voxel_studio.py (3D raycaster palette, emissive & glass flags)
  - tools/audit_aether_dlc.py (automated integrity audit)
"""
from __future__ import annotations

# Each entry:
# (id, zh, en, tip, kind, base_tex_or_style, rgb, emissive, translucent, recipe_mat)
# kind: cube | pillar | glass | stairs | slab | wall | catwalk | model3d
UEG_DECOR_CATALOG: list[tuple[str, str, str, str, str, str, tuple[int, int, int], bool, bool, str]] = [
    # ===== A. 外立面、结构体与楼梯/半砖/矮墙/管廊套件 (40) =====
    ("ueg_titanium_plating", "UEG 暗钛装甲板", "UEG Titanium Plating", "暗钛合金外墙与防爆骨架板", "cube", "titanium_plating", (44, 52, 66), False, False, "deepslate"),
    ("ueg_titanium_ribbed", "UEG 暗钛加强肋柱", "UEG Ribbed Titanium Pillar", "可横纵铺设的暗钛加强肋柱", "pillar", "titanium_ribbed", (52, 62, 78), False, False, "deepslate"),
    ("ueg_ceramic_wall", "UEG 微晶白瓷墙", "UEG Micro-Ceramic Wall", "高纯微晶白瓷科技幕墙", "cube", "ceramic_wall", (228, 234, 240), False, False, "quartz"),
    ("ueg_ceramic_panel", "UEG 纳米陶瓷分格幕墙", "UEG Ceramic Facade Panel", "纳米陶瓷分格饰面幕墙", "cube", "ceramic_panel", (214, 224, 234), False, False, "quartz"),
    ("ueg_copper_cladding", "UEG 航天暖铜装甲板", "UEG Aerospace Copper Cladding", "航天压纹暖铜外装甲板", "cube", "copper_cladding", (196, 118, 72), False, False, "copper"),
    ("ueg_oxidized_truss", "UEG 氧化铜空间桁架", "UEG Oxidized Space Truss", "镂空氧化铜空间承重桁架", "model3d_noface", "oxidized_truss", (74, 154, 138), False, False, "copper"),
    ("ueg_obsidian_hull", "UEG 黑曜磁约束船壳", "UEG Obsidian Magnet Hull", "黑曜磁约束轨道船壳甲", "cube", "obsidian_hull", (28, 24, 42), False, False, "obsidian"),
    ("ueg_hazard_stripe", "UEG 工业警示带", "UEG Hazard Stripe", "工业安全警戒与起降区标线", "cube", "hazard_stripe", (216, 172, 42), False, False, "deepslate"),
    ("ueg_vent_grate", "UEG 工业散热格栅", "UEG Industrial Vent Grate", "工业百叶散热通风格栅", "cube", "vent_grate", (58, 68, 82), False, False, "iron"),
    ("ueg_floor_tile_dark", "UEG 暗钛科研地砖", "UEG Dark Lab Floor Tile", "暗钛防滑科研精密地砖", "cube", "floor_dark", (38, 46, 58), False, False, "deepslate"),
    ("ueg_floor_tile_light", "UEG 白瓷展厅地砖", "UEG Light Gallery Floor Tile", "白瓷青金嵌线展厅大理石砖", "cube", "floor_light", (218, 226, 232), False, False, "quartz"),
    ("ueg_catwalk_grate", "UEG 镂空检修栈桥", "UEG Catwalk Grate", "镂空高位检修钢格栅栈桥", "catwalk", "catwalk_grate", (86, 102, 116), False, False, "iron"),

    ("ueg_titanium_stairs", "UEG 暗钛装甲楼梯", "UEG Titanium Stairs", "暗钛装甲建筑阶梯", "stairs", "ueg_titanium_plating", (44, 52, 66), False, False, "deepslate"),
    ("ueg_titanium_slab", "UEG 暗钛装甲半砖", "UEG Titanium Slab", "暗钛装甲建筑半砖", "slab", "ueg_titanium_plating", (44, 52, 66), False, False, "deepslate"),
    ("ueg_titanium_wall", "UEG 暗钛防爆矮墙", "UEG Titanium Wall", "暗钛防爆柱廊矮墙", "wall", "ueg_titanium_plating", (44, 52, 66), False, False, "deepslate"),
    ("ueg_ceramic_stairs", "UEG 白瓷展厅主楼梯", "UEG Ceramic Stairs", "博物馆微晶白瓷宏伟主梯", "stairs", "ueg_ceramic_wall", (228, 234, 240), False, False, "quartz"),
    ("ueg_ceramic_slab", "UEG 白瓷展厅半砖", "UEG Ceramic Slab", "微晶白瓷挑檐与台座半砖", "slab", "ueg_ceramic_wall", (228, 234, 240), False, False, "quartz"),
    ("ueg_ceramic_wall_fence", "UEG 白瓷柱廊矮墙", "UEG Ceramic Wall", "微晶白瓷展厅矮墙围栏", "wall", "ueg_ceramic_wall", (228, 234, 240), False, False, "quartz"),
    ("ueg_copper_stairs", "UEG 暖铜斜甲楼梯", "UEG Copper Cladding Stairs", "航天暖铜斜甲阶梯", "stairs", "ueg_copper_cladding", (196, 118, 72), False, False, "copper"),
    ("ueg_copper_slab", "UEG 暖铜斜甲半砖", "UEG Copper Cladding Slab", "航天暖铜斜甲半砖", "slab", "ueg_copper_cladding", (196, 118, 72), False, False, "copper"),
    ("ueg_obsidian_stairs", "UEG 黑曜磁极楼梯", "UEG Obsidian Hull Stairs", "黑曜磁极轨道阶梯", "stairs", "ueg_obsidian_hull", (28, 24, 42), False, False, "obsidian"),
    ("ueg_obsidian_slab", "UEG 黑曜磁极半砖", "UEG Obsidian Hull Slab", "黑曜磁极轨道半砖", "slab", "ueg_obsidian_hull", (28, 24, 42), False, False, "obsidian"),
    ("ueg_titanium_hex_panel", "UEG 六边形蜂窝装甲", "UEG Hex Titanium Panel", "六边形蜂窝吸波暗钛舱壁", "cube", "hex_panel", (48, 58, 74), False, False, "deepslate"),
    ("ueg_ceramic_fluted_pillar", "UEG 竖槽白瓷巨柱", "UEG Fluted Ceramic Pillar", "竖槽古典科幻白瓷巨柱", "pillar", "ceramic_fluted", (234, 238, 244), False, False, "quartz"),
    ("ueg_copper_riveted_trim", "UEG 铆接暖铜腰线板", "UEG Riveted Copper Trim", "铆接暖铜楼层腰线饰板", "cube", "copper_trim", (184, 108, 66), False, False, "copper"),
    ("ueg_acoustic_baffle", "UEG 声学吸音墙板", "UEG Acoustic Baffle Wall", "科研报告厅声学多孔吸音墙板", "cube", "acoustic_baffle", (132, 146, 162), False, False, "quartz"),
    ("ueg_reinforced_deck", "UEG 重型防滑起降甲板", "UEG Reinforced Deck", "停机坪与星港重型防滑甲板", "cube", "reinforced_deck", (54, 60, 70), False, False, "deepslate"),
    ("ueg_cable_floor_duct", "UEG 光纤线缆地沟砖", "UEG Cable Floor Duct", "透明钢化光纤线缆地沟砖", "cube", "cable_duct", (42, 82, 108), True, False, "iron"),
    ("ueg_oxidized_copper_pillar", "UEG 氧化铜子午巨柱", "UEG Oxidized Copper Pillar", "铆接氧化铜子午大拱巨柱", "pillar", "oxidized_pillar", (76, 158, 142), False, False, "copper"),
    ("ueg_oxidized_copper_stairs", "UEG 氧化铜子午楼梯", "UEG Oxidized Copper Stairs", "氧化铜子午穹顶斜阶梯", "stairs", "ueg_oxidized_copper_pillar", (76, 158, 142), False, False, "copper"),
    ("ueg_oxidized_copper_slab", "UEG 氧化铜子午半砖", "UEG Oxidized Copper Slab", "氧化铜子午穹顶收边半砖", "slab", "ueg_oxidized_copper_pillar", (76, 158, 142), False, False, "copper"),
    ("ueg_basalt_structural_shoe", "UEG 玄武岩抗震基座", "UEG Basalt Structural Shoe", "玄武岩重型抗震建筑柱靴基座", "cube", "basalt_shoe", (36, 38, 46), False, False, "deepslate"),
    ("ueg_ceiling_coffer_tile", "UEG 凹格吸顶天花板", "UEG Coffered Ceiling Tile", "博物馆凹格吸顶科技天花板", "cube", "ceiling_coffer", (184, 194, 206), False, False, "quartz"),
    ("ueg_ceiling_cable_tray", "UEG 吊顶电缆桥架", "UEG Ceiling Cable Tray", "吊顶工业电缆光纤桥架", "model3d", "ceiling_tray", (76, 88, 102), False, False, "iron"),
    ("ueg_wall_pipe_copper", "UEG 贴墙暖铜热换双管", "UEG Wall Copper Pipes", "贴墙高压暖铜工业热交换双管", "model3d", "wall_pipe_copper", (202, 120, 68), False, False, "copper"),
    ("ueg_wall_pipe_coolant", "UEG 贴墙冰青冷却液管", "UEG Wall Coolant Pipe", "贴墙透明冰青低温冷却液导管", "model3d", "wall_pipe_coolant", (78, 224, 242), True, True, "glass"),
    ("ueg_floor_grate_drain", "UEG 实验室防溢流地栅", "UEG Lab Floor Drain Grate", "实验室防溢流工业排水地栅", "cube", "floor_drain", (68, 78, 90), False, False, "iron"),
    ("ueg_walkway_arrow_tile", "UEG 发光动线箭头砖", "UEG Illuminated Arrow Tile", "发光参观动线地面方向引导砖", "model3d", "walkway_arrow", (62, 188, 224), True, False, "deepslate"),
    ("ueg_stair_handrail_metal", "UEG 暗钛金属楼梯扶手", "UEG Metal Stair Handrail", "暗钛金属拉丝楼梯安全扶手", "model3d", "stair_handrail", (134, 152, 170), False, False, "iron"),
    ("ueg_curtain_wall_mullion", "UEG 铝钛龙骨落地幕墙", "UEG Mullion Curtain Wall", "博物馆竖向铝钛龙骨落地幕墙", "glass", "curtain_mullion", (112, 188, 214), False, True, "glass"),

    # ===== B. 光学玻璃、能量光带与建筑照明 (16) =====
    ("ueg_armored_glass", "UEG 装甲观测玻璃", "UEG Armored Glass", "高透钛合金边框观测玻璃", "glass", "armored_glass", (128, 206, 228), False, True, "glass"),
    ("ueg_aether_stained_glass", "UEG 以太星辉光学玻璃", "UEG Aether Stained Glass", "以太靛紫柔光光学玻璃", "glass", "aether_glass", (142, 92, 226), True, True, "glass"),
    ("ueg_skylight_grid", "UEG 穹顶采光网格玻璃", "UEG Skylight Grid Glass", "子午仪穹顶采光网格玻璃", "glass", "skylight_grid", (148, 222, 238), False, True, "glass"),
    ("ueg_light_strip_cyan", "UEG 冰青冷光灯带", "UEG Cyan Light Strip", "冰青冷光嵌入式科研灯带", "cube", "light_cyan", (82, 236, 255), True, False, "lamp"),
    ("ueg_light_strip_amber", "UEG 琥珀暖光博物馆灯带", "UEG Amber Gallery Light Strip", "琥珀暖光博物馆洗墙灯带", "cube", "light_amber", (255, 198, 96), True, False, "lamp"),
    ("ueg_light_strip_violet", "UEG 以太紫光导能灯带", "UEG Violet Aether Light Strip", "以太紫光星港导能光带", "cube", "light_violet", (184, 108, 255), True, False, "lamp"),
    ("ueg_ceiling_lamp", "UEG 嵌入式 3D 穹顶吊灯", "UEG Ceiling Disc Lamp", "穹顶与走廊嵌入式 3D 吊灯盘", "model3d", "ceiling_lamp", (222, 248, 255), True, False, "lamp"),
    ("ueg_floor_guide_light", "UEG 地面动线导引光砖", "UEG Floor Guide Light", "地面动线导引与停机坪跑道灯", "cube", "floor_guide", (92, 218, 248), True, False, "lamp"),
    ("ueg_neon_tube", "UEG 悬浮等离子灯管", "UEG Plasma Neon Tube", "可横纵吊装的悬浮等离子灯管", "pillar_model", "neon_tube", (126, 244, 255), True, False, "lamp"),
    ("ueg_energy_conduit_block", "UEG 高压脉冲导能管", "UEG Pulse Energy Conduit", "脉冲流动高压等离子导能管", "pillar", "energy_conduit", (72, 218, 255), True, False, "lamp"),
    ("ueg_frosted_lab_glass", "UEG 实验室磨砂隔断玻璃", "UEG Frosted Lab Glass", "洁净实验室磨砂隐私隔断玻璃", "glass", "frosted_glass", (196, 216, 226), False, True, "glass"),
    ("ueg_hologram_barrier", "UEG 激光警戒光幕墙", "UEG Hologram Barrier", "动态扫描线激光警戒光幕墙", "glass", "holo_barrier", (68, 238, 255), True, True, "glass"),
    ("ueg_light_strip_emerald", "UEG 生态翠光补光灯带", "UEG Emerald Grow Light Strip", "生态翠光水培穹顶补光灯带", "cube", "light_emerald", (96, 244, 168), True, False, "lamp"),
    ("ueg_wall_sconce_tech", "UEG 科幻双光壁挂氛围灯", "UEG Tech Wall Sconce", "科幻双光走廊壁挂氛围灯", "model3d", "wall_sconce", (166, 236, 255), True, False, "lamp"),
    ("ueg_spot_floodlight", "UEG 博物馆轨道聚光射灯", "UEG Track Spotlight", "博物馆轨道聚光投射灯", "model3d", "spot_floodlight", (255, 236, 184), True, False, "lamp"),
    ("ueg_beacon_bollard", "UEG 迎宾广场发光地桩灯", "UEG Plaza Beacon Bollard", "迎宾广场与停机坪矮柱地灯", "model3d", "beacon_bollard", (112, 234, 252), True, False, "lamp"),

    # ===== C. 11 元素全息博物馆徽章壁砖 (11) =====
    ("ueg_emblem_pyro", "UEG 炽火元素徽章砖", "UEG Pyro Emblem Tile", "炽火本征元素发光博物馆徽章砖", "cube", "emblem_pyro", (245, 108, 48), True, False, "deepslate"),
    ("ueg_emblem_cryo", "UEG 极冰元素徽章砖", "UEG Cryo Emblem Tile", "极冰本征元素发光博物馆徽章砖", "cube", "emblem_cryo", (118, 224, 255), True, False, "deepslate"),
    ("ueg_emblem_hydro", "UEG 沧水元素徽章砖", "UEG Hydro Emblem Tile", "沧水本征元素发光博物馆徽章砖", "cube", "emblem_hydro", (56, 148, 248), True, False, "deepslate"),
    ("ueg_emblem_electro", "UEG 奔雷元素徽章砖", "UEG Electro Emblem Tile", "奔雷本征元素发光博物馆徽章砖", "cube", "emblem_electro", (196, 112, 255), True, False, "deepslate"),
    ("ueg_emblem_anemo", "UEG 罡风元素徽章砖", "UEG Anemo Emblem Tile", "罡风本征元素发光博物馆徽章砖", "cube", "emblem_anemo", (82, 232, 188), True, False, "deepslate"),
    ("ueg_emblem_geo", "UEG 厚岩元素徽章砖", "UEG Geo Emblem Tile", "厚岩本征元素发光博物馆徽章砖", "cube", "emblem_geo", (236, 186, 76), True, False, "deepslate"),
    ("ueg_emblem_dendro", "UEG 青木元素徽章砖", "UEG Dendro Emblem Tile", "青木本征元素发光博物馆徽章砖", "cube", "emblem_dendro", (114, 218, 72), True, False, "deepslate"),
    ("ueg_emblem_optico", "UEG 辉光元素徽章砖", "UEG Optico Emblem Tile", "辉光本征元素发光博物馆徽章砖", "cube", "emblem_optico", (255, 244, 178), True, False, "deepslate"),
    ("ueg_emblem_birtho", "UEG 生相元素徽章砖", "UEG Birtho Emblem Tile", "生相本征元素发光博物馆徽章砖", "cube", "emblem_birtho", (88, 245, 134), True, False, "deepslate"),
    ("ueg_emblem_deatho", "UEG 凋相元素徽章砖", "UEG Deatho Emblem Tile", "凋相本征元素发光博物馆徽章砖", "cube", "emblem_deatho", (142, 116, 172), True, False, "deepslate"),
    ("ueg_emblem_voido", "UEG 虚空元素徽章砖", "UEG Voido Emblem Tile", "虚空本征元素发光博物馆徽章砖", "cube", "emblem_voido", (166, 72, 248), True, False, "deepslate"),

    # ===== D. 科研实验室、量子超算与重工医疗 3D 家具 (30) =====
    ("ueg_console_desk", "UEG 全息科研主控台", "UEG Holographic Console Desk", "倾斜双屏全息科研主控操作台", "model3d", "console_desk", (68, 178, 212), True, False, "iron"),
    ("ueg_server_rack", "UEG 量子超算机柜", "UEG Quantum Server Rack", "动态指示灯量子超算机柜", "model3d", "server_rack", (42, 58, 78), True, False, "iron"),
    ("ueg_lab_bench", "UEG 精密化学实验台", "UEG Chemistry Lab Bench", "不锈钢精密化学实验台与试剂架", "model3d", "lab_bench", (188, 202, 214), False, False, "iron"),
    ("ueg_fume_hood", "UEG 生物安全通风橱", "UEG Biosafety Fume Hood", "负压透明生物安全通风橱", "model3d", "fume_hood", (146, 218, 228), True, True, "iron"),
    ("ueg_microscope_station", "UEG 电子显微分析仪", "UEG Electron Microscope", "电子显微成像分析工作站", "model3d", "microscope", (174, 198, 216), True, False, "iron"),
    ("ueg_centrifuge_rack", "UEG 元素样本试管架台", "UEG Sample Vial Rack", "多色元素标本试管分析架台", "model3d", "centrifuge_rack", (162, 212, 224), True, False, "iron"),
    ("ueg_cryo_pod_lower", "UEG 黄金纪元休眠舱底座", "UEG Cryo Pod Base", "黄金纪元休眠舱底座（与上舱成对）", "model3d", "cryo_lower", (72, 186, 228), True, True, "iron"),
    ("ueg_cryo_pod_upper", "UEG 黄金纪元休眠舱上舱", "UEG Cryo Pod Canopy", "黄金纪元休眠舱上舱（生命维生顶盖）", "model3d", "cryo_upper", (98, 218, 248), True, True, "iron"),
    ("ueg_data_archive_shelf", "UEG 光盘黑匣子档案柜", "UEG Data Archive Shelf", "光盘矩阵与黑匣子史料档案柜", "model3d", "archive_shelf", (68, 92, 122), True, False, "iron"),
    ("ueg_wall_monitor", "UEG 挂墙全息战术屏", "UEG Wall Hologram Monitor", "超薄挂墙式全息数据战术屏", "model3d", "wall_monitor", (72, 228, 248), True, False, "lamp"),
    ("ueg_radar_dish", "UEG 深空射电雷达碟", "UEG Deep-Space Radar Dish", "深空射电通信抛物面雷达碟", "model3d", "radar_dish", (196, 206, 218), True, False, "iron"),
    ("ueg_cooling_manifold", "UEG 暖铜冷却歧管组", "UEG Copper Cooling Manifold", "高压工业暖铜冷却歧管组", "model3d", "cooling_manifold", (204, 124, 70), False, False, "copper"),
    ("ueg_spectrometer_unit", "UEG 激光拉曼光谱仪", "UEG Laser Spectrometer", "激光拉曼元素光谱分析仪", "model3d", "spectrometer", (142, 108, 232), True, True, "iron"),
    ("ueg_glovebox_isolator", "UEG 惰性气体手套箱", "UEG Inert Glovebox Isolator", "正压惰性气体密闭手套操作箱", "model3d", "glovebox", (176, 218, 228), True, True, "iron"),
    ("ueg_cleanroom_locker", "UEG 防辐射洁净服储物柜", "UEG Cleanroom Locker", "防辐射洁净服个人储物柜", "model3d", "locker", (142, 158, 174), False, False, "iron"),
    ("ueg_medbay_bed", "UEG 医疗磁悬浮诊疗床", "UEG Medbay Hover Bed", "医疗生命监护磁悬浮诊疗床", "model3d", "medbay_bed", (214, 230, 240), True, False, "quartz"),
    ("ueg_water_cooler_dispenser", "UEG 科研休息区咖啡净水吧", "UEG Breakroom Dispenser", "科研休息区恒温净水咖啡吧", "model3d", "water_cooler", (148, 206, 228), True, True, "iron"),
    ("ueg_conference_desk", "UEG 玻璃学术会议长桌", "UEG Glass Conference Desk", "钢化玻璃学术会议模块化长桌", "model3d", "conference_desk", (128, 178, 202), False, True, "glass"),
    ("ueg_whiteboard_holo", "UEG 透明全息公式白板", "UEG Hologram Equation Board", "写满元素方程的透明全息白板", "model3d", "whiteboard_holo", (102, 232, 250), True, True, "glass"),
    ("ueg_turbine_generator_deco", "UEG 暖铜励磁涡轮舱段", "UEG Copper Turbine Module", "暖铜励磁线圈重型涡轮舱段", "model3d", "turbine_deco", (196, 126, 72), True, False, "copper"),
    ("ueg_gas_cylinder_rack", "UEG 高压液氮氦气钢瓶组", "UEG Gas Cylinder Rack", "高压液氮与氦气工业钢瓶组", "model3d", "gas_cylinders", (96, 166, 202), False, False, "iron"),
    ("ueg_cargo_crate_ueg", "UEG 防震科研空运物资箱", "UEG Research Cargo Crate", "UEG 编码防震科研空运物资箱", "cube", "cargo_crate", (86, 102, 118), False, False, "iron"),
    ("ueg_quantum_core_cabinet", "UEG 稀释制冷量子吊灯计算机", "UEG Quantum Chandelier Core", "倒挂金铜层叠稀释制冷量子计算机", "model3d", "quantum_chandelier", (234, 182, 74), True, False, "copper"),
    ("ueg_laser_optics_bench", "UEG 光学平台激光干涉仪", "UEG Laser Optics Bench", "暗钛蜂窝光学平台激光干涉仪", "model3d", "laser_optics", (88, 228, 248), True, False, "iron"),
    ("ueg_robotic_arm_assembly", "UEG 六轴高精度科研机械臂", "UEG 6-Axis Robotic Arm", "工业六轴高精度科研机械臂", "model3d", "robotic_arm", (222, 162, 58), True, False, "iron"),
    ("ueg_airlock_decon_shower", "UEG 洁净室风淋消毒门柱", "UEG Airlock Decon Shower", "洁净室高压风淋消毒气闸门柱", "model3d", "decon_shower", (102, 212, 232), True, False, "iron"),
    ("ueg_sample_freezer_unit", "UEG 超低温液氮样本冰箱", "UEG -80C Cryo Sample Freezer", "负八十度超低温液氮样本冰箱", "model3d", "sample_freezer", (196, 216, 232), True, False, "iron"),
    ("ueg_bio_incubator_dome", "UEG 生态基因玻璃培养罩", "UEG Bio-Incubator Dome", "生态基因恒温玻璃球体培养罩", "model3d", "bio_incubator", (92, 226, 152), True, True, "glass"),
    ("ueg_security_camera_mount", "UEG 顶角安防监控探头", "UEG Security Camera", "走廊与金库顶角安防监控探头", "model3d", "security_cam", (72, 84, 98), True, False, "iron"),
    ("ueg_emergency_alarm_beacon", "UEG 工业红光应急警报灯", "UEG Emergency Alarm Beacon", "工业红光核安全应急警报灯", "model3d", "alarm_beacon", (245, 72, 64), True, False, "lamp"),

    # ===== E. 博物馆展陈、公共生活与人文艺术装置 (24) =====
    ("ueg_display_pedestal", "UEG 博物馆聚光石英展台", "UEG Museum Display Pedestal", "带聚光灯环的博物馆石英展台", "model3d", "display_pedestal", (228, 234, 240), True, False, "quartz"),
    ("ueg_specimen_tank", "UEG 悬浮晶核样本培养柱", "UEG Specimen Culture Tank", "悬浮晶核以太样本玻璃培养柱", "model3d", "specimen_tank", (92, 232, 248), True, True, "glass"),
    ("ueg_holo_projector", "UEG 双环星图全息投影仪", "UEG Hologram Projector", "悬浮双环星图全息投影仪", "model3d", "holo_projector", (84, 236, 255), True, True, "lamp"),
    ("ueg_element_orrery", "UEG 微缩十一元素天体仪", "UEG 11-Element Orrery", "微缩十一元素轨道天体仪雕塑", "model3d", "element_orrery", (236, 186, 86), True, False, "copper"),
    ("ueg_museum_plaque", "UEG 展馆玻璃解说立牌", "UEG Museum Info Plaque", "黄金纪元展馆玻璃解说立牌", "model3d", "museum_plaque", (112, 212, 236), True, False, "iron"),
    ("ueg_stasis_relic_case", "UEG 开放式力场文物保护罩", "UEG Stasis Relic Case", "开放式四角力场文物保护罩", "model3d", "stasis_case", (102, 218, 246), True, True, "glass"),
    ("ueg_banner_stand", "UEG 礼仪全息迎宾旗架", "UEG Ceremonial Banner Stand", "UEG 礼仪全息迎宾旗架", "model3d", "banner_stand", (72, 168, 224), True, False, "iron"),
    ("ueg_planter_tech", "UEG 恒温水培生态绿植槽", "UEG Hydroponic Planter", "恒温光环生态水培绿植槽", "model3d", "planter_tech", (78, 198, 118), True, False, "quartz"),
    ("ueg_glass_railing", "UEG 无框玻璃观景护栏", "UEG Frameless Glass Railing", "博物馆无框钢化玻璃观景护栏", "model3d", "glass_railing", (142, 216, 234), False, True, "glass"),
    ("ueg_office_chair", "UEG 科研人体工学旋转椅", "UEG Ergonomic Lab Chair", "科研人体工学金属旋转座椅", "model3d", "office_chair", (64, 78, 96), False, False, "iron"),
    ("ueg_reception_counter", "UEG 博物馆白瓷接待总台", "UEG Museum Reception Counter", "博物馆弧形白瓷发光接待总台", "model3d", "reception_counter", (226, 234, 242), True, False, "quartz"),
    ("ueg_velvet_stanchion", "UEG 激光防越界展厅围栏柱", "UEG Laser Stanchion Post", "冰青激光展品防越界隔离柱", "model3d", "stanchion", (88, 228, 248), True, False, "iron"),
    ("ueg_fossil_monolith", "UEG 黄金纪元黑曜铭文碑", "UEG Golden Era Monolith", "黄金纪元铭文黑曜残骸石碑", "model3d", "fossil_monolith", (52, 46, 74), True, False, "obsidian"),
    ("ueg_crystal_cluster_display", "UEG 高纯以太晶簇展品", "UEG Aether Crystal Exhibit", "底座式高纯以太晶簇艺术展品", "model3d", "crystal_display", (174, 118, 255), True, True, "glass"),
    ("ueg_wall_timeline_panel", "UEG 黄金纪元编年史壁画板", "UEG Timeline Wall Panel", "黄金纪元编年史挂墙发光展板", "model3d", "timeline_panel", (86, 174, 218), True, False, "iron"),
    ("ueg_podium_lectern", "UEG 学术报告全息演讲台", "UEG Holographic Lectern", "学术报告厅透明全息演讲台", "model3d", "lectern", (118, 208, 232), True, False, "quartz"),
    ("ueg_elevator_call_panel", "UEG 磁悬浮电梯呼梯屏", "UEG Maglev Elevator Panel", "磁悬浮电梯楼层指示呼梯屏", "model3d", "elevator_panel", (92, 222, 244), True, False, "iron"),
    ("ueg_trash_recycler_bin", "UEG 分类物质回收箱", "UEG Matter Recycler Bin", "公共场馆分类物质回收箱", "model3d", "recycler_bin", (82, 108, 116), False, False, "iron"),
    ("ueg_particle_accelerator_ring", "UEG 微型粒子对撞环展品", "UEG Micro Collider Exhibit", "博物馆微型高能粒子对撞环展品", "model3d", "particle_ring", (218, 134, 72), True, False, "copper"),
    ("ueg_hologram_globe", "UEG 双界行星全息星体仪", "UEG Dual-Realm Holo Globe", "双界行星悬空全息星体仪", "model3d", "holo_globe", (82, 226, 255), True, True, "lamp"),
    ("ueg_archival_blackbox_pedestal", "UEG 黑匣子纪念发光展座", "UEG Black-Box Archive Pedestal", "黄金纪元黑匣子专属发光纪念展座", "model3d", "blackbox_pedestal", (156, 102, 238), True, False, "obsidian"),
    ("ueg_vending_terminal", "UEG 科研园区自动补给机", "UEG Supply Vending Terminal", "UEG 科研园区自动能量补给贩卖机", "model3d", "vending_terminal", (82, 198, 228), True, True, "iron"),
    ("ueg_lounge_sofa_tech", "UEG 科技休息区极简沙发", "UEG Tech Lounge Sofa", "科技休息区极简人体工学沙发", "model3d", "lounge_sofa", (72, 92, 118), False, False, "quartz"),
    ("ueg_bookshelf_specimens", "UEG 矿物晶体玻璃标本柜", "UEG Mineral Specimen Cabinet", "矿物晶体与史料玻璃陈列柜", "model3d", "specimen_cabinet", (132, 182, 206), True, True, "quartz"),

    # ===== F. 星港地标、穿梭机与圣殿专属件 (15) =====
    ("ueg_bulkhead_door_frame", "UEG 防爆气密舱门框", "UEG Bulkhead Door Frame", "防爆气密隔离舱厚重门框", "cube", "bulkhead_frame", (52, 62, 76), False, False, "deepslate"),
    ("ueg_thruster_nozzle", "UEG 反重力矢量推进喷口", "UEG Anti-Grav Thruster Nozzle", "反重力蓝紫等离子矢量推进喷口", "model3d", "thruster_nozzle", (112, 152, 255), True, False, "obsidian"),
    ("ueg_star_map_table", "UEG 双界沙漏全息星图桌", "UEG Hourglass Star-Map Table", "双界沙漏全息星图战略沙盘桌", "model3d", "star_map_table", (88, 228, 255), True, True, "lamp"),
    ("ueg_bench_museum", "UEG 博物馆极简观展长椅", "UEG Minimalist Gallery Bench", "白瓷暗钛极简博物馆观展长椅", "model3d", "bench_museum", (218, 226, 234), False, False, "quartz"),
    ("ueg_shuttle_nose", "UEG 轨道穿梭机流线机头", "UEG Orbital Shuttle Nose", "轨道穿梭机流线驾驶舱机头", "model3d", "shuttle_nose", (222, 230, 238), True, False, "iron"),
    ("ueg_shuttle_wing", "UEG 轨道穿梭机热防护机翼", "UEG Orbital Shuttle Wing", "轨道穿梭机后掠热防护机翼", "model3d", "shuttle_wing", (198, 208, 218), False, False, "iron"),
    ("ueg_antigrav_coil", "UEG 反重力悬浮励磁线圈", "UEG Anti-Gravity Coil", "星港底舱悬浮反重力励磁线圈", "pillar_model", "antigrav_coil", (104, 178, 255), True, False, "obsidian"),
    ("ueg_plasma_pylon_core", "UEG 裂爪磁极脉冲核心", "UEG Plasma Pylon Core", "裂爪磁极塔高能紫青脉冲核心", "pillar", "plasma_pylon", (192, 92, 255), True, False, "obsidian"),
    ("ueg_bridge_helm_console", "UEG 星舰总舵手环抱主控台", "UEG Starship Helm Console", "星舰总舵手环抱式指挥主控台", "model3d", "bridge_helm", (76, 198, 236), True, False, "iron"),
    ("ueg_tactical_radar_table", "UEG 立体空域战术雷达台", "UEG Tactical Radar Table", "立体空域扫描战术全息雷达台", "model3d", "tactical_radar", (82, 234, 218), True, True, "lamp"),
    ("ueg_vault_blast_door", "UEG 重型防爆金库轮盘门", "UEG Heavy Vault Blast Door", "地下收容金库重型轮盘防爆门壁", "cube", "vault_door", (62, 72, 86), False, False, "obsidian"),
    ("ueg_hourglass_emblem_tile", "UEG 双界沙漏浮雕金徽砖", "UEG Hourglass Emblem Tile", "双界沙漏浮雕金徽纪念壁砖", "cube", "hourglass_emblem", (224, 176, 86), True, False, "copper"),
    ("ueg_hangar_beacon_pad", "UEG 停机坪发光 H 标线砖", "UEG Helipad H-Beacon Tile", "停机坪发光 H 标线重型起降砖", "cube", "hangar_pad", (232, 196, 72), True, False, "deepslate"),
    ("ueg_shuttle_cockpit_seat", "UEG 穿梭机高背指挥座椅", "UEG Pilot Cockpit Seat", "轨道穿梭机与舰桥高背指挥座椅", "model3d", "cockpit_seat", (66, 82, 108), False, False, "iron"),
    ("ueg_aether_chandelier", "UEG 博物馆悬浮以太吊灯", "UEG Aether Ring Chandelier", "博物馆中庭悬吊多环以太星光吊灯", "model3d", "aether_chandelier", (168, 224, 255), True, True, "lamp"),
]

assert len(UEG_DECOR_CATALOG) == 136, f"Expected 136 blocks, got {len(UEG_DECOR_CATALOG)}"
assert len({x[0] for x in UEG_DECOR_CATALOG}) == 136, "Duplicate block IDs in UEG_DECOR_CATALOG"

CATALOG_BY_ID = {row[0]: row for row in UEG_DECOR_CATALOG}
ALL_UEG_DECOR_IDS = [row[0] for row in UEG_DECOR_CATALOG]
