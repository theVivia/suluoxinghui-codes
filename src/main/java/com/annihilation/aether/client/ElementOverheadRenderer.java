package com.annihilation.aether.client;

import com.annihilation.aether.core.ElementType;
import com.annihilation.aether.network.ElementVisualPayload;
import com.mojang.blaze3d.systems.RenderSystem;
import it.unimi.dsi.fastutil.ints.Int2ObjectOpenHashMap;
import net.fabricmc.fabric.api.client.rendering.v1.WorldRenderContext;
import net.fabricmc.fabric.api.client.rendering.v1.WorldRenderEvents;
import net.minecraft.client.MinecraftClient;
import net.minecraft.client.font.TextRenderer;
import net.minecraft.client.render.Camera;
import net.minecraft.client.render.LightmapTextureManager;
import net.minecraft.client.render.VertexConsumerProvider;
import net.minecraft.client.util.math.MatrixStack;
import net.minecraft.client.world.ClientWorld;
import net.minecraft.entity.Entity;
import net.minecraft.text.Text;
import net.minecraft.util.Util;
import net.minecraft.util.math.MathHelper;
import net.minecraft.util.math.Vec3d;
import org.joml.Matrix4f;

import java.util.Iterator;
import java.util.concurrent.CopyOnWriteArrayList;

/**
 * 原神风格 3D 世界内元素头顶 UI 与反应飘字渲染器：
 * 1) 生物头顶显示带元素特征色与剩余时长的紧凑印记徽章；
 * 2) 双元素反应触发时在目标上方弹出带缩放缓动与上浮淡出的反应名称/伤害/效果飘字；
 * 彻底替代旧版 ActionBar 文字刷屏。
 */
public final class ElementOverheadRenderer {

    private record ActiveMark(ElementType element, long startMs, long durationMs) {
    }

    private record FloatingPopup(double x, double y, double z, String text, int color, long spawnMs) {
    }

    private static final long POPUP_LIFETIME_MS = 1450L;
    private static final Int2ObjectOpenHashMap<ActiveMark> MARKS = new Int2ObjectOpenHashMap<>();
    private static final CopyOnWriteArrayList<FloatingPopup> POPUPS = new CopyOnWriteArrayList<>();

    public static void register() {
        // 挂载到 AFTER_TRANSLUCENT 并关闭深度测试，确保 3D 文字 100% 鲜艳高亮、不被巨型碰撞箱/模型挡成灰色
        WorldRenderEvents.AFTER_TRANSLUCENT.register(ElementOverheadRenderer::renderWorld);
    }

