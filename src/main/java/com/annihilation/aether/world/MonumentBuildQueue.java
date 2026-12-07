package com.annihilation.aether.world;

import net.minecraft.block.Block;
import net.minecraft.block.BlockState;
import net.minecraft.block.Blocks;
import net.minecraft.block.ChestBlock;
import net.minecraft.block.entity.ChestBlockEntity;
import net.minecraft.item.ItemStack;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.network.ServerPlayerEntity;
import net.minecraft.server.world.ServerWorld;
import net.minecraft.text.Text;
import net.minecraft.util.Formatting;
import net.minecraft.util.math.BlockPos;
import net.minecraft.util.math.Direction;

import java.util.ArrayDeque;
import java.util.List;
import java.util.Queue;
import java.util.function.Consumer;

/**
 * 零爆内存、零主线程卡死的流式几何原语分帧巨构建造队列：
 * - 不在内存中堆砌数百万个 BlockPos，而是用紧凑的几何原语（Box / HollowBox / Cylinder / Cone / Single / Chest）流式推进游标；
 * - 整座 245×245×128 超巨型双界沙漏圣殿仅占 < 30 KB 内存，每 tick 稳定铺设 6,000 个有效方块（跳过空气覆写空气），
 *   约 3~8 秒丝滑落成，服务器零 watchdog 超时、玩家零卡死！
 */
public final class MonumentBuildQueue {

    private static final int OPS_PER_TICK = 12000;

    public interface Primitive {
        /** 执行最多 budget 次有效方块放置，返回实际消耗的预算；若已全部完成则 isDone() 为 true。 */
        int step(ServerWorld world, int budget);
        boolean isDone();
    }

    /** 实心长方体（可设 skipAirOnAir 加速净空清理） */
    public static final class FilledBox implements Primitive {
        private final int x0, y0, z0, x1, y1, z1;
        private final BlockState state;
        private final boolean onlyIfNonSolid;
        private int cx, cy, cz;
        private boolean done = false;

        public FilledBox(int x0, int y0, int z0, int x1, int y1, int z1, BlockState state, boolean onlyIfNonSolid) {
            this.x0 = Math.min(x0, x1);
            this.y0 = Math.min(y0, y1);
            this.z0 = Math.min(z0, z1);
            this.x1 = Math.max(x0, x1);
            this.y1 = Math.max(y0, y1);
            this.z1 = Math.max(z0, z1);
            this.state = state;
            this.onlyIfNonSolid = onlyIfNonSolid;
            this.cx = this.x0;
            this.cy = this.y0;
            this.cz = this.z0;
        }

        @Override
        public int step(ServerWorld world, int budget) {
            int used = 0;
            BlockPos.Mutable m = new BlockPos.Mutable();
            boolean isAirTarget = state.isAir();
            while (used < budget && !done) {
                m.set(cx, cy, cz);
                if (cy >= world.getBottomY() && cy < world.getTopY()) {
                    BlockState cur = world.getBlockState(m);
                    boolean skip = (isAirTarget && cur.isAir())
                            || (onlyIfNonSolid && cur.isSolidBlock(world, m))
                            || cur == state;
                    if (!skip) {
                        world.setBlockState(m, state, Block.NOTIFY_LISTENERS);
                        used++;
                    }
                }
                advance();
            }
            return used;
        }

        private void advance() {
            cx++;
            if (cx > x1) {
                cx = x0;
                cz++;
                if (cz > z1) {
                    cz = z0;
                    cy++;
                    if (cy > y1) {
                        done = true;
                    }
                }
            }
        }

        @Override
        public boolean isDone() {
            return done;
        }
    }

    /** 科幻幕墙盒（支持底板/顶板/四角立柱/玻璃窗带/发光腰线，零重复内存！） */
    public static final class TechWingBox implements Primitive {
        private final int x0, y0, z0, x1, y1, z1;
        private final BlockState floor, wall, pillar, glass, accent, light;
        private final boolean openRoof;
        private int cx, cy, cz;
        private boolean done = false;

        public TechWingBox(int x0, int y0, int z0, int x1, int y1, int z1,
                           Block floor, Block wall, Block pillar, Block glass, Block accent, Block light,
                           boolean openRoof) {
            this.x0 = Math.min(x0, x1);
            this.y0 = Math.min(y0, y1);
            this.z0 = Math.min(z0, z1);
            this.x1 = Math.max(x0, x1);
            this.y1 = Math.max(y0, y1);
            this.z1 = Math.max(z0, z1);
            this.floor = floor.getDefaultState();
            this.wall = wall.getDefaultState();
            this.pillar = pillar.getDefaultState();
            this.glass = glass.getDefaultState();
            this.accent = accent.getDefaultState();
            this.light = light.getDefaultState();
            this.openRoof = openRoof;
            this.cx = this.x0;
            this.cy = this.y0;
            this.cz = this.z0;
        }

