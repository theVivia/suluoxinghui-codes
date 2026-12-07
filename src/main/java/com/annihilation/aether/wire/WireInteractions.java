package com.annihilation.aether.wire;

import net.minecraft.entity.player.PlayerEntity;
import net.minecraft.item.ItemStack;
import net.minecraft.util.Hand;
import net.minecraft.util.ItemActionResult;
import net.minecraft.util.math.BlockPos;
import net.minecraft.world.World;

/**
 * 统一架空导线拉线交互分发入口（供所有电力方块 onUseWithItem 优先拦截，避免误开 GUI）。
 */
public final class WireInteractions {

    @FunctionalInterface
    public interface Handler {
        ItemActionResult handle(ItemStack stack, World world, BlockPos pos, PlayerEntity player, Hand hand);
    }

    private static volatile Handler handler;

    public static void setHandler(Handler h) {
        handler = h;
    }

    public static boolean isWireSpool(ItemStack stack) {
        return stack != null && !stack.isEmpty() && stack.getItem() instanceof UegWireSpoolMarker;
    }

    public static ItemActionResult handleUseOnNode(ItemStack stack, World world, BlockPos pos, PlayerEntity player, Hand hand) {
        Handler h = handler;
        if (h != null) {
            return h.handle(stack, world, pos, player, hand);
        }
        return ItemActionResult.PASS_TO_DEFAULT_BLOCK_INTERACTION;
    }

    /** 标记接口：由 UegWireSpoolItem 实现，供所有电力方块零耦合识别拉线卷轴。 */
    public interface UegWireSpoolMarker {
    }

    private WireInteractions() {
    }
}
