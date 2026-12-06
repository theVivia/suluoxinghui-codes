package com.annihilation.Block.data;

import com.annihilation.Block.BlockPosPayload;
import net.minecraft.network.RegistryByteBuf;
import net.minecraft.network.codec.PacketCodec;
import net.minecraft.util.math.BlockPos;

public record FissionReactorData(BlockPos pos) implements BlockPosPayload {
    public static final PacketCodec<RegistryByteBuf, FissionReactorData> CODEC =
            PacketCodec.tuple(BlockPos.PACKET_CODEC, FissionReactorData::pos, FissionReactorData::new);
}
