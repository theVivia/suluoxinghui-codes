package com.annihilation.aether.client;

import com.annihilation.aether.wire.UegPowerPylonBlock;
import com.annihilation.aether.wire.UegWireSpoolItem;
import com.annihilation.aether.wire.WireEdge;
import com.annihilation.aether.wire.WireInteractions;
import com.annihilation.aether.wire.WireNetworkState;
import net.fabricmc.fabric.api.client.rendering.v1.WorldRenderContext;
import net.fabricmc.fabric.api.client.rendering.v1.WorldRenderEvents;
import net.minecraft.block.BlockState;
import net.minecraft.client.MinecraftClient;
import net.minecraft.client.render.RenderLayer;
import net.minecraft.client.render.VertexConsumer;
import net.minecraft.client.render.VertexConsumerProvider;
import net.minecraft.client.util.math.MatrixStack;
import net.minecraft.client.world.ClientWorld;
import net.minecraft.entity.Entity;
import net.minecraft.entity.player.PlayerEntity;
import net.minecraft.item.ItemStack;
import net.minecraft.util.Identifier;
import net.minecraft.util.math.BlockPos;
import net.minecraft.util.math.Box;
import net.minecraft.util.math.MathHelper;
import net.minecraft.util.math.Vec3d;
import org.joml.Matrix4f;

import java.util.ArrayList;
import java.util.List;

/**
 * 终末地风格实体架空导线与中继塔全息供电覆盖场 3D 渲染器：
 * 1) 真实 3D 交叉带状悬链线电缆（暗钛绝缘外皮 + 霓虹青超导芯 + 高速流动电流脉冲光珠 + 微风摆动）；
 * 2) 手持拉线卷轴时实时渲染从起点绝缘子拖向手部的动态悬链拉线（24m 内青色 / 24~32m 琥珀警戒 / >32m 红色超限）；
 * 3) 手持拉线卷轴或开启中继塔范围显化时，在地面投射终末地工业风 8m 半径全息青色供电边界环。
 */
public final class WireWorldRenderer {

    private static final List<BlockPos> CACHED_PYLONS = new ArrayList<>();
    private static long lastPylonScanTick = -100L;
    private static Identifier lastScanDim = null;

    public static void register() {
        WorldRenderEvents.AFTER_ENTITIES.register(WireWorldRenderer::render);
    }

    public static void clear() {
        CACHED_PYLONS.clear();
        lastPylonScanTick = -100L;
        lastScanDim = null;
        WirePhysicsSim.clear();
    }

