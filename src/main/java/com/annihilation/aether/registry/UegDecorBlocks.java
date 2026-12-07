package com.annihilation.aether.registry;

import com.annihilation.Annihilation;
import com.annihilation.aether.block.UegDecorBlock;
import com.annihilation.registry.ModBlocks;
import net.minecraft.block.AbstractBlock;
import net.minecraft.block.Block;
import net.minecraft.item.BlockItem;
import net.minecraft.item.Item;
import net.minecraft.registry.Registries;
import net.minecraft.registry.Registry;
import net.minecraft.sound.BlockSoundGroup;

import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

/**
 * UEG 科幻建筑与 3D 定制内饰方块注册表（136 种，v5.7）：
 * - A. 外立面、结构体与完整楼梯/半砖/墙柱/管廊套件 (40)
 * - B. 光学玻璃、能量光带与建筑照明 (16)
 * - C. 11 元素全息博物馆徽章壁砖 (11)
 * - D. 科研实验室、量子超算与重工医疗 3D 家具 (30)
 * - E. 博物馆展陈、公共生活与人文艺术装置 (24)
 * - F. 星港地标、轨道穿梭机与双界圣殿专属件 (15)
 */
public final class UegDecorBlocks {

    public static final Map<String, Block> BY_ID = new LinkedHashMap<>();
    public static final List<Item> ARCH_ITEMS = new ArrayList<>();
    public static final List<Block> CUTOUT_BLOCKS = new ArrayList<>();
    public static final List<Block> TRANSLUCENT_BLOCKS = new ArrayList<>();

    /* ===== A. 外立面、结构体与楼梯/半砖/矮墙/管廊套件 (40) ===== */
    public static Block UEG_TITANIUM_PLATING;
    public static Block UEG_TITANIUM_RIBBED;
    public static Block UEG_CERAMIC_WALL;
    public static Block UEG_CERAMIC_PANEL;
    public static Block UEG_COPPER_CLADDING;
    public static Block UEG_OXIDIZED_TRUSS;
    public static Block UEG_OBSIDIAN_HULL;
    public static Block UEG_HAZARD_STRIPE;
    public static Block UEG_VENT_GRATE;
    public static Block UEG_FLOOR_TILE_DARK;
    public static Block UEG_FLOOR_TILE_LIGHT;
    public static Block UEG_CATWALK_GRATE;
    public static Block UEG_TITANIUM_STAIRS;
    public static Block UEG_TITANIUM_SLAB;
    public static Block UEG_TITANIUM_WALL;
    public static Block UEG_CERAMIC_STAIRS;
    public static Block UEG_CERAMIC_SLAB;
    public static Block UEG_CERAMIC_WALL_FENCE;
    public static Block UEG_COPPER_STAIRS;
    public static Block UEG_COPPER_SLAB;
    public static Block UEG_OBSIDIAN_STAIRS;
    public static Block UEG_OBSIDIAN_SLAB;
    public static Block UEG_TITANIUM_HEX_PANEL;
    public static Block UEG_CERAMIC_FLUTED_PILLAR;
    public static Block UEG_COPPER_RIVETED_TRIM;
    public static Block UEG_ACOUSTIC_BAFFLE;
    public static Block UEG_REINFORCED_DECK;
    public static Block UEG_CABLE_FLOOR_DUCT;
    public static Block UEG_OXIDIZED_COPPER_PILLAR;
    public static Block UEG_OXIDIZED_COPPER_STAIRS;
    public static Block UEG_OXIDIZED_COPPER_SLAB;
    public static Block UEG_BASALT_STRUCTURAL_SHOE;
    public static Block UEG_CEILING_COFFER_TILE;
    public static Block UEG_CEILING_CABLE_TRAY;
    public static Block UEG_WALL_PIPE_COPPER;
    public static Block UEG_WALL_PIPE_COOLANT;
    public static Block UEG_FLOOR_GRATE_DRAIN;
    public static Block UEG_WALKWAY_ARROW_TILE;
    public static Block UEG_STAIR_HANDRAIL_METAL;
    public static Block UEG_CURTAIN_WALL_MULLION;

    /* ===== B. 光学玻璃、能量光带与建筑照明 (16) ===== */
    public static Block UEG_ARMORED_GLASS;
    public static Block UEG_AETHER_STAINED_GLASS;
    public static Block UEG_SKYLIGHT_GRID;
    public static Block UEG_LIGHT_STRIP_CYAN;
    public static Block UEG_LIGHT_STRIP_AMBER;
    public static Block UEG_LIGHT_STRIP_VIOLET;
    public static Block UEG_CEILING_LAMP;
    public static Block UEG_FLOOR_GUIDE_LIGHT;
    public static Block UEG_NEON_TUBE;
    public static Block UEG_ENERGY_CONDUIT_BLOCK;
    public static Block UEG_FROSTED_LAB_GLASS;
    public static Block UEG_HOLOGRAM_BARRIER;
    public static Block UEG_LIGHT_STRIP_EMERALD;
    public static Block UEG_WALL_SCONCE_TECH;
    public static Block UEG_SPOT_FLOODLIGHT;
    public static Block UEG_BEACON_BOLLARD;

    /* ===== C. 11 元素全息博物馆徽章壁砖 (11) ===== */
    public static Block UEG_EMBLEM_PYRO;
    public static Block UEG_EMBLEM_CRYO;
    public static Block UEG_EMBLEM_HYDRO;
    public static Block UEG_EMBLEM_ELECTRO;
    public static Block UEG_EMBLEM_ANEMO;
    public static Block UEG_EMBLEM_GEO;
    public static Block UEG_EMBLEM_DENDRO;
    public static Block UEG_EMBLEM_OPTICO;
    public static Block UEG_EMBLEM_BIRTHO;
    public static Block UEG_EMBLEM_DEATHO;
    public static Block UEG_EMBLEM_VOIDO;

