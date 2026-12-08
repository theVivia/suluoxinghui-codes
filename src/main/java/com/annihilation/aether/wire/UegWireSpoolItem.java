package com.annihilation.aether.wire;

import com.annihilation.aether.registry.AetherSounds;
import net.minecraft.component.DataComponentTypes;
import net.minecraft.component.type.NbtComponent;
import net.minecraft.entity.Entity;
import net.minecraft.entity.player.PlayerEntity;
import net.minecraft.item.Item;
import net.minecraft.item.ItemStack;
import net.minecraft.item.ItemUsageContext;
import net.minecraft.item.tooltip.TooltipType;
import net.minecraft.nbt.NbtCompound;
import net.minecraft.server.world.ServerWorld;
import net.minecraft.sound.SoundCategory;
import net.minecraft.sound.SoundEvents;
import net.minecraft.text.Text;
import net.minecraft.util.ActionResult;
import net.minecraft.util.Formatting;
import net.minecraft.util.Hand;
import net.minecraft.util.ItemActionResult;
import net.minecraft.util.TypedActionResult;
import net.minecraft.util.math.BlockPos;
import net.minecraft.world.World;
import org.jetbrains.annotations.Nullable;

import java.util.List;

/**
 * UEG 超导拉线卷轴（5 级架空输能导线拉设工具）：
 * - 支持 T1 铜(24m/16k) / T2 钢·雷脉(32m/250k) / T3 恒星(40m/4M) / T4 以太(48m/40M) / T5 湮灭(64m/500M) 五级导线；
 * - 潜行右键空气切换导线规格（默认自动匹配背包最高阶线圈，也可手动锁定 T1~T5）；
 * - 右键起止节点拉线消耗对应线圈，拆除或拆塔时原样退还原种线圈。
 */
public class UegWireSpoolItem extends Item implements WireInteractions.UegWireSpoolMarker {

    public UegWireSpoolItem(Settings settings) {
        super(settings.maxCount(1));
    }

    public static void initInteractionHook() {
        WireInteractions.setHandler(UegWireSpoolItem::handleNodeClick);
    }

    /** 0 = 自动匹配背包最高阶线圈（副手有线圈则优先副手）；1..19 = 锁定对应种类的线圈导线 */
    public static int getLockedTierLevel(ItemStack stack) {
        NbtComponent comp = stack.get(DataComponentTypes.CUSTOM_DATA);
        if (comp == null) return 0;
        int lvl = comp.copyNbt().getInt("WireTierLock");
        return (lvl >= 0 && lvl <= WireTier.VALUES.length) ? lvl : 0;
    }

    /** 仅在「AUTO + 玩家背包实际持有的线圈种类」之间循环切换（创造模式遍历全部 19 种） */
    public static int cycleOwnedTierLock(ItemStack stack, PlayerEntity player) {
        int cur = getLockedTierLevel(stack);
        List<WireTier> owned = WireCoilHelper.listOwnedTiers(player);
        int next = 0;
        if (!owned.isEmpty()) {
            if (cur == 0) {
                next = owned.get(0).level();
            } else {
                for (int i = 0; i < owned.size(); i++) {
                    if (owned.get(i).level() == cur) {
                        next = (i + 1 < owned.size()) ? owned.get(i + 1).level() : 0;
                        break;
                    }
                    if (owned.get(i).level() > cur) {
                        next = owned.get(i).level();
                        break;
                    }
                }
            }
        }
        int finalNext = next;
        NbtComponent.set(DataComponentTypes.CUSTOM_DATA, stack, tag -> tag.putInt("WireTierLock", finalNext));
        return finalNext;
    }

    public static @Nullable BlockPos getAnchorPos(ItemStack stack, World world) {
        NbtComponent comp = stack.get(DataComponentTypes.CUSTOM_DATA);
        if (comp == null) return null;
        NbtCompound nbt = comp.copyNbt();
        if (!nbt.getBoolean("WirePulling")) return null;
        String dim = nbt.getString("AnchorDim");
        if (!dim.equals(world.getRegistryKey().getValue().toString())) return null;
        return new BlockPos(nbt.getInt("AnchorX"), nbt.getInt("AnchorY"), nbt.getInt("AnchorZ"));
    }

