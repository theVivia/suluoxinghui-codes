package com.annihilation.aether.wire;

import com.annihilation.aether.registry.AetherItems;
import com.annihilation.registry.ModItems;
import net.minecraft.entity.player.PlayerEntity;
import net.minecraft.item.Item;
import net.minecraft.item.ItemStack;
import net.minecraft.util.ItemScatterer;
import net.minecraft.world.World;

import java.util.List;

/**
 * 架空拉线线圈消耗与退还校验工具：
 * 优先消耗低阶铜/铁线圈，兼容全系金属/合金/以太/超导线圈；拆除导线或拆塔时原数退还铜线圈。
 */
public final class WireCoilHelper {

    private static List<Item> cachedPriority;

    private static List<Item> coilPriority() {
        if (cachedPriority == null) {
            cachedPriority = List.of(
                    ModItems.COPPER_COIL,
                    ModItems.IRON_COIL,
                    ModItems.GOLD_COIL,
                    ModItems.ALUMINIUM_COIL,
                    ModItems.STEEL_COIL,
                    ModItems.TUNGSTEN_COIL,
                    ModItems.THUNDERVEIN_ALLOY_COIL,
                    ModItems.DUSKSHADE_ALLOY_COIL,
                    ModItems.STARHEART_ALLOY_COIL,
                    ModItems.VOIDREACH_ALLOY_COIL,
                    AetherItems.AETHER_COIL,
                    AetherItems.SUPERCONDUCTING_COIL,
                    ModItems.ANNIHILATION_ALLOY_COIL
            );
        }
        return cachedPriority;
    }

    public static boolean isWireCoil(ItemStack stack) {
        if (stack == null || stack.isEmpty()) return false;
        return coilPriority().contains(stack.getItem());
    }

    public static int countAvailableCoils(PlayerEntity player) {
        if (player == null) return 0;
        int total = 0;
        var inv = player.getInventory();
        for (int i = 0; i < inv.size(); i++) {
            ItemStack st = inv.getStack(i);
            if (isWireCoil(st)) {
                total += st.getCount();
            }
        }
        return total;
    }

    public static boolean consumeCoils(PlayerEntity player, int needed) {
        if (needed <= 0 || player == null || player.isCreative()) {
            return true;
        }
        if (countAvailableCoils(player) < needed) {
            return false;
        }
        int left = needed;
        var inv = player.getInventory();
        for (Item coilItem : coilPriority()) {
            if (left <= 0) break;
            for (int i = 0; i < inv.size() && left > 0; i++) {
                ItemStack st = inv.getStack(i);
                if (st.isOf(coilItem)) {
                    int take = Math.min(left, st.getCount());
                    st.decrement(take);
                    left -= take;
                }
            }
        }
        return left == 0;
    }

    public static void refundCoils(World world, double x, double y, double z, PlayerEntity player, int count) {
        if (count <= 0) return;
        if (player != null && player.isCreative()) return;
        ItemStack stack = new ItemStack(ModItems.COPPER_COIL, count);
        if (player != null) {
            if (!player.getInventory().insertStack(stack)) {
                player.dropItem(stack, false);
            }
        } else {
            ItemScatterer.spawn(world, x, y, z, stack);
        }
    }

    private WireCoilHelper() {
    }
}
