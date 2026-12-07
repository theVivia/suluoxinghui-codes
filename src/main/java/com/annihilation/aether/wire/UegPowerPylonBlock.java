package com.annihilation.aether.wire;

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
import net.minecraft.item.Item;
import net.minecraft.item.ItemStack;
import net.minecraft.item.tooltip.TooltipType;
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

import java.util.List;

/**
 * UEG 输电中继塔（终末地风格工业中继器 + 供电桩）：
 * - 顶部绝缘子支持最多 8 条 32m 实体架空超导导线拉线接力；
 * - 通电后自动形成半径 8 格无线供电覆盖场，直接向范围内所有机器与充能底座供电；
 * - 空手右键切换 8m 全息覆盖范围显化并查看实时电网遥测。
 */
public class UegPowerPylonBlock extends BlockWithEntity {

    public static final MapCodec<UegPowerPylonBlock> CODEC = createCodec(UegPowerPylonBlock::new);
    public static final BooleanProperty POWERED = BooleanProperty.of("powered");
    public static final BooleanProperty SHOW_RANGE = BooleanProperty.of("show_range");

    private static final VoxelShape SHAPE = VoxelShapes.union(
            Block.createCuboidShape(2.0, 0.0, 2.0, 14.0, 4.0, 14.0),
            Block.createCuboidShape(5.0, 4.0, 5.0, 11.0, 20.0, 11.0),
            Block.createCuboidShape(2.0, 18.0, 6.0, 14.0, 23.0, 10.0)
    );

    public UegPowerPylonBlock(Settings settings) {
        super(settings.luminance(s -> s.get(POWERED) ? 11 : 3).nonOpaque());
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
        return new UegPowerPylonBlockEntity(pos, state);
    }

    @Override
    public @Nullable <T extends BlockEntity> BlockEntityTicker<T> getTicker(World world, BlockState state, BlockEntityType<T> type) {
        return world.isClient() ? null
                : validateTicker(type, AetherBlocks.UEG_POWER_PYLON_BLOCK_ENTITY, UegPowerPylonBlockEntity::serverTick);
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

    @Override
    protected ActionResult onUse(BlockState state, World world, BlockPos pos, PlayerEntity player, BlockHitResult hit) {
        if (!world.isClient() && world instanceof ServerWorld sw
                && world.getBlockEntity(pos) instanceof UegPowerPylonBlockEntity be) {
            boolean nextShow = !state.get(SHOW_RANGE);
            sw.setBlockState(pos, state.with(SHOW_RANGE, nextShow), Block.NOTIFY_ALL);
            sw.playSound(null, pos, AetherSounds.UI_CLICK_BLIP, SoundCategory.BLOCKS, 0.65f, nextShow ? 1.3f : 0.9f);
            int wireCount = WireNetworkState.get(sw).countConnections(pos);
            int covered = be.getCachedCoveredDevices(sw).size();
            player.sendMessage(Text.literal("⚡ UEG 输电中继塔 | 储电 "
                    + com.annihilation.aether.block.UegChargingDockBlockEntity.formatEnergy(be.energy.amount)
                    + " | 连线 " + wireCount + "/" + WireNetworkState.MAX_CONN_PYLON
                    + " | 8m 无线覆盖 " + covered + " 台设备 | 全息范围 [" + (nextShow ? "常显" : "自动") + "]")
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

    @Override
    public void appendTooltip(ItemStack stack, Item.TooltipContext context, List<Text> tooltip, TooltipType options) {
        // 统一由 AetherTooltipRegistry 读取 tooltip.annihilation.ueg_power_pylon，避免重复说明
    }
}