    public static void setAnchor(ItemStack stack, World world, BlockPos pos) {
        NbtComponent.set(DataComponentTypes.CUSTOM_DATA, stack, tag -> {
            tag.putBoolean("WirePulling", true);
            tag.putInt("AnchorX", pos.getX());
            tag.putInt("AnchorY", pos.getY());
            tag.putInt("AnchorZ", pos.getZ());
            tag.putString("AnchorDim", world.getRegistryKey().getValue().toString());
        });
    }

    public static void clearAnchor(ItemStack stack) {
        NbtComponent.set(DataComponentTypes.CUSTOM_DATA, stack, tag -> {
            tag.putBoolean("WirePulling", false);
            tag.remove("AnchorX");
            tag.remove("AnchorY");
            tag.remove("AnchorZ");
            tag.remove("AnchorDim");
        });
    }

    public static ItemActionResult handleNodeClick(ItemStack stack, World world, BlockPos pos, PlayerEntity player, Hand hand) {
        if (!WireNetworkState.isValidWireNode(world, pos)) {
            return ItemActionResult.PASS_TO_DEFAULT_BLOCK_INTERACTION;
        }
        if (world.isClient()) {
            return ItemActionResult.SUCCESS;
        }
        if (!(world instanceof ServerWorld sw)) {
            return ItemActionResult.CONSUME;
        }
        int locked = getLockedTierLevel(stack);
        BlockPos start = getAnchorPos(stack, sw);
        if (start == null) {
            setAnchor(stack, sw, pos);
            WireCoilHelper.ResolvedCoil res = WireCoilHelper.resolveForPlayer(player, locked);
            WireTier t = res != null ? res.tier() : WireTier.COPPER;
            sw.playSound(null, pos, AetherSounds.UI_CLICK_BLIP, SoundCategory.PLAYERS, 0.75f, 1.45f);
            player.sendMessage(Text.literal("⚡ 已挂接导线起点 [" + pos.toShortString() + "] · 当前规格："
                    + t.labelZh() + " (上限 " + (int) t.maxLength() + "m)").formatted(t.chatColor()), true);
            return ItemActionResult.CONSUME;
        }
        if (start.equals(pos)) {
            clearAnchor(stack);
            sw.playSound(null, pos, SoundEvents.BLOCK_LEVER_CLICK, SoundCategory.PLAYERS, 0.6f, 0.85f);
            player.sendMessage(Text.literal("◈ 已收起当前拉线").formatted(Formatting.GRAY), true);
            return ItemActionResult.CONSUME;
        }
        boolean ok = WireNetworkState.get(sw).connectOrDisconnect(sw, start, pos, player, locked);
        if (ok) {
            clearAnchor(stack);
        }
        return ItemActionResult.CONSUME;
    }

    @Override
    public ActionResult useOnBlock(ItemUsageContext context) {
        World world = context.getWorld();
        BlockPos pos = context.getBlockPos();
        PlayerEntity player = context.getPlayer();
        if (player == null) return ActionResult.PASS;
        if (WireNetworkState.isValidWireNode(world, pos)) {
            ItemActionResult res = handleNodeClick(context.getStack(), world, pos, player, context.getHand());
            return res.toActionResult();
        }
        if (player.isSneaking() && getAnchorPos(context.getStack(), world) != null) {
            if (!world.isClient()) {
                clearAnchor(context.getStack());
                world.playSound(null, pos, SoundEvents.BLOCK_LEVER_CLICK, SoundCategory.PLAYERS, 0.6f, 0.85f);
                player.sendMessage(Text.literal("◈ 已取消当前架空拉线").formatted(Formatting.GRAY), true);
            }
            return ActionResult.success(world.isClient());
        }
        if (!world.isClient()) {
            player.sendMessage(Text.literal("⚠ 请右键输能中继塔、无线供能桩、绝缘接线柱、产能设备、机器或充能底座拉线")
                    .formatted(Formatting.GOLD), true);
        }
        return ActionResult.success(world.isClient());
    }

