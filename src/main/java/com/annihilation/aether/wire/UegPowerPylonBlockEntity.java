package com.annihilation.aether.wire;

import com.annihilation.aether.registry.AetherBlocks;
import net.fabricmc.fabric.api.transfer.v1.transaction.Transaction;
import net.minecraft.block.Block;
import net.minecraft.block.BlockState;
import net.minecraft.block.entity.BlockEntity;
import net.minecraft.nbt.NbtCompound;
import net.minecraft.registry.RegistryWrapper;
import net.minecraft.server.world.ServerWorld;
import net.minecraft.util.math.BlockPos;
import net.minecraft.util.math.Direction;
import net.minecraft.world.World;
import team.reborn.energy.api.EnergyStorage;
import team.reborn.energy.api.EnergyStorageUtil;
import team.reborn.energy.api.base.SimpleEnergyStorage;

/**
 * UEG 输能中继塔 BlockEntity（纯有线架空能网中继节点）：
 * - 10M E 稳压储能核，支持最多 8 条架空导线转接；
 * - 仅通过架空导线与六面紧邻方块/能源管道传输能量，不具备无线供能功能（无线供能专属于 UEG 无线供能桩）。
 */
public class UegPowerPylonBlockEntity extends BlockEntity {

    public static final long CAPACITY_E = 10_000_000L;
    public static final long MAX_IO_E = 5_000_000L;

    public final SimpleEnergyStorage energy = new SimpleEnergyStorage(CAPACITY_E, MAX_IO_E, MAX_IO_E) {
        @Override
        protected void onFinalCommit() {
            markDirty();
        }
    };

    private boolean gridPowered = false;

    public UegPowerPylonBlockEntity(BlockPos pos, BlockState state) {
        super(AetherBlocks.UEG_POWER_PYLON_BLOCK_ENTITY, pos, state);
    }

    public void setGridPowered(boolean powered) {
        this.gridPowered = powered;
    }

    public static void serverTick(World world, BlockPos pos, BlockState state, UegPowerPylonBlockEntity be) {
        if (world.isClient() || !(world instanceof ServerWorld sw)) {
            return;
        }

        // 1. 从六面紧邻的产能设备/能源管道引入能量到稳压仓
        long room = CAPACITY_E - be.energy.amount;
        if (room > 0) {
            for (Direction d : Direction.values()) {
                if (room <= 0) break;
                BlockPos np = pos.offset(d);
                BlockEntity nbe = sw.getBlockEntity(np);
                if (nbe instanceof UegPowerPylonBlockEntity || nbe instanceof UegWirelessPowerHubBlockEntity) continue;
                EnergyStorage src = EnergyStorage.SIDED.find(sw, np, d.getOpposite());
                if (src != null && src.supportsExtraction() && src.getAmount() > 0) {
                    try (Transaction tx = Transaction.openOuter()) {
                        long moved = EnergyStorageUtil.move(src, be.energy, Math.min(room, MAX_IO_E), tx);
                        if (moved > 0) {
                            tx.commit();
                            room -= moved;
                        }
                    }
                }
            }
        }

        // 2. 向六面紧邻的用能设备/能源管道输出能量（纯有线直连，严禁无线供能）
        if (be.energy.amount > 0) {
            long budget = Math.min(be.energy.amount, MAX_IO_E);
            for (Direction d : Direction.values()) {
                if (budget <= 0 || be.energy.amount <= 0) break;
                BlockPos np = pos.offset(d);
                BlockEntity nbe = sw.getBlockEntity(np);
                if (nbe instanceof UegPowerPylonBlockEntity || nbe instanceof UegRelayPostBlockEntity) continue;
                EnergyStorage dst = EnergyStorage.SIDED.find(sw, np, d.getOpposite());
                if (dst != null && dst.supportsInsertion() && !dst.supportsExtraction() && dst.getAmount() < dst.getCapacity()) {
                    try (Transaction tx = Transaction.openOuter()) {
                        long moved = EnergyStorageUtil.move(be.energy, dst, budget, tx);
                        if (moved > 0) {
                            tx.commit();
                            budget -= moved;
                        }
                    }
                }
            }
        }

        boolean lit = be.energy.amount > 0 || be.gridPowered;
        be.gridPowered = false;
        if (state.contains(UegPowerPylonBlock.POWERED) && state.get(UegPowerPylonBlock.POWERED) != lit) {
            sw.setBlockState(pos, state.with(UegPowerPylonBlock.POWERED, lit), Block.NOTIFY_ALL);
        }
    }

    @Override
    protected void writeNbt(NbtCompound nbt, RegistryWrapper.WrapperLookup registries) {
        super.writeNbt(nbt, registries);
        nbt.putLong("Energy", energy.amount);
    }

    @Override
    protected void readNbt(NbtCompound nbt, RegistryWrapper.WrapperLookup registries) {
        super.readNbt(nbt, registries);
        energy.amount = Math.max(0L, Math.min(CAPACITY_E, nbt.getLong("Energy")));
    }
}
