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

import java.util.ArrayList;
import java.util.Collections;
import java.util.List;

/**
 * UEG 输电中继塔 BlockEntity：
 * - 10M E 稳压电容；
 * - 每 15 tick 刷新一次半径 8 格内所有受电设备缓存（零卡顿）；
 * - 既可接入全维度架空导线网，也可独立贴发电机直接无线覆盖半径 8 格设备！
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

    private List<BlockPos> cachedDevices = Collections.emptyList();
    private long lastScanTick = -100L;
    private boolean gridPowered = false;

    public UegPowerPylonBlockEntity(BlockPos pos, BlockState state) {
        super(AetherBlocks.UEG_POWER_PYLON_BLOCK_ENTITY, pos, state);
    }

    public void setGridPowered(boolean powered) {
        this.gridPowered = powered;
    }

    public List<BlockPos> getCachedCoveredDevices(ServerWorld sw) {
        long now = sw.getTime();
        if (now - lastScanTick >= 15L || cachedDevices == null) {
            lastScanTick = now;
            int r = WireNetworkState.PYLON_SUPPLY_RADIUS;
            List<BlockPos> found = new ArrayList<>();
            BlockPos.Mutable m = new BlockPos.Mutable();
            int ox = pos.getX(), oy = pos.getY(), oz = pos.getZ();
            int r2 = r * r;
            for (int dx = -r; dx <= r; dx++) {
                for (int dz = -r; dz <= r; dz++) {
                    if (dx * dx + dz * dz > r2) continue;
                    for (int dy = -4; dy <= 5; dy++) {
                        if (dx == 0 && dy == 0 && dz == 0) continue;
                        m.set(ox + dx, oy + dy, oz + dz);
                        if (!sw.isChunkLoaded(m)) continue;
                        BlockEntity nbe = sw.getBlockEntity(m);
                        if (nbe == null || nbe instanceof UegPowerPylonBlockEntity || nbe instanceof UegRelayPostBlockEntity) {
                            continue;
                        }
                        if (nbe instanceof com.annihilation.Block.Machines.Entity.PipeBlockEntity) {
                            continue;
                        }
                        EnergyStorage st = WireNetworkState.findAnyEnergyStorage(sw, m);
                        if (st != null && st.supportsInsertion()) {
                            found.add(m.toImmutable());
                        }
                    }
                }
            }
            cachedDevices = found;
        }
        return cachedDevices;
    }

    public static void serverTick(World world, BlockPos pos, BlockState state, UegPowerPylonBlockEntity be) {
        if (world.isClient() || !(world instanceof ServerWorld sw)) {
            return;
        }

        // 1. 从 6 面紧邻供电源拉电入电容
        long room = CAPACITY_E - be.energy.amount;
        if (room > 0) {
            for (Direction d : Direction.values()) {
                if (room <= 0) break;
                BlockPos np = pos.offset(d);
                if (sw.getBlockEntity(np) instanceof UegPowerPylonBlockEntity) continue;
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

        // 2. 用内部电容直接向半径 8 格内全部机器/充能底座无线供电
        if (be.energy.amount > 0) {
            List<BlockPos> targets = be.getCachedCoveredDevices(sw);
            if (!targets.isEmpty()) {
                long budget = Math.min(be.energy.amount, MAX_IO_E);
                int n = targets.size();
                for (int i = 0; i < n && be.energy.amount > 0 && budget > 0; i++) {
                    BlockPos tp = targets.get(i);
                    if (!sw.isChunkLoaded(tp)) continue;
                    EnergyStorage dst = WireNetworkState.findAnyEnergyStorage(sw, tp);
                    if (dst == null || !dst.supportsInsertion() || dst.getAmount() >= dst.getCapacity()) continue;
                    long slice = Math.min(budget, Math.max(1L, budget / (n - i)));
                    try (Transaction tx = Transaction.openOuter()) {
                        long moved = EnergyStorageUtil.move(be.energy, dst, slice, tx);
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