    /* ===== D. 科研实验室、量子超算与重工医疗 3D 家具 (30) ===== */
    public static Block UEG_CONSOLE_DESK;
    public static Block UEG_SERVER_RACK;
    public static Block UEG_LAB_BENCH;
    public static Block UEG_FUME_HOOD;
    public static Block UEG_MICROSCOPE_STATION;
    public static Block UEG_CENTRIFUGE_RACK;
    public static Block UEG_CRYO_POD_LOWER;
    public static Block UEG_CRYO_POD_UPPER;
    public static Block UEG_DATA_ARCHIVE_SHELF;
    public static Block UEG_WALL_MONITOR;
    public static Block UEG_RADAR_DISH;
    public static Block UEG_COOLING_MANIFOLD;
    public static Block UEG_SPECTROMETER_UNIT;
    public static Block UEG_GLOVEBOX_ISOLATOR;
    public static Block UEG_CLEANROOM_LOCKER;
    public static Block UEG_MEDBAY_BED;
    public static Block UEG_WATER_COOLER_DISPENSER;
    public static Block UEG_CONFERENCE_DESK;
    public static Block UEG_WHITEBOARD_HOLO;
    public static Block UEG_TURBINE_GENERATOR_DECO;
    public static Block UEG_GAS_CYLINDER_RACK;
    public static Block UEG_CARGO_CRATE_UEG;
    public static Block UEG_QUANTUM_CORE_CABINET;
    public static Block UEG_LASER_OPTICS_BENCH;
    public static Block UEG_ROBOTIC_ARM_ASSEMBLY;
    public static Block UEG_AIRLOCK_DECON_SHOWER;
    public static Block UEG_SAMPLE_FREEZER_UNIT;
    public static Block UEG_BIO_INCUBATOR_DOME;
    public static Block UEG_SECURITY_CAMERA_MOUNT;
    public static Block UEG_EMERGENCY_ALARM_BEACON;

    /* ===== E. 博物馆展陈、公共生活与人文艺术装置 (24) ===== */
    public static Block UEG_DISPLAY_PEDESTAL;
    public static Block UEG_SPECIMEN_TANK;
    public static Block UEG_HOLO_PROJECTOR;
    public static Block UEG_ELEMENT_ORRERY;
    public static Block UEG_MUSEUM_PLAQUE;
    public static Block UEG_STASIS_RELIC_CASE;
    public static Block UEG_BANNER_STAND;
    public static Block UEG_PLANTER_TECH;
    public static Block UEG_GLASS_RAILING;
    public static Block UEG_OFFICE_CHAIR;
    public static Block UEG_RECEPTION_COUNTER;
    public static Block UEG_VELVET_STANCHION;
    public static Block UEG_FOSSIL_MONOLITH;
    public static Block UEG_CRYSTAL_CLUSTER_DISPLAY;
    public static Block UEG_WALL_TIMELINE_PANEL;
    public static Block UEG_PODIUM_LECTERN;
    public static Block UEG_ELEVATOR_CALL_PANEL;
    public static Block UEG_TRASH_RECYCLER_BIN;
    public static Block UEG_PARTICLE_ACCELERATOR_RING;
    public static Block UEG_HOLOGRAM_GLOBE;
    public static Block UEG_ARCHIVAL_BLACKBOX_PEDESTAL;
    public static Block UEG_VENDING_TERMINAL;
    public static Block UEG_LOUNGE_SOFA_TECH;
    public static Block UEG_BOOKSHELF_SPECIMENS;

    /* ===== F. 星港地标、穿梭机与圣殿专属件 (15) ===== */
    public static Block UEG_BULKHEAD_DOOR_FRAME;
    public static Block UEG_THRUSTER_NOZZLE;
    public static Block UEG_STAR_MAP_TABLE;
    public static Block UEG_BENCH_MUSEUM;
    public static Block UEG_SHUTTLE_NOSE;
    public static Block UEG_SHUTTLE_WING;
    public static Block UEG_ANTIGRAV_COIL;
    public static Block UEG_PLASMA_PYLON_CORE;
    public static Block UEG_BRIDGE_HELM_CONSOLE;
    public static Block UEG_TACTICAL_RADAR_TABLE;
    public static Block UEG_VAULT_BLAST_DOOR;
    public static Block UEG_HOURGLASS_EMBLEM_TILE;
    public static Block UEG_HANGAR_BEACON_PAD;
    public static Block UEG_SHUTTLE_COCKPIT_SEAT;
    public static Block UEG_AETHER_CHANDELIER;

    private static boolean registered = false;

