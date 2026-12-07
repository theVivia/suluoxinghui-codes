package com.annihilation.Block.Machines.Entity;

import com.annihilation.Block.Machines.PipeBlock;
import com.annihilation.Block.Machines.PipeType;
import com.annihilation.registry.ModBlockEntities;
import net.fabricmc.fabric.api.transfer.v1.fluid.FluidConstants;
import net.fabricmc.fabric.api.transfer.v1.fluid.FluidStorage;
import net.fabricmc.fabric.api.transfer.v1.fluid.FluidVariant;
import net.fabricmc.fabric.api.transfer.v1.storage.Storage;
import net.fabricmc.fabric.api.transfer.v1.storage.StorageUtil;
import net.fabricmc.fabric.api.transfer.v1.storage.base.SingleVariantStorage;
import net.fabricmc.fabric.api.transfer.v1.transaction.Transaction;
import net.fabricmc.fabric.api.transfer.v1.transaction.TransactionContext;
import net.minecraft.block.Block;
import net.minecraft.block.BlockState;
import net.minecraft.block.entity.BlockEntity;
import net.minecraft.entity.player.PlayerEntity;
import net.minecraft.inventory.Inventories;
import net.minecraft.inventory.Inventory;
import net.minecraft.inventory.SidedInventory;
import net.minecraft.item.ItemStack;
import net.minecraft.nbt.NbtCompound;
import net.minecraft.registry.RegistryWrapper;
import net.minecraft.text.Text;
import net.minecraft.util.Formatting;
import net.minecraft.util.collection.DefaultedList;
import net.minecraft.util.math.BlockPos;
import net.minecraft.util.math.Direction;
import net.minecraft.world.World;
import team.reborn.energy.api.EnergyStorage;
import team.reborn.energy.api.EnergyStorageUtil;
import team.reborn.energy.api.base.SimpleEnergyStorage;

import java.util.ArrayDeque;
import java.util.ArrayList;
import java.util.HashSet;
import java.util.List;
import java.util.Set;

/**
 * 工业级多跳 BFS 管道网络实体（v5.4 完整补全版）：
 * 1. 能量管吞吐按 E1~E5 时代指数标定：4k / 32k / 250k / 4M / 250M E/t（满载驱动空元造物炉！）；
 * 2. 流体管吞吐按真实 FluidConstants.BUCKET 标定：250mB / 1B / 4B / 8B / 16B per tick；
 * 3. 物品管严格遵守 SidedInventory（只从输出槽抽、只向输入槽插），支持潜行右键切换每面 AUTO/EXTRACT/DISABLED；
 * 4. 同网内采用无环 BFS 多跳直达 + Round-Robin 均衡分流，彻底消灭长管延迟与复合导能管回弹！
 */
public class PipeBlockEntity extends BlockEntity implements Inventory, EnergyStorage {

    public static final int MODE_AUTO = 0;
    public static final int MODE_EXTRACT = 1;
    public static final int MODE_DISABLED = 2;

    private static final int MAX_NET_NODES = 128;

    private final PipeType type;
    private final int tier;
    private final DefaultedList<ItemStack> buffer = DefaultedList.ofSize(1, ItemStack.EMPTY);
    private final byte[] faceModes = new byte[6]; // indexed by Direction.getId()

    public final SingleVariantStorage<FluidVariant> fluid = new SingleVariantStorage<>() {
        @Override
        protected FluidVariant getBlankVariant() {
            return FluidVariant.blank();
        }

        @Override
        protected long getCapacity(FluidVariant variant) {
            return fluidTransferRate() * 4L;
        }

        @Override
        protected void onFinalCommit() {
            markDirty();
        }
    };

    private final SimpleEnergyStorage energyStorage;
    private int itemCooldown;
    private int rrIndex;
    private int connSyncTicker;
    private long lastTickEnergyMoved;

    public PipeBlockEntity(BlockPos pos, BlockState state) {
        super(ModBlockEntities.PIPE_BLOCK_ENTITY, pos, state);
        PipeBlock pipe = (PipeBlock) state.getBlock();
        this.type = pipe.type();
        this.tier = pipe.tier();
        long cap = energyTransferRate() * 4L;
        this.energyStorage = new SimpleEnergyStorage(cap, cap, cap) {
            @Override
            protected void onFinalCommit() {
                markDirty();
            }
        };
    }

