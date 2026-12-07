package com.annihilation.Block.Machines.Entity;

import com.annihilation.Block.Machines.CoolantProcessorBlock;
import com.annihilation.Block.ScreenHandler.CoolantProcessorScreenHandler;
import com.annihilation.Block.data.CoolantProcessorData;
import com.annihilation.registry.ModBlockEntities;
import com.annihilation.registry.ModFluids;
import com.annihilation.registry.ModItems;
import net.fabricmc.fabric.api.screenhandler.v1.ExtendedScreenHandlerFactory;
import net.fabricmc.fabric.api.transfer.v1.fluid.FluidConstants;
import net.fabricmc.fabric.api.transfer.v1.fluid.FluidVariant;
import net.fabricmc.fabric.api.transfer.v1.storage.base.SingleVariantStorage;
import net.fabricmc.fabric.api.transfer.v1.transaction.Transaction;
import net.fabricmc.fabric.api.transfer.v1.transaction.TransactionContext;
import net.fabricmc.fabric.api.transfer.v1.transaction.base.SnapshotParticipant;
import net.minecraft.block.BlockState;
import net.minecraft.block.entity.BlockEntity;
import net.minecraft.entity.player.PlayerEntity;
import net.minecraft.entity.player.PlayerInventory;
import net.minecraft.inventory.Inventories;
import net.minecraft.inventory.SidedInventory;
import net.minecraft.item.ItemStack;
import net.minecraft.nbt.NbtCompound;
import net.minecraft.registry.RegistryWrapper;
import net.minecraft.screen.ScreenHandler;
import net.minecraft.server.network.ServerPlayerEntity;
import net.minecraft.text.Text;
import net.minecraft.util.collection.DefaultedList;
import net.minecraft.util.math.BlockPos;
import net.minecraft.util.math.Direction;
import net.minecraft.world.World;
import org.jetbrains.annotations.Nullable;
import team.reborn.energy.api.EnergyStorage;
import team.reborn.energy.api.EnergyStorageUtil;

