"""
Minecraft 1.21.1 (Fabric + Yarn) UEG 流浪地球动效语言运行时库与机器 Screen 代码生成器。

输出两部分 Java 代码：
1. 公共运行时库（com.annihilation.client.ui.*）：
   - UegTheme.java       : 全时代色票常量（由 themes.py 自动生成）
   - UegMotion.java      : 动效语言核心（开机自检、缓动曲线、扫描线、心跳灯、脉冲流）
   - UegPrimitives.java  : 高精度 DrawContext 工业组件绘制原语
   - UegMachineScreen.java : 通用机器 Screen 抽象基类
2. 每台机器的强类型布局规范与 Screen 代码：
   - <PascalId>UiSpec.java    : 槽位坐标（含 MC +1 偏移对齐）与画布/动效常量
   - <PascalId>UegScreen.java : 开箱即用的 Screen 实现模板
"""

from __future__ import annotations
from pathlib import Path
from typing import Dict, Any, List

from .themes import THEMES, get_theme, hex_to_argb_int
from .motion_lang import merge_motion


def to_pascal_case(snake: str) -> str:
    return "".join(part.capitalize() for part in snake.split("_") if part)


def _argb_literal(hex_color: str, alpha: int = 255) -> str:
    val = hex_to_argb_int(hex_color, alpha)
    return f"0x{val:08X}"


def generate_ueg_theme_java() -> str:
    entries: List[str] = []
    for tid, theme in THEMES.items():
        const_name = tid.upper()
        p = theme["palette"]
        entries.append(
            f"""    public static final UegTheme {const_name} = new UegTheme(
            "{tid}",
            "{theme['era_badge']}",
            {_argb_literal(p['bg_outer'])},
            {_argb_literal(p['bg_panel'])},
            {_argb_literal(p['bg_subpanel'])},
            {_argb_literal(p['border_dim'])},
            {_argb_literal(p['border_mid'])},
            {_argb_literal(p['accent_primary'])},
            {_argb_literal(p['accent_secondary'])},
            {_argb_literal(p['accent_glow'])},
            {_argb_literal(p['energy_low'])},
            {_argb_literal(p['energy_mid'])},
            {_argb_literal(p['energy_high'])},
            {_argb_literal(p['fluid_primary'])},
            {_argb_literal(p['fluid_secondary'])},
            {_argb_literal(p['status_ok'])},
            {_argb_literal(p['status_warn'])},
            {_argb_literal(p['status_alert'])},
            {_argb_literal(p['status_idle'])},
            {_argb_literal(p['text_primary'])},
            {_argb_literal(p['text_secondary'])},
            {_argb_literal(p['text_muted'])}
    );"""
        )

    joined = "\n\n".join(entries)
    return f"""package com.annihilation.client.ui;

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
) {{
{joined}

    public static int withAlpha(int argb, float alpha01) {{
        int a = Math.max(0, Math.min(255, Math.round(alpha01 * 255.0f)));
        return (a << 24) | (argb & 0x00FFFFFF);
    }}
}}
"""


def generate_ueg_motion_java() -> str:
    return """package com.annihilation.client.ui;

import net.minecraft.util.Util;

/**
 * UEG Motion Language (UEG-ML v1.0) — Minecraft 1.21.1 客户端动效语言运行时。
 *
 * 与可视化工作台 web/motion_runtime.js 保持 1:1 数学一致：
 * - 开机自检序列（SCAN_REVEAL / CENTER_EXPAND / TELEMETRY_LOCK / NONE）
 * - 精密工业缓动曲线（easeOutExpo / easeOutCubic / quantizedStep / heartbeat）
 * - 扫描线场、脉冲流、MOSS 心跳灯时序计算
 */
public final class UegMotion {

    public enum BootMode {
        SCAN_REVEAL,
        CENTER_EXPAND,
        TELEMETRY_LOCK,
        NONE
    }

    public enum MachineStatus {
        IDLE,
        ACTIVE,
        FULL,
        WARNING,
        ALERT
    }

    public record Spec(
            BootMode bootMode,
            int bootDurationMs,
            String bootEasing,
            boolean bracketLockFlash,
            boolean scanlineEnabled,
            float scanlineSpeedPxPerSec,
            float scanlineAlpha,
            int pulsePeriodMs,
            int chevronStepMs,
            float energyWaveSpeedHz,
            float fluidWaveSpeedHz,
            int idleBeaconPeriodMs,
            int activeBeaconPeriodMs,
            int alertBeaconPeriodMs,
            boolean hoverReticleEnabled
    ) {
        public static Spec defaultE1() {
            return new Spec(
                    BootMode.SCAN_REVEAL, 280, "ease_out_expo", true,
                    true, 22.0f, 0.13f,
                    1100, 170, 1.6f, 2.2f,
                    2400, 1100, 500, true
            );
        }

        public static Spec defaultE2() {
            return new Spec(
                    BootMode.TELEMETRY_LOCK, 280, "ease_out_expo", true,
                    true, 24.0f, 0.14f,
                    950, 150, 1.9f, 2.4f,
                    2200, 1000, 460, true
            );
        }
    }

    private final Spec spec;
    private long openedAtMs;

    public UegMotion(Spec spec) {
        this.spec = spec;
        this.openedAtMs = Util.getMeasuringTimeMs();
    }

    public Spec spec() {
        return spec;
    }

    public void triggerBoot() {
        this.openedAtMs = Util.getMeasuringTimeMs();
    }

    public long elapsedMs() {
        return elapsedMs(Util.getMeasuringTimeMs());
    }

    public long elapsedMs(long nowMs) {
        return Math.max(0L, nowMs - openedAtMs);
    }

    /** 归一化开机自检进度 [0..1]（已应用缓动曲线） */
    public float bootProgress() {
        return bootProgress(Util.getMeasuringTimeMs());
    }

    public float bootProgress(long nowMs) {
        if (spec.bootMode() == BootMode.NONE || spec.bootDurationMs() <= 0) {
            return 1.0f;
        }
        float raw = Math.min(1.0f, elapsedMs(nowMs) / (float) spec.bootDurationMs());
        return ease(spec.bootEasing(), raw);
    }

    public boolean isBooting() {
        return isBooting(Util.getMeasuringTimeMs());
    }

    public boolean isBooting(long nowMs) {
        return spec.bootMode() != BootMode.NONE
                && spec.bootDurationMs() > 0
                && elapsedMs(nowMs) < spec.bootDurationMs();
    }

    /** 开机锁定瞬间的角标高光强度 [0..1] */
    public float lockFlashAlpha() {
        return lockFlashAlpha(Util.getMeasuringTimeMs());
    }

    public float lockFlashAlpha(long nowMs) {
        if (!spec.bracketLockFlash() || spec.bootMode() == BootMode.NONE) {
            return 0.0f;
        }
        long after = elapsedMs(nowMs) - spec.bootDurationMs();
        if (after < 0 || after > 180) {
            return 0.0f;
        }
        return 1.0f - (after / 180.0f);
    }

    /** 当前环境扫描线相对高度偏移（像素） */
    public int scanlineOffsetY(int panelHeight) {
        return scanlineOffsetY(panelHeight, Util.getMeasuringTimeMs());
    }

    public int scanlineOffsetY(int panelHeight, long nowMs) {
        if (!spec.scanlineEnabled() || panelHeight <= 0) {
            return -1;
        }
        float sec = nowMs / 1000.0f;
        return Math.floorMod(Math.round(sec * spec.scanlineSpeedPxPerSec()), panelHeight);
    }

    /** 工艺光波循环相位 [0..1) */
    public float pulsePhase() {
        int period = Math.max(100, spec.pulsePeriodMs());
        return (Util.getMeasuringTimeMs() % period) / (float) period;
    }

    /** 斜切箭头逐段扫光索引 */
    public int chevronStepIndex(int count) {
        if (count <= 0) {
            return 0;
        }
        int step = Math.max(40, spec.chevronStepMs());
        return (int) ((Util.getMeasuringTimeMs() / step) % count);
    }

    /** MOSS / UEG 状态心跳灯亮度 [0.2..1.0] */
    public float beaconIntensity(MachineStatus status) {
        int period = switch (status) {
            case ALERT, WARNING -> spec.alertBeaconPeriodMs();
            case ACTIVE, FULL -> spec.activeBeaconPeriodMs();
            case IDLE -> spec.idleBeaconPeriodMs();
        };
        float phase = (Util.getMeasuringTimeMs() % Math.max(100, period)) / (float) Math.max(100, period);
        if (status == MachineStatus.ALERT) {
            return heartbeat(phase);
        }
        return 0.35f + 0.65f * (0.5f + 0.5f * (float) Math.sin(phase * Math.PI * 2.0));
    }

    public static float ease(String curve, float t) {
        float x = Math.max(0.0f, Math.min(1.0f, t));
        return switch (curve) {
            case "linear" -> x;
            case "ease_out_cubic" -> {
                float inv = 1.0f - x;
                yield 1.0f - inv * inv * inv;
            }
            case "quantized_step" -> (float) Math.floor(x * 8.0f) / 8.0f;
            case "heartbeat" -> heartbeat(x);
            default -> x >= 1.0f ? 1.0f : 1.0f - (float) Math.pow(2.0, -10.0 * x); // ease_out_expo
        };
    }

    public static float heartbeat(float phase) {
        float p = phase - (float) Math.floor(phase);
        if (p < 0.12f) {
            return 0.25f + 0.75f * (p / 0.12f);
        }
        if (p < 0.24f) {
            return 1.0f - 0.65f * ((p - 0.12f) / 0.12f);
        }
        if (p < 0.36f) {
            return 0.35f + 0.65f * ((p - 0.24f) / 0.12f);
        }
        if (p < 0.58f) {
            return 1.0f - 0.75f * ((p - 0.36f) / 0.22f);
        }
        return 0.25f;
    }
}
"""


