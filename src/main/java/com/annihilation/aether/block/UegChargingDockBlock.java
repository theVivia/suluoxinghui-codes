package com.annihilation.aether.block;

import com.annihilation.aether.registry.AetherBlocks;
import com.annihilation.aether.weapon.AetherChargeHelper;
import com.annihilation.aether.weapon.EnergyRecoveryCoreItem;
import com.annihilation.aether.wire.WireInteractions;
import com.annihilation.aether.wire.WireNetworkState;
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
import net.minecraft.sound.SoundEvents;
import net.minecraft.state.StateManager;
import net.minecraft.state.property.BooleanProperty;
import net.minecraft.text.Text;
import net.minecraft.util.ActionResult;
import net.minecraft.util.Formatting;
import net.minecraft.util.Hand;
import net.minecraft.util.ItemActionResult;
import net.minecraft.util.ItemScatterer;
import net.minecraft.util.hit.BlockHitResult;
import net.minecraft.util.math.BlockPos;
import net.minecraft.util.shape.VoxelShape;
import net.minecraft.world.BlockView;
import net.minecraft.world.World;
import org.jetbrains.annotations.Nullable;

/**
 * UEG 通用能量充能底座：
 * - 六面接电（兼容全系发电机、核裂变能量口、托卡马克、湮灭核、无尽能源、能量管道）；
 * - 站立其上自动无线快充全身背包神兵与能量恢复核心；
 * - 手持可充能装备普通右键放入底座挂机高速充能，再右键一键取回。
 */
public class UegChargingDockBlock extends BlockWithEntity {

    public static final MapCodec<UegChargingDockBlock> CODEC = createCodec(UegChargingDockBlock::new);
    public static final BooleanProperty CHARGING = BooleanProperty.of("charging");
    private static final VoxelShape SHAPE = Block.createCuboidShape(1.0, 0.0, 1.0, 15.0, 6.0, 15.0);

    public UegChargingDockBlock(Settings settings) {
        super(settings.luminance(s -> s.get(CHARGING) ? 12 : 4).nonOpaque());
        setDefaultState(getStateManager().getDefaultState().with(CHARGING, false));
    }

    @Override
    protected MapCodec<? extends BlockWithEntity> getCodec() {
        return CODEC;
    }

    @Override
    protected void appendProperties(StateManager.Builder<Block, BlockState> builder) {
        builder.add(CHARGING);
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
        return new UegChargingDockBlockEntity(pos, state);
    }

    @Override
    public @Nullable <T extends BlockEntity> BlockEntityTicker<T> getTicker(World world, BlockState state, BlockEntityType<T> type) {
        return world.isClient() ? null : validateTicker(type, AetherBlocks.UEG_CHARGING_DOCK_BLOCK_ENTITY, UegChargingDockBlockEntity::serverTick);
    }

    @Override
    protected ItemActionResult onUseWithItem(ItemStack stack, BlockState state, World world, BlockPos pos,
                                             PlayerEntity player, Hand hand, BlockHitResult hit) {
        if (WireInteractions.isWireSpool(stack)) {
            return WireInteractions.handleUseOnNode(stack, world, pos, player, hand);
        }
        if (!(world.getBlockEntity(pos) instanceof UegChargingDockBlockEntity be)) {
            return ItemActionResult.PASS_TO_DEFAULT_BLOCK_INTERACTION;
        }
        // 潜行手持《能量恢复传输》：绑定本底座作为跨维无线抽电锚点
        if (player.isSneaking() && stack.getItem() instanceof EnergyRecoveryCoreItem core && core.supportsWirelessLink()) {
            if (!world.isClient()) {
                String dimId = world.getRegistryKey().getValue().toString();
                AetherChargeHelper.setBoundSource(stack, pos, dimId);
                world.playSound(null, pos, SoundEvents.BLOCK_END_PORTAL_FRAME_FILL, SoundCategory.PLAYERS, 1.0f, 1.4f);
                player.sendMessage(Text.literal("◈ 跨维以太无线链路已锚定至充能底座 [" + dimId + " @ " + pos.toShortString() + "]")
                        .formatted(Formatting.LIGHT_PURPLE, Formatting.BOLD), true);
            }
            return ItemActionResult.success(world.isClient());
        }
        // 手持可充能物品且底座空闲：放入底座挂机充能
        if (!stack.isEmpty() && be.getDockedStack().isEmpty() && UegChargingDockBlockEntity.isChargeable(stack)) {
            if (!world.isClient()) {
                ItemStack one = stack.split(1);
                be.setDockedStack(one);
                world.playSound(null, pos, SoundEvents.BLOCK_BEACON_ACTIVATE, SoundCategory.BLOCKS, 0.7f, 1.6f);
                player.sendMessage(Text.literal("⚡ 已置入充能底座：" + one.getName().getString()
                        + " " + UegChargingDockBlockEntity.formatChargeStatus(one))
                        .formatted(Formatting.AQUA), true);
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
        if (!(world.getBlockEntity(pos) instanceof UegChargingDockBlockEntity be)) {
            return ActionResult.PASS;
        }
        if (!world.isClient()) {
            ItemStack docked = be.getDockedStack();
            if (!docked.isEmpty()) {
                ItemStack out = be.removeDockedStack();
                String status = UegChargingDockBlockEntity.formatChargeStatus(out);
                if (!player.getInventory().insertStack(out)) {
                    player.dropItem(out, false);
                }
                world.playSound(null, pos, SoundEvents.ENTITY_ITEM_PICKUP, SoundCategory.BLOCKS, 0.7f, 1.2f);
                player.sendMessage(Text.literal("⚡ 已取回：" + out.getName().getString() + " " + status)
                        .formatted(Formatting.GREEN), true);
            } else {
                player.sendMessage(Text.literal("⚡ UEG 通用能量充能底座储能："
                        + UegChargingDockBlockEntity.formatEnergy(be.energy.amount) + " / "
                        + UegChargingDockBlockEntity.formatEnergy(UegChargingDockBlockEntity.CAPACITY_E)
                        + "（站上底座无线快充，或手持武器右键放入挂机充）")
                        .formatted(Formatting.AQUA), true);
            }
        }
        return ActionResult.success(world.isClient());
    }

    @Override
    protected void onStateReplaced(BlockState state, World world, BlockPos pos, BlockState newState, boolean moved) {
        if (!state.isOf(newState.getBlock())) {
            if (world.getBlockEntity(pos) instanceof UegChargingDockBlockEntity be && !be.getDockedStack().isEmpty()) {
                ItemScatterer.spawn(world, pos.getX() + 0.5, pos.getY() + 0.5, pos.getZ() + 0.5, be.removeDockedStack());
            }
            if (world instanceof ServerWorld sw) {
                WireNetworkState.removeAllFor(sw, pos);
            }
        }
        super.onStateReplaced(state, world, pos, newState, moved);
    }
}
