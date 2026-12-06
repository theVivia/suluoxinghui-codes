package com.annihilation.Block.data;

import com.annihilation.Block.BlockPosPayload;
import net.minecraft.network.RegistryByteBuf;
import net.minecraft.network.codec.PacketCodec;
import net.minecraft.util.math.BlockPos;

public record CoolantProcessorData(BlockPos pos) implements BlockPosPayload {
    public static final PacketCodec<RegistryByteBuf, CoolantProcessorData> CODEC =
            PacketCodec.tuple(BlockPos.PACKET_CODEC, CoolantProcessorData::pos, CoolantProcessorData::new);
}
