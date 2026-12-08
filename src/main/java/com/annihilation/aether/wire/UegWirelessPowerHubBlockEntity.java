package com.annihilation.aether.wire;

import com.annihilation.aether.registry.AetherBlocks;
import net.fabricmc.fabric.api.transfer.v1.transaction.Transaction;
import net.minecraft.block.Block;
import net.minecraft.block.BlockState;
import net.minecraft.block.entity.BlockEntity;
import net.minecraft.nbt.NbtCompound;
import net.minecraft.particle.ParticleTypes;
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
 * UEG 无线供能桩 BlockEntity：
 * - 40M E 稳压储能核，单 tick 最高 20M E/t 无线供能吞吐；
 * - 每 15 tick 扫描周围半径 12 格 × 垂直 ±6 格内所有用能机器与充能底座；
 * - 既可接入架空输能导线网，也可直接贴能源管道/产能设备实现整座车间无管线供能！
 */
public class UegWirelessPowerHubBlockEntity extends BlockEntity {

    public static final int SUPPLY_RADIUS = 12;
    public static final long CAPACITY_E = 40_000_000L;
    public static final long MAX_IO_E = 20_000_000L;

    public final SimpleEnergyStorage energy = new SimpleEnergyStorage(CAPACITY_E, MAX_IO_E, MAX_IO_E) {
        @Override
        protected void onFinalCommit() {
            markDirty();
        }
    };

    private List<BlockPos> cachedDevices = Collections.emptyList();
    private long lastScanTick = -100L;
    private boolean gridPowered = false;

    public UegWirelessPowerHubBlockEntity(BlockPos pos, BlockState state) {
        super(AetherBlocks.UEG_WIRELESS_POWER_HUB_BLOCK_ENTITY, pos, state);
    }

    public void setGridPowered(boolean powered) {
        this.gridPowered = powered;
    }

    public List<BlockPos> getCachedCoveredDevices(ServerWorld sw) {
        long now = sw.getTime();
        if (now - lastScanTick >= 15L || cachedDevices == null) {
            lastScanTick = now;
            int r = SUPPLY_RADIUS;
            int r2 = r * r;
            List<BlockPos> found = new ArrayList<>();
            BlockPos.Mutable m = new BlockPos.Mutable();
            int ox = pos.getX(), oy = pos.getY(), oz = pos.getZ();
            for (int dx = -r; dx <= r; dx++) {
                for (int dz = -r; dz <= r; dz++) {
                    if (dx * dx + dz * dz > r2) continue;
                    for (int dy = -6; dy <= 6; dy++) {
                        if (dx == 0 && dy == 0 && dz == 0) continue;
                        m.set(ox + dx, oy + dy, oz + dz);
                        if (!sw.isChunkLoaded(m)) continue;
                        BlockEntity nbe = sw.getBlockEntity(m);
                        if (nbe == null || nbe instanceof UegPowerPylonBlockEntity
                                || nbe instanceof UegRelayPostBlockEntity
                                || nbe instanceof UegWirelessPowerHubBlockEntity
                                || nbe instanceof com.annihilation.Block.Machines.Entity.PipeBlockEntity) {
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

    public static void serverTick(World world, BlockPos pos, BlockState state, UegWirelessPowerHubBlockEntity be) {
        if (world.isClient() || !(world instanceof ServerWorld sw)) {
            return;
        }

        // 1. 六面自动从相邻产能设备/能量管引入能量
        long room = CAPACITY_E - be.energy.amount;
        if (room > 0) {
            for (Direction d : Direction.values()) {
                if (room <= 0) break;
                BlockPos np = pos.offset(d);
                BlockEntity nbe = sw.getBlockEntity(np);
                if (nbe instanceof UegWirelessPowerHubBlockEntity || nbe instanceof UegPowerPylonBlockEntity) continue;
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

        // 2. 向半径 12 格内所有用能机器与充能底座高速无线供能
        boolean activelySupplying = false;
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
                            activelySupplying = true;
                        }
                    }
                }
            }
        }

        boolean lit = be.energy.amount > 0 || be.gridPowered;
        be.gridPowered = false;
        if (activelySupplying && sw.getTime() % 12 == 0) {
            sw.spawnParticles(ParticleTypes.ELECTRIC_SPARK,
                    pos.getX() + 0.5, pos.getY() + 1.15, pos.getZ() + 0.5, 3, 0.25, 0.2, 0.25, 0.02);
        }
        if (state.contains(UegWirelessPowerHubBlock.POWERED) && state.get(UegWirelessPowerHubBlock.POWERED) != lit) {
            sw.setBlockState(pos, state.with(UegWirelessPowerHubBlock.POWERED, lit), Block.NOTIFY_ALL);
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