    public PipeType type() {
        return type;
    }

    public int tier() {
        return tier;
    }

    public int getFaceMode(Direction dir) {
        return faceModes[dir.getId()] & 0xFF;
    }

    public int cycleFaceMode(Direction dir) {
        int next = (getFaceMode(dir) + 1) % 3;
        faceModes[dir.getId()] = (byte) next;
        markDirty();
        return next;
    }

    /** E1~E5 时代级能量管吞吐：T1=4k, T2=32k, T3=250k, T4=4M, T5=250M E/t */
    public long energyTransferRate() {
        return switch (tier) {
            case 1 -> 4_000L;
            case 2 -> 32_000L;
            case 3 -> 250_000L;
            case 4 -> 4_000_000L;
            default -> 250_000_000L;
        };
    }

    /** E1~E5 真实桶单位流体吞吐（1 Bucket = 81,000 droplets） */
    public long fluidTransferRate() {
        return switch (tier) {
            case 1 -> FluidConstants.BUCKET / 4;   // 250 mB/t
            case 2 -> FluidConstants.BUCKET;       // 1,000 mB/t
            case 3 -> FluidConstants.BUCKET * 4;   // 4,000 mB/t
            case 4 -> FluidConstants.BUCKET * 8;   // 8,000 mB/t
            default -> FluidConstants.BUCKET * 16; // 16,000 mB/t
        };
    }

    public int itemBatchSize() {
        return switch (tier) {
            case 1 -> 1;
            case 2 -> 4;
            case 3 -> 16;
            case 4 -> 32;
            default -> 64;
        };
    }

    public int itemIntervalTicks() {
        return switch (tier) {
            case 1 -> 8;
            case 2 -> 4;
            case 3 -> 2;
            default -> 1;
        };
    }

    public void tick(World world, BlockPos pos) {
        if (world.isClient()) {
            return;
        }
        // 自动刷新 6 向连接臂（彻底修复“先放管道再放机器不自动伸臂”问题）
        if (connSyncTicker-- <= 0) {
            connSyncTicker = 10;
            BlockState curState = world.getBlockState(pos);
            if (curState.getBlock() instanceof PipeBlock pb) {
                BlockState expected = pb.computeConnections(curState, world, pos, this);
                if (!expected.equals(curState)) {
                    world.setBlockState(pos, expected, Block.NOTIFY_ALL);
                }
            }
        }
        // 能量与流体每 tick 实时高速传输（零延迟！）
        if (type.transfersEnergy()) {
            tickEnergyNetwork(world, pos);
        }
        if (type.transfersFluids()) {
            tickFluidNetwork(world, pos);
        }
        if (type.transfersItems()) {
            if (itemCooldown-- <= 0) {
                itemCooldown = itemIntervalTicks();
                tickItemNetwork(world, pos);
            }
        }
    }

    public void sendTelemetry(PlayerEntity player, World world, BlockPos pos) {
        StringBuilder sb = new StringBuilder();
        sb.append("⚙ [T").append(tier).append(" ").append(type.id().toUpperCase()).append("] ");
        if (type.transfersEnergy()) {
            int sinks = collectEnergySinks(world, pos).size();
            sb.append("⚡ 缓冲 ")
                    .append(formatNum(energyStorage.amount)).append("/").append(formatNum(energyStorage.capacity))
                    .append(" E | 速率 ").append(formatNum(energyTransferRate())).append(" E/t")
                    .append(" | 实流 ").append(formatNum(lastTickEnergyMoved)).append(" E/t")
                    .append(" | 终端 ").append(sinks);
        }
        if (type.transfersFluids()) {
            if (type.transfersEnergy()) sb.append(" | ");
            long mb = fluid.amount / (FluidConstants.BUCKET / 1000L);
            long capMb = fluid.getCapacity() / (FluidConstants.BUCKET / 1000L);
            sb.append("💧 流体 ").append(mb).append("/").append(capMb).append(" mB");
        }
        if (type.transfersItems()) {
            if (type.transfersEnergy() || type.transfersFluids()) sb.append(" | ");
            ItemStack b = buffer.get(0);
            sb.append("📦 缓存 ").append(b.isEmpty() ? "空" : (b.getName().getString() + "×" + b.getCount()));
        }
        player.sendMessage(Text.literal(sb.toString()).formatted(Formatting.AQUA), true);
    }

