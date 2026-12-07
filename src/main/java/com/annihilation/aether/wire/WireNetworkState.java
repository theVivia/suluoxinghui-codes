package com.annihilation.aether.wire;

import net.fabricmc.fabric.api.networking.v1.ServerPlayNetworking;
import net.fabricmc.fabric.api.transfer.v1.transaction.Transaction;
import net.minecraft.block.BlockState;
import net.minecraft.block.entity.BlockEntity;
import net.minecraft.datafixer.DataFixTypes;
import net.minecraft.entity.player.PlayerEntity;
import net.minecraft.nbt.NbtCompound;
import net.minecraft.nbt.NbtElement;
import net.minecraft.nbt.NbtList;
import net.minecraft.particle.ParticleTypes;
import net.minecraft.registry.RegistryWrapper;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.network.ServerPlayerEntity;
import net.minecraft.server.world.ServerWorld;
import net.minecraft.sound.SoundCategory;
import net.minecraft.sound.SoundEvents;
import net.minecraft.text.Text;
import net.minecraft.util.Formatting;
import net.minecraft.util.math.BlockPos;
import net.minecraft.util.math.Direction;
import net.minecraft.util.math.Vec3d;
import net.minecraft.world.PersistentState;
import net.minecraft.world.World;
import team.reborn.energy.api.EnergyStorage;
import team.reborn.energy.api.EnergyStorageUtil;

import java.util.ArrayDeque;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.HashSet;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.Set;

/**
 * 终末地风格架空输电网持久化状态与多跳配电引擎（每维度独立实例）：
 * - 存储全维度无向架空导线边并自动 NBT 持久化；
 * - 每 tick 沿连通电网 BFS 聚合全部发电端 -> 均衡分配至全网受电设备与中继塔 8m 无线覆盖场；
 * - 任一端点方块被拆毁时自动断开关联导线并广播同步至客户端。
 */
public final class WireNetworkState extends PersistentState {

    public static final double MAX_WIRE_LENGTH = 32.0;
    public static final int PYLON_SUPPLY_RADIUS = 8;
    public static final int MAX_CONN_PYLON = 8;
    public static final int MAX_CONN_HUB = 4;
    public static final int MAX_CONN_POST = 4;
    public static final int MAX_CONN_MACHINE = 2;
    private static final long MAX_GRID_THROUGHPUT = 250_000_000L;
    private static final String STATE_KEY = "annihilation_wire_network";

    private static final Type<WireNetworkState> TYPE = new Type<>(
            WireNetworkState::new,
            WireNetworkState::fromNbt,
            DataFixTypes.LEVEL
    );

    private final Map<WireEdge, Boolean> edges = new LinkedHashMap<>();
    private int rrCounter = 0;

    public static WireNetworkState get(ServerWorld world) {
        return world.getPersistentStateManager().getOrCreate(TYPE, STATE_KEY);
    }

    public static boolean isValidWireNode(World world, BlockPos pos) {
        BlockState state = world.getBlockState(pos);
        if (state.getBlock() instanceof UegPowerPylonBlock
                || state.getBlock() instanceof UegRelayPostBlock
                || state.getBlock() instanceof UegWirelessPowerHubBlock) {
            return true;
        }
        return findAnyEnergyStorage(world, pos) != null;
    }

    public static EnergyStorage findAnyEnergyStorage(World world, BlockPos pos) {
        EnergyStorage direct = EnergyStorage.SIDED.find(world, pos, null);
        if (direct != null) {
            return direct;
        }
        for (Direction dir : Direction.values()) {
            EnergyStorage s = EnergyStorage.SIDED.find(world, pos, dir);
            if (s != null) {
                return s;
            }
        }
        return null;
    }

    public static int maxConnectionsFor(World world, BlockPos pos) {
        BlockState st = world.getBlockState(pos);
        if (st.getBlock() instanceof UegPowerPylonBlock) return MAX_CONN_PYLON;
        if (st.getBlock() instanceof UegWirelessPowerHubBlock) return MAX_CONN_HUB;
        if (st.getBlock() instanceof UegRelayPostBlock) return MAX_CONN_POST;
        return MAX_CONN_MACHINE;
    }

