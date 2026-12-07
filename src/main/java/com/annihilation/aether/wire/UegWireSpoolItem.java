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
 * UEG 超导拉线卷轴（终末地风格实体物理拉导线工具）：
 * - 右键任意中继塔 / 接线柱 / 发电机 / 机器 / 充能底座锁定起点，手中实时拖出带悬链线重力垂度的 3D 实体导线；
 * - 走动时实时显化张力变色（青色安全 -> 琥珀警戒 -> 红色超限）与距离遥测；
 * - 右键终点电力节点自动落锁通电（再次对已连两端拉线则拆除该导线）；潜行右键空气取消当前拉线。
 */
public class UegWireSpoolItem extends Item implements WireInteractions.UegWireSpoolMarker {

    public UegWireSpoolItem(Settings settings) {
        super(settings.maxCount(1));
    }

    public static void initInteractionHook() {
        WireInteractions.setHandler(UegWireSpoolItem::handleNodeClick);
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
        BlockPos start = getAnchorPos(stack, sw);
        if (start == null) {
            setAnchor(stack, sw, pos);
            sw.playSound(null, pos, AetherSounds.UI_CLICK_BLIP, SoundCategory.PLAYERS, 0.75f, 1.45f);
            player.sendMessage(Text.literal("⚡ 已挂接导线起点 [" + pos.toShortString() + "] · 拖线至 32m 内目标塔/机器右键接入")
                    .formatted(Formatting.AQUA), true);
            return ItemActionResult.CONSUME;
        }
        if (start.equals(pos)) {
            clearAnchor(stack);
            sw.playSound(null, pos, SoundEvents.BLOCK_LEVER_CLICK, SoundCategory.PLAYERS, 0.6f, 0.85f);
            player.sendMessage(Text.literal("◈ 已收起当前拉线").formatted(Formatting.GRAY), true);
            return ItemActionResult.CONSUME;
        }
        boolean ok = WireNetworkState.get(sw).connectOrDisconnect(sw, start, pos, player);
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
            player.sendMessage(Text.literal("⚠ 请右键输电中继塔、绝缘接线柱、发电机、机器或充能底座进行拉线")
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
                user.sendMessage(Text.literal("◈ 已收回架空拉线").formatted(Formatting.GRAY), true);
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
        double dist = Math.sqrt(anchor.getSquaredDistance(player.getBlockPos()));
        int needCoils = WireEdge.computeCoilCost(dist);
        int haveCoils = player.isCreative() ? needCoils : WireCoilHelper.countAvailableCoils(player);
        boolean enough = player.isCreative() || haveCoils >= needCoils;
        Formatting color = (dist > WireNetworkState.MAX_WIRE_LENGTH || !enough)
                ? Formatting.RED
                : (dist > WireNetworkState.MAX_WIRE_LENGTH * 0.75 ? Formatting.GOLD : Formatting.AQUA);
        String warn = dist > WireNetworkState.MAX_WIRE_LENGTH ? " [超限!]" : (!enough ? " [线圈不足!]" : "");
        String coilHud = player.isCreative() ? "" : (" | 需 " + needCoils + "×线圈(余" + haveCoils + ")");
        player.sendMessage(Text.literal(String.format("⚡ 拉线中 [%.1fm / %.0fm%s]%s · 右键目标接入 · 右键空气收回",
                dist, WireNetworkState.MAX_WIRE_LENGTH, coilHud, warn)).formatted(color), true);
    }

    @Override
    public void appendTooltip(ItemStack stack, Item.TooltipContext context, List<Text> tooltip, TooltipType options) {
        // 统一由 AetherTooltipRegistry 读取 tooltip.annihilation.ueg_wire_spool，避免重复两份说明
    }
}