def generate_ueg_primitives_java() -> str:
    return """package com.annihilation.client.ui;

import net.minecraft.client.font.TextRenderer;
import net.minecraft.client.gui.DrawContext;
import net.minecraft.text.Text;
import net.minecraft.util.Util;

import java.util.List;

/**
 * 流浪地球 / UEG 硬科幻工业 UI 绘制原语（Minecraft 1.21.1 Fabric DrawContext）。
 * 全部像素级精确绘制，无需额外 OpenGL Shader 依赖。
 */
public final class UegPrimitives {

    private UegPrimitives() {
    }

    /** 绘制四角 L 型定位准星括号 */
    public static void drawCornerBrackets(DrawContext ctx, int x, int y, int w, int h, int len, int color) {
        int x1 = x + w - 1;
        int y1 = y + h - 1;
        ctx.fill(x, y, x + len, y + 1, color);
        ctx.fill(x, y, x + 1, y + len, color);
        ctx.fill(x1 - len + 1, y, x1 + 1, y + 1, color);
        ctx.fill(x1, y, x1 + 1, y + len, color);
        ctx.fill(x, y1, x + len, y1 + 1, color);
        ctx.fill(x, y1 - len + 1, x + 1, y1 + 1, color);
        ctx.fill(x1 - len + 1, y1, x1 + 1, y1 + 1, color);
        ctx.fill(x1, y1 - len + 1, x1 + 1, y1 + 1, color);
    }

    /** 分段式 LED 能量柱（带充能光波与顶部高亮游标） */
    public static void drawSegmentedEnergyBar(
            DrawContext ctx, int x, int y, int w, int h, float ratio01, UegTheme theme, UegMotion motion
    ) {
        float clamped = Math.max(0.0f, Math.min(1.0f, ratio01));
        int segH = 3;
        int gap = 1;
        int innerTop = y + 2;
        int innerBot = y + h - 2;
        int innerH = Math.max(1, innerBot - innerTop);
        int fillTop = innerBot - Math.round(innerH * clamped);

        float wavePhase = (Util.getMeasuringTimeMs() / 1000.0f) * motion.spec().energyWaveSpeedHz();
        int segIndex = 0;

        for (int sy = innerBot - segH; sy >= innerTop; sy -= (segH + gap)) {
            if (sy + segH <= fillTop) {
                segIndex++;
                continue;
            }
            float norm = 1.0f - ((sy - innerTop) / (float) innerH);
            int baseColor = norm < 0.25f ? theme.energyLow()
                    : (norm < 0.78f ? theme.energyMid() : theme.energyHigh());

            // 流动光波微高亮
            float wave = 0.5f + 0.5f * (float) Math.sin((wavePhase * 6.283f) - segIndex * 0.7f);
            ctx.fill(x + 2, sy, x + w - 2, sy + segH, baseColor);
            if (wave > 0.75f && clamped > 0.02f) {
                ctx.fill(x + 2, sy, x + w - 2, sy + 1, UegTheme.withAlpha(0xFFFFFFFF, 0.45f));
            }
            segIndex++;
        }

        // 顶部液位游标线
        if (clamped > 0.01f) {
            int cursorY = Math.max(innerTop, Math.min(innerBot - 1, fillTop));
            ctx.fill(x + 1, cursorY, x + w - 1, cursorY + 1, theme.accentSecondary());
        }
    }

    /** 裂变堆芯分段式热量柱（低温青绿 -> 中温琥珀警告 -> 高温红警闪烁） */
    public static void drawSegmentedHeatBar(
            DrawContext ctx, int x, int y, int w, int h, float ratio01, UegTheme theme, UegMotion motion
    ) {
        float clamped = Math.max(0.0f, Math.min(1.0f, ratio01));
        int segH = 3;
        int gap = 1;
        int innerTop = y + 2;
        int innerBot = y + h - 2;
        int innerH = Math.max(1, innerBot - innerTop);
        int fillTop = innerBot - Math.round(innerH * clamped);

        for (int sy = innerBot - segH; sy >= innerTop; sy -= (segH + gap)) {
            if (sy + segH <= fillTop) {
                continue;
            }
            float norm = 1.0f - ((sy - innerTop) / (float) innerH);
            int baseColor = norm < 0.45f ? theme.statusOk()
                    : (norm < 0.72f ? theme.statusWarn() : theme.statusAlert());
            ctx.fill(x + 2, sy, x + w - 2, sy + segH, baseColor);
        }
        if (clamped > 0.01f) {
            int cursorY = Math.max(innerTop, Math.min(innerBot - 1, fillTop));
            int curCol = clamped >= 0.72f ? theme.statusAlert() : theme.accentSecondary();
            ctx.fill(x + 1, cursorY, x + w - 1, cursorY + 1, curCol);
        }
    }

    /** 工程蒸汽/流体柱（带液面正弦波纹与上升气泡粒子） */
    public static void drawFluidTank(
            DrawContext ctx, int x, int y, int w, int h, float ratio01, UegTheme theme, UegMotion motion
    ) {
        float clamped = Math.max(0.0f, Math.min(1.0f, ratio01));
        if (clamped <= 0.005f) {
            return;
        }
        int innerW = Math.max(1, w - 4);
        int innerH = Math.max(1, h - 4);
        int fillH = Math.max(2, Math.round(innerH * clamped));
        int baseBottom = y + h - 2;
        int surfaceY = baseBottom - fillH;

        ctx.fill(x + 2, surfaceY, x + w - 2, baseBottom, UegTheme.withAlpha(theme.fluidPrimary(), 0.78f));

        // 液面波纹
        float t = (Util.getMeasuringTimeMs() / 1000.0f) * motion.spec().fluidWaveSpeedHz() * 4.0f;
        for (int dx = 0; dx < innerW; dx++) {
            int dy = Math.round((float) Math.sin(t + dx * 0.65f));
            int py = Math.max(y + 2, Math.min(baseBottom - 1, surfaceY + dy));
            ctx.fill(x + 2 + dx, py, x + 3 + dx, py + 1, theme.fluidSecondary());
        }
    }

    /** 差异化工业工艺进度指示器（8 种形态，含多通道垂直流 vertical_flow） */
    public static void drawProgressIndicator(
            DrawContext ctx, int x, int y, int w, int h, float progress01, String style, UegTheme theme, UegMotion motion
    ) {
        float p = Math.max(0.0f, Math.min(1.0f, progress01));
        if ("vertical_flow".equals(style)) {
            int midX = x + w / 2;
            int innerH = Math.max(1, h - 2);
            int fillH = Math.round(innerH * p);
            if (fillH > 0) {
                ctx.fill(midX - 2, y + 1, midX + 2, y + 1 + fillH, theme.accentPrimary());
                int pulseY = y + 1 + Math.round(motion.pulsePhase() * Math.max(1, fillH - 1));
                ctx.fill(midX - 3, pulseY, midX + 3, Math.min(y + h - 1, pulseY + 1), theme.accentSecondary());
            }
            return;
        }
        int fillW = Math.round((w - 4) * p);
        int midY = y + h / 2;

        // 通用进度底条
        if (fillW > 0) {
            ctx.fill(x + 2, y + h - 4, x + 2 + fillW, y + h - 2, theme.accentPrimary());
        }

        switch (style) {
            case "crusher_jaws" -> {
                // 上下粉碎齿随进度高速啮合冲击
                float bite = p > 0 ? (0.5f + 0.5f * (float) Math.sin(motion.pulsePhase() * Math.PI * 4.0)) : 0.0f;
                int offset = Math.round(bite * 3.0f);
                for (int tx = x + 6; tx < x + w - 8; tx += 8) {
                    ctx.fill(tx, y + 2 + offset, tx + 4, y + 5 + offset, theme.accentPrimary());
                    ctx.fill(tx + 3, y + h - 6 - offset, tx + 7, y + h - 3 - offset, theme.accentSecondary());
                }
            }
            case "press_piston" -> {
                // 上下液压冲压板向中线合拢
                int stroke = Math.round(p * Math.max(1, (h / 2) - 4));
                ctx.fill(x + 4, y + 2, x + w - 4, y + 4 + stroke, theme.accentPrimary());
                ctx.fill(x + 4, y + h - 4 - stroke, x + w - 4, y + h - 2, theme.accentSecondary());
            }
            case "gear_mesh" -> {
                // 双相位旋转脉冲齿条
                int phase = motion.chevronStepIndex(6);
                for (int gx = x + 4 + (phase % 4); gx < x + w - 5; gx += 6) {
                    ctx.fill(gx, midY - 3, gx + 3, midY, theme.accentPrimary());
                    ctx.fill(gx + 2, midY + 1, gx + 5, midY + 3, theme.accentSecondary());
                }
            }
            case "coil_wind" -> {
                // 绕线线圈逐匝亮起（水平居中）
                int turns = Math.max(3, (w - 8) / 4);
                int activeTurns = Math.round(turns * p);
                int totalW = turns * 4 - 2;
                int startX = x + Math.max(3, (w - totalW) / 2);
                for (int i = 0; i < turns; i++) {
                    int cx = startX + i * 4;
                    int col = i < activeTurns ? theme.accentPrimary() : theme.borderDim();
                    ctx.fill(cx, y + 3, cx + 2, y + h - 4, col);
                }
            }
            case "furnace_heat" -> {
                // 电弧/热能分级辐射栏（水平居中）
                int bars = Math.max(4, (w - 6) / 5);
                int lit = Math.round(bars * p);
                int totalW = bars * 5 - 2;
                int startX = x + Math.max(3, (w - totalW) / 2);
                for (int i = 0; i < bars; i++) {
                    int bx = startX + i * 5;
                    int col = i < lit ? (i > bars * 0.7f ? theme.energyHigh() : theme.accentPrimary()) : theme.borderDim();
                    ctx.fill(bx, y + 3, bx + 3, y + h - 5, col);
                }
            }
            case "alloy_merge" -> {
                // 三路汇流能量束
                int pulseX = x + 2 + Math.round(motion.pulsePhase() * Math.max(1, w - 8));
                ctx.fill(x + 2, midY - 1, x + 2 + fillW, midY + 1, theme.accentPrimary());
                if (p > 0.01f) {
                    ctx.fill(pulseX, midY - 2, Math.min(x + w - 2, pulseX + 5), midY + 2, theme.accentSecondary());
                }
            }
            default -> {
                // chevron_arrow: 流浪地球斜切导流箭头逐段扫光（水平居中）
                int count = Math.max(1, (w - 6) / 6);
                int activeStep = motion.chevronStepIndex(count + 2);
                int totalW = count * 6 - 2;
                int startX = x + Math.max(3, (w - totalW) / 2);
                for (int i = 0; i < count; i++) {
                    int cx = startX + i * 6;
                    boolean filled = (i / (float) count) < p;
                    boolean pulse = (p > 0.01f && i == activeStep);
                    int col = pulse ? theme.accentSecondary()
                            : (filled ? theme.accentPrimary() : theme.borderDim());
                    ctx.fill(cx, midY - 3, cx + 2, midY - 1, col);
                    ctx.fill(cx + 2, midY - 1, cx + 4, midY + 1, col);
                    ctx.fill(cx, midY + 1, cx + 2, midY + 3, col);
                }
            }
        }
    }

    private static double sampleOscilloscope(int col, long cycle, String mode) {
        if ("wind".equals(mode)) {
            double phase = (cycle % 17L) * 0.9;
            return Math.sin(col * 0.16 + phase) * 0.55
                    + Math.sin(col * 0.37 - phase * 0.7) * 0.32
                    + Math.cos(col * 0.08 + phase * 1.3) * 0.13;
        }
        if ("mechanical".equals(mode)) {
            int p = Math.floorMod(col + (int) ((cycle * 2L) % 16L), 16);
            double u = p / 16.0;
            if (u < 0.25) return 0.82;
            if (u < 0.42) return -0.38;
            if (u < 0.55) return 0.18;
            return 0.0;
        }
        // electric: 真实 CRT / ECG 触发式电力谐波脉冲（基线 + 尖峰 + 负过冲 + 阻尼回稳）
        int p = Math.floorMod(col + (int) ((cycle * 3L) % 22L), 22);
        double u = p / 22.0;
        double gain = 0.86 + 0.14 * Math.sin(cycle * 1.7);
        double raw;
        if (u < 0.26 || u > 0.70) {
            raw = 0.0;
        } else if (u < 0.34) {
            raw = -0.24 * Math.sin(((u - 0.26) / 0.08) * Math.PI);
        } else if (u < 0.45) {
            raw = Math.sin(((u - 0.34) / 0.11) * Math.PI);
        } else if (u < 0.55) {
            raw = -0.62 * Math.sin(((u - 0.45) / 0.10) * Math.PI);
        } else {
            raw = 0.26 * Math.sin(((u - 0.55) / 0.15) * Math.PI);
        }
        return raw * gain;
    }

    /** 真实 CRT 示波器扫描波形（左→右荧光束扫描 + 静止余辉衰减 + 连续连线，绝非整条平动的"蛇"） */
    public static void drawWaveform(
            DrawContext ctx, int x, int y, int w, int h, float amplitude01, String mode, UegTheme theme
    ) {
        int innerW = w - 4;
        if (innerW <= 4) {
            return;
        }
        int midY = y + h / 2;
        int minY = y + 2;
        int maxY = y + h - 3;
        int maxAmp = Math.max(2, (h / 2) - 3);
        float amp = Math.max(0.08f, Math.min(1.0f, amplitude01)) * maxAmp;

        long nowMs = Util.getMeasuringTimeMs();
        long sweepPeriodMs = 1500L;
        long cycle = nowMs / sweepPeriodMs;
        int headDx = (int) (((nowMs % sweepPeriodMs) / (double) sweepPeriodMs) * innerW);
        headDx = Math.max(0, Math.min(innerW - 1, headDx));
        int gapW = Math.max(3, innerW / 10);
        int traceSpan = Math.max(1, innerW - gapW);

        boolean hasPrev = false;
        int prevY = midY;
        int headY = midY;

        for (int i = 0; i < innerW; i++) {
            int age = (headDx - i + innerW) % innerW;
            if (age >= traceSpan) {
                hasPrev = false;
                continue;
            }
            long colCycle = (i <= headDx) ? cycle : (cycle - 1L);
            double sample = sampleOscilloscope(i, colCycle, mode);
            int py = Math.max(minY, Math.min(maxY, midY - Math.round((float) (sample * amp))));
            if (i == headDx) {
                headY = py;
            }

            float decay = 1.0f - (age / (float) traceSpan);
            float alpha = 0.20f + 0.80f * decay * decay;
            int col = UegTheme.withAlpha(theme.accentPrimary(), alpha);

            int segTop = (hasPrev && i != headDx + 1) ? Math.min(prevY, py) : py;
            int segBot = (hasPrev && i != headDx + 1) ? Math.max(prevY, py) : py;
            ctx.fill(x + 2 + i, segTop, x + 3 + i, segBot + 1, col);

            prevY = py;
            hasPrev = true;
        }

        // 扫描荧光束前缘（微弱竖光幕 + 亮青/琥珀光晕 + 1px 白热磷光点）
        int hx = x + 2 + headDx;
        ctx.fill(hx, minY, hx + 1, maxY + 1, UegTheme.withAlpha(theme.accentSecondary(), 0.16f));
        ctx.fill(Math.max(x + 2, hx - 1), Math.max(minY, headY - 1),
                Math.min(x + w - 2, hx + 2), Math.min(maxY + 1, headY + 2),
                UegTheme.withAlpha(theme.accentSecondary(), 0.55f));
        ctx.fill(hx, headY, hx + 1, headY + 1, 0xFFFFFFFF);
    }

    /** MOSS / UEG 状态心跳灯 */
    public static void drawStatusBeacon(
            DrawContext ctx, int x, int y, int w, int h, UegMotion.MachineStatus status, UegTheme theme, UegMotion motion
    ) {
        int baseCol = switch (status) {
            case ACTIVE -> theme.accentPrimary();
            case FULL -> theme.statusOk();
            case WARNING -> theme.statusWarn();
            case ALERT -> theme.statusAlert();
            case IDLE -> theme.statusIdle();
        };
        float intensity = motion.beaconIntensity(status);
        ctx.fill(x + 2, y + 2, x + 7, y + h - 2, UegTheme.withAlpha(baseCol, intensity));
        ctx.fill(x + 3, y + 3, x + 5, y + 5, UegTheme.withAlpha(0xFFFFFFFF, intensity * 0.85f));
        // 右侧状态条
        ctx.fill(x + 9, y + 3, x + w - 2, y + h - 3, UegTheme.withAlpha(baseCol, 0.35f + 0.5f * intensity));
    }

    /** 悬停槽位/仪表十字准星锁定框 */
    public static void drawHoverReticle(DrawContext ctx, int x, int y, int w, int h, UegTheme theme) {
        drawCornerBrackets(ctx, x - 1, y - 1, w + 2, h + 2, 4, theme.accentSecondary());
        ctx.fill(x, y, x + w, y + h, UegTheme.withAlpha(theme.accentPrimary(), 0.14f));
    }

    /** 仅绘制槽位四角锁定括号（不覆盖 16x16 物品图标像素） */
    public static void drawSlotBrackets(DrawContext ctx, int x, int y, int w, int h, UegTheme theme) {
        drawCornerBrackets(ctx, x, y, w, h, 4, theme.accentSecondary());
    }

    /** 工业单行遥测读数（默认 0.75f 紧凑缩放并在超宽时自动适配，避免遮挡邻近组件） */
    public static void drawTelemetryText(
            DrawContext ctx, TextRenderer tr, String text, int x, int y, int w, String align, int color
    ) {
        if (text == null || text.isEmpty()) {
            return;
        }
        int rawW = tr.getWidth(text);
        float scale = 0.75f;
        if (w > 0 && rawW * scale > w) {
            scale = Math.max(0.5f, w / (float) rawW);
        }
        float scaledW = rawW * scale;
        float drawX = switch (align) {
            case "center" -> x + (w - scaledW) * 0.5f;
            case "right" -> x + w - scaledW;
            default -> (float) x;
        };
        ctx.getMatrices().push();
        ctx.getMatrices().translate(drawX, y + 0.5f, 0.0f);
        ctx.getMatrices().scale(scale, scale, 1.0f);
        ctx.drawText(tr, text, 0, 0, color, false);
        ctx.getMatrices().pop();
    }

    /** 鼠标命中区域检测（供能量柱、流体槽、进度器悬停提示卡片使用） */
    public static boolean isInside(int mouseX, int mouseY, int x, int y, int w, int h) {
        return mouseX >= x && mouseX < x + w && mouseY >= y && mouseY < y + h;
    }

    /** 流浪地球 / UEG 风格悬停遥测数据卡片（自动防越界翻转，位于 z = 400f） */
    public static void drawUegTooltip(
            DrawContext ctx, TextRenderer tr, int mouseX, int mouseY,
            int screenW, int screenH, UegTheme theme, List<Text> lines
    ) {
        if (lines == null || lines.isEmpty()) {
            return;
        }
        int maxTextW = 0;
        for (Text line : lines) {
            maxTextW = Math.max(maxTextW, tr.getWidth(line));
        }
        int padX = 7;
        int padY = 5;
        int lineH = 10;
        int boxW = maxTextW + padX * 2 + 3;
        int boxH = lines.size() * lineH + padY * 2 - 2;

        int bx = mouseX + 10;
        int by = mouseY - 12;
        if (bx + boxW > screenW - 4) {
            bx = Math.max(4, mouseX - boxW - 10);
        }
        if (by + boxH > screenH - 4) {
            by = Math.max(4, screenH - boxH - 4);
        }
        if (by < 4) {
            by = 4;
        }

        ctx.getMatrices().push();
        try {
            ctx.getMatrices().translate(0.0f, 0.0f, 400.0f);
            // 深钢半透明底板 + 边框 + 左侧主色竖条
            ctx.fill(bx, by, bx + boxW, by + boxH, UegTheme.withAlpha(theme.bgOuter(), 0.94f));
            ctx.fill(bx, by, bx + 2, by + boxH, theme.accentPrimary());
            ctx.fill(bx, by, bx + boxW, by + 1, theme.borderMid());
            ctx.fill(bx, by + boxH - 1, bx + boxW, by + boxH, theme.borderMid());
            ctx.fill(bx + boxW - 1, by, bx + boxW, by + boxH, theme.borderMid());
            drawCornerBrackets(ctx, bx, by, boxW, boxH, 3, theme.accentSecondary());

            for (int i = 0; i < lines.size(); i++) {
                int col = (i == 0) ? theme.accentSecondary() : theme.textPrimary();
                ctx.drawText(tr, lines.get(i), bx + padX + 2, by + padY + i * lineH, col, false);
            }
        } finally {
            ctx.getMatrices().pop();
        }
    }
}
"""