    /** 计算导线挂接点的真实三维绝缘子坐标（客户端与服务端共用，保证视觉与粒子完全对齐）。 */
    public static Vec3d getAnchorPoint(World world, BlockPos pos) {
        BlockState st = world.getBlockState(pos);
        if (st.getBlock() instanceof UegPowerPylonBlock) {
            return new Vec3d(pos.getX() + 0.5, pos.getY() + 1.44, pos.getZ() + 0.5);
        }
        if (st.getBlock() instanceof UegWirelessPowerHubBlock) {
            return new Vec3d(pos.getX() + 0.5, pos.getY() + 1.32, pos.getZ() + 0.5);
        }
        if (st.getBlock() instanceof UegRelayPostBlock && st.contains(UegRelayPostBlock.FACING)) {
            Direction f = st.get(UegRelayPostBlock.FACING);
            return new Vec3d(
                    pos.getX() + 0.5 + f.getOffsetX() * 0.28,
                    pos.getY() + 0.5 + f.getOffsetY() * 0.28,
                    pos.getZ() + 0.5 + f.getOffsetZ() * 0.28
            );
        }
        return new Vec3d(pos.getX() + 0.5, pos.getY() + 0.94, pos.getZ() + 0.5);
    }

    public int countConnections(BlockPos pos) {
        int c = 0;
        for (WireEdge e : edges.keySet()) {
            if (e.touches(pos)) c++;
        }
        return c;
    }

    public boolean connectOrDisconnect(ServerWorld sw, BlockPos a, BlockPos b, PlayerEntity player, int lockedTierLevel) {
        if (a.equals(b)) {
            return false;
        }
        WireEdge key = new WireEdge(a, b, false);
        if (edges.containsKey(key)) {
            WireEdge existing = key;
            for (WireEdge e : edges.keySet()) {
                if (e.equals(key)) {
                    existing = e;
                    break;
                }
            }
            edges.remove(key);
            markDirty();
            broadcast(sw);
            WireCoilHelper.refundExactCoil(sw, b.getX() + 0.5, b.getY() + 0.8, b.getZ() + 0.5,
                    player, existing.coilItemId(), existing.tier(), existing.coilCost());
            sw.playSound(null, b, SoundEvents.BLOCK_CHAIN_BREAK, SoundCategory.BLOCKS, 0.75f, 1.35f);
            spawnWireParticles(sw, getAnchorPoint(sw, a), getAnchorPoint(sw, b), 10);
            if (player != null) {
                String coilName = net.minecraft.registry.Registries.ITEM.get(existing.coilItemId()).getName().getString();
                String refStr = player.isCreative() ? "" : ("（已原样退还 " + existing.coilCost() + "×" + coilName + "）");
                player.sendMessage(Text.literal("⚡ 已拆除 " + existing.tier().labelZh()
                        + " [" + a.toShortString() + " ⇄ " + b.toShortString() + "]" + refStr)
                        .formatted(Formatting.YELLOW), true);
            }
            return true;
        }

        if (!isValidWireNode(sw, a) || !isValidWireNode(sw, b)) {
            if (player != null) {
                player.sendMessage(Text.literal("⚠ 目标方块不支持能源接入（需输能中继塔、无线供能桩、接线柱或能源设备）")
                        .formatted(Formatting.RED), true);
            }
            return false;
        }

        WireCoilHelper.ResolvedCoil resolved = WireCoilHelper.resolveForPlayer(player, lockedTierLevel);
        WireTier tier = resolved != null ? resolved.tier() : WireTier.COPPER;
        double dist = Math.sqrt(a.getSquaredDistance(b));
        if (dist > tier.maxLength()) {
            if (player != null) {
                player.sendMessage(Text.literal(String.format("⚠ %s 跨距超限（%.1fm / 上限 %.0fm），请增设中继塔或改用高阶线圈！",
                        tier.labelZh(), dist, tier.maxLength())).formatted(Formatting.RED), true);
            }
            sw.playSound(null, b, SoundEvents.BLOCK_NOTE_BLOCK_BASS.value(), SoundCategory.PLAYERS, 0.8f, 0.6f);
            return false;
        }

        int maxA = maxConnectionsFor(sw, a);
        int maxB = maxConnectionsFor(sw, b);
        if (countConnections(a) >= maxA) {
            if (player != null) {
                player.sendMessage(Text.literal("⚠ 起点节点已达最大挂线数（" + maxA + " 条）").formatted(Formatting.GOLD), true);
            }
            return false;
        }
        if (countConnections(b) >= maxB) {
            if (player != null) {
                player.sendMessage(Text.literal("⚠ 终点节点已达最大挂线数（" + maxB + " 条）").formatted(Formatting.GOLD), true);
            }
            return false;
        }

        int coilCost = WireEdge.computeCoilCost(dist);
        net.minecraft.util.Identifier usedCoilId;
        if (player != null && !player.isCreative()) {
            int have = resolved != null ? resolved.availableCount() : 0;
            if (have < coilCost) {
                String needName = resolved != null ? resolved.coilItem().getName().getString() : "线圈";
                player.sendMessage(Text.literal("⚠ 线圈不足！拉设 " + tier.labelZh() + " (" + String.format("%.1fm", dist)
                        + ") 需要 " + coilCost + "×" + needName + "（当前背包 " + have + "）")
                        .formatted(Formatting.RED), true);
                sw.playSound(null, b, SoundEvents.BLOCK_NOTE_BLOCK_BASS.value(), SoundCategory.PLAYERS, 0.8f, 0.6f);
                return false;
            }
            usedCoilId = WireCoilHelper.consumeCoilsOfTier(player, tier, coilCost);
            if (usedCoilId == null) return false;
        } else {
            usedCoilId = net.minecraft.registry.Registries.ITEM.getId(tier.defaultCoil());
        }

        WireEdge edge = new WireEdge(a, b, false, tier, usedCoilId, coilCost);
        edges.put(edge, false);
        markDirty();
        broadcast(sw);
        sw.playSound(null, b, SoundEvents.BLOCK_RESPAWN_ANCHOR_CHARGE, SoundCategory.BLOCKS, 0.65f, 1.55f + tier.level() * 0.08f);
        spawnWireParticles(sw, getAnchorPoint(sw, a), getAnchorPoint(sw, b), 18);
        if (player != null) {
            String usedName = net.minecraft.registry.Registries.ITEM.get(usedCoilId).getName().getString();
            String costStr = player.isCreative() ? "" : (" · 消耗 " + coilCost + "×" + usedName);
            player.sendMessage(Text.literal(String.format("⚡ %s 已接通 [%.1fm / 上限 %s/t]%s",
                    tier.labelZh(), dist,
                    com.annihilation.aether.block.UegChargingDockBlockEntity.formatEnergy(tier.maxThroughput()),
                    costStr)).formatted(tier.chatColor()), true);
        }
        return true;
    }

