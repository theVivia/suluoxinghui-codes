package com.annihilation.Block.Machines;

import net.minecraft.block.BlockState;
import net.minecraft.block.Blocks;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.world.ServerWorld;
import net.minecraft.util.math.BlockPos;

import java.util.ArrayList;
import java.util.Arrays;
import java.util.Iterator;
import java.util.List;

/**
 * 严格球形、按距离由近到远、分批清空。
 * 每个 tick 只处理固定数量，避免一次性清空数亿格导致服务端卡死。
 */
public final class ReactorSphereClearScheduler {

    private static final int BLOCKS_PER_TICK = 50_000;

    private static final List<Task> TASKS = new ArrayList<>();

    public static void schedule(ServerWorld world, BlockPos center, int radius) {
        TASKS.add(new Task(world, center.toImmutable(), radius));
    }

    public static void tick(MinecraftServer server) {
        if (TASKS.isEmpty()) {
            return;
        }
        Iterator<Task> iterator = TASKS.iterator();
        while (iterator.hasNext()) {
            Task task = iterator.next();
            task.process(BLOCKS_PER_TICK);
            if (task.done) {
                iterator.remove();
            }
        }
    }

    private static final class Task {
        private final ServerWorld world;
        private final int[] xs;
        private final int[] ys;
        private final int[] zs;
        private final long[] order;
        private final BlockPos.Mutable cursor = new BlockPos.Mutable();
        private final BlockState air = Blocks.AIR.getDefaultState();

        private int index;
        private boolean done;

        private Task(ServerWorld world, BlockPos center, int radius) {
            this.world = world;
            int radiusSq = radius * radius;
            int minY = Math.max(world.getBottomY(), center.getY() - radius);
            int maxY = Math.min(world.getTopY() - 1, center.getY() + radius);

            int count = 0;
            for (int dy = -radius; dy <= radius; dy++) {
                int y = center.getY() + dy;
                if (y < minY || y > maxY) {
                    continue;
                }
                for (int dz = -radius; dz <= radius; dz++) {
                    for (int dx = -radius; dx <= radius; dx++) {
                        if (dx * dx + dy * dy + dz * dz <= radiusSq) {
                            count++;
                        }
                    }
                }
            }

            this.xs = new int[count];
            this.ys = new int[count];
            this.zs = new int[count];
            this.order = new long[count];

            int i = 0;
            for (int dy = -radius; dy <= radius; dy++) {
                int y = center.getY() + dy;
                if (y < minY || y > maxY) {
                    continue;
                }
                for (int dz = -radius; dz <= radius; dz++) {
                    for (int dx = -radius; dx <= radius; dx++) {
                        int distance = dx * dx + dy * dy + dz * dz;
                        if (distance > radiusSq) {
                            continue;
                        }
                        xs[i] = center.getX() + dx;
                        ys[i] = y;
                        zs[i] = center.getZ() + dz;
                        order[i] = ((long) distance << 32) | (i & 0xFFFFFFFFL);
                        i++;
                    }
                }
            }
            Arrays.sort(order);
        }

        private void process(int budget) {
            while (budget > 0 && index < order.length) {
                int i = (int) (order[index] & 0xFFFFFFFFL);
                cursor.set(xs[i], ys[i], zs[i]);
                BlockState current = world.getBlockState(cursor);
                if (current.getBlock().getHardness() >= 0.0f) {
                    world.setBlockState(cursor, air, 1);
                }
                index++;
                budget--;
            }
            if (index >= order.length) {
                done = true;
            }
        }
    }

    private ReactorSphereClearScheduler() {
    }
}
