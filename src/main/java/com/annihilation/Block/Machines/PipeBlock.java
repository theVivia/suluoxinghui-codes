package com.annihilation.Block.Machines;

import com.annihilation.Block.Machines.Entity.PipeBlockEntity;
import com.annihilation.aether.registry.AetherSounds;
import com.annihilation.aether.wire.WireInteractions;
import com.annihilation.registry.ModBlockEntities;
import com.mojang.serialization.MapCodec;
import net.fabricmc.fabric.api.transfer.v1.fluid.FluidStorage;
import net.minecraft.block.Block;
import net.minecraft.block.BlockRenderType;
import net.minecraft.block.BlockState;
import net.minecraft.block.BlockWithEntity;
import net.minecraft.block.ShapeContext;
import net.minecraft.block.entity.BlockEntity;
import net.minecraft.block.entity.BlockEntityTicker;
import net.minecraft.block.entity.BlockEntityType;
import net.minecraft.entity.player.PlayerEntity;
import net.minecraft.inventory.Inventory;
import net.minecraft.item.ItemPlacementContext;
import net.minecraft.item.ItemStack;
import net.minecraft.sound.SoundCategory;
import net.minecraft.state.StateManager;
import net.minecraft.state.property.BooleanProperty;
import net.minecraft.state.property.Properties;
import net.minecraft.text.Text;
import net.minecraft.util.ActionResult;
import net.minecraft.util.Formatting;
import net.minecraft.util.Hand;
import net.minecraft.util.ItemActionResult;
import net.minecraft.util.ItemScatterer;
import net.minecraft.util.hit.BlockHitResult;
import net.minecraft.util.math.BlockPos;
import net.minecraft.util.math.Direction;
import net.minecraft.util.shape.VoxelShape;
import net.minecraft.util.shape.VoxelShapes;
import net.minecraft.world.BlockView;
import net.minecraft.world.World;
import net.minecraft.world.WorldAccess;
import org.jetbrains.annotations.Nullable;
import team.reborn.energy.api.EnergyStorage;

/**
 * 工业级 6 向自动连接细管方块：
 * - 支持与同类管道、物品容器、流体储罐、电力机器自动伸出细管连接臂；
 * - 精准动态 VoxelShape 碰撞箱（6×6×6 管芯 + 各向连接臂）；
 * - 空手潜行右键任意面可循环切换端口模式：[自动传输] -> [主动抽取] -> [断开连接]。
 */
public class PipeBlock extends BlockWithEntity {

    public static final BooleanProperty NORTH = Properties.NORTH;
    public static final BooleanProperty SOUTH = Properties.SOUTH;
    public static final BooleanProperty EAST = Properties.EAST;
    public static final BooleanProperty WEST = Properties.WEST;
    public static final BooleanProperty UP = Properties.UP;
    public static final BooleanProperty DOWN = Properties.DOWN;

    private static final VoxelShape CORE = Block.createCuboidShape(5, 5, 5, 11, 11, 11);
    private static final VoxelShape ARM_NORTH = Block.createCuboidShape(5, 5, 0, 11, 11, 5);
    private static final VoxelShape ARM_SOUTH = Block.createCuboidShape(5, 5, 11, 11, 11, 16);
    private static final VoxelShape ARM_WEST = Block.createCuboidShape(0, 5, 5, 5, 11, 11);
    private static final VoxelShape ARM_EAST = Block.createCuboidShape(11, 5, 5, 16, 11, 11);
    private static final VoxelShape ARM_DOWN = Block.createCuboidShape(5, 0, 5, 11, 5, 11);
    private static final VoxelShape ARM_UP = Block.createCuboidShape(5, 11, 5, 11, 16, 11);

    private final PipeType type;
    private final int tier;

    public PipeBlock(Settings settings, PipeType type, int tier) {
        super(settings.nonOpaque());
        this.type = type;
        this.tier = tier;
        setDefaultState(getStateManager().getDefaultState()
                .with(NORTH, false).with(SOUTH, false)
                .with(EAST, false).with(WEST, false)
                .with(UP, false).with(DOWN, false));
    }

    public PipeType type() {
        return type;
    }

    public int tier() {
        return tier;
    }

    public static BooleanProperty propertyFor(Direction dir) {
        return switch (dir) {
            case NORTH -> NORTH;
            case SOUTH -> SOUTH;
            case EAST -> EAST;
            case WEST -> WEST;
            case UP -> UP;
            case DOWN -> DOWN;
        };
    }

    @Override
    protected void appendProperties(StateManager.Builder<Block, BlockState> builder) {
        builder.add(NORTH, SOUTH, EAST, WEST, UP, DOWN);
    }

    @Override
    protected MapCodec<? extends BlockWithEntity> getCodec() {
        return MapCodec.unit(this);
    }

    @Override
    protected BlockRenderType getRenderType(BlockState state) {
        return BlockRenderType.MODEL;
    }

    @Override
    protected VoxelShape getOutlineShape(BlockState state, BlockView world, BlockPos pos, ShapeContext context) {
        VoxelShape shape = CORE;
        if (state.get(NORTH)) shape = VoxelShapes.union(shape, ARM_NORTH);
        if (state.get(SOUTH)) shape = VoxelShapes.union(shape, ARM_SOUTH);
        if (state.get(WEST)) shape = VoxelShapes.union(shape, ARM_WEST);
        if (state.get(EAST)) shape = VoxelShapes.union(shape, ARM_EAST);
        if (state.get(DOWN)) shape = VoxelShapes.union(shape, ARM_DOWN);
        if (state.get(UP)) shape = VoxelShapes.union(shape, ARM_UP);
        return shape;
    }