    public static void removeAllFor(ServerWorld sw, BlockPos pos) {
        WireNetworkState state = get(sw);
        boolean changed = false;
        var it = state.edges.keySet().iterator();
        while (it.hasNext()) {
            WireEdge e = it.next();
            if (e.touches(pos)) {
                WireCoilHelper.refundExactCoil(sw, pos.getX() + 0.5, pos.getY() + 0.7, pos.getZ() + 0.5,
                        null, e.coilItemId(), e.tier(), e.coilCost());
                it.remove();
                changed = true;
            }
        }
        if (changed) {
            state.markDirty();
            state.broadcast(sw);
        }
    }

    public void syncTo(ServerPlayerEntity player, ServerWorld sw) {
        List<WireEdge> out = new ArrayList<>(edges.size());
        for (Map.Entry<WireEdge, Boolean> en : edges.entrySet()) {
            out.add(en.getKey().withPowered(en.getValue()));
        }
        ServerPlayNetworking.send(player, new WireNetworkSyncPayload(sw.getRegistryKey().getValue(), out));
    }

    public void broadcast(ServerWorld sw) {
        List<WireEdge> out = new ArrayList<>(edges.size());
        for (Map.Entry<WireEdge, Boolean> en : edges.entrySet()) {
            out.add(en.getKey().withPowered(en.getValue()));
        }
        WireNetworkSyncPayload payload = new WireNetworkSyncPayload(sw.getRegistryKey().getValue(), out);
        for (ServerPlayerEntity sp : sw.getPlayers()) {
            ServerPlayNetworking.send(sp, payload);
        }
    }

    public static void tickServer(MinecraftServer server) {
        for (ServerWorld sw : server.getWorlds()) {
            get(sw).tickWorld(sw);
        }
    }

