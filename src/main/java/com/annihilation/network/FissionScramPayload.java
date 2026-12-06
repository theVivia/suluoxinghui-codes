package com.annihilation.network;

import com.annihilation.Annihilation;
import net.minecraft.network.RegistryByteBuf;
import net.minecraft.network.codec.PacketCodec;
import net.minecraft.network.packet.CustomPayload;
import net.minecraft.util.math.BlockPos;

public record FissionScramPayload(BlockPos pos) implements CustomPayload {

    public static final Id<FissionScramPayload> ID =
            new Id<>(Annihilation.id("fission_scram"));

    public static final PacketCodec<RegistryByteBuf, FissionScramPayload> CODEC =
            PacketCodec.tuple(BlockPos.PACKET_CODEC, FissionScramPayload::pos, FissionScramPayload::new);

    @Override
    public Id<? extends CustomPayload> getId() {
        return ID;
    }
}
