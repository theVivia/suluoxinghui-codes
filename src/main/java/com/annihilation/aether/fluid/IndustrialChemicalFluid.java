package com.annihilation.aether.fluid;

import net.minecraft.block.Block;
import net.minecraft.block.BlockState;
import net.minecraft.block.FluidBlock;
import net.minecraft.fluid.FlowableFluid;
import net.minecraft.fluid.Fluid;
import net.minecraft.fluid.FluidState;
import net.minecraft.item.Item;
import net.minecraft.state.StateManager;
import net.minecraft.util.math.BlockPos;
import net.minecraft.util.math.Direction;
import net.minecraft.world.BlockView;
import net.minecraft.world.World;
import net.minecraft.world.WorldAccess;
import net.minecraft.world.WorldView;

import java.util.function.Supplier;

/**
 * 通用工业化工与高维能量流体基类（支持液态以太、浓硫酸、无水氢氟酸、P507 有机萃取剂）。
 */
public abstract class IndustrialChemicalFluid extends FlowableFluid {

    private final Supplier<Fluid> stillSupplier;
    private final Supplier<Fluid> flowingSupplier;
    private final Supplier<Item> bucketSupplier;
    private final Supplier<Block> blockSupplier;
    private final int tickRate;

    protected IndustrialChemicalFluid(
            Supplier<Fluid> stillSupplier,
            Supplier<Fluid> flowingSupplier,
            Supplier<Item> bucketSupplier,
            Supplier<Block> blockSupplier,
            int tickRate
    ) {
        this.stillSupplier = stillSupplier;
        this.flowingSupplier = flowingSupplier;
        this.bucketSupplier = bucketSupplier;
        this.blockSupplier = blockSupplier;
        this.tickRate = tickRate;
    }

    @Override
    public Fluid getStill() {
        return stillSupplier.get();
    }

    @Override
    public Fluid getFlowing() {
        return flowingSupplier.get();
    }

    @Override
    public Item getBucketItem() {
        return bucketSupplier.get();
    }

    @Override
    protected boolean isInfinite(World world) {
        return false;
    }

    @Override
    protected void beforeBreakingBlock(WorldAccess world, BlockPos pos, BlockState state) {
    }

    @Override
    protected int getMaxFlowDistance(WorldView world) {
        return 4;
    }

    @Override
    protected int getLevelDecreasePerBlock(WorldView world) {
        return 1;
    }

    @Override
    public boolean canBeReplacedWith(FluidState state, BlockView world, BlockPos pos, Fluid fluid, Direction direction) {
        return false;
    }

    @Override
    public int getTickRate(WorldView world) {
        return tickRate;
    }

    @Override
    protected float getBlastResistance() {
        return 100.0f;
    }

    @Override
    protected BlockState toBlockState(FluidState state) {
        return blockSupplier.get().getDefaultState().with(FluidBlock.LEVEL, getBlockStateLevel(state));
    }

    @Override
    public boolean matchesType(Fluid fluid) {
        return fluid == getStill() || fluid == getFlowing();
    }

    public static final class Still extends IndustrialChemicalFluid {
        public Still(Supplier<Fluid> still, Supplier<Fluid> flowing, Supplier<Item> bucket, Supplier<Block> block, int tickRate) {
            super(still, flowing, bucket, block, tickRate);
        }

        @Override
        public boolean isStill(FluidState state) {
            return true;
        }

        @Override
        public int getLevel(FluidState state) {
            return 8;
        }
    }

    public static final class Flowing extends IndustrialChemicalFluid {
        public Flowing(Supplier<Fluid> still, Supplier<Fluid> flowing, Supplier<Item> bucket, Supplier<Block> block, int tickRate) {
            super(still, flowing, bucket, block, tickRate);
        }

        @Override
        protected void appendProperties(StateManager.Builder<Fluid, FluidState> builder) {
            super.appendProperties(builder);
            builder.add(LEVEL);
        }

        @Override
        public boolean isStill(FluidState state) {
            return false;
        }

        @Override
        public int getLevel(FluidState state) {
            return state.get(LEVEL);
        }
    }
}