    private static String formatNum(long v) {
        if (v >= 1_000_000_000L) return String.format("%.1fG", v / 1_000_000_000.0);
        if (v >= 1_000_000L) return String.format("%.1fM", v / 1_000_000.0);
        if (v >= 1_000L) return String.format("%.1fk", v / 1_000.0);
        return String.valueOf(v);
    }

    /* ==================== 1. BFS 能量网络多跳直达 ==================== */
    private void tickEnergyNetwork(World world, BlockPos pos) {
        long rate = energyTransferRate();
        long movedThisTick = 0L;
        // 1) 从相邻非管道供电源（发电机、裂变能源口、托卡马克、湮灭发电核、无尽能源等）吸电
        for (Direction dir : Direction.values()) {
            if (getFaceMode(dir) == MODE_DISABLED) continue;
            BlockPos np = pos.offset(dir);
            if (world.getBlockEntity(np) instanceof PipeBlockEntity) continue;
            EnergyStorage src = EnergyStorage.SIDED.find(world, np, dir.getOpposite());
            if (src != null && src.supportsExtraction() && src.getAmount() > 0) {
                long room = energyStorage.capacity - energyStorage.amount;
                if (room > 0) {
                    try (Transaction tx = Transaction.openOuter()) {
                        long moved = EnergyStorageUtil.move(src, energyStorage, Math.min(rate, room), tx);
                        if (moved > 0) {
                            tx.commit();
                            movedThisTick += moved;
                            markDirty();
                        }
                    }
                }
            }
        }
        if (energyStorage.amount <= 0) {
            lastTickEnergyMoved = movedThisTick;
            return;
        }
        // 2) 通过 BFS 沿连通导能管道网找到全部非管道受电设备，Round-Robin 均衡直达！
        List<EnergyTarget> sinks = collectEnergySinks(world, pos);
        if (sinks.isEmpty()) {
            lastTickEnergyMoved = movedThisTick;
            return;
        }
        int n = sinks.size();
        long budget = Math.min(energyStorage.amount, rate);
        long perSink = Math.max(1L, budget / n);
        int start = Math.floorMod(rrIndex++, n);
        for (int i = 0; i < n && energyStorage.amount > 0 && budget > 0; i++) {
            EnergyTarget t = sinks.get((start + i) % n);
            long send = Math.min(budget, Math.min(energyStorage.amount, i == n - 1 ? budget : Math.max(perSink, budget / (n - i))));
            try (Transaction tx = Transaction.openOuter()) {
                long moved = EnergyStorageUtil.move(energyStorage, t.storage, send, tx);
                if (moved > 0) {
                    tx.commit();
                    budget -= moved;
                    movedThisTick += moved;
                    markDirty();
                }
            }
        }
        lastTickEnergyMoved = movedThisTick;
    }

    private record EnergyTarget(EnergyStorage storage) {}

    private List<EnergyTarget> collectEnergySinks(World world, BlockPos origin) {
        List<EnergyTarget> res = new ArrayList<>();
        Set<BlockPos> visited = new HashSet<>();
        Set<BlockPos> seenEndpoints = new HashSet<>();
        ArrayDeque<BlockPos> q = new ArrayDeque<>();
        visited.add(origin);
        q.add(origin);

        while (!q.isEmpty() && visited.size() < MAX_NET_NODES) {
            BlockPos cur = q.poll();
            if (!(world.getBlockEntity(cur) instanceof PipeBlockEntity pbe)) continue;
            for (Direction dir : Direction.values()) {
                int mode = pbe.getFaceMode(dir);
                if (mode == MODE_DISABLED) continue;
                BlockPos np = cur.offset(dir);
                BlockEntity nbe = world.getBlockEntity(np);
                if (nbe instanceof PipeBlockEntity nextPipe) {
                    if (nextPipe.type.transfersEnergy()
                            && nextPipe.getFaceMode(dir.getOpposite()) != MODE_DISABLED
                            && visited.add(np)) {
                        q.add(np);
                    }
                } else if (mode != MODE_EXTRACT && seenEndpoints.add(np)) {
                    EnergyStorage dst = EnergyStorage.SIDED.find(world, np, dir.getOpposite());
                    if (dst != null && dst.supportsInsertion() && dst.getAmount() < dst.getCapacity()) {
                        res.add(new EnergyTarget(dst));
                    }
                }
            }
        }
        return res;
    }

