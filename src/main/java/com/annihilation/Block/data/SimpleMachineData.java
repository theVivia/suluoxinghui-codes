package com.annihilation.Block.data;

import com.annihilation.Block.BlockPosPayload;
import net.minecraft.network.RegistryByteBuf;
import net.minecraft.network.codec.PacketCodec;
import net.minecraft.network.codec.PacketCodecs;
import net.minecraft.util.math.BlockPos;

public record SimpleMachineData(String machine, BlockPos pos) implements BlockPosPayload {
    public static final PacketCodec<RegistryByteBuf, SimpleMachineData> CODEC =
            PacketCodec.tuple(
                    PacketCodecs.STRING, SimpleMachineData::machine,
                    BlockPos.PACKET_CODEC, SimpleMachineData::pos,
                    SimpleMachineData::new);
}