def generate_ueg_machine_screen_java() -> str:
    return """package com.annihilation.client.ui;

import net.minecraft.client.gui.DrawContext;
import net.minecraft.client.gui.screen.ingame.HandledScreen;
import net.minecraft.entity.player.PlayerInventory;
import net.minecraft.screen.ScreenHandler;
import net.minecraft.text.Text;
import net.minecraft.util.Identifier;
import net.minecraft.util.Util;

/**
 * 流浪地球 / UEG 风格机器界面通用基类（Minecraft 1.21.1 Fabric）。
 *
 * 自动处理：
 * - 256×256 程序化底图绘制
 * - UEG 全息扫描遮罩开机自检动效（绝不使用 GL Scissor，避免污染世界渲染视口且同步覆盖槽位物品）
 * - 环境低透明扫描线、角标锁定高光与悬停槽位准星
 * - 子类只需覆写 renderUegWidgets() 即可接入所有动态仪表与工艺动画
 */
public abstract class UegMachineScreen<T extends ScreenHandler> extends HandledScreen<T> {

    /** 统一 UEG 遥测数据源接口（所有机器 Screen 共享，支持单路、7 路并行、能量、流体与燃烧遥测） */
    public interface TelemetrySource {
        float progress();
        default float secondaryProgress() { return 0.0f; }
        default float laneProgress(int lane) {
            if (lane == 0) return progress();
            if (lane == 1) return secondaryProgress();
            return 0.0f;
        }
        default float energyRatio() { return 0.0f; }
        default float fluidRatio() { return 0.0f; }
        default float burnRatio() { return 0.0f; }
        default long energyNow() { return 0L; }
        default long energyMax() { return 0L; }
        default int fluidMb() { return 0; }
        default int powerRate() { return 0; }
        default int altitudeY() { return 64; }
        default UegMotion.MachineStatus status() {
            if (progress() > 0.0f || secondaryProgress() > 0.0f || burnRatio() > 0.0f || powerRate() > 0) {
                return UegMotion.MachineStatus.ACTIVE;
            }
            for (int i = 2; i < 7; i++) {
                if (laneProgress(i) > 0.0f) {
                    return UegMotion.MachineStatus.ACTIVE;
                }
            }
            return UegMotion.MachineStatus.IDLE;
        }
        default String format(String template) {
            if (template == null) {
                return "";
            }
            return template
                    .replace("{progress_pct}", String.valueOf(Math.round(progress() * 100)))
                    .replace("{progress_2_pct}", String.valueOf(Math.round(secondaryProgress() * 100)))
                    .replace("{energy_pct}", String.valueOf(Math.round(energyRatio() * 100)))
                    .replace("{energy_now}", String.valueOf(energyNow()))
                    .replace("{energy_max}", String.valueOf(energyMax()))
                    .replace("{fluid_mb}", String.valueOf(fluidMb()))
                    .replace("{burn_pct}", String.valueOf(Math.round(burnRatio() * 100)))
                    .replace("{power_rate}", String.valueOf(powerRate()))
                    .replace("{altitude_y}", String.valueOf(altitudeY()));
        }
    }

    protected final Identifier backgroundTexture;
    protected final UegTheme theme;
    protected final UegMotion motion;
    private boolean bootedOnce = false;
    private long frameNowMs;

    protected UegMachineScreen(
            T handler,
            PlayerInventory inventory,
            Text title,
            Identifier backgroundTexture,
            int width,
            int height,
            UegTheme theme,
            UegMotion.Spec motionSpec
    ) {
        super(handler, inventory, title);
        this.backgroundTexture = backgroundTexture;
        this.backgroundWidth = width;
        this.backgroundHeight = height;
        this.theme = theme;
        this.motion = new UegMotion(motionSpec);
    }

    @Override
    protected void init() {
        super.init();
        if (!this.bootedOnce) {
            this.motion.triggerBoot();
            this.bootedOnce = true;
        }
        // UEG 顶栏由程序化底图与遥测组件绘制，隐藏原版左上/背包灰字避免重叠
        this.titleX = -10000;
        this.playerInventoryTitleX = -10000;
    }

    @Override
    protected void drawBackground(DrawContext context, float delta, int mouseX, int mouseY) {
        int left = this.x;
        int top = this.y;

        context.drawTexture(this.backgroundTexture, left, top, 0, 0, this.backgroundWidth, this.backgroundHeight);
        renderUegWidgets(context, left, top, mouseX, mouseY, delta);
        renderAmbientScanline(context, left, top, this.frameNowMs);
    }

    private void renderBootOverlay(DrawContext context, int left, int top, long nowMs) {
        boolean booting = this.motion.isBooting(nowMs);
        float boot = this.motion.bootProgress(nowMs);
        float flash = this.motion.lockFlashAlpha(nowMs);

        if (!booting && flash <= 0.01f) {
            return;
        }

        context.getMatrices().push();
        try {
            // z = 320f：覆盖 3D 槽位物品与数量文字，但位于原版 Tooltip（z = 400）之下
            context.getMatrices().translate(0.0f, 0.0f, 320.0f);

            if (booting) {
                switch (this.motion.spec().bootMode()) {
                    case SCAN_REVEAL -> {
                        int beamY = top + Math.round(this.backgroundHeight * boot);
                        int shutterTop = Math.max(top + 2, Math.min(top + this.backgroundHeight - 2, beamY));
                        if (shutterTop < top + this.backgroundHeight - 2) {
                            context.fill(
                                    left + 2, shutterTop,
                                    left + this.backgroundWidth - 2, top + this.backgroundHeight - 2,
                                    UegTheme.withAlpha(this.theme.bgOuter(), 0.92f)
                            );
                        }
                        int glowTop = Math.max(top + 2, beamY - 5);
                        if (beamY > glowTop) {
                            context.fill(
                                    left + 4, glowTop,
                                    left + this.backgroundWidth - 4, beamY,
                                    UegTheme.withAlpha(this.theme.accentPrimary(), 0.25f)
                            );
                        }
                        context.fill(
                                left + 4, Math.max(top + 2, beamY - 1),
                                left + this.backgroundWidth - 4, Math.min(top + this.backgroundHeight - 2, beamY + 1),
                                this.theme.accentSecondary()
                        );
                    }
                    case CENTER_EXPAND -> {
                        int midY = top + this.backgroundHeight / 2;
                        int halfH = Math.max(2, Math.round((this.backgroundHeight / 2.0f) * boot));
                        int topEdge = Math.max(top + 2, midY - halfH);
                        int botEdge = Math.min(top + this.backgroundHeight - 2, midY + halfH);
                        int shutterCol = UegTheme.withAlpha(this.theme.bgOuter(), 0.92f);

                        if (topEdge > top + 2) {
                            context.fill(left + 2, top + 2, left + this.backgroundWidth - 2, topEdge, shutterCol);
                            context.fill(left + 4, topEdge, left + this.backgroundWidth - 4, Math.min(botEdge, topEdge + 1), this.theme.accentSecondary());
                        }
                        if (botEdge < top + this.backgroundHeight - 2) {
                            context.fill(left + 2, botEdge, left + this.backgroundWidth - 2, top + this.backgroundHeight - 2, shutterCol);
                            context.fill(left + 4, Math.max(topEdge, botEdge - 1), left + this.backgroundWidth - 4, botEdge, this.theme.accentSecondary());
                        }
                    }
                    case TELEMETRY_LOCK -> {
                        float veilAlpha = Math.max(0.0f, (1.0f - boot) * 0.55f);
                        if (veilAlpha > 0.01f) {
                            context.fill(
                                    left + 2, top + 2,
                                    left + this.backgroundWidth - 2, top + this.backgroundHeight - 2,
                                    UegTheme.withAlpha(this.theme.bgOuter(), veilAlpha)
                            );
                        }
                        int pad = Math.round((1.0f - boot) * 12.0f);
                        UegPrimitives.drawCornerBrackets(
                                context, left - pad, top - pad,
                                this.backgroundWidth + pad * 2, this.backgroundHeight + pad * 2,
                                10, this.theme.accentSecondary()
                        );
                    }
                    case NONE -> {
                    }
                }
            }

            if (flash > 0.01f) {
                UegPrimitives.drawCornerBrackets(
                        context, left, top, this.backgroundWidth, this.backgroundHeight,
                        8, UegTheme.withAlpha(this.theme.accentSecondary(), flash)
                );
            }
        } finally {
            context.getMatrices().pop();
        }
    }

    private void renderAmbientScanline(DrawContext context, int left, int top, long nowMs) {
        int bandTop = top + 22;
        int bandHeight = Math.max(1, this.backgroundHeight - 30);
        int scanY = this.motion.scanlineOffsetY(bandHeight, nowMs);
        if (scanY >= 0) {
            int col = UegTheme.withAlpha(this.theme.accentPrimary(), this.motion.spec().scanlineAlpha());
            int py = bandTop + scanY;
            context.fill(left + 6, py, left + this.backgroundWidth - 6, py + 1, col);
        }
    }

    /** 子类覆写此方法绘制本机器的能量柱、工艺进度、波形与动态遥测读数 */
    protected abstract void renderUegWidgets(
            DrawContext context, int left, int top, int mouseX, int mouseY, float delta
    );

    /** 子类可覆写此方法绘制仪表悬停时的 UEG 科技遥测卡片（默认空实现，不与物品 Tooltip 冲突） */
    protected void renderUegTooltips(DrawContext context, int left, int top, int mouseX, int mouseY) {
    }

    @Override
    public void render(DrawContext context, int mouseX, int mouseY, float delta) {
        long nowMs = Util.getMeasuringTimeMs();
        this.frameNowMs = nowMs;
        super.render(context, mouseX, mouseY, delta);

        boolean booting = this.motion.isBooting(nowMs);
        if (!booting && this.motion.spec().hoverReticleEnabled() && this.focusedSlot != null) {
            context.getMatrices().push();
            try {
                context.getMatrices().translate(0.0f, 0.0f, 300.0f);
                UegPrimitives.drawSlotBrackets(
                        context,
                        this.x + this.focusedSlot.x - 1,
                        this.y + this.focusedSlot.y - 1,
                        18,
                        18,
                        this.theme
                );
            } finally {
                context.getMatrices().pop();
            }
        }

        renderBootOverlay(context, this.x, this.y, nowMs);

        if (!booting) {
            drawMouseoverTooltip(context, mouseX, mouseY);
            if (this.focusedSlot == null && this.handler.getCursorStack().isEmpty()) {
                renderUegTooltips(context, this.x, this.y, mouseX, mouseY);
            }
        }
    }
}
"""


