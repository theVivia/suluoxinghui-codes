package com.annihilation.aether.block;

import com.annihilation.aether.entity.AetherDevourerEntity;
import com.annihilation.aether.registry.AetherBlocks;
import com.annihilation.aether.registry.AetherEntities;
import com.annihilation.aether.registry.AetherItems;
import com.annihilation.aether.registry.AetherSounds;
import com.annihilation.registry.ModBlocks;
import com.annihilation.registry.ModItems;
import net.minecraft.block.Block;
import net.minecraft.block.BlockState;
import net.minecraft.entity.player.PlayerEntity;
import net.minecraft.item.Item;
import net.minecraft.item.ItemStack;
import net.minecraft.item.tooltip.TooltipType;
import net.minecraft.particle.ParticleTypes;
import net.minecraft.server.world.ServerWorld;
import net.minecraft.sound.SoundCategory;
import net.minecraft.text.Text;
import net.minecraft.util.ActionResult;
import net.minecraft.util.Formatting;
import net.minecraft.util.Hand;
import net.minecraft.util.ItemActionResult;
import net.minecraft.util.hit.BlockHitResult;
import net.minecraft.util.math.BlockPos;
import net.minecraft.world.World;

import java.util.List;

/**
 * E6 终局多方块召唤祭坛 —— 以太相位祭坛核心 (Aether Altar Core)：
 * 严苛召唤条件（需真正跨越 E5-E6 奇点产线）：
 * 1) 露天高空视野（核心上方无遮挡）；
 * 2) 核心正下方 3×3 底座：以太晶块 / 虚界合金块 / 湮灭合金块；
 * 3) 四角 (±2, 0, ±2) 放置 4 座磁约束环 + (±2, +1, ±2) 放置 4 座奇点稳定器；
 * 4) 仅接受终局【湮灭奇点】右键激活召唤巨构团本 Boss【以太吞噬者】。
 */
public class AetherAltarCoreBlock extends Block {

    public AetherAltarCoreBlock(Settings settings) {
        super(settings.luminance(s -> 15));
    }

    @Override
    protected ItemActionResult onUseWithItem(ItemStack stack, BlockState state, World world, BlockPos pos,
                                             PlayerEntity player, Hand hand, BlockHitResult hit) {
        if (!stack.isOf(ModItems.ANNIHILATION_SINGULARITY)) {
            if (!world.isClient()) {
                player.sendMessage(Text.literal("◈ 终局召唤仅接受【湮灭奇点】激活，且需完整露天 5×5 奇点祭坛")
                        .formatted(Formatting.LIGHT_PURPLE), true);
            }
            return ItemActionResult.PASS_TO_DEFAULT_BLOCK_INTERACTION;
        }
        if (world.isClient()) {
            return ItemActionResult.SUCCESS;
        }
        if (world instanceof ServerWorld sw) {
            String error = validateAltarStructure(sw, pos);
            if (error != null) {
                player.sendMessage(Text.literal("⚠ 祭坛校验未通过：" + error).formatted(Formatting.RED), false);
                return ItemActionResult.FAIL;
            }
            if (!player.isCreative()) {
                stack.decrement(1);
            }
            AetherDevourerEntity boss = AetherEntities.AETHER_DEVOURER.create(sw);
            if (boss != null) {
                boss.refreshPositionAndAngles(pos.getX() + 0.5, pos.getY() + 5.0, pos.getZ() + 0.5,
                        0.0f, 0.0f);
                sw.spawnEntity(boss);
                sw.playSound(null, pos, AetherSounds.AETHER_PULSE, SoundCategory.HOSTILE, 3.0f, 0.65f);
                sw.spawnParticles(ParticleTypes.SONIC_BOOM, pos.getX() + 0.5, pos.getY() + 3.5, pos.getZ() + 0.5,
                        5, 1.2, 1.2, 1.2, 0.0);
                sw.spawnParticles(ParticleTypes.REVERSE_PORTAL, pos.getX() + 0.5, pos.getY() + 3.5, pos.getZ() + 0.5,
                        160, 2.8, 2.8, 2.8, 0.28);
                player.sendMessage(Text.literal("★ 沙漏连接点撕裂 —— 终局巨构【以太吞噬者】已降临现实维度！")
                        .formatted(Formatting.LIGHT_PURPLE, Formatting.BOLD), false);
            }
            return ItemActionResult.SUCCESS;
        }
        return ItemActionResult.PASS_TO_DEFAULT_BLOCK_INTERACTION;
    }

    @Override
    protected ActionResult onUse(BlockState state, World world, BlockPos pos, PlayerEntity player, BlockHitResult hit) {
        if (!world.isClient() && world instanceof ServerWorld sw) {
            String err = validateAltarStructure(sw, pos);
            if (err == null) {
                player.sendMessage(Text.literal("✦ 奇点祭坛校验完成，手持【湮灭奇点】右键即可撕裂维度召唤以太吞噬者")
                        .formatted(Formatting.AQUA), false);
            } else {
                player.sendMessage(Text.literal("⚠ " + err).formatted(Formatting.GOLD), false);
            }
        }
        return ActionResult.SUCCESS;
    }

    private String validateAltarStructure(ServerWorld world, BlockPos corePos) {
        if (!world.isSkyVisible(corePos.up())) {
            return "祭坛核心正上方必须露天，不可有方块遮挡";
        }
        for (int dx = -1; dx <= 1; dx++) {
            for (int dz = -1; dz <= 1; dz++) {
                Block b = world.getBlockState(corePos.add(dx, -1, dz)).getBlock();
                if (b != AetherBlocks.AETHER_CRYSTAL_BLOCK
                        && b != ModBlocks.VOIDREACH_ALLOY_BLOCK
                        && b != ModBlocks.ANNIHILATION_ALLOY_BLOCK) {
                    return "下方 3×3 底座需全部铺设以太晶块、虚界合金块或湮灭合金块";
                }
            }
        }
        int[][] corners = {{-2, -2}, {-2, 2}, {2, -2}, {2, 2}};
        int rings = 0;
        int stabilizers = 0;
        for (int[] c : corners) {
            if (world.getBlockState(corePos.add(c[0], 0, c[1])).getBlock() == AetherBlocks.MAGNETIC_CONFINEMENT_RING) {
                rings++;
            }
            if (world.getBlockState(corePos.add(c[0], 1, c[1])).getBlock() == AetherBlocks.SINGULARITY_STABILIZER) {
                stabilizers++;
            }
        }
        if (rings < 4) {
            return "四角 (±2, 0, ±2) 需放置 4 座磁约束环（当前 " + rings + "/4）";
        }
        if (stabilizers < 4) {
            return "磁约束环正上方 (±2, +1, ±2) 需放置 4 座奇点稳定器（当前 " + stabilizers + "/4）";
        }
        return null;
    }

    @Override
    public void appendTooltip(ItemStack stack, Item.TooltipContext context, List<Text> tooltip, TooltipType options) {
        tooltip.add(Text.literal("露天 + 下方 3×3 高阶晶/合金块 + 四角磁约束环与奇点稳定器").formatted(Formatting.LIGHT_PURPLE));
        tooltip.add(Text.literal("仅【湮灭奇点】可激活召唤终局巨构 Boss 以太吞噬者").formatted(Formatting.GOLD));
    }
}