    private void tickWorld(ServerWorld sw) {
        if (edges.isEmpty()) {
            return;
        }
        boolean topologyChanged = false;

        // 每 20 tick 自动清理已拆毁端点的失效架空线
        if (sw.getTime() % 20 == 0) {
            var it = edges.entrySet().iterator();
            while (it.hasNext()) {
                WireEdge e = it.next().getKey();
                if (sw.isChunkLoaded(e.a()) && !isValidWireNode(sw, e.a())) {
                    WireCoilHelper.refundExactCoil(sw, e.a().getX() + 0.5, e.a().getY() + 0.7, e.a().getZ() + 0.5,
                            null, e.coilItemId(), e.tier(), e.coilCost());
                    it.remove();
                    topologyChanged = true;
                    continue;
                }
                if (sw.isChunkLoaded(e.b()) && !isValidWireNode(sw, e.b())) {
                    WireCoilHelper.refundExactCoil(sw, e.b().getX() + 0.5, e.b().getY() + 0.7, e.b().getZ() + 0.5,
                            null, e.coilItemId(), e.tier(), e.coilCost());
                    it.remove();
                    topologyChanged = true;
                }
            }
            if (topologyChanged) {
                markDirty();
            }
        }

        // 构建已加载区块内的邻接表
        Map<BlockPos, List<WireEdge>> adj = new HashMap<>();
        for (WireEdge e : edges.keySet()) {
            if (!sw.isChunkLoaded(e.a()) || !sw.isChunkLoaded(e.b())) {
                continue;
            }
            adj.computeIfAbsent(e.a(), k -> new ArrayList<>()).add(e);
            adj.computeIfAbsent(e.b(), k -> new ArrayList<>()).add(e);
        }

        Set<BlockPos> visited = new HashSet<>();
        boolean activeStateChanged = false;

        for (BlockPos start : adj.keySet()) {
            if (!visited.add(start)) {
                continue;
            }
            List<BlockPos> compNodes = new ArrayList<>();
            Set<WireEdge> compEdges = new HashSet<>();
            ArrayDeque<BlockPos> q = new ArrayDeque<>();
            q.add(start);
            while (!q.isEmpty()) {
                BlockPos cur = q.poll();
                compNodes.add(cur);
                for (WireEdge e : adj.getOrDefault(cur, List.of())) {
                    compEdges.add(e);
                    BlockPos nxt = e.other(cur);
                    if (visited.add(nxt)) {
                        q.add(nxt);
                    }
                }
            }

            long compCap = 0L;
            for (WireEdge e : compEdges) {
                compCap = Math.max(compCap, e.tier().maxThroughput());
            }
            boolean compPowered = distributeComponent(sw, compNodes, compCap > 0 ? compCap : WireTier.COPPER.maxThroughput());
            for (WireEdge e : compEdges) {
                Boolean prev = edges.get(e);
                if (prev == null || prev != compPowered) {
                    edges.put(e, compPowered);
                    activeStateChanged = true;
                }
            }
        }

        if (topologyChanged || activeStateChanged) {
            broadcast(sw);
        }
    }