def generate_machine_ui_spec_java(blueprint: Dict[str, Any]) -> str:
    meta = blueprint["meta"]
    mid = meta["id"]
    pascal = to_pascal_case(mid)
    theme_id = meta.get("theme", "e1_industrial").upper()
    w = int(meta.get("width", 210))
    h = int(meta.get("height", 184))
    motion = merge_motion(blueprint.get("motion"))
    b = motion["boot"]
    a = motion["ambient"]
    f = motion["flow"]
    bc = motion["beacon"]
    hv = motion["hover"]

    boot_enum = str(b["mode"]).upper()

    slot_lines: List[str] = []
    inv_x, inv_y = 25, 105
    for wg in blueprint.get("widgets", []):
        if wg.get("type") == "slot":
            sid = str(wg.get("id", "slot")).upper()
            idx = int(wg.get("slot_index", 0))
            # MC Slot item sits 1px inside the 18x18 slot frame
            sx = int(wg["x"]) + 1
            sy = int(wg["y"]) + 1
            slot_lines.append(f"    public static final int {sid}_INDEX = {idx};")
            slot_lines.append(f"    public static final int {sid}_X = {sx};")
            slot_lines.append(f"    public static final int {sid}_Y = {sy};")
        elif wg.get("type") == "player_inventory":
            inv_x = int(wg["x"]) + 1
            inv_y = int(wg["y"]) + 1

    slots_block = "\n".join(slot_lines) if slot_lines else "    // 无机器物品槽位（纯发电/遥测型设备）"

    return f"""package com.annihilation.client.ui.machines;

import com.annihilation.Annihilation;
import com.annihilation.client.ui.UegMotion;
import com.annihilation.client.ui.UegTheme;
import net.minecraft.util.Identifier;

/**
 * 自动生成自 tools/ui-workbench/blueprints/{mid}.json。
 * {meta.get('name_zh', mid)} ({meta.get('code', mid.upper())}) — 坐标与动效语言常量。
 *
 * ScreenHandler 中可直接引用 SLOT_*_X / SLOT_*_Y 与 PLAYER_INV_X / Y，确保与贴图零像素错位。
 */
public final class {pascal}UiSpec {{

    public static final String MACHINE_ID = "{mid}";
    public static final int WIDTH = {w};
    public static final int HEIGHT = {h};
    public static final Identifier TEXTURE = Identifier.of(Annihilation.MOD_ID, "textures/gui/machines/{mid}.png");
    public static final UegTheme THEME = UegTheme.{theme_id};

    // 机器物品槽位坐标（已按 MC 16x16 物品居中偏移 +1px）
{slots_block}

    // 玩家背包与快捷栏坐标
    public static final int PLAYER_INV_X = {inv_x};
    public static final int PLAYER_INV_Y = {inv_y};
    public static final int PLAYER_HOTBAR_Y = {inv_y + 58};

    // UEG Motion Language 动效规范
    public static final UegMotion.Spec MOTION = new UegMotion.Spec(
            UegMotion.BootMode.{boot_enum},
            {int(b['duration_ms'])},
            "{b['easing']}",
            {str(bool(b['bracket_lock_flash'])).lower()},
            {str(bool(a['scanline_enabled'])).lower()},
            {float(a['scanline_speed_px_s'])}f,
            {float(a['scanline_alpha'])}f,
            {int(f['pulse_period_ms'])},
            {int(f['chevron_step_ms'])},
            {float(f['energy_wave_speed'])}f,
            {float(f['fluid_wave_speed'])}f,
            {int(bc['idle_period_ms'])},
            {int(bc['active_period_ms'])},
            {int(bc['alert_period_ms'])},
            {str(bool(hv['reticle_enabled'])).lower()}
    );

    private {pascal}UiSpec() {{
    }}
}}
"""


