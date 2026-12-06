package com.annihilation.Block.Machines;

import com.annihilation.Block.Machines.Entity.ReactorEnergyPortBlockEntity;
import com.mojang.serialization.MapCodec;
import net.minecraft.block.BlockState;
import net.minecraft.block.BlockWithEntity;
import net.minecraft.block.entity.BlockEntity;
import net.minecraft.util.math.BlockPos;
import org.jetbrains.annotations.Nullable;

public class ReactorEnergyPortBlock extends BlockWithEntity {

    public static final MapCodec<ReactorEnergyPortBlock> CODEC = createCodec(ReactorEnergyPortBlock::new);

    public ReactorEnergyPortBlock(Settings settings) {
        super(settings);
    }

    @Override
    protected MapCodec<? extends BlockWithEntity> getCodec() {
        return CODEC;
    }

    @Nullable
    @Override
    public BlockEntity createBlockEntity(BlockPos pos, BlockState state) {
        return new ReactorEnergyPortBlockEntity(pos, state);
    }
}
