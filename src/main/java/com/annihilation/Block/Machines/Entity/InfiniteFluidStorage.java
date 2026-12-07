package com.annihilation.Block.Machines.Entity;

import net.fabricmc.fabric.api.transfer.v1.fluid.FluidConstants;
import net.fabricmc.fabric.api.transfer.v1.fluid.FluidVariant;
import net.fabricmc.fabric.api.transfer.v1.storage.Storage;
import net.fabricmc.fabric.api.transfer.v1.storage.StorageView;
import net.fabricmc.fabric.api.transfer.v1.transaction.TransactionContext;
import net.minecraft.fluid.Fluid;

import java.util.Iterator;
import java.util.List;

/**
 * 无限只读提取流体存储（供无尽水源、无尽冷却液源、无限以太源向 Fabric FluidStorage.SIDED 开放，
 * 让流体管道自动伸臂连接并实现无限速率直抽）。
 */
public final class InfiniteFluidStorage implements Storage<FluidVariant> {

    private static final long INFINITE_AMOUNT = FluidConstants.BUCKET * 10_000L;
    private final FluidVariant variant;
    private final StorageView<FluidVariant> view;

    public InfiniteFluidStorage(Fluid fluid) {
        this.variant = FluidVariant.of(fluid);
        this.view = new StorageView<>() {
            @Override
            public long extract(FluidVariant resource, long maxAmount, TransactionContext transaction) {
                return resource.equals(variant) ? Math.max(0L, maxAmount) : 0L;
            }

            @Override
            public boolean isResourceBlank() {
                return variant.isBlank();
            }

            @Override
            public FluidVariant getResource() {
                return variant;
            }

            @Override
            public long getAmount() {
                return INFINITE_AMOUNT;
            }

            @Override
            public long getCapacity() {
                return INFINITE_AMOUNT;
            }
        };
    }

    @Override
    public boolean supportsInsertion() {
        return false;
    }

    @Override
    public long insert(FluidVariant resource, long maxAmount, TransactionContext transaction) {
        return 0L;
    }

    @Override
    public boolean supportsExtraction() {
        return true;
    }

    @Override
    public long extract(FluidVariant resource, long maxAmount, TransactionContext transaction) {
        return resource.equals(variant) ? Math.max(0L, maxAmount) : 0L;
    }

    @Override
    public Iterator<StorageView<FluidVariant>> iterator() {
        return List.of(view).iterator();
    }
}