def generate_machine_screen_java(blueprint: Dict[str, Any]) -> str:
    meta = blueprint["meta"]
    mid = meta["id"]
    pascal = to_pascal_case(mid)

    render_stmts: List[str] = []
    for wg in blueprint.get("widgets", []):
        wt = wg.get("type")
        x = int(wg.get("x", 0))
        y = int(wg.get("y", 0))
        w = int(wg.get("w", 18))
        h = int(wg.get("h", 18))
        bind = str(wg.get("bind", "progress"))

        if wt == "energy_bar":
            render_stmts.append(
                f'        UegPrimitives.drawSegmentedEnergyBar(context, left + {x}, top + {y}, {w}, {h}, data.energyRatio(), this.theme, this.motion);'
            )
        elif wt == "fluid_tank":
            render_stmts.append(
                f'        UegPrimitives.drawFluidTank(context, left + {x}, top + {y}, {w}, {h}, data.fluidRatio(), this.theme, this.motion);'
            )
        elif wt == "progress":
            style = str(wg.get("style", "chevron_arrow"))
            if bind.startswith("lane_"):
                lane_num = int(bind.split("_", 1)[1])
                expr = f"data.laneProgress({lane_num})"
            else:
                expr = {
                    "progress_2": "data.secondaryProgress()",
                    "burn": "data.burnRatio()",
                    "fluid": "data.fluidRatio()",
                }.get(bind, "data.progress()")
            render_stmts.append(
                f'        UegPrimitives.drawProgressIndicator(context, left + {x}, top + {y}, {w}, {h}, {expr}, "{style}", this.theme, this.motion);'
            )
        elif wt == "waveform":
            mode = str(wg.get("mode", "electric"))
            expr = {
                "burn": "data.burnRatio()",
                "fluid": "data.fluidRatio()",
                "altitude_y": "data.progress()",
            }.get(bind, "data.progress()")
            render_stmts.append(
                f'        UegPrimitives.drawWaveform(context, left + {x}, top + {y}, {w}, {h}, {expr}, "{mode}", this.theme);'
            )
        elif wt == "status_beacon":
            render_stmts.append(
                f'        UegPrimitives.drawStatusBeacon(context, left + {x}, top + {y}, {w}, {h}, data.status(), this.theme, this.motion);'
            )
        elif wt == "telemetry_text":
            fmt = str(wg.get("format", "")).replace('"', '\\"')
            align = str(wg.get("align", "left"))
            tone = str(wg.get("tone", "primary"))
            col_expr = {
                "accent": "this.theme.accentPrimary()",
                "muted": "this.theme.textSecondary()",
                "warn": "this.theme.statusWarn()",
            }.get(tone, "this.theme.textPrimary()")
            render_stmts.append(
                f'        UegPrimitives.drawTelemetryText(context, this.textRenderer, data.format("{fmt}"), left + {x}, top + {y}, {w}, "{align}", {col_expr});'
            )

    tooltip_stmts: List[str] = []
    for wg in blueprint.get("widgets", []):
        wt = wg.get("type")
        x = int(wg.get("x", 0))
        y = int(wg.get("y", 0))
        w = int(wg.get("w", 18))
        h = int(wg.get("h", 18))
        bind = str(wg.get("bind", "progress"))

        if wt == "energy_bar":
            tooltip_stmts.append(
                f'        if (UegPrimitives.isInside(mouseX, mouseY, left + {x}, top + {y}, {w}, {h})) {{\n'
                f'            UegPrimitives.drawUegTooltip(context, this.textRenderer, mouseX, mouseY, this.width, this.height, this.theme, List.of(\n'
                f'                    Text.literal("POWER CORE // 储能监控"),\n'
                f'                    Text.literal(data.format("{{energy_now}} / {{energy_max}} E ({{energy_pct}}%)")),\n'
                f'                    Text.literal(data.format("RATE: {{power_rate}} E/t"))\n'
                f'            ));\n'
                f'            return;\n'
                f'        }}'
            )
        elif wt == "fluid_tank":
            tooltip_stmts.append(
                f'        if (UegPrimitives.isInside(mouseX, mouseY, left + {x}, top + {y}, {w}, {h})) {{\n'
                f'            UegPrimitives.drawUegTooltip(context, this.textRenderer, mouseX, mouseY, this.width, this.height, this.theme, List.of(\n'
                f'                    Text.literal("FLUID TANK // 流体储罐"),\n'
                f'                    Text.literal(data.format("{{fluid_mb}} mB"))\n'
                f'            ));\n'
                f'            return;\n'
                f'        }}'
            )
        elif wt == "progress":
            if bind.startswith("lane_"):
                lane_num = int(bind.split("_", 1)[1])
                title_lbl = f"LANE #{lane_num + 1} // 通道 {lane_num + 1}"
                pct_line = f'Text.literal("PROGRESS: " + Math.round(data.laneProgress({lane_num}) * 100) + "%")'
            else:
                pct_token = "{progress_2_pct}" if bind == "progress_2" else ("{burn_pct}" if bind == "burn" else "{progress_pct}")
                title_lbl = "CHANNEL B // 通道 B" if bind == "progress_2" else ("COMBUSTION // 燃烧进度" if bind == "burn" else "PROCESS // 工艺进度")
                pct_line = f'Text.literal(data.format("PROGRESS: {pct_token}%"))'
            tooltip_stmts.append(
                f'        if (UegPrimitives.isInside(mouseX, mouseY, left + {x}, top + {y}, {w}, {h})) {{\n'
                f'            UegPrimitives.drawUegTooltip(context, this.textRenderer, mouseX, mouseY, this.width, this.height, this.theme, List.of(\n'
                f'                    Text.literal("{title_lbl}"),\n'
                f'                    {pct_line}\n'
                f'            ));\n'
                f'            return;\n'
                f'        }}'
            )
        elif wt == "waveform" and str(wg.get("mode", "")) == "wind":
            tooltip_stmts.append(
                f'        if (UegPrimitives.isInside(mouseX, mouseY, left + {x}, top + {y}, {w}, {h})) {{\n'
                f'            UegPrimitives.drawUegTooltip(context, this.textRenderer, mouseX, mouseY, this.width, this.height, this.theme, List.of(\n'
                f'                    Text.literal("AERO TURBINE // 风力气动波形"),\n'
                f'                    Text.literal(data.format("ALTITUDE Y={{altitude_y}} · +{{power_rate}} E/t"))\n'
                f'            ));\n'
                f'            return;\n'
                f'        }}'
            )
        elif wt == "status_beacon":
            tooltip_stmts.append(
                f'        if (UegPrimitives.isInside(mouseX, mouseY, left + {x}, top + {y}, {w}, {h})) {{\n'
                f'            UegPrimitives.drawUegTooltip(context, this.textRenderer, mouseX, mouseY, this.width, this.height, this.theme, List.of(\n'
                f'                    Text.literal("UEG STATUS // 终端状态"),\n'
                f'                    Text.literal("STATE: " + data.status().name())\n'
                f'            ));\n'
                f'            return;\n'
                f'        }}'
            )

    body = "\n".join(render_stmts) if render_stmts else "        // 无动态遥测组件"
    tooltip_body = "\n".join(tooltip_stmts) if tooltip_stmts else "        // 无可悬停遥测仪表"

    return f"""package com.annihilation.client.ui.machines;

import com.annihilation.client.ui.UegMachineScreen;
import com.annihilation.client.ui.UegMotion;
import com.annihilation.client.ui.UegPrimitives;
import net.minecraft.client.gui.DrawContext;
import net.minecraft.entity.player.PlayerInventory;
import net.minecraft.screen.ScreenHandler;
import net.minecraft.text.Text;

import java.util.List;

/**
 * 自动生成自 tools/ui-workbench/blueprints/{mid}.json。
 * {meta.get('name_zh', mid)} ({meta.get('code', mid.upper())}) — 流浪地球风格 Screen 实现模板。
 *
 * 接入方式：让目标 ScreenHandler 实现 TelemetrySource，或构造时传入 lambda 适配器。
 */
public class {pascal}UegScreen<T extends ScreenHandler> extends UegMachineScreen<T> {{

    public interface TelemetrySource extends UegMachineScreen.TelemetrySource {{
    }}

    private final UegMachineScreen.TelemetrySource data;

    public {pascal}UegScreen(T handler, PlayerInventory inventory, Text title, UegMachineScreen.TelemetrySource data) {{
        super(
                handler,
                inventory,
                title,
                {pascal}UiSpec.TEXTURE,
                {pascal}UiSpec.WIDTH,
                {pascal}UiSpec.HEIGHT,
                {pascal}UiSpec.THEME,
                {pascal}UiSpec.MOTION
        );
        this.data = data;
    }}

    @Override
    protected void renderUegWidgets(DrawContext context, int left, int top, int mouseX, int mouseY, float delta) {{
{body}
    }}

    @Override
    protected void renderUegTooltips(DrawContext context, int left, int top, int mouseX, int mouseY) {{
{tooltip_body}
    }}
}}
"""


