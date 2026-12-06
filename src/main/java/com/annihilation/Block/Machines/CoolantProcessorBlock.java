package com.annihilation.Block.Machines;

import com.annihilation.Block.Machines.Entity.CoolantProcessorBlockEntity;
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
import net.minecraft.util.ActionResult;
import net.minecraft.util.Hand;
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
    protected ActionResult onUse(BlockState state, World world, BlockPos pos, PlayerEntity player, BlockHitResult hit) {
        if (!world.isClient() && world.getBlockEntity(pos) instanceof CoolantProcessorBlockEntity processor) {
            if (!player.getMainHandStack().isEmpty()) {
                if (FluidStorageUtil.interactWithFluidStorage(processor.coolantTank, player, Hand.MAIN_HAND)) {
                    return ActionResult.SUCCESS;
                }
                if (FluidStorageUtil.interactWithFluidStorage(processor.waterTank, player, Hand.MAIN_HAND)) {
                    return ActionResult.SUCCESS;
                }
            }
            processor.markDirty();
            player.openHandledScreen(processor);
        }
        return ActionResult.SUCCESS;
    }

    @Nullable
    @Override
    public <T extends BlockEntity> BlockEntityTicker<T> getTicker(World world, BlockState state, BlockEntityType<T> type) {
        return validateTicker(type, ModBlockEntities.COOLANT_PROCESSOR_BLOCK_ENTITY,
                (world1, pos, state1, blockEntity) -> blockEntity.tick(world1, pos, state1));
    }
}
