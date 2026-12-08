package com.annihilation.aether.block;

import com.annihilation.aether.registry.AetherBlocks;
import com.annihilation.aether.registry.AetherItems;
import com.annihilation.aether.registry.AetherSounds;
import com.annihilation.aether.world.AetherDimensions;
import com.annihilation.aether.world.MonumentBuildQueue;
import com.annihilation.aether.world.UniqueMonumentsState;
import com.annihilation.registry.ModBlocks;
import com.annihilation.registry.ModItems;
import net.minecraft.block.Block;
import net.minecraft.block.BlockState;
import net.minecraft.block.Blocks;
import net.minecraft.entity.player.PlayerEntity;
import net.minecraft.item.Item;
import net.minecraft.item.ItemStack;
import net.minecraft.item.Items;
import net.minecraft.item.tooltip.TooltipType;
import net.minecraft.particle.ParticleTypes;
import net.minecraft.server.network.ServerPlayerEntity;
import net.minecraft.server.world.ServerWorld;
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

import java.util.ArrayList;
import java.util.List;

/**
 * 【UEG 遗迹重构信标 (Monument Restoration Beacon)】—— 唯一巨构遗迹灾后应急重构系统：
 * 专为应对核电站爆炸 / 湮灭反应腔失控等极端事故导致全档唯一巨构被摧毁的死档风险而设！
 * 严苛恢复条件（绝不允许白嫖刷宝）：
 * 1) 必须将信标放置在该唯一遗迹原本所在维度与原坐标半径 180 格以内；
 * 2) 背包内必须携齐对应维度的苛刻跨维补足物料（核废土矿产/以太晶块/高阶合金块/相位残片，终局圣殿更需湮灭奇点+4磁环+4稳定器）；
 * 3) 校验通过后一次性消耗物料与信标，流式重构完整巨构建筑与核心 Boss 锚点（恢复模式绝不重复生成文物宝箱，彻底防刷宝）。
 */
public class MonumentRestorationBeaconBlock extends Block {

    private record Cost(Item item, int count) {
    }

    public MonumentRestorationBeaconBlock(Settings settings) {
        super(settings.luminance(s -> 14));
    }

    @Override
    protected ItemActionResult onUseWithItem(ItemStack stack, BlockState state, World world, BlockPos pos,
                                             PlayerEntity player, Hand hand, BlockHitResult hit) {
        if (hand != Hand.MAIN_HAND) {
            return ItemActionResult.CONSUME;
        }
        return ItemActionResult.PASS_TO_DEFAULT_BLOCK_INTERACTION;
    }

    @Override
    protected ActionResult onUse(BlockState state, World world, BlockPos pos, PlayerEntity player, BlockHitResult hit) {
        if (world.isClient() || !(world instanceof ServerWorld sw) || !(player instanceof ServerPlayerEntity sp)) {
            return ActionResult.SUCCESS;
        }
        if (MonumentBuildQueue.hasPendingTasks()) {
            sp.sendMessage(Text.literal("◈ 当前已有巨构正在空间投影建造中，请稍候片刻再启动重构。").formatted(Formatting.YELLOW), false);
            return ActionResult.CONSUME;
        }
        UniqueMonumentsState monState = UniqueMonumentsState.get(sw.getServer());
        UniqueMonumentsState.MonumentRecord nearest = monState.findNearestInDimension(sw, pos, 180.0);
        if (nearest == null) {
            sp.sendMessage(Text.literal("⚠ 周围 180 格内未探测到本维度的唯一遗迹原始锚点！请打开随身终端 [星图] 确认原坐标后携带信标前往。")
                    .formatted(Formatting.RED), false);
            return ActionResult.CONSUME;
        }

        List<Cost> costs = restorationCostsFor(nearest);
        if (!sp.isCreative()) {
            List<String> missing = new ArrayList<>();
            for (Cost c : costs) {
                int have = countItem(sp, c.item);
                if (have < c.count) {
                    missing.add(c.item.getName().getString() + " (" + have + "/" + c.count + ")");
                }
            }
            if (!missing.isEmpty()) {
                sp.sendMessage(Text.literal("⚠ 重构【" + nearest.nameZh + "】所需跨维补足物料不足：")
                        .formatted(Formatting.RED, Formatting.BOLD), false);
                sp.sendMessage(Text.literal("  缺少：" + String.join("、", missing))
                        .formatted(Formatting.GOLD), false);
                sp.sendMessage(Text.literal("  提示：请前往核废土旧世与能量界·以太彼岸采集高阶矿产与残片补齐。")
                        .formatted(Formatting.GRAY), false);
                return ActionResult.CONSUME;
            }
            for (Cost c : costs) {
                consumeItem(sp, c.item, c.count);
            }
        }

        // 消耗信标方块本身并触发全尺寸流式重构（isRestoration = true，不重复刷宝箱）
        sw.setBlockState(pos, Blocks.AIR.getDefaultState(), Block.NOTIFY_LISTENERS);
        monState.restoreMonument(sw, nearest.id);
        sw.playSound(null, pos, AetherSounds.AETHER_PULSE, SoundCategory.BLOCKS, 2.5f, 0.8f);
        sw.playSound(null, pos, SoundEvents.ENTITY_WARDEN_SONIC_BOOM, SoundCategory.BLOCKS, 1.8f, 1.15f);
        sw.spawnParticles(ParticleTypes.REVERSE_PORTAL, pos.getX() + 0.5, pos.getY() + 1.0, pos.getZ() + 0.5,
                120, 2.5, 2.5, 2.5, 0.25);
        sp.sendMessage(Text.literal("★ 跨维物料校验通过！正在空间重构唯一巨构：【" + nearest.nameZh + "】（不重复生成文物箱）")
                .formatted(Formatting.AQUA, Formatting.BOLD), false);
        return ActionResult.CONSUME;
    }