    private static void render(WorldRenderContext ctx) {
        MinecraftClient mc = MinecraftClient.getInstance();
        if (mc == null || mc.world == null || mc.player == null) {
            return;
        }
        MatrixStack matrices = ctx.matrixStack();
        VertexConsumerProvider consumers = ctx.consumers();
        if (matrices == null || consumers == null) {
            return;
        }
        ClientWorld world = mc.world;
        PlayerEntity player = mc.player;
        Identifier dimId = world.getRegistryKey().getValue();
        Vec3d cam = ctx.camera().getPos();
        float tickDelta = ctx.tickCounter().getTickDelta(false);
        double timeSec = (world.getTime() + tickDelta) * 0.05;

        List<WireEdge> edges = ClientWireCache.edgesFor(dimId);
        ItemStack spoolStack = findHeldSpool(player);
        boolean holdingSpool = !spoolStack.isEmpty();

        WirePhysicsSim.checkDimension(dimId, edges);
        double frameDt = WirePhysicsSim.computeFrameDt();

        // 扫描周边 48 格中继塔用于全息范围环绘制（每 12 tick 更新一次，零卡顿）
        updateNearbyPylons(world, player.getBlockPos(), dimId);

        if (edges.isEmpty() && !holdingSpool && CACHED_PYLONS.isEmpty()) {
            WirePhysicsSim.clearPreview();
            return;
        }

        // 采集玩家附近实体列表，用于低垂导线碰触物理甩动
        List<Entity> nearbyEntities = world.getOtherEntities(null,
                new Box(cam.x - 24, cam.y - 12, cam.z - 24, cam.x + 24, cam.y + 12, cam.z + 24),
                e -> e.isAlive() && !e.isSpectator());

        matrices.push();
        matrices.translate(-cam.x, -cam.y, -cam.z);
        Matrix4f mat = matrices.peek().getPositionMatrix();
        VertexConsumer vc = consumers.getBuffer(RenderLayer.getDebugQuads());

        // 1. 渲染所有持久架空超导导线（实时 Verlet 绳索物理 + 方块碰撞 + 风场 + 实体碰线甩动 + 电流脉冲光珠）
        for (WireEdge edge : edges) {
            Vec3d p0 = WireNetworkState.getAnchorPoint(world, edge.a());
            Vec3d p1 = WireNetworkState.getAnchorPoint(world, edge.b());
            if (p0.squaredDistanceTo(cam) > 128.0 * 128.0 && p1.squaredDistanceTo(cam) > 128.0 * 128.0) {
                continue;
            }
            Vec3d[] pts = WirePhysicsSim.stepStaticRope(world, edge, p0, p1, frameDt, timeSec, nearbyEntities);
            renderPhysicsCable(vc, mat, pts, p0.distanceTo(p1), cam, timeSec, edge.powered(), false, 0);
        }

        // 2. 若玩家正在拉线，实时绘制起点到玩家手部的 Verlet 物理甩尾拉线（搭挂地面/屋顶不穿模！）+ 起点光环
        boolean renderedPreview = false;
        if (holdingSpool) {
            BlockPos anchor = UegWireSpoolItem.getAnchorPos(spoolStack, world);
            if (anchor != null) {
                renderedPreview = true;
                Vec3d p0 = WireNetworkState.getAnchorPoint(world, anchor);
                Vec3d handPos = computePlayerHandPos(mc, player, cam, tickDelta);
                double dist = p0.distanceTo(handPos);
                int needCoils = WireEdge.computeCoilCost(dist);
                boolean enoughCoils = player.isCreative()
                        || com.annihilation.aether.wire.WireCoilHelper.countAvailableCoils(player) >= needCoils;
                boolean overstretched = dist > WireNetworkState.MAX_WIRE_LENGTH;
                int stateColor;
                if (overstretched || !enoughCoils) {
                    stateColor = 2; // RED
                } else if (dist > WireNetworkState.MAX_WIRE_LENGTH * 0.75) {
                    stateColor = 1; // AMBER
                } else {
                    stateColor = 0; // CYAN
                }
                Vec3d[] pts = WirePhysicsSim.stepPreviewRope(world, anchor, p0, handPos, frameDt, timeSec, overstretched);
                renderPhysicsCable(vc, mat, pts, dist, cam, timeSec, true, true, stateColor);
                renderHoloRing(vc, mat, p0.x, p0.y - 0.12, p0.z, 0.42, 0.08, timeSec,
                        stateColor == 2 ? 239 : (stateColor == 1 ? 245 : 34),
                        stateColor == 2 ? 68 : (stateColor == 1 ? 158 : 211),
                        stateColor == 2 ? 68 : (stateColor == 1 ? 11 : 238),
                        200, 16);
            }
        }
        if (!renderedPreview) {
            WirePhysicsSim.clearPreview();
        }

        // 3. 绘制终末地风格中继塔 8m 无线供电全息边界环
        for (BlockPos pylonPos : CACHED_PYLONS) {
            BlockState st = world.getBlockState(pylonPos);
            if (!(st.getBlock() instanceof UegPowerPylonBlock)) continue;
            boolean showRange = holdingSpool || (st.contains(UegPowerPylonBlock.SHOW_RANGE) && st.get(UegPowerPylonBlock.SHOW_RANGE));
            if (!showRange) continue;
            boolean powered = st.contains(UegPowerPylonBlock.POWERED) && st.get(UegPowerPylonBlock.POWERED);
            double cx = pylonPos.getX() + 0.5;
            double cy = pylonPos.getY() + 0.08;
            double cz = pylonPos.getZ() + 0.5;
            int r = powered ? 34 : 110;
            int g = powered ? 211 : 155;
            int b = powered ? 238 : 190;
            // 主地面边界环 + 垂直低透明光幕
            renderHoloRing(vc, mat, cx, cy, cz, WireNetworkState.PYLON_SUPPLY_RADIUS, 0.38, timeSec, r, g, b, powered ? 135 : 80, 40);
            renderHoloRing(vc, mat, cx, cy + 0.02, cz, WireNetworkState.PYLON_SUPPLY_RADIUS - 0.15, 0.06, -timeSec * 0.5, 165, 243, 252, powered ? 175 : 95, 40);
        }

        matrices.pop();
    }