    /* ==================== 2. BFS 流体网络多跳直达 ==================== */
    private void tickFluidNetwork(World world, BlockPos pos) {
        long rate = fluidTransferRate();
        // 1) 从相邻非管道流体源（无限水/无限冷却液/无限以太/机器输出罐）抽液
        for (Direction dir : Direction.values()) {
            if (getFaceMode(dir) == MODE_DISABLED) continue;
            BlockPos np = pos.offset(dir);
            if (world.getBlockEntity(np) instanceof PipeBlockEntity) continue;
            Storage<FluidVariant> src = FluidStorage.SIDED.find(world, np, dir.getOpposite());
            if (src != null && src.supportsExtraction()) {
                // 只从非接收专用端或显式 EXTRACT 端抽取，避免跟机器入料罐互抽
                if (getFaceMode(dir) == MODE_EXTRACT || dir == Direction.UP || !src.supportsInsertion()) {
                    try (Transaction tx = Transaction.openOuter()) {
                        long moved = StorageUtil.move(src, fluid, v -> true, rate, tx);
                        if (moved > 0) {
                            tx.commit();
                            markDirty();
                        }
                    }
                }
            }
        }
        if (fluid.isResourceBlank() || fluid.amount <= 0) {
            return;
        }
        // 2) BFS 直达同网内所有合法流体接收罐
        List<Storage<FluidVariant>> sinks = collectFluidSinks(world, pos);
        if (sinks.isEmpty()) {
            return;
        }
        int n = sinks.size();
        int start = Math.floorMod(rrIndex++, n);
        long budget = Math.min(fluid.amount, rate);
        for (int i = 0; i < n && fluid.amount > 0 && budget > 0; i++) {
            Storage<FluidVariant> dst = sinks.get((start + i) % n);
            try (Transaction tx = Transaction.openOuter()) {
                long moved = StorageUtil.move(fluid, dst, v -> true, budget, tx);
                if (moved > 0) {
                    tx.commit();
                    budget -= moved;
                    markDirty();
                }
            }
        }
    }

    private List<Storage<FluidVariant>> collectFluidSinks(World world, BlockPos origin) {
        List<Storage<FluidVariant>> res = new ArrayList<>();
        Set<BlockPos> visited = new HashSet<>();
        Set<BlockPos> seenEndpoints = new HashSet<>();
        ArrayDeque<BlockPos> q = new ArrayDeque<>();
        visited.add(origin);
        q.add(origin);

        while (!q.isEmpty() && visited.size() < MAX_NET_NODES) {
            BlockPos cur = q.poll();
            if (!(world.getBlockEntity(cur) instanceof PipeBlockEntity pbe)) continue;
            for (Direction dir : Direction.values()) {
                int mode = pbe.getFaceMode(dir);
                if (mode == MODE_DISABLED) continue;
                BlockPos np = cur.offset(dir);
                BlockEntity nbe = world.getBlockEntity(np);
                if (nbe instanceof PipeBlockEntity nextPipe) {
                    if (nextPipe.type.transfersFluids()
                            && nextPipe.getFaceMode(dir.getOpposite()) != MODE_DISABLED
                            && visited.add(np)) {
                        q.add(np);
                    }
                } else if (mode != MODE_EXTRACT && seenEndpoints.add(np)) {
                    Storage<FluidVariant> dst = FluidStorage.SIDED.find(world, np, dir.getOpposite());
                    if (dst != null && dst.supportsInsertion()) {
                        res.add(dst);
                    }
                }
            }
        }
        return res;
    }

