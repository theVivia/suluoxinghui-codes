package com.annihilation.aether.machine;

/**
 * 15 台现代重工业单元设备、正反物质奇点设备与 E6 终局巨构参数枚举。
 */
public enum AetherMachineKind {
    INDUSTRIAL_ELECTROLYZER(
            "industrial_electrolyzer", "CHLOR-ALKALI & HALL CELL",
            400L, 200_000L, 80, "electric_arc"),
    CHEMICAL_LEACHING_REACTOR(
            "chemical_leaching_reactor", "PB-LINED ACID LEACHING",
            800L, 400_000L, 90, "furnace_heat"),
    ELEMENT_PURIFIER(
            "element_purifier", "EP // TSA SPECTRUM CAPTURE",
            1_600L, 800_000L, 100, "vertical_flow"),
    MIXER_SETTLER_BANK(
            "mixer_settler_bank", "P507 COUNTER-CURRENT SX",
            2_400L, 1_200_000L, 90, "alloy_merge"),
    CRYOGENIC_DISTILLATION_COLUMN(
            "cryogenic_distillation_column", "LINDE DUAL-COLUMN ASU",
            2_800L, 1_500_000L, 90, "coil_wind"),
    CZOCHRALSKI_PULLER(
            "czochralski_puller", "FZ / CZ SINGLE-CRYSTAL",
            4_000L, 2_500_000L, 120, "furnace_heat"),
    SUPERCRITICAL_LYOPHILIZER(
            "supercritical_lyophilizer", "-80C SFE LYOPHILIZER",
            4_200L, 2_500_000L, 100, "coil_wind"),
    HIP_ELEMENT_COMPRESSOR(
            "hip_element_compressor", "EC // HIP SINTERING PRESS",
            6_000L, 5_000_000L, 110, "press_piston"),
    AETHER_PHASE_REACTOR(
            "aether_phase_reactor", "AETHER SIPHON & PENNING",
            12_000L, 12_000_000L, 100, "electric_arc"),
    MATTER_COMPRESSOR(
            "matter_compressor", "BARYONIC MASS COMPRESSOR",
            2_000L, 2_000_000L, 80, "press_piston"),
    ANTIMATTER_COLLECTOR(
            "antimatter_collector", "HIGH-ALTITUDE ANTIMATTER",
            4_000L, 5_000_000L, 160, "electric_arc"),
    ANNIHILATION_CHAMBER(
            "annihilation_chamber", "ANNIHILATION COLLIDER",
            8_000L, 16_000_000L, 120, "alloy_merge"),
    SINGULARITY_PRESS(
            "singularity_press", "EVENT HORIZON COLLAPSER",
            20_000L, 40_000_000L, 160, "press_piston"),
    VOID_CREATION_FURNACE(
            "void_creation_furnace", "E6 // VOID CREATION CORE",
            100_000_000L, 10_000_000_000L, 40, "alloy_merge"),
    WORLD_GENE_BANK(
            "world_gene_bank", "E6 // WORLD GENE ARK",
            50_000L, 50_000_000L, 100, "electric_arc");

    public static final AetherMachineKind[] VALUES = values();

    private final String id;
    private final String uegCode;
    private final long energyPerTick;
    private final long energyCapacity;
    private final int processTicks;
    private final String progressStyle;

    AetherMachineKind(String id, String uegCode, long energyPerTick,
                      long energyCapacity, int processTicks, String progressStyle) {
        this.id = id;
        this.uegCode = uegCode;
        this.energyPerTick = energyPerTick;
        this.energyCapacity = energyCapacity;
        this.processTicks = processTicks;
        this.progressStyle = progressStyle;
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

    public static AetherMachineKind byOrdinalSafe(int ord) {
        if (ord < 0 || ord >= VALUES.length) {
            return INDUSTRIAL_ELECTROLYZER;
        }
        return VALUES[ord];
    }
}
