package com.annihilation.Block.Machines;

import com.annihilation.Block.Machines.Entity.CoolantPortBlockEntity;
import com.mojang.serialization.MapCodec;
import net.fabricmc.fabric.api.transfer.v1.fluid.FluidStorageUtil;
import net.minecraft.block.BlockRenderType;
import net.minecraft.block.BlockState;
import net.minecraft.block.BlockWithEntity;
import net.minecraft.block.entity.BlockEntity;
import net.minecraft.entity.player.PlayerEntity;
import net.minecraft.util.ActionResult;
import net.minecraft.util.Hand;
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
    protected ActionResult onUse(BlockState state, World world, BlockPos pos, PlayerEntity player, BlockHitResult hit) {
        if (!world.isClient() && world.getBlockEntity(pos) instanceof CoolantPortBlockEntity port) {
            if (!player.getMainHandStack().isEmpty()
                    && FluidStorageUtil.interactWithFluidStorage(port.storage, player, Hand.MAIN_HAND)) {
                return ActionResult.SUCCESS;
            }
            player.openHandledScreen(port);
        }
        return ActionResult.PASS;
    }
}
