package com.annihilation.aether.wire;

import com.annihilation.aether.block.UegChargingDockBlockEntity;
import com.annihilation.aether.registry.AetherBlocks;
import com.annihilation.aether.registry.AetherSounds;
import com.mojang.serialization.MapCodec;
import net.minecraft.block.Block;
import net.minecraft.block.BlockRenderType;
import net.minecraft.block.BlockState;
import net.minecraft.block.BlockWithEntity;
import net.minecraft.block.ShapeContext;
import net.minecraft.block.entity.BlockEntity;
import net.minecraft.block.entity.BlockEntityTicker;
import net.minecraft.block.entity.BlockEntityType;
import net.minecraft.entity.player.PlayerEntity;
import net.minecraft.item.ItemStack;
import net.minecraft.server.world.ServerWorld;
import net.minecraft.sound.SoundCategory;
import net.minecraft.state.StateManager;
import net.minecraft.state.property.BooleanProperty;
import net.minecraft.text.Text;
import net.minecraft.util.ActionResult;
import net.minecraft.util.Formatting;
import net.minecraft.util.Hand;
import net.minecraft.util.ItemActionResult;
import net.minecraft.util.hit.BlockHitResult;
import net.minecraft.util.math.BlockPos;
import net.minecraft.util.shape.VoxelShape;
import net.minecraft.util.shape.VoxelShapes;
import net.minecraft.world.BlockView;
import net.minecraft.world.World;
import org.jetbrains.annotations.Nullable;

/**
 * UEG 无线供能桩（终末地式大范围工业无线供能场发生器）：
 * - 专职接收架空导线（最多 4 条 32m）或六面能源管线供能，并向周围半径 12 格 × 垂直 ±6 格内全部用能机器与充能底座自动高速无线供能；
 * - 内置 40M E 稳压储能核（最高 20M E/t 吞吐），空手右键切换 12m 全息无线供能场边界显化。
 */
public class UegWirelessPowerHubBlock extends BlockWithEntity {

    public static final MapCodec<UegWirelessPowerHubBlock> CODEC = createCodec(UegWirelessPowerHubBlock::new);
    public static final BooleanProperty POWERED = BooleanProperty.of("powered");
    public static final BooleanProperty SHOW_RANGE = BooleanProperty.of("show_range");

    private static final VoxelShape SHAPE = VoxelShapes.union(
            Block.createCuboidShape(1.0, 0.0, 1.0, 15.0, 4.0, 15.0),
            Block.createCuboidShape(3.0, 4.0, 3.0, 13.0, 18.0, 13.0),
            Block.createCuboidShape(5.0, 18.0, 5.0, 11.0, 22.0, 11.0)
    );

    public UegWirelessPowerHubBlock(Settings settings) {
        super(settings.luminance(s -> s.get(POWERED) ? 13 : 4).nonOpaque());
        setDefaultState(getStateManager().getDefaultState()
                .with(POWERED, false)
                .with(SHOW_RANGE, false));
    }

    @Override
    protected MapCodec<? extends BlockWithEntity> getCodec() {
        return CODEC;
    }

    @Override
    protected void appendProperties(StateManager.Builder<Block, BlockState> builder) {
        builder.add(POWERED, SHOW_RANGE);
    }

    @Override
    protected BlockRenderType getRenderType(BlockState state) {
        return BlockRenderType.MODEL;
    }

    @Override
    protected VoxelShape getOutlineShape(BlockState state, BlockView world, BlockPos pos, ShapeContext context) {
        return SHAPE;
    }

    @Override
    public @Nullable BlockEntity createBlockEntity(BlockPos pos, BlockState state) {
        return new UegWirelessPowerHubBlockEntity(pos, state);
    }

    @Override
    public @Nullable <T extends BlockEntity> BlockEntityTicker<T> getTicker(World world, BlockState state, BlockEntityType<T> type) {
        return world.isClient() ? null
                : validateTicker(type, AetherBlocks.UEG_WIRELESS_POWER_HUB_BLOCK_ENTITY, UegWirelessPowerHubBlockEntity::serverTick);
    }

    @Override
    protected ItemActionResult onUseWithItem(ItemStack stack, BlockState state, World world, BlockPos pos,
                                             PlayerEntity player, Hand hand, BlockHitResult hit) {
        if (WireInteractions.isWireSpool(stack)) {
            return WireInteractions.handleUseOnNode(stack, world, pos, player, hand, hit.getSide());
        }
        if (hand != Hand.MAIN_HAND) {
            return ItemActionResult.CONSUME;
        }
        return ItemActionResult.PASS_TO_DEFAULT_BLOCK_INTERACTION;
    }

    @Override
    protected ActionResult onUse(BlockState state, World world, BlockPos pos, PlayerEntity player, BlockHitResult hit) {
        if (!world.isClient() && world instanceof ServerWorld sw
                && world.getBlockEntity(pos) instanceof UegWirelessPowerHubBlockEntity be) {
            boolean nextShow = !state.get(SHOW_RANGE);
            sw.setBlockState(pos, state.with(SHOW_RANGE, nextShow), Block.NOTIFY_ALL);
            sw.playSound(null, pos, AetherSounds.UI_CLICK_BLIP, SoundCategory.BLOCKS, 0.65f, nextShow ? 1.35f : 0.9f);
            int wireCount = WireNetworkState.get(sw).countConnections(pos);
            int covered = be.getCachedCoveredDevices(sw).size();
            player.sendMessage(Text.literal("◈ UEG 无线供能桩 | 储能 "
                    + UegChargingDockBlockEntity.formatEnergy(be.energy.amount)
                    + " | 导线 " + wireCount + "/" + WireNetworkState.MAX_CONN_HUB
                    + " | 12m 无线供能 " + covered + " 台设备 | 全息场 [" + (nextShow ? "常显" : "自动") + "]")
                    .formatted(Formatting.AQUA), true);
        }
        return ActionResult.success(world.isClient());
    }

    @Override
    protected void onStateReplaced(BlockState state, World world, BlockPos pos, BlockState newState, boolean moved) {
        if (!state.isOf(newState.getBlock()) && world instanceof ServerWorld sw) {
            WireNetworkState.removeAllFor(sw, pos);
        }
        super.onStateReplaced(state, world, pos, newState, moved);
    }
}