    /* ==================== 3. BFS 物品网络（严格 SidedInventory 保护机器输入槽！） ==================== */
    private void tickItemNetwork(World world, BlockPos pos) {
        int batch = itemBatchSize();
        // 1) 若缓冲为空，从显式设为 EXTRACT 的相邻容器、或支持从该面抽出的机器输出槽抽物
        if (buffer.get(0).isEmpty()) {
            for (Direction dir : Direction.values()) {
                int mode = getFaceMode(dir);
                if (mode == MODE_DISABLED) continue;
                BlockPos np = pos.offset(dir);
                BlockEntity nbe = world.getBlockEntity(np);
                if (!(nbe instanceof Inventory inv) || nbe instanceof PipeBlockEntity) continue;
                Direction side = dir.getOpposite();
                if (inv instanceof SidedInventory sided) {
                    // 仅从 SidedInventory 允许抽出的槽位（即输出槽！）抽取，绝不反抽输入原料！
                    for (int slot : sided.getAvailableSlots(side)) {
                        ItemStack st = sided.getStack(slot);
                        if (!st.isEmpty() && sided.canExtract(slot, st, side)) {
                            ItemStack taken = sided.removeStack(slot, Math.min(batch, st.getCount()));
                            if (!taken.isEmpty()) {
                                buffer.set(0, taken);
                                markDirty();
                                break;
                            }
                        }
                    }
                } else if (mode == MODE_EXTRACT) {
                    // 普通箱子/无面约束容器：仅当玩家把该面切换为 EXTRACT（主动抽取）时才抽，防止箱子互相抽来抽去！
                    for (int slot = 0; slot < inv.size(); slot++) {
                        ItemStack st = inv.getStack(slot);
                        if (!st.isEmpty()) {
                            ItemStack taken = inv.removeStack(slot, Math.min(batch, st.getCount()));
                            if (!taken.isEmpty()) {
                                buffer.set(0, taken);
                                markDirty();
                                break;
                            }
                        }
                    }
                }
                if (!buffer.get(0).isEmpty()) break;
            }
        }

        if (buffer.get(0).isEmpty()) {
            return;
        }
        // 2) BFS 直达同网内所有非 EXTRACT 端的接收容器
        List<ItemTarget> sinks = collectItemSinks(world, pos);
        if (sinks.isEmpty()) {
            return;
        }
        int n = sinks.size();
        int start = Math.floorMod(rrIndex++, n);
        ItemStack carrying = buffer.get(0);
        for (int i = 0; i < n && !carrying.isEmpty(); i++) {
            ItemTarget t = sinks.get((start + i) % n);
            if (insertInto(t.inv, carrying, t.insertSide)) {
                markDirty();
            }
        }
        if (carrying.isEmpty()) {
            buffer.set(0, ItemStack.EMPTY);
            markDirty();
        }
    }

    private record ItemTarget(Inventory inv, Direction insertSide) {}

    private List<ItemTarget> collectItemSinks(World world, BlockPos origin) {
        List<ItemTarget> res = new ArrayList<>();
        Set<BlockPos> visited = new HashSet<>();
        Set<BlockPos> seenEndpoints = new HashSet<>();
        ArrayDeque<BlockPos> q = new ArrayDeque<>();
        visited.add(origin);
        q.add(origin);

        while (!q.isEmpty() && visited.size() < MAX_NET_NODES) {
            BlockPos cur = q.poll();
            if (!(world.getBlockEntity(cur) instanceof PipeBlockEntity pbe)) continue;
            for (Direction dir : Direction.values()) {
                int mode = pbe.getFaceMode(dir);
                if (mode == MODE_DISABLED) continue;
                BlockPos np = cur.offset(dir);
                BlockEntity nbe = world.getBlockEntity(np);
                if (nbe instanceof PipeBlockEntity nextPipe) {
                    if (nextPipe.type.transfersItems()
                            && nextPipe.getFaceMode(dir.getOpposite()) != MODE_DISABLED
                            && visited.add(np)) {
                        q.add(np);
                    }
                } else if (mode != MODE_EXTRACT && nbe instanceof Inventory inv && seenEndpoints.add(np)) {
                    res.add(new ItemTarget(inv, dir.getOpposite()));
                }
            }
        }
        return res;
    }