def generate_ueg_button_widget_java() -> str:
    return """package com.annihilation.client.ui;

import net.minecraft.client.MinecraftClient;
import net.minecraft.client.font.TextRenderer;
import net.minecraft.client.gui.DrawContext;
import net.minecraft.client.gui.screen.narration.NarrationMessageBuilder;
import net.minecraft.client.gui.widget.PressableWidget;
import net.minecraft.text.Text;

/**
 * 流浪地球 / UEG 硬科幻战术开关按钮（Minecraft 1.21.1 Fabric）。
 *
 * 彻底替代突兀的原版石灰色 ButtonWidget：
 * - 深钢凹陷面板 + 警示/正常双态边线 + 四角 L 型准星括号
 * - 左侧状态 LED 灯珠 + 悬停微辉光 + 0.75f 自动缩窄精密居中字体
 */
public class UegButtonWidget extends PressableWidget {

    public enum Style {
        PRIMARY,
        DANGER,
        SAFE
    }

    private final UegTheme theme;
    private final Runnable onPressAction;
    private Style style;

    public UegButtonWidget(
            int x,
            int y,
            int width,
            int height,
            Text message,
            UegTheme theme,
            Style style,
            Runnable onPressAction
    ) {
        super(x, y, width, height, message);
        this.theme = theme;
        this.style = style;
        this.onPressAction = onPressAction;
    }

    public void setStyle(Style style) {
        this.style = style;
    }

    @Override
    public void onPress() {
        if (this.onPressAction != null) {
            this.onPressAction.run();
        }
    }

    @Override
    protected void renderWidget(DrawContext context, int mouseX, int mouseY, float delta) {
        int x = getX();
        int y = getY();
        int w = getWidth();
        int h = getHeight();
        boolean hovered = isHovered();

        int accent = switch (this.style) {
            case DANGER -> this.theme.statusAlert();
            case SAFE -> this.theme.statusOk();
            case PRIMARY -> this.theme.accentPrimary();
        };

        // 深钢凹陷底板 + 悬停柔和染色层
        int bg = hovered
                ? UegTheme.withAlpha(this.theme.bgPanel(), 0.98f)
                : UegTheme.withAlpha(this.theme.bgOuter(), 0.96f);
        context.fill(x, y, x + w, y + h, bg);
        context.fill(x + 1, y + 1, x + w - 1, y + h - 1,
                UegTheme.withAlpha(accent, hovered ? 0.22f : 0.10f));

        // 1px 外框 + 四角亮色定位括号
        int borderCol = hovered ? accent : UegTheme.withAlpha(accent, 0.72f);
        context.fill(x, y, x + w, y + 1, borderCol);
        context.fill(x, y + h - 1, x + w, y + h, borderCol);
        context.fill(x, y, x + 1, y + h, borderCol);
        context.fill(x + w - 1, y, x + w, y + h, borderCol);
        UegPrimitives.drawCornerBrackets(context, x, y, w, h, 3, hovered ? 0xFFFFFFFF : accent);

        // 左侧战术指示 LED 灯珠
        int ledX = x + 5;
        int ledY = y + Math.max(3, (h - 6) / 2);
        context.fill(ledX, ledY, ledX + 3, ledY + 6, accent);
        context.fill(ledX + 1, ledY + 1, ledX + 2, ledY + 3, 0xCCFFFFFF);

        // 右侧装饰微刻度
        context.fill(x + w - 6, y + 4, x + w - 4, y + h - 4, UegTheme.withAlpha(accent, 0.45f));

        // 居中紧凑工业字体（自动缩窄防溢出）
        TextRenderer tr = MinecraftClient.getInstance().textRenderer;
        String label = getMessage().getString();
        int textAreaX = x + 11;
        int textAreaW = Math.max(10, w - 20);
        int textY = y + Math.max(2, Math.round((h - 6.0f) * 0.5f));
        int textCol = hovered ? 0xFFFFFFFF : this.theme.textPrimary();
        UegPrimitives.drawTelemetryText(context, tr, label, textAreaX, textY, textAreaW, "center", textCol);
    }

    @Override
    protected void appendClickableNarrations(NarrationMessageBuilder builder) {
        appendDefaultNarrations(builder);
    }
}
"""


