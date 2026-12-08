package com.annihilation.aether.client;

import com.annihilation.aether.core.ElementType;
import com.annihilation.aether.network.ElementVisualPayload;
import it.unimi.dsi.fastutil.ints.Int2ObjectOpenHashMap;
import net.fabricmc.fabric.api.client.rendering.v1.HudRenderCallback;
import net.fabricmc.fabric.api.client.rendering.v1.WorldRenderContext;
import net.fabricmc.fabric.api.client.rendering.v1.WorldRenderEvents;
import net.minecraft.client.MinecraftClient;
import net.minecraft.client.font.TextRenderer;
import net.minecraft.client.gui.DrawContext;
import net.minecraft.client.render.Camera;
import net.minecraft.client.render.RenderTickCounter;
import net.minecraft.client.world.ClientWorld;
import net.minecraft.entity.Entity;
import net.minecraft.text.Text;
import net.minecraft.util.Util;
import net.minecraft.util.math.MathHelper;
import net.minecraft.util.math.Vec3d;
import org.joml.Matrix4f;
import org.joml.Vector4f;

import java.util.Iterator;
import java.util.concurrent.CopyOnWriteArrayList;

/**
 * 原神风格 3D→2D 屏幕空间投影头顶元素 UI 与反应伤害飘字（v5.6）：
 * - 在 WorldRenderEvents.END 捕获每帧相机位置与 ViewProjection 矩阵；
 * - 在 HudRenderCallback 2D 屏幕空间直接绘制锐利元素徽章、真实彩色倒计时条与四向黑描边反应大字；
 * - 彻底免疫雨幕、雾气、玻璃半透明通道与巨型实体碰撞箱遮挡，永远 100% 鲜艳高亮不发灰！
 */
public final class ElementOverheadRenderer {

    private record ActiveMark(ElementType element, long startMs, long durationMs) {
    }

    private record FloatingPopup(double x, double y, double z, String text, int color, long spawnMs) {
    }

    private static final long POPUP_LIFETIME_MS = 1500L;
    private static final Int2ObjectOpenHashMap<ActiveMark> MARKS = new Int2ObjectOpenHashMap<>();
    private static final CopyOnWriteArrayList<FloatingPopup> POPUPS = new CopyOnWriteArrayList<>();

    private static final Matrix4f CACHED_VIEW_PROJ = new Matrix4f();
    private static Vec3d cachedCamPos = Vec3d.ZERO;
    private static boolean hasValidCamera = false;

    public static void register() {
        WorldRenderEvents.END.register(ElementOverheadRenderer::captureCameraMatrices);
        HudRenderCallback.EVENT.register(ElementOverheadRenderer::renderHud);
    }

    public static void clear() {
        MARKS.clear();
        POPUPS.clear();
        hasValidCamera = false;
    }

    public static void handlePayload(ElementVisualPayload p) {
        long now = Util.getMeasuringTimeMs();
        if (p.markElementOrd() >= 0 && p.markElementOrd() < ElementType.VALUES.length) {
            ElementType el = ElementType.VALUES[p.markElementOrd()];
            long durMs = Math.max(500L, p.markDurationTicks() * 50L);
            MARKS.put(p.entityId(), new ActiveMark(el, now, durMs));
        } else if (p.markElementOrd() == -1) {
            MARKS.remove(p.entityId());
        }
        if (p.popupText() != null && !p.popupText().isEmpty()) {
            while (POPUPS.size() >= 48) {
                POPUPS.remove(0);
            }
            POPUPS.add(new FloatingPopup(p.x(), p.y(), p.z(), p.popupText(), p.reactionColor(), now));
        }
    }

    private static void captureCameraMatrices(WorldRenderContext ctx) {
        Camera camera = ctx.camera();
        if (camera == null || ctx.projectionMatrix() == null || ctx.positionMatrix() == null) {
            hasValidCamera = false;
            return;
        }
        cachedCamPos = camera.getPos();
        CACHED_VIEW_PROJ.set(ctx.projectionMatrix()).mul(ctx.positionMatrix());
        hasValidCamera = true;
    }

