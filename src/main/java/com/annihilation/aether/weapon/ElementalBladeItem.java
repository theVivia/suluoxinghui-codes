package com.annihilation.aether.weapon;

import com.annihilation.aether.core.ElementReactionEngine;
import com.annihilation.aether.core.ElementType;
import com.annihilation.aether.registry.AetherSounds;
import net.minecraft.component.DataComponentTypes;
import net.minecraft.component.type.UnbreakableComponent;
import net.minecraft.entity.LivingEntity;
import net.minecraft.entity.player.PlayerEntity;
import net.minecraft.item.ItemStack;
import net.minecraft.item.ItemUsageContext;
import net.minecraft.item.SwordItem;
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
import net.minecraft.util.math.MathHelper;
import net.minecraft.util.math.Vec3d;
import net.minecraft.world.World;
import team.reborn.energy.api.EnergyStorage;

import java.util.List;

/**
 * 11 把元素魔导战刃（Sword / Blade）：
 * - 普攻施加对应本征元素 6s 印记，并实时结算 55 种双元素反应；
 * - 右键消耗 2,500 E 释放【相位弧光斩】，对前方扇形 6.5 格全部敌方单位造成高倍率元素斩击并集体挂印记/触发反应。
 */
public class ElementalBladeItem extends SwordItem implements PoweredCombatItem {

    public static final long SKILL_COST_E = 2_500L;

    private final ElementType element;
    private final long energyCapacity;

    public ElementalBladeItem(ElementType element, Settings settings) {
        super(ElementalToolMaterials.forEra(element.eraTier()),
                settings.maxCount(1)
                        .component(DataComponentTypes.UNBREAKABLE, new UnbreakableComponent(false))
                        .attributeModifiers(SwordItem.createAttributeModifiers(
                                ElementalToolMaterials.forEra(element.eraTier()),
                                4 + element.eraTier(),
                                -2.2f)));
        this.element = element;
        this.energyCapacity = element.eraTier() == 3 ? 250_000L : (element.eraTier() == 4 ? 1_000_000L : 4_000_000L);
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
                    context.getWorld().playSound(null, context.getBlockPos(), SoundEvents.BLOCK_BEACON_POWER_SELECT,
                            SoundCategory.PLAYERS, 0.7f, 1.45f);
                    player.sendMessage(Text.literal("⚡ 战刃电容已充能 +" + got + " E (" + AetherChargeHelper.getEnergy(stack) + " / " + energyCapacity + " E)")
                            .formatted(Formatting.AQUA), true);
                    return ActionResult.SUCCESS;
                }
            }
        }
        return ActionResult.PASS;
    }

    @Override
    public boolean postHit(ItemStack stack, LivingEntity target, LivingEntity attacker) {
        if (attacker.getWorld() instanceof ServerWorld sw) {
            float baseDmg = 10.0f + element.eraTier() * 3.0f;
            if (attacker instanceof PlayerEntity player
                    && AetherChargeHelper.tryConsume(player, stack, energyCapacity, 400L)) {
                target.damage(sw.getDamageSources().playerAttack(player), 4.0f + element.eraTier() * 1.5f);
                ElementReactionEngine.applyElementHit(sw, attacker, target, element, baseDmg * 1.25f);
            } else {
                ElementReactionEngine.applyElementHit(sw, attacker, target, element, baseDmg);
            }
        }
        return super.postHit(stack, target, attacker);
    }

    @Override
    public TypedActionResult<ItemStack> use(World world, PlayerEntity user, Hand hand) {
        ItemStack stack = user.getStackInHand(hand);
        if (user.getItemCooldownManager().isCoolingDown(this)) {
            return TypedActionResult.fail(stack);
        }
        if (!AetherChargeHelper.tryConsume(user, stack, energyCapacity, SKILL_COST_E)) {
            if (!world.isClient()) {
                user.sendMessage(Text.literal("⚠ 以太电容不足（需 " + SKILL_COST_E + " E，请携带能量恢复接口或对供电口充能）")
                        .formatted(Formatting.RED), true);
            }
            return TypedActionResult.fail(stack);
        }

        user.getItemCooldownManager().set(this, 24);
        user.swingHand(hand, true);

        if (world instanceof ServerWorld sw) {
            sw.playSound(null, user.getX(), user.getY(), user.getZ(),
                    AetherSounds.WEAPON_BLADE_SLASH, SoundCategory.PLAYERS, 1.0f, 1.05f);
            Vec3d look = user.getRotationVec(1.0f);
            Vec3d origin = user.getEyePos().add(0, -0.35, 0);
            for (int step = 1; step <= 6; step++) {
                Vec3d p = origin.add(look.multiply(step * 1.05));
                sw.spawnParticles(ParticleTypes.SWEEP_ATTACK, p.x, p.y, p.z, 2, 0.35, 0.15, 0.35, 0.0);
                sw.spawnParticles(ParticleTypes.END_ROD, p.x, p.y, p.z, 5, 0.45, 0.25, 0.45, 0.03);
            }
            float slashDmg = 14.0f + element.eraTier() * 4.5f;
            Box arcBox = user.getBoundingBox().stretch(look.multiply(6.5)).expand(2.2, 1.5, 2.2);
            List<LivingEntity> targets = sw.getEntitiesByClass(LivingEntity.class, arcBox,
                    e -> e.isAlive() && e != user);
            for (LivingEntity victim : targets) {
                victim.damage(sw.getDamageSources().playerAttack(user), slashDmg);
                ElementReactionEngine.applyElementHit(sw, user, victim, element, slashDmg);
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
        tooltip.add(Text.literal("◈ 本征属性: [" + element.nameZh() + " · " + element.nameEn() + "] (E" + element.eraTier() + " 魔导战刃)")
                .styled(s -> s.withColor(element.primaryColor())));
        tooltip.add(Text.literal("◈ 电容储量: " + AetherChargeHelper.getEnergy(stack) + " / " + energyCapacity + " E")
                .formatted(Formatting.AQUA));
        tooltip.add(Text.literal("• 普攻：挂附 [" + element.nameZh() + "] 印记并结算 55 种双元素反应").formatted(Formatting.GRAY));
        tooltip.add(Text.literal("• 右键（" + SKILL_COST_E + " E）：释放 6.5m 相位弧光斩").formatted(Formatting.YELLOW));
    }
}
