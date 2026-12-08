package com.annihilation.Block.Machines.Entity;

import com.annihilation.Block.ScreenHandler.FurnaceGeneratorScreenHandler;
import com.annihilation.Block.data.FurnaceGeneratorData;
import com.annihilation.inventory.ImplementedInventory;
import com.annihilation.registry.ModBlockEntities;
import net.fabricmc.fabric.api.screenhandler.v1.ExtendedScreenHandlerFactory;
import net.minecraft.block.BlockState;
import net.minecraft.block.entity.BlockEntity;
import net.minecraft.entity.player.PlayerEntity;
import net.minecraft.entity.player.PlayerInventory;
import net.minecraft.inventory.Inventories;
import net.minecraft.item.ItemStack;
import net.minecraft.nbt.NbtCompound;
import net.minecraft.registry.RegistryWrapper;
import net.minecraft.screen.ScreenHandler;
import net.minecraft.server.network.ServerPlayerEntity;
import net.minecraft.text.Text;
import net.minecraft.util.collection.DefaultedList;
import net.minecraft.util.math.BlockPos;
import net.minecraft.world.World;
import org.jetbrains.annotations.Nullable;
import team.reborn.energy.api.EnergyStorage;
import team.reborn.energy.api.EnergyStorageUtil;
import team.reborn.energy.api.base.SimpleEnergyStorage;
import net.fabricmc.fabric.api.registry.FuelRegistry;
import net.fabricmc.fabric.api.transfer.v1.transaction.TransactionContext;
import net.fabricmc.fabric.api.transfer.v1.transaction.Transaction;
import net.minecraft.util.math.Direction;

public class FurnaceGeneratorBlockEntity extends BlockEntity implements ExtendedScreenHandlerFactory<FurnaceGeneratorData>, ImplementedInventory ,EnergyStorage{

    public FurnaceGeneratorBlockEntity(BlockPos pos, BlockState state){
        super(ModBlockEntities.FURNACE_GENERATOR_BLOCK_ENTITY, pos, state);
    }

    private static final long CAPACITY = 300_000;
    private final SimpleEnergyStorage energyStorage =
            new SimpleEnergyStorage(CAPACITY, CAPACITY, CAPACITY) {
                @Override
                protected void onFinalCommit() {
                    markDirty();
                }
            };

    // 每 tick 发电量（与同事 5fcf3fa 设定一致：1,200 E/t）
    public static final int ENERGY_PER_TICK = 1_200;

    // 当前燃料剩余燃烧 tick
    private int burnTime = 0;

    // 当前燃料总燃烧 tick，用来画 GUI 火焰进度
    private int burnTimeTotal = 0;

    @Override
    public long insert(long maxAmount,TransactionContext transaction){
        return energyStorage.insert(maxAmount,transaction);
    }

    @Override
    public long extract(long maxAmount,TransactionContext transaction){
        return energyStorage.extract(maxAmount,transaction);
    }

    @Override
    public long getAmount(){
        return energyStorage.getAmount();
    }

    @Override
    public long getCapacity(){
        return energyStorage.getCapacity();
    }

    // 发电机只对外输出，不接受外部充电
    @Override
    public boolean supportsInsertion() {
        return false;
    }

    // 当前剩余燃烧 tick
    public int getBurnTime() {
        return burnTime;
    }

    // 当前燃料总燃烧 tick
    public int getBurnTimeTotal() {
        return burnTimeTotal;
    }

    // 当前电量，给 GUI 同步用
    public long getEnergy() {
        return energyStorage.amount;
    }

    @Override
    public DefaultedList<ItemStack> getItems() {
        return this.inventory;
    }

    // 限制漏斗/管道只能往燃料槽塞燃料，绝不反抽燃料
    @Override
    public boolean canInsert(int slot, ItemStack stack, @Nullable Direction side) {
        return slot == FUEL_SLOT && FuelRegistry.INSTANCE.get(stack.getItem()) != null;
    }

