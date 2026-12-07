package com.annihilation.aether.machine;

/**
 * 19 台现代重工业单元设备、UEG 数据衍化算力终端、核聚变与正反物质对撞产能核、奇点设备及 E6 终局巨构参数枚举。
 */
public enum AetherMachineKind {
    INDUSTRIAL_ELECTROLYZER(
            "industrial_electrolyzer", "E2 // INDUSTRIAL ELECTROLYZER",
            400L, 200_000L, 80, "electric_arc", false),
    WET_ACID_SYNTHESIZER(
            "wet_acid_synthesizer", "E2 // WET ACID SYNTHESIZER",
            600L, 300_000L, 80, "furnace_heat", false),
    CHEMICAL_LEACHING_REACTOR(
            "chemical_leaching_reactor", "E2 // ACID LEACHING TANK",
            800L, 400_000L, 90, "furnace_heat", false),
    DATA_RESEARCH_TERMINAL(
            "data_research_terminal", "UEG // DATA COMPUTE TERMINAL",
            200L, 1_000_000L, 240, "electric_arc", false),
    ELEMENT_PURIFIER(
            "element_purifier", "EP // SPECTRUM CAPTURE",
            1_600L, 800_000L, 100, "vertical_flow", false),
    MIXER_SETTLER_BANK(
            "mixer_settler_bank", "E3 // COUNTER-CURRENT SX",
            2_400L, 1_200_000L, 90, "alloy_merge", false),
    CRYOGENIC_DISTILLATION_COLUMN(
            "cryogenic_distillation_column", "E3 // CRYO DISTILLATION",
            2_800L, 1_500_000L, 90, "coil_wind", false),
    CZOCHRALSKI_PULLER(
            "czochralski_puller", "E4 // CRYSTAL PULLER",
            4_000L, 2_500_000L, 120, "furnace_heat", false),
    SUPERCRITICAL_LYOPHILIZER(
            "supercritical_lyophilizer", "E4 // SFE LYOPHILIZER",
            4_200L, 2_500_000L, 100, "coil_wind", false),
    HIP_ELEMENT_COMPRESSOR(
            "hip_element_compressor", "EC // HIP SINTERING PRESS",
            6_000L, 5_000_000L, 110, "press_piston", false),
    AETHER_PHASE_REACTOR(
            "aether_phase_reactor", "E4 // AETHER PHASE TOWER",
            12_000L, 12_000_000L, 100, "electric_arc", false),
    MATTER_COMPRESSOR(
            "matter_compressor", "E3 // BARYONIC COMPRESSOR",
            2_000L, 2_000_000L, 80, "press_piston", false),
    ANTIMATTER_COLLECTOR(
            "antimatter_collector", "E4 // ANTIMATTER COLLECTOR",
            4_000L, 5_000_000L, 160, "electric_arc", false),
    ANNIHILATION_CHAMBER(
            "annihilation_chamber", "E5 // ANNIHILATION COLLIDER",
            8_000L, 16_000_000L, 120, "alloy_merge", false),
    SINGULARITY_PRESS(
            "singularity_press", "E5 // SINGULARITY PRESS",
            20_000L, 40_000_000L, 160, "press_piston", false),
    VOID_CREATION_FURNACE(
            "void_creation_furnace", "E6 // VOID CREATION CORE",
            100_000_000L, 10_000_000_000L, 40, "alloy_merge", false),
    WORLD_GENE_BANK(
            "world_gene_bank", "E6 // WORLD GENE ARK",
            50_000L, 50_000_000L, 100, "electric_arc", false),
    WORLD_ENVIRONMENT_BANK(
            "world_environment_bank", "E6 // WORLD ENV ARK",
            60_000L, 60_000_000L, 80, "vertical_flow", false),
    TOKAMAK_FUSION_REACTOR(
            "tokamak_fusion_reactor", "E3 // TOKAMAK D-T FUSION",
            500_000L, 250_000_000L, 400, "furnace_heat", true),
    ANNIHILATION_POWER_CORE(
            "annihilation_power_core", "E5 // ANNIHILATION POWER",
            10_000_000L, 20_000_000_000L, 400, "electric_arc", true);

    public static final AetherMachineKind[] VALUES = values();

    private final String id;
    private final String uegCode;
    private final long energyPerTick;
    private final long energyCapacity;
    private final int processTicks;
    private final String progressStyle;
    private final boolean generator;

    AetherMachineKind(String id, String uegCode, long energyPerTick,
                      long energyCapacity, int processTicks, String progressStyle, boolean generator) {
        this.id = id;
        this.uegCode = uegCode;
        this.energyPerTick = energyPerTick;
        this.energyCapacity = energyCapacity;
        this.processTicks = processTicks;
        this.progressStyle = progressStyle;
        this.generator = generator;
    }

    public String id() {
        return id;
    }

    public String uegCode() {
        return uegCode;
    }

    public long energyPerTick() {
        return energyPerTick;
    }

    public long energyCapacity() {
        return energyCapacity;
    }

    public int processTicks() {
        return processTicks;
    }

    public String progressStyle() {
        return progressStyle;
    }

    public boolean isGenerator() {
        return generator;
    }

    public static AetherMachineKind byOrdinalSafe(int ord) {
        if (ord < 0 || ord >= VALUES.length) {
            return INDUSTRIAL_ELECTROLYZER;
        }
        return VALUES[ord];
    }
}
