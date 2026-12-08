package com.annihilation.aether.research;

import com.annihilation.Annihilation;
import net.minecraft.network.RegistryByteBuf;
import net.minecraft.network.codec.PacketCodec;
import net.minecraft.network.codec.PacketCodecs;
import net.minecraft.network.packet.CustomPayload;

/**
 * S2C 蓝图破译进度同步载荷：同步世界已破译的最大纪元等级（0..6）与 11 本征元素位图。
 */
public record ResearchSyncPayload(int maxUnlockedEra, int elementMask) implements CustomPayload {

    public static final Id<ResearchSyncPayload> ID =
            new Id<>(Annihilation.id("research_sync"));

    public static final PacketCodec<RegistryByteBuf, ResearchSyncPayload> CODEC = PacketCodec.tuple(
            PacketCodecs.VAR_INT, ResearchSyncPayload::maxUnlockedEra,
            PacketCodecs.VAR_INT, ResearchSyncPayload::elementMask,
            ResearchSyncPayload::new
    );

    @Override
    public Id<? extends CustomPayload> getId() {
        return ID;
    }
}
