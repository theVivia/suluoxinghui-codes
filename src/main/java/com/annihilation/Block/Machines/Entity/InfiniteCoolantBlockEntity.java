package com.annihilation.Block.Machines.Entity;

import com.annihilation.registry.ModBlockEntities;
import com.annihilation.registry.ModFluids;
import net.fabricmc.fabric.api.transfer.v1.fluid.FluidConstants;
import net.fabricmc.fabric.api.transfer.v1.fluid.FluidStorage;
import net.fabricmc.fabric.api.transfer.v1.fluid.FluidVariant;
import net.fabricmc.fabric.api.transfer.v1.storage.Storage;
import net.fabricmc.fabric.api.transfer.v1.storage.StorageView;
import net.fabricmc.fabric.api.transfer.v1.transaction.Transaction;
import net.minecraft.block.BlockState;
import net.minecraft.block.entity.BlockEntity;
import net.minecraft.util.math.BlockPos;
import net.minecraft.util.math.Direction;
import net.minecraft.world.World;

public class InfiniteCoolantBlockEntity extends BlockEntity {

    public final InfiniteFluidStorage fluidStorage = new InfiniteFluidStorage(ModFluids.COOLANT);

    public InfiniteCoolantBlockEntity(BlockPos pos, BlockState state) {
        super(ModBlockEntities.INFINITE_COOLANT_BLOCK_ENTITY, pos, state);
    }

    public void tick(World world, BlockPos pos) {
        if (world.isClient() || world.getTime() % 4 != 0) {
            return;
        }
        FluidVariant coolant = FluidVariant.of(ModFluids.COOLANT);
        for (Direction direction : Direction.values()) {
            Storage<FluidVariant> target = FluidStorage.SIDED.find(world, pos.offset(direction), direction.getOpposite());
            if (target == null || !target.supportsInsertion()) {
                continue;
            }
            FluidVariant existing = null;
            long existingAmount = 0;
            for (StorageView<FluidVariant> view : target) {
                if (!view.isResourceBlank() && !view.getResource().isOf(ModFluids.COOLANT)) {
                    existing = view.getResource();
                    existingAmount = view.getAmount();
                    break;
                }
            }
            if (existing != null && existingAmount > 0) {
                try (Transaction transaction = Transaction.openOuter()) {
                    if (target.extract(existing, existingAmount, transaction) == existingAmount) {
                        transaction.commit();
                    }
                }
            }
            try (Transaction transaction = Transaction.openOuter()) {
                long moved = target.insert(coolant, FluidConstants.BUCKET, transaction);
                if (moved > 0) {
                    transaction.commit();
                }
            }
        }
    }
}
