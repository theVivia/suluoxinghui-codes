package com.annihilation.aether.block;

import com.annihilation.aether.world.AetherDimensions;
import net.minecraft.block.Block;
import net.minecraft.block.BlockState;
import net.minecraft.entity.player.PlayerEntity;
import net.minecraft.item.Item;
import net.minecraft.item.ItemStack;
import net.minecraft.item.tooltip.TooltipType;
import net.minecraft.registry.RegistryKey;
import net.minecraft.server.network.ServerPlayerEntity;
import net.minecraft.text.Text;
import net.minecraft.util.ActionResult;
import net.minecraft.util.Formatting;
import net.minecraft.util.Hand;
import net.minecraft.util.ItemActionResult;
import net.minecraft.util.hit.BlockHitResult;
import net.minecraft.util.math.BlockPos;
import net.minecraft.world.World;

import java.util.List;

/**
 * UEG 科技跨维折跃门控制台：
 * - 右键即可安全往返「主世界 ⇄ 核废土旧世」或「主世界 ⇄ 能量界·以太彼岸」；
 * - 抵达目标维度时自动搭建暗钛着陆接驳台与返程门，杜绝坠落虚空或卡墙。
 */
public class DimensionalGateBlock extends Block {

    private final RegistryKey<World> targetDim;
    private final String dimNameZh;
    private final String eraBadge;

    public DimensionalGateBlock(RegistryKey<World> targetDim, String dimNameZh, String eraBadge, Settings settings) {
        super(settings.luminance(s -> 13));
        this.targetDim = targetDim;
        this.dimNameZh = dimNameZh;
        this.eraBadge = eraBadge;
    }

    @Override
    protected ItemActionResult onUseWithItem(ItemStack stack, BlockState state, World world, BlockPos pos,
                                             PlayerEntity player, Hand hand, BlockHitResult hit) {
        if (hand != Hand.MAIN_HAND) {
            return ItemActionResult.CONSUME;
        }
        return ItemActionResult.PASS_TO_DEFAULT_BLOCK_INTERACTION;
    }

    @Override
    protected ActionResult onUse(BlockState state, World world, BlockPos pos, PlayerEntity player, BlockHitResult hit) {
        if (!world.isClient() && player instanceof ServerPlayerEntity sp) {
            AetherDimensions.teleportPlayer(sp, targetDim);
        }
        return ActionResult.success(world.isClient());
    }

    @Override
    public void appendTooltip(ItemStack stack, Item.TooltipContext context, List<Text> tooltip, TooltipType options) {
        tooltip.add(Text.literal(eraBadge + " 跨维折跃门 · 右键往返「主世界 ⇄ " + dimNameZh + "」").formatted(Formatting.AQUA));
    }
}
