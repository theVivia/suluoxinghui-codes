package com.annihilation.aether.weapon;

import net.minecraft.component.DataComponentTypes;
import net.minecraft.component.type.NbtComponent;
import net.minecraft.entity.player.PlayerEntity;
import net.minecraft.entity.player.PlayerInventory;
import net.minecraft.item.ItemStack;
import net.minecraft.nbt.NbtCompound;
import net.minecraft.util.math.BlockPos;

/**
 * 基于 Minecraft 1.21.1 DataComponentTypes.CUSTOM_DATA 的高维以太/电力（单位 E）随身储能工具类：
 * - 兼容空元造物炉组件完整复制与原版 NBT 存档；
 * - 武器释放技能时，优先从玩家背包/副手携带的《能量恢复接口 / 协议 / 传输》供能核心扣电，再扣武器内置电容。
 */
public final class AetherChargeHelper {

    private static final String KEY_ENERGY = "AetherEnergyE";
    private static final String KEY_BOUND_X = "BoundEnergyX";
    private static final String KEY_BOUND_Y = "BoundEnergyY";
    private static final String KEY_BOUND_Z = "BoundEnergyZ";
    private static final String KEY_BOUND_DIM = "BoundEnergyDim";

    public static long getEnergy(ItemStack stack) {
        NbtComponent comp = stack.get(DataComponentTypes.CUSTOM_DATA);
        if (comp == null) {
            return 0L;
        }
        return Math.max(0L, comp.copyNbt().getLong(KEY_ENERGY));
    }

    public static void setEnergy(ItemStack stack, long amount, long capacity) {
        long clamped = Math.max(0L, Math.min(capacity, amount));
        NbtComponent.set(DataComponentTypes.CUSTOM_DATA, stack, nbt -> nbt.putLong(KEY_ENERGY, clamped));
    }

    public static long addEnergy(ItemStack stack, long delta, long capacity) {
        long cur = getEnergy(stack);
        long next = Math.max(0L, Math.min(capacity, cur + delta));
        setEnergy(stack, next, capacity);
        return next - cur;
    }

    public static boolean tryConsume(PlayerEntity player, ItemStack weaponStack, long weaponCap, long cost) {
        if (player.isCreative()) {
            return true;
        }
        // 1. 优先从背包内的《能量恢复接口 / 协议 / 传输》抽电
        PlayerInventory inv = player.getInventory();
        long remaining = cost;
        for (int i = 0; i < inv.size() && remaining > 0; i++) {
            ItemStack s = inv.getStack(i);
            if (s.getItem() instanceof EnergyRecoveryCoreItem core) {
                long have = getEnergy(s);
                if (have > 0) {
                    long take = Math.min(have, remaining);
                    setEnergy(s, have - take, core.capacity());
                    remaining -= take;
                }
            }
        }
        if (remaining <= 0) {
            return true;
        }
        // 2. 差额从武器自身电容扣除
        long weaponHave = getEnergy(weaponStack);
        if (weaponHave < remaining) {
            return false;
        }
        setEnergy(weaponStack, weaponHave - remaining, weaponCap);
        return true;
    }

    public static void restorePlayerWeapons(PlayerEntity player, long amountE) {
        PlayerInventory inv = player.getInventory();
        long left = amountE;
        for (int i = 0; i < inv.size() && left > 0; i++) {
            ItemStack s = inv.getStack(i);
            if (s.getItem() instanceof EnergyRecoveryCoreItem core && core.refundsOnReaction()) {
                left -= addEnergy(s, left * 2, core.capacity());
            } else if (s.getItem() instanceof PoweredCombatItem pci) {
                left -= addEnergy(s, left, pci.maxEnergyCapacity());
            }
        }
    }

    public static void setBoundSource(ItemStack stack, BlockPos pos, String dimId) {
        NbtComponent.set(DataComponentTypes.CUSTOM_DATA, stack, nbt -> {
            nbt.putInt(KEY_BOUND_X, pos.getX());
            nbt.putInt(KEY_BOUND_Y, pos.getY());
            nbt.putInt(KEY_BOUND_Z, pos.getZ());
            nbt.putString(KEY_BOUND_DIM, dimId);
        });
    }

    public static BlockPos getBoundPos(ItemStack stack) {
        NbtComponent comp = stack.get(DataComponentTypes.CUSTOM_DATA);
        if (comp == null) {
            return null;
        }
        NbtCompound nbt = comp.copyNbt();
        if (!nbt.contains(KEY_BOUND_DIM)) {
            return null;
        }
        return new BlockPos(nbt.getInt(KEY_BOUND_X), nbt.getInt(KEY_BOUND_Y), nbt.getInt(KEY_BOUND_Z));
    }

    public static String getBoundDim(ItemStack stack) {
        NbtComponent comp = stack.get(DataComponentTypes.CUSTOM_DATA);
        if (comp == null) {
            return null;
        }
        NbtCompound nbt = comp.copyNbt();
        return nbt.contains(KEY_BOUND_DIM) ? nbt.getString(KEY_BOUND_DIM) : null;
    }

    private AetherChargeHelper() {
    }
}
