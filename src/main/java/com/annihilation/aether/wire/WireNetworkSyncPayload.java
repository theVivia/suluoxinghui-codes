package com.annihilation.aether.wire;

import com.annihilation.Annihilation;
import net.minecraft.network.RegistryByteBuf;
import net.minecraft.network.codec.PacketCodec;
import net.minecraft.network.packet.CustomPayload;
import net.minecraft.registry.Registries;
import net.minecraft.util.Identifier;
import net.minecraft.util.math.BlockPos;

import java.util.ArrayList;
import java.util.List;

/**
 * S2C 维度架空能网拓扑同步包：同步全部导线端点、通能发光状态与导线规格等级（T1~T5）。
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
            buf.writeByte(e.tier().level());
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
            WireTier tier = WireTier.byLevel(buf.readByte());
            list.add(new WireEdge(a, b, powered, tier, Registries.ITEM.getId(tier.defaultCoil()), WireEdge.computeCoilCost(a, b)));
        }
        return new WireNetworkSyncPayload(dim, list);
    }

    @Override
    public Id<? extends CustomPayload> getId() {
        return ID;
    }
}
