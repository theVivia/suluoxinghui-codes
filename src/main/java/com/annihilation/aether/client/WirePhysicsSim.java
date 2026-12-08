package com.annihilation.aether.client;

import com.annihilation.aether.wire.WireEdge;
import com.annihilation.aether.wire.WireNetworkState;
import net.minecraft.block.BlockState;
import net.minecraft.client.world.ClientWorld;
import net.minecraft.entity.Entity;
import net.minecraft.util.Identifier;
import net.minecraft.util.math.BlockPos;
import net.minecraft.util.math.Box;
import net.minecraft.util.math.MathHelper;
import net.minecraft.util.math.Vec3d;
import net.minecraft.util.shape.VoxelShape;

import java.util.HashMap;
import java.util.HashSet;
import java.util.List;
import java.util.Map;
import java.util.Set;

/**
 * 终末地风格实体导线 Verlet 质点绳索物理仿真器（纯客户端实时 60Hz 子步求解）：
 * - 真实重力、空气阻尼、惯性甩尾（拖线奔跑/跳跃/挥手时自然滞后摆动）；
 * - Jakobsen 多轮距离约束求解（拉近垂落、拉远绷直、超限紧绷微颤）；
 * - 真实方块 VoxelShape 碰撞与表面摩擦（绝不穿地/穿墙/穿机器，自动搭挂屋檐与地形起伏）；
 * - 雨雪雷暴动态风场 + 玩家/生物穿线物理碰触偏转 + 刚接通时的弹性回弹抖动。
 */
public final class WirePhysicsSim {

    private static final int NODE_COUNT = 16;
    private static final double FIXED_DT = 1.0 / 60.0;
    private static final double GRAVITY = -14.5;
    private static final double DAMPING = 0.982;
    private static final double CABLE_RADIUS = 0.045;
    private static final int CONSTRAINT_ITERS = 10;

    private static final Map<WireEdge, VerletRope> STATIC_ROPES = new HashMap<>();
    private static VerletRope previewRope = null;
    private static BlockPos previewAnchor = null;
    private static Identifier activeDim = null;
    private static long lastFrameNanos = 0L;

    public static void clear() {
        STATIC_ROPES.clear();
        previewRope = null;
        previewAnchor = null;
        activeDim = null;
        lastFrameNanos = 0L;
    }

    public static double computeFrameDt() {
        long now = System.nanoTime();
        if (lastFrameNanos == 0L) {
            lastFrameNanos = now;
            return FIXED_DT;
        }
        double dt = (now - lastFrameNanos) * 1.0e-9;
        lastFrameNanos = now;
        return MathHelper.clamp(dt, 0.001, 0.05);
    }

    public static void checkDimension(Identifier dimId, List<WireEdge> liveEdges) {
        if (!dimId.equals(activeDim)) {
            STATIC_ROPES.clear();
            previewRope = null;
            previewAnchor = null;
            activeDim = dimId;
        }
        if (STATIC_ROPES.size() > liveEdges.size() + 16) {
            Set<WireEdge> alive = new HashSet<>(liveEdges);
            STATIC_ROPES.keySet().retainAll(alive);
        }
    }

    public static Vec3d[] stepStaticRope(ClientWorld world, WireEdge edge, Vec3d p0, Vec3d p1,
                                         double frameDt, double timeSec, List<Entity> nearbyEntities) {
        VerletRope rope = STATIC_ROPES.get(edge);
        if (rope == null) {
            rope = VerletRope.create(p0, p1, true);
            STATIC_ROPES.put(edge, rope);
        }
        double dist = p0.distanceTo(p1);
        double gravScale = edge.tier() != null ? edge.tier().gravityScale() : 1.0;
        double slackLen = MathHelper.clamp(dist * (1.02 + 0.025 * gravScale) + 0.12 * gravScale, dist * 1.012, dist + 2.8 * gravScale);
        double segLen = slackLen / (NODE_COUNT - 1);
        double windScale = (world.isThundering() ? 2.6 : (world.isRaining() ? 1.55 : 0.65)) / Math.max(0.65, gravScale);
        double phase = (edge.a().getX() * 0.37 + edge.a().getZ() * 0.53);
        rope.step(world, p0, p1, segLen, frameDt, timeSec, phase, windScale, gravScale, nearbyEntities, false);
        return rope.toVecArray();
    }

    public static Vec3d[] stepPreviewRope(ClientWorld world, BlockPos anchor, Vec3d p0, Vec3d handPos,
                                          double frameDt, double timeSec, boolean overstretched, double gravScale) {
        if (previewRope == null || previewAnchor == null || !previewAnchor.equals(anchor)) {
            previewAnchor = anchor.toImmutable();
            previewRope = VerletRope.create(p0, handPos, false);
        }
        double dist = p0.distanceTo(handPos);
        double slackLen = overstretched
                ? dist * 1.003
                : MathHelper.clamp(dist * (1.03 + 0.025 * gravScale) + 0.18 * gravScale, dist * 1.018, dist + 2.6 * gravScale);
        double segLen = Math.max(0.02, slackLen / (NODE_COUNT - 1));
        previewRope.step(world, p0, handPos, segLen, frameDt, timeSec, 0.0, 0.35, gravScale, List.of(), overstretched);
        return previewRope.toVecArray();
    }

