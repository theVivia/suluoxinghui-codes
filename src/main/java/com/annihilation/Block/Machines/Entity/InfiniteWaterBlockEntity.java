package com.annihilation.Block.Machines.Entity;

import com.annihilation.registry.ModBlockEntities;
import net.fabricmc.fabric.api.transfer.v1.fluid.FluidConstants;
import net.fabricmc.fabric.api.transfer.v1.fluid.FluidStorage;
import net.fabricmc.fabric.api.transfer.v1.fluid.FluidVariant;
import net.fabricmc.fabric.api.transfer.v1.storage.Storage;
import net.fabricmc.fabric.api.transfer.v1.transaction.Transaction;
import net.minecraft.block.BlockState;
import net.minecraft.block.entity.BlockEntity;
import net.minecraft.fluid.Fluids;
import net.minecraft.util.math.BlockPos;
import net.minecraft.util.math.Direction;
import net.minecraft.world.World;

public class InfiniteWaterBlockEntity extends BlockEntity {

    public final InfiniteFluidStorage fluidStorage = new InfiniteFluidStorage(Fluids.WATER);

    public InfiniteWaterBlockEntity(BlockPos pos, BlockState state) {
        super(ModBlockEntities.INFINITE_WATER_BLOCK_ENTITY, pos, state);
    }

    public void tick(World world, BlockPos pos) {
        if (world.isClient() || world.getTime() % 4 != 0) {
            return;
        }
        FluidVariant water = FluidVariant.of(Fluids.WATER);
        for (Direction direction : Direction.values()) {
            Storage<FluidVariant> target = FluidStorage.SIDED.find(world, pos.offset(direction), direction.getOpposite());
            if (target == null || !target.supportsInsertion()) {
                continue;
            }
            try (Transaction transaction = Transaction.openOuter()) {
                long moved = target.insert(water, FluidConstants.BUCKET, transaction);
                if (moved > 0) {
                    transaction.commit();
                }
            }
        }
    }
}