public class CoolantProcessorBlockEntity extends BlockEntity implements SidedInventory,
        EnergyStorage, ExtendedScreenHandlerFactory<CoolantProcessorData> {

    public static final long ENERGY_CAPACITY = 100_000;
    public static final long FLUID_CAPACITY = 10 * FluidConstants.BUCKET;
    public static final long WATER_PER_OPERATION = FluidConstants.BUCKET;
    public static final long COOLANT_PER_OPERATION = FluidConstants.BUCKET;
    public static final int PROCESS_TICKS = 200;
    public static final long ENERGY_PER_TICK = 2_000;

    private final DefaultedList<ItemStack> items = DefaultedList.ofSize(1, ItemStack.EMPTY);
    private long energy;
    private int progress;

    public final SingleVariantStorage<FluidVariant> waterTank = new SingleVariantStorage<>() {
        @Override
        protected FluidVariant getBlankVariant() {
            return FluidVariant.blank();
        }

        @Override
        protected long getCapacity(FluidVariant variant) {
            return FLUID_CAPACITY;
        }

        @Override
        protected boolean canInsert(FluidVariant variant) {
            return variant.isOf(net.minecraft.fluid.Fluids.WATER);
        }
    };

    public final SingleVariantStorage<FluidVariant> coolantTank = new SingleVariantStorage<>() {
        @Override
        protected FluidVariant getBlankVariant() {
            return FluidVariant.blank();
        }

        @Override
        protected long getCapacity(FluidVariant variant) {
            return FLUID_CAPACITY;
        }

        @Override
        protected boolean canInsert(FluidVariant variant) {
            return variant.isOf(ModFluids.COOLANT);
        }
    };

    public CoolantProcessorBlockEntity(BlockPos pos, BlockState state) {
        super(ModBlockEntities.COOLANT_PROCESSOR_BLOCK_ENTITY, pos, state);
    }

    public void tick(World world, BlockPos pos, BlockState state) {
        if (world.isClient()) {
            return;
        }
        pullEnergy(world, pos);
        if (canStart()) {
            if (energy < ENERGY_PER_TICK) {
                return;
            }
            energy -= ENERGY_PER_TICK;
            progress++;
            if (progress >= PROCESS_TICKS) {
                finishOperation();
                progress = 0;
            }
            markDirty();
        } else if (progress > 0) {
            progress = 0;
            markDirty();
        }
    }

    private boolean canStart() {
        if (items.get(0).isEmpty() || !items.get(0).isOf(ModItems.FLUORITE_DUST)) {
            return false;
        }
        if (waterTank.amount < WATER_PER_OPERATION) {
            return false;
        }
        return coolantTank.amount + COOLANT_PER_OPERATION <= FLUID_CAPACITY;
    }

    private void finishOperation() {
        items.get(0).decrement(1);
        if (items.get(0).isEmpty()) {
            items.set(0, ItemStack.EMPTY);
        }
        try (Transaction transaction = Transaction.openOuter()) {
            long moved = waterTank.extract(FluidVariant.of(net.minecraft.fluid.Fluids.WATER),
                    WATER_PER_OPERATION, transaction);
            if (moved == WATER_PER_OPERATION) {
                long inserted = coolantTank.insert(FluidVariant.of(ModFluids.COOLANT),
                        COOLANT_PER_OPERATION, transaction);
                if (inserted == COOLANT_PER_OPERATION) {
                    transaction.commit();
                }
            }
        }
    }

    private void pullEnergy(World world, BlockPos pos) {
        long need = ENERGY_CAPACITY - energy;
        if (need <= 0) {
            return;
        }
        for (Direction direction : Direction.values()) {
            EnergyStorage source = EnergyStorage.SIDED.find(world, pos.offset(direction), direction.getOpposite());
            if (source == null || source == this || !source.supportsExtraction()) {
                continue;
            }
            try (Transaction transaction = Transaction.openOuter()) {
                long moved = EnergyStorageUtil.move(source, this, need, transaction);
                if (moved > 0) {
                    transaction.commit();
                    need -= moved;
                }
            }
            if (need <= 0) {
                return;
            }
        }
    }

    public long getEnergy() {
        return energy;
    }

    public long getWaterAmount() {
        return waterTank.amount;
    }

    public long getCoolantAmount() {
        return coolantTank.amount;
    }

    public int getProgress() {
        return progress;
    }

    private final SnapshotParticipant<Long> energySnapshot = new SnapshotParticipant<>() {
        @Override
        protected Long createSnapshot() {
            return energy;
        }

        @Override
        protected void readSnapshot(Long snapshot) {
            energy = snapshot;
        }

        @Override
        protected void onFinalCommit() {
            markDirty();
        }
    };

    @Override
    public long insert(long maxAmount, TransactionContext transaction) {
        if (maxAmount <= 0) {
            return 0;
        }
        long inserted = Math.min(maxAmount, ENERGY_CAPACITY - energy);
        if (inserted <= 0) {
            return 0;
        }
        energySnapshot.updateSnapshots(transaction);
        energy += inserted;
        return inserted;
    }

    private static final int[] ALL_SLOTS = {0};

    @Override
    public int[] getAvailableSlots(Direction side) {
        return ALL_SLOTS;
    }

    @Override
    public boolean canInsert(int slot, ItemStack stack, @Nullable Direction dir) {
        return slot == 0 && stack.isOf(ModItems.FLUORITE_DUST);
    }

    @Override
    public boolean canExtract(int slot, ItemStack stack, Direction dir) {
        return false;
    }

    @Override
    public boolean supportsExtraction() {
        return false;
    }

    @Override
    public long extract(long maxAmount, TransactionContext transaction) {
        return 0;
    }

    @Override
    public long getAmount() {
        return energy;
    }

    @Override
    public long getCapacity() {
        return ENERGY_CAPACITY;
    }

    public DefaultedList<ItemStack> getItems() {
        return items;
    }

    @Override
    public Text getDisplayName() {
        return Text.translatable("block.annihilation.coolant_processor");
    }

    @Override
    public ScreenHandler createMenu(int syncId, PlayerInventory inventory, PlayerEntity player) {
        return new CoolantProcessorScreenHandler(syncId, inventory, this);
    }

    @Override
    public CoolantProcessorData getScreenOpeningData(ServerPlayerEntity player) {
        return new CoolantProcessorData(pos);
    }

    @Override
    protected void writeNbt(NbtCompound nbt, RegistryWrapper.WrapperLookup registries) {
        super.writeNbt(nbt, registries);
        Inventories.writeNbt(nbt, items, registries);
        nbt.putLong("Energy", energy);
        nbt.putInt("Progress", progress);
        NbtCompound waterNbt = new NbtCompound();
        SingleVariantStorage.writeNbt(waterTank, FluidVariant.CODEC, waterNbt, registries);
        nbt.put("WaterTank", waterNbt);
        NbtCompound coolantNbt = new NbtCompound();
        SingleVariantStorage.writeNbt(coolantTank, FluidVariant.CODEC, coolantNbt, registries);
        nbt.put("CoolantTank", coolantNbt);
    }

    @Override
    protected void readNbt(NbtCompound nbt, RegistryWrapper.WrapperLookup registries) {
        super.readNbt(nbt, registries);
        items.clear();
        Inventories.readNbt(nbt, items, registries);
        energy = nbt.getLong("Energy");
        progress = nbt.getInt("Progress");
        SingleVariantStorage.readNbt(waterTank, FluidVariant.CODEC, FluidVariant::blank,
                nbt.getCompound("WaterTank"), registries);
        SingleVariantStorage.readNbt(coolantTank, FluidVariant.CODEC, FluidVariant::blank,
                nbt.getCompound("CoolantTank"), registries);
    }

    @Override
    public int size() {
        return items.size();
    }

    @Override
    public boolean isEmpty() {
        return items.get(0).isEmpty();
    }

    @Override
    public ItemStack getStack(int slot) {
        return items.get(slot);
    }

    @Override
    public ItemStack removeStack(int slot, int amount) {
        return Inventories.splitStack(items, slot, amount);
    }

    @Override
    public ItemStack removeStack(int slot) {
        return Inventories.removeStack(items, slot);
    }

    @Override
    public void setStack(int slot, ItemStack stack) {
        items.set(slot, stack);
        if (stack.getCount() > getMaxCountPerStack()) {
            stack.setCount(getMaxCountPerStack());
        }
    }

    @Override
    public boolean canPlayerUse(PlayerEntity player) {
        return player.getWorld().getBlockEntity(pos) == this
                && player.squaredDistanceTo(pos.getX() + 0.5, pos.getY() + 0.5, pos.getZ() + 0.5) <= 64.0;
    }

    @Override
    public void clear() {
        items.clear();
    }
}
