package com.annihilation.Block.data;

import com.annihilation.Block.BlockPosPayload;
import net.minecraft.network.RegistryByteBuf;
import net.minecraft.network.codec.PacketCodec;
import net.minecraft.util.math.BlockPos;

public record FurnaceGeneratorData(BlockPos pos) implements BlockPosPayload {
    public static final PacketCodec<RegistryByteBuf,FurnaceGeneratorData> CODEC=
            PacketCodec.tuple(BlockPos.PACKET_CODEC,FurnaceGeneratorData::pos,FurnaceGeneratorData::new);
}