    public static void register() {
        if (registered) return;
        registered = true;

        /* ===== A. 外立面、结构体与楼梯/半砖/矮墙/管廊套件 (40) ===== */
        UEG_TITANIUM_PLATING = reg("ueg_titanium_plating",
                new UegDecorBlock.FullBlock("暗钛合金外墙与防爆骨架板", metal(3.5f, 18.0f)));
        UEG_TITANIUM_RIBBED = reg("ueg_titanium_ribbed",
                new UegDecorBlock.PillarDecorBlock("可横纵铺设的暗钛加强肋柱", metal(3.5f, 18.0f)));
        UEG_CERAMIC_WALL = reg("ueg_ceramic_wall",
                new UegDecorBlock.FullBlock("高纯微晶白瓷科技幕墙", stone(2.5f, 10.0f)));
        UEG_CERAMIC_PANEL = reg("ueg_ceramic_panel",
                new UegDecorBlock.FullBlock("纳米陶瓷分格饰面幕墙", stone(2.5f, 10.0f)));
        UEG_COPPER_CLADDING = reg("ueg_copper_cladding",
                new UegDecorBlock.FullBlock("航天压纹暖铜外装甲板", copper(3.2f, 14.0f)));
        UEG_OXIDIZED_TRUSS = regCutout("ueg_oxidized_truss",
                new UegDecorBlock.FullBlock("镂空氧化铜空间承重桁架", copper(3.0f, 14.0f).nonOpaque()));
        UEG_OBSIDIAN_HULL = reg("ueg_obsidian_hull",
                new UegDecorBlock.FullBlock("黑曜磁约束轨道船壳甲", metal(5.0f, 36.0f)));
        UEG_HAZARD_STRIPE = reg("ueg_hazard_stripe",
                new UegDecorBlock.FullBlock("工业安全警戒与起降区标线", metal(3.0f, 12.0f)));
        UEG_VENT_GRATE = regCutout("ueg_vent_grate",
                new UegDecorBlock.FullBlock("工业百叶散热通风格栅", metal(2.8f, 12.0f).nonOpaque()));
        UEG_FLOOR_TILE_DARK = reg("ueg_floor_tile_dark",
                new UegDecorBlock.FullBlock("暗钛防滑科研精密地砖", metal(3.0f, 14.0f)));
        UEG_FLOOR_TILE_LIGHT = reg("ueg_floor_tile_light",
                new UegDecorBlock.FullBlock("白瓷青金嵌线展厅大理石砖", stone(2.5f, 10.0f)));
        UEG_CATWALK_GRATE = regCutout("ueg_catwalk_grate",
                new UegDecorBlock.CatwalkSlabBlock("镂空高位检修钢格栅栈桥", metal(2.5f, 10.0f).nonOpaque()));

        UEG_TITANIUM_STAIRS = reg("ueg_titanium_stairs",
                new UegDecorBlock.UegStairsBlock("暗钛装甲建筑阶梯", UEG_TITANIUM_PLATING.getDefaultState(), metal(3.5f, 18.0f)));
        UEG_TITANIUM_SLAB = reg("ueg_titanium_slab",
                new UegDecorBlock.UegSlabBlock("暗钛装甲建筑半砖", metal(3.5f, 18.0f)));
        UEG_TITANIUM_WALL = reg("ueg_titanium_wall",
                new UegDecorBlock.UegWallBlock("暗钛防爆柱廊矮墙", metal(3.5f, 18.0f)));
        UEG_CERAMIC_STAIRS = reg("ueg_ceramic_stairs",
                new UegDecorBlock.UegStairsBlock("博物馆微晶白瓷宏伟主梯", UEG_CERAMIC_WALL.getDefaultState(), stone(2.5f, 10.0f)));
        UEG_CERAMIC_SLAB = reg("ueg_ceramic_slab",
                new UegDecorBlock.UegSlabBlock("微晶白瓷挑檐与台座半砖", stone(2.5f, 10.0f)));
        UEG_CERAMIC_WALL_FENCE = reg("ueg_ceramic_wall_fence",
                new UegDecorBlock.UegWallBlock("微晶白瓷展厅矮墙围栏", stone(2.5f, 10.0f)));
        UEG_COPPER_STAIRS = reg("ueg_copper_stairs",
                new UegDecorBlock.UegStairsBlock("航天暖铜斜甲阶梯", UEG_COPPER_CLADDING.getDefaultState(), copper(3.2f, 14.0f)));
        UEG_COPPER_SLAB = reg("ueg_copper_slab",
                new UegDecorBlock.UegSlabBlock("航天暖铜斜甲半砖", copper(3.2f, 14.0f)));
        UEG_OBSIDIAN_STAIRS = reg("ueg_obsidian_stairs",
                new UegDecorBlock.UegStairsBlock("黑曜磁极轨道阶梯", UEG_OBSIDIAN_HULL.getDefaultState(), metal(5.0f, 36.0f)));
        UEG_OBSIDIAN_SLAB = reg("ueg_obsidian_slab",
                new UegDecorBlock.UegSlabBlock("黑曜磁极轨道半砖", metal(5.0f, 36.0f)));
        UEG_TITANIUM_HEX_PANEL = reg("ueg_titanium_hex_panel",
                new UegDecorBlock.FullBlock("六边形蜂窝吸波暗钛舱壁", metal(3.8f, 20.0f)));
        UEG_CERAMIC_FLUTED_PILLAR = reg("ueg_ceramic_fluted_pillar",
                new UegDecorBlock.PillarDecorBlock("竖槽古典科幻白瓷巨柱", stone(2.8f, 12.0f)));
        UEG_COPPER_RIVETED_TRIM = reg("ueg_copper_riveted_trim",
                new UegDecorBlock.FullBlock("铆接暖铜楼层腰线饰板", copper(3.2f, 14.0f)));
        UEG_ACOUSTIC_BAFFLE = reg("ueg_acoustic_baffle",
                new UegDecorBlock.FullBlock("科研报告厅声学多孔吸音墙板", stone(2.2f, 8.0f)));
        UEG_REINFORCED_DECK = reg("ueg_reinforced_deck",
                new UegDecorBlock.FullBlock("停机坪与星港重型防滑甲板", metal(4.0f, 22.0f)));
        UEG_CABLE_FLOOR_DUCT = reg("ueg_cable_floor_duct",
                new UegDecorBlock.FullBlock("透明钢化光纤线缆地沟砖", metal(3.0f, 14.0f).luminance(s -> 7)));
        UEG_OXIDIZED_COPPER_PILLAR = reg("ueg_oxidized_copper_pillar",
                new UegDecorBlock.PillarDecorBlock("铆接氧化铜子午大拱巨柱", copper(3.2f, 14.0f)));
        UEG_OXIDIZED_COPPER_STAIRS = reg("ueg_oxidized_copper_stairs",
                new UegDecorBlock.UegStairsBlock("氧化铜子午穹顶斜阶梯", UEG_OXIDIZED_COPPER_PILLAR.getDefaultState(), copper(3.2f, 14.0f)));
        UEG_OXIDIZED_COPPER_SLAB = reg("ueg_oxidized_copper_slab",
                new UegDecorBlock.UegSlabBlock("氧化铜子午穹顶收边半砖", copper(3.2f, 14.0f)));
        UEG_BASALT_STRUCTURAL_SHOE = reg("ueg_basalt_structural_shoe",
                new UegDecorBlock.FullBlock("玄武岩重型抗震建筑柱靴基座", stone(4.2f, 24.0f)));
        UEG_CEILING_COFFER_TILE = reg("ueg_ceiling_coffer_tile",
                new UegDecorBlock.FullBlock("博物馆凹格吸顶科技天花板", stone(2.4f, 10.0f)));
        UEG_CEILING_CABLE_TRAY = regCutout("ueg_ceiling_cable_tray",
                new UegDecorBlock.DirectionalModelBlock("吊顶工业电缆光纤桥架", 0, 12, 2, 16, 16, 14, metal(2.2f, 8.0f).nonOpaque()));
        UEG_WALL_PIPE_COPPER = regCutout("ueg_wall_pipe_copper",
                new UegDecorBlock.DirectionalModelBlock("贴墙高压暖铜工业热交换双管", 0, 2, 12, 16, 14, 16, copper(2.8f, 12.0f).nonOpaque()));
        UEG_WALL_PIPE_COOLANT = regTranslucent("ueg_wall_pipe_coolant",
                new UegDecorBlock.DirectionalModelBlock("贴墙透明冰青低温冷却液导管", 0, 3, 12, 16, 13, 16, glass(2.4f, 10.0f).luminance(s -> 8)));
        UEG_FLOOR_GRATE_DRAIN = regCutout("ueg_floor_grate_drain",
                new UegDecorBlock.FullBlock("实验室防溢流工业排水地栅", metal(2.8f, 12.0f).nonOpaque()));
        UEG_WALKWAY_ARROW_TILE = reg("ueg_walkway_arrow_tile",
                new UegDecorBlock.DirectionalModelBlock("发光参观动线地面方向引导砖", 0, 0, 0, 16, 16, 16, metal(2.8f, 12.0f).luminance(s -> 10)));
        UEG_STAIR_HANDRAIL_METAL = regCutout("ueg_stair_handrail_metal",
                new UegDecorBlock.DirectionalModelBlock("暗钛金属拉丝楼梯安全扶手", 0, 0, 13, 16, 15, 16, metal(2.2f, 10.0f).nonOpaque()));
        UEG_CURTAIN_WALL_MULLION = regTranslucent("ueg_curtain_wall_mullion",
                new UegDecorBlock.GlassDecorBlock("博物馆竖向铝钛龙骨落地幕墙", glass(2.4f, 12.0f)));

        /* ===== B. 光学玻璃、能量光带与建筑照明 (16) ===== */
        UEG_ARMORED_GLASS = regTranslucent("ueg_armored_glass",
                new UegDecorBlock.GlassDecorBlock("高透钛合金边框观测玻璃", glass(2.2f, 12.0f)));
        UEG_AETHER_STAINED_GLASS = regTranslucent("ueg_aether_stained_glass",
                new UegDecorBlock.GlassDecorBlock("以太靛紫柔光光学玻璃", glass(2.2f, 12.0f).luminance(s -> 4)));
        UEG_SKYLIGHT_GRID = regTranslucent("ueg_skylight_grid",
                new UegDecorBlock.GlassDecorBlock("子午仪穹顶采光网格玻璃", glass(2.2f, 12.0f)));
        UEG_LIGHT_STRIP_CYAN = reg("ueg_light_strip_cyan",
                new UegDecorBlock.FullBlock("冰青冷光嵌入式科研灯带", lamp(15)));
        UEG_LIGHT_STRIP_AMBER = reg("ueg_light_strip_amber",
                new UegDecorBlock.FullBlock("琥珀暖光博物馆洗墙灯带", lamp(15)));
        UEG_LIGHT_STRIP_VIOLET = reg("ueg_light_strip_violet",
                new UegDecorBlock.FullBlock("以太紫光星港导能光带", lamp(15)));
        UEG_CEILING_LAMP = regCutout("ueg_ceiling_lamp",
                new UegDecorBlock.DirectionalModelBlock("穹顶与走廊嵌入式 3D 吊灯盘", 2, 12, 2, 14, 16, 14, lamp(15).nonOpaque()));
        UEG_FLOOR_GUIDE_LIGHT = reg("ueg_floor_guide_light",
                new UegDecorBlock.FullBlock("地面动线导引与停机坪跑道灯", lamp(12)));
        UEG_NEON_TUBE = regCutout("ueg_neon_tube",
                new UegDecorBlock.PillarDecorBlock("可横纵吊装的悬浮等离子灯管", lamp(15).nonOpaque()));
        UEG_ENERGY_CONDUIT_BLOCK = reg("ueg_energy_conduit_block",
                new UegDecorBlock.PillarDecorBlock("脉冲流动高压等离子导能管", metal(4.0f, 20.0f).luminance(s -> 14)));
        UEG_FROSTED_LAB_GLASS = regTranslucent("ueg_frosted_lab_glass",
                new UegDecorBlock.GlassDecorBlock("洁净实验室磨砂隐私隔断玻璃", glass(2.0f, 10.0f)));
        UEG_HOLOGRAM_BARRIER = regTranslucent("ueg_hologram_barrier",
                new UegDecorBlock.GlassDecorBlock("动态扫描线激光警戒光幕墙", glass(3.0f, 18.0f).luminance(s -> 11)));
        UEG_LIGHT_STRIP_EMERALD = reg("ueg_light_strip_emerald",
                new UegDecorBlock.FullBlock("生态翠光水培穹顶补光灯带", lamp(15)));
        UEG_WALL_SCONCE_TECH = regCutout("ueg_wall_sconce_tech",
                new UegDecorBlock.DirectionalModelBlock("科幻双光走廊壁挂氛围灯", 4, 3, 12, 12, 14, 16, lamp(14).nonOpaque()));
        UEG_SPOT_FLOODLIGHT = regCutout("ueg_spot_floodlight",
                new UegDecorBlock.DirectionalModelBlock("博物馆轨道聚光投射灯", 3, 10, 3, 13, 16, 13, lamp(15).nonOpaque()));
        UEG_BEACON_BOLLARD = regCutout("ueg_beacon_bollard",
                new UegDecorBlock.DirectionalModelBlock("迎宾广场与停机坪矮柱地灯", 5, 0, 5, 11, 13, 11, lamp(13).nonOpaque()));

        /* ===== C. 11 元素全息博物馆徽章壁砖 (11：火/冰/水/雷/风/地/木/光/生/凋/空) ===== */
        UEG_EMBLEM_PYRO = reg("ueg_emblem_pyro", new UegDecorBlock.FullBlock("火本征元素发光博物馆徽章砖", metal(3.2f, 16.0f).luminance(s -> 11)));
        UEG_EMBLEM_CRYO = reg("ueg_emblem_cryo", new UegDecorBlock.FullBlock("冰本征元素发光博物馆徽章砖", metal(3.2f, 16.0f).luminance(s -> 11)));
        UEG_EMBLEM_HYDRO = reg("ueg_emblem_hydro", new UegDecorBlock.FullBlock("水本征元素发光博物馆徽章砖", metal(3.2f, 16.0f).luminance(s -> 11)));
        UEG_EMBLEM_ELECTRO = reg("ueg_emblem_electro", new UegDecorBlock.FullBlock("雷本征元素发光博物馆徽章砖", metal(3.2f, 16.0f).luminance(s -> 11)));
        UEG_EMBLEM_ANEMO = reg("ueg_emblem_anemo", new UegDecorBlock.FullBlock("风本征元素发光博物馆徽章砖", metal(3.2f, 16.0f).luminance(s -> 11)));
        UEG_EMBLEM_GEO = reg("ueg_emblem_geo", new UegDecorBlock.FullBlock("地本征元素发光博物馆徽章砖", metal(3.2f, 16.0f).luminance(s -> 11)));
        UEG_EMBLEM_DENDRO = reg("ueg_emblem_dendro", new UegDecorBlock.FullBlock("木本征元素发光博物馆徽章砖", metal(3.2f, 16.0f).luminance(s -> 11)));
        UEG_EMBLEM_OPTICO = reg("ueg_emblem_optico", new UegDecorBlock.FullBlock("光本征元素发光博物馆徽章砖", metal(3.2f, 16.0f).luminance(s -> 12)));
        UEG_EMBLEM_BIRTHO = reg("ueg_emblem_birtho", new UegDecorBlock.FullBlock("生本征元素发光博物馆徽章砖", metal(3.2f, 16.0f).luminance(s -> 11)));
        UEG_EMBLEM_DEATHO = reg("ueg_emblem_deatho", new UegDecorBlock.FullBlock("凋本征元素发光博物馆徽章砖", metal(3.2f, 16.0f).luminance(s -> 10)));
        UEG_EMBLEM_VOIDO = reg("ueg_emblem_voido", new UegDecorBlock.FullBlock("空本征元素发光博物馆徽章砖", metal(3.2f, 16.0f).luminance(s -> 12)));

        /* ===== D. 科研实验室、量子超算与重工医疗 3D 家具 (30) ===== */
        UEG_CONSOLE_DESK = regCutout("ueg_console_desk",
                new UegDecorBlock.DirectionalModelBlock("倾斜双屏全息科研主控操作台", 0, 0, 1, 16, 16, 15, metal(2.5f, 10.0f).nonOpaque().luminance(s -> 8)));
        UEG_SERVER_RACK = regCutout("ueg_server_rack",
                new UegDecorBlock.DirectionalModelBlock("动态指示灯量子超算机柜", 1, 0, 1, 15, 16, 15, metal(3.0f, 14.0f).nonOpaque().luminance(s -> 7)));
        UEG_LAB_BENCH = regCutout("ueg_lab_bench",
                new UegDecorBlock.DirectionalModelBlock("不锈钢精密化学实验台与试剂架", 0, 0, 1, 16, 14, 15, metal(2.2f, 8.0f).nonOpaque()));
        UEG_FUME_HOOD = regTranslucent("ueg_fume_hood",
                new UegDecorBlock.DirectionalModelBlock("负压透明生物安全通风橱", 0, 0, 1, 16, 16, 15, metal(2.5f, 10.0f).nonOpaque().luminance(s -> 9)));
        UEG_MICROSCOPE_STATION = regCutout("ueg_microscope_station",
                new UegDecorBlock.DirectionalModelBlock("电子显微成像分析工作站", 1, 0, 1, 15, 16, 15, metal(2.2f, 8.0f).nonOpaque().luminance(s -> 6)));
        UEG_CENTRIFUGE_RACK = regCutout("ueg_centrifuge_rack",
                new UegDecorBlock.DirectionalModelBlock("多色元素标本试管分析架台", 1, 0, 2, 15, 15, 14, metal(2.0f, 8.0f).nonOpaque().luminance(s -> 5)));
        UEG_CRYO_POD_LOWER = regTranslucent("ueg_cryo_pod_lower",
                new UegDecorBlock.DirectionalModelBlock("黄金纪元休眠舱底座（与上舱成对）", 1, 0, 1, 15, 16, 15, metal(3.5f, 16.0f).nonOpaque().luminance(s -> 8)));
        UEG_CRYO_POD_UPPER = regTranslucent("ueg_cryo_pod_upper",
                new UegDecorBlock.DirectionalModelBlock("黄金纪元休眠舱上舱（生命维生顶盖）", 1, 0, 1, 15, 16, 15, metal(3.5f, 16.0f).nonOpaque().luminance(s -> 10)));
        UEG_DATA_ARCHIVE_SHELF = regCutout("ueg_data_archive_shelf",
                new UegDecorBlock.DirectionalModelBlock("光盘矩阵与黑匣子史料档案柜", 0, 0, 1, 16, 16, 15, metal(2.5f, 10.0f).nonOpaque().luminance(s -> 5)));
        UEG_WALL_MONITOR = regCutout("ueg_wall_monitor",
                new UegDecorBlock.DirectionalModelBlock("超薄挂墙式全息数据战术屏", 0, 2, 13, 16, 15, 16, metal(1.8f, 6.0f).nonOpaque().luminance(s -> 11)));
        UEG_RADAR_DISH = regCutout("ueg_radar_dish",
                new UegDecorBlock.DirectionalModelBlock("深空射电通信抛物面雷达碟", 2, 0, 2, 14, 16, 14, metal(3.0f, 14.0f).nonOpaque().luminance(s -> 6)));
        UEG_COOLING_MANIFOLD = regCutout("ueg_cooling_manifold",
                new UegDecorBlock.DirectionalModelBlock("高压工业暖铜冷却歧管组", 1, 0, 1, 15, 16, 15, copper(3.2f, 14.0f).nonOpaque()));
        UEG_SPECTROMETER_UNIT = regTranslucent("ueg_spectrometer_unit",
                new UegDecorBlock.DirectionalModelBlock("激光拉曼元素光谱分析仪", 1, 0, 1, 15, 16, 15, metal(2.6f, 10.0f).nonOpaque().luminance(s -> 10)));
        UEG_GLOVEBOX_ISOLATOR = regTranslucent("ueg_glovebox_isolator",
                new UegDecorBlock.DirectionalModelBlock("正压惰性气体密闭手套操作箱", 0, 0, 1, 16, 16, 15, metal(2.8f, 12.0f).nonOpaque().luminance(s -> 8)));
        UEG_CLEANROOM_LOCKER = regCutout("ueg_cleanroom_locker",
                new UegDecorBlock.DirectionalModelBlock("防辐射洁净服个人储物柜", 1, 0, 1, 15, 16, 15, metal(2.2f, 8.0f).nonOpaque()));
        UEG_MEDBAY_BED = regCutout("ueg_medbay_bed",
                new UegDecorBlock.DirectionalModelBlock("医疗生命监护磁悬浮诊疗床", 1, 0, 0, 15, 13, 16, metal(2.2f, 8.0f).nonOpaque().luminance(s -> 7)));
        UEG_WATER_COOLER_DISPENSER = regTranslucent("ueg_water_cooler_dispenser",
                new UegDecorBlock.DirectionalModelBlock("科研休息区恒温净水咖啡吧", 3, 0, 3, 13, 16, 13, metal(1.8f, 6.0f).nonOpaque().luminance(s -> 5)));
        UEG_CONFERENCE_DESK = regTranslucent("ueg_conference_desk",
                new UegDecorBlock.DirectionalModelBlock("钢化玻璃学术会议模块化长桌", 0, 0, 0, 16, 13, 16, metal(2.0f, 8.0f).nonOpaque().luminance(s -> 4)));
        UEG_WHITEBOARD_HOLO = regTranslucent("ueg_whiteboard_holo",
                new UegDecorBlock.DirectionalModelBlock("写满元素方程的透明全息白板", 0, 0, 6, 16, 16, 10, glass(1.8f, 6.0f).luminance(s -> 10)));
        UEG_TURBINE_GENERATOR_DECO = regCutout("ueg_turbine_generator_deco",
                new UegDecorBlock.DirectionalModelBlock("暖铜励磁线圈重型涡轮舱段", 0, 0, 0, 16, 16, 16, copper(3.8f, 18.0f).nonOpaque().luminance(s -> 7)));
        UEG_GAS_CYLINDER_RACK = regCutout("ueg_gas_cylinder_rack",
                new UegDecorBlock.DirectionalModelBlock("高压液氮与氦气工业钢瓶组", 1, 0, 2, 15, 16, 14, metal(2.5f, 10.0f).nonOpaque()));
        UEG_CARGO_CRATE_UEG = reg("ueg_cargo_crate_ueg",
                new UegDecorBlock.FullBlock("UEG 编码防震科研空运物资箱", metal(2.8f, 12.0f)));
        UEG_QUANTUM_CORE_CABINET = regCutout("ueg_quantum_core_cabinet",
                new UegDecorBlock.DirectionalModelBlock("倒挂金铜层叠稀释制冷量子计算机", 1, 0, 1, 15, 16, 15, copper(3.6f, 18.0f).nonOpaque().luminance(s -> 12)));
        UEG_LASER_OPTICS_BENCH = regCutout("ueg_laser_optics_bench",
                new UegDecorBlock.DirectionalModelBlock("暗钛蜂窝光学平台激光干涉仪", 0, 0, 1, 16, 14, 15, metal(2.6f, 10.0f).nonOpaque().luminance(s -> 9)));
        UEG_ROBOTIC_ARM_ASSEMBLY = regCutout("ueg_robotic_arm_assembly",
                new UegDecorBlock.DirectionalModelBlock("工业六轴高精度科研机械臂", 2, 0, 2, 14, 16, 14, metal(2.8f, 12.0f).nonOpaque().luminance(s -> 6)));
        UEG_AIRLOCK_DECON_SHOWER = regCutout("ueg_airlock_decon_shower",
                new UegDecorBlock.DirectionalModelBlock("洁净室高压风淋消毒气闸门柱", 0, 0, 2, 16, 16, 14, metal(2.8f, 12.0f).nonOpaque().luminance(s -> 9)));
        UEG_SAMPLE_FREEZER_UNIT = regCutout("ueg_sample_freezer_unit",
                new UegDecorBlock.DirectionalModelBlock("负八十度超低温液氮样本冰箱", 1, 0, 1, 15, 16, 15, metal(2.6f, 12.0f).nonOpaque().luminance(s -> 6)));
        UEG_BIO_INCUBATOR_DOME = regTranslucent("ueg_bio_incubator_dome",
                new UegDecorBlock.DirectionalModelBlock("生态基因恒温玻璃球体培养罩", 2, 0, 2, 14, 16, 14, glass(2.4f, 10.0f).luminance(s -> 11)));
        UEG_SECURITY_CAMERA_MOUNT = regCutout("ueg_security_camera_mount",
                new UegDecorBlock.DirectionalModelBlock("走廊与金库顶角安防监控探头", 4, 10, 8, 12, 16, 16, metal(1.8f, 6.0f).nonOpaque().luminance(s -> 5)));
        UEG_EMERGENCY_ALARM_BEACON = regCutout("ueg_emergency_alarm_beacon",
                new UegDecorBlock.DirectionalModelBlock("工业红光核安全应急警报灯", 5, 11, 5, 11, 16, 11, lamp(12).nonOpaque()));

        /* ===== E. 博物馆展陈、公共生活与人文艺术装置 (24) ===== */
        UEG_DISPLAY_PEDESTAL = regCutout("ueg_display_pedestal",
                new UegDecorBlock.DirectionalModelBlock("带聚光灯环的博物馆石英展台", 1, 0, 1, 15, 14, 15, stone(2.5f, 10.0f).nonOpaque().luminance(s -> 9)));
        UEG_SPECIMEN_TANK = regTranslucent("ueg_specimen_tank",
                new UegDecorBlock.DirectionalModelBlock("悬浮晶核以太样本玻璃培养柱", 2, 0, 2, 14, 16, 14, glass(2.5f, 10.0f).luminance(s -> 12)));
        UEG_HOLO_PROJECTOR = regTranslucent("ueg_holo_projector",
                new UegDecorBlock.DirectionalModelBlock("悬浮双环星图全息投影仪", 2, 0, 2, 14, 16, 14, metal(2.8f, 12.0f).nonOpaque().luminance(s -> 13)));
        UEG_ELEMENT_ORRERY = regCutout("ueg_element_orrery",
                new UegDecorBlock.DirectionalModelBlock("微缩十一元素轨道天体仪雕塑", 1, 0, 1, 15, 16, 15, copper(3.0f, 14.0f).nonOpaque().luminance(s -> 12)));
        UEG_MUSEUM_PLAQUE = regCutout("ueg_museum_plaque",
                new UegDecorBlock.DirectionalModelBlock("黄金纪元展馆玻璃解说立牌", 2, 0, 3, 14, 14, 13, metal(1.8f, 6.0f).nonOpaque().luminance(s -> 7)));
        UEG_STASIS_RELIC_CASE = regTranslucent("ueg_stasis_relic_case",
                new UegDecorBlock.DirectionalModelBlock("开放式四角力场文物保护罩", 1, 0, 1, 15, 16, 15, glass(2.5f, 12.0f).luminance(s -> 8)));
        UEG_BANNER_STAND = regCutout("ueg_banner_stand",
                new UegDecorBlock.DirectionalModelBlock("UEG 礼仪全息迎宾旗架", 3, 0, 3, 13, 16, 13, metal(2.0f, 8.0f).nonOpaque().luminance(s -> 8)));
        UEG_PLANTER_TECH = regCutout("ueg_planter_tech",
                new UegDecorBlock.DirectionalModelBlock("恒温光环生态水培绿植槽", 1, 0, 1, 15, 14, 15, stone(2.0f, 8.0f).nonOpaque().luminance(s -> 7)));
        UEG_GLASS_RAILING = regTranslucent("ueg_glass_railing",
                new UegDecorBlock.DirectionalModelBlock("博物馆无框钢化玻璃观景护栏", 0, 0, 13, 16, 15, 16, glass(2.0f, 8.0f)));
        UEG_OFFICE_CHAIR = regCutout("ueg_office_chair",
                new UegDecorBlock.DirectionalModelBlock("科研人体工学金属旋转座椅", 3, 0, 3, 13, 15, 13, metal(1.5f, 6.0f).nonOpaque()));
        UEG_RECEPTION_COUNTER = regCutout("ueg_reception_counter",
                new UegDecorBlock.DirectionalModelBlock("博物馆弧形白瓷发光接待总台", 0, 0, 1, 16, 15, 15, stone(2.4f, 10.0f).nonOpaque().luminance(s -> 8)));
        UEG_VELVET_STANCHION = regCutout("ueg_velvet_stanchion",
                new UegDecorBlock.DirectionalModelBlock("冰青激光展品防越界隔离柱", 5, 0, 5, 11, 13, 11, metal(1.6f, 6.0f).nonOpaque().luminance(s -> 9)));
        UEG_FOSSIL_MONOLITH = regCutout("ueg_fossil_monolith",
                new UegDecorBlock.DirectionalModelBlock("黄金纪元铭文黑曜残骸石碑", 2, 0, 4, 14, 16, 12, stone(3.5f, 16.0f).nonOpaque().luminance(s -> 8)));
        UEG_CRYSTAL_CLUSTER_DISPLAY = regTranslucent("ueg_crystal_cluster_display",
                new UegDecorBlock.DirectionalModelBlock("底座式高纯以太晶簇艺术展品", 2, 0, 2, 14, 16, 14, glass(2.8f, 12.0f).luminance(s -> 13)));
        UEG_WALL_TIMELINE_PANEL = regCutout("ueg_wall_timeline_panel",
                new UegDecorBlock.DirectionalModelBlock("黄金纪元编年史挂墙发光展板", 0, 1, 14, 16, 15, 16, metal(2.0f, 8.0f).nonOpaque().luminance(s -> 9)));
        UEG_PODIUM_LECTERN = regCutout("ueg_podium_lectern",
                new UegDecorBlock.DirectionalModelBlock("学术报告厅透明全息演讲台", 2, 0, 2, 14, 16, 14, metal(2.0f, 8.0f).nonOpaque().luminance(s -> 8)));
        UEG_ELEVATOR_CALL_PANEL = regCutout("ueg_elevator_call_panel",
                new UegDecorBlock.DirectionalModelBlock("磁悬浮电梯楼层指示呼梯屏", 4, 2, 14, 12, 14, 16, metal(2.0f, 8.0f).nonOpaque().luminance(s -> 10)));
        UEG_TRASH_RECYCLER_BIN = regCutout("ueg_trash_recycler_bin",
                new UegDecorBlock.DirectionalModelBlock("公共场馆分类物质回收箱", 3, 0, 3, 13, 13, 13, metal(1.6f, 6.0f).nonOpaque()));
        UEG_PARTICLE_ACCELERATOR_RING = regCutout("ueg_particle_accelerator_ring",
                new UegDecorBlock.DirectionalModelBlock("博物馆微型高能粒子对撞环展品", 1, 0, 1, 15, 16, 15, copper(3.2f, 14.0f).nonOpaque().luminance(s -> 12)));
        UEG_HOLOGRAM_GLOBE = regTranslucent("ueg_hologram_globe",
                new UegDecorBlock.DirectionalModelBlock("双界行星悬空全息星体仪", 2, 0, 2, 14, 16, 14, glass(2.5f, 10.0f).luminance(s -> 13)));
        UEG_ARCHIVAL_BLACKBOX_PEDESTAL = regCutout("ueg_archival_blackbox_pedestal",
                new UegDecorBlock.DirectionalModelBlock("黄金纪元黑匣子专属发光纪念展座", 1, 0, 1, 15, 15, 15, metal(3.2f, 16.0f).nonOpaque().luminance(s -> 10)));
        UEG_VENDING_TERMINAL = regTranslucent("ueg_vending_terminal",
                new UegDecorBlock.DirectionalModelBlock("UEG 科研园区自动能量补给贩卖机", 1, 0, 1, 15, 16, 15, metal(2.2f, 8.0f).nonOpaque().luminance(s -> 9)));
        UEG_LOUNGE_SOFA_TECH = regCutout("ueg_lounge_sofa_tech",
                new UegDecorBlock.DirectionalModelBlock("科技休息区极简人体工学沙发", 0, 0, 2, 16, 13, 15, stone(1.8f, 6.0f).nonOpaque()));
        UEG_BOOKSHELF_SPECIMENS = regTranslucent("ueg_bookshelf_specimens",
                new UegDecorBlock.DirectionalModelBlock("矿物晶体与史料玻璃陈列柜", 0, 0, 1, 16, 16, 15, stone(2.4f, 10.0f).nonOpaque().luminance(s -> 7)));

        /* ===== F. 星港地标、穿梭机与圣殿专属件 (15) ===== */
        UEG_BULKHEAD_DOOR_FRAME = reg("ueg_bulkhead_door_frame",
                new UegDecorBlock.FullBlock("防爆气密隔离舱厚重门框", metal(5.0f, 40.0f)));
        UEG_THRUSTER_NOZZLE = regCutout("ueg_thruster_nozzle",
                new UegDecorBlock.DirectionalModelBlock("反重力蓝紫等离子矢量推进喷口", 1, 0, 1, 15, 16, 15, metal(4.5f, 30.0f).nonOpaque().luminance(s -> 14)));
        UEG_STAR_MAP_TABLE = regTranslucent("ueg_star_map_table",
                new UegDecorBlock.DirectionalModelBlock("双界沙漏全息星图战略沙盘桌", 0, 0, 0, 16, 15, 16, metal(3.0f, 14.0f).nonOpaque().luminance(s -> 13)));
        UEG_BENCH_MUSEUM = regCutout("ueg_bench_museum",
                new UegDecorBlock.DirectionalModelBlock("白瓷暗钛极简博物馆观展长椅", 0, 0, 3, 16, 9, 13, stone(2.0f, 8.0f).nonOpaque()));
        UEG_SHUTTLE_NOSE = regCutout("ueg_shuttle_nose",
                new UegDecorBlock.DirectionalModelBlock("轨道穿梭机流线驾驶舱机头", 1, 0, 0, 15, 14, 16, metal(3.5f, 18.0f).nonOpaque().luminance(s -> 7)));
        UEG_SHUTTLE_WING = regCutout("ueg_shuttle_wing",
                new UegDecorBlock.DirectionalModelBlock("轨道穿梭机后掠热防护机翼", 0, 4, 0, 16, 11, 16, metal(3.5f, 18.0f).nonOpaque()));
        UEG_ANTIGRAV_COIL = regCutout("ueg_antigrav_coil",
                new UegDecorBlock.PillarDecorBlock("星港底舱悬浮反重力励磁线圈", metal(4.5f, 30.0f).nonOpaque().luminance(s -> 13)));
        UEG_PLASMA_PYLON_CORE = reg("ueg_plasma_pylon_core",
                new UegDecorBlock.PillarDecorBlock("裂爪磁极塔高能紫青脉冲核心", metal(5.0f, 40.0f).luminance(s -> 15)));
        UEG_BRIDGE_HELM_CONSOLE = regCutout("ueg_bridge_helm_console",
                new UegDecorBlock.DirectionalModelBlock("星舰总舵手环抱式指挥主控台", 0, 0, 0, 16, 16, 16, metal(3.2f, 16.0f).nonOpaque().luminance(s -> 10)));
        UEG_TACTICAL_RADAR_TABLE = regTranslucent("ueg_tactical_radar_table",
                new UegDecorBlock.DirectionalModelBlock("立体空域扫描战术全息雷达台", 1, 0, 1, 15, 15, 15, metal(2.8f, 12.0f).nonOpaque().luminance(s -> 12)));
        UEG_VAULT_BLAST_DOOR = reg("ueg_vault_blast_door",
                new UegDecorBlock.FullBlock("地下收容金库重型轮盘防爆门壁", metal(6.0f, 80.0f)));
        UEG_HOURGLASS_EMBLEM_TILE = reg("ueg_hourglass_emblem_tile",
                new UegDecorBlock.FullBlock("双界沙漏浮雕金徽纪念壁砖", copper(3.5f, 20.0f).luminance(s -> 8)));
        UEG_HANGAR_BEACON_PAD = reg("ueg_hangar_beacon_pad",
                new UegDecorBlock.FullBlock("停机坪发光 H 标线重型起降砖", metal(4.0f, 22.0f).luminance(s -> 10)));
        UEG_SHUTTLE_COCKPIT_SEAT = regCutout("ueg_shuttle_cockpit_seat",
                new UegDecorBlock.DirectionalModelBlock("轨道穿梭机与舰桥高背指挥座椅", 2, 0, 2, 14, 16, 14, metal(2.0f, 8.0f).nonOpaque()));
        UEG_AETHER_CHANDELIER = regTranslucent("ueg_aether_chandelier",
                new UegDecorBlock.DirectionalModelBlock("博物馆中庭悬吊多环以太星光吊灯", 1, 2, 1, 15, 16, 15, glass(2.5f, 12.0f).luminance(s -> 15)));
    }

