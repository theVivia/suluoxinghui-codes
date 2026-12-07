package com.annihilation.aether.network;

import com.annihilation.Annihilation;
import net.minecraft.network.RegistryByteBuf;
import net.minecraft.network.codec.PacketCodec;
import net.minecraft.network.packet.CustomPayload;

import java.util.ArrayList;
import java.util.List;

/**
 * S2C 唯一巨构博物馆遗迹星图坐标同步载荷（同步当前存档全部 11+1 座唯一遗迹的维度与精确坐标）。
 */
public record MonumentSyncPayload(List<Entry> entries) implements CustomPayload {

    public record Entry(String id, String nameZh, String dimensionId, int x, int y, int z, boolean built, int elementOrd) {
    }

    public static final Id<MonumentSyncPayload> ID =
            new Id<>(Annihilation.id("monument_sync"));

    public static final PacketCodec<RegistryByteBuf, MonumentSyncPayload> CODEC =
            PacketCodec.ofStatic(MonumentSyncPayload::write, MonumentSyncPayload::read);

    private static void write(RegistryByteBuf buf, MonumentSyncPayload p) {
        buf.writeVarInt(p.entries.size());
        for (Entry e : p.entries) {
            buf.writeString(e.id, 64);
            buf.writeString(e.nameZh, 64);
            buf.writeString(e.dimensionId, 64);
            buf.writeVarInt(e.x);
            buf.writeVarInt(e.y);
            buf.writeVarInt(e.z);
            buf.writeBoolean(e.built);
            buf.writeVarInt(e.elementOrd);
        }
    }

    private static MonumentSyncPayload read(RegistryByteBuf buf) {
        int n = Math.min(32, buf.readVarInt());
        List<Entry> list = new ArrayList<>(n);
        for (int i = 0; i < n; i++) {
            list.add(new Entry(
                    buf.readString(64),
                    buf.readString(64),
                    buf.readString(64),
                    buf.readVarInt(),
                    buf.readVarInt(),
                    buf.readVarInt(),
                    buf.readBoolean(),
                    buf.readVarInt()
            ));
        }
        return new MonumentSyncPayload(list);
    }

    @Override
    public Id<? extends CustomPayload> getId() {
        return ID;
    }
}