    @Nullable
    @Override
    public BlockState getPlacementState(ItemPlacementContext ctx) {
        World world = ctx.getWorld();
        BlockPos pos = ctx.getBlockPos();
        return computeConnections(getDefaultState(), world, pos, null);
    }

    @Override
    protected BlockState getStateForNeighborUpdate(BlockState state, Direction direction, BlockState neighborState,
                                                   WorldAccess world, BlockPos pos, BlockPos neighborPos) {
        if (world instanceof World w) {
            PipeBlockEntity be = w.getBlockEntity(pos) instanceof PipeBlockEntity pbe ? pbe : null;
            boolean conn = canConnectTo(w, pos, direction, be);
            return state.with(propertyFor(direction), conn);
        }
        return state;
    }

    public BlockState computeConnections(BlockState base, World world, BlockPos pos, @Nullable PipeBlockEntity selfBe) {
        BlockState s = base;
        for (Direction dir : Direction.values()) {
            s = s.with(propertyFor(dir), canConnectTo(world, pos, dir, selfBe));
        }
        return s;
    }

    public boolean canConnectTo(World world, BlockPos pos, Direction dir, @Nullable PipeBlockEntity selfBe) {
        if (selfBe != null && selfBe.getFaceMode(dir) == PipeBlockEntity.MODE_DISABLED) {
            return false;
        }
        BlockPos np = pos.offset(dir);
        BlockState ns = world.getBlockState(np);
        if (ns.getBlock() instanceof PipeBlock other) {
            if (!this.type.compatibleWith(other.type())) {
                return false;
            }
            if (world.getBlockEntity(np) instanceof PipeBlockEntity obe
                    && obe.getFaceMode(dir.getOpposite()) == PipeBlockEntity.MODE_DISABLED) {
                return false;
            }
            return true;
        }
        BlockEntity nbe = world.getBlockEntity(np);
        if (type.transfersItems() && nbe instanceof Inventory) {
            return true;
        }
        if (type.transfersFluids() && FluidStorage.SIDED.find(world, np, dir.getOpposite()) != null) {
            return true;
        }
        if (type.transfersEnergy() && EnergyStorage.SIDED.find(world, np, dir.getOpposite()) != null) {
            return true;
        }
        return false;
    }

    @Override
    protected ItemActionResult onUseWithItem(ItemStack stack, BlockState state, World world, BlockPos pos,
                                             PlayerEntity player, Hand hand, BlockHitResult hit) {
        if (WireInteractions.isOmniWrench(stack)) {
            return WireInteractions.handleUseOnNode(stack, world, pos, player, hand, hit.getSide());
        }
        return ItemActionResult.PASS_TO_DEFAULT_BLOCK_INTERACTION;
    }

    @Override
    protected ActionResult onUse(BlockState state, World world, BlockPos pos, PlayerEntity player, BlockHitResult hit) {
        if (player.getMainHandStack().isEmpty()) {
            if (!world.isClient() && world.getBlockEntity(pos) instanceof PipeBlockEntity be) {
                if (player.isSneaking()) {
                    Direction face = hit.getSide();
                    int nextMode = be.cycleFaceMode(face);
                    BlockState updated = computeConnections(state, world, pos, be);
                    world.setBlockState(pos, updated, Block.NOTIFY_ALL);
                    world.updateNeighbors(pos, this);
                    world.playSound(null, pos, AetherSounds.UI_CLICK_BLIP, SoundCategory.BLOCKS, 0.7f, 1.15f);
                    String modeZh = switch (nextMode) {
                        case PipeBlockEntity.MODE_EXTRACT -> "主动抽取 (EXTRACT)";
                        case PipeBlockEntity.MODE_DISABLED -> "断开连接 (DISABLED)";
                        default -> "自动收发 (AUTO)";
                    };
                    player.sendMessage(Text.literal("⚙ 管道端口 [" + face.asString().toUpperCase() + "] → " + modeZh)
                            .formatted(nextMode == PipeBlockEntity.MODE_DISABLED ? Formatting.RED
                                    : (nextMode == PipeBlockEntity.MODE_EXTRACT ? Formatting.GOLD : Formatting.AQUA)), true);
                } else {
                    be.sendTelemetry(player, world, pos);
                }
            }
            return ActionResult.SUCCESS;
        }
        return ActionResult.PASS;
    }

    @Override
    protected void onStateReplaced(BlockState state, World world, BlockPos pos, BlockState newState, boolean moved) {
        if (!state.isOf(newState.getBlock())) {
            if (world.getBlockEntity(pos) instanceof PipeBlockEntity be) {
                ItemScatterer.spawn(world, pos, be);
            }
        }
        super.onStateReplaced(state, world, pos, newState, moved);
    }

    @Nullable
    @Override
    public BlockEntity createBlockEntity(BlockPos pos, BlockState state) {
        return new PipeBlockEntity(pos, state);
    }

    @Nullable
    @Override
    public <T extends BlockEntity> BlockEntityTicker<T> getTicker(World world, BlockState state, BlockEntityType<T> type) {
        return validateTicker(type, ModBlockEntities.PIPE_BLOCK_ENTITY,
                (world1, pos, state1, blockEntity) -> blockEntity.tick(world1, pos));
    }
}
