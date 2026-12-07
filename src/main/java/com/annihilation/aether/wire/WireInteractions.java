package com.annihilation.aether.wire;

import net.minecraft.entity.player.PlayerEntity;
import net.minecraft.item.ItemStack;
import net.minecraft.util.Hand;
import net.minecraft.util.ItemActionResult;
import net.minecraft.util.math.BlockPos;
import net.minecraft.util.math.Direction;
import net.minecraft.world.World;

/**
 * 统一工程工具交互分发入口（拉线卷轴 + UEG 多功能工程调试拆解器）：
 * 供所有功能方块在 onUseWithItem 阶段优先拦截，杜绝误开 GUI 或误放方块。
 */
public final class WireInteractions {

    @FunctionalInterface
    public interface Handler {
        ItemActionResult handle(ItemStack stack, World world, BlockPos pos, PlayerEntity player, Hand hand);
    }

    @FunctionalInterface
    public interface WrenchHandler {
        ItemActionResult handle(ItemStack stack, World world, BlockPos pos, PlayerEntity player, Hand hand, Direction side);
    }

    private static volatile Handler spoolHandler;
    private static volatile WrenchHandler wrenchHandler;

    public static void setHandler(Handler h) {
        spoolHandler = h;
    }

    public static void setWrenchHandler(WrenchHandler h) {
        wrenchHandler = h;
    }

    public static boolean isWireSpool(ItemStack stack) {
        return stack != null && !stack.isEmpty() && (stack.getItem() instanceof UegWireSpoolMarker || stack.getItem() instanceof UegOmniWrenchMarker);
    }

    public static boolean isPureWireSpool(ItemStack stack) {
        return stack != null && !stack.isEmpty() && stack.getItem() instanceof UegWireSpoolMarker;
    }

    public static boolean isOmniWrench(ItemStack stack) {
        return stack != null && !stack.isEmpty() && stack.getItem() instanceof UegOmniWrenchMarker;
    }

    public static ItemActionResult handleUseOnNode(ItemStack stack, World world, BlockPos pos, PlayerEntity player, Hand hand) {
        return handleUseOnNode(stack, world, pos, player, hand, Direction.UP);
    }

    public static ItemActionResult handleUseOnNode(ItemStack stack, World world, BlockPos pos, PlayerEntity player, Hand hand, Direction side) {
        if (isOmniWrench(stack)) {
            WrenchHandler wh = wrenchHandler;
            if (wh != null) {
                return wh.handle(stack, world, pos, player, hand, side);
            }
            return ItemActionResult.PASS_TO_DEFAULT_BLOCK_INTERACTION;
        }
        Handler h = spoolHandler;
        if (h != null) {
            return h.handle(stack, world, pos, player, hand);
        }
        return ItemActionResult.PASS_TO_DEFAULT_BLOCK_INTERACTION;
    }

    /** 标记接口：由 UegWireSpoolItem 实现。 */
    public interface UegWireSpoolMarker {
    }

    /** 标记接口：由 UegOmniWrenchItem 实现。 */
    public interface UegOmniWrenchMarker {
    }

    private WireInteractions() {
    }
}
