package com.annihilation.client.ui;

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

    /** 实时速率遥测示波器历史缓冲（按位置+模式记录真实采样点，待机归零直线，运行真实反映输出/消耗负载） */
    private static final java.util.Map<Long, float[]> TELEMETRY_HISTORY = new java.util.HashMap<>();
    private static final java.util.Map<Long, Long> TELEMETRY_LAST_MS = new java.util.HashMap<>();

    /**
     * 真实工业速率示波器（取代纯装饰正弦波）：
     * - 待机（value01 <= 0.005）时显示平直暗线基线与 "IDLE 0%"，不伪造跳动波形；
     * - 运行时按每 120ms 采样一次真实实时比率（发电输出率 / 耗电加工率 / 冷却流速），绘制滚屏阶梯面积图与实时百分比读数。
     */
    public static void drawWaveform(
            DrawContext ctx, int x, int y, int w, int h, float value01, String mode, UegTheme theme
    ) {
        int innerW = w - 4;
        int innerH = h - 4;
        if (innerW <= 6 || innerH <= 4) {
            return;
        }
        float clamped = Math.max(0.0f, Math.min(1.0f, value01));
        int baseBottom = y + h - 2;
        int topLimit = y + 2;

        // 50% 中位参考虚线 + 底部零基准线
        int midLine = y + h / 2;
        for (int gx = x + 2; gx < x + w - 2; gx += 4) {
            ctx.fill(gx, midLine, Math.min(x + w - 2, gx + 2), midLine + 1, UegTheme.withAlpha(theme.borderDim(), 0.45f));
        }
        ctx.fill(x + 2, baseBottom - 1, x + w - 2, baseBottom, UegTheme.withAlpha(theme.borderMid(), 0.65f));

        // 采样真实滚动历史缓冲（最多 48 槽）
        int samples = Math.min(48, Math.max(12, innerW / 2));
        long key = (((long) x & 0xFFFFL) << 32) | (((long) y & 0xFFFFL) << 16) | (mode != null ? (mode.hashCode() & 0xFFFFL) : 0L);
        float[] hist = TELEMETRY_HISTORY.computeIfAbsent(key, k -> new float[samples]);
        if (hist.length != samples) {
            hist = new float[samples];
            TELEMETRY_HISTORY.put(key, hist);
        }
        long nowMs = Util.getMeasuringTimeMs();
        long prevMs = TELEMETRY_LAST_MS.getOrDefault(key, 0L);
        if (nowMs - prevMs >= 120L) {
            System.arraycopy(hist, 1, hist, 0, hist.length - 1);
            hist[hist.length - 1] = clamped;
            TELEMETRY_LAST_MS.put(key, nowMs);
        }

        // 检查是否全零待机
        boolean anyActive = clamped > 0.005f;
        if (!anyActive) {
            for (float v : hist) {
                if (v > 0.005f) {
                    anyActive = true;
                    break;
                }
            }
        }

        if (!anyActive) {
            // 待机态：清晰零位平线 + 右侧极简 0% 读数
            ctx.fill(x + 2, baseBottom - 1, x + w - 2, baseBottom, UegTheme.withAlpha(theme.statusIdle(), 0.85f));
            var tr = net.minecraft.client.MinecraftClient.getInstance().textRenderer;
            if (tr != null && w >= 36) {
                drawTelemetryText(ctx, tr, "IDLE 0%", x + 3, y + 3, w - 6, "right", theme.textSecondary());
            }
            return;
        }

        // 绘制真实滚动面积与阶梯速率曲线
        int fillCol = UegTheme.withAlpha(theme.accentPrimary(), 0.24f);
        int lineCol = theme.accentPrimary();
        int peakCol = theme.accentSecondary();
        int prevPy = baseBottom - 1;
        for (int i = 0; i < innerW; i++) {
            int idx = Math.min(hist.length - 1, (i * hist.length) / innerW);
            float v = hist[idx];
            int barH = Math.round(v * (innerH - 2));
            int py = Math.max(topLimit, Math.min(baseBottom - 1, baseBottom - 1 - barH));
            int px = x + 2 + i;
            if (barH > 0) {
                ctx.fill(px, py, px + 1, baseBottom - 1, fillCol);
            }
            int segTop = (i > 0) ? Math.min(prevPy, py) : py;
            int segBot = (i > 0) ? Math.max(prevPy, py) : py;
            ctx.fill(px, segTop, px + 1, segBot + 1, i >= innerW - 3 ? peakCol : lineCol);
            prevPy = py;
        }

        // 右上角实时负载百分比读数
        var tr = net.minecraft.client.MinecraftClient.getInstance().textRenderer;
        if (tr != null && w >= 36) {
            String prefix = "electric".equals(mode) ? "PWR " : ("wind".equals(mode) ? "FLOW " : "RATE ");
            drawTelemetryText(ctx, tr, prefix + Math.round(clamped * 100) + "%",
                    x + 3, y + 3, w - 6, "right", theme.accentSecondary());
        }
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
