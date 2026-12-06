package com.annihilation.aether.weapon;

import com.annihilation.aether.core.ElementReactionEngine;
import com.annihilation.aether.core.ElementType;
import net.minecraft.entity.LivingEntity;
import net.minecraft.entity.player.PlayerEntity;
import net.minecraft.item.Item;
import net.minecraft.item.ItemStack;
import net.minecraft.item.ItemUsageContext;
import net.minecraft.item.tooltip.TooltipType;
import net.minecraft.particle.ParticleTypes;
import net.minecraft.server.world.ServerWorld;
import net.minecraft.sound.SoundCategory;
import net.minecraft.sound.SoundEvents;
import net.minecraft.text.Text;
import net.minecraft.util.ActionResult;
import net.minecraft.util.Formatting;
import net.minecraft.util.Hand;
import net.minecraft.util.TypedActionResult;
import net.minecraft.util.math.Box;
import net.minecraft.util.math.Vec3d;
import net.minecraft.world.World;
import team.reborn.energy.api.EnergyStorage;

import java.util.HashSet;
import java.util.List;
import java.util.Set;

/**
 * 11 把元素电磁导轨弓弩（Bow / Crossbow）：
 * - 无需消耗原版箭矢，右键消耗 2,000 E 发射 44m 瞬发超高速电磁相位束；
 * - 专为对空狙击「以太吞噬者」高空旋转环与远程瞬时切元素破盾而生！
 * - 对供电口潜行右键亦可直接为内置电容快充。
 */
public class ElementalRailbowItem extends Item implements PoweredCombatItem {

    public static final long SHOT_COST_E = 2_000L;
    public static final double MAX_RANGE = 44.0;

    private final ElementType element;
    private final long energyCapacity;

    public ElementalRailbowItem(ElementType element, Settings settings) {
        super(settings.maxCount(1));
        this.element = element;
        this.energyCapacity = element.eraTier() == 3 ? 300_000L : (element.eraTier() == 4 ? 1_200_000L : 5_000_000L);
    }

    public ElementType element() {
        return element;
    }

    @Override
    public long maxEnergyCapacity() {
        return energyCapacity;
    }

    @Override
    public ActionResult useOnBlock(ItemUsageContext context) {
        PlayerEntity player = context.getPlayer();
        if (player != null && player.isSneaking() && !context.getWorld().isClient()) {
            EnergyStorage storage = EnergyRecoveryCoreItem.findEnergyAt(
                    context.getWorld(), context.getBlockPos(), context.getSide());
            if (storage != null) {
                ItemStack stack = context.getStack();
                long got = EnergyRecoveryCoreItem.pullFromStorage(
                        storage, energyCapacity - AetherChargeHelper.getEnergy(stack));
                if (got > 0) {
                    AetherChargeHelper.addEnergy(stack, got, energyCapacity);
                    player.sendMessage(Text.literal("⚡ 导轨电容已补充 +" + got + " E").formatted(Formatting.AQUA), true);
                    return ActionResult.SUCCESS;
                }
            }
        }
        return ActionResult.PASS;
    }

    @Override
    public TypedActionResult<ItemStack> use(World world, PlayerEntity user, Hand hand) {
        ItemStack stack = user.getStackInHand(hand);
        if (user.getItemCooldownManager().isCoolingDown(this)) {
            return TypedActionResult.fail(stack);
        }
        if (!AetherChargeHelper.tryConsume(user, stack, energyCapacity, SHOT_COST_E)) {
            if (!world.isClient()) {
                user.sendMessage(Text.literal("⚠ 导轨电容不足（需 " + SHOT_COST_E + " E）").formatted(Formatting.RED), true);
            }
            return TypedActionResult.fail(stack);
        }

        user.getItemCooldownManager().set(this, 14);

        if (world instanceof ServerWorld sw) {
            sw.playSound(null, user.getX(), user.getY(), user.getZ(),
                    SoundEvents.ITEM_CROSSBOW_SHOOT, SoundCategory.PLAYERS, 1.2f, 1.6f);
            sw.playSound(null, user.getX(), user.getY(), user.getZ(),
                    SoundEvents.BLOCK_BEACON_ACTIVATE, SoundCategory.PLAYERS, 0.5f, 2.0f);

            Vec3d start = user.getEyePos();
            Vec3d dir = user.getRotationVec(1.0f).normalize();
            float beamDmg = 13.0f + element.eraTier() * 4.5f;
            Set<Integer> hitIds = new HashSet<>();

            for (double d = 1.0; d <= MAX_RANGE; d += 0.85) {
                Vec3d pt = start.add(dir.multiply(d));
                if (!sw.getBlockState(net.minecraft.util.math.BlockPos.ofFloored(pt)).getCollisionShape(sw,
                        net.minecraft.util.math.BlockPos.ofFloored(pt)).isEmpty()) {
                    sw.spawnParticles(ParticleTypes.FLASH, pt.x, pt.y, pt.z, 1, 0, 0, 0, 0);
                    break;
                }
                if (((int) (d * 2)) % 2 == 0) {
                    sw.spawnParticles(ParticleTypes.END_ROD, pt.x, pt.y, pt.z, 1, 0.03, 0.03, 0.03, 0.0);
                    sw.spawnParticles(ParticleTypes.ELECTRIC_SPARK, pt.x, pt.y, pt.z, 2, 0.06, 0.06, 0.06, 0.01);
                }
                List<LivingEntity> hits = sw.getEntitiesByClass(LivingEntity.class,
                        new Box(pt.x - 0.85, pt.y - 0.85, pt.z - 0.85, pt.x + 0.85, pt.y + 0.85, pt.z + 0.85),
                        e -> e.isAlive() && e != user && !hitIds.contains(e.getId()));
                for (LivingEntity target : hits) {
                    hitIds.add(target.getId());
                    target.damage(sw.getDamageSources().indirectMagic(user, user), beamDmg);
                    ElementReactionEngine.applyElementHit(sw, user, target, element, beamDmg);
                }
            }
        }
        return TypedActionResult.success(stack, world.isClient());
    }

    @Override
    public boolean isItemBarVisible(ItemStack stack) {
        return true;
    }

    @Override
    public int getItemBarStep(ItemStack stack) {
        return Math.round(13.0f * AetherChargeHelper.getEnergy(stack) / (float) energyCapacity);
    }

    @Override
    public int getItemBarColor(ItemStack stack) {
        return element.primaryColor() & 0x00FFFFFF;
    }

    @Override
    public void appendTooltip(ItemStack stack, TooltipContext context, List<Text> tooltip, TooltipType type) {
        tooltip.add(Text.literal("◈ 本征属性: [" + element.nameZh() + " · " + element.nameEn() + "] (E" + element.eraTier() + " 电磁相位弓弩)")
                .styled(s -> s.withColor(element.primaryColor())));
        tooltip.add(Text.literal("◈ 电容储量: " + AetherChargeHelper.getEnergy(stack) + " / " + energyCapacity + " E")
                .formatted(Formatting.AQUA));
        tooltip.add(Text.literal("• 右键（" + SHOT_COST_E + " E）：发射 44m 贯穿相位束，触发 55 双元素反应").formatted(Formatting.YELLOW));
        tooltip.add(Text.literal("• 潜行右键供电方块可直接快充").formatted(Formatting.GRAY));
    }
}