    public static void clear() {
        MARKS.clear();
        POPUPS.clear();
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
            // 避免极端场景积压
            while (POPUPS.size() >= 40) {
                POPUPS.remove(0);
            }
            POPUPS.add(new FloatingPopup(p.x(), p.y(), p.z(), p.popupText(), p.reactionColor(), now));
        }
    }

    private static void renderWorld(WorldRenderContext ctx) {
        MinecraftClient mc = MinecraftClient.getInstance();
        ClientWorld world = ctx.world();
        if (mc == null || world == null || (MARKS.isEmpty() && POPUPS.isEmpty())) {
            return;
        }
        MatrixStack matrices = ctx.matrixStack();
        Camera camera = ctx.camera();
        if (matrices == null || camera == null) {
            return;
        }
        VertexConsumerProvider.Immediate immediate = mc.getBufferBuilders().getEntityVertexConsumers();

        TextRenderer tr = mc.textRenderer;
        Vec3d camPos = camera.getPos();
        float tickDelta = ctx.tickCounter().getTickDelta(false);
        long now = Util.getMeasuringTimeMs();

        // 关闭深度测试与深度写入，以 NORMAL 实色层立即提交，杜绝 SEE_THROUGH 变灰与模型遮挡！
        RenderSystem.disableDepthTest();
        RenderSystem.depthMask(false);
        try {
            // 1. 渲染所有带有元素附着印记的生物头顶徽章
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
                    double extraH = entity.getHeight() > 5.0f ? 1.45 : 0.65;
                    double ey = MathHelper.lerp(tickDelta, entity.prevY, entity.getY()) + entity.getHeight() + extraH;
                    double ez = MathHelper.lerp(tickDelta, entity.prevZ, entity.getZ());
                    double distSq = camPos.squaredDistanceTo(ex, ey, ez);
                    if (distSq > 96.0 * 96.0) {
                        continue;
                    }

                    float frac = MathHelper.clamp(1.0f - (float) elapsed / (float) mark.durationMs(), 0.0f, 1.0f);
                    boolean blinkDim = (mark.durationMs() - elapsed) < 1200L && ((now / 120L) % 2L == 0L);

                    ElementType el = mark.element();
                    int primaryRgb = el.primaryColor() & 0xFFFFFF;
                    int alpha = blinkDim ? 0xB8 : 0xFF;
                    int color = (alpha << 24) | primaryRgb;

                    String badge = elementGlyph(el) + " " + el.nameZh();
                    int bars = Math.max(1, Math.round(frac * 6));
                    String gauge = "━".repeat(bars) + "┄".repeat(6 - bars);

                    matrices.push();
                    matrices.translate(ex - camPos.x, ey - camPos.y, ez - camPos.z);
                    matrices.multiply(camera.getRotation());
                    float scale = (entity.getHeight() > 5.0f) ? 0.062f : (entity.getHeight() > 3.0f ? 0.044f : 0.030f);
                    matrices.scale(scale, -scale, scale);

                    Matrix4f mat = matrices.peek().getPositionMatrix();
                    int bg = 0xCC060D16;

                    Text badgeText = Text.literal(badge);
                    float bx = -tr.getWidth(badgeText) / 2.0f;
                    tr.draw(badgeText, bx, -11.0f, color, true, mat, immediate,
                            TextRenderer.TextLayerType.NORMAL, bg, LightmapTextureManager.MAX_LIGHT_COORDINATE);

                    Text gaugeText = Text.literal(gauge);
                    float gx = -tr.getWidth(gaugeText) / 2.0f;
                    tr.draw(gaugeText, gx, -1.0f, color, false, mat, immediate,
                            TextRenderer.TextLayerType.NORMAL, 0x99040910, LightmapTextureManager.MAX_LIGHT_COORDINATE);

                    matrices.pop();
                }
            }

            // 2. 渲染双元素反应 3D 上浮飘字（反应名 + 伤害 + 效果）
            if (!POPUPS.isEmpty()) {
                for (FloatingPopup pop : POPUPS) {
                    long elapsed = now - pop.spawnMs();
                    if (elapsed >= POPUP_LIFETIME_MS) {
                        POPUPS.remove(pop);
                        continue;
                    }
                    double distSq = camPos.squaredDistanceTo(pop.x(), pop.y(), pop.z());
                    if (distSq > 96.0 * 96.0) {
                        continue;
                    }
                    float t = (float) elapsed / (float) POPUP_LIFETIME_MS;
                    double riseY = (1.0 - Math.pow(1.0 - t, 2.2)) * 1.45;

                    float popScale;
                    if (t < 0.14f) {
                        popScale = 0.65f + 0.65f * (t / 0.14f);
                    } else if (t < 0.30f) {
                        popScale = 1.30f - 0.25f * ((t - 0.14f) / 0.16f);
                    } else {
                        popScale = 1.05f;
                    }
                    float alphaF = (t > 0.68f) ? MathHelper.clamp(1.0f - (t - 0.68f) / 0.32f, 0.08f, 1.0f) : 1.0f;
                    int a = Math.max(24, (int) (alphaF * 255.0f));
                    int textColor = (a << 24) | (pop.color() & 0xFFFFFF);
                    int bgColor = ((int) (alphaF * 0xB8) << 24) | 0x050B14;

                    matrices.push();
                    matrices.translate(pop.x() - camPos.x, pop.y() + riseY - camPos.y, pop.z() - camPos.z);
                    matrices.multiply(camera.getRotation());
                    float sc = 0.038f * popScale;
                    matrices.scale(sc, -sc, sc);

                    Matrix4f mat = matrices.peek().getPositionMatrix();
                    Text txt = Text.literal(pop.text());
                    float tx = -tr.getWidth(txt) / 2.0f;
                    tr.draw(txt, tx, -4.0f, textColor, true, mat, immediate,
                            TextRenderer.TextLayerType.NORMAL, bgColor, LightmapTextureManager.MAX_LIGHT_COORDINATE);
                    matrices.pop();
                }
            }
            immediate.draw();
        } finally {
            RenderSystem.depthMask(true);
            RenderSystem.enableDepthTest();
        }
    }

    private static String elementGlyph(ElementType el) {
        return switch (el) {
            case PYRO -> "🔥";
            case CRYO -> "❄";
            case HYDRO -> "💧";
            case ELECTRO -> "⚡";
            case ANEMO -> "🌪";
            case GEO -> "◆";
            case DENDRO -> "✦";
            case OPTICO -> "☀";
            case BIRTHO -> "✚";
            case DEATHO -> "☠";
            case VOIDO -> "◎";
        };
    }

    private ElementOverheadRenderer() {
    }
}