    private boolean distributeComponent(ServerWorld sw, List<BlockPos> nodes, long throughputCap) {
        List<EnergyStorage> sources = new ArrayList<>();
        List<EnergyStorage> sinks = new ArrayList<>();
        Set<BlockPos> seenSrc = new HashSet<>();
        Set<BlockPos> seenSink = new HashSet<>();
        List<UegPowerPylonBlockEntity> pylons = new ArrayList<>();
        List<UegWirelessPowerHubBlockEntity> hubs = new ArrayList<>();

        for (BlockPos pos : nodes) {
            BlockState state = sw.getBlockState(pos);
            BlockEntity be = sw.getBlockEntity(pos);
            if (be instanceof UegPowerPylonBlockEntity pylon) {
                pylons.add(pylon);
                // 中继塔 6 面直连的外部供能源与用能设备
                for (Direction d : Direction.values()) {
                    BlockPos np = pos.offset(d);
                    collectEndpoint(sw, np, d.getOpposite(), sources, sinks, seenSrc, seenSink);
                }
                // 中继塔半径 8 格内的就近无线供能场用能设备
                for (BlockPos covered : pylon.getCachedCoveredDevices(sw)) {
                    if (seenSink.add(covered)) {
                        EnergyStorage dst = findAnyEnergyStorage(sw, covered);
                        if (dst != null && dst.supportsInsertion() && dst.getAmount() < dst.getCapacity()) {
                            sinks.add(dst);
                        }
                    }
                }
            } else if (be instanceof UegWirelessPowerHubBlockEntity hub) {
                hubs.add(hub);
                // 无线供能桩 6 面直连供能源 + 半径 12 格超大范围无线供能场
                for (Direction d : Direction.values()) {
                    BlockPos np = pos.offset(d);
                    collectEndpoint(sw, np, d.getOpposite(), sources, sinks, seenSrc, seenSink);
                }
                for (BlockPos covered : hub.getCachedCoveredDevices(sw)) {
                    if (seenSink.add(covered)) {
                        EnergyStorage dst = findAnyEnergyStorage(sw, covered);
                        if (dst != null && dst.supportsInsertion() && dst.getAmount() < dst.getCapacity()) {
                            sinks.add(dst);
                        }
                    }
                }
            } else if (be instanceof UegRelayPostBlockEntity && state.contains(UegRelayPostBlock.FACING)) {
                Direction attachedSide = state.get(UegRelayPostBlock.FACING).getOpposite();
                BlockPos host = pos.offset(attachedSide);
                collectEndpoint(sw, host, attachedSide.getOpposite(), sources, sinks, seenSrc, seenSink);
            } else {
                collectEndpoint(sw, pos, null, sources, sinks, seenSrc, seenSink);
            }
        }

        // 中继塔与无线供能桩内部储能核也可作为后备源或稳压仓
        for (UegPowerPylonBlockEntity pylon : pylons) {
            if (pylon.energy.amount > 0 && seenSrc.add(pylon.getPos())) {
                sources.add(pylon.energy);
            }
            if (pylon.energy.amount < pylon.energy.capacity && seenSink.add(pylon.getPos())) {
                sinks.add(pylon.energy);
            }
        }
        for (UegWirelessPowerHubBlockEntity hub : hubs) {
            if (hub.energy.amount > 0 && seenSrc.add(hub.getPos())) {
                sources.add(hub.energy);
            }
            if (hub.energy.amount < hub.energy.capacity && seenSink.add(hub.getPos())) {
                sinks.add(hub.energy);
            }
        }

        boolean anySourceHasEnergy = false;
        for (EnergyStorage s : sources) {
            if (s.getAmount() > 0) {
                anySourceHasEnergy = true;
                break;
            }
        }

        long totalMoved = 0L;
        if (anySourceHasEnergy && !sinks.isEmpty()) {
            int n = sinks.size();
            int startIdx = Math.floorMod(rrCounter++, n);
            long remainingBudget = Math.min(MAX_GRID_THROUGHPUT, Math.max(8_000L, throughputCap));

            for (int i = 0; i < n && remainingBudget > 0; i++) {
                EnergyStorage dst = sinks.get((startIdx + i) % n);
                long need = dst.getCapacity() - dst.getAmount();
                if (need <= 0) continue;
                long slice = Math.min(need, Math.max(1L, remainingBudget / (n - i)));
                for (EnergyStorage src : sources) {
                    if (slice <= 0 || remainingBudget <= 0) break;
                    if (src == dst || src.getAmount() <= 0) continue;
                    // 避免中继塔/无线供能桩之间空转互倒能量
                    if (isRelayStorage(src, pylons, hubs) && isRelayStorage(dst, pylons, hubs)) continue;
                    try (Transaction tx = Transaction.openOuter()) {
                        long moved = EnergyStorageUtil.move(src, dst, Math.min(slice, remainingBudget), tx);
                        if (moved > 0) {
                            tx.commit();
                            slice -= moved;
                            remainingBudget -= moved;
                            totalMoved += moved;
                        }
                    }
                }
            }
        }

        boolean powered = anySourceHasEnergy || totalMoved > 0;
        for (UegPowerPylonBlockEntity pylon : pylons) {
            pylon.setGridPowered(powered);
        }
        for (UegWirelessPowerHubBlockEntity hub : hubs) {
            hub.setGridPowered(powered);
        }
        return powered;
    }

    private static boolean isRelayStorage(EnergyStorage s, List<UegPowerPylonBlockEntity> pylons,
                                          List<UegWirelessPowerHubBlockEntity> hubs) {
        for (UegPowerPylonBlockEntity p : pylons) {
            if (p.energy == s) return true;
        }
        for (UegWirelessPowerHubBlockEntity h : hubs) {
            if (h.energy == s) return true;
        }
        return false;
    }

