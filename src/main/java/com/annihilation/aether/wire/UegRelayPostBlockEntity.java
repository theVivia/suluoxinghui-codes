package com.annihilation.aether.wire;

import com.annihilation.aether.registry.AetherBlocks;
import net.minecraft.block.BlockState;
import net.minecraft.block.entity.BlockEntity;
import net.minecraft.util.math.BlockPos;

/**
 * UEG 绝缘接线柱 BlockEntity（作为架空电网轻量化转接端点，实际电力桥接由 WireNetworkState 零损耗直通）。
 */
public class UegRelayPostBlockEntity extends BlockEntity {

    public UegRelayPostBlockEntity(BlockPos pos, BlockState state) {
        super(AetherBlocks.UEG_RELAY_POST_BLOCK_ENTITY, pos, state);
    }
}