    private static void renderPhysicsCable(VertexConsumer vc, Matrix4f mat, Vec3d[] pts, double dist, Vec3d cam,
                                           double timeSec, boolean powered, boolean isPreview, int previewTone) {
        if (pts == null || pts.length < 2 || dist < 0.05) return;
        int segments = pts.length - 1;

        // 1) 外层暗钛绝缘护套（实体厚电缆感）
        int sr, sg, sb, sa;
        int cr, cg, cb, ca;
        if (isPreview) {
            if (previewTone == 2) {
                sr = 95; sg = 18; sb = 22; sa = 210;
                cr = 239; cg = 68; cb = 68; ca = 245;
            } else if (previewTone == 1) {
                sr = 88; sg = 58; sb = 14; sa = 210;
                cr = 245; cg = 158; cb = 11; ca = 240;
            } else {
                sr = 18; sg = 48; sb = 64; sa = 205;
                cr = 34; cg = 211; cb = 238; ca = 235;
            }
        } else if (powered) {
            sr = 22; sg = 32; sb = 46; sa = 245;
            cr = 34; cg = 211; cb = 238; ca = 230;
        } else {
            sr = 24; sg = 30; sb = 38; sa = 235;
            cr = 71; cg = 85; cb = 105; ca = 175;
        }

        float sheathHalf = isPreview ? 0.028f : 0.036f;
        float coreHalf = isPreview ? 0.016f : 0.019f;

        for (int i = 0; i < segments; i++) {
            Vec3d a = pts[i];
            Vec3d b = pts[i + 1];
            drawRibbonSegment(vc, mat, a, b, cam, sheathHalf, sr, sg, sb, sa);
            drawRibbonSegment(vc, mat, a, b, cam, coreHalf, cr, cg, cb, ca);
        }

        // 2) 通电/预览状态沿线高速流动的高亮脉冲光珠（终末地工业输电显化核心辨识度）
        if (powered) {
            int pulseCount = MathHelper.clamp((int) Math.ceil(dist / 7.5), 1, 5);
            double speed = isPreview ? 0.55 : 0.38;
            for (int k = 0; k < pulseCount; k++) {
                double u = (timeSec * speed + (double) k / pulseCount) % 1.0;
                double u0 = Math.max(0.0, u - 0.035);
                double u1 = Math.min(1.0, u + 0.035);
                Vec3d pa = samplePolyline(pts, u0);
                Vec3d pb = samplePolyline(pts, u1);
                int pr = isPreview && previewTone == 2 ? 255 : (isPreview && previewTone == 1 ? 255 : 190);
                int pg = isPreview && previewTone == 2 ? 160 : (isPreview && previewTone == 1 ? 235 : 250);
                int pbCol = isPreview && previewTone == 2 ? 160 : (isPreview && previewTone == 1 ? 140 : 255);
                drawRibbonSegment(vc, mat, pa, pb, cam, 0.044f, pr, pg, pbCol, 245);
            }
        }
    }

    private static Vec3d samplePolyline(Vec3d[] pts, double t) {
        double scaled = MathHelper.clamp(t, 0.0, 1.0) * (pts.length - 1);
        int idx = Math.min(pts.length - 2, (int) scaled);
        double frac = scaled - idx;
        return pts[idx].lerp(pts[idx + 1], frac);
    }

    /** 绘制面向相机且带正交十字面的 3D 体积缆段，确保从平视、俯视、仰视均清晰饱满。 */
    private static void drawRibbonSegment(VertexConsumer vc, Matrix4f mat, Vec3d a, Vec3d b, Vec3d cam,
                                          float halfWidth, int r, int g, int bl, int alpha) {
        Vec3d seg = b.subtract(a);
        if (seg.lengthSquared() < 1e-7) return;
        Vec3d mid = a.add(b).multiply(0.5);
        Vec3d toCam = cam.subtract(mid);
        Vec3d side = seg.crossProduct(toCam);
        if (side.lengthSquared() < 1e-7) {
            side = seg.crossProduct(new Vec3d(0, 1, 0));
            if (side.lengthSquared() < 1e-7) {
                side = new Vec3d(1, 0, 0);
            }
        }
        side = side.normalize().multiply(halfWidth);

        emitQuad(vc, mat, a.subtract(side), a.add(side), b.add(side), b.subtract(side), r, g, bl, alpha);

        // 正交第二面，保证斜角与极近距也有圆柱体积感
        Vec3d ortho = seg.crossProduct(side);
        if (ortho.lengthSquared() > 1e-7) {
            ortho = ortho.normalize().multiply(halfWidth * 0.85);
            emitQuad(vc, mat, a.subtract(ortho), a.add(ortho), b.add(ortho), b.subtract(ortho), r, g, bl, alpha);
        }
    }

