package com.annihilation.aether.world;

import com.annihilation.aether.core.BiomeAbundanceEngine;
import com.annihilation.aether.core.ElementType;
import com.annihilation.aether.registry.AetherBlocks;
import com.annihilation.aether.registry.AetherItems;
import com.annihilation.registry.ModItems;
import com.mojang.serialization.Codec;
import net.minecraft.block.Block;
import net.minecraft.block.BlockState;
import net.minecraft.block.Blocks;
import net.minecraft.block.ChestBlock;
import net.minecraft.block.entity.ChestBlockEntity;
import net.minecraft.item.ItemStack;
import net.minecraft.util.math.BlockPos;
import net.minecraft.util.math.Direction;
import net.minecraft.util.math.random.Random;
import net.minecraft.world.Heightmap;
import net.minecraft.world.StructureWorldAccess;
import net.minecraft.world.gen.feature.DefaultFeatureConfig;
import net.minecraft.world.gen.feature.Feature;
import net.minecraft.world.gen.feature.util.FeatureContext;

/**
 * 上古地球联邦（UEG）做旧混凝土科研分院与 11 元素分研遗迹结构生成器：
 * - 根据所在群系、温度与海拔自动匹配主导本征元素（如雪原->冰、火山/荒地/沙漠->火/地、深海/河岸->水、森林/丛林->木、山地高空->风/光/空）；
 * - 建筑采用做旧深板岩砖、铁栏杆、海晶灯与裂纹石砖，中心安置对应元素的 `sanctum_core_<el>`（既是 85% EP 特富集节点，又可右键唤醒防卫构装体小 Boss）；
 * - 科研物资箱内包含《UEG 纪元黑匣子日志芯片》、合成沸石滤芯、气瓶与相位引擎残片！
 */
public class AetherSanctumFeature extends Feature<DefaultFeatureConfig> {

    public AetherSanctumFeature(Codec<DefaultFeatureConfig> configCodec) {
        super(configCodec);
    }

    @Override
    public boolean generate(FeatureContext<DefaultFeatureConfig> context) {
        StructureWorldAccess world = context.getWorld();
        Random random = context.getRandom();
        BlockPos origin = context.getOrigin();

        int topY = world.getTopY(Heightmap.Type.WORLD_SURFACE_WG, origin.getX(), origin.getZ());
        if (topY < world.getBottomY() + 12 || topY > world.getTopY() - 16) {
            return false;
        }
        BlockPos groundPos = new BlockPos(origin.getX(), topY - 1, origin.getZ());
        BlockState ground = world.getBlockState(groundPos);
        if (!ground.isSolidBlock(world, groundPos) || !world.getFluidState(groundPos.up()).isEmpty()) {
            return false;
        }

        // 依据群系温度与高度选择最契合的遗迹元素分院
        ElementType sanctumEl = selectBiomeSanctumElement(world, groundPos, random);

        // 9×9 做旧联邦混凝土科研基座与四角断壁残垣
        Block floorBlock = Blocks.POLISHED_DEEPSLATE;
        Block wallBlock = Blocks.DEEPSLATE_TILES;
        Block crackedWall = Blocks.CRACKED_DEEPSLATE_TILES;
        Block accentBlock = getElementAccentBlock(sanctumEl);

        for (int dx = -4; dx <= 4; dx++) {
            for (int dz = -4; dz <= 4; dz++) {
                // 地基向下填充防悬空
                for (int dy = -3; dy <= 0; dy++) {
                    BlockPos p = groundPos.add(dx, dy, dz);
                    if (dy == 0) {
                        boolean ring = Math.abs(dx) == 2 || Math.abs(dz) == 2;
                        world.setBlockState(p, ring ? accentBlock.getDefaultState() : floorBlock.getDefaultState(), Block.NOTIFY_LISTENERS);
                    } else if (!world.getBlockState(p).isSolidBlock(world, p)) {
                        world.setBlockState(p, Blocks.COBBLED_DEEPSLATE.getDefaultState(), Block.NOTIFY_LISTENERS);
                    }
                }
                // 清空上方室内空间
                for (int dy = 1; dy <= 5; dy++) {
                    world.setBlockState(groundPos.add(dx, dy, dz), Blocks.AIR.getDefaultState(), Block.NOTIFY_LISTENERS);
                }
            }
        }

        // 四角科研防爆柱与破败观测窗
        int[][] corners = {{-4, -4}, {-4, 4}, {4, -4}, {4, 4}};
        for (int[] c : corners) {
            int pillarH = 3 + random.nextInt(3);
            for (int dy = 1; dy <= pillarH; dy++) {
                Block b = random.nextFloat() < 0.35f ? crackedWall : wallBlock;
                world.setBlockState(groundPos.add(c[0], dy, c[1]), b.getDefaultState(), Block.NOTIFY_LISTENERS);
            }
            world.setBlockState(groundPos.add(c[0], pillarH + 1, c[1]), Blocks.SEA_LANTERN.getDefaultState(), Block.NOTIFY_LISTENERS);
        }

        // 残破外围矮墙与铁栅栏
        for (int i = -3; i <= 3; i++) {
            if (Math.abs(i) >= 2) {
                placeRuinWall(world, groundPos.add(i, 1, -4), wallBlock, crackedWall, random);
                placeRuinWall(world, groundPos.add(i, 1, 4), wallBlock, crackedWall, random);
                placeRuinWall(world, groundPos.add(-4, 1, i), wallBlock, crackedWall, random);
                placeRuinWall(world, groundPos.add(4, 1, i), wallBlock, crackedWall, random);
            }
        }

        // 中心安放《上古元素分研谐振锚点》
        Block coreBlock = AetherBlocks.SANCTUM_CORES.get(sanctumEl);
        BlockPos corePos = groundPos.up(1);
        world.setBlockState(corePos, coreBlock.getDefaultState(), Block.NOTIFY_LISTENERS);

        // 科研黑匣子补给箱
        BlockPos chestPos = groundPos.add(2, 1, 0);
        world.setBlockState(chestPos, Blocks.CHEST.getDefaultState().with(ChestBlock.FACING, Direction.WEST), Block.NOTIFY_LISTENERS);
        if (world.getBlockEntity(chestPos) instanceof ChestBlockEntity chest) {
            int chipIdx = (sanctumEl.ordinal() % 4) + 1;
            chest.setStack(0, new ItemStack(AetherItems.loreChip(chipIdx), 1));
            chest.setStack(4, new ItemStack(AetherItems.ZEOLITE_SIEVE_EMPTY, 6 + random.nextInt(6)));
            chest.setStack(12, new ItemStack(AetherItems.EMPTY_GAS_CELL, 4 + random.nextInt(5)));
            chest.setStack(13, new ItemStack(AetherItems.crude(sanctumEl), 4 + random.nextInt(4)));
            chest.setStack(14, new ItemStack(ModItems.FLUORITE_DUST, 4 + random.nextInt(5)));
            if (random.nextFloat() < 0.65f) {
                chest.setStack(22, new ItemStack(AetherItems.PHASE_ENGINE_SCRAP, 1 + random.nextInt(2)));
            }
        }

        return true;
    }

