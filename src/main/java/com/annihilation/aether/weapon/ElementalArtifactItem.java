package com.annihilation.aether.weapon;

import com.annihilation.aether.core.ElementReactionEngine;
import com.annihilation.aether.core.ElementType;
import net.minecraft.entity.LivingEntity;
import net.minecraft.entity.effect.StatusEffectInstance;
import net.minecraft.entity.effect.StatusEffects;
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
import net.minecraft.util.math.Vec3d;
import net.minecraft.world.World;
import team.reborn.energy.api.EnergyStorage;

import java.util.List;

/**
 * 11 件元素战术神/法器（Artifact / Instrument）：
 * - 右键消耗 4,500 E 展开半径 8.5m 的【本征谐振脉冲场】，对场内全部敌对目标施加元素冲击与 55 反应结算；
 * - 同时依元素特质赋予施术者专属战术机动/护盾/医疗增益（如《世间续生之剂》群体急救、《洪流之飞梭》相位折跃）。
 */
public class ElementalArtifactItem extends Item implements PoweredCombatItem {

    public static final long PULSE_COST_E = 4_500L;

    private final ElementType element;
    private final long energyCapacity;

    public ElementalArtifactItem(ElementType element, Settings settings) {
        super(settings.maxCount(1));
        this.element = element;
        this.energyCapacity = element.eraTier() == 3 ? 400_000L : (element.eraTier() == 4 ? 1_600_000L : 6_000_000L);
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
                    player.sendMessage(Text.literal("⚡ 法器矩阵已补充 +" + got + " E").formatted(Formatting.AQUA), true);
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
        if (!AetherChargeHelper.tryConsume(user, stack, energyCapacity, PULSE_COST_E)) {
            if (!world.isClient()) {
                user.sendMessage(Text.literal("⚠ 法器电容不足（需 " + PULSE_COST_E + " E）").formatted(Formatting.RED), true);
            }
            return TypedActionResult.fail(stack);
        }

        user.getItemCooldownManager().set(this, 45);

        if (world instanceof ServerWorld sw) {
            sw.playSound(null, user.getX(), user.getY(), user.getZ(),
                    SoundEvents.BLOCK_AMETHYST_BLOCK_CHIME, SoundCategory.PLAYERS, 1.5f, 1.15f);
            sw.playSound(null, user.getX(), user.getY(), user.getZ(),
                    SoundEvents.ENTITY_EVOKER_CAST_SPELL, SoundCategory.PLAYERS, 0.9f, 1.35f);

            // 环形粒子场
            for (int deg = 0; deg < 360; deg += 15) {
                double rad = Math.toRadians(deg);
                double px = user.getX() + Math.cos(rad) * 5.5;
                double pz = user.getZ() + Math.sin(rad) * 5.5;
                sw.spawnParticles(ParticleTypes.END_ROD, px, user.getY() + 0.3, pz, 2, 0.1, 0.2, 0.1, 0.02);
            }

            // 专属本征战术祝福
            applyTacticalBlessing(sw, user);

            float pulseDmg = 12.0f + element.eraTier() * 4.0f;
            List<LivingEntity> enemies = sw.getEntitiesByClass(LivingEntity.class,
                    user.getBoundingBox().expand(8.5, 4.5, 8.5),
                    e -> e.isAlive() && e != user && !(e instanceof PlayerEntity));
            for (LivingEntity foe : enemies) {
                foe.damage(sw.getDamageSources().indirectMagic(user, user), pulseDmg);
                ElementReactionEngine.applyElementHit(sw, user, foe, element, pulseDmg);
            }
        }
        return TypedActionResult.success(stack, world.isClient());
    }

    private void applyTacticalBlessing(ServerWorld world, PlayerEntity user) {
        switch (element) {
            case PYRO -> user.addStatusEffect(new StatusEffectInstance(StatusEffects.STRENGTH, 200, 1));
            case CRYO -> user.addStatusEffect(new StatusEffectInstance(StatusEffects.RESISTANCE, 200, 1));
            case HYDRO -> {
                user.extinguish();
                user.removeStatusEffect(StatusEffects.POISON);
                user.addStatusEffect(new StatusEffectInstance(StatusEffects.REGENERATION, 160, 1));
            }
            case ELECTRO -> user.addStatusEffect(new StatusEffectInstance(StatusEffects.HASTE, 240, 2));
            case ANEMO -> {
                Vec3d dash = user.getRotationVec(1.0f).multiply(1.35);
                user.addVelocity(dash.x, Math.max(0.35, dash.y * 0.6), dash.z);
                user.velocityModified = true;
                user.addStatusEffect(new StatusEffectInstance(StatusEffects.SPEED, 200, 2));
            }
            case GEO -> user.addStatusEffect(new StatusEffectInstance(StatusEffects.ABSORPTION, 300, 3));
            case DENDRO -> {
                user.heal(6.0f);
                user.addStatusEffect(new StatusEffectInstance(StatusEffects.SATURATION, 40, 0));
            }
            case OPTICO -> {
                user.addStatusEffect(new StatusEffectInstance(StatusEffects.NIGHT_VISION, 400, 0));
                user.addStatusEffect(new StatusEffectInstance(StatusEffects.STRENGTH, 200, 2));
            }
            case BIRTHO -> {
                user.removeStatusEffect(StatusEffects.POISON);
                user.removeStatusEffect(StatusEffects.WITHER);
                user.heal(14.0f);
                user.addStatusEffect(new StatusEffectInstance(StatusEffects.ABSORPTION, 300, 4));
                user.addStatusEffect(new StatusEffectInstance(StatusEffects.REGENERATION, 200, 2));
            }
            case DEATHO -> {
                user.heal(8.0f);
                user.addStatusEffect(new StatusEffectInstance(StatusEffects.STRENGTH, 220, 2));
            }
            case VOIDO -> {
                // 《洪流之飞梭》：短距亚空间相位闪烁
                Vec3d blink = user.getPos().add(user.getRotationVec(1.0f).multiply(7.0));
                if (world.isSpaceEmpty(user.getBoundingBox().offset(blink.subtract(user.getPos())))) {
                    user.requestTeleport(blink.x, blink.y, blink.z);
                }
                user.addStatusEffect(new StatusEffectInstance(StatusEffects.RESISTANCE, 120, 2));
            }
        }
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
        tooltip.add(Text.literal("◈ 本征属性: [" + element.nameZh() + " · " + element.nameEn() + "] (E" + element.eraTier() + " 谐振法器)")
                .styled(s -> s.withColor(element.primaryColor())));
        tooltip.add(Text.literal("◈ 电容储量: " + AetherChargeHelper.getEnergy(stack) + " / " + energyCapacity + " E")
                .formatted(Formatting.AQUA));
        tooltip.add(Text.literal("• 右键（" + PULSE_COST_E + " E）：8.5m 群体元素脉冲 + 专属战术祝福").formatted(Formatting.YELLOW));
    }
}