    @Override
    public boolean canExtract(int slot, ItemStack stack, Direction side) {
        return false;
    }

    @Override
    public Text getDisplayName() {
        return Text.translatable("container.furnace_generator");
    }

    @Nullable
    @Override
    public ScreenHandler createMenu(int syncId, PlayerInventory playerInventory, PlayerEntity player) {
        return new FurnaceGeneratorScreenHandler(syncId, playerInventory, this);
    }

    @Override
    public FurnaceGeneratorData getScreenOpeningData(ServerPlayerEntity player) {
        return new FurnaceGeneratorData(pos);
    }

    @Override
    protected void writeNbt(NbtCompound nbt, RegistryWrapper.WrapperLookup registryLookup){
        super.writeNbt(nbt, registryLookup);
        Inventories.writeNbt(nbt, this.inventory, registryLookup);
        nbt.putLong("energy", energyStorage.amount);
        // 保存燃烧状态，重进世界不丢进度
        nbt.putInt("burnTime", burnTime);
        nbt.putInt("burnTimeTotal", burnTimeTotal);
    }

    @Override
    protected void readNbt(NbtCompound nbt, RegistryWrapper.WrapperLookup registryLookup) {
        super.readNbt(nbt, registryLookup);
        Inventories.readNbt(nbt, this.inventory, registryLookup);
        energyStorage.amount = Math.max(0L, Math.min(CAPACITY, nbt.getLong("energy")));
        // 读回燃烧状态
        burnTime = nbt.getInt("burnTime");
        burnTimeTotal = nbt.getInt("burnTimeTotal");
    }

    @Override
    public int getMaxCountPerStack(){
        return 64;
    }

    public void tick(World world, BlockPos pos, BlockState state){
        if (world.isClient()){
            return;
        }
        boolean dirty = false;

        if (burnTime > 0) {
            // 正在燃烧：只有电量没满才继续发电
            if (energyStorage.amount < CAPACITY) {
                // 加电，最多到容量上限
                energyStorage.amount = Math.min(CAPACITY, energyStorage.amount + ENERGY_PER_TICK);
                // 消耗 1 tick 燃料
                burnTime--;
                // 烧完立刻复位，箭头随之归零
                if (burnTime == 0) {
                    burnTimeTotal = 0;
                }
                dirty = true;
            }
            // 电量满时 burnTime 不减，燃料暂停消耗
        } else if (energyStorage.amount < CAPACITY) {
            // 没在燃烧：尝试从燃料槽取一份新燃料
            ItemStack fuel = getStack(FUEL_SLOT);
            if (!fuel.isEmpty()) {
                // 查 Fabric 燃料表：煤 1600、煤炭块 16000
                Integer fuelTime = FuelRegistry.INSTANCE.get(fuel.getItem());
                if (fuelTime != null && fuelTime > 0) {
                    burnTime = fuelTime;       // 开始燃烧
                    burnTimeTotal = fuelTime;  // 记录总时长给 GUI
                    fuel.decrement(1);         // 消耗 1 个燃料
                    dirty = true;
                }
            }
        }

        // 向六个相邻面输出能量
        for (Direction direction : Direction.values()) {
            EnergyStorage target = EnergyStorage.SIDED.find(world, pos.offset(direction), direction.getOpposite());
            if (target == null || target == this || !target.supportsInsertion()) {
                continue;
            }
            try (Transaction transaction = Transaction.openOuter()) {
                long moved = EnergyStorageUtil.move(this, target, 4_000, transaction);
                if (moved > 0) {
                    transaction.commit();
                    dirty = true;
                }
            }
        }

        //避免每 tick 触发区块保存
        if (dirty) {
            markDirty();
        }
    }

    // 燃料槽
    private final DefaultedList<ItemStack> inventory = DefaultedList.ofSize(1, ItemStack.EMPTY);
    private static final int FUEL_SLOT = 0;

    @Override
    public boolean canPlayerUse(PlayerEntity player) {
        return player.getBlockPos().isWithinDistance(getPos(), 8.0);
    }
}
