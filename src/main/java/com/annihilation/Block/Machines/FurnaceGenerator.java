package com.annihilation.Block.Machines;

import com.annihilation.Block.Machines.Entity.FurnaceGeneratorBlockEntity;
import com.annihilation.aether.wire.WireInteractions;
import com.annihilation.aether.wire.WireNetworkState;
import com.annihilation.registry.ModBlockEntities;
import com.mojang.serialization.MapCodec;
import net.minecraft.block.*;
import net.minecraft.block.entity.BlockEntity;
import net.minecraft.block.entity.BlockEntityTicker;
import net.minecraft.block.entity.BlockEntityType;
import net.minecraft.entity.player.PlayerEntity;
import net.minecraft.item.ItemStack;
import net.minecraft.screen.NamedScreenHandlerFactory;
import net.minecraft.server.world.ServerWorld;
import net.minecraft.util.ActionResult;
import net.minecraft.util.Hand;
import net.minecraft.util.ItemActionResult;
import net.minecraft.util.ItemScatterer;
import net.minecraft.util.hit.BlockHitResult;
import net.minecraft.util.math.BlockPos;
import net.minecraft.util.shape.VoxelShape;
import net.minecraft.world.BlockView;
import net.minecraft.world.World;
import org.jetbrains.annotations.Nullable;

public class FurnaceGenerator extends BlockWithEntity implements BlockEntityProvider {

    public FurnaceGenerator(Settings settings){
        super(settings);
    }
    /* 设置解编码器 */
    public static final MapCodec<FurnaceGenerator> CODEC = createCodec(FurnaceGenerator::new);

    @Override
    protected MapCodec<? extends BlockWithEntity> getCodec() {
        return CODEC;
    }
    //设置碰撞箱
    public static final VoxelShape SHAPE = Block.createCuboidShape(0,0,0,16,16,16);

    @Override
    protected VoxelShape getOutlineShape(BlockState state, BlockView world, BlockPos pos, ShapeContext context){
        return SHAPE;
    }
    //设置渲染
    @Override
    protected BlockRenderType getRenderType(BlockState state){
        return BlockRenderType.MODEL;
    }
    //设置状态改变
    @Override
    protected void onStateReplaced(BlockState state, World world,BlockPos pos,BlockState newState,boolean moved){
        if (state.getBlock() != newState.getBlock()) {
            BlockEntity blockEntity = world.getBlockEntity(pos);
            if (blockEntity instanceof FurnaceGeneratorBlockEntity) {
                ItemScatterer.spawn(world, pos, (FurnaceGeneratorBlockEntity) blockEntity);
                world.updateComparators(pos, this);
            }
            if (world instanceof ServerWorld sw) {
                WireNetworkState.removeAllFor(sw, pos);
            }
        }
        super.onStateReplaced(state, world, pos, newState, moved);
    }
    @Override
    protected ItemActionResult onUseWithItem(ItemStack stack, BlockState state, World world, BlockPos pos,
                                             PlayerEntity player, Hand hand, BlockHitResult hit) {
        if (WireInteractions.isWireSpool(stack)) {
            return WireInteractions.handleUseOnNode(stack, world, pos, player, hand);
        }
        if (hand != Hand.MAIN_HAND) {
            return ItemActionResult.CONSUME;
        }
        return ItemActionResult.PASS_TO_DEFAULT_BLOCK_INTERACTION;
    }

    //设置使用方法
    @Override
    protected ActionResult onUse(BlockState state, World world, BlockPos pos, PlayerEntity player, BlockHitResult hit){
        if (!world.isClient()){
            NamedScreenHandlerFactory screenHandlerFactory = (FurnaceGeneratorBlockEntity) world.getBlockEntity(pos);
            if (screenHandlerFactory != null) {
                player.openHandledScreen(screenHandlerFactory);
            }
        }
        return ActionResult.success(world.isClient());
    }
    //设置Ticker
    @Nullable
    @Override
    public <T extends BlockEntity> BlockEntityTicker<T> getTicker(World world, BlockState state, BlockEntityType<T> type){
        return validateTicker(type, ModBlockEntities.FURNACE_GENERATOR_BLOCK_ENTITY,
                (world1, pos, state1, blockEntity) -> blockEntity.tick(world1, pos, state1));
    }

    @Nullable
    @Override
    public BlockEntity createBlockEntity(BlockPos pos, BlockState state) {
        return new FurnaceGeneratorBlockEntity(pos, state);
    }
}

