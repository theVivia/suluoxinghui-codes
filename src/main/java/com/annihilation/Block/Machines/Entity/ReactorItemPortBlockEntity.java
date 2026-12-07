package com.annihilation.Block.Machines.Entity;

import com.annihilation.Block.Machines.WastePortBlock;
import com.annihilation.Block.ScreenHandler.ReactorPortScreenHandler;
import com.annihilation.Block.data.ReactorPortData;
import com.annihilation.registry.ModBlockEntities;
import com.annihilation.registry.ModItems;
import net.fabricmc.fabric.api.screenhandler.v1.ExtendedScreenHandlerFactory;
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
import org.jetbrains.annotations.Nullable;

public class ReactorItemPortBlockEntity extends BlockEntity implements SidedInventory,
        ExtendedScreenHandlerFactory<ReactorPortData> {

    private static final int[] ALL_SLOTS = {0};

    private final DefaultedList<ItemStack> items = DefaultedList.ofSize(1, ItemStack.EMPTY);

    public ReactorItemPortBlockEntity(BlockPos pos, BlockState state) {
        super(ModBlockEntities.REACTOR_ITEM_PORT_BLOCK_ENTITY, pos, state);
    }

    public boolean isOutput() {
        return getCachedState().getBlock() instanceof WastePortBlock;
    }

    public ItemStack extractFuelRod() {
        for (int i = 0; i < items.size(); i++) {
            ItemStack stack = items.get(i);
            if (stack.isOf(ModItems.FUEL_ROD) || stack.isOf(ModItems.SIX_FUEL_ROD)) {
                ItemStack result = stack.split(1);
                markDirty();
                return result;
            }
        }
        return ItemStack.EMPTY;
    }

    public boolean insertWaste(ItemStack stack) {
        int remaining = stack.getCount();
        for (int i = 0; i < items.size() && remaining > 0; i++) {
            ItemStack slot = items.get(i);
            if (slot.isEmpty()) {
                ItemStack copy = stack.copy();
                copy.setCount(remaining);
                items.set(i, copy);
                remaining = 0;
            } else if (slot.isOf(stack.getItem()) && slot.getCount() < slot.getMaxCount()) {
                int moved = Math.min(remaining, slot.getMaxCount() - slot.getCount());
                slot.increment(moved);
                remaining -= moved;
            }
        }
        if (remaining != stack.getCount()) {
            markDirty();
        }
        return remaining == 0;
    }

    @Override
    public int[] getAvailableSlots(Direction side) {
        return ALL_SLOTS;
    }

    @Override
    public boolean canInsert(int slot, ItemStack stack, @Nullable Direction dir) {
        return !isOutput() && (stack.isOf(ModItems.FUEL_ROD) || stack.isOf(ModItems.SIX_FUEL_ROD));
    }

    @Override
    public boolean canExtract(int slot, ItemStack stack, Direction dir) {
        return isOutput();
    }

    @Override
    public int size() {
        return items.size();
    }

    @Override
    public boolean isEmpty() {
        return items.stream().allMatch(ItemStack::isEmpty);
    }

    @Override
    public ItemStack getStack(int slot) {
        return items.get(slot);
    }

    @Override
    public ItemStack removeStack(int slot, int amount) {
        ItemStack result = Inventories.splitStack(items, slot, amount);
        if (!result.isEmpty()) {
            markDirty();
        }
        return result;
    }

    @Override
    public ItemStack removeStack(int slot) {
        return Inventories.removeStack(items, slot);
    }

    @Override
    public void setStack(int slot, ItemStack stack) {
        items.set(slot, stack);
        markDirty();
    }

    @Override
    public boolean canPlayerUse(PlayerEntity player) {
        return true;
    }

    @Override
    public void clear() {
        items.clear();
    }

    @Override
    public Text getDisplayName() {
        return Text.translatable(getCachedState().getBlock().getTranslationKey());
    }

    @Override
    public ScreenHandler createMenu(int syncId, PlayerInventory inventory, PlayerEntity player) {
        return new ReactorPortScreenHandler(syncId, inventory, this);
    }

    @Override
    public ReactorPortData getScreenOpeningData(ServerPlayerEntity player) {
        return new ReactorPortData(pos);
    }

    @Override
    protected void writeNbt(NbtCompound nbt, RegistryWrapper.WrapperLookup registries) {
        super.writeNbt(nbt, registries);
        Inventories.writeNbt(nbt, items, registries);
    }

    @Override
    protected void readNbt(NbtCompound nbt, RegistryWrapper.WrapperLookup registries) {
        super.readNbt(nbt, registries);
        items.clear();
        Inventories.readNbt(nbt, items, registries);
    }
}