    private static AbstractBlock.Settings metal(float h, float r) {
        return AbstractBlock.Settings.create().strength(h, r).requiresTool().sounds(BlockSoundGroup.METAL);
    }

    private static AbstractBlock.Settings copper(float h, float r) {
        return AbstractBlock.Settings.create().strength(h, r).requiresTool().sounds(BlockSoundGroup.COPPER);
    }

    private static AbstractBlock.Settings stone(float h, float r) {
        return AbstractBlock.Settings.create().strength(h, r).requiresTool().sounds(BlockSoundGroup.DEEPSLATE_TILES);
    }

    private static AbstractBlock.Settings glass(float h, float r) {
        return AbstractBlock.Settings.create().strength(h, r).nonOpaque().sounds(BlockSoundGroup.GLASS)
                .allowsSpawning((s, w, p, t) -> false).solidBlock((s, w, p) -> false)
                .suffocates((s, w, p) -> false).blockVision((s, w, p) -> false);
    }

    private static AbstractBlock.Settings lamp(int lum) {
        return AbstractBlock.Settings.create().strength(2.0f, 8.0f).requiresTool()
                .sounds(BlockSoundGroup.GLASS).luminance(s -> lum);
    }

    private static Block reg(String id, Block block) {
        Registry.register(Registries.BLOCK, Annihilation.id(id), block);
        BlockItem bi = new BlockItem(block, new Item.Settings());
        Registry.register(Registries.ITEM, Annihilation.id(id), bi);
        BY_ID.put(id, block);
        ARCH_ITEMS.add(bi);
        AetherBlocks.ALL_AETHER_BLOCKS.add(block);
        AetherBlocks.AETHER_BLOCK_ITEMS.add(bi);
        ModBlocks.BLOCKS.add(block);
        return block;
    }

    private static Block regCutout(String id, Block block) {
        reg(id, block);
        CUTOUT_BLOCKS.add(block);
        return block;
    }

    private static Block regTranslucent(String id, Block block) {
        reg(id, block);
        TRANSLUCENT_BLOCKS.add(block);
        return block;
    }

    private UegDecorBlocks() {
    }
}
