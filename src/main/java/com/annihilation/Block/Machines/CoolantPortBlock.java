package com.annihilation.Block.Machines;

import com.annihilation.Block.Machines.Entity.CoolantPortBlockEntity;
import com.annihilation.aether.wire.WireInteractions;
import com.mojang.serialization.MapCodec;
import net.fabricmc.fabric.api.transfer.v1.fluid.FluidStorageUtil;
import net.minecraft.block.BlockRenderType;
import net.minecraft.block.BlockState;
import net.minecraft.block.BlockWithEntity;
import net.minecraft.block.entity.BlockEntity;
import net.minecraft.entity.player.PlayerEntity;
import net.minecraft.item.BucketItem;
import net.minecraft.item.ItemStack;
import net.minecraft.text.Text;
import net.minecraft.util.ActionResult;
import net.minecraft.util.Formatting;
import net.minecraft.util.Hand;
import net.minecraft.util.ItemActionResult;
import net.minecraft.util.hit.BlockHitResult;
import net.minecraft.util.math.BlockPos;
import net.minecraft.world.World;
import org.jetbrains.annotations.Nullable;

public class CoolantPortBlock extends BlockWithEntity {

    public static final MapCodec<CoolantPortBlock> CODEC = createCodec(CoolantPortBlock::new);

    public CoolantPortBlock(Settings settings) {
        super(settings);
    }

    @Override
    protected MapCodec<? extends BlockWithEntity> getCodec() {
        return CODEC;
    }

    @Override
    protected BlockRenderType getRenderType(BlockState state) {
        return BlockRenderType.MODEL;
    }

    @Nullable
    @Override
    public BlockEntity createBlockEntity(BlockPos pos, BlockState state) {
        return new CoolantPortBlockEntity(pos, state);
    }

    @Override
    protected ItemActionResult onUseWithItem(ItemStack stack, BlockState state, World world, BlockPos pos,
                                             PlayerEntity player, Hand hand, BlockHitResult hit) {
        if (WireInteractions.isOmniWrench(stack)) {
            return WireInteractions.handleUseOnNode(stack, world, pos, player, hand, hit.getSide());
        }
        if (stack.getItem() instanceof BucketItem) {
            if (!world.isClient() && world.getBlockEntity(pos) instanceof CoolantPortBlockEntity port) {
                if (!FluidStorageUtil.interactWithFluidStorage(port.storage, player, hand)) {
                    player.sendMessage(Text.literal("⚠ 冷却液端口储罐已满或流体类型不匹配").formatted(Formatting.GOLD), true);
                }
            }
            return ItemActionResult.success(world.isClient());
        }
        if (hand != Hand.MAIN_HAND) {
            return ItemActionResult.CONSUME;
        }
        return ItemActionResult.PASS_TO_DEFAULT_BLOCK_INTERACTION;
    }

    @Override
    protected ActionResult onUse(BlockState state, World world, BlockPos pos, PlayerEntity player, BlockHitResult hit) {
        if (!world.isClient() && world.getBlockEntity(pos) instanceof CoolantPortBlockEntity port) {
            player.openHandledScreen(port);
        }
        return ActionResult.success(world.isClient());
    }
}
