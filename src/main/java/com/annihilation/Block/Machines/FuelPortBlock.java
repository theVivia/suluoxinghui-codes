package com.annihilation.Block.Machines;

import com.annihilation.Block.Machines.Entity.ReactorItemPortBlockEntity;
import com.mojang.serialization.MapCodec;
import net.minecraft.block.BlockWithEntity;
import net.minecraft.block.entity.BlockEntity;
import net.minecraft.util.math.BlockPos;
import net.minecraft.block.BlockState;
import org.jetbrains.annotations.Nullable;

public class FuelPortBlock extends BlockWithEntity {

    public static final MapCodec<FuelPortBlock> CODEC = createCodec(FuelPortBlock::new);

    public FuelPortBlock(Settings settings) {
        super(settings);
    }

    @Override
    protected MapCodec<? extends BlockWithEntity> getCodec() {
        return CODEC;
    }

    @Nullable
    @Override
    public BlockEntity createBlockEntity(BlockPos pos, BlockState state) {
        return new ReactorItemPortBlockEntity(pos, state);
    }
}
