package com.annihilation.aether.block;

import com.annihilation.Block.Machines.Entity.InfiniteFluidStorage;
import com.annihilation.aether.registry.AetherBlocks;
import com.annihilation.aether.registry.AetherFluids;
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

/**
 * 与现有 InfiniteCoolantBlockEntity 完全同构：
 * 每 4 tick 自动向相邻流体储罐/管道泵送液态以太，并开放六面无限 FluidStorage。
 */
public class InfiniteAetherBlockEntity extends BlockEntity {

    public final InfiniteFluidStorage fluidStorage = new InfiniteFluidStorage(AetherFluids.LIQUID_AETHER);

    public InfiniteAetherBlockEntity(BlockPos pos, BlockState state) {
        super(AetherBlocks.INFINITE_AETHER_BLOCK_ENTITY, pos, state);
    }

    public void tick(World world, BlockPos pos) {
        if (world.isClient() || world.getTime() % 4 != 0) {
            return;
        }
        FluidVariant aether = FluidVariant.of(AetherFluids.LIQUID_AETHER);
        for (Direction dir : Direction.values()) {
            Storage<FluidVariant> target = FluidStorage.SIDED.find(world, pos.offset(dir), dir.getOpposite());
            if (target == null || !target.supportsInsertion()) {
                continue;
            }
            FluidVariant existing = null;
            long existingAmt = 0;
            for (StorageView<FluidVariant> view : target) {
                if (!view.isResourceBlank() && !view.getResource().isOf(AetherFluids.LIQUID_AETHER)) {
                    existing = view.getResource();
                    existingAmt = view.getAmount();
                    break;
                }
            }
            if (existing != null && existingAmt > 0) {
                try (Transaction tx = Transaction.openOuter()) {
                    if (target.extract(existing, existingAmt, tx) == existingAmt) {
                        tx.commit();
                    }
                }
            }
            try (Transaction tx = Transaction.openOuter()) {
                if (target.insert(aether, FluidConstants.BUCKET, tx) > 0) {
                    tx.commit();
                }
            }
        }
    }
}
