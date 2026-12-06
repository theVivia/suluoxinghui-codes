package com.annihilation.aether.core;

/**
 * 现代重工业五级材料纯度标准（N-Grade），严格对应机器加工等阶权限。
 */
public enum PurityGrade {
    CRUDE("crude", "Crude · 粗富集态 (~30%)", 1, 0xFF8E9AA8),
    GRADE_3N("3n", "3N · 工业精炼级 (99.9%)", 3, 0xFF29D3FF),
    GRADE_5N("5n", "5N · 电子等静压级 (99.999%)", 4, 0xFFE5D429),
    GRADE_9N("9n", "9N · 光学超导单晶级 (99.9999999%)", 4, 0xFFB366FF),
    EIGEN("eigen", "Eigen · 本征奇点纯", 5, 0xFFFF2E55);

    private final String code;
    private final String labelZh;
    private final int minMachineEra;
    private final int badgeColor;

    PurityGrade(String code, String labelZh, int minMachineEra, int badgeColor) {
        this.code = code;
        this.labelZh = labelZh;
        this.minMachineEra = minMachineEra;
        this.badgeColor = badgeColor;
    }

    public String code() {
        return code;
    }

    public String labelZh() {
        return labelZh;
    }

    public int minMachineEra() {
        return minMachineEra;
    }

    public int badgeColor() {
        return badgeColor;
    }
}