    private static void renderHud(DrawContext ctx, RenderTickCounter tickCounter) {
        MinecraftClient mc = MinecraftClient.getInstance();
        if (mc == null || mc.world == null || mc.player == null || !hasValidCamera) {
            return;
        }
        if (mc.options.hudHidden || mc.currentScreen != null) {
            return;
        }
        if (MARKS.isEmpty() && POPUPS.isEmpty()) {
            return;
        }

        ClientWorld world = mc.world;
        TextRenderer tr = mc.textRenderer;
        int sw = ctx.getScaledWindowWidth();
        int sh = ctx.getScaledWindowHeight();
        float tickDelta = tickCounter.getTickDelta(false);
        long now = Util.getMeasuringTimeMs();

        // 1. 绘制全部受影响生物的 2D 投影头顶元素徽章 + 像素级彩色进度条
        if (!MARKS.isEmpty()) {
            Iterator<Int2ObjectOpenHashMap.Entry<ActiveMark>> it = MARKS.int2ObjectEntrySet().fastIterator();
            while (it.hasNext()) {
                var entry = it.next();
                ActiveMark mark = entry.getValue();
                long elapsed = now - mark.startMs();
                if (elapsed >= mark.durationMs()) {
                    it.remove();
                    continue;
                }
                Entity entity = world.getEntityById(entry.getIntKey());
                if (entity == null || !entity.isAlive() || entity.isRemoved()) {
                    it.remove();
                    continue;
                }
                double ex = MathHelper.lerp(tickDelta, entity.prevX, entity.getX());
                double extraH = entity.getHeight() > 5.0f ? 1.65 : 0.62;
                double ey = MathHelper.lerp(tickDelta, entity.prevY, entity.getY()) + entity.getHeight() + extraH;
                double ez = MathHelper.lerp(tickDelta, entity.prevZ, entity.getZ());
                double distSq = cachedCamPos.squaredDistanceTo(ex, ey, ez);
                if (distSq > 96.0 * 96.0) {
                    continue;
                }

                float[] proj = projectToScreen(ex, ey, ez, sw, sh);
                if (proj == null) continue;
                int sx = Math.round(proj[0]);
                int sy = Math.round(proj[1]);

                float frac = MathHelper.clamp(1.0f - (float) elapsed / (float) mark.durationMs(), 0.0f, 1.0f);
                boolean blink = (mark.durationMs() - elapsed) < 1200L && ((now / 110L) % 2L == 0L);

                ElementType el = mark.element();
                int rgb = brightenColor(el.primaryColor() & 0xFFFFFF);
                int accentArgb = (blink ? 0xAA000000 : 0xFF000000) | rgb;
                int textArgb = (blink ? 0xCC000000 : 0xFF000000) | 0xFFFFFF;
                int bgArgb = 0xD807101B;

                String label = elementGlyph(el) + " " + el.nameZh();
                int tw = tr.getWidth(label);
                int boxW = Math.max(38, tw + 14);
                int boxH = 16;
                int bx = sx - boxW / 2;
                int by = sy - boxH - 2;

                // 深空暗钛外框 + 高亮元素色边框 + 左侧 3px 醒目元素特征条
                ctx.fill(bx - 1, by - 1, bx + boxW + 1, by + boxH + 1, accentArgb);
                ctx.fill(bx, by, bx + boxW, by + boxH, bgArgb);
                ctx.fill(bx, by, bx + 3, by + boxH, accentArgb);

                // 高对比锐利 2D 文本（带 1px 阴影，永不发灰！）
                ctx.drawText(tr, Text.literal(label), bx + 6, by + 2, textArgb, true);

                // 底部真实像素级倒计时彩色进度条
                int barX = bx + 5;
                int barY = by + boxH - 3;
                int barW = boxW - 8;
                int fillW = Math.max(1, Math.round(barW * frac));
                ctx.fill(barX, barY, barX + barW, barY + 2, 0xFF132234);
                ctx.fill(barX, barY, barX + fillW, barY + 2, accentArgb);
            }
        }

        // 2. 绘制原神风格 2D 上浮双元素反应伤害与效果大字（四向纯黑描边 + 满饱和鲜艳彩色）
        if (!POPUPS.isEmpty()) {
            for (FloatingPopup pop : POPUPS) {
                long elapsed = now - pop.spawnMs();
                if (elapsed >= POPUP_LIFETIME_MS) {
                    POPUPS.remove(pop);
                    continue;
                }
                double distSq = cachedCamPos.squaredDistanceTo(pop.x(), pop.y(), pop.z());
                if (distSq > 96.0 * 96.0) {
                    continue;
                }
                float t = (float) elapsed / (float) POPUP_LIFETIME_MS;
                double riseWorld = (1.0 - Math.pow(1.0 - t, 2.2)) * 1.45;
                float[] proj = projectToScreen(pop.x(), pop.y() + riseWorld, pop.z(), sw, sh);
                if (proj == null) continue;

                float popScale;
                if (t < 0.14f) {
                    popScale = 0.75f + 0.60f * (t / 0.14f);
                } else if (t < 0.30f) {
                    popScale = 1.35f - 0.25f * ((t - 0.14f) / 0.16f);
                } else {
                    popScale = 1.10f;
                }
                float alphaF = (t > 0.72f) ? MathHelper.clamp(1.0f - (t - 0.72f) / 0.28f, 0.08f, 1.0f) : 1.0f;
                int alpha = Math.max(24, (int) (alphaF * 255.0f));
                int fgCol = (alpha << 24) | brightenColor(pop.color() & 0xFFFFFF);
                int outlineCol = (alpha << 24) | 0x050912;

                Text txt = Text.literal(pop.text());
                int tw = tr.getWidth(txt);
                float sx = proj[0];
                float sy = proj[1] - 10.0f;

                var matrices = ctx.getMatrices();
                matrices.push();
                matrices.translate(sx, sy, 0.0f);
                matrices.scale(popScale, popScale, 1.0f);
                int ox = -tw / 2;
                int oy = -4;
                // 4 向纯黑锐利描边 + 顶层满饱和彩色大字，在雨雪/强光/暗域一律清澈夺目
                ctx.drawText(tr, txt, ox - 1, oy, outlineCol, false);
                ctx.drawText(tr, txt, ox + 1, oy, outlineCol, false);
                ctx.drawText(tr, txt, ox, oy - 1, outlineCol, false);
                ctx.drawText(tr, txt, ox, oy + 1, outlineCol, false);
                ctx.drawText(tr, txt, ox, oy, fgCol, false);
                matrices.pop();
            }
        }
    }