    private static void placeRuinWall(StructureWorldAccess world, BlockPos pos, Block solid, Block cracked, Random random) {
        world.setBlockState(pos, (random.nextBoolean() ? solid : cracked).getDefaultState(), Block.NOTIFY_LISTENERS);
        if (random.nextFloat() < 0.55f) {
            world.setBlockState(pos.up(), Blocks.IRON_BARS.getDefaultState(), Block.NOTIFY_LISTENERS);
        }
    }

    private static ElementType selectBiomeSanctumElement(StructureWorldAccess world, BlockPos pos, Random random) {
        float temp = world.getBiome(pos).value().getTemperature();
        if (random.nextFloat() < 0.14f) {
            // 14% 概率刷出高阶法则三相（生 / 凋 / 空）隐秘分院
            ElementType[] high = {ElementType.BIRTHO, ElementType.DEATHO, ElementType.VOIDO};
            return high[random.nextInt(high.length)];
        }
        if (pos.getY() >= 115) {
            return random.nextBoolean() ? ElementType.OPTICO : ElementType.ANEMO;
        }
        if (temp <= 0.25f) {
            return ElementType.CRYO;
        }
        if (temp >= 1.35f) {
            return random.nextBoolean() ? ElementType.PYRO : ElementType.GEO;
        }
        ElementType[] mid = {
                ElementType.HYDRO, ElementType.ELECTRO, ElementType.DENDRO,
                ElementType.GEO, ElementType.ANEMO, ElementType.OPTICO, ElementType.PYRO
        };
        return mid[random.nextInt(mid.length)];
    }

    private static Block getElementAccentBlock(ElementType el) {
        return switch (el) {
            case PYRO -> Blocks.MAGMA_BLOCK;
            case CRYO -> Blocks.BLUE_ICE;
            case HYDRO -> Blocks.PRISMARINE_BRICKS;
            case ELECTRO -> Blocks.COPPER_BULB;
            case ANEMO -> Blocks.OXIDIZED_CUT_COPPER;
            case GEO -> Blocks.GILDED_BLACKSTONE;
            case DENDRO -> Blocks.MOSSY_STONE_BRICKS;
            case OPTICO -> Blocks.SEA_LANTERN;
            case BIRTHO -> Blocks.EMERALD_BLOCK;
            case DEATHO -> Blocks.SCULK_CATALYST;
            case VOIDO -> Blocks.CRYING_OBSIDIAN;
        };
    }
}
