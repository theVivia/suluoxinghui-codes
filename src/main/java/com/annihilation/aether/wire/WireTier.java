package com.annihilation.aether.wire;

import com.annihilation.aether.registry.AetherItems;
import com.annihilation.registry.ModItems;
import net.minecraft.item.Item;
import net.minecraft.registry.Registries;
import net.minecraft.util.Formatting;
import net.minecraft.util.Identifier;

import java.util.function.Supplier;

/**
 * 全模组 19 种线圈 1-to-1 独立架空物理导线规格：
 * 每种线圈均具备专属跨距（18~64m）、输能上限（8k~500M E/t）、物理线重垂度倍率与 3D 光效色相。
 */
public enum WireTier {
    LEAD(1, "铅屏蔽导线", () -> ModItems.LEAD_COIL, 18.0, 8_000L, 0.036f, 1.35,
            107, 114, 128, 175, 185, 200, Formatting.DARK_GRAY),
    TIN(2, "锡导能线", () -> ModItems.TIN_COIL, 20.0, 12_000L, 0.030f, 1.05,
            203, 213, 225, 240, 245, 250, Formatting.GRAY),
    IRON(3, "铁导能线", () -> ModItems.IRON_COIL, 22.0, 16_000L, 0.031f, 1.12,
            165, 174, 186, 225, 232, 240, Formatting.GRAY),
    COPPER(4, "铜导能线", () -> ModItems.COPPER_COIL, 24.0, 32_000L, 0.032f, 1.00,
            234, 125, 53, 255, 205, 130, Formatting.GOLD),
    NICKEL(5, "镍耐蚀导线", () -> ModItems.NICKEL_COIL, 26.0, 48_000L, 0.032f, 1.02,
            167, 196, 181, 218, 242, 228, Formatting.GREEN),
    ALUMINIUM(6, "铝轻质架空导线", () -> ModItems.ALUMINIUM_COIL, 30.0, 64_000L, 0.030f, 0.72,
            186, 230, 253, 230, 248, 255, Formatting.AQUA),
    GOLD(7, "金低阻导线", () -> ModItems.GOLD_COIL, 24.0, 96_000L, 0.033f, 1.25,
            250, 204, 21, 255, 242, 145, Formatting.YELLOW),
    SILVER(8, "银高导导线", () -> ModItems.SILVER_COIL, 26.0, 128_000L, 0.032f, 0.96,
            226, 241, 255, 255, 255, 255, Formatting.WHITE),
    STEEL(9, "钢芯高压导线", () -> ModItems.STEEL_COIL, 32.0, 250_000L, 0.034f, 0.94,
            34, 211, 238, 185, 248, 255, Formatting.AQUA),
    COBALT(10, "钴磁导线", () -> ModItems.COBALT_COIL, 34.0, 500_000L, 0.035f, 0.95,
            59, 130, 246, 170, 210, 255, Formatting.BLUE),
    CHROMIUM(11, "铬耐弧导线", () -> ModItems.CHROMIUM_COIL, 36.0, 750_000L, 0.035f, 0.92,
            153, 246, 228, 220, 255, 248, Formatting.AQUA),
    THUNDERVEIN(12, "雷纹合金高压导线", () -> ModItems.THUNDERVEIN_ALLOY_COIL, 38.0, 1_500_000L, 0.037f, 0.88,
            6, 182, 212, 165, 248, 255, Formatting.DARK_AQUA),
    TUNGSTEN(13, "钨耐高温导线", () -> ModItems.TUNGSTEN_COIL, 40.0, 2_500_000L, 0.038f, 1.18,
            214, 211, 209, 255, 236, 180, Formatting.GOLD),
    DUSKSHADE(14, "暮影合金暗能导线", () -> ModItems.DUSKSHADE_ALLOY_COIL, 42.0, 5_000_000L, 0.039f, 0.86,
            99, 102, 241, 195, 200, 255, Formatting.BLUE),
    STARHEART(15, "恒星合金超导导线", () -> ModItems.STARHEART_ALLOY_COIL, 46.0, 15_000_000L, 0.041f, 0.82,
            96, 165, 250, 215, 236, 255, Formatting.AQUA),
    AETHER(16, "以太谐振导线", () -> AetherItems.AETHER_COIL, 50.0, 40_000_000L, 0.043f, 0.76,
            129, 140, 248, 226, 218, 255, Formatting.LIGHT_PURPLE),
    SUPERCONDUCTING(17, "零阻超导导线", () -> AetherItems.SUPERCONDUCTING_COIL, 54.0, 100_000_000L, 0.044f, 0.70,
            56, 248, 216, 215, 255, 248, Formatting.AQUA),
    VOIDREACH(18, "虚界合金相位导线", () -> ModItems.VOIDREACH_ALLOY_COIL, 58.0, 200_000_000L, 0.046f, 0.68,
            168, 85, 247, 235, 200, 255, Formatting.LIGHT_PURPLE),
    ANNIHILATION(19, "湮灭合金奇点导线", () -> ModItems.ANNIHILATION_ALLOY_COIL, 64.0, 500_000_000L, 0.049f, 0.62,
            232, 121, 249, 255, 215, 255, Formatting.DARK_PURPLE);

