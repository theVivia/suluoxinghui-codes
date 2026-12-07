package com.annihilation.aether.wire;

import com.annihilation.Annihilation;
import net.minecraft.network.RegistryByteBuf;
import net.minecraft.network.codec.PacketCodec;
import net.minecraft.network.packet.CustomPayload;
import net.minecraft.util.Identifier;
import net.minecraft.util.math.BlockPos;

import java.util.ArrayList;
import java.util.List;

/**
 * S2C 维度架空电网拓扑同步包：下发当前维度的全部架空导线连接及其通电发光状态。
 */
public record WireNetworkSyncPayload(Identifier dimensionId, List<WireEdge> edges) implements CustomPayload {

    public static final Id<WireNetworkSyncPayload> ID = new Id<>(Annihilation.id("wire_network_sync"));

    public static final PacketCodec<RegistryByteBuf, WireNetworkSyncPayload> CODEC =
            PacketCodec.of(WireNetworkSyncPayload::write, WireNetworkSyncPayload::read);

    private void write(RegistryByteBuf buf) {
        buf.writeIdentifier(dimensionId);
        buf.writeVarInt(edges.size());
        for (WireEdge e : edges) {
            buf.writeBlockPos(e.a());
            buf.writeBlockPos(e.b());
            buf.writeBoolean(e.powered());
        }
    }

    private static WireNetworkSyncPayload read(RegistryByteBuf buf) {
        Identifier dim = buf.readIdentifier();
        int count = buf.readVarInt();
        List<WireEdge> list = new ArrayList<>(Math.min(count, 4096));
        for (int i = 0; i < count; i++) {
            BlockPos a = buf.readBlockPos();
            BlockPos b = buf.readBlockPos();
            boolean powered = buf.readBoolean();
            list.add(new WireEdge(a, b, powered));
        }
        return new WireNetworkSyncPayload(dim, list);
    }

    @Override
    public Id<? extends CustomPayload> getId() {
        return ID;
    }
}
