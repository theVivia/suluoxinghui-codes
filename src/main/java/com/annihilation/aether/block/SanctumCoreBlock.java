package com.annihilation.aether.block;

import com.annihilation.aether.core.ElementType;
import com.annihilation.aether.entity.SanctumGuardianEntity;
import com.annihilation.aether.registry.AetherEntities;
import net.minecraft.block.Block;
import net.minecraft.block.BlockState;
import net.minecraft.entity.player.PlayerEntity;
import net.minecraft.item.Item;
import net.minecraft.item.ItemStack;
import net.minecraft.item.tooltip.TooltipType;
import net.minecraft.particle.ParticleTypes;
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
import net.minecraft.util.hit.BlockHitResult;
import net.minecraft.util.math.BlockPos;
import net.minecraft.world.World;

import java.util.List;

/**
 * 11 座上古元素分研遗迹中心方块 —— 《上古元素分研谐振锚点 (Sanctum Core)》：
 * 1. 为半径 12 格内的 `EP 环境多相捕集塔` 提供高达 85% 的单元素特富集本征场！
 * 2. 玩家首次（或潜行）右键激活锚点时，唤醒对应元素的硬门禁小 Boss《上古分研防卫构装体》，击败获取《统御定标芯片》。
 */
public class SanctumCoreBlock extends Block {

    public static final BooleanProperty AWAKENED = BooleanProperty.of("awakened");

    private final ElementType element;

    public SanctumCoreBlock(ElementType element, Settings settings) {
        super(settings.luminance(s -> 12));
        this.element = element;
        this.setDefaultState(this.stateManager.getDefaultState().with(AWAKENED, false));
    }

    public ElementType element() {
        return element;
    }

    @Override
    protected void appendProperties(StateManager.Builder<Block, BlockState> builder) {
        builder.add(AWAKENED);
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
        if (world.isClient()) {
            return ActionResult.SUCCESS;
        }
        if (world instanceof ServerWorld sw) {
            boolean already = state.get(AWAKENED);
            if (!already || player.isSneaking()) {
                SanctumGuardianEntity guardian = AetherEntities.SANCTUM_GUARDIAN.create(sw);
                if (guardian != null) {
                    guardian.setElement(element);
                    guardian.refreshPositionAndAngles(pos.getX() + 0.5, pos.getY() + 1.2, pos.getZ() + 0.5,
                            world.random.nextFloat() * 360.0f, 0.0f);
                    sw.spawnEntity(guardian);
                    sw.setBlockState(pos, state.with(AWAKENED, true), Block.NOTIFY_ALL);
                    sw.playSound(null, pos, SoundEvents.BLOCK_END_PORTAL_SPAWN, SoundCategory.HOSTILE, 0.9f, 1.3f);
                    sw.spawnParticles(ParticleTypes.END_ROD,
                            pos.getX() + 0.5, pos.getY() + 1.5, pos.getZ() + 0.5, 36, 0.8, 1.0, 0.8, 0.12);
                    player.sendMessage(Text.literal("⚠ 上古联邦 [" + element.nameZh() + "相] 分研防卫协议已触发！击败构装体夺取统御芯片！")
                            .formatted(Formatting.GOLD, Formatting.BOLD), true);
                    return ActionResult.CONSUME;
                }
            } else {
                player.sendMessage(Text.literal("◈ [" + element.nameZh() + "相] 分研谐振锚点稳定运行中（周围 12m 内 EP 捕集丰度锁定 85%+；潜行右键可再次召唤守卫）")
                        .styled(s -> s.withColor(element.primaryColor())), true);
                return ActionResult.CONSUME;
            }
        }
        return ActionResult.CONSUME;
    }

    @Override
    public void appendTooltip(ItemStack stack, Item.TooltipContext context, List<Text> tooltip, TooltipType options) {
        tooltip.add(Text.literal("◈ 遗迹特富集源：半径 12m 内使 EP 捕集塔 [" + element.nameZh() + "] 丰度跃升至 85%+")
                .styled(s -> s.withColor(element.primaryColor())));
        tooltip.add(Text.literal("• 右键唤醒 [" + element.nameZh() + "相] 上古防卫构装体，掉落统御定标芯片").formatted(Formatting.GRAY));
    }
}
