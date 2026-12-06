package com.annihilation.Block.Machines;

import net.minecraft.entity.effect.StatusEffectInstance;
import net.minecraft.entity.effect.StatusEffects;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.network.ServerPlayerEntity;
import net.minecraft.server.world.ServerWorld;
import net.minecraft.util.math.BlockPos;

import java.util.ArrayList;
import java.util.Iterator;
import java.util.List;

public final class ReactorPoisonScheduler {

    private record Task(ServerWorld world, BlockPos center, double radiusSq, long executeTick) {
    }

    private static final List<Task> TASKS = new ArrayList<>();

    public static void schedule(ServerWorld world, BlockPos center, float radius) {
        double radiusSq = (double) radius * radius;
        TASKS.add(new Task(world, center.toImmutable(), radiusSq, world.getTime() + 60L));
    }

    public static void tick(MinecraftServer server) {
        long now = server.getOverworld().getTime();
        Iterator<Task> iterator = TASKS.iterator();
        while (iterator.hasNext()) {
            Task task = iterator.next();
            if (now < task.executeTick()) {
                continue;
            }
            double cx = task.center().getX() + 0.5;
            double cy = task.center().getY() + 0.5;
            double cz = task.center().getZ() + 0.5;
            for (ServerPlayerEntity player : task.world().getPlayers()) {
                if (player.squaredDistanceTo(cx, cy, cz) <= task.radiusSq()) {
                    player.addStatusEffect(new StatusEffectInstance(StatusEffects.POISON, -1, 9));
                }
            }
            iterator.remove();
        }
    }

    private ReactorPoisonScheduler() {
    }
}
