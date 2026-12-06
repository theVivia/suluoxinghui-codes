package com.annihilation.Block.data;

import com.annihilation.Block.BlockPosPayload;
import net.minecraft.network.RegistryByteBuf;
import net.minecraft.network.codec.PacketCodec;
import net.minecraft.util.math.BlockPos;

public record ReactorPortData(BlockPos pos) implements BlockPosPayload {
    public static final PacketCodec<RegistryByteBuf, ReactorPortData> CODEC =
            PacketCodec.tuple(BlockPos.PACKET_CODEC, ReactorPortData::pos, ReactorPortData::new);
}