    private static boolean insertInto(Inventory inv, ItemStack stack, Direction side) {
        boolean movedAny = false;
        int[] slots;
        if (inv instanceof SidedInventory sided) {
            slots = sided.getAvailableSlots(side);
        } else {
            slots = new int[inv.size()];
            for (int i = 0; i < slots.length; i++) slots[i] = i;
        }
        // 第一遍优先叠加同类堆叠
        for (int slot : slots) {
            if (stack.isEmpty()) return movedAny;
            if (!inv.isValid(slot, stack)) continue;
            if (inv instanceof SidedInventory sided && !sided.canInsert(slot, stack, side)) continue;
            ItemStack cur = inv.getStack(slot);
            if (!cur.isEmpty() && ItemStack.areItemsAndComponentsEqual(cur, stack) && cur.getCount() < cur.getMaxCount()) {
                int add = Math.min(stack.getCount(), cur.getMaxCount() - cur.getCount());
                cur.increment(add);
                stack.decrement(add);
                inv.markDirty();
                movedAny = true;
            }
        }
        // 第二遍填入空槽
        for (int slot : slots) {
            if (stack.isEmpty()) return movedAny;
            if (!inv.isValid(slot, stack)) continue;
            if (inv instanceof SidedInventory sided && !sided.canInsert(slot, stack, side)) continue;
            ItemStack cur = inv.getStack(slot);
            if (cur.isEmpty()) {
                int add = Math.min(stack.getCount(), Math.min(inv.getMaxCountPerStack(), stack.getMaxCount()));
                inv.setStack(slot, stack.split(add));
                inv.markDirty();
                movedAny = true;
            }
        }
        return movedAny;
    }

    /* ==================== EnergyStorage (委托给事务安全 SimpleEnergyStorage) ==================== */
    @Override
    public boolean supportsInsertion() {
        return type.transfersEnergy();
    }

    @Override
    public boolean supportsExtraction() {
        return type.transfersEnergy();
    }

    @Override
    public long insert(long maxAmount, TransactionContext transaction) {
        if (!type.transfersEnergy()) return 0;
        return energyStorage.insert(maxAmount, transaction);
    }

    @Override
    public long extract(long maxAmount, TransactionContext transaction) {
        if (!type.transfersEnergy()) return 0;
        return energyStorage.extract(maxAmount, transaction);
    }

    @Override
    public long getAmount() {
        return energyStorage.getAmount();
    }

    @Override
    public long getCapacity() {
        return energyStorage.getCapacity();
    }

    /* ==================== Inventory ==================== */
    @Override
    public int size() {
        return 1;
    }

    @Override
    public boolean isEmpty() {
        return buffer.get(0).isEmpty();
    }

    @Override
    public ItemStack getStack(int slot) {
        return buffer.get(slot);
    }

    @Override
    public ItemStack removeStack(int slot, int amount) {
        ItemStack res = Inventories.splitStack(buffer, slot, amount);
        if (!res.isEmpty()) markDirty();
        return res;
    }

    @Override
    public ItemStack removeStack(int slot) {
        ItemStack res = Inventories.removeStack(buffer, slot);
        if (!res.isEmpty()) markDirty();
        return res;
    }

    @Override
    public void setStack(int slot, ItemStack stack) {
        buffer.set(slot, stack);
        markDirty();
    }

    @Override
    public boolean canPlayerUse(PlayerEntity player) {
        return false;
    }

    @Override
    public void clear() {
        buffer.clear();
    }

    @Override
    protected void writeNbt(NbtCompound nbt, RegistryWrapper.WrapperLookup registries) {
        super.writeNbt(nbt, registries);
        Inventories.writeNbt(nbt, buffer, registries);
        nbt.putLong("Energy", energyStorage.amount);
        nbt.putByteArray("FaceModes", faceModes);
        SingleVariantStorage.writeNbt(fluid, FluidVariant.CODEC, nbt, registries);
    }

    @Override
    protected void readNbt(NbtCompound nbt, RegistryWrapper.WrapperLookup registries) {
        super.readNbt(nbt, registries);
        buffer.clear();
        Inventories.readNbt(nbt, buffer, registries);
        energyStorage.amount = Math.max(0L, Math.min(energyStorage.capacity, nbt.getLong("Energy")));
        byte[] savedModes = nbt.getByteArray("FaceModes");
        if (savedModes.length == 6) {
            System.arraycopy(savedModes, 0, faceModes, 0, 6);
        }
        SingleVariantStorage.readNbt(fluid, FluidVariant.CODEC, FluidVariant::blank, nbt, registries);
    }
}
