package com.annihilation.Block.Machines.Entity;

import com.annihilation.registry.ModBlockEntities;
import com.annihilation.Block.ScreenHandler.ReactorCoolantPortScreenHandler;
import com.annihilation.Block.data.ReactorPortData;
import net.fabricmc.fabric.api.screenhandler.v1.ExtendedScreenHandlerFactory;
import net.fabricmc.fabric.api.transfer.v1.fluid.FluidConstants;
import net.fabricmc.fabric.api.transfer.v1.fluid.FluidVariant;
import net.fabricmc.fabric.api.transfer.v1.storage.base.SingleVariantStorage;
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

public class CoolantPortBlockEntity extends BlockEntity implements ExtendedScreenHandlerFactory<ReactorPortData> {

    public static final long CAPACITY = 100 * FluidConstants.BUCKET;

    public final SingleVariantStorage<FluidVariant> storage = new SingleVariantStorage<>() {
        @Override
        protected FluidVariant getBlankVariant() {
            return FluidVariant.blank();
        }

        @Override
        protected long getCapacity(FluidVariant variant) {
            return CAPACITY;
        }

        @Override
        protected void onFinalCommit() {
            markDirty();
        }
    };

    public CoolantPortBlockEntity(BlockPos pos, BlockState state) {
        super(ModBlockEntities.COOLANT_PORT_BLOCK_ENTITY, pos, state);
    }

    @Override
    public Text getDisplayName() {
        return Text.translatable("block.annihilation.coolant_port");
    }

    @Override
    public ScreenHandler createMenu(int syncId, PlayerInventory inventory, PlayerEntity player) {
        return new ReactorCoolantPortScreenHandler(syncId, inventory, this);
    }

    @Override
    public ReactorPortData getScreenOpeningData(ServerPlayerEntity player) {
        return new ReactorPortData(pos);
    }

    @Override
    protected void writeNbt(NbtCompound nbt, RegistryWrapper.WrapperLookup registries) {
        super.writeNbt(nbt, registries);
        SingleVariantStorage.writeNbt(storage, FluidVariant.CODEC, nbt, registries);
    }

    @Override
    protected void readNbt(NbtCompound nbt, RegistryWrapper.WrapperLookup registries) {
        super.readNbt(nbt, registries);
        SingleVariantStorage.readNbt(storage, FluidVariant.CODEC, FluidVariant::blank, nbt, registries);
    }
}
