package com.annihilation.aether.wire;

import net.minecraft.entity.player.PlayerEntity;
import net.minecraft.item.Item;
import net.minecraft.item.ItemStack;
import net.minecraft.registry.Registries;
import net.minecraft.util.Identifier;
import net.minecraft.util.ItemScatterer;
import net.minecraft.world.World;
import org.jetbrains.annotations.Nullable;

import java.util.ArrayList;
import java.util.List;

/**
 * 全 19 种线圈 1-to-1 消耗与原种退还工具：
 * 1) 副手持有任意线圈时，直接优先使用副手对应的导线规格；
 * 2) 若卷轴锁定了某种线圈规格，严格匹配该线圈；
 * 3) AUTO 模式下自动选取背包内已持有的最高阶线圈；
 * 4) 拆除导线或拆塔时，100% 原样退还拉设该线时消耗的同种线圈！
 */
public final class WireCoilHelper {

    public record ResolvedCoil(WireTier tier, Item coilItem, int availableCount) {
    }

    public static @Nullable ResolvedCoil resolveForPlayer(PlayerEntity player, int lockedTierLevel) {
        if (player == null) return null;

        // 1. 副手持有任意线圈 -> 直观直接指定该种导线！
        ItemStack off = player.getOffHandStack();
        if (!off.isEmpty()) {
            WireTier offTier = WireTier.tierForCoil(off.getItem());
            if (offTier != null) {
                int cnt = player.isCreative() ? 999 : countCoilsOfTier(player, offTier);
                return new ResolvedCoil(offTier, offTier.coilItem(), cnt);
            }
        }

        if (player.isCreative()) {
            WireTier tier = (lockedTierLevel >= 1 && lockedTierLevel <= WireTier.VALUES.length)
                    ? WireTier.byLevel(lockedTierLevel)
                    : WireTier.STEEL;
            return new ResolvedCoil(tier, tier.coilItem(), 999);
        }

        // 2. 卷轴手动锁定指定线圈规格
        if (lockedTierLevel >= 1 && lockedTierLevel <= WireTier.VALUES.length) {
            WireTier tier = WireTier.byLevel(lockedTierLevel);
            return new ResolvedCoil(tier, tier.coilItem(), countCoilsOfTier(player, tier));
        }

        // 3. AUTO：选取背包内已持有的最高阶线圈
        for (int idx = WireTier.VALUES.length - 1; idx >= 0; idx--) {
            WireTier tier = WireTier.VALUES[idx];
            int count = countCoilsOfTier(player, tier);
            if (count > 0) {
                return new ResolvedCoil(tier, tier.coilItem(), count);
            }
        }
        return new ResolvedCoil(WireTier.COPPER, WireTier.COPPER.coilItem(), 0);
    }

    /** 列出玩家背包里当前实际拥有的所有线圈档位（供卷轴潜行右键空气快速切换，不必空按 19 次）。 */
    public static List<WireTier> listOwnedTiers(PlayerEntity player) {
        List<WireTier> out = new ArrayList<>();
        if (player == null) return out;
        if (player.isCreative()) {
            for (WireTier t : WireTier.VALUES) out.add(t);
            return out;
        }
        for (WireTier t : WireTier.VALUES) {
            if (countCoilsOfTier(player, t) > 0) {
                out.add(t);
            }
        }
        return out;
    }

    public static int countCoilsOfTier(PlayerEntity player, WireTier tier) {
        if (player == null || tier == null) return 0;
        Item target = tier.coilItem();
        int total = 0;
        var inv = player.getInventory();
        for (int i = 0; i < inv.size(); i++) {
            ItemStack st = inv.getStack(i);
            if (st.isOf(target)) {
                total += st.getCount();
            }
        }
        return total;
    }

    public static @Nullable Identifier consumeCoilsOfTier(PlayerEntity player, WireTier tier, int needed) {
        if (tier == null) return null;
        if (needed <= 0 || player == null || player.isCreative()) {
            return tier.coilId();
        }
        if (countCoilsOfTier(player, tier) < needed) {
            return null;
        }
        int left = needed;
        Item target = tier.coilItem();
        var inv = player.getInventory();
        for (int i = 0; i < inv.size() && left > 0; i++) {
            ItemStack st = inv.getStack(i);
            if (st.isOf(target)) {
                int take = Math.min(left, st.getCount());
                st.decrement(take);
                left -= take;
            }
        }
        return left == 0 ? tier.coilId() : null;
    }

    public static void refundExactCoil(World world, double x, double y, double z,
                                       @Nullable PlayerEntity player, Identifier coilItemId, WireTier fallbackTier, int count) {
        if (count <= 0) return;
        if (player != null && player.isCreative()) return;
        Item item = coilItemId != null && Registries.ITEM.containsId(coilItemId)
                ? Registries.ITEM.get(coilItemId)
                : fallbackTier.coilItem();
        ItemStack stack = new ItemStack(item, count);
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