    public static void clearPreview() {
        previewRope = null;
        previewAnchor = null;
    }

    private static final class VerletRope {
        final double[] x = new double[NODE_COUNT];
        final double[] y = new double[NODE_COUNT];
        final double[] z = new double[NODE_COUNT];
        final double[] px = new double[NODE_COUNT];
        final double[] py = new double[NODE_COUNT];
        final double[] pz = new double[NODE_COUNT];
        final Vec3d[] out = new Vec3d[NODE_COUNT];
        double accumulator = 0.0;

        static VerletRope create(Vec3d p0, Vec3d p1, boolean snapTwang) {
            VerletRope r = new VerletRope();
            double dist = p0.distanceTo(p1);
            double initSag = MathHelper.clamp(dist * 0.065 + 0.1, 0.12, 1.8);
            for (int i = 0; i < NODE_COUNT; i++) {
                double t = (double) i / (NODE_COUNT - 1);
                double arch = 4.0 * t * (1.0 - t);
                double ix = MathHelper.lerp(t, p0.x, p1.x);
                // 刚连上时略微上提并给一点初速度，产生真实“啪哒”弹动回稳！
                double iy = MathHelper.lerp(t, p0.y, p1.y) - (snapTwang ? initSag * 0.55 : initSag) * arch;
                double iz = MathHelper.lerp(t, p0.z, p1.z);
                r.x[i] = ix;
                r.y[i] = iy;
                r.z[i] = iz;
                r.px[i] = ix;
                r.py[i] = iy + (snapTwang ? 0.028 * arch : 0.0);
                r.pz[i] = iz;
                r.out[i] = new Vec3d(ix, iy, iz);
            }
            return r;
        }

        void step(ClientWorld world, Vec3d p0, Vec3d p1, double segLen, double frameDt,
                  double timeSec, double phase, double windScale, double gravScale, List<Entity> entities, boolean overstretched) {
            accumulator += frameDt;
            int substeps = 0;
            while (accumulator >= FIXED_DT && substeps < 3) {
                accumulator -= FIXED_DT;
                substeps++;
                substep(world, p0, p1, segLen, FIXED_DT, timeSec, phase, windScale, gravScale, entities, overstretched);
            }
            // 每帧端点紧贴最新插值位置，保证与玩家手部/绝缘子零抖动对齐
            x[0] = p0.x; y[0] = p0.y; z[0] = p0.z;
            x[NODE_COUNT - 1] = p1.x; y[NODE_COUNT - 1] = p1.y; z[NODE_COUNT - 1] = p1.z;
        }