    private static float[] projectToScreen(double wx, double wy, double wz, int sw, int sh) {
        Vector4f v = new Vector4f(
                (float) (wx - cachedCamPos.x),
                (float) (wy - cachedCamPos.y),
                (float) (wz - cachedCamPos.z),
                1.0f
        );
        v.mul(CACHED_VIEW_PROJ);
        if (v.w <= 0.05f) {
            return null;
        }
        float ndcX = v.x / v.w;
        float ndcY = v.y / v.w;
        if (ndcX < -1.15f || ndcX > 1.15f || ndcY < -1.15f || ndcY > 1.15f) {
            return null;
        }
        float sx = (ndcX * 0.5f + 0.5f) * sw;
        float sy = (0.5f - ndcY * 0.5f) * sh;
        return new float[]{sx, sy};
    }

    /** 将偏暗的元素特征色适度提亮，保证在深空暗钛底框上达到高对比度鲜艳可读性。 */
    private static int brightenColor(int rgb) {
        int r = (rgb >>> 16) & 0xFF;
        int g = (rgb >>> 8) & 0xFF;
        int b = rgb & 0xFF;
        int max = Math.max(r, Math.max(g, b));
        if (max < 185 && max > 0) {
            float scale = 230.0f / max;
            r = Math.min(255, Math.round(r * scale));
            g = Math.min(255, Math.round(g * scale));
            b = Math.min(255, Math.round(b * scale));
        }
        r = Math.max(r, 75);
        g = Math.max(g, 75);
        b = Math.max(b, 75);
        return (r << 16) | (g << 8) | b;
    }

    private static String elementGlyph(ElementType el) {
        return switch (el) {
            case PYRO -> "🔥";
            case CRYO -> "❄";
            case HYDRO -> "💧";
            case ELECTRO -> "⚡";
            case ANEMO -> "✦";
            case GEO -> "◆";
            case DENDRO -> "❖";
            case OPTICO -> "☀";
            case BIRTHO -> "✚";
            case DEATHO -> "☠";
            case VOIDO -> "◎";
        };
    }

    private ElementOverheadRenderer() {
    }
}
