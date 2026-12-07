package com.annihilation.aether.weapon;

import net.minecraft.component.DataComponentTypes;
import net.minecraft.component.type.NbtComponent;
import net.minecraft.entity.player.PlayerEntity;
import net.minecraft.entity.player.PlayerInventory;
import net.minecraft.item.ItemStack;
import net.minecraft.item.ItemUsageContext;
import net.minecraft.nbt.NbtCompound;
import net.minecraft.sound.SoundCategory;
import net.minecraft.sound.SoundEvents;
import net.minecraft.text.Text;
import net.minecraft.util.ActionResult;
import net.minecraft.util.Formatting;
import net.minecraft.util.math.BlockPos;
import net.minecraft.world.World;
import team.reborn.energy.api.EnergyStorage;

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

    /**
     * 统一且客户端/服务端对称的方块直充方法：
     * - 客户端检测到目标方块具备可抽取的 EnergyStorage 时即刻返回 ActionResult.SUCCESS，
     *   彻底阻止误触发武器右键技能与手部挥动不同步。
     */
    public static ActionResult tryChargeFromBlock(ItemUsageContext context, long capacity, String label, Formatting color) {
        PlayerEntity player = context.getPlayer();
        if (player == null || !player.isSneaking()) {
            return ActionResult.PASS;
        }
        World world = context.getWorld();
        BlockPos pos = context.getBlockPos();
        EnergyStorage storage = EnergyRecoveryCoreItem.findEnergyAt(world, pos, context.getSide());
        if (storage == null) {
            return ActionResult.PASS;
        }
        if (world.isClient()) {
            return ActionResult.SUCCESS;
        }
        ItemStack stack = context.getStack();
        long cur = getEnergy(stack);
        long need = capacity - cur;
        if (need <= 0) {
            player.sendMessage(Text.literal("⚡ " + label + "已满电 (" + cur + " / " + capacity + " E)")
                    .formatted(Formatting.GREEN), true);
            return ActionResult.SUCCESS;
        }
        long got = EnergyRecoveryCoreItem.pullFromStorage(storage, need);
        if (got > 0) {
            addEnergy(stack, got, capacity);
            world.playSound(null, pos, SoundEvents.BLOCK_BEACON_POWER_SELECT, SoundCategory.PLAYERS, 0.75f, 1.5f);
            player.sendMessage(Text.literal("⚡ " + label + "已充能 +" + got + " E (" + getEnergy(stack) + " / " + capacity + " E)")
                    .formatted(color), true);
        } else {
            player.sendMessage(Text.literal("⚠ 该供电端口当前无可用余电（建议使用【UEG 通用能量充能底座】站立快充）")
                    .formatted(Formatting.YELLOW), true);
        }
        return ActionResult.SUCCESS;
    }

    private AetherChargeHelper() {
    }
}
