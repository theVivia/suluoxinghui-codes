package com.annihilation.client.ui;

/**
 * 自动生成自 tools/ui-workbench/generator/themes.py。
 * 流浪地球 / UEG 工业终端多时代色票定义（ARGB 32-bit）。
 */
public record UegTheme(
        String id,
        String eraBadge,
        int bgOuter,
        int bgPanel,
        int bgSubpanel,
        int borderDim,
        int borderMid,
        int accentPrimary,
        int accentSecondary,
        int accentGlow,
        int energyLow,
        int energyMid,
        int energyHigh,
        int fluidPrimary,
        int fluidSecondary,
        int statusOk,
        int statusWarn,
        int statusAlert,
        int statusIdle,
        int textPrimary,
        int textSecondary,
        int textMuted
) {
    public static final UegTheme E1_INDUSTRIAL = new UegTheme(
            "e1_industrial",
            "E1 // MK.I",
            0xFF0B0E13,
            0xFF12171F,
            0xFF0E131A,
            0xFF2B3645,
            0xFF46566A,
            0xFFFF7A1A,
            0xFFFFB347,
            0xFF38D9FF,
            0xFFFF5E1A,
            0xFFFF9E1B,
            0xFFFFD166,
            0xFF8BE0FF,
            0xFFD8F6FF,
            0xFF2EE59D,
            0xFFFFB020,
            0xFFFF2E43,
            0xFF5C6E82,
            0xFFE8F0F8,
            0xFF8B9EB3,
            0xFF516173
    );

    public static final UegTheme E2_ELECTRIC = new UegTheme(
            "e2_electric",
            "E2 // MK.II",
            0xFF070B11,
            0xFF0D141F,
            0xFF0A1019,
            0xFF1E344D,
            0xFF2E547A,
            0xFF29D3FF,
            0xFF7CEBFF,
            0xFFFF7A1A,
            0xFFFF6A1A,
            0xFF1DBBFF,
            0xFF7BF0FF,
            0xFF66E3FF,
            0xFFE0FAFF,
            0xFF2FF5B5,
            0xFFFF9F1C,
            0xFFFF2A3C,
            0xFF4A6680,
            0xFFE6F4FF,
            0xFF7FA4C4,
            0xFF3F5E7A
    );

    public static final UegTheme E3_NUCLEAR = new UegTheme(
            "e3_nuclear",
            "E3 // NUC",
            0xFF0B0D09,
            0xFF131711,
            0xFF0E120D,
            0xFF36462B,
            0xFF556E42,
            0xFFE5D429,
            0xFFFFF06B,
            0xFF4DF07A,
            0xFFFF542E,
            0xFFE5D429,
            0xFF7CFF6B,
            0xFF74E8FF,
            0xFFD8FAFF,
            0xFF59F27B,
            0xFFFFD029,
            0xFFFF2E38,
            0xFF5C6B52,
            0xFFF0F5E8,
            0xFF9EB08E,
            0xFF56664B
    );

    public static final UegTheme E4_FUSION = new UegTheme(
            "e4_fusion",
            "E4 // MK.IV",
            0xFF0A0712,
            0xFF130D21,
            0xFF0E091A,
            0xFF3A2563,
            0xFF5C3B9E,
            0xFFB366FF,
            0xFFE0B8FF,
            0xFFFF66D9,
            0xFF6B21D9,
            0xFFB366FF,
            0xFFF0D6FF,
            0xFFC06CFF,
            0xFFF2DCFF,
            0xFF55FFE1,
            0xFFFFB838,
            0xFFFF3355,
            0xFF6D5499,
            0xFFF3EBFF,
            0xFFB096D9,
            0xFF6D5499
    );

    public static final UegTheme E6_ANNIHILATION = new UegTheme(
            "e6_annihilation",
            "E6 // ANH",
            0xFF0B080A,
            0xFF140D11,
            0xFF0F0A0D,
            0xFF472330,
            0xFF75354B,
            0xFFFF2E43,
            0xFFFF8090,
            0xFF4AE3FF,
            0xFFA81832,
            0xFFFF2E43,
            0xFFFFE5EA,
            0xFFD45CFF,
            0xFFF5D6FF,
            0xFF4AE3FF,
            0xFFFF9F1C,
            0xFFFF1E34,
            0xFF704B58,
            0xFFFBF0F2,
            0xFFB88C9A,
            0xFF6E4A56
    );

    public static final UegTheme E6_GENESIS = new UegTheme(
            "e6_genesis",
            "E6 // GEN",
            0xFF090B10,
            0xFF11151E,
            0xFF0D1018,
            0xFF3B475E,
            0xFF687A99,
            0xFFEAF2FF,
            0xFFF5D77F,
            0xFF5CF2D6,
            0xFF8E9BB5,
            0xFFDCE8FF,
            0xFFFFF4C4,
            0xFF8AE8FF,
            0xFFF2FFFF,
            0xFF5CF2D6,
            0xFFF5D77F,
            0xFFFF4262,
            0xFF66748F,
            0xFFF7FAFF,
            0xFFB6C4DB,
            0xFF66748F
    );

    public static int withAlpha(int argb, float alpha01) {
        int a = Math.max(0, Math.min(255, Math.round(alpha01 * 255.0f)));
        return (a << 24) | (argb & 0x00FFFFFF);
    }
}
