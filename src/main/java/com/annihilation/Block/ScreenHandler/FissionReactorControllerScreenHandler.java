package com.annihilation.Block.ScreenHandler;

import com.annihilation.Block.Machines.Entity.FissionReactorControllerBlockEntity;
import com.annihilation.Block.data.FissionReactorData;
import com.annihilation.registry.ModScreenHandlers;
import net.minecraft.entity.player.PlayerEntity;
import net.minecraft.entity.player.PlayerInventory;
import net.minecraft.item.ItemStack;
import net.minecraft.screen.PropertyDelegate;
import net.minecraft.screen.ScreenHandler;
import net.minecraft.screen.slot.Slot;

public class FissionReactorControllerScreenHandler extends ScreenHandler {

    private final FissionReactorControllerBlockEntity blockEntity;
    private final PropertyDelegate propertyDelegate;

    public FissionReactorControllerScreenHandler(int syncId, PlayerInventory inventory, FissionReactorData data) {
        this(syncId, inventory, (FissionReactorControllerBlockEntity) data.getBlockEntity(inventory.player));
    }

    public FissionReactorControllerScreenHandler(int syncId, PlayerInventory inventory,
                                                 FissionReactorControllerBlockEntity blockEntity) {
        super(ModScreenHandlers.FISSION_REACTOR_CONTROLLER_SCREEN_HANDLER, syncId);
        this.blockEntity = blockEntity;

        final int[] synced = new int[6];
        final boolean client = inventory.player.getWorld().isClient();
        this.propertyDelegate = new PropertyDelegate() {
            @Override
            public int get(int index) {
                if (client) {
                    return synced[index];
                }
                return switch (index) {
                    case 0 -> blockEntity.getHeat();
                    case 1 -> blockEntity.getBurnTicks() / 100;
                    case 2 -> blockEntity.isEmergencyStopped() ? 1 : 0;
                    case 3 -> blockEntity.isFormed() ? 1 : 0;
                    case 4 -> blockEntity.getBurnTotalTicks() / 100;
                    case 5 -> blockEntity.getEnergyPerTick() / 1_000;
                    default -> 0;
                };
            }

            @Override
            public void set(int index, int value) {
                synced[index] = value;
            }

            @Override
            public int size() {
                return 6;
            }
        };
        addProperties(propertyDelegate);

        for (int i = 0; i < 3; ++i) {
            for (int j = 0; j < 9; ++j) {
                addSlot(new Slot(inventory, j + i * 9 + 9, 25 + j * 18, 105 + i * 18));
            }
        }
        for (int i = 0; i < 9; ++i) {
            addSlot(new Slot(inventory, i, 25 + i * 18, 163));
        }
    }

    public int getHeat() {
        return propertyDelegate.get(0);
    }

    public int getBurnTicks() {
        return propertyDelegate.get(1) * 100;
    }

    public int getBurnTotalTicks() {
        return propertyDelegate.get(4) * 100;
    }

    public int getEnergyPerTick() {
        return propertyDelegate.get(5) * 1_000;
    }

    public boolean isEmergencyStopped() {
        return propertyDelegate.get(2) != 0;
    }

    public boolean isFormed() {
        return propertyDelegate.get(3) != 0;
    }

    public FissionReactorControllerBlockEntity blockEntity() {
        return blockEntity;
    }

    @Override
    public ItemStack quickMove(PlayerEntity player, int slot) {
        return ItemStack.EMPTY;
    }

    @Override
    public boolean canUse(PlayerEntity player) {
        return player.getWorld().getBlockEntity(blockEntity.getPos()) == blockEntity;
    }
}
