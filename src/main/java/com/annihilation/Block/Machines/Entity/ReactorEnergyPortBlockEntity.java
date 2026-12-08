package com.annihilation.Block.Machines.Entity;

import com.annihilation.registry.ModBlockEntities;
import com.annihilation.Block.ScreenHandler.ReactorEnergyPortScreenHandler;
import com.annihilation.Block.data.ReactorPortData;
import net.fabricmc.fabric.api.screenhandler.v1.ExtendedScreenHandlerFactory;
import net.fabricmc.fabric.api.transfer.v1.transaction.Transaction;
import net.fabricmc.fabric.api.transfer.v1.transaction.TransactionContext;
import net.minecraft.block.BlockState;
import net.minecraft.block.entity.BlockEntity;
import net.minecraft.entity.player.PlayerEntity;
import net.minecraft.entity.player.PlayerInventory;
import net.minecraft.nbt.NbtCompound;
import net.minecraft.registry.RegistryWrapper;
import net.minecraft.screen.ScreenHandler;
import net.minecraft.server.network.ServerPlayerEntity;
import net.minecraft.text.Text;
import net.minecraft.util.math.BlockPos;
import net.minecraft.util.math.Direction;
import net.minecraft.world.World;
import team.reborn.energy.api.EnergyStorage;
import team.reborn.energy.api.EnergyStorageUtil;
import team.reborn.energy.api.base.SimpleEnergyStorage;

public class ReactorEnergyPortBlockEntity extends BlockEntity implements EnergyStorage,
        ExtendedScreenHandlerFactory<ReactorPortData> {

    public static final long CAPACITY = 4_000_000L;

    private final SimpleEnergyStorage energyStorage = new SimpleEnergyStorage(CAPACITY, CAPACITY, CAPACITY) {
        @Override
        protected void onFinalCommit() {
            markDirty();
        }
    };

    public ReactorEnergyPortBlockEntity(BlockPos pos, BlockState state) {
        super(ModBlockEntities.REACTOR_ENERGY_PORT_BLOCK_ENTITY, pos, state);
    }

    public void addEnergy(long amount) {
        if (amount <= 0) return;
        energyStorage.amount = Math.min(CAPACITY, energyStorage.amount + amount);
        markDirty();
    }

    public void tick(World world, BlockPos pos) {
        if (world.isClient() || energyStorage.amount <= 0) {
            return;
        }
        for (Direction dir : Direction.values()) {
            if (energyStorage.amount <= 0) break;
            EnergyStorage target = EnergyStorage.SIDED.find(world, pos.offset(dir), dir.getOpposite());
            if (target == null || target == this || !target.supportsInsertion()) continue;
            try (Transaction tx = Transaction.openOuter()) {
                long moved = EnergyStorageUtil.move(this, target, energyStorage.amount, tx);
                if (moved > 0) {
                    tx.commit();
                    markDirty();
                }
            }
        }
    }

    @Override
    public boolean supportsInsertion() {
        return false;
    }

    @Override
    public long insert(long maxAmount, TransactionContext transaction) {
        return 0;
    }

    @Override
    public long extract(long maxAmount, TransactionContext transaction) {
        return energyStorage.extract(maxAmount, transaction);
    }

    @Override
    public long getAmount() {
        return energyStorage.getAmount();
    }

    @Override
    public long getCapacity() {
        return CAPACITY;
    }

    @Override
    public Text getDisplayName() {
        return Text.translatable("block.annihilation.reactor_energy_port");
    }

    @Override
    public ScreenHandler createMenu(int syncId, PlayerInventory inventory, PlayerEntity player) {
        return new ReactorEnergyPortScreenHandler(syncId, inventory, this);
    }

    @Override
    public ReactorPortData getScreenOpeningData(ServerPlayerEntity player) {
        return new ReactorPortData(pos);
    }

    @Override
    protected void writeNbt(NbtCompound nbt, RegistryWrapper.WrapperLookup registries) {
        super.writeNbt(nbt, registries);
        nbt.putLong("Energy", energyStorage.amount);
    }

    @Override
    protected void readNbt(NbtCompound nbt, RegistryWrapper.WrapperLookup registries) {
        super.readNbt(nbt, registries);
        energyStorage.amount = Math.max(0L, Math.min(CAPACITY, nbt.getLong("Energy")));
    }
}
