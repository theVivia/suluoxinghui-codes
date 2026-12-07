package com.annihilation.aether.block;

import net.minecraft.block.Block;
import net.minecraft.block.BlockState;
import net.minecraft.block.PillarBlock;
import net.minecraft.block.ShapeContext;
import net.minecraft.block.SlabBlock;
import net.minecraft.block.StairsBlock;
import net.minecraft.block.TransparentBlock;
import net.minecraft.block.WallBlock;
import net.minecraft.item.Item;
import net.minecraft.item.ItemPlacementContext;
import net.minecraft.item.ItemStack;
import net.minecraft.item.tooltip.TooltipType;
import net.minecraft.state.StateManager;
import net.minecraft.state.property.DirectionProperty;
import net.minecraft.state.property.Properties;
import net.minecraft.text.Text;
import net.minecraft.util.BlockMirror;
import net.minecraft.util.BlockRotation;
import net.minecraft.util.Formatting;
import net.minecraft.util.math.BlockPos;
import net.minecraft.util.math.Direction;
import net.minecraft.util.shape.VoxelShape;
import net.minecraft.world.BlockView;
import org.jetbrains.annotations.Nullable;

import java.util.List;

/**
 * UEG 科幻建筑与 3D 定制内饰方块基类集合（96 种，v5.7）：
 * FullBlock / PillarDecorBlock / GlassDecorBlock / CatwalkSlabBlock /
 * DirectionalModelBlock / UegStairsBlock / UegSlabBlock / UegWallBlock。
 */
public final class UegDecorBlock {

    private UegDecorBlock() {
    }

    private static void addTip(List<Text> tooltip, String subtitle) {
        if (subtitle != null && !subtitle.isEmpty()) {
            tooltip.add(Text.literal(subtitle).formatted(Formatting.AQUA));
        }
    }

    public static class FullBlock extends Block {
        private final String tip;

        public FullBlock(String tip, Settings settings) {
            super(settings);
            this.tip = tip;
        }

        @Override
        public void appendTooltip(ItemStack stack, Item.TooltipContext context, List<Text> tooltip, TooltipType options) {
            addTip(tooltip, tip);
        }
    }

    public static class PillarDecorBlock extends PillarBlock {
        private final String tip;

        public PillarDecorBlock(String tip, Settings settings) {
            super(settings);
            this.tip = tip;
        }

        @Override
        public void appendTooltip(ItemStack stack, Item.TooltipContext context, List<Text> tooltip, TooltipType options) {
            addTip(tooltip, tip);
        }
    }

    public static class GlassDecorBlock extends TransparentBlock {
        private final String tip;

        public GlassDecorBlock(String tip, Settings settings) {
            super(settings);
            this.tip = tip;
        }

        @Override
        public void appendTooltip(ItemStack stack, Item.TooltipContext context, List<Text> tooltip, TooltipType options) {
            addTip(tooltip, tip);
        }
    }

    public static class UegStairsBlock extends StairsBlock {
        private final String tip;

        public UegStairsBlock(String tip, BlockState baseState, Settings settings) {
            super(baseState, settings);
            this.tip = tip;
        }

        @Override
        public void appendTooltip(ItemStack stack, Item.TooltipContext context, List<Text> tooltip, TooltipType options) {
            addTip(tooltip, tip);
        }
    }

    public static class UegSlabBlock extends SlabBlock {
        private final String tip;

        public UegSlabBlock(String tip, Settings settings) {
            super(settings);
            this.tip = tip;
        }

        @Override
        public void appendTooltip(ItemStack stack, Item.TooltipContext context, List<Text> tooltip, TooltipType options) {
            addTip(tooltip, tip);
        }
    }

    public static class UegWallBlock extends WallBlock {
        private final String tip;

        public UegWallBlock(String tip, Settings settings) {
            super(settings);
            this.tip = tip;
        }

        @Override
        public void appendTooltip(ItemStack stack, Item.TooltipContext context, List<Text> tooltip, TooltipType options) {
            addTip(tooltip, tip);
        }
    }

    public static class CatwalkSlabBlock extends Block {
        private static final VoxelShape SHAPE = Block.createCuboidShape(0, 12, 0, 16, 16, 16);
        private final String tip;

        public CatwalkSlabBlock(String tip, Settings settings) {
            super(settings);
            this.tip = tip;
        }

        @Override
        protected VoxelShape getOutlineShape(BlockState state, BlockView world, BlockPos pos, ShapeContext context) {
            return SHAPE;
        }

        @Override
        public void appendTooltip(ItemStack stack, Item.TooltipContext context, List<Text> tooltip, TooltipType options) {
            addTip(tooltip, tip);
        }
    }

    public static class DirectionalModelBlock extends Block {
        public static final DirectionProperty FACING = Properties.HORIZONTAL_FACING;
        private final String tip;
        private final VoxelShape northShape;
        private final VoxelShape eastShape;
        private final VoxelShape southShape;
        private final VoxelShape westShape;

        public DirectionalModelBlock(String tip, double minX, double minY, double minZ,
                                     double maxX, double maxY, double maxZ, Settings settings) {
            super(settings);
            this.tip = tip;
            this.northShape = Block.createCuboidShape(minX, minY, minZ, maxX, maxY, maxZ);
            this.eastShape = Block.createCuboidShape(16.0 - maxZ, minY, minX, 16.0 - minZ, maxY, maxX);
            this.southShape = Block.createCuboidShape(16.0 - maxX, minY, 16.0 - maxZ, 16.0 - minX, maxY, 16.0 - minZ);
            this.westShape = Block.createCuboidShape(minZ, minY, 16.0 - maxX, maxZ, maxY, 16.0 - minX);
            setDefaultState(getStateManager().getDefaultState().with(FACING, Direction.NORTH));
        }

        @Override
        protected void appendProperties(StateManager.Builder<Block, BlockState> builder) {
            builder.add(FACING);
        }

        @Override
        public @Nullable BlockState getPlacementState(ItemPlacementContext ctx) {
            return getDefaultState().with(FACING, ctx.getHorizontalPlayerFacing().getOpposite());
        }

        @Override
        protected BlockState rotate(BlockState state, BlockRotation rotation) {
            return state.with(FACING, rotation.rotate(state.get(FACING)));
        }

        @Override
        protected BlockState mirror(BlockState state, BlockMirror mirror) {
            return state.rotate(mirror.getRotation(state.get(FACING)));
        }

        @Override
        protected VoxelShape getOutlineShape(BlockState state, BlockView world, BlockPos pos, ShapeContext context) {
            return switch (state.get(FACING)) {
                case EAST -> eastShape;
                case SOUTH -> southShape;
                case WEST -> westShape;
                default -> northShape;
            };
        }

        @Override
        public void appendTooltip(ItemStack stack, Item.TooltipContext context, List<Text> tooltip, TooltipType options) {
            addTip(tooltip, tip);
        }
    }
}
