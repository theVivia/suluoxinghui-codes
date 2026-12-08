package com.annihilation.aether.weapon;

import net.fabricmc.fabric.api.transfer.v1.transaction.Transaction;
import net.minecraft.entity.Entity;
import net.minecraft.entity.player.PlayerEntity;
import net.minecraft.item.Item;
import net.minecraft.item.ItemStack;
import net.minecraft.item.ItemUsageContext;
import net.minecraft.item.tooltip.TooltipType;
import net.minecraft.registry.RegistryKey;
import net.minecraft.registry.RegistryKeys;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.world.ServerWorld;
import net.minecraft.sound.SoundCategory;
import net.minecraft.sound.SoundEvents;
import net.minecraft.text.Text;
import net.minecraft.util.ActionResult;
import net.minecraft.util.Formatting;
import net.minecraft.util.Identifier;
import net.minecraft.util.math.BlockPos;
import net.minecraft.util.math.Direction;
import net.minecraft.util.math.MathHelper;
import net.minecraft.world.World;
import team.reborn.energy.api.EnergyStorage;

import java.util.List;

/**
 * 对应武器表第 18 行括号标注的（以太）三件套：
 * - 《能量恢复接口》(E3): 1,000,000 E 便携以太电容，自动为背包内全系武器回充
 * - 《能量恢复协议》(E4): 10,000,000 E 战术矩阵，触发 55 双元素反应时双倍回收溢散以太能
 * - 《能量恢复传输》(E5): 100,000,000 E 跨维无线供能终端，潜行右键任意供电方块即可跨维度无线抽电！
 */
public class EnergyRecoveryCoreItem extends Item implements PoweredCombatItem {

    private final int tier;
    private final long capacity;

    public EnergyRecoveryCoreItem(int tier, long capacity, Settings settings) {
        super(settings.maxCount(1));
        this.tier = tier;
        this.capacity = capacity;
    }

    public long capacity() {
        return capacity;
    }

    @Override
    public long maxEnergyCapacity() {
        return capacity;
    }

    public boolean refundsOnReaction() {
        return tier >= 2;
    }

    public boolean supportsWirelessLink() {
        return tier >= 3;
    }

    @Override
    public ActionResult useOnBlock(ItemUsageContext context) {
        World world = context.getWorld();
        BlockPos pos = context.getBlockPos();
        PlayerEntity player = context.getPlayer();
        ItemStack stack = context.getStack();
        if (player == null) {
            return ActionResult.PASS;
        }
        EnergyStorage storage = findEnergyAt(world, pos, context.getSide());
        if (storage == null) {
            return ActionResult.PASS;
        }
        if (world.isClient()) {
            return ActionResult.SUCCESS;
        }
        if (supportsWirelessLink() && player.isSneaking()) {
            String dimId = world.getRegistryKey().getValue().toString();
            AetherChargeHelper.setBoundSource(stack, pos, dimId);
            long pulled = pullFromStorage(storage, capacity - AetherChargeHelper.getEnergy(stack));
            if (pulled > 0) {
                AetherChargeHelper.addEnergy(stack, pulled, capacity);
            }
            world.playSound(null, pos, SoundEvents.BLOCK_END_PORTAL_FRAME_FILL, SoundCategory.PLAYERS, 1.0f, 1.4f);
            player.sendMessage(Text.literal("◈ 跨维以太无线链路已锚定 -> [" + dimId + " @ " + pos.toShortString() + "]")
                    .formatted(Formatting.LIGHT_PURPLE, Formatting.BOLD), true);
            return ActionResult.SUCCESS;
        }
        long need = capacity - AetherChargeHelper.getEnergy(stack);
        if (need <= 0) {
            player.sendMessage(Text.literal("⚡ 以太供能核心已满能 (" + capacity + " E)")
                    .formatted(Formatting.GREEN), true);
            return ActionResult.SUCCESS;
        }
        long pulled = pullFromStorage(storage, need);
        if (pulled > 0) {
            AetherChargeHelper.addEnergy(stack, pulled, capacity);
            world.playSound(null, pos, SoundEvents.BLOCK_BEACON_POWER_SELECT, SoundCategory.PLAYERS, 0.8f, 1.5f);
            player.sendMessage(Text.literal("⚡ 以太快充 +" + pulled + " E (" + AetherChargeHelper.getEnergy(stack) + " / " + capacity + " E)")
                    .formatted(Formatting.AQUA), true);
        } else {
            player.sendMessage(Text.literal("⚠ 该供能口当前无余能（推荐站上【UEG 通用能量充能底座】快充）")
                    .formatted(Formatting.YELLOW), true);
        }
        return ActionResult.SUCCESS;
    }

