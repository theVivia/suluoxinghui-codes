package com.annihilation.aether.wire;

import net.minecraft.registry.Registries;
import net.minecraft.util.Identifier;
import net.minecraft.util.math.BlockPos;

import java.util.Objects;

/**
 * 无向规范化架空导线边：记录端点、通能状态、导线等阶（T1~T5）、消耗的原线圈 ID 与数量。
 */
public final class WireEdge {

    private final BlockPos a;
    private final BlockPos b;
    private final boolean powered;
    private final WireTier tier;
    private final Identifier coilItemId;
    private final int coilCost;

    public WireEdge(BlockPos p1, BlockPos p2, boolean powered) {
        this(p1, p2, powered, WireTier.COPPER, WireTier.COPPER.coilId(), computeCoilCost(p1, p2));
    }

    public WireEdge(BlockPos p1, BlockPos p2, boolean powered, WireTier tier, Identifier coilItemId, int coilCost) {
        if (p1.asLong() <= p2.asLong()) {
            this.a = p1.toImmutable();
            this.b = p2.toImmutable();
        } else {
            this.a = p2.toImmutable();
            this.b = p1.toImmutable();
        }
        this.powered = powered;
        this.tier = tier != null ? tier : WireTier.COPPER;
        this.coilItemId = coilItemId != null ? coilItemId : this.tier.coilId();
        this.coilCost = Math.max(1, coilCost);
    }

    public static int computeCoilCost(BlockPos p1, BlockPos p2) {
        return computeCoilCost(Math.sqrt(p1.getSquaredDistance(p2)));
    }

    public static int computeCoilCost(double dist) {
        return Math.max(1, (int) Math.ceil(dist / 8.0));
    }

    public BlockPos a() { return a; }
    public BlockPos b() { return b; }
    public boolean powered() { return powered; }
    public WireTier tier() { return tier; }
    public Identifier coilItemId() { return coilItemId; }
    public int coilCost() { return coilCost; }

    public WireEdge withPowered(boolean p) {
        return this.powered == p ? this : new WireEdge(a, b, p, tier, coilItemId, coilCost);
    }

    public boolean touches(BlockPos pos) {
        return a.equals(pos) || b.equals(pos);
    }

    public BlockPos other(BlockPos pos) {
        return a.equals(pos) ? b : a;
    }

    @Override
    public boolean equals(Object obj) {
        if (this == obj) return true;
        if (!(obj instanceof WireEdge other)) return false;
        return a.equals(other.a) && b.equals(other.b);
    }

    @Override
    public int hashCode() {
        return Objects.hash(a, b);
    }
}
