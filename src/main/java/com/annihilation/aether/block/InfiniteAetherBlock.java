package com.annihilation.aether.block;

import com.annihilation.aether.registry.AetherItems;
import net.minecraft.block.Block;
import net.minecraft.block.BlockState;
import net.minecraft.entity.player.PlayerEntity;
import net.minecraft.item.ItemStack;
import net.minecraft.item.Items;
import net.minecraft.sound.SoundCategory;
import net.minecraft.sound.SoundEvents;
import net.minecraft.util.Hand;
import net.minecraft.util.ItemActionResult;
import net.minecraft.util.hit.BlockHitResult;
import net.minecraft.util.math.BlockPos;
import net.minecraft.world.World;

/**
 * 创造与调试辅助 —— 《无限液态以太源》，支持空桶右键直接装取液态以太桶。
 */
public class InfiniteAetherBlock extends Block {

    public InfiniteAetherBlock(Settings settings) {
        super(settings.luminance(s -> 15));
    }

    @Override
    protected ItemActionResult onUseWithItem(ItemStack stack, BlockState state, World world, BlockPos pos,
                                             PlayerEntity player, Hand hand, BlockHitResult hit) {
        if (stack.isOf(Items.BUCKET)) {
            if (!world.isClient()) {
                if (!player.isCreative()) {
                    stack.decrement(1);
                }
                ItemStack filled = new ItemStack(AetherItems.LIQUID_AETHER_BUCKET);
                if (!player.getInventory().insertStack(filled)) {
                    player.dropItem(filled, false);
                }
                world.playSound(null, pos, SoundEvents.ITEM_BUCKET_FILL, SoundCategory.BLOCKS, 1.0f, 1.2f);
            }
            return ItemActionResult.SUCCESS;
        }
        return ItemActionResult.PASS_TO_DEFAULT_BLOCK_INTERACTION;
    }
}