    private static void collectEndpoint(ServerWorld sw, BlockPos pos, Direction side,
                                        List<EnergyStorage> sources, List<EnergyStorage> sinks,
                                        Set<BlockPos> seenSrc, Set<BlockPos> seenSink) {
        if (!sw.isChunkLoaded(pos)) return;
        BlockEntity be = sw.getBlockEntity(pos);
        if (be instanceof UegPowerPylonBlockEntity
                || be instanceof UegRelayPostBlockEntity
                || be instanceof UegWirelessPowerHubBlockEntity) {
            return;
        }
        EnergyStorage st = side != null ? EnergyStorage.SIDED.find(sw, pos, side) : findAnyEnergyStorage(sw, pos);
        if (st == null) return;
        if (st.supportsExtraction() && !st.supportsInsertion()) {
            if (seenSrc.add(pos)) sources.add(st);
        } else if (st.supportsInsertion() && !st.supportsExtraction()) {
            if (st.getAmount() < st.getCapacity() && seenSink.add(pos)) sinks.add(st);
        } else {
            // 双向储能设备（如充电底座/管道）
            if (st.supportsInsertion() && st.getAmount() < st.getCapacity() && seenSink.add(pos)) {
                sinks.add(st);
            }
            if (st.supportsExtraction() && st.getAmount() > 0 && seenSrc.add(pos)) {
                sources.add(st);
            }
        }
    }

    private static void spawnWireParticles(ServerWorld sw, Vec3d p0, Vec3d p1, int count) {
        double dist = p0.distanceTo(p1);
        double sag = Math.min(2.2, Math.max(0.18, dist * 0.08 + 0.12));
        for (int i = 1; i < count; i++) {
            double t = (double) i / count;
            double x = p0.x + (p1.x - p0.x) * t;
            double y = p0.y + (p1.y - p0.y) * t - sag * 4.0 * t * (1.0 - t);
            double z = p0.z + (p1.z - p0.z) * t;
            sw.spawnParticles(ParticleTypes.ELECTRIC_SPARK, x, y, z, 2, 0.04, 0.04, 0.04, 0.01);
        }
    }

    @Override
    public NbtCompound writeNbt(NbtCompound nbt, RegistryWrapper.WrapperLookup registries) {
        NbtList list = new NbtList();
        for (WireEdge e : edges.keySet()) {
            NbtCompound tag = new NbtCompound();
            tag.putInt("ax", e.a().getX());
            tag.putInt("ay", e.a().getY());
            tag.putInt("az", e.a().getZ());
            tag.putInt("bx", e.b().getX());
            tag.putInt("by", e.b().getY());
            tag.putInt("bz", e.b().getZ());
            tag.putInt("tier", e.tier().level());
            tag.putString("coil", e.coilItemId().toString());
            tag.putInt("cost", e.coilCost());
            list.add(tag);
        }
        nbt.put("Edges", list);
        return nbt;
    }

    private static WireNetworkState fromNbt(NbtCompound nbt, RegistryWrapper.WrapperLookup registries) {
        WireNetworkState state = new WireNetworkState();
        NbtList list = nbt.getList("Edges", NbtElement.COMPOUND_TYPE);
        for (int i = 0; i < list.size(); i++) {
            NbtCompound tag = list.getCompound(i);
            BlockPos a = new BlockPos(tag.getInt("ax"), tag.getInt("ay"), tag.getInt("az"));
            BlockPos b = new BlockPos(tag.getInt("bx"), tag.getInt("by"), tag.getInt("bz"));
            WireTier tier = tag.contains("tier") ? WireTier.byLevel(tag.getInt("tier")) : WireTier.COPPER;
            net.minecraft.util.Identifier coilId = tag.contains("coil")
                    ? net.minecraft.util.Identifier.tryParse(tag.getString("coil"))
                    : tier.coilId();
            if (coilId != null && !tag.contains("tier")) {
                WireTier byId = WireTier.tierForCoilId(coilId);
                if (byId != null) tier = byId;
            }
            int cost = tag.contains("cost") ? Math.max(1, tag.getInt("cost")) : WireEdge.computeCoilCost(a, b);
            state.edges.put(new WireEdge(a, b, false, tier, coilId, cost), false);
        }
        return state;
    }
}
