package com.annihilation.Block.Machines;

import com.annihilation.Block.Machines.Entity.FissionReactorControllerBlockEntity;
import com.annihilation.registry.ModBlocks;
import net.minecraft.block.Block;
import net.minecraft.block.BlockState;
import net.minecraft.item.Item;
import net.minecraft.item.ItemStack;
import net.minecraft.item.Items;
import net.minecraft.server.network.ServerPlayerEntity;
import net.minecraft.text.Text;
import net.minecraft.util.math.BlockPos;
import net.minecraft.util.math.Direction;
import net.minecraft.util.math.Vec3i;
import net.minecraft.world.World;

import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

public final class FissionReactorBuilder {

    private record Placement(BlockPos pos, BlockState state, Item item) {
    }

    public static void tryBuild(ServerPlayerEntity player, World world, BlockPos controllerPos,
                                FissionReactorControllerBlockEntity reactor) {
        if (reactor.isFormed()) {
            player.sendMessage(Text.literal("反应堆已经成形"), false);
            return;
        }

        BlockPos origin = controllerPos;
        Direction facing = world.getBlockState(controllerPos).get(FissionReactorControllerBlock.FACING);
        List<Placement> placements = new ArrayList<>();
        String obstacle = null;

        for (int y = 0; y <= 11; y++) {
            int inset = y <= 1 ? 0 : (y <= 7 ? 1 : 2);
            int min = inset;
            int max = 15 - inset;
            for (int x = min; x <= max; x++) {
                for (int z = min; z <= max; z++) {
                    boolean cap = y == 0 || y == 11;
                    boolean ring = x == min || x == max || z == min || z == max;
                    if (!cap && !ring) {
                        continue;
                    }
                    if (x == 8 && y == 0 && z == 15) {
                        continue;
                    }

                    Block block = ModBlocks.REACTOR_CASING;
                    if (x == 5 && y == 2 && z == 14) {
                        block = ModBlocks.REACTOR_FUEL_PORT;
                    } else if (x == 5 && y == 2 && z == 1) {
                        block = ModBlocks.REACTOR_WASTE_PORT;
                    } else if (x == 8 && y == 6 && z == 1) {
                        block = ModBlocks.REACTOR_ENERGY_PORT;
                    } else if (x == 10 && y == 2 && z == 1) {
                        block = ModBlocks.COOLANT_PORT;
                    }

                    BlockPos pos = toWorld(origin, facing, x, y, z);
                    BlockState current = world.getBlockState(pos);
                    if (current.isOf(block)) {
                        continue;
                    }
                    placements.add(new Placement(pos, block.getDefaultState(), block.asItem()));
                }
            }
        }

        if (placements.isEmpty()) {
            player.sendMessage(Text.literal("没有需要放置的方块"), false);
            reactor.requestScan();
            return;
        }

        Map<Item, Integer> required = new LinkedHashMap<>();
        for (Placement placement : placements) {
            required.merge(placement.item(), 1, Integer::sum);
        }

        if (!player.isCreative()) {
            Map<Item, Integer> missing = new LinkedHashMap<>();
            for (Map.Entry<Item, Integer> entry : required.entrySet()) {
                int available = count(player, entry.getKey());
                if (available < entry.getValue()) {
                    missing.put(entry.getKey(), entry.getValue() - available);
                }
            }
            if (!missing.isEmpty()) {
                StringBuilder message = new StringBuilder("缺少材料：");
                boolean first = true;
                for (Map.Entry<Item, Integer> entry : missing.entrySet()) {
                    if (!first) {
                        message.append("，");
                    }
                    first = false;
                    message.append(entry.getKey().getName().getString())
                            .append(" ×").append(entry.getValue());
                }
                player.sendMessage(Text.literal(message.toString()), false);
                return;
            }
            for (Map.Entry<Item, Integer> entry : required.entrySet()) {
                consume(player, entry.getKey(), entry.getValue());
            }
        }

        for (Placement placement : placements) {
            world.setBlockState(placement.pos(), placement.state(), Block.NOTIFY_ALL);
        }
        reactor.requestScan();
        player.sendMessage(Text.literal("反应堆搭建完成"), false);
    }

    public static BlockPos toWorld(BlockPos controller, Direction facing, int x, int y, int z) {
        int dx = x - 8;
        int dy = y;
        int dz = z - 15;
        Vec3i forward = facing.getVector();
        Vec3i right = forward.crossProduct(new Vec3i(0, 1, 0));
        return controller
                .add(right.getX() * dx, dy, right.getZ() * dx)
                .add(forward.getX() * dz, 0, forward.getZ() * dz);
    }

    private static int count(ServerPlayerEntity player, Item item) {
        int total = 0;
        for (int i = 0; i < player.getInventory().size(); i++) {
            ItemStack stack = player.getInventory().getStack(i);
            if (stack.isOf(item)) {
                total += stack.getCount();
            }
        }
        return total;
    }

    private static void consume(ServerPlayerEntity player, Item item, int amount) {
        for (int i = 0; i < player.getInventory().size() && amount > 0; i++) {
            ItemStack stack = player.getInventory().getStack(i);
            if (!stack.isOf(item)) {
                continue;
            }
            int take = Math.min(amount, stack.getCount());
            stack.decrement(take);
            amount -= take;
        }
    }

    private FissionReactorBuilder() {
    }
}