    private static List<Cost> restorationCostsFor(UniqueMonumentsState.MonumentRecord rec) {
        if (rec.elementOrd < 0) {
            // 249×245 双界沙漏总控星港圣殿：最高规格跨维奇点重构清单
            return List.of(
                    new Cost(ModItems.ANNIHILATION_SINGULARITY, 1),
                    new Cost(AetherBlocks.AETHER_CRYSTAL_BLOCK.asItem(), 16),
                    new Cost(ModBlocks.VOIDREACH_ALLOY_BLOCK.asItem(), 4),
                    new Cost(AetherBlocks.MAGNETIC_CONFINEMENT_RING.asItem(), 4),
                    new Cost(AetherBlocks.SINGULARITY_STABILIZER.asItem(), 4)
            );
        }
        if (rec.dimensionId.equals(AetherDimensions.AETHER_REALM.getValue().toString())) {
            return List.of(
                    new Cost(AetherBlocks.AETHER_CRYSTAL_BLOCK.asItem(), 8),
                    new Cost(ModBlocks.VOIDREACH_ALLOY_BLOCK.asItem(), 4),
                    new Cost(AetherItems.PHASE_ENGINE_SCRAP, 8)
            );
        }
        if (rec.dimensionId.equals(AetherDimensions.WASTELAND_REMNANT.getValue().toString())) {
            return List.of(
                    new Cost(ModItems.URANIUM_DUST, 16),
                    new Cost(ModItems.TUNGSTEN_INGOT, 8),
                    new Cost(ModBlocks.STARHEART_ALLOY_BLOCK.asItem(), 4),
                    new Cost(AetherItems.PHASE_ENGINE_SCRAP, 4)
            );
        }
        // 主世界 7 座超级分研院：需融合主世界建材 + 异界以太锭/残片
        return List.of(
                new Cost(Items.DEEPSLATE_BRICKS, 16),
                new Cost(ModBlocks.DUSKSHADE_ALLOY_BLOCK.asItem(), 4),
                new Cost(AetherItems.AETHER_INGOT, 4),
                new Cost(AetherItems.PHASE_ENGINE_SCRAP, 4)
        );
    }

    private static int countItem(ServerPlayerEntity player, Item item) {
        int total = 0;
        var inv = player.getInventory();
        for (int i = 0; i < inv.size(); i++) {
            ItemStack st = inv.getStack(i);
            if (st.isOf(item)) total += st.getCount();
        }
        return total;
    }

    private static void consumeItem(ServerPlayerEntity player, Item item, int count) {
        int left = count;
        var inv = player.getInventory();
        for (int i = 0; i < inv.size() && left > 0; i++) {
            ItemStack st = inv.getStack(i);
            if (st.isOf(item)) {
                int take = Math.min(left, st.getCount());
                st.decrement(take);
                left -= take;
            }
        }
    }

    @Override
    public void appendTooltip(ItemStack stack, Item.TooltipContext context, List<Text> tooltip, TooltipType options) {
        tooltip.add(Text.literal("防坏档应急重构 · 放于被毁唯一遗迹原坐标 180 格内右键").formatted(Formatting.AQUA));
        tooltip.add(Text.literal("需携齐对应维度高阶补足物料（恢复建筑与核心，不重复刷宝箱）").formatted(Formatting.GOLD));
    }
}
