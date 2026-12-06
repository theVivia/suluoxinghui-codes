package com.annihilation.aether.machine;

/**
 * 17 台现代重工业单元设备、核聚变与正反物质对撞产能核、奇点设备及 E6 终局巨构参数枚举。
 */
public enum AetherMachineKind {
    INDUSTRIAL_ELECTROLYZER(
            "industrial_electrolyzer", "CHLOR-ALKALI & HALL CELL",
            400L, 200_000L, 80, "electric_arc", false),
    CHEMICAL_LEACHING_REACTOR(
            "chemical_leaching_reactor", "PB-LINED ACID LEACHING",
            800L, 400_000L, 90, "furnace_heat", false),
    ELEMENT_PURIFIER(
            "element_purifier", "EP // TSA SPECTRUM CAPTURE",
            1_600L, 800_000L, 100, "vertical_flow", false),
    MIXER_SETTLER_BANK(
            "mixer_settler_bank", "P507 COUNTER-CURRENT SX",
            2_400L, 1_200_000L, 90, "alloy_merge", false),
    CRYOGENIC_DISTILLATION_COLUMN(
            "cryogenic_distillation_column", "LINDE DUAL-COLUMN ASU",
            2_800L, 1_500_000L, 90, "coil_wind", false),
    CZOCHRALSKI_PULLER(
            "czochralski_puller", "FZ / CZ SINGLE-CRYSTAL",
            4_000L, 2_500_000L, 120, "furnace_heat", false),
    SUPERCRITICAL_LYOPHILIZER(
            "supercritical_lyophilizer", "-80C SFE LYOPHILIZER",
            4_200L, 2_500_000L, 100, "coil_wind", false),
    HIP_ELEMENT_COMPRESSOR(
            "hip_element_compressor", "EC // HIP SINTERING PRESS",
            6_000L, 5_000_000L, 110, "press_piston", false),
    AETHER_PHASE_REACTOR(
            "aether_phase_reactor", "AETHER SIPHON & PENNING",
            12_000L, 12_000_000L, 100, "electric_arc", false),
    MATTER_COMPRESSOR(
            "matter_compressor", "BARYONIC MASS COMPRESSOR",
            2_000L, 2_000_000L, 80, "press_piston", false),
    ANTIMATTER_COLLECTOR(
            "antimatter_collector", "HIGH-ALTITUDE ANTIMATTER",
            4_000L, 5_000_000L, 160, "electric_arc", false),
    ANNIHILATION_CHAMBER(
            "annihilation_chamber", "ANNIHILATION COLLIDER",
            8_000L, 16_000_000L, 120, "alloy_merge", false),
    SINGULARITY_PRESS(
            "singularity_press", "EVENT HORIZON COLLAPSER",
            20_000L, 40_000_000L, 160, "press_piston", false),
    VOID_CREATION_FURNACE(
            "void_creation_furnace", "E6 // VOID CREATION CORE",
            100_000_000L, 10_000_000_000L, 40, "alloy_merge", false),
    WORLD_GENE_BANK(
            "world_gene_bank", "E6 // WORLD GENE ARK",
            50_000L, 50_000_000L, 100, "electric_arc", false),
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
