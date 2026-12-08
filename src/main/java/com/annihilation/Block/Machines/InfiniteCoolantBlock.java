package com.annihilation.Block.Machines;

import com.annihilation.Block.Machines.Entity.InfiniteCoolantBlockEntity;
import com.annihilation.aether.wire.WireInteractions;
import com.annihilation.registry.ModBlockEntities;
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

public class InfiniteCoolantBlock extends BlockWithEntity {

    public static final MapCodec<InfiniteCoolantBlock> CODEC = createCodec(InfiniteCoolantBlock::new);

    public InfiniteCoolantBlock(Settings settings) {
        super(settings);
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
        return new InfiniteCoolantBlockEntity(pos, state);
    }

    @Nullable
    @Override
    public <T extends BlockEntity> BlockEntityTicker<T> getTicker(World world, BlockState state, BlockEntityType<T> type) {
        return validateTicker(type, ModBlockEntities.INFINITE_COOLANT_BLOCK_ENTITY,
                (world1, pos, state1, blockEntity) -> blockEntity.tick(world1, pos));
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
                ItemStack coolant = new ItemStack(com.annihilation.registry.ModItems.COOLANT_BUCKET);
                if (!player.getInventory().insertStack(coolant)) {
                    player.dropItem(coolant, false);
                }
                world.playSound(null, pos, SoundEvents.ITEM_BUCKET_FILL, SoundCategory.BLOCKS, 1.0f, 1.1f);
            }
            return ItemActionResult.success(world.isClient());
        }
        return ItemActionResult.PASS_TO_DEFAULT_BLOCK_INTERACTION;
    }

    @Override
    protected ActionResult onUse(BlockState state, World world, BlockPos pos, PlayerEntity player, BlockHitResult hit) {
        if (player.getMainHandStack().isEmpty()) {
            if (!world.isClient()) {
                player.sendMessage(Text.literal("❄ 无尽冷却液源运行中 · 六面自动供液 / 支持流体管道直连抽取 / 空桶右键取液")
                        .formatted(Formatting.AQUA), true);
            }
            return ActionResult.success(world.isClient());
        }
        return ActionResult.PASS;
    }
}
