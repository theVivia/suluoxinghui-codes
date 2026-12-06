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
 * E6 终局多方块召唤祭坛 —— 《以太相位祭坛核心 (Aether Altar Core)》：
 * - 在核心下方铺设 3×3 底座（由虚界合金块 / 湮灭合金块 / 以太晶块构成）；
 * - 手持《湮灭奇点》或《以太相位锭》右键核心，撕裂亚空间召唤终局四环巨构 Boss —— 【以太吞噬者】！
 */
public class AetherAltarCoreBlock extends Block {

    public AetherAltarCoreBlock(Settings settings) {
        super(settings.luminance(s -> 15));
    }

    @Override
    protected ItemActionResult onUseWithItem(ItemStack stack, BlockState state, World world, BlockPos pos,
                                             PlayerEntity player, Hand hand, BlockHitResult hit) {
        boolean validCatalyst = stack.isOf(ModItems.ANNIHILATION_SINGULARITY) || stack.isOf(AetherItems.AETHER_INGOT);
        if (!validCatalyst) {
            if (!world.isClient()) {
                player.sendMessage(Text.literal("◈ 需在下方铺设 3×3 合金/以太晶块基座，并手持【湮灭奇点】或【以太相位锭】右键唤醒以太吞噬者！")
                        .formatted(Formatting.LIGHT_PURPLE), true);
            }
            return ItemActionResult.PASS_TO_DEFAULT_BLOCK_INTERACTION;
        }
        if (world.isClient()) {
            return ItemActionResult.SUCCESS;
        }
        if (world instanceof ServerWorld sw) {
            if (!validateBase(sw, pos)) {
                player.sendMessage(Text.literal("⚠ 祭坛基座未完成：请在核心正下方铺设 3×3 的以太晶块、虚界合金块或湮灭合金块！")
                        .formatted(Formatting.RED), true);
                return ItemActionResult.FAIL;
            }
            if (!player.isCreative()) {
                stack.decrement(1);
            }
            AetherDevourerEntity boss = AetherEntities.AETHER_DEVOURER.create(sw);
            if (boss != null) {
                boss.refreshPositionAndAngles(pos.getX() + 0.5, pos.getY() + 3.0, pos.getZ() + 0.5,
                        0.0f, 0.0f);
                sw.spawnEntity(boss);
                sw.playSound(null, pos, AetherSounds.AETHER_PULSE, SoundCategory.HOSTILE, 2.5f, 0.75f);
                sw.spawnParticles(ParticleTypes.SONIC_BOOM, pos.getX() + 0.5, pos.getY() + 2.0, pos.getZ() + 0.5,
                        3, 0.5, 0.5, 0.5, 0.0);
                sw.spawnParticles(ParticleTypes.REVERSE_PORTAL, pos.getX() + 0.5, pos.getY() + 2.0, pos.getZ() + 0.5,
                        80, 1.8, 1.8, 1.8, 0.2);
                player.sendMessage(Text.literal("★ 黄金纪元失控主机 —— 【以太吞噬者】已降临现实维度！")
                        .formatted(Formatting.LIGHT_PURPLE, Formatting.BOLD), false);
            }
            return ItemActionResult.SUCCESS;
        }
        return ItemActionResult.PASS_TO_DEFAULT_BLOCK_INTERACTION;
    }

    @Override
    protected ActionResult onUse(BlockState state, World world, BlockPos pos, PlayerEntity player, BlockHitResult hit) {
        if (!world.isClient()) {
            player.sendMessage(Text.literal("◈ 铺设下方 3×3 基座后，手持【湮灭奇点】或【以太相位锭】右键召唤终局 Boss【以太吞噬者】")
                    .formatted(Formatting.AQUA), true);
        }
        return ActionResult.SUCCESS;
    }

    private boolean validateBase(ServerWorld world, BlockPos corePos) {
        for (int dx = -1; dx <= 1; dx++) {
            for (int dz = -1; dz <= 1; dz++) {
                Block b = world.getBlockState(corePos.add(dx, -1, dz)).getBlock();
                if (b != AetherBlocks.AETHER_CRYSTAL_BLOCK
                        && b != ModBlocks.VOIDREACH_ALLOY_BLOCK
                        && b != ModBlocks.ANNIHILATION_ALLOY_BLOCK
                        && b != ModBlocks.STARHEART_ALLOY_BLOCK) {
                    return false;
                }
            }
        }
        return true;
    }

    @Override
    public void appendTooltip(ItemStack stack, Item.TooltipContext context, List<Text> tooltip, TooltipType options) {
        tooltip.add(Text.literal("◈ E6 终局召唤核心：下方铺设 3×3 以太晶块/高阶合金块基座").formatted(Formatting.LIGHT_PURPLE));
        tooltip.add(Text.literal("• 手持【湮灭奇点】或【以太相位锭】右键唤醒四环巨构 Boss【以太吞噬者】").formatted(Formatting.GOLD));
    }
}