        private void substep(ClientWorld world, Vec3d p0, Vec3d p1, double segLen, double dt,
                             double timeSec, double phase, double windScale, double gravScale, List<Entity> entities, boolean overstretched) {
            double dt2 = dt * dt;
            // 风向随时间缓慢旋转变化
            double wx = Math.sin(timeSec * 1.15 + phase) * 1.15 * windScale;
            double wz = Math.cos(timeSec * 0.87 + phase * 1.3) * 0.95 * windScale;

            // 1. Verlet 速度积分（真实惯性 + 按材质密度标定的重力 + 风场扰动）
            for (int i = 1; i < NODE_COUNT - 1; i++) {
                double vx = (x[i] - px[i]) * DAMPING;
                double vy = (y[i] - py[i]) * DAMPING;
                double vz = (z[i] - pz[i]) * DAMPING;
                px[i] = x[i];
                py[i] = y[i];
                pz[i] = z[i];

                double t = (double) i / (NODE_COUNT - 1);
                double windMask = 4.0 * t * (1.0 - t);
                double tremor = overstretched ? Math.sin(timeSec * 45.0 + i * 1.7) * 6.5 : 0.0;

                x[i] += vx + (wx * windMask + tremor * 0.35) * dt2;
                y[i] += vy + (GRAVITY * gravScale + tremor * 0.5) * dt2;
                z[i] += vz + (wz * windMask - tremor * 0.35) * dt2;
            }

            // 2. 玩家/生物穿线物理推开（低垂导线被撞到会真实甩动！）
            if (!entities.isEmpty()) {
                for (Entity ent : entities) {
                    Box box = ent.getBoundingBox().expand(0.14);
                    Vec3d vel = ent.getVelocity();
                    for (int i = 1; i < NODE_COUNT - 1; i++) {
                        if (box.contains(x[i], y[i], z[i])) {
                            double cx = (box.minX + box.maxX) * 0.5;
                            double cz = (box.minZ + box.maxZ) * 0.5;
                            double dx = x[i] - cx;
                            double dz = z[i] - cz;
                            double len = Math.sqrt(dx * dx + dz * dz);
                            if (len < 1e-4) {
                                dx = 1.0; dz = 0.0; len = 1.0;
                            }
                            x[i] += (dx / len) * 0.08 + vel.x * 0.35;
                            z[i] += (dz / len) * 0.08 + vel.z * 0.35;
                            y[i] += vel.y * 0.15;
                        }
                    }
                }
            }

            // 3. 多轮 Jakobsen 距离约束 + 真实方块表面碰撞解算
            BlockPos.Mutable bp = new BlockPos.Mutable();
            for (int iter = 0; iter < CONSTRAINT_ITERS; iter++) {
                x[0] = p0.x; y[0] = p0.y; z[0] = p0.z;
                x[NODE_COUNT - 1] = p1.x; y[NODE_COUNT - 1] = p1.y; z[NODE_COUNT - 1] = p1.z;

                for (int i = 0; i < NODE_COUNT - 1; i++) {
                    double dx = x[i + 1] - x[i];
                    double dy = y[i + 1] - y[i];
                    double dz = z[i + 1] - z[i];
                    double d = Math.sqrt(dx * dx + dy * dy + dz * dz);
                    if (d < 1e-7) continue;
                    double diff = (d - segLen) / d;
                    if (i == 0) {
                        x[i + 1] -= dx * diff;
                        y[i + 1] -= dy * diff;
                        z[i + 1] -= dz * diff;
                    } else if (i + 1 == NODE_COUNT - 1) {
                        x[i] += dx * diff;
                        y[i] += dy * diff;
                        z[i] += dz * diff;
                    } else {
                        double half = diff * 0.5;
                        x[i] += dx * half;
                        y[i] += dy * half;
                        z[i] += dz * half;
                        x[i + 1] -= dx * half;
                        y[i + 1] -= dy * half;
                        z[i + 1] -= dz * half;
                    }
                }

                // 在最后 2 轮约束中执行方块碰撞投影，保证线体贴合屋檐/地面/机器表面绝不穿模
                if (iter >= CONSTRAINT_ITERS - 2) {
                    resolveBlockCollisions(world, bp);
                }
            }
        }

        private void resolveBlockCollisions(ClientWorld world, BlockPos.Mutable bp) {
            for (int i = 1; i < NODE_COUNT - 1; i++) {
                int bx = MathHelper.floor(x[i]);
                int by = MathHelper.floor(y[i]);
                int bz = MathHelper.floor(z[i]);
                bp.set(bx, by, bz);
                if (!world.isChunkLoaded(bx >> 4, bz >> 4)) continue;
                BlockState state = world.getBlockState(bp);
                if (state.isAir()) continue;
                VoxelShape shape = state.getCollisionShape(world, bp);
                if (shape.isEmpty()) continue;

                Box bb = shape.getBoundingBox().offset(bx, by, bz).expand(CABLE_RADIUS);
                if (!bb.contains(x[i], y[i], z[i])) continue;

                // 计算六向最小推出距离，优先向上托出（自然搭挂地面与屋顶边缘）
                double penTop = bb.maxY - y[i];
                double penBot = y[i] - bb.minY;
                double penWest = x[i] - bb.minX;
                double penEast = bb.maxX - x[i];
                double penNorth = z[i] - bb.minZ;
                double penSouth = bb.maxZ - z[i];

                // 略微偏向向上托起（*0.85），防止贴地导线被侧推抖动
                double minPen = penTop * 0.85;
                int axis = 0; // 0=+Y, 1=-Y, 2=-X, 3=+X, 4=-Z, 5=+Z
                if (penBot < minPen) { minPen = penBot; axis = 1; }
                if (penWest < minPen) { minPen = penWest; axis = 2; }
                if (penEast < minPen) { minPen = penEast; axis = 3; }
                if (penNorth < minPen) { minPen = penNorth; axis = 4; }
                if (penSouth < minPen) { axis = 5; }

                switch (axis) {
                    case 0 -> y[i] = bb.maxY + 0.002;
                    case 1 -> y[i] = bb.minY - 0.002;
                    case 2 -> x[i] = bb.minX - 0.002;
                    case 3 -> x[i] = bb.maxX + 0.002;
                    case 4 -> z[i] = bb.minZ - 0.002;
                    case 5 -> z[i] = bb.maxZ + 0.002;
                }
                // 表面接触摩擦：减缓切向滑移
                px[i] = MathHelper.lerp(0.35, px[i], x[i]);
                py[i] = MathHelper.lerp(0.35, py[i], y[i]);
                pz[i] = MathHelper.lerp(0.35, pz[i], z[i]);
            }
        }

        Vec3d[] toVecArray() {
            for (int i = 0; i < NODE_COUNT; i++) {
                out[i] = new Vec3d(x[i], y[i], z[i]);
            }
            return out;
        }
    }

    private WirePhysicsSim() {
    }
}
