package com.annihilation.Block.Machines.Entity;

import com.annihilation.registry.ModBlockEntities;
import net.minecraft.block.BlockState;
import net.minecraft.block.entity.BlockEntity;
import net.minecraft.nbt.NbtCompound;
import net.minecraft.registry.RegistryWrapper;
import net.minecraft.util.math.BlockPos;
import net.fabricmc.fabric.api.transfer.v1.transaction.TransactionContext;
import team.reborn.energy.api.EnergyStorage;

public class ReactorEnergyPortBlockEntity extends BlockEntity implements EnergyStorage {

    public static final long CAPACITY = 1_000_000L;
    private long energy;

    public ReactorEnergyPortBlockEntity(BlockPos pos, BlockState state) {
        super(ModBlockEntities.REACTOR_ENERGY_PORT_BLOCK_ENTITY, pos, state);
    }

    public void addEnergy(long amount) {
        energy = Math.min(CAPACITY, energy + amount);
        markDirty();
    }

    @Override
    public long insert(long maxAmount, TransactionContext transaction) {
        return 0;
    }

    @Override
    public long extract(long maxAmount, TransactionContext transaction) {
        long extracted = Math.min(maxAmount, energy);
        energy -= extracted;
        markDirty();
        return extracted;
    }

    @Override
    public long getAmount() {
        return energy;
    }

    @Override
    public long getCapacity() {
        return CAPACITY;
    }

    @Override
    protected void writeNbt(NbtCompound nbt, RegistryWrapper.WrapperLookup registries) {
        super.writeNbt(nbt, registries);
        nbt.putLong("Energy", energy);
    }

    @Override
    protected void readNbt(NbtCompound nbt, RegistryWrapper.WrapperLookup registries) {
        super.readNbt(nbt, registries);
        energy = nbt.getLong("Energy");
    }
}