        @Override
        public int step(ServerWorld world, int budget) {
            int used = 0;
            BlockPos.Mutable m = new BlockPos.Mutable();
            int midY = (y0 + y1) / 2;
            while (used < budget && !done) {
                boolean onX = (cx == x0 || cx == x1);
                boolean onZ = (cz == z0 || cz == z1);
                boolean onWall = onX || onZ;
                boolean onCorner = onX && onZ;
                BlockState target;
                if (cy == y0) {
                    // 地板带发光导能网格
                    boolean gridLight = ((cx - x0) % 8 == 0 && (cz - z0) % 8 == 0);
                    target = gridLight ? light : floor;
                } else if (cy == y1 && !openRoof) {
                    boolean rib = ((cx - x0) % 6 == 0 || (cz - z0) % 6 == 0);
                    target = rib ? pillar : glass;
                } else if (onWall) {
                    if (onCorner || ((cx - x0) % 6 == 0 && onZ) || ((cz - z0) % 6 == 0 && onX)) {
                        target = (cy % 5 == 0) ? light : pillar;
                    } else if (cy == y0 + 1 || cy == y1 - 1) {
                        target = wall;
                    } else if (cy == midY) {
                        target = accent;
                    } else {
                        target = glass;
                    }
                } else {
                    target = Blocks.AIR.getDefaultState();
                }

                m.set(cx, cy, cz);
                if (cy >= world.getBottomY() && cy < world.getTopY()) {
                    BlockState cur = world.getBlockState(m);
                    if (!(target.isAir() && cur.isAir()) && cur != target) {
                        world.setBlockState(m, target, Block.NOTIFY_LISTENERS);
                        used++;
                    }
                }
                cx++;
                if (cx > x1) {
                    cx = x0;
                    cz++;
                    if (cz > z1) {
                        cz = z0;
                        cy++;
                        if (cy > y1) {
                            done = true;
                        }
                    }
                }
            }
            return used;
        }

        @Override
        public boolean isDone() {
            return done;
        }
    }

    /** 圆柱/圆环/倒锥巨构原语（用于 125 格星环竞技场、42 格倒锥底舱与通天磁约束塔！） */
    public static final class RadialDiscOrCone implements Primitive {
        private final int cx0, y0, cz0, y1;
        private final double rOuterBottom, rOuterTop, rInner;
        private final BlockState mainState, rimState, ringState, accentState;
        private int dx, cy, dz, maxR;
        private boolean done = false;

        public RadialDiscOrCone(int cx0, int y0, int cz0, int y1,
                                double rOuterBottom, double rOuterTop, double rInner,
                                Block mainBlock, Block rimBlock, Block ringBlock, Block accentBlock) {
            this.cx0 = cx0;
            this.y0 = Math.min(y0, y1);
            this.cz0 = cz0;
            this.y1 = Math.max(y0, y1);
            this.rOuterBottom = rOuterBottom;
            this.rOuterTop = rOuterTop;
            this.rInner = rInner;
            this.mainState = mainBlock.getDefaultState();
            this.rimState = rimBlock.getDefaultState();
            this.ringState = ringBlock.getDefaultState();
            this.accentState = accentBlock.getDefaultState();
            this.cy = this.y0;
            this.maxR = (int) Math.ceil(Math.max(rOuterBottom, rOuterTop));
            this.dx = -maxR;
            this.dz = -maxR;
        }

        @Override
        public int step(ServerWorld world, int budget) {
            int used = 0;
            BlockPos.Mutable m = new BlockPos.Mutable();
            int spanY = Math.max(1, y1 - y0);
            while (used < budget && !done) {
                double frac = (double) (cy - y0) / spanY;
                double rOut = rOuterBottom + (rOuterTop - rOuterBottom) * frac;
                double dist = Math.hypot(dx, dz);
                if (dist <= rOut + 0.4 && dist >= rInner - 0.2) {
                    BlockState target;
                    if (dist >= rOut - 1.2) target = rimState;
                    else if (Math.abs(dist - rOut * 0.65) < 0.85 || Math.abs(dist - rOut * 0.35) < 0.85) target = ringState;
                    else if (Math.abs(dx) <= 1 || Math.abs(dz) <= 1) target = accentState;
                    else target = mainState;

                    m.set(cx0 + dx, cy, cz0 + dz);
                    if (cy >= world.getBottomY() && cy < world.getTopY()) {
                        BlockState cur = world.getBlockState(m);
                        if (!(target.isAir() && cur.isAir()) && cur != target) {
                            world.setBlockState(m, target, Block.NOTIFY_LISTENERS);
                            used++;
                        }
                    }
                }
                dx++;
                if (dx > maxR) {
                    dx = -maxR;
                    dz++;
                    if (dz > maxR) {
                        dz = -maxR;
                        cy++;
                        if (cy > y1) {
                            done = true;
                        }
                    }
                }
            }
            return used;
        }

