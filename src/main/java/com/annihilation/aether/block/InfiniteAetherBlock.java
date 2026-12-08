package com.annihilation.aether.block;

import com.annihilation.aether.registry.AetherBlocks;
import com.annihilation.aether.registry.AetherItems;
import com.annihilation.aether.wire.WireInteractions;
import com.mojang.serialization.MapCodec;
import net.minecraft.block.BlockRenderType;
import net.minecraft.block.BlockState;
import net.minecraft.block.BlockWithEntity;
import net.minecraft.block.entity.BlockEntity;
import net.minecraft.block.entity.BlockEntityTicker;
import net.minecraft.block.entity.BlockEntityType;
import net.minecraft.entity.player.PlayerEntity;
import net.minecraft.item.ItemStack;
import net.minecraft.item.Items;
import net.minecraft.sound.SoundCategory;
import net.minecraft.sound.SoundEvents;
import net.minecraft.text.Text;
import net.minecraft.util.ActionResult;
import net.minecraft.util.Formatting;
import net.minecraft.util.Hand;
import net.minecraft.util.ItemActionResult;
import net.minecraft.util.hit.BlockHitResult;
import net.minecraft.util.math.BlockPos;
import net.minecraft.world.World;
import org.jetbrains.annotations.Nullable;

/**
 * 无限液态以太源（与 InfiniteCoolantBlock 完全同构）：
 * - 每 4 tick 向相邻裂变堆冷却液端口/流体管道/化工机器自动注入液态以太，并开放六面无限 FluidStorage；
 * - 支持空桶右键直接装取液态以太桶。
 */
public class InfiniteAetherBlock extends BlockWithEntity {

    public static final MapCodec<InfiniteAetherBlock> CODEC = createCodec(InfiniteAetherBlock::new);

    public InfiniteAetherBlock(Settings settings) {
        super(settings.luminance(s -> 14));
    }

    @Override
    protected MapCodec<? extends BlockWithEntity> getCodec() {
        return CODEC;
    }

    @Override
    protected BlockRenderType getRenderType(BlockState state) {
        return BlockRenderType.MODEL;
    }

    @Nullable
    @Override
    public BlockEntity createBlockEntity(BlockPos pos, BlockState state) {
        return new InfiniteAetherBlockEntity(pos, state);
    }

    @Nullable
    @Override
    public <T extends BlockEntity> BlockEntityTicker<T> getTicker(World world, BlockState state, BlockEntityType<T> type) {
        return validateTicker(type, AetherBlocks.INFINITE_AETHER_BLOCK_ENTITY,
                (w, p, s, be) -> be.tick(w, p));
    }

    @Override
    protected ItemActionResult onUseWithItem(ItemStack stack, BlockState state, World world, BlockPos pos,
                                             PlayerEntity player, Hand hand, BlockHitResult hit) {
        if (WireInteractions.isOmniWrench(stack)) {
            return WireInteractions.handleUseOnNode(stack, world, pos, player, hand, hit.getSide());
        }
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
            return ItemActionResult.success(world.isClient());
        }
        return ItemActionResult.PASS_TO_DEFAULT_BLOCK_INTERACTION;
    }

    @Override
    protected ActionResult onUse(BlockState state, World world, BlockPos pos, PlayerEntity player, BlockHitResult hit) {
        if (player.getMainHandStack().isEmpty()) {
            if (!world.isClient()) {
                player.sendMessage(Text.literal("✦ 无限以太源运行中 · 六面自动供液 / 支持流体管道直连抽取 / 空桶右键取液")
                        .formatted(Formatting.LIGHT_PURPLE), true);
            }
            return ActionResult.success(world.isClient());
        }
        return ActionResult.PASS;
    }
}