    @Override
    public TypedActionResult<ItemStack> use(World world, PlayerEntity user, Hand hand) {
        ItemStack stack = user.getStackInHand(hand);
        if (getAnchorPos(stack, world) != null) {
            if (!world.isClient()) {
                clearAnchor(stack);
                world.playSound(null, user.getBlockPos(), SoundEvents.BLOCK_LEVER_CLICK, SoundCategory.PLAYERS, 0.6f, 0.85f);
                user.sendMessage(Text.literal("◈ 已收回架空导线").formatted(Formatting.GRAY), true);
            }
            return TypedActionResult.success(stack, world.isClient());
        }
        if (user.isSneaking()) {
            if (!world.isClient()) {
                int next = cycleOwnedTierLock(stack, user);
                world.playSound(null, user.getBlockPos(), AetherSounds.UI_CLICK_BLIP, SoundCategory.PLAYERS, 0.7f, 1.15f + (next % 6) * 0.08f);
                if (next == 0) {
                    user.sendMessage(Text.literal("⚡ 导线规格模式 → 自动匹配最高阶线圈 (AUTO，副手拿线圈可直接指定)")
                            .formatted(Formatting.AQUA, Formatting.BOLD), true);
                } else {
                    WireTier t = WireTier.byLevel(next);
                    user.sendMessage(Text.literal("⚡ 导线规格锁定 → " + t.labelZh()
                            + "（跨距 " + (int) t.maxLength() + "m · 吞吐 "
                            + com.annihilation.aether.block.UegChargingDockBlockEntity.formatEnergy(t.maxThroughput()) + "/t）")
                            .formatted(t.chatColor(), Formatting.BOLD), true);
                }
            }
            return TypedActionResult.success(stack, world.isClient());
        }
        return TypedActionResult.pass(stack);
    }

    @Override
    public void inventoryTick(ItemStack stack, World world, Entity entity, int slot, boolean selected) {
        if (world.isClient() || !(entity instanceof PlayerEntity player)) {
            return;
        }
        if (!selected && player.getOffHandStack() != stack) {
            return;
        }
        if ((world.getTime() & 3L) != 0L) {
            return;
        }
        BlockPos anchor = getAnchorPos(stack, world);
        if (anchor == null) {
            return;
        }
        int locked = getLockedTierLevel(stack);
        WireCoilHelper.ResolvedCoil res = WireCoilHelper.resolveForPlayer(player, locked);
        WireTier tier = res != null ? res.tier() : WireTier.COPPER;
        double dist = Math.sqrt(anchor.getSquaredDistance(player.getBlockPos()));
        int needCoils = WireEdge.computeCoilCost(dist);
        int haveCoils = player.isCreative() ? needCoils : (res != null ? res.availableCount() : 0);
        boolean enough = player.isCreative() || haveCoils >= needCoils;
        Formatting color = (dist > tier.maxLength() || !enough)
                ? Formatting.RED
                : (dist > tier.maxLength() * 0.75 ? Formatting.GOLD : tier.chatColor());
        String warn = dist > tier.maxLength() ? " [超限!]" : (!enough ? " [线圈不足!]" : "");
        String coilName = res != null ? res.coilItem().getName().getString() : "线圈";
        String coilHud = player.isCreative() ? "" : (" | 需 " + needCoils + "×" + coilName + "(余" + haveCoils + ")");
        player.sendMessage(Text.literal(String.format("⚡ %s [%.1fm / %.0fm%s]%s · 右键接入 · 右键空气收回",
                tier.labelZh(), dist, tier.maxLength(), coilHud, warn)).formatted(color), true);
    }

    @Override
    public void appendTooltip(ItemStack stack, Item.TooltipContext context, List<Text> tooltip, TooltipType options) {
        // 统一由 AetherTooltipRegistry 读取 tooltip.annihilation.ueg_wire_spool
    }
}
