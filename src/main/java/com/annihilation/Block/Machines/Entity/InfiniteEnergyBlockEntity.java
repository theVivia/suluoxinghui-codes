package com.annihilation.Block.Machines.Entity;

import com.annihilation.registry.ModBlockEntities;
import net.minecraft.block.BlockState;
import net.minecraft.block.entity.BlockEntity;
import net.minecraft.util.math.BlockPos;
import team.reborn.energy.api.EnergyStorage;

/** 仅用于测试：无限能量源。 */
public class InfiniteEnergyBlockEntity extends BlockEntity implements EnergyStorage {

    public static final long CAPACITY = 1_000_000_000_000L;

    public InfiniteEnergyBlockEntity(BlockPos pos, BlockState state) {
        super(ModBlockEntities.INFINITE_ENERGY_BLOCK_ENTITY, pos, state);
    }

    @Override
    public boolean supportsInsertion() {
        return false;
    }

    @Override
    public long insert(long maxAmount, net.fabricmc.fabric.api.transfer.v1.transaction.TransactionContext transaction) {
        return 0;
    }

    @Override
    public long extract(long maxAmount, net.fabricmc.fabric.api.transfer.v1.transaction.TransactionContext transaction) {
        return Math.min(maxAmount, CAPACITY);
    }

    @Override
    public long getAmount() {
        return CAPACITY;
    }

    @Override
    public long getCapacity() {
        return CAPACITY;
    }
}
