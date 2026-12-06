package com.annihilation.aether.machine;

import net.minecraft.network.RegistryByteBuf;
import net.minecraft.network.codec.PacketCodec;
import net.minecraft.network.codec.PacketCodecs;
import net.minecraft.util.math.BlockPos;

public record AetherMachineData(BlockPos pos, int kindOrdinal) {
    public static final PacketCodec<RegistryByteBuf, AetherMachineData> CODEC = PacketCodec.tuple(
            BlockPos.PACKET_CODEC, AetherMachineData::pos,
            PacketCodecs.VAR_INT, AetherMachineData::kindOrdinal,
            AetherMachineData::new
    );
}