    public static final WireTier[] VALUES = values();

    private final int level;
    private final String labelZh;
    private final Supplier<Item> coilSupplier;
    private final double maxLength;
    private final long maxThroughput;
    private final float sheathHalfWidth;
    private final double gravityScale;
    private final int coreR, coreG, coreB;
    private final int pulseR, pulseG, pulseB;
    private final Formatting chatColor;

    WireTier(int level, String labelZh, Supplier<Item> coilSupplier, double maxLength, long maxThroughput,
             float sheathHalfWidth, double gravityScale,
             int coreR, int coreG, int coreB, int pulseR, int pulseG, int pulseB, Formatting chatColor) {
        this.level = level;
        this.labelZh = labelZh;
        this.coilSupplier = coilSupplier;
        this.maxLength = maxLength;
        this.maxThroughput = maxThroughput;
        this.sheathHalfWidth = sheathHalfWidth;
        this.gravityScale = gravityScale;
        this.coreR = coreR;
        this.coreG = coreG;
        this.coreB = coreB;
        this.pulseR = pulseR;
        this.pulseG = pulseG;
        this.pulseB = pulseB;
        this.chatColor = chatColor;
    }

    public int level() { return level; }
    public String labelZh() { return labelZh; }
    public Item coilItem() { return coilSupplier.get(); }
    public Item defaultCoil() { return coilSupplier.get(); }
    public Identifier coilId() { return Registries.ITEM.getId(coilItem()); }
    public double maxLength() { return maxLength; }
    public long maxThroughput() { return maxThroughput; }
    public float sheathHalfWidth() { return sheathHalfWidth; }
    public double gravityScale() { return gravityScale; }
    public int coreR() { return coreR; }
    public int coreG() { return coreG; }
    public int coreB() { return coreB; }
    public int pulseR() { return pulseR; }
    public int pulseG() { return pulseG; }
    public int pulseB() { return pulseB; }
    public Formatting chatColor() { return chatColor; }

    public static WireTier byLevel(int lvl) {
        for (WireTier t : VALUES) {
            if (t.level == lvl) return t;
        }
        return COPPER;
    }

    public static WireTier tierForCoil(Item item) {
        if (item == null) return null;
        for (WireTier t : VALUES) {
            if (t.coilItem() == item) {
                return t;
            }
        }
        return null;
    }

    public static WireTier tierForCoilId(Identifier id) {
        if (id == null || !Registries.ITEM.containsId(id)) return null;
        return tierForCoil(Registries.ITEM.get(id));
    }
}