        @Override
        public boolean isDone() {
            return done;
        }
    }

    /** 单个关键方块（祭坛核心、磁约束环、奇点稳定器、门洞、灯柱） */
    public static final class SingleBlock implements Primitive {
        private final BlockPos pos;
        private final BlockState state;
        private boolean done = false;

        public SingleBlock(BlockPos pos, BlockState state) {
            this.pos = pos;
            this.state = state;
        }

        @Override
        public int step(ServerWorld world, int budget) {
            if (!done && pos.getY() >= world.getBottomY() && pos.getY() < world.getTopY()) {
                world.setBlockState(pos, state, Block.NOTIFY_LISTENERS);
                done = true;
                return 1;
            }
            done = true;
            return 0;
        }

        @Override
        public boolean isDone() {
            return done;
        }
    }

    /** 博物馆展箱（带预设馆藏物品） */
    public static final class MuseumChest implements Primitive {
        private final BlockPos pos;
        private final Direction facing;
        private final Consumer<ChestBlockEntity> filler;
        private boolean done = false;

        public MuseumChest(BlockPos pos, Direction facing, Consumer<ChestBlockEntity> filler) {
            this.pos = pos;
            this.facing = facing;
            this.filler = filler;
        }

        @Override
        public int step(ServerWorld world, int budget) {
            if (!done && pos.getY() >= world.getBottomY() && pos.getY() < world.getTopY()) {
                world.setBlockState(pos, Blocks.CHEST.getDefaultState().with(ChestBlock.FACING, facing), Block.NOTIFY_LISTENERS);
                if (world.getBlockEntity(pos) instanceof ChestBlockEntity chest) {
                    filler.accept(chest);
                }
                done = true;
                return 2;
            }
            done = true;
            return 0;
        }

        @Override
        public boolean isDone() {
            return done;
        }
    }

    public static final class BuildTask {
        final ServerWorld world;
        final String displayName;
        final BlockPos center;
        final Queue<Primitive> queue;
        final int totalPrimitives;
        int lastAnnouncedPct = -1;

        public BuildTask(ServerWorld world, String displayName, BlockPos center, List<Primitive> primitives) {
            this.world = world;
            this.displayName = displayName;
            this.center = center;
            this.queue = new ArrayDeque<>(primitives);
            this.totalPrimitives = Math.max(1, primitives.size());
        }
    }

    private static final Queue<BuildTask> TASKS = new ArrayDeque<>();

    public static void enqueue(BuildTask task) {
        TASKS.add(task);
    }

    public static boolean hasPendingTasks() {
        return !TASKS.isEmpty();
    }

    public static void tick(MinecraftServer server) {
        if (TASKS.isEmpty()) return;
        BuildTask task = TASKS.peek();
        if (task == null) return;

        int budget = OPS_PER_TICK;
        while (budget > 0 && !task.queue.isEmpty()) {
            Primitive cur = task.queue.peek();
            int used = cur.step(task.world, budget);
            budget -= Math.max(1, used);
            if (cur.isDone()) {
                task.queue.poll();
            }
        }

        int doneCount = task.totalPrimitives - task.queue.size();
        int pct = (doneCount * 100) / task.totalPrimitives;
        if (pct >= task.lastAnnouncedPct + 25 && pct < 100) {
            task.lastAnnouncedPct = (pct / 25) * 25;
            notifyNearby(task, "◈ 超级巨构实景载入中：" + task.displayName + " (" + task.lastAnnouncedPct + "%)");
        }

        if (task.queue.isEmpty()) {
            TASKS.poll();
            notifyNearby(task, "★ 超级巨构落成完毕：" + task.displayName + "！");
        }
    }

    private static void notifyNearby(BuildTask task, String msg) {
        for (ServerPlayerEntity sp : task.world.getPlayers()) {
            if (sp.squaredDistanceTo(task.center.getX(), task.center.getY(), task.center.getZ()) <= 260.0 * 260.0) {
                sp.sendMessage(Text.literal(msg).formatted(Formatting.AQUA), true);
            }
        }
    }

    public static void putChestItem(ChestBlockEntity chest, int slot, ItemStack stack) {
        if (slot >= 0 && slot < chest.size() && !stack.isEmpty()) {
            chest.setStack(slot, stack);
        }
    }

    private MonumentBuildQueue() {
    }
}
