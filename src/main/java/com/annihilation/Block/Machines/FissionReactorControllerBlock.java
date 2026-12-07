package com.annihilation.Block.Machines;

import com.annihilation.Block.Machines.Entity.FissionReactorControllerBlockEntity;
import com.annihilation.aether.wire.WireInteractions;
import com.annihilation.registry.ModBlockEntities;
import com.mojang.serialization.MapCodec;
import net.minecraft.block.BlockEntityProvider;
import net.minecraft.block.BlockState;
import net.minecraft.block.HorizontalFacingBlock;
import net.minecraft.block.entity.BlockEntity;
import net.minecraft.block.entity.BlockEntityTicker;
import net.minecraft.block.entity.BlockEntityType;
import net.minecraft.entity.player.PlayerEntity;
import net.minecraft.item.ItemPlacementContext;
import net.minecraft.item.ItemStack;
import net.minecraft.item.Items;
import net.minecraft.server.network.ServerPlayerEntity;
import net.minecraft.state.StateManager;
import net.minecraft.util.ActionResult;
import net.minecraft.util.Hand;
import net.minecraft.util.ItemActionResult;
import net.minecraft.util.hit.BlockHitResult;
import net.minecraft.util.math.BlockPos;
import net.minecraft.util.math.Direction;
import net.minecraft.world.World;
import org.jetbrains.annotations.Nullable;

public class FissionReactorControllerBlock extends HorizontalFacingBlock implements BlockEntityProvider {

    public static final MapCodec<FissionReactorControllerBlock> CODEC =
            createCodec(FissionReactorControllerBlock::new);

    public FissionReactorControllerBlock(Settings settings) {
        super(settings);
        setDefaultState(getDefaultState().with(FACING, Direction.NORTH));
    }

    @Override
    protected MapCodec<? extends HorizontalFacingBlock> getCodec() {
        return CODEC;
    }

    @Override
    protected void appendProperties(StateManager.Builder<net.minecraft.block.Block, BlockState> builder) {
        builder.add(FACING);
    }

    @Override
    public BlockState getPlacementState(ItemPlacementContext ctx) {
        return getDefaultState().with(FACING, ctx.getHorizontalPlayerFacing().getOpposite());
    }

    @Nullable
    @Override
    public BlockEntity createBlockEntity(BlockPos pos, BlockState state) {
        return new FissionReactorControllerBlockEntity(pos, state);
    }

    @Override
    protected ItemActionResult onUseWithItem(ItemStack stack, BlockState state, World world, BlockPos pos,
                                             PlayerEntity player, Hand hand, BlockHitResult hit) {
        if (WireInteractions.isOmniWrench(stack)) {
            return WireInteractions.handleUseOnNode(stack, world, pos, player, hand, hit.getSide());
        }
        if (stack.isOf(Items.STICK) && !player.isSneaking()) {
            if (!world.isClient() && world.getBlockEntity(pos) instanceof FissionReactorControllerBlockEntity reactor
                    && player instanceof ServerPlayerEntity serverPlayer) {
                FissionReactorBuilder.tryBuild(serverPlayer, world, pos, reactor);
            }
            return ItemActionResult.success(world.isClient());
        }
        if (hand != Hand.MAIN_HAND) {
            return ItemActionResult.CONSUME;
        }
        return ItemActionResult.PASS_TO_DEFAULT_BLOCK_INTERACTION;
    }

    @Override
    protected ActionResult onUse(BlockState state, World world, BlockPos pos, PlayerEntity player, BlockHitResult hit) {
        if (!world.isClient() && world.getBlockEntity(pos) instanceof FissionReactorControllerBlockEntity reactor) {
            reactor.requestScan();
            player.openHandledScreen(reactor);
        }
        return ActionResult.success(world.isClient());
    }

    @Nullable
    @Override
    public <T extends BlockEntity> BlockEntityTicker<T> getTicker(World world, BlockState state, BlockEntityType<T> type) {
        return (world1, pos, state1, blockEntity) -> {
            if (blockEntity instanceof FissionReactorControllerBlockEntity reactor) {
                reactor.tick(world1, pos, state1);
            }
        };
    }
}