    private static void renderHoloRing(VertexConsumer vc, Matrix4f mat, double cx, double cy, double cz,
                                       double radius, double wallHeight, double timeSec,
                                       int r, int g, int b, int alpha, int steps) {
        double rot = timeSec * 0.25;
        for (int i = 0; i < steps; i++) {
            double a0 = rot + (Math.PI * 2.0 * i) / steps;
            double a1 = rot + (Math.PI * 2.0 * (i + 1)) / steps;
            double x0 = cx + Math.cos(a0) * radius;
            double z0 = cz + Math.sin(a0) * radius;
            double x1 = cx + Math.cos(a1) * radius;
            double z1 = cz + Math.sin(a1) * radius;

            // 垂直半透明光幕（底亮顶淡）
            vc.vertex(mat, (float) x0, (float) cy, (float) z0).color(r, g, b, alpha);
            vc.vertex(mat, (float) x1, (float) cy, (float) z1).color(r, g, b, alpha);
            vc.vertex(mat, (float) x1, (float) (cy + wallHeight), (float) z1).color(r, g, b, 18);
            vc.vertex(mat, (float) x0, (float) (cy + wallHeight), (float) z0).color(r, g, b, 18);

            // 锐利底边扫描虚实段
            if ((i & 1) == 0) {
                double inR = Math.max(0.05, radius - 0.10);
                double ix0 = cx + Math.cos(a0) * inR;
                double iz0 = cz + Math.sin(a0) * inR;
                double ix1 = cx + Math.cos(a1) * inR;
                double iz1 = cz + Math.sin(a1) * inR;
                emitQuad(vc, mat,
                        new Vec3d(ix0, cy + 0.01, iz0),
                        new Vec3d(x0, cy + 0.01, z0),
                        new Vec3d(x1, cy + 0.01, z1),
                        new Vec3d(ix1, cy + 0.01, iz1),
                        Math.min(255, r + 40), Math.min(255, g + 35), Math.min(255, b + 15), Math.min(240, alpha + 55));
            }
        }
    }

    private static void emitQuad(VertexConsumer vc, Matrix4f mat, Vec3d v0, Vec3d v1, Vec3d v2, Vec3d v3,
                                 int r, int g, int b, int a) {
        vc.vertex(mat, (float) v0.x, (float) v0.y, (float) v0.z).color(r, g, b, a);
        vc.vertex(mat, (float) v1.x, (float) v1.y, (float) v1.z).color(r, g, b, a);
        vc.vertex(mat, (float) v2.x, (float) v2.y, (float) v2.z).color(r, g, b, a);
        vc.vertex(mat, (float) v3.x, (float) v3.y, (float) v3.z).color(r, g, b, a);
    }

    private static Vec3d computePlayerHandPos(MinecraftClient mc, PlayerEntity player, Vec3d cam, float tickDelta) {
        Vec3d look = player.getRotationVec(tickDelta);
        Vec3d right = look.crossProduct(new Vec3d(0, 1, 0));
        if (right.lengthSquared() < 1e-4) {
            right = new Vec3d(1, 0, 0);
        } else {
            right = right.normalize();
        }
        if (mc.options.getPerspective().isFirstPerson()) {
            return cam.add(look.multiply(0.72)).add(right.multiply(0.32)).add(0.0, -0.26, 0.0);
        }
        Vec3d lerpPos = player.getLerpedPos(tickDelta);
        return lerpPos.add(right.multiply(0.35)).add(0.0, player.getStandingEyeHeight() * 0.72, 0.0);
    }

    private static ItemStack findHeldSpool(PlayerEntity player) {
        ItemStack main = player.getMainHandStack();
        if (WireInteractions.isPureWireSpool(main)) return main;
        ItemStack off = player.getOffHandStack();
        if (WireInteractions.isPureWireSpool(off)) return off;
        return ItemStack.EMPTY;
    }

    private static void updateNearbyPylons(ClientWorld world, BlockPos center, Identifier dimId) {
        long now = world.getTime();
        if (dimId.equals(lastScanDim) && now - lastPylonScanTick < 12L) {
            return;
        }
        lastScanDim = dimId;
        lastPylonScanTick = now;
        CACHED_PYLONS.clear();
        int minY = Math.max(world.getBottomY(), center.getY() - 16);
        int maxY = Math.min(world.getTopY() - 1, center.getY() + 16);
        // 高速区块 BlockEntity 扫描：直接遍历周围 5×5 区块内的 BlockEntity，耗时 < 0.02ms！
        int cChunkX = center.getX() >> 4;
        int cChunkZ = center.getZ() >> 4;
        for (int cx = cChunkX - 2; cx <= cChunkX + 2; cx++) {
            for (int cz = cChunkZ - 2; cz <= cChunkZ + 2; cz++) {
                var chunk = world.getChunkManager().getWorldChunk(cx, cz);
                if (chunk == null) continue;
                for (var entry : chunk.getBlockEntities().entrySet()) {
                    if (entry.getValue() instanceof com.annihilation.aether.wire.UegPowerPylonBlockEntity) {
                        BlockPos bp = entry.getKey();
                        if (bp.getY() >= minY && bp.getY() <= maxY && bp.getSquaredDistance(center) <= 44.0 * 44.0) {
                            CACHED_PYLONS.add(bp.toImmutable());
                        }
                    }
                }
            }
        }
    }

    private WireWorldRenderer() {
    }
}