    @Override
    public void inventoryTick(ItemStack stack, World world, Entity entity, int slot, boolean selected) {
        if (world.isClient() || !(entity instanceof PlayerEntity player) || (world.getTime() % 10 != 0)) {
            return;
        }
        // 1. 若为《能量恢复传输》且绑定了远端电源，跨维度无线拉取电力
        if (supportsWirelessLink() && world instanceof ServerWorld sw) {
            long need = capacity - AetherChargeHelper.getEnergy(stack);
            if (need > 0) {
                String dimStr = AetherChargeHelper.getBoundDim(stack);
                BlockPos boundPos = AetherChargeHelper.getBoundPos(stack);
                if (dimStr != null && boundPos != null) {
                    MinecraftServer srv = sw.getServer();
                    ServerWorld targetWorld = srv.getWorld(RegistryKey.of(RegistryKeys.WORLD, Identifier.of(dimStr)));
                    if (targetWorld != null && targetWorld.isChunkLoaded(boundPos.getX() >> 4, boundPos.getZ() >> 4)) {
                        EnergyStorage remote = findEnergyAt(targetWorld, boundPos, Direction.UP);
                        if (remote != null) {
                            long pulled = pullFromStorage(remote, Math.min(need, 500_000L));
                            if (pulled > 0) {
                                AetherChargeHelper.addEnergy(stack, pulled, capacity);
                            }
                        }
                    }
                }
            }
        }

        // 2. 自动为玩家背包内所有充能神兵补电
        long have = AetherChargeHelper.getEnergy(stack);
        if (have <= 0) {
            return;
        }
        long transferRate = tier == 1 ? 5_000L : (tier == 2 ? 40_000L : 500_000L);
        for (int i = 0; i < player.getInventory().size() && have > 0; i++) {
            ItemStack other = player.getInventory().getStack(i);
            if (other != stack && other.getItem() instanceof PoweredCombatItem weapon
                    && !(other.getItem() instanceof EnergyRecoveryCoreItem)) {
                long moved = AetherChargeHelper.addEnergy(other, Math.min(have, transferRate), weapon.maxEnergyCapacity());
                have -= moved;
            }
        }
        AetherChargeHelper.setEnergy(stack, have, capacity);
    }

    public static EnergyStorage findEnergyAt(World world, BlockPos pos, Direction side) {
        EnergyStorage s = EnergyStorage.SIDED.find(world, pos, side);
        if (s != null && s.supportsExtraction()) {
            return s;
        }
        for (Direction d : Direction.values()) {
            s = EnergyStorage.SIDED.find(world, pos, d);
            if (s != null && s.supportsExtraction()) {
                return s;
            }
        }
        return null;
    }

    public static long pullFromStorage(EnergyStorage storage, long maxNeed) {
        if (maxNeed <= 0 || !storage.supportsExtraction()) {
            return 0L;
        }
        try (Transaction tx = Transaction.openOuter()) {
            long got = storage.extract(maxNeed, tx);
            if (got > 0) {
                tx.commit();
                return got;
            }
        }
        return 0L;
    }

    @Override
    public boolean isItemBarVisible(ItemStack stack) {
        return true;
    }

    @Override
    public int getItemBarStep(ItemStack stack) {
        return Math.round(13.0f * AetherChargeHelper.getEnergy(stack) / (float) capacity);
    }

    @Override
    public int getItemBarColor(ItemStack stack) {
        return MathHelper.hsvToRgb(0.52f, 0.85f, 1.0f);
    }

    @Override
    public void appendTooltip(ItemStack stack, TooltipContext context, List<Text> tooltip, TooltipType type) {
        long cur = AetherChargeHelper.getEnergy(stack);
        tooltip.add(Text.literal("◈ 以太供能核心 (非元素本源 · 驱动全系神兵)")
                .formatted(Formatting.AQUA));
        tooltip.add(Text.literal("◈ 储能: " + cur + " / " + capacity + " E")
                .formatted(Formatting.YELLOW));
        tooltip.add(Text.literal("• 站上【UEG 通用能量充能底座】或潜行右键供能口即可快充").formatted(Formatting.GRAY));
        if (refundsOnReaction()) {
            tooltip.add(Text.literal("• 协议特效：触发 55 双元素反应时双倍回收溢散以太能").formatted(Formatting.GREEN));
        }
        if (supportsWirelessLink()) {
            BlockPos bp = AetherChargeHelper.getBoundPos(stack);
            String dim = AetherChargeHelper.getBoundDim(stack);
            if (bp != null && dim != null) {
                tooltip.add(Text.literal("• 无线传输锚点: " + dim + " [" + bp.toShortString() + "]")
                        .formatted(Formatting.LIGHT_PURPLE));
            } else {
                tooltip.add(Text.literal("• 潜行右键供能端口可建立跨维度无限无线供能链路")
                        .formatted(Formatting.LIGHT_PURPLE));
            }
        }
    }
}