def write_runtime_library(java_out_root: Path) -> List[Path]:
    ui_pkg = java_out_root / "com" / "annihilation" / "client" / "ui"
    ui_pkg.mkdir(parents=True, exist_ok=True)
    files = {
        "UegTheme.java": generate_ueg_theme_java(),
        "UegMotion.java": generate_ueg_motion_java(),
        "UegPrimitives.java": generate_ueg_primitives_java(),
        "UegButtonWidget.java": generate_ueg_button_widget_java(),
        "UegMachineScreen.java": generate_ueg_machine_screen_java(),
    }
    written: List[Path] = []
    for name, content in files.items():
        p = ui_pkg / name
        p.write_text(content, encoding="utf-8")
        written.append(p)
    return written


def write_machine_java(blueprint: Dict[str, Any], java_out_root: Path) -> Dict[str, str]:
    machines_pkg = java_out_root / "com" / "annihilation" / "client" / "ui" / "machines"
    machines_pkg.mkdir(parents=True, exist_ok=True)
    pascal = to_pascal_case(blueprint["meta"]["id"])

    spec_path = machines_pkg / f"{pascal}UiSpec.java"
    screen_path = machines_pkg / f"{pascal}UegScreen.java"

    spec_path.write_text(generate_machine_ui_spec_java(blueprint), encoding="utf-8")
    screen_path.write_text(generate_machine_screen_java(blueprint), encoding="utf-8")

    return {
        "spec_java": str(spec_path),
        "screen_java": str(screen_path),
    }
