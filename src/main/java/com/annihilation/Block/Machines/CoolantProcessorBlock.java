package com.annihilation.Block.Machines;

import com.annihilation.Block.Machines.Entity.CoolantProcessorBlockEntity;
import com.annihilation.aether.wire.WireInteractions;
import com.annihilation.aether.wire.WireNetworkState;
import com.annihilation.registry.ModBlockEntities;
import com.mojang.serialization.MapCodec;
import net.fabricmc.fabric.api.transfer.v1.fluid.FluidStorageUtil;
import net.minecraft.block.BlockRenderType;
import net.minecraft.block.BlockState;
import net.minecraft.block.BlockWithEntity;
import net.minecraft.block.entity.BlockEntity;
import net.minecraft.block.entity.BlockEntityTicker;
import net.minecraft.block.entity.BlockEntityType;
import net.minecraft.entity.player.PlayerEntity;
import net.minecraft.item.BucketItem;
import net.minecraft.item.ItemStack;
import net.minecraft.server.world.ServerWorld;
import net.minecraft.text.Text;
import net.minecraft.util.ActionResult;
import net.minecraft.util.Formatting;
import net.minecraft.util.Hand;
import net.minecraft.util.ItemActionResult;
import net.minecraft.util.ItemScatterer;
import net.minecraft.util.hit.BlockHitResult;
import net.minecraft.util.math.BlockPos;
import net.minecraft.world.World;
import org.jetbrains.annotations.Nullable;

public class CoolantProcessorBlock extends BlockWithEntity {

    public static final MapCodec<CoolantProcessorBlock> CODEC = createCodec(CoolantProcessorBlock::new);

    public CoolantProcessorBlock(Settings settings) {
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
        return new CoolantProcessorBlockEntity(pos, state);
    }

    @Override
    protected ItemActionResult onUseWithItem(ItemStack stack, BlockState state, World world, BlockPos pos,
                                             PlayerEntity player, Hand hand, BlockHitResult hit) {
        if (WireInteractions.isWireSpool(stack)) {
            return WireInteractions.handleUseOnNode(stack, world, pos, player, hand);
        }
        if (stack.getItem() instanceof BucketItem) {
            if (!world.isClient() && world.getBlockEntity(pos) instanceof CoolantProcessorBlockEntity processor) {
                boolean ok = FluidStorageUtil.interactWithFluidStorage(processor.coolantTank, player, hand)
                        || FluidStorageUtil.interactWithFluidStorage(processor.waterTank, player, hand);
                if (ok) {
                    processor.markDirty();
                } else {
                    player.sendMessage(Text.literal("⚠ 冷却液处理器储罐已满或流体类型不匹配").formatted(Formatting.GOLD), true);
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
        if (!world.isClient() && world.getBlockEntity(pos) instanceof CoolantProcessorBlockEntity processor) {
            processor.markDirty();
            player.openHandledScreen(processor);
        }
        return ActionResult.success(world.isClient());
    }

    @Override
    protected void onStateReplaced(BlockState state, World world, BlockPos pos, BlockState newState, boolean moved) {
        if (!state.isOf(newState.getBlock())) {
            if (world.getBlockEntity(pos) instanceof CoolantProcessorBlockEntity processor) {
                ItemScatterer.spawn(world, pos, processor);
                world.updateComparators(pos, this);
            }
            if (world instanceof ServerWorld sw) {
                WireNetworkState.removeAllFor(sw, pos);
            }
        }
        super.onStateReplaced(state, world, pos, newState, moved);
    }

    @Nullable
    @Override
    public <T extends BlockEntity> BlockEntityTicker<T> getTicker(World world, BlockState state, BlockEntityType<T> type) {
        return validateTicker(type, ModBlockEntities.COOLANT_PROCESSOR_BLOCK_ENTITY,
                (world1, pos, state1, blockEntity) -> blockEntity.tick(world1, pos, state1));
    }
}
