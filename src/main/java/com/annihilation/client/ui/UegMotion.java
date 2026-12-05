package com.annihilation.client.ui;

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
